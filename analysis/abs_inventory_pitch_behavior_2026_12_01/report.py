"""Render a detailed research assessment from saved tables, without refitting."""
import html
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[2]/'results'/Path(__file__).resolve().parent.name/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from common import *
from methods import *

PDF=ROOT/'reports/pdf'/(NAME+'.pdf')
BLUE='#173f5f';TEAL='#087e8b';RED='#b4443a';GRAY='#53616d'
LABEL={'outside2':'Just outside (0-2 in)','edge2':'Within 2 in of boundary','in_zone':'In ABS zone','heart':'More than 3 in inside','far_outside':'More than 6 in outside','abs_x_inches':'Absolute horizontal location','x_batter_in':'Horizontal toward hitter','z_center_inches':'Height above zone center','low':'Below zone bottom','high':'Above zone top','fastball':'Fastballs (FF/SI/FC)','breaking':'Breaking balls','offspeed':'Offspeed','speed':'Velocity (mph)','spin':'Spin (rpm)','arm_side_move':'Arm-side movement (in)','vertical_move':'Vertical movement (in)','release_arm_side':'Arm-side release (in)','release_height':'Release height (in)','extension_inches':'Extension (in)','haa_arm_side':'Arm-side approach (deg)','vaa_deg':'Vertical approach (deg)',**{'type_'+x:x for x in ['FF','SI','FC','SL','ST','CU','CH']}}
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def row(f,o,c='bat_0_vs_1',model=None):
    s=f[f.outcome.eq(o)&f.contrast.eq(c)]
    if model is not None:s=s[s.model.eq(model)]
    assert len(s)==1,(o,c,model,len(s))
    return s.iloc[0]
def fmt(r,o=None,sim=False):
    o=o or r.outcome;s=100 if o in BINARY else 1
    a,b=('sim_low','sim_high') if sim else ('ci_low','ci_high')
    return f'{r.estimate*s:+.2f} [{r[a]*s:+.2f}, {r[b]*s:+.2f}]'
def num(x):return f'{x:,.0f}'
def figures(main,selection,within,events,predict):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','savefig.facecolor':'white'})
    allm=read('all_models');raw=read('raw_effects')
    sources=[('Raw',raw,None),('Pitcher across games',allm,'Pitcher FE'),('Same appearance',main,'Main'),('Remove review pitch',selection,'Exclude anchors'),('Remove review + next 3',allm,'Exclude reviews'),('Same half, no reviews',selection,'Local exclude anchors'),('Half-start inventory',selection,'Half-start inventory')]
    fig,axs=plt.subplots(1,2,figsize=(10.2,4.5))
    for ax,c,title in zip(axs,['bat_0_vs_1','def_0_vs_1'],['Batting team: 0 vs 1','Fielding team: 0 vs 1']):
        for i,(label,source,m) in enumerate(sources):
            r=row(source,'outside2',c,m);x=r.estimate*100
            ax.errorbar(x,i,xerr=[[x-r.ci_low*100],[r.ci_high*100-x]],fmt='o',color=BLUE if i==2 else TEAL if i>=3 else GRAY,capsize=3)
        ax.axvline(0,color='#999999',lw=.8);ax.set_yticks(range(len(sources)),[v[0] for v in sources] if ax is axs[0] else []);ax.invert_yaxis();ax.set_title(title);ax.set_xlabel('Just-outside difference (percentage points)');ax.grid(axis='x',alpha=.15);ax.set_xlim(-4,5)
    fig.tight_layout();fig.savefig(OUT/'01_location_robustness.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9.8,3.7));labels=[]
    for i,(c,o) in enumerate([(c,o) for c in ['bat_0_vs_1','def_0_vs_1'] for o in ['speed','spin','arm_side_move','vertical_move']]):
        r=row(within,o,c);bound=r.bound;v=r.estimate/bound
        ax.errorbar(v,i,xerr=[[v-r.sim_low/bound],[r.sim_high/bound-v]],fmt='o',color=BLUE if c.startswith('bat') else TEAL,capsize=3)
        labels.append(('Bat: ' if c.startswith('bat') else 'Def: ')+LABEL[o])
    ax.axvspan(-1,1,color=TEAL,alpha=.08);ax.axvline(0,color=GRAY,lw=.8);ax.axvline(-1,color=GRAY,ls='--');ax.axvline(1,color=GRAY,ls='--');ax.set_yticks(range(8),labels);ax.invert_yaxis();ax.set_xlim(-1.25,1.25);ax.set_xlabel('Effect / planning bound (simultaneous 95% intervals)');fig.tight_layout();fig.savefig(OUT/'02_physical_precision.png',dpi=180);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(9.8,3.5))
    for ax,role in zip(axs,['bat','def']):
        s=events[events.role.eq(role)&events.outcome.eq('outside2')&events.contrast.eq('post_minus_pre')].sort_values(['k','control'])
        for i,(_,r) in enumerate(s.iterrows()):
            x=r.estimate*100;ax.errorbar(x,i,xerr=[[x-r.ci_low*100],[r.ci_high*100-x]],fmt='o',color=BLUE,capsize=3)
        ax.set_yticks(range(len(s)),[f'+/-{int(r.k)}: '+('first loss' if r.control=='first_loss' else 'success at 1') for _,r in s.iterrows()]);ax.invert_yaxis();ax.axvline(0,color=GRAY,lw=.8);ax.set_xlim(-11,11);ax.set_title('Batting losses' if role=='bat' else 'Defensive losses');ax.set_xlabel('Difference in changes (pp)')
    fig.tight_layout();fig.savefig(OUT/'03_event_precision.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9.8,4.6));labels=[]
    for i,(_,r) in enumerate(predict.iterrows()):
        s=100/r.baseline_mse;x=r.mse_improvement*s
        ax.errorbar(x,i,xerr=[[x-r.ci_low*s],[r.ci_high*s-x]],fmt='o',color=TEAL if r['sample']=='conditional_type' else BLUE,capsize=3)
        labels.append(('Within type: ' if r['sample']=='conditional_type' else 'Total: ')+LABEL[r.outcome])
    ax.set_yticks(range(len(predict)),labels);ax.invert_yaxis();ax.axvline(0,color=GRAY,lw=.8);ax.set_xlabel('Relative reduction in prediction loss (%)');ax.grid(axis='x',alpha=.15);fig.tight_layout();fig.savefig(OUT/'04_prediction_gain.png',dpi=180);plt.close(fig)

def main():
    preserve();main=read('model_main');within=read('model_within_type');allm=read('all_models');sel=read('selection_diagnostics');events=read('event_effects');pred=read('prediction_performance');desc=read('descriptive');support=read('exact_overlap_support');exact=read('exact_overlap_effects');hetero=read('heterogeneity_tests');hc=read('starter_interaction_without_anchors')
    figures(main,sel,within,events,pred)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Title2',fontName='Helvetica-Bold',fontSize=26,leading=29,textColor=colors.HexColor(BLUE),spaceAfter=14))
    styles.add(ParagraphStyle(name='Deck',fontName='Helvetica',fontSize=12,leading=16,textColor=colors.HexColor(GRAY),spaceAfter=12))
    styles.add(ParagraphStyle(name='Body2',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=8))
    styles.add(ParagraphStyle(name='Small2',fontName='Helvetica',fontSize=8,leading=11,textColor=colors.HexColor(GRAY),spaceAfter=7))
    styles.add(ParagraphStyle(name='H2b',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=colors.HexColor(BLUE),spaceBefore=8,spaceAfter=9))
    story=[]
    def p(text,style='Body2'):story.append(Paragraph(text,styles[style]))
    def title(k,text):
        if story:story.append(PageBreak())
        p(f'ABS INVENTORY / PITCH BEHAVIOR  |  {k:02d}', 'Small2');p(text,'Title2')
    def h(text):p(text,'H2b')
    def table(headers,rows,widths=None):
        header_style=ParagraphStyle('th',parent=styles['Small2'],textColor=colors.white,fontName='Helvetica-Bold')
        data=[[Paragraph(html.escape(str(c)),header_style) for c in headers]]
        data += [[Paragraph(html.escape(str(c)),styles['Small2']) for c in rr] for rr in rows]
        t0=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t0.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(BLUE)),('TEXTCOLOR',(0,0),(-1,0),colors.white),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),4),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#eef4f7'),colors.white]),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor(BLUE))]))
        story.append(t0);story.append(Spacer(1,9))
    def image(name,w=500):
        from PIL import Image as PILImage
        with PILImage.open(OUT/name) as im:iw,ih=im.size
        story.append(Image(str(OUT/name),width=w,height=w*ih/iw));story.append(Spacer(1,8))

    title(1,'Does running out of ABS challenges change pitching?')
    p('A comprehensive exploratory stress test | December 1, 2026','Deck')
    p('<b>Decision: the broad strategic-response story is not solidified.</b> The data give substantial evidence against a material average change in the speed, spin or movement of the same pitch type. Pitch selection has no robust signal. A small batting-inventory/location association remains plausible, but its dependence on the comparison and sparse clean events prevent a credible causal conclusion.')
    table(['Part of the idea','Assessment'],[
        ['Velocity / spin / movement','Strongest negative result: simultaneous intervals lie inside the stated practical bounds for both teams\' 0-versus-1 contrasts, conditional on pitch type.'],
        ['Pitch type / family','No robust association across the main tests. Modest changes remain possible; this is weaker evidence than the physical-attribute result.'],
        ['Location after batting-team exhaustion','Tentative: +1.39 pp just outside in the same-appearance model, +1.23 pp after removing review anchors, but -0.15 pp in the across-game pitcher model.'],
        ['Location after fielding-team exhaustion','The strongest apparent association is dominated by selected review pitches. Removing anchors reverses its sign.']
    ],[150,350])
    h('The surviving location possibility')
    a=row(main,'outside2');b=row(sel,'outside2',model='Exclude anchors')
    p(f'The main batting-team estimate is {fmt(a)} percentage points. Removing only the challenged pitch gives {fmt(b)} pp. These are small but potentially interpretable associations: roughly one additional pitch just outside the modeled ABS boundary per 80-100 pitches. They are not proof of intentional targeting or an inventory effect.')
    p('The 29-outcome main screen contains 116 nonredundant role/contrast tests. The batting just-outside result has nominal p = 0.0078 but Holm-adjusted p = 0.864. The original location question remains substantively relevant; broadening the search does not turn its nominal interval into new confirmation.','Small2')
    p('Scope: 603 training games and 1,339 exploration games only. All 483 protected games remain excluded. All results remain exploratory after extensive prior work on this sample.','Small2')

    title(2,'Data, timing and exposure quality')
    p('The analysis uses regulation delivered pitches, retaining swings, takes and hit-by-pitches. Pitchouts and invalid geometry are excluded. Outcomes describe the offered pitch stream, avoiding selection on whether the hitter took the pitch. The geometric sample has 389,353 exploration pitches; the common complete-physical sample has 388,512 pitches in 1,338 games.')
    table(['Team inventory','Remaining','Pitches','Mean inning','Starter share','Mean mph'],[[('Batting' if r.exposure=='bat_inventory' else 'Fielding'),int(r.inventory),num(r.pitches),f'{r.mean_inning:.2f}',f'{100*r.starter_share:.1f}%',f'{r.speed:.2f}'] for _,r in desc.iterrows()],[75,65,80,85,95,100])
    p('<b>Inventory is strongly tied to game progression and pitcher replacement.</b> Batting-team zero-state pitches average inning 7.34, and only 17.3% are thrown by the starter proxy. At two challenges, the corresponding figures are inning 4.12 and 68.8%. Raw comparisons conflate those differences with inventory.')
    h('Both teams, all three levels')
    joint=read('sample_counts').query("split=='exploration'").pivot(index='bat_inventory',columns='def_inventory',values='pitches').fillna(0)
    table(['Batting left','Fielding 2','Fielding 1','Fielding 0'],[[int(i)]+[num(joint.loc[i,c]) for c in [2.,1.,0.]] for i in [2.,1.,0.]],[110,130,130,130])
    p('Both inventories enter every adjusted model simultaneously. Each is categorical; no linear dose-response is forced. Contrasts are 0 minus 1, 1 minus 2, and the redundant 0 minus 2. Teams share inventory across batting and fielding roles.')
    h('Validation and missingness')
    p('Inventories were independently replayed from the whitelisted raw review logs. A failed challenge is debited after its pitch; the triggering pitch correctly keeps the old state. Extra innings have no assigned analysis inventory. The source database is read-only and its metadata are unchanged.')
    missing=json.loads((OUT/'outcome_availability_gate.json').read_text())
    p(f'Arm angle is missing on {100*missing["arm_angle_missing_fraction"]:.1f}% of exploration pitches and is not estimated. Speed, spin, movement, release position, extension and reconstructed approach angles have much better coverage. Complete-case exclusions remove 841 pitches (0.22%) from the main geometric sample. A slow-appearance proxy is tested separately because no verified position-player-pitching flag exists.','Small2')

    title(3,'What the adjusted comparisons estimate')
    p('The main model compares pitch outcomes within the same pitcher appearance while adjusting for the hitter and pre-pitch context. Separate pitcher and batter fixed effects provide an across-game comparison. A local model uses pitcher-appearance-by-half-inning and batter fixed effects. Each estimates a different observational comparison; disagreement is evidence about model dependence, not a vote among specifications.')
    table(['Component','Implementation'],[
        ['Context','Exact ball-strike count by batter stance; inning; outs; bases; score margin clipped to +/-5; month; batting team; starter proxy; workload and square; plate-appearance pitch number and square; ABS zone height.'],
        ['Total associations','Do not control for pitch type when asking whether inventory changes the offered distribution.'],
        ['Conditional associations','Add exact pitch type; separately absorb pitcher-appearance-by-type effects. These ask whether the shape or speed of a given pitch changes.'],
        ['Uncertainty','Game-only, pitcher-only and two-way game/pitcher CR1 scores. Report the largest standard error of the three, with t critical values using the smaller cluster count minus one.'],
        ['Multiple testing','Holm across all 29 main outcomes x 2 roles x 2 nonredundant contrasts = 116 tests. Conditional-type family: 19 x 4 = 76. Bonferroni simultaneous intervals are supplied for precision claims.'],
        ['Numerical checks','Exact two-fixed-effect Schur-complement absorption; rank checks. Independent explicit-dummy tests verify estimates and two-way covariance, including disconnected and unbalanced groups.']
    ],[125,375])
    h('Main just-outside associations')
    table(['Contrast','Effect [95% interval], pp','Holm p'],[[c.replace('bat_','Bat ').replace('def_','Def ').replace('_vs_',' vs '),fmt(row(main,'outside2',c)),f'{row(main,"outside2",c).p_holm:.4g}' if '0_vs_2' not in c else 'Redundant contrast'] for c in CONTRASTS],[110,280,110])
    p('All intervals in ordinary effect tables are marginal 95% intervals unless explicitly labeled simultaneous. A nominal interval excluding zero does not imply that a result survives the broad screen. None of these adjustments makes remaining inventory exogenous.','Small2')

    title(4,'Location: a positive clue, not a stable mechanism')
    image('01_location_robustness.png')
    p('For batting-team exhaustion, the point estimate ranges from slightly negative across pitcher games to positive within an appearance. The near-boundary share on both sides does not rise clearly in the main model. Thus the evidence is more specific to the just-outside category than to a general concentration of pitches on the edge.')
    table(['Location outcome','Bat 0 vs 1','Def 0 vs 1'],[[LABEL[o],fmt(row(main,o)),fmt(row(main,o,'def_0_vs_1'))] for o in LOCATION],[190,155,155])
    p('Shares are percentage points; continuous horizontal/vertical coordinates are inches. Just-outside means 0 &lt; signed distance &lt;= 2 inches from the baseball-center decision boundary. The 17-inch rectangle is expanded by a modeled 1.45-inch ball radius, producing rounded corners. This follows the earlier validated geometry. Sensitivities use 1/2/3-inch bands and radius endpoints.','Small2')

    title(5,'Why selected review pitches matter')
    enrich=read('anchor_location_enrichment')
    table(['Reviewed pitch','N','Just outside','Inside ABS zone'],[[r.review_role+' / '+r.review_result,num(r.n),f'{100*r.outside2:.1f}%',f'{100*r.in_zone:.1f}%'] for _,r in enrich.iterrows()],[220,70,105,105])
    p('A failed batter review is almost always an actual strike. A failed catcher/pitcher review is almost always an actual ball and is heavily concentrated just outside the boundary. Those selected pitches retain positive inventory because the loss happens afterward. A zero state cannot contain a new challenge by that team. Consequently, the inventory categories differ mechanically in their opportunity to contain these unusually located pitches.')
    table(['Comparison','Bat 0 vs 1, pp','Def 0 vs 1, pp'],[[label,fmt(row(source,'outside2','bat_0_vs_1',model)),fmt(row(source,'outside2','def_0_vs_1',model))] for label,source,model in [('Main',main,'Main'),('Remove review anchors only',sel,'Exclude anchors'),('Remove review and next 3',allm,'Exclude reviews'),('Same half, anchors removed',sel,'Local exclude anchors'),('Inventory at half start',sel,'Half-start inventory'),('First PA pitches, no anchors',sel,'First PA pitches')]],[200,150,150])
    p('<b>The strongest defensive result fails this check.</b> Its main -2.07 pp exhaustion association becomes +0.44 pp after removing anchors. The local-half coefficient similarly changes from -9.38 pp to +0.84 pp. This is strong evidence that the original negative association is driven by selected review anchors rather than a persistent change after inventory is lost.')
    p('<b>The batting result is not entirely explained away.</b> Removing anchors leaves about +1.23 pp; measuring inventory at the beginning of the half leaves +1.32 pp. However, the local no-anchor interval crosses zero widely. These checks preserve a possible small location signal while failing to identify its cause.')
    p('The review-plus-next-three exclusion was specified before new models. Anchor-only, half-start and first-PA checks were added after observing its sign reversal and are labeled explanatory diagnostics. Removing anchors also changes the outcome population; half-start inventory changes the exposure estimand. The comparisons are not interchangeable causal estimates.','Small2')

    title(6,'Physical characteristics: the clearest negative evidence')
    image('02_physical_precision.png')
    p('The shaded region represents planning bounds: +/-0.3 mph velocity, +/-30 rpm spin and +/-0.3 inch movement. All eight simultaneous intervals shown lie inside those bounds. This is stronger evidence than merely failing to reject zero, although it remains conditional on the observational model and chosen materiality thresholds.')
    table(['Role / outcome','Effect [marginal 95%]','Simultaneous 95%'],[[('Bat / ' if c.startswith('bat') else 'Def / ')+LABEL[o],fmt(row(within,o,c)),fmt(row(within,o,c),sim=True)] for c in ['bat_0_vs_1','def_0_vs_1'] for o in ['speed','spin','arm_side_move','vertical_move']],[180,160,160])
    p('The same-appearance-by-exact-type model also yields a batting exhaustion velocity estimate near zero: -0.001 mph [-0.072, +0.070]. Results are therefore not hiding a meaningful average effort change simply because faster and slower pitch types are mixed together.')
    p('Release location, extension and horizontal/vertical approach angles were also tested and are retained in the full tables. No physical outcome survives the main multiplicity screen. The analysis cannot exclude offsetting pitcher-specific responses, an unobserved command target, or effects below the stated bounds. Pfx movement is a Statcast movement measure, not a direct measure of intended break or a separate causal mechanism.','Small2')

    title(7,'Pitch selection: no robust repertoire shift')
    p('Fastballs comprise FF, SI and FC; breaking balls include SL, ST, CU, KC, CS and SV; offspeed includes CH, FS, FO and SC. Other/missing types remain in the denominator. Seven common exact pitch types are tested separately, so an unchanged family mean cannot alone conceal a large switch between its major components.')
    table(['Family or type','Bat 0 vs 1, pp','Def 0 vs 1, pp'],[[LABEL[o],fmt(row(main,o)),fmt(row(main,o,'def_0_vs_1'))] for o in CHOICE],[160,170,170])
    p('The main batting exhaustion estimates are +0.41 pp fastballs, -0.50 pp breaking balls and +0.08 pp offspeed. The corresponding marginal intervals all include zero. No family or individual type survives the main Holm adjustment for either team at either nonredundant contrast.')
    h('What can and cannot be ruled out')
    p('The marginal fastball interval for batting exhaustion is [-1.04, +1.86] pp, so that particular model is inconsistent with a large average fastball reallocation. Simultaneous uncertainty is broader: the overall repertoire result supports "no robust detected change," not a universal zero effect. The pooled outcome need not describe every pitcher or every situation.')
    h('Why an event-only velocity result is not enough')
    p('The +/-5-pitch batting-loss comparison to first losses produces a raw +0.95 mph change, but it accompanies an +8.02 pp fastball-share change. Context-residualized velocity is +0.74 mph with an interval crossing zero. It does not survive the event test family, and successful-review controls give a different comparison. Those event coefficients do not overturn the precise conditional-type pooled result.')

    title(8,'Exact support and clean event windows')
    p('Tight matching sharply reduces the usable sample. Exact overlap requires the same pitcher appearance, count-by-stance and opposing inventory, with at least three pitches in each compared state. It uses cell fixed effects and harmonic overlap weights. Adding inning or exact pitch type makes many exhaustion comparisons too sparse for reliable inference.')
    coarse=support[support.model.eq('exact_overlap')]
    table(['Role / pair','Exact cells','Pitches','Games'],[[r.role+' / '+r.contrast,int(r.cells),num(r.pitches),int(r.games)] for _,r in coarse.iterrows()],[150,100,125,125])
    p('For batting 0 vs 1, the exact-overlap estimate is +1.96 pp [-1.32, +5.23] on 1,431 pitches in 84 games. Adding exact pitch type leaves only 125 pitches in 14 games; adding exact inning leaves 27 pitches in four games. Intervals are suppressed when fewer than 20 game or pitcher clusters remain, or the outcome has no estimated variance. The large overall sample cannot repair absent local overlap.')
    image('03_event_precision.png')
    p('Events exclude the review pitch, preserve the same pitcher and half-inning, reject other reviews, and require complete windows. Exhaustion failures are matched to first failures or successes at one remaining challenge, using fixed context strata and up to five nearby controls per event. Reuse is retained in game/pitcher cluster scores. The +/-5 batting comparison has 104 matched exhaustion events and 146 unique first-loss controls; the defensive version has 115 and 215.')
    p('Batting just-outside +/-5 changes: +0.03 pp [-5.15, +5.21] versus first losses, and +2.78 pp [-3.02, +8.59] versus successes at one. The pretrend contrast versus first losses is -7.33 pp [-15.19, +0.54], which neither establishes balance nor proves a trend. Defensive estimates are -4.68 pp versus first losses and -0.48 pp versus successes. No event result survives its full multiplicity family.','Small2')

    title(9,'Does inventory improve prediction?')
    image('04_prediction_gain.png')
    p('Training-only ridge models predict the key outcomes from pre-pitch context and pitcher/hitter identity. Adding the four categorical inventory indicators is evaluated on exploration games. Penalties 10/100/1000 are selected by three game-held-out training folds; the selected penalty is 10 in each model. Conditional models additionally include exact pitch type. Binary predictions are clipped to [0,1] for Brier scores; continuous outcomes use squared error.')
    shown=pred[pred['sample'].eq('conditional_type')|pred.outcome.isin(['outside2','in_zone','fastball','speed'])]
    table(['Prediction target','Relative loss reduction','95% game-bootstrap interval'],[[('Within type / ' if r['sample']=='conditional_type' else 'Total / ')+LABEL[r.outcome],f'{100*r.relative_improvement:+.4f}%',f'[{100*r.ci_low/r.baseline_mse:+.4f}%, {100*r.ci_high/r.baseline_mse:+.4f}%]'] for _,r in shown.iterrows()],[235,120,145])
    p('Inventory adds essentially no useful prediction in this additive model. Every point improvement is less than 0.01% of baseline loss; most estimates are negative. Intervals resample exploration games conditional on fixed training fits and omit training-fit uncertainty. This is an auxiliary predictive test, not a causal test or a benchmark of every nonlinear model. Exploration was already used for hypothesis generation; these are not untouched confirmatory results.','Small2')

    title(10,'Stability, influence and subgroup stress tests')
    stability=read('calendar_stability')
    table(['Exploration half','Bat 0 vs 1 outside, pp','Def 0 vs 1 outside, pp'],[[s,fmt(row(stability,'outside2','bat_0_vs_1',s)),fmt(row(stability,'outside2','def_0_vs_1',s))] for s in ['Early exploration','Late exploration']],[170,165,165])
    p('The batting signal is larger in the late half (+2.18 pp) than the early half (+0.47 pp). A significant estimate in one half and not the other is not itself a formal interaction test, and neither half is independent confirmation. The fielding result is stable across calendar halves but fails anchor removal in the full sample.')
    geometry=read('geometry_sensitivities');influence=read('influential_game_deletions')
    h('Geometry and influential games')
    ranges=[]
    for c in ['bat_0_vs_1','def_0_vs_1']:
        g=geometry[geometry.outcome.eq('outside2')&geometry.contrast.eq(c)].estimate*100
        d=influence[influence.outcome.eq('outside2')&influence.contrast.eq(c)].estimate*100
        ranges.append([c.replace('_',' '),f'{g.min():+.2f} to {g.max():+.2f}',f'{d.min():+.2f} to {d.max():+.2f}'])
    table(['Contrast','Radius sensitivity, pp','Influential-game refits, pp'],ranges,[150,175,175])
    p('The result is not driven by a single game or a particular plausible ball radius. The largest game contributes about 1% of residual inventory information. FWL information concentration corresponds to roughly 291 effective games for the main batting exhaustion contrast. These checks address numerical fragility; they do not address endogenous inventory or selected reviews.')
    h('Could average effects hide situation-specific changes?')
    p('Separate models probe two-strike counts, starter/reliever status and close games in innings 7-9. Formal subgroup differences use conservative game-plus-pitcher covariance and Holm correction across 108 tests. One interaction survives: the fielding 1-versus-2 just-outside association differs between starter and reliever appearances by +4.27 pp (adjusted p = 0.0022).')
    rr=hc[hc.contrast.eq('def_1_vs_2')&hc.outcome.eq('outside2')].iloc[0]
    p(f'An explanatory rerun after removing anchors reduces that interaction to {100*rr.difference:+.2f} pp [{100*rr.ci_low:+.2f}, {100*rr.ci_high:+.2f}], nominal p = {rr.p_value:.3f}. No interaction survives the anchor-free follow-up family. Thus the apparent subgroup finding also depends heavily on the selected review pitches. This follow-up was motivated by the observed interaction and is not independent confirmation.')
    p('Excluding slow appearances has negligible effects on the focal pooled estimates. None of these probes establishes that every individual pitcher has zero response; that would require reliable within-pitcher event support and a separate heterogeneity design.','Small2')

    title(11,'Scientific interpretation and project decision')
    h('What this analysis supports')
    p('<b>1. Retire the broad velocity/shape mechanism as the lead claim.</b> Conditional on pitch type, simultaneous intervals are substantially tighter than modest, stated effort/shape thresholds. Pooled mean changes in speed, spin and movement are unlikely to make a compelling primary result in these data.')
    p('<b>2. Pitch selection is not a strong rescue.</b> Family and exact-type tests reveal no robust repertoire shift. Small or context-specific changes remain possible, but the current evidence does not solidify them.')
    p('<b>3. Keep the batting-location pattern as unresolved exploratory evidence.</b> It survives anchor-only and half-start diagnostics at roughly one percentage point, but changes with the pitcher comparison, is not a coherent edge-concentration response, does not survive the broad screen, and has no precise clean-event corroboration. The data do not warrant saying the idea is false; they also do not warrant saying pitchers exploit an opponent with no challenges.')
    h('Why this cannot identify a strategic causal effect')
    p('Challenge losses arise from prior pitch locations, calls, player decisions and context. They are not randomly assigned. Same-appearance fixed effects remove stable appearance attributes but do not remove fatigue, hitter sequence, changing tactics, time trends, or endogenous stopping rules. They can make selected anchor pitches unusually influential within the limited appearances that change inventory.')
    p('Counts and score are pre-pitch predictors but may themselves be downstream of earlier reviews. Adjusting for them describes a context-conditioned association and may block part of a total dynamic effect. Anchor removal, half-start exposure and exact matching deliberately change the target; agreement among them would be reassuring, but none alone supplies randomization.')
    p('Locations are realized pitches, not catcher targets or pitcher intent. A changed distribution could reflect execution, batter composition or pitch selection. Arm angle lacks broad coverage; legal eligibility has an imperfect proxy. Precise pooled mean bounds cannot rule out offsetting player responses or effects in small, unsupported situations.')
    h('Recommended disposition')
    p('<b>Do not build a final causal/strategic claim around this idea from the current sample.</b> If used, frame it as an honest exploratory study of inventory associations and how selected review events distort local comparisons. A stronger strategic claim would need independently specified evaluation, materially more same-pitcher exhaustion transitions, and a credible source of variation in inventory that separates review selection from subsequent pitch behavior. The protected games were not used to search for a rescue.')

    title(12,'Reproducibility and full evidence')
    p('All numerical artifacts and source code are saved in dated study folders. Earlier research artifacts and the database remain unchanged. The study protocol was written before the new outcome models; availability and post-result diagnostic addenda preserve changes in scope rather than retrospectively presenting them as prespecified.')
    table(['Evidence','Saved artifact'],[
        ['Main and alternative models','all_models.csv; model_main.csv; model_within_type.csv'],
        ['Raw context and overlap','descriptive.csv; identity_overlap.csv; sample_counts.csv; exact_overlap_support.csv; exact_overlap_effects.csv'],
        ['Review-selection diagnostics','selection_diagnostics.csv; anchor_location_enrichment.csv; selection_diagnostic_addendum.json'],
        ['Events and event balance','event_effects.csv; event_match_summary.csv; event_context_balance.csv; event_window_flow.csv; individual matches/windows'],
        ['Prediction','prediction_cv.csv; prediction_performance.csv; exploration_predictions.pkl.gz; training-only nuisance models'],
        ['Stability and influence','calendar_stability.csv; geometry_sensitivities.csv; influential_game_deletions.csv; game_influence.csv; information.csv'],
        ['Subgroups','subgroup_effects.csv; heterogeneity_tests.csv; starter_interaction_without_anchors.csv'],
        ['Provenance and verification','source_manifest.json; query_ledger.json; preservation_before.json; verification.json; protocol.json in code folder; RUN.txt'],
        ['Full estimands','29 outcomes x 6 contrasts per pooled specification, plus conditional-type, matching, prediction and event families. All results retained; no favorable specification replaces the rest.']
    ],[155,345])
    h('Reproduce')
    p('From the repository root, use analysis/.venv/bin/python and the ordered commands in RUN.txt. All new SQLite queries contain the frozen permitted-game whitelist. The caches can be regenerated with prepare.py. Numerical verification includes synthetic explicit-dummy checks and independent saved-result reconciliation. See verification.json for actual completed checks and RUN.txt for software versions.')
    h('Primary documentation')
    p('[1] MLB Baseball Savant, ABS Challenge Dashboard and rules. Teams begin with two challenges, lose them on failed reviews, and use an ABS zone at the middle of the plate. Accessed December 1, 2026.<br/><link href="https://baseballsavant.mlb.com/abs" color="#087e8b">https://baseballsavant.mlb.com/abs</link>','Small2')
    p('[2] MLB Baseball Savant, Statcast Search CSV Documentation. Field definitions for release speed, movement, release position, extension, ABS zone and middle-of-plate coordinates. Accessed December 1, 2026.<br/><link href="https://baseballsavant.mlb.com/csv-docs" color="#087e8b">https://baseballsavant.mlb.com/csv-docs</link>','Small2')
    p('Practical bounds are transparent planning conventions, not externally established run-value thresholds. Pfx_x is oriented toward the pitcher\'s arm side; horizontal location is oriented toward the hitter. Physical units are mph, rpm, inches and degrees. Spin axis is omitted because a linear mean would mishandle circular angles.','Small2')
    def decor(c,doc):
        c.setStrokeColor(colors.HexColor('#cbd5dc'));c.line(48,751,564,751)
        c.setFont('Helvetica',8);c.setFillColor(colors.HexColor(GRAY));c.drawString(48,32,'STC 220 | Exploratory research assessment | December 1, 2026');c.drawRightString(564,32,str(doc.page))
    SimpleDocTemplate(str(PDF),pagesize=(612,792),leftMargin=56,rightMargin=56,topMargin=55,bottomMargin=48,title='ABS inventory and pitch behavior: comprehensive stress test',author='Research analysis').build(story,onFirstPage=decor,onLaterPages=decor)
    dump('decision',dict(recommendation='Do not solidify a causal strategic-response claim from the current sample',physical='Conditional mean speed/spin/movement associations are tightly bounded below planning thresholds',pitch_mix='No robust detected change; small changes remain possible',location='Small batting-exhaustion association remains exploratory and comparison-dependent; strongest fielding result reverses after anchor removal',main_tests=116,conditional_tests=76,protected_outcomes_accessed=False,pdf=str(PDF),figures=4))
    preserve();print(PDF,flush=True)
if __name__=='__main__':main()
