# Three strongest existing figures for the chosen paper

All PNG and SVG files here are byte-for-byte copies. Source paths and SHA-256 values appear in [the figure manifest](../qa/figure_manifest.json). No earlier figure was edited or regenerated. The three figures form a sequence: establish the descriptive gap, show its compositional ingredients, and present the accounting with uncertainty.

## Figure 1. Correction shares across zone profiles

![Figure 1](01_correction_shares.png)

**Caption.** Official batter corrections per estimated adverse called-strike error across pitch-level ABS zone-height profiles. Blue includes errors after challenge exhaustion; orange conditions on positive inventory, so these are different denominators, not an effect of giving a team inventory. The blue shares are 18.54%, 20.61%, and 22.16% for small, middle, and large profiles. Error labels on unreviewed pitches come from tracking reconstruction, not official ABS adjudication. Bars are the original pointwise clustered 95% intervals. The groups are zone profiles, not independently measured body height or protected classes.

**Why selected.** It makes the paper's actual outcome and raw comparison visible before adjustment. Do not interpret it as a challenge-success leaderboard or evidence of inequity. The original source filename uses “protection”; that is only a descriptive correction-share proxy.

Source: `results/abs_equity_feasibility/figures/03_realized_protection.{png,svg}`.

## Figure 2. Boundary mix and within-boundary correction

![Figure 2](02_boundary_mix.png)

**Caption.** Distribution of estimated adverse errors across five boundary categories and correction shares within those categories, by zone profile. Small profiles face proportionately more upper-boundary errors (36.3%) than large profiles (13.3%), and fewer lower-boundary errors (16.8% versus 32.9%). These mixes interact with different correction shares across boundaries. Broad boundary categories do not guarantee equivalent pitches within them, and overlapping marginal intervals are not formal tests of interactions.

**Why selected.** It shows the empirical ingredients of the proposed contribution rather than merely repeating the known lower-versus-upper asymmetry. Neither boundary mix nor conditional rates identifies a perceptual mechanism.

Source: `results/abs_boundary_exploratory/figures/02_error_location_and_group_rates.{png,svg}`.

## Figure 3. Coarse and detailed gap accounting

![Figure 3](03_gap_decomposition.png)

**Caption.** Symmetric decomposition of the large-minus-small correction-share gap into composition and within-cell terms. Five-boundary accounting gives raw +3.62 pp, composition +1.91, and within-boundary +1.71. The finer retained-cell target gives +3.13, +1.06, and +2.07, respectively. Its 23 shared cells retain 87.9% of extreme-group errors, so the two rows represent different populations. Original pointwise 95% intervals show the uncertain fine-cell composition and within-cell remainder. This is accounting, not a causal percentage explained or proof of a zero residual.

**Why selected.** It is the paper's central result and its strongest qualification in one display. It prevents a selective presentation of only the positive coarse component. Family-adjusted uncertainty in the source tables is broader; the coarse raw-gap family-adjusted interval includes zero.

Source: `results/abs_boundary_exploratory/figures/03_gap_decomposition.{png,svg}`.
