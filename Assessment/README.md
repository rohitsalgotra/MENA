# MENA | Evidence assessment

This companion implements a reporting protocol with assessor input. It supplements the original experiment archive. Start with RIME.md and the workbook. Use the blank sheets for a new assessment. The DE worked example adds an algebraic equivalence control.

## Replay
Use Python 3.11+ in a fresh environment. From this directory run

    python -m pip install -r requirements.txt
    python assess.py example results
    python test.py
    python tools/operator_control_smoke.py

Compare results with expected/. Use a fresh output directory. No optimizer runs or network access are needed after installation. The Excel sheets are manual records. The Python interface reads JSON and CSV directly. Transfer reviewed values explicitly.

## New assessment
Copy example/ into a new directory, replace both data files and use templates/record.json. Fill all nulls and replace the example intervention keys. Supply one target algorithm per JSON and all methods in the declared correction family in ranks.csv. Do not retain example exclusions for another study. Document changes in the workbook. Run python assess.py mycase results2.

* ranks.csv comes from the original cluster_scores_reductions.csv. For each algorithm and task rank the full and reduced variants together by median terminal objective, averaging ties, lower better. Average ranks over instances within function and dimension. Supply one row per algorithm, variant and cluster. Use full as the baseline, a common cluster identifier ending in |d followed by the dimension, and one layer per cluster. BBOB-10D and BBOB-20D are pooled at function level. Exclude only declared noninformative contrasts after ranking. Here MPA generic_phase is excluded.
* T3 uses variant minus full shifts, two-sided signed-rank tests and Holm within each aggregation level. Bootstrap percentile intervals use 10000 cluster and 20000 function draws, seed 20260723. The function means are computed before subtraction. practical_and_reversal supplies [median task log effect, reviewed material layer reversal] for each informative intervention. Use log10(Q_variant+1e-12) minus log10(Q_full+1e-12) from corrected task medians, with penalized objectives for engineering. Enter unrounded effects near the margin. The worked record uses published rounded effects away from the boundary. Full support requires effect >0.05, positive cluster lower limit, adjusted p<0.05 and no material reversal. A reduction win requires effect below −0.05, negative upper limit and adjusted p<0.05. Opposing wins give Mixed. See assess.py for remaining branches. This replay targets RIME, not seven automated verdicts.
* T5 uses layers.csv and function sensitivity in rank_tests.csv for review. Verify scope, reversals, coverage and terminal consistency before setting flags. Contradiction leads to Not supported, restricted or reversing evidence to Limited, consistent terminal evidence to Moderate and comprehensive multi-budget or multi-target support to Strong. Missing evidence is not a contradiction. Leave unknowns unfilled for manual review.
* cost.csv.gz is a gzip CSV of 38760 cost records extracted from MENA_original_377910_valid_runs.csv. Preserve its header. A task is identified by family, problem and dimension. The script computes task medians, median matched runtime ratios, mean run utilization and median task costs after individual normalization to 100000 evaluations. T6 requires verified evidence of comparability. Partial requires runtime and evaluations. Complete favorable or neutral labels also require measured memory, tuning, parameter and implementation burdens and a reviewed comparison. Unsupported complete-cost categories require manual review.
* T1, T2, T4 and T7 are assessor inputs. Use exact manuscript labels. Use open for unresolved/conditional mappings and equivalent, reducible or distinct for resolved ones. Record evidence for every check. False means unestablished. Only verified contradiction justifies a negative N3 decision. N0 describes naming only. N1, N2, N4 and N5 booleans indicate gate satisfaction only. N3 is three-way. The script cannot validate evidence authenticity or prove structural claims. Run the statistics provisionally with the reviewed input file, review all outputs and revise flags before signing. Keep the assessment record and supporting references together.
