from pathlib import Path
import os,json,html
OUT=Path(__file__).resolve().parent;R=OUT/'results';F=OUT/'figures'
os.environ['MPLCONFIGDIR']=str(R/'mplconfig')
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t
E=pd.read_csv(R/'estimates.csv');P=pd.read_csv(R/'prediction_comparisons.csv');M=pd.read_csv(R/'prediction_metrics.csv');T=pd.read_csv(R/'primary_tests.csv');REP=json.loads((R/'repeatability.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#243c4b','text.color':'#243c4b','axes.edgecolor':'#9badb7','figure.facecolor':'white'})
BLUE='#176b86';ORANGE='#ba6232';GRAY='#798c99'
def est(inv,quantity,spec='primary',role=None):
 z=E[(E.investigation==inv)&E.spec.eq(spec)&E.quantity.eq(quantity)]
 if role:z=z[z.role.eq(role)]
 return z.iloc[0]
def pred(inv,metric='logloss',period='primary',comparison=None):
 z=P[(P.investigation==inv)&P.metric.eq(metric)&P.period.eq(period)]
 if comparison:z=z[z.comparison.eq(comparison)]
 return z.iloc[0]
def interval(r,mult=1,digits=3,exp=False):
 v=np.array([r.estimate,r.low,r.high]);v=np.exp(v) if exp else v*mult
 return f'{v[0]:.{digits}f} ({v[1]:.{digits}f} to {v[2]:.{digits}f})'
def bar(ax,x,j,r,color=BLUE,mult=1):ax.errorbar(x,j,xerr=[[x-r.low*mult],[r.high*mult-x]],fmt='o',capsize=4,color=color,ms=7)
def done(fig,name,caption):
 fig.text(.5,.015,caption,ha='center',va='bottom',fontsize=9,color='#526773');fig.savefig(F/f'{name}.png',dpi=180,bbox_inches='tight');fig.savefig(F/f'{name}.svg',bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.subplots_adjust(bottom=.24,wspace=.38,top=.80)
sup=pd.read_csv(R/'opponent_support.csv');ss=sup.groupby(['stage','exhausted'],observed=True).n.sum().unstack();ix=np.arange(len(ss))
for j,state in enumerate([0,1]):ax[0].bar(ix+(j-.5)*.34,ss[state],width=.34,color=GRAY if state==0 else BLUE,label='Opponent available' if state==0 else 'Opponent exhausted')
ax[0].set_yscale('log');ax[0].set_xticks(ix,ss.index);ax[0].set_ylabel('Eligible defensive calls (log scale)');ax[0].set_xlabel('Innings');ax[0].legend(frameon=False,fontsize=9);ax[0].set_title('Exhaustion occurs mostly later')
for j,spec in enumerate(['primary','innings4to9','history_restricted']):r=est(1,'difference',spec);bar(ax[1],r.estimate*100,j,r,mult=100)
ax[1].axvspan(-.5,.5,alpha=.07,color=BLUE);ax[1].axvline(0,color=GRAY,ls='--');ax[1].set_yticks([0,1,2],['All innings','Innings 4–9','4–9 + restricted\nhistory'],fontsize=10);ax[1].invert_yaxis();ax[1].set_xlabel('Exhausted minus available (percentage points)');ax[1].set_title('Adjusted differences are small');ax[1].set_xlim(-.6,.6)
fig.suptitle('1 · Opponent inventory: little adjusted association',fontsize=15)
done(fig,'01_opponent_inventory','Bars are pointwise 95% working intervals. Shading: prespecified ±0.5 pp practical margin.\nTargets change for restrictions; all comparisons use continuous geometry. No causal interpretation.')
fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.subplots_adjust(bottom=.25,wspace=.35,top=.80)
v=pd.read_csv(R/'repeatability_effects.csv');ax[0].scatter(v.early,v.late,s=30,color=BLUE,alpha=.7);ax[0].axhline(0,color=GRAY,lw=.7);ax[0].axvline(0,color=GRAY,lw=.7);ax[0].set_xlabel('March–June adjusted catcher effect');ax[0].set_ylabel('July–September adjusted catcher effect');ax[0].set_title(f'63 catchers · Spearman ρ = {REP["rho"]:.2f}');ax[0].text(.04,.96,f'Exploratory 95% interval\n{REP["low"]:.2f} to {REP["high"]:.2f}',transform=ax[0].transAxes,va='top',fontsize=10)
for j,period in enumerate(['earlier_check','primary','exclude_pitcher_requests_fixed_fit']):r=pred(2,period=period);bar(ax[1],r.estimate*1000,j,r,mult=1000)
ax[1].set_yticks([0,1,2],['July check','August–\nSeptember','Exclude pitcher\nrequests'],fontsize=10);ax[1].invert_yaxis();ax[1].axvline(0,color=GRAY,ls='--');ax[1].set_xlabel('Log-loss improvement × 1,000\nPositive favors catcher model');ax[1].set_title('No reliable later predictive gain')
fig.suptitle('2 · Catcher tendencies: rank stability does not ensure useful prediction',fontsize=15)
done(fig,'02_catcher_repeatability','Shrunk residual effects condition on the early context model; no player rankings.\nPrediction bars: paired game-bootstrap/repeated-unit 95% interval envelope; fitted training models held fixed.')
fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.subplots_adjust(bottom=.25,wspace=.40,top=.80)
for j,role in enumerate(['Batter','Defense']):
 for k,state in enumerate(['p0','p1']):
  r=est(3,state,role=role);x=j+(k-.5)*.22;ax[0].errorbar(x,100*r.estimate,yerr=[[100*(r.estimate-r.low)],[100*(r.high-r.estimate)]],fmt='o',capsize=4,color=GRAY if k==0 else BLUE,label=('Two remaining' if k==0 else 'One remaining') if j==0 else None)
ax[0].set_xticks([0,1],['Batting','Defense']);ax[0].set_xlim(-.35,1.35);ax[0].set_ylabel('Standardized challenge probability (%)');ax[0].set_ylim(0,6);ax[0].legend(frameon=False);ax[0].set_title('Different baseline probabilities')
for j,spec in enumerate(['primary','simple_context','coarse_support']):
 r=est(3,'log_ratio_OR',spec);x=np.exp(r.estimate);ax[1].errorbar(x,j,xerr=[[x-np.exp(r.low)],[np.exp(r.high)-x]],fmt='o',capsize=4,color=BLUE)
ax[1].axvline(1,color=GRAY,ls='--');ax[1].axvspan(.8,1.25,color=GRAY,alpha=.08);ax[1].set_xlim(.4,1.3);ax[1].set_yticks([0,1,2],['Primary','No history\nadjustment','Coarse\nsupport'],fontsize=10);ax[1].invert_yaxis();ax[1].set_xlabel('Defensive / batting inventory odds ratio');ax[1].set_title('Stronger relative association on defense')
fig.suptitle('3 · Similar absolute declines, stronger relative decline on defense',fontsize=15)
done(fig,'03_role_inventory','One versus two remaining challenges. Pointwise 95% working intervals; Holm p = 0.00081.\nCoarse support retains all opportunities. Shading: prespecified practical OR-ratio range 0.8–1.25.')
fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.subplots_adjust(bottom=.27,wspace=.38,top=.80)
for j,quantity in enumerate(['p0','p1']):r=est(4,quantity);ax[0].errorbar(j,r.estimate*100,yerr=[[100*(r.estimate-r.low)],[100*(r.high-r.estimate)]],fmt='o',capsize=5,color=BLUE)
ax[0].set_xticks([0,1],['First failure:\ndefense','First failure:\nbatting']);ax[0].set_ylabel('Adjusted later defensive request probability (%)');ax[0].set_ylim(0,3);ax[0].set_title('Origin difference remains uncertain')
sup=pd.read_csv(R/'origin_support.csv').groupby('offense_origin').agg(n=('n','sum'),events=('events','sum'))
ax[1].bar([0,1],sup.events,color=[GRAY,BLUE]);ax[1].set_xticks([0,1],['Defense origin','Batting origin']);ax[1].set_ylabel('Later requests in fixed follow-up');ax[1].set_title('Adequate aggregate event counts')
for j,row in sup.iterrows():ax[1].text(j,row.events+7,f'{int(row.events)} requests\n{int(row.n):,} opportunities',ha='center',fontsize=10)
ax[1].set_ylim(0,310)
fig.suptitle('4 · Failed-review origin: +0.39 pp, with an interval spanning zero',fontsize=15)
done(fig,'04_failure_origin','First 20 eligible defensive opportunities after the failure’s half-inning, while bank = one; stop at game end/second failure.\n95% difference interval −0.02 to +0.79 pp. Repeated reviewers and role-cycle timing prevent a teammate-spillover interpretation.')
fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.subplots_adjust(bottom=.27,wspace=.38,top=.80)
for j,c in enumerate(['A_to_B','B_to_C','C_to_D']):r=pred(5,comparison=c);bar(ax[0],r.estimate*1000,j,r,color=BLUE if j==0 else ORANGE,mult=1000)
ax[0].set_yticks([0,1,2],['A → B\nAdd context','B → C\nAdd pitch features','C → D\nAdd players'],fontsize=10);ax[0].invert_yaxis();ax[0].axvline(0,color=GRAY,ls='--');ax[0].axvspan(-.5,.5,alpha=.08,color=GRAY);ax[0].set_xlabel('Test log-loss improvement × 1,000\nPositive favors added features');ax[0].set_title('Context helps; added features are uncertain')
cal=pd.read_csv(R/'calibration.csv')
for model,color in [('B',BLUE),('C',ORANGE),('D',GRAY)]:
 z=cal[cal.model.eq(model)&cal.n.ge(30)];ax[1].plot(z.predicted,z.observed,'o-',label=model,color=color,ms=4)
ax[1].plot([0,.6],[0,.6],ls='--',color='#aab8c0');ax[1].set_xlim(0,.6);ax[1].set_ylim(0,.6);ax[1].set_xlabel('Mean predicted request probability');ax[1].set_ylabel('Observed request proportion');ax[1].legend(title='Model',frameon=False);ax[1].set_title('Held-out reliability (bins with n ≥ 30)')
fig.suptitle('5 · Defensive pitch characteristics: no established gain or equivalence',fontsize=15)
done(fig,'05_predictive_value','Identical August–September test sample: 41,145 calls, 427 games. Numeric missingness is retained.\nIntervals condition on fitted training models; shaded ±0.0005 log-loss margin. Calibration curves are descriptive.')

def hp(i):return f'{T.loc[T.investigation.eq(i),"holm_p"].iloc[0]:.4g}'
sections=[]
def add(title,method,result,verdict,contribution,figure):sections.append(dict(title=title,method=method,result=result,verdict=verdict,contribution=contribution,figure=figure))
r=est(1,'difference');orr=est(1,'log_OR');pp=pred(1);r90=(r.estimate-t.ppf(.95,29)*r.se,r.estimate+t.ppf(.95,29)*r.se)
add('1. Opponent challenge inventory',
 'Adjusted logistic request model on 129,786 defensive opportunities; compare opponent zero versus available challenges, accounting for own bank, continuous geometry, count, game context and strictly prior success/opportunity histories. Zero-bank support: 8,169 opportunities and 232 requests; only 246 opportunities occur in innings 1–3. Refit in innings 4–9 and in a broadly restricted history cohort.',
 f'Adjusted challenge probability: exhausted {interval(est(1,"p1"),100,2)}% versus available {interval(est(1,"p0"),100,2)}%. Difference {interval(r,100,3)} percentage points. Exhausted-versus-two conditional OR {interval(orr,exp=True,digits=2)}; Holm p={hp(1)}. The zero-versus-available mixture is defined in the frozen plan. Later-stage and history-restricted differences are +0.035 pp (−0.301 to +0.372) and +0.051 pp (−0.296 to +0.398). Added exhaustion changes test log loss by improvement {interval(pp,digits=6)}. Secondary equivalence at ±0.5 pp is met: 90% interval {100*r90[0]:.3f} to {100*r90[1]:.3f} pp; TOST p=0.00117.',
 'Practically negligible at the chosen 0.5 pp margin, conditional on this model and target. This is a secondary equivalence conclusion, not evidence that every opponent-inventory relationship is zero.',
 'Adds a direct opponent-exhaustion check to existing own-inventory research. <a href="https://arxiv.org/html/2609.25525v1#S6">Lee et al., Section 6</a> already study remaining inventory; no priority claim is made. Opponent bank reflects earlier endogenous game events, and early-inning extrapolation remains a limitation.', '01_opponent_inventory')
add('2. Catcher challenge repeatability',
 'Catcher-initiated request is the outcome; 97 pitcher requests are zero catcher requests in the primary denominator and are excluded in a fixed-fit sensitivity. Compare context-only predictions with the same model plus shrunk catcher intercepts learned before August 1. Descriptive adjusted half-season effects use independent shrunk residual summaries; 63 catchers have ≥30 opportunities and ≥5 games in each period.',
 f'August–September log loss: 0.060062 context-only versus 0.060383 with catcher effects. Improvement {interval(pred(2),digits=6)}; Holm p={hp(2)}. Brier improvement {interval(pred(2,metric="brier"),digits=6)}. July improvement is +0.000064 (−0.000424 to +0.000551); excluding pitcher requests yields −0.000331 (−0.000862 to +0.000199). Exploratory adjusted-effect Spearman ρ={REP["rho"]:.3f} (95% interval {REP["low"]:.3f} to {REP["high"]:.3f}); game-bootstrap-only interval 0.031 to 0.366. Prior catcher identity is available for 95.4% of test opportunities.',
 'Inconclusive. Some descriptive rank stability is compatible with the data, but earlier catcher effects do not establish useful later predictive improvement. The primary superiority test and descriptive correlation answer different questions.',
 'Extends <a href="https://www.pascalinitiative.com/insights/who-sees-the-miss/">Pascal’s hitter repeatability study</a> to catcher decisions with correct initiator attribution. Pascal used reconstructed incorrect hitter calls; this population uses all eligible defensive called balls. Neither comparison identifies eyesight, innate ability or optimal decisions.', '02_catcher_repeatability')
role_table='<table><tr><th>Role</th><th>One remaining (%)</th><th>Two remaining (%)</th><th>Difference (pp)</th><th>Probability ratio</th><th>Conditional OR</th></tr>'
for role in ['Batter','Defense']:role_table+=f'<tr><td>{role}</td><td>{interval(est(3,"p1",role=role),100,2)}</td><td>{interval(est(3,"p0",role=role),100,2)}</td><td>{interval(est(3,"difference",role=role),100,2)}</td><td>{interval(est(3,"ratio",role=role),digits=3)}</td><td>{interval(est(3,"log_OR",role=role),exp=True,digits=3)}</td></tr>'
role_table+='</table>'
add('3. Offensive versus defensive inventory sensitivity',
 'Pooled logistic model with role-specific continuous geometry and context; test the role-by-one-remaining interaction against a common inventory coefficient. Standardize within each role’s fixed opportunity distribution. All 188,289 opportunities meet the coarse support rule; no fine comparison cells are required.',
 f'Defensive/batting inventory OR ratio {interval(est(3,"log_ratio_OR"),exp=True,digits=3)}; Holm p={hp(3)}. The simple model without histories gives 0.658 (0.546 to 0.793); coarse support gives the unchanged primary result. Relative probability declines are 40.4% for defense (34.3% to 46.5%) versus 21.4% for batting (14.0% to 28.8%); their probability-ratio ratio is {interval(est(3,"ratio_probability_ratios"),digits=3)}. The between-role absolute decline difference is {interval(est(3,"between_role_RD"),100,2)} pp. Thus the absolute declines themselves do not establish greater sensitivity. {role_table}'+
 'Reusing the saved overlap target gives −1.21 pp for defense and −1.13 pp for batting; original overlap-weighted estimates were −1.45 and −1.59 pp on different group-weighted targets. These point contrasts cannot substitute for the pooled interaction test. The earlier spatial audit also found that constant odds shifts can generate spatial differences in absolute probability. Adding the role interaction improves later log loss by only 0.000080 (−0.000034 to +0.000194).',
 'Supported as an observational difference on the conditional odds and standardized relative-probability scales. The primary OR-ratio interval lies below the prespecified 0.8 practical threshold; predictive gain is small and uncertain.',
 'Refines existing inventory findings through a direct between-role test and shows why comparing raw absolute declines can mislead. <a href="https://arxiv.org/html/2609.25525v1#S6">Lee et al.</a> and <a href="https://arxiv.org/html/2610.39452v1">Pipping-Gamón et al.</a> already examine inventory and shared challenge value; both cited works are preprints. This adds a careful relative-scale comparison, not a causal scarcity mechanism.', '03_role_inventory')
add('4. Failed challenge origin and later defense',
 'Use the first 20 eligible defensive opportunities after the first failed review’s half-inning ends, with one remaining challenge. Follow across inning endings, stop at the second failure or regulation game end, and adjust for elapsed eligible opportunities, physical pitches, failure inning, histories, geometry and game context. Both origins meet the frozen ≥50-request/≥30-game support minimum.',
 f'After batting-origin failure: 11,783 opportunities, 242 later requests, 810 team-games; after defensive-origin failure: 11,493 opportunities, 182 requests, 763 team-games. Adjusted later request probability is {interval(est(4,"p1"),100,2)}% versus {interval(est(4,"p0"),100,2)}%. Difference {interval(est(4,"difference"),100,2)} pp; OR {interval(est(4,"log_OR"),exp=True,digits=2)}; Holm p={hp(4)}. The interval includes zero and a difference exceeding the 0.5 pp practical margin.',
 'Inconclusive for the role-origin association. A distinct-teammate mechanism is not feasible with the existing comparable support: the prior identity audit retained only 11 versus 77 requests after excluding the failed reviewer and requiring shared contexts.',
 'This origin question was already investigated locally on November 28. The fixed follow-up window supplies a cleaner, bounded exposure definition, not a new teammate discovery. <a href="https://arxiv.org/html/2610.39452v1">Existing dynamic inventory work</a> motivates shared resources, but cannot identify this mechanism. Repeated reviewers, endogenous survival with bank one, and differing role-cycle timing prevent causal or psychological claims.', '04_failure_origin')
mt=M[(M.investigation==5)&M.period.eq('primary')&M.model.isin(['A','B','C','D'])];mtab='<table><tr><th>Model</th><th>Log loss</th><th>Brier</th><th>Calibration intercept</th><th>Slope</th></tr>'
for _,z in mt.iterrows():mtab+=f'<tr><td>{z.model}</td><td>{z.logloss:.6f}</td><td>{z.brier:.6f}</td><td>{z.calibration_intercept:.3f}</td><td>{z.calibration_slope:.3f}</td></tr>'
mtab+='</table>';pc=pred(5,comparison='B_to_C');pb=pred(5,metric='brier',comparison='B_to_C')
add('5. Incremental defensive pitch information',
 'Same 41,145 August–September opportunities in 427 games for all models. Train through July; training-only encoders, medians and scaling. A: geometry. B: + context/history/inventory. C: + speed, type, movement, spin, release position/extension and approach angles. D: + shrunk catcher, pitcher and batter intercepts. Retain rows with missing numeric tracking; omit arm angle because 94.7% is missing.',
 f'Adding pitch characteristics (B→C) changes test log loss from 0.061209 to 0.061743: improvement {interval(pc,digits=6)}, Holm p={hp(5)}. Brier improvement {interval(pb,digits=6)}. Secondary equivalence fails: log-loss 90% interval {pc.low90:.6f} to {pc.high90:.6f} exceeds ±0.0005; Brier interval {pb.low90:.6f} to {pb.high90:.6f} exceeds ±0.0001. July alone is compatible with negligible improvements, but does not replace the primary later period. '+mtab+
 'Calibration ideal: intercept 0, slope 1. Model B predicts 1.98% requests versus 2.66% observed; later models underpredict prevalence. Calendar month is categorical, so unseen test months map to the training reference. These results concern the frozen model classes, and temporal drift limits broader conclusions. Full paired A→B, B→C and C→D intervals are in the results CSV.',
 'Inconclusive. No reliable added predictive value is established; neither practical equivalence nor a harmful effect is established across the broader uncertainty envelope.',
 'A defensive counterpart to <a href="https://www.pascalinitiative.com/insights/the-challenge-threshold/">Pascal’s limited hitter pitch-information finding</a>. The different opportunity population prevents numerical equivalence with that study. This supports cautious reporting of a negative predictive comparison, not a conclusion that pitch characteristics cannot affect perception.', '05_predictive_value')

intro='All five investigations were attempted. Only exploration outcomes were used: 1,339 games, 58,503 batting and 129,786 defensive opportunities. All 483 reserved games remain untouched. The plan and structural addendum were frozen before inspecting new model results; this is exploratory follow-up on previously studied games, not independent confirmation. All reported intervals are pointwise 95% unless marked 90%.'
inference='Inference uses a conservative envelope of game clustering and repeated-team/catcher/pitcher working variances. Prediction intervals additionally include 2,000 paired game bootstraps, conditional on the fitted training models; they omit retraining uncertainty. Ridge nuisance estimates and support/model choices also introduce limitations. Five primary tests receive Holm correction. The equivalence and rank-stability results are secondary. No result is causal.'
ranking='Poster ranking: (1) Role difference in relative inventory association: strongest supported result, practically meaningful on the predefined relative scale and suitable as a focused addition to the existing inventory story. (2) Opponent exhaustion: useful bounded negative result, conditional on the model and 0.5 pp margin; include only briefly if space permits. (3) Defensive pitch information: credible negative predictive comparison, but equivalence is unresolved; optional methods sidebar. (4) Catcher repeatability: exploratory correlation without useful prospective gain; omit from the main poster. (5) Failure origin: uncertainty and reviewer/timing confounding outweigh its contribution; omit. No poster redesign was performed.'
css='body{font:17px/1.55 system-ui,sans-serif;color:#243c4b;max-width:1120px;margin:40px auto;padding:0 30px;background:#fbfcfd}h1{font-size:32px;line-height:1.2}h2{font-size:25px;margin-top:44px}p{max-width:1050px}a{color:#176b86}img{width:100%;background:white;border:1px solid #dde5e9;border-radius:8px}table{border-collapse:collapse;font-size:14px;width:100%;margin:18px 0}td,th{padding:8px;border-bottom:1px solid #dde5e9;text-align:left}th{background:#edf3f6}.verdict{border-left:4px solid #176b86;padding:10px 15px;background:#edf5f7}.note{font-size:14px;color:#526773}section{margin-bottom:55px}@media print{body{font-size:11px;margin:10px}h2{break-before:page}img{max-height:290px;object-fit:contain}section{margin-bottom:10px}}'
parts=[f'<!doctype html><html lang="en"><meta charset="utf-8"><title>ABS — Five focused investigations</title><style>{css}</style><body><h1>ABS: Five focused investigations</h1><p>December 8, 2026 · STC220 · Concise research results</p><p>{intro}</p><p class="note">{inference}</p>']
for s in sections:parts.append(f'<section><h2>{s["title"]}</h2><p><b>Method.</b> {s["method"]}</p><p><b>Result.</b> {s["result"]}</p><p class="verdict"><b>Verdict: {s["verdict"]}</b></p><p><b>Contribution.</b> {s["contribution"]}</p><img src="figures/{s["figure"]}.png" alt="{html.escape(s["title"])}"></section>')
parts += [f'<p><b>{ranking}</b></p><p class="note">Audit trail: <a href="Protocol.txt">frozen plan</a>, <a href="Protocol_addendum.txt">structural correction</a>, <a href="results/primary_tests.csv">five primary tests</a>, <a href="results/estimates.csv">estimates</a>, <a href="results/prediction_comparisons.csv">paired prediction intervals</a>. All pre-existing research files were preserved.</p></body></html>']
(OUT/'Report.html').write_text('\n'.join(parts))
# Plain-text companion is intentionally concise; HTML carries figures and comparison tables.
import re
plain=lambda s:html.unescape(re.sub('<[^>]+>',' ',s))
lines=['ABS: FIVE FOCUSED INVESTIGATIONS — December 8, 2026',intro,inference]
for s in sections:lines += ['\n'+s['title'],'Method: '+s['method'],'Result: '+plain(s['result']),'Verdict: '+s['verdict'],'Contribution: '+plain(s['contribution']),'Figure: figures/'+s['figure']+'.png']
lines += ['\n'+ranking,'Open Report.html for readable tables, figures, literature links and the audit trail.']
(OUT/'Short_Report.txt').write_text('\n\n'.join(lines)+'\n')
print('Created Report.html, Short_Report.txt, and five PNG/SVG figures.')
