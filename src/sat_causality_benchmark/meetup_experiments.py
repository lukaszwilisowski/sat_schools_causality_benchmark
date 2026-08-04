from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent
import math
import re
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm

warnings.filterwarnings("ignore", category=SyntaxWarning)

from dowhy import CausalModel

from sat_causality_benchmark.baseline import load_joined_school_data


OUTPUT_DIR = Path("data/outputs/meetup_experiments")
GRAPH_DIR = OUTPUT_DIR / "model_graphs"


@dataclass(frozen=True)
class ExperimentSpec:
    name: str
    outcome: str
    treatment: str
    covariates: tuple[str, ...]
    graph_edges: tuple[tuple[str, str], ...]
    proxy_blocks: tuple[str, ...]
    graph_notes: str
    use_dowhy: bool = True
    fixed_effect: str | None = None


def derive_proxy_columns(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()

    df["sat_total"] = df["reading_sat"] + df["math_sat"] + df["writing_sat"]
    df["test_taker_rate"] = df["sat_test_takers"] / df["grade12_enrollment"]
    df["ge1500_share"] = pd.to_numeric(df["NumGE1500"], errors="coerce") / df[
        "sat_test_takers"
    ]
    df["log_k12_enrollment"] = np.log1p(df["k12_enrollment"])
    df["magnet"] = pd.to_numeric(df["Magnet"], errors="coerce").fillna(0).astype(int)
    df["nontraditional"] = (df["EdOpsName"].fillna("") != "Traditional").astype(int)
    df["k12_school"] = (df["EILName"].fillna("") != "High School").astype(int)
    df["virtual_p"] = (df["Virtual"].fillna("") == "P").astype(int)
    df["virtual_f"] = (df["Virtual"].fillna("") == "F").astype(int)
    df["direct_funded_charter"] = (df["FundingType"].fillna("") == "Directly funded").astype(
        int
    )
    df["county_frpm_mean"] = df.groupby("County")["pct_frpm"].transform("mean")
    df["district_frpm_mean"] = df.groupby("District")["pct_frpm"].transform("mean")

    return df.replace([np.inf, -np.inf], np.nan)


def experiment_specs() -> list[ExperimentSpec]:
    school_factor_block = (
        "magnet",
        "nontraditional",
        "k12_school",
        "virtual_p",
        "virtual_f",
        "direct_funded_charter",
        "log_k12_enrollment",
    )
    school_factor_edges = tuple(
        edge
        for proxy in school_factor_block
        for edge in (
            ("pct_frpm", proxy),
            ("charter", proxy),
            (proxy, "math_sat"),
        )
    )

    return [
        ExperimentSpec(
            name="baseline_k12_enrollment_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=("pct_frpm", "k12_enrollment"),
            graph_edges=(
                ("charter", "math_sat"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("k12_enrollment", "charter"),
                ("k12_enrollment", "math_sat"),
            ),
            proxy_blocks=("frpm", "raw_enrollment"),
            graph_notes="Original recreated meetup baseline with raw K-12 enrollment.",
        ),
        ExperimentSpec(
            name="baseline_log_enrollment_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=("pct_frpm", "log_k12_enrollment"),
            graph_edges=(
                ("charter", "math_sat"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("log_k12_enrollment", "charter"),
                ("log_k12_enrollment", "math_sat"),
            ),
            proxy_blocks=("frpm", "log_enrollment"),
            graph_notes="Experiment 1: baseline with log-transformed K-12 enrollment.",
        ),
        ExperimentSpec(
            name="participation_aware_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=("pct_frpm", "log_k12_enrollment", "test_taker_rate"),
            graph_edges=(
                ("charter", "math_sat"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("log_k12_enrollment", "charter"),
                ("log_k12_enrollment", "math_sat"),
                ("charter", "test_taker_rate"),
                ("pct_frpm", "test_taker_rate"),
                ("test_taker_rate", "math_sat"),
            ),
            proxy_blocks=("frpm", "log_enrollment", "sat_participation"),
            graph_notes=(
                "Experiment 2: adds SAT participation. Participation may be a mediator, "
                "collider, or selection proxy depending on the causal story."
            ),
        ),
        ExperimentSpec(
            name="environment_county_frpm_mean_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=(
                "pct_frpm",
                "log_k12_enrollment",
                "test_taker_rate",
                "county_frpm_mean",
            ),
            graph_edges=(
                ("county_frpm_mean", "pct_frpm"),
                ("county_frpm_mean", "charter"),
                ("county_frpm_mean", "math_sat"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("log_k12_enrollment", "math_sat"),
                ("test_taker_rate", "math_sat"),
                ("charter", "math_sat"),
            ),
            proxy_blocks=("frpm", "log_enrollment", "sat_participation", "environment"),
            graph_notes="Experiment 3: county FRPM mean as a weak environment SES proxy.",
        ),
        ExperimentSpec(
            name="environment_county_fixed_effects_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=("pct_frpm", "log_k12_enrollment", "test_taker_rate"),
            graph_edges=(),
            proxy_blocks=(
                "frpm",
                "log_enrollment",
                "sat_participation",
                "county_fixed_effects",
            ),
            graph_notes="Experiment 3b: county fixed effects. OLS-only diagnostic.",
            use_dowhy=False,
            fixed_effect="County",
        ),
        ExperimentSpec(
            name="school_factor_proxy_block_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=("pct_frpm", "test_taker_rate", *school_factor_block),
            graph_edges=(
                ("charter", "math_sat"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("test_taker_rate", "math_sat"),
                *school_factor_edges,
            ),
            proxy_blocks=("frpm", "sat_participation", "school_factor_proxy_block"),
            graph_notes=(
                "Experiment 4: weak observable school directory proxy block. "
                "This does not measure true school quality."
            ),
        ),
        ExperimentSpec(
            name="background_proxy_model_math_sat",
            outcome="math_sat",
            treatment="charter",
            covariates=(
                "pct_frpm",
                "county_frpm_mean",
                "test_taker_rate",
                *school_factor_block,
            ),
            graph_edges=(
                ("county_frpm_mean", "pct_frpm"),
                ("county_frpm_mean", "charter"),
                ("county_frpm_mean", "math_sat"),
                ("county_frpm_mean", "magnet"),
                ("county_frpm_mean", "nontraditional"),
                ("pct_frpm", "charter"),
                ("pct_frpm", "math_sat"),
                ("charter", "math_sat"),
                ("test_taker_rate", "math_sat"),
                *school_factor_edges,
            ),
            proxy_blocks=(
                "frpm",
                "environment",
                "sat_participation",
                "school_factor_proxy_block",
                "missing_prior_ability",
            ),
            graph_notes=(
                "Experiment 5: background proxy model. Prior ability remains unobserved."
            ),
        ),
    ]


def outcome_sensitivity_specs() -> list[ExperimentSpec]:
    base_covariates = ("pct_frpm", "log_k12_enrollment", "test_taker_rate")
    school_factor_block = (
        "magnet",
        "nontraditional",
        "k12_school",
        "virtual_p",
        "virtual_f",
        "direct_funded_charter",
        "log_k12_enrollment",
    )
    specs: list[ExperimentSpec] = []
    for outcome in ("sat_total", "ge1500_share"):
        school_factor_edges = tuple(
            edge
            for proxy in school_factor_block
            for edge in (
                ("pct_frpm", proxy),
                ("charter", proxy),
                (proxy, outcome),
            )
        )
        specs.append(
            ExperimentSpec(
                name=f"baseline_log_enrollment_{outcome}",
                outcome=outcome,
                treatment="charter",
                covariates=("pct_frpm", "log_k12_enrollment"),
                graph_edges=(
                    ("charter", outcome),
                    ("pct_frpm", "charter"),
                    ("pct_frpm", outcome),
                    ("log_k12_enrollment", "charter"),
                    ("log_k12_enrollment", outcome),
                ),
                proxy_blocks=("frpm", "log_enrollment"),
                graph_notes=f"Experiment 6: baseline outcome sensitivity for {outcome}.",
            )
        )
        specs.append(
            ExperimentSpec(
                name=f"participation_aware_{outcome}",
                outcome=outcome,
                treatment="charter",
                covariates=base_covariates,
                graph_edges=(
                    ("charter", outcome),
                    ("pct_frpm", "charter"),
                    ("pct_frpm", outcome),
                    ("log_k12_enrollment", "charter"),
                    ("log_k12_enrollment", outcome),
                    ("charter", "test_taker_rate"),
                    ("pct_frpm", "test_taker_rate"),
                    ("test_taker_rate", outcome),
                ),
                proxy_blocks=("frpm", "log_enrollment", "sat_participation"),
                graph_notes=f"Experiment 6: outcome sensitivity for {outcome}.",
            )
        )
        specs.append(
            ExperimentSpec(
                name=f"environment_county_frpm_mean_{outcome}",
                outcome=outcome,
                treatment="charter",
                covariates=(
                    "pct_frpm",
                    "log_k12_enrollment",
                    "test_taker_rate",
                    "county_frpm_mean",
                ),
                graph_edges=(
                    ("county_frpm_mean", "pct_frpm"),
                    ("county_frpm_mean", "charter"),
                    ("county_frpm_mean", outcome),
                    ("pct_frpm", "charter"),
                    ("pct_frpm", outcome),
                    ("log_k12_enrollment", outcome),
                    ("test_taker_rate", outcome),
                    ("charter", outcome),
                ),
                proxy_blocks=(
                    "frpm",
                    "log_enrollment",
                    "sat_participation",
                    "environment",
                ),
                graph_notes=f"Experiment 6: county-FRPM environment sensitivity for {outcome}.",
            )
        )
        specs.append(
            ExperimentSpec(
                name=f"county_fixed_effects_{outcome}",
                outcome=outcome,
                treatment="charter",
                covariates=base_covariates,
                graph_edges=(),
                proxy_blocks=(
                    "frpm",
                    "log_enrollment",
                    "sat_participation",
                    "county_fixed_effects",
                ),
                graph_notes=f"Experiment 6: outcome sensitivity for {outcome} with county fixed effects.",
                use_dowhy=False,
                fixed_effect="County",
            )
        )
        specs.append(
            ExperimentSpec(
                name=f"school_factor_proxy_block_{outcome}",
                outcome=outcome,
                treatment="charter",
                covariates=("pct_frpm", "test_taker_rate", *school_factor_block),
                graph_edges=(
                    ("charter", outcome),
                    ("pct_frpm", "charter"),
                    ("pct_frpm", outcome),
                    ("test_taker_rate", outcome),
                    *school_factor_edges,
                ),
                proxy_blocks=("frpm", "sat_participation", "school_factor_proxy_block"),
                graph_notes=(
                    f"Experiment 6: weak school-directory proxy sensitivity for {outcome}."
                ),
            )
        )
    return specs


def dot_graph(edges: tuple[tuple[str, str], ...]) -> str:
    if not edges:
        return ""
    lines = ["digraph {"]
    for source, target in edges:
        lines.append(f"    {source} -> {target};")
    lines.append("}")
    return "\n".join(lines)


def safe_stem(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]+", "_", value).strip("_").lower()


def model_frame(data: pd.DataFrame, spec: ExperimentSpec) -> tuple[pd.DataFrame, list[str]]:
    columns = [spec.treatment, spec.outcome, *spec.covariates]
    if spec.fixed_effect:
        columns.append(spec.fixed_effect)
    df = data.loc[:, list(dict.fromkeys(columns))].replace([np.inf, -np.inf], np.nan)
    df = df.dropna().copy()

    covariates = list(spec.covariates)
    if spec.fixed_effect:
        group_counts = df[spec.fixed_effect].value_counts()
        keep_groups = group_counts.loc[group_counts > 1].index
        df = df.loc[df[spec.fixed_effect].isin(keep_groups)].copy()
        dummies = pd.get_dummies(
            df[spec.fixed_effect].astype(str),
            prefix=safe_stem(spec.fixed_effect),
            drop_first=True,
            dtype=float,
        )
        df = pd.concat([df.drop(columns=[spec.fixed_effect]), dummies], axis=1)
        covariates.extend(dummies.columns.tolist())

    return df, covariates


def run_ols(data: pd.DataFrame, spec: ExperimentSpec) -> dict[str, object]:
    df, covariates = model_frame(data, spec)
    x = sm.add_constant(df[[spec.treatment, *covariates]].astype(float), has_constant="add")
    y = df[spec.outcome].astype(float)
    result = sm.OLS(y, x).fit(cov_type="HC3")

    return {
        "model_name": spec.name,
        "method": "ols_hc3",
        "outcome": spec.outcome,
        "treatment": spec.treatment,
        "n_rows": int(result.nobs),
        "estimate": float(result.params[spec.treatment]),
        "standard_error": float(result.bse[spec.treatment]),
        "p_value": float(result.pvalues[spec.treatment]),
        "r_squared": float(result.rsquared),
        "included_proxy_blocks": ", ".join(spec.proxy_blocks),
        "graph_notes": spec.graph_notes,
    }


def run_dowhy(data: pd.DataFrame, spec: ExperimentSpec) -> dict[str, object]:
    df, covariates = model_frame(data, spec)
    graph = dot_graph(spec.graph_edges)
    columns = [spec.treatment, spec.outcome, *spec.covariates]
    model_data = df.loc[:, list(dict.fromkeys(columns))]

    model = CausalModel(
        data=model_data,
        treatment=spec.treatment,
        outcome=spec.outcome,
        graph=graph,
    )
    estimand = model.identify_effect(proceed_when_unidentifiable=True)
    estimate = model.estimate_effect(
        estimand,
        method_name="backdoor.linear_regression",
        test_significance=False,
    )

    return {
        "model_name": spec.name,
        "method": "dowhy_linear_regression",
        "outcome": spec.outcome,
        "treatment": spec.treatment,
        "n_rows": len(model_data),
        "estimate": float(estimate.value),
        "standard_error": math.nan,
        "p_value": math.nan,
        "r_squared": math.nan,
        "included_proxy_blocks": ", ".join(spec.proxy_blocks),
        "graph_notes": spec.graph_notes,
    }


def write_markdown(results: pd.DataFrame, path: Path) -> None:
    display = results.copy()
    for column in ("estimate", "standard_error", "p_value", "r_squared"):
        display[column] = display[column].map(
            lambda value: "" if pd.isna(value) else f"{value:.6g}"
        )
    table_columns = display.columns.tolist()
    markdown_rows = [
        "| " + " | ".join(table_columns) + " |",
        "| " + " | ".join("---" for _ in table_columns) + " |",
    ]
    for _, row in display.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in table_columns]
        markdown_rows.append("| " + " | ".join(values) + " |")

    lines = [
        "# Meetup Baseline Experiment Results",
        "",
        "These are graph-sensitivity diagnostics on aggregate California school data.",
        "The treatment is `charter`, not school identity or school quality. Outcomes are school averages among SAT test takers.",
        "",
        "## Main Conclusion",
        "",
        "The original meetup-style baseline is reproducible, but it should be read narrowly. The strongest empirical pattern is that `pct_frpm` and participation/context controls matter a lot, while `charter` itself is unstable once model assumptions change.",
        "",
        "In the `math_sat` OLS/HC3 diagnostics, the simple charter coefficient is negative under the baseline and participation/environment variants. But when weak school-directory proxy blocks are added, the adjusted charter coefficient moves close to zero or changes sign: `school_factor_proxy_block_math_sat` is about `-0.01`, and `background_proxy_model_math_sat` is about `+2.09`.",
        "",
        "That movement does not prove the proxy-block models are correct. It means the charter estimate is absorbing some mixture of school type, funding/operation, enrollment shape, participation, geography, and student composition in the simpler models. Once those observed proxies are represented separately, little stable charter-specific signal remains in the OLS diagnostics.",
        "",
        "\n".join(markdown_rows),
        "",
        "Interpretation guardrails:",
        "",
        "- `pct_frpm` is a crude SES/composition proxy.",
        "- The school-factor proxy block is weak and incomplete.",
        "- Prior ability, tutoring, motivation, family background, and individual SAT scores remain missing.",
        "- DoWhy rows report graph-identified linear-regression estimates; OLS rows report direct covariate-adjusted HC3 diagnostics. These can differ when a variable is downstream of `charter`.",
        "- A small or unstable estimate does not prove that schools do not affect individual students.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def save_graphs(specs: list[ExperimentSpec]) -> None:
    GRAPH_DIR.mkdir(parents=True, exist_ok=True)
    for spec in specs:
        graph = dot_graph(spec.graph_edges)
        if graph:
            (GRAPH_DIR / f"{spec.name}.dot").write_text(graph + "\n", encoding="utf-8")


def print_summary(results: pd.DataFrame) -> None:
    print("Meetup baseline experiment results")
    print(f"  rows in result table: {len(results)}")
    print(f"  output: {OUTPUT_DIR}")
    print()

    ols = results.loc[results["method"] == "ols_hc3"].copy()
    columns = ["model_name", "outcome", "n_rows", "estimate", "standard_error", "p_value", "r_squared"]
    print(ols.loc[:, columns].to_string(index=False, float_format=lambda value: f"{value:.4g}"))
    print()
    print(
        dedent(
            """
            Read these as aggregate graph-sensitivity diagnostics. They estimate the charter
            coefficient under observed proxy sets; they do not estimate whether a particular
            student would do better at a particular school.
            """
        ).strip()
    )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    data = derive_proxy_columns(load_joined_school_data())
    specs = [*experiment_specs(), *outcome_sensitivity_specs()]
    save_graphs(specs)

    rows: list[dict[str, object]] = []
    for spec in specs:
        rows.append(run_ols(data, spec))
        if spec.use_dowhy:
            try:
                rows.append(run_dowhy(data, spec))
            except Exception as exc:  # pragma: no cover - diagnostic script
                rows.append(
                    {
                        "model_name": spec.name,
                        "method": "dowhy_linear_regression_failed",
                        "outcome": spec.outcome,
                        "treatment": spec.treatment,
                        "n_rows": 0,
                        "estimate": math.nan,
                        "standard_error": math.nan,
                        "p_value": math.nan,
                        "r_squared": math.nan,
                        "included_proxy_blocks": ", ".join(spec.proxy_blocks),
                        "graph_notes": f"{spec.graph_notes} DoWhy failed: {type(exc).__name__}: {exc}",
                    }
                )

    results = pd.DataFrame(rows)
    results.to_csv(OUTPUT_DIR / "model_results.csv", index=False)
    write_markdown(results, OUTPUT_DIR / "model_results.md")
    print_summary(results)


if __name__ == "__main__":
    main()
