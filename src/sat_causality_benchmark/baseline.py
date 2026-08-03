from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from textwrap import indent
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"dowhy\..*")

from dowhy import CausalModel


DATA_PATH = Path("SAT Report 2015-2016.csv")


@dataclass(frozen=True)
class ModelSpec:
    name: str
    treatment: str
    outcome: str
    graph: str
    estimator: str = "backdoor.linear_regression"


def load_school_data(path: Path = DATA_PATH) -> pd.DataFrame:
    raw = pd.read_csv(path)
    numeric_columns = [
        "enroll12",
        "NumTstTakr",
        "AvgScrRead",
        "AvgScrMath",
        "AvgScrWrit",
        "NumGE1500",
        "PctGE1500",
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
            "AvgScrWrit",
            "PctGE1500",
        ]
    )
    schools = schools.loc[schools["enroll12"] > 0].copy()

    schools["sat_total"] = (
        schools["AvgScrRead"] + schools["AvgScrMath"] + schools["AvgScrWrit"]
    )
    schools["test_taker_rate"] = schools["NumTstTakr"] / schools["enroll12"]
    schools["large_school"] = (
        schools["enroll12"] >= schools["enroll12"].median()
    ).astype(int)
    schools["high_participation"] = (
        schools["test_taker_rate"] >= schools["test_taker_rate"].median()
    ).astype(int)
    schools["high_ge1500_share"] = (
        schools["PctGE1500"] >= schools["PctGE1500"].median()
    ).astype(int)

    return schools


def model_specs() -> list[ModelSpec]:
    return [
        ModelSpec(
            name="three_node_size_participation_score",
            treatment="large_school",
            outcome="sat_total",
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
            treatment="high_participation",
            outcome="sat_total",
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
            treatment="high_participation",
            outcome="high_ge1500_share",
            graph="""
            digraph {
                large_school -> high_participation;
                large_school -> high_ge1500_share;
                high_participation -> high_ge1500_share;
            }
            """,
        ),
    ]


def print_dataset_summary(data: pd.DataFrame) -> None:
    print("Dataset used for DoWhy baselines")
    print(f"  rows: {len(data):,} school-level records with complete SAT scores")
    print(f"  median enroll12: {data['enroll12'].median():.0f}")
    print(f"  median test_taker_rate: {data['test_taker_rate'].median():.3f}")
    print(f"  mean sat_total: {data['sat_total'].mean():.1f}")
    print(f"  sat_total std: {data['sat_total'].std():.1f}")
    print()


def run_model(data: pd.DataFrame, spec: ModelSpec) -> None:
    columns = sorted(
        {
            spec.treatment,
            spec.outcome,
            "large_school",
            "test_taker_rate",
            "high_participation",
            "high_ge1500_share",
            "sat_total",
        }
    )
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
    data = load_school_data()
    print_dataset_summary(data)
    for spec in model_specs():
        run_model(data, spec)


if __name__ == "__main__":
    main()
