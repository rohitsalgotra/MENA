# MENA STAGE 2: ALL SIX DOSSIERS

# MENA multi-LLM validation — STAGE 2 (evidence and claim gates)

**Only after the coordinator has saved and locked your complete Stage-1 answer.** Remain in the same assessor session if the platform permits; otherwise the coordinator must give you a copy of your OWN previously locked Stage-1 response, and link this Stage-2 answer to it; do not reveal any answer key or other assessors' ratings. Use the same run ID.

Read the MENA rating rules and the six evidence dossiers E01--E06, including their attached CSVs and scope qualifications. Stage-2 is T3--T7 and the N3 final claim gate, **not a revision of Stage-1 T2 judgments**. If the complete code or raw run histories are not made available to you, do not label T7 `Replicated`. Do not mistake missing information in your packet for proof that the project lacks that information. Never infer structural novelty from improved performance, statistical significance, or COCO target attainment.

Return ONLY one valid JSON object, no fences or other prose, structured as:

```
{
  "protocol": "MENA-LLM-v4",
  "stage": "evidence",
  "run_id": "RUN_ID_HERE",
  "ratings": [
    {
      "evidence_id": "EXAMPLE_ID_NOT_SCORED",
      "T3": "Inconclusive",
      "T4": "Not assessed",
      "T5": "Limited",
      "T6": "Partial",
      "T7": "Incomplete",
      "N3_claim_gate": "unresolved",
      "reason": "EXAMPLE ONLY; replace with cited dossier evidence and missing requirements",
      "evidence_citations": "EXAMPLE ONLY: dossier file and table/row references"
    }
  ]
}
```

**The row above illustrates the schema, not a verdict.** Supply exactly E01, E02, E03, E04, E05, E06, once each, using the allowable categories in the MENA rating rules. `reason` and `evidence_citations` must both be nonempty. Do not assert you independently checked files if you have not. Return the locked Stage-1 ratings unchanged; do not include them again in this Stage-2 JSON.


# Evidence dossier E01: Difference-term removal

**Empirical contrast (first minus second):** `B01_DE_full vs B01_DE_F0`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: -4.101629, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.046875.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Uses F=0 as control; paired DE trial histories available on ARES, not in rater packet.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


# Evidence dossier E02: Hybrid vs first constituent

**Empirical contrast (first minus second):** `B02_hybrid vs B02_constituent_A`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: 3.400204, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.046875.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Stochastic mixture of two existing kernels; tests constituent comparison, not a primitive-novelty proof.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


# Evidence dossier E03: Hybrid vs second constituent

**Empirical contrast (first minus second):** `B02_hybrid vs B02_constituent_B`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: -0.325541, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.046875.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Same hybrid and trial population as E02; outcomes are statistically correlated.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


# Evidence dossier E04: Population-geometry vs restricted attraction

**Empirical contrast (first minus second):** `P01_DE_full vs P01_attraction_reference`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: -3.725746, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.046875.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Utility comparison is not a structural proof; Q08 is a separate mathematical witness.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


# Evidence dossier E05: Off-diagonal covariance vs diagonal

**Empirical contrast (first minus second):** `P02_CMA_covariance vs P02_diagonal_reference`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: -1.939238, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.250000.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Both methods early-stop in all runs and use substantially different budgets. Matched-budget inference not in packet.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


# Evidence dossier E06: Archive-dependent vs memoryless

**Empirical contrast (first minus second):** `P03_archive_memory vs P03_memoryless_reference`

- Function types: 8 (BBOB functions 1, 5, 8, 10, 15, 20, 21, 24), dimensions 10 and 20, five instances, 30 paired seeds per instance per method.
- Mean function-level paired effect: -1.794931, computed as first minus second in `log10(regret + 1e-8)`; smaller is better.
- Holm-adjusted p-value over six tests: 0.046875.
- Underlying eight function effects: `evidence/function_level_effects.csv`; task summaries: `evidence/control_task_reliability.csv`.
- Reported computational audit: 26,400 verified records; all 80 BBOB reference problems checked. Full JSON runs and individual histories were NOT supplied in this rater dossier.

**Interpretation boundary**

Memory usefulness is conditional on this implemented non-elitist search process.

**Assessment task**

Rate T3–T7 under the frozen manuscript rules. Do not treat a single p-value or an effect magnitude as a structural equivalence or novel mechanism certificate. If the evidence required by a label is absent, choose the conservative supported option and explain what is missing.


The supporting source CSVs remain separate attached files. Do not infer missing statistics.
