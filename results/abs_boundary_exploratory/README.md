# Boundary ABS exploratory follow-up

Read [the decision summary](executive_summary.md), [full findings](report.md), and [literature audit](literature_audit.md). This folder is an extension of `results/abs_equity_feasibility/`; the earlier analysis is unchanged.

From `/Users/aryanmoore/Documents/Classes/STC220`:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_boundary/analyze.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_boundary/geometry_detail.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python -m unittest discover -s analysis/abs_boundary -p 'test_*.py'
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_boundary/report.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_boundary/verify.py
```

The environment uses the earlier pinned versions in `results/abs_equity_feasibility/requirements.txt`. No new dependencies, database connections, external pitch downloads or reserved records are needed. `analysis/abs_boundary/design.json` records the initial exploratory specifications before the new adjusted fits. The secondary detailed-cell geometry audit was added after the primary results and is explicitly recorded in `secondary_geometry_design.json`; it changes no primary specification. Neither record is a confirmatory protocol. `preservation_manifest.json` records earlier file metadata and hashes of text/code artifacts without opening all-season pitch artifacts. The permitted cache and frozen split are independently hash checked.

| Output | Contents |
| --- | --- |
| `boundary_rates.csv`, `boundary_by_height_rates.csv` | Counts, corrections, inventory-supported attempts/corrections and availability; clustered intervals |
| `boundary_composition.csv`, `error_location_distributions.csv` | Boundary opportunity mix and height-group error locations, with distribution intervals |
| `raw_boundary_contrasts.csv`, `boundary_models.csv` | Both focal contrasts, all specified models, support, rank, degrees of freedom, probability-range diagnostics and pointwise/focal-family intervals |
| `within_batter_support.csv` | Direct pair overlap at both minimum-support rules |
| `bounded_logistic_diagnostic.csv` | Fixed ridge-1 bounded-link diagnostic |
| `boundary_decomposition.csv` | Full five-boundary symmetric decomposition, contributions and totals with uncertainty |
| `comparable_location_decomposition.csv`, `decomposition_common_cells.csv`, `decomposition_retention.csv` | Detailed same-location/count/inventory accounting and explicit support attrition |
| `boundary_common_standardization.csv`, `boundary_common_cells.csv` | Shared-cell upper/lower and inside/outside comparisons |
| `two_sided_band_behavior.csv`, `two_sided_band_models.csv` | Challenge action on either side of the boundary; behavioral, not perceptual, diagnostics |
| `geometry_*.csv` | Complete radius/buffer grid: rates, models, decomposition and sample sizes |
| `additional_boundary_sensitivities.csv` | Corner reassignment and removal of >6-inch tails |
| `review_geometry_*.csv`, `data_audit.json` | Official review validation, preserved disagreements, missingness and exclusions |
| `figures/01_*.png` through `05_*.png`, matching `.svg` | Standalone scientific figures, visually inspected |
| `verification_results.json`, `verification_report.md` | Numerical, restriction, output and preservation checks |

Inside/outside is batter relative; corners are separate in primary results. Percentages use estimated-error denominators rather than challenged-only success rates. Inventory support is not a verified per-pitch legal eligibility flag. All reported associations are exploratory; the reserved 483 games remain excluded. No final confirmatory test was run.
