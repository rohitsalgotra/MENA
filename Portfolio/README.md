# Portfolio sensitivity | Supplement II-L
Run with Python 3.11+ and the packages in requirements.txt. No optimizer reruns are required.

    python replay.py
    python interventions.py

Both write to results/. Optionally regenerate input/tasks.csv.gz first using python prepare.py ../Benchmark/runs.zip with the parent archive's original runs.zip. This selects 174420 full runs. Quality uses terminal best_f, sample SD and linear empirical quantiles. The SR columns are fractions at 1e-3, 1e-5 and 1e-8 on the 22 verified zero-optimum classical and transformed tasks excluding schwefel. Missing SR means ineligible. All 1188 task-method-threshold values matched the original per-task reliability summary. Rank higher success first and lower remaining measures first.

## Rankings
summary.csv includes 18 methods x 11 criteria. by_size.csv further splits portfolios by size. Full_rank is a mean rank. Each eligible portfolio contains the focal method and at least one competitor. For a subset of size m, the average-tie mean rank is (m+1)/2 plus the sum of included pairwise sign contributions divided by 10C. Each task contributes a weight of 5 divided by the number of tasks in its block. C is 131 or 22. This integer representation permits exact ties. The code checks selected subsets against direct reranking. First_or_tied counts joint and sole leaders. Position_changed compares the number of strictly better competitors after reranking against that number in the full ordering restricted to the same competitors. It does not detect every change in tie membership. Portfolios overlap and counts are descriptive.

## T3
input/rank_tests.csv and layers.csv are outputs of the assessment companion (assess.py). effects.csv contains Section VI-D rounded task median log effects, none on the margin. MPA-G is omitted from rank tests. T3_tests.csv preserves raw p, original family Holm values and subset-specific adjusted values. T3_decisions.csv records 448 classifications. All within-method ranks and confidence intervals are fixed. Only multiplicity families change. Any negative layer mean is flagged conservatively for positive support. None of the eligible positive contrasts reverses. Resizing the family is exploratory and does not replace the confirmatory tests. No new structural mapping or human judgment is inferred.
