# MENA original 377,910-run reliability and quality-control analysis

This is an independently executed read-only analysis of the validated original run archive. Original raw experiment records are unchanged.

- 380,250 original rows comprise 377,910 finite **valid** rows plus 2,340 nonfinite CEC2017 f17/f29 (10D) rows. These invalid records were labeled `status=ok` in the original source. They are retained separately, **not silently scored as failures or successes**.
- 323 valid benchmark tasks × 39 algorithm settings × 30 seeds = 377,910 records, producing 12,597 task-setting groups.
- Per-task SD (sample standard deviation), quartiles (linear interpolation), IQR, best/worst, wall-clock time and actual evaluation counts are computed from **all 30 individual runs**.
- Success rates and Wilson intervals are calculated ONLY for the 22 tasks with source-supported zero optima (classical and transformed excluding rounded Schwefel). No BBOB/CEC/engineering success claims are made from unverified raw flags.
- Raw `best_f` has task-dependent offsets; across-task raw SD, IQR and means are never pooled. The stratified table reports *median within-task* values for descriptive reference, **not global inferential rankings**.
- The original archive does **not** include individual convergence traces. New 26,400-run ARES control campaign contains checkpoints and is analyzed separately.

Files: `original_per_task_30run_reliability.csv`, `original_stratified_reliability.csv`, `original_quality_control.json`, `excluded_nonfinite_task_summary.csv`.
