# TA summary: independent holdout validation audit

1. **Question.** In 2026 MLB ABS-challenge games, is the drop in challenging from two remaining challenges to one different when a team is batting versus fielding?

2. **Exploratory development result** (1,339 explored games, 188,289 called pitches).
   - The conditional fielding/batting ratio of one-vs-two inventory odds ratios was **0.643 [0.523, 0.792]**.
   - This came out of extensive exploration, and the originally designated primary smoother test (H1) was **not** significant (p = 0.144).
   - Raw batting challenge rates *rise* slightly with one left (4.41% → 4.56%). The batting decline appears only after adjustment.

3. **Was the holdout independent of model selection?** **Largely yes.**
   - The 483 games were randomly reserved and excluded from all model development.
   - The full specification, code, transforms, IDs and success rule were hashed 13 s before the first reserved query.
   - One fit was run, with no pooling and no changes.
   - Caveats: the freeze was self-sealed by the analyst agent, and the reserved games had appeared in early aggregate season summaries. It is a within-season random split, not a new-season replication.

4. **Holdout estimate.**
   - **0.666 [0.502, 0.883], p = 0.005**: 67,743 calls, 2,099 requests, 483 games, game-clustered, t(482).
   - I reproduced it exactly from raw data with my own cohort rebuild and estimator.
   - A separate model implementation gives 0.650 [0.490, 0.862].
   - With the stricter development-style uncertainty, it is [0.481, 0.921].

5. **Did it reproduce?**
   - **Direction: yes** (< 1).
   - **Prespecified criterion: yes** (CI excludes 1).
   - **Magnitude: descriptively compatible.** The CI contains 0.64, and the ratio of estimates is 1.04. The interval is wide, so the size is not pinned down and equivalence is not shown.
   - The raw batting rate again does not decline (4.54% → 4.62%). The *relative* role contrast holds raw (0.76) and adjusted (0.67).

6. **Major limitations.**
   - The within-role batting decline is model-dependent.
   - The estimand is a conditional odds-ratio ratio, not separate 21% / 40% declines.
   - History feasibility and positivity are not fully resolved.
   - Proxy eligibility rules.
   - Game-only clustering.
   - H1 is still failed.
   - The results are associations: no causal or optimal-strategy claims are supported.

7. **Is it defensible for an STC 220 poster?** **Yes, if framed narrowly.**
   - Say: "In a prespecified, one-time test on 483 held-out games, fielding teams' challenge rates fell relatively more than batting teams' when down to their last challenge (OR ratio 0.67, 95% CI 0.50–0.88)."
   - Show the raw rates next to it, so the batting-rate rise is visible.
   - Call development "exploratory" and the holdout "within-season validation".
   - Avoid causal or strategy language and any claim of an exact effect size.

## Verdict: **CONDITIONAL PASS**

*Some support exists, but uncertainty or methodological issues require qualifications.*

- **The validation itself was executed with integrity.** The freeze was genuine, the holdout was reproduced exactly and independently, the criterion was met, and I found no protocol violations.
- **It falls short of PASS for three reasons:**
  - The magnitude is imprecise.
  - The batting-side "conservation" remains model-dependent: the raw batting rate does not fall, in either sample.
  - The freeze was self-sealed, on a within-season split that was not fully unseen.
- **What this means for wording.** The supported claim is the relative fielding-vs-batting contrast. It is not "both sides conserve" and not a confirmed effect size.
