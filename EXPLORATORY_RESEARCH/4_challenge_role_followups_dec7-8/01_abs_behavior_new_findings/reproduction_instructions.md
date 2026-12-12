# Reproduction

Run from `/Users/aryanmoore/Documents/Classes/STC220`. The existing `analysis/.venv/bin/python` supplies all dependencies; no package installation or network outcome download is needed. Exact package/Python versions are in `results/environment.json`. Set `PYTHONDONTWRITEBYTECODE=1` to preserve old source directories. The source paths/hashes are in `results/input_hashes.json`.

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/grids.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/role_models.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/catchers.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/origin.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/prediction.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/diagnostics.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/bridges.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/verify.py
```

Fixed seed: 2201209. The forest uses two worker threads; low-order floating-point differences may occur across platforms. The scripts write only within this directory. They read the existing five-investigation caches and split identifiers; they assert that no analyzed game is reserved. The older geometry source is imported with bytecode writing disabled. `numerical_recheck.py` is the targeted execution used to refresh affected saved quantities after numerical corrections; a full run of the corrected pipeline does not require it.

The plan hash authenticates the pre-fit plan, not preregistration. `preservation_before.json` authenticates prior file size/mtime metadata; source hashes additionally authenticate analysis inputs. The final verifier distinguishes prior-file preservation from successful statistical assumptions: passing checks does not establish causal validity or generalization.
