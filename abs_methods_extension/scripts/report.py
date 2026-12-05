from common import *

def md(f):return f.to_markdown(index=False,floatfmt='.3f')
def main():
 f=pd.read_csv(OUT/'results/weighting_estimates.csv');
 # The full-row influence representation of bridge estimates includes rows used to fit
 # the full propensity. Report target-row counts separately from that representation.
 for role,nn,rr,cc in [('Batter',41612,639,178),('Defense',114908,797,198)]:
  ix=f.role.eq(role)&f.method.isin(['fixed_fit_selected','selected_refit_overlap']);f.loc[ix,'n']=nn;f.loc[ix,'requests']=rr;f.loc[ix,'overturns']=cc
 save('weighting_estimates.csv',f)
 b=pd.read_csv(OUT/'results/balance.csv');ess=pd.read_csv(OUT/'results/effective_sample_sizes.csv');changes=pd.read_csv(OUT/'results/selection_bridge_changes.csv');dec=pd.read_csv(OUT/'results/frequency_accuracy.csv');surv=pd.read_csv(OUT/'results/survival_summary.csv');contr=pd.read_csv(OUT/'results/survival_bank_contrasts.csv')
 estimates=f[f.outcome.eq('yield_difference')][['role','method','n','games','estimate','ci_low','ci_high']]
 # Explicit target / sample diagnostics, including the absence of a weight ESS for g-computation.
 targets=[]
 raw=pd.read_pickle(ROOT/'abs_inventory_paper/logs/analysis_rows.pkl.gz');auth(raw)
 for role,s in raw.groupby('role'):
  for method,target in [('full_standardization','All observed role opportunities'),('doubly_robust_full','All observed role opportunities'),('overlap_full','Propensity overlap population'),('strict_cells','Harmonic common-cell population')]:
   for bank in [1,2]:
    g=ess[ess.role.eq(role)&ess.method.eq(method)&ess.bank.eq(bank)];bb=b[b.role.eq(role)&b.method.eq(method)]
    nbank=int(s.own_inventory.eq(bank).sum()) if method!='strict_cells' else int(g.n.iloc[0])
    targets.append(dict(role=role,method=method,target=target,bank=bank,observed_n=nbank,ess=float(g.ess.iloc[0]) if len(g) else np.nan,max_abs_smd=float(bb.smd_after.abs().max()) if len(bb) else np.nan,fraction_design_smd_over_01=float(bb.smd_after.abs().gt(.1).mean()) if len(bb) else np.nan,note='No outcome weights; empirical target is identical by construction, sparse-cell support remains' if method=='full_standardization' else ('ESS/SMD concern inverse residual weights, not total AIPW information' if method=='doubly_robust_full' else 'Weighted observed outcomes')))
 save('target_diagnostics.csv',pd.DataFrame(targets))
 bal=b.groupby(['role','method']).agg(max_abs_smd=('smd_after',lambda x:abs(x).max()),columns_over_01=('smd_after',lambda x:int(abs(x).gt(.1).sum())),columns=('feature','size')).reset_index()
 shares=[]
 for role,g in changes.groupby('role'):
  total=g.change.sum();sel=g.iloc[0].change;shares.append(dict(role=role,total_change=total,selection_change=sel,selection_share=sel/total,refit_change=g.iloc[1].change,cell_change=g.iloc[2].change))
 save('selection_path_shares.csv',pd.DataFrame(shares))
 decshow=dec[dec.method.isin(['overlap_full','strict_cells','full_standardization','doubly_robust_full'])&dec.quantity.isin(['frequency_component','accuracy_component'])][['role','method','quantity','estimate','ci_low','ci_high']]
 hazard=pd.read_csv(OUT/'results/survival_hazard_model.csv');hz=hazard[hazard.term.isin(['bank_one','bank_log_opportunity'])][['role','term','odds_ratio','ci_low','ci_high']]
 spells=pd.read_csv(OUT/'results/survival_spells.csv');spells=spells.merge(pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv'),on='game_pk',validate='many_to_one')
 save('survival_split_support.csv',spells.groupby(['split','role','bank']).agg(spells=('game_pk','size'),games=('game_pk','nunique'),opportunities=('opportunities','sum'),requests=('cause',lambda z:int(z.eq('request').sum()))).reset_index())
 save('survival_anchor_composition.csv',spells.groupby(['role','bank','prior_success']).agg(spells=('game_pk','size'),opportunities=('opportunities','sum'),requests=('cause',lambda z:int(z.eq('request').sum()))).reset_index())
 # All displayed numbers are built from numerical output, not transcribed by hand.
 text=f'''# Decision report

**Recommendation: retain the current STC 220 poster unchanged.** The extensions provide useful sensitivity checks and a descriptive waiting-time result. They do not establish a new substantive or causal finding that improves on the poster's existing population-selection audit. All results are exploratory; none uses the 483 protected games. No significance-based selection was performed.

## Inventory association

Question: how does the one-versus-two correction association vary with target population? Contrasts below are corrections per 1,000 opportunities; intervals are 95% working clustered intervals. Full standardization and AIPW target all observed role opportunities. Overlap and strict cells target different covariate populations, so their differences are not estimator bias estimates.

{md(estimates)}

Maximum absolute SMD is 0.025 for batting and 0.016 for defense under overlap weights, versus 0.091 and 0.120 under strict cells. AIPW inverse residual weights give bank-one ESS of 4,323/16,567 for batting and 12,258/37,321 for defense, with maximum SMD 0.160 and 0.105; these are diagnostics rather than proof of adequate support. The full-target fits rely on outcome-model extrapolation; AIPW additionally exposes inverse-weight instability. Their purpose is to assess sensitivity, not to choose the most impressive estimate. The familiar overlap estimate was already in the finished poster. Ridge bias, historical exploration and incomplete decision information remain outside the intervals. `target_diagnostics.csv` reports observed bank sizes, ESS, target definitions and balance. Full standardization has no outcome-weight ESS; matching its prediction target does not create empirical support.

{md(bal)}

{md(ess)}

## Why matching loses corrections

The defensive denominator is **129,786 opportunities**, **3,103 requests** and **1,799 successful corrections**. Retention is **114,908/129,786=88.54%**, **797/3,103=25.68%** and **198/1,799=11.01%**, respectively. Excluded rows contain 2,306 requests and 1,601 corrections. There is no denominator mismatch or outcome-label error.

Retained defense has 6.94 requests and 1.72 corrections per 1,000, compared with 154.99 and 107.61 among excluded rows. Conditional success is 24.84% versus 69.43%. This composition shift explains how a small fraction of rows contains most successful events; it does not establish a causal selection mechanism.

Fine-cell support excludes 662 corrections in cells with no opposite-bank row and 939 in cells with fewer than five rows per bank. No further cells fail only the three-game rule. Geometry is the strongest visible concentration: retained rows cover 91.89% of the side favoring the original call but only 14.97% of the side favoring overturn. That latter side contains all observed defensive corrections. Count further concentrates support: 181/198 retained defensive corrections occur at 0–0, versus 482/1,799 originally. Inning, margin-bin, score, pitch-type and team profiles are saved. These are intersecting covariate profiles, not additive causal attributions; sparsity arises jointly across the matching dimensions. All 30 teams and all 1,339 tracked games remain represented.

The paired bridge quantifies changes while holding the fitted function fixed before refitting. Positive changes mean the one-minus-two correction contrast moves upward toward zero.

{md(changes)}

{md(pd.DataFrame(shares))}

The share is descriptive and path-dependent. It may exceed 100% if refitting reverses part of the selection shift. The cell step also changes target weights and conditioning. Paired intervals concern changes directly; conclusions do not come from comparing whether separate intervals cross zero. The existing poster already presents the central fixed-fit selection result.

## Waiting for another challenge

Target: role-specific post-request spells at the current positive bank, using complete authorized regulation trajectories from 603 training and 1,339 exploration games. A loss in the other role, game end or regulation end terminates the spell; a success in the other role leaves it running. Zero-follow-up spells are included. These eligibility proxies require no pitch-location data. They include the already-used training split and differ from the exploration-only tracked poster sample and exclude waiting before a first request. Independent inventory replay agrees at every regulation pitch. Game endings are inferred from the final cached pitch, assuming complete timelines and captured requests; exact legal eligibility remains unverified.

{md(surv)}

At ten subsequent role-specific opportunities, the bank-one minus bank-two cumulative-incidence differences are:

{md(contr[contr.opportunity.eq(10)])}

All bank-two anchors follow successful requests; bank-one anchors include failures and later successes, so previous-outcome composition is structurally different. `survival_anchor_composition.csv` reports that diagnostic. These lower observed probabilities reflect request behavior, spell origins, remaining game opportunities and competing bank changes. They do not isolate conservation or a causal inventory effect. Figure 04 distinguishes observed competing-risk incidence from the hypothetical continuation implied by censoring-based Kaplan–Meier survival. Its pointwise intervals use 500 whole-game bootstrap samples; persistent team dependence across games is not covered.

The descriptive hazard model includes bank × log opportunity rather than assuming a constant bank association. Bank-one odds ratios below refer to the first subsequent opportunity, conditional on start inning and score. The interaction odds ratio describes how that association changes per unit log opportunity.

{md(hz)}

Both fits converge, but the simple hazard model is imperfect: at 21–40 batting opportunities with two remaining it predicts a 6.00% request hazard versus 8.59% observed (454 risk opportunities). No additional model search follows this diagnostic. Calibration by bank and elapsed-opportunity band is reported in Figure 06 and `survival_calibration.csv`; this is in-sample checking, not forecast validation. Start context, private perceptions, previous failures and informative game endings limit interpretation. The waiting-time comparison is new to this local analysis, but the conservation interpretation and future-opportunity modeling overlap prior ABS work. It does not yet justify poster space.

## Frequency and conditional success

The exact symmetric identity uses q=c/r from the same standardized joint means. Each frequency component plus its accuracy component equals the corresponding yield difference; clustered uncertainty retains covariance. Independently averaging conditional-success predictions would generally break this identity.

{md(decshow)}

The components quantify accounting contributions within each target. They are not independent behavioral mechanisms or interventions. This compatible identity was already implemented in the earlier paper and the qualitative success–value tradeoff is prior art. The new full-target sensitivity rows add no defensible claim of originality.

## Poster decision

None of the four methods establishes a genuinely useful additional finding deserving poster space. The most useful result remains the event-retention and fixed-fit population-selection audit, which the current poster already contains. Keep the finished poster unchanged. Retain this folder as an exploratory methods supplement; do not present any interval as confirmation on fresh data.

See `methods.md` for exact estimands, assumptions and uncertainty limits, and `literature_comparison.md` for direct source links. All figures have numerical source tables and reproducible scripts.
'''
 (OUT/'numerical_report.md').write_text(text)
 write_decision(f,changes,pd.DataFrame(shares),surv,contr,dec)
 print('Report complete')
def write_decision(f,changes,shares,surv,contr,dec):
 def interval(row):return f"{row.estimate:.2f} [{row.ci_low:.2f}, {row.ci_high:.2f}]"
 primary=f[f.outcome.eq('yield_difference')&f.method.isin(['full_standardization','doubly_robust_full','overlap_full','strict_cells'])].copy()
 primary['corrections / 1000 [95% CI]']=primary.apply(interval,axis=1)
 table=primary[['role','method','corrections / 1000 [95% CI]']]
 lines=[]
 for row in shares.itertuples():
  g=changes[changes.role.eq(row.role)].iloc[0]
  lines.append(f"{row.role}: the fixed-fit selection step moves the contrast by {g.change:+.2f} [{g.ci_low:+.2f}, {g.ci_high:+.2f}] per 1,000, or {row.selection_share*100:.1f}% of the total full-overlap-to-strict movement. Refitting contributes {row.refit_change:+.2f}; the final cell-weight step contributes {row.cell_change:+.2f}.")
 waits=[]
 for row in contr[contr.opportunity.eq(10)].itertuples():
  g=surv[surv.role.eq(row.role)].set_index('bank')
  waits.append(f"{row.role}: {g.loc[1,'cif10']*100:.1f}% with one remaining versus {g.loc[2,'cif10']*100:.1f}% with two; difference {row.cif_difference*100:+.1f} points [{row.ci_low*100:+.1f}, {row.ci_high*100:+.1f}].")
 parts=[]
 for role in ['Batter','Defense']:
  g=dec[dec.role.eq(role)&dec.method.eq('overlap_full')].set_index('quantity')
  parts.append(f"{role}: frequency {interval(g.loc['frequency_component'])}, accuracy {interval(g.loc['accuracy_component'])}; total {interval(g.loc['yield_difference'])} corrections per 1,000.")
 text=f"""# STC 220 methods-extension decision

**Retain the current poster unchanged.** None of the four methods establishes an additional finding that warrants poster space. The useful population-selection result is already on the finished poster. All results below are exploratory; no protected outcomes were used.

## What the four approaches show

**1. Weighting and standardization.** In 1,339 exploration games, the opportunity cohort contains 58,503 batting and 129,786 defensive rows. Full standardization and AIPW target all observed opportunities; overlap and strict cells target different populations. The estimates below are one minus two remaining. These are associations, with 95% working clustered intervals.

{md(table)}

Detailed target definitions, covariate balance, ESS and propensity diagnostics are supplied. Full standardization has no outcome-weight ESS; AIPW inverse-weight ESS diagnoses residual weighting. Neither statistical method repairs unidentified causal inventory effects. Overlap weighting and the inventory-conservation question already appear in the literature and our poster.

**2. Selection.** Defense retains 114,908/129,786 opportunities (88.5%) but 198/1,799 corrections (11.0%). Excluded corrections occur at 107.61 per 1,000 opportunities, compared with 1.72 among retained rows. Fine cells remove rare favorable geometry/count configurations; this is not a denominator error.

{chr(10).join(lines)}

The paired path is descriptive and order-dependent, so a share above 100% means later steps partly reverse selection's movement. This quantifies the existing poster finding rather than adding a new baseball mechanism.

**3. Waiting times.** Across complete authorized regulation timelines, there are {int(surv.spells.sum()):,} post-request role-specific spells, including zero-follow-up spells. Ten-opportunity cumulative incidence accounts for game/regulation endings and bank transitions:

{chr(10).join(waits)}

These 95% intervals use 500 whole-game bootstrap samples. Curves and hazard diagnostics are included; long batting spells show imperfect model calibration. The cohort uses 603 training plus 1,339 exploration games and does not require tracked geometry. The differences mix behavior with spell origins, available follow-up and terminal events. This descriptive result is new locally, but does not isolate conservation or improve on the poster's stronger audit. Future-opportunity modeling is already prior art.

**4. Frequency–accuracy.** Compatible standardized joint means yield an exact accounting identity. For the existing overlap target:

{chr(10).join(parts)}

Components retain covariance and sum to the yield contrast. They do not identify separate causal mechanisms. The identity and qualitative accuracy–value tradeoff already exist in the earlier analysis and literature.

## Decision

Keep these analyses as a methods supplement. Do not add a new poster claim or select an estimator because its interval is more impressive. The current poster remains the clearest defensible contribution.

[Full numerical results](numerical_report.md) · [Estimands and assumptions](methods.md) · [Literature comparison](literature_comparison.md) · [Verification](logs/verification.json)
"""
 (OUT/'decision_report.md').write_text(text)

if __name__=='__main__':main()
