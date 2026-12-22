"""Rebuild task summaries from the parent supplementary runs.zip."""
from pathlib import Path
import sys,zipfile
import pandas as pd
p=Path(__file__).resolve().parent/'input'
with zipfile.ZipFile(sys.argv[1]) as z:
 d=pd.read_csv(z.open('MENA_original_377910_valid_runs.csv'),usecols='algorithm variant benchmark_family problem dim best_f runtime_sec evaluations'.split())
assert len(d)==377910
d=d[d.variant=='full'].copy()
d['block']=d.benchmark_family+'|'+d.problem.str.replace(r'_i\d+$','',regex=True)+'|'+d.dim.astype(str)
a=d.groupby(['block','problem','algorithm'])
assert a.size().eq(30).all()
x=a.best_f.agg(['mean','median','std','max'])
x['iqr']=a.best_f.quantile(.75)-a.best_f.quantile(.25)
x['q90']=a.best_f.quantile(.9)
x['time']=a.runtime_sec.median()
x['fe']=a.evaluations.mean()
u=d[d.benchmark_family.isin(['classical','transformed']) & d.problem.ne('schwefel')].copy()
assert u.block.nunique()==22 and u.problem.nunique()==11
for j in (3,5,8):
 x['sr'+str(j)]=u.best_f.clip(lower=0).le(10.**-j).groupby([u.block,u.problem,u.algorithm]).mean()
x.to_csv(p/'tasks.csv.gz',compression={'method':'gzip','mtime':0})
