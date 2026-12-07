"""Render the numerical synthesis and figures from saved Phase 2 estimates."""
from pathlib import Path
import os,json
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/stc220-abs-mpl')
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from historical import ROOT,OUT,T,save
F=OUT/'figures'
def read(n):return pd.read_csv(T/(n+'.csv'))
def clean_prose(s):
 import re
 lines=[]
 for line in s.splitlines():
  if not line.startswith('|'):
   line=re.sub(r'(?<=[a-z])(?=\d)',' ',line)
   line=re.sub(r'(?<=\d)(?=[A-DF-Za-df-z])',' ',line)
   line=line.replace('STC220','STC 220')
   line=re.sub(r'\bA(?=\d)','A ',line)
   line=re.sub(r'(?<=[A-Za-z])(?=[+−]\d)',' ',line)
   line=re.sub(r'(?<=pp)(?=\[)',' ',line)
   line=re.sub(r';(?=\S)','; ',line)
   line=re.sub(r',(?=[+−])',', ',line)
   line=line.replace('and#','and #')
  lines.append(line)
 return '\n'.join(lines)
def write(n,s):(OUT/n).write_text(clean_prose(s).strip()+'\n')
def table(f):
 def c(x):return str(x).replace('|','/').replace('\n',' ')
 return '| '+' | '.join(map(c,f.columns))+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(c(x) for x in row)+' |' for row in f.itertuples(index=False,name=None))
def ci(r,scale=100):return f'{r.estimate*scale:+.2f} [{r.ci_low*scale:+.2f}, {r.ci_high*scale:+.2f}]'
def pval(p):return f'{p:.3g}'
def finish(fig,name,caption):
 fig.tight_layout();fig.savefig(F/(name+'.png'),dpi=170,bbox_inches='tight');fig.savefig(F/(name+'.svg'),bbox_inches='tight');plt.close(fig);(F/(name+'.txt')).write_text(clean_prose(caption)+'\n')
def effect_table(x,cols):
 a=x.copy();a['Estimate, pp [95% CI]']=a.apply(ci,axis=1);return a[cols+['Estimate, pp [95% CI]']]
def main():
 F.mkdir(exist_ok=True)
 plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10})
 m=read('matched_score_results');primary=m[m.model.eq('M1_context')];triple=primary[(primary.role=='Defense_minus_Batter')&primary.contrast.eq('late_minus_early_score_gap')].iloc[0]
 gaps=primary[primary.kind.eq('risk_difference')].copy();gaps['Estimate, pp [95% CI]']=gaps.apply(ci,axis=1);gaps['Exploratory p']=gaps.p_exploratory.map(pval)
 gapdisplay=gaps[['role','contrast','Estimate, pp [95% CI]','Exploratory p']]
 probs=primary[primary.kind.eq('standardized_probability')].copy();probs['Probability %, [95% CI]']=probs.apply(lambda r:f'{r.estimate*100:.2f} [{r.ci_low*100:.2f}, {r.ci_high*100:.2f}]',axis=1)
 probabilitytable=probs.pivot(index='contrast',columns='role',values='Probability %, [95% CI]').reindex(['early_trailing','early_leading','middle_trailing','middle_leading','late_trailing','late_leading']).reset_index()
 rob=m[m.contrast.eq('late_minus_early_score_gap')&m.role.eq('Defense_minus_Batter')].copy();rob['Triple difference, pp [95% CI]']=rob.apply(ci,axis=1);rob['Three-way 95% CI, pp']=rob.apply(lambda r:f'[{100*(r.estimate-1.96*r.three_way_se):+.2f}, {100*(r.estimate+1.96*r.three_way_se):+.2f}]',axis=1)
 robdisplay=rob[['model','Triple difference, pp [95% CI]','Three-way 95% CI, pp']]
 deletes=read('exact_cluster_deletions');ds=deletes[deletes.role.eq('Defense_minus_Batter')&deletes.contrast.eq('late_minus_early_score_gap')]
 dt=effect_table(ds,['deleted_type','deleted_cluster'])
 mag=read('matched_magnitude_sensitivity');magdisplay=effect_table(mag[mag.contrast.eq('late_minus_early_score_gap')],['model','role'])
 target=read('value_target_sensitivity');targetdisplay=effect_table(target[target.contrast.eq('late_minus_early_score_gap')],['model','role'])
 align=read('matched_historical_value_alignment');ad=align[align.phase.isin([0,2])].copy();ad['Call-reversal win stake (pp)']=(100*ad.wp_stake).round(3);ad['Run stake']=(ad.run_stake).round(4)
 ad=ad[['role','phase','status','Call-reversal win stake (pp)','Run stake']]
 warning=json.loads((T/'value_held_support_warning.json').read_text())
 dec=read('success_decomposition');decall=dec[dec.population.eq('All')].copy();decall['Late − early success, pp [95% CI]']=decall.apply(ci,axis=1);decd=decall[['role','component','Late − early success, pp [95% CI]']]
 order=read('decomposition_order_sensitivity');orr=order[order.population.eq('All')].groupby(['role','component']).estimate.agg(['min','max']).reset_index();orr[['min','max']]=(orr[['min','max']]*100).round(2);save('decomposition_order_ranges_pp',orr)
 quality=read('opportunity_value_quality');validation=read('historical_wp_validation');cal=read('historical_wp_calibration');hist=json.loads((T/'historical_manifest.json').read_text())
 geometry=read('geometry_selection_targets');geomprog=geometry[geometry.contrast.eq('late_minus_early_score_gap')];geod=effect_table(geomprog,['model','role'])
 coef=read('formal_coefficient_interactions');coefd=coef[coef.scale.eq('Wald chi square')][['model','estimate','degrees_of_freedom','p_exploratory']].copy();coefd=coefd.round({'estimate':3});coefd.p_exploratory=coefd.p_exploratory.map(pval)
 common=read('common_actor_target');commontrip=common[common.role.eq('Defense_minus_Batter')&common.contrast.eq('late_minus_early_score_gap')].iloc[0]
 valuechange=read('value_adjustment_change');vc=effect_table(valuechange,['comparison'])
 inventory=read('fixed_inventory_targets');invdisplay=effect_table(inventory[inventory.contrast.eq('late_minus_early_score_gap')],['model','role'])
 # Figure 1: primary contrasts and probabilities.
 colors={'Batter':'#167d8d','Defense':'#b95a32'};fig,axs=plt.subplots(1,2,figsize=(10.5,4))
 for role,color in colors.items():
  q=primary[primary.role.eq(role)&primary.contrast.isin(['early_lead_minus_trail','middle_lead_minus_trail','late_lead_minus_trail'])]
  axs[0].errorbar(range(3),q.estimate*100,yerr=q.se*196,fmt='o-',color=color,label=role,capsize=3)
  for status,style in [('trailing','--'),('leading','-')]:
   q=probs[probs.role.eq(role)&probs.contrast.str.endswith(status)]
   axs[1].plot(range(3),q.estimate*100,style+'o',color=color,label=role+' '+status)
 axs[0].axhline(0,color='gray',lw=1);axs[0].set(ylabel='Leading − trailing challenge rate (pp)',title='Matched score, common context');axs[0].legend()
 axs[1].set(ylabel='Standardized challenge probability (%)',title='Predicted request rates');axs[1].legend(fontsize=8)
 for ax in axs:ax.set(xticks=range(3),xticklabels=['Early','Middle','Late'])
 finish(fig,'01_adjusted_role_interaction','M1, exploration games only. Equal weights for score magnitudes1–3 and common within-role pitch/player/count/inventory targets. Early1–3; late7–9 top /7–8 bottom for common structural half-inning support. Left: pointwise game/actor 95% intervals. These are adjusted associations, not causal effects.')
 # Figure 2: all fixed primary model sensitivities and exact deletions.
 rr=rob[~rob.model.eq('M2_value_values_held')].copy();r2=pd.concat([rr[['model','estimate','se']],pd.DataFrame([dict(model='Common-actor target',estimate=commontrip.estimate,se=commontrip.se)])],ignore_index=True)
 labels={'M1_context':'M1: context / location','M1_context_late7_8':'M1: late innings 7–8 only','M2_value':'M2: consistent historical values','M3_close_fit':'M3: close-score fit','M4_buffer_shrink':'M4: buffer / shrinkage stress'}
 r2['label']=r2.model.map(labels).fillna(r2.model)
 fig,ax=plt.subplots(figsize=(8.3,4));q=r2.iloc[::-1];ax.errorbar(q.estimate*100,range(len(q)),xerr=q.se*196,fmt='o',color='#167d8d',capsize=3);ax.set(yticks=range(len(q)),yticklabels=q.label,xlabel='Role difference in early-to-late score-gap change (pp)',title='Joint interaction across fixed specifications');ax.axvline(0,color='gray',lw=1)
 finish(fig,'02_interaction_robustness','All estimates are exploratory with pointwise game/actor intervals, conditional on penalties and historical rulers. M4 has a different buffered target; M3 changes fitting sample. The unsupported values-held comparison is presented separately in results.md, not treated as the same estimand.')
 # Figure 3: independent historical value alignment.
 fig,axs=plt.subplots(1,2,figsize=(10,3.8))
 for ax,role in zip(axs,['Batter','Defense']):
  for status,color,style in [('Leading','#167d8d','-'),('Trailing','#b95a32','--')]:
   q=align[align.role.eq(role)&align.status.eq(status)];ax.plot(q.phase,q.wp_stake*100,style+'o',color=color,label=status)
  ax.set(xticks=range(3),xticklabels=['Early','Middle','Late'],ylabel='Modeled win stake of call reversal (pp)',title=role);ax.legend()
 finish(fig,'03_independent_value_alignment','Independent 2021–24 RE/WP ruler, validated on2025; no2026 challenge outcomes fit these values. Same matched score magnitudes and context as primary targets. Stakes exclude overturn probability and future inventory cost and do not measure attainable wins gained. Historical-ruler uncertainty is not shown.')
 # Figure 4: all three fixed near-boundary target strata, including favorable.
 fig,axs=plt.subplots(1,2,figsize=(10.5,3.8));orderlabels=['geometry_unfavorable_near','geometry_tracking_buffer','geometry_favorable_near'];geolabel=['Unfavorable: −3 to −0.5 in','Tracking buffer: ±0.5 in','Favorable: +0.5 to +3 in']
 for ax,role in zip(axs,['Batter','Defense']):
  q=geomprog[geomprog.role.eq(role)].set_index('model').reindex(orderlabels);ax.errorbar(q.estimate*100,range(3),xerr=q.se*196,fmt='o',color=colors[role],capsize=3);ax.axvline(0,color='gray',lw=1);ax.set(yticks=range(3),yticklabels=geolabel,xlabel='Late − early change in leading/trailing gap (pp)',title=role)
 finish(fig,'04_geometry_selection','Secondary standardized targets under the same fixed M1 fit; all three designated near-boundary strata shown. Geometry favorable/unfavorable is an analyst estimate and never an official ruling on an unreviewed pitch. Pointwise game/actor intervals. Larger risk differences in favorable strata partly reflect different baseline request rates.')
 # Figure 5: decomposition and residual.
 comps=['location','inventory','count','game_state','Residual association / model error','Observed late-minus-early success'];names=['Location','Inventory','Count','Game state','Residual','Observed gap']
 fig,axs=plt.subplots(1,2,figsize=(11,4.3))
 for ax,role in zip(axs,['Batter','Defense']):
  q=decall[decall.role.eq(role)].set_index('component').reindex(comps)
  ax.bar(range(6),q.estimate*100,color=['#167d8d','#bd7435','#84979b','#746d99','#bd655d','#333333']);ax.errorbar(range(6),q.estimate*100,yerr=q.se*196,fmt='none',color='#222222',capsize=2);ax.axhline(0,color='gray',lw=1);ax.set(xticks=range(6),xticklabels=names,ylabel='Late − early success (pp)',title=role);ax.tick_params(axis='x',rotation=35)
 finish(fig,'05_success_composition','May–September exploration challenges only; nuisance fits use204 hitter /261 fielding pre-May training challenges. Shapley allocation across location/inventory/count/game-state predictive blocks, plus residual. Components sum to observed gap; intervals are joint training-fit/target influence clustered by game/actor. This is descriptive accounting, not causal mediation.')
 # Figure 6: calibration and within-person support.
 fig,axs=plt.subplots(1,2,figsize=(10,4));q=cal[cal.year.eq(2025)];axs[0].plot([0,1],[0,1],color='gray',lw=1);axs[0].plot(q.predicted,q.observed,'o-',color='#167d8d');axs[0].set(xlabel='Predicted home-win probability',ylabel='Observed historical home-win fraction',title='Independent 2025 calibration',xlim=(0,1),ylim=(0,1))
 support=read('four_cell_actor_support')
 for role,color in colors.items():
  q=support[support.role.eq(role)];axs[1].plot(q.min_each,100*q.actors/q.all_actors,'o-',color=color,label=role)
 axs[1].set(xticks=[1,5,10],xlabel='Minimum opportunities in each of four cells',ylabel='Actors with all four cells (%)',title='Early/late × leading/trailing support');axs[1].legend()
 finish(fig,'06_validation_and_support','WP model trained2021–24;2025 calibration uses702,460 regulation states in2,425 retained games. It is a descriptive pitch-weighted check, not validation of hypothetical win differences. Four-cell support uses exploration actors, margins1–3, early1–3/late7–9; no reserved games.')

 results=f'''
# Phase 2 numerical results

**The score × progression × role interaction is supported as an exploratory association.** At matched score magnitudes, the early-to-late change in the leading–trailing gap is negative for hitters and positive for defense. Their joint difference is **{ci(triple)} percentage points**, exploratory p={pval(triple.p_exploratory)}. This survives fixed score, geometry and cluster checks. It does not establish irrationality or a causal score effect.

**The practical contribution is narrower than a behavioral mechanism.** Historical call-reversal win stakes change in the same qualitative directions, while run stakes at identical counts/base/out states do not. The data support a manageable descriptive extension about game-state-dependent allocation and selection, without showing that any proposed strategy gains wins. The [recommendation](recommendation.md) is to modify the question and proceed only with that bounded scope.

## 1. Formal role interaction

The models use 58,620 hitter and 130,100 fielding opportunities in 1,339 exploration games. Standardization uses 29,942 and 67,034 non-tied opportunities at margins1–3, with equal weights for magnitudes and common within-role context. Late comparisons avoid impossible leading-home bottom-ninth states. These are different estimands from the original unbalanced whole-season averages.

{table(probabilitytable)}

{table(gapdisplay)}

The primary Ψ contrast is `(defense late−early score gap) − (hitter late−early score gap)`. Its game/actor interval is {ci(triple)} pp; using three-way game/actor/pitcher clustering gives [{100*(triple.estimate-1.96*triple.three_way_se):+.2f}, {100*(triple.estimate+1.96*triple.three_way_se):+.2f}] pp. This calculation includes shared-game and shared-person cross-role covariance. It does not infer interaction by comparing separate significance labels.

![Adjusted probabilities and score gaps](figures/01_adjusted_role_interaction.png)

The late leading-minus-trailing differences are about **13.8 fewer hitter requests and9.0 more fielding requests per1,000 opportunities**. Relative to the trailing standardized rates, those are about20% fewer hitter and30% more fielding requests. The difference between role-specific early-to-late changes is23.2 per1,000 [12.9,33.5]. These are moderate differences in request allocation within the defined close-score target. Their effect on net team value remains unidentified. They should not be scaled into extra wins by multiplying by average stakes.

Joint coefficient tests of role differences in the middle/late score terms provide a separate, log-odds-scale check:

{table(coefd)}

The M2 coefficient test concerns residual terms at fixed value covariates and is not the same estimand as state-consistent risk contrasts. All tests are exploratory; no candidate-selection or phase-refinement adjustment creates independent confirmation.

## 2. Robustness and common support

{table(robdisplay)}

M1/M2 use the same fitting population. M3 restricts fitting to ties and margins within three runs. M4 excludes missing/half-inch-buffer geometry and increases player shrinkage, changing both fit and target. Its direction is retained, with a smaller point estimate. The7–8-only contrast shows that the interaction is not solely a ninth-inning endpoint artifact.

![Fixed specification sensitivity](figures/02_interaction_robustness.png)

Each absolute magnitude is also compared with its exact opposite sign:

{table(magdisplay)}

There are453 hitters and95 receivers with at least one opportunity in every early/late×leading/trailing cell;260 and90 have at least five. The five-per-cell common-actor target gives a triple contrast of **{ci(commontrip)} pp**. This checks stable actor support without claiming an unpenalized within-person experiment.

All30 teams and all eligible actor clusters receive an influence-deletion diagnostic. Exact refits remove the two extreme teams and the most influential eligible actor:

{table(dt)}

Those refits retain the pattern. The full scan is an approximation and is labeled as such; it is not30 exact team refits. Actor671056 is treated by stable ID, without a name-based join. No result is dropped for being unfavorable.

## 3. Is the difference strategically meaningful?

A54-parameter historical win model is fitted on2021–24 and checked on2025, independently of2026 challenge behavior. In2025 its Brier score is{validation.loc[validation.year.eq(2025),'brier'].iloc[0]:.4f} and log loss{validation.loc[validation.year.eq(2025),'logloss'].iloc[0]:.4f}; average predicted home-win probability is{validation.loc[validation.year.eq(2025),'mean_prediction'].iloc[0]*100:.2f}% versus{validation.loc[validation.year.eq(2025),'home_win_fraction'].iloc[0]*100:.2f}% observed in the retained pitch-state population. Calibration is useful but imperfect, and does not validate every hypothetical call reversal.

Two of288 historical run-stake states are negative before truncation. Negative modeled win stakes occur on277/58,620 hitter opportunities(0.47%) and2,157/130,100 fielding opportunities(1.66%) in exploration; those values are set to zero and retained in the quality audit. They reflect imperfections in the run/half-inning transition ruler. The resulting value alignment is a model-dependent diagnostic, not an official win-value label.

![Historical calibration and player support](figures/06_validation_and_support.png)

The table compares the **potential win-probability change if a call were reversed**, holding counts/base/out/pitch composition fixed. It excludes overturn probability and the future value of inventory.

{table(ad)}

Run stakes are constant across assigned score and phase by construction at the common target. In late states, hitter reversal stakes are about1.71 win-probability points when trailing versus1.01 when leading. Defensive stakes are2.31 when leading versus1.24 when trailing. This independently derived direction agrees with the observed request asymmetry. It is consistent with a strategic-value interpretation; it is not proof that players perceive or optimize those values.

![Independent win-value alignment](figures/03_independent_value_alignment.png)

Adding value controls and recomputing them consistently with assigned game states gives a triple contrast of+2.65 pp[+1.62,+3.67], compared with+2.32 pp initially. That persistence includes the value pathway and is not evidence of irrational behavior unexplained by value. Holding value covariates fixed instead gives−0.42 pp[−2.83,+2.00], a wide residual interval crossing zero. Paired changes relative to M1 are:

{table(vc)}

**Do not interpret the apparent attenuation as a causal explanation.** Score and phase help determine win value, so fixed-value score/phase assignments can contradict the value model. Across the designated assignments, mean absolute pre-win-probability discrepancy is{100*warning['weighted_mean_absolute_preWP_discrepancy']:.1f} points;{100*warning['mean_fraction_discrepancy_gt10pp']:.1f}% differ by more than10 points. There is no independently identified “score effect holding strategic value unchanged” here. The residual is also too imprecise to rule out substantial behavior differences.

Reference high/low-stake and competitive-WP targets show:

{table(targetdisplay)}

The pattern appears in both high- and low-stake targets, so it is not restricted to the high group. Separate intervals do not prove an interaction between value strata. Actual competitive/decided-state frequencies and corrected-win accounting are in [observed_strategic_states.csv](tables/observed_strategic_states.csv); those raw comparisons remain composition-confounded. The stake is not conventional leverage index, and no net policy-value improvement is estimated.

Fixed-inventory targets show that the role/progression pattern is not eliminated by assigning the same available inventory:

{table(invdisplay)}

Inventory remains endogenous to earlier calls and decisions. The models cannot tell whether retaining an extra challenge was worth more than a particular forgone correction. Position-player/outage exclusions remain incomplete, especially in extreme score states. The close-score fit is reassuring but does not independently verify every pitch's legality.

## 4. #62: a coherent selection extension, with limits

Late request selection changes in the same score/role directions. For pitches estimated0.5–3 inches **unfavorable** to the challenging side, raw hitter request rates rise3.67%→6.08% when leading and3.32%→7.80% when trailing. Fielding rates rise2.15%→8.19% when leading and3.20%→4.98% when trailing. These are all-opportunity denominators, not a histogram of chosen challenges. They are unadjusted and use an estimated geometric classification.

Among actual fielding requests, the leading-side estimated-unfavorable share rises20.3%→41.3%, and success falls68.8%→47.0%. The trailing fielding share rises26.7%→36.7%, with success63.2%→54.2%. Hitters also select less favorable locations late, particularly when trailing. Full phase/status/inventory and pitch-composition tables are retained.

The same M1 model is standardized within all three designated near-boundary strata:

{table(geod)}

![Score progression by geometry stratum](figures/04_geometry_selection.png)

Effects are present on both favorable and unfavorable estimated opportunities and are larger in probability points on favorable strata, which have different baseline rates. Thus the result is not simply “teams start making bad challenges.” A late change in selection can lower success while also increasing capture of genuine estimated mistakes. Official outcomes are observed only for actual requests; no geometric stratum establishes players' private certainty or perception.

## 5. Decomposition of the success-rate decline

To avoid using future training outcomes in a prospective nuisance predictor, this new calculation trains success models only on pre-May training requests (204 hitter,261 defense) and evaluates May–September early/late exploration requests (1,459 and1,704). Its sample differs from the original full-season rates. Observed success falls53.83%→46.21% for hitters and67.08%→49.17% for defense.

{table(decd)}

The four model-based Shapley components sum to “All measured composition.” Adding residual association/model error reproduces the observed decline. Location contributes the clearest negative component on defense; hitter components are noisier and inventory/location overlap affects allocation. Order-specific component ranges, in percentage points, are:

{table(orr)}

![Descriptive success decomposition](figures/05_success_composition.png)

The full composition term is−8.47 pp for hitters against a−7.62-pp observed gap, leaving+0.85 pp[−1.78,+3.48]. For defense it is−14.80 pp against−17.91 observed, leaving−3.11 pp[−5.98,−0.25]. The remaining defensive decline is not forced to zero and should not be hidden. It can reflect working-model calibration error, shrinkage, unmeasured selection or measurement problems; it does not establish deteriorating perception. Percentage “explained” shares would obscure offsetting components and model dependence.

#7 and#62 therefore fit one descriptive question: **how score and progression alter which available calls receive requests, and how that selection changes apparent accuracy.** The decline in conditional success is a consequence of the chosen request population in this accounting, not a demonstrated cause of score-dependent behavior. Neither direction of causation is identified.

## 6. Findings we can defend

1. There is an exploratory joint score×progression×role association at matched magnitudes, robust to the designated checks.
2. Late differences of roughly9–14 requests per1,000 opportunities are material to usage, while net run/win benefits remain unmeasured.
3. Independent historical win stakes align with the role asymmetry; run stakes alone cannot supply that score/phase distinction at a fixed count/base/out target.
4. Changing measured selection accounts for much of the raw success decline under a declared model, with uncertainty and a remaining defensive residual.
5. Existing work already models roles, score, inning, inventory and selection. Our contribution is a bounded formal contrast, common-support/value audit and coherent accounting extension—not discovery of loss aversion or a new optimal strategy.

See [literature_gap.md](literature_gap.md), [methods.md](methods.md) and [recommendation.md](recommendation.md). Every test is exploratory. All483 reserved games remain untouched.
'''
 write('results.md',results)
 recommendation=f'''
# Recommendation: modify the question and proceed with bounded scope

**There is enough evidence for a manageable STC220 replication-and-extension project. There is not enough evidence for a novel psychological mechanism, an optimal challenge policy or a claim of attainable wins gained.** Keep the formal role/progression finding, make independent win-value alignment and opportunity selection the interpretation, and remove “leading causes conservatism” from the hypothesis.

Suggested question: **How does the leading–trailing gap in ABS use change across game progression by role, and how does that allocation align with call-reversal win stakes and the composition of chosen challenges?**

## Answers to the five decision questions

**1. Is the score × inning × role interaction statistically supported?** Yes, within the already explored sample and fixed specification. The joint early-to-late role difference is{ci(triple)} pp (exploratory p={pval(triple.p_exploratory)}). The7–8-only, exact score-magnitude, common-actor, close-fit, buffered, three-way covariance and selected exact deletion checks retain its direction. This is not independent confirmation or a causal lead effect.

**2. Are effects practically meaningful?** They are meaningful as request allocation: late leading-minus-trailing gaps are about13.8 fewer hitter and9.0 more fielding requests per1,000 opportunities. Net baseball value is unresolved. Independent win stakes offer a relevant benchmark, but private overturn confidence and future inventory cost are missing. We cannot say a team should change behavior or would gain a specified number of runs/wins.

**3. Does late-game selection provide a coherent extension?** Yes, descriptively. Requests on marginal/unfavorable estimated locations increase late in different score states by role; conditional success then changes with request composition. The new chronological decomposition retains a defensive residual rather than claiming complete explanation. Selection does not establish perceptual deterioration, nor prove that lower success reflects poor strategy. Both favorable and unfavorable opportunities show behavioral changes.

**4. What is novel?** A bounded empirical extension: the joint matched-magnitude role/progression contrast, a common ninth-inning support correction, dependence-aware uncertainty, an independent historical win-stake comparison, and explicit separation of allocation from conditional accuracy. Prior researchers already model offense/defense, score, inning, count, inventory and correction values. We did not locate the exact combined estimand in inspected methods; that is not proof of priority or publication-level novelty. A new interaction alone is insufficient.

**5. Pursue, modify or abandon?** **Modify, then proceed as a descriptive replication and extension if that meets the course's contribution standard.** Abandon the proposed loss-aversion/conservatism interpretation. If the instructor requires a clearly new mechanism or a demonstrated team-policy improvement, pivot now: this dataset cannot identify those claims without substantial additional data or assumptions. Do not spend weeks searching for a residual significant coefficient after value adjustment.

## Concrete final-project scope

- Freeze the single primary joint risk contrast, exact target weights, score magnitudes, half-inning support rule, geometry definition and fixed model pair.
- Resolve legal eligibility as far as feasible, especially position-player pitching and technical outages. Review source-score flags and final feed completeness before claiming a season census.
- Use the historical win model as an explicitly approximate state-value ruler. Retain its calibration, transition assumptions, negative-stake diagnostics and model-dependence discussion. Avoid describing value-held extrapolations as causal explanation.
- Keep the selection decomposition as one complementary section, with raw and adjusted rates, all four components, order sensitivity and the residual. Do not expand into a perception model or dynamic optimizer.
- Obtain instructor feedback on the bounded novelty claim, then preregister a future-season replication. The483 reserved games belong to the earlier confirmatory analysis and cannot validate this refined question.

The useful message for analysts is that challenge success rate alone can misdescribe allocation: score/role states with greater correction stakes can draw different selections. Our evidence quantifies that association and its limits; it does not supply a new team playbook.
'''
 write('recommendation.md',recommendation)
 print('Generated results, recommendation and six PNG/SVG figures.')
if __name__=='__main__':main()
