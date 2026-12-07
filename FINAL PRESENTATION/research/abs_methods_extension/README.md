# ABS methods extension

Start with [decision_report.md](decision_report.md). Exact questions, estimands, cohort definitions, assumptions and uncertainty limits are in [methods.md](methods.md); the source comparison is in [literature_comparison.md](literature_comparison.md).

This folder is an exploratory supplement. It contains no edits to the finished poster. All 483 reserved-confirmation games are excluded; no reserved outcome cache or database outcome table is opened. The tracked weighting cohort uses the 1,339 exploration games. The survival analysis checks all 1,942 authorized games (603 training plus 1,339 exploration) and reports how many contribute post-request spells.

From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_methods_extension/scripts/run_all.py
```

The installed package versions are recorded in `logs/environment.json`. The scripts use the repository's existing frozen design and covariance functions and the actual authorized caches; they are reproducible within this repository, not a standalone raw-data download. `logs/input_manifest.json` records their SHA-256 hashes. `run_all.py` refuses changed inputs. Outcome predictions are cached inside this folder to avoid repeating identical Newton fits. To recompute them, remove only `logs/outcome_*.npz` and rerun. No model is tuned or selected from the results.

- `scripts/weighting.py`: rich full-target outcome standardization, AIPW sensitivity, original overlap recovery, strict cells, paired selection changes, joint frequency–accuracy accounting.
- `scripts/selection.py`: independently sum retained/excluded denominators, rates, exclusion rules and covariate profiles.
- `scripts/survival.py`: inventory replay, recurrent role-specific post-request spells, terminal competition, 500 game-bootstrap curves and discrete hazard diagnostics.
- `scripts/report.py` and `scripts/figures.py`: build the numerical report and six companion figures from saved tables.
- `scripts/verify.py`: checks frozen estimates, accounting identities, survival curves against direct event fractions, cohort authorization and preservation.

Every figure is available as PNG and PDF. Source tables are in `results/`: estimator effects and CIs; balance for every nonconstant design column; bank-specific weighted ESS; paired bridge changes; event retention and exclusion profiles; survival spells, curves, competing endpoints, calibration and hazard coefficients; and compatible decomposition components. `target_diagnostics.csv` distinguishes target size, observed sample size and weight ESS. AIPW ESS is explicitly a residual-weight diagnostic. Full standardization has no outcome-weight ESS.

`logs/prior_files.json` checks the size and modification time of all pre-existing project files, excluding caches and environments. `logs/poster_hashes.json` separately checks every finished-poster artifact by content hash. `logs/verification.json` records the final checks; `logs/delivery_manifest.json` fingerprints the supplement's scripts, results, figures and reports. These checks verify preservation; they do not prove causal identification, legal eligibility or publication priority.
