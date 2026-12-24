#!/usr/bin/env python3
"""MENA v2 prospective mechanisms: complete, resumable, domain-labeled optimizer runs.
Run --pilot-sphere locally without cocoex. Full BBOB requires coco-experiment and cma.
Controls are illustrative structural mechanisms, NOT independently established novelty.
"""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,math,os,sys,tempfile,time,importlib.metadata
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
LEGACY=ROOT/'original_code/mena_extended_pipeline_cecbbob/mena_pipeline_extended.py'
spec=importlib.util.spec_from_file_location('mena_legacy_impl',str(LEGACY))
legacy=importlib.util.module_from_spec(spec);sys.modules[spec.name]=legacy;spec.loader.exec_module(legacy)

SETTINGS={
 'P01_DE_full','P01_attraction_reference',
 'P02_CMA_covariance','P02_diagonal_reference',
 'P03_archive_memory','P03_memoryless_reference',
 'B01_DE_full','B01_DE_F0','B02_hybrid','B02_constituent_A','B02_constituent_B'
}

def checkpoint_history(history, optimum, count=100):
    if not history: return []
    n=len(history)
    at=sorted(set([1,n,*np.unique(np.rint(np.geomspace(1,n,count)).astype(int)).tolist()]))
    return [{'evaluation':int(k),'best_f':float(history[k-1]), 'best_regret':(float(max(history[k-1]-optimum,0.)) if optimum is not None else None)} for k in at]

class LoggedEvaluator:
    def __init__(self, problem, budget):
        self.problem=problem;self.budget=int(budget);self.evals=0
        self.best_f=float('inf');self.trace=[]
    def one(self,x):
        if self.evals>=self.budget:raise RuntimeError('Evaluation budget exceeded')
        f=float(self.problem.evaluate(np.asarray(x,dtype=float)))
        if not math.isfinite(f):raise FloatingPointError('Nonfinite objective')
        self.evals+=1; self.best_f=min(self.best_f,f);self.trace.append(self.best_f)
        return f
    def pop(self,pop):return np.asarray([self.one(row) for row in pop])


def de_family(problem,budget,seed,setting,popsize=30):
    # Exact original DE rand/1/bin update and selection under setting *_DE_full
    # (same RNG ordering, same population update semantics). Variants explicitly
    # replace only the mutation kernel, retaining crossover and greedy selection.
    rng=np.random.default_rng(seed);ev=LoggedEvaluator(problem,budget)
    d=problem.dim;n=popsize
    if n<5:raise ValueError('DE needs at least 5 individuals')
    pop=rng.uniform(problem.lb,problem.ub,size=(n,d)); vals=ev.pop(pop)
    while ev.evals<budget:
        for i in range(n):
            ids=[k for k in range(n) if k!=i]
            a,b,c=rng.choice(ids,3,replace=False)
            if setting=='B01_DE_F0':
                mutant=pop[a] + 0.0*(pop[b]-pop[c])
            elif setting in ('P01_attraction_reference','B02_constituent_B'):
                elite=pop[int(np.argmin(vals))].copy()
                mutant=pop[i] + 0.5*(elite-pop[i])
            elif setting=='B02_hybrid':
                # Reference closure permits a Bernoulli mixture of two registered kernels.
                if rng.random()<0.5:
                    mutant=pop[a]+0.5*(pop[b]-pop[c])
                else:
                    elite=pop[int(np.argmin(vals))].copy()
                    mutant=pop[i]+0.5*(elite-pop[i])
            else:
                mutant=pop[a]+0.5*(pop[b]-pop[c])
            mask=rng.random(d)<0.9;mask[rng.integers(d)]=True
            trial=np.where(mask,mutant,pop[i]);trial=np.clip(trial,problem.lb,problem.ub)
            fv=ev.one(trial)
            if fv<vals[i]:pop[i],vals[i]=trial,fv
            if ev.evals>=budget:break
    return ev


def archive_family(problem,budget,seed,memory,popsize=30):
    # Non-elitist incumbent process: distinct archive states are reachable.
    # This is a constructed positive control, not a renamed published algorithm.
    rng=np.random.default_rng(seed);ev=LoggedEvaluator(problem,budget)
    x=rng.uniform(problem.lb,problem.ub,problem.dim)
    fx=ev.one(x);archive=x.copy();archive_f=fx
    sigma=0.10*(problem.ub-problem.lb)
    while ev.evals<budget:
        target=archive if memory else x
        candidate=np.clip(target+rng.normal(0,sigma,problem.dim),problem.lb,problem.ub)
        fc=ev.one(candidate)
        # Non-elitist step: proposal always becomes current state; archive stores best-ever.
        x,fx=candidate,fc
        if fc<archive_f:archive,archive_f=candidate.copy(),fc
    return ev


def cma_family(problem,budget,seed,diagonal,popsize=30):
    try:
        import cma
    except ImportError as e:
        raise RuntimeError('CMA control requires pip install cma') from e
    rng=np.random.default_rng(seed);ev=LoggedEvaluator(problem,budget)
    x0=rng.uniform(problem.lb,problem.ub,problem.dim)
    opts={'bounds':[problem.lb,problem.ub], 'seed':int(seed),
          'popsize':int(popsize), 'verbose':-9, 'CMA_diagonal':bool(diagonal)}
    # CMA uses finite generations; do not pass inf from partially exhausted budget.
    es=cma.CMAEvolutionStrategy(x0,0.2*(problem.ub-problem.lb),opts)
    while not es.stop() and ev.evals+popsize<=budget:
        xs=[np.clip(np.asarray(x,dtype=float),problem.lb,problem.ub) for x in es.ask()]
        vals=[ev.one(x) for x in xs]
        es.tell(xs,vals)
    ev.stop_reason = {str(k):str(v) for k,v in es.stop().items()} if es.stop() else {'budget_or_full_generation':str(ev.evals)}
    return ev



# MENA v2.4 evidence table: all 80 references validated against COCO exported xopt.
def load_verified_references(path, manifest):
    if importlib.metadata.version('coco-experiment') != '2.8.2':
        raise RuntimeError('COCO version drift; expected 2.8.2')
    path=Path(path)
    metadata_path=path.with_suffix('.metadata.json')
    meta=json.loads(metadata_path.read_text())
    manifest_hash=sha256(manifest)
    ref_hash=sha256(path)
    metadata_hash=sha256(metadata_path)
    if meta.get('manifest_sha256')!=manifest_hash or meta.get('reference_csv_sha256')!=ref_hash:
        raise ValueError('Verified reference table does not match current manifest/hash')
    if (meta.get('number_of_verified_tasks')!=80 or meta.get('all_final_targets_hit') is not True
        or meta.get('coco_experiment_version')!='2.8.2'):
        raise ValueError('Reference audit metadata is not fully verified')
    with Path(manifest).open(newline='') as f:
        manifest_rows=list(csv.DictReader(f))
    keys={(r['task_id'],int(r['function_id']),int(r['dimension']),int(r['instance'])) for r in manifest_rows}
    if len(manifest_rows)!=26400 or len(keys)!=80 or {v[2] for v in keys}!={10,20}:
        raise ValueError('Unexpected v2.3 manifest structure')
    fopts={}
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            key=(r['task_id'],int(r['function_id']),int(r['dimension']),int(r['instance']))
            if key not in keys or key[0] in fopts:
                raise ValueError(f'Unknown or duplicated BBOB reference: {key}')
            if str(r.get('final_target_hit_at_xopt','')).lower()!='true':
                raise ValueError(f'No verified COCO target at xopt: {key}')
            if r.get('coco_problem_id') != f"bbob_f{key[1]:03d}_i{key[3]:02d}_d{key[2]:02d}":
                raise ValueError(f'COCO ID mismatch {key}')
            fopt=float(r['fopt'])
            if not math.isfinite(fopt):
                raise ValueError(f'Nonfinite reference for {key}')
            fopts[key[0]]=fopt
    if len(fopts)!=80 or {k[0] for k in keys}!=set(fopts):
        raise ValueError('Incomplete BBOB reference coverage')
    if abs(fopts['bbob_f1_d10_i1']-79.48)>1e-9:
        raise ValueError('Disagreement with individually audited F1 d10 i1 optimum')
    return fopts,ref_hash,metadata_hash

def make_problem(row,pilot,refs=None):
    d=int(row['dimension'])
    if pilot:
        return legacy.make_classical('sphere',d), 'source_exact_zero'
    import cocoex
    fid=int(row['function_id']); inst=int(row['instance'])
    suite=cocoex.Suite('bbob','',f'dimensions: {d} function_indices: {fid} instance_indices: {inst}')
    iterator=iter(suite)
    try:raw=next(iterator)
    except StopIteration as e:raise RuntimeError(f'No COCO BBOB problem returned: f{fid},d{d},i{inst}') from e
    assert raw.dimension==d and raw.id_function==fid and raw.id_instance==inst
    if refs is None:raise ValueError('Missing verified BBOB reference map')
    if row['task_id'] not in refs:raise ValueError('Unverified BBOB task ID')
    fopt=float(refs[row['task_id']])
    def fn(x):return float(raw(np.asarray(x,dtype=float)))
    p=legacy.Problem(name=f'bbob_f{fid}_i{inst}',dim=d,
          lb=float(raw.lower_bounds[0]),ub=float(raw.upper_bounds[0]),
          optimum=fopt,fn=fn,family='bbob')
    p.coco_problem=raw
    return p,'COCO_xopt_evaluated_target_hit_v2_3'


def run_one(row,pilot,max_evals,refs=None):
    setting=row['setting'];assert setting in SETTINGS,setting
    seed=int(row['paired_seed']);budget=int(row['budget'])
    if max_evals is not None: budget=min(budget,int(max_evals))
    p,ref=make_problem(row,pilot,refs)
    start=time.perf_counter()
    if setting.startswith('P02_'):
        ev=cma_family(p,budget,seed,setting=='P02_diagonal_reference')
    elif setting.startswith('P03_'):
        ev=archive_family(p,budget,seed,setting=='P03_archive_memory')
    else:
        ev=de_family(p,budget,seed,setting)
    elapsed=time.perf_counter()-start
    return {
      'best_f':float(ev.best_f),
      'fopt':(float(p.optimum) if p.optimum is not None else None),
      'best_regret':(float(max(ev.best_f-p.optimum,0)) if p.optimum is not None else None),
      'below_fopt_flag':(bool(ev.best_f < p.optimum-1e-6) if p.optimum is not None else None),
      'coco_final_target_hit':(bool(p.coco_problem.final_target_hit) if hasattr(p,'coco_problem') else None),
      'reference_type':ref,'evaluations':ev.evals,'effective_budget':budget,
      'elapsed_sec':elapsed,'history_checkpoints':checkpoint_history(ev.trace,p.optimum),
      'stop_reason':getattr(ev,'stop_reason',{'budget':'exhausted'}),
      'status':'completed',
    }


def sha256(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def stable_path(base,row):
    return base/row['setting']/row['task_id']/f"rep{int(row['replication']):02d}.json"

def validate_saved(path,row,manifest_hash,ref_hash,meta_hash,runner_hash,pilot_scope):
    try:
        x=json.loads(path.read_text())
        return (x.get('manifest_sha256')==manifest_hash and x.get('references_sha256')==ref_hash
                and x.get('reference_metadata_sha256')==meta_hash and x.get('runner_sha256')==runner_hash
                and x.get('pilot_scope')==pilot_scope and x.get('status')=='completed' and x.get('row')==row
                and x.get('evaluations',0)>0 and bool(x.get('history_checkpoints')))
    except (OSError,ValueError,TypeError):return False


def main():
    pa=argparse.ArgumentParser();pa.add_argument('--manifest',type=Path,default=ROOT/'protocol/manifest_v2.csv')
    pa.add_argument('--outdir',type=Path,default=ROOT/'outputs/new_controls')
    pa.add_argument('--shard-id',type=int,default=0);pa.add_argument('--shards',type=int,default=880)
    pa.add_argument('--pilot-sphere',action='store_true');pa.add_argument('--max-evals',type=int)
    pa.add_argument('--first-n',type=int,help='Only first N selected rows (for smoke)')
    pa.add_argument('--exclude-cma',action='store_true');pa.add_argument('--dry-run',action='store_true')
    pa.add_argument('--references',type=Path,required=True,help='v2.3 externally audited COCO fopt CSV')
    pa.add_argument('--integration-pilot',action='store_true',help='Only f1, instances 1, replication 1, dimensions 10 and 20')
    args=pa.parse_args()
    if not 0<=args.shard_id<args.shards:raise ValueError('shard-id must be inside [0,shards)')
    if args.max_evals is not None and not args.pilot_sphere:
        raise ValueError('--max-evals is only allowed in pilot-sphere mode to avoid changing confirmatory budgets')
    manifest_hash=sha256(args.manifest)
    if manifest_hash!='751e2c5a3711b62264e7bb1439db89ba3cd57ec48561c750af1da73969c87585':
        raise RuntimeError('Unexpected v2.3 manifest; no experiments will run')
    refs,ref_hash,meta_hash=load_verified_references(args.references,args.manifest)
    runner_hash=sha256(Path(__file__))
    pilot_scope='integration_10D_20D' if args.integration_pilot else 'full_v2_4'
    rows=[]
    with args.manifest.open(newline='') as f:
        for i,row in enumerate(csv.DictReader(f)):
            if args.integration_pilot and not (int(row['function_id'])==1 and int(row['instance'])==1
                and int(row['replication'])==1 and int(row['dimension']) in (10,20)):continue
            if i % args.shards != args.shard_id:continue
            if args.exclude_cma and row['setting'].startswith('P02_'):continue
            rows.append(row)
    if args.first_n is not None:rows=rows[:args.first_n]
    print(f'shard={args.shard_id}/{args.shards}, selected={len(rows)}, manifest_sha256={manifest_hash}, ref_sha256={ref_hash}, scope={pilot_scope}',flush=True)
    if args.dry_run:
        print('NO OPTIMIZERS EXECUTED',flush=True);return
    completed=0;skipped=0
    for row in rows:
        path=stable_path(args.outdir,row)
        if path.exists():
            if validate_saved(path,row,manifest_hash,ref_hash,meta_hash,runner_hash,pilot_scope):
                skipped+=1;continue
            raise RuntimeError(f'INVALID/PARTIAL EXISTING OUTPUT, refusing overwrite: {path}')
        result=run_one(row,args.pilot_sphere,args.max_evals,refs)
        record=dict(row=row,manifest_sha256=manifest_hash,source_sha256=sha256(LEGACY),
                    references_sha256=ref_hash,reference_metadata_sha256=meta_hash,
                    runner_sha256=runner_hash,pilot_scope=pilot_scope,pilot_only=bool(args.pilot_sphere or args.integration_pilot),**result)
        path.parent.mkdir(parents=True,exist_ok=True)
        # Write with fsync and atomic replace; one unique filename per manifest row.
        fd,tmp=tempfile.mkstemp(prefix='.writing-',suffix='.json',dir=path.parent)
        try:
            with os.fdopen(fd,'w') as f:
                json.dump(record,f,allow_nan=False);f.flush();os.fsync(f.fileno())
            if path.exists():raise FileExistsError(f'Concurrent writer detected: {path}')
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        completed+=1
        if completed%5==0:print(f'completed={completed},skipped={skipped}',flush=True)
    print(f'DONE completed={completed} skipped_valid={skipped} selected={len(rows)}',flush=True)

if __name__=='__main__':main()

# MENA_v2_4_verified_BBOB_reference_integration
