# Input schemas and conventions

## evidence_records.csv

One row per assessed case; columns: `case_id,T1,T2,T2_relation,T3,T4,T5,T6,T7,parent_comparison,param_sensitivity,constituent_comparisons,behavior_utility,class_evidence`. Boolean flags `true/false`. Recognized values:

* T1 `Complete|Partial|Incomplete`; T2 `Resolved|Conditional|Unresolved`; T2_relation `equivalent_proved|reducible_proved|distinct_proved_within_C|candidate_difference|unknown`.
* T3 `Supported|Partial|Mixed|Inconclusive|Not supported`; T4 `Supported|Partial|Descriptive|Not assessed`; T5 `Strong|Moderate|Limited|Not supported`; T6 `Complete-favorable|Complete-neutral|Partial|Incomplete`; T7 `Replicated|Documented|Incomplete`.

Automated gates implement a **proposed strict conservative clarification** of manuscript Table IV; they do not certify novelty. Read the script/criteria before claims. Each required flag must have independent evidence, not a user-entered boolean without supporting artifact.

## assessor_scores.csv

Rows are independent scores: `case_id,rater_id,T1,T2,T2_relation,T3,T4,T5,T6,T7,N3_gate`. `N3_gate` is yes/no/undetermined. Case IDs and rater identities must be anonymized in the release; no communication between raters before lock. Missing labels should be blank, not guessed.

## raw_runs.csv

One row per `(setting,task,run_id)`: `setting,task,run_id,final_error,evaluations,wall_seconds,target`. Optional `peak_rss_mb,seed,budget,success_eval`. `final_error` and `target` must be nonnegative and meaningful on that task. DO NOT mix engineering penalized values with optimum-relative errors in one success-rate calculation. Do not compute target success if target is unknown. Targets are registered per task, not tuned per algorithm.

## paired_effects.csv

One row per independent *analysis block* and intervention, **after proper within-block aggregation**: `case_id,intervention,block_id,function_id,layer,delta_log10,is_informative`. `delta_log10 = log10(q_variant + 1e-12) - log10(q_full + 1e-12)` based on prespecified task aggregations, not rank differences. `is_informative` true/false. Each block ID must be unique per (case, intervention). Function ID must collapse dimensions and BBOB instances in sensitivity analysis. If cases and variants are not paired at the same task, do not compute a paired effect.

## histories.csv (prospective)

`setting,task,run_id,evaluations,best_so_far_error,budget`, nonnegative error, monotonically nonincreasing best-so-far, strictly increasing integer evaluations; if early-stopped, score_histories explicitly uses a VIRTUAL unchanged quality plateau until B, not an objective evaluation. With dense or objectively sampled histories, compute target hit times and AOCC after specifying interpolation and transform. Historical terminal-only aggregates cannot be transformed into such histories.

## t5_t6_audit.csv

One row per case, with evidence-path validated checklist: `case_id,terminal_family_evidence,multiple_dimensions,instance_sensitivity,multiple_budgets_or_targets,anytime_records,stable_across_claim_scope,supported_material_reversal,evaluations_available,runtime_available,memory_available,tuning_cost_available,parameter_burden_available,implementation_burden_available,cost_result,evidence_directory`. Every yes/no value must have a source artifact in the declared evidence directory. `cost_result` is `favorable|neutral|unknown|unfavorable`, **set from preregistered thresholds** (not automatically invented by the program). `score_t5_t6.py` produces conservative provisional labels given the checklist; check the resulting evidence, do not report flags as direct numeric statistics.

## anytime score convention

`score_histories.py` computes fixed-transform AOCC proxy based on `clip((2 - log10(q+1e-12))/14,0,1)` integrated over objective-evaluation fraction between first observation and full budget; success/ERT at predeclared targets. This arbitrary quality-scale normalization must be explicitly justified and tested for sensitivity; never imply it is a COCO native indicator. Target hit times cannot be computed from terminal-only results.
