"""Rebuild BBOB offsets with COCO 2.8.2 for the practical effect sensitivity analysis."""

import os, math, tempfile, csv, sys, cocoex, numpy as np
from pathlib import Path


def get_reference(fid: int, dim: int, inst: int) -> tuple[float, list[float], str]:
    suite = cocoex.Suite(
        "bbob",
        "",
        f"dimensions: {dim} function_indices: {fid} instance_indices: {inst}",
    )
    problem = next(iter(suite), None)
    if problem is None:
        raise RuntimeError(f"Missing BBOB problem: f{fid}, d{dim}, i{inst}")
    if (int(problem.id_function), int(problem.dimension), int(problem.id_instance)) != (
        fid,
        dim,
        inst,
    ):
        raise ValueError(f"COCO ID mismatch: {problem.id}")
    expected_id = f"bbob_f{fid:03d}_i{inst:02d}_d{dim:02d}"
    if problem.id != expected_id:
        raise ValueError(
            f"Unexpected COCO problem identifier: {problem.id} != {expected_id}"
        )

    # Best-parameter export writes a fixed basename. A private, separate
    # temporary directory prevents writing within the user's research tree.
    previous = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="mena_xopt_") as temporary:
        try:
            os.chdir(temporary)
            problem._best_parameter("print")
            exported = Path("._bbob_problem_best_parameter.txt")
            if not exported.is_file():
                raise RuntimeError(f"COCO did not export an xopt file for {problem.id}")
            xopt = np.atleast_1d(np.loadtxt(exported, dtype=float)).reshape(-1)
        finally:
            os.chdir(previous)
    if xopt.shape != (dim,) or not np.all(np.isfinite(xopt)):
        raise ValueError(
            f"Invalid xopt shape/nonfinite values for {problem.id}: {xopt.shape}"
        )
    fopt = float(problem(xopt))
    if not math.isfinite(fopt) or not bool(problem.final_target_hit):
        raise RuntimeError(
            f"COCO optimum check failed for {problem.id}: f(xopt)={fopt}, "
            f"final_target_hit={problem.final_target_hit}"
        )
    return fopt, [float(v) for v in xopt], problem.id


if __name__ == "__main__":
    with open(sys.argv[1], "x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["problem", "dim", "fopt"])
        for d in [10, 20]:
            for j in range(1, 25):
                for i in range(1, 6):
                    w.writerow([f"bbob_f{j}_i{i}", d, get_reference(j, d, i)[0]])
