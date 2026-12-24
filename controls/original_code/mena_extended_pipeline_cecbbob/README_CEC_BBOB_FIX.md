# CEC/BBOB Fix Notes

This version fixes the CEC 2017 wrapper error:

```text
only 0-dimensional arrays can be converted to Python scalars
```

Cause: the previous wrapper tried to read `f_shift` as a scalar optimum value. In `opfunu`, `f_shift` can be a full shift vector, so converting it to `float` crashes. The fixed wrapper reads scalar optimum/bias attributes only (`f_global`, `f_bias`, `bias`, `global_minimum`) and never converts the shift vector to a scalar.

Run:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip wheel
python -m pip install "setuptools<81" opfunu cma jinja2 coco-experiment
bash scripts/08_run_cec2017_smoke.sh
bash scripts/09_run_bbob_smoke.sh
```

If using macOS and Python 3.14 gives package issues, prefer Python 3.11 or 3.12.
