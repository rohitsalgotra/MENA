#!/usr/bin/env python3
"""Read-only integrity audit of available original *aggregated* MENA evidence."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import pandas as pd

EXPECTED = {
    'cluster_scores_full_optimizers.csv': (131 * 18, ['cluster','algorithm']),
    'cluster_scores_reductions.csv': (131 * 7 * 4, ['cluster','algorithm','variant']),
    'function_scores_full_optimizers.csv': (68 * 18, ['function','algorithm']),
    'function_scores_reductions.csv': (68 * 7 * 4, ['function','algorithm','variant']),
    'clustered_reduction_sensitivity.csv': (21, ['algorithm','variant']),
    'function_level_reduction_sensitivity.csv': (21, ['algorithm','variant']),
    'mena_100_algorithm_coded_audit.csv': (100, ['ID']),
}

def audit(folder: Path) -> dict:
    checks, issues = {}, []
    for name,(expected,cols) in EXPECTED.items():
        p=folder / name
        if not p.is_file():
            checks[name]={'status':'missing'};issues.append(name+' missing'); continue
        f=pd.read_csv(p)
        unique=not f.duplicated(cols).any()
        right_rows=len(f)==expected
        checks[name]={'status':'pass' if unique and right_rows else 'fail', 'rows':len(f), 'expected':expected, 'unique_keys':unique, 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        if not (unique and right_rows): issues.append(name+' failed count/key checks')
    f=pd.read_csv(folder/'clustered_reduction_sensitivity.csv')
    s=pd.read_csv(folder/'function_level_reduction_sensitivity.csv')
    r=f.query("algorithm == 'rime'").sort_values('variant')
    rr=s.query("algorithm == 'rime'").sort_values('variant')
    rank_cols=['mean_cluster_rank_shift_variant_minus_full','bootstrap_95_ci_low','holm_p']
    sensitivity_cols=['mean_function_rank_shift_variant_minus_full','bootstrap_95_ci_low','holm_p']
    good_rime=len(r)==3 and len(rr)==3 and all(r[c].gt(0).all() for c in rank_cols) and all(rr[c].gt(0).all() for c in sensitivity_cols) and r.holm_p.lt(0.05).all() and rr.holm_p.lt(0.05).all()
    mpa=f.query("algorithm == 'mpa' and variant == 'G'")
    correct_mpa = len(mpa)==1 and not bool(mpa.iloc[0]['informative_control'])
    if not good_rime: issues.append('RIME 131/68 check failed')
    if not correct_mpa: issues.append('MPA--G informativeness check failed')
    return {'valid':not issues,'checks':checks,'rime_rank_sensitivity_supported':bool(good_rime),'mpa_G_noninformative':bool(correct_mpa),'missing_original_raw_archives':['inputs/MENA/Archive.zip','inputs/MENA/results_bbob_d20_f1_f5.zip'],'scope':'Aggregated rank results only; cannot verify 377910 run-level rows, full T3 log effects, T5 anytime, T6 full costs, or T7 from these files','issues':issues}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--folder',type=Path,default=Path('source_evidence')); parser.add_argument('--output',type=Path,default=Path('outputs/existing_audit.json')); a=parser.parse_args()
    result=audit(a.folder)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps({'valid':result['valid'],'rime_rank_sensitivity_supported':result['rime_rank_sensitivity_supported'],'mpa_G_noninformative':result['mpa_G_noninformative'],'issues':result['issues'],'output':str(a.output)},indent=2))
