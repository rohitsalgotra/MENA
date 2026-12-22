#!/usr/bin/env python3
"""Generate original-run reliability and QC figures from derived CSVs (local)."""
import argparse,csv,json,collections
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    qc=json.load((args.input/'original_quality_control.json').open())
    order=['classical','transformed','engineering','cec2017','bbob']
    tasks={'classical':18,'transformed':6,'engineering':3,'cec2017':56,'bbob':240}
    plt.figure(figsize=(8.5,3.6));plt.barh(order,[tasks[x] for x in order]);plt.xlabel('Valid benchmark tasks');plt.title('Original MENA study — validated task coverage (323 tasks)')
    for i,fam in enumerate(order):plt.text(tasks[fam]+2,i,str(tasks[fam]),va='center',fontsize=9)
    plt.xlim(0,270);plt.tight_layout();plt.savefig(args.out/'original_task_coverage.png',dpi=200);plt.savefig(args.out/'original_task_coverage.svg');plt.close()
    early={r['benchmark_family']:r['runs'] for r in qc['early_stop_by_benchmark_algorithm']};rates=[early.get(fam,0)/(tasks[fam]*30) for fam in order]
    plt.figure(figsize=(8.5,3.7));plt.barh(order,[x*100 for x in rates]);plt.xlim(0,110);plt.xlabel('CMA-ES runs ending before nominal budget (%)');plt.title('Original MENA study — observed CMA-ES early stops')
    for i,(v,fam) in enumerate(zip(rates,order)):
        plt.text(v*100+1,i,'%d/%d'%(early.get(fam,0),tasks[fam]*30),va='center',fontsize=9)
    plt.tight_layout();plt.savefig(args.out/'original_cma_early_stops.png',dpi=200);plt.savefig(args.out/'original_cma_early_stops.svg');plt.close()
    setting={}
    with (args.input/'original_stratified_reliability.csv').open() as fp:
        for r in csv.DictReader(fp):
            if r['variant']=='full' and r['benchmark_family']=='classical':setting.setdefault(r['algorithm'],[]).append(r)
    # Use weighted 18+4 verified tasks from original per-task table, not only classical.
    full=collections.defaultdict(list)
    with (args.input/'original_per_task_30run_reliability.csv').open() as fp:
        for r in csv.DictReader(fp):
            if r['variant']=='full' and r['reference_type']=='source_exact_zero':full[r['algorithm']].append(float(r['success_1e-8']))
    items=sorted(((a,sum(v)/len(v),len(v)) for a,v in full.items()),key=lambda r:-r[1])
    if any(n!=22 for _,_,n in items):raise RuntimeError('Expected 22 certified-reference tasks per algorithm')
    fig,ax=plt.subplots(figsize=(10,4.1));ax.bar([x[0] for x in items],[x[1]*100 for x in items]);ax.set_ylim(0,105)
    ax.set_ylabel('Mean task success rate at $10^{-8}$ (%)');ax.set_title('Original MENA — 22 source-zero tasks only (30 runs/task)')
    plt.setp(ax.get_xticklabels(),rotation=45,ha='right');fig.tight_layout();fig.savefig(args.out/'original_verified_target_success_full_algorithms.png',dpi=200);fig.savefig(args.out/'original_verified_target_success_full_algorithms.svg');plt.close(fig)
    # 21 reductions × 323 task-level Cliff effects, no pooling of objective values.
    frac=collections.defaultdict(list)
    with (args.input/'original_runlevel_distribution_tests.csv').open() as fp:
        for r in csv.DictReader(fp):frac[(r['algorithm'],r['reduction_variant'])].append(float(r['cliffs_delta_full_better_positive']))
    algs=['gwo','woa','hho','mpa','sma','eo','rime'];reds=['no_novel_operator','generic_phase','root_mapped']
    vals=[[100*sum(v>0 for v in frac[(a,r)])/len(frac[(a,r)]) for r in reds] for a in algs]
    fig,ax=plt.subplots(figsize=(8.6,5.0));im=ax.imshow(vals,vmin=0,vmax=100,aspect='auto')
    ax.set_yticks(range(len(algs)));ax.set_yticklabels(algs);ax.set_xticks(range(len(reds)));ax.set_xticklabels(['Remove operator','Generic phase','Root mapping'])
    ax.set_title('Original MENA — fraction of tasks favoring full implementation')
    for i,a in enumerate(algs):
        for j,r in enumerate(reds):
            v=vals[i][j];ax.text(j,i,'%.0f%%'%v,ha='center',va='center',color='white' if 20<=v<75 else 'black',fontsize=10)
    fig.colorbar(im,ax=ax,label='Tasks with positive Cliff effect (%)')
    fig.text(.5,.015,'323 tasks per cell; unpaired runs; descriptive only (related BBOB tasks are not independent).',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.04,1,1));fig.savefig(args.out/'original_full_vs_reduction_runlevel_effects.png',dpi=200);fig.savefig(args.out/'original_full_vs_reduction_runlevel_effects.svg');plt.close(fig)
    print('Original figures complete:',len(list(args.out.glob('*.png'))),'PNGs',len(list(args.out.glob('*.svg'))),'SVGs')
if __name__=='__main__':main()
