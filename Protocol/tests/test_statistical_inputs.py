import sys
import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from score_t3 import summarize
from score_runs import run_stats

class StatisticalInputTests(unittest.TestCase):
    def test_t3_log_effects_only(self):
        rows=[]
        for c,eff in [('C-SUP',0.2),('C-NEG',-0.2)]:
            for k in range(10):
                rows.append({'case_id':c,'intervention':'N','block_id':f'f{k}|d10','function_id':f'f{k}','layer':'Core','delta_log10':eff,'is_informative':True})
        out=summarize(pd.DataFrame(rows),n_boot=100)
        labels=dict(zip(out.case_id,out.T3_case_status))
        self.assertEqual(labels['C-SUP'],'Supported')
        self.assertEqual(labels['C-NEG'],'Not supported')
    def test_run_reliability(self):
        data=pd.DataFrame({'setting':['a']*3,'task':['x']*3,'run_id':[1,2,3],'final_error':[0,0.2,1],'evaluations':[5,6,7],'wall_seconds':[1.,2.,3.],'target':[.1]*3})
        row=run_stats(data).iloc[0]
        self.assertEqual(row.n_runs,3)
        self.assertAlmostEqual(row.success_rate,1/3)
        self.assertEqual(row.worst_error,1)

if __name__=='__main__':unittest.main()

class AnytimeInputTests(unittest.TestCase):
    def test_ao_cc_and_hit_times(self):
        from score_histories import analyze
        data=pd.DataFrame({'setting':['a']*3,'task':['x']*3,'run_id':[0]*3,'evaluations':[1,5,10],'best_so_far_error':[1,.01,1e-9],'budget':[10]*3})
        runs,summary=analyze(data)
        self.assertGreater(runs.iloc[0].ao_cc_fixed_log_score,0)
        self.assertLess(runs.iloc[0].ao_cc_fixed_log_score,1)
        self.assertEqual(summary.iloc[0]['ert_0.01'],5)
        self.assertEqual(summary.iloc[0]['ert_1e-08'],10)
