# Reproducible ABS inventory audit

For the current folder layout and recent studies, start with the
[repository README](../README.md) and [research index](../Research/README.md).
The commands below document historical workflows. Initial full-season audits
predate the protected-game restriction; do not rerun them under the current
authorization. New ABS work is limited to the frozen 603 training and 1,339
exploration games, with all 483 protected games excluded. Historical source-hash
checks are explained in the [reorganization notes](../docs/REPOSITORY.md).

The initial **Phase 1–2 checkpoint** inspects the SQLite schema, audits available
data, reconstructs regulation inventories, and produces sample counts and
descriptive previews. Later exploratory analyses are documented separately below.

From the project root:

```sh
python3 -m venv analysis/.venv
analysis/.venv/bin/python -m pip install -r analysis/requirements.txt
analysis/.venv/bin/python analysis/inspect_abs.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python analysis/verify_outputs.py
```

Paths default to the script's project root, so it can run from any working directory.
Use `--db /path/to/MLB.sqlite --output-root /path/to/output` to override them.
The implementation deliberately supports only 2026 rules. It uses `mode=ro` and
`PRAGMA query_only=ON`, creates no database indexes, and records source size/mtime
before and after. Do not update the database while the audit is running.

Primary sample: actual delivered pitches in regular-season ABS games, innings 1–9.
Automatic ball/strike events are excluded from pitch totals and retained in the
event audit. Genuine pitches with missing tracking remain in the sample counts;
location plots use complete, finite coordinates and valid zone bounds.
Counts describe **challenge inventory**, not verified legal eligibility on every
pitch. In particular, the database lacks an explicit position-player-pitching flag.
Null percentages are an inventory of fields, not a declaration that every null is
an error: for example, `events` normally describes a completed plate appearance
and is absent on other pitches. Location previews keep their full valid-location
denominator even when tails fall outside the displayed window (horizontal ±2 feet;
normalized height −0.75 to 1.75).

`results/phase1_phase2_report.md` explains definitions, assumptions, findings,
limitations, and next steps. `results/schema.md` lists every column. The compressed
pitch audit makes all states and exclusions reviewable. Other CSVs contain complete
counts by inning/count, within-game overlap, missingness, and relational checks.
`figures/` contains PNG and SVG versions with consistent scales and denominators.

Successful challenges retain inventory. Failed challenges debit the initiating
team, whether it is batting or fielding, **after** the challenged pitch. No reset
occurs at half-innings. Extra-inning states are deliberately left unassigned.
Games with inconsistent/unmatched events, invalid regulation inventories, or
unreconciled game-level logs are excluded rather than repaired. Synthetic tests
check retention, defensive losses, pre-pitch timing, extra exclusion, bad logs,
and duplicate-key refusal. No arbitrary edge band is used.

`verify_outputs.py` independently replays the raw challenge events with a sequential
state machine and checks the count CSV against the compressed pitch audit. It uses
the default database/output paths; the main audit supports path overrides.

Official references, consulted November 9, 2026:

- [ABS rules and zone](https://baseballsavant.mlb.com/abs)
- [Statcast field definitions](https://baseballsavant.mlb.com/csv-docs)
- [Extra-inning rules](https://www.mlb.com/news/abs-challenge-system-mlb-2026)
- [Initial framing calls and challenge value](https://baseballsavant.mlb.com/abs-metrics-documentation)

## Comparing the three research directions

```sh
analysis/.venv/bin/python -m pip install -r analysis/requirements.txt
analysis/.venv/bin/python analysis/compare_research_directions.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python analysis/verify_exploratory_outputs.py
```

The comparison writes a short report, detailed methods/results, frozen game split,
sample/support tables, conditional game-clustered intervals, boundary/window
sensitivities, and audit files to `results/exploratory_directions/`. Exactly three
figures, each in PNG and SVG, are saved to `figures/exploratory_directions/`.

The source must match the validated size/mtime manifest. The main script accepts
`--db`, `--validated-results`, and `--output-root`; paths default to the script's
project root. The verification helper checks default paths. Reusing an output
folder with a changed split/design is refused. Keep `game_split.csv` and
`analysis_design.json` frozen when planning confirmation.

The split uses month-stratified game hashes: 603 training games (480 fit, 123
calibration), 1,339 exploration games, and 483 reserved games. After this split,
the pipeline queries outcomes only for training/exploration games. Earlier
full-season descriptions and initial aggregate sanity checks included all games;
the reserved set is not historically pristine. No reserved outcomes enter effects.

The call-location model uses 15 parameters and no challenge-state/player-ID
predictors. Common-support standardization uses exact innings and counts and a
training-location score. Its 95% intervals cluster observations/events by game,
conditional on fixed training estimates, cell weights, and support; no p-values
are produced. Location/receiving comparisons remain model-dependent, and
inventory is not a verified per-pitch legal eligibility flag.

`additional_diagnostic_design.json` labels the later same-batter, one-pitch
feedback check as exploratory. It was motivated by low same-batter continuity
in three-pitch windows, and is not part of a confirmatory protocol. The report
also gives a rough reserved-sample precision extrapolation from exploration;
this does not inspect reserved outcomes or substitute for a power analysis.

## Fielding-team inventory hypothesis

```sh
analysis/.venv/bin/python analysis/evaluate_defensive_inventory.py
analysis/.venv/bin/python analysis/verify_defensive_inventory.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
```

This follow-up uses only the existing 1,339-game exploration whitelist. It does
not open the full-season pitch audit, query reserved-game records, or access
training-game records. Both teams' pre-pitch inventories are reconstructed again
from the whitelisted games' raw challenge logs. The saved training location model
is applied using its stored coefficients and spline knots, without retraining.

Outputs are in `results/defensive_inventory/` and `figures/defensive_inventory/`.
The primary contrast is **zero minus one fielding challenge**; batting inventory
is a separate control. A frozen analysis design records the common-support rule,
essential covariates, player-overlap checks, single specificity contrast, and
all boundary sensitivities. No p-values or reserved-game outcome summaries are
produced. The two-point materiality yardstick is a planning assumption, not an
estimated run/win value.

The standardization target includes only the two compared defensive states.
Expanded and separate within-hitter/within-pitcher fits use balanced cell weights
and additive fixed effects, with game-clustered sandwich covariance. A unit test
checks the absorbed estimate and standard error against an explicit dummy-variable
statsmodels WLS fit. Player comparisons require stable person and context support
and can target substantially different populations.

The PDF brief can be regenerated from saved results without reading the database:

```sh
analysis/.venv/bin/python -m pip install -r analysis/requirements-pdf.txt
analysis/.venv/bin/python analysis/render_defensive_proposal.py
```

It writes `reports/pdf/defensive_abs_hypothesis_feasibility.pdf` and a compact
evidence figure. Before delivery, render the PDF and verify that it has exactly
one page, the extracted values match the saved results, and no text is clipped.

## Pitch trajectory and challenge decisions

Run from the project root, using the existing frozen game split and location model:

```sh
analysis/.venv/bin/python analysis/prepare_trajectory_data.py
analysis/.venv/bin/python analysis/analyze_trajectory.py
analysis/.venv/bin/python analysis/report_trajectory_research.py
analysis/.venv/bin/python analysis/verify_trajectory_research.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
```

These scripts default to paths relative to the project root. The inputs are
`Data/MLB.sqlite`, `results/run_manifest.json`, the existing
`results/exploratory_directions/game_split.csv`, and the frozen
`location_model.json` in that directory. **Do not rerun the original full-season
audit to regenerate prerequisites during exploratory hypothesis selection.**
The trajectory pipeline explicitly whitelists only the 603 training and 1,339
exploration games in every data query. Reserved-game identifiers are read for
exclusion checks; their pitch/challenge records are not queried. Both inventories
are reconstructed again from whitelisted challenge logs. SQLite is read-only.

Preparation inspects schema, verifies trajectory/ABS conventions, tabulates
opportunities and missingness, and fixes outcome-independent common support.
It writes a private, ignored feature cache in `analysis/.trajectory_cache/`.
The cache contains only nonreserved records and can be rebuilt by the first
command. Its source and split fingerprints must match those used by modeling.
`trajectory_features.py` contains physical definitions; `trajectory_models.py`
contains training-only transforms, ridge fits and game-clustered inference.

The main model is a separate batter/defense ridge logistic comparison with and
without one boundary-normal approach variable, already controlling for type,
speed, flexible location and context. All 20 named variants, penalties, support
thresholds, inference assumptions and random seed 2202026 are saved in
`results/trajectory_research/analysis_design.json`, `model_specifications.json`
and `estimand_support_detail.json`. Prediction and within-type effect populations
differ. Intervals condition on fitted feature/support choices and omit shrinkage
bias; paired prediction bootstraps resample exploration games without refitting.
Exploration is not confirmation, especially after earlier hypothesis searches.

Outputs include four requested reports, a five-source novelty review, complete
sample and sensitivity tables, fitted primary coefficients, exploration-only
predictions, calibration tables, and manifests in `results/trajectory_research/`.
Six PNG/SVG figures are in `figures/trajectory_research/`; only the explicitly
labeled explanatory schematic uses invented paths. The independent verifier
checks inventories against raw challenge losses, original versus reviewed calls,
geometry, physical reconstruction, sample tables, prediction losses/clustered
uncertainty, effect contrasts, code fingerprints and source preservation.
`verification.json` records the latest successful audit. Package versions are
pinned in `requirements.txt`. The recommendation is **REVISE**: the observed
predictive gain is small, and near-boundary sensitivity and identity confounding
prevent interpreting it as evidence of a perceptual illusion.
