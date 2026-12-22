export const criteria = [
  [
    "Operator specification",
    /pseudocode|pseudo-code|update (?:rule|equation|position)|position update|initiali[sz]ation|mutation operator|boundary handling/i,
    "Complete|Incomplete",
    "Can the initialization, operators, selection, bounds and stopping rule be reconstructed?",
  ],
  [
    "Structural comparison",
    /equivalen|reducib|algebraic|isomorphic|distributional|special case|reparameter/i,
    "Conditional|Resolved",
    "Identify the reference class and justify the structural relation.",
  ],
  [
    "Mechanism isolation",
    /ablation|component analysis|without the|removal of|mechanism isolation|reduced variant/i,
    "Supported|Partial|Not supported",
    "Do controlled reductions isolate a practical and statistically supported contribution?",
  ],
  [
    "Search behavior",
    /diversity|stagnation|trajectory|trajectories|exploration|exploitation|step size/i,
    "Supported|Descriptive|Not assessed",
    "Do matched diagnostics establish a distinct behavioral effect?",
  ],
  [
    "Robustness",
    /sensitivity|robustness|dimensionality|benchmark (?:suite|famil)|multiple budgets|scalability/i,
    "Strong|Moderate|Limited|Contradicted",
    "Check functions, families, dimensions, instances, budgets and material reversals.",
  ],
  [
    "Computational cost",
    /runtime|execution time|function evaluations|computational (?:cost|complexity)|memory consumption|tuning cost/i,
    "Complete-favorable|Complete-neutral|Complete-unfavorable|Partial|Not assessed",
    "Check time, evaluations, memory, tuning, parameters and implementation effort.",
  ],
  [
    "Reproducibility",
    /github|zenodo|source code|code availability|random seeds|replication|repository|reproducib/i,
    "Replicated|Documented|Incomplete",
    "Check artifacts, protocols and evidence of independent replication.",
  ],
];
export function screen(pages) {
  let refs = false;
  let chunks = pages.flatMap((lines, i) =>
    lines.flatMap((line, j) => {
      if (/^\s*(?:references|bibliography)\s*$/i.test(line)) refs = true;
      return refs
        ? []
        : [
            {
              page: i + 1,
              line,
              excerpt: lines
                .slice(Math.max(0, j - 1), j + 2)
                .join(" ")
                .slice(0, 600),
            },
          ];
    }),
  );
  return criteria.map(([, re]) => {
    let used = new Set();
    return chunks
      .filter((x) => re.test(x.line) && !used.has(x.page) && used.add(x.page))
      .slice(0, 3)
      .map(({ page, excerpt }) => ({ page, excerpt }));
  });
}
export function gates(t, r, f) {
  let a = t[0] == "Complete",
    b = t[1] == "Resolved",
    c = t[2] == "Supported",
    d = t[3] == "Supported",
    e = t[4] == "Strong",
    g = ["Complete-favorable", "Complete-neutral"].includes(t[5]),
    h = ["Documented", "Replicated"].includes(t[6]);
  let base = a && h && r != "equivalent",
    common = base && b && c;
  return [
    f[0] ? "description only" : "not invoked",
    base && f[1] && f[2],
    common && f[3] && (e || t[4] == "Moderate"),
    ["equivalent", "reducible"].includes(r) || f[6]
      ? "contradicted"
      : common && r == "distinct" && (d || e || g)
        ? "supported"
        : "unresolved",
    common && d && e && f[4],
    common && e && g && f[5],
  ];
}
export async function extract(pdf, data) {
  pdf.GlobalWorkerOptions.workerSrc = new URL(
    "./pdf.worker.min.mjs",
    import.meta.url,
  ).href;
  let doc = await pdf.getDocument({ data, isEvalSupported: false }).promise;
  try {
    if (doc.numPages > 150)
      throw Error("Please use a PDF of 150 pages or fewer.");
    let pages = [];
    for (let i = 1; i <= doc.numPages; i++) {
      let items = (await (await doc.getPage(i)).getTextContent()).items,
        lines = [],
        line = "";
      for (let x of items) {
        line += x.str + " ";
        if (x.hasEOL || line.length > 175) {
          if (line.trim()) lines.push(line.trim());
          line = "";
        }
      }
      if (line.trim()) lines.push(line.trim());
      pages.push(lines);
    }
    if (pages.flat().join("").length < 50)
      throw Error("Too little readable text. Run OCR on the PDF first.");
    return pages;
  } finally {
    await doc.destroy();
  }
}
