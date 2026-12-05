# STC 220 methods-extension decision

**Retain the current poster unchanged.** None of the four methods establishes an additional finding that warrants poster space. The useful population-selection result is already on the finished poster. All results below are exploratory; no protected outcomes were used.

## What the four approaches show

**1. Weighting and standardization.** In 1,339 exploration games, the opportunity cohort contains 58,503 batting and 129,786 defensive rows. Full standardization and AIPW target all observed opportunities; overlap and strict cells target different populations. The estimates below are one minus two remaining. These are associations, with 95% working clustered intervals.

| role    | method               | corrections / 1000 [95% CI]   |
|:--------|:---------------------|:------------------------------|
| Batter  | full_standardization | -6.25 [-8.72, -3.78]          |
| Batter  | doubly_robust_full   | -6.79 [-9.33, -4.26]          |
| Batter  | overlap_full         | -6.10 [-8.85, -3.36]          |
| Batter  | strict_cells         | -1.11 [-2.64, 0.43]           |
| Defense | full_standardization | -5.24 [-6.82, -3.67]          |
| Defense | doubly_robust_full   | -5.01 [-6.81, -3.22]          |
| Defense | overlap_full         | -5.41 [-6.78, -4.04]          |
| Defense | strict_cells         | -0.69 [-1.24, -0.13]          |

Detailed target definitions, covariate balance, ESS and propensity diagnostics are supplied. Full standardization has no outcome-weight ESS; AIPW inverse-weight ESS diagnoses residual weighting. Neither statistical method repairs unidentified causal inventory effects. Overlap weighting and the inventory-conservation question already appear in the literature and our poster.

**2. Selection.** Defense retains 114,908/129,786 opportunities (88.5%) but 198/1,799 corrections (11.0%). Excluded corrections occur at 107.61 per 1,000 opportunities, compared with 1.72 among retained rows. Fine cells remove rare favorable geometry/count configurations; this is not a denominator error.

Batter: the fixed-fit selection step moves the contrast by +5.02 [+2.24, +7.80] per 1,000, or 100.5% of the total full-overlap-to-strict movement. Refitting contributes -0.04; the final cell-weight step contributes +0.02.
Defense: the fixed-fit selection step moves the contrast by +4.97 [+3.66, +6.28] per 1,000, or 105.3% of the total full-overlap-to-strict movement. Refitting contributes -0.19; the final cell-weight step contributes -0.06.

The paired path is descriptive and order-dependent, so a share above 100% means later steps partly reverse selection's movement. This quantifies the existing poster finding rather than adding a new baseball mechanism.

**3. Waiting times.** Across complete authorized regulation timelines, there are 11,946 post-request role-specific spells, including zero-follow-up spells. Ten-opportunity cumulative incidence accounts for game/regulation endings and bank transitions:

Batter: 24.5% with one remaining versus 31.8% with two; difference -7.3 points [-9.6, -5.0].
Defense: 14.9% with one remaining versus 21.9% with two; difference -7.0 points [-8.9, -5.0].

These 95% intervals use 500 whole-game bootstrap samples. Curves and hazard diagnostics are included; long batting spells show imperfect model calibration. The cohort uses 603 training plus 1,339 exploration games and does not require tracked geometry. The differences mix behavior with spell origins, available follow-up and terminal events. This descriptive result is new locally, but does not isolate conservation or improve on the poster's stronger audit. Future-opportunity modeling is already prior art.

**4. Frequency–accuracy.** Compatible standardized joint means yield an exact accounting identity. For the existing overlap target:

Batter: frequency -7.25 [-9.32, -5.17], accuracy 1.14 [-1.05, 3.33]; total -6.10 [-8.85, -3.36] corrections per 1,000.
Defense: frequency -7.84 [-9.00, -6.68], accuracy 2.43 [1.35, 3.50]; total -5.41 [-6.78, -4.04] corrections per 1,000.

Components retain covariance and sum to the yield contrast. They do not identify separate causal mechanisms. The identity and qualitative accuracy–value tradeoff already exist in the earlier analysis and literature.

## Decision

Keep these analyses as a methods supplement. Do not add a new poster claim or select an estimator because its interval is more impressive. The current poster remains the clearest defensible contribution.

[Full numerical results](numerical_report.md) · [Estimands and assumptions](methods.md) · [Literature comparison](literature_comparison.md) · [Verification](logs/verification.json)
