"""Scientific figures and an evidence-based project decision; no proposal."""
import os,json,importlib.metadata
import numpy as np
import pandas as pd
from prepare import OUT,ROOT,save,jsave,sha,protect,whitelist
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'.matplotlib_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
FIG=OUT/'figures';COLORS=['#256b91','#c28625','#8c4472']
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def md(n,s):(OUT/(n+'.md')).write_text(s.strip()+'\n')
def table(f):
    f=f.copy()
    for c in ['bat_inventory','pitches','games','pitchers','pairs','unique_controls','df','k','events']:
        if c in f:f[c]=f[c].map(lambda v:f'{int(v):,}' if pd.notna(v) else '—')
    return f.to_markdown(index=False,floatfmt='.3f',disable_numparse=True)
def pp_table(f):
    q=f.copy()
    for c in ['estimate','se','ci_low','ci_high','detectable_80']:
        if c in q:q[c]*=100
    return q
def finish(fig,name,caption):
    fig.savefig(FIG/(name+'.png'),dpi=220,bbox_inches='tight',facecolor='white');fig.savefig(FIG/(name+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
    (FIG/(name+'.txt')).write_text(caption+'\n')
def figures():
    FIG.mkdir(exist_ok=True);plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False})
    f=pd.read_pickle(OUT/'location_sample.pkl.gz');whitelist(f);q=f[f.split.eq('exploration')];tr=f[f.split.eq('training')]
    # Each panel uses its complete state denominator, including off-canvas pitches.
    xb=np.linspace(-30,30,41);zb=np.linspace(-.8,1.8,40);h=[]
    for state in [2,1,0]:
        a=q[q.bat_inventory.eq(state)];v=np.histogram2d(a.plate_x*12,a.z_norm,bins=[xb,zb])[0].T/len(a)*100;h.append(v)
    fig,axes=plt.subplots(1,4,figsize=(14,4.4),layout='constrained');vmax=max(x.max() for x in h)
    def boundary(ax,color='white'):
        ax.add_patch(Rectangle((-8.5,0),17,1,fill=False,color=color,lw=1.3))
        height=float((tr.sz_top-tr.sz_bot).median()*12);xx=[];zz=[];r=1.45
        for cx,cz,start in [(8.5,height,0),(-8.5,height,90),(-8.5,0,180),(8.5,0,270)]:
            angle=np.radians(np.linspace(start,start+90,30));xx.extend(cx+r*np.cos(angle));zz.extend((cz+r*np.sin(angle))/height)
        ax.plot(xx+[xx[0]],zz+[zz[0]],'--',color=color,lw=.8)
    for ax,v,state in zip(axes[:3],h,[2,1,0]):
        im=ax.pcolormesh(xb,zb,v,vmin=0,vmax=vmax,cmap='magma',rasterized=True);boundary(ax)
        ax.set(title=f'{state} '+('challenge' if state==1 else 'challenges')+f'; n={int(q.bat_inventory.eq(state).sum()):,}',xlabel='Horizontal location (inches)',ylabel='Height relative to ABS bounds')
    diff=h[2]-h[1];bound=max(abs(diff).max(),.01);im2=axes[3].pcolormesh(xb,zb,diff,vmin=-bound,vmax=bound,cmap='RdBu_r',rasterized=True)
    boundary(axes[3],'.25');axes[3].set(title='Zero minus one: raw difference',xlabel='Horizontal location (inches)')
    fig.colorbar(im,ax=axes[:3],label='% of all state pitches / cell',shrink=.8);fig.colorbar(im2,ax=axes[3],label='Percentage points / cell',shrink=.8)
    fig.suptitle('Raw pitch-location distributions differ alongside pitcher and game composition\nSolid: ABS rectangle; dashed: modeled ball-center boundary at median training zone height',fontsize=13)
    finish(fig,'01_location_heatmaps','Exploration games only. Catcher-view horizontal coordinates and batter-normalized height. All pitches, including swings and HBP, enter state denominators; automatic calls and pitchouts are excluded. Shared scales across state panels. The displayed rounded boundary uses median training zone height for illustration; every analytic distance uses that pitch\'s actual ABS bounds. Differences are descriptive and cannot identify targeting or intent.')
    effects=read('adjusted_effects');a=effects[effects.term.eq('zero_vs_one')&effects.outcome.eq('outside2')].copy()
    fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained')
    labels=['Raw zero minus one','Pitcher FE + context','Pitcher-game FE + context','Pitcher-game FE; omit pitch type','Pitcher-game FE; context support only']
    for i,r in enumerate(a.itertuples()):ax.errorbar(r.estimate*100,i,xerr=1.96*r.se*100,fmt='o',color=COLORS[0],capsize=4)
    ax.axvline(0,color='.4',ls=':');ax.axvspan(-1,1,color='.5',alpha=.08)
    ax.set(yticks=range(len(a)),yticklabels=labels[:len(a)],ylim=(len(a)-.5,-.5),xlabel='Zero minus one: just-outside share (percentage points)',title='The location association depends on the comparison\nTwo-way game/pitcher 95% intervals; shaded ±1 pp planning yardstick')
    finish(fig,'02_adjusted_associations','Just outside means 0<signed distance<=2 inches from rounded ball-center decision boundary. All fixed models shown; strongest planned joint support restriction is empty and has no estimate. The final context-only diagnostic has 90,369 pitches and does not repair lack of joint within-pitcher-game/context support. Effects are conditional observational associations. Shading is a planning convention, not an equivalence test.')
    e=read('event_windows_10');pairs=read('event_matches_10_first_loss');ef=read('event_effects');ef=ef[ef.k.eq(10)&ef.control.eq('first_loss')&ef.outcome.eq('outside2')]
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained');idx=e.set_index('event_id');positions=np.arange(4)
    for ids,label,color in [(pairs.treated,'Exhaustion (1→0)',COLORS[2]),(pairs.control,'Matched first loss (2→1)',COLORS[0])]:
        rows=idx.loc[ids];values=[rows[f'bin{j}_outside2'].mean() for j in range(4)];axes[0].plot(positions,np.array(values)*100,'o-',color=color,label=label)
    axes[0].set(ylabel='Just-outside share (%)',title=f'Balanced ±10-pitch windows: {len(pairs)} pairs');axes[0].legend(fontsize=9)
    for j in [0,2,3]:
        r=ef[ef.contrast.eq(f'bin{j}_minus_bin1')].iloc[0];axes[1].errorbar(j,r.estimate*100,yerr=(r.ci_high-r.estimate)*100,fmt='o',capsize=4,color=COLORS[2])
    axes[1].plot(1,0,'o',color='.5');axes[1].axhline(0,color='.5',ls=':');axes[1].set(ylabel='Matched difference in changes (pp)',title='Relative to pitches −5…−1; clustered t intervals')
    for ax in axes:ax.set(xticks=positions,xticklabels=['−10…−6','−5…−1','+1…+5','+6…+10'],xlabel='Delivered pitches relative to review');ax.axvline(1.5,color='.7',ls='--');ax.grid(axis='y',alpha=.12)
    fig.suptitle('The clean event-study sample is too small to diagnose an inventory response\nAnchor pitch excluded; same pitcher and half throughout; only 7 unique first-loss controls',fontsize=13)
    finish(fig,'03_exhaustion_event_study','Ten treated events matched to seven first-loss controls with replacement. Both curves use exactly the same balanced pairs across bins; left panel shows raw means without inferential bands. Right panel aggregates reused controls before game/pitcher covariance and uses t intervals with six degrees of freedom. Baseline bin is zero by construction. The pre-event contrast is imprecise and does not validate parallel trends. The ±5 analysis retains 104 matched pairs but cannot resolve pretrends across multiple bins. Selection and exhaustion remain endogenous.')
    # A fourth figure makes support failure visible rather than hiding it in prose.
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    c=read('composition_by_inventory');inn=c[c.variable.eq('inning')].copy();inn['intlevel']=inn.level.astype(int);inn=inn.sort_values('intlevel')
    for state,color in zip([2,1,0],COLORS):axes[0].plot(inn.intlevel,inn['share'+str(state)],'o-',color=color,label=f'{state} left')
    axes[0].set(xlabel='Inning',ylabel='Share of inventory-state pitches',title='Zero inventory is concentrated late');axes[0].legend();axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    counts=[27702,22936,2849,0];axes[1].barh(range(4),counts,color=[COLORS[2],COLORS[0],COLORS[1],'.7'])
    axes[1].set(yticks=range(4),yticklabels=['All zero pitches','Context support','+ same pitcher-game (first pass)','Joint iterative support'],title='Comparable zero-state observations',xlabel='Exploration pitches');axes[1].invert_yaxis()
    for j,n in enumerate(counts):axes[1].text(n+300,j,f'{n:,}',va='center',fontsize=9)
    axes[1].set_xlim(0,33000)
    finish(fig,'04_composition_and_support','Exact context uses inning, count, pitch family, handedness, score group and starter status; cells require >=10 pitches and >=5 games per state. Adding >=5 pitches per state within pitcher-game leaves 2,849 zero pitches on the first pass, but the remaining cells then lack joint support and the next pass removes all observations. This is the result under these declared thresholds, not proof that every possible observational estimand is unidentified.')

def reports():
    d=read('descriptive_metrics');ef=read('adjusted_effects');events=read('event_effects');sp=read('support_samples');ov=read('identity_overlap');onsets=read('onset_summary');quality=json.loads((OUT/'quality_checks.json').read_text())
    main=pp_table(ef[ef.term.eq('zero_vs_one')&ef.outcome.eq('outside2')][['model','estimate','ci_low','ci_high','games','pitchers','detectable_80']]);save('primary_summary_pp',main)
    eventtable=pp_table(events[events.outcome.eq('outside2')&events.contrast.eq('post_minus_pre')][['k','control','estimate','ci_low','ci_high','pairs','unique_controls','df']]);save('event_summary_pp',eventtable)
    counts=read('counts_tracked_location');ex=counts[counts.split.eq('exploration')][['bat_inventory','pitches','games','pitchers']]
    q=pd.read_pickle(OUT/'location_sample.pkl.gz');whitelist(q);q=q[q.split.eq('exploration')].copy()
    q['distance_bin']=pd.cut(q.distance,[-np.inf,-6,-3,-2,-1,0,1,2,3,6,np.inf],right=True)
    hist=q.groupby(['bat_inventory','pitch_type','count','distance_bin'],observed=True).size().rename('pitches').reset_index()
    hist['share_within_state_type_count']=hist.pitches/hist.groupby(['bat_inventory','pitch_type','count']).pitches.transform('sum')
    save('distance_distributions_by_type_count',hist)
    md('feasibility_report',f'''# Pitch location after opposing ABS challenge exhaustion

**Decision: the precise question appears more distinct than our optimization and season-learning candidates, but this analysis does not support committing to it as the final project. Move beyond the current ABS hypotheses rather than selecting the positive coefficient from one model.** There is a plausible contribution, a substantial descriptive sample, and a baseball-interpretable signal in one comparison. Joint overlap and event-study precision are the obstacles; statistical significance alone does not resolve them.

## Originality

The potential contribution is narrow: **does the distribution of pitches offered change when the batting team moves from one remaining challenge to none?** This studies an opponent response to lost review availability, including the possibility that the opportunity stream itself changes. It is different from choosing which recorded calls to challenge, identifying perceptual learning, or evaluating optimal policies on a fixed sequence.

The targeted audit found no direct study of this exact exhaustion/location contrast among the papers and additional searches reviewed. That is a provisional novelty finding, not proof of first discovery. Cho and Lee already study KBO pitchers reallocating pitch locations after full ABS adoption; therefore “pitchers adjust to automated zones” is not new. Our possible distinction is within-game loss of an opposing team's review option under human initial calls. See the [literature audit](literature_originality_audit.md), with direct sources and searched terms.

## Sample size is not comparability

Only the original 603 training and 1,339 exploration games were queried. The earlier 49,593/985 zero-inventory count was a pre-split aggregate; it is not the allowable new sample. Across permitted games, there are 40,422 tracked zero-inventory pitches. Main results use exploration games only; training supplies categorical levels and geometry illustration, with no effect-based model selection.

{table(ex)}

Zero-state pitches average inning 7.34, compared with 6.17 at one and 4.12 at two. Starters account for 17.3%, 38.1% and 68.8%, respectively. Thus inventory and pitching role/game progression are strongly associated. Count, pitch type, handedness, score, and pitcher composition are all tabulated in [composition_by_inventory.csv](composition_by_inventory.csv).

There are 541 games and 496 pitchers observed at both zero and one. **Within the same pitcher-game, only 474 groups contain both states; 326 have at least five pitches in each.** Only 8,285 of the 27,702 zero-state pitches fall in pitcher-games with any one-state observations. Even these observations need not share the same count, inning or batter matchup.

Exact inning × count × pitch-family × batter-hand × score-group × starter contexts with at least 10 pitches and five games in each state retain 22,936 zero and 67,433 one pitches. Adding at least five observations per state within pitcher-game initially leaves 5,538 pitches. Requiring both conditions to continue holding after restriction removes all observations on the next pass. This is an honest failure of the declared joint-support rule, not a reason to relax the rule until a preferred estimate appears. It also does not prove that every coarser observational question is impossible.

![Composition and overlap](figures/04_composition_and_support.png)

## Preliminary location associations

The primary metric is the share of all delivered, tracked, non-pitchout pitches lying just outside the modeled ABS decision boundary, `0 < distance ≤ 2 inches`. Swings, takes and HBP are included; selecting only takes could confound pitch offerings with batter response. The signed distance uses the verified rounded, ball-radius-expanded geometry. Two inches was fixed before contrasts, using the earlier 1/2/3-inch sensitivity grid; all widths and regulation-radius endpoints are reported.

Raw just-outside shares are 11.50% at two challenges, 11.42% at one, and 11.20% at zero. Near-boundary shares on either side are 24.17%, 24.05% and 23.75%. Raw differences do not suggest a large increase in edge use.

All effects below are **zero minus one, in percentage points**, with two-way game/pitcher clustered 95% intervals. Controls include count, exact inning, pitch type, batter hand, zone height, outs/bases, score, month, batting team, fielding inventory, starter status, and pitcher-game workload.

{table(main)}

The season-level within-pitcher estimate is −0.13 pp [−0.63, +0.36]. The pitcher-game estimate is +1.33 pp [+0.32, +2.34], about one extra just-outside pitch per 75 pitches if taken literally. Omitting pitch type changes it little. However, the context-supported pitcher-game diagnostic is +1.37 pp [−0.28, +3.01], and the strongest planned joint sample has no estimate. These differences reflect different comparisons and model dependence, not a vote in which the significant model wins.

The primary within-pitcher model shows no clear horizontal, vertical or corner concentration. The pitcher-game model has a positive corner component, but no clear overall near-boundary increase. In the context-only sample, the near-boundary share actually falls by about 3.47 pp. All spatial outcomes and sensitivities are retained; isolated secondary intervals are not separate discoveries. There is no stable evidence of a coherent edge-targeting response across the planned comparisons.

![Raw heatmaps](figures/01_location_heatmaps.png)

![Adjusted associations](figures/02_adjusted_associations.png)

## Events: the cleaner comparison is much smaller

Exploration games contain 714 regulation team-exhaustion events: 403 initiated by batters and 311 by defenders. Because inventory is shared across roles, defensive losses also change later batting inventory. They are counted in the broad analysis, but not treated as immediate batting-review events; the opposing pitcher is not pitching to that team at the depletion moment.

The event study uses failed batter reviews, compares second losses (1→0) with first losses (2→1), and excludes the review pitch itself. The pitcher and half-inning must remain unchanged, every delivered slot must be tracked/eligible, and no other challenge may occur in the window. Matching uses fixed context rules, nearest inning within one, and deterministic tie breaks; controls may be reused, with their dependence retained.

{table(eventtable)}

Only 109 exhaustion events have clean ±5-pitch windows; 104 match first-loss controls, using 44 unique controls. The matched change is −0.96 pp [−7.35, +5.43], too imprecise to distinguish a modest response. Clean ±10-pitch windows retain just 12 exhaustion events, with 10 matches and seven unique first-loss controls. The pre-event contrast is +20 pp [−7.91, +47.91]; it neither establishes nor rules out pretrends. The longer-window estimate changes markedly with comparator and should not be treated as credible identification.

![Event study](figures/03_exhaustion_event_study.png)

## Alternative explanations and scientific value

Pitcher replacement, fatigue, opponent/batter turnover, count progression and late-game tactics remain relevant. Far-outside (>6 inches) and deep-inside (<−3 inches) shares provide location-specificity checks, but they are not guaranteed unaffected negative-control outcomes. Successful batter reviews with one challenge left provide a second comparator; they change the count/call and reveal different information, so they are not randomized controls. [Event context changes](event_context_changes.csv) show a particularly large 23.85 pp difference in the before/after fastball-share change between the ±5 exhaustion and first-loss samples. The fixed matching rule therefore does not balance changing pitch composition, even with the same pitcher throughout each window. That is additional evidence against interpreting the event coefficient as an isolated inventory response.

The challenge-triggering pitch has pre-loss inventory and is selected for unusual perceived location. Event windows exclude it, but broad inventory models include it as part of the offered-pitch distribution. Regression to the mean and challenge selection remain possible explanations. A failed review does not randomize exhaustion, and an event-study discontinuity cannot establish intention or a causal response.

One percentage point—one extra just-outside pitch per 100 delivered pitches—is the fixed planning yardstick. It is interpretable but not a validated run/win threshold. The positive pitcher-game coefficient reaches that scale, while its event-study counterpart is much too noisy and the joint-support comparison is unavailable. We cannot separate an actual strategic response from ordinary pitching changes convincingly enough here.

## Recommendation

This could support an honest exploratory paper about **how estimates of the inventory/location association depend on pitcher turnover and support**. A precise absence of a boundary-specific response would also be scientifically interesting. The current results establish neither a robust strategic shift nor a precise null across defensible comparisons. For an originality-led final STC 220 project, the combination of endogeneity, failed joint support and sparse clean events is too limiting. **Do not commit to a final proposal; move beyond these ABS hypotheses.** No new search for favorable widths, controls or subgroups is warranted.

All prior artifacts are preserved. No reserved-game records were read, no final evaluation was run, and no confirmatory ownership or protocol was changed. See [methods and quality](methods_and_quality.md), [preliminary tables](preliminary_results.md), and [verification](verification_report.md).
''')
    md('literature_originality_audit','''# Literature and originality audit — 13 November 2026

The precise candidate is an association between the opponent batting team's loss of its last review option and the location distribution of subsequent pitches. It does not equate measured locations with intended targets.

| Prior work | What it studies | Distinction and constraint |
|---|---|---|
|[Pipping-Gamón et al., Challenge or Pass?](https://arxiv.org/html/2610.39452v1), methods and §6.2|Dynamic challenge allocation, valuing corrections along the recorded sequence; limitations acknowledge later pitches may change.|The reviewed paper does not estimate pitch-location responses to opposing inventory exhaustion. Our candidate concerns the opportunity stream rather than which calls to challenge.|
|[Pathak, Spending a Scarce Option](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf), §§5, 9, 11, limitations|Noisy-observation policy, within-season behavior, umpire adjustment; opportunity environment is modeled as exogenous.|The reviewed full text does not estimate opposing zero-inventory/location changes. Testing the fixed-opportunity assumption is a potential contribution; we cannot claim an equilibrium or causal effect.|
|[Lee et al., When the Strike Zone Becomes Algorithmic](https://arxiv.org/html/2609.25525v1), RQ1–3 and §6.2.3|Umpire boundaries/feedback and challenge decisions, including one versus two challenges.|Its inventory comparison concerns challenge use with an available review, rather than all pitches offered when opposing review is exhausted.|
|[Cho and Lee, Who Gains When the Umpire Is a Machine?](https://arxiv.org/html/2610.27576v1), §§4.2, 5.2|KBO full-ABS adoption, pitcher reallocation toward changed call values and vertical movement.|Pitcher response to automation is already studied. A within-game loss of selective review under MLB human initial calls is a different institutional contrast; causal assumptions remain unresolved.|
|[Lee, Han and Ko, KBO gray-zone analysis](https://www.nature.com/articles/s41598-025-28142-y), [accessible full preprint](https://arxiv.org/html/2407.15779v2)|Human versus automated decision patterns, zone differences and player adaptation across KBO seasons.|Useful geometry/adaptation precedent; not an opponent-inventory exhaustion design. Publisher redirect was inaccessible, so its full preprint was read.|

The contribution would therefore be narrower than “ABS changes pitching strategy”: an opportunity-denominator study of location associations around a within-game change in an opponent's review option, with explicit overlap and pitcher-continuity checks. The KBO gray-zone paper's Analysis III already compares pitch-type/arrival-region frequencies at 2–2 counts across seasons, so boundary-specific pitcher adjustment is not itself a new contribution. Broad adaptation, count-dependent calls, player challenge selection and optimal allocation are not novel claims.

Additional web searches used combinations of `ABS pitch location no challenges`, `pitcher exhaustion ABS study`, `pitch location challenge inventory`, `pitchers challenges remaining location`, and `pitching challenge exhaustion baseball`. These returned policy/eligibility analyses, official documentation and descriptive commentary, but no direct empirical exhaustion/location design in the inspected primary sources. The [SABR 2026 research program](https://sabr.org/analytics/2026-photos-2) includes reinforcement-learning challenge allocation, also distinct from this location outcome. Search coverage is finite and terminology varies; absence from this focused review is not proof of universal novelty.

The [official ABS rules](https://baseballsavant.mlb.com/abs) define shared team inventory and review mechanics. [Statcast documentation](https://baseballsavant.mlb.com/csv-docs) defines 2026 mid-plate locations and ABS zone bounds. Neither observed locations nor an inventory coefficient identifies a pitcher's intended target. All literature was read as prior art; no external 2026 game/player data or published estimates entered the analysis.

**Originality verdict:** provisionally distinct at this narrow estimand, with clear precedents. **Project verdict:** novelty alone cannot repair the comparability and event-study limitations documented in the feasibility report.
''')
    spatial=pp_table(ef[ef.term.eq('zero_vs_one')&ef.outcome.isin(['edge2','horizontal_outside2','vertical_outside2','corner_outside2','far_outside','deep_inside'])][['model','outcome','estimate','ci_low','ci_high']])
    md('preliminary_results',f'''# Preliminary statistical results

Every new effect is exploratory and restricted to the 1,339 exploration games. Training games define categorical levels; geometry and sensitivity widths were fixed before effects. Percent/proportion effects below are percentage points. Inferences are conditional on the stated models and samples.

## Main just-outside contrast

{table(main)}

The planned strict comparable sample is empty. The context-only diagnostic was added because of that support failure and is labeled as such in `support_diagnostic_note.json`; it is not a replacement primary specification. The raw estimate uses only 0/1 observations, whereas full fixed-effect fits include all three states and estimate both zero-versus-one and two-versus-one indicators.

## Boundary concentration and specificity

{table(spatial)}

The horizontal, vertical and corner shares sum to the just-outside share. Signed distance, absolute horizontal inches and normalized vertical height are in [adjusted_effects.csv](adjusted_effects.csv). These are secondary outcomes, with no family-wise confirmatory claims. A near-boundary decrease in the supported diagnostic is not evidence for the original edge-targeting mechanism merely because its interval excludes zero.

## Event comparisons

{table(eventtable)}

The ±5 first-loss comparison is the short-window contrast with useful event counts, but has no multi-bin pretrend assessment. The ±10 figure displays the very small sample rather than concealing it. Intervals use clustered t critical values with the smaller treated-game/control-game/pitcher count minus one degrees of freedom; this remains an approximation under matching and few independent controls. Full pre-bin contrasts and secondary outcomes are in [event_effects.csv](event_effects.csv).

## Prespecified geometry sensitivities

{table(pp_table(read('geometry_sensitivities').query("term=='zero_vs_one'")[['radius','outcome','estimate','ci_low','ci_high']]))}

Because the strict sample is empty, these sensitivities use the explicitly labeled context-only population. They do not certify joint overlap. Every radius/width combination is retained; none replaces the 2-inch primary metric. Family-specific results are in [family_effects.csv](family_effects.csv). State/type/count summaries are in [location_by_type_count.csv](location_by_type_count.csv), with detailed signed-distance histograms in [distance_distributions_by_type_count.csv](distance_distributions_by_type_count.csv). Bins use the same fixed 1/2/3-inch boundaries and 6-inch far-outside cutoff.
''')
    md('methods_and_quality',f'''# Methods, data quality and limits

## Access and preservation

Preparation selects explicit permitted game IDs in every database query, opens SQLite read-only with `query_only=ON`, and reuses `abs_inventory.reconstruct`. It reconciles team challenge counts to permitted `abs_games`, rejects inconsistent logs, and checks all 273,270 previously validated opportunity keys/inventories. Reserved IDs are read only as split metadata to reject access. Full-season pitch audit files are never opened.

Before work, all earlier project files were fingerprinted using size/mtime; earlier code and narrative files additionally have SHA256 hashes. Raw pitch-record artifacts are not opened merely to hash them. Protection checks run before and after each analysis stage. This guards preservation, while whitelist logs document data access. No reserved evaluation function exists.

## Population and measurement

Use regulation innings 1–9, delivered non-pitchout pitches, finite x/z and valid ABS bounds. Include all pitch outcomes, including HBP. Missing geometry removes 199 exploration delivered pitches before pitchout exclusion. The tracked sample has no missing pitcher, pitch-type or batter-hand values. The original 49,593/985 count included all initial Phase 1–2 games; permitted raw-delivery and tracked counts are saved separately, without re-reading those excluded games.

For each pitch, use the signed Euclidean distance to the 17-inch rectangle Minkowski-expanded by radius 1.45 inches, with rounded corners; positive means outside. The `abs_geometry` implementation is reused from the verified trajectory project. Horizontal/vertical/corner sectors use the nearest boundary normal, and absolute horizontal inches and batter-normalized height are separate continuous outcomes. Thresholds 1, 2 and 3 inches and radius endpoints `9/(2*pi)`, `9.25/(2*pi)` are fixed, not chosen by results. The primary ±2-inch/just-outside metrics do not exclude a gray band.

On {quality['geometry_review_n']:,} permitted tracked reviewed pitches, there are {quality['geometry_review_disagreements']} reconstructed-versus-final-call disagreements, including {quality['geometry_disagreements_beyond_half_inch']} beyond half an inch. Reviewed-pitch agreement is a selected measurement check, not universal ground truth on unreviewed calls. Tracking uncertainty and observed location versus intended target remain material. No authoritative per-pitch position-player status or technical-outage flag is available; remaining inventory is not identical to legal availability. Blowout pitching and pitcher eligibility can therefore confound the relation. No speed-based legal classifier is invented.

## Fixed-effect calculations

Fit separate linear regressions for each outcome, with inventory 1 as the reference, and 0/2 indicators. Nuisance categorical levels come only from training games, with an explicit missing/other category. Within-pitcher and within-pitcher-game regressions subtract group means from both design and outcome. Pitcher-game absorbs game conditions that are constant for a pitcher appearance, but cannot absorb changing count, fatigue or opponents. The exact contexts are additive controls rather than saturated interactions; the support audit makes this extrapolation visible.

The controlled linear equations include exact count, inning, pitch type, batter hand, outs, base occupancy, clipped batting score difference, month, batting team, fielding inventory, starter proxy, workload/100 and its square, and ABS zone height. Pitching hand is constant within pitcher and absorbed. Batter characteristics are represented by hand, zone height and batting team; batter identity/skill is not fully controlled. Pitch type can be part of a strategic response, so the specified no-type sensitivity is also reported. Workload, count and score can themselves be affected by earlier review decisions: coefficients describe conditional associations, not total causal effects.

The cross-product pseudoinverse removes purely algebraic redundancy using a fixed eigenvalue tolerance. Rank/conditioning are saved. CR1 covariance clusters by game plus pitcher minus the game×pitcher intersection, with residual degrees of freedom accounting for absorbed groups. Report game-only and pitcher-only SEs alongside the joint SE. Normal 95% intervals and approximate `2.8*SE` detectable magnitudes are planning calculations, not post-hoc achieved power. No p-values are used to select a model. Functional-form and unmeasured-confounding uncertainty are not captured by these intervals.

## Support failure is a result

Contexts require >=10 observations and >=5 distinct games per state at exact inning/count/family/hand/score-group/starter. Score groups are batting minus fielding score below −2, within ±2, above +2. Joint support additionally requires >=5 pitches per state within pitcher-game, iterated until all retained restrictions hold. The first pass leaves 5,538 pitches; the second leaves zero. That failure is preserved. A context-only FE diagnostic and its fixed geometry sensitivities are explicitly supplemental and do not replace a winning primary specification. Family estimates use that same population with >=200 pitches per state; they are sparse exploratory diagnostics.

## Event design and uncertainty

An anchor is a failed batting-team challenge from inventory 1 (exhaustion), a failed batting-team challenge from 2 (first-loss control), or a successful batting-team challenge from 1 (alternative control). The anchor keeps its pre-pitch inventory and is omitted. Windows follow actual delivered slots; missing/excluded pitches, a different pitcher, a half-inning boundary or another review reject the whole window. There is no bridging of substitutions or missing tracking. Event selection is stringent and conditions on pitcher continuation; this changes the target population.

Match with replacement on inning phase, two-strike flag, at-least-two-balls flag, score group and starter status, then nearest exact inning within one, breaking ties by event ID. Treated and control games must differ. This coarse rule does not balance exact count, anchor location, batter skill or pitcher quality and is not random assignment. Saved context-change diagnostics show residual composition changes. First losses may change psychology or strategy too, and successful reviews change the ruling/count: neither control guarantees a valid counterfactual.

Compute equal-treated-event averages of pre/post changes and matched differences. Control reuse is summed at its source event before game/pitcher/intersection clustering. For event intervals use a t critical value with `min(treated games, control games, pitchers)-1` degrees of freedom. This small-cluster safeguard was chosen for interval calculation, without selecting point estimates. Negative multiway variance is reported as unavailable rather than a zero-width interval. Zero empirical variance in a tiny secondary cell is not evidence of equivalence. Matching and window selection are held fixed; causal uncertainty is unresolved.

## Interpretation

A just-outside pitch can be a miss, a chase pitch or an intentional target; its baseball value depends on count, pitch quality and the batter. The 1 pp yardstick is a transparent planning convention, not an estimated run value. No run-gain, optimality, intent or causal claim follows from these analyses. Absence of a robust association is not proof of no behavioral response, especially under restricted overlap.
''')
    md('README','''# Pitch-location / opposing ABS exhaustion feasibility

**Recommendation: do not commit to this as the final project.** The narrow question appears provisionally distinct, but estimates depend on the comparison and clean event support is poor. No final proposal was written.

- [Feasibility, overlap and recommendation](feasibility_report.md)
- [Literature and originality audit](literature_originality_audit.md)
- [Preliminary estimates and all geometry sensitivities](preliminary_results.md)
- [Methods and data quality](methods_and_quality.md)
- [Independent verification](verification_report.md)
- [Frozen exploratory design](analysis_design.json), [support-driven diagnostic note](support_diagnostic_note.json), [query ledger](query_ledger.json)
- [Raw delivery counts](counts_raw_delivered.csv), [tracked counts](counts_tracked_location.csv), [identity overlap](identity_overlap.csv), [support samples](support_samples.csv)
- [Adjusted effects](adjusted_effects.csv), [event effects](event_effects.csv), [event context changes](event_context_changes.csv)
- [Heatmaps](figures/01_location_heatmaps.png), [adjusted estimates](figures/02_adjusted_associations.png), [event study](figures/03_exhaustion_event_study.png), [composition/support](figures/04_composition_and_support.png)

All four figures have SVG and PNG versions with text captions. All new artifacts are isolated here and in `analysis/pitcher_location/`. Preparation queries only the frozen 603 training and 1,339 exploration IDs. Earlier pitch-record artifacts containing reserved games are never opened. No reserved evaluation, final protocol freeze, proposal commitment or ownership change occurs.

## Reproduce from repository root

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/pitcher_location/prepare.py
analysis/.venv/bin/python analysis/pitcher_location/analyze.py
analysis/.venv/bin/python analysis/pitcher_location/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/pitcher_location -p 'test_*.py'
analysis/.venv/bin/python analysis/pitcher_location/verify.py
```

Dependencies are pinned in `requirements.txt`. SQLite source metadata, permitted IDs, sample hashes and preservation checks are saved. No new internet data are needed to reproduce numerical results; primary literature URLs are in the audit. Container metadata such as gzip timestamps or image software versions can vary, while tabular results should reproduce within floating-point tolerance.
''')
    (OUT/'requirements.txt').write_text('\n'.join(n+'=='+importlib.metadata.version(n) for n in ['numpy','pandas','scipy','matplotlib','tabulate'])+'\n')
    jsave('source_manifest',dict(access_date='2026-11-13',primary_sources=['https://arxiv.org/html/2610.39452v1','https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf','https://arxiv.org/html/2609.25525v1','https://arxiv.org/html/2610.27576v1','https://www.nature.com/articles/s41598-025-28142-y','https://arxiv.org/html/2407.15779v2','https://baseballsavant.mlb.com/csv-docs','https://baseballsavant.mlb.com/abs','https://sabr.org/analytics/2026-photos-2'],kbo_access='Publisher redirect inaccessible; full v2 preprint read, especially Analysis III and per-player limitations.',external_2026_data_imported=False,novelty_claim='Focused audit found no direct opposing-inventory exhaustion/location design; not a claim of exhaustive novelty.',reserved_records_accessed=False))
if __name__=='__main__':
    protect();reports();figures()
    jsave('package_manifest',dict(code_hashes={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'analysis/pitcher_location').glob('*.py')},reports={p.name:sha(p) for p in OUT.glob('*.md') if p.name!='verification_report.md'},figures=sorted(p.name for p in FIG.glob('*.png')),reserved_records_accessed=False,final_evaluation_executed=False))
    protect();print('Generated four figures and feasibility/literature/methods reports; no proposal.',flush=True)
