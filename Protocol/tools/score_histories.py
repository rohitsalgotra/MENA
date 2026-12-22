#!/usr/bin/env python3
"""Target-hit times, ERT, and fixed-transform anytime AUC on prospective histories.

AOCC convention (predeclare): score(q) = clip( [2-log10(q+1e-12)]/14, 0,1 )
This normalizes errors from 1e2 (score 0) to ~1e-12 (score 1). Stepwise
right-continuous best-so-far; integrate over [first eval, budget]. This is
an *explicit study-level AOCC proxy*, not a claim to match any specific
COCO-provided quality indicator. Each task must have validated error q.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def analyze(hist:pd.DataFrame, targets=(1e-2,1e-5,1e-8)):
    required={'setting','task','run_id','evaluations','best_so_far_error','budget'}
    if absent:=required-set(hist):raise ValueError('Missing: '+str(sorted(absent)))
    hist=hist.copy()
    for c in ('evaluations','best_so_far_error','budget'):
        hist[c]=pd.to_numeric(hist[c],errors='raise')
        if not np.isfinite(hist[c]).all() or (hist[c]<0).any():raise ValueError(f'non-finite/negative {c}')
    rows=[]
    for (setting,task,runid),g in hist.groupby(['setting','task','run_id'],sort=True):
        g=g.sort_values('evaluations')
        if g.evaluations.duplicated().any():raise ValueError('Duplicate evaluation point')
        e=g.evaluations.to_numpy();q=g.best_so_far_error.to_numpy();budgets=g.budget.unique()
        if len(budgets)!=1:raise ValueError('budget inconsistent within run')
        B=float(budgets[0])
        if e[0] < 1 or e[-1]>B or (np.diff(q)>1e-10).any():
            raise ValueError('Histories need monotone best-so-far, first eval>=1, and no values beyond B')
        actual_last_eval = float(e[-1])
        if e[-1] < B:
            # A virtual plateau allows comparison at a fixed budget after native early termination.
            # It is not an additional objective evaluation and never changes evaluations-used data.
            e=np.append(e,B); q=np.append(q,q[-1])
        # Interval [e[k], e[k+1]) uses last observed best-so-far q[k].
        z=np.clip((2-np.log10(q+1e-12))/14,0.,1.)
        auc=np.sum(z[:-1]*np.diff(e))/(B-e[0]) if B>e[0] else float(z[0])
        entry={'setting':setting,'task':task,'run_id':runid,'ao_cc_fixed_log_score':auc,'budget':B,'first_eval':e[0],'last_actual_eval':actual_last_eval}
        for target in targets:
            valid=np.flatnonzero(q<=target)
            entry[f'first_hit_{target:g}']=float(e[valid[0]]) if len(valid) else np.nan
        rows.append(entry)
    byrun=pd.DataFrame(rows)
    sums=[]
    for (setting,task),g in byrun.groupby(['setting','task'],sort=True):
        entry={'setting':setting,'task':task,'n_runs':len(g),'mean_ao_cc':g.ao_cc_fixed_log_score.mean(),'median_ao_cc':g.ao_cc_fixed_log_score.median()}
        for target in targets:
            vals=g[f'first_hit_{target:g}'];success=vals.notna();n=int(success.sum())
            # ERT = (sum successful hit times + sum budget for failed trials) / # successes
            entry[f'success_{target:g}']=n/len(g)
            entry[f'ert_{target:g}']=(vals[success].sum()+g.loc[~success,'budget'].sum())/n if n else np.inf
        sums.append(entry)
    return byrun,pd.DataFrame(sums)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output_prefix',required=True,type=Path);a=p.parse_args()
    byrun,summary=analyze(pd.read_csv(a.input))
    a.output_prefix.parent.mkdir(parents=True,exist_ok=True)
    byrun.to_csv(str(a.output_prefix)+'_runs.csv',index=False)
    summary.to_csv(str(a.output_prefix)+'_summary.csv',index=False)
    print('Saved run histories and task success/ERT/AOCC summary:',str(a.output_prefix))
