from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json

import numpy as np
import pandas as pd
import statsmodels.api as sm


OUTPUT_DIR = Path("data/outputs/synthetic_price_churn")
DATA_DIR = Path("data/synthetic_price_churn")
SEED = 20260805
PRICE_INCREASE_PCT = 0.15
PRICE_START_MONTH = 4


@dataclass(frozen=True)
class SyntheticConfig:
    seed: int = SEED
    n_customers: int = 20_000
    n_months: int = 6
    price_start_month: int = PRICE_START_MONTH
    save_generated_data: bool = True


@dataclass(frozen=True)
class ModelSpec:
    name: str
    assignment_type: str
    level: str
    outcome: str
    treatment: str
    covariates: tuple[str, ...]
    notes: str


def sigmoid(value: np.ndarray | pd.Series) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-value))


def standardize(values: np.ndarray | pd.Series) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    return (array - np.mean(array)) / np.std(array)


def generate_customers(rng: np.random.Generator, config: SyntheticConfig) -> pd.DataFrame:
    n = config.n_customers
    segment = rng.choice(["small", "midmarket", "enterprise"], size=n, p=[0.56, 0.31, 0.13])
    region = rng.choice(["north", "south", "west", "east"], size=n, p=[0.27, 0.24, 0.26, 0.23])
    plan = np.empty(n, dtype=object)

    plan_probabilities = {
        "small": [0.68, 0.27, 0.05],
        "midmarket": [0.24, 0.55, 0.21],
        "enterprise": [0.06, 0.34, 0.60],
    }
    for name, probabilities in plan_probabilities.items():
        mask = segment == name
        plan[mask] = rng.choice(["basic", "pro", "business"], size=mask.sum(), p=probabilities)

    segment_tenure_shape = {"small": 2.2, "midmarket": 3.0, "enterprise": 4.2}
    segment_sensitivity = {"small": 0.55, "midmarket": 0.1, "enterprise": -0.35}
    plan_usage = {"basic": 0.0, "pro": 0.45, "business": 0.85}
    plan_price = {"basic": 29.0, "pro": 79.0, "business": 179.0}
    segment_churn = {"small": 0.28, "midmarket": -0.10, "enterprise": -0.35}

    tenure_months = np.array(
        [
            rng.gamma(shape=segment_tenure_shape[value], scale=7.5)
            for value in segment
        ]
    )
    tenure_months = np.clip(tenure_months, 1, 96)
    usage_latent = (
        np.array([plan_usage[value] for value in plan])
        + 0.18 * np.log1p(tenure_months)
        + rng.normal(0, 0.7, size=n)
    )
    monthly_usage = np.exp(usage_latent)
    usage_scaled = standardize(np.log1p(monthly_usage))
    support_rate = np.clip(0.45 - 0.12 * usage_scaled + rng.normal(0, 0.08, size=n), 0.03, 1.5)
    support_tickets = rng.poisson(support_rate)
    discount_alpha = np.where(segment == "enterprise", 3.2, np.where(segment == "midmarket", 2.4, 1.7))
    discount_beta = np.where(segment == "enterprise", 11.0, np.where(segment == "midmarket", 9.0, 7.5))
    discount_rate = np.clip(rng.beta(discount_alpha, discount_beta), 0, 0.55)
    price_sensitivity = np.array([segment_sensitivity[value] for value in segment]) + rng.normal(0, 0.65, size=n)
    baseline_price = np.array([plan_price[value] for value in plan]) * (1 - discount_rate)

    baseline_churn_risk = (
        -2.45
        - 0.45 * standardize(np.log1p(tenure_months))
        - 0.35 * usage_scaled
        + 0.30 * standardize(support_tickets)
        + 0.45 * price_sensitivity
        + np.array([segment_churn[value] for value in segment])
        + rng.normal(0, 0.22, size=n)
    )

    return pd.DataFrame(
        {
            "customer_id": np.arange(n, dtype=int),
            "segment": segment,
            "region": region,
            "plan": plan,
            "tenure_months": tenure_months,
            "monthly_usage": monthly_usage,
            "monthly_usage_scaled": usage_scaled,
            "support_tickets": support_tickets,
            "support_tickets_scaled": standardize(support_tickets),
            "discount_rate": discount_rate,
            "baseline_price": baseline_price,
            "price_sensitivity": price_sensitivity,
            "baseline_churn_risk": baseline_churn_risk,
        }
    )


def expand_customer_months(
    rng: np.random.Generator, customers: pd.DataFrame, config: SyntheticConfig
) -> pd.DataFrame:
    months = pd.DataFrame({"month": np.arange(1, config.n_months + 1, dtype=int)})
    df = customers.merge(months, how="cross")
    market = pd.MultiIndex.from_product(
        [
            df["region"].unique(),
            np.arange(1, config.n_months + 1, dtype=int),
        ],
        names=["region", "month"],
    ).to_frame(index=False)
    market["competitor_pressure"] = rng.normal(0, 1, size=len(market))
    return df.merge(market, on=["region", "month"], how="left")


def cohort_rollout_rates(rng: np.random.Generator, rows: pd.DataFrame) -> pd.DataFrame:
    cohorts = rows.loc[:, ["segment", "region", "plan"]].drop_duplicates().copy()
    cohorts["clean_rollout_rate"] = rng.uniform(0.25, 0.75, size=len(cohorts))
    return cohorts


def attach_assignment_and_outcomes(
    rng: np.random.Generator,
    rows: pd.DataFrame,
    config: SyntheticConfig,
    assignment_type: str,
    rollout_rates: pd.DataFrame,
) -> pd.DataFrame:
    df = rows.merge(rollout_rates, on=["segment", "region", "plan"], how="left").copy()
    post = df["month"].to_numpy() >= config.price_start_month

    if assignment_type == "clean_rollout":
        assignment_probability = np.where(post, df["clean_rollout_rate"].to_numpy(), 0.0)
    elif assignment_type == "observational":
        assignment_latent = (
            -0.35
            + 1.00 * df["discount_rate"].to_numpy()
            - 0.35 * df["monthly_usage_scaled"].to_numpy()
            + 0.55 * standardize(df["baseline_churn_risk"])
            + 0.20 * (df["segment"].to_numpy() == "small")
            - 0.10 * (df["segment"].to_numpy() == "enterprise")
        )
        assignment_probability = np.where(post, sigmoid(assignment_latent), 0.0)
    else:
        raise ValueError(f"Unknown assignment_type: {assignment_type}")

    price_increase_flag = rng.binomial(1, assignment_probability).astype(int)
    price_increase_pct = PRICE_INCREASE_PCT * price_increase_flag

    base_latent = (
        df["baseline_churn_risk"].to_numpy()
        + 0.35 * df["competitor_pressure"].to_numpy()
        + 0.04 * (df["month"].to_numpy() - 1)
    )
    potential_probability_control = sigmoid(base_latent)
    potential_probability_treated = sigmoid(
        base_latent
        + price_logit_effect(PRICE_INCREASE_PCT, df["price_sensitivity"].to_numpy())
    )
    observed_probability = np.where(
        price_increase_flag == 1, potential_probability_treated, potential_probability_control
    )
    churn_next_month = rng.binomial(1, observed_probability).astype(int)
    new_price = df["baseline_price"].to_numpy() * (1 + price_increase_pct)
    monthly_revenue_after_price = np.where(churn_next_month == 1, 0.0, new_price)

    df["assignment_type"] = assignment_type
    df["assignment_probability"] = assignment_probability
    df["rollout_group"] = price_increase_flag
    df["price_increase_pct"] = price_increase_pct
    df["new_price"] = new_price
    df["potential_churn_probability_control"] = potential_probability_control
    df["potential_churn_probability_treated"] = potential_probability_treated
    df["true_churn_probability_effect_15pp"] = (
        potential_probability_treated - potential_probability_control
    )
    df["churn_probability"] = observed_probability
    df["churn_next_month"] = churn_next_month
    df["monthly_revenue_after_price"] = monthly_revenue_after_price
    return df.drop(columns=["clean_rollout_rate"])


def price_logit_effect(price_increase_pct: float, price_sensitivity: np.ndarray) -> np.ndarray:
    return 0.8 * price_increase_pct + 1.2 * price_increase_pct * price_sensitivity


def aggregate_cohorts(customer_months: pd.DataFrame) -> pd.DataFrame:
    grouped = customer_months.groupby(
        ["assignment_type", "month", "segment", "region", "plan", "rollout_group"],
        as_index=False,
    )
    aggregates = grouped.agg(
        customer_count=("customer_id", "size"),
        avg_tenure_months=("tenure_months", "mean"),
        avg_monthly_usage=("monthly_usage", "mean"),
        avg_discount_rate=("discount_rate", "mean"),
        avg_price_sensitivity=("price_sensitivity", "mean"),
        avg_baseline_churn_risk=("baseline_churn_risk", "mean"),
        avg_competitor_pressure=("competitor_pressure", "mean"),
        price_increase_share=("rollout_group", "mean"),
        avg_price_increase_pct=("price_increase_pct", "mean"),
        true_churn_probability_effect_15pp=("true_churn_probability_effect_15pp", "mean"),
        churn_rate=("churn_next_month", "mean"),
        gross_revenue=("new_price", "sum"),
        retained_revenue=("monthly_revenue_after_price", "sum"),
    )
    aggregates["cohort_id"] = (
        aggregates["segment"]
        + "_"
        + aggregates["region"]
        + "_"
        + aggregates["plan"]
        + "_t"
        + aggregates["rollout_group"].astype(str)
    )
    aggregates["revenue_per_starting_customer"] = (
        aggregates["retained_revenue"] / aggregates["customer_count"]
    )
    aggregates["log_customer_count"] = np.log1p(aggregates["customer_count"])
    return aggregates.replace([np.inf, -np.inf], np.nan)


def model_specs() -> list[ModelSpec]:
    individual_covariates = (
        "segment",
        "plan",
        "region",
        "month",
        "tenure_months",
        "monthly_usage",
        "support_tickets",
        "discount_rate",
    )
    aggregate_covariates = (
        "avg_baseline_churn_risk",
        "avg_price_sensitivity",
        "avg_competitor_pressure",
    )
    return [
        ModelSpec(
            name="naive_individual_churn_clean",
            assignment_type="clean_rollout",
            level="customer_month",
            outcome="churn_next_month",
            treatment="price_increase_pct",
            covariates=(),
            notes="Naive individual linear probability model under randomized rollout.",
        ),
        ModelSpec(
            name="adjusted_individual_churn_clean",
            assignment_type="clean_rollout",
            level="customer_month",
            outcome="churn_next_month",
            treatment="price_increase_pct",
            covariates=individual_covariates,
            notes="Adjusted individual model under randomized rollout.",
        ),
        ModelSpec(
            name="aggregate_churn_clean",
            assignment_type="clean_rollout",
            level="cohort_month",
            outcome="churn_rate",
            treatment="avg_price_increase_pct",
            covariates=aggregate_covariates,
            notes="Aggregate cohort-month churn model under randomized rollout.",
        ),
        ModelSpec(
            name="naive_individual_churn_observational",
            assignment_type="observational",
            level="customer_month",
            outcome="churn_next_month",
            treatment="price_increase_pct",
            covariates=(),
            notes="Naive individual model when price increases target non-random customers.",
        ),
        ModelSpec(
            name="adjusted_individual_churn_observational",
            assignment_type="observational",
            level="customer_month",
            outcome="churn_next_month",
            treatment="price_increase_pct",
            covariates=individual_covariates,
            notes="Adjusted individual model for the observational assignment case.",
        ),
        ModelSpec(
            name="aggregate_churn_observational",
            assignment_type="observational",
            level="cohort_month",
            outcome="churn_rate",
            treatment="avg_price_increase_pct",
            covariates=aggregate_covariates,
            notes="Aggregate cohort-month churn model for the observational assignment case.",
        ),
        ModelSpec(
            name="aggregate_revenue_observational",
            assignment_type="observational",
            level="cohort_month",
            outcome="revenue_per_starting_customer",
            treatment="avg_price_increase_pct",
            covariates=(
                *aggregate_covariates,
                "churn_rate",
            ),
            notes="Business outcome diagnostic: revenue after price and observed churn.",
        ),
    ]


def design_matrix(data: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    df = data.loc[:, columns].copy()
    categorical = [
        column
        for column in columns
        if df[column].dtype == "object" or column in {"segment", "plan", "region", "month"}
    ]
    if categorical:
        df = pd.get_dummies(df, columns=categorical, drop_first=True, dtype=float)
    return df.astype(float)


def run_ols(data: pd.DataFrame, spec: ModelSpec) -> dict[str, object]:
    columns = [spec.outcome, spec.treatment, *spec.covariates]
    if spec.level == "cohort_month":
        columns.append("customer_count")
    mask = (data["assignment_type"] == spec.assignment_type) & (
        data["month"] >= PRICE_START_MONTH
    )
    df = data.loc[mask, list(dict.fromkeys(columns + ["assignment_type", "month"]))]
    df = df.replace([np.inf, -np.inf], np.nan).dropna().copy()
    x = design_matrix(df, [spec.treatment, *spec.covariates])
    x = sm.add_constant(x, has_constant="add")
    y = df[spec.outcome].astype(float)
    if spec.level == "cohort_month":
        result = sm.WLS(y, x, weights=df["customer_count"].astype(float)).fit(cov_type="HC3")
        method = "wls_hc3_customer_count"
    else:
        result = sm.OLS(y, x).fit(cov_type="HC3")
        method = "ols_hc3"
    effect_15pp = result.params[spec.treatment] * PRICE_INCREASE_PCT
    se_15pp = result.bse[spec.treatment] * PRICE_INCREASE_PCT
    return {
        "model_name": spec.name,
        "assignment_type": spec.assignment_type,
        "level": spec.level,
        "method": method,
        "outcome": spec.outcome,
        "treatment": spec.treatment,
        "n_rows": int(result.nobs),
        "estimate_per_100pp_price_increase": float(result.params[spec.treatment]),
        "estimate_for_15pp_price_increase": float(effect_15pp),
        "standard_error_for_15pp": float(se_15pp),
        "p_value": float(result.pvalues[spec.treatment]),
        "r_squared": float(result.rsquared),
        "covariates": ", ".join(spec.covariates),
        "notes": spec.notes,
    }


def true_effect_summary(
    config: SyntheticConfig, customer_months: pd.DataFrame, cohorts: pd.DataFrame
) -> dict[str, float]:
    post = customer_months["month"] >= config.price_start_month
    summary: dict[str, float] = {
        "seed": config.seed,
        "n_customers": config.n_customers,
        "n_customer_month_rows": int(len(customer_months)),
        "n_cohort_month_rows": int(len(cohorts)),
        "price_increase_pct": PRICE_INCREASE_PCT,
    }
    for assignment_type, group in customer_months.loc[post].groupby("assignment_type"):
        treated = group["rollout_group"] == 1
        summary[f"{assignment_type}_post_treated_share"] = float(treated.mean())
        summary[f"{assignment_type}_true_individual_ate_15pp"] = float(
            group["true_churn_probability_effect_15pp"].mean()
        )
        summary[f"{assignment_type}_observed_churn_treated"] = float(
            group.loc[treated, "churn_next_month"].mean()
        )
        summary[f"{assignment_type}_observed_churn_control"] = float(
            group.loc[~treated, "churn_next_month"].mean()
        )
        summary[f"{assignment_type}_corr_assignment_baseline_risk"] = float(
            np.corrcoef(group["rollout_group"], group["baseline_churn_risk"])[0, 1]
        )
        summary[f"{assignment_type}_corr_assignment_price_sensitivity"] = float(
            np.corrcoef(group["rollout_group"], group["price_sensitivity"])[0, 1]
        )

    post_cohorts = cohorts.loc[cohorts["month"] >= config.price_start_month].copy()
    for assignment_type, group in post_cohorts.groupby("assignment_type"):
        summary[f"{assignment_type}_true_aggregate_ate_15pp"] = float(
            group["true_churn_probability_effect_15pp"].mean()
        )
        summary[f"{assignment_type}_mean_churn_rate"] = float(group["churn_rate"].mean())
        treated_revenue = group.loc[group["avg_price_increase_pct"] > 0, "retained_revenue"].sum()
        summary[f"{assignment_type}_post_retained_revenue"] = float(treated_revenue)
        summary[f"{assignment_type}_post_total_retained_revenue"] = float(
            group["retained_revenue"].sum()
        )
    return summary


def scenario_revenue_summary(customer_months: pd.DataFrame, config: SyntheticConfig) -> pd.DataFrame:
    post = customer_months["month"] >= config.price_start_month
    rows: list[dict[str, object]] = []
    for assignment_type, group in customer_months.loc[post].groupby("assignment_type"):
        treated = group["rollout_group"] == 1
        rows.append(
            {
                "assignment_type": assignment_type,
                "treated_share": treated.mean(),
                "treated_churn_rate": group.loc[treated, "churn_next_month"].mean(),
                "control_churn_rate": group.loc[~treated, "churn_next_month"].mean(),
                "extra_churn_rate": (
                    group.loc[treated, "churn_next_month"].mean()
                    - group.loc[~treated, "churn_next_month"].mean()
                ),
                "retained_revenue_per_customer_treated": group.loc[
                    treated, "monthly_revenue_after_price"
                ].mean(),
                "retained_revenue_per_customer_control": group.loc[
                    ~treated, "monthly_revenue_after_price"
                ].mean(),
            }
        )
    return pd.DataFrame(rows)


def write_markdown(
    results: pd.DataFrame, revenue: pd.DataFrame, summary: dict[str, float], path: Path
) -> None:
    def markdown_table(df: pd.DataFrame) -> str:
        display = df.copy()
        for column in display.columns:
            if pd.api.types.is_float_dtype(display[column]):
                display[column] = display[column].map(lambda value: f"{value:.6g}")
        rows = [
            "| " + " | ".join(display.columns) + " |",
            "| " + " | ".join("---" for _ in display.columns) + " |",
        ]
        for _, row in display.iterrows():
            rows.append("| " + " | ".join(str(row[column]) for column in display.columns) + " |")
        return "\n".join(rows)

    result_columns = [
        "model_name",
        "assignment_type",
        "level",
        "outcome",
        "treatment",
        "n_rows",
        "estimate_for_15pp_price_increase",
        "standard_error_for_15pp",
        "p_value",
        "r_squared",
    ]
    lines = [
        "# Synthetic Price Churn Results",
        "",
        "Synthetic subscription data with known `price -> churn` effect, analyzed at customer-month and cohort-month levels.",
        "",
        "## True Effect Summary",
        "",
        f"- customers: `{summary['n_customers']}`",
        f"- customer-month rows: `{summary['n_customer_month_rows']}`",
        f"- cohort-month rows: `{summary['n_cohort_month_rows']}`",
        f"- price increase: `{summary['price_increase_pct']:.2f}`",
        f"- clean rollout true individual ATE for 15pp price increase: `{summary['clean_rollout_true_individual_ate_15pp']:.4f}` churn-probability points",
        f"- observational true individual ATE for 15pp price increase: `{summary['observational_true_individual_ate_15pp']:.4f}` churn-probability points",
        f"- corr(clean assignment, baseline churn risk): `{summary['clean_rollout_corr_assignment_baseline_risk']:.3f}`",
        f"- corr(observational assignment, baseline churn risk): `{summary['observational_corr_assignment_baseline_risk']:.3f}`",
        "",
        "## Model Results",
        "",
        markdown_table(results.loc[:, result_columns]),
        "",
        "## Revenue Diagnostics",
        "",
        markdown_table(revenue),
        "",
        "Read the aggregate churn rows as the final-chapter business estimand. The individual rows are useful diagnostics, but the pricing decision can legitimately target population churn and retained revenue.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def save_generated_data(customer_months: pd.DataFrame, cohorts: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    customer_months.to_json(DATA_DIR / "customer_months.jsonl", orient="records", lines=True)
    cohorts.to_json(DATA_DIR / "cohort_months.jsonl", orient="records", lines=True)


def print_summary(results: pd.DataFrame, revenue: pd.DataFrame, summary: dict[str, float]) -> None:
    print("Synthetic price churn experiment")
    print(f"  customers: {summary['n_customers']:,}")
    print(f"  customer-month rows: {summary['n_customer_month_rows']:,}")
    print(f"  cohort-month rows: {summary['n_cohort_month_rows']:,}")
    print(f"  price increase: {summary['price_increase_pct']:.0%}")
    print()
    print("Known churn effect for 15pp price increase")
    print(f"  clean rollout individual ATE: {summary['clean_rollout_true_individual_ate_15pp']:.4f}")
    print(f"  observational individual ATE: {summary['observational_true_individual_ate_15pp']:.4f}")
    print()
    print("Assignment diagnostics")
    print(
        "  corr(clean assignment, baseline churn risk): "
        f"{summary['clean_rollout_corr_assignment_baseline_risk']:.3f}"
    )
    print(
        "  corr(observational assignment, baseline churn risk): "
        f"{summary['observational_corr_assignment_baseline_risk']:.3f}"
    )
    print()
    columns = [
        "model_name",
        "level",
        "n_rows",
        "estimate_for_15pp_price_increase",
        "standard_error_for_15pp",
        "p_value",
        "r_squared",
    ]
    print(results.loc[:, columns].to_string(index=False, float_format=lambda value: f"{value:.4g}"))
    print()
    print("Revenue diagnostics")
    print(revenue.to_string(index=False, float_format=lambda value: f"{value:.4g}"))
    print()
    print(f"Outputs written to {OUTPUT_DIR}")


def main() -> None:
    config = SyntheticConfig()
    rng = np.random.default_rng(config.seed)
    customers = generate_customers(rng, config)
    base_customer_months = expand_customer_months(rng, customers, config)
    rollout_rates = cohort_rollout_rates(rng, base_customer_months)
    customer_months = pd.concat(
        [
            attach_assignment_and_outcomes(
                rng, base_customer_months, config, "clean_rollout", rollout_rates
            ),
            attach_assignment_and_outcomes(
                rng, base_customer_months, config, "observational", rollout_rates
            ),
        ],
        ignore_index=True,
    )
    cohorts = aggregate_cohorts(customer_months)
    datasets = {"customer_month": customer_months, "cohort_month": cohorts}
    results = pd.DataFrame([run_ols(datasets[spec.level], spec) for spec in model_specs()])
    revenue = scenario_revenue_summary(customer_months, config)
    summary = true_effect_summary(config, customer_months, cohorts)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_DIR / "model_results.csv", index=False)
    revenue.to_csv(OUTPUT_DIR / "revenue_diagnostics.csv", index=False)
    (OUTPUT_DIR / "true_effect_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    write_markdown(results, revenue, summary, OUTPUT_DIR / "model_results.md")
    if config.save_generated_data:
        save_generated_data(customer_months, cohorts)

    print_summary(results, revenue, summary)


if __name__ == "__main__":
    main()
