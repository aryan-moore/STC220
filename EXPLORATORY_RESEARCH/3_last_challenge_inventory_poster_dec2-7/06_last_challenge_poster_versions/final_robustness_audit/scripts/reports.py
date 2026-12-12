from common import *
a=pd.read_csv(OUT/'results/matching_sensitivity.csv');ess=pd.read_csv(OUT/'results/effective_sample_sizes.csv')
inf=pd.read_csv(OUT/'results/influence_concentration.csv');cl=pd.read_csv(OUT/'results/cluster_influence.csv')
de=pd.read_csv(OUT/'results/composition_decompositions.csv');dist=pd.read_csv(OUT/'results/raw_weighted_covariates.csv')
def write(name,text):(OUT/name).write_text(text.strip()+'\n')
def tab(df):return df.to_markdown(index=False,floatfmt='.3f')
d=a[a.role.eq('Defense')];orig=d[d.rule.eq('F5')].iloc[0]
tables=[]
for role in ['Batter','Defense']:
 t=a[a.role.eq(role)].copy();t['Opportunities']=t.apply(lambda r:f'{r.retained_n:,} ({100*r.opportunity_retention:.1f}%)',axis=1)
 t['Corrections']=t.apply(lambda r:f'{r.retained_corrections:,}/{r.total_corrections:,} ({100*r.correction_retention:.1f}%)',axis=1)
 t['Restricted contrast [95% CI]']=t.apply(lambda r:f'{r.contrast:+.2f} [{r.ci_low:+.2f}, {r.ci_high:+.2f}]',axis=1)
 t['Paired change [95% CI]']=t.apply(lambda r:f'{r.paired_change:+.2f} [{r.paired_ci_low:+.2f}, {r.paired_ci_high:+.2f}]',axis=1)
 tables.append('## '+('Batting' if role=='Batter' else 'Defense')+'\n\n'+tab(t[['rule','Opportunities','Corrections','Restricted contrast [95% CI]','Paired change [95% CI]']]))
rates=a[['role','rule','retained_rate','excluded_rate','retained_excluded_rate_ratio','max_abs_smd']]
rateci=pd.read_csv(OUT/'results/retained_excluded_rate_intervals.csv')
rateci['Ratio [95% CI]']=rateci.apply(lambda r:f'{r.rate_ratio:.4f} [{r.rr_ci_low:.4f}, {r.rr_ci_high:.4f}]',axis=1)
rates=rates.merge(rateci[['role','rule','Ratio [95% CI]']],on=['role','rule'],validate='one_to_one')
write('matching_sensitivity.md',f'''
# Matching sensitivity audit

**The qualitative event-retention result survives all nine predefined rules in both roles. Its exact size and the restricted correction contrast depend on the specification.** This is sensitivity within already explored observations, not nine independent replications.

The protocol was frozen before computing alternative-mask outcomes; its hash is in `logs/input_manifest.json`. Fine-grid minimum counts of 3, 5 and 10, medium margin bins at those counts, inning bands, pooled score, and combined wider bins/inning bands were all reported. Every rule retains exact count/stance and at least three distinct games in each bank. F5 is the original primary reference. See `protocol.md` for complete cutpoints and rationale.

Across defensive rules, opportunity retention is **{100*d.opportunity_retention.min():.1f}-{100*d.opportunity_retention.max():.1f}%**, versus **{100*d.correction_retention.min():.1f}-{100*d.correction_retention.max():.1f}%** of corrections. Every rule retains most opportunities and excludes most corrections. The coarsest IM5 rule nevertheless retains 842 corrections rather than the original 198: saying matching always removes approximately 90% of corrections would be false. The restricted contrasts range from **{d.contrast.min():+.2f} to {d.contrast.max():+.2f} per 1,000**, compared with original full overlap -5.41. Every magnitude is smaller than the full contrast, but a claim that restricted contrasts are always approximately zero is unsupported.

The paired increase ranges from **{d.paired_change.min():.2f} to {d.paired_change.max():.2f} per 1,000**. Every defensive paired working 95% interval is above zero; the smallest lower endpoint is {d.paired_ci_low.min():.2f}. These are pointwise conditional intervals, not a simultaneous band or a post-selection confirmation guarantee. The prerecording covers only this audit, after earlier exploration.

The weighting function is the saved bank-propensity fit, not an outcome regression. Original coefficients, feature basis, ridge penalty and observed outcomes are unchanged. Original overlap weights are restricted and renormalized within bank. Fit-aware influence calculations include original fitted-coefficient and empirical target variation, with paired covariance, the original cluster candidates and t(29). Mask selection, preprocessing, shrinkage bias and historical research selection remain outside coverage. There is no new propensity/outcome fit and no paired bootstrap. F5 reproduces the prior point estimates, influences and SEs numerically.

{chr(10).join(tables)}

## Event rates and balance

Rates below are raw observed corrections per 1,000 opportunities in the retained or excluded sample. Their ratio is a descriptive cohort contrast, not a causal risk ratio. In every rule, excluded opportunities have a much higher observed correction rate. Ratio intervals use joint raw-rate influences, the same cluster candidates and t(29), transformed on the log scale. Full rate-level intervals are in `results/retained_excluded_rate_intervals.csv`. All are working intervals conditional on the support mask, not intervals incorporating its adaptive selection. Full feature balance uses the original full-role pooled within-bank SD, fixed across rules. Maximum absolute SMD for defensive same-fit targets is 0.015-0.018; batting is 0.028-0.042. These diagnostics concern measured feature balance, not legal eligibility or causal identification.

{tab(rates)}

Bank-specific row ESS, correction-weight ESS, observed correction counts, retained weight mass and maximum normalized weights are in `results/effective_sample_sizes.csv`:

{tab(ess[['role','rule','bank','n','ess','corrections','correction_weight_ess']])}

Correction-weight ESS measures concentration of weighted observed corrections. Neither ESS is a count of independent observations. Detailed feature-level diagnostics are in `results/balance.csv`. Figure 1 displays the defensive retention and contrast together. The narrow conclusion is robust within this grid: high retained-row coverage can coexist with low event coverage. The exact 11.0% correction retention and -0.44 contrast describe F5 only.
''')

summ=[]
for role in ['Batter','Defense']:
 for unit in ['game_pk','pitcher','catcher','team']:
  q=inf[inf.role.eq(role)&inf.unit.eq(unit)];full=q[q.quantity.eq('full')&q.top.eq(1)].iloc[0];change=q[q.quantity.eq('change')&q.top.eq(1)].iloc[0]
  five=q[q.quantity.eq('change')&q.top.eq(5)].iloc[0]
  summ.append(dict(role=role,unit=unit,clusters=full.clusters,full_deletion_range=f'[{full.deletion_min:.3f}, {full.deletion_max:.3f}]',
                   change_deletion_range=f'[{change.deletion_min:.3f}, {change.deletion_max:.3f}]',
                   top1_absolute_change_share=change.absolute_contribution_share,top5_absolute_change_share=five.absolute_contribution_share,
                   top5_squared_change_influence_share=five.squared_influence_share))
top=cl[cl.role.eq('Defense')&cl.unit.eq('team')].sort_values('change_influence',key=abs,ascending=False).head(10)
write('influence_audit.md',f'''
# Game team and participant influence

**No individual game, pitcher, recorded catcher or eligible team reverses the negative full defensive contrast or positive paired restriction shift in fixed-weight, fixed-mask deletion diagnostics. Team and catcher dependence still matters.** These are sensitivity diagnostics in the explored cohort, not independent validation or exact estimator refits.

For defense, dropping one game at a time gives full contrasts from -5.509 to -5.303 and paired shifts from +4.890 to +5.072 corrections per 1,000. Dropping one eligible team gives full contrasts from -5.708 to -5.045 and shifts from +4.667 to +5.257. Every deletion is reported in `results/cluster_influence.csv`; none is removed from the main analysis.

The five largest game contributions account for 2.52% of absolute paired-shift contribution mass and 6.23% of the squared one-way game influence mass. The five largest teams account for 36.30% of absolute shift contribution mass and 47.36% of squared team influence mass. The largest single team accounts for 11.43% of squared team influence mass. The five largest catchers account for 33.89% of squared catcher influence mass. Thus the result is not a single-game artifact, but calling team/participant dependence negligible would be misleading. Squared influence shares concern one-way cluster variability; they do not partition the final maximum-candidate multiway variance.

Point contributions are signed weighted correction numerators divided by their bank denominators. They sum to the full or restricted contrast; their difference sums to the paired shift. Centered estimator influences include fitted-propensity derivatives and concern perturbation sensitivity. Their signed sum is approximately zero, so treating a few influences as a percentage of the estimated effect would be invalid. Concentration instead uses absolute point-contribution mass and squared cluster influence mass, with denominators stated.

## Complete deletion range summaries

{tab(pd.DataFrame(summ))}

Shares are proportions. The deletion calculation holds the full fitted function and original F5 mask fixed and renormalizes remaining weights. It removes rows for one recorded pitcher, catcher, eligible team, or game; deleting an eligible team does not remove every opponent opportunity in its games. A game-level deletion removes all role observations from that game. These definitions are separate perturbations, not exchangeable repetitions.

The CSV also reports first-order fit-aware deletion approximations, scaled by the omitted row fraction. They are labeled approximations and do not rebuild support or refit identity coefficients. Full refits for all clusters were not performed. Consequently, the correct conclusion is bounded: **no single recorded cluster overturns these point conclusions under frozen weights and support**.

## Largest defensive team influences on the paired change

{tab(top[['cluster','n','full_contribution','change_contribution','change_influence','deleted_full_fixed_weights','deleted_change_fixed_weights']])}

Full rankings for all 1,339 games, 802 defensive pitchers, 110 recorded catchers and 30 eligible teams are in the CSV. Batting includes 791 pitchers, 110 catchers and 30 teams. Figure 2 displays deletion ranges, which are not confidence intervals.
''')

key=de[((de.role.eq('Batter'))&de.outcome.eq('request'))|((de.role.eq('Defense'))&de.outcome.isin(['yield','success']))]
write('raw_vs_adjusted_explanation.md',f'''
# Explaining raw and adjusted comparisons

**The discrepancies have a defensible reweighting explanation. They are changes in the covariate distribution represented by an observational comparison, not evidence that adjustment recovered a league-wide or causal truth.** The raw batting request contrast is +1.48 per 1,000 with CI [-2.67, +5.64], so its positive point sign was not a precise positive association. The overlap contrast is -15.87 [-20.22, -11.51]. Defensive success changes from +0.44 [-3.69, +4.58] to +9.41 [+5.37, +13.46] percentage points; defensive correction yield changes from -3.10 [-4.72, -1.47] to -5.41 [-6.78, -4.04] per 1,000.

## Why the batting request sign changes

The one-challenge bank occurs much later in games: 50.1% of its raw batting opportunities occur in innings 7-9, versus 20.6% with two remaining. Request frequency is generally higher late in the observed data. The overlap weighting moves both banks to approximately 40.5% late-inning opportunities. It therefore downweights the late-heavy composition of bank one and upweights late opportunities with two remaining. Within the weighted comparable innings, the one-bank request rate is generally lower. Other covariates also change within innings, so inning alone is not a complete explanation.

The exact raw-to-overlap movement is -17.35 requests per 1,000. A symmetric decomposition by inning assigns -11.69 to changes in inning shares and -5.66 to changes in the within-inning weighted means. The former is approximately 67.4% of the net movement under this partition. This percentage is a descriptive decomposition, not a uniquely identified causal contribution. A partition by count or geometry produces a different allocation, with other covariate changes residing within its groups.

## Why adjusted defensive success differs by 9.41 points

Bank-one selected success changes only from 58.31% raw to 58.82% weighted. Bank-two success changes from 57.87% to 49.41%. The larger adjusted difference therefore mostly reflects a change in the represented bank-two requests, rather than evidence that one-bank players became much more accurate.

Among actual defensive requests, the fraction on the reconstructed overturn-favoring side changes from 58.45% to 58.95% for one remaining, and from 57.87% to 49.41% for two. Geometry almost determines the observed reviewed ruling, so this selected-request composition accounts arithmetically for nearly all of the raw-to-adjusted success movement when partitioned by geometry side: +8.971 points of the +8.974-point movement, with a +0.0025-point within-side term. This concerns **actual reviewed outcomes**. It does not establish the official verdict for every unreviewed pitch or measure private player confidence.

Crucially, this does not mean adding geometry predictors to the propensity caused the success gap. The existing context-only fitted overlap result is +10.89 points, versus +9.41 for the rich specification. Context reweighting also changes the geometry mix among selected requests. Statistical selection and correlated covariates prevent interpreting the separate marginal partitions as independent feature contributions.

## What the exact decomposition does

For each bank and each partition, weighted minus raw mean is the sum of (weighted group share minus raw share) times the average of the two group means, and (weighted group mean minus raw group mean) times the average group share. Subtract bank-two movement from bank-one movement. Request and correction outcomes use opportunities. Selected success uses actual requests. The identity is verified to floating-point precision.

All fitted coefficients, feature definitions and original weights remain fixed. The within-group term includes reweighting on other features, joint distributions and interactions; it is not an estimated coefficient effect. Each partition is a separate view, and components across partitions **must not be added**. No new model is fitted and no unique or causal attribution is claimed.

{tab(key[['role','outcome','partition','change','composition','within']])}

Full raw/weighted group distributions are in `results/raw_weighted_covariates.csv`, including count/stance, inning, margin, geometry side, score, pitch type, team, opposite bank, outs and bases. Full-design balance is recovered from the original artifacts and tested for the restricted targets. Figure 3 compares raw/adjusted contrasts; Figure 4 shows the two most understandable composition examples.

## Answer to a professor

“One remaining is much more common late in games. Raw comparisons mix bank state with game stage. Reweighting makes the represented game situations more similar and changes the request mix. That explains much of the batting reversal. For defensive success, the weighted two-bank requests contain fewer pitches on the reconstructed overturn-favoring side. We are describing a different weighted comparison, not discovering that one-bank players suddenly became better judges.”
''')

write('claims_and_limitations.md','''
# Claims and limitations

| Proposed claim | Verdict | Defensible wording |
| --- | --- | --- |
| Matching retains most opportunities and excludes most corrections | Supported within all nine tested rules and both roles | Shared-cell restrictions in this grid retain a majority of opportunities and exclude a majority of observed corrections. Exact percentages depend on the rule. |
| Restriction attenuates the defensive contrast | Supported within the tested grid | Each same-fit restricted magnitude is smaller than the -5.41 full-overlap contrast. Restricted estimates range from -2.75 to +0.02 per 1,000. |
| Most original estimate movement arises before refitting | Supported for the original diagnostic path | Restriction alone changes the contrast by +4.97 [3.66, 6.28]; original refitting and cell-weight steps are -0.19 and -0.06. The path and targets are not causal components. |
| Central result survives reasonable matching specifications | Qualified support | Event loss persists in all predefined alternatives. Near-zero restricted yield and approximately 90% correction loss are not specification-invariant. |
| Confidence intervals establish the presented claims | Conditional support | Every defensive paired change has a pointwise working interval above zero. Support/preprocessing and earlier topic selection are conditional or omitted. Descriptive sample counts do not require a causal interpretation. |

The most defensible scientifically useful claim is that **retained opportunity coverage can substantially overstate retained correction-event coverage, and this changes the association represented by a restricted comparison**. The exact empirical pattern is useful evidence for reporting practice; weighting, matching, conservation and the frequency-success identity are established ideas.

## Interpretation boundaries

- These are observed-data associations. In regulation, bank one follows an earlier failed review. Scarcity, feedback, private confidence and histories remain inseparable with the available identification.
- Full-row overlap weighting represents a propensity-overlap covariate target, not the full empirical or unweighted league population. Restricted overlap and harmonic cells use different targets. No estimate is automatically more correct merely because it is smaller or uses more rows.
- Official overturns are observed corrections. Unrequested pitches have zero realized corrections; this does not classify their umpire rulings as correct. Reconstructed geometry does not supply official unchosen review verdicts.
- Selected success is a weighted ratio among requests. Higher selected success does not establish player skill, causal adaptation, or better strategy. Corrections have different run values, and future inventory consequences are not estimated by the poster.
- A CI spanning zero does not establish a zero association or equivalence. Separate significance classifications do not test the difference between estimators; paired influence calculations do.
- The nine sensitivity results are dependent reuses of one explored cohort. They are not independent replications or a substitute for prospective confirmation. No protected game is used.
- Original ridge coefficients and feature preprocessing remain fixed for point calculations. Influences include fitted-coefficient variation, but not shrinkage bias, data-driven support selection, preprocessing changes or historical research selection. No full-pipeline refitting bootstrap is claimed.
- The prior bridge's uncertainty is analytic and fit-aware. A paired bootstrap was not previously used for that bridge. The separate survival supplement used whole-game bootstrap intervals.
- There is no new statistical method or verified first-discovery claim. The closest baseball literature already covers conservation and frequency-success/value tradeoffs. The contribution is a bounded exploratory application and event-coverage audit.

No original numerical error was found in the F5 retained keys, point estimates, fitted weights, influence records or standard errors. Independent alternative-mask derivatives and clustered covariance arithmetic reproduce the calculations. Misleading presentation risks remain: “full population” for the overlap target, a general near-zero restricted claim, incomplete cell definitions, and treating adjusted success as raw improvement. The revised presentation must correct those risks.
''')

write('poster_revision_recommendations.md','''
# Poster revision recommendations

**Create and prefer a revised copy.** The audit strengthens the qualitative event-coverage contribution while showing that its exact magnitude depends on comparability. Preserve the current poster as the fallback and never overwrite it.

The visual center should be the original event-retention contrast, with its denominators, followed immediately by the complete nine-rule sensitivity. Retain 88.5% versus 11.0% as the labeled original specification, rather than a universal matching result. State the tested defensive ranges: 82.1-96.7% opportunity retention versus 1.8-46.8% correction retention. Restricted yield ranges from -2.75 to +0.02 per 1,000, so remove any implication that matching generally makes the association zero.

State the original paired change, +4.97 [3.66, 6.28] per 1,000, and its exact estimand. Use “all-row overlap target,” not “full population.” Explain that the same fitted bank-propensity function is held fixed before any original refit. Define the shared-cell reference as exact inning, count/stance, signed-margin bins and score bands with at least five observations and three games per bank. Identify the weighting target and describe eligibility as a proxy.

Include a compact raw-versus-overlap comparison for batting requests and defensive selected success. The explanations belong in the oral defense and supporting figures, rather than a dense decomposition table. State the total 188,289 opportunities, 1,339 exploration games, regulation-only scope, and exclusion of 483 protected games. Introduce the ABS bank in plain language and distinguish realized corrections per opportunity from overturn percentage among reviews.

Use the existing Arial, blue/orange and white style, maintaining 40 by 30 inches. Increase the main audit's prominence and avoid small lower-panel axes as the sole evidence. Use measured text wrapping and vector scientific graphics with editable slide text. Supply source tables, scripts and replaceable SVGs for scientific graphics. The editable slide and print PDF should use the same layout specification.

Limitations must remain visible: observational bank history; unknown private confidence; geometry and eligibility proxies; selected requests; conditional working intervals; previously explored data; rule-dependent magnitude; modest novelty. Fewer observed corrections does not prove suboptimal strategy. Do not add the survival analysis or unrelated historical figures to make the poster look more substantial.

Authorship was requested from the user. Previously supplied proposal prose identifies Aryan Moore; the course STC 220 is explicit in the task. If no further details arrive, the review copy may use those known fields only and omit an unverified university/department/advisor line. Record that collaborator and affiliation confirmation is still required before printing. Never invent an advisor or imply that all authorship details have been confirmed.

Spaces authoring and the Artifact Tool runtime are unavailable in this environment (the runtime import was checked). Use a local editable OpenXML copy based on the original master/theme, with a vector PDF composed from the same measured layout. Inspect the actual final PDF and preview. Validate PPTX XML, relationships, dimensions and text/graphic coverage. These checks do not substitute for a native PowerPoint render; do not claim that application check occurred.
''')

write('presentation_defense.md','''
# Presentation defense

## Twelve hard questions

**1 What is actually original?** The statistical methods and conservation idea already exist. Our narrow contribution is an empirical coverage audit: most opportunities survive the support restriction, while many observed corrections do not. We quantify the resulting change while holding the fitted weighting function fixed.

**2 Is different samples giving different estimates obvious?** Yes, that general principle is expected. What is informative here is the scale and composition: 88.5% row retention conceals only 11.0% correction retention in the reference rule. The audit shows why a high retained-row percentage is not enough to justify transporting the estimate.

**3 Why does matching eliminate almost 90% of corrections?** Under our reference grid, the rare reconstructed geometry favoring overturn has sparse opposite-bank support across inning, count and score. Of 1,601 excluded defensive corrections, 662 have no opposite-bank row in their cell and 939 fail the minimum-count rule. The mask does not inspect the outcome when deciding support.

**4 Did the rule manufacture the result?** It strongly affects the exact numbers. We froze nine alternatives before calculating their results. All retain most opportunities and exclude most corrections, but correction retention ranges from 1.8% to 46.8%, not always 11%. Restricted estimates also vary, so we report that sensitivity.

**5 Why does the raw batting result have the opposite sign?** One remaining occurs much later: about 50% of its opportunities are in innings seven through nine, versus about 21% with two remaining. Weighting makes that mix about 41% for both. Requests are generally more common late, so the raw comparison mixes game stage with inventory. The raw positive point estimate was also imprecise.

**6 What population does overlap weighting represent?** Opportunities whose measured covariates are represented in both bank states. The fitted propensity determines that target. It is not the full unweighted league population, and restricting shared cells changes the target again.

**7 Why does defensive success rise in the adjusted comparison?** The weighted bank-one success percentage changes little. Most of the larger gap comes from the weighted bank-two requests containing fewer overturn-favoring pitches. This is a change in selected request composition, not evidence that one-bank players become better judges.

**8 Does this prove teams are too conservative?** No. We observe requests and official corrections. We do not know every unrequested verdict, private confidence, future policy consequences or the run value of each forgone decision. Fewer corrections alone does not establish worse strategy.

**9 Why no causal claim?** The bank reaches one after an earlier failed review. Failure also changes feedback and history, and the opportunity context evolves. Our covariate adjustment does not supply a counterfactual that separates scarcity from those factors.

**10 Why should a baseball analyst care?** A dashboard can show impressive success percentages or high matched-row retention while representing few of the correction opportunities of interest. Report frequency, corrections and retained events together, and state the target before making a strategic interpretation.

**11 Is a handful of games driving it?** No single recorded game reverses the full contrast or original paired shift under fixed-weight deletion. Removing one game gives shifts from +4.89 to +5.07 per 1,000. Team and catcher concentration is larger: the top five teams account for about 47% of squared team influence. We therefore retain cluster-aware uncertainty and do not claim independence or full-refit stability.

**12 What would better data or a better design change?** Authenticate eligibility and independent ABS geometry, obtain information available to players before requesting, measure value and inventory histories, and evaluate a prospectively frozen comparison on genuinely unexamined data. Causal strategy claims would need a defensible intervention or assignment design, not another adjustment model.

## Natural sixty second explanation

“Our project asks how the pitches we choose to compare change an ABS inventory result. We used about 188,000 adverse-call opportunities from 1,339 games and compared one versus two challenges remaining. The original shared-cell rule kept 88.5 percent of defensive opportunities, which sounds like good coverage. But it kept only 11 percent of actual successful corrections. Holding the fitted weighting function fixed, restricting the comparison changed the correction contrast from minus 5.41 to minus 0.44 per thousand opportunities. We then tested nine predefined support rules. The disproportionate event loss persisted, although the exact retention and estimate changed substantially. Our conclusion is a reporting lesson: count which correction events survive, not only how many rows survive. These are exploratory associations. We cannot conclude that scarcity caused the behavior or that a different challenge strategy would be better.”

## Three minute presentation

“Under ABS, a team starts regulation with two challenges. An unsuccessful review uses one, while an overturn keeps the bank unchanged. Batting and defense share it. Our initial question was how requests, selected success and realized corrections differ with one versus two remaining.

We analyzed 188,289 tracked adverse-call opportunities from 1,339 previously explored games. We kept 483 protected games excluded. We distinguish a request, an official correction, and success among the requests actually made. We never assign a hypothetical successful review to every unrequested pitch.

The initial adjusted defensive comparison shows higher selected success with one remaining but fewer corrections per opportunity. That general tradeoff already exists in the literature. Our main contribution is what happened when we required stronger shared support between the bank states.

The reference rule groups pitches by inning, count and stance, margin from the reconstructed boundary, and score. Each cell needs at least five observations and three games in each bank. This rule retains 114,908 of 129,786 defensive opportunities: 88.5 percent. Yet it retains only 198 of 1,799 successful corrections: 11 percent. Most surviving corrections occur at zero-zero. The retained target is a different collection of correction opportunities.

We held the original fitted weighting function fixed and renormalized it on the retained rows. The correction contrast changed from minus 5.41 to minus 0.44 per thousand. The paired change is plus 4.97, with a working 95 percent interval from 3.66 to 6.28. Most of the original bridge movement happens before refitting, although this is a descriptive path rather than a causal decomposition.

We challenged the rule itself with nine alternatives fixed in advance. Every defensive rule retains most opportunities and excludes most corrections. But correction retention ranges from roughly two to 47 percent, and the restricted contrast ranges from minus 2.75 to approximately zero. That supports the broad coverage lesson and qualifies the exact headline. The result is not nine independent replications.

Fixed-weight deletion checks show no single game or recorded team reverses the original point conclusions, but team dependence remains important. We also explain raw-versus-adjusted differences: one remaining is much more common late in games, and reweighting changes the situations and selected requests represented.

Our conclusion is modest: report retained correction events and the comparison target alongside request and success rates. We do not identify a causal scarcity effect, prove that teams are too conservative, or introduce a new statistical method.”

## Five numerical findings to remember

1. **188,289 opportunities in 1,339 games**, with **483 protected games excluded**.
2. Reference defense: **88.5% of opportunities retained, 11.0% of corrections retained** — **198 of 1,799 corrections**.
3. Original full overlap **-5.41**, restricted same fit **-0.44** per 1,000; paired change **+4.97 [3.66, 6.28]**.
4. Across nine rules: **82.1-96.7% opportunity retention**, **1.8-46.8% correction retention**, restricted contrast **-2.75 to +0.02**.
5. Removing one eligible team at a time under frozen weights gives paired shifts **+4.67 to +5.26**. This is a deletion diagnostic, not a confidence interval or full refit.
''')

write('final_decision.md','''
# Final robustness decision

**Prefer a revised poster centered on event coverage, with explicit rule sensitivity.** Preserve the original unchanged. The audit validates a modest reporting contribution and rejects a specification-invariant near-zero restricted estimate. These are exploratory findings in the original cohort.

1. **Does the central event-retention finding survive?** Yes within all nine predefined support definitions and both roles. Defense retains 82.1-96.7% of opportunities and 1.8-46.8% of corrections. “Most opportunities but fewer than half the corrections” persists. “Only 11% of corrections” is the original-rule example, not a universal number.
2. **Is the estimate change robust?** Attenuation of absolute magnitude and a positive paired restriction shift persist in all nine defensive rules. The shifts range from +2.66 to +5.43 per 1,000, and their pointwise conditional intervals are above zero. Restricted magnitudes range from -2.75 to +0.02. Approximate zero and a precise fraction of total movement are specification-dependent.
3. **Any statistical error or misleading interpretation?** No original F5 numerical error was found: saved weights, keys, point estimates, influences and SEs reproduce. Independent covariance arithmetic and alternative-mask derivative checks pass. Correct the presentation's ambiguous “full population” label. The original bridge used analytic paired influences, not a paired bootstrap. Do not equate a zero-crossing interval with equivalence or call population selection a causal bias decomposition.
4. **Can raw-versus-adjusted discrepancies be explained?** Yes descriptively. Late-inning share changes account for much of the batting request movement under an inning partition. Selected-request geometry composition accounts arithmetically for the defensive success movement. These are nonunique, correlated covariate partitions under fixed fitted weights. They do not establish that adjustment recovered a causal or league-wide truth.
5. **Is the project meaningful and original enough?** It is meaningful as an undergraduate exploratory replication and empirical audit. The concrete event-coverage and same-fit bridge provide useful interpretation beyond a success-percentage chart. Conceptual novelty is modest, priority is unverified, and no new baseball mechanism or statistical method is claimed. Suitability ultimately depends on the course's acceptance of that contribution.
6. **What must be fixed before printing?** Use the revised target labels, support definition, paired interval, raw-versus-adjusted distinction, regulation/eligibility scope and nine-rule qualification. Confirm the author/collaborator and affiliation lines. Inspect the revised PDF at actual-size crops. Native PowerPoint application rendering remains a separate check if that application is used to export. Use the verified vector PDF for printing.
7. **Original or revised?** Submit the revised scientific framing after the author confirms identity fields and final PDF review. The original is the preserved fallback, but it underemphasizes its contribution and omits important sensitivity. Do not replace the poster with a new hypothesis or causal headline.

No new statistical model, broad hypothesis screen, unreviewed-error outcome or protected-data analysis was performed. The final audit adds nine fixed support masks, analytic paired uncertainties, all-cluster influence/deletion summaries, exact descriptive reweighting decompositions, and four diagnostic figures. Existing model fits and data were reused. No bootstrap or independent confirmation is claimed.
''')
write('README.md','''
# Final ABS Robustness Audit

Read `final_decision.md`, then `matching_sensitivity.md`, `influence_audit.md`, `raw_vs_adjusted_explanation.md` and `claims_and_limitations.md`. Poster changes and use limitations are described in `poster_revision_recommendations.md`; oral answers and timed scripts are in `presentation_defense.md`.

The separate [revised print PDF](poster_revised.pdf), [editable slide](poster_revised.pptx), and [preview](poster_revised_preview.png) preserve the 40 by 30 inch format. The original poster remains unchanged in `../poster/`. The revised copy uses the known author/course line “Aryan Moore, STC 220” and omits unverified university/department/advisor fields. Confirm any collaborators and exact affiliation before printing; see `poster_identity.json`. Native PowerPoint application rendering is not verified. Use the visually checked vector PDF for print.

`protocol.md` was frozen before alternative outcomes. `results/` contains all 18 role/rule results, full feature balance and ESS, all game/pitcher/catcher/team influences and deletion diagnostics, and exact composition decompositions. `figures/` contains exactly four diagnostic figures, each PNG/PDF/SVG. Original research and the fallback poster remain unchanged.

From the STC220 root, use the existing environment:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/audit.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/verify.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/rate_uncertainty.py'
MPLCONFIGDIR=/private/tmp/stc220_final_audit_mpl OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/figures.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/reports.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/poster.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/finalize.py'
```

The frozen inputs must match their hashes. Do not rerun `freeze.py` or alter the protocol to fit the outcomes. These scripts only write inside this audit folder. They depend on the original repository and permitted caches rather than a standalone raw-data download. The audit fits no new models. It uses paired fit-aware analytic working intervals, conditional on masks and preprocessing, and not a full-pipeline bootstrap. Installed numerical package versions are already recorded in the earlier methods supplement.
''')
dump('logs/report_export.json',dict(reports=[p.name for p in OUT.glob('*.md')],hashes={p.name:sha(p) for p in OUT.glob('*.md') if p.name!='protocol.md'}))
print('Wrote seven requested audit/defense reports and README.')
