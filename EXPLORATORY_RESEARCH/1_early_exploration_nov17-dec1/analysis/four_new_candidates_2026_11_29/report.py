"""Generate a concise feasibility memo, tables and one scientific figure."""
import os,sys,json,html
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/'results/four_new_candidates_2026_11_29'
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'plot_cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether
import pymupdf as fitz
sys.path.insert(0,str(HERE));from prepare import protect,sha

E=pd.read_csv(OUT/'effects.csv').set_index('candidate');F=pd.read_csv(OUT/'sample_funnel.csv');AUD=pd.read_csv(OUT/'field_audit.csv')
V=json.loads((OUT/'verification_summary.json').read_text())
def interval(r,family=False):return f"[{r['lo_family_pp' if family else 'lo95_pp']:+.2f}, {r['hi_family_pp' if family else 'hi95_pp']:+.2f}]"
def effect(c):return f"{E.loc[c,'effect_pp']:+.2f} pp (95% CI {interval(E.loc[c])})"

REFS=[
dict(id='Yi2025',authors='Brandon Yi, Jai Shah, and Greg Morris',year='2025',title='The Effect of Missed Calls on Pitching Strategies',outlet='Carnegie Mellon 36-460/660 course report, Spring 2025',url='https://www.stat.cmu.edu/capstoneresearch/460files_s25/team10.pdf',verification='CMU showcase verifies authors/title; publisher search-index excerpts verify initial call and subsequent five-pitch location analysis. Direct PDF retrieval returned 404. Course report, not peer-reviewed journal evidence.'),
dict(id='Lee2026',authors='Kichang Lee, Gyeongmin Han, Sungmin Lee, and JeongGil Ko',year='2026',title='When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review',outlet='arXiv:2609.25525v1, September 22; preprint',url='https://arxiv.org/html/2609.25525v1',verification='Primary full HTML read; RQ1 concerns umpire response, RQ3 player challenge decisions. Does not establish our next-pitch fastball contrast.'),
dict(id='Sullivan2014',authors='Jeff Sullivan',year='2014',title='Familiarity and Framing, Investigated',outlet='FanGraphs, March 3; original public analysis',url='https://blogs.fangraphs.com/familiarity-and-framing-investigated/',verification='Primary article read; team changes proxy for new catchers, framing outcomes, little aggregate support for framing loss. Does not study ABS challenges.'),
dict(id='Merry2026',authors='Christopher Merry',year='2026',title='The Challenge Threshold: What Makes a Hitter Ask ABS?; accompanying methodology',outlet='Pascal Institute, September; original public analysis',url='https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/',verification='Primary article and appendix read. Context block includes half-inning, so a home indicator is not a wholly new predictor. No separate adjusted within-hitter home coefficient located in these sources.'),
dict(id='Hsu2024',authors='Mike Hsu',year='2024',title='Umpire Home Bias in Major League Baseball',outlet='Journal of Sports Economics 25(4), 423-442; DOI 10.1177/15270025231222631',url='https://journals.sagepub.com/doi/10.1177/15270025231222631',verification='Publisher abstract and bibliographic metadata verified; full text restricted. Studies umpire calls in 2010-2019, not ABS challenge choices.'),
dict(id='Steinhardt2025',authors='Charles Steinhardt and Zach Borowiak',year='2025',title='Hitter and Catcher Adaptation in Major League Baseball',outlet='Baseball Research Journal, Fall 2025; SABR web edition',url='https://sabr.org/journal/article/hitter-and-catcher-adaptation-in-major-league-baseball/',verification='Primary text read, particularly sequencing and pitcher learning. Studies within-PA pitch repetition and pitch scores, not the specified next-batter hard-contact contrast.'),
dict(id='JLee2022',authors='Jae Sik Lee',year='2022',title='Prediction of pitch type and location in baseball using ensemble model of deep neural networks',outlet='Journal of Sports Analytics; DOI 10.3233/JSA-200559',url='https://journals.sagepub.com/doi/10.3233/JSA-200559',verification='Primary text read; pitch prediction in one KBO pitcher. Discusses adding previous play outcomes as future input; not evidence of a hard-contact reset effect.'),
dict(id='MLBhard',authors='Major League Baseball',year='n.d.',title='Hard-hit Rate',outlet='Statcast glossary',url='https://www.mlb.com/glossary/statcast/hard-hit-rate',verification='Official threshold is exit velocity at least 95 mph.'),
dict(id='MLBschema',authors='Major League Baseball',year='n.d.',title='Statcast Search CSV Documentation',outlet='Baseball Savant',url='https://baseballsavant.mlb.com/csv-docs',verification='Official coordinate-plane and zone-definition changes, pre-pitch context and catcher ID definitions verified. launch_speed can include estimates for some untracked balls.'),
]
pd.DataFrame(REFS).to_csv(OUT/'verified_references.csv',index=False)
(OUT/'references.txt').write_text('\n\n'.join(f"[{r['id']}] {r['authors']} ({r['year']}). {r['title']}. {r['outlet']}.\n{r['url']}\nVerification: {r['verification']}" for r in REFS)+'\n')

NAMES={'C1':'ABS review: next-pitch fastball','C2':'Familiarity: catcher challenge','C3':'Home venue: hitter challenge','C4_2025':'Hard contact: next-batter fastball'}
RANK=['C4_2025','C1','C3','C2']
DECISION=['Proceed: precise-null paper','Backup; reject for this deadline','Reject for this deadline','Reject: insufficient overlap']
ranking=[]
for i,(c,d) in enumerate(zip(RANK,DECISION),1):
 r=E.loc[c];ranking.append(dict(rank=i,candidate=c,question=NAMES[c],n=int(r.n),games=int(r.games),player_clusters=int(r.players),n_control=int(r.n0),n_exposed=int(r.n1),events_control=int(r.y0),events_exposed=int(r.y1),control_rate_percent=100*r.rate0,exposed_rate_percent=100*r.rate1,effect_pp=r.effect_pp,lo95_pp=r.lo95_pp,hi95_pp=r.hi95_pp,lo_family_pp=r.lo_family_pp,hi_family_pp=r.hi_family_pp,recommendation=d))
pd.DataFrame(ranking).to_csv(OUT/'ranked_feasibility_table.csv',index=False)

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(2,2,figsize=(9.0,4.4));colorset='#185c80'
for ax,c,lim,yard in zip(axs.flat,['C1','C2','C3','C4_2025'],[(-5,5),(-45,45),(-5,5),(-2.5,2.5)],[3,5,3,2]):
 r=E.loc[c];ax.axvspan(-yard,yard,color='#eaf1f3');ax.axvline(0,color='#61686c',lw=.9,ls='--')
 ax.plot([r.lo_family_pp,r.hi_family_pp],[0,0],color='#a4adb2',lw=2.5,solid_capstyle='butt')
 ax.plot([r.lo95_pp,r.hi95_pp],[0,0],color=colorset,lw=5,solid_capstyle='butt');ax.scatter([r.effect_pp],[0],color='#12272e',s=30,zorder=4)
 ax.set_xlim(*lim);ax.set_ylim(-.6,.65);ax.set_yticks([]);ax.set_xlabel('Adjusted difference (percentage points)',fontsize=9)
 ax.set_title(NAMES[c]+f'\n{r.effect_pp:+.2f}  [{r.lo95_pp:+.2f}, {r.hi95_pp:+.2f}]',fontsize=10,loc='left',pad=8)
 ax.text(.98,.12,f'n = {int(r.n):,}',transform=ax.transAxes,ha='right',fontsize=9,color='#434d52')
 ax.spines['left'].set_visible(False)
fig.tight_layout(w_pad=2.2,h_pad=2.3)
for ext in ['png','pdf','svg']:fig.savefig(OUT/('candidate_effects.'+ext),dpi=220,bbox_inches='tight')
plt.close(fig)

# Shared prose supplies both the PDF and an editable HTML memo.
PAGES=[]
def page(title,items):PAGES.append((title,items))
def p(t):return ('p',t)
def sub(t):return ('h',t)
def table(headers,rows,widths=None):return ('table',(headers,rows,widths))

page('Decision: proceed with the hard-contact candidate',[
 p('<b>Recommendation.</b> Choose Candidate 4 for a narrow, descriptive paper: does recorded hard contact predict the next batter\'s first-pitch fastball use, after accounting for the resulting situation? The useful result is a precisely estimated average near zero. <b>The supported sample excludes home runs and requires the pitcher to continue.</b> It does not demonstrate a profitable scouting edge or that pitchers never adjust.'),
 table(['Rank / candidate','Analyzed n\n(exposed / control)','Adjusted pp\n95% interval','Decision'],[
 ['1. C4: hard contact','80,169\n32,417 / 47,752',f"{E.loc['C4_2025','effect_pp']:+.2f}\n{interval(E.loc['C4_2025'])}",'Proceed: focused\nnull-result paper'],
 ['2. C1: ABS review','50,289\n3,651 / 46,638',f"{E.loc['C1','effect_pp']:+.2f}\n{interval(E.loc['C1'])}",'Backup; weaker\ncomparison'],
 ['3. C3: home venue','3,261\n1,602 / 1,659',f"{E.loc['C3','effect_pp']:+.2f}\n{interval(E.loc['C3'])}",'Too uncertain\nfor this deadline'],
 ['4. C2: familiarity','774\n447 / 327',f"{E.loc['C2','effect_pp']:+.2f}\n{interval(E.loc['C2'])}",'Insufficient\nwithin-player overlap']], [143,112,117,132]),
 p('<i>Exposed</i> means hard contact, reviewed pitch, home batting, or established pair, respectively. C1-C3 use only 2026 exploration games. C4 uses 2025 chronological evaluation. Outcomes differ across candidates, so the effects are not directly interchangeable.'),
 ('image','candidate_effects.png'),
 p('<b>Figure 1.</b> Adjusted rate differences from the fixed models. Thick blue bars: pointwise 95% intervals; thin gray bars: 98.75% intervals allowing for four headline comparisons. Shading marks the pre-fit planning ranges of +/-3, 5, 3 and 2 pp. <b>Panels use different horizontal scales.</b> All intervals account for game and focal-player clustering. These are exploratory associations.'),
])

page('Data audit and comparable observations',[
 p('All analyses use the existing read-only <i>Data/MLB.sqlite</i>. Every 2026 pitch, challenge and game query names the frozen 1,942-game whitelist explicitly: 603 training and 1,339 exploration games. The 483 protected game IDs are read only as exclusion metadata; their pitch and challenge outcomes are never queried. Historical queries request only 2024 or 2025 regular-season records and defensively exclude those IDs.'),
 table(['Source','Pitch-event rows','Games','Use'],[['2024 regular season','711,898','2,429','C2 prior exposure; C4 development'],['2025 regular season','712,528','2,430','C2 prior exposure; C4 evaluation'],['2026 authorized','573,061','1,942','C1-C3; 8,414 official reviews']], [121,99,48,236]),
 p('Actual schema and missingness are saved, not inferred from documentation. Keys, pitcher, batter, catcher (<i>fielder_2</i>), count, inning/half, outs, teams and score are complete in all queried years. In 2026, pitch type and each location/zone field are missing on 2,015 rows; speed is missing on 2,084. Historical pitch-type gaps are 2,674 (2024) and 2,620 (2025). Nonmissing historical <i>launch_speed</i> occurs on 237,594 and 235,712 rows; these counts include foul-contact records, so they are not the study denominators. C4 requires a terminal in-play contact with recorded exit velocity and a known next pitch family. Statcast can include estimated exit velocities for some untracked balls [MLBschema].'),
 sub('Geometry and original calls'),
 p('Public coordinates and zone bounds change meaning in 2026: locations move from the front to the middle of the plate, and operator-set vertical bounds become ABS-defined bounds [MLBschema]. C1-C3 therefore use only 2026 geometry. C2\'s historical input is a shared-pitch count, and C4 uses pitch type and exit velocity; neither compares historical zone coordinates with 2026. No common-zone assumption is needed.'),
 p('For reviewed pitches, the official original call replaces the final Statcast description. Inventory is reconstructed before each pitch from both teams\' unsuccessful reviews, shared across offense and defense; regulation innings avoid extra-inning replenishment. All game review/overturn totals reconcile. Estimated errors use the 17-inch rectangle and a 1.45-inch ball radius with rounded corners. C2 requires an original ball more than 0.5 inches inside; C3 an original strike more than 0.5 inches outside. These are estimated opportunities, not official rulings on unreviewed pitches. Positive inventory and ordinary pitching are eligibility proxies; no outage flag or private recognition is observed.'),
 table(['Candidate','Eligible before support','Final supported sample','Retention'],[['C1: exploration','57,149 anchors','50,289; 466 pitchers','88.0%'],['C2: exploration','3,053 zero / 300+ errors','774; 82 pitchers, 82 catchers','25.4%'],['C3: exploration','4,401 estimated errors','3,261; 305 batters','74.1%'],['C4: 2024','91,149 next-batter transitions','80,659; 623 pitchers','88.5%'],['C4: 2025','91,562 next-batter transitions','80,169; 609 pitchers','87.6%']], [101,140,189,74]),
 p('Support is checked using exposure and context before fitting, never the model outcome. Sparse cells and players lacking both comparison groups are removed by the fixed rules on pages 3-4. The full funnel and cell audit are provided. One official catcher review has a catcher-ID disagreement with Statcast; it lies outside the candidate populations and affects none of the reported fits.'),
])

page('Candidates 1 and 2: post-review strategy and familiarity',[
 sub('C1. Does a review predict the immediately following pitch?'),
 p('<b>One outcome/comparison.</b> Next pitch is a fastball (FF, SI, FC, FA or FT), reviewed versus unreviewed preceding call. Require the same pitcher, batter and plate appearance, a tracked ordinary call within 3 inches of the 2026 ABS boundary, regulation play, and a next count that exactly reconciles with the final ruling. Terminal counts and intervening count-changing automatic events are excluded.'),
 p('<b>Overlap/model.</b> Resulting-count x anchor-family x final-call cells need at least 5 reviews, 20 controls and 3 games in each group; pitchers need 3 reviews and 20 controls. The linear probability model includes pitcher fixed effects, exact resulting count, final call, preceding family and speed, normalized horizontal/vertical coordinates and their squares, signed boundary distance, and next bases, outs, exact inning, score category, batter hand and month.'),
 p(f"<b>Actual result.</b> {effect('C1')}. The 50,289 anchors cover all 1,339 exploration games and 466 pitchers. Reviews: 2,026 fastballs / 3,651 next pitches (55.49%); controls: 25,971 / 46,638 (55.69%). The four-comparison interval is {interval(E.loc['C1'],True)} pp and also lies inside the +/-3 pp planning range."),
 p('<b>Closest research/contribution.</b> Yi, Shah and Morris (2025) already investigate missed calls and later pitch location; their indexed CMU report considers up to five following pitches. Lee et al. (2026) study umpire response to overturns. Our extension would be the immediate fastball mix after an official review, conditional on the resulting count. It would not discover that missed calls can affect strategy [Yi2025; Lee2026].'),
 p('<b>Use and weakness.</b> A potential scouting use is checking a generic post-review fastball tendency. The small estimate offers no demonstrated edge. Reviews are selected by geometry, count and player decisions; overturns also change counts. Conditioning on the final count and requiring the PA to continue define a selected comparison, not a causal direct review effect. Pitcher/catcher/bench intentions and review duration are not observed. Pooling challenger roles and successful/failed reviews limits scope. Rank 2: a viable null-result backup, but a more fragile comparison than C4.'),
 sub('C2. Does recorded prior battery familiarity predict catcher challenges?'),
 p('<b>One outcome/comparison.</b> Actual catcher-initiated review of an estimated incorrect called ball, established pairs (at least 300 shared delivered MLB pitches in 2024-2025) versus zero observed shared pitches. The 1-299 group is excluded. This prior window is complete without reading protected 2026 games; zero is not proof of no minor-league, bullpen or earlier experience.'),
 p('<b>Overlap/model.</b> Boundary x depth-bin (0.5-1, 1-2, 2-3, >3 inches) x two-strike cells need 5 errors and 3 games per group; each pitcher needs 2 errors in each group. The model includes pitcher and catcher fixed effects, depth and hinges at 1 and 3 inches, boundary, exact count, fielding inventory, family/speed, batter hand, three-inning phase, bases, outs, score category and month.'),
 p(f"<b>Actual result.</b> {effect('C2')}. Only 774 errors in 491 games survive: 135 catcher reviews / 447 established-pair errors (30.20%) versus 139 / 327 zero-history errors (42.51%). Only 4.6% of unadjusted familiarity variation remains after the fixed effects and controls. The wide interval is an overlap/identification problem, not evidence that familiarity hurts."),
 p('<b>Contribution and decision.</b> Sullivan (2014) found little aggregate framing deterioration after pitcher team changes; ABS error-challenge behavior would be a distinct, modest extension [Sullivan2014]. Familiarity may help staff communication, but actual initiation mixes recognition, strategy and pitcher-catcher coordination. Assignment to batteries is selective. Rank 4: reject for this deadline; do not relax controls to obtain a result.'),
])

page('Candidates 3 and 4: venue and hard-contact response',[
 sub('C3. Do hitters challenge estimated mistakes more often at home?'),
 p('<b>One outcome/comparison.</b> Batter-initiated review among original called strikes more than 0.5 inches outside the reconstructed ABS region, with positive batting inventory: home versus away for the same hitter. Support cells are boundary x distance-bin x two-strike x inventory, requiring 10 errors and 3 games per venue; batters need 2 errors per venue.'),
 p('<b>One model.</b> A linear probability model with batter fixed effects, distance and hinges at 1 and 3 inches, boundary, exact count, inventory, pitch family/speed, pitcher hand, three-inning phase, bases, outs, score category and month.'),
 p(f"<b>Actual result.</b> {effect('C3')}. There are 3,261 errors in 1,186 games and 305 batters. Home: 341 challenges / 1,602 errors (21.29%); away: 326 / 1,659 (19.65%). The four-comparison interval is {interval(E.loc['C3'],True)} pp. A positive difference is plausible, but a 3 pp home advantage is not ruled out; neither is no difference."),
 p('<b>Closest research/contribution.</b> Hsu (2024) studies home favoritism in umpire calls, a different outcome. Merry (2026) already includes half-inning in contextual challenge prediction. A clearly reported within-hitter home contrast would be a focused extension, not the first use of home context in ABS analysis [Hsu2024; Merry2026].'),
 p('<b>Use and weakness.</b> This could inform venue-aware reporting of hitter challenge activity if a stable association were established. Here it is inconclusive. Home batting is always the bottom half, so venue and batting order cannot be separated. Park/tracking conditions, travel, opponent catchers/umpires, team policies and selection into an incorrect-call denominator remain possible explanations. It cannot identify a crowd or discrimination mechanism. Rank 3: reject as the one-week final project.'),
 sub('C4. After hard contact, does the next batter get a different first pitch?'),
 p('<b>One outcome/comparison.</b> A 0-0 first-pitch fastball after the preceding batter\'s terminal recorded contact of at least 95 mph versus below 95 mph. The cutoff follows MLB\'s definition [MLBhard]. Require the immediately next PA number, the same pitcher and half-inning, known contact event/type and pitch families, and a first delivered record at 0-0. Inning breaks and pitcher changes are excluded.'),
 p('<b>Overlap/model.</b> Freeze previous-event x next-batter-hand x next-outs x next-base-occupancy cells using 2024: at least 20 observations and 5 games per contact group. Each analyzed pitcher must have 10 hard and 10 softer transitions in that year. There are 100 retained cells, all with both groups in each year. <b>No home runs or sacrifice bunts survive these fixed rules.</b> The same model includes pitcher fixed effects, previous event, batted-ball type and pitch family, next batter hand, bases, outs, phase, score category, month and cumulative pitcher-game pitch number. C4 never uses 2026 outcomes.'),
 p(f"<b>Actual result.</b> 2024 development: {effect('C4_2024')}, n = 80,659. 2025 chronological evaluation: {effect('C4_2025')}, n = 80,169 across 2,430 games and 609 pitchers. Hard-contact transitions produce 19,039 fastballs / 32,417 first pitches (58.73%); softer contact produces 28,311 / 47,752 (59.29%). The adjusted four-comparison interval, {interval(E.loc['C4_2025'],True)} pp, is entirely inside +/-2 pp."),
 p('<b>Contribution and decision.</b> Steinhardt and Borowiak (2025) study within-PA sequencing and learning; Jae Sik Lee (2022) studies pitch prediction. Our precise next-batter hard-contact contrast is narrower and was not located in those sources [Steinhardt2025; JLee2022]. Rank 1: proceed with a focused null-result paper. The data do not support a league-average fastball-reset shortcut in this selected sample. This is not a test of pitch location, velocity, individual responses, emotions or every strategic adjustment.'),
])

page('Inference, practical value and final recommendation',[
 sub('What the intervals mean'),
 p('Each candidate has one fixed binary outcome, comparison and adjusted linear probability model. The internal protocol was written before outcome aggregates or fits; it is not an externally registered analysis plan. Both exposure and outcome are residualized against the specified context and player effects. C2 absorbs pitcher and catcher effects jointly; all other models absorb one focal player. Sparse cells are checked before fitting. Training games supply speed medians and categorical levels for C1-C3; the adjusted associations are estimated only in exploration games. C4 uses 2024 levels/support and the identical specification in 2025, refitting coefficients within each year. It is a chronological association comparison, not an out-of-sample forecast.'),
 p('For the exposure coefficient, clustered score contributions are aggregated by game, focal player, and their intersection. We compute the usual two-way game + player - intersection variance and report the largest of that, game-only and player-only, with finite-cluster and residual-degree corrections. The focal player is the pitcher for C1/C4, catcher for C2, batter for C3. Pointwise intervals use a t critical value with min(game clusters, player clusters)-1 degrees of freedom. Four-headline Bonferroni intervals use 98.75% coverage per comparison. These approximate intervals address within-game and repeated-player dependence; they do not remove confounding, measurement error, dependence between all teammates, or the wider history of exploratory project selection.'),
 p('Linear probability coefficients are easy to read in percentage points. Some fitted values fall outside [0,1]: C1 753/50,289, C2 89/774, C3 585/3,261, C4 387/80,659 (2024) and 256/80,169 (2025). We therefore do not interpret them as calibrated individual probabilities or publish player rankings. No alternative link, endpoint, cutoff or subgroup search was run. A single implementation error in C1 (phase instead of exact inning) was corrected to match the protocol; its audit trail is saved.'),
 sub('Why C4 wins the four-way comparison'),
 p('<b>Originality:</b> moderate and specific, extending prior sequencing work to immediately following batters after a standard hard-contact threshold. The focused public search does not certify a first-ever result. <b>Simplicity:</b> strongest; a single pitch-type indicator and an ordinary baseball threshold, with no ABS geometry reconstruction in the estimate. <b>Statistical support:</b> strongest; over 80,000 comparable transitions per year and a narrow 2025 interval. <b>Baseball usefulness:</b> a useful limit on an intuitive scouting shortcut, rather than evidence for a new intervention. C1 has an interesting ABS feedback question but more selection problems; C3 has lower originality and insufficient precision; C2 lacks credible overlap.'),
 p('<b>Main weakness of C4.</b> Common-support rules exclude all home runs: the eligible 2025 transitions include 5,221 hard-contact homers but only 85 softer homers spread across contexts. Thus, the paper concerns supported non-home-run contact, not a pitcher\'s response after homers. It also conditions on the pitcher continuing, previous contact outcome and the next base/out/score situation. Hard contact is not randomized. The result cannot identify its total causal effect or separate pitcher from catcher/bench choices. Next-batter quality and intent are not fully observed; recorded exit velocity may include tracking estimates; a zero average can conceal opposing individual changes.'),
 p('<b>Definite recommendation: proceed to a concise paper on C4.</b> A suitable title is <i>After Non-Home-Run Contact, Does Contact Quality Predict the Next Batter\'s First Pitch?</i> Lead with the near-zero adjusted average and the exclusion of the pre-fit +/-2 pp planning range under this model. Those planning values are editorial yardsticks, not validated economic thresholds. The 2024-2025 pattern supports feasibility but remains exploratory. Do not claim a causal absence of adjustment or guaranteed hitter gains.'),
 p('<b>One-week scope.</b> Use these frozen definitions, the chronological comparison, one effect figure and a denominator table. Spend the remaining effort on writing, figure explanation, data-quality discussion and instructor feedback. Do not rescue C2, add alternate pitch/location outcomes, scan subgroups or use the protected games. No further hypothesis search is needed for this recommendation.'),
])

page('Verified sources and reproducibility',[
 p('Sources were checked against primary pages or primary publisher metadata during this feasibility review. Original public analyses and course reports are distinguished from journal articles and preprints. No full-text access is claimed where retrieval was restricted or failed.'),
 *[p(f"<b>[{r['id']}]</b> {r['authors']} ({r['year']}). <i>{r['title']}.</i> {r['outlet']}. <link href=\"{r['url']}\" color=\"#185c80\">Source</link>."+(f" <i>Access note: {r['verification']}</i>" if r['id'] in ['Yi2025','Hsu2024'] else '')) for r in REFS],
 sub('Files, verification and repeatability'),
 p(f"The numerical audit passed {V['passed']}/{V['checks']} checks. A separate full sparse-design least-squares calculation reproduces every absorbed-model coefficient and clustered standard error to better than 0.00001 pp. Checks cover keys, authorized games, original calls, official totals, final-count consistency, chronology, recorded contact threshold, inventory, saved numerators/denominators, source-file preservation and geometry agreement on reviewed estimated errors. All 287 reviewed estimated errors in C2 are official overturns (274 catcher-initiated, 13 pitcher-initiated); all 667 in C3 are official overturns. That agreement does not validate unreviewed pitches with official rulings."),
 p('The result directory contains this memo, its editable HTML, the scientific figure in PNG/SVG/PDF, the ranked CSV table, raw rates, full sample funnel, support cells, field/schema audit, row keys with binary exposures/outcomes, model metadata, numerical cross-checks, verification checks, bibliography, source manifest and explicit SQL query ledger. The three extraction caches are restricted to authorized 2026 or pre-2026 records. Analysis scripts and the frozen protocol are in the matching analysis directory.'),
 p('Run <i>prepare.py</i>, then <i>analyze.py</i>, <i>verify.py</i>, and <i>report.py</i> with the existing analysis/.venv Python. Use PYTHONDONTWRITEBYTECODE=1 to preserve older bytecode artifacts; restrict BLAS threads to one. The source SQLite is opened in read-only/query-only mode. The current database size and mtime, frozen split hash and authorized cache hash are recorded. The preservation comparison reports no earlier research artifact changed. An extraction rerun refreshes its own preservation baseline; retain the saved baseline for the original run.'),
])

FONTDIR=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Memo','Arial.ttf'),('Memo-Bold','Arial Bold.ttf'),('Memo-Italic','Arial Italic.ttf')]:pdfmetrics.registerFont(TTFont(name,str(FONTDIR/file)))
pdfmetrics.registerFontFamily('Memo',normal='Memo',bold='Memo-Bold',italic='Memo-Italic',boldItalic='Memo-Bold')
styles={
 'p':ParagraphStyle('body',fontName='Memo',fontSize=9.5,leading=12.7,spaceAfter=7,textColor=colors.HexColor('#18282e')),
 'h':ParagraphStyle('sub',fontName='Memo-Bold',fontSize=11,leading=13.5,spaceBefore=4,spaceAfter=7,textColor=colors.HexColor('#185c80')),
 'title':ParagraphStyle('title',fontName='Memo-Bold',fontSize=19,leading=23,spaceAfter=13,textColor=colors.HexColor('#142e3b')),
 'cell':ParagraphStyle('cell',fontName='Memo',fontSize=8.2,leading=10.6),
 'head':ParagraphStyle('head',fontName='Memo-Bold',fontSize=8.2,leading=10.6,textColor=colors.white),
}
story=[];hpages=[]
for idx,(title,items) in enumerate(PAGES):
 if idx:story.append(PageBreak())
 story.append(Paragraph(title,styles['title']));hitems=[]
 for kind,value in items:
  if kind in ['p','h']:
   story.append(Paragraph(value,styles[kind]));hitems.append(('<h3>'+value+'</h3>') if kind=='h' else '<p>'+value+'</p>')
  elif kind=='image':
   story.append(Image(str(OUT/value),width=504,height=246));story.append(Spacer(1,7));hitems.append(f'<img src="{value}" alt="Four fixed exploratory effect estimates and clustered confidence intervals">')
  elif kind=='table':
   headers,rows,widths=value
   data=[[Paragraph(html.escape(x).replace('\n','<br/>'),styles['head']) for x in headers]]+[[Paragraph(html.escape(str(x)).replace('\n','<br/>'),styles['cell']) for x in row] for row in rows]
   t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
   t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#185c80')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f1f5f6'),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.4,colors.HexColor('#b3c0c5'))]))
   story.append(t);story.append(Spacer(1,8))
   hitems.append('<table><thead><tr>'+''.join('<th>'+html.escape(x).replace('\n','<br>')+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(x)).replace('\n','<br>')+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>')
 hpages.append('<section><h2>'+title+'</h2>'+''.join(hitems)+'</section>')

def furniture(c,d):
 c.setFont('Memo',8);c.setFillColor(colors.HexColor('#526770'));c.drawString(54,763,'PRINCETON STC 220  |  FOUR-CANDIDATE FEASIBILITY  |  EXPLORATORY')
 c.setStrokeColor(colors.HexColor('#bbc8cd'));c.line(54,753,558,753)
 c.drawString(54,28,'Version 1  |  Protocol dated November 29, 2026  |  Protected games excluded')
 c.drawRightString(558,28,str(d.page))

doc=SimpleDocTemplate(str(OUT/'feasibility_memo.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=56,bottomMargin=48,title='Four New Baseball Research Candidates: STC 220 Feasibility',author='STC 220 research working analysis')
doc.build(story,onFirstPage=furniture,onLaterPages=furniture)
htmltext='<!doctype html><html><head><meta charset="utf-8"><title>STC 220 four-candidate feasibility</title><style>body{max-width:960px;margin:35px auto;font:16px/1.5 Arial,sans-serif;color:#18282e;padding:0 20px}h1,h2,h3{color:#185c80}h2{border-top:1px solid #b3c0c5;padding-top:24px}table{border-collapse:collapse;width:100%;font-size:14px;margin:20px 0}th,td{text-align:left;padding:10px;vertical-align:top;border-bottom:1px solid #b3c0c5}th{background:#185c80;color:white}tr:nth-child(even){background:#f1f5f6}img{max-width:100%;height:auto}a{color:#185c80}@media print{section{break-before:page}body{font-size:11px}}</style></head><body><h1>Four new baseball research candidates</h1><p>Princeton STC 220 | Focused exploratory feasibility | Protocol dated November 29, 2026</p>'+''.join(hpages)+'</body></html>'
# ReportLab's link element is converted into a standard anchor for HTML.
htmltext=htmltext.replace('<link href=','<a href=').replace('</link>','</a>')
(OUT/'feasibility_memo.html').write_text(htmltext)
qa=OUT/'qa';qa.mkdir(exist_ok=True);pdf=fitz.open(OUT/'feasibility_memo.pdf');texts=[]
for i,pg in enumerate(pdf):
 pg.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False).save(qa/f'memo_page_{i+1:02}.png');texts.append(pg.get_text())
(qa/'extracted_text.txt').write_text('\n\f\n'.join(texts))
data=dict(pages=len(pdf),expected_pages=len(PAGES),page_characters=[len(t) for t in texts],protected_games_accessed=False,earlier_files_preserved=protect(),figure_sha256=sha(OUT/'candidate_effects.png'),pdf_sha256=sha(OUT/'feasibility_memo.pdf'))
(OUT/'report_manifest.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(data),flush=True)
