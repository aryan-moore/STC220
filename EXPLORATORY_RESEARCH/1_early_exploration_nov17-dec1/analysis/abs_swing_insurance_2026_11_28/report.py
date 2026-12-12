"""A focused feasibility report: one comparison table and one main figure.

This is not a draft paper. No additional models or source queries occur here.
"""
from pathlib import Path
import os,json,base64,html,re
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/abs_swing_insurance_2026_11_28'
FIG=OUT/'figures';FIG.mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR']=str(OUT/'.mplconfig')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

ORDER=['main_two_strikes','zero_strikes','one_strike','far_inside_two','far_outside_two']
LABELS={'main_two_strikes':'Two strikes, borderline','zero_strikes':'Zero strikes, borderline','one_strike':'One strike, borderline',
        'far_inside_two':'Two strikes, 3-5 in. inside','far_outside_two':'Two strikes, 3-5 in. outside'}
r=pd.read_csv(OUT/'adjusted_results.csv').set_index('comparison')
raw=pd.read_csv(OUT/'raw_comparison_table.csv')
ret=pd.read_csv(OUT/'overlap_retention.csv')
within=pd.read_csv(OUT/'within_unit_support.csv')
specificity=pd.read_csv(OUT/'count_specificity_contrasts.csv')
pitches=pd.read_pickle(OUT/'analysis_pitches.pkl.gz')

def figure():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,
        'figure.facecolor':'white','axes.edgecolor':'#9fb0b9','text.color':'#263e4b','axes.labelcolor':'#263e4b'})
    fig,ax=plt.subplots(figsize=(9.7,5.8),layout='constrained')
    ax.axvspan(-2,2,color='#edf2f4',zorder=0)
    for i,key in enumerate(ORDER):
        z=r.loc[key];color='#176d83' if i==0 else '#788b94'
        ax.errorbar(100*z.estimate,i,xerr=[[100*(z.estimate-z.ci_low)],[100*(z.ci_high-z.estimate)]],
            fmt='o',color=color,markersize=8 if i==0 else 6,capsize=4,elinewidth=1.7)
        ax.text(6.65,i,f'N zero = {int(z.exhausted_pitches):,}',va='center',ha='left',fontsize=9,color='#526a77')
    ax.axvline(0,color='#526a77',lw=.9,ls='--')
    ax.set(yticks=range(5),yticklabels=[LABELS[k] for k in ORDER],ylim=(4.65,-.65),xlim=(-7,9.3),
        xlabel='Zero minus available swing rate (percentage points)',
        title='Do hitters swing more when ABS challenges are exhausted?')
    ax.set_xticks([-6,-4,-2,0,2,4,6]);ax.tick_params(axis='y',length=0);ax.spines['left'].set_visible(False)
    ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    fig.supxlabel('Pointwise 95% game/hitter-clustered intervals. Shaded band: +/-2 pp practical scale.\nPositive differences are consistent with the insurance prediction.',
        fontsize=9,color='#526a77')
    for ext in ['png','svg','pdf']:fig.savefig(FIG/f'01_swing_inventory_specificity.{ext}',dpi=210,bbox_inches='tight')
    plt.close(fig)

styles=getSampleStyleSheet()
for name,size,leading,color in [('Body',9.6,12.6,'#263e4b'),('Small',8.3,10.7,'#4b6371'),('Caption',9.2,12.3,'#263e4b')]:
    styles.add(ParagraphStyle(name+'SI',fontName='Helvetica',fontSize=size,leading=leading,textColor=colors.HexColor(color),spaceAfter=8))
for name,size,leading in [('Title',22,26),('H1',15,19),('H2',11.5,15)]:
    styles.add(ParagraphStyle(name+'SI',fontName='Helvetica-Bold',fontSize=size,leading=leading,textColor=colors.HexColor('#143c50'),spaceBefore=4,spaceAfter=10))
styles.add(ParagraphStyle('CellSI',parent=styles['BodySI'],fontSize=8.2,leading=10.7,spaceAfter=0))
story=[];web=[]
def para(s,style='Body'):
    story.append(Paragraph(s,styles[style+'SI']))
    tag={'Title':'h1','H1':'h2','H2':'h3'}.get(style,'p');web.append(f'<{tag}>{s}</{tag}>')
def page():story.append(PageBreak());web.append('<hr>')
def table(rows):
    t=Table([[Paragraph(str(v),styles['CellSI']) for v in row] for row in rows],colWidths=[116,89,89,64,110],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eff2')),('BACKGROUND',(0,1),(-1,1),colors.HexColor('#f0f6f7')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#99b6c2')),
        ('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#dbe4e8')),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,8)])
    web.append('<table>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</table>')
def image(name,w,h):
    f=FIG/f'{name}.png';story.append(Image(str(f),width=w,height=h,kind='proportional'))
    b64=base64.b64encode(f.read_bytes()).decode();web.append(f'<img alt="{name}" src="data:image/png;base64,{b64}">')

SOURCES=[
('Christopher Merry. The Challenge Threshold: What Makes a Hitter Ask ABS? Methods appendix, 2026. Called-strike challenge opportunities; outcome definitions and decision timing.',
 'https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/'),
('Kichang Lee, Gyeongmin Han, Sungmin Lee and JeongGil Ko. When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review. arXiv:2609.25525v1, September 22, 2026. Sections 3 and 6.',
 'https://arxiv.org/html/2609.25525v1'),
('Jonathan Pipping-Gamon, Zach Sissman, Lila Dodson and Abraham J. Wyner. Challenge or Pass? A Dynamic Policy for MLB\'s Automated Ball-Strike System. arXiv:2610.39452v1, October 29, 2026. Sections 2-3 and 6.2.',
 'https://arxiv.org/html/2610.39452v1'),
('MLB. Guardians discuss approach to ABS Challenge System.',
 'https://www.mlb.com/news/guardians-discuss-approach-to-abs-challenge-system'),
('Baseball Savant. Statcast Search CSV Documentation. 2026 middle-of-plate location and ABS zone definitions. Accessed November 28, 2026.',
 'https://baseballsavant.mlb.com/csv-docs')]
def cite(n):return f'<a href="{SOURCES[n-1][1]}" color="#176d83">[{n}]</a>'

def main():
    main=r.loc['main_two_strikes']
    para('ABS Availability and Two Strike Swing Decisions','Title')
    para('STC 220 focused feasibility analysis | November 28, 2026 | No paper drafted','Small')
    para('<b>Recommendation: abandon this as the main paper with the current authorized data.</b> '
      'The question is practical and appears distinct from the closest located post-call studies. '
      'The decisive limitation is <b>precision on exhausted-inventory pitches</b>: the adjusted estimate '
      'is compatible with both no insurance response and a substantial one. Do not enlarge the band or '
      'change the specification merely to obtain a clearer result.')
    para('<b>Question:</b> Does an available ABS challenge let hitters take more borderline pitches with two '
      'strikes? The fixed comparison is <b>zero minus at least one remaining challenge</b> in swing probability. '
      'The insurance hypothesis predicts a positive difference: more swings without the option to challenge.')
    para('Sample and prespecified definition','H2')
    para('Only the original <b>603 training and 1,339 exploration games</b> were used. Their 573,061 pitch events '
      'were reconstructed before exclusions. There are <b>168,394 tracked, delivered regulation two-strike '
      'pitches</b>, including both swings and takes. The action/eligibility sample contains 168,280 of them. '
      'Borderline means within <b>1.0 inch on either side</b> of the reconstructed ABS decision boundary, '
      'using the validated rounded geometry and 1.45-inch ball radius. No band search was run.')
    para('The untrimmed two-strike borderline sample contains <b>18,812 pitches, 14,511 swings, 629 hitters '
      'and 1,941 games</b>. Inventory 0/1/2 contributes 1,341/5,121/12,350 pitches and '
      '1,063/3,934/9,514 swings. Zero inventory has 431 hitters in 538 games; available inventory has '
      '626 hitters in 1,940 games. Raw swing rates are 79.27% versus 76.97%.')
    para('Comparison table','H2')
    rows=[['Fixed comparison','Zero inventory<br/>swings / pitches','Available inventory<br/>swings / pitches','Hitters /<br/>games','Adjusted zero minus available<br/>pp [95% CI]']]
    publication=[]
    for key in ORDER:
        membership=pd.read_csv(OUT/(key+'_membership.csv.gz'))
        cells=[]
        for st in [1,0]:
            z=membership[membership.exhausted.eq(st)]
            cells.append(f'{int(z.swing.sum()):,} / {len(z):,}<br/>{100*z.swing.mean():.2f}%')
        z=r.loc[key]
        zero=membership[membership.exhausted.eq(1)];available=membership[membership.exhausted.eq(0)]
        publication.append({'comparison':LABELS[key],'zero_pitches':len(zero),'zero_swings':int(zero.swing.sum()),'zero_swing_rate':zero.swing.mean(),
            'available_pitches':len(available),'available_swings':int(available.swing.sum()),'available_swing_rate':available.swing.mean(),
            'hitters':int(z.hitters),'games':int(z.games),'adjusted_difference_pp':100*z.estimate,'ci_low_pp':100*z.ci_low,'ci_high_pp':100*z.ci_high})
        rows.append([LABELS[key],*cells,f'{int(z.hitters)} /<br/>{int(z.games):,}',f'<b>{100*z.estimate:+.2f}</b><br/>[{100*z.ci_low:+.2f}, {100*z.ci_high:+.2f}]'])
    table(rows)
    pd.DataFrame(publication).to_csv(OUT/'publication_comparison_table.csv',index=False)
    para('Table: each row uses its own fixed overlap population, so raw counts/rates and the adjusted estimate '
      'refer to that same retained sample. Borderline is +/-1 inch; farther regions are signed distance '
      '[-5,-3] inches inside and [3,5] outside. Intervals are pointwise and exploratory. Detailed counts '
      'by exact inventory, ball-strike count, inning and original split accompany the report as CSV files.','Small')

    page()
    para('Main figure and simple adjusted model','H1')
    image('01_swing_inventory_specificity',468,290)
    para('<b>Figure.</b> Adjusted swing-rate associations from the five comparisons fixed before estimation. '
      'Positive values mean more swings without a challenge, as predicted by the insurance hypothesis. '
      'The shaded range shows the prespecified 2-percentage-point practical scale, not an equivalence test. '
      'Each comparison has a different supported population.','Caption')
    para('What the main result establishes','H2')
    para('For two-strike borderline pitches, the estimate is <b>+1.88 percentage points '
      '(95% CI -1.44 to +5.21)</b>. The interval half-width is 3.33 points, compared with the practical '
      'yardstick of 2 points, or one swing per 50 opportunities. The rough 80%-power detectable difference '
      'is 4.74 points. These data cannot distinguish a modest useful insurance response from zero; '
      'they do not establish that there is no response.')
    para('One ordinary linear probability regression was used per fixed count/region comparison. It includes '
      'additive hitter, pitcher and batting-team effects; exact balls count and inning; score and the 24 '
      'base/out states; pitch type, velocity and velocity squared; handedness; opposing inventory; month; '
      'signed boundary distance and its square; boundary sector and sector-by-distance slopes; horizontal '
      'and normalized vertical location and their squares; and pitch movement. Missing numeric values use '
      'fixed imputations and indicators. No outcome-based feature selection was used.')
    para('Confidence intervals use two-way game/hitter clustered influence covariance, with a conservative '
      'nuisance-degrees-of-freedom correction. Game-only and team-only standard errors are saved. The primary '
      'fit pools all authorized games for precision and remains exploratory. The identical exploration-only '
      'diagnostic is <b>+4.83 points [-1.08, +10.73]</b>; it is a subset, not an independent replication.')
    para('The simple model is a probability-scale projection, not a valid individual forecast: 843 of 5,244 '
      'primary fitted values (16.1%) fall outside [0,1] beyond numerical tolerance. This adds a modeling qualification; it was not '
      'used to justify switching to a more favorable model.','Small')

    page()
    para('Overlap and specificity checks','H1')
    para('Comparable contexts exist mainly late in games','H2')
    para('Before fitting, each exact inning x balls x boundary-sector x inside/outside cell had to contain '
      'at least five pitches from three games in each binary inventory state. The retained hitters also '
      'had to appear in both states. The two requirements were iterated to a fixed point using support '
      'alone. The main fit retains <b>1,023/1,341 exhausted pitches (76.3%)</b> and '
      '<b>4,221/17,471 available pitches (24.2%)</b>, across 392 hitters and 1,781 games. '
      'The exhausted observations span 504 games.')
    para('The supported main population covers innings <b>4-9</b>; no early-inning cells survive. '
      '<b>90.4%</b> of retained exhausted exposure occurs in innings 7-9. This estimates a predominantly '
      'late-game association, not a balanced early-versus-late comparison. The large available-inventory '
      'sample cannot substitute for missing exhausted exposure in early innings.')
    para('In the full untrimmed main sample, 428 hitters have at least one pitch in each state, but only '
      '95 have at least five in each. There are 804 hitter-by-inning cells with both states; only '
      '<b>four</b> have at least five pitches per state. In innings 7-9, only three such cells meet that '
      'denser threshold. Thus additive hitter/inning adjustment has support, while tightly matched '
      'within-hitter-and-inning estimates would be sparse.')
    para('Within a hitter-game, 259 groups contain both states, but none has five pitches in each. '
      'Only <b>27 team-game-inning groups</b> contain any borderline two-strike pitches in both states '
      '(18 in innings 7-9). This is a support diagnostic, not a requirement that an associational study '
      'must identify a within-half-inning causal effect.')
    para('Useful specificity checks, not causal placebos','H2')
    para('The zero- and one-strike borderline associations are -0.99 points [-3.61, +1.63] and '
      '-2.92 [-6.05, +0.22]. The two-strike estimates farther inside and outside are -1.03 '
      '[-3.41, +1.34] and -0.52 [-4.23, +3.18]. None supplies a precise broad insurance pattern.')
    para('Using shared game/hitter covariance, the two-strike minus zero-strike contrast is '
      '<b>+2.87 points [-1.22, +6.97]</b>; two strikes minus one strike is '
      '<b>+4.80 [+0.29, +9.32]</b>. The latter is an interesting exploratory contrast, but it was '
      'one of several prespecified checks and is not substituted for the uncertain primary estimate. '
      'These are pointwise intervals without a familywise adjustment.')
    para('Inventory may influence earlier-count choices too, and count/region changes produce different '
      'hitter and pitch populations. These comparisons test whether the descriptive pattern is concentrated '
      'where the hypothesis predicts; they are not placebo tests or causal difference-in-differences.')

    page()
    para('Literature judgment and project decision','H1')
    para('What is and is not already tested','H2')
    para(f'<b>Merry</b> studies whether hitters challenge called strikes, including two-strike context. '
      f'Its outcome follows a take and a call. {cite(1)} <b>Lee et al.</b> restrict their main data to '
      f'called balls/strikes and model umpire calls and subsequent challenge requests. {cite(2)} '
      'Neither is a direct availability-versus-exhaustion swing test using both swings and takes.')
    para(f'<b>Challenge or Pass?</b> values challenges along recorded called-pitch sequences; it holds '
      f'those opportunities fixed rather than estimating pre-call swing responses. {cite(3)} '
      'High two-strike challenge frequency, post-call restraint, challenge success and pre-call swing '
      'probability are different outcomes.')
    para(f'Vogt anticipated swing-decision benefits; that commentary is not an empirical availability test. {cite(4)}')
    para('Targeted searches did not locate the specific empirical test in the reviewed public sources. '
      'This is a qualified novelty assessment, not a universal priority claim. Earlier local work '
      '(analysis/compare_research_directions.py) already compared swings across inventory states over '
      'all counts. The present contribution would be two-strike specificity with richer participant '
      'and location adjustment; the general swing/inventory idea is not new within this project.')
    para('Interpretation and decisive feasibility limit','H2')
    para('Exhaustion depends on earlier challenges, calls, players and game progression. Conditioning '
      'on received pitch location/type describes swing behavior among the pitches received; those pitches '
      'may themselves respond to inventory. The models do not observe private confidence, defensive swing '
      'intent, coaching permission to challenge, or every technical outage. Remaining bank inventory '
      'therefore measures an option permitted by the rules, not necessarily a hitter\'s perceived usable insurance.')
    para('<b>Decision: abandon this as the main STC 220 paper with the current sample.</b> Novelty and '
      'baseball usefulness are reasonable, and the data can support a transparent exploratory estimate. '
      'The decisive weakness is that the main interval is too wide to resolve the prespecified useful '
      '2-point difference, despite pooling all authorized games. Sparse local overlap and the unbounded '
      'simple projection add limitations. A positive point estimate or one favorable specificity contrast '
      'does not fix that. Preserve the feasibility work and stop; no additional band or specification '
      'search was run, and no full paper was drafted.')
    para('Sources and verification','H2')
    for i,(title,url) in enumerate(SOURCES,1):para(f'<a href="{url}" color="#176d83">[{i}] {html.escape(title)}</a>','Small')
    para('Source methods were reviewed for novelty; public full-season performance numbers were not used '
      'for specification selection. SQLite was read-only and every raw query whitelisted the 1,942 allowed '
      'IDs. All 483 protected game records were excluded. Independent checks reproduced inventory, '
      'geometry, swing/take denominators and overlap, and preserved all 1,320 earlier file fingerprints.','Small')

    target=ROOT/'reports/pdf/abs_swing_insurance_feasibility_2026_11_28.pdf';target.parent.mkdir(exist_ok=True,parents=True)
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#c5d5dd'));c.line(54,42,558,42)
        c.setFillColor(colors.HexColor('#647d8b'));c.setFont('Helvetica',8)
        c.drawString(54,29,'STC 220 | Swing decision feasibility | Protected ABS games excluded')
        c.drawRightString(558,29,str(doc.page))
    doc=SimpleDocTemplate(str(target),pagesize=letter,leftMargin=72,rightMargin=72,topMargin=48,bottomMargin=57,
        title='ABS Availability and Two Strike Swing Decisions',author='Aryan Moore')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    css='body{font:17px/1.55 Georgia,serif;color:#263e4b;max-width:1000px;margin:40px auto;padding:0 25px}h1,h2,h3{font-family:Arial,sans-serif;color:#143c50;line-height:1.25}h1{font-size:36px}h2{font-size:27px;margin-top:34px}h3{font-size:21px}table{border-collapse:collapse;width:100%;font:15px/1.45 Arial,sans-serif;margin:20px 0}td{padding:9px;border-bottom:1px solid #dae4e8;vertical-align:top}tr:first-child{background:#e5eff2;font-weight:bold}a{color:#176d83}img{width:100%;height:auto}hr{border:0;border-top:1px solid #c5d5dd;margin:40px 0}'
    body=re.sub(r' color="#[0-9a-fA-F]+"','', ''.join(web))
    (OUT/'feasibility_report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>ABS Swing Insurance Feasibility</title><style>'+css+'</style><body>'+body+'</body></html>')
    txt=re.sub(r'<img[^>]+>','[Main figure provided separately]',body)
    for tag in ['p','h1','h2','h3','tr']:txt=txt.replace(f'</{tag}>',f'</{tag}>\n\n')
    txt=txt.replace('</td>','</td> | ')
    (OUT/'feasibility_report.txt').write_text(html.unescape(re.sub('<[^>]+>','',txt)))
    (OUT/'sources.json').write_text(json.dumps([{'reference':t,'url':u} for t,u in SOURCES],indent=2)+'\n')
    print(target)

if __name__=='__main__':figure();main()
