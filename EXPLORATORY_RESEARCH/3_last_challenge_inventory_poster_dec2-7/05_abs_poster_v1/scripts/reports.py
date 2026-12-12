from common import *
b=pd.read_csv(OUT/'tables/bridge_results.csv');r=pd.read_csv(OUT/'tables/retention_totals.csv');geo=pd.read_csv(OUT/'tables/geometry_selection.csv');why=pd.read_csv(OUT/'tables/selection_reasons.csv');prof=pd.read_csv(OUT/'tables/profile_summary.csv');people=pd.read_csv(OUT/'tables/participant_team_retention.csv');supp=pd.read_csv(OUT/'tables/support_diagnostics.csv')
def ci(x):return f'{x.estimate:.2f} [{x.ci_low:.2f}, {x.ci_high:.2f}]'
bridge=b[b.outcome.eq('yield_difference')][['role','method','estimate','ci_low','ci_high']]
write('matching_audit.md',f'''# Matching audit

## Finding

No coding error was found in the retained-key set, outcome labels, or event-retention calculation. The original “strict matching” is **coarsened shared-cell weighting**, not one-to-one pitch matching. It retains cells defined by inning, count/stance, reconstructed signed-margin bin and score band, with at least five opportunities and three games in each bank state. Selection uses counts and game support, not review outcomes.

The large estimate difference is mainly a target-population issue in this diagnostic bridge. The same full fitted propensity function, restricted and renormalized over shared rows, gives defense −0.44 [−1.07,+0.19] corrections per1,000 instead of −5.41 [−6.78,−4.04]. Refitting the same rich model there gives −0.63 [−1.18,−0.08]; strict cell weights give −0.69 [−1.24,−0.13]. Same rows still do not guarantee identical weights, targets or conditioning.

## Holding the adjustment function fixed

{bridge.to_markdown(index=False,floatfmt='.5g')}

All intervals are95% working clustered intervals with t(29). Original-fit recovery exactly reproduces saved weights. The restricted-full-fit interval includes full-model fitting and restricted-target variation. The two new fits use the unchanged C=1 model, one per role, only on shared rows. Support selection, preprocessing and ridge bias remain outside these intervals. This diagnostic sequence is not a causal decomposition or independent confirmation, and we do not infer differences between estimators from whether their separate intervals cross zero.

## Which observations and events disappear?

{r.to_markdown(index=False)}

Defense loses14,878 of129,786 opportunities,2,306 of3,103 reviews,and1,601 of1,799 successful corrections. Batting loses16,891 of58,503 opportunities,1,965 of2,604 reviews,and1,116 of1,294 corrections. Retaining88.5% of defensive rows consequently retains only25.7% of reviews and11.0% of corrections.

{why.to_markdown(index=False)}

For defense,662 corrections fall in cells with no observed opposite-bank row and939 fall in cells with fewer than five opportunities per bank. No additional rows fail only the three-game rule after passing the count rule. A missing opposite-bank observation in a fine cell is an empirical finite-sample limitation, not proof that the other inventory is structurally impossible.

## Geometry

{geo.to_markdown(index=False,floatfmt='.5g')}

Only4.36% of defensive opportunities lie on the side of the reconstructed boundary favoring overturn. The shared cells retain14.97% of that group versus91.89% of the other group. Batting retains26.78% versus76.78%. The mask therefore disproportionately removes the rare locations where observed successful reviews occur. These geometry groups are estimates for unreviewed pitches. The corrections counted here are actual official overturns; no unreviewed error is treated as observed ground truth.

## Counts, innings and bank states

{prof[prof.role.eq('Defense')&prof.dimension.eq('count_label')].to_markdown(index=False,floatfmt='.4g')}

The retained correction distribution changes sharply. At0–0,the full defensive population has482 of1,799 corrections(26.8%);the retained sample has181 of198(91.4%). Only0–0,0–1 and1–0 contribute any retained defensive corrections. This is a property of the mask and observed events, not a new claim about how players behave by count. It warrants the optional fifth scientific figure without any additional outcome model.

{prof[prof.role.eq('Defense')&prof.dimension.isin(['inning','own_inventory'])].to_markdown(index=False,floatfmt='.4g')}

First-inning defensive rows retain77.5% of opportunities but zero of224 observed corrections. The retained mask removes review/correction events across innings, not just late-game rows. Defensive opportunity retention is91.0% for bank1 and87.5% for bank2. Full margin-bin, count/stance, inning, score, type, sector, team and participant profiles are saved in CSVs.

## Players and teams

All30 teams and all1,339 games remain represented in each role's shared target. Defensive team opportunity retention ranges from86.9% to90.3%;batting from67.5% to75.9%. Whole-team exclusion does not explain the event loss. Participant-level removal still varies:the complete MLBAM-ID audit includes batter,pitcher and receiver opportunity/review/correction retention. IDs are not converted to invented names and no player-level hypothesis tests are run. See `tables/participant_team_retention.csv`.

## Positivity, support and extrapolation

{supp.to_markdown(index=False,floatfmt='.4g')}

The rich estimator weights **observed** request/correction outcomes. It does not predict hypothetical successful corrections for unreviewed calls. Nevertheless, its propensity function borrows across covariate configurations, including configurations lacking the strict mask's local cell counts. Its interpretation depends on modeled overlap and measured balance, not exact local comparability everywhere. The original primary balance/propensity diagnostics and the new matched-refit balance tables are retained.

The nearest-opposite diagnostic compares standardized margin,x and normalized height within the same inning/count/stance. Excluded pitches have a larger median nearest distance, but most still have an observed opposite-bank neighbor in that coarser stratum. Distances alone do not prove or solve positivity. The diagnostic separates sparse fine-cell support from a categorical claim of impossible treatment assignment.

## Scope

All188,289 observations were already explored. The six primary source contrasts and their multiplicity results remain source findings. Two targeted propensity refits complete the requested bridge;no new hypothesis search follows. All483 reserved games remain excluded. Earlier files are preserved. The audit supports a population-selection poster story,with model and support limitations visible rather than an automatic preference for either estimate.
''')
write('originality_assessment.md','''# Originality assessment

**Conceptual originality is limited.** Inventory conservation and the fact that higher review accuracy need not produce more correction value are established prior art. The frequency-times-success identity is elementary accounting. Neither the overlap method nor shared-cell weighting is a new statistical technique.

|Prior source|Verified relevant claim|What remains different here|Novelty judgment|
|---|---|---|---|
|[Lee et al.,2026,§6.3.3](https://arxiv.org/html/2609.25525v1)|Finds modest conservation,especially at high observable overturn probability.|Our exact shared-support event-retention audit and fixed-fit population bridge are absent from the inspected section.|Conservation is replication. Exact empirical audit is a possible narrow extension.|
|[Pipping-Gamón,Sissman,Dodson & Wyner,2026,§§3–6](https://arxiv.org/html/2610.39452)|Models uncertain perceptions and future bank value with dynamic programming. A lower-success policy can recover more modeled corrections/value.|We estimate observed bank-state associations and audit sensitivity to comparison populations,without a policy or run-value model.|The frequency–accuracy/value lesson is already established. No conceptual novelty or policy advantage is claimed.|
|[Savant dashboard](https://baseballsavant.mlb.com/abs) and [advanced metrics](https://baseballsavant.mlb.com/leaderboard/abs-challenges)|Already supplies challenge frequency,success,inventory splitting and opportunity/value metrics.|Compatible uncertainty plus exact observation/event retention under our standardization choices.|We provide an audited application,not a new metric or replacement for Savant.|

## What our results directly demonstrate

In this previously explored cohort,strict cells retain88.5% of defensive opportunities but11.0% of actual corrections. Keeping the full fitted weighting function and restricting its target moves the correction contrast from−5.41 to−0.44 per1,000. Refit-rich and harmonic-cell estimates on the same rows are−0.63 and−0.69. The mask also changes the0–0 share of observed defensive corrections from26.8% to91.4%. These are measured diagnostics,not inferred player psychology.

## Answers to the six comparison questions

1. **Already established:** conservation,scarce-review decisions,and accuracy being insufficient to evaluate correction value.
2. **Not answered in the inspected sources:** the exact magnitude of event loss and estimate movement induced by this specific common-support mask. This is not evidence that no one has studied matching sensitivity elsewhere.
3. **Direct demonstration:** the empirical counts and fixed-fit bridge above,with role-specific estimates and compatible denominators.
4. **Genuine novelty:** no defensible new general theory or first-discovery claim. The cohort-specific retention/count-composition result and its diagnosis appear distinctive within the reviewed material. Empirical priority remains unverified.
5. **Useful methodological evidence:** an application showing why a high retained-row percentage can conceal poor coverage of the events of substantive interest. The methods themselves are established.
6. **What an analyst learns:** inspect which review/correction events survive support restrictions before transporting a matched estimate to broader challenge opportunities. A model can estimate fewer corrections in one target while a much smaller estimate describes another target.

This supports an undergraduate exploratory replication-and-audit poster. It offers less conceptual novelty than the original baseball-strategy framing suggested. It does not establish causal scarcity,optimal allocation,player skill,missed corrections or run/win gains. Reading the policy paper narrows the previous paper package's originality claim further;the earlier files are preserved rather than retroactively rewritten.

## Source verification

Directly inspected Lee§§6.2–6.3.3;Pipping-Gamón et al.§§3–6,especially5.2 and6.2;and official Savant definitions/interface. The policy paper is a preprint and its optimality depends on its modeled policy assumptions. Its modeled gains are not imported as validation of our observational estimates. We did not conduct an exhaustive publication-priority search or inspect private club work. All references were checked December2,2026.
''')
write('poster_story_recommendation.md','''# Poster framing recommendation

**Use C,with the verified comparison-population result as its main contribution.** The title is “The Last Challenge” with the subtitle “Why the pitches we compare change the ABS inventory estimate.” This retains a baseball entry point and gives the audience a concrete statistical finding.

Ratings below are editorial judgments on a five-point scale,not statistical measurements.

|Framing|Originality|Evidence|Practical usefulness|Visual clarity|General baseball audience|Undergraduate poster|
|---|---:|---:|---:|---:|---:|---:|
|A.Baseball strategy|1|4|3|5|5|3|
|B.Statistical methodology|3|5|4|4|3|4|
|C.Combined|3|5|4|5|4|5|

**A** is clear,but closely repeats existing conservation and accuracy/value work. Observational bank differences cannot justify a strategy recommendation.

**B** is more distinctive within our reviewed sources. The fixed-fit restriction and event counts verify that the discrepancy has scientific content. A purely technical title may lose viewers unfamiliar with matching,propensity weights or estimands.

**C** introduces the familiar one-versus-two challenge question,then shows the change in target with concrete counts. The main result is not “we discovered conservation.” It is that a mask retaining most pitches removes most actual corrections,and the same fitted weighting function produces a very different estimate on those rows.

## Three results on the poster

1. Primary standardized requests and correction yield are lower with one remaining. Defensive selected success is higher. All are exploratory associations.
2. Holding the fitted weighting function fixed moves defensive correction yield from−5.41 to−0.44 per1,000 when the target is restricted to shared rows.
3. Strict cells retain198 of1,799 defensive corrections. Of the198,181 are at0–0. The mask changes the events represented by the estimate.

Use the aligned three-outcome figure as the large overview,the bridge/retention figure as the central audit,and the optional count-composition figure as the clearest explanation. The geometry figure remains a companion scientific figure. The separate challenge-rate figure is supplied for alternate layouts,with no redundant repeat on the poster.

The course schedule directly specifies40×30 inches. The output follows that size and keeps author/affiliation placeholders. The print PDF is the visual-review artifact. Native PowerPoint charts/text are editable,while the comparison graphics remain replaceable SVGs with source CSV/scripts. PowerPoint application rendering is a separate check where the application is available.
''')
layout=OUT/'logs/poster_layout.json'
if layout.exists():
 x=json.loads(layout.read_text());text='\n\n'.join('\n'.join(o['lines']) for o in x['text_and_rules'] if o['kind']=='text');write('poster_content.md','# Poster content\n\n'+text+'\n\n## Figure use\n\nThe layout uses Figures2,3 and5. Figures1 and4 are supplied as alternate/companion scientific assets. All five include source data and reproducible code.')
write('README.md','''# Final ABS poster package

**Instructor-review poster with limited conceptual novelty.** The distinctive result is the audited effect of shared-support selection on the correction-yield comparison. See `originality_assessment.md`,`matching_audit.md` and `poster_story_recommendation.md`.

## Main files

- `poster_print.pdf`:vector40×30-inch landscape poster,with embedded fonts.
- `poster_editable.pptx`:editable text/layout and three native charts with embedded data workbooks. Comparison panels are SVGs with PNG fallbacks and supplied source data.
- `poster_preview.png`:review preview of the PDF.
- `poster_content.md`:concise poster copy,including authorship placeholders.
- `figures/`:five scientific figures,each SVG,PDF and300dpiPNG.
- `figure_source_data.csv`:tidy values,intervals,units,populations and provenance for every plotted quantity.
- `tables/`:selection reasons,geometry/count/inning/bank/participant/team profiles,support,balance and estimator bridge.
- `verification_report.md` and `logs/`:numerical,provenance,preservation,format and visual checks.

The current connected course schedule explicitly says30in tall by40in wide. Its draft/final dates differ from the older local requirements review. We did not modify that older review or claim to have checked the current Canvas assignment. The files remain instructor-review drafts with author fields to fill before submission. No upload or instructor message was sent.

## Reproduce

From the repository root,use the existing`analysis/.venv`. On a fresh package,run`scripts/freeze.py` first;it refuses a second freeze. Then run,with`OPENBLAS_NUM_THREADS=1`:

```sh
analysis/.venv/bin/python abs_poster_final/scripts/matching_audit.py
analysis/.venv/bin/python abs_poster_final/scripts/diagnostics.py
analysis/.venv/bin/python abs_poster_final/scripts/annotate_bridge.py
MPLCONFIGDIR=/private/tmp/stc220_abs_poster_mpl analysis/.venv/bin/python abs_poster_final/scripts/figures.py
analysis/.venv/bin/python abs_poster_final/scripts/poster.py
analysis/.venv/bin/python abs_poster_final/scripts/reports.py
analysis/.venv/bin/python abs_poster_final/scripts/verify.py
```

Only two new models are fit:the frozen rich bank-propensity model on each role's shared rows. Full models and primary results are reused. The same-fit restricted-target comparator recovers the existing coefficients/feature basis rather than refitting the full model. Intervals include first-order fitting and target variation,conditioning on support and preprocessing. No new broad search or independent confirmation is claimed.

Spaces/Artifact tooling is unavailable,so the editable poster uses direct OpenXML with native charts and data workbooks. PDF composition preserves vector scientific figures. Numerical/source checks and package-structure checks do not substitute for a Microsoft PowerPoint visual check;the PDF and preview are separately rendered and visually reviewed. All483 protected games remain excluded and earlier files are preserved.
''')
print('Wrote matching/originality/framing reports and README')
