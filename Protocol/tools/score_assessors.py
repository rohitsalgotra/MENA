#!/usr/bin/env python3
"""Nominal inter-rater alpha, observed agreement, case-bootstrap confidence intervals.

Single statistic per field; do not treat case-rater cells as independent cases.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

FIELDS=['T1','T2','T2_relation','T3','T4','T5','T6','T7','N3_gate']

def agreement(frame:pd.DataFrame, field:str):
    counts={};total_pairs=0;disagree_pairs=0;total=0
    for _,g in frame.groupby('case_id'):
        labels=[str(v).strip() for v in g[field] if str(v).strip()]
        n=len(labels)
        if n<2:continue
        total+=n
        for l in labels: counts[l]=counts.get(l,0)+1
        pairs=n*(n-1)//2
        same=sum(c*(c-1)//2 for c in pd.Series(labels).value_counts().tolist())
        disagree_pairs+=pairs-same;total_pairs+=pairs
    if total_pairs==0 or total<2:return (float('nan'),float('nan'))
    raw=1-disagree_pairs/total_pairs
    do=1-raw
    de=1-sum(v*(v-1) for v in counts.values())/(total*(total-1))
    alpha=1-do/de if de>0 else (1.0 if do==0 else float('nan'))
    return (float(alpha),float(raw))

def summarize(df:pd.DataFrame,bs=3000,seed=20261117):
    rng=np.random.default_rng(seed)
    ids=df.case_id.unique()
    result=[]
    for field in FIELDS:
        if field not in df:continue
        point,raw=agreement(df,field)
        bvals=[]
        for _ in range(bs):
            chosen=rng.choice(ids,size=len(ids),replace=True)
            # assign a unique resampled case id to prevent accidental merging
            boot=pd.concat([df[df.case_id==cid].assign(case_id=f'b{k}') for k,cid in enumerate(chosen)],ignore_index=True)
            value,_=agreement(boot,field)
            if np.isfinite(value):bvals.append(value)
        lo,hi=(np.quantile(bvals,[.025,.975]) if bvals else [np.nan,np.nan])
        result.append({'field':field,'cases':len(ids),'raters':df.rater_id.nunique(),'observed_agreement':raw,'krippendorff_alpha_nominal':point,'case_bootstrap_95_lo':lo,'case_bootstrap_95_hi':hi,'valid_bootstraps':len(bvals)})
    return pd.DataFrame(result)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--bootstrap',type=int,default=3000);a=p.parse_args()
    df=pd.read_csv(a.input,keep_default_na=False)
    if df.duplicated(['case_id','rater_id']).any():raise ValueError('Duplicate case-rater scores')
    out=summarize(df,bs=a.bootstrap);a.output.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.output,index=False);print(out.to_string(index=False))
