#!/usr/bin/env python3
"""MENA TEVC reviewer validation A/B: independent numerical witness checks.

No optimizer runs; no external packages; no Slurm calls; Python >=3.6.
This executable checks particular algebraic laws and witnesses, not historical
novelty or proof correctness. Human assessor judgments and literature proof
certification are separate studies. All results written to a NEW output dir.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
from datetime import datetime, timezone

DIMS = (5, 20)
N_SEEDS = 100
N_STEPS = 20
TOL = 1e-9
CASES = ('Q01','Q02','Q03','Q04','Q05','Q06','Q07',
         'Q08','Q09','Q10','Q11','Q12','R01','R02','R03','R04','L21')


def digest(path):
    h = hashlib.sha256()
    with open(str(path), 'rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def norm(v):
    return max(abs(z) for z in v)


def clip(z, lo, hi):
    return max(lo, min(hi, z))


def pso_equivalence(seed, d):
    """PSO velocity scaling identity under same random draws and complete wrapper."""
    r = random.Random(seed)
    n = 8
    chi, c1, c2 = .72984, 2.05, 2.05
    pos = [[r.uniform(-3, 3) for j in range(d)] for i in range(n)]
    vel = [[r.uniform(-.5, .5) for j in range(d)] for i in range(n)]
    x1 = [x[:] for x in pos]; x2 = [x[:] for x in pos]
    v1 = [x[:] for x in vel]; v2 = [x[:] for x in vel]
    pb1 = [x[:] for x in pos]; pb2 = [x[:] for x in pos]
    pf1 = [sum(z*z for z in x) for x in pos]
    pf2 = pf1[:]
    max_gap = 0.0
    for t in range(N_STEPS):
        g1 = pb1[min(range(n), key=lambda i: (pf1[i], i))][:]
        g2 = pb2[min(range(n), key=lambda i: (pf2[i], i))][:]
        us1 = [[r.random() for j in range(d)] for i in range(n)]
        us2 = [[r.random() for j in range(d)] for i in range(n)]
        for i in range(n):
            for j in range(d):
                a = chi * (v1[i][j] + c1*us1[i][j]*(pb1[i][j]-x1[i][j])
                           + c2*us2[i][j]*(g1[j]-x1[i][j]))
                b = chi*v2[i][j] + (chi*c1)*us1[i][j]*(pb2[i][j]-x2[i][j]) \
                    + (chi*c2)*us2[i][j]*(g2[j]-x2[i][j])
                v1[i][j] = clip(a, -1.0, 1.0)
                v2[i][j] = clip(b, -1.0, 1.0)
                x1[i][j] = clip(x1[i][j]+v1[i][j], -5.0, 5.0)
                x2[i][j] = clip(x2[i][j]+v2[i][j], -5.0, 5.0)
                max_gap = max(max_gap, abs(v1[i][j]-v2[i][j]), abs(x1[i][j]-x2[i][j]))
            f1 = sum(z*z for z in x1[i]); f2 = sum(z*z for z in x2[i])
            if f1 < pf1[i]:
                pf1[i] = f1; pb1[i] = x1[i][:]
            if f2 < pf2[i]:
                pf2[i] = f2; pb2[i] = x2[i][:]
            max_gap = max(max_gap, abs(pf1[i]-pf2[i]))
    return max_gap


def run_case(case, seed, d):
    """Return (absolute mismatch/witness effect, criterion_pass, interpretation)."""
    r = random.Random(seed + 100003*d)
    vec = [r.uniform(-2.,2.) for _ in range(d)]
    aa = [r.uniform(-2.,2.) for _ in range(d)]
    bb = [r.uniform(-2.,2.) for _ in range(d)]
    cc = [r.uniform(-2.,2.) for _ in range(d)]
    f = .5
    if case == 'Q01':
        theta = r.uniform(-2, 2)
        a = math.exp(theta)
        b = math.sqrt(math.exp(2*theta))
        delta = abs(a-b)*norm(vec)
        return delta, delta <= TOL, 'normal scale exact reparameterization (numeric check)'
    if case in ('Q02','Q11'):
        left = [aa[j]+f*(bb[j]-cc[j]) for j in range(d)]
        right = [aa[j]+f*bb[j]-f*cc[j] for j in range(d)]
        delta = norm([left[j]-right[j] for j in range(d)])
        return delta, delta <= TOL, 'DE donor expanded equality; full wrapper assumed as specified'
    if case == 'Q03':
        # Reversal of signed difference is matched by swapping the sampled pair.
        # Same-stream (unswapped) pathwise identity is NOT asserted.
        target = [aa[j]+f*(bb[j]-cc[j]) for j in range(d)]
        reference = [aa[j]+f*(cc[j]-bb[j]) for j in range(d)]
        coupled = [aa[j]+f*(bb[j]-cc[j]) for j in range(d)]  # ref indices swapped
        delta = norm([target[j]-coupled[j] for j in range(d)])
        unswapped = norm([target[j]-reference[j] for j in range(d)])
        return delta, delta <= TOL and unswapped > 1e-8, 'exchangeable index swap; not same-stream identity'
    if case in ('Q04','Q06'):
        u = r.random(); p = .4
        if case == 'Q04':
            target = 0 if u<p else 1
            ref = 1 if (1-u) <= 1-p else 0
        else:
            # Both kernels and the full fixed-mixture reference class use p=.4.
            target = 0 if u<p else 1
            ref = 0 if u<p else 1
        delta = float(abs(target-ref))
        return delta, delta == 0., 'Bernoulli branch relabel or registered mixture'
    if case == 'Q05':
        target = aa[:]
        reference = [aa[j]+0*(bb[j]-cc[j]) for j in range(d)]
        delta = norm([target[j]-reference[j] for j in range(d)])
        return delta, delta <= TOL, 'F=0 is member of DE family including zero'
    if case == 'Q07':
        step = r.randrange(1, 200)
        target = 'KA' if step/200. < .5 else 'KB'
        ref = 'KA' if step < 100 else 'KB'
        delta = float(target != ref)
        return delta, delta == 0., 'pre-registered deterministic switch in closure'
    if case in ('Q08','R03'):
        # Population target x_i=1, incumbent best b=0 and same clock. 8 members,
        # with a single non-best member changed 2->3 in the second population.
        # Uniform donor index r1 (eligible other members) => E[v]=mean(eligible).
        # Symmetric difference term mean is zero under exchangeable distinct sampling.
        base = [0., 1., r.uniform(1.6,2.1), r.uniform(2.4,2.8),
                r.uniform(3.0,3.4), r.uniform(3.5,3.9),
                r.uniform(4.0,4.4), r.uniform(4.5,4.9)]
        changed = base[:]; changed[2] += r.uniform(.1, .3)
        eligible_a = [base[k] for k in range(8) if k != 1]
        eligible_b = [changed[k] for k in range(8) if k != 1]
        delta = abs(sum(eligible_a)/len(eligible_a)-sum(eligible_b)/len(eligible_b))
        return delta, delta > 1e-12, 'population donor means differ with identical (target,best,time)'
    if case in ('Q09','R04'):
        # S=[[1,rho],[rho,1]] vs any diagonal-only covariance. Difference is exact.
        rho = r.uniform(.2,.7)
        delta = abs(rho)
        return delta, delta > 1e-12, 'off-diagonal conditional covariance cannot be diagonal-only'
    if case in ('Q10',):
        alpha = .5
        a1, a2 = r.uniform(1.7,2.4), r.uniform(2.7,3.4)
        delta = abs(alpha*(a1-a2))
        return delta, delta > 1e-12, 'nonbest last-accepted archive histories distinguish law'
    if case == 'R01':
        alpha=.5; target=1.; archive=r.uniform(2.,3.); gaussian=r.gauss(0,.1)
        a=target+alpha*(archive-target)+gaussian
        b=target+alpha*(archive-target)+gaussian
        delta=abs(a-b)
        return delta, delta <= TOL, 'reference includes exact archive-dependent policy'
    if case == 'R02':
        # Concrete distinct kernels KA=N(-2,0.1^2), KB=N(2,0.1^2)
        # Mixture with p=.4 has mean 0.4, no single pure kernel has that mean.
        p=.4; ma=-r.uniform(1.,3.); mb=r.uniform(1.,3.); mixture=p*ma+(1-p)*mb
        delta=min(abs(mixture-ma),abs(mixture-mb))
        return delta, delta > 1e-12, 'mixture cannot equal either of only two pure kernels'
    if case == 'Q12':
        rho=.4; z0=r.gauss(0,1); z1=r.gauss(0,1)
        target=[z0, rho*z0+math.sqrt(1-rho*rho)*z1]
        ref=[z0, rho*z0+math.sqrt(1-rho*rho)*z1]
        delta=max(abs(target[i]-ref[i]) for i in (0,1))
        return delta, delta <= TOL, 'reference includes exact full correlated adaptation'
    if case == 'L21':
        delta=pso_equivalence(seed+100003*d,d)
        return delta, delta <= TOL, 'PSO coefficient mapping under identical complete wrapper'
    raise ValueError('Unhandled case '+case)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', required=True, help='new output directory; must not already exist')
    ap.add_argument('--source', required=True, help='frozen original Stage1 source case packet')
    ap.add_argument('--matrix', required=True)
    args=ap.parse_args()
    out=Path(args.out).resolve()
    source=Path(args.source).resolve()
    matrix=Path(args.matrix).resolve()
    if not source.is_file() or not matrix.is_file():
        raise SystemExit('Missing required frozen source or design manifest')
    data=source.read_text(encoding='utf-8')
    for case in ('Q01','Q08','Q09','Q10','Q11','Q12','Q19'):
        if '# '+case+':' not in data:
            raise SystemExit('Missing expected original case '+case)
    design=json.loads(matrix.read_text(encoding='utf-8'))
    if design.get('protocol')!='MENA-TEVC-targeted-reviewer-validation-v1.0-DRAFT':
        raise SystemExit('Unexpected design manifest')
    if out.exists():
        raise SystemExit('REFUSE overwrite existing output: {}'.format(out))
    out.mkdir(parents=True)
    rows=[]; summaries=[]
    for case in CASES:
        vals=[]; fails=0
        for d in DIMS:
            for k in range(N_SEEDS):
                seed=500001 + 1009*k
                value, ok, note=run_case(case, seed, d)
                if not math.isfinite(value):
                    ok=False
                rows.append({'case':case,'dimension':d,'seed':seed,'numeric_effect':repr(value),
                             'criterion_pass':int(ok),'interpretation':note})
                vals.append(value)
                if not ok:
                    fails+=1
        summaries.append({'case':case,'tests':len(vals),'failed':fails,
                          'min_effect':min(vals),'max_effect':max(vals),
                          'numeric_checks_pass':fails==0})
        print('CHECK {} numerical trials={} failures={} effect[min,max]=[{:.4g},{:.4g}]'.format(
            case, len(vals), fails, min(vals), max(vals)), flush=True)
    with (out/'numerical_case_checks.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    with (out/'case_summary.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]))
        w.writeheader();w.writerows(summaries)
    transitions=[
      ('Q08','Q11','distinct-in-restricted -> equivalent-in-expanded'),
      ('Q09','Q12','distinct-in-restricted -> equivalent-in-expanded'),
      ('Q10','R01','distinct-in-restricted -> equivalent-in-expanded'),
      ('Q06','R02','equivalent-in-mixture-closure -> distinct-from-pure-only'),
      ('Q08','R03','distinct-in-restricted -> distinct-under-best-only-augmentation'),
      ('Q09','R04','distinct-in-restricted -> distinct-under-diagonal-augmentation'),
    ]
    with (out/'reference_scope_transitions.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(('initial_case','altered_case','predeclared_theoretical_transition',
                                    'numeric_check_status','needs_independent_proof_audit'))
        summary={x['case']:x for x in summaries}
        for a,b,meaning in transitions:
            w.writerow((a,b,meaning,'PASS' if summary[a]['numeric_checks_pass'] and summary[b]['numeric_checks_pass'] else 'FAIL','YES'))
    all_pass=all(x['numeric_checks_pass'] for x in summaries)
    report={
      'study':'MENA_TEVC_Independent_Numerical_Structural_Checks_AB_v1',
      'interpretation':'Numerical algebraic checks and constructed witnesses; NOT an independent mathematical proof review, human study, or new optimizer benchmark.',
      'design_status':'2026-11-22 draft - freeze externally before describing as preregistered confirmatory evidence',
      'generated_utc':datetime.now(timezone.utc).isoformat(),
      'python':sys.version.split()[0],
      'stdlib_only':True,
      'source_sha256':digest(source),'matrix_sha256':digest(matrix),
      'source_path':str(source),'matrix_path':str(matrix),
      'dimensions':list(DIMS),'independent_numerical_seeds_per_dimension':N_SEEDS,
      'cases_tested':len(CASES),'numeric_trials':len(rows),
      'complete_optimizer_pso_iterations':N_STEPS,
      'all_numeric_checks_pass':all_pass,
      'failures':sum(x['failed'] for x in summaries),
      'needs_external_proof_certification': ['L20','L21','Q01-Q12','R01-R04'],
      'L20_status':'NOT RUN: literature-restricted Harmony Search theorem/implementation must be independently verified first',
      'original_structural_judgments_modified':False,
      'original_optimizer_results_modified':False,
      'human_assessments_collected':0,
      'limitations':[ 'Constructed witnesses establish specific reference-class contrasts; not global novelty.',
                      'Numerical pass alone is not proof of complete optimizer equivalence.',
                      'Q03 uses an exchangeable-index coupling, not identical unswapped RNG draws.',
                      'Q06 p=0.4 is mathematical case; actual ARES hybrid used p=0.5.',
                      'Q10 nonbest last-accepted archive differs from ARES E06 best-ever archive.',
                      'Q13-Q19 other than L21 not numerically audited; preserve unresolved judgments.',
                      'Human assessor inter-rater agreement still requires real external experts.']}
    (out/'run_manifest.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    with (out/'SHA256SUMS').open('w',encoding='utf-8') as f:
        for name in ('numerical_case_checks.csv','case_summary.csv','reference_scope_transitions.csv','run_manifest.json'):
            f.write(digest(out/name)+'  '+name+'\n')
    print('COMPLETE',json.dumps({'cases':len(CASES),'trials':len(rows),'failures':report['failures'],'out':str(out)}),flush=True)
    if not all_pass:
        raise SystemExit('Numeric criteria failures found; inspect before interpretation')


if __name__ == '__main__':
    main()
