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
