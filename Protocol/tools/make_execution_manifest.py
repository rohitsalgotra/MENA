#!/usr/bin/env python3
"""Deterministic compact-control execution schedule only. Does NOT run optimizers."""
from __future__ import annotations
import argparse,hashlib,itertools,json
from pathlib import Path
import pandas as pd

def sha64(value):
    return int.from_bytes(hashlib.sha256(value.encode('utf8')).digest()[:8],'big')

def generate(design):
    rows=[]
    for fid,d,instance,rep,setting in itertools.product(design['bbob_function_ids'],design['dimensions'],design['instances'],range(1,design['independent_replications_per_task']+1),design['new_control_setting_ids']):
        task=f'bbob_f{fid}_d{d}_i{instance}'
        paired_seed_key=f'MENA_TEVC_v1|{task}|r{rep}'
        rows.append({'setting':setting,'case_id':setting.split('_')[0],'task_id':task,'function_id':f'bbob_f{fid}','dimension':d,'instance':instance,'replication':rep,'budget':10000*d,'task_seed':sha64('TASK|'+paired_seed_key),'algorithm_seed':sha64('ALGORITHM|'+paired_seed_key+'|'+setting),'protocol_version':design['protocol_id']})
    df=pd.DataFrame(rows)
    if df.duplicated(['setting','task_id','replication']).any():raise ValueError('Duplicated schedule keys')
    return df

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--design',type=Path,default=Path('protocol/compact_study_design.json'));p.add_argument('--output',type=Path,default=Path('outputs/compact_control_schedule.csv'));a=p.parse_args()
    config=json.loads(a.design.read_text())
    frame=generate(config)
    if len(frame)!=config['fresh_optimizations_planned']:raise ValueError(f'Size mismatch {len(frame)}')
    a.output.parent.mkdir(parents=True,exist_ok=True);frame.to_csv(a.output,index=False)
    print(f'Wrote {len(frame)} prespecified RUN SCHEDULE rows (NO optimizer executions) to {a.output}')
