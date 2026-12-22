#!/usr/bin/env python3
"""Conservative, noncompensatory MENA claim gates (not novelty certification)."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

YES={'true','1','yes','y'}
def truth(v): return str(v).strip().lower() in YES

def evaluate(r):
    t1=r.get('T1')=='Complete'
    t2=r.get('T2')=='Resolved'
    relation=r.get('T2_relation','unknown')
    t3=r.get('T3')=='Supported'
    t4=r.get('T4')=='Supported'
    t5=r.get('T5')
    t6=r.get('T6')
    t7=r.get('T7') in ('Documented','Replicated')
    parent=truth(r.get('parent_comparison'))
    sens=truth(r.get('param_sensitivity'))
    constituent=truth(r.get('constituent_comparisons'))
    utility=truth(r.get('behavior_utility'))
    class_evidence=truth(r.get('class_evidence'))
    structural_distinct=t2 and relation=='distinct_proved_within_C'
    structurally_reducible=relation in {'equivalent_proved','reducible_proved'} and t2
    exact_equivalence=t2 and relation=='equivalent_proved'
    gates={
     'N1':not exact_equivalence and t1 and parent and sens and t7,
     'N2':not exact_equivalence and t1 and t2 and t3 and constituent and t5 in ('Strong','Moderate') and t7,
     'N3':t1 and structural_distinct and t3 and (t4 or t5=='Strong' or t6 in ('Complete-favorable','Complete-neutral')) and t7,
     'N4':not exact_equivalence and t1 and t2 and t3 and t4 and t5=='Strong' and utility and t7,
     'N5':not exact_equivalence and t1 and t2 and t3 and t5=='Strong' and t6 in ('Complete-favorable','Complete-neutral') and class_evidence and t7,
    }
    # N4 and N5 are behavioral/problem-class contributions, not proofs of primitive mechanism novelty.
    return {'case_id':r.get('case_id',''), 'structurally_reducible':structurally_reducible,'structurally_distinct_within_C':structural_distinct,**{f'gate_{k}':bool(v) for k,v in gates.items()},'supported_claims':';'.join(k for k,v in gates.items() if v) or 'insufficient_evidence','NOTE':'Conditional on verified evidence/registered Xi; not global novelty or priority'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    rows=pd.read_csv(a.input,keep_default_na=False).to_dict('records')
    out=pd.DataFrame([evaluate(r) for r in rows]);a.output.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.output,index=False);print(out[['case_id','structurally_reducible','gate_N3','supported_claims']].to_string(index=False))
