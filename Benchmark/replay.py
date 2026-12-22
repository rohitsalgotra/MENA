from pathlib import Path
import tempfile, zipfile
import pandas as pd
import numpy as np
import mena_clustered_reanalysis as c
import function_level_sensitivity as f
base=Path(__file__).resolve().parent
with zipfile.ZipFile(base/'runs.zip') as z:
    valid=pd.read_csv(z.open('MENA_original_377910_valid_runs.csv'))
    bad=pd.read_csv(z.open('MENA_excluded_2340_nonfinite_CEC_runs.csv'))
assert len(valid)==377910 and np.isfinite(valid.best_f).all()
assert len(bad)==2340 and (~np.isfinite(bad.best_f)).all()
assert valid.groupby(c.task_key_columns()+['algorithm','variant']).size().eq(30).all()
with tempfile.TemporaryDirectory() as tmp:
    c.OUTDIR=f.ROOT=Path(tmp)
    c.load_runs=lambda:valid
    f.FULL_PATH=f.ROOT/f.FULL_PATH.name
    f.REDUCTION_PATH=f.ROOT/f.REDUCTION_PATH.name
    c.main()
    f.main()
    for path in sorted((base/'expected').glob('*.csv')):
        pd.testing.assert_frame_equal(pd.read_csv(path),pd.read_csv(f.ROOT/path.name),rtol=1e-8,atol=1e-12)
        print('PASS', path.name)
