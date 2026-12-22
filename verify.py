"""Check the archive and replay all analyses in temporary storage."""

from pathlib import Path
import tempfile, hashlib, subprocess, sys, shutil
import pandas as pd

base = Path(__file__).resolve().parent


def check(a, b):
    if a.read_bytes() != b.read_bytes():
        raise ValueError(f"Mismatch: {a} and {b}")


def run(folder, *args):
    subprocess.run([sys.executable, "-B", *args], cwd=folder, check=True)


if not __debug__:
    raise RuntimeError("Run without Python optimization so tests are enabled.")
for line in (base / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256((base / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
with tempfile.TemporaryDirectory() as tmp:
    b, a, p = [
        shutil.copytree(base / name, Path(tmp) / name)
        for name in ["Benchmark", "Assessment", "Portfolio"]
    ]
    run(b, "replay.py")
    check(b / "expected/cluster_scores_reductions.csv", a / "example/ranks.csv")
    run(a, "test.py")
    run(a, "tools/operator_control_smoke.py")
    run(a, "assess.py", "example", "replayed")
    for f in ["layers.csv", "rank_tests.csv"]:
        check(a / "expected" / f, p / "input" / f)
        shutil.copyfile(a / "replayed" / f, p / "input" / f)
    run(p, "prepare.py", str(b / "runs.zip"))
    shutil.rmtree(p / "results")
    run(p, "replay.py")
    run(p, "interventions.py")
    for f in [
        "input/tasks.csv.gz",
        "results/summary.csv",
        "results/by_size.csv",
        "results/T3_tests.csv",
        "results/T3_decisions.csv",
    ]:
        pd.testing.assert_frame_equal(
            pd.read_csv(p / f),
            pd.read_csv(base / "Portfolio" / f),
            rtol=1e-8,
            atol=1e-12,
        )
    m = shutil.copytree(base / "Consistency", Path(tmp) / "Consistency")
    check(a / "assess.py", m / "assess.py")
    for f in ["effects.csv", "rank_tests.csv"]:
        check(base / "Portfolio/input" / f, m / "input" / f)
    run(m, "prepare.py", str(b / "runs.zip"))
    shutil.rmtree(m / "results")
    (m / "results").mkdir()
    run(m, "verify.py")
    for f in [
        "input/tasks.csv.gz",
        "results/portfolio.csv",
        "results/expert.csv",
        "results/focused.csv",
        "results/checks.csv",
    ]:
        pd.testing.assert_frame_equal(
            pd.read_csv(m / f),
            pd.read_csv(base / "Consistency" / f),
            rtol=1e-8,
            atol=1e-12,
        )
    for folder in ["Protocol", "controls"]:
        run(base, "-m", "unittest", "discover", "-s", folder + "/tests")

    def compare(source, target):
        pd.testing.assert_frame_equal(
            pd.read_csv(source), pd.read_csv(target), rtol=1e-8, atol=1e-12
        )

    work = Path(tmp)
    s = base / "structural"
    run(
        s,
        "run_structural_AB.py",
        "--source",
        "FROZEN_STAGE1_SOURCE_READ_ONLY.md",
        "--matrix",
        "EXPERIMENT_MATRIX.json",
        "--out",
        str(work / "ab"),
    )
    for f in s.glob("*.csv"):
        compare(f, work / "ab" / f.name)
    trials = pd.read_csv(work / "ab/numerical_case_checks.csv")
    assert len(trials) == 3400 and trials.criterion_pass.eq(1).all()
    run(base, "Analysis/check_evidence.py")
    run(base, "Analysis/statistics_mena.py", str(work / "stats"))
    for f in (base / "Analysis/tables").glob("*.csv"):
        compare(f, work / "stats" / f.name)
    dim = pd.read_csv(work / "stats/dimension.csv")
    assert len(dim) == 144 and dim.holm.lt(0.05).sum() == 20
    assert pd.read_csv(work / "stats/kruskal.csv").holm.lt(0.05).sum() == 323
    fx = pd.read_csv(work / "stats/interventions.csv").pivot(
        index="algorithm", columns="variant", values="median_log_effect"
    )
    fx.columns = ["G", "N", "R"]
    target = pd.read_csv(p / "input/effects.csv", index_col=0)
    assert (fx.loc[target.index, target.columns] - target).abs().max().max() < 0.001
    out = work / "reliability"
    run(
        base,
        "reliability/scripts/analyze_original_377910.py",
        "--archive",
        str(b / "runs.zip"),
        "--out",
        str(out),
    )
    run(
        base,
        "reliability/scripts/original_runlevel_distribution_tests.py",
        "--archive",
        str(b / "runs.zip"),
        "--out",
        str(out / "original_runlevel_distribution_tests.csv"),
    )
    for f in (base / "reliability/original_results").glob("*.csv"):
        compare(f, out / f.name)
print("PASS | Python verification complete. Run npm test in Web for the HTML checks.")
