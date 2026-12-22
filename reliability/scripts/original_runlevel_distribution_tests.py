#!/usr/bin/env python3
"""Unpaired 30-vs-30 within-task MENA full-vs-reduction distribution analyses.

Critically, original full and reduction seed sets are disjoint in all 6,783
eligible task contrasts, so do NOT treat runs as paired. Tests are auxiliary
within-task diagnostics, not 6,783 independent benchmark replications.
"""
import argparse,collections,csv,io,math,zipfile,sys
from pathlib import Path
ALG=('gwo','woa','hho','mpa','sma','eo','rime')
RED=('no_novel_operator','generic_phase','root_mapped')

def mann_whitney(x,y):
    n=len(x);m=len(y)
    less=sum(a<b for a in x for b in y)
    more=sum(a>b for a in x for b in y)
    ties=n*m-less-more
    superiority=(less+0.5*ties)/(n*m)
    cliff=(less-more)/(n*m)
    u1=more+0.5*ties  # x larger than y
    N=n+m
    combined=sorted(list(x)+list(y))
    tally=[];k=0
    while k<N:
        j=k+1
        while j<N and combined[j]==combined[k]:j+=1
        tally.append(j-k);k=j
    variance=(n*m/12.0)*((N+1)-sum(t**3-t for t in tally)/(N*(N-1)))
    if variance<=0:p=1.0
    else:
        dev=abs(u1-n*m/2.0)
        z=max(0.0,(dev-0.5))/math.sqrt(variance)
        p=math.erfc(z/math.sqrt(2.0))
    return cliff,superiority,p,n*m-ties

def holm(ps):
    order=sorted(range(len(ps)),key=lambda i:ps[i]);out=[None]*len(ps);v=0
    for rank,idx in enumerate(order):
        v=max(v,min(1,(len(ps)-rank)*ps[idx]));out[idx]=v
    return out

def main():
    a=argparse.ArgumentParser();a.add_argument('--archive',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    if args.out.exists():raise SystemExit('Refusing to overwrite '+str(args.out))
    d=collections.defaultdict(dict)
    with zipfile.ZipFile(str(args.archive)) as z:
        src=csv.DictReader(io.TextIOWrapper(z.open('MENA_original_377910_valid_runs.csv'),encoding='utf8'))
        for r in src:
            if r['algorithm'] not in ALG:continue
            k=(r['benchmark_family'],r['problem'],int(r['dim']),r['algorithm'],r['variant'])
            seed=str(r['seed']);v=float(r['best_f'])
            if seed in d[k]:raise RuntimeError('Duplicate original seed '+str(k))
            d[k][seed]=v
    fields=['benchmark_family','problem','dimension','algorithm','reduction_variant','n_full','n_reduction','shared_seed_identifiers','median_full_best_f','median_reduction_best_f','median_full_minus_reduction','cliffs_delta_full_better_positive','probability_full_better_including_ties','mw_two_sided_p_normal_tie_corrected','mw_holm_p_within_task_3_reductions','interpretation']
    count=0;common=0;results=[]
    for fam,prob,dim,alg in sorted(set(k[:4] for k in d)):
        full=d[(fam,prob,dim,alg,'full')]
        candidate=[]
        for red in RED:
            alt=d[(fam,prob,dim,alg,red)]
            if len(full)!=30 or len(alt)!=30:raise RuntimeError('Unbalanced group')
            overlap=len(set(full)&set(alt));common+=overlap
            if overlap:raise RuntimeError('Contrary to inspected input, seeds shared')
            f=list(full.values());r=list(alt.values())
            effect,probability,p,_=mann_whitney(f,r)
            sfull=sorted(f);sred=sorted(r)
            delta=((sfull[14]+sfull[15])-(sred[14]+sred[15]))/2
            candidate.append({'benchmark_family':fam,'problem':prob,'dimension':dim,'algorithm':alg,'reduction_variant':red,
              'n_full':30,'n_reduction':30,'shared_seed_identifiers':overlap,
              'median_full_best_f':(sfull[14]+sfull[15])/2,'median_reduction_best_f':(sred[14]+sred[15])/2,
              'median_full_minus_reduction':delta,'cliffs_delta_full_better_positive':effect,
              'probability_full_better_including_ties':probability,
              'mw_two_sided_p_normal_tie_corrected':p,
              'mw_holm_p_within_task_3_reductions':None,
              'interpretation':'Unpaired independent-seed distribution test within fixed task. No global novelty or task-independence claim.'})
        adjusted=holm([r['mw_two_sided_p_normal_tie_corrected'] for r in candidate])
        for row,padj in zip(candidate,adjusted):row['mw_holm_p_within_task_3_reductions']=padj;results.append(row);count+=1
    if count!=6783:raise RuntimeError('Expected 6783 task-specific full/reduction contrasts; got %d'%count)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(results)
    print({'comparisons':count,'shared_seed_identifiers':common,'out':str(args.out)})
if __name__=='__main__':main()
