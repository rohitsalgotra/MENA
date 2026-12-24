from pathlib import Path
import pandas as pd,zipfile,sys
p=Path(sys.argv[1])
with zipfile.ZipFile(p) as z:
 d=pd.read_csv(z.open('MENA_original_377910_valid_runs.csv'),usecols='algorithm variant benchmark_family problem dim seed best_f runtime_sec evaluations stagnation_fraction'.split())
d=d[d.variant=='full'].copy()
k=['benchmark_family','problem','dim','algorithm']
assert len(d)==174420 and d.groupby(k).size().eq(30).all() and not d.duplicated(k+['seed']).any()
d['cost']=1e5*d.runtime_sec/d.evaluations
s=d.groupby(k).agg(y=('best_f','median'),cost=('cost','median'),stag=('stagnation_fraction','mean'),runs=('seed','size'))
s.to_csv('input/tasks.csv.gz')
