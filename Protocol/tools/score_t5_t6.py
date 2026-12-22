#!/usr/bin/env python3
"""Conservative T5/T6 gate labels from a *verified evidence checklist*.

Inputs are human-confirmed audit facts backed by artifact paths. This script is
NOT a substitute for calculation of the upstream statistics.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

FIELDS=['case_id','terminal_family_evidence','multiple_dimensions','instance_sensitivity','multiple_budgets_or_targets','anytime_records','stable_across_claim_scope','supported_material_reversal','evaluations_available','runtime_available','memory_available','tuning_cost_available','parameter_burden_available','implementation_burden_available','cost_result','evidence_directory']

def boolean(value): return str(value).strip().lower() in {'true','yes','1','y'}

def assess(row):
    if not str(row['evidence_directory']).strip():
        raise ValueError(f"{row['case_id']}: evidence_directory required to support checklist flags")
    f={key:boolean(row[key]) for key in FIELDS if key not in {'case_id','cost_result','evidence_directory'}}
    if f['supported_material_reversal']:t5='Limited'
    elif all(f[key] for key in ['terminal_family_evidence','multiple_dimensions','instance_sensitivity','multiple_budgets_or_targets','anytime_records','stable_across_claim_scope']):t5='Strong'
    elif f['terminal_family_evidence'] and f['stable_across_claim_scope']:t5='Moderate'
    elif f['terminal_family_evidence']:t5='Limited'
    else:t5='Not supported'
    costs=['evaluations_available','runtime_available','memory_available','tuning_cost_available','parameter_burden_available','implementation_burden_available']
    if all(f[k] for k in costs) and row['cost_result'] in ('favorable','neutral'):
        t6={'favorable':'Complete-favorable','neutral':'Complete-neutral'}[row['cost_result']]
    elif any(f[k] for k in costs):t6='Partial'
    else:t6='Incomplete'
    return {'case_id':row['case_id'],'T5':t5,'T6':t6,'cost_data_coverage':sum(f[k] for k in costs)/len(costs),'evidence_directory':row['evidence_directory']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    df=pd.read_csv(a.input,keep_default_na=False)
    if missing:=set(FIELDS)-set(df):raise ValueError('Missing: '+str(sorted(missing)))
    out=pd.DataFrame([assess(row) for row in df.to_dict('records')])
    a.output.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.output,index=False);print(out.to_string(index=False))
