#!/usr/bin/env python3
"""Run-level reliability summaries. No fabricated anytime metrics from terminal scores."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def wilson(k,n,z=1.95996398454005):
    if not n:return (np.nan,np.nan)
    p=k/n; denom=1+z*z/n
    center=(p+z*z/(2*n))/denom
    half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    return center-half,center+half

def run_stats(df:pd.DataFrame):
    required=['setting','task','run_id','final_error','evaluations','wall_seconds']
    missing=set(required)-set(df)
    if missing:raise ValueError('Missing required fields: '+str(sorted(missing)))
    if df.duplicated(['setting','task','run_id']).any():raise ValueError('Duplicate setting/task/run_id')
    for c in ['final_error','evaluations','wall_seconds']:
        df[c]=pd.to_numeric(df[c],errors='coerce')
        if not np.isfinite(df[c]).all() or (df[c]<0).any():raise ValueError(c+' must be finite and nonnegative')
    outputs=[]
    for (setting,task),g in df.groupby(['setting','task'],sort=True):
        q=g.final_error;d={'setting':setting,'task':task,'n_runs':len(g),'mean_error':q.mean(),'sd_error':q.std(ddof=1),'median_error':q.median(),'q25_error':q.quantile(.25),'q75_error':q.quantile(.75),'worst_error':q.max(),'best_error':q.min(),'median_evals':g.evaluations.median(),'median_wall_s':g.wall_seconds.median(),'q25_wall_s':g.wall_seconds.quantile(.25),'q75_wall_s':g.wall_seconds.quantile(.75)}
        if 'peak_rss_mb' in g:
            m=pd.to_numeric(g.peak_rss_mb,errors='coerce')
            d['median_peak_rss_mb']=m.median()
        if 'target' in g and g.target.notna().all() and all(pd.to_numeric(g.target,errors='coerce')>=0):
            targets=pd.to_numeric(g.target)
            if targets.nunique()!=1:raise ValueError('Inconsistent target for setting/task '+str((setting,task)))
            successes=int((q<=targets.iloc[0]).sum());lo,hi=wilson(successes,len(q))
            d.update(target=targets.iloc[0],successes=successes,success_rate=successes/len(q),success_ci_low=lo,success_ci_high=hi)
        outputs.append(d)
    return pd.DataFrame(outputs)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    df=run_stats(pd.read_csv(a.input));a.output.parent.mkdir(parents=True,exist_ok=True);df.to_csv(a.output,index=False);print(f'Saved {len(df)} setting/task summaries to {a.output}; success-rate only if targets available.')
