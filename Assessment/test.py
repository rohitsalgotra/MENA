from assess import *
from tempfile import TemporaryDirectory
with TemporaryDirectory() as tmp:
    r=run(Path('example'),Path(tmp))
    assert r['tasks_with_cost']==323 and r['decisions']['N3']=='unresolved'
    assert [r['tests'][k] for k in ['T3','T5','T6']]==['Supported','Moderate','Partial']
    for name in ['rank_tests','layers','cost_summary']:
        p=name+'.csv'
        pd.testing.assert_frame_equal(pd.read_csv(Path(tmp)/p),pd.read_csv(Path('expected')/p),atol=1e-16,rtol=1e-8)
    r['tests']['T2']='Resolved'
    r['relation']='equivalent'
    assert gates(r)['N3']=='contradicted'
    r['relation']='distinct'
    r['tests']['T5']='Strong'
    assert gates(r)['N3']=='supported'
    print('Replay and three N3 decision paths passed')
