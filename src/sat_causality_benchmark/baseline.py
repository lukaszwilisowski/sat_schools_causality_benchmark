from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from textwrap import indent
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=SyntaxWarning)

from dowhy import CausalModel


DATA_DIR = Path("data/california_schools")


@dataclass(frozen=True)
class ModelSpec:
    name: str
    dataset: str
    treatment: str
    outcome: str
    graph: str
    required_columns: tuple[str, ...]
    estimator: str = "backdoor.linear_regression"


def load_sat_school_data(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    raw = pd.read_json(data_dir / "satscores.jsonl", lines=True, dtype={"cds": str})
    numeric_columns = [
        "enroll12",
        "NumTstTakr",
        "AvgScrRead",
        "AvgScrMath",
        "AvgScrWrite",
        "NumGE1500",
    ]
    for column in numeric_columns:
        raw[column] = pd.to_numeric(raw[column], errors="coerce")

    schools = raw.loc[raw["rtype"] == "S"].copy()
    schools = schools.dropna(
        subset=[
            "enroll12",
            "NumTstTakr",
            "AvgScrRead",
            "AvgScrMath",
            "AvgScrWrite",
            "NumGE1500",
        ]
    )
    schools = schools.loc[
        (schools["enroll12"] > 0) & (schools["NumTstTakr"] > 0)
    ].copy()

    schools["sat_total"] = (
        schools["AvgScrRead"] + schools["AvgScrMath"] + schools["AvgScrWrite"]
    )
    schools["test_taker_rate"] = schools["NumTstTakr"] / schools["enroll12"]
    schools["ge1500_share"] = schools["NumGE1500"] / schools["NumTstTakr"]
    schools["large_school"] = (
        schools["enroll12"] >= schools["enroll12"].median()
    ).astype(int)
    schools["high_participation"] = (
        schools["test_taker_rate"] >= schools["test_taker_rate"].median()
    ).astype(int)
    schools["high_ge1500_share"] = (
        schools["ge1500_share"] >= schools["ge1500_share"].median()
    ).astype(int)

    return schools


def load_joined_school_data(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    schools = pd.read_json(
        data_dir / "schools.jsonl", lines=True, dtype={"CDSCode": str}
    )
    satscores = pd.read_json(
        data_dir / "satscores.jsonl", lines=True, dtype={"cds": str}
    )
    frpm = pd.read_json(data_dir / "frpm.jsonl", lines=True, dtype={"CDSCode": str})

    sat_schools = satscores.loc[satscores["rtype"] == "S"].copy()
    sat_schools["CDSCode"] = sat_schools["cds"].astype(str).str.zfill(14)

    joined = (
        schools.merge(sat_schools, on="CDSCode", how="inner")
        .merge(frpm, on="CDSCode", how="inner", suffixes=("_school", "_frpm"))
        .copy()
    )

    source_columns = {
        "Charter": "charter",
        "AvgScrMath": "math_sat",
        "AvgScrRead": "reading_sat",
        "AvgScrWrite": "writing_sat",
        "Percent (%) Eligible FRPM (K-12)": "pct_frpm",
        "Enrollment (K-12)": "k12_enrollment",
        "enroll12": "grade12_enrollment",
        "NumTstTakr": "sat_test_takers",
    }
    for source, target in source_columns.items():
        joined[target] = pd.to_numeric(joined[source], errors="coerce")

    joined = joined.dropna(subset=list(source_columns.values()))
    joined = joined.loc[
        (joined["grade12_enrollment"] > 0)
        & (joined["sat_test_takers"] > 0)
        & joined["charter"].isin([0, 1])
    ].copy()

    joined["charter"] = joined["charter"].astype(int)
    joined["sat_total"] = (
        joined["reading_sat"] + joined["math_sat"] + joined["writing_sat"]
    )
    joined["test_taker_rate"] = (
        joined["sat_test_takers"] / joined["grade12_enrollment"]
    )

    return joined


def model_specs() -> list[ModelSpec]:
    return [
        ModelSpec(
            name="three_node_size_participation_score",
            dataset="sat_schools",
            treatment="large_school",
            outcome="sat_total",
            required_columns=(
                "large_school",
                "test_taker_rate",
                "sat_total",
            ),
            graph="""
            digraph {
                large_school -> test_taker_rate;
                test_taker_rate -> sat_total;
                large_school -> sat_total;
            }
            """,
        ),
        ModelSpec(
            name="participation_with_size_backdoor",
            dataset="sat_schools",
            treatment="high_participation",
            outcome="sat_total",
            required_columns=(
                "large_school",
                "high_participation",
                "sat_total",
            ),
            graph="""
            digraph {
                large_school -> high_participation;
                large_school -> sat_total;
                high_participation -> sat_total;
            }
            """,
        ),
        ModelSpec(
            name="ge1500_share_with_participation_backdoor",
            dataset="sat_schools",
            treatment="high_participation",
            outcome="high_ge1500_share",
            required_columns=(
                "large_school",
                "high_participation",
                "high_ge1500_share",
            ),
            graph="""
            digraph {
                large_school -> high_participation;
                large_school -> high_ge1500_share;
                high_participation -> high_ge1500_share;
            }
            """,
        ),
        ModelSpec(
            name="charter_frpm_enrollment_math_sat",
            dataset="joined_schools",
            treatment="charter",
            outcome="math_sat",
            required_columns=(
                "charter",
                "math_sat",
                "pct_frpm",
                "k12_enrollment",
            ),
            graph="""
            digraph {
                charter -> math_sat;
                pct_frpm -> charter;
                pct_frpm -> math_sat;
                k12_enrollment -> charter;
                k12_enrollment -> math_sat;
            }
            """,
        ),
    ]


def print_sat_dataset_summary(data: pd.DataFrame) -> None:
    print("SAT score dataset used for simple DoWhy baselines")
    print(f"  rows: {len(data):,} school-level records with complete SAT scores")
    print(f"  median enroll12: {data['enroll12'].median():.0f}")
    print(f"  median test_taker_rate: {data['test_taker_rate'].median():.3f}")
    print(f"  mean sat_total: {data['sat_total'].mean():.1f}")
    print(f"  sat_total std: {data['sat_total'].std():.1f}")
    print()


def print_joined_dataset_summary(data: pd.DataFrame) -> None:
    print("Joined schools/SAT/FRPM dataset used for adjusted charter baseline")
    print(f"  rows: {len(data):,} joined school-level records")
    print(f"  charter rows: {int(data['charter'].sum()):,}")
    print(f"  non-charter rows: {int((data['charter'] == 0).sum()):,}")
    print(f"  mean math_sat: {data['math_sat'].mean():.1f}")
    print(f"  mean pct_frpm: {data['pct_frpm'].mean():.3f}")
    print(f"  median k12_enrollment: {data['k12_enrollment'].median():.0f}")
    print()


def run_model(data: pd.DataFrame, spec: ModelSpec) -> None:
    columns = sorted(set(spec.required_columns))
    model_data = data.loc[:, columns].replace([np.inf, -np.inf], np.nan).dropna()

    print("=" * 80)
    print(spec.name)
    print(f"  treatment: {spec.treatment}")
    print(f"  outcome: {spec.outcome}")
    print("  graph:")
    print(indent(spec.graph.strip(), "    "))

    model = CausalModel(
        data=model_data,
        treatment=spec.treatment,
        outcome=spec.outcome,
        graph=spec.graph,
    )
    identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)
    estimate = model.estimate_effect(
        identified_estimand,
        method_name=spec.estimator,
        test_significance=True,
    )

    print("  identified estimand:")
    print(indent(str(identified_estimand), "    "))
    print(f"  estimated effect: {float(estimate.value):.6f}")

    for refuter_name, kwargs in [
        ("random_common_cause", {"random_seed": 7}),
        ("data_subset_refuter", {"subset_fraction": 0.8, "random_seed": 7}),
    ]:
        try:
            refutation = model.refute_estimate(
                identified_estimand,
                estimate,
                method_name=refuter_name,
                **kwargs,
            )
        except Exception as exc:  # pragma: no cover - diagnostic script
            print(f"  refuter {refuter_name}: failed with {type(exc).__name__}: {exc}")
        else:
            print(f"  refuter {refuter_name}:")
            print(indent(str(refutation), "    "))
    print()


def main() -> None:
    datasets = {
        "sat_schools": load_sat_school_data(),
        "joined_schools": load_joined_school_data(),
    }
    print_sat_dataset_summary(datasets["sat_schools"])
    print_joined_dataset_summary(datasets["joined_schools"])
    for spec in model_specs():
        run_model(datasets[spec.dataset], spec)


if __name__ == "__main__":
    main()
