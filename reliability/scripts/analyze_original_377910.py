#!/usr/bin/env python3
"""MENA original (377,910 finite runs) — strict, read-only, stdlib-only analysis.

Preserves source files. Unverified BBOB/CEC/engineering success flags are NOT
claimed as calibrated success. Objective offsets are never pooled across tasks.
Usage: python3 analyze_original_377910.py --archive recovered.zip --out new_results_dir
"""
import argparse,csv,hashlib,io,json,math,os,statistics,sys,zipfile
from collections import defaultdict,Counter
from pathlib import Path
VALID='MENA_original_377910_valid_runs.csv'
EXCLUDED='MENA_excluded_2340_nonfinite_CEC_runs.csv'
RANGES=[('1e-3',1e-3),('1e-5',1e-5),('1e-8',1e-8)]
FIELDS=['benchmark_family','problem','dim','algorithm','variant','runs','mean_best_f','median_best_f','sd_best_f','q25_best_f','q75_best_f','iqr_best_f','worst_best_f','best_best_f','median_runtime_sec','mean_runtime_sec','median_evaluations','mean_evaluations','mean_full_budget_fraction','early_stopped_runs','mean_stagnation_fraction','reference_type','success_1e-3','success_1e-5','success_1e-8','success_1e-8_wilson_low','success_1e-8_wilson_high','reported_success_1e-8_mean_UNVERIFIED']

def quantile(a,p):
    if not a:return float('nan')
    q=sorted(a);loc=(len(q)-1)*p;lo=int(loc);hi=min(lo+1,len(q)-1);return q[lo]+(q[hi]-q[lo])*(loc-lo)
def safe_float(s):
    try:return float(s)
    except (ValueError,TypeError):return float('nan')
def wilson(k,n,z=1.95996398454):
    phat=k/n;denom=1+z*z/n;center=(phat+z*z/(2*n))/denom
    half=z*math.sqrt(phat*(1-phat)/n+z*z/(4*n*n))/denom
    return center-half,center+half

def sha256_stream(file):
    h=hashlib.sha256();size=0
    while True:
        chunk=file.read(1024*1024)
        if not chunk:break
        size+=len(chunk);h.update(chunk)
    return h.hexdigest(),size

def open_csv(z,member):return csv.DictReader(io.TextIOWrapper(z.open(member),encoding='utf-8',newline=''))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    if not a.archive.is_file():raise SystemExit('Missing original archive')
    if a.out.exists() and any(a.out.iterdir()):raise SystemExit('Refusing to overwrite populated output directory: %s'%a.out)
    a.out.mkdir(parents=True,exist_ok=True)
    by_setting=defaultdict(list);seen=set();family=Counter();status=Counter();task_counts=Counter();groups=Counter();invalid=Counter();early_by_family_alg=Counter();run_count=0
    source_columns=[];quality=Counter();source_manifest=None;excluded_rows=0
    with zipfile.ZipFile(str(a.archive)) as z:
        source_manifest=json.loads(z.read('manifest.json').decode())
        for member in [VALID,EXCLUDED]:
            expected=source_manifest['outputs']['valid' if member==VALID else 'excluded']['sha256']
            with z.open(member) as f: got,_=sha256_stream(f)
            if got!=expected:raise RuntimeError('Source member checksum mismatch: '+member)
        reader=open_csv(z,VALID);source_columns=list(reader.fieldnames)
        for r in reader:
            run_count+=1
            fam=r['benchmark_family'];task=(fam,r['problem'],int(r['dim']));setting=(r['algorithm'],r['variant']);g=task+setting
            key=g+(str(r['seed']),)
            if key in seen:raise ValueError('Duplicate run key: '+str(key))
            seen.add(key)
            f=safe_float(r['best_f']);err=safe_float(r['error']);runtime=safe_float(r['runtime_sec']);budget=safe_float(r['budget']);evals=safe_float(r['evaluations']);stag=safe_float(r['stagnation_fraction'])
            for name,val in [('best_f',f),('error',err),('runtime',runtime),('budget',budget),('evaluations',evals)]:
                if not math.isfinite(val):quality['nonfinite_'+name]+=1
            if not math.isfinite(f) or not math.isfinite(err):raise ValueError('Nonfinite supposedly valid record')
            if math.isfinite(f) and f < -1e-6 and fam in ('classical','transformed') and r['problem']!='schwefel':raise ValueError('Negative best_f for zero-optimum task: '+str(key))
            if evals>budget+1e-5:quality['overbudget']+=1
            if evals<budget:early_by_family_alg[(fam,r['algorithm'])]+=1;quality['early_stop']+=1
            if r['status']!='ok':quality['status_nonok']+=1
            if math.isnan(stag):quality['missing_stagnation']+=1
            family[fam]+=1;status[r['status']]+=1;task_counts[task]+=1;groups[g]+=1
            reported=float(r.get('success_1e_8') or 'nan')
            by_setting[g].append((f,runtime,evals,budget,stag,reported))
        for r in open_csv(z,EXCLUDED):
            excluded_rows+=1
            bad=(r['benchmark_family'],r['problem'],int(r['dim']))
            invalid[bad]+=1
            if math.isfinite(safe_float(r['best_f'])) or math.isfinite(safe_float(r['error'])):quality['excluded_finite_suspicious']+=1
            if r['status']=='ok':quality['excluded_status_ok']+=1
    if run_count!=377910 or len(by_setting)!=12597 or len(task_counts)!=323 or len(seen)!=run_count:raise ValueError('Historical coverage discrepancy')
    if any(v!=30 for v in groups.values()):raise ValueError('Incorrect per-setting 30-run coverage')
    if any(v!=1170 for v in task_counts.values()):raise ValueError('Incorrect 39-setting task coverage')
    if excluded_rows!=2340:raise ValueError('Unexpected excluded-row count')
    setting_summary=defaultdict(list);family_summary=defaultdict(list)
    dest=a.out/'original_per_task_30run_reliability.csv'
    with dest.open('w',newline='',encoding='utf8') as file:
        w=csv.DictWriter(file,fieldnames=FIELDS);w.writeheader()
        for g,rows in sorted(by_setting.items()):
            fam,problem,dim,alg,var=g
            arr=[r[0] for r in rows];rt=[r[1] for r in rows];ev=[r[2] for r in rows];bu=[r[3] for r in rows]
            verified=fam in ('classical','transformed') and problem!='schwefel'
            succ={}
            for label,tol in RANGES:
                succ[label]=sum(v<=tol for v in arr)/len(arr) if verified else None
            k8=sum(v<=1e-8 for v in arr) if verified else None
            low,high=wilson(k8,len(arr)) if verified else (None,None)
            stag=[r[4] for r in rows if math.isfinite(r[4])]
            rep=[r[5] for r in rows if math.isfinite(r[5])]
            row={'benchmark_family':fam,'problem':problem,'dim':dim,'algorithm':alg,'variant':var,
              'runs':len(rows),'mean_best_f':statistics.mean(arr),'median_best_f':statistics.median(arr),
              'sd_best_f':statistics.stdev(arr),'q25_best_f':quantile(arr,.25),'q75_best_f':quantile(arr,.75),
              'iqr_best_f':quantile(arr,.75)-quantile(arr,.25),'worst_best_f':max(arr),'best_best_f':min(arr),
              'median_runtime_sec':statistics.median(rt),'mean_runtime_sec':statistics.mean(rt),
              'median_evaluations':statistics.median(ev),'mean_evaluations':statistics.mean(ev),
              'mean_full_budget_fraction':sum(x==y for x,y in zip(ev,bu))/len(rows),
              'early_stopped_runs':sum(x<y for x,y in zip(ev,bu)),
              'mean_stagnation_fraction':statistics.mean(stag) if stag else None,
              'reference_type':'source_exact_zero' if verified else 'not_verified',
              'success_1e-3':succ['1e-3'],'success_1e-5':succ['1e-5'],'success_1e-8':succ['1e-8'],
              'success_1e-8_wilson_low':low,'success_1e-8_wilson_high':high,
              'reported_success_1e-8_mean_UNVERIFIED':statistics.mean(rep) if rep else None}
            w.writerow(row);setting_summary[(fam,alg,var)].append(row);family_summary[fam].append(row)
    summary_fields=['benchmark_family','algorithm','variant','tasks','runs','median_within_task_sd_best_f','median_within_task_iqr_best_f','fraction_tasks_any_early_stop','total_early_stop_runs','median_task_runtime_sec','eligible_target_tasks','mean_validated_success_1e-8','note']
    with (a.out/'original_stratified_reliability.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=summary_fields);w.writeheader()
        for (fam,alg,var),rows in sorted(setting_summary.items()):
            valid=[r for r in rows if r['reference_type']=='source_exact_zero']
            w.writerow({'benchmark_family':fam,'algorithm':alg,'variant':var,
                'tasks':len(rows),'runs':sum(r['runs'] for r in rows),
                'median_within_task_sd_best_f':statistics.median(r['sd_best_f'] for r in rows),
                'median_within_task_iqr_best_f':statistics.median(r['iqr_best_f'] for r in rows),
                'fraction_tasks_any_early_stop':sum(r['early_stopped_runs']>0 for r in rows)/len(rows),
                'total_early_stop_runs':sum(r['early_stopped_runs'] for r in rows),
                'median_task_runtime_sec':statistics.median(r['median_runtime_sec'] for r in rows),
                'eligible_target_tasks':len(valid),'mean_validated_success_1e-8':statistics.mean(r['success_1e-8'] for r in valid) if valid else None,
                'note':'Raw objective units; do not rank across heterogeneous tasks. Success unavailable where optimum not independently verified.'})
    qc={'source_archive':a.archive.name,'valid_source_sha256':source_manifest['outputs']['valid']['sha256'],
        'excluded_source_sha256':source_manifest['outputs']['excluded']['sha256'],
        'source_columns':source_columns,'valid_runs':run_count,'nonfinite_excluded':excluded_rows,'total_generated':run_count+excluded_rows,
        'unique_run_keys':len(seen),'tasks':len(task_counts),'settings':len({(g[3],g[4]) for g in by_setting}),
        'task_setting_groups':len(by_setting),'replicates_per_group':30,'status_counts':dict(status),
        'valid_runs_by_benchmark':dict(sorted(family.items())),
        'excluded_tasks':[{'benchmark_family':k[0],'problem':k[1],'dimension':k[2],'excluded_runs':v} for k,v in sorted(invalid.items())],
        'quality_flags':dict(sorted(quality.items())),
        'early_stop_by_benchmark_algorithm':[{'benchmark_family':k[0],'algorithm':k[1],'runs':v} for k,v in sorted(early_by_family_alg.items())],
        'verified_success_tasks':sum(fam in ('classical','transformed') and problem!='schwefel' for fam,problem,dim in task_counts),
        'verified_success_runs':sum(v for (fam,problem,dim),v in task_counts.items() if fam in ('classical','transformed') and problem!='schwefel'),
        'success_not_verified_for':['bbob','cec2017','engineering','schwefel'],
        'reference_handling':'Original BBOB error and success flags are unverified and not used. Source-zero optima used for classical/transformed except rounded Schwefel. Within-task best_f spread is valid without objective offset. CEC F17/F29 10D nonfinite records excluded and retained separately.',
        'convergence_histories':'NOT PRESENT IN ORIGINAL CSV — neither precise convergence curves nor anytime AUC can be reconstructed.'}
    (a.out/'original_quality_control.json').write_text(json.dumps(qc,indent=2,sort_keys=True)+'\n')
    with (a.out/'excluded_nonfinite_task_summary.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(['benchmark_family','problem','dimension','excluded_runs','status_ok_but_nonfinite'])
        for (fam,prob,dim),count in sorted(invalid.items()):w.writerow([fam,prob,dim,count,count])
    readme='''# MENA original 377,910-run reliability and quality-control analysis\n\nThis is an independently executed read-only analysis of the validated original run archive. Original raw experiment records are unchanged.\n\n- 380,250 original rows comprise 377,910 finite **valid** rows plus 2,340 nonfinite CEC2017 f17/f29 (10D) rows. These invalid records were labeled `status=ok` in the original source. They are retained separately, **not silently scored as failures or successes**.\n- 323 valid benchmark tasks × 39 algorithm settings × 30 seeds = 377,910 records, producing 12,597 task-setting groups.\n- Per-task SD (sample standard deviation), quartiles (linear interpolation), IQR, best/worst, wall-clock time and actual evaluation counts are computed from **all 30 individual runs**.\n- Success rates and Wilson intervals are calculated ONLY for the 22 tasks with source-supported zero optima (classical and transformed excluding rounded Schwefel). No BBOB/CEC/engineering success claims are made from unverified raw flags.\n- Raw `best_f` has task-dependent offsets; across-task raw SD, IQR and means are never pooled. The stratified table reports *median within-task* values for descriptive reference, **not global inferential rankings**.\n- The original archive does **not** include individual convergence traces. New 26,400-run ARES control campaign contains checkpoints and is analyzed separately.\n\nFiles: `original_per_task_30run_reliability.csv`, `original_stratified_reliability.csv`, `original_quality_control.json`, `excluded_nonfinite_task_summary.csv`.\n'''
    (a.out/'README.md').write_text(readme)
    print(json.dumps({'valid_runs':run_count,'excluded_nonfinite':excluded_rows,'tasks':len(task_counts),'groups':len(by_setting),'early_stops':quality['early_stop'],'verified_success_tasks':qc['verified_success_tasks'],'out':str(a.out)},indent=2))
if __name__=='__main__':main()
