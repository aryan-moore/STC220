"""Make two publication-ready figures and a compact research decision memo.

Reads only the new pilot artifacts, never the source database or old outcomes.
"""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/project_selection_2026_11_28'
os.environ['MPLCONFIGDIR']=str(OUT/'.mplconfig')
import base64
import html
import json
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter

FIG=OUT/'figures'
FIG.mkdir(exist_ok=True)
r1=json.loads((OUT/'idea1_results.json').read_text())
r2=json.loads((OUT/'idea2_results.json').read_text())
effects=pd.read_csv(OUT/'idea2_effects_by_type.csv')
both=pd.read_csv(OUT/'idea2_ff_pitcher_year_means.csv')
audit=pd.read_csv(OUT/'season_audit.csv')
support=pd.read_csv(OUT/'idea3_4_support.csv')
movement=pd.read_csv(OUT/'idea3_movement_grid_support.csv')
TYPES=['FF','SI','FC','SL','ST','CH','CU','FS']
LABELS={'FF':'Four-seam','SI':'Sinker','FC':'Cutter','SL':'Slider','ST':'Sweeper','CH':'Changeup','CU':'Curveball','FS':'Splitter'}

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
    'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#253746',
    'text.color':'#253746','axes.edgecolor':'#aab7be','figure.facecolor':'white',
    'savefig.facecolor':'white','xtick.color':'#52616a','ytick.color':'#52616a'})

def savefig(fig,name):
    fig.savefig(FIG/f'{name}.png',dpi=210,bbox_inches='tight')
    fig.savefig(FIG/f'{name}.pdf',bbox_inches='tight')
    fig.savefig(FIG/f'{name}.svg',bbox_inches='tight')
    plt.close(fig)

def figures():
    fig,axes=plt.subplots(2,2,figsize=(10.5,8.3),layout='constrained')
    metrics=[('speed','Velocity','Difference (mph)'),('hmove','Arm-side movement','Difference (inches)'),
        ('vmove','Vertical movement','Difference (inches)'),('scatter','Release dispersion','Difference (square inches)')]
    for ax,(metric,title,xlabel) in zip(axes.flat,metrics):
        for year,color,off in [(2024,'#a76b3e',-.13),(2025,'#16778b',.13)]:
            f=effects[(effects.metric.eq(metric))&effects.year.eq(year)].set_index('pitch_type').loc[TYPES]
            ax.errorbar(f.estimate,np.arange(8)+off,xerr=np.vstack([f.estimate-f.lo,f.hi-f.estimate]),
                fmt='o',color=color,ecolor=color,markersize=4,capsize=2,elinewidth=1.15,label=str(year))
        ax.axvline(0,color='#84939c',linewidth=.8,linestyle='--')
        ax.set(yticks=np.arange(8),yticklabels=[LABELS[t] for t in TYPES],ylim=(7.6,-.6),xlabel=xlabel,title=title)
        ax.grid(axis='x',alpha=.13)
        ax.tick_params(axis='y',length=0)
    axes[0,0].legend(frameon=False,loc='upper left',fontsize=9)
    fig.suptitle('Runner on first only minus bases empty',fontsize=16,fontweight='bold')
    savefig(fig,'01_runner_effects_by_pitch_type')

    fig,ax=plt.subplots(figsize=(8.3,6.5),layout='constrained')
    ax.scatter(both.mean_2024,both.mean_2025,s=30,color='#16778b',alpha=.65,edgecolor='white',linewidth=.4)
    lim=np.array([min(both.mean_2024.min(),both.mean_2025.min())-.1,max(both.mean_2024.max(),both.mean_2025.max())+.1])
    ax.plot(lim,lim,color='#a76b3e',lw=1.3,label='Same difference in both seasons')
    ax.axhline(0,color='#aab7be',lw=.8)
    ax.axvline(0,color='#aab7be',lw=.8)
    ax.set(xlim=lim,ylim=lim,xlabel='2024 adjusted four-seam velocity difference (mph)',
        ylabel='2025 adjusted four-seam velocity difference (mph)',
        title='Pitcher differences recur the next season')
    corr=r2['year_correlation']
    ax.text(.04,.96,f"All {len(both)} pitchers with at least 5 pairs in each season\n"
        f"r = {corr['r']:.2f}; 95% CI {corr['lo']:.2f} to {corr['hi']:.2f}",
        transform=ax.transAxes,va='top',fontsize=10,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
    ax.text(.98,.05,f"Frozen 2024 forecasts evaluated on 2025 pairs\n"
        f"Common-effect RMSE: {r2['baseline_rmse_mph']:.3f} mph\n"
        f"Pitcher-specific RMSE: {r2['individual_rmse_mph']:.3f} mph",
        transform=ax.transAxes,ha='right',va='bottom',fontsize=10,
        bbox={'facecolor':'#f0f5f6','edgecolor':'none','boxstyle':'round,pad=.6'})
    ax.legend(frameon=False,loc='lower left',fontsize=9)
    ax.grid(alpha=.13)
    savefig(fig,'02_pitcher_repeatability')

SRC=[
('1','Eno Sarris. Which Pitcher Stats Have Relevance This Early (With a Note on Clayton Kershaw). FanGraphs, April 14, 2017.',
 'https://blogs.fangraphs.com/which-pitcher-stats-have-relevance-this-early-with-a-note-on-clayton-kershaw/'),
('2','Phil Birnbaum. Does a Pitcher\'s Stuff Vary From Game to Game? By The Numbers, November 2000, pp. 13-16.',
 'https://www.philbirnbaum.com/btn2000-11.pdf'),
('3','Glenn S. Fleisig, Jonathan S. Slowik, Charles B. Kutz, Rafael F. Escamilla. Comparison of Windup and Stretch Pitching Biomechanics in Baseball With Implications for Safety and Performance. American Journal of Sports Medicine 52(7), 2024, 1671-1675. DOI 10.1177/03635465241247543.',
 'https://pubmed.ncbi.nlm.nih.gov/38687464/'),
('4','Max Marchi. The Stats Go Marching In: Reaching Back for a Little Extra. Baseball Prospectus, 2012.',
 'https://www.baseballprospectus.com/news/article/17140/the-stats-go-marching-in-reaching-back-for-a-little-extra/'),
('5','Kazuki Wakamiya et al. Relationship between ball release point variability and pitching performance in major league baseball. Frontiers in Sports and Active Living 6, 2024. DOI 10.3389/fspor.2024.1447665.',
 'https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2024.1447665/full'),
('6','Cam Rogers. Using Clustering To Generate Bullpen Matchups. FanGraphs Community Research, August 30, 2021.',
 'https://community.fangraphs.com/using-clustering-to-generate-bullpen-matchups/'),
('7','Paulina. What Can We Learn from Release Point Clusters? Swing Take, May 2, 2024.',
 'https://swingtakebaseballblog.wordpress.com/2024/05/02/what-can-we-learn-from-release-point-cluster/'),
('8','Baseball Savant. Statcast Search CSV Documentation. Field definitions accessed November 28, 2026.',
 'https://baseballsavant.mlb.com/csv-docs')]

styles=getSampleStyleSheet()
styles.add(ParagraphStyle('BodyLocal',fontName='Helvetica',fontSize=9.5,leading=12.3,spaceAfter=7,textColor=colors.HexColor('#263c4b')))
styles.add(ParagraphStyle('SmallLocal',parent=styles['BodyLocal'],fontSize=8.4,leading=11,spaceAfter=6))
styles.add(ParagraphStyle('TitleLocal',fontName='Helvetica-Bold',fontSize=23,leading=27,spaceAfter=15,textColor=colors.HexColor('#14394b')))
styles.add(ParagraphStyle('H1Local',fontName='Helvetica-Bold',fontSize=16,leading=20,spaceBefore=2,spaceAfter=12,textColor=colors.HexColor('#14394b')))
styles.add(ParagraphStyle('H2Local',fontName='Helvetica-Bold',fontSize=12,leading=16,spaceBefore=10,spaceAfter=7,textColor=colors.HexColor('#16778b')))
styles.add(ParagraphStyle('TableLocal',parent=styles['BodyLocal'],fontSize=8.5,leading=11,spaceAfter=0))
styles.add(ParagraphStyle('CaptionLocal',parent=styles['BodyLocal'],fontSize=9,leading=12))
story=[]
web=[]

def p(s,style='BodyLocal'):
    story.append(Paragraph(s,styles[style]))
    tag={'TitleLocal':'h1','H1Local':'h2','H2Local':'h3'}.get(style,'p')
    web.append(f'<{tag}>{s}</{tag}>')

def table(rows,widths):
    body=[[Paragraph(str(v),styles['TableLocal']) for v in row] for row in rows]
    t=Table(body,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eff2')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#9ab7c2')),
        ('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#dbe4e7')),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,9)])
    web.append('<table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 else "td"}>{v}</{"th" if i==0 else "td"}>' for v in row)+'</tr>' for i,row in enumerate(rows))+'</table>')

def page():
    story.append(PageBreak())
    web.append('<hr>')

def figure(name,width,height):
    story.append(Image(str(FIG/f'{name}.png'),width=width,height=height,kind='proportional'))
    b64=base64.b64encode((FIG/f'{name}.png').read_bytes()).decode()
    web.append(f'<img alt="{name}" src="data:image/png;base64,{b64}">')

def citation(n):
    _,_,url=SRC[n-1]
    return f'<a href="{url}" color="#16778b">[{n}]</a>'

def make_report():
    p('A focused STC 220 baseball project','TitleLocal')
    p('Research decision and preliminary evidence | Aryan Moore | November 28, 2026','SmallLocal')
    p('<b>Choose idea 2: runner on first and repeatable pitcher differences.</b> '
      'The focused question is: <b>Does a pitcher\'s four-seam velocity change with a runner on first, '
      'and does his individual difference recur the next season?</b> Use movement and release dispersion '
      'as secondary descriptions. This supports a short paper about individual pitching behavior, '
      'without requiring a new pitch-quality model or a claim about batter perception.')
    p('The two pilots were selected before their outcomes were examined. A saved protocol provisionally '
      'preferred idea 2 based on contribution, useful measurements, and manageable scope. '
      'The recommendation would remain useful with a null repeatability result; statistical significance '
      'was not a selection criterion.')
    table([['Idea','Originality','Usefulness','Simplicity','Data','Decision'],
      ['1 Early fastballs','3 / 5','5 / 5','4 / 5','4 / 5','Pilot'],
      ['2 Runner on first','3 / 5','4 / 5','5 / 5','5 / 5','Choose'],
      ['3 Hitter movement','2 / 5','5 / 5','2 / 5','3 / 5','Do not build'],
      ['4 Release classification','2 / 5','4 / 5','2 / 5','3 / 5','Do not build']],[151,62,62,62,45,62])
    p('Ratings are qualitative judgments recorded before testing. Idea 2 has a modest originality claim: '
      'within-appearance comparisons and forward validation of individual differences, rather than discovery '
      'that delivery mechanics or baserunners matter.','SmallLocal')
    p('Verified data and protection','H2Local')
    table([['Season','Regular-season rows','Games','Pitchers','Batters']]+[
        [int(r.year),f'{r.rows:,}',f'{r.games:,}',f'{r.pitchers:,}',f'{r.batters:,}'] for r in audit.itertuples()],
        [64,157,76,75,72])
    p(f'The safe historical scope contains <b>{audit.rows.sum():,} rows in {audit.games.sum():,} games</b>. '
      'All raw queries required 2021-2025 regular-season data and explicitly excluded the 483 reserved game IDs. '
      '<b>No 2026 pitch, game, or ABS-challenge records were queried.</b> Existing ABS outcomes were not used for selection.')
    p('Complete speed, movement and release x/z are available on 99.62% of 2024 rows and 99.61% of 2025 rows. Pitch identifiers, ordering, descriptions, handedness and listed game-context fields have no nulls in these seasons. A null runner ID denotes an unoccupied base, not a discarded observation. The saved season audit records every required column\'s missing count.','SmallLocal')
    p('The source SQLite was opened read-only. Original code, data, proposals and results were preserved: '
      '1,207 existing file fingerprints match. Large files, including the database, were checked by size and modification '
      'time; files below 10 MB were also checked by SHA-256. New work is isolated in dated analysis and results folders.','SmallLocal')

    page()
    p('The two strongest ideas','H1Local')
    p('1 First 12 fastballs and later underperformance','H2Local')
    p('<b>Columns and support.</b> game_pk, game_date/year, pitcher, inning_topbot, at_bat_number, pitch_number, '
      'pitch_type, release_speed and description are present. pfx_x/z and release_pos_x/z also support a future physical-feature '
      'extension. There are 225,866 complete four-seam pitches in 2024 and 226,276 in 2025. '
      f'The strict pilot retains <b>{r1["train_starts"]:,} development starts and {r1["test_starts"]:,} evaluation starts</b> '
      f'({r1["test_pitchers"]} evaluation pitchers). Eligibility requires prior-season history, 12 early four-seamers, '
      'and at least 10 later non-bunt swings.')
    p('<b>Closest research and contribution.</b> Sarris and Cartwright (2017) show that velocity and movement stabilize '
      f'quickly, using split-sample comparisons. {citation(1)} Birnbaum (2000) asks whether early game outcomes reveal a '
      f'pitcher\'s daily stuff. {citation(2)} The proposed contribution is narrower: first-12 physical measurements predict '
      'later-game four-seam whiff performance relative to a strictly prior baseline, evaluated in a later season. '
      'It is not a new claim that early velocity is informative about later velocity.')
    p('<b>One hypothesis, outcome, baseline and test.</b> Hypothesis: adding early velocity deviation improves prediction '
      'of remaining-game whiff rate. Outcome: whiffs / non-bunt swings after four-seamer 12; express underperformance '
      'as a deficit from prior-season whiff rate. Baseline: a 2024 linear calibration of prior-season whiff rate. '
      'Alternative: add first-12 mean speed minus prior-season mean speed. Freeze both fits and score 2025. '
      'Test: paired per-start squared-error reduction with pitcher-cluster bootstrap intervals, including a refit interval.')
    p('<b>Feasibility.</b> Moderate. A continuous whiff-rate forecast is manageable; a calibrated binary pull-the-starter '
      'alarm would require more work. Only about one-third of initial-pitcher appearances meet the strict pilot criteria, '
      'so the result applies to four-seam-heavy outings that last long enough. Later whiff rates are noisy and removal is '
      'informative. The pilot does not justify injury detection or an optimal substitution rule.')
    p('2 Runner on first and repeatable pitcher differences','H2Local')
    p('<b>Columns and support.</b> on_1b/2b/3b, pitcher, game_pk, pitch_type, release_speed, pfx_x/z, release_pos_x/z '
      'and context columns are present. The matched design retains <b>7,273 pitcher-game-type pairs in 2024 and 6,915 in '
      '2025</b>, with at least five complete pitches in each state. These contain 171,773 and 161,486 pitches. '
      'The primary forward test scores 1,548 four-seam appearance pairs for 154 pitchers.')
    p('<b>Closest research and contribution.</b> Fleisig et al. (2024) compare windup and stretch fastball biomechanics '
      f'and find broadly similar velocity and mechanics. {citation(3)} Marchi (2012) models situational velocity, '
      f'including baserunners, count, pitch type and pitcher identity. {citation(4)} Wakamiya et al. (2024) relate release '
      f'variability and overlap to pitcher performance. {citation(5)} The contribution is a matched, multi-pitch-type '
      'description and a forward test of whether individual runner-related velocity differences persist. '
      'This is a modest empirical extension, not a first-ever mechanics result.')
    p('<b>Hypothesis and design.</b> A 2024 pitcher-specific four-seam velocity difference predicts his 2025 '
      'within-appearance difference better than a common 2024 effect. Outcome: runner-first-only minus bases-empty '
      'mean velocity, in mph. Baseline: the common 2024 difference. Test: paired 2025 squared-error reduction with '
      'pitcher-cluster bootstrap and training refits. <b>Feasibility: high.</b> One primary forecast comparison, '
      'one secondary descriptive table and two figures are sufficient.')

    page()
    p('Why the other two are weaker choices','H1Local')
    p('3 Hitter weaknesses defined by movement','H2Local')
    p('<b>Columns and support.</b> batter, pitcher, pitch_type, description, pfx_x/z, release_speed, plate_x/z, stand, '
      'p_throws, balls, strikes and dates are present. There are <b>338,826 complete non-bunt swings in 2024 and '
      '337,518 in 2025</b>. Respectively, 397 and 388 hitters have at least 300 such swings. There are 2,182 and 2,152 '
      'batter-type cells with at least 50 swings. A fixed 3 by 3 movement grid has 2,500 supported batter cells in '
      '2024 and 2,469 in 2025; 1,751 cells have at least 50 swings in both years. The grid support count requires '
      'movement and handedness, so it has a few more swings than the stricter complete-tracking count.')
    p('<b>Closest research and contribution.</b> Rogers (2021) already clusters pitches by flight characteristics '
      'and represents hitters by whiff rates in those clusters to suggest bullpen matchups. '
      f'{citation(6)} Thus, replacing labels with shapes is not itself a contribution. A defensible extension is '
      'a chronological, equally regularized comparison against ordinary hitter pitch-type splits that measures '
      'future whiff prediction, with uncertainty and a shared pitch-quality baseline.')
    p('<b>One hypothesis, outcome, baseline and test.</b> Hypothesis: hitter movement-specific weaknesses improve '
      '2025 whiff log loss beyond pitch-type weaknesses. Outcome: a miss among non-bunt swings. Baseline: a common '
      'pitch-quality prediction plus a smoothed hitter-by-type residual. Candidate: add a smoothed hitter-by-movement '
      'residual, using a fixed 3 by 3 grid. Fit the common speed/location/count/hand/type/movement model in 2023; '
      'estimate hitter residual profiles in 2024; freeze everything before 2025 scoring. Use the same fixed 50-swing '
      'shrinkage for both profiles. Test a paired held-out log-loss improvement with batter-cluster bootstrap; '
      'game clustering is a sensitivity.')
    p('<b>Feasibility.</b> Moderate to low for a short deadline. Coarse bins are easy, but movement bins mix speed, '
      'location, pitch types and handedness, and many cells are sparse. An improvement can reflect general pitch '
      'quality instead of a hitter-specific weakness. The extra baseline and profile-estimation layer are necessary '
      'to make the claimed contribution credible. Only support was audited; no whiff-prediction pipeline was built.')
    p('4 Release-point distinguishability and future performance','H2Local')
    p('<b>Columns and support.</b> release_pos_x/z, release_extension, pitch_type, pitcher, date/order, description, '
      'release_speed and pfx_x/z are present. Complete release data support <b>352 pitchers with at least two shared '
      'pitch types, each thrown at least 100 times in both 2024 and 2025</b> (1,181 shared pitcher-type cells). '
      'Full-season eligibility does not guarantee enough early/late-season examples; that stricter count remains unverified.')
    p('<b>Closest research and contribution.</b> Paulina (2024) uses horizontal and vertical release coordinates '
      'and extension to cluster pitch types, then compares contact and chase outcomes for clearer and more ambiguous '
      f'pitches. {citation(7)} Wakamiya et al. also study release overlap and performance. {citation(5)} '
      'The contribution would be supervised classification scored on later games, corrected for pitch mix, '
      'then linked to next-season performance after controlling for prior performance and pitch quality. '
      'A scatterplot or same-sample classification accuracy would repeat existing work.')
    p('<b>One hypothesis, outcome, baseline and test.</b> Hypothesis: more distinguishable 2024 repertoires '
      'have lower 2025 whiff rates, conditional on 2024 whiff rate and pitch quality. Train a simple per-pitcher '
      'linear discriminant classifier on first-half 2024 release x/z and extension. Score second-half balanced '
      'accuracy, BA; define distinguishability as (BA - 1/K)/(1 - 1/K) for K pitch types. A class-prior-only '
      'classifier is the classification baseline. Outcome: 2025 whiffs / swings. '
      'Performance baseline: 2024 whiff rate, pitch mix and mean speed/movement. Test the negative distinguishability '
      'coefficient in a pitcher-level regression, with a pitcher bootstrap interval.')
    p('<b>Feasibility.</b> Moderate to low. This needs two distinct estimation stages, pitch-mix and repertoire-change '
      'checks, and careful uncertainty propagation. Tracking-system separability is not proof that hitters see a cue '
      'or that a pitcher is tipping. Only column and support checks were performed.')

    page()
    p('The selected project and preliminary results','H1Local')
    p('Research question and hypothesis','H2Local')
    p('<b>Question:</b> Are runner-on-first four-seam velocity differences persistent pitcher characteristics? '
      '<b>Hypothesis:</b> a pitcher\'s 2024 difference, shrunk toward the common effect, improves prediction of his '
      '2025 difference. The practical audience is a pitching coach or advance scout deciding whether a '
      'league-wide adjustment adequately describes a particular pitcher.')
    p('A simple reproducible method','H2Local')
    p('1. Use 2024 for development and 2025 for evaluation. Compare first-base-only with bases-empty pitches in '
      'innings 1-9, within the same pitcher, game and pitch type. Require at least five complete pitches in each '
      'state. Keep eight common pitch types; four-seamers are the sole primary outcome.')
    p('2. Fit one 2024 within-pitcher-game-type linear regression, with runner-by-type terms plus count, batter '
      'handedness, outs, inning, score, and appearance pitch index and its square. Freeze its context coefficients '
      'and subtract only that context contribution in both years. Calculate each matched pair\'s adjusted state '
      'difference. No 2025 coefficient is fitted to choose or calibrate a forecast.')
    p('3. For each pitcher with at least five supported 2024 four-seam pairs, forecast '
      '<b>common mean + n/(n+10) x (pitcher mean - common mean)</b>. The fixed 10-pair shrinkage was chosen before '
      'the pilots and was not tuned. Baseline forecasts the same common 2024 difference for every pitcher. '
      'Score 2025 pairs equally; high-volume pitchers therefore contribute more pairs, and uncertainty is '
      'clustered by pitcher.')
    p('4. Report held-out error and a 95% bootstrap interval for its paired improvement. The main interval '
      'resamples pitcher identities jointly across years and refits the 2024 context regression in 1,000 draws. '
      'A 2,000-draw evaluation-only bootstrap is also saved. Secondary means by type and the year-to-year correlation '
      'use 2,000 pitcher resamples conditional on the original context fit.')
    table([['Pilot','Held-out comparison','Result','95% refit interval for MSE gain'],
      ['1 Early fastballs',f'{r1["test_starts"]:,} starts / {r1["test_pitchers"]} pitchers',
       f'RMSE {r1["baseline_rmse_pp"]:.2f} to {r1["early_rmse_pp"]:.2f} percentage points',
       f'{r1["refit_ci"][0]*10000:.2f} to {r1["refit_ci"][1]*10000:.2f} pp squared'],
      ['2 Runner on first',f'{r2["pairs"]:,} pairs / {r2["pitchers"]} pitchers',
       f'RMSE {r2["baseline_rmse_mph"]:.3f} to {r2["individual_rmse_mph"]:.3f} mph',
       f'{r2["refit_ci"][0]:.3f} to {r2["refit_ci"][1]:.3f} mph squared']],[98,110,153,83])
    p('Positive MSE gain means the added information predicts better. The early-fastball model\'s gain was '
      f'{r1["estimate"]*10000:.2f} pp squared; this pilot did not establish useful later-whiff prediction. '
      'It used velocity only, so it does not rule out useful movement or release features. Its median '
      'evaluation start had only 15 later swings. The runner model\'s gain was '
      f'<b>{r2["estimate"]:.3f} mph squared</b>, a {r2["relative_mse_gain_pct"]:.1f}% MSE reduction '
      'and about 0.061 mph lower RMSE. The numerical improvement is modest in mph; there is no run or win valuation.')
    p('Among 111 pitchers with at least five pairs in both years, the correlation of mean differences was '
      '<b>0.73 (95% CI 0.59 to 0.83)</b>. The all-pitcher 2025 four-seam mean difference was only '
      '<b>-0.058 mph (-0.107 to -0.009)</b>. These findings favor describing individual patterns rather than '
      'assuming a large universal velocity penalty.')
    p('<b>Interpretation limits.</b> Occupancy does not label actual windup, stretch or slide-step delivery. '
      'Opponents, steal threats, fatigue and pitch selection can remain confounded. The common adjustment is additive '
      'and may miss pitcher-specific context effects. The sample selects appearances that include both states; '
      'it cannot describe all reliever appearances. Historical 2025 data provide a separated exploratory test, '
      'not a claim of an untouched confirmatory sample.','SmallLocal')

    page()
    p('Figure 1 Pitch characteristics by runner state','H1Local')
    figure('01_runner_effects_by_pitch_type',468,395)
    p('<b>Figure 1.</b> Adjusted first-base-only minus bases-empty differences within pitcher-game-pitch-type '
      'pairs. Intervals are 95% pitcher-cluster bootstrap intervals, conditional on the context regression fitted '
      'only in 2024. The context adjustment and eligibility rules are identical in 2025. Negative release-dispersion '
      'differences mean tighter within-state release locations; a shift in the mean release point is not counted '
      'as greater dispersion. These are secondary descriptive comparisons without multiplicity adjustment.','CaptionLocal')
    p('The 2025 matched sample has 2,784 four-seam, 1,165 sinker, 566 cutter, 852 slider, 340 sweeper, '
      '664 changeup, 352 curveball and 192 splitter pairs. These are appearance pairs, not independent pitchers. '
      'The same pitcher can contribute several pitch types.','CaptionLocal')
    p('Movement uses pfx_x and pfx_z in feet, converted to inches. Horizontal movement is mirrored by throwing '
      'hand so positive means arm-side. Vertical movement is the Statcast pfx_z field, not total gravitational '
      f'drop. on_1b/2b/3b identify pre-pitch occupancy. {citation(8)} Release dispersion is the sum of unbiased '
      'within-state x and z sample variances, in square inches, after context adjustment. It is not a measure '
      'of command or distance from the catcher\'s target.','CaptionLocal')
    p('For four-seamers in 2025, mean release dispersion was 2.89 square inches with the bases empty and '
      '2.65 with a runner on first: a paired difference of -0.25 (-0.42 to -0.07). This secondary result '
      'does not support a general claim that a runner necessarily makes the release less consistent.','CaptionLocal')

    page()
    p('Figure 2 Individual velocity differences recur','H1Local')
    figure('02_pitcher_repeatability',468,375)
    p('<b>Figure 2.</b> Each point is one pitcher\'s mean adjusted four-seam state difference, using all '
      'pitchers with at least five matched appearances in each season. The diagonal indicates identical '
      'differences in both seasons. Positive values mean faster with a runner on first. The correlation interval '
      'resamples these 111 pitchers and is conditional on the fixed context adjustment. Points are noisy '
      'estimates, and distance from the diagonal is not a significance test. No pitcher was selected by the '
      'size or significance of his effect.','CaptionLocal')
    p('The forecast comparison uses the broader set of 154 pitchers eligible from 2024 and at least one '
      'supported 2025 appearance: 1,548 test pairs. It does not require five 2025 pairs. The all-pitcher correlation '
      'and the held-out forecast error therefore use different, explicitly defined samples.','CaptionLocal')
    p('Across the 111 pitchers shown, the 10th and 90th percentiles of 2025 mean differences were -0.44 and '
      '+0.42 mph. The scouting implication is limited but practical: an individual pitcher\'s history can '
      'improve a velocity expectation for this runner state. The analysis does not establish that changing '
      'mechanics will improve performance or prevent steals.','CaptionLocal')

    page()
    p('Paper outline and finishing scope','H1Local')
    p('<b>Working title:</b> Runner on First and Repeatable Differences in Fastball Velocity')
    p('<b>1 Introduction and prior work (about 1 page).</b> Explain the need to deliver quickly with a potential '
      'steal threat. Contrast existing windup/stretch and situational-velocity research with the question of '
      'whether individual differences recur. End with one primary hypothesis, not a prediction that runners '
      'universally reduce velocity.')
    p('<b>2 Data and method (about 1.5 pages).</b> Describe the safe seasons, occupancy definitions, matching, '
      'quality rules, sample flow, frozen context adjustment, fixed shrinkage formula, baseline, scoring and '
      'pitcher bootstrap. Define release dispersion explicitly. Identify the primary and secondary samples.')
    p('<b>3 Results (about 1.5 pages).</b> Lead with held-out forecast RMSE and the paired MSE interval. Use '
      'Figure 2 for repeatability and Figure 1 for the descriptive velocity/movement/dispersion comparison. '
      'Report the small common four-seam difference and avoid selecting only the pitch types whose intervals '
      'exclude zero.')
    p('<b>4 Discussion and conclusion (about 1 page).</b> Explain the value and small absolute scale of '
      'individual velocity expectations. Discuss occupancy versus delivery, conditioning on observed states, '
      'context confounding, incomplete capture of steal threat and generalization. Keep pitch effectiveness '
      'and causal mechanics outside the paper\'s claims.')
    p('<b>Finish in roughly three focused work sessions.</b> First, audit a small set of historical pitch records '
      'against the cached state and order definitions and verify the field documentation. Second, write the '
      '5-6 page paper around the existing primary analysis and two figures. Third, check arithmetic, captions '
      'and citations and revise the prose. If the instructor requests a same-inning or role-specific '
      'sensitivity, label it exploratory and do not choose the preferred result. No new model family, additional '
      'candidate project, or protected ABS evaluation is needed.')
    p('Sources','H2Local')
    for n,text,url in SRC:
        p(f'<a href="{url}" color="#16778b">[{n}] {html.escape(text)}</a>','SmallLocal')
    p('These are the closest located sources, not an exhaustive originality certificate. Fleisig and Wakamiya '
      'are peer-reviewed studies; FanGraphs, Baseball Prospectus and Swing Take are public baseball research. '
      'The full Baseball Prospectus page returned an access error; its indexed primary-source text supported '
      'the limited comparison of model scope. No 2026 performance data from external articles were used.','SmallLocal')

    target=ROOT/'reports/pdf/project_selection_2026_11_28.pdf'
    target.parent.mkdir(parents=True,exist_ok=True)
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#c7d6dd'))
        c.line(54,42,558,42)
        c.setFont('Helvetica',8)
        c.setFillColor(colors.HexColor('#647d8a'))
        c.drawString(54,29,'STC 220 | Historical Statcast exploration | Protected ABS games excluded')
        c.drawRightString(558,29,str(doc.page))
    doc=SimpleDocTemplate(str(target),pagesize=letter,rightMargin=72,leftMargin=72,topMargin=49,bottomMargin=57,
        title='A focused STC 220 baseball project',author='Aryan Moore')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    style='''body{font:17px/1.55 Georgia,serif;color:#263c4b;max-width:1000px;margin:44px auto;padding:0 26px} h1,h2,h3{font-family:Arial,sans-serif;color:#14394b;line-height:1.25}h1{font-size:36px}h2{margin-top:32px;font-size:27px}h3{font-size:21px}a{color:#16778b}table{border-collapse:collapse;width:100%;font:15px/1.45 Arial,sans-serif;margin:20px 0}th,td{border-bottom:1px solid #dbe4e7;padding:9px;text-align:left;vertical-align:top}th{background:#e5eff2}img{width:100%;height:auto}hr{border:0;border-top:1px solid #c7d6dd;margin:40px 0}@media print{body{font-size:11pt;margin:0}hr{break-after:page;border:0}a{color:inherit}}'''
    body=''.join(web)
    body=re.sub(r' color="#[0-9a-fA-F]+"','',body)
    (OUT/'research_report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>A focused STC 220 baseball project</title><style>'+style+'</style><body>'+body+'</body></html>')
    text=re.sub('<[^>]+>','',re.sub(r'<img[^>]+>','[Figure provided separately]',body).replace('</p>','</p>\n\n').replace('</h1>','</h1>\n\n').replace('</h2>','</h2>\n\n').replace('</h3>','</h3>\n\n').replace('</td>','</td> | ').replace('</th>','</th> | ').replace('</tr>','</tr>\n'))
    text=html.unescape(text)
    (OUT/'research_report.txt').write_text(text)
    (OUT/'sources.json').write_text(json.dumps([{'id':n,'reference':t,'url':u} for n,t,u in SRC],indent=2)+'\n')
    print(target)

if __name__=='__main__':
    figures()
    make_report()
