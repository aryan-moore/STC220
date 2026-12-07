# Should a strike-zone plot replace a main figure?

**Decision: keep the observed-location comparison as a supporting diagnostic. Use the count-retention heatmap on the poster.** The location plot adds detail but provides a less immediate explanation of the central selection result.

## What was investigated

The saved, already audited defensive cohort contains 1,799 official successful challenges: 198 retained and 1,601 excluded by the reference comparison rule. Every event is exported to `results/correction_locations.csv`, with its original tracking coordinates and retained status. Game IDs are checked against the 1,339 exploration games; none belongs to the 483 protected games.

`diagnostics/correction_locations_retained_excluded.pdf` shows all events in two panels, with identical axes and point sizes, no jitter and no selected subsample. Horizontal coordinates are the original signed tracking x, converted from feet to inches. Vertical coordinates are `(plate_z − sz_bot)/(sz_top − sz_bot)`, checked against the saved normalized height to numerical tolerance.

The rectangle marks the 17-inch plate width and the recorded normalized zone bottom/top. The original reconstruction also uses a 1.45-inch ball radius and rounded geometry. The rectangle alone is **not** an official ABS verdict boundary. Some corrected pitch centers therefore lie outside that rectangle. Neither panel classifies unreviewed calls or measures official umpire error rates.

## What the observed data show

Both groups occupy overlapping regions near the reconstructed boundaries. Their saved positive signed-margin medians are **1.16 inches retained** and **1.07 inches excluded**. The middle halves overlap substantially: approximately **0.39–1.82 inches** retained and **0.52–1.79 inches** excluded.

There is a real difference in the deeper interior: the reference rule retains none of the **100 successful challenges with saved margin above 3 inches**. This threshold is an existing margin-bin cutpoint, not a threshold chosen after inspecting the spatial pattern. Those 100 events represent 100/1,601 = **6.25% of excluded successes**, not a causal fraction of the estimate change. The complete predefined margin-band counts are supplied in `results/predefined_margin_band_counts.csv`.

Thus the plot should not be described as showing no geometry difference. It shows broad spatial overlap plus loss of deeper-interior events. Unequal sample sizes also make visual density comparisons difficult. It does not, on its own, explain the loss of 1,601 successful challenges or establish a baseball mechanism.

## Why the heatmap is preferable on the poster

The all-count audit gives a direct comparison with explicit denominators: **181/482 (37.6%) at 0–0 versus 17/1,317 (1.3%) elsewhere**. It also shows that only 0–0, 0–1 and 1–0 contribute retained successes, with sample sizes visible in every cell. This communicates which events survive the restriction more clearly than another spatial reference plot.

The geometry plot remains available for detailed questions, alongside its full coordinates and descriptive summaries. No additional model, significance test, new spatial cutoff or broad hypothesis search was performed.
