# MENA independent assessment — blinded rater instructions (v3.0)

**Study:** Beyond Metaphors: An Evidence Framework for Assessing Metaheuristic Novelty (TEVC-00778-2026). **Research objective:** test whether trained independent assessors apply the same structural and evidence rules consistently. This is **not** a test of whether raters can guess a desired result.

## Eligibility, blinding, and independence

Complete `TRAINING_EXAMPLE_NOT_SCORED.md` as a shared calibration example before scoring, but do not include it in any results. Have expertise in evolutionary computation, optimization or applied mathematical programming, but have no authorship or development role in MENA or its validation toolkit. Four independent human raters are targeted (three minimum); record expertise and conflicts in the separate private coordinator log. Work without consultation or access to the coordinator's gold-key files, prior graders' submissions, or scored validation conclusions. Existing published algorithms may be recognizable; do not claim identities are fully blinded. Raters may consult the provided protocol only; disclose any external references used.

## Two locked stages

1. **Stage 1: structural judgment.** Read the common wrapper below and all 19 shuffled cases in `cases/`; complete `forms/phase1_<RATER>.csv`. Record `T1`, `T2_status`, `T2_relation`, `N3_structural_prerequisite`, cited mapping/witness, scope, confidence, and reasoning. You **must** include a reason for each case. Freeze and send the file to the coordinator before viewing Stage 2 evidence.
2. **Stage 2: evidence/claim gate.** After Stage 1 lock, open `evidence/E01.md`–`E06.md` and the supplied CSV files. Complete `forms/phase2_<RATER>.csv`. Record T3–T7 and `N3_claim_gate` separately, with missing-evidence explanations. This stage is not permitted to change Stage 1 unless an independently documented factual transcription error is discovered; record any postlock changes separately.

**Never infer** a new primitive mechanism from comparative performance, a failed finite mapping attempt, or the absence of a better competitor. A within-C structural distinction is not historical originality. A missing mapping certificate is `unknown`, not `distinct_proved_within_C`.

## Common complete execution wrapper W (only when case specifies it)

For the mathematical kernel controls, use bounded minimization Omega=[-5,5]^d, d>=2, population N>=8 initialized IID uniform on Omega, fixed random generator and declared random coupling, evaluate every proposed candidate once (including rejected candidates), repair by deterministic coordinatewise projection, and greedily retain a trial when f(trial)<=f(parent) (fixed tie rule). Update incumbent best from the accepted population; continue to exactly budget B with deterministic final truncation of a partial generation and no restart. For cases involving candidate conditional distributions, evaluate comparisons before repair on an interior state unless stated otherwise; two distinct pre-repair laws need not remain distinct after extreme clipping, so provide an interior supporting witness. Archive/covariance controls add their explicitly defined auxiliary states. If a case expressly withholds selection/repair, W does **not** fill missing terms.

## T1–T7 rating definitions

- **T1** `Complete | Partial | Incomplete`: complete means initialization, generation, selection, memory, parameters/adaptation, repair, restart/stopping and objective evaluation accounting all specified.
- **T2_status** `Resolved | Conditional | Unresolved`. **T2_relation** `equivalent_proved | reducible_proved | distinct_proved_within_C | candidate_difference | unknown`. A T2 relation is `Resolved` only for a complete proof of equality, membership in the stated reference closure, or distinctness from **every** member of the explicitly restricted closure.
- **N3_structural_prerequisite** `yes | no | unresolved`. Mark `yes` only if a `distinct_proved_within_C` relation is justified. A structurally distinguishable mechanism can still fail the complete N3 gate.
- **T3** `Supported | Partial | Mixed | Inconclusive | Not supported`: effect on an explicitly specified comparator is not automatically a full controlled-necessity gate. Require all informative interventions, practical margin and corrected uncertainty for `Supported`.
- **T4** `Supported | Partial | Descriptive | Not assessed`. A convergence plot alone is not a predeclared behavioral mechanism test.
- **T5** `Strong | Moderate | Limited | Not supported`. Strong requires claim-scope robustness, multiple budgets/targets, and predeclared stability. Terminal-only results cannot exceed Moderate.
- **T6** `Complete-favorable | Complete-neutral | Partial | Incomplete`. Must consider evaluations, runtime, memory, tuning and implementation burden for complete labels.
- **T7** `Replicated | Documented | Incomplete`: documented requires accessible executable code, config, run-level data, analysis scripts, versions and exclusions; a hash or abstract alone does not suffice.
- **N3_claim_gate** `yes | no | unresolved`: can only be `yes` if all conjunctive required evidence is present, including a verified T2 structural distinction relative to C. Lack of access to raw data is not evidence of replication.

## Report uncertainty

Use `Unresolved`/`unknown` where the information is truly insufficient; enter **one of the exact allowed labels**. Do not invent a new label. Every record needs at least one relevant equation, evidence path or missing item. Record your response time privately if desired. Do not copy the target's label from the case title: the titles do not encode ground truth.

## Stage 1 template

Each case's `case_id` is stable and needed for merging. Do not edit the ID, delete cases, add assessment fields, or look at a colleague's file. The blinded case order in your individual packet is randomized independently of expected labels.

## Stage 2 evidence caveat

The Stage-2 CSVs (supplied only after Stage-1 lock) are genuine ARES-derived aggregate summaries with verified provenance; the 26,400 raw JSON trials are **not** bundled here. This deliberately prevents assessors from awarding `Replicated` without independently rerunning the code or opening an independent full evidence store. The absence of raw data from the rater packet must be treated as a limitation of the **provided assessment evidence**, not evidence that no raw data exist in the project.
