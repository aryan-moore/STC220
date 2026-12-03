"""Finish the research decision from focused evidence; no further hypothesis search."""
from common import *
metrics=pd.read_csv(OUT/'results/prediction_metrics.csv');gains=pd.read_csv(OUT/'results/prediction_gains.csv');refit=pd.read_csv(OUT/'results/prediction_refit_summary.csv');eq=pd.read_csv(OUT/'results/equivalence.csv');it=pd.read_csv(OUT/'results/interaction_tests.csv');sub=pd.read_csv(OUT/'results/subgroup_estimates.csv');audit=json.loads((OUT/'logs/audit.json').read_text())
pred=pd.read_pickle(OUT/'logs/evaluation_predictions.pkl.gz');auth(pred)
refit['upper_relative_baseline_percent']=[100*r.ci_high/float(gains.loc[gains.role.eq(r.role)&gains.variant.eq('current_pitch_baseline')&gains.metric.eq(r.metric),'baseline_score'].iloc[0]) for r in refit.itertuples()]
save('results/prediction_refit_practical_scale.csv',refit)
changes=[]
for (role,variant),s in pred.groupby(['role','variant']):
 v=s.extended_prediction-s.baseline_prediction;changes.append(dict(role=role,variant=variant,n=len(s),mean_change_pp=100*v.mean(),mean_absolute_change_pp=100*v.abs().mean(),rms_change_pp=100*np.sqrt(np.mean(v*v)),p95_absolute_change_pp=100*v.abs().quantile(.95),max_absolute_change_pp=100*v.abs().max()))
save('results/prediction_probability_changes.csv',pd.DataFrame(changes))
modelmeta=json.loads((OUT/'logs/prediction_models.json').read_text())
coverage=pd.DataFrame([{k:r[k] for k in ['role','known_hitter_fraction','known_pitcher_fraction','known_receiver_fraction','baseline_iterations','extended_iterations']} for r in modelmeta if r['variant']=='current_pitch_baseline'])
save('results/forecast_player_coverage.csv',coverage)
def write(name,s):(OUT/name).write_text(prose(s.strip())+'\n')
def sci(x):return f'{x:.6g}'
def effect(z):return f'{100*z.estimate:+.2f}pp [{100*z.ci_low:+.2f},{100*z.ci_high:+.2f}]'
gainrows=[]
for z in gains.itertuples():
 gainrows.append(dict(Role=z.role,Variant=z.variant,Metric=z.metric,Gain=sci(z.gain_baseline_minus_extended),Cluster95CI=f'[{sci(z.ci_low)},{sci(z.ci_high)}]',Upper95_relative_baseline=f'{z.relative_upper95_percent:.4f}%'))
scoretable=metrics[['role','variant','model','n','log_loss','brier','mean_prediction','observed_rate','calibration_intercept','calibration_slope']]
write('model_comparison.md','''# Chronological baseline versus transition model

Fit before July1 using permitted observations; score exactly the same later exploration rows in each paired comparison. No observation used for evaluation is used for fitting within this run. All were previously explored,so this is not independent confirmation. C=1 and the feature pipelines were fixed before fitting. The sensitivity adds prior context to both models,not to only the extension.

## Absolute scores and calibration

'''+scoretable.to_markdown(index=False,floatfmt='.7f')+'''

## Paired proper-score gains

Positive baseline-minus-extended gain favors the extension. The table's relative upper limit is the upper endpoint of the **two-sided conditional95% clustered interval** divided by the baseline score; it is not a guaranteed future-performance bound.

'''+pd.DataFrame(gainrows).to_markdown(index=False)+'''

## Model-refitting uncertainty

The primary pipeline also has100 paired early-training-game/later-evaluation-game bootstrap refits per role. The preprocessing is fixed. These percentile ranges include coefficient-refitting variation but not every source of uncertainty or future-season drift; cross-period actor dependence is not fully captured.

'''+refit.to_markdown(index=False,floatfmt='.7g')+'''

## Changes to individual predicted probabilities

These are changes,not measures of whether a prediction improved. Compare them with the proper scores above.

'''+pd.DataFrame(changes).to_markdown(index=False,floatfmt='.6f')+'''

The baseline and extended calibration curves nearly overlap. Both primary pipelines underpredict the later average request rate and have slopes below1; adding the flag does not solve this. The comparison therefore does not certify a deployable decision tool,zero information under every model,or the irrelevance of nonlinear sequence geometry.

Training-known identity coverage on evaluation rows is below(the numbers are fractions). Unseen identities receive the common penalized baseline,not a future-fitted effect. Both models use the same fallback.

'''+coverage.to_markdown(index=False,floatfmt='.5f')+'''

## Count-anomaly sensitivity

One raw foul-row anomaly has three later defensive nonrequests in the same PA. Quarantining the whole PA removes three early fitting rows and leaves the later evaluation population unchanged. The same primary forecast comparison is:

'''+pd.read_csv(OUT/'results/audit_PA_prediction_sensitivity.csv').to_markdown(index=False,floatfmt='.7g')+'''

The corresponding conditional association sensitivity is n93,897,with the same rounded+0.13pp[−0.07,+0.33] result. This is an audit-safety check,not a new hypothesis or an outcome-selected model.
''')

pe=eq[eq.model.isin(['primary_Batter','primary_Defense'])].copy();pe['effect95']=pe.apply(effect,axis=1)
practical=pe[['role','margin_name','bound_per1000','bound_relative_rate_percent','effect_per1000','ci_low_per1000','ci_high_per1000','tost_p','equivalent_05']]
write('practical_significance.md','''# Practical significance and unresolved relationships

## Association,equivalence and importance are different

A non-significant effect test does not establish zero. TOST can reject effects outside a specified margin,under the working model; that does not establish the margin is universally irrelevant in baseball. Operational value also depends on errors,stakes,information,decision costs and whether a policy actually changes. We do not observe enough of those quantities to translate this result into runs or wins.

Observed full-exploration request rates are67.91 per1,000 eligible batting opportunities and24.63 per1,000 defensive opportunities. Original margins are10 and5 additional requests per1,000,respectively—14.7% and20.3% of those rates. These are substantial changes. Half-point margins mean5 per1,000;quarter-point margins mean2.5. For batting,the latter two are7.4% and3.7% of the observed rate;for defense,20.3% and10.1%.

'''+practical.to_markdown(index=False,floatfmt='.5f')+'''

The primary batting95% effect interval allows approximately−6.04 to+6.43 requests per1,000;defense allows−0.72 to+3.31. Original equivalence passes for both roles. Batting half-point equivalence fails,and both primary quarter-point tests fail. It is therefore wrong to say every baseball-relevant association is excluded. All original and narrower margins remain visible; no threshold was changed to obtain a preferred conclusion. Sensitivity-model differences in quarter-point results must not be cherry-picked.

## Does one switch flag help predict the decision?

The baseline already includes location,type,physics,context and penalized player effects. The added flag produces tiny changes in the proper scores,with no stable useful improvement established. The conditional bounds and refit ranges are in[model comparison](model_comparison.md). The numerical gain cannot be converted into additional successful challenges:the forecast target is whether players request a review,not whether a new policy wins or adds runs.

This may help an analyst deprioritize one coarse feature in this particular model. It does not show that a different sequence representation or richer nonlinear model would add no information. Nor does a tiny average increment settle whether specific rare transitions matter. Current absolute calibration is imperfect and the extension does not repair it.

## Hidden relationships

The five predeclared formal contrasts below use joint or shared-cluster covariance,not comparisons of separate significance labels. Holm correction covers the five tests together.

'''+it[['test','role','estimate','ci_low','ci_high','p_value','holm_p']].assign(estimate=lambda d:d.estimate*100,ci_low=lambda d:d.ci_low*100,ci_high=lambda d:d.ci_high*100).to_markdown(index=False,floatfmt='.4f')+'''

Estimates/intervals in this table are percentage points. No contrast survives the joint correction. The defensive direction difference has a nominal p≈.045 but Holm p≈.227;it is not a discovery. Its uncertainty still permits consequential differences. Direction and pressure estimates can differ even if the pooled association is small;the wide intervals do not establish subgroup equivalence.

The pressure test uses late-close circumstances,not a validated win-leverage index. Other contexts are not all low leverage. We do not substitute realized win-expectancy changes,which would incorporate the outcome and violate pre-decision timing.

## What remains unmeasured

We lack private expectations,confidence,eye movements,subjective surprise,full tunnel geometry in the chosen exposure,and official unchallenged ABS rulings. Eligibility has residual outage/legal measurement uncertainty. The study conditions on a called adverse pitch;it does not estimate sequence effects on swings or the umpire's original call. Current physics adjustment can block part of a total sequence pathway. Those are substantive limits,not problems fixed by a larger significance test.
''')

write('draft_abstract.md','''# Draft abstract for the #29 validation note

**Title:** An exploratory validation of pitch-family transitions as a predictor of ABS review requests

Pitch sequencing can shape expectations,but its relevance to disputing an umpire's call is uncertain. We examined whether a change among fastball,breaking and offspeed families predicts ABS requests beyond pitch characteristics and game context. An audited2026 exploration sample contained31,246 batting and93,900 defensive opportunities across1,339 games. Conditional request associations were+0.02 percentage points(95%CI−0.60,+0.64) for batting and+0.13(−0.07,+0.33) for defense. Equivalence passed previously proposed margins of±1 point and±0.5,respectively,but not±0.25 in either role;batting±0.5 also remained unresolved. Fixed ridge-logistic models fit on earlier permitted games were compared on58,636 later exploration opportunities. Adding a family-change flag produced log-loss reductions of0.000023 per batting opportunity and−0.0000035 per defensive opportunity,with conditional clustered intervals including zero. Model-refitting and calibration diagnostics did not establish a useful forecasting improvement. None of five prespecified role,direction or late-close interaction tests survived Holm correction,although subgroup intervals remained wide. The findings constrain a coarse average association and the incremental value of one feature in these pipelines;they do not identify perception,exclude all transition effects or support an optimal sequencing policy. All observations had previously been explored,and483 protected games were excluded. The study is a useful validation note rather than independent confirmation or a demonstrated policy advance.
''')

write('final_decision.md','''# Final decision: return to the challenge-inventory project

**I am revising the earlier recommendation. #29 is statistically defensible as a bounded validation note,but it is not our strongest main STC220 paper under the stated goal of a meaningful baseball-analytics contribution. Return to inventory,focusing on defensive selectivity and the observed request-quality/correction-rate tradeoff.** Do not frame either project as a causal coaching intervention or a first discovery of scarcity effects.

The new prediction test was the missing evidence. The family-change flag has not demonstrated useful incremental prediction beyond a rich current-pitch baseline. The original equivalence results are real but coarse:they exclude roughly15–20% average rate changes,not all practically interesting differences. Quarter-point effects and important directional relationships remain unresolved. The exposure is a crude family-label change,not surprise,tunneling or perceptual adaptation. Its scientific motivation is plausible,but the result does not resolve those mechanisms.

## What the focused validation established

**Construction is sound within the measured proxy population,with a disclosed anomaly.** We rebuilt immediate within-PA delivery transitions,verified family definitions and unique review keys,and independently replayed regulation inventories without discrepancy. Of425,819 count-timing checks,one raw foul-row anomaly was found. That row is outside the modeled calls,but three later defensive nonrequests in the same PA enter the original cohort. An explicit sensitivity quarantines the whole PA:the association remains+0.13pp[−0.07,+0.33],and the primary defensive forecast results remain effectively unchanged on exactly the same later evaluation rows. The original31,246/93,900 exploration samples remain visible. Complete technical availability/legal eligibility still cannot be authenticated.

**The average association is bounded,but not universally negligible.** Batting+0.02pp[−0.60,+0.64] and defense+0.13pp[−0.07,+0.33] meet the original±1/±0.5-point margins. Batting±0.5 fails;both primary±0.25 tests fail. In absolute terms,the95% intervals allow roughly−6.0 to+6.4 batting requests and−0.7 to+3.3 defensive requests per1,000 opportunities. That is a useful limit,not proof that every remaining effect is too small to matter.

**The flag adds little measured forecasting value.** The identical chronological evaluation samples contain14,574 batting opportunities/995 requests and44,062 defensive/1,180. The baseline/extended primary scores and paired gains are:

'''+pd.DataFrame(gainrows).query("Variant=='current_pitch_baseline'").to_markdown(index=False)+'''

Absolute log-loss gains are about0.000023 batting and−0.0000035 defense. The two-sided conditional95% upper limits correspond to less than0.05% and0.015% of baseline log loss,respectively. The wider paired model-refit ranges have upper percentiles corresponding to about0.094% and0.061% of baseline log loss;they also do not demonstrate a stable useful increment. Brier gains are similarly tiny. No general score-equivalence margin was invented. These are limits for fixed pipelines,not guarantees about all models or future MLB seasons.

**Calibration remains imperfect.** Both role baselines underpredict the later average request rate and have calibration slopes around0.8. The extension scarcely changes those diagnostics. We have not established a deployable request model,let alone an improvement over official Savant metrics. The point of the comparison is incremental feature value on identical rows.

**A small mean does not settle subgroups.** No formal role,direction or late-close interaction survives the five-test Holm correction. Some intervals allow meaningful differences. The late-close analysis is only a pressure proxy;we cannot claim an actual leverage-index result. These unresolved relationships prevent the sweeping conclusion that sequencing never influences challenges.

## Originality and the five substantive questions

1. **Direct prior study?** No exact matching transition-to-request incremental-prediction/equivalence study was located in inspected primary sources. That is provisional novelty,not proof of priority. Sequencing/expectation studies and geometry/context ABS prediction already exist.
2. **Beyond Savant?** We add a focused prior-current feature test and uncertainty analysis,not a replacement for its legal opportunities,expected decisions or value metrics. There was no official per-pitch head-to-head performance comparison.
3. **Meaningful question resolved?** We constrain large average request associations and one model increment. We do not resolve perceptual adaptation,surprise,all specific transitions,or the value of a sequencing strategy. The remaining claim is narrower than the motivating baseball story.
4. **Useful to an MLB analyst?** As a negative feature-screening result,possibly. As a tactical or player-development recommendation,no useful decision improvement has been established. Internal analysts could reproduce this small feature test readily.
5. **Strong undergraduate paper?** It could make a sound methods/equivalence paper if that were the priority. It does not offer the strongest substantive baseball contribution available to us,and dressing it up as a perception finding would exaggerate the evidence.

## Why inventory is the better alternative

Inventory addresses an actual scarce team resource and a direct behavioral tradeoff:how often teams request review,how successful selected requests are,and how many official corrections occur over available opportunities. Existing evidence finds fewer requests with one rather than two remaining(about−1.55pp batting and−1.30pp defense) and higher defensive selected success(+9.49pp[4.45,14.53]). Strict common-context request gaps are much smaller,about−0.37/−0.45pp. Those qualifications are part of the result,not appendices to hide.

The advantage is baseball relevance,not work already invested or a smaller p-value. Inventory has stronger prior-art overlap,and its broad premise is not novel. The defensible contribution is a careful descriptive replication/extension separating **selected accuracy from actual correction rate and opportunity composition**. Endogenous challenge history and unobserved confidence prevent an optimal-saving or causal scarcity claim. Returning to it does not magically establish originality;it gives us a more consequential,coherent measured question for this course.

**Suggested main-paper title:** *Challenge Scarcity and Defensive Selectivity in MLB's ABS System*.

**Central argument:** Raw challenge success cannot be interpreted alone:when inventory is low,requests are rarer and selected defensive success is higher,but those patterns must be evaluated alongside actual correction frequency,context overlap and endogenous game history.

**Focused outline:**(1) Scarce-review question and closest literature;(2) legal-opportunity proxy,original calls and inventory timing;(3) request frequency and selected-success contrasts;(4) observed correction frequency and strict common-context sensitivity;(5) practical interpretation,noncausal limits and independent replication. Use existing evidence;this decision does not authorize another broad inventory search.

Keep #29 as a short validation appendix or separate negative-result note. Its draft abstract and complete numerical package are retained. Do not keep expanding transitions until one becomes significant.

## Independent confirmation

All current results remain exploratory. Neither the July split nor a new model makes these previously inspected observations independent. Preserve all483 protected2026 games assigned to the earlier project. A genuinely independent study would freeze hypotheses,definitions,bounds,model choices and evaluation window before collecting2027 MLB regular-season data,then verify rule/measurement comparability. The size needed for quarter-point batting precision must be planned explicitly;one new season is not guaranteed to resolve it. No future data were collected here.

The decisive assessment is therefore: **do not make #29 the main paper. Its null is legitimate,but its demonstrated contribution is too narrow to carry the larger baseball story we wanted. Return to the inventory selectivity/correction tradeoff with honest replication/extension framing.**
''')
write('README.md','''# Final #29 research validation

**Decision: return to the challenge-inventory project.** #29 remains a defensible bounded validation note,but the new prediction test,unresolved finer effects and limited substantive originality weaken its case as the main paper.

- [Final decision,title,central argument and inventory outline](final_decision.md)
- [Exact research question and hypotheses](research_question.md)
- [Verified literature and motivation](literature_review.md)
- [Reproducible methods and audit](methods.md)
- [Model comparison tables](model_comparison.md)
- [Practical significance,equivalence and interactions](practical_significance.md)
- [Draft abstract for the #29 validation note](draft_abstract.md)
- [Results](results/),[publication figures](figures/),[scripts](scripts/)
- [Verification](logs/final_verification.json)

All483 protected games and all prior research outputs are preserved. This package does not automatically start new inventory modeling or another project search.
''')
dump('logs/decision.json',dict(recommendation='RETURN_TO_INVENTORY',revises_previous='PURSUE29',basis='No established useful prediction increment;coarse equivalence only;subgroups unresolved;small provisional originality beyond existing ABS/sequence work;inventory more substantively useful but replication/extension',protected_outcomes_accessed=False,prior_files_preserved=preserve()))
print('Reports and decisive recommendation written')
