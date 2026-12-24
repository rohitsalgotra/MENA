#!/usr/bin/env python3
"""
MENA Extended Mechanism-Reduction Pipeline
==========================================

Includes root mechanisms:
RS, LS, SA, TS, GA, ES, DE, PSO, ACO, EDA, CMA-ES

Includes metaphor-based algorithms:
GWO, WOA, HHO, MPA, SMA, EO, RIME

Includes benchmark layers:
classical, transformed, engineering, optional CEC 2017 through opfunu,
optional BBOB through cocoex.

The implementation is designed for the paper's MENA methodology:
operator decomposition, root-family comparison, ablation, behavioral diagnostics,
cost analysis, and reproducibility outputs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Callable, Dict, List, Tuple, Optional, Any

import numpy as np
import pandas as pd

try:
    from scipy.stats import friedmanchisquare
except Exception:
    friedmanchisquare = None

import matplotlib.pyplot as plt


def stable_hash_int(text: str, mod: int = 99991) -> int:
    """Return a deterministic integer hash for reproducible seeding.

    Python's built-in hash() is intentionally randomized across interpreter
    sessions, so it must not be used for experiment seeds.
    """
    return int(hashlib.md5(text.encode("utf-8")).hexdigest(), 16) % mod


# =============================================================================
# Problem definitions
# =============================================================================

@dataclass
class Problem:
    name: str
    dim: int
    lb: float
    ub: float
    optimum: float
    fn: Callable[[np.ndarray], float]
    family: str = "classical"
    constraints: Optional[Callable[[np.ndarray], np.ndarray]] = None
    penalty: float = 1e8

    def evaluate(self, x: np.ndarray) -> float:
        value = float(self.fn(x))
        if self.constraints is not None:
            g = np.asarray(self.constraints(x), dtype=float)
            violation = np.sum(np.maximum(g, 0.0) ** 2)
            value += self.penalty * float(violation)
        return value


def sphere(x): return float(np.sum(x*x))

def rastrigin(x):
    d = len(x)
    return float(10*d + np.sum(x*x - 10*np.cos(2*np.pi*x)))

def ackley(x):
    d = len(x)
    return float(-20*np.exp(-0.2*np.sqrt(np.sum(x*x)/d)) - np.exp(np.sum(np.cos(2*np.pi*x))/d) + 20 + math.e)

def rosenbrock(x):
    return float(np.sum(100*(x[1:] - x[:-1]**2)**2 + (x[:-1] - 1)**2))

def griewank(x):
    i = np.arange(1, len(x)+1)
    return float(1 + np.sum(x*x)/4000 - np.prod(np.cos(x/np.sqrt(i))))

def schwefel(x):
    d = len(x)
    return float(418.9829*d - np.sum(x*np.sin(np.sqrt(np.abs(x)))))

def ellipsoid(x):
    d = len(x)
    weights = 10 ** (6 * np.arange(d) / max(d-1, 1))
    return float(np.sum(weights * x*x))

def bent_cigar(x):
    return float(x[0]**2 + 1e6*np.sum(x[1:]**2))

def discus(x):
    return float(1e6*x[0]**2 + np.sum(x[1:]**2))


CLASSICAL = {
    "sphere": (sphere, -100, 100, 0.0),
    "rastrigin": (rastrigin, -5.12, 5.12, 0.0),
    "ackley": (ackley, -32.768, 32.768, 0.0),
    "rosenbrock": (rosenbrock, -5, 10, 0.0),
    "griewank": (griewank, -600, 600, 0.0),
    "schwefel": (schwefel, -500, 500, 0.0),
    "ellipsoid": (ellipsoid, -100, 100, 0.0),
    "bent_cigar": (bent_cigar, -100, 100, 0.0),
    "discus": (discus, -100, 100, 0.0),
}


def rotation_matrix(dim: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(dim, dim))
    Q, _ = np.linalg.qr(A)
    return Q


def make_transformed(base_name: str, dim: int, kind: str, seed: int) -> Problem:
    base_fn, lb, ub, opt = CLASSICAL[base_name]
    rng = np.random.default_rng(seed)
    shift = rng.uniform(lb*0.5, ub*0.5, size=dim)
    R = rotation_matrix(dim, seed + 991)

    def fn(x):
        z = np.asarray(x) - shift
        if "rotated" in kind:
            z = R @ z
        return base_fn(z)

    name = f"{kind}_{base_name}"
    return Problem(name=name, dim=dim, lb=lb, ub=ub, optimum=opt, fn=fn, family="transformed")


def make_classical(name: str, dim: int) -> Problem:
    fn, lb, ub, opt = CLASSICAL[name]
    return Problem(name=name, dim=dim, lb=float(lb), ub=float(ub), optimum=float(opt), fn=fn, family="classical")


# ---------------------------------------------------------------------
# Engineering problems with penalties
# ---------------------------------------------------------------------

def make_engineering(name: str) -> Problem:
    if name == "three_bar_truss":
        # x = [A1, A2], minimize weight, classic constraints
        L = 100.0
        P = 2.0
        sigma = 2.0
        def fn(x):
            A1, A2 = x
            return (2*np.sqrt(2)*A1 + A2) * L
        def cons(x):
            A1, A2 = x
            g1 = ((np.sqrt(2)*A1 + A2)/(np.sqrt(2)*A1*A1 + 2*A1*A2))*P - sigma
            g2 = (A2/(np.sqrt(2)*A1*A1 + 2*A1*A2))*P - sigma
            g3 = (1/(A1 + np.sqrt(2)*A2))*P - sigma
            return np.array([g1, g2, g3])
        return Problem(name, 2, 0.1, 5.0, 0.0, fn, "engineering", cons)
    if name == "tension_spring":
        # x = [wire diameter d, mean coil diameter D, active coils N]
        def fn(x):
            d, D, N = x
            return (N + 2) * D * d*d
        def cons(x):
            d, D, N = x
            g1 = 1 - (D**3 * N)/(71785 * d**4)
            g2 = (4*D**2 - d*D)/(12566*(D*d**3 - d**4)) + 1/(5108*d*d) - 1
            g3 = 1 - (140.45*d)/(D*D*N)
            g4 = (D + d)/1.5 - 1
            return np.array([g1, g2, g3, g4])
        return Problem(name, 3, 0.05, 15.0, 0.0, fn, "engineering", cons)
    if name == "pressure_vessel":
        # continuous relaxation x = [Ts, Th, R, L]
        def fn(x):
            Ts, Th, R, L = x
            return 0.6224*Ts*R*L + 1.7781*Th*R*R + 3.1661*Ts*Ts*L + 19.84*Ts*Ts*R
        def cons(x):
            Ts, Th, R, L = x
            g1 = -Ts + 0.0193*R
            g2 = -Th + 0.00954*R
            g3 = -math.pi*R*R*L - 4/3*math.pi*R**3 + 1296000
            g4 = L - 240
            return np.array([g1, g2, g3, g4])
        return Problem(name, 4, 0.1, 240.0, 0.0, fn, "engineering", cons)
    raise ValueError(f"Unknown engineering problem: {name}")


# ---------------------------------------------------------------------
# Optional CEC 2017 through opfunu
# ---------------------------------------------------------------------

def make_cec2017(fid: int, dim: int) -> Problem:
    """
    Uses opfunu if installed. The opfunu API has varied across versions, so this
    function tries several import paths and naming conventions.
    """
    try:
        import importlib
        candidates = [
            f"opfunu.cec_based.cec2017.F{fid}2017",
            f"opfunu.cec_based.cec2017.F{fid}",
            f"opfunu.cec_based.cec2017"
        ]
        cls = None
        for path in candidates[:2]:
            try:
                mod_name, class_name = path.rsplit(".", 1)
                mod = importlib.import_module(mod_name)
                cls = getattr(mod, class_name)
                break
            except Exception:
                pass
        if cls is None:
            mod = importlib.import_module("opfunu.cec_based.cec2017")
            for cname in [f"F{fid}2017", f"F{fid}", f"F{fid}2017Benchmark", f"F{fid}2017"]:
                if hasattr(mod, cname):
                    cls = getattr(mod, cname)
                    break
            if cls is None:
                # Last-resort search for class names like F12017, F1, F1..., etc.
                for cname in dir(mod):
                    low = cname.lower()
                    if low.startswith(f"f{fid}") and ("2017" in low or low == f"f{fid}"):
                        cand = getattr(mod, cname)
                        if isinstance(cand, type):
                            cls = cand
                            break
        if cls is None:
            raise ImportError("Cannot find requested CEC 2017 class in opfunu.")

        try:
            obj = cls(ndim=dim)
        except TypeError:
            obj = cls(dim)

        def fn(x):
            if hasattr(obj, "evaluate"):
                return float(obj.evaluate(np.asarray(x)))
            if hasattr(obj, "fitness"):
                return float(obj.fitness(np.asarray(x)))
            return float(obj(np.asarray(x)))

        # Bounds in opfunu may be scalars or per-dimension arrays/lists.
        lb_raw = getattr(obj, "lb", getattr(obj, "lower", -100.0))
        ub_raw = getattr(obj, "ub", getattr(obj, "upper", 100.0))
        lb = float(np.asarray(lb_raw, dtype=float).ravel()[0])
        ub = float(np.asarray(ub_raw, dtype=float).ravel()[0])

        # IMPORTANT: do not use getattr(obj, "f_global", getattr(obj, "f_shift", 0.0)).
        # Python evaluates the default argument eagerly, so an array-valued f_shift
        # can crash even when f_global exists. Also f_shift is a shifted vector,
        # not the function optimum value. For CEC 2017, opfunu usually exposes
        # the optimum/bias as f_global or f_bias. Fall back to 0 only if unknown.
        opt = 0.0
        for attr in ("f_global", "f_bias", "bias", "global_minimum"):
            if hasattr(obj, attr):
                val = getattr(obj, attr)
                arr = np.asarray(val, dtype=float).ravel()
                if arr.size == 1:
                    opt = float(arr[0])
                    break

        return Problem(name=f"cec2017_f{fid}", dim=dim, lb=lb, ub=ub, optimum=opt, fn=fn, family="cec2017")
    except Exception as e:
        raise RuntimeError(
            "CEC 2017 requires opfunu. Install with: pip install opfunu. "
            f"Original error: {e}"
        )


# ---------------------------------------------------------------------
# Optional BBOB through cocoex
# ---------------------------------------------------------------------

def make_bbob(fid: int, dim: int, instance: int = 1) -> Problem:
    """
    Uses cocoex if installed. BBOB problem ids are retrieved from the suite.
    This wrapper evaluates the selected function and instance.
    """
    try:
        import cocoex
        suite = cocoex.Suite("bbob", "", f"dimensions: {dim} function_indices: {fid} instance_indices: {instance}")
        try:
            problem = next(iter(suite))
        except StopIteration:
            raise RuntimeError(f"No BBOB problem returned for function {fid}, dimension {dim}, instance {instance}.")
        lb = float(problem.lower_bounds[0])
        ub = float(problem.upper_bounds[0])
        def fn(x):
            return float(problem(np.asarray(x, dtype=float)))
        # BBOB optimum value is usually available as final_target_hit info only;
        # use 0 error target convention for reporting raw best value unless known.
        return Problem(name=f"bbob_f{fid}_i{instance}", dim=dim, lb=lb, ub=ub, optimum=0.0, fn=fn, family="bbob")
    except Exception as e:
        raise RuntimeError(
            "BBOB requires cocoex/coco-experiment. Install with: pip install coco-experiment. "
            f"Original error: {e}"
        )


# =============================================================================
# Diagnostics and evaluator
# =============================================================================

def clip_and_count(x, lb, ub):
    before = np.asarray(x).copy()
    y = np.clip(before, lb, ub)
    return y, int(np.sum(before != y))


def population_diversity(pop, lb, ub):
    n = pop.shape[0]
    if n < 2:
        return 0.0
    diffs = pop[:, None, :] - pop[None, :, :]
    dist = np.sqrt(np.sum(diffs*diffs, axis=2))
    tri = dist[np.triu_indices(n, 1)]
    denom = np.sqrt(pop.shape[1]) * (ub - lb)
    return float(np.mean(tri) / max(denom, 1e-12))


def mean_step_size(old, new, lb, ub):
    step = np.sqrt(np.sum((new - old)**2, axis=1))
    denom = np.sqrt(old.shape[1]) * (ub - lb)
    return float(np.mean(step) / max(denom, 1e-12))


class Evaluator:
    def __init__(self, problem: Problem, budget: int):
        self.problem = problem
        self.budget = int(budget)
        self.evals = 0
        self.best_f = float("inf")
        self.best_x = None
        self.history = []

    def evaluate_one(self, x):
        if self.evals >= self.budget:
            return float("inf")
        f = self.problem.evaluate(np.asarray(x, dtype=float))
        self.evals += 1
        if f < self.best_f:
            self.best_f = f
            self.best_x = np.asarray(x).copy()
        self.history.append(abs(self.best_f - self.problem.optimum))
        return f

    def evaluate_pop(self, pop):
        vals = np.empty(pop.shape[0])
        for i in range(pop.shape[0]):
            vals[i] = self.evaluate_one(pop[i])
            if self.evals >= self.budget:
                if i + 1 < pop.shape[0]:
                    vals[i+1:] = float("inf")
                break
        return vals

    @property
    def error(self):
        return float(abs(self.best_f - self.problem.optimum))


def stagnation_fraction(history, window=100, eps=1e-12):
    if len(history) <= window:
        return 0.0
    total = 0
    stuck = 0
    for i in range(window, len(history)):
        total += 1
        if history[i-window] - history[i] < eps:
            stuck += 1
    return stuck / max(total, 1)


# =============================================================================
# Optimizers
# =============================================================================

class Optimizer:
    name = "base"
    root_family = "unknown"
    novelty_role = "unknown"

    def __init__(self, pop_size=30, variant="full"):
        self.pop_size = int(pop_size)
        self.variant = variant

    def init_pop(self, rng, problem):
        return rng.uniform(problem.lb, problem.ub, size=(self.pop_size, problem.dim))

    def finish(self, ev, diversities, steps, hits):
        return {
            "best_f": ev.best_f,
            "error": ev.error,
            "history": ev.history,
            "diversities": diversities,
            "steps": steps,
            "boundary_hits": hits,
            "evaluations": ev.evals,
        }

    def run(self, problem, budget, seed):
        raise NotImplementedError


class RS(Optimizer):
    name = "rs"
    root_family = "RS / random sampling"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        diversities, steps = [], []
        last = None
        while ev.evals < budget:
            pop = self.init_pop(rng, problem)
            ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            if last is not None:
                steps.append(mean_step_size(last[:len(pop)], pop[:len(last)], problem.lb, problem.ub))
            last = pop
        return self.finish(ev, diversities, steps, 0)


class LS(Optimizer):
    name = "ls"
    root_family = "LS / local perturbation"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        x = rng.uniform(problem.lb, problem.ub, size=problem.dim)
        fx = ev.evaluate_one(x)
        sigma = 0.1 * (problem.ub - problem.lb)
        diversities, steps = [], []
        hits = 0
        while ev.evals < budget:
            old = x.copy()
            y = x + rng.normal(0, sigma, size=problem.dim)
            y, h = clip_and_count(y, problem.lb, problem.ub)
            hits += h
            fy = ev.evaluate_one(y)
            if fy < fx:
                x, fx = y, fy
                sigma *= 1.02
            else:
                sigma *= 0.995
            diversities.append(population_diversity(np.vstack([x, y]), problem.lb, problem.ub))
            steps.append(float(np.linalg.norm(x-old)/(np.sqrt(problem.dim)*(problem.ub-problem.lb))))
        return self.finish(ev, diversities, steps, hits)


class SA(Optimizer):
    name = "sa"
    root_family = "SA / probabilistic worsening acceptance"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        x = rng.uniform(problem.lb, problem.ub, problem.dim)
        fx = ev.evaluate_one(x)
        T0 = abs(fx) + 1.0
        sigma = 0.1 * (problem.ub - problem.lb)
        hits = 0
        diversities, steps = [], []
        while ev.evals < budget:
            old = x.copy()
            t = ev.evals / budget
            T = T0 * (1 - t + 1e-6)
            y = x + rng.normal(0, sigma, problem.dim)
            y, h = clip_and_count(y, problem.lb, problem.ub)
            hits += h
            fy = ev.evaluate_one(y)
            if fy < fx or rng.random() < np.exp(-(fy-fx)/max(T, 1e-12)):
                x, fx = y, fy
            diversities.append(population_diversity(np.vstack([x, y]), problem.lb, problem.ub))
            steps.append(float(np.linalg.norm(x-old)/(np.sqrt(problem.dim)*(problem.ub-problem.lb))))
        return self.finish(ev, diversities, steps, hits)


class TS(Optimizer):
    name = "ts"
    root_family = "TS / tabu memory local search"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        x = rng.uniform(problem.lb, problem.ub, problem.dim)
        fx = ev.evaluate_one(x)
        tabu = []
        tabu_len = 20
        sigma = 0.1 * (problem.ub - problem.lb)
        hits = 0
        diversities, steps = [], []
        while ev.evals < budget:
            old = x.copy()
            candidates = []
            for _ in range(min(10, budget-ev.evals)):
                y = x + rng.normal(0, sigma, problem.dim)
                y, h = clip_and_count(y, problem.lb, problem.ub)
                hits += h
                # simple tabu by rounded location hash
                key = tuple(np.round(y, 2))
                fy = ev.evaluate_one(y)
                if key not in tabu:
                    candidates.append((fy, y, key))
                if ev.evals >= budget:
                    break
            if candidates:
                fy, y, key = min(candidates, key=lambda z: z[0])
                x, fx = y, fy
                tabu.append(key)
                tabu = tabu[-tabu_len:]
            diversities.append(0.0)
            steps.append(float(np.linalg.norm(x-old)/(np.sqrt(problem.dim)*(problem.ub-problem.lb))))
        return self.finish(ev, diversities, steps, hits)


class GA(Optimizer):
    name = "ga"
    root_family = "GA / crossover mutation selection"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        n, d = self.pop_size, problem.dim
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        sigma = 0.05 * (problem.ub - problem.lb)
        while ev.evals < budget:
            old = pop.copy()
            new = []
            while len(new) < n and ev.evals < budget:
                i, j = rng.choice(n, 2, replace=False)
                p1, p2 = pop[i], pop[j]
                alpha = rng.random(d)
                child = alpha*p1 + (1-alpha)*p2
                child += rng.normal(0, sigma, d)
                child, h = clip_and_count(child, problem.lb, problem.ub)
                hits += h
                new.append(child)
            if not new:
                break
            new = np.asarray(new)
            new_vals = ev.evaluate_pop(new)
            comb = np.vstack([pop, new])
            comb_vals = np.concatenate([vals, new_vals])
            idx = np.argsort(comb_vals)[:n]
            pop, vals = comb[idx], comb_vals[idx]
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class ES(Optimizer):
    name = "es"
    root_family = "ES / mutation selection"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        mu = max(2, self.pop_size//2)
        lam = self.pop_size
        parents = rng.uniform(problem.lb, problem.ub, size=(mu, problem.dim))
        vals = ev.evaluate_pop(parents)
        sigma = 0.2 * (problem.ub-problem.lb)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = parents.copy()
            children = []
            for _ in range(lam):
                p = parents[rng.integers(mu)]
                c = p + rng.normal(0, sigma, problem.dim)
                c, h = clip_and_count(c, problem.lb, problem.ub)
                hits += h
                children.append(c)
            children = np.asarray(children)
            cvals = ev.evaluate_pop(children)
            idx = np.argsort(cvals)[:mu]
            parents, vals = children[idx], cvals[idx]
            sigma *= 0.99
            diversities.append(population_diversity(parents, problem.lb, problem.ub))
            steps.append(mean_step_size(old[:len(parents)], parents, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class DE(Optimizer):
    name = "de"
    root_family = "DE / vector-difference mutation"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        n, d = self.pop_size, problem.dim
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        F, CR = 0.5, 0.9
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            for i in range(n):
                ids = [k for k in range(n) if k != i]
                a, b, c = rng.choice(ids, 3, replace=False)
                mutant = pop[a] + F*(pop[b]-pop[c])
                mask = rng.random(d) < CR
                mask[rng.integers(d)] = True
                trial = np.where(mask, mutant, pop[i])
                trial, h = clip_and_count(trial, problem.lb, problem.ub)
                hits += h
                ftrial = ev.evaluate_one(trial)
                if ftrial < vals[i]:
                    pop[i], vals[i] = trial, ftrial
                if ev.evals >= budget: break
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class PSO(Optimizer):
    name = "pso"
    root_family = "PSO / elite attraction"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem)
        vel = rng.normal(0, 0.05*(problem.ub-problem.lb), size=pop.shape)
        vals = ev.evaluate_pop(pop)
        pbest, pvals = pop.copy(), vals.copy()
        gbest = pop[np.argmin(vals)].copy()
        gval = np.min(vals)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            r1, r2 = rng.random(pop.shape), rng.random(pop.shape)
            w = 0.72 if self.variant != "generic_phase" else 0.9 - 0.5*(ev.evals/budget)
            vel = w*vel + 1.49*r1*(pbest-pop) + 1.49*r2*(gbest-pop)
            pop = pop + vel
            pop, h = clip_and_count(pop, problem.lb, problem.ub)
            hits += h
            vals = ev.evaluate_pop(pop)
            imp = vals < pvals
            pbest[imp], pvals[imp] = pop[imp], vals[imp]
            if np.min(vals) < gval:
                gval = np.min(vals); gbest = pop[np.argmin(vals)].copy()
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class ACO(Optimizer):
    name = "aco"
    root_family = "ACO / distribution pheromone memory"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        # Continuous ACO-style Gaussian archive sampler.
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        n, d = self.pop_size, problem.dim
        archive = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(archive)
        hits, diversities, steps = 0, [], []
        q = 0.5
        xi = 0.85
        while ev.evals < budget:
            old = archive.copy()
            order = np.argsort(vals)
            archive, vals = archive[order], vals[order]
            ranks = np.arange(n)
            weights = np.exp(-(ranks**2)/(2*(q*n)**2))
            weights /= np.sum(weights)
            new = []
            sigma = xi * np.mean(np.abs(archive[:, None, :] - archive[None, :, :]), axis=(0,1))
            sigma = np.maximum(sigma, 1e-12)
            for _ in range(n):
                k = rng.choice(n, p=weights)
                child = rng.normal(archive[k], sigma)
                child, h = clip_and_count(child, problem.lb, problem.ub)
                hits += h
                new.append(child)
            new = np.asarray(new)
            nvals = ev.evaluate_pop(new)
            comb = np.vstack([archive, new])
            cvals = np.concatenate([vals, nvals])
            idx = np.argsort(cvals)[:n]
            archive, vals = comb[idx], cvals[idx]
            diversities.append(population_diversity(archive, problem.lb, problem.ub))
            steps.append(mean_step_size(old, archive, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class EDA(Optimizer):
    name = "eda"
    root_family = "EDA / distribution learning"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        n, d = self.pop_size, problem.dim
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            elite = pop[np.argsort(vals)[:max(2, n//3)]]
            mean = np.mean(elite, axis=0)
            std = np.std(elite, axis=0) + 1e-6*(problem.ub-problem.lb)
            pop = rng.normal(mean, std, size=(n, d))
            pop, h = clip_and_count(pop, problem.lb, problem.ub)
            hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class CMAES(Optimizer):
    name = "cmaes"
    root_family = "CMA-ES / covariance adaptation"
    novelty_role = "root"

    def run(self, problem, budget, seed):
        try:
            import cma
            ev = Evaluator(problem, budget)
            x0 = np.random.default_rng(seed).uniform(problem.lb, problem.ub, problem.dim)
            sigma0 = 0.2*(problem.ub-problem.lb)
            opts = {"bounds": [problem.lb, problem.ub], "seed": seed, "popsize": self.pop_size, "verbose": -9}
            es = cma.CMAEvolutionStrategy(x0, sigma0, opts)
            diversities, steps, hits = [], [], 0
            last = None
            while not es.stop() and ev.evals < budget:
                xs = es.ask()
                xs = [np.clip(np.asarray(x), problem.lb, problem.ub) for x in xs]
                vals = [ev.evaluate_one(x) for x in xs]
                es.tell(xs, vals)
                pop = np.asarray(xs)
                diversities.append(population_diversity(pop, problem.lb, problem.ub))
                if last is not None and len(last) == len(pop):
                    steps.append(mean_step_size(last, pop, problem.lb, problem.ub))
                last = pop
            return self.finish(ev, diversities, steps, hits)
        except ImportError as e:
            raise RuntimeError(
                "CMA-ES requires the optional package 'cma'. Install it with: pip install cma. "
                "The pipeline no longer silently replaces CMA-ES with EDA because that would invalidate paper results."
            ) from e
        except Exception as e:
            raise RuntimeError(f"CMA-ES failed during execution: {e}") from e


# ---------------------------------------------------------------------
# Metaphor-based algorithms
# ---------------------------------------------------------------------
# They include variants full, no_novel_operator, generic_phase, root_mapped.

class GWO(Optimizer):
    name = "gwo"
    root_family = "PSO-like multi-elite attraction"
    novelty_role = "metaphor"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            order = np.argsort(vals)
            leaders = [pop[order[0]], pop[order[1]], pop[order[2]]]
            a = 2*(1-ev.evals/budget)
            if self.variant == "generic_phase": a = 1.0
            if self.variant == "root_mapped":
                pop = pop + rng.random(pop.shape)*(leaders[0]-pop)
            else:
                use_leaders = leaders[:1] if self.variant == "no_novel_operator" else leaders
                xs = []
                for L in use_leaders:
                    A = 2*a*rng.random(pop.shape)-a
                    C = 2*rng.random(pop.shape)
                    xs.append(L - A*np.abs(C*L-pop))
                pop = np.mean(xs, axis=0)
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class WOA(Optimizer):
    name = "woa"
    root_family = "GWO/MFO-like elite attraction"
    novelty_role = "metaphor"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            best = pop[np.argmin(vals)]
            a = 2*(1-ev.evals/budget)
            if self.variant == "generic_phase": a = 1.0
            for i in range(self.pop_size):
                if self.variant == "root_mapped":
                    pop[i] = pop[i] + rng.random(problem.dim)*(best-pop[i])
                elif self.variant == "no_novel_operator" or rng.random() < 0.5:
                    A = 2*a*rng.random(problem.dim)-a
                    C = 2*rng.random(problem.dim)
                    pop[i] = best - A*np.abs(C*best-pop[i])
                else:
                    l = rng.uniform(-1, 1, problem.dim)
                    D = np.abs(best-pop[i])
                    pop[i] = D*np.exp(l)*np.cos(2*np.pi*l) + best
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class HHO(Optimizer):
    name = "hho"
    root_family = "phase-based elite attraction"
    novelty_role = "metaphor"

    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed)
        ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem)
        vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            rabbit = pop[np.argmin(vals)]
            mean = np.mean(pop, axis=0)
            E1 = 2*(1-ev.evals/budget)
            if self.variant == "generic_phase": E1 = 1
            for i in range(self.pop_size):
                E = E1*(2*rng.random()-1)
                if self.variant == "root_mapped":
                    pop[i] = pop[i] + rng.random(problem.dim)*(rabbit-pop[i])
                elif self.variant == "no_novel_operator":
                    pop[i] = rabbit - rng.random(problem.dim)*np.abs(rabbit-pop[i])
                elif abs(E) >= 1:
                    r = pop[rng.integers(self.pop_size)]
                    pop[i] = r - rng.random(problem.dim)*np.abs(r - 2*rng.random(problem.dim)*pop[i])
                else:
                    if rng.random() < 0.5:
                        pop[i] = rabbit - E*np.abs(rabbit-pop[i])
                    else:
                        pop[i] = rabbit - E*np.abs(rabbit-mean)
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class MPA(Optimizer):
    name = "mpa"
    root_family = "phase switching with elite guidance"
    novelty_role = "metaphor"
    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed); ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem); vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy(); elite = pop[np.argmin(vals)]
            t = ev.evals/budget
            if self.variant == "root_mapped":
                pop = pop + rng.random(pop.shape)*(elite-pop)
            else:
                if self.variant == "no_novel_operator":
                    step = rng.normal(0, 0.1, pop.shape)*(elite-pop)
                else:
                    if self.variant == "generic_phase": phase = int(3*t)+1
                    else: phase = 1 if t < 1/3 else (2 if t < 2/3 else 3)
                    if phase == 1:
                        step = rng.normal(0, 1, pop.shape)*(elite-pop)
                    elif phase == 2:
                        step = np.clip(rng.standard_cauchy(pop.shape), -10, 10)*0.01*(problem.ub-problem.lb)
                    else:
                        step = rng.normal(0, 0.05, pop.shape)*(elite-pop)
                pop = pop + step
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class SMA(Optimizer):
    name = "sma"
    root_family = "adaptive weighted elite attraction"
    novelty_role = "metaphor"
    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed); ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem); vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            order = np.argsort(vals); best = pop[order[0]]
            worst, bestv = vals[order[-1]], vals[order[0]]
            span = abs(worst-bestv)+1e-12
            weights = 1 + rng.random(len(vals))*np.log10((worst-vals+1e-12)/span + 1)
            if self.variant == "no_novel_operator": weights[:] = 1.0
            if self.variant == "root_mapped":
                pop = pop + rng.random(pop.shape)*(best-pop)
            else:
                vb = (1-ev.evals/budget) if self.variant != "generic_phase" else 0.5
                for i in range(self.pop_size):
                    a, b = rng.choice(self.pop_size, 2, replace=False)
                    pop[i] = best + vb*weights[i]*(pop[a]-pop[b])
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class EO(Optimizer):
    name = "eo"
    root_family = "elite-pool attraction"
    novelty_role = "metaphor"
    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed); ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem); vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            order = np.argsort(vals)
            pool = pop[order[:4]] if self.variant != "no_novel_operator" else pop[order[:1]]
            mean_pool = np.mean(pool, axis=0)
            lam = (1-ev.evals/budget) if self.variant != "generic_phase" else 0.5
            if self.variant == "root_mapped":
                pop = pop + rng.random(pop.shape)*(pool[0]-pop)
            else:
                for i in range(self.pop_size):
                    eq = pool[rng.integers(len(pool))]
                    F = np.exp(-lam*rng.random(problem.dim))
                    G = rng.normal(0, 0.1, problem.dim)
                    pop[i] = eq + (pop[i]-eq)*F + G*(mean_pool-pop[i])
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


class RIME(Optimizer):
    name = "rime"
    root_family = "soft/hard phase switching"
    novelty_role = "metaphor"
    def run(self, problem, budget, seed):
        rng = np.random.default_rng(seed); ev = Evaluator(problem, budget)
        pop = self.init_pop(rng, problem); vals = ev.evaluate_pop(pop)
        hits, diversities, steps = 0, [], []
        while ev.evals < budget:
            old = pop.copy()
            best = pop[np.argmin(vals)]
            factor = (1-ev.evals/budget) if self.variant != "generic_phase" else 0.5
            if self.variant == "root_mapped":
                pop = pop + rng.random(pop.shape)*(best-pop)
            else:
                for i in range(self.pop_size):
                    if self.variant == "no_novel_operator" or rng.random() < 0.5:
                        pop[i] = best + factor*rng.normal(0, 0.1, problem.dim)*(problem.ub-problem.lb)
                    else:
                        mask = rng.random(problem.dim) < 0.5
                        child = pop[i].copy(); child[mask] = best[mask]
                        pop[i] = child + factor*0.05*rng.normal(0, 1, problem.dim)*(problem.ub-problem.lb)
            pop, h = clip_and_count(pop, problem.lb, problem.ub); hits += h
            vals = ev.evaluate_pop(pop)
            diversities.append(population_diversity(pop, problem.lb, problem.ub))
            steps.append(mean_step_size(old, pop, problem.lb, problem.ub))
        return self.finish(ev, diversities, steps, hits)


ALGORITHMS = {
    "rs": RS, "ls": LS, "sa": SA, "ts": TS, "ga": GA, "es": ES,
    "de": DE, "pso": PSO, "aco": ACO, "eda": EDA, "cmaes": CMAES,
    "gwo": GWO, "woa": WOA, "hho": HHO, "mpa": MPA, "sma": SMA, "eo": EO, "rime": RIME,
}

METAPHOR_ALGS = {"gwo", "woa", "hho", "mpa", "sma", "eo", "rime"}
ABLATION_VARIANTS = ["full", "no_novel_operator", "generic_phase", "root_mapped"]


# =============================================================================
# Experiment and analysis
# =============================================================================

@dataclass
class RunResult:
    algorithm: str
    variant: str
    root_family: str
    novelty_role: str
    benchmark_family: str
    problem: str
    dim: int
    seed: int
    budget: int
    pop_size: int
    best_f: float
    error: float
    runtime_sec: float
    evaluations: int
    boundary_hits: int
    success_1e_3: int
    success_1e_5: int
    success_1e_8: int
    mean_diversity: float
    final_diversity: float
    mean_step: float
    final_step: float
    stagnation_fraction: float


def make_problem_from_args(args, family, name_or_id, dim):
    if family == "classical":
        return make_classical(str(name_or_id), dim)
    if family == "transformed":
        # names like shifted_rastrigin or rotated_rastrigin
        s = str(name_or_id)
        if s.startswith("shifted_"):
            return make_transformed(s.replace("shifted_", ""), dim, "shifted", args.seed)
        if s.startswith("rotated_"):
            return make_transformed(s.replace("rotated_", ""), dim, "rotated", args.seed)
        if s.startswith("shifted_rotated_"):
            return make_transformed(s.replace("shifted_rotated_", ""), dim, "shifted_rotated", args.seed)
        return make_classical(s, dim)
    if family == "engineering":
        return make_engineering(str(name_or_id))
    if family == "cec2017":
        return make_cec2017(int(name_or_id), dim)
    if family == "bbob":
        if isinstance(name_or_id, (tuple, list)):
            fid, inst = int(name_or_id[0]), int(name_or_id[1])
        else:
            fid, inst = int(name_or_id), int(getattr(args, "bbob_instance", 1))
        return make_bbob(fid, dim, instance=inst)
    raise ValueError(f"Unknown benchmark family: {family}")


def run_one(alg_name, variant, problem, budget, seed, pop_size):
    cls = ALGORITHMS[alg_name]
    opt = cls(pop_size=pop_size, variant=variant)
    t0 = time.time()
    out = opt.run(problem, budget, seed)
    runtime = time.time() - t0
    divs = out.get("diversities", [])
    steps = out.get("steps", [])
    err = float(out["error"])
    return RunResult(
        algorithm=alg_name, variant=variant, root_family=opt.root_family, novelty_role=opt.novelty_role,
        benchmark_family=problem.family, problem=problem.name, dim=problem.dim, seed=seed,
        budget=budget, pop_size=pop_size, best_f=float(out["best_f"]), error=err,
        runtime_sec=runtime, evaluations=int(out["evaluations"]),
        boundary_hits=int(out["boundary_hits"]),
        success_1e_3=int(err <= 1e-3), success_1e_5=int(err <= 1e-5), success_1e_8=int(err <= 1e-8),
        mean_diversity=float(np.mean(divs)) if divs else 0.0,
        final_diversity=float(divs[-1]) if divs else 0.0,
        mean_step=float(np.mean(steps)) if steps else 0.0,
        final_step=float(steps[-1]) if steps else 0.0,
        stagnation_fraction=stagnation_fraction(out.get("history", [])),
    )


def build_problem_plan(args):
    plan = []
    for family in args.benchmarks:
        if family in ["classical", "transformed"]:
            for dim in args.dims:
                names = args.functions
                for name in names:
                    if family == "classical" and name in CLASSICAL:
                        plan.append((family, name, dim))
                    elif family == "transformed" and (name.startswith("shifted_") or name.startswith("rotated_") or name.startswith("shifted_rotated_")):
                        plan.append((family, name, dim))
        elif family == "engineering":
            for name in args.engineering_functions:
                plan.append((family, name, -1))
        elif family == "cec2017":
            for dim in args.dims:
                for fid in args.cec_functions:
                    plan.append((family, fid, dim))
        elif family == "bbob":
            for dim in args.dims:
                for fid in args.bbob_functions:
                    for inst in getattr(args, "bbob_instances", [getattr(args, "bbob_instance", 1)]):
                        plan.append((family, (fid, inst), dim))
    return plan


def run_experiment(args):
    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "config.json").write_text(json.dumps(vars(args), indent=2), encoding="utf-8")

    rows = []
    skipped_rows = []
    plan = build_problem_plan(args)
    if not plan:
        raise RuntimeError("No benchmark problems selected. Check --benchmarks and --functions.")

    for family, problem_id, dim in plan:
        try:
            problem = make_problem_from_args(args, family, problem_id, dim if dim > 0 else 1)
        except Exception as e:
            msg = str(e)
            print(f"[SKIP] {family:11s} {str(problem_id):25s} D={dim:3d} unavailable: {msg}")
            skipped_rows.append({
                "benchmark_family": family,
                "problem": str(problem_id),
                "dim": dim,
                "reason": msg,
            })
            pd.DataFrame(skipped_rows).to_csv(outdir / "skipped_problems.csv", index=False)
            continue

        budget = int(args.budget_mult * problem.dim)
        for alg in args.algorithms:
            variants = ABLATION_VARIANTS if (args.with_ablations and alg in METAPHOR_ALGS) else ["full"]
            for variant in variants:
                for r in range(args.runs):
                    seed = args.seed + 104729*r + 1009*problem.dim + stable_hash_int(str(problem_id) + alg + variant)
                    print(f"[RUN] {family:11s} {problem.name:25s} D={problem.dim:3d} alg={alg:6s} var={variant:18s} run={r+1}/{args.runs}")
                    try:
                        res = run_one(alg, variant, problem, budget, seed, args.pop_size)
                        row = asdict(res)
                        row["status"] = "ok"
                        row["error_message"] = ""
                        rows.append(row)
                    except Exception as e:
                        rows.append({
                            "algorithm": alg, "variant": variant, "root_family": ALGORITHMS[alg].root_family,
                            "novelty_role": ALGORITHMS[alg].novelty_role, "benchmark_family": family,
                            "problem": getattr(problem, "name", str(problem_id)), "dim": getattr(problem, "dim", dim),
                            "seed": seed, "budget": budget, "pop_size": args.pop_size,
                            "best_f": np.nan, "error": np.nan, "runtime_sec": np.nan, "evaluations": 0,
                            "boundary_hits": 0, "success_1e_3": 0, "success_1e_5": 0, "success_1e_8": 0,
                            "mean_diversity": np.nan, "final_diversity": np.nan, "mean_step": np.nan,
                            "final_step": np.nan, "stagnation_fraction": np.nan,
                            "status": "failed", "error_message": str(e),
                        })
                        print("[ERROR]", e)
                    pd.DataFrame(rows).to_csv(outdir / "raw_runs_live.csv", index=False)

    if skipped_rows:
        pd.DataFrame(skipped_rows).to_csv(outdir / "skipped_problems.csv", index=False)
    df = pd.DataFrame(rows)
    df.to_csv(outdir / "raw_runs.csv", index=False)
    if df.empty:
        raise RuntimeError("No runs were completed. Check dependencies and benchmark selections. See skipped_problems.csv if created.")
    return df

def summarize(df, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    clean = df.dropna(subset=["error"]).copy()
    group_cols = ["algorithm", "variant", "root_family", "novelty_role", "benchmark_family", "problem", "dim"]
    summary = clean.groupby(group_cols).agg(
        median_error=("error", "median"),
        mean_error=("error", "mean"),
        std_error=("error", "std"),
        iqr_error=("error", lambda x: np.percentile(x, 75)-np.percentile(x, 25)),
        median_runtime=("runtime_sec", "median"),
        success_1e_3=("success_1e_3", "mean"),
        success_1e_5=("success_1e_5", "mean"),
        success_1e_8=("success_1e_8", "mean"),
        mean_diversity=("mean_diversity", "mean"),
        final_diversity=("final_diversity", "mean"),
        mean_step=("mean_step", "mean"),
        boundary_hits=("boundary_hits", "mean"),
        stagnation_fraction=("stagnation_fraction", "mean"),
    ).reset_index()
    summary.to_csv(outdir / "summary_fixed_budget.csv", index=False)

    full = summary[summary["variant"] == "full"].copy()
    full["rank_error"] = full.groupby(["benchmark_family", "problem", "dim"])["median_error"].rank(method="average")
    ranks = full.groupby(["algorithm", "root_family", "novelty_role"]).agg(
        mean_rank=("rank_error", "mean"),
        median_error=("median_error", "median"),
        median_runtime=("median_runtime", "median"),
        success_1e_3=("success_1e_3", "mean"),
    ).reset_index().sort_values("mean_rank")
    ranks.to_csv(outdir / "rank_summary.csv", index=False)

    abl = summary[summary["algorithm"].isin(METAPHOR_ALGS)].copy()
    if len(abl):
        pivot = abl.pivot_table(index=["algorithm","benchmark_family","problem","dim"], columns="variant", values="median_error")
        pivot = pivot.reset_index()
        for c in ["no_novel_operator","generic_phase","root_mapped"]:
            if c in pivot.columns and "full" in pivot.columns:
                pivot[f"degradation_{c}"] = pivot[c] / (pivot["full"] + 1e-300)
        pivot.to_csv(outdir / "ablation_summary.csv", index=False)

    behavioral = summary.groupby(["algorithm", "variant", "root_family"]).agg(
        mean_diversity=("mean_diversity", "mean"),
        final_diversity=("final_diversity", "mean"),
        mean_step=("mean_step", "mean"),
        boundary_hits=("boundary_hits", "mean"),
        stagnation_fraction=("stagnation_fraction", "mean"),
        median_runtime=("median_runtime", "median"),
    ).reset_index()
    behavioral.to_csv(outdir / "behavioral_summary.csv", index=False)

    # Provisional MENA decision
    decisions = []
    abl_path = outdir / "ablation_summary.csv"
    abl_df = pd.read_csv(abl_path) if abl_path.exists() else pd.DataFrame()
    for alg in sorted(clean["algorithm"].unique()):
        cls = ALGORITHMS[alg]
        if cls.novelty_role == "root":
            decisions.append({"algorithm": alg, "root_family": cls.root_family, "decision": "root mechanism", "reason": "Reference root family used for comparison."})
            continue
        r = ranks[ranks["algorithm"] == alg]
        mean_rank = float(r["mean_rank"].iloc[0]) if len(r) else np.nan
        sub = abl_df[abl_df["algorithm"] == alg] if len(abl_df) else pd.DataFrame()
        supported = False
        if len(sub):
            deg_cols = [c for c in sub.columns if c.startswith("degradation_")]
            if deg_cols:
                supported = bool((sub[deg_cols].median(numeric_only=True) > 1.10).any())
        if supported and mean_rank <= max(4, len(ALGORITHMS)/4):
            decision = "scientifically necessary candidate"
            reason = "Competitive full method and ablation degradation; verify statistical and behavioral evidence."
        elif supported:
            decision = "mechanistic promise"
            reason = "Ablation supports at least one component, but overall performance needs stronger support."
        elif mean_rank <= max(4, len(ALGORITHMS)/4):
            decision = "useful variant/hybrid"
            reason = "Competitive but no strong ablation evidence of a distinct mechanism."
        else:
            decision = "insufficient evidence"
            reason = "No strong mechanism-reduction evidence under current protocol."
        decisions.append({"algorithm": alg, "root_family": cls.root_family, "mean_rank": mean_rank, "ablation_supported": supported, "decision": decision, "reason": reason})
    pd.DataFrame(decisions).to_csv(outdir / "mena_decision_summary.csv", index=False)

    if friedmanchisquare is not None:
        stat_rows = []
        for (fam, prob, dim), g in clean[clean["variant"]=="full"].groupby(["benchmark_family","problem","dim"]):
            algs = sorted(g["algorithm"].unique())
            if len(algs) >= 3:
                min_len = min(len(g[g["algorithm"]==a]) for a in algs)
                if min_len >= 5:
                    vals = [g[g["algorithm"]==a]["error"].values[:min_len] for a in algs]
                    try:
                        stat, p = friedmanchisquare(*vals)
                        stat_rows.append({"benchmark_family": fam, "problem": prob, "dim": dim, "friedman_stat": stat, "p_value": p})
                    except Exception as e:
                        stat_rows.append({"benchmark_family": fam, "problem": prob, "dim": dim, "error": str(e)})
        pd.DataFrame(stat_rows).to_csv(outdir / "statistical_tests.csv", index=False)

    write_latex_tables(outdir)
    make_plots(clean, outdir)


def _escape_latex_value(x):
    """Small dependency-free LaTeX escaping helper used if pandas/Jinja2 export is unavailable."""
    if pd.isna(x):
        return ""
    text = str(x)
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for a, b in replacements.items():
        text = text.replace(a, b)
    return text


def _manual_latex_table(df, caption, label):
    """Write a simple LaTeX table without requiring Jinja2."""
    df = df.head(40).copy()
    cols = list(df.columns)
    colspec = "l" * max(1, len(cols))
    lines = [
        r"\begin{table}",
        r"\centering",
        r"\caption{" + _escape_latex_value(caption) + "}",
        r"\label{" + _escape_latex_value(label) + "}",
        r"\begin{tabular}{" + colspec + "}",
        r"\toprule",
        " & ".join(_escape_latex_value(c) for c in cols) + r" \\",
        r"\midrule",
    ]
    for _, row in df.iterrows():
        lines.append(" & ".join(_escape_latex_value(row[c]) for c in cols) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def write_latex_tables(outdir):
    outdir = Path(outdir)
    tdir = outdir / "latex_tables"; tdir.mkdir(exist_ok=True)
    tables = {
        "rank_summary.csv": ("table_rank_summary.tex", "Mean rank summary across benchmark families.", "tab:rank_summary"),
        "ablation_summary.csv": ("table_ablation_summary.tex", "Ablation summary for mechanism isolation.", "tab:ablation_summary"),
        "behavioral_summary.csv": ("table_behavioral_summary.tex", "Behavioral diagnostics summary.", "tab:behavioral_summary"),
        "mena_decision_summary.csv": ("table_mena_decisions.tex", "Provisional MENA decision outcomes.", "tab:mena_decisions"),
        "summary_fixed_budget.csv": ("table_fixed_budget.tex", "Fixed-budget performance summary.", "tab:fixed_budget"),
    }
    for csv_name, (tex_name, caption, label) in tables.items():
        p = outdir / csv_name
        if p.exists():
            df = pd.read_csv(p)
            try:
                tex = df.head(40).to_latex(index=False, escape=True, caption=caption, label=label)
            except ImportError as e:
                print(f"[WARN] pandas LaTeX export needs optional dependency Jinja2 ({e}). Using dependency-free LaTeX fallback for {csv_name}.")
                tex = _manual_latex_table(df, caption, label)
            (tdir / tex_name).write_text(tex, encoding="utf-8")


def make_plots(df, outdir):
    outdir = Path(outdir)
    pdir = outdir / "plots"; pdir.mkdir(exist_ok=True)
    full = df[df["variant"]=="full"].copy()
    if len(full):
        plt.figure(figsize=(10,6))
        for alg, g in full.groupby("algorithm"):
            plt.scatter(g["runtime_sec"], g["error"], label=alg, alpha=0.6)
        plt.yscale("log")
        plt.xlabel("Runtime (s)")
        plt.ylabel("Final error / penalized error")
        plt.title("Cost-performance scatter")
        plt.legend(fontsize=7, ncol=2)
        plt.tight_layout()
        plt.savefig(pdir / "runtime_vs_error.png", dpi=200)
        plt.close()

        plt.figure(figsize=(10,6))
        for alg, g in full.groupby("algorithm"):
            plt.scatter(g["mean_diversity"], g["stagnation_fraction"], label=alg, alpha=0.6)
        plt.xlabel("Mean diversity")
        plt.ylabel("Stagnation fraction")
        plt.title("Behavioral diagnostic: diversity vs stagnation")
        plt.legend(fontsize=7, ncol=2)
        plt.tight_layout()
        plt.savefig(pdir / "diversity_vs_stagnation.png", dpi=200)
        plt.close()

    abl_path = outdir / "ablation_summary.csv"
    if abl_path.exists():
        abl = pd.read_csv(abl_path)
        deg_cols = [c for c in abl.columns if c.startswith("degradation_")]
        if deg_cols:
            med = abl.groupby("algorithm")[deg_cols].median(numeric_only=True)
            ax = med.plot(kind="bar", figsize=(12,5))
            ax.axhline(1.0, linestyle="--")
            ax.set_ylabel("Ablated error / full error")
            ax.set_title("Ablation degradation")
            plt.tight_layout()
            plt.savefig(pdir / "ablation_degradation.png", dpi=200)
            plt.close()


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", default="mena_extended_results")
    parser.add_argument("--algorithms", nargs="+", default=["rs","ls","sa","ts","ga","es","de","pso","aco","eda","cmaes","gwo","woa","hho","mpa","sma","eo","rime"], choices=list(ALGORITHMS.keys()))
    parser.add_argument("--benchmarks", nargs="+", default=["classical","transformed"], choices=["classical","transformed","engineering","cec2017","bbob"])
    parser.add_argument("--functions", nargs="+", default=["sphere","rastrigin","ackley","rosenbrock","griewank","schwefel","ellipsoid","bent_cigar","discus","shifted_rastrigin","rotated_rastrigin","rotated_ackley"])
    parser.add_argument("--engineering-functions", nargs="+", default=["three_bar_truss","tension_spring","pressure_vessel"])
    parser.add_argument("--cec-functions", nargs="+", type=int, default=list(range(1,11)))
    parser.add_argument("--bbob-functions", nargs="+", type=int, default=list(range(1,11)))
    parser.add_argument("--bbob-instance", type=int, default=1, help="Single BBOB instance for backward compatibility.")
    parser.add_argument("--bbob-instances", nargs="+", type=int, default=None, help="One or more BBOB instances, e.g. --bbob-instances 1 2 3 4 5.")
    parser.add_argument("--dims", nargs="+", type=int, default=[10,30])
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--budget-mult", type=int, default=10000)
    parser.add_argument("--pop-size", type=int, default=30)
    parser.add_argument("--seed", type=int, default=12345)
    parser.add_argument("--with-ablations", action="store_true", default=True)
    parser.add_argument("--no-ablations", dest="with_ablations", action="store_false")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--summarize-only", action="store_true", help="Do not run optimizers. Recompute summaries/tables/plots from an existing raw_runs.csv.")
    parser.add_argument("--raw-csv", default=None, help="Path to an existing raw_runs.csv or raw_runs_live.csv for --summarize-only. Defaults to <outdir>/raw_runs.csv.")
    return parser.parse_args()


def main():
    args = parse_args()
    if args.bbob_instances is None:
        args.bbob_instances = [args.bbob_instance]
    if args.quick:
        args.outdir = "mena_extended_quick"
        args.algorithms = ["rs","de","pso","gwo","rime"]
        args.benchmarks = ["classical","transformed","engineering"]
        args.functions = ["sphere","shifted_rastrigin"]
        args.engineering_functions = ["three_bar_truss"]
        args.dims = [3]
        args.runs = 1
        args.budget_mult = 50
        args.pop_size = 8
        args.with_ablations = False

    if args.summarize_only:
        raw_csv = Path(args.raw_csv) if args.raw_csv else Path(args.outdir) / "raw_runs.csv"
        if not raw_csv.exists():
            live_csv = Path(args.outdir) / "raw_runs_live.csv"
            if live_csv.exists():
                raw_csv = live_csv
            else:
                raise FileNotFoundError(f"Could not find {raw_csv} or {live_csv}. Pass --raw-csv explicitly.")
        print(f"[INFO] Summarizing existing results from: {raw_csv}")
        df = pd.read_csv(raw_csv)
    else:
        df = run_experiment(args)
    summarize(df, args.outdir)
    print("\nDone. Results in:", Path(args.outdir).resolve())


if __name__ == "__main__":
    main()
