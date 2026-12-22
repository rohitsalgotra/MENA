"""Verify control data, inference, and anonymized agreement distributions."""

from collections import Counter
import json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from statistics_mena import holm, root


def controls():
    folder = root / "controls"
    out = folder / "outputs"
    audit = json.loads((out / "full_v2_4_integrity_audit.json").read_text())
    manifest = folder / "protocol/manifest_v2_3.csv"
    reference = out / "bbob_reference_audit_80_v2_3.csv"
    for k, path in dict(
        manifest=manifest,
        references=reference,
        reference_metadata=reference.with_suffix(".metadata.json"),
        runner=folder / "tools/run_control_shard.py",
        legacy_code=folder
        / "original_code/mena_extended_pipeline_cecbbob/mena_pipeline_extended.py",
    ).items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == audit[k + "_sha256"], k
    keys = [
        "setting",
        "task_id",
        "replication",
        "paired_seed",
        "dimension",
        "function_id",
        "instance",
        "budget",
    ]
    x = pd.read_csv(
        folder / "per_run_reviewer_metrics.csv", float_precision="round_trip"
    ).rename(columns={"repetition": "replication"})
    assert (
        len(x) == len(pd.read_csv(manifest).merge(x, on=keys, validate="1:1")) == 26400
    )
    np.testing.assert_allclose(
        x.fopt, x.task_id.map(pd.read_csv(reference).set_index("task_id").fopt)
    )
    assert (
        x.actual_evaluations.sum() == 3363766800
        and x.actual_evaluations.le(x.budget).all()
    )
    np.testing.assert_allclose(
        x.best_regret, (x.best_f - x.fopt).clip(lower=0), atol=1e-10
    )
    np.testing.assert_allclose(x.log_regret, np.log10(x.best_regret + 1e-8))
    assert np.array_equal(x.hit, x.best_regret <= 1e-8)
    means = x.pivot_table(index="function_id", columns="setting", values="log_regret")
    analysis = out / "analysis_full_v2_4"
    pairs = pd.read_csv(analysis / "paired_function_inference.csv")
    effects = pd.read_csv(analysis / "function_level_effects.csv")
    ps = []
    for row in pairs.itertuples():
        a, b = row.comparison.split(" vs ")
        v = means[a] - means[b]
        ref = effects[effects.comparison == row.comparison].set_index("function_id")
        np.testing.assert_allclose(v, ref.loc[v.index, "mean_delta_log10"])
        np.testing.assert_allclose(v.mean(), row.mean_function_effect)
        ps.append(stats.wilcoxon(v, method="exact").pvalue)
    np.testing.assert_allclose(ps, pairs.p_value)
    np.testing.assert_allclose(holm(ps), pairs.holm_p)
    summary = pd.read_csv(folder / "per_setting_summary.csv").set_index("label")
    np.testing.assert_array_equal(
        x.groupby("setting").hit.sum(), summary.loc[sorted(x.setting.unique()), "hits"]
    )
    print("Control manifest, references and six contrasts passed.", flush=True)
    keys += ["actual_evaluations"]
    index = pd.MultiIndex.from_frame(x[keys])
    count = np.zeros(len(x), dtype=int)
    last = np.zeros(len(x))
    best = np.full(len(x), np.inf)
    for z in pd.read_csv(
        folder / "individual_saved_checkpoints.csv.gz",
        chunksize=100000,
        float_precision="round_trip",
    ):
        ix = index.get_indexer(pd.MultiIndex.from_frame(z[keys]))
        assert (ix >= 0).all()
        ev = z.checkpoint_evaluation.to_numpy()
        obj = z.best_f.to_numpy()
        assert (ev <= z.actual_evaluations).all()
        assert np.isfinite(obj).all()
        starts = np.r_[True, ix[1:] != ix[:-1]]
        ends = np.r_[starts[1:], True]
        assert len(np.unique(ix)) == starts.sum()
        assert (ev[starts] > last[ix[starts]]).all() and (
            np.diff(ev)[~starts[1:]] > 0
        ).all()
        assert (obj[starts] <= best[ix[starts]]).all() and (
            np.diff(obj)[~starts[1:]] <= 0
        ).all()
        last[ix[ends]] = ev[ends]
        best[ix[ends]] = obj[ends]
        count += np.bincount(ix, minlength=len(x))
    assert count.sum() == 2339851
    np.testing.assert_array_equal(count, x.checkpoint_count)
    np.testing.assert_allclose(best, x.best_f)
    print("Checkpoint keys, counts, order, monotonicity and terminal values passed.")


def agreement():
    c = root / "Human/C"
    groups = pd.read_csv(c / "case_level_distributions.csv").groupby(
        ["cohort", "stage", "criterion"]
    )
    for row in pd.read_csv(c / "criterion_agreement.csv").itertuples():
        g = groups.get_group((row.cohort, row.stage, row.criterion))
        pool = Counter()
        agree = 0
        assert len(g) == row.cases
        for ratings in g.counts:
            counts = {k: int(n) for k, n in (s.split("=") for s in ratings.split("; "))}
            assert sum(counts.values()) == row.assessors
            pool.update(counts)
            agree += sum(v * (v - 1) // 2 for v in counts.values())
        n = sum(pool.values())
        possible = n * (row.assessors - 1) // 2
        expected = sum(v * (v - 1) for v in pool.values()) / (n * (n - 1))
        assert (agree, possible) == (row.agree_pairs, row.possible_pairs)
        np.testing.assert_allclose(agree / possible, row.pairwise_agreement)
        alpha = np.nan if expected == 1 else 1 - (1 - agree / possible) / (1 - expected)
        np.testing.assert_allclose(alpha, row.nominal_alpha, atol=1e-12)
    d = pd.read_csv(root / "Human/D/per_case_distributions.csv")
    for row in d.itertuples():
        votes = {
            k: int(n) for k, n in (s.split(":") for s in row.rating_counts.split("; "))
        }
        assert sum(votes.values()) == row.n == row.A_n + row.B_n
        assert votes.get(row.provisional_key, 0) == row.matches
    assert d.groupby("cohort")[["matches", "n"]].sum().values.tolist() == [
        [49, 56],
        [41, 48],
    ]
    print("Study C agreement and study D focused-case counts passed.")


if __name__ == "__main__":
    agreement()
    controls()
