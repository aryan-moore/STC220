"""Final focused forecasting report; replaces the archived audit-only phase."""
from audit import *
import html,os
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,Image,PageBreak
import pymupdf as fitz

f=pd.read_csv(OUT/'results_table.csv').set_index('split')
d=json.loads((OUT/'forecast_decision.json').read_text())
r=pd.read_csv(OUT/'forecast_results_table.csv')
c=pd.read_csv(OUT/'calibration_summary.csv');bins=pd.read_csv(OUT/'calibration_bins.csv')
refs=[
 dict(author='Sameer K. Deshpande and Abraham Wyner',year='2017',title='A hierarchical Bayesian model of pitch framing',url='https://doi.org/10.1515/jqas-2017-0027',finding='Umpire-specific called-strike probabilities, partial pooling and held-out prediction are established. The paper explicitly proposes incorporating earlier calls as future work. Its evaluated models do not perform this frozen first-three-to-later-innings ablation.'),
 dict(author='Riley Post, Jun Tang and Dale L. Zimmerman',year='2025',title='On the evolution of the accuracy, within-game consistency, and geometry of the called strike zone in Major League Baseball from 2008-2023',url='https://journals.sagepub.com/doi/full/10.1177/22150218251389237',finding='Whole-game convex-hull consistency and zone geometry are studied retrospectively; this is different from forecasting later decisions using only early calls.'),
 dict(author='Daniel L. Chen, Tobias J. Moskowitz and Kelly Shue',year='2016',title="Decision Making Under the Gambler's Fallacy: Evidence from Asylum Judges, Loan Officers, and Baseball Umpires",url='https://doi.org/10.1093/qje/qjw017',finding='Reports negative serial dependence in calls after case-quality adjustment. Sequential dependence is established, although this is not the requested frozen early-game forecasting comparison. Publisher abstract/search record and primary working-paper record inspected.'),
 dict(author='Emily-Anne Patt and James Stockton',year='n.d.',title='Noisy Judgments: A probability surface-based analysis of umpiring variability',url='https://www.sloansportsconference.com/research-papers/noisy-judgments-a-probability-surface-based-analysis-of-umpiring-variability',finding='The primary conference abstract describes a historical probability surface, low-pitch-count validation and within-game evaluation. This is close to the proposed practical motivation. The full-paper link failed to open; the exact forecasting protocol could not be verified.'),
 dict(author='Kichang Lee, Gyeongmin Han, Sungmin Lee and JeongGil Ko',year='2026',title='When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review',url='https://arxiv.org/html/2609.25525v1',finding='This preprint examines spatially specific subsequent-call adjustments following overturns and persistence into the next game. It studies feedback response rather than the same frozen first-three-inning predictive ablation.'),
 dict(author='MLB Advanced Media',year='n.d.',title='Statcast Search CSV Documentation',url='https://baseballsavant.mlb.com/csv-docs',finding='Official documentation labels umpire deprecated and describes 2026 midpoint coordinates/ABS zone bounds. This study uses only 2026 geometry and makes no cross-era common-zone assumption.'),
]
save('literature_originality_audit',pd.DataFrame(refs))
(OUT/'references.txt').write_text('\n\n'.join(f"{x['author']} ({x['year']}). {x['title']}.\n{x['url']}\nAssessment/access: {x['finding']}" for x in refs)+'\n\nAll primary-source records inspected November 30, 2026. No external game-level dataset acquired.\n')

def row(target,metric):return r[r.target.eq(target)&r.metric.eq(metric)].iloc[0]
def fmtci(z,scale=1,places=6):return f"{z.gain*scale:.{places}f} [{z.ci_low*scale:.{places}f}, {z.ci_high*scale:.{places}f}]"

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
fig,(ax,cal)=plt.subplots(1,2,figsize=(9,3.35),gridspec_kw={'width_ratios':[1.15,1]})
labels=['All later calls\n132,733 pitches','Uncertain baseline (0.1-0.9)\n24,562 pitches','Early-location common mix\n14,715 pitches (11.1%)']
for i,target in enumerate(['all_later_calls','baseline_borderline_p0.1_0.9','early_location_standardized']):
 z=row(target,'ll');color='#235f7a' if i<2 else '#aa6b31'
 ax.errorbar(z.gain*1000,2-i,xerr=[[1000*(z.gain-z.ci_low)],[1000*(z.ci_high-z.gain)]],fmt='o',capsize=4,color=color,markersize=5)
ax.axvline(0,color='#687c85',lw=.9);ax.set(yticks=[2,1,0],yticklabels=labels,xlim=(-.12,1.82),ylim=(-.55,2.55),xlabel='Log-loss gain x 1,000 (A minus B)')
ax.set_title('A  Small positive forecast increment',loc='left',fontsize=10,pad=10)
for model,color,marker in [('A','#235f7a','o'),('B','#b77136','s')]:
 z=bins[bins.model.eq(model)]
 # Plot residual calibration so small deviations remain visible.
 yy=z.observed-z.mean_prediction
 cal.errorbar(z.mean_prediction,yy,yerr=[z.observed-z.observed_ci_low,z.observed_ci_high-z.observed],fmt=marker+'-',markersize=3.5,lw=.9,capsize=2,color=color,label='Baseline A' if model=='A' else '+ early history B')
cal.axhline(0,color='#687c85',lw=.9,ls='--');cal.set(xlim=(0,1),xlabel='Mean predicted called-strike probability',ylabel='Observed minus predicted')
cal.yaxis.set_major_formatter(PercentFormatter(1,decimals=0));cal.set_title('B  Calibration remains similar',loc='left',fontsize=10,pad=10);cal.legend(frameon=False,fontsize=8,loc='lower left')
fig.subplots_adjust(left=.25,right=.985,top=.86,bottom=.20,wspace=.50)
for ext in ['png','svg','pdf']:fig.savefig(OUT/('forecast_performance.'+ext),dpi=240,bbox_inches='tight')
plt.close(fig)

table=[]
for target,label in [('all_later_calls','All later calls'),('baseline_borderline_p0.1_0.9','Uncertain baseline'),('early_location_standardized','Early-location mix')]:
 for metric,title in [('ll','Log loss'),('bs','Brier')]:
  z=row(target,metric);table.append([label+' / '+title,f'{z.baseline:.6f}',f'{z.early_history:.6f}',fmtci(z)])
save('final_results_table',pd.DataFrame(table,columns=['population_and_metric','baseline_A','early_history_B','A_minus_B_and_95CI']))

pages=[[
 ('title','Early calls predict a little.\nThe final-project decision is no-go.'),
 ('p','<b>Question:</b> can teams learn an umpire\'s zone during a game? A fixed game-level test finds a small positive increment from first-three-inning calls. It cannot establish an increment beyond historical umpire identity because every authorized umpire ID is missing. <b>Finalize the existing boundary-composition paper.</b>'),
 ('table',(['Exploration: innings 4-9','Baseline A','+ history B','Gain [pointwise 95% CI]'],table,[150,66,66,222])),
 ('p','<b>Table 1.</b> Positive A minus B favors early history. All targets contain 1,339 games. Primary and uncertain-pitch metrics weight pitches equally; the spatial check weights games equally after reweighting common cells. Natural-log loss and Brier have different units. Intervals are paired game-bootstrap intervals conditional on the fitted training procedure, not independent confirmation.'),
 ('image','forecast_performance.png'),
 ('p','<b>Figure 1.</b> A: log-loss gains with 2,000 paired game-bootstrap intervals. The common-mix row has a different, restricted target population. B: fixed-decile calibration residuals with game-bootstrap uncertainty for observed rates. Horizontal zero denotes calibration. Differences between A and B are small.'),
 ('p','Primary log loss improves by <b>0.000282 per pitch (0.203%)</b>; Brier improves by 0.0000676. Mean absolute probability changes are <b>0.39 pp overall</b> and <b>1.68 pp</b> among 24,562 pitches with baseline probability 0.1-0.9. These are forecast changes, not extra correct calls, runs or wins. The primary gain misses the pre-fit planning benchmark of 0.001 log loss per pitch; that benchmark is editorial, not a validated baseball utility threshold.'),
],[
 ('title','Data, timing and the single fixed comparison'),
 ('p','<b>Actual authorized coverage.</b> Training: 603 games, 177,218 raw events, 91,126 usable initial calls (31,613 early; 59,513 later). Exploration: 1,339 games, 395,843 raw events, 202,937 usable initial calls (70,204 early; 132,733 later). Every game has both phases. The 483 protected games are excluded from all data queries and cached observations.'),
 ('p','The outcome is the <b>original human call</b>, strike=1 and ball=0, including calls later overturned. All 8,414 authorized review records reconcile with the initial-call reconstruction. Retain ball, blocked_ball and called_strike descriptions with valid coordinates/zone bounds, innings 1-9; exclude pitchouts and automatic events. No future whole-game position-player filter is used. These are called-pitch observations, not legal ABS challenge opportunities.'),
 ('p','<b>Fatal identity gap.</b> All 573,061 authorized pitch rows have SQL NULL in <i>umpire</i>. The four MLB tables provide no alternative umpire assignment. Thus historical person effects, repeated-umpire clustering and within-game umpire replacements cannot be audited. Game ID is used for grouping only, never treated as an umpire ID or predictive feature. Official Statcast documentation also labels umpire deprecated [6].'),
 ('h','Baseline A and frozen early-history update B'),
 ('p','A is one fixed histogram gradient-boosted probability model: 100 iterations, learning rate 0.1, 15 leaves, minimum leaf size 100, L2 penalty 10, no early stopping or tuning. Inputs are horizontal/vertical location, measured zone bounds, normalized vertical position and rounded-zone signed distance; count, batter/pitcher hand, pitch type/speed, catcher ID, batting/fielding team, inning/half, outs, base occupancy, clipped score margin and month. Training-only category maps handle missing/unseen values. There is no participant outcome, final ruling, game ID or future total among inputs.'),
 ('p','Five fixed <b>game-disjoint</b> folds generate out-of-game training probabilities. For each game\'s innings 1-3, compute residual sum r = sum(y - p) and information I = sum[p(1 - p)]. Training early calls alone determine mu = sum(r)/sum(I) and tau-squared = max{0, sum[(r - mu I)<super>2</super> - I]/sum(I<super>2</super>)}. The approximate empirical-Bayes offset is a = tau-squared(r - mu I)/(1 + tau-squared I).'),
 ('p',f'Estimated mu = {d["mu"]:.4f}; tau-squared = {d["tau2"]:.4f}. The median exploration shrinkage weight is {d["median_exploration_shrink_weight"]:.3f}: most noisy early deviations are pulled strongly toward zero. B = logistic[logit(A) + a], with coefficient fixed at 1. No later call is used to estimate its own game\'s offset. This scalar strike-propensity update does not learn a directional boundary shape.'),
 ('p','The final A model fits only the 603 training games and supplies exploration probabilities. <b>Innings 1-3 are the complete game-history input; innings 4-9 are the evaluation outcomes.</b> Each later pitch\'s actual geometry/current context is conditioned on when that pitch is evaluated. This does not forecast unknown pitch locations at the end of inning 3. Because the frozen training split spans the season, this is retrospective game-disjoint validation, not a chronologically deployed live system.'),
],[
 ('title','What the diagnostic establishes and leaves unresolved'),
 ('h','Location composition and calibration'),
 ('p','The baseline already conditions flexibly on current pitch geometry, and A and B are scored on exactly the same later pitches. A pre-fixed distribution check groups normalized horizontal location in 0.25-unit cells, normalized vertical location in 0.20-unit cells, and batter hand. Within each game, retain cells observed in both phases and weight later cell losses by that game\'s early common-cell proportions; then average games equally.'),
 ('p','This retains <b>14,715 later calls (11.1%)</b> and 13,867 early calls. All 1,339 games contribute, but most later locations lack exact early-cell support. Standardized log-loss gain is <b>0.001075 [0.000540, 0.001583]</b>; Brier gain is 0.000336 [0.000144, 0.000526]. A positive increment survives this coarse check. It does not rule out within-cell misspecification, geometry interactions or selection into the small common-support subset, and cannot be substituted for the primary full-sample effect.'),
 ('p','Evaluation-only logistic calibration gives intercept/slope <b>A: 0.091 / 1.003; B: 0.079 / 1.005</b>. Game-clustered 95% intervals are A intercept [0.059, 0.123], slope [0.988, 1.018]; B intercept [0.047, 0.111], slope [0.990, 1.020]. Ideal joint values are 0 and 1. Both retain overall strike underprediction; middle-probability bins show larger local deviations (Figure 1). Adding history changes calibration only modestly. These diagnostics do not recalibrate the forecasts.'),
 ('h','Uncertainty and attribution'),
 ('p','Resample exploration games in paired draws, retaining both models\' losses on every sampled game. The 2,000 percentile intervals preserve dependence within games. They condition on the final baseline, cross-fits and training-derived shrinkage; no training refit uncertainty is included. Umpire clustering across games is impossible without IDs and could widen uncertainty. All intervals are pointwise and do not account for the broader history of exploratory topic selection.'),
 ('p','The gain could reflect stable umpire identity, catcher/pitcher/batter composition, park/tracking conditions or baseline misspecification. Catcher and team adjustment cannot establish that those alternatives are absent. The study therefore demonstrates <b>a small game-level forecast association</b>, not identified umpire learning beyond a known historical zone, and not a causal effect of early calls or ABS.'),
 ('h','Practical reading'),
 ('p','The early signal moves uncertain-pitch probabilities by an average 1.68 pp [1.62, 1.76]; overall changes average 0.39 pp [0.37, 0.41]. This could motivate a modest confidence update in a research tool. It does not validate take/swing advice, challenge decisions, pitcher targeting, run prevention or win improvement. A scalar propensity estimate cannot tell a hitter which specific edge to change behavior on. Given the small primary gain and unresolved identity check, the current data do not justify replacing the completed final project.'),
],[
 ('title','Originality assessment and final recommendation'),
 ('p','<b>Originality is plausible only in a narrow evaluation design.</b> The primary methods inspected do not establish the exact frozen innings-1-3 to innings-4-9 increment after historical-identity adjustment. That bounded search result is not proof of priority. Individual zones, within-game consistency, small-sample zone estimation and sequential call dependence are already studied; a new cutoff or the 2026 season alone is not a substantial contribution.'),
 *[('p',f'<b>[{i+1}] {x["author"]} ({x["year"]}).</b> <i>{x["title"]}.</i> {x["finding"]} <link href="{x["url"]}" color="#205e7a">Primary source</link>.') for i,x in enumerate(refs[:5])],
 ('p',f'<b>[6] {refs[5]["author"]}.</b> <i>{refs[5]["title"]}.</i> {refs[5]["finding"]} <link href="{refs[5]["url"]}" color="#205e7a">Official documentation</link>.'),
 ('h','Choose the already written boundary-composition paper'),
 ('p','<b>No-go for a new umpire-learning paper at this deadline.</b> The numerical signal is positive, but the required identity-independent increment is unverified and the full-sample improvement is small. The closest low-pitch-count work also prevents a strong novelty claim. Do not start a new metadata-repair project or another topic search.'),
 ('p','Finalize <i>Boundary Mix and Apparent ABS Correction Gaps Across Strike-Zone Profiles</i>. Its saved descriptive result is an observed 3.62 pp correction gap, with a five-boundary composition component of <b>+1.91 pp [0.90, 2.91]</b> and a finer 23-cell component of <b>+1.06 pp [-0.26, 2.38]</b>. The latter retains 87.9% of extreme-group estimated errors. Different resolution and retained populations explain why these are not interchangeable; the finer estimate is less conclusive.'),
 ('p','Make that coarse/fine comparison the main result, keep all estimates exploratory, and explain how error exposure helps interpret hitter correction rates. Missing umpire IDs limits causality but does not prevent descriptive accounting. Retain the existing limits: measured zone profiles are not physical height; upper/lower asymmetry is established; no discrimination, causal mediation or guaranteed player-development gain is identified.'),
 ('p','<b>Reproduce:</b> run audit.py, forecast.py, verify_forecast.py, report.py and finalize.py in the matching dated analysis directory using the existing analysis/.venv environment. RUN.txt lists exact commands, package versions and artifact roles. The fixed protocol, row-level predictions, fold assignments, signal summaries, calibration tables and query ledger are saved. All 2,621 earlier artifacts and the source SQLite/cache remain unchanged; protected outcomes are not accessed. The archived development_data_gate_only folder describes the earlier audit phase, not the final numerical analysis.'),
]]

font=Path('/System/Library/Fonts/Supplemental')
for name,fn in [('Audit','Arial.ttf'),('Audit-Bold','Arial Bold.ttf'),('Audit-Italic','Arial Italic.ttf')]:pdfmetrics.registerFont(TTFont(name,str(font/fn)))
pdfmetrics.registerFontFamily('Audit',normal='Audit',bold='Audit-Bold',italic='Audit-Italic',boldItalic='Audit-Bold')
styles={
 'p':ParagraphStyle('body',fontName='Audit',fontSize=9.3,leading=12.2,spaceAfter=8,textColor=colors.HexColor('#20313b')),
 'h':ParagraphStyle('sub',fontName='Audit-Bold',fontSize=11,leading=14,spaceBefore=4,spaceAfter=8,textColor=colors.HexColor('#205e7a')),
 'title':ParagraphStyle('title',fontName='Audit-Bold',fontSize=17,leading=21,spaceAfter=13,textColor=colors.HexColor('#183b4d')),
 'cell':ParagraphStyle('cell',fontName='Audit',fontSize=8,leading=10.4),
 'head':ParagraphStyle('head',fontName='Audit-Bold',fontSize=8,leading=10.4,textColor=colors.white),
}
story=[];htmlpages=[]
for i,items in enumerate(pages):
 if i:story.append(PageBreak())
 hs=[]
 for kind,value in items:
  if kind in ['title','p','h']:
   story.append(Paragraph(value,styles[kind]));tag={'title':'h2','h':'h3','p':'p'}[kind];hs.append(f'<{tag}>{value}</{tag}>')
  elif kind=='image':story.extend([Image(str(OUT/value),width=504,height=188),Spacer(1,8)]);hs.append(f'<img src="{value}" alt="Forecast gains and calibration on authorized exploration games">')
  else:
   headers,rows,widths=value;data=[[Paragraph(html.escape(str(x)),styles['head']) for x in headers]]+[[Paragraph(html.escape(str(x)),styles['cell']) for x in rr] for rr in rows]
   table=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1);table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#205e7a')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f0f4f6'),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#bdcad0'))]));story.extend([table,Spacer(1,8)])
   hs.append('<table><thead><tr>'+''.join('<th>'+html.escape(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in rr)+'</tr>' for rr in rows)+'</tbody></table>')
 htmlpages.append('<section>'+''.join(hs)+'</section>')
def furniture(c,doc):
 c.setFont('Audit',8);c.setFillColor(colors.HexColor('#58717e'));c.drawString(54,763,'STC 220  |  EARLY-TO-LATE CALL FORECAST FEASIBILITY  |  NOVEMBER 30, 2026');c.setStrokeColor(colors.HexColor('#bdcad0'));c.line(54,753,558,753);c.drawString(54,28,'Exploratory game-level diagnostic  |  Protected games excluded');c.drawRightString(558,28,str(doc.page))
doc=SimpleDocTemplate(str(OUT/'feasibility_audit.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=57,bottomMargin=48,title='Early-to-late called-strike forecasting: feasibility and final-project decision',author='STC 220 research');doc.build(story,onFirstPage=furniture,onLaterPages=furniture)
web='<!doctype html><html><head><meta charset="utf-8"><title>STC 220 early-to-late forecast feasibility</title><style>body{max-width:960px;margin:35px auto;padding:0 20px;font:16px/1.5 Arial,sans-serif;color:#20313b}h2,h3{color:#205e7a}h2{border-top:1px solid #bdcad0;padding-top:24px}table{border-collapse:collapse;width:100%;font-size:14px;margin:15px 0}td,th{text-align:left;padding:9px;vertical-align:top;border-bottom:1px solid #bdcad0}th{background:#205e7a;color:white}tr:nth-child(even){background:#f0f4f6}img{max-width:100%;height:auto}a{color:#205e7a}</style></head><body>'+''.join(htmlpages)+'</body></html>'
(OUT/'feasibility_audit.html').write_text(web.replace('<link href=','<a href=').replace('</link>','</a>'))
pdf=fitz.open(OUT/'feasibility_audit.pdf');qa=OUT/'qa';qa.mkdir(exist_ok=True);texts=[]
for i,p in enumerate(pdf):p.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False).save(qa/f'page_{i+1:02}.png');texts.append(p.get_text())
(qa/'extracted_text.txt').write_text('\n\f\n'.join(texts));dump('report_manifest.json',dict(pages=len(pdf),expected_pages=4,page_characters=[len(x) for x in texts],pdf_sha256=sha(OUT/'feasibility_audit.pdf'),figure_sha256=sha(OUT/'forecast_performance.png'),earlier_artifacts_preserved=preserve()))
print(json.dumps(dict(pages=len(pdf),expected_pages=4,page_characters=[len(x) for x in texts])),flush=True)
