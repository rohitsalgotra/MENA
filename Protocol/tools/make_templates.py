"""Generate blank forms and the illustrative control registry; not experimental outcomes."""
from pathlib import Path
import csv
ROOT = Path(__file__).resolve().parents[1]
T = ROOT / 'templates'
T.mkdir(exist_ok=True)
controls = [
('N01','certified_negative','DE rand/1/bin algebraic expansion','DE rand/1/bin','same full operator','equivalent_proved','exact algebraic expansion under coupled indices and random numbers','none'),
('N02','certified_negative','DE role exchange and signed difference','DE rand/1/bin','exchangeable sampled index roles','equivalent_proved','swap r2 and r3 jointly with signed update; same conditional law','none'),
('N03','certified_negative','mixture of registered existing kernels','two-kernel mixture','finite stochastic mixture permitted','reducible_proved','construction is included in declared mixture closure','N2 may be useful'),
('N04','certified_negative','Gaussian proposal variance reparameterization','fixed Gaussian','scale monotone transform','equivalent_proved','sd=exp(theta) and variance=exp(2 theta)','no new parameter setting by mere relabel'),
('P01','certified_relative_distinct','DE conditional differential-vector dependence','attraction-only','reference ignores nonbest population geometry','distinct_proved_within_C','witness populations with identical target and best but different difference vectors','not historical novelty'),
('P02','certified_relative_distinct','adaptive offdiagonal covariance proposal','fixed diagonal Gaussian','fixed-coordinate diagonal only; no rotations','distinct_proved_within_C','nonzero offdiagonal conditional covariance is outside diagonal class','not historical novelty'),
('P03','certified_relative_distinct','archive-dependent update','incumbent-only memoryless','no state augmentation','distinct_proved_within_C','two histories identical incumbent but distinct archive yield different conditional proposals','not historical novelty'),
('B01','borderline','DE zero difference coefficient','DE F=0 degeneracy','exact restriction specified','reducible_proved','degenerate proposal and selection in DE grammar','check any other effective operators'),
('B02','borderline','useful mixture / restart hybrid','registered component kernels','composition and restart allowed','reducible_proved','hybrid exactly in the allowed composition closure even when useful','N2 may be useful'),
('L01','literature_negative_to_verify','Harmony Search variant claimed special case of evolution strategies (Weyland 2015)','Harmony Search vs ES','exact HS/ES model and parameter assumptions from published theorem','reducible_proved','rederive published reduction, identify code/version and verify full transition process before certificate; currently unverified','Weyland 2015 Operations Research Perspectives; published claim, not preaccepted truth'),
('U01','unlabeled_challenge','RIME original research implementation','RIME','reference registry expanded','unknown','must investigate; never assume proof','retain full N/G/R baseline'),
('U02','unlabeled_challenge','WOA original research implementation','WOA','reference registry expanded','unknown','must investigate; never assume proof','retain full N/G/R baseline'),
('U03','unlabeled_challenge','GWO original research implementation','GWO','reference registry expanded','unknown','must investigate; never assume proof','retain full N/G/R baseline'),
]
with (T/'control_registry.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['case_id','stratum','blinded_description','source_family','reference_closure_restriction','expected_relation_if_certificate_holds','certificate_or_witness','qualification']);w.writerows(controls)
heads={
'evidence_records_blank.csv':['case_id','T1','T2','T2_relation','T3','T4','T5','T6','T7','parent_comparison','param_sensitivity','constituent_comparisons','behavior_utility','class_evidence','reference_set_id','mapping_ids','mathematical_certificate_path','evidence_artifact_path','assessor_comments'],
'assessor_scores_blank.csv':['case_id','rater_id','T1','T2','T2_relation','T3','T4','T5','T6','T7','N3_gate','evidence_notes','stage_1_locked_at','stage_2_locked_at'],
'raw_runs_blank.csv':['setting','task','run_id','final_error','evaluations','wall_seconds','target','peak_rss_mb','seed','budget','success_eval'],
'paired_effects_blank.csv':['case_id','intervention','block_id','function_id','layer','delta_log10','is_informative'],
'histories_blank.csv':['setting','task','run_id','evaluations','best_so_far_error','budget'],
'reference_mappings_blank.csv':['case_id','reference_id','candidate_grammar','transformation_class','result','proof_or_counterexample','completeness_scope','version','reviewer_verified'],
'original_raw_inventory_blank.csv':['archive_path','sha256','size_bytes','owner','code_commit','expected_run_count','verified','notes'],
}
for name, header in heads.items():
 with (T/name).open('w',newline='') as f: csv.writer(f).writerow(header)
# For demonstrators only: clearly synthetic, so output is never cited as science.
with (T/'evidence_records_example.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(heads['evidence_records_blank.csv'][:14]);w.writerow(['FAKE-NEG','Complete','Resolved','equivalent_proved','Supported','Supported','Strong','Complete-favorable','Documented','true','true','true','true','true']); w.writerow(['FAKE-POS','Complete','Resolved','distinct_proved_within_C','Supported','Supported','Strong','Complete-favorable','Documented','true','true','true','true','true']);w.writerow(['FAKE-MISS','Complete','Unresolved','unknown','Supported','Descriptive','Moderate','Partial','Incomplete','false','false','false','false','false'])
with (T/'assessor_scores_example.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(heads['assessor_scores_blank.csv'][:11]);
 for cid,relation in [('FAKE-NEG','equivalent_proved'),('FAKE-POS','distinct_proved_within_C'),('FAKE-MISS','unknown')]:
  for i in range(4):
   w.writerow([cid,f'FAKE-R{i+1}','Complete','Resolved' if relation!='unknown' else 'Unresolved',relation,'Supported','Descriptive','Moderate','Partial','Documented','no' if relation!='distinct_proved_within_C' else 'yes'])
print('Generated templates')
