from pathlib import Path
import json,hashlib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
A=Path(__file__).resolve().parent
s=pd.read_csv(A/'locked_estimator_audit.csv');d=pd.read_csv(A/'period_changes.csv')
f=s.copy()
for col in ['estimate','ci_low','ci_high']:f[col]*=100
f['mixed_unit_rows_percent']=f.fraction_rows_in_mixed_units*100
show=f[['period','model','n','estimate','ci_low','ci_high','CI_inside_fixed_3pp','mixed_unit_rows_percent']]
changes=d.copy()
for col in ['change','ci_low','ci_high']:changes[col]*=100
changes=changes[['before','after','model','change','ci_low','ci_high']]
plt.rcParams.update({'font.size':10,'figure.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(11,4.5));periods=['development_2021_2024','2025','2026'];labels=['2021–24','2025','Authorized 2026']
ax[0].axvspan(-3,3,color='#187C80',alpha=.08);ax[0].axvline(0,color='gray',lw=.8)
for model,offset,color,label in [('main',-.10,'#187C80','Pitcher-season × prior family'),('pitcher_game_FE',.10,'#B65434','Pitcher-outing × prior family')]:
 g=f[f.model.eq(model)].set_index('period').loc[periods];v=g.estimate.to_numpy();ax[0].errorbar(v,np.arange(3)+offset,xerr=[v-g.ci_low.to_numpy(),g.ci_high.to_numpy()-v],fmt='o',capsize=3,color=color,label=label)
 ax[1].bar(np.arange(3)+offset*1.6,g.mixed_unit_rows_percent,width=.3,color=color,label=label)
ax[0].set_yticks(range(3),labels);ax[0].invert_yaxis();ax[0].set_xlabel('Hard-minus-weak repetition difference (points)');ax[0].set_title('95% working intervals; shaded margin ±3 points');ax[0].legend(fontsize=8)
ax[1].set_xticks(range(3),labels);ax[1].set_ylim(0,110);ax[1].set_ylabel('Rows in units containing both exposure groups (%)');ax[1].set_title('Local comparison support, not effective sample size')
fig.suptitle('H1: the practical-null claim depends on the comparison model',fontsize=12);fig.text(.5,.01,'Locked specifications reproduced. All results exploratory; no new outcome, cutoff, subgroup or independent validation.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.035,1,.97]);fig.savefig(A/'H1_defensibility.png',bbox_inches='tight');fig.savefig(A/'H1_defensibility.pdf',bbox_inches='tight');plt.close(fig)
report=f'''# H1 defensibility audit — December 4, 2026

**H1 remains NO-GO for replacing the ABS poster.** The earlier CONDITIONAL GO applies only to a narrow, model-specific descriptive-null project. This continuation reproduces the six locked models and examines the existing claim; it adds no new outcome, exposure threshold, subgroup or predictor.

## What is reproduced

All original estimates, standard errors and interval endpoints reproduce within 1e-8. Sample sizes and the ±3-percentage-point operational margin remain unchanged. All inputs and pre-existing project files are preserved.

{show.to_markdown(index=False,floatfmt='.3f')}

Effects and intervals are percentage points. “Mixed-unit rows” means the fraction of observations whose pitcher-season/outing × preceding-family unit contains both hard and weak outs. It is not an effective sample size, nor a claim that all other rows contribute no information through the shared controls.

The main intervals lie inside ±3 points. However, the within-outing intervals extend to +4.65 points in 2025 and +7.42 points in 2026. Only about 35–36% of rows belong to within-outing/prior-family units containing both exposures, compared with about 96–97% under the season-level comparison. Stronger local adjustment trades precision for a narrower comparison. It does not establish a robust general claim that pitchers fail to respond.

## Does the development direction persist?

The following are direct coefficient changes, retaining shared-pitcher dependence across periods. They do not infer differences by comparing whether separate confidence intervals cross zero.

{changes.to_markdown(index=False,floatfmt='.3f')}

The main coefficient moves upward by 1.69 points in 2025 and 2.27 points in 2026 relative to development. These are exploratory comparisons of period-specific adjusted projections. They can reflect population/context changes and model weighting; they do not identify a change in pitchers' psychological behavior. The within-outing changes remain imprecise.

## What the adjusted contrast means

The existing regression coefficient is reproduced as a signed weighted contrast of observed repetition outcomes. Group weights sum to +1 for hard-hit observations and −1 for weak-hit observations. Some implicit comparison weights are negative: the negative mass in the weak-group comparison is approximately 5.8–6.8% in the main fits and 15.3–16.5% in the outing fits. This is not the percentage of observations with negative weights. It does not invalidate the stated linear projection, but it reinforces that the coefficient is not an ordinary average response for every pitcher or situation. All weight diagnostics are in `locked_estimator_audit.csv`.

The data concern selected, non-scoring outs with an immediate same-pitcher/same-half next hitter. They do not establish how pitchers respond after hits, inning-ending outs or removal, whether the catcher made the choice, or whether any response is optimal. A precise conditional average cannot rule out heterogeneous responses.

## Safe finding and decision

A defensible sentence is:

> Under the fixed season-level adjustment, hard-hit outs were not followed by a consistently large difference in next-hitter first-pitch family repetition; more local within-outing comparisons were less precise.

Do not replace this with “pitchers ignore hard contact” or “hard contact has no effect.” The operational three-point margin is an analyst benchmark, not validated coaching utility. No genuinely fresh validation sample has been established, and the protected games remain unavailable for this work.

The audit resolves what the current data can support. It does not clear the remaining conditions for a new poster. Preserve the completed ABS poster and treat H1 as a limited methods/research supplement.

A separate delivery issue remains: `abs_poster_final/poster_content.md` still contains author and affiliation/advisor placeholders, as noted in its existing verification report. No poster file has been changed here; actual submission details must be supplied before those fields can be finalized.

## Reproduction

From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python simple_baseball_beliefs/h1_defensibility_audit/audit.py
MPLCONFIGDIR=simple_baseball_beliefs/h1_defensibility_audit/mplconfig analysis/.venv/bin/python simple_baseball_beliefs/h1_defensibility_audit/report.py
```

`audit.py` reuses the locked design and fixed-effects implementation without writing to the original analysis package. Cross-period score sums preserve pitcher dependence, use the same game/pitcher covariance candidates and period-specific finite-sample corrections, and use the smaller original degrees of freedom for each comparison. These remain working exploratory intervals conditional on the original specifications and history variables.

See `verification.json`, `input_manifest.json` and `reproduction_errors.csv`. The accompanying figure is H1's second scientific figure; it is not a new poster.
'''
(A/'H1_audit_report.md').write_text(report)
(A/'report_manifest.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in A.iterdir() if p.suffix in ['.csv','.py','.md','.png','.pdf']},indent=2)+'\n')
print('Audit report and figure built')
