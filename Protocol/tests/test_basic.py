import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from score_gates import evaluate
from operator_control_smoke import case_assertions
from audit_existing import audit

class MENAValidationBasicTests(unittest.TestCase):
    def test_exact_de_operator_examples(self):
        self.assertTrue(case_assertions())
    def test_reducible_blocks_n3_even_if_t3_supported(self):
        record={'case_id':'N','T1':'Complete','T2':'Resolved','T2_relation':'equivalent_proved','T3':'Supported','T4':'Supported','T5':'Strong','T6':'Complete-favorable','T7':'Documented','parent_comparison':'true','param_sensitivity':'true','constituent_comparisons':'true','behavior_utility':'true','class_evidence':'true'}
        self.assertFalse(any(evaluate(record)[f'gate_N{k}'] for k in range(1,6)))
    def test_missing_T7_blocks_claims(self):
        record={'case_id':'U','T1':'Complete','T2':'Resolved','T2_relation':'distinct_proved_within_C','T3':'Supported','T4':'Supported','T5':'Strong','T6':'Complete-favorable','T7':'Incomplete','parent_comparison':'true','param_sensitivity':'true','constituent_comparisons':'true','behavior_utility':'true','class_evidence':'true'}
        result=evaluate(record)
        self.assertFalse(any(result[k] for k in ('gate_N1','gate_N2','gate_N3','gate_N4','gate_N5')))
    def test_distinct_certificate_allows_n3_if_rest_satisfied(self):
        record={'case_id':'P','T1':'Complete','T2':'Resolved','T2_relation':'distinct_proved_within_C','T3':'Supported','T4':'Supported','T5':'Moderate','T6':'Partial','T7':'Documented'}
        self.assertTrue(evaluate(record)['gate_N3'])
    def test_original_aggregated_results(self):
        result=audit(ROOT/'source_evidence')
        self.assertTrue(result['valid'])
        self.assertTrue(result['mpa_G_noninformative'])
        self.assertTrue(result['rime_rank_sensitivity_supported'])

if __name__=='__main__':unittest.main()
