"""Two figures and a focused feasibility memo, from new saved artifacts only."""
from pathlib import Path
import os,json,html,base64,re
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/early_abs_coordination_2026_11_28'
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
from analyze import interval

co=pd.read_pickle(OUT/'early_first_loss_team_games.pkl.gz')
counts=pd.read_csv(OUT/'cohort_counts.csv')
rates=pd.read_csv(OUT/'B_attempt_rates.csv')
allocation=pd.read_csv(OUT/'A_next_challenge_allocation.csv',keep_default_na=False)
adj=pd.read_csv(OUT/'B_adjusted_role_associations.csv')
combined=pd.read_csv(OUT/'B_combined_adjusted_associations.csv')
inter=pd.read_csv(OUT/'B_role_interaction.csv')
inter_all=pd.read_csv(OUT/'B_combined_role_interaction.csv')
late=pd.read_csv(OUT/'C_late_uncorrected.csv')
cfit=pd.read_csv(OUT/'C_adjusted_count_associations.csv')
ct=pd.read_pickle(OUT/'C_team_game_counts.pkl.gz')
retention=pd.read_csv(OUT/'support_information_retention.csv')
geom=json.loads((OUT/'geometry_audit.json').read_text())

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
    'figure.facecolor':'white','axes.labelcolor':'#263e4b','text.color':'#263e4b','axes.titleweight':'bold',
    'axes.edgecolor':'#9aadb6','xtick.color':'#526671','ytick.color':'#526671'})

def savefig(fig,name):
    for ext in ['png','pdf','svg']:fig.savefig(FIG/f'{name}.{ext}',dpi=210,bbox_inches='tight')
    plt.close(fig)

def make_figures():
    a=allocation[allocation.split.eq('exploration')&allocation.grouping.eq('batter_vs_defense')]
    fig,ax=plt.subplots(figsize=(8.5,5),layout='constrained')
    left=np.zeros(2)
    for role,color in [('Batter','#176d83'),('Catcher','#529888'),('Pitcher','#c18a4b'),('None','#d5dde0')]:
        z=a[a.next_role.eq(role)].set_index('first_loss_role').loc[['Batter','Defense']]
        values=100*z.rate.to_numpy()
        ax.barh([0,1],values,left=left,height=.5,color=color,label='No later challenge' if role=='None' else role,edgecolor='white')
        for j,v in enumerate(values):
            if v>=6:ax.text(left[j]+v/2,j,f'{v:.1f}%',ha='center',va='center',color='white' if role in ['Batter','Catcher'] else '#263e4b',fontsize=12)
        left+=values
    ax.set(yticks=[0,1],yticklabels=['First loss: batter\n304 team-games','First loss: defense\n306 team-games'],
        xlim=(0,100),xlabel='Share of early-first-loss team-games (%)',title='Who makes the next regulation challenge?')
    ax.invert_yaxis();ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
    ax.legend(loc='upper center',bbox_to_anchor=(.48,-.17),ncol=4,frameon=False,fontsize=9)
    savefig(fig,'01_subsequent_challenge_allocation')

    data=ct[ct.split.eq('exploration')]
    fig,axes=plt.subplots(1,2,figsize=(10,5),sharey=True,layout='constrained')
    for ax,role,title in zip(axes,['Batter','Defense'],['Batting calls','Defensive calls']):
        values=[];low=[];high=[]
        for group in ['Batter','Defense']:
            f=data[data.loss_group.eq(group)]
            total=f[f'{role}_inv1']+f[f'{role}_inv0']
            m=total.mean();ci=interval(m,(total.to_numpy()-m)/len(f),f)
            values.append([f[f'{role}_inv1'].mean(),f[f'{role}_inv0'].mean()])
            low.append(m-ci['ci_low']);high.append(ci['ci_high']-m)
        v=np.asarray(values)
        ax.bar([0,1],v[:,0],width=.56,color='#176d83',label='One challenge available')
        ax.bar([0,1],v[:,1],bottom=v[:,0],width=.56,color='#c18a4b',label='No challenges remaining')
        ax.errorbar([.33,1.33],v.sum(axis=1),yerr=[low,high],fmt='none',color='#263e4b',capsize=4,lw=1)
        for j in range(2):
            ax.text(j,v[j,0]/2,f'{v[j,0]:.2f}',ha='center',va='center',color='white',fontsize=11)
            ax.text(j,v[j,0]+v[j,1]/2,f'{v[j,1]:.2f}',ha='center',va='center',color='white',fontsize=11)
        ax.set(xticks=[0,1],xticklabels=['Batter first loss\nn = 304','Defense first loss\nn = 306'],title=title,ylim=(0,.85),xlim=(-.5,1.55))
        ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    axes[0].set_ylabel('Estimated uncorrected calls per original team-game')
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=2,frameon=False)
    fig.suptitle('Innings 7-9: missed calls with and without inventory',fontsize=15,fontweight='bold')
    savefig(fig,'02_late_estimated_missed_opportunities')

styles=getSampleStyleSheet()
for name,size,lead,color in [('Body',9.5,12.3,'#263e4b'),('Small',8.3,10.6,'#455d6b'),('Caption',9.2,12.4,'#263e4b')]:
    styles.add(ParagraphStyle(name+'ABS',fontName='Helvetica',fontSize=size,leading=lead,textColor=colors.HexColor(color),spaceAfter=7))
for name,size,lead in [('Title',22,26),('H1',15,19),('H2',11.5,15)]:
    styles.add(ParagraphStyle(name+'ABS',fontName='Helvetica-Bold',fontSize=size,leading=lead,textColor=colors.HexColor('#143c50'),spaceBefore=5,spaceAfter=9))
styles.add(ParagraphStyle('CellABS',parent=styles['BodyABS'],fontSize=8.3,leading=10.6,spaceAfter=0))
story=[];web=[]
def p(s,style='Body'):
    story.append(Paragraph(s,styles[style+'ABS']))
    tag={'Title':'h1','H1':'h2','H2':'h3'}.get(style,'p');web.append(f'<{tag}>{s}</{tag}>')
def page():story.append(PageBreak());web.append('<hr>')
def table(rows,widths):
    t=Table([[Paragraph(str(v),styles['CellABS']) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eff2')),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#9dbac4')),('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#dae4e8')),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,7)])
    web.append('<table>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</table>')
def figure(name,w,h):
    story.append(Image(str(FIG/f'{name}.png'),width=w,height=h,kind='proportional'))
    b=base64.b64encode((FIG/f'{name}.png').read_bytes()).decode();web.append(f'<img alt="{name}" src="data:image/png;base64,{b}">')
def effect(row,scale=100):return f'{scale*row.estimate:+.2f} [{scale*row.ci_low:+.2f}, {scale*row.ci_high:+.2f}]'

SOURCES=[
('Challenge or Pass? A Dynamic Policy for MLB\'s Automated Ball-Strike System. Jonathan Pipping-Gamon, Zach Sissman, Lila Dodson and Abraham J. Wyner. October 29, 2026, arXiv preprint. Sections 3.4 and 6; Appendices A.4-A.5.', 'https://arxiv.org/html/2610.39452v1'),
('Spending a Scarce Option Under Perceptual Noise: Optimal Challenge Policy for Major League Baseball\'s Automated Ball-Strike System. Poshak Pathak. October 21, 2026, alphaXiv preprint. Sections 4-6 and 14.','https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf'),
('Baseball Savant. ABS Metrics Documentation. Challenge Opportunity, Reasonable Pitch and Confidence Level definitions. Accessed November 28, 2026.','https://baseballsavant.mlb.com/abs-metrics-documentation'),
('Christopher Merry. One in Five: Inside the ABS Recognition Gap. Pascal Institute, September 11, 2026. Especially From Recognition to Decision Quality.','https://www.pascalinitiative.com/insights/one-in-five-inside-the-abs-recognition-gap/'),
('Baseball Savant. Statcast Search CSV Documentation. 2026 middle-of-plate coordinates and ABS zone bounds. Accessed November 28, 2026.','https://baseballsavant.mlb.com/csv-docs')]
def cite(n):return f'<a href="{SOURCES[n-1][1]}" color="#176d83">[{n}]</a>'

def report():
    p('Early ABS Losses and Subsequent Team Behavior','Title')
    p('STC 220 feasibility analysis | Aryan Moore | November 28, 2026','Small')
    p('<b>Recommendation: abandon this precise question as the main paper due soon.</b> The history-specific '
      'comparison appears distinct from the closest located research, and the pooled batter-versus-defense sample '
      'is large enough to describe. However, the adjusted comparison has weak support on the estimated incorrect '
      'calls that make the coordination question useful. Pitcher-initiated first losses are especially sparse. '
      'The data do not justify a confident account of how teams allocate their remaining challenge based on who lost the first one.')
    p('This judgment is not based simply on whether an interval excludes zero. There is a small positive defensive '
      'attempt-rate association, which is reported below. The obstacles are the mismatch between the broad question '
      'and the supported comparison, uncertain allocation and late-call contrasts, and the additional validation '
      'needed for a defensible short paper.')
    p('Originality assessment','H2')
    p('<b>Challenge or Pass?</b> models future offense/defense opportunities and current role, inventory, '
      f'context and participant/team composition. {cite(1)} <b>Pathak</b> models noisy perception and an optimal '
      f'policy, including shared-versus-separate pools. {cite(2)} Neither reviewed model conditions on who '
      'initiated an earlier first failure. The potential contribution is observed history-dependent allocation '
      'beyond current inventory, rather than a new shared-resource concept or optimal policy.')
    p('<b>Savant</b> already defines legal, reasonable and expected challenge opportunities and value. '
      f'{cite(3)} <b>Merry</b> already studies unchallenged estimated errors and errors after exhaustion, while '
      f'distinguishing decision quality from success. {cite(4)} Outcome C would add conditioning on the early '
      'initiating role; neither missed errors nor exhaustion is itself a new research population.')
    p('The reviewed policy equations condition on the current state, not on a batter/catcher/pitcher indicator '
      'for an earlier first failure. I did not locate the exact empirical comparison in these sources or targeted '
      'searches. This is a modest potential extension, not a first-publication guarantee. Source methods were '
      'reviewed for novelty; their full-season numerical outcomes were not used for model selection.','Small')
    p('Actual sample before modeling','H2')
    t=counts[counts.split.eq('combined')].set_index('first_loss_role')
    table([['First-loss initiator','Team-games','Distinct games','Initiating players','Supported later calls'],*[
      [r,int(t.loc[r,'team_games']),int(t.loc[r,'games']),int(t.loc[r,'initiating_players']),f'{int(t.loc[r,"supported_later_opportunities"]):,}'] for r in ['Batter','Catcher','Pitcher']]],
      [114,65,80,84,105])
    p('Total: <b>872 team-games in 753 games</b>; 262 team-games in training and 610 in exploration. '
      'All 30 teams appear. There are 42,283 later inventory-supported opportunities and 987 attempts. '
      'Game counts by initiator overlap because both teams in a game can enter the cohort. The 21 pitcher-loss '
      'team-games are inadequate for a separate adjusted pitcher contrast; pitcher and catcher losses are pooled as defense.')
    p('Distinct subsequent batter/catcher/pitcher participants: 561/95/583 after batter losses; '
      '569/91/592 after catcher losses; 143/19/77 after pitcher losses. These counts cover later adverse '
      'calls with and without inventory; players can appear in several categories.','Small')
    p('<b>Protection:</b> only the original 603 training and 1,339 exploration IDs were queried. SQLite was read-only; '
      'every raw query explicitly whitelisted those games. The 483 protected IDs were used only to check exclusion. '
      'All earlier work remains unchanged.','Small')

    page()
    p('Subsequent allocation and attempt rates','H1')
    p('A Which role makes the next challenge','H2')
    a=allocation[allocation.split.eq('exploration')&allocation.grouping.eq('batter_vs_defense')]
    table([['First loss','Team-games','Next batter','Next catcher','Next pitcher','No next challenge'],*[
      [group,304 if group=='Batter' else 306,*[f'{100*a[(a.first_loss_role.eq(group))&a.next_role.eq(role)].rate.iloc[0]:.1f}%' for role in ['Batter','Catcher','Pitcher','None']]] for group in ['Batter','Defense']]],
      [67,64,75,78,73,91])
    p('The next-batter share is 7.0 percentage points lower after a batter loss in exploration, '
      'with a two-way clustered 95% interval of <b>-14.0 to +0.1 points</b>. In the disjoint training cohort '
      'the difference is essentially zero; across all authorized games it is -4.9 points [-10.2, +0.4]. '
      'These summaries include teams with no subsequent challenge. They do not equal an attempt-rate comparison: '
      'the sequence, number and quality of batting and defensive opportunities differ.')
    p('B Attempts per inventory-supported opportunity','H2')
    z=rates[rates.split.eq('combined')&rates.grouping.eq('three_roles')]
    def cell(first,next_role):
        x=z[z.first_loss_role.eq(first)&z.subsequent_role.eq(next_role)].iloc[0]
        return f'{int(x.events)} / {int(x.n):,}<br/><b>{100*x.rate:.2f}%</b>'
    table([['First-loss role','Later batter attempts','Later catcher attempts','Later pitcher attempts'],*[
      [r,*[cell(r,c) for c in ['Batter','Catcher','Pitcher']]] for r in ['Batter','Catcher','Pitcher']]],
      [103,115,115,115])
    p('All authorized games, with exactly one challenge available before the pitch. Batting opportunities are '
      'initially adverse called strikes; defensive opportunities are initially adverse called balls. Catcher '
      'and pitcher rates use <b>the same defensive denominator</b>, partitioning who initiated the attempt. '
      'They are not two independent opportunity populations. Zero pitcher attempts after pitcher losses is '
      'a sparse-cell observation, not a skill or policy estimate.','Small')
    p('Adjusted comparisons','H2')
    b=adj[adj.term.eq('early_batter')].set_index('subsequent_role')
    c=combined[combined.term.eq('early_batter')].set_index('subsequent_role')
    table([['Association, batter first loss minus defense first loss','Exploration estimate [95% CI], pp','All authorized estimate [95% CI], pp'],
      ['Subsequent batter attempt probability',effect(b.loc['Batter']),effect(c.loc['Batter'])],
      ['Subsequent defensive attempt probability',effect(b.loc['Defense']),effect(c.loc['Defense'])],
      ['Batter association minus defensive association',effect(inter[inter['sample'].eq('one_remaining')].iloc[0]),effect(inter_all.iloc[0])]],
      [190,129,129])
    p('The main prespecified comparison uses exploration games. The identical all-authorized fit is a later '
      'precision check, not independent confirmation. A small positive defensive association is present in '
      'the combined sample (+0.38 points); the broader cross-role contrast remains uncertain. The rough '
      '80%-power detectable contrast is 1.23 points in exploration and 0.93 points in the combined sample, '
      'conditional on the fixed specification. These are not prospective power guarantees.')

    page()
    p('Later estimated missed opportunities','H1')
    p('C Uncorrected estimated errors in innings 7-9','H2')
    p('Count unchallenged initially adverse calls whose reconstructed wrong-call margin exceeds '
      '<b>0.5 inch</b>. This fixed buffer reduces sensitivity to boundary rounding. Unchallenged classifications '
      'are estimates, not official ABS rulings. Upheld reviews are not counted as known missed errors; '
      'overturned reviews are corrected and excluded. Nominal zero-buffer counts are retained separately.')
    l=late[late.split.eq('exploration')]
    def latecell(group,role,inv):
        r=l[l.first_loss_group.eq(group)&l.subsequent_role.eq(role)&l.inventory.eq(inv)].iloc[0]
        return f'<b>{int(r.estimated_uncorrected)}</b> / {int(r.n):,}<br/>{100*r.rate:.2f} per 100 tracked calls'
    table([['Late role and inventory','After batter loss<br/>304 team-games','After defensive loss<br/>306 team-games'],*[
      [role+('<br/>One available' if inv else '<br/>Exhausted'),latecell('Batter',role,inv),latecell('Defense',role,inv)]
      for role in ['Batter','Defense'] for inv in [1,0]]],[156,146,146])
    p('Numerators are estimated uncorrected calls; denominators are geometry-complete adverse called pitches '
      'in that row. With zero inventory, these are <b>unavailable potential opportunities</b>, not legal challenge '
      'opportunities. Every original cohort team-game remains in per-game count summaries, including zeros. '
      f'There are {int(l.geometry_missing.sum())} late calls with missing geometry in exploration; they are '
      'excluded from rate denominators and cannot contribute an estimated-error count.','Small')
    p('Exploration contains <b>560 buffered estimated uncorrected late calls</b>: 274 after batter losses '
      'and 286 after defensive losses. That is 0.90 versus 0.93 per original cohort team-game. These raw '
      'means reflect different exposure paths and inventory histories.')
    cf=cfit[cfit.term.eq('early_batter')].set_index('outcome')
    table([['Adjusted late-count association','Batter-first minus defense-first<br/>calls per team-game [95% CI]'],*[
      [lab,effect(cf.loc[key],1)] for key,lab in [('Batter_inv1','Batting, one available'),('Defense_inv1','Defense, one available'),
          ('Batter_inv0','Batting, exhausted'),('Defense_inv0','Defense, exhausted'),('total_uncorrected','Total late estimated uncorrected calls')]]],
      [245,203])
    p('The adjusted total association is <b>+0.067 calls per team-game [-0.099, +0.234]</b>. '
      'The same fixed-cohort model adjusts first-loss timing and pre-loss count, score, base/out state, '
      'home status, month, prior attempts, geometry and team composition. It does not condition the total '
      'on later inventory survival or adjust away the realized later exposure path.')
    p('Timing is also uncertain: first loss in inning 2 versus inning 1 is associated with -0.13 late calls '
      '[-0.40, +0.14]; inning 3 versus inning 1 is -0.06 [-0.32, +0.20]. No claim follows that an early '
      'failed challenge caused these errors, was a bad decision, or that every missed call would have been challenged.')

    page()
    p('Figure 1 Subsequent challenge allocation','H1')
    figure('01_subsequent_challenge_allocation',468,300)
    p('<b>Figure 1.</b> The role initiating the next regulation challenge after a team\'s first failed challenge '
      'in innings 1-3. Exploration only; all 610 cohort team-games are included, including those with no later '
      'challenge. Successful next challenges retain the inventory; this figure concerns the first next attempt '
      'rather than who ultimately exhausts the bank.','Caption')
    p('Only 7 of 237 next attempts after batter losses and 9 of 233 after defensive losses occurred in the '
      'same half-inning as the first failure. The adjustment includes a same-half indicator, but this diagnostic '
      'does not by itself equalize later opportunity order or quality. The raw next-role distribution should '
      'not be interpreted as deliberate compensation by teammates.','Caption')
    p('The opportunity-based comparison is much less dramatic. In exploration, subsequent batter attempt '
      'rates were <b>163/4,412 = 3.69%</b> after batter losses and <b>173/4,673 = 3.70%</b> after defensive '
      'losses. Defensive rates were 184/9,905 = 1.86% and 167/10,648 = 1.57%. Different batting and defensive '
      'denominator frequencies make total challenge counts an inadequate selectivity measure.','Caption')
    p('Model and uncertainty','H2')
    p('Separate linear probability projections compare first-loss groups within each subsequent role. '
      'They adjust inning, a fixed piecewise-linear ABS-margin function and boundary sector, count, score, '
      'the 24 base/out states, opposing inventory, month, pitch family/speed, handedness, first-loss context '
      'and prior challenge attempts. Additive fixed effects account for focal team, batter/catcher actor '
      'and pitcher composition. The primary coefficient is a descriptive adjusted risk difference.','Caption')
    p('Confidence intervals use two-way clustering by game and focal team, including covariance between '
      'the two role coefficients, and a t reference with 29 degrees of freedom. This accounts for repeated '
      'opportunities within games and teams; player effects address composition, not all possible residual '
      'dependence after trades. The fixed effects were computed by an exact projection and independently checked.','Caption')

    page()
    p('Figure 2 Late estimated missed calls','H1')
    figure('02_late_estimated_missed_opportunities',468,300)
    p('<b>Figure 2.</b> Average buffered estimated uncorrected calls in innings 7-9 per <b>original</b> early-first-loss '
      'team-game, including team-games with no such calls. Segments separate one challenge available from complete '
      'exhaustion at the pitch. Bars are descriptive observed burdens; whiskers are two-way game/team 95% intervals '
      'for each total. The original cohort denominator avoids retaining only teams that still had inventory late.','Caption')
    p('A late call with a challenge available and a late call after exhaustion are different situations. '
      'Neither establishes that a team would have challenged the call under another earlier decision. The '
      'breakdown is not an estimate of the cost of the early failure, and success on that earlier challenge '
      'is not a measure of whether the decision to challenge was good.','Caption')
    p('Selection check with a fixed follow-up window','H2')
    p('The primary selectivity risk set ends when the second failure exhausts inventory. Thus, later one-bank '
      'opportunities select teams that have not yet lost again. As a diagnostic, the first 20 subsequent adverse '
      'called pitches per team were kept even after exhaustion, with attempt = 0 when unavailable.')
    p('In exploration, this fixed window contains 3,657 batting calls and only <b>96 batter attempts</b>, below '
      'the predeclared 100-event gate for the full adjusted model. Its raw batter-rate difference is '
      '-0.33 points [-1.16, +0.50]; the raw defensive-rate difference is +0.50 [+0.08, +0.93]. '
      'The positive defensive association is therefore not confined to the primary one-bank risk set, '
      'but these are unadjusted, differently targeted comparisons. This diagnostic does not remove endogeneity.')
    p('The one-bank coefficient cannot be read as a behavioral change caused by the first loss. Initial '
      'challenge willingness, call quality, player and team preferences, game progression and subsequent '
      'successes/failures all influence which observations remain in that risk set.')

    page()
    p('Why this should not become the main paper','H1')
    p('<b>The key problem is support on informative calls.</b> The prespecified overlap cells combine current '
      'inning, boundary sector and a coarse oriented-margin bin. Each first-loss group must have at least ten '
      'opportunities and five games in a retained cell. In exploration, the rule keeps 84% of batting pitches '
      'and 93% of defensive pitches, but only <b>44% and 33% of attempts</b>, and <b>13% and 15% of buffered '
      'estimated incorrect calls</b>. Large pitch counts therefore overstate the information available for '
      'a comparable meaningful-opportunity analysis.')
    p('Using all authorized games improves retention, but keeps only 56% of batting attempts, 47% of defensive '
      'attempts, and about 24% of buffered estimated errors in each role. The adjusted estimate consequently '
      'describes a narrower population dominated by correct calls. It cannot be generalized to all later '
      'challenge allocation or all estimated errors without extrapolation.')
    p('<b>The simple adjustment also has limits.</b> Linear probability models give interpretable probability-scale '
      'associations, but 46% of batting and 54% of defensive exploration fitted values fall outside [0,1], '
      'mostly reflecting rare outcomes and many fixed effects. These projections are not valid individual '
      'probability forecasts. A reliable bounded, partially pooled analysis and a defensible broader support '
      'target would require more development than this feasibility exercise.')
    p('<b>Measurement and interpretation remain qualified.</b> The reconstruction recovered every authorized '
      'inventory without quarantined games. Geometry agreed with all 987 reviewed follow-up calls, but those '
      'are selected reviewed pitches, not validation labels for every unchallenged call. Public data do not '
      'fully identify technical outages or position-player pitching, so denominators are inventory-supported '
      f'proxies rather than perfectly verified legal opportunities. {cite(3)} {cite(5)}')
    p('<b>Final judgment.</b> The precise history-conditioned question is original enough to motivate a feasibility '
      'study. It has not produced a simple, well-supported whole-population coordination result. The smaller '
      'defensive association should be reported, not promoted into a psychological or causal story. Given '
      'the deadline, <b>abandon this as the main STC 220 paper</b> and preserve these results as a documented '
      'feasibility analysis. Do not use the protected games to decide whether to revive it.')
    p('Sources and reproducibility','H2')
    for i,(title,url) in enumerate(SOURCES,1):p(f'<a href="{url}" color="#176d83">[{i}] {html.escape(title)}</a>','Small')
    p('New code: analysis/early_abs_coordination_2026_11_28/. New tables, cohort samples, query ledgers and '
      'verification: results/early_abs_coordination_2026_11_28/. Run prepare.py, analyze.py, '
      'check_full_sample.py, verify.py, then report.py with the existing analysis/.venv Python. '
      'The original primary results and the labeled full-sample addendum are both retained.','Small')

    output=ROOT/'reports/pdf/early_abs_coordination_feasibility_2026_11_28.pdf';output.parent.mkdir(exist_ok=True,parents=True)
    def footer(c,doc):
        c.setStrokeColor(colors.HexColor('#c5d5dd'));c.line(54,42,558,42)
        c.setFillColor(colors.HexColor('#647d8b'));c.setFont('Helvetica',8)
        c.drawString(54,29,'STC 220 | Exploratory feasibility | 483 protected ABS games excluded')
        c.drawRightString(558,29,str(doc.page))
    doc=SimpleDocTemplate(str(output),pagesize=letter,leftMargin=72,rightMargin=72,topMargin=47,bottomMargin=57,
        title='Early ABS Losses and Subsequent Team Behavior',author='Aryan Moore')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    css='body{font:17px/1.55 Georgia,serif;color:#263e4b;max-width:1000px;margin:40px auto;padding:0 25px}h1,h2,h3{font-family:Arial,sans-serif;color:#143c50;line-height:1.25}h1{font-size:36px}h2{font-size:27px;margin-top:34px}h3{font-size:21px}table{border-collapse:collapse;width:100%;font:15px/1.45 Arial,sans-serif;margin:20px 0}td{padding:9px;border-bottom:1px solid #dae4e8;vertical-align:top}tr:first-child{background:#e5eff2;font-weight:bold}a{color:#176d83}img{width:100%;height:auto}hr{border:0;border-top:1px solid #c5d5dd;margin:40px 0}'
    body=re.sub(r' color="#[0-9a-fA-F]+"','', ''.join(web))
    (OUT/'feasibility_report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Early ABS Losses and Subsequent Team Behavior</title><style>'+css+'</style><body>'+body+'</body></html>')
    text=re.sub(r'<img[^>]+>','[Figure provided separately]',body)
    for tag in ['p','h1','h2','h3','tr']:text=text.replace(f'</{tag}>',f'</{tag}>\n\n')
    text=text.replace('</td>','</td> | ')
    (OUT/'feasibility_report.txt').write_text(html.unescape(re.sub('<[^>]+>','',text)))
    (OUT/'sources.json').write_text(json.dumps([{'reference':s,'url':u} for s,u in SOURCES],indent=2)+'\n')
    print(output)

if __name__=='__main__':make_figures();report()
