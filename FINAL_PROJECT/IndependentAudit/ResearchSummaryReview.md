# Final review of `ChallengeSides/ResearchSummary/`

**Reviewed:** December 8, 2026, after Codex finished. Read-only: no models refit, no figures changed, no new analysis, and no poster.

**Integrity:** the 29 files were hashed at the start of the review (`IndependentAudit/ResearchSummary_snapshot_sha256.txt`) and were unchanged at the end.

## Verdict

**No corrections are required. The consolidated research package is ready for poster preparation.**

## Checks

| # | Requirement | Result | How it was checked |
|---|---|---|---|
| 1 | Headline numbers agree with the audited analyses | ✅ | See the agreement list below the table. |
| 2 | Figures accurately represent their sources | ✅ | All 12 PNG/SVG files are byte-identical to the corrected sources (`cmp`). Each of the six was viewed. Plotted values match `DATA/figure_values.csv` and the audited results. |
| 3 | Raw and adjusted batting are clearly distinguished | ✅ | `FINDINGS_AND_TAKEAWAYS.md` §C (separate raw and adjusted rows) and §D (ladder and decomposition); `STATISTICAL_METHODS_REPORT.md` §§3, 6; Figures 1, 2 and 5. The holdout's raw batting rise is also reported (methods §13). |
| 4 | Smoother H1, p = 0.144, disclosed | ✅ | `START_HERE.md`, FINDINGS §E and §I item 4, methods §9 and §11. The post-audit intervals are explicitly "not a retroactive H1." |
| 5 | Holdout described accurately | ✅ | Called a frozen, single-use, reserved, same-season split. The freeze is described as self-sealed, not externally registered, and the prior aggregate exposure and recurring teams and players are noted (START_HERE, FINDINGS §E, methods §§1, 13). The audit verdict is given as "conditional pass." The post hoc multiway interval [0.481, 0.921] and the nonconvergent separate-design check are labeled as sensitivities. |
| 6 | Statistical methods explained correctly | ✅ | Methods §4 (logit, exp(γ) as the OR ratio, the six unpenalized columns, ridge on summed loss), §5 (standardization, delta method, noncollapsibility explaining 0.643 vs. 0.758), §7 (influence sandwich, inclusion–exclusion, max-SE envelope with t29), §13 (game-only t(G−1) frozen rule), §11 (wild-score Monte Carlo floor; not deterministic bounds). The game+catcher SE 0.1016 matches the CI width of 0.643 [0.523, 0.792]. |
| 7 | Literature contribution not overstated | ✅ | FINDINGS §F says "The contribution is narrow" and disclaims priority. Re-checked online today: the Pascal Institute name and its "inventory … interval crosses zero" claim are verbatim. The Lee et al. §6 description (role-separate curves, modest pooled inventory differences, no role × inventory test) is consistent with the paper. |
| 8 | No limitation dropped during consolidation | ✅ | History feasibility (~65% never-reviewed), eligibility proxy and outages, model and variance dependence, exploratory selection, Bayesian same-data analysis, imprecise holdout magnitude, causal and strategy disclaimers, and the parts the auditor did not rerun all appear (FINDINGS §H; methods §14). |
| 9 | No old or audit-failed figures | ✅ | Figure 6 is the corrected version ("crossed procedure adds variability; team clustering alone changes little"). Figure 3 is the holdout comparison. The pre-audit and incorrect Figure 6 versions are absent. |
| 10 | Complete, readable, poster-suitable | ✅ | START_HERE, findings, methods and a data dictionary; 4 result tables with source paths and hashes; PNG and SVG for every figure. Rounded values in the prose match the full-precision CSVs. |

### Agreement on headline numbers (check 1)

- **Raw rates, development:** 4.409/4.557, 2.549/1.999.
- **Raw rates, holdout:** 4.545/4.620, 2.617/2.045.
- **Adjusted rates:** 4.787/3.770, 2.756/1.645.
- **Historical OR ratio:** 0.643458 [0.522724, 0.792078].
- **Matched development:** 0.639626 [0.537613, 0.760995].
- **Holdout:** 0.665698 [0.501669, 0.883360], p = 0.00490. Reproduced in `HoldoutReview`.
- **240-call sensitivity:** 0.6396.
- **Bayesian:** 0.622 (auditor 0.624).
- **Smoother:** 0.823; two-way [0.702, 0.966] (auditor [0.704, 0.963]).
- **Re-derived from the cache today:**
  - inning-standardized batting rates 4.7657% vs. 3.6975%;
  - 7 of 9 innings lower with one left;
  - mean inning 6.188 vs. 4.109.
- **Freeze hash:** `ec01d954…` matches `FREEZE.sha256`.

## Optional suggestions for poster wording (not errors)

1. **Lee et al. §6 (`FINDINGS_AND_TAKEAWAYS.md` §F).** Today's fetch confirmed §6 only through a summarized portion of the page. Before quoting specific phrases or figure numbers on the poster, re-read §6 of the PDF.
2. **Poster figures.** Figures 1 and 3 carry the core message.
   - Figure 1 uses the historical cohort (188,289) and Figure 3 uses the matched comparator (188,046). Label each figure's sample if both appear, as `START_HERE.md` already notes.
   - Figures 4–6 are dense and better as handout or backup material.
3. **Headline wording.** Lead with the relative contrast: fielding's one-vs-two odds ratio is lower than batting's (holdout 0.67, 95% CI 0.50–0.88). Do not say "both sides conserve" without the raw-rate qualifier.
