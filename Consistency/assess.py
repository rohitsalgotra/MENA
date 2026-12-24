"""MENA review companion. Inputs and evidence conventions are documented in README.md."""
from pathlib import Path
import json,sys
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

def require(ok,msg):
    if not ok: raise ValueError(msg)

def holm(p):
    p=np.asarray(p); order=np.argsort(p)
    return np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)).clip(0,1)[np.argsort(order)]

def ranks(d,excluded,out):
    r=pd.read_csv(d/'ranks.csv')
    require(not r.isna().any().any() and np.isfinite(r.cluster_mean_variant_rank).all(),'invalid ranks')
    r['function']=r.cluster.str.replace(r'\|d\d+$','',regex=True)
    require(r.groupby('cluster').layer.nunique().max()==1,'ambiguous layer')
    rng={k:np.random.default_rng(20260723) for k in ['cluster','function']}
    algs='gwo woa hho mpa sma eo rime'.split()
    variants=['no_novel_operator','generic_phase','root_mapped']
    def ordered(seq,first): return [v for v in first if v in seq]+sorted(set(seq)-set(first))
    rows=[]; layers=[]
    for a in ordered(r.algorithm.unique(),algs):
        g=r[r.algorithm==a]
        m=g.pivot(index=['layer','function','cluster'],columns='variant',values='cluster_mean_variant_rank')
        require('full' in m and not m.isna().any().any() and len(m)>1,'incomplete matched ranks')
        m=m.sort_index(level=['layer','cluster'])
        f=m.groupby(level='function').mean()
        family=g.set_index('function').layer.str.replace(r'^BBOB-.*','BBOB',regex=True)
        f=f.loc[family[~family.index.duplicated()].rename('family').reset_index().sort_values(['family','function']).function]
        for v in ordered(m.drop(columns='full').columns,variants):
            x=m[v]-m.full
            for name,z in x.groupby(level='layer'):
                layers.append([a,v,name,len(z),z.mean()])
            for level,z in [('cluster',x),('function',f[v]-f.full)]:
                b=z.to_numpy()
                ci=np.quantile(rng[level].choice(b,(10000 if level=='cluster' else 20000,len(b))).mean(axis=1),[.025,.975])
                if [a,v] in excluded: continue
                p=wilcoxon(b,alternative='two-sided').pvalue if np.any(b) else 1.
                rows.append([a,v,level,len(b),b.mean(),*ci,p])
    s=pd.DataFrame(rows,columns='algorithm variant level n shift low high p'.split())
    s['holm']=s.groupby('level').p.transform(holm)
    s.to_csv(out/'rank_tests.csv',index=False)
    pd.DataFrame(layers,columns='algorithm variant layer blocks shift'.split()).to_csv(out/'layers.csv',index=False)
    return s

def t3(s,a,e):
    c=s[(s.algorithm==a)&(s.level=='cluster')].set_index('variant')
    require(set(e)==set(c.index) and len(e)>0,'supply an effect and reversal review per informative variant')
    votes={}
    for v,(effect,reversal) in e.items():
        require(np.isfinite(effect) and type(reversal)==bool,'invalid practical effect or reversal')
        t=c.loc[v]; vote='inconclusive'
        if t.holm<.05:
            if effect>.05 and t.low>0 and not reversal: vote='full'
            if effect<-.05 and t.high<0: vote='reduction'
        votes[v]=vote
    w=set(votes.values())
    label=('Supported' if w=={'full'} else 'Mixed' if {'full','reduction'}<=w else
           'Not supported' if 'reduction' in w else 'Partial' if 'full' in w else 'Inconclusive')
    return label,votes

def cost(d,a,out):
    r=pd.read_csv(d/'cost.csv.gz')
    r=r[r.algorithm==a].copy()
    k=['benchmark_family','problem','dim']
    require(len(r)>0 and not r.isna().any().any() and not r.duplicated(k+['variant','seed']).any(),'missing or duplicate cost records')
    x=r[['runtime_sec','evaluations','budget']]
    require(np.isfinite(x).all().all() and (x>0).all().all(),'invalid resources')
    require(r.groupby(k).budget.nunique().max()==1,'unmatched budgets')
    r['normalized']=1e5*r.runtime_sec/r.evaluations
    r['utilization']=100*r.evaluations/r.budget
    m=r.groupby(k+['variant'])[['runtime_sec','normalized','evaluations']].median()
    t=m.runtime_sec.unstack()
    require('full' in t and not t.isna().any().any(),'incomplete task pairs')
    summary=m.groupby('variant').median()
    summary['mean_budget_pct']=r.groupby('variant').utilization.mean()
    summary['median_full_ratio']=t.rdiv(t.full,axis=0).median()
    summary.to_csv(out/'cost_summary.csv')
    return len(t)

def audit(b,c):
    require(all(type(v)==bool for v in b.values()),'review T5 flags')
    if b['contradicted']: t='Not supported'
    elif b['material_reversal'] or not b['consistent_terminal']: t='Limited'
    elif b['families_functions_instances_dimensions'] and b['multiple_budgets_or_targets']: t='Strong'
    else: t='Moderate'
    keys='evaluations runtime memory tuning parameters implementation'.split()
    require(all(type(c[k])==bool for k in keys),'review cost flags')
    if all(c[k] for k in keys):
        require(c['comparison'] in ['neutral','favorable'],'complete costs require a supported comparison or manual review')
        u='Complete-'+c['comparison']
    elif c['runtime'] and c['evaluations']: u='Partial'
    else: u='Incomplete'
    return t,u

def gates(r):
    t=r['tests']; f=r['checks']
    require(all(type(v)==bool for v in f.values()),'complete claim flags')
    a=t['T1']=='Complete'; b=t['T2']=='Resolved'; c=t['T3']=='Supported'
    d=t['T4']=='Supported'; e=t['T5']=='Strong'; g=t['T6'] in ['Complete-neutral','Complete-favorable']
    h=t['T7'] in ['Documented','Replicated']
    rel=r['relation']
    require((b and rel in ['equivalent','reducible','distinct']) or (not b and rel=='open'),'inconsistent mapping')
    base=a and h and rel!='equivalent'
    common=base and b and c
    return dict(N0='description only' if f['naming_only'] else 'not invoked',
        N1=base and f['tuned_parent'] and f['sensitivity'],
        N2=common and f['constituents_and_alternatives'] and (e or t['T5']=='Moderate'),
        N3='contradicted' if rel in ['equivalent','reducible'] or f['verified_N3_contradiction'] else
           'supported' if common and rel=='distinct' and (d or e or g) else 'unresolved',
        N4=common and d and e and f['behavioral_utility'],
        N5=common and e and g and f['class_evidence'])

def run(d,out):
    out.mkdir(exist_ok=True,parents=True)
    r=json.loads((d/'record.json').read_text())
    a=r['algorithm']
    s=ranks(d,r['excluded'],out)
    t,v=t3(s,a,r['practical_and_reversal'])
    b,c=audit(r['robustness'],r['cost'])
    r['tasks_with_cost']=cost(d,a,out)
    r['tests'].update(T3=t,T5=b,T6=c)
    r.update(votes=v,decisions=gates(r))
    (out/'decision.json').write_text(json.dumps(r,indent=2))
    print(r['tests'],r['decisions'])
    return r
if __name__=='__main__': run(Path(sys.argv[1]),Path(sys.argv[2]))
