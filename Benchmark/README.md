# Original study

Run `python -B replay.py` from this folder with the root Python dependencies. The script reads runs.zip, checks exclusions and group sizes, then regenerates ten tables in temporary storage. The cluster and function tables here use median terminal objective. See Analysis for all eleven measures.

The archive preserves 377,910 valid records and 2,340 excluded records. CEC 2017 functions 17 and 29 in 10 dimensions produced nonfinite outcomes for all 39 settings and 30 runs. A source status of ok alone is insufficient for inclusion. Use success flags only on the designated reference subset.

The corresponding optimizer sources and settings are in ../controls/original_code. The core and extended suites have distinct benchmark adapters. The analysis environment is separate from the historical execution environment.
