"""Discovery report: emphasize robust challenge use and preserve all nulls."""
import os,html
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[2]/'results'/Path(__file__).resolve().parent.name/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from common import *
BLUE='#173f5f';TEAL='#087e8b';GRAY='#53616d';PDF=ROOT/'reports/pdf'/(NAME+'.pdf')
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def get(f,role,outcome,model='Challenge geometry',contrast='own_1_vs_2'):
    s=f[f.role.eq(role)&f.outcome.eq(outcome)&f.model.eq(model)&f.contrast.eq(contrast)]
    assert len(s)==1,(role,outcome,model,contrast,len(s))
    return s.iloc[0]
def fmt(r,scale=100):return f'{scale*r.estimate:+.2f} [{scale*r.ci_low:+.2f}, {scale*r.ci_high:+.2f}]'
def plots(screen,robust,log):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    fig,axs=plt.subplots(1,2,figsize=(10,4.2),sharex=True)
    specs=['Main adjusted','Logistic standardized','Three-player FEs','Exact common contexts','Training reproduction','Early exploration','Late exploration','Exclude 0.5in buffer']
    for ax,role in zip(axs,['Batter','Defense']):
        for i,name in enumerate(specs):
            if name=='Main adjusted':r=get(screen,role,'attempt')
            elif name=='Logistic standardized':r=log[log.role.eq(role)].iloc[0]
            else:r=get(robust,role,'attempt',name)
            x=r.estimate*1000;ax.errorbar(x,i,xerr=[[x-r.ci_low*1000],[r.ci_high*1000-x]],fmt='o',color=TEAL if name=='Exact common contexts' else BLUE,capsize=3)
        ax.set_yticks(range(len(specs)),specs if role=='Batter' else []);ax.invert_yaxis();ax.set_xlim(-31,3);ax.axvline(0,color=GRAY,lw=.8);ax.grid(axis='x',alpha=.15);ax.set_title(role);ax.set_xlabel('Requests per 1,000 adverse calls: 1 minus 2')
    fig.tight_layout();fig.savefig(OUT/'01_request_robustness.png',dpi=180);plt.close(fig)
    raw=read('inventory_by_inning');raw=raw[raw.split.eq('exploration')&raw.own_inventory.isin([1,2])]
    fig,axs=plt.subplots(1,2,figsize=(10,3.1))
    for ax,role in zip(axs,['Batter','Defense']):
        for state,color in [(2,GRAY),(1,TEAL)]:
            q=raw[raw.role.eq(role)&raw.own_inventory.eq(state)]
            ax.plot(q.inning,q.request_rate*100,'o-',color=color,label=f'{state} left')
        ax.set_title(role);ax.set_xticks(range(1,10));ax.set_xlabel('Inning');ax.set_ylabel('Requests / adverse calls (%)');ax.set_ylim(bottom=0);ax.legend(frameon=False);ax.grid(alpha=.15)
    fig.tight_layout();fig.savefig(OUT/'02_raw_inning_rates.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,2.2))
    for j,role in enumerate(['Batter','Defense']):
        failed=-1000*get(screen,role,'lost_request').estimate;won=-1000*get(screen,role,'won_request').estimate
        ax.barh(j,failed,color=BLUE,label='Fewer failed requests' if j==0 else None)
        ax.barh(j,won,left=failed,color=TEAL,label='Fewer successful corrections' if j==0 else None)
        ax.text(failed/2,j,f'{failed:.1f}',color='white',ha='center',va='center');ax.text(failed+won/2,j,f'{won:.1f}',color='white',ha='center',va='center')
    ax.set_yticks([0,1],['Batter','Defense']);ax.set_xlabel('Main adjusted request deficit per 1,000 adverse calls at one left');ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,fontsize=9);ax.set_xlim(0,22);fig.tight_layout();fig.savefig(OUT/'03_correction_tradeoff.png',dpi=180);plt.close(fig)

def main():
    preserve();screen=read('primary_screen');robust=read('challenge_robustness');log=read('logistic_robustness');raw=read('raw_challenge_rates');acc=read('accuracy_robustness');plots(screen,robust,log)
    ss=getSampleStyleSheet()
    for name,font,size,leading,color in [('TitleX','Helvetica-Bold',24,28,BLUE),('HeadX','Helvetica-Bold',13,17,BLUE),('BodyX','Helvetica',10,14,'#18252e'),('SmallX','Helvetica',8.2,11,GRAY),('DeckX','Helvetica',12,16,GRAY)]:ss.add(ParagraphStyle(name=name,fontName=font,fontSize=size,leading=leading,textColor=colors.HexColor(color),spaceAfter=9))
    story=[]
    def p(t,style='BodyX'):story.append(Paragraph(t,ss[style]))
    def title(n,t):
        if story:story.append(PageBreak())
        p(f'ABS INVENTORY DISCOVERY SEARCH | {n:02d}','SmallX');p(t,'TitleX')
    def h(t):p(t,'HeadX')
    def table(headers,rows,widths):
        hs=ParagraphStyle('table_header',parent=ss['SmallX'],fontName='Helvetica-Bold',textColor=colors.white)
        data=[[Paragraph(html.escape(str(c)),hs) for c in headers]]+[[Paragraph(html.escape(str(c)),ss['SmallX']) for c in r] for r in rows]
        tab=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(BLUE)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf3f6'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),4)]));story.append(tab);story.append(Spacer(1,8))
    def image(n,width=500):
        from PIL import Image as PI
        with PI.open(OUT/n) as im:w,h0=im.size
        story.append(Image(str(OUT/n),width=width,height=width*h0/w));story.append(Spacer(1,8))

    title(1,'Yes: challenge inventory is strongly associated with challenge use')
    p('A broad search across challenge decisions, swings, calls, contact and plate appearances | December 1, 2026','DeckX')
    p('<b>The strongest useful association is willingness to spend the last challenge.</b> With one remaining rather than two, both batters and defenses challenge comparable adverse calls less often. The direction survives every request-use robustness check. The exact magnitude depends on the comparison: about 0.4 percentage points in strict common contexts, versus 1.3-1.6 points in the main adjusted models.')
    table(['Main adjusted association: one minus two','Batters','Defense'],[
        ['Request probability, percentage points',fmt(get(screen,'Batter','attempt')),fmt(get(screen,'Defense','attempt'))],
        ['Successful corrections / 1,000 adverse calls',fmt(get(screen,'Batter','won_request'),1000),fmt(get(screen,'Defense','won_request'),1000)],
        ['Failed requests / 1,000 adverse calls',fmt(get(screen,'Batter','lost_request'),1000),fmt(get(screen,'Defense','lost_request'),1000)],
        ['Overturn success among requests, pp',fmt(get(screen,'Batter','success','Selected request success')),fmt(get(screen,'Defense','success','Selected request success'))]
    ],[235,132.5,132.5])
    p('Brackets are marginal 95% game/decision-actor clustered intervals. The request deficits and successful/failed-request components survive Holm correction across all 148 primary tests. Defensive conditional success also survives that correction; the batter success estimate does not distinguish an increase from zero.')
    h('A literal answer to "challenge again"')
    p('Among first team-game reviews with at least 10 later adverse-call opportunities, teams challenge again within those next 10 opportunities <b>18.6% of the time with one left, versus 26.4% with two</b>. The difference is -7.79 pp [-11.20, -4.38] in 2,282 exploration team-games. This is a direct descriptive correlation, but a failed first review creates one left and a successful first review retains two, so feedback and inventory cannot be separated.')
    h('Best project lead')
    p('<b>How does the last remaining ABS challenge relate to request frequency, request selectivity and missed corrections?</b> This has considerably stronger descriptive support than the prior pitch-characteristic hypotheses. It does not establish causality, optimal policy, irrationality or research novelty.')
    p('Scope: 1,339 exploration games for the main search; 603 training games for reproduction checks. All 483 protected games remain excluded. The full 148-test screen, including all nulls and rejected leads, is retained.','SmallX')

    title(2,'Why raw rates hide the relationship')
    table(['Role','One left: requests / calls','Two left: requests / calls'],[[role,f'{100*r1.attempt_rate:.2f}% ({int(r1.attempts):,}/{int(r1.n):,})',f'{100*r2.attempt_rate:.2f}% ({int(r2.attempts):,}/{int(r2.n):,})'] for role in ['Batter','Defense'] for r1,r2 in [(raw[(raw.split=='exploration')&(raw.role==role)&(raw.inventory==1)].iloc[0],raw[(raw.split=='exploration')&(raw.role==role)&(raw.inventory==2)].iloc[0])]],[95,202.5,202.5])
    p('Batters appear almost equally likely to challenge in the raw comparison, whereas defenses already show a lower rate at one left. However, one-left opportunities occur much later: approximately inning 6.2 for batters and 6.1 for defenses, compared with about inning 4.1 at two left. Requests become more frequent later in the game. Adjusting for inning and the opportunity mix exposes the underlying within-context deficit.')
    image('02_raw_inning_rates.png')
    p('This is a composition reversal for batters: their raw one-left rate is slightly higher, while their context-adjusted association is clearly negative. A correlation calculated on unadjusted pitches alone would miss this pattern. Curves above are descriptive rates, not causal time effects.')
    h('The repeat-request cohort controls the opportunity horizon')
    rep=read('repeat_challenge_rates');r=rep[rep.split.eq('exploration')]
    table(['After first review','Remaining','N','Another request in next 10'],[[z.first_result,int(z.own_inventory),f'{int(z.n):,}',f'{100*z.repeat10:.1f}%'] for _,z in r.iterrows()],[170,90,85,155])
    p('The cohort retains 2,282 of 2,455 exploration first-review team-games (93.0%). Using the next 10 adverse calls avoids confusing fewer opportunities with lower willingness, but it conditions on adequate follow-up. Training games show the same direction: 17.0% after a failure leaves one, versus 29.3% after a success retains two. These are already-explored training games, not a pristine independent replication.','SmallX')
    p('Primary documentation: MLB Baseball Savant <link href="https://baseballsavant.mlb.com/abs" color="#087e8b">ABS Challenge rules</link> and <link href="https://baseballsavant.mlb.com/csv-docs" color="#087e8b">Statcast field definitions</link>, accessed December 1, 2026. Initial human calls are separated from final reviewed calls; the zone uses midplate coordinates and the previously validated baseball-radius geometry.','SmallX')

    title(3,'The request-use pattern survives stress tests')
    image('01_request_robustness.png')
    table(['Specification','Batters: pp','Defense: pp'],[[name,fmt(get(robust,'Batter','attempt',name)),fmt(get(robust,'Defense','attempt',name))] for name in ['Three-player FEs','Exact common contexts','Training reproduction','Early exploration','Late exploration']],[190,155,155])
    p('Three-player models include the decision actor, opponent identity and the remaining pitcher/catcher identity. The logistic check predicts request rates of 3.62% versus 4.88% for batters, and 1.59% versus 2.80% for defenses, after standardizing the same observed context distribution to one and two remaining. Penalized logistic estimates are sensitivity checks; their intervals omit shrinkage bias.')
    p('<b>Effect size is less stable than direction.</b> Exact shared contexts retain 41,612 batter opportunities and 114,908 defensive opportunities. Cells match exact inning, count/stance, signed-error-distance category and score group, with at least five opportunities and three games in each inventory state. Actor/cell fixed effects yield smaller deficits: -0.37 pp and -0.45 pp. These targets and controls differ from the main model; the headline should not present 1.3-1.6 pp as a universal effect.')
    p('The deficit remains after excluding pitches within half an inch of the boundary, where rounding is most consequential. Within-actor-game estimates are larger, but current inventory is generated by earlier requests/losses; conditioning on realized within-game histories can exaggerate associations. They are retained as diagnostics rather than promoted as the strongest effect. Formal early-versus-late interaction intervals cross zero for both roles.','SmallX')

    title(4,'Selectivity improves, but some mistakes go uncorrected')
    image('03_correction_tradeoff.png')
    p('The main model decomposes fewer requests into fewer failed reviews and fewer successful reversals. For batters, the deficit per 1,000 adverse calls comprises approximately 9.7 fewer failures and 5.8 fewer corrections; for defenses, 7.6 fewer failures and 5.4 fewer corrections. These are related accounting components, not independent discoveries.')
    table(['Conditional decision','Batters: 1 minus 2, pp','Defense: 1 minus 2, pp'],[[label,fmt(get(screen,'Batter','attempt',model)),fmt(get(screen,'Defense','attempt',model))] for label,model in [('Challenge an estimated wrong call','Wrong-call request'),('Challenge an estimated correct call','Correct-call request')]],[210,145,145])
    h('Defensive success among selected requests')
    table(['Context-adjusted accuracy comparison','Difference, pp'],[['Main',fmt(get(screen,'Defense','success','Selected request success'))]]+[[z.model,fmt(z)] for _,z in acc[acc.role.eq('Defense')].iterrows()],[280,220])
    p('The main defensive success increase is +9.49 pp [4.45, 14.53], with Holm-adjusted p = 0.040 across the primary screen. Its direction persists in both chronological halves and the three-player model. Training reproduction is positive but imprecise. Batter success is not clearly higher. Because success is measured only among selected challenges, this describes selection quality, not perceptual ability.')
    p('<b>The correction tradeoff is less stable than request frequency.</b> In exact common contexts, the successful-correction deficit shrinks to -0.11 per 100 opportunities for batters (interval crosses zero) and -0.067 for defenses. The evidence supports lower use strongly, and improved defensive selection reasonably well; the magnitude of missed beneficial corrections remains model-dependent.')
    p('None of this demonstrates bad strategy. A failed challenge consumes a scarce future option. Without private confidence, future opportunity values and a validated counterfactual policy, fewer corrections now can be rational. The recorded overturn success is observed; correctness on unreviewed pitches is estimated from the modeled ABS geometry.','SmallX')

    title(5,'What the wider search did and did not find')
    table(['Search family','Outcomes or conditions'],[
        ['Challenge decisions','Requests, successful and failed requests, estimated wrong unchallenged, correct challenged; request on wrong/correct calls; success and boundary distance among requests.'],
        ['Pitch-level responses','Swing, whiff, contact, foul, in-play and HBP; whiff/foul/in-play among swings; chase outside and swing inside the ABS zone.'],
        ['Umpire calls and corrections','Original strike call, estimated initial and final error, unreviewed estimated error; original calls are recovered before ABS reversals.'],
        ['Batted balls','Exit velocity, launch angle, hard-hit share, ground-ball/fly-ball/line-drive/popup shares.'],
        ['PA-start outcomes','Strikeout, walk, hit, extra-base hit, homer, HBP, reach, pitch count, runs during PA and reaching a full count. Exposures are assigned at PA start.']
    ],[125,375])
    p('There are 148 primary association tests. Twenty-four meet 5% Benjamini-Hochberg FDR and 19 survive Holm family-wise adjustment. Many are overlapping challenge/correction outcomes, so these counts are not numbers of independent findings. The correction applies to this declared search, not to the entire history of hypotheses explored in the repository.')
    h('Two additional exploratory leads')
    table(['Lead','Main result','Follow-up judgment'],[
        ['Defense 1 vs 2; swing at actual in-zone pitch','-0.77 pp [-1.26, -0.28]; FDR q = 0.014; Holm p = 0.276','Direction is negative in training, both calendar halves and within pitcher appearance. Small secondary association; no causal mechanism established.'],
        ['Defense 0 vs 1; walk in PA starting at that state','+1.21 pp [0.39, 2.03]; FDR q = 0.025; Holm p = 0.506','Training estimate is essentially zero; within-appearance estimate reverses to -1.28 pp. Do not promote as a robust inventory/walk finding.']
    ],[160,160,180])
    p('No compelling broad association emerges for exit velocity, most contact measures, hits, homers or strikeouts after adjustment for the search. Zero inventory predicts more final uncorrected error, but losing the legal option is partly mechanical. It is weaker as a novel behavioral question than the one-versus-two comparison, where both states can legally challenge.')
    p('The earlier pitch-location/speed/type study remains unchanged. Its strongest physical-attribute tests were negative; the current search adds decision behavior rather than repeatedly re-testing those outcomes. Timing/tempo and private confidence were not tested because the necessary measurements are unavailable.','SmallX')

    title(6,'Methods, limitations and the recommended question')
    h('Why this is a useful correlation')
    p('The request-use association is large enough to interpret, appears for both roles, survives strong multiplicity correction, and remains negative in every tested request-use robustness specification. It is supported on 58,503 batter and 129,786 defensive adverse-call opportunities in exploration games, at one or two remaining. It directly addresses the availability of a further challenge, rather than searching for a weak physical-pitch response.')
    h('Why it is still observational')
    p('Having one challenge left means the team has already failed once. Inventory scarcity, the information or emotion from that failure, persistent team/player behavior and game progression are entangled. Fixed effects and context adjustment cannot isolate those causes. The repeat cohort is especially explicit: its one-left and two-left groups are exactly failure and success on the first review.')
    p('The main linear models absorb decision-actor and opponent identities and control exact inning, count/stance, outs, bases, clipped score, month, team, handedness, starter/workload, PA pitch number and zone height. Geometry-adjusted request models add fixed-knot two-dimensional location splines, signed-margin features, sector, type and speed. Selected-request success is adjusted for context but not true geometry, which almost determines the review result by construction.')
    p('Uncertainty takes the largest game-only, actor-only and two-way game/actor CR1 standard error, with cluster-t intervals. Team-cluster-only sensitivity and t29 intervals are also supplied. The main request associations remain strong under the team sensitivity. Very rare or degenerate outcomes are descriptive only. Three-player projection and cluster inference are checked against explicit dummy regressions; nonlinear optimization is required to converge.')
    h('Recommended project framing')
    p('<b>"Saving the last ABS challenge: request frequency, defensive selectivity and missed corrections."</b><br/>Primary question: Is a team less likely to challenge a comparable adverse call with one challenge left than with two? Secondary question: How do the accuracy and correction opportunities of those requests differ?')
    p('Use the one-versus-two request association as the lead. Present selected-request success and missed corrections as conditional secondary results, with the common-support sensitivity prominent. Do not claim causal scarcity, irrational conservatism, optimal-policy gains or novelty without further evidence and a literature review. This is a substantially better descriptive lead than the prior physical-pitch hypothesis.')
    h('Evidence and reproduction')
    p('Code: analysis/abs_inventory_discovery_2026_12_01/. Results: results/abs_inventory_discovery_2026_12_01/. Start with RUN.txt, primary_screen.csv, ranked_associations.csv, challenge_robustness.csv, repeat_challenge_rates.csv and verification.json. All prior studies are preserved. Source caches are hash-verified, permit only the original 1,942 authorized games, and contain no protected-game outcomes.','SmallX')
    def decor(c,d):
        c.setStrokeColor(colors.HexColor('#cbd5dc'));c.line(48,751,564,751);c.setFillColor(colors.HexColor(GRAY));c.setFont('Helvetica',8);c.drawString(48,31,'STC 220 | Exploratory discovery search | December 1, 2026');c.drawRightString(564,31,str(d.page))
    SimpleDocTemplate(str(PDF),pagesize=(612,792),leftMargin=56,rightMargin=56,topMargin=55,bottomMargin=48,title='ABS inventory discovery: challenge use and selectivity',author='Research analysis').build(story,onFirstPage=decor,onLaterPages=decor)
    dump('decision',dict(strongest='One versus two remaining is robustly associated with lower request probability for both roles',secondary='Defense overturn success among selected requests is higher after context adjustment',tradeoff='Main models find fewer failed and successful requests; correction deficit shrinks under strict common support',literal_repeat='18.6% versus26.4% within next10 adverse opportunities, confounded with first-review failure/success',secondary_leads=['Small negative in-zone swing association with fielding inventory1vs2','Walk finding fails key robustness checks'],primary_tests=148,protected_outcomes_accessed=False,pdf=str(PDF)))
    preserve();print(PDF,flush=True)
if __name__=='__main__':main()
