from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json

import numpy as np
import pandas as pd
import statsmodels.api as sm


OUTPUT_DIR = Path("data/outputs/synthetic_school")
DATA_DIR = Path("data/synthetic_school")
SEED = 20260805
SAT_POINTS_PER_LATENT_SD = 55.0


@dataclass(frozen=True)
class SyntheticConfig:
    seed: int = SEED
    n_schools: int = 120
    min_local_students: int = 150
    max_local_students: int = 500
    candidate_school_count: int = 6
    save_generated_data: bool = True


@dataclass(frozen=True)
class ModelSpec:
    name: str
    level: str
    outcome: str
    treatment: str
    covariates: tuple[str, ...]
    notes: str


def sigmoid(value: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-value))


def standardize(values: np.ndarray) -> np.ndarray:
    return (values - np.mean(values)) / np.std(values)


def generate_schools(rng: np.random.Generator, config: SyntheticConfig) -> pd.DataFrame:
    n = config.n_schools
    location = np.sort(rng.uniform(0, 1, size=n))
    location_wealth = standardize(2.0 * (location - 0.5) + rng.normal(0, 0.65, size=n))
    school_environment_ses = standardize(
        0.8 * location_wealth + rng.normal(0, 0.55, size=n)
    )
    school_quality = rng.normal(0, 1, size=n)
    school_style = rng.normal(0, 1, size=n)
    resources = standardize(
        0.5 * school_environment_ses + 0.6 * school_quality + rng.normal(0, 0.75, size=n)
    )
    peer_context = standardize(school_environment_ses + rng.normal(0, 0.7, size=n))
    college_culture = standardize(
        0.5 * school_environment_ses + 0.4 * school_quality + rng.normal(0, 0.7, size=n)
    )
    school_factors = standardize(
        0.7 * school_quality + 0.4 * resources + 0.3 * peer_context + rng.normal(0, 0.6, size=n)
    )
    charter_probability = sigmoid(
        0.15 + 0.25 * school_quality - 0.35 * school_environment_ses + rng.normal(0, 0.9, size=n)
    )
    charter = rng.binomial(1, charter_probability, size=n)
    local_students = rng.integers(
        config.min_local_students, config.max_local_students + 1, size=n
    )

    return pd.DataFrame(
        {
            "school_id": np.arange(n, dtype=int),
            "school_location": location,
            "location_wealth": location_wealth,
            "school_environment_ses": school_environment_ses,
            "school_quality": school_quality,
            "school_style": school_style,
            "resources": resources,
            "peer_context": peer_context,
            "college_culture": college_culture,
            "school_factors": school_factors,
            "charter": charter.astype(int),
            "charter_probability": charter_probability,
            "local_student_count": local_students,
        }
    )


def candidate_schools(schools: pd.DataFrame, count: int) -> dict[int, np.ndarray]:
    locations = schools["school_location"].to_numpy()
    candidates: dict[int, np.ndarray] = {}
    for school_id, location in enumerate(locations):
        nearest = np.argsort(np.abs(locations - location))[:count]
        candidates[school_id] = nearest.astype(int)
    return candidates


def generate_students(
    rng: np.random.Generator, schools: pd.DataFrame, config: SyntheticConfig
) -> pd.DataFrame:
    candidates = candidate_schools(schools, config.candidate_school_count)
    school_records = schools.set_index("school_id")
    student_frames: list[pd.DataFrame] = []
    next_student_id = 0

    for local_school_id, local_count in enumerate(schools["local_student_count"].to_numpy()):
        local_school = school_records.loc[local_school_id]
        n = int(local_count)
        student_ids = np.arange(next_student_id, next_student_id + n, dtype=int)
        next_student_id += n

        student_location = np.clip(
            rng.normal(local_school["school_location"], 0.04, size=n), 0, 1
        )
        student_ses = (
            local_school["school_environment_ses"]
            + rng.normal(0, 0.9, size=n)
        )
        prior_achievement = 0.6 * student_ses + rng.normal(0, 0.8, size=n)
        motivation = rng.normal(0, 1, size=n)
        tutoring = 0.7 * student_ses + 0.3 * motivation + rng.normal(0, 0.7, size=n)
        fit_preference = rng.normal(0, 1, size=n)

        candidate_ids = candidates[local_school_id]
        candidate_locations = schools.loc[candidate_ids, "school_location"].to_numpy()
        candidate_quality = schools.loc[candidate_ids, "school_quality"].to_numpy()
        candidate_env = schools.loc[candidate_ids, "school_environment_ses"].to_numpy()

        distance = np.abs(student_location[:, None] - candidate_locations[None, :])
        choice_scores = (
            -12.0 * distance
            + 0.35 * prior_achievement[:, None] * candidate_quality[None, :]
            + 0.25 * student_ses[:, None] * candidate_env[None, :]
            + rng.normal(0, 0.8, size=(n, len(candidate_ids)))
        )
        chosen_index = np.argmax(choice_scores, axis=1)
        school_id = candidate_ids[chosen_index]
        school_choice_score = choice_scores[np.arange(n), chosen_index]

        student_frames.append(
            pd.DataFrame(
                {
                    "student_id": student_ids,
                    "home_school_id": local_school_id,
                    "school_id": school_id.astype(int),
                    "school_choice_score": school_choice_score,
                    "student_location": student_location,
                    "student_ses": student_ses,
                    "prior_achievement": prior_achievement,
                    "motivation": motivation,
                    "tutoring": tutoring,
                    "fit_preference": fit_preference,
                }
            )
        )

    students = pd.concat(student_frames, ignore_index=True)
    return attach_school_outcomes(rng, students, schools)


def attach_school_outcomes(
    rng: np.random.Generator, students: pd.DataFrame, schools: pd.DataFrame
) -> pd.DataFrame:
    df = students.merge(
        schools[
            [
                "school_id",
                "school_quality",
                "school_environment_ses",
                "school_style",
                "resources",
                "peer_context",
                "college_culture",
                "school_factors",
                "charter",
            ]
        ],
        on="school_id",
        how="left",
    )
    df["student_school_fit"] = -np.abs(df["fit_preference"] - df["school_style"])
    df["school_effect_component"] = (
        0.7 * df["school_factors"] + 0.5 * df["student_school_fit"]
    )
    sat_latent = (
        0.9 * df["prior_achievement"]
        + 0.4 * df["motivation"]
        + 0.4 * df["tutoring"]
        + df["school_effect_component"]
        + rng.normal(0, 0.9, size=len(df))
    )
    df["sat_latent"] = sat_latent
    take_probability = sigmoid(
        -0.1
        + 0.75 * df["prior_achievement"]
        + 0.45 * df["student_ses"]
        + 0.65 * df["college_culture"]
        + rng.normal(0, 0.6, size=len(df))
    )
    df["sat_take_probability"] = take_probability
    df["sat_takes_test"] = rng.binomial(1, take_probability).astype(int)
    raw_sat = 500.0 + SAT_POINTS_PER_LATENT_SD * sat_latent
    df["sat_score_if_tested"] = np.clip(raw_sat, 200, 800)
    df["sat_score"] = np.where(df["sat_takes_test"] == 1, df["sat_score_if_tested"], np.nan)
    df["school_effect_points"] = SAT_POINTS_PER_LATENT_SD * df["school_effect_component"]
    return df


def aggregate_schools(students: pd.DataFrame, schools: pd.DataFrame) -> pd.DataFrame:
    grouped = students.groupby("school_id", as_index=True)
    aggregates = grouped.agg(
        enrollment=("student_id", "size"),
        avg_sat=("sat_score", "mean"),
        avg_sat_all_students_latent=("sat_score_if_tested", "mean"),
        sat_participation_rate=("sat_takes_test", "mean"),
        avg_prior_achievement=("prior_achievement", "mean"),
        avg_student_ses=("student_ses", "mean"),
        avg_tutoring=("tutoring", "mean"),
        avg_school_fit=("student_school_fit", "mean"),
        avg_school_effect_points=("school_effect_points", "mean"),
    )
    result = schools.merge(aggregates, on="school_id", how="left")
    result = result.loc[result["enrollment"].notna() & result["avg_sat"].notna()].copy()
    result["frpm_proxy"] = np.clip(1.0 - sigmoid(result["avg_student_ses"]), 0, 1)
    result["school_quality_proxy"] = (
        result["resources"] + 0.5 * result["college_culture"] + 0.5 * result["peer_context"]
    )
    result["log_enrollment"] = np.log1p(result["enrollment"])
    return result.replace([np.inf, -np.inf], np.nan)


def counterfactual_summary(
    rng: np.random.Generator, students: pd.DataFrame, schools: pd.DataFrame
) -> dict[str, float]:
    school_ids = schools["school_id"].to_numpy()
    alternative_school_ids = rng.choice(school_ids, size=len(students), replace=True)
    alternative = schools.set_index("school_id").loc[alternative_school_ids].reset_index()
    alternative_fit = -np.abs(
        students["fit_preference"].to_numpy() - alternative["school_style"].to_numpy()
    )
    alternative_effect = 0.7 * alternative["school_factors"].to_numpy() + 0.5 * alternative_fit
    assigned_effect = students["school_effect_component"].to_numpy()
    difference_points = SAT_POINTS_PER_LATENT_SD * (assigned_effect - alternative_effect)
    return {
        "assigned_minus_random_alternative_mean_points": float(np.mean(difference_points)),
        "assigned_minus_random_alternative_p10_points": float(np.quantile(difference_points, 0.10)),
        "assigned_minus_random_alternative_p50_points": float(np.quantile(difference_points, 0.50)),
        "assigned_minus_random_alternative_p90_points": float(np.quantile(difference_points, 0.90)),
    }


def model_specs() -> list[ModelSpec]:
    return [
        ModelSpec(
            name="aggregate_naive_charter_avg_sat",
            level="school",
            outcome="avg_sat",
            treatment="charter",
            covariates=("frpm_proxy", "log_enrollment"),
            notes="Meetup-style aggregate charter model with weak school-level controls.",
        ),
        ModelSpec(
            name="aggregate_participation_charter_avg_sat",
            level="school",
            outcome="avg_sat",
            treatment="charter",
            covariates=("frpm_proxy", "log_enrollment", "sat_participation_rate"),
            notes="Aggregate sensitivity model that exposes SAT participation selection.",
        ),
        ModelSpec(
            name="aggregate_background_charter_avg_sat",
            level="school",
            outcome="avg_sat",
            treatment="charter",
            covariates=(
                "avg_student_ses",
                "avg_prior_achievement",
                "avg_tutoring",
                "avg_school_fit",
                "school_quality_proxy",
            ),
            notes="Aggregate model with normally hidden school-level background averages.",
        ),
        ModelSpec(
            name="aggregate_background_quality_proxy_avg_sat",
            level="school",
            outcome="avg_sat",
            treatment="school_quality_proxy",
            covariates=(
                "charter",
                "avg_student_ses",
                "avg_prior_achievement",
                "avg_tutoring",
                "avg_school_fit",
            ),
            notes="Aggregate model estimating a weak proxy for school mechanisms, not charter label.",
        ),
        ModelSpec(
            name="student_charter_sat_score",
            level="student",
            outcome="sat_score",
            treatment="charter",
            covariates=(
                "student_ses",
                "prior_achievement",
                "motivation",
                "tutoring",
            ),
            notes="Student-level model showing that charter label remains a weak proxy.",
        ),
        ModelSpec(
            name="student_school_factors_sat_score",
            level="student",
            outcome="sat_score",
            treatment="school_factors",
            covariates=(
                "student_ses",
                "prior_achievement",
                "motivation",
                "tutoring",
                "student_school_fit",
            ),
            notes="Student-level model targeting the true school mechanism block.",
        ),
        ModelSpec(
            name="student_school_fit_sat_score",
            level="student",
            outcome="sat_score",
            treatment="student_school_fit",
            covariates=(
                "student_ses",
                "prior_achievement",
                "motivation",
                "tutoring",
                "school_factors",
            ),
            notes="Student-level model targeting heterogeneous student-school fit.",
        ),
    ]


def run_ols(data: pd.DataFrame, spec: ModelSpec) -> dict[str, object]:
    columns = [spec.outcome, spec.treatment, *spec.covariates]
    df = data.loc[:, list(dict.fromkeys(columns))].replace([np.inf, -np.inf], np.nan)
    df = df.dropna().copy()
    x = sm.add_constant(df[[spec.treatment, *spec.covariates]].astype(float), has_constant="add")
    y = df[spec.outcome].astype(float)
    result = sm.OLS(y, x).fit(cov_type="HC3")
    return {
        "model_name": spec.name,
        "level": spec.level,
        "method": "ols_hc3",
        "outcome": spec.outcome,
        "treatment": spec.treatment,
        "n_rows": int(result.nobs),
        "estimate": float(result.params[spec.treatment]),
        "standard_error": float(result.bse[spec.treatment]),
        "p_value": float(result.pvalues[spec.treatment]),
        "r_squared": float(result.rsquared),
        "covariates": ", ".join(spec.covariates),
        "notes": spec.notes,
    }


def true_effect_summary(
    rng: np.random.Generator,
    config: SyntheticConfig,
    students: pd.DataFrame,
    schools: pd.DataFrame,
    aggregates: pd.DataFrame,
) -> dict[str, float]:
    effect = students["school_effect_points"].to_numpy()
    summary = {
        "seed": config.seed,
        "n_schools": int(len(schools)),
        "n_students": int(len(students)),
        "n_sat_takers": int(students["sat_takes_test"].sum()),
        "sat_taker_rate": float(students["sat_takes_test"].mean()),
        "mean_sat_score": float(students["sat_score"].mean()),
        "true_school_factors_coefficient_points": float(0.7 * SAT_POINTS_PER_LATENT_SD),
        "true_student_school_fit_coefficient_points": float(0.5 * SAT_POINTS_PER_LATENT_SD),
        "true_school_effect_mean_points": float(np.mean(effect)),
        "true_school_effect_sd_points": float(np.std(effect)),
        "true_school_effect_p10_points": float(np.quantile(effect, 0.10)),
        "true_school_effect_p50_points": float(np.quantile(effect, 0.50)),
        "true_school_effect_p90_points": float(np.quantile(effect, 0.90)),
        "share_positive_school_effect": float(np.mean(effect > 0)),
        "share_near_zero_school_effect_abs_lt_10": float(np.mean(np.abs(effect) < 10)),
        "corr_charter_school_quality": float(
            np.corrcoef(schools["charter"], schools["school_quality"])[0, 1]
        ),
        "corr_charter_school_factors": float(
            np.corrcoef(schools["charter"], schools["school_factors"])[0, 1]
        ),
        "corr_frpm_proxy_avg_sat": float(
            np.corrcoef(aggregates["frpm_proxy"], aggregates["avg_sat"])[0, 1]
        ),
        "corr_school_quality_proxy_avg_sat": float(
            np.corrcoef(aggregates["school_quality_proxy"], aggregates["avg_sat"])[0, 1]
        ),
    }
    summary.update(counterfactual_summary(rng, students, schools))
    return summary


def write_markdown(results: pd.DataFrame, summary: dict[str, float], path: Path) -> None:
    display = results.copy()
    for column in ("estimate", "standard_error", "p_value", "r_squared"):
        display[column] = display[column].map(
            lambda value: "" if pd.isna(value) else f"{value:.6g}"
        )
    table_columns = display.columns.tolist()
    rows = [
        "| " + " | ".join(table_columns) + " |",
        "| " + " | ".join("---" for _ in table_columns) + " |",
    ]
    for _, row in display.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in table_columns]
        rows.append("| " + " | ".join(values) + " |")

    lines = [
        "# Synthetic School Experiment Results",
        "",
        "Synthetic data with known student-level school mechanisms, then aggregate school-level diagnostics.",
        "",
        "## True Effect Summary",
        "",
        f"- schools: `{summary['n_schools']}`",
        f"- students: `{summary['n_students']}`",
        f"- SAT takers: `{summary['n_sat_takers']}`",
        f"- SAT taker rate: `{summary['sat_taker_rate']:.3f}`",
        f"- mean SAT score among test takers: `{summary['mean_sat_score']:.1f}`",
        f"- true `school_factors` coefficient: `{summary['true_school_factors_coefficient_points']:.2f}` points",
        f"- true `student_school_fit` coefficient: `{summary['true_student_school_fit_coefficient_points']:.2f}` points",
        f"- true school-effect component mean: `{summary['true_school_effect_mean_points']:.2f}` points",
        f"- true school-effect component p10/p50/p90: `{summary['true_school_effect_p10_points']:.2f}`, `{summary['true_school_effect_p50_points']:.2f}`, `{summary['true_school_effect_p90_points']:.2f}` points",
        f"- share positive school effect: `{summary['share_positive_school_effect']:.3f}`",
        f"- share near zero, abs < 10 points: `{summary['share_near_zero_school_effect_abs_lt_10']:.3f}`",
        f"- corr(charter, school_quality): `{summary['corr_charter_school_quality']:.3f}`",
        f"- corr(frpm_proxy, avg_sat): `{summary['corr_frpm_proxy_avg_sat']:.3f}`",
        "",
        "## Model Results",
        "",
        "\n".join(rows),
        "",
        "Read the charter rows as aggregate label diagnostics. The student-level mechanism rows are closer to the synthetic ground truth because they observe variables hidden from the California aggregate dataset.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def save_generated_data(
    students: pd.DataFrame, schools: pd.DataFrame, aggregates: pd.DataFrame
) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    students.to_json(DATA_DIR / "students.jsonl", orient="records", lines=True)
    schools.to_json(DATA_DIR / "schools.jsonl", orient="records", lines=True)
    aggregates.to_json(DATA_DIR / "school_aggregates.jsonl", orient="records", lines=True)


def print_summary(results: pd.DataFrame, summary: dict[str, float]) -> None:
    print("Synthetic school experiment")
    print(f"  schools: {summary['n_schools']:,}")
    print(f"  students: {summary['n_students']:,}")
    print(f"  SAT takers: {summary['n_sat_takers']:,} ({summary['sat_taker_rate']:.3f})")
    print(f"  mean SAT score: {summary['mean_sat_score']:.1f}")
    print()
    print("Known synthetic school-effect component")
    print(f"  mean: {summary['true_school_effect_mean_points']:.2f} points")
    print(
        "  p10/p50/p90: "
        f"{summary['true_school_effect_p10_points']:.2f}, "
        f"{summary['true_school_effect_p50_points']:.2f}, "
        f"{summary['true_school_effect_p90_points']:.2f} points"
    )
    print(f"  positive share: {summary['share_positive_school_effect']:.3f}")
    print(f"  near-zero share, abs < 10: {summary['share_near_zero_school_effect_abs_lt_10']:.3f}")
    print()
    print("Key correlations")
    print(f"  corr(charter, school_quality): {summary['corr_charter_school_quality']:.3f}")
    print(f"  corr(frpm_proxy, avg_sat): {summary['corr_frpm_proxy_avg_sat']:.3f}")
    print(f"  corr(school_quality_proxy, avg_sat): {summary['corr_school_quality_proxy_avg_sat']:.3f}")
    print()
    columns = ["model_name", "level", "treatment", "n_rows", "estimate", "standard_error", "p_value", "r_squared"]
    print(results.loc[:, columns].to_string(index=False, float_format=lambda value: f"{value:.4g}"))
    print()
    print(f"Outputs written to {OUTPUT_DIR}")


def main() -> None:
    config = SyntheticConfig()
    rng = np.random.default_rng(config.seed)
    schools = generate_schools(rng, config)
    students = generate_students(rng, schools, config)
    aggregates = aggregate_schools(students, schools)

    datasets = {"school": aggregates, "student": students.loc[students["sat_takes_test"] == 1].copy()}
    results = pd.DataFrame([run_ols(datasets[spec.level], spec) for spec in model_specs()])
    summary = true_effect_summary(rng, config, students, schools, aggregates)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_DIR / "model_results.csv", index=False)
    (OUTPUT_DIR / "true_effect_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    write_markdown(results, summary, OUTPUT_DIR / "model_results.md")
    if config.save_generated_data:
        save_generated_data(students, schools, aggregates)

    print_summary(results, summary)


if __name__ == "__main__":
    main()
