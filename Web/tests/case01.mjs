import assert from "node:assert/strict";
import { analyze } from "../dist/analysis.mjs";
let a = analyze([
  [
    "Particle Swarm Optimization variants are often compared using aggregate benchmark scores",
    "PSO selection via mechanism–landscape matching",
    "increasing evaluation budget at fixed dimension",
    "Across many properties, a recurring crossover separates",
    "many equivalent basins",
    "derive actionable algorithm-selection guidelines",
    "Nemenyi post-hoc, α = 0 . 05 for GNBG-45",
    "D = 10 and D = 100, RDPSO at D = 30",
    "AHPSO ( D = 10) to RDPSO ( D = 30)",
    "at D = 30, GCPSO at D = 50",
    "D = 10) to RDPSO ( D = 30)",
    "HCLD-MSPSO ( D = 100)",
    "Scalability Radar Avg over D=[10, 30, 50, 100]",
    "AHPSO leads at D = 10, HCLD-MSPSO leads at D = 30",
  ],
]);
assert.equal(a.profile.mode, "study");
assert.equal(a.equations.length, 0);
assert.equal(a.operators.length, 0);
assert.equal(a.ratings[1].found.length, 0);
assert(a.ratings[4].found.includes("budgets"));
let b = analyze([
  [
    "We propose a new Delta Ridge Optimizer.",
    "v = x1 + F * (x2 - x3)",
    "No ablation study was conducted.",
  ],
]);
assert.equal(b.profile.mode, "assess");
assert.equal(b.equations.length, 1);
assert.equal(b.ratings[2].hits.length, 0);
assert.equal(
  analyze([["This short abstract is ambiguous."]]).profile.mode,
  "unsure",
);
console.log("Case 01, proposal and unclear cases passed");
