from pathlib import Path
import json,pandas as pd
OUT=Path(__file__).resolve().parents[1]
D=json.loads((OUT/'results/chart_data.json').read_text())
def main():
 baseline=pd.DataFrame(D['baseline']);raw=pd.DataFrame(D['raw']);bridge=pd.DataFrame(D['bridge']).query('outcome in ["yield_difference","yield_ratio"]')
 desc={'1':'Strict: fine location bands, exact inning/count/hand, score bands; ≥5 pitches/group',
       '2':'Same as strict; minimum 3 pitches/group','3':'Same as strict; minimum 10 pitches/group',
       '4':'Wider location bands; minimum 3 pitches/group','5':'Wider location bands; minimum 5 pitches/group','6':'Wider location bands; minimum 10 pitches/group',
       '7':'Innings grouped 1–3, 4–6, 7–9; fine location; minimum 5','8':'Score bands combined; fine location; minimum 5',
       '9':'Wider location bands and grouped innings; minimum 5','A':'Combine all innings for support; other requirements unchanged',
       'B':'Combine ball-strike counts for support; other requirements unchanged','C':'Combine all pitch-location bands for support; other requirements unchanged'}
 points=pd.DataFrame(D['scatter']);points['description']=points.label.map(desc)
 points.to_csv(OUT/'results/complete_sensitivity_key.csv',index=False)
 baseline.to_csv(OUT/'results/behavior_means_and_changes.csv',index=False)
 counts=pd.DataFrame(D['counts']);counts.to_csv(OUT/'results/count_denominators.csv',index=False)
 text=f'''# Supporting methods, uncertainty and complete results

This is a design revision of the completed exploratory ABS study, not new research. No new statistical model or hypothesis test was run. The poster's figures use the exact previously verified point estimates and uncertainty. Earlier poster versions and all 483 protected games remain unchanged.

## Population and definitions

The observational unit is one eligible tracked ordinary called pitch in regulation, with one or two challenges remaining, in 1,339 exploration games from 2026. There are 58,503 batting and 129,786 defensive opportunities. Batting uses original called strikes; defense uses original called balls. Review logs recover the original call where Statcast reflects the final ruling. Requests and successful corrections use opportunity denominators; conditional success uses requested reviews. Success means official overturn, not every umpire error. Eligibility and zone geometry are reconstructed proxies, including a conservative position-player pitching exclusion; per-pitch technical outages are not fully authenticated.

Availability is recorded before applying the current review result. One remaining challenge implies one prior failed request; two implies none. This history makes availability endogenous. Adjustment and comparisons of measured situations do not identify a causal scarcity effect, optimal strategy, runs gained, or player judgment at identical information. This cohort was previously explored; no result here is independent validation.

## Weighting and support

Overlap weights use the frozen C=1 ridge propensity model for one versus two remaining challenges. A pitch receives the fitted probability of being in the other group. The design includes game context, count/handedness, location splines and signed margin, pitch type/speed, workload and player/team identities. It provides approximate measured balance, not causal exchangeability or guaranteed exact balance. Full methods and prior audits are copied unchanged under `sources/`. The balance diagnostic takes the largest absolute difference between one- and two-challenge feature means, divided by each feature’s fixed full-cohort pooled within-group standard deviation. The same denominator is used before and after weighting, over the same nonconstant model features. Full-cohort defense changes from 0.663993 unweighted to 0.015646 weighted; these maxima can occur on different features and do not measure omitted-confounder balance.

The strict reference cells use exact inning, ball-strike count and batter handedness; score bands below −2, within ±2, above +2; signed-location-margin cutpoints −3, −1, −0.5, 0, 0.5, 1, 3 inches. Each group needs at least five opportunities from at least three distinct games at EACH challenge level. These are opportunity-derived criteria, applied identically to pitches, requests and successes. They are not success-count thresholds. All individual relaxations preserve the original fitted weighting function; combining pitch-location groups does not remove pitch location from the model.

The rare geometric region contains 5,657/129,786 (4.36%) defensive opportunities. It occupies 1,416 populated fine cells, of which only 40 meet the reference requirements. Its opportunity retention is 847/5,657 (14.97%), while original-call-favoring opportunities retain 114,061/124,129 (91.89%). Every observed defensive correction is in the former region. These reconstructed labels are not official verdicts on unreviewed calls. The old raw-data audit independently checked joins, duplicates, pre-pitch counts, availability timing and the support mask; the existing count anomaly was disclosed rather than repaired for a dramatic result.

## Observed counts versus adjusted rates

Observed retention is exact sample arithmetic: pitches 114,908/129,786 = 88.5%; requests 797/3,103 = 25.7%; successes 198/1,799 = 11.0%. Combining location bands keeps 1,764/1,799 = 98.1%. The main three-bar chart displays retained/original counts alongside retention percentages. Retention percentages are different from challenge success rates.

Raw observed counts/rates:

{raw[['role','inventory','opportunities','requests','overturns','request_per1000','success_per100','yield_per1000']].to_markdown(index=False,floatfmt='.3f')}

Adjusted means AND one-minus-two contrasts (95% conditional working intervals):

{baseline[['role','outcome','estimate','ci_low','ci_high']].to_markdown(index=False,floatfmt='.3f')}

Request/correction means and changes are per 1,000 opportunities. Success means are percentages of weighted requests; success changes are percentage points. All twelve marginal intervals appear in the behavior graphs, explicitly labeled as marginal. The six one-minus-two difference intervals are retained here; overlapping marginal intervals are not tests of those differences. Batting success remains uncertain. These are adjusted associations, not raw population rates.

Using the SAME opportunity weights, correction rate = request frequency × selected success fraction exactly. Separate standardization targets would generally break that identity. The poster does not interpret the identity as a causal pathway.

## Before/after comparison

The original fitted function remains fixed; only the included pitches change. The correction difference moves from −5.4099 to −0.4398 per 1,000 opportunities. The paired change is +4.9701 [3.6620, 6.2781]. The poster rounds the 91.87% reduction in point-estimate magnitude to 92%; it is not a reduction in bias or a gain in accuracy. The restricted interval includes zero but does not establish equivalence. Events become much rarer: the adjusted two-challenge rate is 16.32 before versus 2.16 after. Relative rates are less changed and less precisely estimated.

{bridge[['method','outcome','estimate','ci_low','ci_high']].to_markdown(index=False,floatfmt='.3f')}

Refitted overlap weights on restricted rows give −0.6323 [−1.1822, −0.0824]; harmonic cell weights give −0.6882 [−1.2433, −0.1331]. These secondary choices remain in the supporting record rather than occupying another main chart.

## All sensitivity specifications

All twelve points below plus the before-restriction full reference are plotted. The strict and location-combined cases are emphasized; secondary original rules retain their points and CIs without numeric labels. Every rule requires at least three games per group. Wider location bands merge adjacent half-inch bands while retaining the sign boundary; grouped innings are 1–3, 4–6 and 7–9. The three added individual relaxations are previously calculated estimates from the same fitted function and interval method. These specifications share data and are not independent experiments.

{points[['label','description','retention_pct','estimate','ci_low','ci_high']].to_markdown(index=False,floatfmt='.3f')}

## Full count denominators

The heatmaps have the same 0–100% color scale and one percentage per cell. At 0–0, 181/482 = 37.6% of successes are retained. The 0–0 share among all successes is 482/1,799 = 26.8%; among retained successes it is 181/198 = 91.4%. These fractions have different denominators. This is composition, not success at that count. Nine counts retain no successes because no opportunities whose estimated geometry favors an overturn survive there. Sample zero retention does not imply zero population success probability.

{counts[['balls','strikes','n','retained_n','corrections','retained_corrections','opportunity_pct','correction_pct']].to_markdown(index=False,floatfmt='.3f')}

## Confidence intervals and dependence

Analytic influences include original fitted-propensity and empirical weighted-mean variation. The saved analysis uses maximum marginal variance across game, actor, pitcher, batter, team and specified crossed game/player/team candidates, with t(29). Grouping, preprocessing, penalty choice and prior research selection remain outside coverage. This is not a guarantee of conservative coverage for arbitrary dependence; the nine-rule intervals are not simultaneous bands. Paired changes preserve covariance between the before/after estimates. No CI endpoints are added to obtain a change interval. No new bootstrap or refitting is claimed.

## Contribution and practical interpretation

Conservation is prior art: [Lee et al., §6.3.3](https://arxiv.org/html/2609.25525v1). The scarcity/value trade-off is developed by [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452). [Li et al.](https://arxiv.org/html/1404.1785v3) establishes the weighting/target-population framework. Our contribution is a measured ABS case explaining disproportionate event loss, count composition and a fixed-fit population bridge; publication priority is not established. A baseball analytics department should inspect event support alongside pitch support before generalizing an adjusted scarcity comparison. No policy improvement or causal effect is inferred.

The prior observed-location diagnostic had broad overlap and did not explain the local support failure as directly as the restriction and count charts. It remains preserved; an extra strike-zone image was omitted from this poster to avoid clutter and a weak visual explanation.

The final submission preserves the foundation’s three-column, six-section layout. No section frames, cards or drawn alignment grid are used. All explanatory text is black, with navy/dark orange for data and restrained emphasis. Only secondary graphical marks are gray. The [Princeton poster guide](https://libguides.princeton.edu/posters) was consulted for logical flow, contrast and distance readability. Visual reviews simulate the requested audiences; they are not human-comprehension experiments.
'''
 (OUT/'supporting_notes.md').write_text(text)
 print('Wrote supporting methods, every estimate/CI, complete sensitivity key and count denominators.')
if __name__=='__main__':main()
