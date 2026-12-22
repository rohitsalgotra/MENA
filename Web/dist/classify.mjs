export const types = [
  "New optimizer",
  "Modified variant",
  "Hybrid architecture",
  "Comparative benchmark",
  "Mechanism study",
  "Benchmark design",
  "Review or survey",
  "Application study",
  "Theory or methodology",
];
export function classify(lines) {
  const lead = lines
    .filter((x) => x.page <= 3)
    .map((x) => x.excerpt)
    .join(" ")
    .slice(0, 12500);
  const intents =
    lead.match(
      /(?:\bwe |\bthis (?:paper|study|work) )(?:also )?(?:propos|introduc|develop|present|design)[^.!?]{1,155}/gi,
    ) || [];
  const proposal = intents.find(
    (x) =>
      !/benchmark (?:suite|generator)|survey|evaluation of|analysis of|review of|comparison of|framework for|study of|assessment of|dataset|test suite|do not/i.test(
        x,
      ) &&
      /\b(?:optimizer|optimiser|optimization algorithm|optimisation algorithm|metaheuristic|search algorithm|algorithm|PSO variant|variant of|new [\w-]+ operator)\b/i.test(
        x,
      ),
  );
  const tests = [
    proposal && !/variant|modifi|hybrid|improved|enhanced/i.test(proposal),
    proposal && /variant|modifi|enhanced|improved/i.test(proposal),
    proposal && /hybrid|combining/i.test(proposal),
    /(?:comparative (?:analysis|study|evaluation)|performance analysis of|property.aware evaluation|we (?:evaluate|compare|benchmark) (?:\w+ ){0,6}(?:variants|algorithms|methods|optimizers)|benchmarking study|variants are often compared)/i.test(
      lead,
    ),
    /mechanism.{0,4}landscape|mechanism (?:analysis|study|isolation)|ablation stud|we (?:analy[sz]e|investigate) (?:the )?mechanisms/i.test(
      lead,
    ),
    intents.some((x) =>
      /benchmark (?:suite|generator)|problem generator|test suite/i.test(x),
    ),
    /systematic (?:literature )?review|we (?:survey|review) |this (?:paper|study) (?:surveys|reviews)|a survey of/i.test(
      lead,
    ),
    /we (?:apply|deploy) |application of .{1,65} to |real.world application/i.test(
      lead,
    ),
    /we (?:prove|derive a theorem)|theoretical analysis of|we propose (?:a |an )?(?:new )?(?:framework|methodology)/i.test(
      lead,
    ),
  ];
  let kinds = types.flatMap((label, i) =>
    tests[i] ? ["P" + (i + 1) + " · " + label] : [],
  );
  let mode = proposal ? "assess" : kinds.length ? "study" : "unsure";
  let methods = new Map();
  for (const x of lines)
    for (const m of x.excerpt.matchAll(
      /\b[A-Za-z0-9][A-Za-z0-9-]{0,16}PSO\b/g,
    )) {
      if (!methods.has(m[0])) methods.set(m[0], new Set());
      methods.get(m[0]).add(x.page);
    }
  const variants = [...methods]
    .map(([name, s]) => ({ name, pages: [...s] }))
    .filter((x) => x.pages.length > 1)
    .sort((a, b) => b.pages.length - a.pages.length);
  const evidence = lines
    .filter(
      (x) =>
        x.page < 4 &&
        /we (evaluate|compare|propose|introduce|investigate|develop)|this (paper|work|study) |mechanism.landscape|performance analysis of/i.test(
          x.excerpt,
        ),
    )
    .slice(0, 3);
  return { kinds, mode, proposal, variants, evidence };
}
export function updateEquation(x) {
  let s = x.replace(/\s+/g, "").replace(/[−–]/g, "-");
  return (
    !/^(?:figure|fig\.|table)/i.test(s) &&
    /(?:^|[,:;])(?:[xvuyzpθ]|velocity|position)(?:[_^{}()[\]0-9ijtkr+.,-]{0,22})(?:=|←|:=)(?![=<>])(?=.{3,})(?=.*[a-zα-ω])(?=.*[+*×·/\-])/i.test(
      s,
    )
  );
}
