#!/usr/bin/env python3
"""Conservative T3 analysis on *log-error block effects*, never rank shifts.

Bootstrap is at declared block level; family hierarchy must be justified in protocol.
For original BBOB analysis, instances must first be aggregated to f/d blocks.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

NEEDED={'case_id','intervention','block_id','function_id','layer','delta_log10','is_informative'}

def holm(ps):
    p=np.asarray(ps,dtype=float)
    order=np.argsort(p);out=np.zeros(len(p));prev=0.0
    for i,j in enumerate(order):
        prev=max(prev,min(1.,p[j]*(len(p)-i)));out[j]=prev
    return out

def ci_mean(x,rng,n_boot=10000):
    x=np.asarray(x,dtype=float)
    if len(x)<2: return (np.nan,np.nan)
    means=np.empty(n_boot)
    for k in range(n_boot):means[k]=rng.choice(x,size=len(x),replace=True).mean()
    return np.quantile(means,[0.025,0.975])

def summarize(raw:pd.DataFrame,eta=.05,seed=20261117,n_boot=10000):
    missing=NEEDED-set(raw)
    if missing:raise ValueError('Missing '+str(sorted(missing)))
    if raw.duplicated(['case_id','intervention','block_id']).any():raise ValueError('Duplicate case/intervention/block')
    raw=raw.copy()
    raw['delta_log10']=pd.to_numeric(raw.delta_log10,errors='coerce')
    if not np.isfinite(raw.delta_log10).all():raise ValueError('Invalid delta_log10')
    raw['is_informative']=raw.is_informative.astype(str).str.lower().isin({'true','1','yes'})
    # Preregistered effects: block-level main; function-level sensitivity, never independent runs
    rng=np.random.default_rng(seed)
    entries=[]
    for (case,intervention),df in raw.groupby(['case_id','intervention'],sort=True):
        informative=bool(df.is_informative.all())
        if df.is_informative.nunique()>1:raise ValueError('Inconsistent informativeness')
        x=df.delta_log10.to_numpy()
        f=df.groupby('function_id',as_index=False)['delta_log10'].mean().delta_log10.to_numpy()
        lo,hi=ci_mean(x,rng,n_boot)
        flo,fhi=ci_mean(f,rng,n_boot)
        wil_p=1. if np.allclose(x,0) else float(stats.wilcoxon(x,alternative='two-sided',zero_method='wilcox',method='auto').pvalue)
        by_layer=[]
        for lname,g in df.groupby('layer'):
            ll,lh=ci_mean(g.delta_log10,rng,n_boot)
            by_layer.append({'layer':str(lname),'mean':float(g.delta_log10.mean()),'ci_lo':float(ll),'ci_hi':float(lh)})
        # A material reversal is an adverse layer CI entirely below zero and beyond eta in magnitude.
        reversal=any(q['mean']<(-eta) and q['ci_hi']<0 for q in by_layer)
        entries.append({'case_id':case,'intervention':intervention,'informative':informative,'blocks':len(x),'functions':len(f),'mean_delta_log10':x.mean(),'median_delta_log10':np.median(x),'95ci_lo':lo,'95ci_hi':hi,'function_sensitivity_mean':f.mean(),'function_ci_lo':flo,'function_ci_hi':fhi,'wilcoxon_two_sided_p':wil_p,'reversal_layer':reversal,'layers':';'.join(z['layer'] for z in by_layer)})
    out=pd.DataFrame(entries)
    valid=out.informative
    out['holm_p']=np.nan
    if valid.any():out.loc[valid,'holm_p']=holm(out.loc[valid,'wilcoxon_two_sided_p'].tolist())
    out['T3_control_result']='noninformative'
    for idx,row in out.loc[valid].iterrows():
        if row['mean_delta_log10']>eta and row['95ci_lo']>0 and row['holm_p']<.05 and not row['reversal_layer']:
            result='supported_full'
        elif row['mean_delta_log10']< -eta and row['95ci_hi']<0 and row['holm_p']<.05:
            result='supported_reduction'
        else:result='inconclusive'
        out.at[idx,'T3_control_result']=result
    group=[]
    for case,grp in out.groupby('case_id',sort=True):
        labels=grp.loc[grp.informative,'T3_control_result'].tolist()
        if not labels: status='Inconclusive'
        elif all(z=='supported_full' for z in labels):status='Supported'
        elif 'supported_full' in labels and 'supported_reduction' in labels:status='Mixed'
        elif 'supported_reduction' in labels:status='Not supported'
        elif 'supported_full' in labels:status='Partial'
        else:status='Inconclusive'
        group.append((case,status))
    mapping=dict(group)
    out['T3_case_status']=out.case_id.map(mapping)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--bootstrap',type=int,default=10000);a=p.parse_args()
    out=summarize(pd.read_csv(a.input),n_boot=a.bootstrap)
    a.output.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.output,index=False);print(out[['case_id','intervention','blocks','mean_delta_log10','holm_p','T3_control_result','T3_case_status']].to_string(index=False))
