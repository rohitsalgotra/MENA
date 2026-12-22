import assert from "node:assert/strict";
import fs from "node:fs";
import { JSDOM, VirtualConsole } from "jsdom";
import { gates } from "../dist/engine.mjs";
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");
const errors = [];
const vc = new VirtualConsole().on("jsdomError", (e) => errors.push(e.message));
for (const [dir, n, size] of [
  ["C/Stage1", 4, 19],
  ["C/Stage2", 4, 6],
  ["D", 8, 8],
]) {
  const path = "../../Human/" + dir + "/";
  const files = fs
    .readdirSync(new URL(path, import.meta.url))
    .filter((f) => f.endsWith(".html"));
  assert.equal(files.length, n);
  for (const file of files) {
    const { window: w } = new JSDOM(read(path + file), {
      runScripts: "dangerously",
      url: "http://localhost/",
      virtualConsole: vc,
      beforeParse(w) {
        w.scrollTo = () => {};
      },
    });
    const items =
      dir === "D"
        ? w.DATA.cases
        : JSON.parse(w.document.querySelector("#payload").textContent).order;
    assert.equal(items.length, size);
    assert.equal(new Set(items.map((x) => JSON.stringify(x))).size, size);
    assert.ok(w.document.querySelector("button"));
    w.close();
  }
}
assert.deepEqual(errors, []);
const r = JSON.parse(read("../dist/rime.json"));
const t = Array.from({ length: 7 }, (_, i) => r.tests["T" + (i + 1)]);
assert.deepEqual(
  gates(t, r.relation, Object.values(r.checks)),
  Object.values(r.decisions),
);
const complete = [
  "Complete",
  "Resolved",
  "Supported",
  "Supported",
  "Strong",
  "Complete-favorable",
  "Replicated",
];
const flags = [false, true, true, true, true, true, false];
assert.equal(gates(complete, "distinct", flags)[3], "supported");
assert.equal(gates(complete, "equivalent", flags)[3], "contradicted");
for (const i of [0, 1, 2, 6]) {
  const incomplete = complete.slice();
  incomplete[i] = "Unknown";
  assert.equal(gates(incomplete, "distinct", flags)[3], "unresolved");
}
const dom = new JSDOM(read("../dist/index.html"), {
  url: "http://localhost/",
  virtualConsole: vc,
});
globalThis.window = dom.window;
globalThis.document = window.document;
window.scrollTo = () => {};
globalThis.fetch = async () => ({ json: () => r });
await import("../dist/app.js");
document.getElementById("sample").click();
const mode = document.getElementById("mode");
mode.value = "study";
mode.dispatchEvent(new window.Event("input", { bubbles: true }));
assert.ok(document.body.textContent.includes("Not applicable"));
assert.deepEqual(errors, []);
dom.window.close();
console.log(
  "Passed 16 forms, RIME gate parity, N3 safeguards and sample study mode.",
);
