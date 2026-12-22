#!/usr/bin/env python3
"""Minimal algebraic and coupling checks; not statistical validation of MENA.

DE/rand/1 donor: x[r1] + F*(x[r2]-x[r3]); same indices with role
exchange + sign reversal retain exact donor. Binomial crossover, selection,
and boundary repair still require exact cross-implementation checks later.
"""
from __future__ import annotations
import numpy as np

def donor(x,r1,r2,r3,F):
    return x[r1]+F*(x[r2]-x[r3])

def expanded(x,r1,r2,r3,F):
    return x[r1]+F*x[r2]-F*x[r3]

def role_exchanged(x,r1,r2,r3,F):
    # roles (r2,r3) interchanged *and* sign flipped in the same formula
    return x[r1]-F*(x[r3]-x[r2])

def case_assertions():
    rng=np.random.default_rng(20261117)
    for d in (3,10):
        for _ in range(100):
            x=rng.standard_normal((12,d))
            r1,r2,r3=rng.choice(12,size=3,replace=False)
            F=float(rng.uniform(.1,1.4))
            reference=donor(x,r1,r2,r3,F)
            assert np.allclose(reference,expanded(x,r1,r2,r3,F),rtol=1e-13,atol=1e-13)
            assert np.allclose(reference,role_exchanged(x,r1,r2,r3,F),rtol=1e-13,atol=1e-13)
    return True

if __name__=='__main__':
    case_assertions();print('PASS: 200 random DE donor algebraic role-coupling checks (not full pipeline equivalence).')
