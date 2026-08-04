# Databricks notebook source
CATALOG = "genai"
SCHEMA_SCHOOL = "california_schools"


def school(table: str) -> str:
    return f"{CATALOG}.{SCHEMA_SCHOOL}.{table}"


# COMMAND ----------

print(f"\n=== {CATALOG}.{SCHEMA_SCHOOL} ===")
display(spark.sql(f"SHOW TABLES IN {CATALOG}.{SCHEMA_SCHOOL}"))

# COMMAND ----------

for tbl in [school("frpm"), school("satscores"), school("schools")]:
    print(f"\n--- {tbl} ---")
    display(spark.sql(f"DESCRIBE {tbl}"))

# COMMAND ----------

# MAGIC %md
# MAGIC **Prompts:**
# MAGIC 1. `What are the top 10 schools by average math SAT score?`
# MAGIC 2. `How many schools are there in each county?`
# MAGIC 3. `What is the average SAT math score by county?`

# COMMAND ----------

display(spark.sql(f"""
    SELECT s.cname AS county,
           ROUND(AVG(s.AvgScrMath), 1) AS avg_math,
           COUNT(*)                    AS n_schools_reporting_sat
    FROM {school('satscores')} s
    WHERE s.AvgScrMath IS NOT NULL AND s.rtype = 'S'
    GROUP BY s.cname
    ORDER BY avg_math DESC
    LIMIT 10
"""))

# COMMAND ----------

display(spark.sql(
    f"SELECT rtype, COUNT(*) AS n "
    f"FROM {school('satscores')} "
    "GROUP BY rtype ORDER BY n DESC"
))

# COMMAND ----------

display(spark.sql(f"""
    SELECT
      (SELECT COUNT(*) FROM {school('schools')}   WHERE County = 'Santa Clara') AS all_k12_schools,
      (SELECT COUNT(*) FROM {school('satscores')} WHERE cname = 'Santa Clara' AND rtype = 'S') AS schools_with_sat_row,
      (SELECT COUNT(*) FROM {school('satscores')} WHERE cname = 'Santa Clara' AND rtype = 'S'
           AND AvgScrMath IS NOT NULL) AS schools_with_math_score
"""))

# COMMAND ----------

display(spark.sql(f"""
    SELECT cname AS county,
           ROUND(AVG(AvgScrMath), 1) AS simple_mean,
           ROUND(SUM(AvgScrMath * NumTstTakr) / SUM(NumTstTakr), 1) AS weighted_mean
    FROM {school('satscores')}
    WHERE AvgScrMath IS NOT NULL AND rtype = 'S' AND NumTstTakr IS NOT NULL
    GROUP BY cname
    ORDER BY simple_mean DESC
    LIMIT 10
"""))

# COMMAND ----------

display(spark.sql(f"""
    SELECT sname, NumTstTakr, AvgScrMath
    FROM {school('satscores')}
    WHERE cname = 'Santa Clara' AND rtype = 'S' AND AvgScrMath IS NULL
    ORDER BY NumTstTakr
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC **Prompt 1:** `What's the best school in California?`
# MAGIC
# MAGIC "best" is undefined: math, reading, writing, percent over 1500, participation, or something else.
# MAGIC
# MAGIC **Prompt 2:** `Show me schools with the most kids on free meals.`
# MAGIC
# MAGIC `frpm` has several candidate columns: a count of free-meal-eligible students, a percent eligible,
# MAGIC an FRPM count, and an FRPM percent.

# COMMAND ----------

display(spark.sql(f"""
    SELECT `School Name`,
           `Free Meal Count (K-12)`            AS free_meal_count,
           `Percent (%) Eligible Free (K-12)`  AS pct_eligible_free,
           `FRPM Count (K-12)`                 AS frpm_count,
           `Percent (%) Eligible FRPM (K-12)`  AS pct_eligible_frpm
    FROM {school('frpm')}
    ORDER BY `Free Meal Count (K-12)` DESC
    LIMIT 10
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ### california_schools — Instructions
# MAGIC ```
# MAGIC - "Free meals" is ambiguous. Default to the raw count column `Free Meal Count (K-12)` for
# MAGIC   "how many kids", and the percent column `Percent (%) Eligible Free (K-12)` for "what share".
# MAGIC   State which one you used.
# MAGIC - "Best school" has no single definition. Ask the user whether they mean math, reading, or
# MAGIC   writing SAT, or default to AvgScrMath and say so explicitly.
# MAGIC - Join `satscores.cds` to `schools.CDSCode` and `frpm.CDSCode` after normalizing `cds`
# MAGIC   to 14 characters with left zero padding.
# MAGIC ```

# COMMAND ----------

# MAGIC %pip install "numpy<2.0" dowhy
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import pandas as pd

pdf = spark.sql(f"""
    SELECT sc.CDSCode,
           CAST(sc.Charter AS INT)                              AS charter,
           CAST(ss.AvgScrMath AS DOUBLE)                        AS math_sat,
           CAST(f.`Percent (%) Eligible FRPM (K-12)` AS DOUBLE) AS pct_frpm,
           CAST(f.`Enrollment (K-12)` AS DOUBLE)                AS enrollment
    FROM {school('schools')}   sc
    JOIN {school('satscores')} ss ON lpad(CAST(ss.cds AS STRING), 14, '0') = sc.CDSCode
    JOIN {school('frpm')}      f  ON f.CDSCode = sc.CDSCode
    WHERE ss.rtype = 'S'
""").toPandas()

pdf = pdf.dropna(subset=["charter", "math_sat", "pct_frpm", "enrollment"])
print("rows:", len(pdf))
print("\nNaive (unadjusted) difference in mean math SAT:")
print(pdf.groupby("charter")["math_sat"].mean())

# COMMAND ----------

from dowhy import CausalModel

graph = """
digraph {
    charter -> math_sat;
    pct_frpm -> charter;
    pct_frpm -> math_sat;
    enrollment -> charter;
    enrollment -> math_sat;
}
"""

model = CausalModel(
    data=pdf.drop(columns=["CDSCode"]),
    treatment="charter",
    outcome="math_sat",
    graph=graph,
)

estimand = model.identify_effect(proceed_when_unidentifiable=True)
print(estimand)

# COMMAND ----------

estimate = model.estimate_effect(
    estimand,
    method_name="backdoor.linear_regression",
)
print("Adjusted causal effect of charter on math SAT:", estimate.value)

# COMMAND ----------

for method in ["placebo_treatment_refuter", "random_common_cause"]:
    try:
        refutation = model.refute_estimate(estimand, estimate, method_name=method)
        print(refutation, "\n")
    except Exception as exc:
        print(f"{method} failed: {exc}\n")
