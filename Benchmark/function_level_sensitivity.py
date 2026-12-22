#!/usr/bin/env python3
"""Function-level sensitivity analysis for the MENA case study.

The primary confirmatory analysis uses 131 function--dimension blocks after
averaging the five BBOB instances. This sensitivity analysis further averages
dimensions within the same named benchmark function, producing 68
function-level blocks: 15 core, 29 CEC 2017, and 24 BBOB functions.
"""

from __future__ import annotations

import itertools
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parent
FULL_PATH = ROOT / "cluster_scores_full_optimizers.csv"
REDUCTION_PATH = ROOT / "cluster_scores_reductions.csv"
FULL_ALGORITHMS = [
    "rs", "ls", "sa", "ts", "ga", "es", "de", "pso", "aco",
    "eda", "cmaes", "gwo", "woa", "hho", "mpa", "sma", "eo", "rime",
]
METAPHOR_ALGORITHMS = ["gwo", "woa", "hho", "mpa", "sma", "eo", "rime"]
VARIANTS = ["full", "no_novel_operator", "generic_phase", "root_mapped"]
VARIANT_SHORT = {
    "no_novel_operator": "N",
    "generic_phase": "G",
    "root_mapped": "R",
}


def holm_adjust(values: list[float]) -> np.ndarray:
    p = np.asarray(values, dtype=float)
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running = 0.0
    for position, index in enumerate(order):
        running = max(running, min(1.0, (len(p) - position) * p[index]))
        adjusted[index] = running
    return adjusted


def add_function_key(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()

    def parse(cluster: str) -> tuple[str, str]:
        if cluster.startswith("bbob|"):
            function = re.sub(r"\|d\d+$", "", cluster)
            return "BBOB", function
        if cluster.startswith("cec2017|"):
            function = re.sub(r"\|d\d+$", "", cluster)
            return "CEC 2017", function
        function = re.sub(r"\|d\d+$", "", cluster)
        return "Core", function

    parsed = out["cluster"].map(parse)
    out["family"] = [item[0] for item in parsed]
    out["function"] = [item[1] for item in parsed]
    return out


def bootstrap_mean_ci(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    indices = rng.integers(0, len(values), size=(20_000, len(values)))
    means = values[indices].mean(axis=1)
    return tuple(np.quantile(means, [0.025, 0.975]))


def analyze_full() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    scores = add_function_key(pd.read_csv(FULL_PATH))
    function_scores = (
        scores.groupby(["family", "function", "algorithm"], as_index=False)[
            "cluster_mean_task_rank"
        ]
        .mean()
        .rename(columns={"cluster_mean_task_rank": "function_mean_rank"})
    )
    matrix = function_scores.pivot(
        index=["family", "function"], columns="algorithm", values="function_mean_rank"
    )[FULL_ALGORITHMS]
    if matrix.shape != (68, 18) or matrix.isna().any().any():
        raise RuntimeError(f"Unexpected full-method function matrix: {matrix.shape}")

    statistic, p_value = stats.friedmanchisquare(
        *[matrix[column].to_numpy() for column in matrix.columns]
    )
    omnibus = pd.DataFrame(
        [{
            "scope": "Function-level",
            "blocks": len(matrix),
            "algorithms": len(matrix.columns),
            "friedman_chi2": statistic,
            "kendall_w": statistic / (len(matrix) * (len(matrix.columns) - 1)),
            "p_value": p_value,
        }]
    )

    rows = []
    for left, right in itertools.combinations(matrix.columns, 2):
        diff = matrix[left].to_numpy() - matrix[right].to_numpy()
        if np.allclose(diff, 0):
            test_statistic, pair_p = 0.0, 1.0
        else:
            test_statistic, pair_p = stats.wilcoxon(
                diff, zero_method="wilcox", alternative="two-sided", method="auto"
            )
        rows.append(
            {
                "algorithm_a": left,
                "algorithm_b": right,
                "mean_function_rank_difference_a_minus_b": float(np.mean(diff)),
                "wilcoxon_statistic": test_statistic,
                "p_value": pair_p,
            }
        )
    pairwise = pd.DataFrame(rows)
    pairwise["holm_p"] = holm_adjust(pairwise["p_value"].tolist())
    pairwise["holm_significant"] = pairwise["holm_p"] < 0.05
    return omnibus, pairwise, function_scores


def analyze_reductions() -> tuple[pd.DataFrame, pd.DataFrame]:
    scores = add_function_key(pd.read_csv(REDUCTION_PATH))
    function_scores = (
        scores.groupby(
            ["family", "function", "algorithm", "variant"], as_index=False
        )["cluster_mean_variant_rank"]
        .mean()
        .rename(columns={"cluster_mean_variant_rank": "function_mean_variant_rank"})
    )
    rng = np.random.default_rng(20260723)
    rows = []
    informative_rows = []
    informative_p = []

    for algorithm in METAPHOR_ALGORITHMS:
        matrix = function_scores.loc[
            function_scores["algorithm"].eq(algorithm)
        ].pivot(
            index=["family", "function"],
            columns="variant",
            values="function_mean_variant_rank",
        )[VARIANTS]
        if matrix.shape != (68, 4) or matrix.isna().any().any():
            raise RuntimeError(
                f"Unexpected reduction function matrix for {algorithm}: {matrix.shape}"
            )
        for variant in VARIANTS[1:]:
            diff = matrix[variant].to_numpy() - matrix["full"].to_numpy()
            low, high = bootstrap_mean_ci(diff, rng)
            informative = not (algorithm == "mpa" and variant == "generic_phase")
            if informative and not np.allclose(diff, 0):
                test_statistic, p_value = stats.wilcoxon(
                    diff, zero_method="wilcox", alternative="two-sided", method="auto"
                )
            elif informative:
                test_statistic, p_value = 0.0, 1.0
            else:
                test_statistic, p_value = np.nan, np.nan
            rows.append(
                {
                    "algorithm": algorithm,
                    "variant": VARIANT_SHORT[variant],
                    "informative_control": informative,
                    "mean_function_rank_shift_variant_minus_full": float(np.mean(diff)),
                    "bootstrap_95_ci_low": low,
                    "bootstrap_95_ci_high": high,
                    "full_better_functions_pct": 100.0 * np.mean(diff > 0),
                    "tied_functions_pct": 100.0 * np.mean(np.isclose(diff, 0)),
                    "full_worse_functions_pct": 100.0 * np.mean(diff < 0),
                    "wilcoxon_statistic": test_statistic,
                    "p_value": p_value,
                }
            )
            if informative:
                informative_rows.append(len(rows) - 1)
                informative_p.append(p_value)

    result = pd.DataFrame(rows)
    result["holm_p"] = np.nan
    result["holm_significant"] = False
    for row_index, adjusted in zip(informative_rows, holm_adjust(informative_p)):
        result.loc[row_index, "holm_p"] = adjusted
        result.loc[row_index, "holm_significant"] = adjusted < 0.05
    return result, function_scores


def main() -> None:
    omnibus, pairwise, full_scores = analyze_full()
    reductions, reduction_scores = analyze_reductions()
    omnibus.to_csv(ROOT / "function_level_friedman.csv", index=False)
    pairwise.to_csv(ROOT / "function_level_pairwise.csv", index=False)
    reductions.to_csv(ROOT / "function_level_reduction_sensitivity.csv", index=False)
    full_scores.to_csv(ROOT / "function_scores_full_optimizers.csv", index=False)
    reduction_scores.to_csv(ROOT / "function_scores_reductions.csv", index=False)
    print(omnibus.to_string(index=False))
    print(reductions.to_string(index=False))


if __name__ == "__main__":
    main()
