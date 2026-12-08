Start with Spatial_Selectivity_Review.html for the illustrated report and expandable full tables, or Concise_Report.txt for the presentation briefing.

figures/: PNG, SVG and PDF heatmaps, signed-distance curves and additive/interaction comparison.
results/comparisons_Batter.csv and comparisons_Defense.csv: all requested counts, probability intervals, absolute differences, risk ratios, relative changes, and support flags; probabilities/differences stored as fractions, relative_change columns as percent, distance in inches, normalized coordinates dimensionless. Relative changes and ratio intervals use paired log-risk influences; 95% intervals are pointwise.
results/reproduction.json: numerical checks, environment and preservation.
results/bounded_plan.json: exact additional checks.
scripts/review.py restores saved coefficients without optimization; scripts/report.py builds exhibits and reports. Run from the repository root using analysis/.venv/bin/python with PYTHONDONTWRITEBYTECODE=1.

scripts/hierarchy_check.py adds the four edge-sector main effects omitted from the original code, fitting four separate specification sensitivities with the same data and penalty. Their models and results are in results/model_edge_main_*.npz and hierarchy_*.csv. These do not replace original fits or their validation. Run this check after review.py.

results/source_inventory.csv and source_hash_verification.json record original source files, archived-copy agreement and original canonical input hashes. results/delivery_checks.json verifies counts, ratios, links, and preservation.

No reserved outcomes, raw database or poster changes. Existing spatial analysis and handoff are read-only inputs.
