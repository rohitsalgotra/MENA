import pandas as pd, numpy as np
from assess import t3,audit,holm
d=pd.read_csv('input/tasks.csv.gz',float_precision='round_trip')
assert len(d)==323*18 and d.runs.eq(30).all()
d['layer']=np.where(d.benchmark_family=='bbob','BBOB'+d.dim.astype(str),np.where(d.benchmark_family=='cec2017','CEC','Core'))
d['block']=d.benchmark_family+'_'+d.problem.str.replace(r'_i\d+$','',regex=True)+'_'+d.dim.astype(str)
d['rank']=d.groupby(['benchmark_family','problem','dim']).y.rank()
b=d.groupby(['algorithm','layer','block'])['rank'].mean()
assert len(b)==131*18
s=b.groupby(level=[0,1]).mean().unstack()
s['low']=s.min(axis=1);s['high']=s.iloc[:,:4].max(axis=1)
u=d[d.benchmark_family.isin(['classical','transformed'])&d.problem.ne('schwefel')]
assert u.groupby('algorithm').size().eq(22).all()
s['stag_pct']=100*u.groupby('algorithm').stag.mean()
s['seconds_per_100k']=d.groupby('algorithm').cost.median()
s['runs']=d.groupby('algorithm').runs.sum()
s.to_csv('results/portfolio.csv')
print(s[['low','high','stag_pct','seconds_per_100k']].round(5).to_string())
c=pd.read_csv('input/criterion_agreement.csv').query("cohort=='human' and criterion in ['T1','T2_status','T3','T4','T5','T6','T7']").copy()
c['distinct_labels']=c.label_frequencies.str.count(';')+1
assert c.distinct_labels.tolist()==[3,3,5,2,3,2,1]
c.to_csv('results/expert.csv',index=False)
h=pd.read_csv('input/per_case_distributions.csv').query("cohort=='unaided'").groupby('criterion')[['matches','n']].sum()
assert h.matches.sum()==41 and h.n.sum()==48
h.to_csv('results/focused.csv')
# Deliberately constructed evidence changes. No alteration to archived data.
x=pd.read_csv('input/rank_tests.csv');effects=pd.read_csv('input/effects.csv').set_index('algorithm')
def grade(k,b):
 if k=='T1':return 'Complete' if b['generation_specified'] else 'Incomplete'
 if k=='T2':return 'Resolved' if b['verified_identity'] else 'Conditional'
 if k=='T4':return 'Descriptive' if b['diagnostics'] else 'Not assessed'
 if k=='T7':return 'Documented' if b['required_source_present'] else 'Incomplete'
 if k=='T3':
  z=x[x.level=='cluster'].copy()
  if b['adjusted_p']<.05:z=z[z.algorithm.isin(['gwo','mpa'])].copy()
  z['holm']=holm(z.p)
  assert np.isclose(z.loc[(z.algorithm=='mpa')&(z.variant=='no_novel_operator'),'holm'].item(),b['adjusted_p'])
  return t3(z,'mpa',{'no_novel_operator':[effects.at['mpa','N'],True],'root_mapped':[effects.at['mpa','R'],False]})[0]
 r=dict(consistent_terminal=True,contradicted=False,material_reversal=False,families_functions_instances_dimensions=True,multiple_budgets_or_targets=False)
 if k=='T5':r['consistent_terminal']=b['consistent_terminal']
 v=b.get('cost_records',True)
 cost=dict(evaluations=v,runtime=v,memory=False,tuning=False,parameters=False,implementation=False)
 return audit(r,cost)[int(k=='T6')]
tests=pd.read_csv('input/checks.csv')
for i,row in tests.iterrows():
 for j in ('before','after'):
  v=row[j]
  val={'yes':True,'no':False}.get(v)
  if val is None:val=float(v)
  y=grade(row.test,{row.field:val})
  assert y==row['expected_'+j]
  tests.loc[i,'observed_'+j]=y
tests.to_csv('results/checks.csv',index=False)
print('All 7 paired checks passed')
