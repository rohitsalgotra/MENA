import { analyze } from "./analysis.mjs";
import { summary, reason, localModel } from "./view.mjs";
import { criteria, screen, gates, extract } from "./engine.mjs";
const $ = (id) => document.getElementById(id),
  esc = (x) =>
    String(x)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
for (let i = 0; i < 36; i++) {
  let pts = [];
  for (let j = 0; j <= 240; j++) {
    let t = (j * Math.PI) / 120,
      r =
        (15 + i * 6) *
        (1 + 0.18 * Math.cos(3 * t + i * 0.025) + 0.1 * Math.sin(5 * t));
    pts.push([
      327 + r * Math.cos(t) * 1.25,
      145 + r * Math.sin(t) - r * Math.cos(t) * 0.43,
    ]);
  }
  $("map").innerHTML +=
    '<polygon points="' +
    pts.map((x) => x.join(",")).join(" ") +
    '" fill="none" stroke="#9feabe" stroke-opacity="' +
    (0.83 - i * 0.019) +
    '" stroke-width=".95"/>';
}
$("map").innerHTML += '<circle cx="327" cy="145" r="5" fill="#dcfa89"/>';
$("sample").onclick = () =>
  show("Illustrative manuscript · synthetic", [
    [
      "We propose the Delta Ridge Optimizer (DRO).",
      "The population is initialized uniformly. The mutation operator is",
      "v = x1 + F * (x2 - x3)",
      "We apply crossover and greedy selection.",
    ],
    [
      "We report runtime across three dimensions on BBOB benchmark functions.",
      "No ablation study was conducted.",
      "The source code is unavailable.",
    ],
  ]);
$("guide").onclick = () => $("help").showModal();
$("list").innerHTML = criteria
  .map(([n], i) => '<div class="item"><b>T' + (i + 1) + "</b>" + n + "</div>")
  .join("");
$("pick").onclick = () => $("file").click();
$("file").onchange = (e) => load(e.target.files[0]);
$("drop").ondragover = (e) => {
  e.preventDefault();
  $("drop").classList.add("over");
};
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = (e) => {
  e.preventDefault();
  $("drop").classList.remove("over");
  load(e.dataTransfer.files[0]);
};
$("demo").onclick = async () =>
  show(
    "RIME · Archived assessment",
    [],
    await (await fetch("./rime.json")).json(),
  );
async function load(f) {
  if (!f || $("pick").disabled) return;
  $("file").value = "";
  $("pick").disabled = $("demo").disabled = true;
  try {
    if (!/\.pdf$/i.test(f.name) || f.size > 25e6)
      throw Error("Choose a PDF up to 25 MB.");
    $("msg").textContent = "Reading pages…";
    let pages = await extract(
      await import("./pdf.min.mjs"),
      new Uint8Array(await f.arrayBuffer()),
    );
    show(f.name, pages);
  } catch (e) {
    $("msg").textContent =
      e.name == "PasswordException"
        ? "Please choose an unlocked PDF."
        : e.message;
  } finally {
    $("pick").disabled = $("demo").disabled = false;
  }
}
const flags = [
  "Naming only",
  "Tuned parent comparison",
  "Parameter sensitivity analysis",
  "Constituents and simple alternatives compared",
  "Behavioral utility demonstrated",
  "Problem-class evidence established",
  "Verified contradiction of N3",
];
const claims = [
  "Metaphorical",
  "Parametric",
  "Combinatorial",
  "Mechanistic",
  "Behavioral",
  "Problem-class",
];
function show(name, pages, demo) {
  let auto = demo ? null : analyze(pages),
    hits = auto
      ? auto.ratings.map((x) => [...x.hits, ...x.cautions])
      : screen(pages),
    empty = pages.filter((x) => !x.length).length;
  $("home").hidden = true;
  let box = $("report");
  box.hidden = false;
  box.innerHTML =
    '<div class="row"><button id="reset">← New paper</button><div><button id="save">Export JSON</button> <button id="full">Full report</button><button class="primary" id="print">Brief PDF</button></div></div><div class="box pad"><div class="tag">' +
    (demo ? "Worked example · editable" : "Manuscript screening") +
    "</div><h2>" +
    esc(name) +
    "</h2><p>" +
    (demo
      ? esc(demo.scope) +
        ". Initial ratings come from the archived MENA assessment."
      : pages.length +
        " pages · " +
        hits.filter((x) => x.length).length +
        " of 7 criteria with candidate passages. " +
        (empty ? empty + " pages have no extracted text. " : "") +
        "Check the passages against the original. A text match alone does not establish support.") +
    '</p><label>Method or study <input type="text" id="algo" placeholder="Optional focus" value="' +
    (demo ? "RIME" : "") +
    '"></label><label>Mechanisms discussed and scope<textarea id="scope" rows="2">' +
    esc(demo?.scope || "") +
    '</textarea></label></div><div class="review"><section><h2>Evidence review</h2><p>Scope each rating to one method or study. Context alone does not establish evidence.</p>' +
    criteria
      .map(
        ([n, re, options, q], i) =>
          "<details " +
          (!i ? "open" : "") +
          '><summary><span class="badge" id="b' +
          i +
          '"></span><b>T' +
          (i + 1) +
          "</b>" +
          n +
          "</summary><p>" +
          q +
          "</p>" +
          (auto ? reason(auto.ratings[i]) : "") +
          (!hits[i].length
            ? '<p class="muted">' +
              (demo
                ? "Source: archived RIME decision record."
                : "No matching passage found. Check manually.") +
              "</p>"
            : "") +
          '<select aria-label="' +
          n +
          '" id="t' +
          i +
          '">' +
          ("Unreviewed|Not applicable|" + options)
            .split("|")
            .map(
              (v) =>
                "<option " +
                (demo?.tests["T" + (i + 1)] === v ? "selected" : "") +
                ">" +
                v +
                "</option>",
            )
            .join("") +
          "</select>" +
          (i === 1
            ? '<select aria-label="Structural relation" id="rel"><option>open</option><option>distinct</option><option>equivalent</option><option>reducible</option></select>'
            : "") +
          '<textarea id="note' +
          i +
          '" placeholder="Evidence, page or equation and reasoning"></textarea></details>',
      )
      .join("") +
    '</section><aside><div class="box"><div class="tag">Claim assessment</div><div id="results"></div><div id="extra"><hr><h3>Additional checks</h3><small>Select only documented findings.</small>' +
    flags
      .map(
        (x, i) =>
          '<label><input id="f' + i + '" type="checkbox"> ' + x + "</label>",
      )
      .join("") +
    "</div></div></aside></div>";
  if (auto) {
    $("algo").value = auto.title;
    $("scope").value = [...new Set(auto.operators.map((x) => x.family))].join(
      ", ",
    );
    box
      .querySelector(".review")
      .insertAdjacentHTML("beforebegin", summary(auto));
    localModel(auto);
  }
  let record;
  function update() {
    let t = criteria.map((_, i) => $("t" + i).value),
      f = flags.map((_, i) => $("f" + i).checked);
    $("rel").disabled = t[1] != "Resolved";
    if ($("rel").disabled) $("rel").value = "open";
    let r = $("rel").value,
      invalid = t[1] == "Resolved" && r == "open";
    let mode = $("mode")?.value || "assess";
    $("extra").hidden = mode !== "assess";
    let dec =
      mode !== "assess"
        ? claims.map(() => (mode === "study" ? "not applicable" : "deferred"))
        : invalid
          ? claims.map(() => "pending")
          : gates(t, r, f).map((v) =>
              v === true ? "supported" : v === false ? "unestablished" : v,
            );
    let requirements = [
      ["Naming only"],
      ["T1", "T7", "Tuned parent", "Sensitivity"],
      ["T1", "T2", "T3", "T7", "Moderate or strong T5", "Alternatives"],
      ["T1", "T2", "T3", "T7", "Distinct mapping", "T4, T5 or T6"],
      ["T1", "T2", "T3", "T4", "T5", "T7", "Behavioral utility"],
      ["T1", "T2", "T3", "T5", "T6", "T7", "Class evidence"],
    ];
    let ok = {
      T1: t[0] == "Complete",
      T2: t[1] == "Resolved" && r != "open",
      T3: t[2] == "Supported",
      T4: t[3] == "Supported",
      T5: t[4] == "Strong",
      T6: ["Complete-favorable", "Complete-neutral"].includes(t[5]),
      T7: ["Documented", "Replicated"].includes(t[6]),
      "Naming only": f[0],
      "Tuned parent": f[1],
      Sensitivity: f[2],
      Alternatives: f[3],
      "Behavioral utility": f[4],
      "Class evidence": f[5],
      "Distinct mapping": r == "distinct",
    };
    ok["Moderate or strong T5"] = ok.T5 || t[4] == "Moderate";
    ok["T4, T5 or T6"] = ok.T4 || ok.T5 || ok.T6;
    let gaps = requirements.map((row, i) =>
      row
        .filter((k) => !ok[k])
        .concat(i && r == "equivalent" ? ["Exact equivalence"] : []),
    );
    t.forEach(
      (v, i) =>
        ($("b" + i).textContent =
          v == "Unreviewed" ? auto?.ratings[i].suggested || "Unreviewed" : v),
    );
    $("results").innerHTML =
      "<p>" +
      (invalid
        ? "Select the structural relation in T2."
        : t.includes("Unreviewed")
          ? "Provisional · " +
            t.filter((v) => v != "Unreviewed").length +
            " of 7 reviewed"
          : "Reviewer-supplied ratings") +
      "</p>" +
      claims
        .map(
          (n, i) =>
            '<div class="item"><b>N' +
            i +
            "</b>" +
            n +
            ' <span class="badge">' +
            dec[i] +
            "</span>" +
            (i && gaps[i].length
              ? "<br><small>Outstanding: " + gaps[i].join(", ") + "</small>"
              : "") +
            "</div>",
        )
        .join("") +
      "<p><small>Unestablished means that required evidence remains missing or insufficient.</small></p>";
    if (mode !== "assess") {
      gaps = claims.map(() => []);
      $("results").innerHTML =
        "<h3>" +
        (mode === "study" ? "N0–N5 · Not applicable" : "N0–N5 · Deferred") +
        "</h3><p>" +
        (mode === "study"
          ? "This review addresses a study, without grading an optimizer novelty claim."
          : "Identify the proposed contribution before assessing novelty.") +
        "</p><hr><h3>Study checks</h3><p>Verify the compared methods, matching of budgets and seeds, and coverage of tasks and dimensions. Separate measured behavior from explanations of observed performance.</p>";
    }
    record = {
      claimScope: mode,
      gaps,
      automatedScreen: auto,
      name,
      mode: demo
        ? "Editable archived example"
        : "MENA v3 provisional screening",
      algorithm: $("algo").value,
      scope: $("scope").value,
      pages: pages.length,
      empty,
      criteria: t.map((rating, i) => ({
        test: "T" + (i + 1),
        rating,
        notes: $("note" + i).value,
        passages: hits[i],
      })),
      relation: r,
      checks:
        mode !== "assess"
          ? null
          : Object.fromEntries(flags.map((x, i) => [x, f[i]])),
      decisions: Object.fromEntries(dec.map((x, i) => ["N" + i, x])),
    };
  }
  box.oninput = update;
  update();
  $("reset").onclick = () => {
    if (confirm("Clear this review and return to upload?")) location.reload();
  };
  $("save").onclick = () => {
    let a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify(record, null, 2)], { type: "application/json" }),
    );
    a.download = "MENA-review.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  $("print").onclick = () => {
    let output = document.createElement("article");
    output.id = "brief";
    let a = record.automatedScreen;
    output.innerHTML =
      '<div class="tag">MENA · 03 / Provisional screening</div><h2>' +
      esc(record.name) +
      "</h2><p>" +
      esc(a?.profile.kinds.join(" / ") || record.mode) +
      "</p><strong>" +
      esc(record.algorithm) +
      "</strong><p>" +
      esc(record.scope) +
      "</p><p>" +
      esc($("results").innerText || $("results").textContent) +
      "</p>" +
      (a
        ? "<p>" +
          esc(a.profile.variants.map((x) => x.name).join(", ")) +
          "</p>" +
          a.profile.evidence
            .slice(0, 2)
            .map(
              (x) =>
                "<blockquote>p. " +
                x.page +
                " · " +
                esc(x.excerpt) +
                "</blockquote>",
            )
            .join("")
        : "") +
      "<h3>Evidence and reviewer findings</h3>" +
      record.criteria
        .map(
          (x, i) =>
            "<section><b>" +
            x.test +
            " · " +
            criteria[i][0] +
            " — " +
            esc(x.rating) +
            "</b><br>" +
            (a
              ? reason({
                  ...a.ratings[i],
                  hits: a.ratings[i].hits.slice(0, 1),
                  cautions: a.ratings[i].cautions.slice(0, 1),
                })
              : "") +
            esc(x.notes) +
            "</section>",
        )
        .join("") +
      "<p>Local screening only. Check citations in the manuscript. Full candidate excerpts and audit references are in the JSON export.</p>";
    document.body.append(output);
    try {
      window.print();
    } finally {
      output.remove();
    }
  };
  $("full").onclick = () => {
    let ds = [...box.querySelectorAll("details")],
      old = ds.map((d) => d.open);
    ds.forEach((d) => (d.open = true));
    let extras = [
      ...box.querySelectorAll("input[type=text],textarea,select"),
    ].map((e) => {
      let s = document.createElement("div");
      s.textContent = e.value;
      s.style.whiteSpace = "pre-wrap";
      e.after(s);
      e.hidden = true;
      return [e, s];
    });
    window.print();
    extras.forEach(([e, s]) => {
      s.remove();
      e.hidden = false;
    });
    ds.forEach((d, i) => (d.open = old[i]));
  };
  window.scrollTo(0, 0);
}
