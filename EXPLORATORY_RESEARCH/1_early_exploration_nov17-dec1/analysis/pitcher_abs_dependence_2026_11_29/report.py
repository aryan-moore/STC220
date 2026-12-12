"""A short feasibility brief, one table, and one uncertainty figure."""
from pathlib import Path
import os,sys,json,html
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/pitcher_abs_dependence_2026_11_29'
os.environ['MPLCONFIGDIR']=str(OUT/'.mplconfig')
sys.path.insert(0,str(Path(__file__).parent))
from prepare import write,sha
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.colors import HexColor,white
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import ImageReader

def main():
    perf=pd.read_csv(OUT/'exploration_performance.csv');ix=perf.set_index('model')
    a=ix.loc['Simple + adjusted'];b=ix.loc['Simple combined']
    ref=json.loads((OUT/'training_map_refit_uncertainty.json').read_text())
    support=pd.read_csv(OUT/'sample_flow.csv').set_index('stage')
    diag=json.loads((OUT/'diagnostic_summary.json').read_text())
    stable=pd.read_csv(OUT/'historical_stability.csv').set_index('measure')
    verify=json.loads((OUT/'verification.json').read_text())
    priors=json.loads((OUT/'shrinkage_priors.json').read_text());prior=priors[-1]
    sources=json.loads((OUT/'literature_sources.json').read_text())
    sr=pd.read_csv(OUT/'secondary_run_performance.csv').set_index('model')
    expl=support.loc['exploration_matched'];train=support.loc['training_matched']

    # Exactly one figure: primary incremental gain under three uncertainty calculations.
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(8.5,3.5),layout='constrained')
    values=[a.relative_gain_pct,a.relative_gain_pct,a.relative_gain_pct]
    lows=[a.relative_pitcher_lo,a.relative_game_lo,ref['lo']]
    highs=[a.relative_pitcher_hi,a.relative_game_hi,ref['hi']]
    labels=['Pitcher clusters, fixed fits','Game clusters, fixed fits','Pitcher clusters, mapping refitted']
    for y,(v,lo,hi) in enumerate(zip(values,lows,highs)):
        ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o',color=['#087e8b','#258d9a','#ba5c28'][y],capsize=4,elinewidth=2,markersize=6)
        ax.text(.043,y,f'[{lo:+.3f}, {hi:+.3f}]%',va='center',ha='left',fontsize=9)
    ax.axvline(0,color='#888888',lw=1,ls='--');ax.set_yticks(range(3),labels)
    ax.set_ylim(2.6,-.7);ax.set_xlim(-.125,.112)
    ax.set_xticks([-.10,-.05,0,.025]);ax.set_xlabel('Relative log-loss improvement (%) over both simple measures\nPositive values favor adding the adjusted historical profile')
    ax.set_title('Historical profile adds essentially no predictive value',loc='left',fontweight='bold',pad=12)
    ax.text(-.12,2.4,'Observed gain: +0.00017%. Planned meaningful-gain target: +1% (beyond this axis).',fontsize=9,color='#444444')
    ax.grid(axis='x',alpha=.15)
    fig.savefig(OUT/'predictive_performance.png',dpi=220,bbox_inches='tight');fig.savefig(OUT/'predictive_performance.svg',bbox_inches='tight');plt.close(fig)

    def pretty_ci(r):return f"{r.relative_gain_pct:+.4f} [{r.relative_pitcher_lo:+.4f}, {r.relative_pitcher_hi:+.4f}]"
    table=[]
    labels_short={'Intercept':'Constant rate','Borderline':'Borderline frequency','Called-strike rate':'Called-strike rate',
        'Simple combined':'Both simple measures','Simple + adjusted':'+ Adjusted dependence','Simple + raw exterior':'+ Raw exterior calls'}
    for r in perf.itertuples():
        table.append([labels_short[r.model],f'{1000*r.logloss:.5f}',f'{1000*r.brier:.5f}',f'{r.pitcher_rmse_per1000:.4f}',pretty_ci(r)])
    table_df=pd.DataFrame(table,columns=['Model','Log loss x1000','Brier x1000','Pitcher RMSE /1000 takes','Relative log-loss gain %, 95% pitcher CI'])
    table_df.to_csv(OUT/'performance_table.csv',index=False)
    table_df.to_html(OUT/'performance_table.html',index=False)

    lead=(f'Do not pursue this as the final project under the one-week deadline. Adding the adjusted 2024-2025 profile improves '
        f'2026 exploration log loss by only {a.relative_gain_pct:.5f}%, with a pitcher-clustered 95% interval of '
        f'[{a.relative_pitcher_lo:+.4f}, {a.relative_pitcher_hi:+.4f}]%. The practical signal does not exceed the simple baselines. '
        'The existing boundary-composition project is the safer choice, framed as a descriptive replication and decomposition with limited novelty.')
    blocks=[]
    def add(text,kind='body'):blocks.append((kind,text))
    add('Can pre-ABS called-strike profiles identify pitchers who lose favorable calls?', 'title')
    add('STC 220 | Focused feasibility brief | November 29, 2026','subtitle')
    add(lead,'lead')
    add('What was tested','h')
    add('The target is a pitcher\'s realized gross correction burden: a batter challenges an initial strike and ABS changes it to a ball. '
        'The primary outcome is the number of these verified events per 1,000 eligible taken pitches. Zero-inventory takes remain in the denominator because an overall scouting forecast should reflect actual exposure. '
        'The initial human call is recovered from the challenge log, since Statcast descriptions may reflect the reviewed ruling. This outcome does not include all missed calls, defensive reversals, umpire adaptation, or downstream plate-appearance effects.')
    add(f'Historical construction uses {diag["historical_takes"]:,} tracked regulation takes from 2024-2025 and {diag["historical_pitchers"]:,} pitchers. '
        f'A fixed minimum of 200 historical takes leaves {diag["historical_pitchers_ge200"]:,} potential profiles. The training mapping uses all 603 authorized training games, '
        f'{int(train.pitchers):,} matched pitchers, {int(train.takes):,} takes and {int(train.events):,} corrections. Evaluation uses all 1,339 exploration games: '
        f'{int(expl.pitchers):,} pitchers, {int(expl.takes):,} takes and {int(expl.events):,} corrections ({1000*expl.events/expl.takes:.2f} per 1,000 takes).')
    add(f'Only {int(expl.pitchers_ge5_events)} exploration pitchers have at least five corrections and {int(expl.pitchers_ge10_events)} have at least ten; the median is {int(expl.median_events)}. '
        f'The matched cohort covers {100*diag["matched_take_share"]:.1f}% of eligible exploration takes. Another 295 pitchers have insufficient pre-2026 history and are not scored. '
        f'There are {int(expl.initial_strikes):,} initial strikes in the matched sample, of which {100*expl.events/expl.initial_strikes:.2f}% are overturned.')
    add('Is this an extension of prior work?','h')
    add('Rosales and Spratt (2015) already separated pitcher, catcher, batter and umpire contributions to calls using Strike Zone Plus/Minus. '
        'Deshpande and Wyner (2017) modeled participant, location and count effects with hierarchical shrinkage. Doan (2022) also found pitcher contributions to called strikes. '
        'Pitcher-specific favorable-call measurement is therefore established. [1-3]')
    add('Cho and Lee (2026), a KBO full-ABS preprint, distinguish removed discretion from changed zone geometry and document adaptation. '
        'MLB retains human calls and uses selective reviews, so a pre-2026-to-2026 prediction test is a distinct, modest practical extension. '
        'The reviewed sources do not establish the exact incremental scouting test performed here; that is not a claim of first-ever novelty. [4]')
    add('Predictive performance','page')
    add('All forecasts use pre-2026 pitcher features. No 2026 pitch location, catcher identity, challenge inventory, or review result is a predictor. '
        'The mapping from those features to correction rates is estimated on the 603 training games. Six fixed model classes are compared; only their ridge penalties are selected by five game-disjoint folds within training. '
        'The frozen mapping is applied once to exploration games. Players can overlap across splits; games cannot.')
    add('TABLE','table')
    add('Table 1. The same 520 pitchers and 165,809 takes support every row. Lower loss and RMSE are better. Gains compare each row with both simple measures; positive gains are better. '
        'Pitcher RMSE is exposure-weighted error in each pitcher\'s observed corrections per 1,000 takes. Log loss is Bernoulli cross-entropy; Brier is squared probability error. '
        'Intervals resample pitchers in 2,000 paired draws and condition on fitted profiles and maps.','small')
    add('FIGURE','figure')
    add('Figure 1. Incremental value of adjusted dependence beyond historical borderline frequency and called-strike rate. '
        'The first two intervals use 2,000 paired cluster draws with frozen fits. The third uses 500 paired pitcher-cluster draws that refit the 2026 training mapping with fixed penalties and historical features. '
        'All points show the original fitted gain; bootstrap percentile intervals need not center on it.','small')
    add(f'Adding dependence changes pitcher RMSE from {b.pitcher_rmse_per1000:.4f} to {a.pitcher_rmse_per1000:.4f} corrections per 1,000 takes. '
        f'The mapping-refit interval for relative log-loss gain is [{ref["lo"]:+.3f}, {ref["hi"]:+.3f}]%. '
        'Training cross-validation selects borderline frequency as the best simple model. The adjusted model offers no useful advantage over it or the constant-rate forecast. '
        f'The combined baseline predicts {b.predicted_events:.0f} exploration corrections versus {int(expl.events):,} observed, so even overall calibration shifts across splits.')
    add(f'The secondary RE288-weighted burden reaches {expl.lost_run_stakes:.2f} descriptive run stakes. Adding dependence changes pitcher run-stake RMSE from '
        f'{sr.loc["Simple combined","run_rate_rmse_per1000"]:.4f} to {sr.loc["Simple + adjusted","run_rate_rmse_per1000"]:.4f} per 1,000 takes. '
        'Game- and pitcher-clustered intervals for its squared-error improvement include zero. These stakes use a common ruler derived only from training games; they are not observed causal run losses.')
    add('Measurement and historical construction','page')
    add('The common field names do not mean a common strike zone.','h')
    add('The actual database has one union Statcast pitches schema. A read-only column audit and year-specific field audit show plate_x, plate_z, sz_top and sz_bot are present in all three seasons. '
        'MLB documentation explicitly says that through 2025 coordinates are front-of-plate and zone heights are operator estimates; from 2026 they are midplate and ABS-defined heights. '
        'Historical pitches therefore cannot be reclassified under the 2026 zone by simply reusing these columns. [5]')
    add('In the raw ordinary-take audit, 2024 has 367,016 rows (144 missing coordinates/zone), 2025 has 368,925 (82 missing), and the 1,942 authorized 2026 games have 297,473 (119 missing). '
        'All audited catchers are recorded; every umpire field is missing. Median zone height changes from 1.80 and 1.83 feet to 1.59 feet. '
        'The 2026 top/bottom ratio matches 53.5/27 in every tracked audited row; the corresponding historical share is about 1%. '
        'Within-batter zone-top standard deviation is about 0.09-0.10 feet historically and zero in 2026. These are measurement diagnostics, not causal season contrasts. [5]')
    add('Hawk-Eye powers Statcast and ABS. [7] That shared technology does not establish unchanged calibration or measurement conventions. '
        'The local data lack hardware-version and park-calibration records, technical-failure flags and registered historical ABS heights. '
        'The analysis uses each era\'s own measurements and actual logged reversals; it does not backcast an ABS zone or calculate a common-zone before/after effect.')
    add('Adjusted favorable-call dependence','h')
    add('Within 2024-2025 only, an exterior pitch is defined relative to a 17-inch rectangle using that pitch\'s operator top/bottom estimates, expanded by a 1.45-inch ball radius with rounded corners. '
        'This is an exterior-location proxy, not proof of an umpire error under the three-dimensional rulebook zone or the later ABS zone. Borderline frequency is the fraction of takes within 3 inches of this same proxy boundary.')
    add('A fixed ridge logistic nuisance model estimates historical called-strike probability from a cubic tensor spline of horizontal position and operator-normalized height, interacted with pitcher/batter handedness. '
        'It also includes exact count, count-specific marginal location curves, pitch type, catcher, batter, home park, year, release speed and zone height. '
        'The model contains no pitcher identity. Each pitch is scored by a nuisance fit from the other game-disjoint historical half, avoiding in-sample residuals. Both fits converge.')
    add('For each pitcher, dependence starts as the sum of exterior-pitch residuals (observed called strike minus expected probability), divided by all eligible historical takes. '
        'The rate is shrunk toward the league residual mean using a normal-normal empirical Bayes estimate. Its sampling variance is the larger of Bernoulli noise and a within-pitcher game-cluster estimate. '
        'The between-pitcher variance is the nonnegative observed variance minus mean sampling variance among pitchers with at least 200 takes. A positive score relative to the league mean denotes more favorable exterior calls after measured adjustment.')
    add(f'The pooled profile\'s median reliability is {prior["median_reliability"]:.2f}, meaning about 80% shrinkage toward the league mean for a typical supported pitcher. '
        'Simple called-strike, borderline and raw exterior-call rates receive the same fixed 200-take prior. '
        'The raw exterior-call share is tested separately so that an unhelpful residual adjustment cannot by itself hide a useful crude scouting measure.')
    add('Limits, historical benchmark and final choice','page')
    add('Why the result is not a causal ABS estimate','h')
    add('A logged strike-to-ball reversal is an observed correction, but variation in its frequency depends on initial umpire calls, batter challenge decisions, available inventory, receiving, pitch selection and the ABS zone. '
        'It does not identify how many extra strikes a pitcher would have retained without ABS. Unchallenged pitches are not verified correct. MLB also accounts for initial-call framing separately from review value. [6]')
    add(f'The matched historical sample has a median of {diag["median_historical_catchers"]:.0f} catchers per pitcher, but the primary catcher still receives about {100*diag["median_primary_catcher_share"]:.0f}% of takes. '
        f'In exploration, {100*diag["new_catcher_pair_share"]:.1f}% of takes involve a pitcher-catcher pair absent from 2024-2025. '
        'The fixed model\'s gain is +0.0071% for previously seen pairs and -0.0065% for new pairs; neither is evidence of practical transportability. '
        'The median change in pitch-type composition has total variation 0.156 and count composition 0.077. The pitcher cohort also excludes rookies and thin histories. These checks document changed opportunities; they do not eliminate confounding.')
    add('Historical nuisance calibration is imperfect. On exterior takes, observed versus predicted strike rates are 6.06% versus 6.50% in 2024 and 4.65% versus 5.41% in 2025. '
        'The corresponding residual means are -0.303 and -0.511 percentage points per all takes. Thus the adjusted score cannot be treated as a purified pitcher skill. '
        'No model is revised after seeing the exploration result. The unadjusted exterior-call comparator also fails to improve 2026 prediction, reducing the case for further model work within this deadline.')
    add('Historical stability benchmark','h')
    s=stable.loc['adjusted'];c=stable.loc['called'];r=stable.loc['raw']
    add(f'Among 342 pitchers with at least 200 takes in each historical season, adjusted dependence has a 2024-2025 Pearson correlation of {s.pearson:.3f} '
        f'[{s.lo:.3f}, {s.hi:.3f}], versus {c.pearson:.3f} [{c.lo:.3f}, {c.hi:.3f}] for called-strike rate and '
        f'{r.pearson:.3f} [{r.lo:.3f}, {r.hi:.3f}] for raw exterior-call share (pitcher-bootstrap 95% intervals). '
        'The profile is somewhat repeatable, but less stable than the simple called-strike rate.')
    add('A supplementary 2025 game-disjoint mapping diagnostic predicts historical exterior called strikes from 2024 profiles. Raw exterior-call share improves log loss by 0.146% [0.025, 0.265] beyond the simple measures; '
        'the adjusted score improves it by 0.032% [-0.040, 0.109]. Historical nuisance estimation uses both 2024 and 2025, so this is a stability check, not a clean prospective placebo or an ABS treatment test. '
        'The transferable raw historical signal seen within the old measurement system does not yield useful 2026 scouting gains here.')
    add('Recommendation for the next week','h')
    add('The planned feasibility threshold required at least 1% relative log-loss improvement beyond both simple measures, positive lower bounds under pitcher and game clustering, and no material pitcher-RMSE worsening. '
        'That threshold is a planning convention. The observed improvement falls far short, and mapping-refit uncertainty includes deterioration. '
        'Sparse per-pitcher corrections, weak profile reliability, imperfect adjustment and a measurement break make a stronger claim inconclusive. '
        'Do not spend the week expanding specifications or building a paper around this result. Use the existing boundary-composition project, with a narrow descriptive question and explicit limits on novelty and mechanism.')
    add('Full-pipeline uncertainty remains incomplete: bootstrap intervals hold historical profiles, nuisance estimates, selected penalties and run rulers fixed; the mapping-refit check relaxes only mapping coefficients. '
        'Exploration games have been used in earlier project searches and are not pristine confirmation. These limits weaken a positive claim; they do not turn the negligible measured gain into a feasible final project.','small')
    add('Reproducibility and references','page')
    add(f'Only 2024-2025 historical records and the original 603 training/1,339 exploration games were used. All 483 reserved-game records remain excluded. '
        f'The independent verifier reconciles {verify["events_in_eligible_takes"]:,} eligible logged corrections with pitch/player identifiers; '
        f'{verify["events_outside_eligible_cache"]} additional authorized raw corrections fall outside the inherited tracked-regulation eligible cache. '
        f'All {verify["earlier_files_unchanged"]:,} earlier files covered by the preservation manifest retain their size/mtime and, for small text files, their hashes. '
        'The SQLite source is unchanged. No prior study results or protocols were edited.')
    add('The complete protocol, SQL ledgers and ID lists, actual schema, raw yearly field audit, nuisance calibration, shrinkage priors, game-level predictions, model coefficients, '
        'cluster intervals, historical comparisons and verification record are beside this brief in results/pitcher_abs_dependence_2026_11_29/. '
        'Code and fixed protocol are in analysis/pitcher_abs_dependence_2026_11_29/. RUN.txt gives regeneration commands. '
        'The report consumes saved results and never opens the database. The brief contains one figure and one model-comparison table; supporting audits are machine-readable CSV/JSON files.')
    for i,s in enumerate(sources,1):
        add(f'[{i}] {s["authors"]} ({s["year"]}). {s["title"]}. <link href="{s["url"]}" color="#087e8b">{s["url"]}</link>','ref')
    add('Local comparison: results/abs_boundary_exploratory/executive_summary.md and report.md. The earlier boundary study supports a replication/decomposition scope and explicitly rejects a new perceptual-mechanism claim.','small')

    # HTML mirrors all text and embeds the same single table and figure.
    chunks=['<!doctype html><html lang="en"><meta charset="utf-8"><title>Pitcher ABS dependence feasibility</title><style>body{font:16px/1.5 system-ui;max-width:1060px;margin:45px auto;color:#20303b;padding:0 20px}h1{font-size:30px}h2{margin-top:38px;color:#087e8b}.lead{font-size:19px;border-left:4px solid #ba5c28;padding-left:18px}.small{font-size:13px;color:#52616a}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:10px;border-bottom:1px solid #ddd}th{background:#e8f1f2}img{width:100%;height:auto}a{color:#087e8b}</style>']
    for kind,text in blocks:
        if kind=='table':chunks.append(table_df.to_html(index=False))
        elif kind=='figure':chunks.append('<img alt="Intervals around essentially zero predictive improvement" src="predictive_performance.png">')
        else:
            tag='h1' if kind=='title' else 'h2' if kind in ['h','page'] else 'p'
            text=text.replace('<link href=','<a href=').replace(' color="#087e8b"','').replace('</link>','</a>')
            chunks.append(f'<{tag} class="{kind}">{text}</{tag}>')
    chunks.append('</html>');(OUT/'feasibility_brief.html').write_text('\n'.join(chunks))

    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='title_custom',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=HexColor('#173845'),spaceAfter=10))
    styles.add(ParagraphStyle(name='subtitle_custom',fontName='Helvetica',fontSize=9,leading=12,textColor=HexColor('#52616a'),spaceAfter=14))
    styles.add(ParagraphStyle(name='body_custom',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=9))
    styles.add(ParagraphStyle(name='lead_custom',parent=styles['body_custom'],fontName='Helvetica-Bold',textColor=HexColor('#85411f'),fontSize=10.5,leading=14.5,spaceAfter=12))
    styles.add(ParagraphStyle(name='h_custom',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=HexColor('#087e8b'),spaceBefore=7,spaceAfter=7))
    styles.add(ParagraphStyle(name='small_custom',parent=styles['body_custom'],fontSize=8,leading=11,textColor=HexColor('#52616a'),spaceAfter=10))
    styles.add(ParagraphStyle(name='ref_custom',parent=styles['body_custom'],fontSize=9,leading=13,spaceAfter=10,wordWrap='CJK'))
    story=[]
    for kind,text in blocks:
        if kind=='page':story.extend([PageBreak(),Paragraph(text,styles['title_custom'])])
        elif kind=='figure':story.append(Image(str(OUT/'predictive_performance.png'),width=498,height=205))
        elif kind=='table':
            header=['Historical inputs','Log loss\nx1,000','Brier\nx1,000','Pitcher\nRMSE','Gain %, 95% pitcher CI']
            data=[[Paragraph(v.replace('\n','<br/>'),styles['small_custom']) for v in header]]
            for row in table:data.append([Paragraph(v,styles['small_custom']) for v in row])
            t=Table(data,colWidths=[112,67,65,59,195],repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#e8f1f2')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,HexColor('#087e8b')),('LINEBELOW',(0,1),(-1,-1),.3,HexColor('#d8dfe1')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),0)]))
            story.append(t);story.append(Spacer(1,8))
        else:story.append(Paragraph(text,styles[kind+'_custom'] if kind in ['title','subtitle','lead','h','small','ref'] else styles['body_custom']))
    pdf=OUT/'feasibility_brief.pdf'
    def footer(c,doc):
        c.setFont('Helvetica',8);c.setFillColor(HexColor('#52616a'));c.drawString(54,28,'STC 220 | Feasibility only | Reserved games excluded');c.drawRightString(558,28,str(doc.page))
    SimpleDocTemplate(str(pdf),pagesize=(612,792),rightMargin=57,leftMargin=57,topMargin=42,bottomMargin=43,title='Pitcher called-strike dependence: ABS feasibility',author='STC 220 analysis').build(story,onFirstPage=footer,onLaterPages=footer)
    write('report_manifest.json',dict(pdf_sha256=sha(pdf),html_sha256=sha(OUT/'feasibility_brief.html'),figure_sha256=sha(OUT/'predictive_performance.png'),
        performance_table_sha256=sha(OUT/'performance_table.csv'),analysis_results_not_modified=True))
    print('Wrote',pdf)

if __name__=='__main__':main()
