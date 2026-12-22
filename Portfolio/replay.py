"""Exact subset ranks using integer pair contributions, including average ties."""
import numpy as np,pandas as pd
from pathlib import Path
base=Path(__file__).resolve().parent
o=base/'results';o.mkdir(exist_ok=True)
x=pd.read_csv(base/'input/tasks.csv.gz',float_precision='round_trip').set_index(['block','problem','algorithm'])
names=sorted(x.index.get_level_values('algorithm').unique())
n=len(names); assert n==18
B=((np.arange(1,2**n)[:,None]>>np.arange(n))%2).astype('int32')
size=B.sum(1)
rows=[];by=[]
for k in x:
 y=x[k].dropna().unstack().reindex(columns=names)
 assert not y.isna().any().any()
 sr=k.startswith('sr')
 if sr:y=-y
 w=y.to_numpy()
 count=y.groupby(level=0).transform('size').to_numpy()
 assert set(count)<={1,5} and len(y)==(22 if sr else 323)
 C=y.index.get_level_values(0).nunique()
 assert C==(22 if sr else 131)
 D=(np.sign(w[:,:,None]-w[:,None,:])*(5//count)[:,None,None]).sum(0).astype('int32')
 f=D.sum(1)
 scores=B@D.T
 scores[B==0]=1000000
 best=scores.min(1)
 original=y.rank(axis=1).groupby(level=0).mean().mean()
 assert np.allclose(original,9.5+f/(10*C))
 # Direct independent reranking of selected portfolios
 for idx in [6,21,372,5044,100332,234576,len(B)-1]:
  mask=B[idx].astype(bool)
  direct=y.loc[:,mask].rank(axis=1).groupby(level=0).mean().mean()
  assert np.allclose(direct,(1+size[idx])/2+scores[idx,mask]/(10*C))
 for i,a in enumerate(names):
  ok=(B[:,i]==1)&(size>1)
  diff=(scores<scores[:,i,None]).sum(1)!= (B@(f<f[i]).astype('int32'))
  lead=scores[:,i]==best
  def record(m):
   return [int(m.sum()),int((lead&m).sum()),int((m&~lead).sum()),int((diff&m).sum())]
  rows.append([k,a,C,original[a],-y.iloc[:,i].mean() if sr else None,f[i]==min(f),*record(ok)])
  for j in range(2,19):by.append([k,a,j,*record(ok&(size==j))])
cols=['eligible','first_or_tied','below_first','position_changed']
z=pd.DataFrame(rows,columns=['metric','method','blocks','full_rank','mean_success','leader']+cols)
z.to_csv(o/'summary.csv',index=False)
pd.DataFrame(by,columns=['metric','method','size']+cols).to_csv(o/'by_size.csv',index=False)
print(z[z.leader].to_string(index=False))
print(z[z.method.eq('rime')].position_changed.tolist())
