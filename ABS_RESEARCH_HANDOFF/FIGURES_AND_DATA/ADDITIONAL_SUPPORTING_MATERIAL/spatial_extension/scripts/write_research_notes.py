"""Readable audit, numerical findings, literature comparison and decision."""
from common import *

def main():
 audit='''PRIOR-ANALYSIS AUDIT

Directly asked before, in a coarse form:
analysis/abs_inventory_discovery_2026_12_01/analyze.py, line 25, models actual request outcomes within reconstructed wrong-call and correct-call subsets, comparing one with two remaining. These are genuine opportunity-denominator comparisons, not merely location adjustment. The archived challenge_models.csv provides those estimates. followup.py, line 30, also models requests within three inches of the boundary and outside a 0.5-inch ambiguity buffer.

Those prior estimates already suggested different absolute availability associations in broad geometric subsets. We cannot describe the entire location-choice hypothesis as new to our project or treat this follow-up as independent confirmation.

The old availability weighting model controlled for location to balance one/two populations. That alone did not estimate request probability by location. The ABS boundary and score/phase tables examined other questions; location-retention profiles described selection, not the location-by-availability request surface. A distribution of challenged pitches alone has the wrong denominator for the present question.

What was not found in the audited code: the requested stance-normalized two-dimensional eligible-opportunity probability maps, continuous signed-distance request curves with explicit availability interactions, common-within-region standardization, and this prechosen catcher-versus-peer denominator analysis. This is a focused extension of known related analyses, not an exhaustive claim about every prior research idea or publication.

The new specification was written down before inspecting its new outputs. Prior findings and many related exploratory results were already known; protocol.txt is a frozen analysis declaration, not preregistration. No threshold, window or catcher was substituted after the results.
'''
 (OUT/'prior_analysis_audit.txt').write_text(audit)
 lit='''CLOSEST LITERATURE AND ORIGINALITY
Sources inspected December 7, 2026. Preprints and public analyses are identified as such.

1. Lee, Han, Lee and Ko (2026), When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review. Preprint. Sections 6.2-6.3, Figure 9.
https://arxiv.org/html/2609.25525v1#S6
Already establishes opportunity-denominator challenge curves by geometric margin, and remaining-inventory comparisons by predicted overturn probability. It therefore substantially anticipates our broad question. Its geometric construction, samples and prediction axes differ; our figures are not an exact replication. The direct spatial surface and retention audit are specific additions, not first discovery of scarcity-conditioned challenge behavior.

2. Pipping-Gamón, Sissman, Dodson and Wyner (2026), Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System. Preprint. Section 3, section 5.2, Appendix A.4.
https://arxiv.org/html/2610.39452v1
Already models the future option value of preserving challenges and estimates decisions with margin, count, remaining challenges and context. Our observed-data contrasts do not identify optimal policy, sensory accuracy, or causal scarcity responses. Our rounded reconstruction is related to its geometry; using it is not a new method.

3. MLB, ABS Metrics Documentation; ABS dashboard/leaderboard announcement.
https://baseballsavant.mlb.com/abs-metrics-documentation
https://baseballsavant.mlb.com/changelog/2026-02-26-abs-challenge-dashboard-leaderboard
Defines opportunity-based metrics; expected challenge inputs include location, allowance and context. Public selected-challenge location plots should not be confused with our eligible-opportunity probability surfaces. These sources do not certify that every outage or exceptional legal condition is observed in our cached cohort.

4. Pascal Institute (2026), ABS Challenge-Decision Methodology, appendix to The Challenge Threshold: What Makes a Hitter Ask ABS? Public analysis; not established here as peer reviewed.
https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/
Combines hitter geometry, count, inventory and context in challenge models, including context-by-inventory terms. Its reconstructed-incorrect-call population differs from all eligible adverse calls here. The presence of inventory as a predictor does not by itself duplicate the specific continuous interaction and event-retention audit, but it limits broad novelty claims.

Verdict: not original as a general question. A transparent, reproducible descriptive extension can still support the project's event-coverage contribution. No exact public duplicate of the particular fine-cell event-loss audit was identified in this focused review; publication priority is not proved by an unsuccessful search.
'''
 (OUT/'literature_comparison.txt').write_text(lit)
 lines=['EXPLORATORY SPATIAL REQUEST ANALYSIS','',
 'Question: Does the one-versus-two remaining-challenge association with request probability vary with reconstructed pitch location?',
 'Estimand: within each role and fixed region/window/cell, one-minus-two request probability, standardized over the SAME pooled empirical opportunity covariates in that region. Only availability changes in model predictions; coordinates and physical distance stay consistent. This differs from the earlier overlap-weighted target.',
 'Data: 58,503 batting called strikes (2,604 requests) and 129,786 defensive called balls (3,103 requests), from 1,339 previously explored regulation games. No reserved outcomes, independent validation or causal identification.',
 '', 'RAW AND PRIMARY ADJUSTED REGION RESULTS', 'All probabilities and differences below are percentages/percentage points. Brackets are pointwise 95% working clustered intervals, conditional on the fixed preprocessing, penalty, support and research choices.']
 for role in ROLES:
  raw=pd.read_csv(R/f'raw_rates_{role}.csv');rd=pd.read_csv(R/f'raw_differences_{role}.csv');a=pd.read_csv(R/f'adjusted_rates_{role}.csv');d=pd.read_csv(R/f'adjusted_differences_{role}.csv')
  lines+=['',role]
  for i,name in enumerate(REGIONS):
   key=f'region_{i}';rr=raw[raw.key.eq(key)].set_index('bank');aa=a[a.spec.eq('primary')&a.key.eq(key)].set_index('bank');x=d[d.spec.eq('primary')&d.key.eq(key)].iloc[0];u=rd[rd.key.eq(key)].iloc[0]
   lines.append(f'{name}: one {int(rr.loc[1,"requests"])}/{int(rr.loc[1,"n"]):,}, two {int(rr.loc[2,"requests"])}/{int(rr.loc[2,"n"]):,}. Raw one/two {100*rr.loc[1,"estimate"]:.2f}%/{100*rr.loc[2,"estimate"]:.2f}%, difference {100*u.estimate:+.2f} [{100*u.ci_low:+.2f},{100*u.ci_high:+.2f}] pp. Adjusted one/two {100*aa.loc[1,"estimate"]:.2f}%/{100*aa.loc[2,"estimate"]:.2f}%, difference {100*x.estimate:+.2f} [{100*x.ci_low:+.2f},{100*x.ci_high:+.2f}] pp.')
  f=pd.read_csv(R/f'focal_contrasts_{role}.csv')
  lines+=['','Primary focal and all declared model sensitivities:']
  for _,x in f[f.contrast.eq('clear_minus_borderline')].iterrows():lines.append(f'{x.spec}: (M>1 difference) minus (borderline difference) = {100*x.estimate:+.2f} [{100*x.ci_low:+.2f},{100*x.ci_high:+.2f}] pp.')
  x=f[f.spec.eq('primary')&f.contrast.eq('location_logodds_clear_minus_borderline')].iloc[0]
  lines.append(f'Primary location-only log-odds contrast: {x.estimate:+.3f} [{x.ci_low:+.3f},{x.ci_high:+.3f}]. This removes the probability-link explanation but is imprecise; it does not establish a directional change in the clear-versus-borderline relative gradient.')
  joint=pd.read_csv(R/f'interaction_diagnostics_{role}.csv');x=joint[joint.spec.eq('primary')].iloc[0]
  lines.append(f'Primary working joint availability-by-location diagnostic: chi-square {x.working_wald:.2f}, {int(x.df)} df, p={x.p_value:.5g}; full sensitivity diagnostics are published. This tests a broader margin/edge coefficient block with game clustering and fixed ridge penalty. Some conditional shape/sector variation is compatible with these diagnostics; it is incorrect to claim all location interactions are absent. No project-selection rule is based on this p-value.')
 x=pd.read_csv(R/'cross_role_comparison.csv').iloc[0];lines+=['',f'Defense-minus-batting focal contrast, aligned cluster covariance: {100*x.estimate:+.2f} [{100*x.ci_low:+.2f},{100*x.ci_high:+.2f}] pp. Each role has its own opportunity target; this is not a causal comparison of roles.',
 '', 'INTERPRETATION AND PRECISION',
 'The adjusted absolute request gap is larger on more clearly overturn-favoring pitches, not concentrated only on borderline pitches. However, a larger probability gap where baseline requests are common can occur even without an availability-by-location term. The additive comparator reproduces much of the defensive pattern. Its existence prevents interpreting the probability contrast alone as a newly discovered location preference or a stricter private-confidence threshold.',
 'The two-percentage-point planning yardstick was stated before these outputs; it is not a run-value or optimal-policy threshold. Broad adjusted probability contrasts exceed it, but the direct log-odds specificity intervals cross zero and do not establish a precise practical null. Private confidence and prior failures are not identified. Raw batting rates and adjusted rates differ materially, showing target/context sensitivity.',
 '', 'MODEL FITNESS AND SUPPORT']
 cv=pd.read_csv(R/'cv_aggregate.csv')
 for role in ROLES:
  x=cv[cv.role.eq(role)].set_index('spec');lines.append(f'{role}: internal game-fold log loss additive {x.loc["additive","logloss"]:.6f}, primary {x.loc["primary","logloss"]:.6f}; Brier additive {x.loc["additive","brier"]:.6f}, primary {x.loc["primary","brier"]:.6f}. No improvement from the extra location interactions on these aggregate checks. Region-by-state calibration is published in cv_calibration_{role}.csv; fit scores alone do not validate a contrast.')
 lines+=['All fitted and fold models satisfy the stated post-Newton gradient criterion; the initial L-BFGS iteration flag may be false even when the polished fit converges. There are many ridge participant indicators and rare local requests; confidence intervals exclude shrinkage bias and preprocessing uncertainty. Internal folds use previously explored games, not fresh chronological validation.',
 'Spatial display requirements are at least 20 calls from five distinct games at EACH availability, without filtering on outcomes. The fixed grid covers nearly all batting calls but only about half of defensive calls, whose many far-outside balls are uninformative on this map. Supported maps retain 98.7%/50.4% of all batting/defensive opportunities, 91.4%/85.4% of requests, and 82.8%/74.9% of official successes. Models and region totals still use the entire cohorts. All cell counts, unsupported rows and coverage are published. Blank gray is not zero risk; raw zero-event cells have unavailable cluster intervals.',
 '', 'CATCHER CASE',
 'Hunter Feduccia was fixed because of the existing actual-pitch illustration. There are 1,975 eligible opportunities while he receives: 511 with one and 1,464 with two; 8 and 35 catcher requests respectively. One additional two-remaining request was pitcher-initiated and is excluded from the catcher outcome. His M>1 stratum has only 4 opportunities with one remaining (1 request) and 24 with two (12 requests). The raw difference is -25.0 pp with game-clustered 95% CI [-79.3,+29.3]. It is too imprecise to characterize an individual availability response. No other catcher was substituted. Other catchers exclude him, have all opportunity denominators, and are unadjusted descriptive peers, not matched controls.',
 '', 'CONNECTION TO THE COVERAGE FINDING',
 'The old defensive restriction retains 2,394/9,761 borderline opportunities and 358/2,098 M>1 opportunities. The latter high-request group contains 962 official successes but retains only 115; the borderline group contains 837 successes but retains 83. These sums reconcile to 198/1,799 total successes retained. This explains why retaining most low-request called balls can coexist with losing most corrections. It is a composition/support mechanism, not proof that scarcity changes an individual decision.',
 'Applying the old mask to the fixed full NEW request model also changes its pooled-target request difference (see strict_minus_full in focal_contrasts). That diagnostic uses a new request outcome and target; it must not be substituted for the old overlap-target correction-yield bridge.',
 '', 'ASSUMPTIONS AND LIMITATIONS',
 'Correct source joins/original-call reconstruction and pre-review inventory; reasonable tracked ordinary-call eligibility proxy; consistent but imperfect reconstructed geometry; useful request-model specification with sufficient local support; working cluster dependence; fixed masks/penalty/history. Availability is endogenous to earlier failed requests, and changing it while holding history fixed is a model contrast, not an intervention. Umpire, private confidence, reporting/measurement error and game dynamics remain. No outcomes from the 483 reserved games were read.',
 '', 'FILES',
 'protocol.txt/json: analysis declaration. prior_analysis_audit.txt and literature_comparison.txt: limits on novelty. results/: all raw/adjusted rates, contrasts, counts, coefficients, fit/CV checks, retention and case. figures/: four exhibits in PDF, SVG and PNG. scripts/: preparation, fixed fitting, analysis and deterministic output builders.']
 (OUT/'results_and_interpretation.txt').write_text('\n'.join(lines)+'\n')
 (OUT/'decision.txt').write_text('''DECISION: CONDITIONAL GO AS SUPPORT; NO-GO AS A CLAIM OF A NEW CENTRAL DISCOVERY

The spatial extension provides a direct opportunity-denominator view and a useful explanation of the event-coverage problem. It answers more than simply putting location into a weighting model. Broad absolute availability gaps are larger among more clearly overturn-favoring pitches, and are larger for defense. These patterns are descriptive and model-dependent.

It does not establish a new causal scarcity response, an optimal threshold, or a precise individual catcher result. Much of the absolute-risk shape occurs in the additive comparator; the clear-versus-borderline location-only log-odds contrasts remain uncertain. Joint working diagnostics do suggest some shape/edge heterogeneity, but extra interactions do not improve aggregate internal fold scores. All specifications and unfavorable checks are included.

Originality is limited: our own earlier correct/missed-call request comparisons partially answered the question, Lee et al. directly connect geometric margin and remaining inventory to request behavior, and other existing ABS work models location plus allowance. Do not sell this as the first investigation of where players challenge with one left.

For the final presentation, the verified event-level coverage audit remains the clearer distinct contribution. The spatial curves are defensible supporting material or an oral-defense aid, with explicit target and geometry caveats; they do not justify replacing the central story. No poster was redesigned. No independent validation is claimed, and all 483 reserved games remain closed.
''')
 print('Wrote audit, literature, complete numerical interpretation and decision.')

if __name__=='__main__':main()
