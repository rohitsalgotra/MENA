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
