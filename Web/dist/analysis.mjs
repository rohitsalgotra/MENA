import { classify, updateEquation } from "./classify.mjs";
import audit from "./audit.mjs";
import { criteria } from "./engine.mjs";
const motifs = [
  [
    "Scaled vector difference",
    "DE/vector-difference",
    /differential mutation|difference (?:of|between) (?:two|random)|[fFβ]\s*[*·×]?\s*\(\s*x[^()=]{0,12}[-−]\s*x/i,
  ],
  [
    "Attraction to a leader",
    "PSO/elite-attraction",
    /global best|personal best|best[- ]guided|(?:g_?best|p_?best|x_?best|x\*)\s*[-−]|towards? the (?:best|leader)/i,
  ],
  [
    "Velocity memory",
    "PSO/elite-attraction",
    /velocity update|inertia weight|[ωw]\s*[*·]?\s*v[_([]/i,
  ],
  [
    "Adaptive distribution",
    "ES/EDA/distribution",
    /covariance (?:matrix )?adaptation|multivariate (?:normal|gaussian)|distribution estimation/i,
  ],
  [
    "Recombination and selection",
    "GA/ES mutation-selection",
    /(?:binomial|genetic|uniform|arithmetic|one.point|two.point|exponential) crossover|crossover (?:operator|rate|probability|and (?:mutation|greedy selection))|tournament selection|genetic recombination/i,
  ],
  [
    "Pheromone update",
    "ACO/constructive",
    /pheromone (?:update|evaporation|trail)/i,
  ],
  ["Tabu memory", "memory/local search", /tabu (?:list|tenure)/i],
  [
    "Temperature-based acceptance",
    "random/local search",
    /cooling schedule|metropolis criterion/i,
  ],
  [
    "Multiple leaders",
    "best-attraction / multi-leader guidance",
    /three (?:leaders|best)|alpha,? beta,? and delta/i,
  ],
];
const checks = [
  [
    [
      "initialization",
      /initiali[sz](?:e|ing|ation) (?:the )?(?:population|swarm|particles)|initial population|population is initiali[sz]ed/i,
    ],
    ["update rule", /update (?:equation|rule|position)|mutation operator|←/i],
    [
      "selection",
      /greedy selection|tournament selection|selection (?:operator|rule)|replace(?:ment|s)?\b|acceptance/i,
    ],
    ["bounds", /boundary|repair|clip(?:ping)?|out.of.bounds/i],
    [
      "termination",
      /stopping|termination|max(?:imum)? (?:iterations|evaluations)/i,
    ],
  ],
  [
    [
      "mapping",
      /(?:algebraic|structural|distributional|operator|mathematical) equivalen|equivalent to (?:the )?(?:update|operator|PSO|DE\b)|reducible to|reparameteri|isomorphic to/i,
    ],
    [
      "derivation",
      /proof of (?:identity|equivalence)|theorem \d|algebraic (?:proof|derivation|identity)/i,
    ],
  ],
  [
    [
      "intervention",
      /ablation|reduced variant|component analysis|without the operator/i,
    ],
    ["inference", /wilcoxon|holm|confidence interval|effect size/i],
    ["effect", /effect size|cliff.s|practical significance/i],
  ],
  [
    [
      "diagnostics",
      /(?:measur\w*|record\w*|track\w*|mean|population) (?:the )?(?:diversity|stagnation|trajector|step size)|(?:diversity|stagnation|step size) (?:metric|fraction|curve|index)/i,
    ],
    [
      "comparison",
      /controlled (?:comparison|experiment)|ablation|matched (?:run|experiment)/i,
    ],
  ],
  [
    ["benchmarks", /benchmark|bbob|cec\s*20/i],
    ["dimensions", /dimensions?|dimensionality/i],
    [
      "budgets",
      /(?:multiple|across|different|varying|increasing|several) (?:evaluation )?budgets?|budget variation|checkpoints|anytime/i,
    ],
  ],
  [
    ["time", /runtime|execution time|wall.clock/i],
    ["evaluations", /function evaluations|evaluation budget/i],
    ["memory", /memory (?:use|usage|cost|consumption)/i],
    ["tuning", /tuning (?:cost|effort|budget)/i],
    ["parameters", /parameter (?:count|burden)/i],
    ["implementation", /implementation (?:cost|effort|burden)/i],
  ],
  [
    ["artifacts", /github\.com|zenodo|source code|repository/i],
    ["seeds", /random seeds?|seed list/i],
    ["environment", /software version|python \d|matlab [r\d]|hardware/i],
    ["replication", /independent replication/i],
  ],
];
const negative =
  /\b(?:no|never|neither|cannot|lack(?:s|ing)?|unavailable|not|future work|didn't|without conducting)\b/i;
export function analyze(pages) {
  let lines = [],
    end = false;
  pages.forEach((ls, i) =>
    ls.forEach((raw) => {
      const line = raw.normalize("NFKC").trim();
      if (/^(?:[IVX\d.]+\s+)?(?:references|bibliography)$/i.test(line))
        end = true;
      if (!end && line)
        for (let excerpt of line.split(/(?<=[.!?])\s+(?=[A-Z])/))
          lines.push({
            page: i + 1,
            excerpt,
            negative: negative.test(excerpt),
          });
    }),
  );
  const positive = lines.filter((x) => !x.negative);
  const operators = motifs.flatMap(([label, family, re]) => {
    let x = positive.find((y) => re.test(y.excerpt));
    return x ? [{ label, family, ...x }] : [];
  });
  const equations = positive
    .filter((x) => updateEquation(x.excerpt))
    .slice(0, 8);
  let title = "",
    claim = positive.find((x) =>
      /\b(?:we (?:propose|introduce|present)|called|named|termed)\b/i.test(
        x.excerpt,
      ),
    );
  if (claim)
    title =
      claim.excerpt.match(
        /(?:called|named|termed|we propose|we introduce|we present)\s+(?:(?:a|an|the|new|novel)\s+)*([A-Za-z][\w -]{1,65}?(?:optimizer|algorithm|optimization|search|strategy)(?:\s*\([\w-]+\))?)/i,
      )?.[1] ||
      claim.excerpt.match(/\(([A-Z][A-Z0-9-]{2,12})\)/)?.[1] ||
      "";
  const profile = classify(lines);
  let body = lines.map((x) => x.excerpt.toLowerCase()).join(" ");
  let references = audit
    .flatMap(([id, name, year, family, check, key]) => {
      let full = name.split(" (")[0].toLowerCase(),
        named = full.length > 5 && body.includes(full),
        match = operators.some((x) => x.family === family);
      return named || (match && profile.mode === "assess")
        ? [{ id, name, year, family, check, key, named, match }]
        : [];
    })
    .sort(
      (a, b) =>
        Number(b.named) - Number(a.named) || Number(b.match) - Number(a.match),
    );
  let ratings = checks.map((rules, i) => {
    let found = [],
      missing = [],
      hits = [];
    for (let [n, re] of rules) {
      let hit = positive.find(
        (x) =>
          (re.test(x.excerpt) ||
            (n === "update rule" && updateEquation(x.excerpt))) &&
          !/^(?:figure|table) \d/i.test(x.excerpt),
      );
      if (hit) {
        found.push(n);
        if (!hits.includes(hit)) hits.push(hit);
      } else missing.push(n);
    }
    let cautions = lines
      .filter(
        (x) =>
          x.negative &&
          (criteria[i][1].test(x.excerpt) ||
            rules.some(([, re]) => re.test(x.excerpt))),
      )
      .slice(0, 2);
    let suggested = found.length
      ? [
          "Review specification",
          "Conditional",
          "Review intervention",
          "Descriptive",
          "Review scope",
          "Partial",
          "Check artifacts",
        ][i]
      : "Unresolved";
    if (
      (i === 3 && !found.includes("diagnostics")) ||
      (i === 2 && !found.includes("intervention")) ||
      (i === 1 && !found.includes("mapping"))
    )
      suggested = "Unresolved";
    if (i === 2 && !found.includes("intervention")) {
      hits = [];
      suggested = "Unresolved";
    }
    if (i === 3 && !found.includes("diagnostics")) hits = [];
    if (i === 5 && found.length === 1 && found[0] === "evaluations")
      suggested = "Budget only";
    if (i === 1 && !found.includes("mapping")) hits = [];
    if (profile.mode !== "assess" && i < 3) suggested = "Context only";
    return { suggested, found, missing, hits, cautions };
  });
  return {
    profile,
    title: profile.mode === "assess" ? title : "",
    claim: profile.proposal ? claim : null,
    operators,
    equations,
    references,
    ratings,
  };
}
