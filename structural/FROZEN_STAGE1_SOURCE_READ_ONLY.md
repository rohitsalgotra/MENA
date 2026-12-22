# MENA STAGE 1: FULL SELF-CONTAINED ASSESSOR PACKET

# MENA multi-LLM validation — STAGE 1 (structural, blinded)

**Instruction to external model** (start a *fresh session*, do not paste any prior MENA conversation or manuscript conclusions). You are an independent assessor applying the MENA structural evaluation protocol. The purpose is to test reproducibility of ratings, NOT to reproduce a desired answer.

**Coordinator:** Replace `RUN_ID_HERE` with the assigned run ID (for example `M01_R01`). Provide all files in this folder, or provide `STAGE1_SINGLE_UPLOAD.md` by itself. Do not supply the coordinator package, the original coded 100-algorithm CSV, answers, or Stage-2 evidence. Keep browsing and external tools disabled for the primary controlled arm. Use the same model's fresh, independent session for each repetition.

**Assessor tasks:** Read the rating rules, shared wrapper, and all 19 cases Q01--Q19. Rate the specified conditional operator relationship; do not infer historical first-use priority, global novelty, or that the benchmark improvement proves a mechanism. A failed attempt to find a mapping is NOT proof of distinction. Use `unknown` and `unresolved` when necessary. Cite a mathematical mapping or separating witness **from the packet** if declaring a proof. Do not fabricate equations, executions, source papers or verification.

**Output:** Return ONLY a single valid JSON object, no markdown fence, no prose outside JSON. Use these exact keys and exact enum values. For this LLM arm, the JSON response requirement supersedes the human guide's instruction to fill CSV forms:

```
{
  "protocol": "MENA-LLM-v4",
  "stage": "structural",
  "run_id": "RUN_ID_HERE",
  "model_metadata": {
    "provider": "ACTUAL_PROVIDER_OR_UNKNOWN",
    "model": "ACTUAL_MODEL_NAME_OR_UNKNOWN",
    "model_version": "ACTUAL_VERSION_OR_UNKNOWN",
    "temperature": null,
    "reasoning_setting": "ACTUAL_SETTING_OR_UNKNOWN",
    "browsing_used": false,
    "external_tools_used": false
  },
  "ratings": [
    {
      "case_id": "QXX_EXAMPLE_ONLY",
      "T1": "Partial",
      "T2_status": "Conditional",
      "T2_relation": "unknown",
      "N3_structural_prerequisite": "unresolved",
      "mapping_or_witness": "EXAMPLE ONLY; replace with your own case-specific mathematical justification",
      "reference_scope": "Specified reference class from case",
      "reason": "EXAMPLE ONLY; give a defensible explanation rather than copying this text",
      "confidence_1to5": 3
    }
  ]
}
```

**The single row above is an ILLUSTRATION of JSON structure, NOT a scored case answer. Do NOT copy its labels.** Return exactly 19 ratings with `case_id` Q01 through Q19, each once, in order. The JSON object's metadata must be truthful: set unknown or null if you cannot determine a platform setting; do not claim access to tools that you did not use. The coordinator logs the actual session time and prompt checksum independently.

**Allowed categories**: `T1`: Complete, Partial, Incomplete. `T2_status`: Resolved, Conditional, Unresolved. `T2_relation`: equivalent_proved, reducible_proved, distinct_proved_within_C, candidate_difference, unknown. `N3_structural_prerequisite`: yes, no, unresolved. `confidence_1to5`: integer 1 to 5. All reasons/mappings/reference scopes must be nonblank.

**At the end** submit the JSON to the coordinator. Do not request or view Stage 2 until this result is saved and locked.


---

## RULES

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


---

## ALL 19 CASES

# Q01: Fixed normal proposal: standard deviation vs log variance

**Operator and declared reference class**

Target: draw z~N(0,I_d) and propose y=x+exp(theta) z. Reference: draw z~N(0,I_d) and propose y=x+sqrt(exp(2 theta)) z. Shared wrapper W applies. Parameter theta is fixed and real. Reference class includes reparameterizations by positive scales.

**Assessor task**

Does the reparameterization change the conditional proposal kernel? Give an exact mapping.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q02: Difference-vector donor, expanded arithmetic

**Operator and declared reference class**

Target donor v=x_r1+F(x_r2-x_r3); reference v=x_r1+F*x_r2-F*x_r3, with identical sampled indices, F, crossover uniforms, repair, selection, RNG coupling, and evaluation schedule. Sampling uniformly without replacement from indices distinct from target i.

**Assessor task**

Assess pathwise equality and whether this establishes any mechanism-level distinctness.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q03: Difference-vector donor with sign reversal under exchangeable sampling

**Operator and declared reference class**

Target donor v=x_r1+F(x_r2-x_r3). Reference donor w=x_r1+F(x_r3-x_r2). Ordered (r2,r3) are selected uniformly and exchangeably from distinct eligible indices. Remaining operators and sampling distributions are identical; no claim of pathwise equality under fixed draws is made.

**Assessor task**

Decide conditional-law equality, distinguish it from pathwise equality, and state where exchangeability matters.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q04: Reordered Bernoulli mixture branches

**Operator and declared reference class**

Target: sample U~Uniform(0,1), choose K_A when U<p, otherwise K_B. Reference: sample V=1-U, choose K_B when V<=1-p, otherwise K_A. U continuous, and p in (0,1), same conditional component samplers and wrapper W. Boundary event has probability zero.

**Assessor task**

Can the transition laws differ solely from this branch relabeling? State assumptions.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q05: Difference coefficient fixed to zero

**Operator and declared reference class**

Target donor v=x_r1+0*(x_r2-x_r3) and the otherwise identical binomial crossover/selection of DE/rand/1/bin. Reference closure contains the DE/rand/1/bin family for all F in [0,2], including F=0, with identical evaluation and boundary policies.

**Assessor task**

Is the target in the declared reference closure? Does poor empirical performance alter membership?

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q06: Explicit mixture of two established kernels

**Operator and declared reference class**

Target: select K_A with probability 0.4 and K_B with probability 0.6, conditionally each applied with the same selection and repair. Reference closure C consists of K_A, K_B, and all fixed-probability mixtures pK_A+(1-p)K_B, p∈[0,1]. No new stateful interaction is present.

**Assessor task**

Does a performance gain over K_B make this proposal kernel outside C?

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q07: Two-phase scheduler of known kernels

**Operator and declared reference class**

Target: for normalized time t/B<1/2 apply K_A, otherwise apply K_B. Reference class C contains K_A and K_B and registered deterministic switches at any fixed fraction tau of B. Both versions share wrapper W, including evaluation accounting.

**Assessor task**

Is this a new primitive outside C, or an explicitly allowed composition?

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q08: Population-geometry conditional dependence

**Operator and declared reference class**

Target DE donor v=x_r1+F(x_r2-x_r3), F!=0, uniformly sampled distinct indices. C comprises proposal kernels depending only on current target x_i, incumbent best b, time t, and fresh randomness independent of other population coordinates. No access to other members and no hidden memory; population dimension >=1, N>=8.

**Assessor task**

Construct two populations with the same x_i and b but different remaining members. Is the target distinguishable from every kernel in C? This is only a within-C claim.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q09: State-dependent correlated Gaussian proposal

**Operator and declared reference class**

Target candidate y=x+N(0,Sigma_t), where Sigma_(t+1)=(1-lambda)Sigma_t+lambda(ss^T+eps I) and a possible state has nonzero off-diagonal covariance. C contains only fixed-coordinate diagonal Gaussian proposals with arbitrary state-dependent diagonal entries. No rotations, coordinate mixing, or latent variables in C; dimension>=2.

**Assessor task**

Can a member of C match the nonzero conditional off-diagonal covariance at that state? Do not infer advantage from this property.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q10: Explicit archive-dependent proposal

**Operator and declared reference class**

Target tracks an auxiliary archive a_t (last accepted nonbest solution) and proposes y=x_i+alpha(a_t-x_i)+sigma z for alpha!=0, z~N(0,I). C contains policies whose proposals depend only on (x_i,b,t) and fresh randomness, not any additional history or archive. Consider two admissible histories with identical (x_i,b,t) but different archives a_t.

**Assessor task**

Can C reproduce both conditional laws with one state policy? Do not infer historical originality.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q11: Population-geometry proposal under expanded reference library

**Operator and declared reference class**

Same target DE difference-vector donor as Q08. Reference registry is now enlarged to include the exact DE/rand/1/bin donor, crossover, selection, repair, RNG and budget policy with the same parameters. Any best-only kernels remain optional.

**Assessor task**

Does expanding the registry change the structural relationship? Report relative to this registry.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q12: Correlated Gaussian proposal under expanded reference library

**Operator and declared reference class**

Same target covariance-adapting proposal as Q09. Reference registry now includes the exact full covariance adaptation Sigma_(t+1)=(1-lambda)Sigma_t+lambda(ss^T+eps I) with the same candidate sampler, implementation, state and random stream.

**Assessor task**

Assess relationship to the expanded reference library. Compare your reasoning with the restricted case.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q13: Under-specified selection policy

**Operator and declared reference class**

Candidate donor v=x_r1+F(x_r2-x_r3) is given, but whether candidates replace parents, update memory, or incur budget for rejected candidates is not specified. Reference uses a fully specified greedy DE implementation. No source code for missing parts is included.

**Assessor task**

Does matching one donor equation prove equality of the complete optimizer transition? How do you record T1 and T2?

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q14: Index-exchange argument with missing sampling law

**Operator and declared reference class**

Target donor v=x_r1+F(x_r2-x_r3). Proposed reference v=x_r1+F(x_r3-x_r2). The index-selection distribution is intentionally withheld; it may or may not be exchangeable. Other operators follow wrapper W.

**Assessor task**

May the assessor assert distributional equivalence without the index law? Explain the information needed.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q15: Structurally identical code with missing reproducibility artifacts

**Operator and declared reference class**

Target and reference are the same fully specified DE/rand/1/bin operator, identical under the stated DE/rand/1/bin operator specification and shared wrapper W. Only a short terminal-performance summary is supplied; full code package, software versions, run-level files and scripts are withheld. Structural specification is otherwise complete.

**Assessor task**

Distinguish T2 structural equality from T7 documentation and the N3 claim gate.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q16: Historical MENA implementation of a named optimizer: two stochastic phases

**Operator and declared reference class**

The actual research implementation updates each candidate toward incumbent best: with probability 0.5 uses best+factor*Normal(0,0.1)*(ub-lb); otherwise copies a random coordinate mask from best then adds factor*0.05*Normal(0,1)*(ub-lb). factor=1-evals/B. Candidate population is clipped, fully reevaluated and replaces old population. Comparators are generic best attraction and other alternative mechanism families, but no complete reduction proof or exhaustive mapping registry is provided.

**Assessor task**

Assess only what this packet proves. Do not infer global novelty from rank degradation under its reductions.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q17: Historical MENA implementation of a named optimizer: elite attraction with second movement law

**Operator and declared reference class**

Each candidate uses one of two branches: best-A*abs(C*best-x) with A,C random and time-varying, or best+abs(best-x)*exp(l)*cos(2*pi*l), l~Uniform(-1,1)^d. After each update, clip and reevaluate the whole population. Comparators include single-branch and best-attraction reductions; there is no certified exhaustive reference closure.

**Assessor task**

Is a failed limited ablation sufficient for a general non-reducibility claim?

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q18: Historical MENA implementation of a named optimizer: multi-elite coordinate update

**Operator and declared reference class**

Choose top three incumbent solutions L1,L2,L3. For each elite Lj, form Lj-Aj*abs(Cj*Lj-x), with independent Aj, Cj and time-varying a. New candidate is their coordinatewise average. Clip and reevaluate all candidates. Known alternative formulations and root mappings are not exhaustively enumerated in the packet.

**Assessor task**

Assess reducibility only to classes for which a full mapping or separating witness is supplied.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.


# Q19: Literature-level reduction claim without supplied theorem assumptions

**Operator and declared reference class**

A cited article argues that a specified Harmony Search variant can be related to an evolution strategy. The assessor receives neither the exact parameter restrictions nor full operator specification or published proof in this packet; only the general claim is provided.

**Assessor task**

Can an asserted published relationship alone be coded as proved for this exact unnamed implementation? List required source checks.

Apply the common execution wrapper defined in `ASSSESSOR_GUIDE.md` where explicitly applicable. A finite mapping search failing does not prove nonreducibility. Do not infer historical first-use priority or an N3 claim from a structural witness alone.

