"""Reapply the T3 classification to each subset of the seven study methods."""
import pandas as pd,numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
x=pd.read_csv(base/'input/rank_tests.csv').query("level=='cluster'").copy()
l=pd.read_csv(base/'input/layers.csv')
e=pd.read_csv(base/'input/effects.csv').set_index('algorithm')
names=list(e.index)
x['code']=x.variant.map(dict(no_novel_operator='N',generic_phase='G',root_mapped='R'))
assert len(x)==20 and set(x.algorithm)==set(names)
x['delta']=[e.at[a,k] for a,k in zip(x.algorithm,x.code)]
x['adverse']=[(l.loc[(l.algorithm==a)&(l.variant==v),'shift']<0).any() for a,v in zip(x.algorithm,x.variant)]
def decision(q):
 pos=((q.adjusted<.05)&(q.delta>.05)&(q.low>0)&~q.adverse)
 neg=((q.adjusted<.05)&(q.delta<-.05)&(q.high<0))
 if pos.all():return 'Supported'
 if pos.any():return 'Mixed' if neg.any() else 'Partial'
 return 'Not supported' if neg.any() else 'Inconclusive'
rows=[];tests=[]
for i in range(127,0,-1):
 group=[a for j,a in enumerate(names) if i>>j&1]
 t=x[x.algorithm.isin(group)].sort_values('p').copy()
 t['adjusted']=(t.p*np.arange(len(t),0,-1)).cummax().clip(upper=1)
 if i==127:assert np.allclose(t.adjusted,t.holm,atol=1e-16)
 t['portfolio']='+'.join(group)
 tests.append(t)
 for a,q in t.groupby('algorithm'):
  rows.append([i,t.portfolio.iloc[0],len(group),len(t),a,decision(q)])
r=pd.DataFrame(rows,columns='mask portfolio size tests algorithm T3'.split())
r['baseline']=r.algorithm.map(r[r['mask']==127].set_index('algorithm').T3)
r['retained']=r.T3==r.baseline
assert len(r)==448 and r.retained.sum()==416
assert set(r.loc[~r.retained,'algorithm'])=={'mpa'}
r.to_csv(base/'results/T3_decisions.csv',index=False)
pd.concat(tests).to_csv(base/'results/T3_tests.csv',index=False)
print(r.groupby(['algorithm','T3']).size())
