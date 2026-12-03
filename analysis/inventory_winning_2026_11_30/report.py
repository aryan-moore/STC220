"""Feasibility deliverables only. No full paper is generated after a no-go."""
from common import *
import os,html,re
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image
import pymupdf as fitz

M=pd.read_csv(OUT/'prediction_metrics.csv').set_index(['landmark','model']);C=pd.read_csv(OUT/'paired_prediction_comparisons.csv');G=pd.read_csv(OUT/'final_figure_points.csv');S=pd.read_csv(OUT/'mechanism_summary.csv').set_index('zero_at7');V=json.loads((OUT/'verification_summary.json').read_text());CAL=pd.read_csv(OUT/'calibration_summary.csv').set_index(['landmark','model'])
def cmp(inning,metric='log_loss',comparison='A minus B'):return C[C.landmark.eq(inning)&C.metric.eq(metric)&C.comparison.eq(comparison)].iloc[0]
def ci(r,fit=True,n=5):return f"[{r['fit_aware_lo95' if fit else 'conditional_lo95']:+.{n}f}, {r['fit_aware_hi95' if fit else 'conditional_hi95']:+.{n}f}]"
def calvalue(mod,key):
 r=CAL.loc[(7,mod)]
 if key=='intercept':return f"{r.calibration_intercept:+.3f} [{r.intercept_lo95:+.3f},{r.intercept_hi95:+.3f}]"
 if key=='slope':return f"{r.calibration_slope:.3f} [{r.slope_lo95:.3f},{r.slope_hi95:.3f}]"
 return f"{100*r[key]:.2f}"+(' percentage points' if key=='ece10' else '%')

REFS=[
 dict(id='Pipping2026',authors='Jonathan Pipping-Gamon, Zach Sissman, Lila Dodson and Abraham J. Wyner',year='2026',title='Challenge or Pass? A Dynamic Policy for MLB\'s Automated Ball-Strike System',outlet='arXiv:2610.39452v1, October 29; preprint',url='https://arxiv.org/html/2610.39452v1',checked='Primary full HTML, methods and discussion. Dynamic run-value policy and retained/spent inventory; discussion identifies a win-probability objective as an extension. No published numerical performance used for specification selection.'),
 dict(id='Pathak2026',authors='Poshak Pathak',year='2026',title='Spending a Scarce Option Under Perceptual Noise: Optimal Challenge Policy for Major League Baseball\'s Automated Ball-Strike System',outlet='alphaXiv working paper, October 21; direct 28-page PDF',url='https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf',checked='Primary PDF, especially Sections3,5-7 and14. Win-probability stakes, dynamic shadow prices and rule simulations are already central. Modeled accumulated reversal value is not a count of actual games won.'),
 dict(id='Savant',authors='MLB Advanced Media',year='2026',title='ABS Metrics Documentation',outlet='Baseball Savant, official definitions',url='https://baseballsavant.mlb.com/abs-metrics-documentation',checked='Primary definitions of legal challenge opportunity, reasonable pitch, run-value confidence benchmark and separation of framing from challenge value. Position-player and outage exclusions cannot be fully verified in our source.'),
 dict(id='ChallengeUmp',authors='Challenge The Ump',year='2026',title='Methodology',outlet='Independent public dashboard',url='https://challengetheump.com/methodology/',checked='Primary methodology explicitly uses standings and Pearson correlations between team challenge performance and winning. This is season-level association, not a held-out inventory-at-landmark ablation. No numerical correlations imported.'),
 dict(id='Arora2026',authors='AyanArora29',year='2026',title='Use It or Lose It - MLB\'s 2026 ball-strike challenges',outlet='Public research repository; README inspected, no external game data fetched',url='https://github.com/AyanArora29/use-it-or-lose-it',checked='Repository README describes win-probability dynamic allocation, realized-versus-modeled reversal value and model calibration. It does not establish our landmark inventory increment in actual-game winner prediction.'),
 dict(id='ABSCharts',authors='The ABS Challenge',year='2026',title='Methodology',outlet='Independent public analysis',url='https://abscharts.com/writeup/methodology/',checked='Primary methods describe a dynamic option cost and a win-probability engine. A win-value engine is not an empirical A/B held-out winner-prediction comparison.'),
 dict(id='Clemens2026',authors='Ben Clemens',year='2026',title='An Early, Nerdy Look At The Challenge System',outlet='FanGraphs, April1; original public analysis',url='https://blogs.fangraphs.com/an-early-nerdy-look-at-the-challenge-system/',checked='Primary article distinguishes run-value stakes, retrospective win value, selected challenges and future resource cost. No data or numerical results imported.'),
 dict(id='MLBWE',authors='Major League Baseball',year='n.d.',title='Win Expectancy (WE)',outlet='Official glossary',url='https://www.mlb.com/glossary/advanced-stats/win-expectancy',checked='Official definition: current-state win probability. Our predictions are trained independently.'),
 dict(id='MLBschema',authors='MLB Advanced Media',year='n.d.',title='Statcast Search CSV Documentation',outlet='Baseball Savant',url='https://baseballsavant.mlb.com/csv-docs',checked='Official pre/post score, pre-pitch state and geometry conventions. 2026 coordinates are middle-of-plate and zone bounds ABS-defined; our geometry analyses use2026 only.')
]
save('verified_references',pd.DataFrame(REFS));(OUT/'references.txt').write_text('\n\n'.join(f"[{r['id']}] {r['authors']} ({r['year']}). {r['title']}. {r['outlet']}.\n{r['url']}\nVerification: {r['checked']}" for r in REFS)+'\n')

# One main figure. The additional context screen removes extrapolated reference
# cells without changing any model or outcome-based selection.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(9.2,3.8),gridspec_kw={'width_ratios':[1.8,1]})
palette={0:'#b34d46',1:'#bd811c',2:'#21668b'};markers={0:'D',1:'s',2:'o'}
base=G.groupby('home_margin',as_index=False).first();base=base[base.home_margin.isin(G.loc[G.figure_supported,'home_margin'])];ax.plot(base.home_margin,100*base.pA,'--',color='#646c70',lw=1,label='Model A baseline')
for stock in [2,1,0]:
 q=G[G.home_inventory.eq(stock)&G.figure_supported].sort_values('home_margin');offset={0:0,1:-.05,2:.05}[stock]
 ax.errorbar(q.home_margin+offset,100*q.pB,yerr=np.vstack([100*(q.pB-q.pB_lo95),100*(q.pB_hi95-q.pB)]),color=palette[stock],marker=markers[stock],lw=1.2,capsize=3,label=f'Model B: {stock} left',markersize=5,linestyle='-' if len(q)>1 else 'none')
ax.set(xlim=(-3.25,3.25),ylim=(0,100),xticks=range(-3,4),yticks=range(0,101,25),xlabel='Home score margin at start of top 7th',ylabel='Predicted home win probability (%)');ax.set_title('Score and inventory: supported contexts',loc='left',fontsize=10)
tied=G[G.home_margin.eq(0)].sort_values('home_inventory')
for r in tied.itertuples(index=False):
 bx.errorbar(r.home_inventory,100*r.pB,yerr=[[100*(r.pB-r.pB_lo95)],[100*(r.pB_hi95-r.pB)]],marker=markers[r.home_inventory],color=palette[r.home_inventory],capsize=5,markersize=6)
bx.axhline(100*tied.pA.iloc[0],ls='--',color='#646c70',lw=1);bx.set(xlim=(-.4,2.4),ylim=(0,100),xticks=[0,1,2],yticks=range(0,101,25),xlabel='Home challenges remaining',ylabel='Predicted home win probability (%)');bx.set_xticklabels([f'{int(r.home_inventory)}\n{int(r.training_games)} / {int(r.exploration_games)}' for r in tied.itertuples(index=False)]);bx.set_title('Tied score: sparse zero-bank support',loc='left',fontsize=10)
fig.legend(*ax.get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,-.015),fontsize=8.5);fig.tight_layout(rect=(0,.08,1,1),w_pad=2)
for ext in ['png','svg','pdf']:fig.savefig(OUT/('win_probability_inventory.'+ext),dpi=230,bbox_inches='tight')
plt.close(fig)

PAGES=[]
def page(title,items):PAGES.append((title,items))
def p(x):return ('p',x)
def sub(x):return ('h',x)
def table(head,rows,widths):return ('table',(head,rows,widths))

page('No-go: no validated win-prediction gain',[
 p('<b>Decision.</b> Do not switch the one-week final project to inventory and winning. At the prespecified seventh-inning landmark, the fixed inventory model predicts exploration-game winners slightly worse than the baseline. Training uncertainty remains too wide to conclude that inventory has no useful signal in general. The optional pitcher study is underpowered. No full paper was built.'),
 table(['Landmark','Baseline A\nlog loss / Brier','+ Inventory B\nlog loss / Brier','Log-loss improvement\nA minus B; fit-aware95% CI'],[
  [str(i),f"{M.loc[(i,'A'),'log_loss']:.5f} / {M.loc[(i,'A'),'brier']:.5f}",f"{M.loc[(i,'B'),'log_loss']:.5f} / {M.loc[(i,'B'),'brier']:.5f}",f"{cmp(i).improvement:+.5f}\n{ci(cmp(i))}"] for i in [5,7,9]], [55,126,126,197]),
 p('<b>602 training games; 1,337 exploration games at every landmark.</b> Lower log loss and Brier are better; positive A-minus-B improvement favors inventory. Inning7 is primary. Fifth/ninth are secondary uses of the same games, not independent replications.'),
 ('image','win_probability_inventory.png'),
 p('<b>Figure1.</b> Home win probability at start of the top of inning7, opponent inventory2, equal 2025 team strength and zero pre-landmark pitch/opportunity differences. Bars are 95% training-game-refit intervals. Shown cells require at least5 training and10 exploration games and interpolation within observed covariate combinations in both samples. Unsupported points are omitted. Right-panel labels give training / exploration game counts. Zero inventory has only one supported score here: tied, with5 /12 games. These fitted differences do not establish causal inventory value or improved prediction.'),
 p('<b>Practical reading.</b> Remaining challenges give teams a way to correct later calls, but the observed stock does not deliver a validated winner-prediction improvement in this study. Resource value and incremental predictive information are different quantities.'),
])

page('Literature and originality audit',[
 table(['Closest source','What is already studied','Potential contribution here'],[
 ['Challenge or Pass?\nPipping-Gamon et al.,2026','Dynamic run-value challenge policy; future opportunity cost; temporal policy evaluation. Win probability is discussed as an extension.','Observed stock at a fixed inning, evaluated by actual winner-prediction loss. This does not create a new optimization or option-value theory.'],
 ['Spending a Scarce Option\nPathak,2026','Perceptual noise, a win-probability objective, inventory shadow prices, retained successful reviews and rule simulations.','Game-disjoint incremental prediction of realized wins. Modeled accumulated win-probability reversal value is not a count of actual wins caused.'],
 ['Baseball Savant\nOfficial ABS definitions','Legal and reasonable opportunities, count/base/out run value, challenge confidence benchmark and framing/challenge separation.','One audited landmark dataset and an inventory ablation. We do not discover that failures spend a scarce option.'],
 ['Challenge The Ump\nPublic dashboard','Season-level standings correlations with challenge performance; notes selectivity and organizational confounding.','Avoid season-level aggregation and future-ever-exhausted grouping; compare predictions on held-out games at a known time.'],
 ['Use It or Lose It; ABS Charts\nPublic research/methods','Win-probability allocation benchmarks, future inventory cost and context-dependent decision thresholds.','An actual-winner prediction ablation remains narrower than these allocation questions. Another win-value engine would add little originality.']], [126,188,190]),
 p('Clemens (2026) also discusses current call stakes versus future review cost. The existing literature is crowded around inventory pricing, challenge policy and modeled reversal value. Our defensible possible extension is therefore empirical and narrow: <i>does currently observed stock improve a fixed landmark predictor of the eventual winner?</i>'),
 p('<b>Existing inventory-versus-wins work.</b> The inspected dashboard methods explicitly correlate team challenge performance with season wins. Pathak and the public dynamic-program projects already express inventory value in win-probability terms. In the targeted primary sources inspected here, we did not locate the exact held-out beginning-of-inning5/7/9 A/B prediction test. That limited search is not proof of first-ever novelty. None of their published full-season numerical estimates or game-level records enters our analysis.'),
 p('<b>Originality verdict.</b> The proposed distinction is real but modest. A strong, calibrated held-out increment could justify an undergraduate empirical extension. With no demonstrated improvement here, the mechanism alone is too familiar to support changing projects at this deadline. Sources, URLs, status and verification notes are saved in the bibliography.'),
])

page('Sample construction, outcomes and inventory support',[
 p('Every 2026 database query explicitly names only the authorized1,942-game whitelist (603 training,1,339 exploration). The483 reserved IDs are exclusion metadata only. Existing authorized cache hashes and IDs were checked before reuse; original calls and regulation inventory were independently reconstructed again from authorized official review logs. The source is read-only/query-only and all8,414 review and overturn totals reconcile.'),
 p('<b>Actual database fields.</b> Pitches contain game/team IDs, inning/half, pre-pitch balls/strikes, outs/runners, pre/post home/away scores, catcher/pitcher/batter IDs, pitch location, ABS zone bounds and official-review joins. The <i>games</i> table contains venue/weather, not an independent final-status or winner field. Required supplemented score columns are complete on573,061 authorized pitch-event rows. The 2026 geometry fields have2,015 missing rows in the validated source; only tracked ordinary calls enter the mechanism.'),
 p('<b>Outcome audit.</b> The last ordered pitch supplies the final post-score, checked against a terminal baseball event or a stored0/1 final win-expectancy endpoint. Of1,942 games,1,939 pass this internal audit; three uncertified endings are quarantined (one training, two exploration). Eight retained endings rely on the endpoint check: three hit descriptions also record a runner thrown out; five are truncated PAs with terminal endpoints. There is no claim of independent official-final-status verification. The ending audit and text checks are saved.'),
 p('<b>Prediction time.</b> Both teams share the moment before the first event at the top of innings5,7 and9. Require empty bases, zero outs,0-0 count and a known0/1/2 inventory before that event. This yields11,634 team-landmark rows: two teams x three landmarks x1,939 games. Scores are from before the event. The winner is always the eventual game winner;171 games later reach extras. No extra-inning inventory or mechanism pitches are analyzed, and no game is excluded merely because it later goes to extras.'),
 table(['Landmark','Training team observations\n0 /1 /2 remaining','Exploration team observations\n0 /1 /2 remaining'],[[str(i),a,b] for i,a,b in [(5,'42 /327 /835','89 /711 /1,874'),(7,'119 /456 /629','239 /994 /1,441'),(9,'219 /535 /450','527 /1,136 /1,011')]], [76,202,226]),
 p('<b>Game and score overlap.</b> The seventh-inning zero bank appears in119 training team observations (112 games) and239 exploration observations (226 games). Both banks zero occurs in only7 training and13 exploration games. For home zero versus opponent2, there are35 training and56 exploration games across all scores. At a tied score only5 /12 remain, versus22 /55 for two-versus-two. All three tied reference contexts interpolate observed covariates; six otherwise count-supported score points fail that context screen and are omitted from Figure1.'),
 p('The full first-exhaustion inning is saved separately as descriptive event history. A landmark records it only when the second unsuccessful review strictly precedes that prediction time; later exhaustion is blank. Teams are never classified by whether they will eventually exhaust their bank.'),
])

page('Fixed prediction test, calibration and exhaustion timing',[
 p('<b>Baseline A.</b> Separate ridge logistic models at innings5,7 and9 use home advantage, current score margin (clipped at+/-8, odd linear-spline hinges at absolute margins1 and3), pre-2026 team-strength difference, and differences in delivered pitches faced and original adverse calls accumulated before the landmark. Past-call counts use no whole-game roster flags and are not legal-eligibility counts. Team strength is (2025 wins+5)/(2025 games+10), based on2,427 internally certified historical endings. No2026 standings or future team totals enter a predictor.'),
 p('<b>Inventory B.</b> Add own-zero minus opponent-zero and own-one minus opponent-one indicators, with two as reference. This parsimonious form uses both stocks and assumes equal-and-opposite inventory log-odds contributions; it does not test every absolute-stock interaction. Feature RMS scaling is fit on training games only, without mean subtraction; ridge penalty1 is fixed. Fit one home outcome per game, then assign the opponent the complementary probability. No tuning, threshold search, recalibration or exploration-outcome model selection is performed.'),
 p(f"<b>Primary result.</b> Seventh-inning log-loss improvement is {cmp(7).improvement:+.5f}: conditional95% CI {ci(cmp(7),False)}, training/test-refit95% CI {ci(cmp(7))}. Brier improvement is {cmp(7,'brier').improvement:+.5f}: fit-aware95% CI {ci(cmp(7,'brier'))}. Both point estimates favor A. The fixed trained models do not show a meaningful gain; the broader refit interval still permits the pre-fit0.001 log-loss planning gain, so a universal absence of inventory information is not established."),
 p('<b>Uncertainty.</b> Conditional intervals use2,000 paired exploration-game resamples with fitted models fixed. Fit-aware intervals use1,000 independent training-game and exploration-game resamples, refitting scaling and both models each time. A game carries both teams together; losses are calculated once per home-game outcome. Intervals are pointwise percentile intervals, with a skewed refit distribution in these small training samples. All primary and secondary results are reported.'),
 table(['Inning7 home calibration','Model A','Model B'],[[label,calvalue('A',key),calvalue('B',key)] for label,key in [('Observed home win rate','observed_home_win_rate'),('Mean predicted home win rate','mean_home_prediction'),('Calibration intercept (95% CI)','intercept'),('Calibration slope (95% CI)','slope'),('Fixed-decile calibration error','ece10')]], [173,165,166]),
 p('Calibration diagnostics use home predictions because pooling complementary team predictions forces the mean to50%. The decile file includes counts, observed win rates, mean predictions and intervals. B shows no clear calibration advantage. Both ninth-inning models are somewhat underconfident (slopes around1.21); no secondary model is selected or repaired after observing this.'),
 p(f"<b>Does earlier exhaustion add information?</b> Secondary model C at inning7 adds the difference in inning-index distance since already-observed exhaustion, set to zero while a bank remains. The timing increment is scored as B-minus-C loss: log loss {cmp(7,comparison='B minus C').improvement:+.5f}, fit-aware95% CI {ci(cmp(7,comparison='B minus C'))}; Brier {cmp(7,'brier','B minus C').improvement:+.5f}. Timing worsens the point predictions and provides no validated increment. No future-ever-exhausted groups or already-ended games enter this comparison."),
])

page('Missed corrections after the seventh-inning landmark',[
 p('Follow the1,337 exploration games from the top of inning7 through the end of regulation. Each tracked ordinary call contributes one adverse-side opportunity: an original strike to the batting team, an original ball to the fielding team. Original calls are restored before classification. Estimated errors require more than0.5 inches in the adverse direction beyond the rounded 2026 ABS boundary (17-inch rectangle plus1.45-inch ball radius). Unreviewed classifications remain estimates, not official ABS rulings.'),
 table(['Subsequent regulation quantity','Positive bank at7','Zero bank at7'],[['Team observations / distinct games','2,435 /1,324','239 /226'],['Adverse-side tracked calls','58,252','5,716'],['Estimated adverse errors','2,460','251'],['All official corrections','1,036','0'],['Corrections of these estimated errors','764','0'],['Uncorrected estimated errors','1,696','251'],['Errors encountered with current bank0','193','251'],['Estimated errors /100 calls','4.22','4.39'],['Uncorrected errors /100 calls','2.91','4.39'],['Estimated errors left uncorrected','68.94%','100%']], [240,132,132]),
 p('<b>Incoming error exposure.</b> Zero-minus-positive difference in estimated errors per100 calls is+0.17, game-bootstrap95% CI[-0.39,+0.75]. There is no clear evidence of a higher incoming-error rate. <b>Uncorrected calls.</b> The corresponding difference in uncorrected errors is+1.48 per100 calls, CI[+0.93,+2.04]. All251 errors for zero-bank teams remain uncorrected. These are descriptive group differences; the zero-bank correction restriction is mechanical, not an identified causal effect of earlier challenge decisions.'),
 p('<b>Denominators matter.</b> The1,036 official corrections include272 near-boundary calls outside this half-inch estimated-error cohort; subtract only764 when calculating2,460-764=1,696. Teams positive at7 can exhaust later:193 of their subsequent errors occur at current inventory0. Those are not reclassified as zero-at7. Three-thousand game resamples preserve both teams together. Counts and rate intervals are saved.'),
 p('<b>Game context of the251 zero-bank errors.</b> There are151 original strikes against hitters and100 original balls against the fielding team. For101 errors the pre-call score is within two runs;21 occur on a potentially PA-ending call (two strikes for hitters, three balls for fielders). The full role/inning/score/count table is saved.'),
 p('<b>Potential stakes.</b> Applying the saved2021-2024 historical RE288 call-flip ruler to these251 errors gives32.64 potential run-expectancy units:18.83 batting and13.81 fielding. This holds the current count/base/out comparison fixed. It is not32.64 actual runs lost, not a forecast of attainable corrections, and not wins lost. Recognition, challenge choice, altered subsequent pitches and downstream game paths are unobserved. Historical-ruler uncertainty is not included in that descriptive sum.'),
 p('The database lacks a per-pitch technical-outage flag and an authoritative player-position pitching flag. Ordinary pitching uses the existing conservative same-game fielding proxy. These denominators approximate usable opportunities. The geometry uses2026 coordinates/bounds only, so no historical common-zone assumption enters.'),
])

page('Pitcher gate, practical interpretation and final recommendation',[
 p('<b>Pitcher feasibility only.</b> Count failed opposing-batter reviews per inventory-supported ordinary tracked called strike in all authorized games, including those with quarantined winner labels. This screen uses no winner outcome and precedes ability estimation.'),
 table(['Pitcher-screen quantity','Training603','Exploration1,339'],[['Called-strike opportunities','26,093','58,503'],['Pitchers observed','719','791'],['Failed opposing-batter reviews','587','1,310'],['Pitchers with at least5 failures','8','62'],['Pitchers with at least10 failures','0','3'],['Maximum failures for one pitcher','6','11']], [262,121,121]),
 p('The fixed gate requires at least50 pitchers with200 opportunities and10 failed reviews in each independent game split. None qualifies; the training maximum is six failures. The main predictive gate also fails. Ability, repeatability, pitch-characteristic adjustment and borderline-frequency models are therefore stopped. Sparse counts do not resolve whether such pitcher differences exist; no intentional manipulation or benefit is claimed.'),
 sub('What is useful for baseball'),
 p('A live report should distinguish score-based win probability, remaining review stock and exposure to estimated correctable calls. This study validates no extra win-probability adjustment for inventory. The mechanism supports reporting missed opportunities separately from challenge success; it supplies no optimal conservation rule or claim that avoiding a failure would have won a game.'),
 sub('Main limitations'),
 p('Inventory reflects prior calls, perceptions, team policy, opponents and game progression. Team-strength and workload controls are imperfect; umpire, personnel and tactical changes remain possible confounders. Only602 training outcomes support the coefficients, with sparse exact zero-bank contexts. Endings are internally reconstructed. Extra-inning replenishment may reduce the information in regulation stock.'),
 p('The game-disjoint split is not a chronological deployment test: training spans the season, while each feature uses only information known at its landmark. These games appeared in earlier exploratory projects. A negative result is limited to the fixed relative-inventory form and baseline; it does not prove every richer model would fail. No rescue model search is run.'),
 sub('Definite decision'),
 p('<b>No-go for an inventory-predicts-winning final paper.</b> Both primary scoring rules worsen, refit uncertainty establishes no meaningful gain, exact zero-bank comparisons are sparse and inventory value is already studied. The familiar mechanism cannot establish predictive value; the pitcher extension is underpowered. Preserve this feasibility result and keep the final project on a previously supported question.'),
])

page('Verified bibliography and reproducibility',[
 *[p(f"<b>[{r['id']}]</b> {r['authors']} ({r['year']}). <i>{r['title']}.</i> {r['outlet']}. <link href=\"{r['url']}\" color=\"#21668b\">Primary source</link>.") for r in REFS],
 sub('Reproduce and verify'),
 p(f"Numerical/source verification passed {V['passed']}/{V['checks']} checks. Independent BFGS optimization reproduces the seven fixed fits, their predictions and the first resampled training fits; independent calculations reproduce log loss, Brier score and paired bootstrap intervals. Prefix checks reconstruct inventories, exhaustion timing, score and workload before each landmark. Team outcomes/probabilities sum to one, and source/quarantine/geometry/denominator checks pass. Prior-file preservation covers2,508 existing artifacts."),
 p('Run the dated scripts in order: <i>prepare.py</i>, <i>analyze.py</i>, <i>mechanism.py</i>, <i>audit_support.py</i>, <i>verify.py</i>, <i>report.py</i>, then the finalizer after visual inspection. Commands are in <i>RUN.txt</i>. The protocol is an internal pre-fit design. Final leakage review corrected a past-call counter that had inherited a whole-game position-player flag; all fixed comparisons were rerun. The correction and superseded outputs are archived. The stricter figure-context check changes no fitted model.'),
 p('Saved files include the complete team-landmark dataset, descriptive inventory and joint-score support tables, first-exhaustion events, certified/uncertified ending audits, baseline/inventory/timing fits and row-level predictions, calibration tables, paired bootstrap draws and coefficient refits, the reference-context figure and underlying data, missed-correction rows/context/run stakes, pitcher sample screen, verified references, SQL ledgers, source hashes and verification reports. All files stay in this new dated directory or its matching analysis directory.'),
 p('The483 protected games were not queried. The original SQLite size/mtime and prior artifacts remain unchanged. No external2026 game-level research dataset, standings or model performance numbers were imported. Literature was read for method comparison only; no full paper or submission was produced.'),
])

# A plain-text literature/originality artifact accompanies the memo.
lit=PAGES[1][1]
(OUT/'literature_originality_audit.txt').write_text('LITERATURE AND ORIGINALITY AUDIT - 2026-11-30\n\n'+'\n\n'.join(r['id']+': '+r['checked']+'\n'+r['url'] for r in REFS)+'\n\nQualified contribution: fixed-landmark held-out inventory increment in actual winner prediction. No first-ever claim. Numerical verdict: no demonstrated increment; no-go.\n')
dump('final_recommendation.json',dict(go=False,primary_landmark=7,reason='Inventory worsens point logloss and Brier; fit-aware uncertainty includes no improvement and small positive gains; sparse exact zero-stock support; modest distinctiveness; pitcher extension underpowered',main_logloss_gain=cmp(7).improvement,fit_lo95=cmp(7).fit_aware_lo95,fit_hi95=cmp(7).fit_aware_hi95,no_full_paper_created=True))

font=Path('/System/Library/Fonts/Supplemental')
for name,fn in [('Memo','Arial.ttf'),('Memo-Bold','Arial Bold.ttf'),('Memo-Italic','Arial Italic.ttf')]:pdfmetrics.registerFont(TTFont(name,str(font/fn)))
pdfmetrics.registerFontFamily('Memo',normal='Memo',bold='Memo-Bold',italic='Memo-Italic',boldItalic='Memo-Bold')
styles={
 'p':ParagraphStyle('body',fontName='Memo',fontSize=9.5,leading=12.6,spaceAfter=8,textColor=colors.HexColor('#1e2e35')),
 'h':ParagraphStyle('heading',fontName='Memo-Bold',fontSize=11,leading=13,spaceBefore=4,spaceAfter=7,textColor=colors.HexColor('#21668b')),
 'title':ParagraphStyle('title',fontName='Memo-Bold',fontSize=18,leading=22,spaceAfter=14,textColor=colors.HexColor('#173b4c')),
 'cell':ParagraphStyle('cell',fontName='Memo',fontSize=8.2,leading=10.6),
 'head':ParagraphStyle('head',fontName='Memo-Bold',fontSize=8.2,leading=10.6,textColor=colors.white)
}
story=[];hpages=[]
def clean(value):
 # Keep URLs/markup intact while separating compressed prose tokens.
 protected=[r['id'] for r in REFS]+['AyanArora29','RE288','2610.39452v1'];value=str(value)
 for i,key in enumerate(protected):value=value.replace(key,'ZXKEEP'+chr(65+i)+'ZX')
 parts=re.split(r'(<[^>]+>)',value);out=[]
 for token in parts:
  if token.startswith('<'):out.append(token);continue
  token=re.sub(r'(?<=[A-Za-z])(?=\d)',' ',token)
  token=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',token)
  token=re.sub(r'%(?=[A-Za-z])','% ',token)
  token=re.sub(r'(?<=[A-Za-z.]),(?=\d)',', ',token)
  token=re.sub(r'(?<=[;:])(?=\S)',' ',token)
  token=re.sub(r'(?<=[A-Za-z])(?=[+-]\d)',' ',token)
  token=token.replace('CI[','CI [')
  out.append(token)
 result=''.join(out)
 for i,key in enumerate(protected):result=result.replace('ZXKEEP'+chr(65+i)+'ZX',key)
 return result
for idx,(title,items) in enumerate(PAGES):
 if idx:story.append(PageBreak())
 title=clean(title);story.append(Paragraph(title,styles['title']));hitems=[]
 for kind,value in items:
  if kind in ['p','h']:
   value=clean(value)
   story.append(Paragraph(value,styles[kind]));hitems.append(('<h3>'+value+'</h3>') if kind=='h' else '<p>'+value+'</p>')
  elif kind=='image':
   story.append(Image(str(OUT/value),width=504,height=215));story.append(Spacer(1,8));hitems.append(f'<img src="{value}" alt="Supported seventh-inning home win probabilities by score and remaining inventory">')
  elif kind=='table':
   head,rows,widths=value;head=[clean(x) for x in head];rows=[[clean(x) for x in r] for r in rows]
   data=[[Paragraph(html.escape(x).replace('\n','<br/>'),styles['head']) for x in head]]+[[Paragraph(html.escape(str(x)).replace('\n','<br/>'),styles['cell']) for x in row] for row in rows]
   tb=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1);tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#21668b')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f0f5f7'),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#bacad2'))]));story.extend([tb,Spacer(1,9)])
   hitems.append('<table><thead><tr>'+''.join('<th>'+html.escape(x).replace('\n','<br>')+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(x)).replace('\n','<br>')+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>')
 hpages.append('<section><h2>'+title+'</h2>'+''.join(hitems)+'</section>')

def furniture(c,d):
 c.setFont('Memo',8);c.setFillColor(colors.HexColor('#56717e'));c.drawString(54,763,'PRINCETON STC 220  |  INVENTORY AND WINNING  |  EXPLORATORY FEASIBILITY')
 c.setStrokeColor(colors.HexColor('#bdcdd4'));c.line(54,753,558,753);c.drawString(54,28,'November 30, 2026  |  Version 1  |  Protected outcomes excluded');c.drawRightString(558,28,str(d.page))
doc=SimpleDocTemplate(str(OUT/'feasibility_report.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=57,bottomMargin=48,title='Does ABS Challenge Inventory Predict Winning? STC220 Feasibility',author='STC220 research working analysis');doc.build(story,onFirstPage=furniture,onLaterPages=furniture)
web='<!doctype html><html><head><meta charset="utf-8"><title>ABS inventory and winning feasibility</title><style>body{max-width:980px;margin:35px auto;padding:0 20px;font:16px/1.5 Arial,sans-serif;color:#1e2e35}h1,h2,h3{color:#21668b}h2{border-top:1px solid #bdcdd4;padding-top:25px}table{border-collapse:collapse;width:100%;font-size:14px;margin:20px 0}td,th{text-align:left;padding:10px;vertical-align:top;border-bottom:1px solid #bdcdd4}th{background:#21668b;color:white}tr:nth-child(even){background:#f0f5f7}img{max-width:100%;height:auto}a{color:#21668b}@media print{section{break-before:page}body{font-size:11px}}</style></head><body><h1>Does ABS challenge inventory predict winning?</h1><p>November 30, 2026 | STC 220 | Focused feasibility report</p>'+''.join(hpages)+'</body></html>'
(OUT/'feasibility_report.html').write_text(web.replace('<link href=','<a href=').replace('</link>','</a>'))
pdf=fitz.open(OUT/'feasibility_report.pdf');qa=OUT/'qa/final';qa.mkdir(parents=True,exist_ok=True);texts=[]
for i,pg in enumerate(pdf):
 pg.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False).save(qa/f'report_page_{i+1:02}.png');texts.append(pg.get_text())
(qa/'extracted_text.txt').write_text('\n\f\n'.join(texts));dump('report_manifest.json',dict(pages=len(pdf),expected_pages=7,page_characters=[len(t) for t in texts],prior_artifacts_preserved=preserve(),pdf_sha256=sha(OUT/'feasibility_report.pdf'),figure_sha256=sha(OUT/'win_probability_inventory.png')))
print(json.dumps(dict(pages=len(pdf),expected_pages=7,page_characters=[len(t) for t in texts])),flush=True)
