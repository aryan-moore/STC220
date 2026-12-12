"""Generate the readable six-project synthesis from actual saved tables."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'Research/abs/exploration';R=OUT/'results'
def read(name):return pd.read_csv(R/(name+'.csv'))
def write(name,text):(OUT/name).write_text(text.strip()+'\n')
def table(f):
    def cell(x):return str(x).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(map(cell,f.columns))+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in f.itertuples(index=False,name=None))
def ci(r,scale=100,dec=2):return f'{r.estimate*scale:+.{dec}f} [{r.ci_low*scale:+.{dec}f}, {r.ci_high*scale:+.{dec}f}]'
def main():
    audit=json.loads((R/'data_audit.json').read_text());m=read('idea7_models');primary=m[(m.specification=='geometry_players')&(m.target=='all')].set_index('role')
    bat,defense=primary.loc['Batter'],primary.loc['Defense']
    raw=read('idea7_status');rates=[]
    for role,g in raw.groupby('role'):
        a=g.set_index('status');rates.append({'Side':role,**{s:f'{int(a.loc[s,"events"]):,}/{int(a.loc[s,"n"]):,} ({a.loc[s,"rate"]*100:.2f}%)' for s in ['Trailing','Tied','Leading']}})
    mods=m[m.target.eq('all')].copy();mods['Leading − trailing, pp [95% CI]']=mods.apply(ci,axis=1)
    modeltable=mods.pivot(index='specification',columns='role',values='Leading − trailing, pp [95% CI]').reindex(['raw','context_team','geometry_team','geometry_players','geometry_players_penalty5','geometry_players_magnitude','geometry_players_score_consistent']).reset_index()
    sub=m[(m.specification=='geometry_players')&m.target.isin(['inventory_1','inventory_2','phase_0','phase_1','phase_2'])].copy();sub['Difference, pp [95% CI]']=sub.apply(ci,axis=1)
    subtable=sub[['role','target','n','Difference, pp [95% CI]']]
    joint=read('idea7_joint_interactions');inv=joint[joint.scale.eq('Probability difference')].copy();inv['One − two inventory, pp [95% CI]']=inv.apply(ci,axis=1)
    interaction=joint[joint.contrast.eq('leading_last')].copy();interaction['Log-odds interaction [95% CI]']=interaction.apply(lambda x:ci(x,scale=1,dec=3),axis=1)
    sample=read('sample_counts');trans=read('idea71_chronological_prediction');transdisplay=trans.copy()
    transdisplay['Log-loss gain [95% two-way CI]']=transdisplay.apply(lambda x:f'{x.gain:+.6f} [{x.two_way_ci_low:+.6f}, {x.two_way_ci_high:+.6f}]',axis=1)
    transdisplay=transdisplay[['role','measure','training_n','n','events','Log-loss gain [95% two-way CI]']]
    cors=read('idea71_correlations');cd=cors.copy();cd['r [95% player-bootstrap CI]']=cd.apply(lambda x:f'{x.pearson:.3f} [{x.ci_low:.3f}, {x.ci_high:.3f}]',axis=1)
    cd=cd[['role','min_challenges_each','players','r [95% player-bootstrap CI]','observed_correlation_mde80']];cd.observed_correlation_mde80=cd.observed_correlation_mde80.round(2)
    time=read('verified_prior_time_adjusted_associations');season=time[(time.hypothesis=='H2')&(time.term=='month_9')].copy();season['Sep − Mar/Apr, pp [95% CI]']=season.apply(ci,axis=1)
    season=season[['role','outcome','n','Sep − Mar/Apr, pp [95% CI]']]
    earlylate=read('verified_prior_H3_early_late_decomposition')
    bounded=read('verified_prior_H3_bounded_standardized_contrasts');bounded['Adjusted late − early, pp [95% CI]']=bounded.apply(ci,axis=1)
    rep=read('idea41_correlations');rep['r [95% player-bootstrap CI]']=rep.apply(lambda x:f'{x.pearson:.3f} [{x.ci_low:.3f}, {x.ci_high:.3f}]' if pd.notna(x.pearson) else 'Insufficient sample',axis=1)
    rep=rep[['role','min_challenges_each','players','r [95% player-bootstrap CI]']]
    repgain=read('recomputed_out_of_sample_gains');repgain=repgain[repgain.source.eq('H4_late_exploration_predictions')&repgain.comparison.eq('early_EB_vs_early_league_rate')].copy();repgain['Log-loss gain [95% two-way CI]']=repgain.apply(lambda x:f'{x.gain:+.7f} [{x.two_way_ci_low:+.7f}, {x.two_way_ci_high:+.7f}]',axis=1)
    rv=json.loads((R/'run_value_provenance.json').read_text());value=read('idea100_observed_value');value=value.round({'mean_stake':4,'corrected_run_units':2})
    scenario=read('idea100_threshold_scenarios');sd=scenario[(scenario.assumed_success_probability==.6)&scenario.assumed_cost_with_two.isin([.02,.1])].copy();sd['Requests clearing hypothetical threshold (%)']=(sd.fraction_passing_threshold*100).round(1)
    sd=sd[['role','assumed_success_probability','assumed_cost_with_two','assumed_cost_with_one','Requests clearing hypothetical threshold (%)']]
    initiators=read('idea7_initiation_rates');initiators['Initiation rate (%)']=(initiators.rate*100).round(3)
    # Scores are editorial planning judgments; complexity=10 is hardest.
    ranking=pd.DataFrame([
        [7,'Leading/trailing, separately by role',9,8,8,6,7,8,4],
        [62,'Late-game opportunity selection',9,8,8,4,6,7,4],
        [56,'Calendar change in challenge policy',9,7,6,5,6,6,5],
        [71,'AAA-to-MLB predictive transfer',6,4,5,3,6,6,6],
        [41,'Repeatability and shrinkage',8,3,5,3,5,6,6],
        [100,'Perception versus strategy value',4,4,2,2,7,8,9]],columns=['idea','question','data','power','statistical_feasibility','novelty','contribution','practical_use','time_complexity'])
    ranking['overall']=.15*ranking.data+.15*ranking.power+.20*ranking.statistical_feasibility+.20*ranking.novelty+.15*ranking.contribution+.10*ranking.practical_use+.05*(11-ranking.time_complexity)
    ranking=ranking.sort_values(['overall','power'],ascending=False).reset_index(drop=True);ranking.insert(0,'rank',range(1,7));ranking.overall=ranking.overall.round(2);ranking.to_csv(R/'feasibility_scores.csv',index=False)
    findings=f'''
# Six ABS ideas: exploratory feasibility findings

November 17, 2026 · STC 220 · All estimates are exploratory

**Prioritize #7 as a role-specific association study.** The proposed universal conservatism hypothesis is not supported: leading is associated with less hitter use, but more fielding-side use. After context, location, and regularized player/pitcher adjustment, the leading-minus-trailing difference is **{ci(bat)} percentage points for hitters** and **{ci(defense)} for the fielding side**. The hitter interval includes zero; the defensive estimate points opposite to the original hypothesis. #62 is the strongest alternative, framed around selection over available opportunities rather than a new discovery of declining late-game success.

The result is a useful feasibility outcome even though it does not confirm the favorite hypothesis. We have enough opportunity data to estimate moderate average associations, but not to identify a psychological risk preference, genuine learning, or an optimal policy. Several broad ABS questions already have direct prior work; see [literature_review.md](literature_review.md).

## Data and analysis scope

The study uses 273,270 positive-inventory called-pitch opportunities, 8,246 challenges, and 4,462 official overturns from 1,942 permitted 2026 MLB games. The 603 training games supply the earlier model fits and the new chronological training subsets; 1,339 exploration games supply descriptive and new #7 analyses. Their opportunity dates are March 26–September 27. The full local database's previously audited regular-season coverage starts March 25; the permitted subset starts a day later. Neither range establishes full-season completeness. All 483 reserved games remain excluded, and their earlier confirmatory role is preserved.

{table(sample)}

Each initial strike is a batting opportunity; each initial ball is a fielding opportunity. Initial calls are recovered before ABS corrections. Inventory is reconstructed before filtering. The broader permitted sample contains {audit['ordinary_called']:,} ordinary regulation takes, including {audit['exhausted_called']:,} with exhausted inventory. Those zero-inventory pitches appear in the audit and cannot be actual available decisions. Technical outages and position-player pitching remain unmeasured legal exclusions. Official truth exists only on actual challenges. [data_audit.md](data_audit.md) lists source provenance and limitations; [methods.md](methods.md) gives models and uncertainty.

## #7 — Does leading predict more conservative challenge behavior?

**Question.** Does a team's current lead predict its challenge probability, comparing similar observed pitch/game conditions and separating offense from defense?

**Initial findings.** Unadjusted frequencies use all positive-inventory called opportunities on the relevant side:

{table(pd.DataFrame(rates))}

![Score and challenge use](figures/01_score_descriptives.png)

The hitter raw gap is −0.48 pp; the defensive gap is +0.50 pp. A pooled team rate would obscure that reversal. Tied games have a different inning and inventory mix, so their lower raw rates do not directly establish special caution. Exact margins, with tails grouped at ±5, are in [idea7_score_margin.csv](results/idea7_score_margin.csv).

**Adjusted effects and confidence.** Separate logistic models add context, measured geometry, team, and then regularized actor/pitcher intercepts. Entries below are standardized probability differences, not log-odds coefficients. Pointwise intervals use two-way game/actor influence and include target-composition variation.

{table(modeltable)}

![Score adjustment](figures/02_score_adjustment.png)

At the primary standardized rates, the hitter estimate corresponds to about {abs(bat.estimate)*1000:.1f} fewer requests per 1,000 opportunities and the defensive estimate to {defense.estimate*1000:.1f} additional requests. That is modest in absolute terms; frequency alone does not tell us how many wins or runs teams gain. Approximate 80%-power detectable differences are {bat.mde80_pp:.2f} pp and {defense.mde80_pp:.2f} pp respectively. These summarize current precision, not prospective power or evidence for the observed point estimate. Against an illustrative 0.5-pp planning yardstick, we cannot precisely resolve all smaller hitter effects. The hitter conclusion changes with nuisance specification/shrinkage, so significance is not robust evidence of conservatism.

**Inventory and inning.** All primary subgroup contrasts are shown below; phase 0=innings 1–3, phase 1=4–6, phase 2=7–9. They compare leading with trailing at a common observed covariate mix within the subgroup.

{table(subtable)}

These intervals must be read together: a negative estimate with one unit does not by itself prove an inventory interaction. A supplemental joint model check explicitly tests whether the leading-versus-trailing log-odds difference changes with the last unit:

{table(interaction[['role','Log-odds interaction [95% CI]']])}

Both intervals span zero, so there is no clear evidence of *additional* leading-specific caution with the last unit. The positive hitter interaction point estimate suggests attenuation, not extra leading-specific caution. Inventory itself is strongly associated with reduced requests at a common target mix:

{table(inv[['role','contrast','One − two inventory, pp [95% CI]']])}

The saved tables also show every phase×inventory combination and all phase-interaction tests. Inventory is endogenous to previous challenges, calls, and player quality; conditioning on it changes the descriptive question rather than removing that history. There are 601 hitters with both leading and trailing opportunities (449 with at least 10 in each) and 105 receiving catchers with both (104 with at least 10). Within-actor support is adequate for broad comparisons, less so for narrow high-leverage cells.

**Who initiates?** The table below uses the batting opportunity denominator for batters and the same shared fielding-opportunity denominator separately for catcher- and pitcher-initiated events. It describes competing actions, not three independent opportunity samples.

{table(initiators[['initiator','status','n','events','Initiation rate (%)']])}

Pitcher initiation is rare; a fully adjusted pitcher-specific score interaction would be poorly supported. Receiving-catcher effects in the main model represent collective fielding behavior and must not be described as pure catcher perception.

**Strategic interpretation.** Count/base/out context already absorbs some value differences. The score-magnitude sensitivity and exclusion of {audit['score_transition_flag_games']} score-transition-flag games leave the qualitative role difference intact. Nevertheless, count-run values alone do not measure win-probability leverage or the future price of a challenge. Position-player pitching can be related to blowouts, while bullpen use, umpire identity, private confidence, coaching instructions, and end-of-game continuation opportunities remain confounders. No causal lead effect or irrational decision is established.

**Contribution and next steps.** The defensible extension is the explicit challenging-side score orientation, role comparison, inventory interaction, and practical uncertainty. Score has appeared in prior challenge models, so do not claim a first discovery. Freeze a narrow role-specific contrast, verify actual legal eligibility and matched positive/negative score magnitudes, and replicate the joint inventory-interaction comparison. Add a genuinely pre-pitch win-value model trained on earlier seasons if strategic explanation is essential. Replicate on new-season data; the existing reserved games already belong to the earlier approach-direction study and must not be repurposed without a new analysis/test-ownership decision.

## #71 — Does Triple-A challenge skill transfer to MLB?

**Data and sample.** The saved official 2025 AAA boards contain 881 batters, 179 receiving catchers, and only five isolated pitcher entries. Stable IDs match 398 batters and 78 receivers to permitted MLB opportunities. Only 207 batters and 71 receivers challenged at least once in both leagues; 52 and 49 reach five each, and 13 and 36 reach ten each. Catcher totals attribute fielding decisions to the receiver and mix pitcher/catcher initiation. AAA game dates, opportunity locations, and complete legal-opportunity flags are absent from these aggregates.

**Findings and uncertainty.** Recomputed raw success correlations:

{table(cd)}

![Cross-league samples](figures/05_transfer_samples.png)

The large increase in batter correlation after restricting to five challenges changes the population and cannot be selected as the headline. At ten challenges, only 13 batters remain. The reported detectable correlations are rough independent-player planning approximations; measurement error and shared-game dependence make them optimistic for latent skill.

**Chronological prediction.** A new test fits MLB models only on training games before July 1 and evaluates July–September exploration games. A context/geometry baseline is compared on identical observations with the same model plus a 2025-only EB usage or success feature. Positive log-loss gain is better, in nats per observation.

{table(transdisplay)}

AAA usage improves chronological prediction in both roles; AAA success does not clearly improve conditional-success prediction. The latter gains are small and intervals span zero, with a negative receiver point estimate. These results concern incremental prediction given tracked geometry, which already predicts much of the review ruling. They cannot show that AAA perception does or does not transfer in every sense. Intervals condition on training fits and AAA estimates, and receiver attribution is imperfect. [idea71_regression.csv](results/idea71_regression.csv) supplies the simple player-level regression; it lacks pitch-difficulty adjustment and is secondary to the prediction test. Earlier random-game predictive results are retained as verified historical outputs, but the chronological test above is the relevant forward-prediction evidence.

**Contribution, challenges, next step.** This is feasible as a restricted prediction replication, less attractive as a latent-skill project. Public carryover work already uses shrinkage and reliability methods. A stronger project needs a modest audited AAA pitch-context sample, consistent geometry/rules, challenge attribution, complete sample dates, and propagation of AAA estimation error. The one-game saved feed pilot establishes a possible source, not season coverage. Do not download the entire AAA season before a multi-game validation pilot.

## #56 — Are players improving, or changing selection?

**Findings.** March/April-to-September raw hitter usage changes 4.29%→4.35%, with success 46.17%→49.73%. Fielding usage changes 2.10%→2.80%, with success 58.41%→60.26%. The earlier fixed within-player/context models, independently verified in this run, give:

{table(season)}

![Monthly selection and success](figures/03_season_selectivity.png)

The evidence does not support a uniform increase in conservatism. Defensive usage rises after adjustment, while location-adjusted conditional success shows no clear improvement. For hitters, either a modest increase or decrease in adjusted success remains compatible with these intervals. Calendar change and private perceptual learning are different estimands.

The new [observed-experience table](results/idea56_observed_experience.csv) separates request frequency and success by strictly prior observed challenge counts. Those histories omit reserved games and earlier professional experience; a player with zero recorded AAA requests is not a novice. The earlier continuing-player and geometric-selection diagnostics are retained by reference and under `verified_prior_…` outputs. They show how to inspect roster and pitch-location composition without treating correlations with experience as causal learning.

**Contribution and next step.** A bounded project could describe within-player calendar change in an opportunity-based decision policy and evaluate common-context value capture. It cannot answer perception versus selectivity by success percentages alone. Major obstacles are changing opponent/umpire schedules, pitch distributions, coaching policy, feedback, incomplete exposure histories, and six months of common calendar support. Freeze one calendar comparison and a persistent-player sensitivity, evaluate chronological performance, and audit whether result sizes justify interpretation. Keep this secondary to #7/#62 rather than building a large learning model.

## #62 — Why does success change late in games?

**The premise is present.** Hitters overturn 375/711 early challenges (52.74%) versus 482/1,075 late (44.84%), a −7.91-pp difference with two-way CI [−12.35, −3.46]. Defense overturns 638/963 (66.25%) versus 556/1,104 (50.36%), a −15.89-pp difference [−19.92, −11.85]. Early means innings 1–3, late means 7–9. Middle innings remain in the saved full inning tables.

![Inning success and score](figures/04_inning_and_score.png)

**Adjustment changes the comparison.** Earlier context/player adjustment without location yields −6.25 pp [−13.70, +1.21] for hitters and −17.64 pp [−23.05, −12.22] for defense. With location, those become +0.94 pp [−1.99, +3.86] and +1.07 pp [−1.01, +3.14]. Because the working linear models produce many out-of-range probabilities, the bounded training-only logistic check is more reassuring:

{table(bounded[['role','Adjusted late − early, pp [95% CI]']])}

Late challenges have less favorable measured margins: early-to-late means are +0.085→−0.248 inches for hitters and +0.610→−0.020 for defense. Last-unit shares rise 8.9%→45.5% and 7.5%→40.9%. Thus the raw decline is associated with which pitches and contexts receive challenges. Location nearly determines ABS's ruling, so the small location-adjusted residual cannot establish equal perception or identify why players choose those pitches. Inventory, role mix, fatigue, relief pitching, count, and score also change.

**Contribution and next step.** Broad late-game decline is already public prior art. The promising extension models requests over all available opportunities, separates estimated-correct and estimated-wrong geometric strata, and tests inventory/time allocation without declaring private strategy irrational. Earlier opportunity-selection follow-up finds increased late use in both geometric strata, with greater uncertainty for incorrect-call hitter opportunities; see [the verified earlier report](../../../results/abs_research_candidates/preliminary_results.md). Keep its estimates exploratory. Refine one role, a fixed tracking buffer, and one primary early/late contrast, then replicate outside the previously explored games. This is the best fallback if #7's narrower contribution is judged insufficiently original.

## #41 — Is individual challenge skill repeatable?

**Samples and effects.** There are 509 active batter, 105 catcher, and 92 pitcher initiators in permitted games. Median challenges among active initiators are 5, 37, and 1. All fixed half-season thresholds are shown:

{table(rep)}

![Repeatability and sample sizes](figures/07_repeatability_and_support.png)

The ten-per-half catcher correlation is positive in raw rates, but the earlier context-adjusted counterpart is −0.008 [−0.328, +0.307]. Only 14 batters and 53 catchers qualify at ten per half; no pitcher qualifies at five per half. Raw leaderboards overstate how precisely we know individual performance.

**Shrinkage and out-of-sample test.** Earlier full-training beta-binomial fits put batter/pitcher concentration at the numerical binomial-limit cap, while catcher concentration is about 265 and median active catcher reliability about 12%. [Raw and shrunken rankings](results/verified_prior_H4_player_rankings.csv) include zero-request players without assigning them meaningful raw ranks. Estimated beta intervals condition on hyperparameters; the boundary fit does not establish zero skill or justify its artificially narrow individual intervals. Earlier alternative resampling diagnostics show considerable estimator instability.

The early-half EB versus league-rate forecast is recomputed from frozen late exploration predictions:

{table(repgain[['role','n','events','Log-loss gain [95% two-way CI]']])}

Batter forecasts do not show a useful improvement. The catcher gain is negligible in practical terms, even if its fixed-fit interval excludes zero. Context-adjusted player offsets in the earlier training model estimate zero extra variance. These are informative null/near-null results, not proof that skill is nonexistent.

**Contribution and next step.** Use shrinkage and repeatability as support for another project or a carefully scoped catcher-only reliability replication. More independent seasons and verified initiating IDs would help far more than a more complicated one-season player ranking. Uncertainty must include hyperparameter estimation and pitch selection; the invalid repeated-game beta-binomial bootstrap in the earlier study remains labeled an adverse diagnostic, never an ability confidence interval.

## #100 — Is perception or strategy more valuable to improve?

**What is feasible.** The study fits a count/base/out RE288 ruler using {rv['training_games']} training games through April 30 ({rv['training_complete_value_pitches']:,} completed-half pitch states), then applies it only to May–September exploration. There are {rv['negative_stake_states']} negative raw ball-minus-strike value states; those are truncated at zero, indicating noise and sensitivity rather than literal negative benefits from favorable corrections. [The full ruler](results/chronological_run_value_table.csv) and [count summary](results/idea100_count_values.csv) are saved.

{table(value[['role','inventory','challenges','overturns','mean_stake','corrected_run_units']])}

Corrected-run units are sums of observed official successes times the fixed stake. They are descriptive expected-run accounting, not causal added runs, wins, or net value after inventory cost.

For private success probability p, immediate correction value G, and the future cost C of losing one unit, a one-step decision model challenges when `pG − (1−p)C ≥ 0`, equivalently `p ≥ C/(G+C)`. The inventory cost should depend on remaining units and future opportunities. We illustrate that dependence by doubling an assumed C with one remaining unit; we do not claim that doubling is estimated or optimal. For example:

{table(sd)}

![Strategy threshold feasibility](figures/06_strategy_feasibility.png)

Those percentages change when assumptions change. They are not observed decision mistakes and provide no empirical improvement over actual player policy. We cannot observe players' private confidence, nor official ABS rulings on unchallenged pitches. An outcome model learned only from challenges is selected by the existing policy and cannot validate an alternative's success without transport assumptions. A geometric oracle has information players lack. A measured superiority claim would therefore be unsupported.

**Contribution, challenges, next step.** The proposed perception-versus-strategy comparison is presently unidentified. Dynamic policies and threshold metrics already exist, adding substantial novelty and scope barriers. A small threshold sensitivity appendix is useful; a main project claiming one training investment outperforms another is not defensible from these data. It would require validated perception information or an experimental intervention, legal opportunity coverage, a declared run/win objective, and credible future-inventory/counterfactual outcomes.

## Recommendation

Develop #7 around **how leading/trailing associations differ between batting and fielding decisions, conditional on observed location and inventory**. Report the modest, uncertain hitter association and opposite defensive association together. Use #62 as the strongest alternative or context chapter, #56 as a secondary calendar diagnostic, and #41 as a warning about player leaderboards. #71 is a bounded prediction replication; defer a full latent-transfer or #100 investment-value project.

The [ranking](feasibility_ranking.md) scores all six on data, power, feasibility, novelty, contribution, practical use, and complexity. Selection is based on estimand quality and achievable scope, not the smallest p-value. All intervals are exploratory and pointwise, and no final confirmation has been run.
'''
    write('research_findings.md',findings)
    audittext=f'''
# Data audit

November 17, 2026. New calculations use only the original 603 training and 1,339 exploration games. The existing 483 reserved game IDs are read solely to enforce exclusion. Full-season summary counts below come from the [earlier repository audit](../../../results/phase1_phase2_report.md), not new queries of reserved outcomes.

| Dataset | Availability and exact coverage | Content and use | Important limitations |
| --- | --- | --- | --- |
| `Data/MLB.sqlite`, `pitches` | Local, 4,375,215 rows across 2021–2026 in earlier audit; 2026 regular season March 25–September 27, 2,429 local games and 716,787 pitch events; postseason through October 28. | All pitch events, not merely challenges; 124 columns. New minimal read returns 573,061 events in 1,942 permitted games, March 26–September 27. | Date span is not schedule or feed completeness. Local import's upstream revision history is incomplete. No new full-season or external 2026 download. |
| `abs_challenges` | Local, 11,008 events in earlier all-game-type audit; 10,556 regular-season events. | Challenge key, team, initial/final call, result, role, challenger ID/name, catcher, pending status, edge-distance field. New inventory read explicitly whitelists permitted IDs. | Event-only table, no opportunity denominator; no stored pre-pitch inventory; event edge-distance convention insufficiently documented. |
| `abs_games` and `games` | Earlier totals 2,540 / 14,901 rows. | ABS-availability flag/event reconciliation; game context and venue metadata. | An availability flag cannot resolve every pitch-level outage or legal exclusion. |
| `results/abs_research_candidates/mlb_opportunities.pkl.gz` | SHA-256 verified; 273,270 opportunities, 8,246 challenges and 4,462 overturns; March 26–September 27, 2026. | 75 original derived/source columns; all eligible-side ordinary calls with positive reconstructed inventory; original split retained. | This is an inventory-supported proxy, excludes exhausted opportunities and extras; missing geometry on 115 rows. Two catcher discrepancies require attribution care. |
| Official 2025 AAA role boards and saved raw HTML | Saved in `results/abs_research_candidates/sources/`; embedded parameters verified 2025 / AAA / regular season. | 881 batter, 179 receiver and five isolated pitcher records. Counts, player IDs, teams/orgs, usage and success aggregates; useful for matching and EB. | No event dates, locations, within-season splits, official complete season game count, or true perception labels. Catcher board mixes fielding initiators. Pitcher board is unusable for exposure comparisons. |
| Official 2025 AAA feed pilot | Saved June 1 schedule and one game feed, game 781501, June 1, 2025. | 352 pitches, coordinates, team review details; demonstrates a possible future event source. | Seven event-level and two play-level review objects are not nine verified unique ABS requests. Initiating player identity absent from reviewDetails. One game does not establish season coverage. |
| `results/longitudinal_abs/training_ruler_inputs.pkl.gz` | 175,545 regulation pitch states from the 603 training games; new ruler restricts to games through April 30. | Pre-count/base/out state and completed-half remaining runs; no new large raw query needed. | Training outcomes only; model shrinkage, completion restrictions and truncation affect run stakes. New evaluation is May–September only. |
| `Data/TM.sqlite` | Local ~20 GB tracking database; schema plus one metadata row inspected read-only. | Tracking and positioning tables; college data used by other course work. | No challenge log or ABS opportunity field identified in its pitch schema. Not evidence for 2025 AAA or 2026 MLB challenge coverage. No expensive table scan performed. |

## Source provenance

The official [AAA 2025 dashboard](https://baseballsavant.mlb.com/abs?gameType=regular&level=aaa&year=2025) and [role leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&year=2025&gameType=regular&challengeType=batter&minChal=0&minOppChal=0&page=0&pageSize=5000) are public. Existing saved downloads retain URLs, checksums and save times in [the earlier source manifest](../../../results/abs_research_candidates/data_source_manifest.csv). The board totals are 9,302 challenges and 4,612 overturns; an older article's total differs by 130 requests. That discrepancy is unresolved, so these are a documented snapshot, not a verified exhaustive historical census. No new public datasets were needed or downloaded.

Statcast field definitions and ABS legal-opportunity definitions were rechecked from [MLB documentation](https://baseballsavant.mlb.com/csv-docs) and [ABS metrics](https://baseballsavant.mlb.com/abs-metrics-documentation). Source links inform semantics; our numerical estimates use local observations only. Live revision dates and retrieval success do not independently validate the local import's completeness.

## Join keys, missingness, and reconstruction

The pitch key is `(game_pk, at_bat_number, pitch_number)`; player matching uses numeric MLBAM IDs rather than names. Opportunities are unique on the pitch key, and permitted raw/challenge rows join one-to-one. No duplicate or missing key is silently repaired. Inventory is independently reconstructed before filtering, with no flagged inventory inconsistencies. The new source read and the earlier cache reconcile exactly: {audit['ordinary_called']:,} ordinary called pitches = 273,270 positive-inventory opportunities + {audit['exhausted_called']:,} exhausted calls. Automatic calls, non-ordinary takes and extras are excluded as defined in [methods.md](methods.md).

{table(read('denominator_flow'))}

Variables include batter/pitcher/receiver IDs, team, date, inning/half, count, pre-pitch scores, outs/runners, pitch type/speed, handedness, tracked coordinates and zone bounds, and actual challenge initiator/outcome when a request occurs. Remaining inventory is reconstructed, never assumed to be an imported field. `person_role` and outcome fields are structurally missing on unchallenged pitches; their absence is not an unresolved challenge. Full field-level missingness is in [missingness.csv](results/missingness.csv), with schemas in [schema.json](results/schema.json). Original umpire ID is missing in the earlier primary audit; pitch-specific legality, verified position-player-pitching, private confidence, and coaching instructions are absent.

The cache's existing `score_diff` is a **clipped batting-team margin**, unsuitable by itself for fielding-side lead status. New `own_margin` uses untruncated pre-pitch scores with the sign reversed for defense. Pre home/away score agreement is exact. Adjacent pitch-state checking flags {audit['score_transition_mismatches']['home']} home and {audit['score_transition_mismatches']['away']} away transitions across {audit['score_transition_flag_games']} games; all are saved in [score_transition_flags.csv](results/score_transition_flags.csv). Non-pitch scoring is a plausible explanation, not independently verified from event feeds. We retain explicit pre-pitch scores and report a conservative game-exclusion sensitivity. No post-pitch score, future inventory, eventual winner, or future player aggregate enters the new pitch predictors.

## Completeness and additional-data decisions

**2026 completeness remains unverified.** To call this a full-season census, compare game IDs against a final official schedule, then validate event/inning/pitch-sequence completeness and raw ABS logs. The current project can estimate associations within its observed population without that claim. Extra innings require rule-aware replenishment and continuation modeling and are outside this study.

For #7, resolve legal eligibility, especially position-player pitching in lopsided games, and acquire umpire/context information if available. A pre-pitch win-value model would support a strategic extension. For #71, obtain a small diverse AAA feed sample, deduplicate review objects, verify ruling/coordinate conventions and initiators, then reassess whether a season archive is worth the cost. For #56, complete prior ABS exposure and player feedback histories would be needed to identify experience. #41 benefits most from independent seasons. #100 needs perception/private-confidence information or an experiment, plus defensible counterfactual outcomes and inventory values. Do not turn geometric estimates on unreviewed pitches into official outcomes.

See [run_manifest.json](results/run_manifest.json), [query_ledger.json](results/query_ledger.json), and [input_hashes.json](results/input_hashes.json) for reproducibility and preservation evidence. Database size/mtime are checked; they were not rehashed end to end.
'''
    write('data_audit.md',audittext)
    ranktext=f'''
# Feasibility ranking and next research decision

**Recommendation: develop #7 as a role-specific, noncausal score-state study; keep #62 as the fallback.** The favorite hypothesis is not uniformly supported, which makes a careful comparison more useful than a claim that all teams conserve challenges when ahead. The hitter effect is modest and uncertain; defense moves in the opposite direction. Novelty must be bounded because existing work already models score and inventory.

Scores are editorial planning judgments, not estimated quantities. Each is 1–10, higher better, except **time_complexity: 10 means hardest/slowest**. Overall = 15% data + 15% power + 20% statistical feasibility + 20% novelty + 15% contribution + 10% practical use + 5% `(11 − complexity)`. Feasibility, originality and contribution therefore dominate. A null result is not penalized simply for being null; sparse precision or unidentified estimands are.

#71 and #41 tie at 4.85 overall; #71 is ordered first by its higher sample/power score. This is a planning tie-break, not evidence of a meaningful numerical difference.

{table(ranking)}

1. **#7 — develop a narrow empirical extension.** Strong opportunity counts and actor overlap; opposite offensive/defensive associations are measurable. Primary estimates: hitter {ci(bat)} pp and defense {ci(defense)} pp. The hitter result is not a robust positive finding. Further work: verify legality/score flags, directly test status×inventory contrast, match score magnitudes, distinguish correction-run from win value, and replicate outside previously explored data. Approximate implementation scope: 1–2 focused weeks after source validation; a publishable causal mechanism requires substantially more.
2. **#62 — strongest alternative.** The raw late decline is large, but disappears after location composition adjustment. A useful extension studies requests over available opportunities, with inventory and separate role populations. Broad inning decline is already documented. Further work: freeze one role/contrast/buffer, establish common context support and legal opportunities, report value-allocation limits. Approximate course scope: 1–2 focused weeks.
3. **#56 — secondary calendar branch.** Defensive requests rise; adjusted success does not clearly improve. Document policy change without calling it perceptual learning. Further work: continuing actors, incomplete prior-exposure sensitivity, calendar/opponent composition and common-context value. Approximate course scope: 2 weeks; causal learning is outside the supported design.
4. **#71 — bounded predictive replication.** Stable IDs and aggregates exist, but meaningful matched samples are much smaller than the total opportunity count. Use the new chronological predictive results in [research_findings.md](research_findings.md), rather than threshold-selected raw correlations. Further work: AAA pitch-context and attribution pilot, historical rule comparability, uncertainty propagation, external replication. Approximate scope: 2–3 weeks, with source acquisition a material uncertainty.
5. **#41 — supporting analysis.** One-season player outcomes are noisy, especially for batters and pitchers. Catcher shrinkage and forecast diagnostics are useful, but do not establish precise latent skill. Further work: independent seasons and robust uncertainty for heterogeneous selected trials. Current-snapshot diagnostic scope: a few days; answering latent repeatability well needs another season or stronger data.
6. **#100 — defer as a main question.** A small run-stake and inventory-threshold illustration is doable, but relative perception/strategy investment value is unidentified, and dynamic-policy prior art is direct. Further work would require a private-information model or experiment and validated counterfactual evaluation. This exceeds the realistic scope of the proposed course study.

The scores can change if new legal eligibility or AAA pitch-context data become available. They should not be read as publication probabilities. No reserved-game confirmation, final hypothesis selection, or new assignment of test ownership is implied.
'''
    write('feasibility_ranking.md',ranktext)
    print(ranking[['rank','idea','overall']].to_string(index=False))
if __name__=='__main__':main()
