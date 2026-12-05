from common import *

def md(x):return x.to_markdown(index=False,floatfmt='.6g')
def main():
 a=json.loads((OUT/'logs/audit.json').read_text());q=pd.read_pickle(OUT/'results/analysis.pkl.gz');r=pd.read_csv(OUT/'results/association_results.csv');m=pd.read_csv(OUT/'results/predictive_metrics.csv');g=pd.read_csv(OUT/'results/predictive_gains.csv');gate=json.loads((OUT/'logs/design_gate.json').read_text());cal=json.loads((OUT/'logs/calibration_coverage.json').read_text());samp=pd.read_csv(OUT/'results/sample_counts.csv');forecast=pd.read_csv(OUT/'results/family_forecast_diagnostics.csv')
 primary=r[(r.specification=='primary_raw')&(r.outcome=='whiff')&(r.term=='surprise_x_miss10')].iloc[0];delta=-primary.estimate*100;lo=-primary.ci_high*100;hi=-primary.ci_low*100
 surprise_coef=r[(r.specification=='primary_raw')&(r.outcome=='whiff')&(r.term=='surprise')].estimate.iloc[0];slope5=(surprise_coef-.5*primary.estimate)*100;slope15=(surprise_coef+.5*primary.estimate)*100
 contrasts=r[r.term.eq('surprise_x_miss10')].copy();contrasts['near_minus_far_pp']=-100*contrasts.estimate;contrasts['low_pp']=-100*contrasts.ci_high;contrasts['high_pp']=-100*contrasts.ci_low;save('interaction_contrasts.csv',contrasts[['specification','outcome','near_minus_far_pp','low_pp','high_pp','n','games','pitchers']])
 gain=g[(g.target=='raw')&(g.before=='D_additive')&(g.after=='D')&(g.loss=='logloss')].iloc[0];brier=g[(g.target=='raw')&(g.before=='D_additive')&(g.after=='D')&(g.loss=='brier')].iloc[0]
 feeds=sum(p.stat().st_size for p in (OUT/'sources').glob('feed_*.json'))
 bbe=q[q.description.eq('hit_into_play')];contact=dict(in_play=len(bbe),observed_exit_velocity=int(bbe.launch_speed.notna().sum()),observed_exit_velocity_and_angle=int(bbe[['launch_speed','launch_angle']].notna().all(axis=1).sum()),contact_quality_models_fit=0)
 dump('logs/contact_sample.json',contact)
 audit=f'''# Data audit

**Feasibility passed for a bounded exploratory test, not a season-representative study.** No new season-sized OpenCommand files were downloaded. The existing 8 MiB target prefix and 12 MiB PBP prefix were reused read-only. New acquisition was small source/availability metadata plus eight 2025 MLB game feeds ({feeds:,} bytes) for independent identifier validation. No 2026 pitch data or protected-game outcomes were fetched.

## Availability and pitch identifiers

Hugging Face currently lists pitch-level `targets.csv.gz` for 2024, 2025 and 2026, separately from aggregate `command_scores.csv`. The 2025 target file is 62,192,850 compressed bytes; PBP is 107,139,596 bytes. `availability_*.csv` records each season's inventory. The full multi-gigabyte object-detection tree was not downloaded.

OpenCommand keys are `(game_pk, play_id)`. Our local Statcast cache lacks play UUIDs, so the initial bridge uses game, pitcher, batter, pitch type and plate x/z rounded to .01 ft, dropping ambiguous keys. We then independently check UUID-linked public feeds, plate-appearance identity and continuous tracking. No outcome label is used to choose a join.

{md(pd.read_csv(OUT/'results/coverage_flow.csv'))}

The unique coordinate join retains {a['join_per_shared_uuid']*100:.2f}% of shared UUID rows, with {a['duplicate_source_rows']} ambiguous source rows and {a['duplicate_local_rows']} ambiguous local rows removed. This denominator is **shared target/PBP UUID rows**, not every MLB pitch. Among {a['id_validation_rows']:,} joined rows across eight date-spread games, every UUID is found, every plate appearance agrees, and every UUID-linked plate location agrees. {a['pitch_number_offsets_due_to_timer']} pitch numbers differ because the API excludes automatic timer awards from delivered-pitch numbering while local Statcast counts them. Both affected plate appearances contain the corresponding timer violation. We preserve local pitch keys and never force API pitch numbers onto them. Full numeric trajectory agreement is reported in `coordinate_validation.csv`.

## Coverage and target quality

The bounded source sample covers September 6–28, 2025, {a['games']} games. The eight validation games span that prefix; they do not make the September prefix representative of a season. Prefixes truncate different files at different rows, so apparent missingness combines truncation, source coverage, plausibility filtering and join loss. Date/park/type/description profiles and target-availability versus swing/whiff rates are saved. Missingness is not certified independent of outcomes.

Usable glove estimates total {a['usable']:,}; the missing/implausible raw-target fraction among matched rows is {a['raw_target_missing_fraction']*100:.2f}%. Median actual-to-raw-glove distance is {a['median_raw_miss']:.2f} inches, versus {a['median_exported_inferred_miss']:.2f} for exported calibrated targets. The smaller latter distance is not independent evidence of better intentions measurement.

`status`, `plausible`, selected frame and release timing are available; the target export does not provide a calibrated per-pitch uncertainty interval or human intent label. The plausibility filter and successful geometric reconstruction are not proof of correct glove detection. The projection assumes glove depth and reconstructs cameras from broadcast/tracking data. Camera estimation uses retrospective game information; raw glove estimates therefore avoid season target calibration but are not certified real-time features. Catcher setup may differ from private intention or reflect decoys, movement plans and targeting conventions.

## Leakage audit and analysis gate

The inspected inference script calls `infer_targets(a,a)`: exported pitcher/type calibrations use both current and future actual pitch locations. Those exports are excluded from primary predictive inputs. The raw glove estimate is selected in a pre-release window and has no season-level target offset fit. Our separate calibrated sensitivity fits the released estimator only on dates before September 15. Its evaluation subset loses {cal['primary_n']-cal['calibrated_n']:,} rows with unsupported frozen pitcher/type calibration, so an aligned raw-target association is also reported.

{md(samp)}

After target, delivered-pitch and tracking eligibility, **{len(q):,} pitches** remain. The outcome-free design calculation gives a reference 80%-power minimum detectable near/far slope difference of {gate['reference_mde80_pp']:.2f} percentage points under independent Bernoulli(.1) errors, or {gate['reference_mde80_deff2_pp']:.2f} points assuming design effect 2. This supports testing moderate interactions within the current sample. It does not guarantee precision or justify downloading a whole season, and is not an equivalence test.

The daily past-only family predictor has the following diagnostics. These evaluate statistical family prediction, not batter perception:

{md(forecast)}

All 483 reserved games are excluded by explicit identifier checks; SQL selects only 2025 regular-season pitches. The original 19,537-swings pilot had later-date, previous-pitch and swing-only restrictions. The new all-pitch denominator is intentionally different. Contact-quality coverage is {contact['in_play']:,} balls put in play, with {contact['observed_exit_velocity']:,} exit velocities; no contact-quality effect was fitted or claimed.

Sources: [OpenCommand data](https://huggingface.co/datasets/tomdoyo/open-command), [source code](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py). Credit Tom Kim/OpenCommand; source target data are CC BY-NC-SA 4.0. Source hashes and the original-cache manifest are saved.
'''
 write('data_audit.md',audit)
 results=f'''# Models and results

All results are exploratory. Specifications and the decision rule were saved before interaction effects. There was no pitch-type search, tuning sweep or season expansion. Exact estimands and uncertainty assumptions are in `research_question.md`.

## Primary result

The surprise × miss coefficient is **{primary.estimate:.6f} per nat per 10 inches** (95% working clustered interval [{primary.ci_low:.6f}, {primary.ci_high:.6f}]). Equivalently, the +1-nat surprise slope is **{delta:.3f} percentage points stronger at 5 inches than 15 inches**, interval **[{lo:.3f}, {hi:.3f}]**, among {int(primary.n):,} eligible pitches in {int(primary.games)} games and {int(primary.pitchers)} pitchers.

This is below the operational 1-point magnitude threshold. The interval includes both zero and an approximately 1-point difference; it does not prove the true interaction negligible. It does not justify a causal claim that command unlocks surprise. The fitted +1-nat surprise slopes are {slope5:.3f} percentage points at 5 inches and {slope15:.3f} points at 15 inches. Both point estimates are negative; the modest positive near-minus-far contrast does not establish an advantage from unexpected pitches. Uncertainty for the primary slope contrast is reported above.

## Secondary outcomes and measurement/pitcher sensitivity

{md(contrasts[['specification','outcome','near_minus_far_pp','low_pp','high_pp','n']])}

Swing probability is a separate behavioral endpoint. Whiff conditional on swinging is a selected-sample association. Neither can replace the all-pitch primary endpoint because its interval is more favorable. The training-only calibrated association is nominally nonzero, but changes measurement and excludes unsupported cells; the aligned raw-target row distinguishes this from sample selection. Its interval and predictive performance are reported without promoting it to a new primary result.

The 2- and 4-inch noise checks do not correct error or validate intent; they perturb the observed proxy. Signed horizontal/vertical coefficients are in `association_results.csv`, with both axes reported. The three pitcher exclusions are exact refits selected by absolute full-model cluster influence; all three results are shown. They are influence diagnostics, not independent replications.

## Chronological effectiveness prediction

Train September 6–14; evaluate September 15–28. All transforms and player effects are fitted on training only. Current pitch velocity/movement/location enter the effectiveness model, so these are retrospective pitch-outcome forecasts rather than a pre-pitch recommendation system. Family-surprise probabilities themselves remain strictly past-only.

{md(m)}

A=current quality/context; B=A+surprise; C=A+error+error²; D=A+surprise+error+error²+interaction. **D_additive** is the necessary nested ablation that differs from D only by its interaction. D versus A cannot be interpreted as the interaction's contribution.

{md(g)}

For the primary raw target, the interaction-only log-loss gain is **{gain.gain:.8g}**, interval [{gain.ci_low:.8g}, {gain.ci_high:.8g}], or **{gain.relative_gain*100:.6f}% relative improvement**. This falls far below the prespecified 0.1% relative threshold. Its Brier gain is **{brier.gain:.8g}**, interval [{brier.ci_low:.8g}, {brier.ci_high:.8g}]; the point estimate is slightly worse with the interaction. Training-only calibrated targets also fail to establish reliable interaction-only predictive improvement.

Paired intervals are the envelope of separate 1,000-replicate game and pitcher cluster bootstraps with training fits fixed. They omit uncertainty from refitting surprise, target calibration and effectiveness models and do not constitute full game×pitcher×batter resampling. All classifiers converged under the same fixed objective; `predictive_convergence.csv` records iterations. No alternative model was selected to improve these results.

## Practical interpretation and limits

Execution proxies add some prediction beyond realized pitch quality, but the requested interaction contributes essentially no held-out information in this pilot. That distinction matters: an apparent improvement from model A to D mostly belongs to main effects rather than moderation.

The population is short, nonrandom, tracking/target-selected and previously explored. The raw glove is not intent; calibration is uncertain; the prediction model of pitch choice is an approximation; unobserved pitch plans and batter anticipation can confound associations. Controlling realized pitch location changes the question and can block or select on strategy pathways. These estimates cannot tell a coach to throw a less familiar pitch, demonstrate an execution intervention, identify optimal pitch choice or measure run/win value. The simple interaction also cannot rule out every nonlinear relationship. We stop here rather than search for one.
'''
 write('models_and_results.md',results)
 decision=f'''# NO-GO: retain the finished ABS poster

**Do not replace the ABS poster before December 6.** The requested interaction has now been tested directly on observed data. Its primary estimate is modest and uncertain, its incremental chronological predictive value is negligible, and the conceptual distinction between pitch strategy and execution already has prior art. No new full poster was created.

1. **Is the pitch-level join reliable?** Yes for a bounded, carefully filtered pilot: {a['join_per_shared_uuid']*100:.2f}% of shared UUID rows join uniquely. All {a['id_validation_rows']:,} audited pitches agree on UUID-linked location and plate appearance. Seven numbering differences are timer-award conventions, not mismatched pitches. This does not certify season-wide coverage or every unvalidated join.
2. **Is surprise × execution supported?** Not convincingly for the prespecified all-pitch whiff endpoint. A secondary swing association and a nominally nonzero calibrated-target sensitivity do not establish the primary hypothesis or causal moderation.
3. **How large is it?** The +1-nat surprise association is **{delta:.2f} percentage points stronger at a 5-inch miss than a 15-inch miss**, 95% working clustered CI **[{lo:.2f}, {hi:.2f}]**; n={len(q):,}, {int(primary.games)} games. The interval includes zero and a potentially useful 1-point difference, so this is not proof of absence.
4. **Does it improve prediction?** Interaction-only held-out log-loss improvement is **{gain.gain:.3g}** [{gain.ci_low:.3g}, {gain.ci_high:.3g}], just **{gain.relative_gain*100:.5f}% relative**. Brier score slightly worsens. The relevant comparison is D versus the additive surprise+execution model, not D versus A. Evaluation contains 48,397 pitches across 180 later games; it is chronological but previously explored.
5. **Is it distinguishable from existing research?** The exact proxy-based moderation test is narrower than inspected prior work, but surprise metrics, target execution and joint strategy/execution models already exist. No publication-priority claim is warranted, and this result does not establish a substantive extension.
6. **Would an analyst or coach learn something useful?** An analyst learns that the exported target calibration can leak future locations and that main-effect gains should not be attributed to the interaction. The pilot supplies no robust new pitch-selection or development rule. It does not show that true intent or execution is unimportant.
7. **Is it strong enough to replace the finished poster?** **No.** Keep the current ABS poster unchanged. The bounded pilot has answered the decision question; no larger download, subgroup search or more complex model is justified for this deadline.

The sample has 27,983 training and 48,397 evaluation pitches, covering September 6–28, 2025. It uses raw pre-release glove-relative miss, with training-only calibrated and measurement-error sensitivities. It does not use the season-calibrated target export as an unqualified predictive feature. All estimates remain exploratory. All 483 protected games and existing research files are preserved.

See [data audit](data_audit.md), [estimand and protocol](research_question.md), [literature comparison](literature_gap.md), [full results](models_and_results.md) and [verification](logs/verification.json).
'''
 write('go_no_go.md',decision)
 print('Reports complete')
if __name__=='__main__':main()
