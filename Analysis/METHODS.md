# Computation and provenance

## Benchmark statistics

Portfolio/prepare.py constructs task ranks for 18 full implementations. Smaller ranks are preferable. Related BBOB instances are averaged within a function and dimension. The resulting 131 blocks are also pooled into 68 functions. Success rates use the original 22 verified tasks and 11 functions. The additional COCO offsets used below do not change that subset.

statistics_mena.py reports four weighting schemes separately. For each measure it computes Friedman tests and Kendall W, then two-sided paired signed-rank tests with Holm adjustment over the 153 pairs within a measure and analysis level. Small samples use exact signed-rank probabilities after removing zero differences and assigning midranks. Larger samples use the normal approximation. Very small numerical p-values may underflow to zero.

The dimensional analysis pairs 24 functions across D=10 and 20 under a budget of 10000D. Changes are D20 minus D10. One Holm family covers 18 × 8 comparisons including unchanged evaluation counts. Twenty remain significant at 0.05. Run-level Kruskal–Wallis tests use a separate family of 323 tasks. An omnibus finding does not identify which pairs differ. The reliability scripts use independent samples for the original full–reduction comparisons.

## Interventions and cost

N, G and R map to no_novel_operator, generic_phase and root_mapped. MPA–G is noninformative. The descriptive intervention table retains its row for completeness. The paired cost ratio is the median across tasks of full runtime divided by reduced runtime using task medians. Normalize each execution by actual evaluations before taking task and across-task medians. CMA-ES has a median time of 0.633 s and a normalized cost of 4.145 s per 100000 evaluations. The timing results are environment specific.

The reconstructed effect table uses COCO offsets for BBOB and archived error elsewhere. Compute log10 of the reduced task median plus 1e-12 minus the corresponding full log value. Positive effects favor the full implementation. Win and loss thresholds are ±0.05. Percentile intervals use 10000 task bootstrap draws with seed 2026. These intervals are separate from the block-rank intervals in Assessment. Historical rounded decision inputs remain in Portfolio/input/effects.csv. The independent reconstruction agrees within 0.001 across 21 entries, with different third-decimal rounding for EO–G and HHO–N. These differences do not cross the practical threshold. Behavior summaries use available non-BBOB diagnostics. Inspect the reported counts before interpreting missing diagnostics.

To independently rebuild the 240 BBOB offsets, install coco-experiment==2.8.2 and run from the root with a new output filename

    python Analysis/reference_values.py offsets.csv

## Mechanism controls

The campaign has 80 tasks, 30 replicates per task and 11 labeled arms. Three arm pairs are reused across dossiers, leaving eight distinct settings. See controls/cross_dossier_arm_reuse.csv. Never pool duplicate labels as independent runs. Six contrasts use eight paired function means each. Within a function, average log10(regret + 1e-8) and subtract the second arm from the first. Apply exact two-sided signed-rank tests and Holm over six contrasts. The convergence records are saved checkpoints. Target crossing between observations is interval censored. Early termination can reduce actual evaluations.

check_evidence.py checks the archived runner, underlying optimizer implementation, manifest and reference hashes, validates run keys and hits, and tests checkpoint order, counts, monotonicity and terminal values. It recomputes all six contrasts. The control evidence is supplied as run-level CSV and compressed checkpoints. Original per-execution JSON paths in the tables identify provenance.

The original pipelines and experiment configurations are in controls/original_code. Historical platform and backend versions are incompletely specified. The root requirements cover replay. Fresh objective evaluations also need their benchmark backends. For the control runner use coco-experiment==2.8.2 and the following selection check from MENA

    python controls/tools/run_control_shard.py --manifest controls/protocol/manifest_v2_3.csv --references controls/outputs/bbob_reference_audit_80_v2_3.csv --shards 1 --shard-id 0 --dry-run

For a new campaign replace --dry-run with --outdir followed by a fresh directory. This selects all 26400 runs and can be costly. For parallel execution use a fixed shard count and a distinct zero-based shard ID per worker. Preserve archived data separately. Original CEC adapters require Opfunu. Inspect the included adapter notes before a new execution.
