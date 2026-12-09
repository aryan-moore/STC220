"""Report the single frozen test without refitting or alternative analyses."""
from support import *
import os
os.environ['MPLCONFIGDIR']=str(OUT/'audit/mplconfig')
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from textwrap import fill

def main():
 freeze=json.loads((OUT/'pre_analysis/FREEZE.json').read_text());stamp=freeze['timestamp_utc'];dev=pd.read_csv(OUT/'tables/development_comparator.csv').iloc[0];failed=OUT/'audit/EXECUTION_FAILED.json'
 if not (OUT/'tables/holdout_primary.csv').exists():
  err=json.loads(failed.read_text()) if failed.exists() else {'error':'Execution has not completed'}
  (OUT/'TA_INTERPRETATION.md').write_text('# Reserved validation — primary unavailable\n\nThe frozen execution did not produce an interpretable primary result. No replacement model or retuned exclusion was run.\n\nReason: '+err['error']+'\n\nSee the frozen protocol and audit trail. This is not a negative-effect finding; it is a failure of the frozen execution/adequacy rules.\n');return
 hold=pd.read_csv(OUT/'tables/holdout_primary.csv').iloc[0];reproduced=bool(hold.high<1);consistent=bool(hold.low<=dev.OR_ratio<=hold.high)
 verdict='REPRODUCED under the frozen statistical criterion' if reproduced else ('DIRECTION CONTRADICTED under the frozen interval' if hold.low>1 else 'NOT REPRODUCED under the frozen statistical criterion; interval includes 1')
 magnitude='The holdout 95% interval contains the matched-development point estimate: magnitude is descriptively compatible by the prespecified criterion.' if consistent else 'The holdout 95% interval does not contain the matched-development point estimate: the prespecified descriptive magnitude-compatibility criterion was not met.'
 comparison=pd.DataFrame([dev.to_dict(),hold.to_dict()]);comparison.to_csv(OUT/'tables/development_holdout_comparison.csv',index=False)
 decision=dict(primary_reproduced=reproduced,verdict=verdict,magnitude_compatible_by_prespecified_interval_rule=consistent,holdout_OR_divided_by_development_OR=float(hold.OR_ratio/dev.OR_ratio),magnitude_rule='Matched-development point within holdout two-sided 95% game-clustered interval; descriptive, not equivalence or formal heterogeneity test.',primary_holdout_fits=1,alternative_models=0,pooled_primary_analysis=False);write_json(OUT/'audit/decision.json',decision)
 rows=[]
 for label,file in [('Development (matched frozen policy)','development_role_inventory_counts.csv'),('Reserved holdout','holdout_role_inventory_counts.csv')]:
  z=pd.read_csv(OUT/'tables'/file);z['sample']=label;z['raw_rate_percent']=100*z.requests/z.opportunities;rows.append(z[['sample','role','own_inventory','opportunities','requests','raw_rate_percent']])
 counts=pd.concat(rows,ignore_index=True);counts.to_csv(OUT/'tables/comparison_role_inventory_counts.csv',index=False)
 lines=['|Sample|Role|Remaining|Opportunities|Requests|Raw request rate|','|---|---|---:|---:|---:|---:|']
 for r in counts.itertuples():lines.append(f'|{r.sample}|{r.role}|{int(r.own_inventory)}|{r.opportunities:,}|{r.requests:,}|{r.raw_rate_percent:.3f}%|')
 text=f'''# One-time reserved validation — graduate TA interpretation

**{verdict}.**

The primary specification, executable code, frozen development transforms, exclusion policy, game IDs and criterion were hashed at **{stamp}**, before reserved access. One holdout coefficient fit was run. Development observations were not pooled with the holdout.

The holdout defensive/batting one-versus-two conditional inventory **odds-ratio ratio is {hold.OR_ratio:.6f}**, with a two-sided **95% game-clustered interval [{hold.low:.6f}, {hold.high:.6f}]**, **p={hold.p_two_sided:.8g}**. Sample: **{int(hold.n):,} opportunities, {int(hold.requests):,} requests, {int(hold.games)} contributing games, {int(hold.teams)} teams** from the fixed 483-game list. The interval uses the penalized-score game sandwich and t({int(hold.df)}), not independent-pitch inference or the old multiway envelope.

## Counts, reported regardless of direction

{chr(10).join(lines)}

## Comparison with development

With the identical eligibility policy and inference convention, development OR ratio={dev.OR_ratio:.6f}, 95% interval [{dev.low:.6f}, {dev.high:.6f}], n={int(dev.n):,}, G={int(dev.games)}. This development comparator was computed before unlocking. The original corrected-release historical primary was 0.643458 [0.522724,0.792078] on 188,289 calls using a multiway/t29 envelope; it is preserved unchanged. The matched comparator removes the 240 development-verified position-player calls and three exact count-anomaly keys and uses the requested game-cluster method.

{magnitude} This is not proof of equal effects, practical equivalence or a formal independent-estimate difference test. No post-hoc threshold or alternative model was selected. The holdout/development OR-ratio ratio is {hold.OR_ratio/dev.OR_ratio:.3f} as a descriptive comparison only.

## What this does and does not establish

The frozen success criterion was the entire two-sided 95% interval for exp(gamma) below 1. A confidence interval including 1 does not prove no association. This test addresses a conditional relative role contrast, not separate 21%/40% marginal declines or equal absolute changes. Historical nonsignificant empirical H1 is not reclassified by this single regression result. No Bayesian, smoother, subgroup or pooled validation test was added.

Game clustering allows within-game dependence but does not fully address repeated-team/player dependence across games. Model form, fixed nuisance penalty, history endogeneity, structural feasibility, distinct role populations and measurement error remain limitations. Position-player exclusion uses the frozen same-game fielder proxy plus 30 development-verified IDs at any speed; unfamiliar position players not detected by that rule and technical outages may remain. The three known anomalous keys are development records; no new holdout exclusions were selected after inspection.

The split's own historical report says reserved games appeared in aggregate full-season summaries before reservation. This is a one-time post-freeze test on games withheld from this development fit and subsequent targeted analyses; it is not a historically never-observed external/new-season replication. Prior protocols concerned different endpoints and are superseded for this single allocation by the user's current authorization. The 483-game reserve is now consumed and must not be reused to select other confirmatory hypotheses.

The corrected ChallengeSides release remains unchanged. Its “reserved games unopened” statements describe its earlier release state; the new authorization, access and result are documented here. No poster or slides were created.
'''
 (OUT/'TA_INTERPRETATION.md').write_text(text)
 # Exactly one standalone comparison figure, exported as PNG and SVG.
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(figsize=(9,5.4));fig.subplots_adjust(left=.31,right=.96,top=.80,bottom=.29)
 for y,r,color in [(0,dev,'#7d8b96'),(1,hold,'#66548a')]:
  ax.errorbar(r.OR_ratio,y,xerr=[[r.OR_ratio-r.low],[r.high-r.OR_ratio]],fmt='o',color=color,capsize=5,ms=8);ax.annotate(f'{r.OR_ratio:.3f} [{r.low:.3f}, {r.high:.3f}]',(r.OR_ratio,y),xytext=(0,17),textcoords='offset points',ha='center',fontsize=10,color=color)
 ax.set_yticks([0,1],[f'Development\n{int(dev.n):,} calls / {int(dev.games)} games',f'Reserved holdout\n{int(hold.n):,} calls / {int(hold.games)} games']);ax.set_ylim(1.6,-.6);ax.set_xlim(0,max(1.25,float(comparison.high.max())*1.12));ax.axvline(1,color='#7d8b96',ls='--');ax.grid(axis='x',alpha=.12);ax.set_xlabel('Conditional fielding / batting inventory odds-ratio ratio');fig.suptitle('One frozen specification: development versus reserved validation',fontsize=14,fontweight='bold')
 caption='Same model/eligibility and frozen development preprocessing; coefficients refit on holdout alone. Pointwise two-sided 95% game-clustered intervals, t(G−1). Reproduction requires the entire holdout interval below 1. These are odds-ratio ratios, not risk ratios or causal effects. Source: tables/development_holdout_comparison.csv.'
 fig.text(.5,.025,fill(caption,125),ha='center',va='bottom',fontsize=8.5,color='#536875')
 for ext in ['png','svg']:fig.savefig(OUT/'figures'/('development_vs_holdout.'+ext),dpi=300,bbox_inches='tight')
 plt.close(fig)
 (OUT/'FIGURE_GUIDE.md').write_text('# Standalone comparison figure\n\n`figures/development_vs_holdout.png` (300 dpi) and `.svg` show the single conditional OR-ratio estimate and 95% interval in each disjoint sample under the matched frozen model/eligibility and game-cluster convention. Development values were computed before access; holdout used one fit. The dashed line is the null ratio 1. No joint/pooled model, marginal probability comparison, equivalence claim or independent-pitch interval is plotted.\n\nSource values: `tables/development_holdout_comparison.csv`. Source code: `code/report_once.py`.\n')
 event('fixed_result_reported',primary_reproduced=reproduced,magnitude_compatible=consistent)
 print(verdict,flush=True)
if __name__=='__main__':main()
