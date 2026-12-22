"""Reproduce the criterion-specific comparisons and paired intervention summaries."""

from itertools import combinations
from pathlib import Path
import sys, zipfile
import numpy as np
import pandas as pd
from scipy import stats

root = Path(__file__).resolve().parents[1]


def holm(p):
    p = np.asarray(p)
    order = np.argsort(p)
    out = np.empty_like(p, dtype=float)
    out[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return out


def signed(x, exact=True):
    # Round block differences only to remove representation noise in tied ranks.
    x = np.round(np.array(x), 10)
    x = x[x != 0]
    if not len(x):
        return 1.0
    r = stats.rankdata(abs(x)) * 2
    if not exact:
        return 2 * stats.norm.sf(abs(np.sign(x) @ r) / np.linalg.norm(r))
    s = int(min(r[x > 0].sum(), r[x < 0].sum()))
    dist = np.zeros(s + 1, dtype=np.int64)
    dist[0] = 1
    for v in r.astype(int):
        dist[v:] += dist[:-v]
    return min(1.0, float(2 * dist.sum() / 2 ** len(x)))


def ranks(out):
    x = pd.read_csv(
        root / "Portfolio/input/tasks.csv.gz", float_precision="round_trip"
    ).set_index(["block", "problem", "algorithm"])
    ref = pd.read_csv(root / "Portfolio/results/summary.csv").set_index(
        ["metric", "method"]
    )
    omnibus = []
    pairs = []
    dims = []
    tables = []
    sens = []
    for k in x:
        sr = k.startswith("sr")
        y = x[k].dropna().unstack()
        t = y.rank(axis=1, ascending=not sr)
        b = t.groupby(level=0).mean()
        fn = b.index.str.replace(r"\|\d+$", "", regex=True)
        layer = [
            (
                "bbob" + z.split("|")[-1]
                if z.startswith("bbob|")
                else "cec"
                if z.startswith("cec")
                else "core"
            )
            for z in b.index
        ]
        f = b.groupby(fn).mean()
        assert (len(b), len(f)) == ((22, 11) if sr else (131, 68))
        np.testing.assert_allclose(
            b.mean(), ref.loc[k].loc[b.columns, "full_rank"], atol=1e-10
        )
        for label, score in [
            ("task", t.mean()),
            ("equal_layer", b.groupby(layer).mean().mean()),
            ("cluster", b.mean()),
            ("function", f.mean()),
        ]:
            sens.extend((k, label, a, v) for a, v in score.items())
        groups = {"cluster": b, "function": f}
        if not sr:
            z = b[b.index.str.startswith("bbob|")]
            low, high = [
                z[z.index.str.endswith("|" + str(d))].set_axis(
                    z[z.index.str.endswith("|" + str(d))].index.str.split("|").str[1]
                )
                for d in [10, 20]
            ]
            assert len(low) == len(high) == 24 and low.index.equals(high.index)
            groups.update(D10=low, D20=high)
            for a in b:
                diff = high[a] - low[a]
                dims.append(
                    [k, a, low[a].mean(), high[a].mean(), diff.mean(), signed(diff)]
                )
        for label, m in groups.items():
            q, p = stats.friedmanchisquare(*m.to_numpy().T)
            omnibus.append([k, label, len(m), q, p, q / (len(m) * 17)])
            rows = []
            for a, c in combinations(m, 2):
                diff = m[a] - m[c]
                rows.append(
                    [
                        k,
                        label,
                        a,
                        c,
                        diff.mean(),
                        signed(diff, sr or label.startswith("D")),
                    ]
                )
            for row, adj in zip(rows, holm([r[-1] for r in rows])):
                pairs.append(row + [adj])
    for name, rows, cols in [
        ("omnibus", omnibus, "measure level n friedman p W"),
        ("pairs", pairs, "measure level a b rank_a_minus_b p holm"),
        ("aggregation", sens, "measure weighting algorithm rank"),
    ]:
        pd.DataFrame(rows, columns=cols.split()).to_csv(
            out / (name + ".csv"), index=False
        )
    d = pd.DataFrame(dims, columns="measure algorithm D10 D20 change p".split())
    d["holm"] = holm(d.p)
    d.to_csv(out / "dimension.csv", index=False)
    print("Significant dimension shifts:", (d.holm < 0.05).sum())


def outcomes(out):
    with zipfile.ZipFile(root / "Benchmark/runs.zip") as z:
        d = pd.read_csv(z.open("MENA_original_377910_valid_runs.csv"))
    keys = ["benchmark_family", "problem", "dim"]
    offsets = pd.read_csv(root / "Analysis/bbob.csv")
    d = d.merge(offsets, on=["problem", "dim"], how="left", validate="m:1")
    assert d.fopt.notna().equals(d.benchmark_family.eq("bbob"))
    d["error"] = (d.best_f - d.fopt).abs().fillna(d.error)
    d["cost"] = 1e5 * d.runtime_sec / d.evaluations
    d["used"] = d.evaluations / d.budget
    g = d.groupby(["algorithm", "variant"] + keys)
    m = g[["runtime_sec", "cost", "used", "best_f", "error"]].median()
    m.groupby(level=[0, 1]).median().to_csv(out / "cost.csv")
    beh = ["mean_diversity", "mean_step", "stagnation_fraction"]
    b = g[beh].mean()
    b = b[b.index.get_level_values(2) != "bbob"].replace([np.inf, -np.inf], np.nan)
    b.groupby(level=[0, 1]).agg(["mean", "count"]).to_csv(out / "behavior.csv")
    raw = (
        d[d.variant == "full"]
        .groupby(keys + ["algorithm"])
        .best_f.apply(list)
        .unstack()
    )
    kw = pd.DataFrame(
        [stats.kruskal(*row) for row in raw.values], index=raw.index, columns=["H", "p"]
    )
    kw["holm"] = holm(kw.p)
    kw.to_csv(out / "kruskal.csv")
    rng = np.random.default_rng(2026)
    results = []
    changes = []
    for a, v in m.index.droplevel(keys).unique():
        if v == "full":
            continue
        X, Y = m.loc[a, "full"], m.loc[a, v]
        assert X.index.equals(Y.index)
        change = (b.loc[a, v] - b.loc[a, "full"]).dropna()
        for col in beh:
            changes.append(
                [
                    a,
                    v,
                    col,
                    len(change),
                    change[col].mean(),
                    (change[col] > 0).mean() * 100,
                ]
            )
        ratio = (X.runtime_sec / Y.runtime_sec).median()
        delta = np.log10(Y.error + 1e-12) - np.log10(X.error + 1e-12)
        assert np.isfinite(delta).all()
        lo, hi = np.quantile(
            np.median(rng.choice(delta.values, (10000, len(delta))), axis=1),
            [0.025, 0.975],
        )
        results.append(
            [
                a,
                v,
                ratio,
                delta.median(),
                lo,
                hi,
                100 * (delta > 0.05).mean(),
                100 * (delta.abs() <= 0.05).mean(),
                100 * (delta < -0.05).mean(),
            ]
        )
    pd.DataFrame(
        changes,
        columns="algorithm variant diagnostic n mean_change increase_percent".split(),
    ).to_csv(out / "behavior_changes.csv", index=False)
    pd.DataFrame(
        results,
        columns="algorithm variant time_ratio median_log_effect ci_low ci_high win tie loss".split(),
    ).to_csv(out / "interventions.csv", index=False)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    ranks(out)
    outcomes(out)
