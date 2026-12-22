#!/usr/bin/env python3
"""Cluster-sensitive reanalysis for the MENA mechanism-reduction study.

The archived experiment treats each BBOB function-instance-dimension
combination as a descriptive task.  This script retains those 323 tasks for
descriptive summaries but uses 131 inferential blocks by averaging the five
BBOB instance ranks within each function-dimension pair.

The analysis is deliberately rank based.  Within-task ranks are invariant to
the BBOB instance-specific objective offset correction, while avoiding direct
aggregation of heterogeneous objective scales.
"""

from __future__ import annotations

import itertools
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


SCRIPT_DIR = Path(__file__).resolve().parent
OUTDIR = SCRIPT_DIR

FULL_ALGORITHMS = [
    "rs",
    "ls",
    "sa",
    "ts",
    "ga",
    "es",
    "de",
    "pso",
    "aco",
    "eda",
    "cmaes",
    "gwo",
    "woa",
    "hho",
    "mpa",
    "sma",
    "eo",
    "rime",
]
METAPHOR_ALGORITHMS = ["gwo", "woa", "hho", "mpa", "sma", "eo", "rime"]
VARIANTS = ["full", "no_novel_operator", "generic_phase", "root_mapped"]
VARIANT_SHORT = {
    "no_novel_operator": "N",
    "generic_phase": "G",
    "root_mapped": "R",
}


def read_member(zip_path: Path, member: str) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as stream:
            return pd.read_csv(stream)


def load_runs():
    data = read_member(SCRIPT_DIR / 'runs.zip','MENA_original_377910_valid_runs.csv')
    ok = data["status"].eq("ok") & np.isfinite(data["best_f"])
    data = data.loc[ok].copy()

    # These are exactly the two post-execution invalidity exclusions reported
    # in the manuscript (39 settings x 30 runs x 2 tasks = 2,340 records).
    invalid_cec = (
        data["benchmark_family"].eq("cec2017")
        & data["dim"].eq(10)
        & data["problem"].isin(["cec2017_f17", "cec2017_f29"])
    )
    data = data.loc[~invalid_cec].copy()

    if len(data) != 377_910:
        raise RuntimeError(f"Expected 377,910 valid records, found {len(data):,}.")
    return data


def task_key_columns() -> list[str]:
    return ["benchmark_family", "problem", "dim"]


def attach_layer_and_cluster(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()

    def layer(row: pd.Series) -> str:
        family = row["benchmark_family"]
        if family == "bbob":
            return f"BBOB-{int(row['dim'])}D"
        if family == "cec2017":
            return "CEC 2017"
        return "Core"

    def cluster(row: pd.Series) -> str:
        family = row["benchmark_family"]
        if family != "bbob":
            return f"{family}|{row['problem']}|d{int(row['dim'])}"
        match = re.fullmatch(r"bbob_f(\d+)_i(\d+)", str(row["problem"]))
        if match is None:
            raise ValueError(f"Unexpected BBOB problem id: {row['problem']}")
        function_id = int(match.group(1))
        return f"bbob|f{function_id}|d{int(row['dim'])}"

    out["layer"] = out.apply(layer, axis=1)
    out["cluster"] = out.apply(cluster, axis=1)
    return out


def holm_adjust(p_values: list[float]) -> np.ndarray:
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running = 0.0
    m = len(p)
    for position, index in enumerate(order):
        candidate = min(1.0, (m - position) * p[index])
        running = max(running, candidate)
        adjusted[index] = running
    return adjusted


def clustered_full_optimizer_analysis(task_summary: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    full = task_summary.loc[task_summary["variant"].eq("full")].copy()
    full["task_rank"] = full.groupby(task_key_columns())["median_best_f"].rank(
        method="average", ascending=True
    )
    full = attach_layer_and_cluster(full)

    cluster_scores = (
        full.groupby(["layer", "cluster", "algorithm"], as_index=False)["task_rank"]
        .mean()
        .rename(columns={"task_rank": "cluster_mean_task_rank"})
    )
    matrix = cluster_scores.pivot(
        index=["layer", "cluster"],
        columns="algorithm",
        values="cluster_mean_task_rank",
    )
    matrix = matrix[FULL_ALGORITHMS]
    if matrix.isna().any().any():
        raise RuntimeError("Incomplete full-optimizer cluster matrix.")
    if len(matrix) != 131:
        raise RuntimeError(f"Expected 131 inferential blocks, found {len(matrix)}.")

    global_stat, global_p = stats.friedmanchisquare(
        *[matrix[column].to_numpy() for column in matrix.columns]
    )
    omnibus_rows = [
        {
            "scope": "Overall",
            "blocks": len(matrix),
            "algorithms": len(matrix.columns),
            "friedman_chi2": global_stat,
            "kendall_w": global_stat / (len(matrix) * (len(matrix.columns) - 1)),
            "p_value": global_p,
        }
    ]
    for layer_name in ["Core", "CEC 2017", "BBOB-10D", "BBOB-20D"]:
        layer_matrix = matrix.xs(layer_name, level="layer")
        statistic, p_value = stats.friedmanchisquare(
            *[layer_matrix[column].to_numpy() for column in layer_matrix.columns]
        )
        omnibus_rows.append(
            {
                "scope": layer_name,
                "blocks": len(layer_matrix),
                "algorithms": len(layer_matrix.columns),
                "friedman_chi2": statistic,
                "kendall_w": statistic
                / (len(layer_matrix) * (len(layer_matrix.columns) - 1)),
                "p_value": p_value,
            }
        )
    omnibus = pd.DataFrame(omnibus_rows)

    pairwise_rows = []
    for left, right in itertools.combinations(matrix.columns, 2):
        diff = matrix[left].to_numpy() - matrix[right].to_numpy()
        if np.allclose(diff, 0):
            statistic, p_value = 0.0, 1.0
        else:
            statistic, p_value = stats.wilcoxon(
                diff, zero_method="wilcox", alternative="two-sided", method="auto"
            )
        pairwise_rows.append(
            {
                "algorithm_a": left,
                "algorithm_b": right,
                "median_cluster_rank_difference_a_minus_b": float(np.median(diff)),
                "mean_cluster_rank_difference_a_minus_b": float(np.mean(diff)),
                "wilcoxon_statistic": statistic,
                "p_value": p_value,
            }
        )
    pairwise = pd.DataFrame(pairwise_rows)
    pairwise["holm_p"] = holm_adjust(pairwise["p_value"].tolist())
    pairwise["holm_significant"] = pairwise["holm_p"] < 0.05

    cluster_scores.to_csv(OUTDIR / "cluster_scores_full_optimizers.csv", index=False)
    return omnibus, pairwise


def bootstrap_mean_ci(values: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    n = len(values)
    indices = rng.integers(0, n, size=(10_000, n))
    boot = values[indices].mean(axis=1)
    return tuple(np.quantile(boot, [0.025, 0.975]))


def clustered_reduction_analysis(task_summary: pd.DataFrame) -> pd.DataFrame:
    reduced = task_summary.loc[
        task_summary["algorithm"].isin(METAPHOR_ALGORITHMS)
    ].copy()
    reduced["variant_rank"] = reduced.groupby(
        task_key_columns() + ["algorithm"]
    )["median_best_f"].rank(method="average", ascending=True)
    reduced = attach_layer_and_cluster(reduced)

    cluster_scores = (
        reduced.groupby(["layer", "cluster", "algorithm", "variant"], as_index=False)[
            "variant_rank"
        ]
        .mean()
        .rename(columns={"variant_rank": "cluster_mean_variant_rank"})
    )
    rng = np.random.default_rng(20260723)
    rows = []
    valid_p_values = []
    valid_row_indices = []

    for algorithm in METAPHOR_ALGORITHMS:
        algorithm_scores = cluster_scores.loc[
            cluster_scores["algorithm"].eq(algorithm)
        ].pivot(
            index=["layer", "cluster"],
            columns="variant",
            values="cluster_mean_variant_rank",
        )
        algorithm_scores = algorithm_scores[VARIANTS]
        if len(algorithm_scores) != 131 or algorithm_scores.isna().any().any():
            raise RuntimeError(f"Incomplete reduction cluster matrix for {algorithm}.")

        for variant in VARIANTS[1:]:
            diff = (
                algorithm_scores[variant].to_numpy()
                - algorithm_scores["full"].to_numpy()
            )
            low, high = bootstrap_mean_ci(diff, rng)
            # MPA-G uses the same equal-thirds partition as the full method.
            # Independent random streams make its observed difference
            # non-causal, so it is retained descriptively but excluded from
            # confirmatory multiplicity adjustment.
            informative = not (algorithm == "mpa" and variant == "generic_phase")
            if informative and not np.allclose(diff, 0):
                statistic, p_value = stats.wilcoxon(
                    diff, zero_method="wilcox", alternative="two-sided", method="auto"
                )
            elif informative:
                statistic, p_value = 0.0, 1.0
            else:
                statistic, p_value = np.nan, np.nan

            row = {
                "algorithm": algorithm,
                "variant": VARIANT_SHORT[variant],
                "informative_control": informative,
                "mean_cluster_rank_shift_variant_minus_full": float(np.mean(diff)),
                "bootstrap_95_ci_low": low,
                "bootstrap_95_ci_high": high,
                "full_better_clusters_pct": 100.0 * np.mean(diff > 0),
                "tied_clusters_pct": 100.0 * np.mean(np.isclose(diff, 0)),
                "full_worse_clusters_pct": 100.0 * np.mean(diff < 0),
                "wilcoxon_statistic": statistic,
                "p_value": p_value,
            }
            rows.append(row)
            if informative:
                valid_row_indices.append(len(rows) - 1)
                valid_p_values.append(p_value)

    result = pd.DataFrame(rows)
    result["holm_p"] = np.nan
    result["holm_significant"] = False
    adjusted = holm_adjust(valid_p_values)
    for row_index, adjusted_p in zip(valid_row_indices, adjusted):
        result.loc[row_index, "holm_p"] = adjusted_p
        result.loc[row_index, "holm_significant"] = adjusted_p < 0.05

    cluster_scores.to_csv(OUTDIR / "cluster_scores_reductions.csv", index=False)
    return result


def write_latex_tables(
    omnibus: pd.DataFrame, pairwise: pd.DataFrame, reductions: pd.DataFrame
) -> None:
    top_pairs = {
        frozenset(("cmaes", "de")),
        frozenset(("es", "rime")),
        frozenset(("rime", "aco")),
        frozenset(("es", "aco")),
    }
    selected = pairwise.loc[
        pairwise.apply(
            lambda row: frozenset((row["algorithm_a"], row["algorithm_b"]))
            in top_pairs,
            axis=1,
        )
    ].copy()

    lines = [
        r"\begin{table}[!t]",
        r"\caption{Cluster-sensitive inferential analysis. BBOB instances are averaged within each function--dimension cluster before testing.}",
        r"\label{tab:clustered_inference}",
        r"\centering",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{@{}l r r r@{}}",
        r"\toprule",
        r"\textbf{Scope} & \textbf{Blocks} & $\boldsymbol{\chi_F^2}$ & $\boldsymbol{W}$ \\",
        r"\midrule",
    ]
    for row in omnibus.itertuples(index=False):
        lines.append(
            f"{row.scope} & {row.blocks:d} & {row.friedman_chi2:.2f} & {row.kendall_w:.3f} \\\\"
        )
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
            "",
            r"\begin{table}[!t]",
            r"\caption{Holm-adjusted cluster-level comparisons within the leading group. A positive rank difference means that the first algorithm has the worse rank.}",
            r"\label{tab:clustered_top_group}",
            r"\centering",
            r"\scriptsize",
            r"\setlength{\tabcolsep}{4pt}",
            r"\begin{tabular}{@{}l l r r@{}}",
            r"\toprule",
            r"\textbf{Method A} & \textbf{Method B} & $\boldsymbol{\overline{\Delta R}_{A-B}}$ & \textbf{Holm $p$} \\",
            r"\midrule",
        ]
    )
    for row in selected.itertuples(index=False):
        lines.append(
            f"{row.algorithm_a.upper()} & {row.algorithm_b.upper()} & "
            f"{row.mean_cluster_rank_difference_a_minus_b:.3f} & "
            f"{row.holm_p:.3g} \\\\"
        )
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
            "",
            r"\begin{table*}[!t]",
            r"\caption{Cluster-sensitive rank analysis of the declared reductions. Positive shifts favor the full implementation. MPA--G is non-informative because its coded phase partition is algebraically identical to that of the full implementation.}",
            r"\label{tab:clustered_reductions}",
            r"\centering",
            r"\scriptsize",
            r"\setlength{\tabcolsep}{4pt}",
            r"\begin{tabular}{@{}l c r c c r@{}}",
            r"\toprule",
            r"\textbf{Method} & \textbf{Var.} & $\boldsymbol{\overline{\Delta R}}$ & \textbf{95\% CI} & \textbf{W/T/L (\%)} & \textbf{Holm $p$} \\",
            r"\midrule",
        ]
    )
    for row in reductions.itertuples(index=False):
        if row.informative_control:
            holm = f"{row.holm_p:.3g}"
        else:
            holm = r"n/a"
        lines.append(
            f"{row.algorithm.upper()} & {row.variant} & "
            f"{row.mean_cluster_rank_shift_variant_minus_full:.3f} & "
            f"[{row.bootstrap_95_ci_low:.3f}, {row.bootstrap_95_ci_high:.3f}] & "
            f"{row.full_better_clusters_pct:.1f}/"
            f"{row.tied_clusters_pct:.1f}/"
            f"{row.full_worse_clusters_pct:.1f} & {holm} \\\\"
        )
    lines.extend(
        [
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table*}",
            "",
        ]
    )
    (OUTDIR / "clustered_inference_tables.tex").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    data = load_runs()
    task_summary = (
        data.groupby(
            task_key_columns()
            + ["algorithm", "variant", "root_family", "novelty_role"],
            as_index=False,
        )["best_f"]
        .median()
        .rename(columns={"best_f": "median_best_f"})
    )
    descriptive_tasks = task_summary[task_key_columns()].drop_duplicates()
    if len(descriptive_tasks) != 323:
        raise RuntimeError(
            f"Expected 323 descriptive tasks, found {len(descriptive_tasks)}."
        )

    omnibus, pairwise = clustered_full_optimizer_analysis(task_summary)
    reductions = clustered_reduction_analysis(task_summary)

    omnibus.to_csv(OUTDIR / "clustered_friedman.csv", index=False)
    pairwise.to_csv(OUTDIR / "clustered_pairwise_full_optimizers.csv", index=False)
    reductions.to_csv(OUTDIR / "clustered_reduction_sensitivity.csv", index=False)
    write_latex_tables(omnibus, pairwise, reductions)

    print(omnibus.to_string(index=False))
    print("\nLeading-group comparisons:")
    leaders = {"cmaes", "de", "es", "rime", "aco"}
    print(
        pairwise.loc[
            pairwise["algorithm_a"].isin(leaders)
            & pairwise["algorithm_b"].isin(leaders)
        ].to_string(index=False)
    )
    print("\nReduction sensitivity:")
    print(reductions.to_string(index=False))


if __name__ == "__main__":
    main()
