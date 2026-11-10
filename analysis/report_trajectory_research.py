"""Create empirical figures, a labeled schematic, and the requested reports."""
from pathlib import Path
import json
import os
import hashlib
import numpy as np
import pandas as pd
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'analysis/.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.special import expit
from trajectory_models import Features
from inspect_abs import markdown,write_json

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/trajectory_research';FIG=ROOT/'figures/trajectory_research'
COLORS={'Batter':'#246f80','Defense':'#9a526d'}
LABELS={'Location_context':'Location/context','Primary_type_speed':'+ type and speed (primary)',
    'Player_shrinkage':'+ player shrinkage','Richer_location':'Richer location basis','Weaker_ridge':'Weaker ridge',
    'Exclude_uncertain_half_inch':'Exclude closest 0.5 inch','Radius_min':'Minimum modeled radius','Radius_max':'Maximum modeled radius',
    'Plane_minus_0p2ft':'Plane sensitivity -0.2 ft','Plane_plus_0p2ft':'Plane sensitivity +0.2 ft',
    'Include_corners':'Include corners','Uncertainty_10_90':'Uncertainty 10-90%',
    'Exclude_possible_position':'Exclude possible position pitching','Correct_initial_calls':'Correct-call subset',
    'Catcher_attempts_only':'Catcher attempts only','Horizontal_angle':'Horizontal approach angle',
    'Vertical_angle':'Vertical approach angle','Late_direction_change':'Last-10-ft direction change',
    'Reported_pfx_x':'Reported horizontal movement','Reported_pfx_z':'Reported vertical movement'}


def read(name):return pd.read_csv(OUT/(name+'.csv'))
def js(name):return json.loads((OUT/(name+'.json')).read_text())


def literature():
    # Targeted primary-source review; no claim that a search establishes priority.
    entries=[
        dict(title='Lessons from the First Half: Examining The ABS Challenge',authors='Liam Wilson',year=2026,
            url='https://replacementlevelrighty.substack.com/p/lessons-from-the-first-half-examining',status='Independent analysis; not peer reviewed',
            location_control='Zone categories and signed-distance/severity analyses; not the present continuous normal-direction design',
            relevance='Already asks whether movement and pitch types relate to challenges. Reports that coarse outcome patterns are largely explained by location. Our proposed contribution must be narrower than the broad movement question.'),
        dict(title='When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review',
            authors='Kichang Lee, Gyeongmin Han, Sungmin Lee, JeongGil Ko',year=2026,url='https://arxiv.org/abs/2609.25525',status='Preprint',
            location_control='Explicit zone-relative geometry, opportunity denominators and out-of-sample information models',
            relevance='Closest academic ABS decision study. The inspected methods do not report this boundary-normal trajectory increment; the observable-information feature specification is not detailed enough to exclude every overlap.'),
        dict(title='The psychophysics of home plate umpire calls',authors='Kevin S. Flannagan, Brian M. Mills, Robert L. Goldstone',year=2024,
            url='https://doi.org/10.1038/s41598-024-52402-y',status='Scientific Reports',
            location_control='Flexible final-location strike-zone response and contextual covariates',
            relevance='Models umpire judgment and distinguishes perceptual consistency from contextual bias. It does not study 2026 player challenge attempts or this incremental approach-direction measurement.'),
        dict(title='Transitions between Central and Peripheral Vision Create Spatial/Temporal Distortions: A Hypothesis Concerning the Perceived Break of the Curveball',
            authors='Arthur Shapiro, Zhong-Lin Lu, Chang-Bing Huang, Emily Knight, Robert Ennis',year=2010,
            url='https://doi.org/10.1371/journal.pone.0013296',status='PLOS ONE',
            location_control='Controlled visual-motion stimuli, not location-matched MLB challenge data',
            relevance='Supplies a plausible perceptual motivation, not evidence that an observed ABS association is a visual illusion.'),
        dict(title='The temporal structure of multiple visuomotor processes in baseball batting: insights from a virtual reality system',
            authors='Naoki Saijo, Takehiro Fukuda, Makio Kashino',year=2025,
            url='https://doi.org/10.3389/fpsyg.2025.1514301',status='Frontiers in Psychology',
            location_control='Controlled trajectory visibility/occlusion in a professional-batter VR task',
            relevance='Examines timing, swing decisions and adjustment using controlled flight information. It does not measure MLB ABS review requests.'),
    ]
    write_json(OUT/'literature_sources.json',entries)
    table=pd.DataFrame([dict(Study=f"[{e['title']}]({e['url']}) ({e['authors']}, {e['year']}; {e['status']})",
        Final_location_or_control=e['location_control'],Relationship_to_this_project=e['relevance']) for e in entries])
    text='# Targeted novelty review\n\n'+markdown(table)+"\n\nThe broad idea that pitch movement and judgment interact is established, and movement/challenge associations have already been discussed. A potentially distinctive undergraduate contribution is the physically defined local normal-direction variable, verified 2026 mid-plate geometry, opportunity rather than challenge-only denominators, within-type contrasts, and frozen-game prediction comparison. This search does not establish that no one has done the same analysis. Avoid a first-ever claim; check the closest preprint's supplement/code before asserting priority.\n\nTechnical sources: [Statcast field definitions](https://baseballsavant.mlb.com/csv-docs), [ABS opportunity rules](https://baseballsavant.mlb.com/abs-metrics-documentation), [Nathan, Determining Pitch Movement from PITCHf/x Data](https://baseball.physics.illinois.edu/Movement.pdf), [nine-parameter model documentation](https://baseball.physics.illinois.edu/PitchFX_9P_Model-4.pdf). The legacy model explains coordinate and average-acceleration conventions; internal 2026 position checks are needed rather than assuming its fitted path is an exact optical trajectory.\n"
    (OUT/'literature_review.md').write_text(text)


def diagnostic_tables(f):
    coverage=[];degrees=[];signs=[]
    for role in ['Batter','Defense']:
        s=f[f.primary&f.common_support&f.role.eq(role)].dropna(subset=['release_speed','pitch_type'])
        tr,te=s[s.split.eq('training')],s[s.split.eq('exploration')]
        for field in ['pitcher','batter' if role=='Batter' else 'catcher']:
            counts=tr[field].value_counts();levels=set(counts[counts>=20].index)
            coverage.append(dict(role=role,identifier=field,encoded_ids=len(levels),training_rows_encoded_fraction=tr[field].isin(levels).mean(),evaluation_rows_encoded_fraction=te[field].isin(levels).mean()))
        builder=Features(tr,type_speed=True)
        meta=js('primary_model_'+role.lower())
        assert np.allclose(builder.mean,meta['feature_mean'])
        x=builder.transform(tr);beta=np.array([meta['coefficients'][n] for n in builder.names]);p=expit(x@beta)
        gram=(x.T@x.multiply((p*(1-p))[:,None])).toarray();penalty=np.diag([0]+[10]*(x.shape[1]-1))
        edf=float(np.trace(np.linalg.solve(gram+penalty,gram)))
        degrees.append(dict(role=role,coefficients=x.shape[1],effective_df=edf,training_attempts=int(tr.attempt.sum()),training_opportunities=len(tr)))
        for cell,sub in tr.groupby('support_cell'):
            signs.append(dict(role=role,cell=cell,sector=sub.sector.iloc[0],n=len(sub),outward=int(sub.approach_out.gt(0).sum()),inward=int(sub.approach_out.lt(0).sum())))
    pd.DataFrame(coverage).to_csv(OUT/'player_adjustment_coverage.csv',index=False)
    pd.DataFrame(degrees).to_csv(OUT/'primary_effective_df.csv',index=False)
    pd.DataFrame(signs).to_csv(OUT/'local_direction_sign_support.csv',index=False)


def figures(f):
    FIG.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
    def save(fig,name):
        fig.savefig(FIG/(name+'.png'),dpi=200,bbox_inches='tight')
        fig.savefig(FIG/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    samples=read('sample_counts');common=read('common_support_sample');effects=read('marginal_effects');metrics=read('predictive_performance')
    fig,axes=plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
    stages=['all_eligible','primary_region'];labels=['All inventory-supported takes','Valid uncertainty region','Common geometry support']
    values={}
    for role in ['Batter','Defense']:
        n=samples[samples.split.eq('exploration')&samples.role.eq(role)].set_index('sample')
        c=common[common.split.eq('exploration')&common.role.eq(role)].iloc[0]
        values[role]=[n.loc[k,'opportunities'] for k in stages]+[c.opportunities]
    for j,role in enumerate(['Batter','Defense']):
        x=np.arange(3)+(j-.5)*.35
        axes[0].bar(x,values[role],.35,label=role,color=COLORS[role])
        for pos,n in zip(x,values[role]):axes[0].text(pos,n,f'{int(n):,}',ha='center',va='bottom',fontsize=8)
    axes[0].set(yscale='log',xticks=range(3),xticklabels=['All opportunities','Uncertainty region','Common support'],ylabel='Exploration opportunities (log scale)',title='Sample availability by decision side',ylim=(1000,230000))
    axes[0].tick_params(axis='x',labelrotation=10);axes[0].legend(frameon=False)
    actual=f[f.split.eq('exploration')&f.primary&f.common_support]
    for j,role in enumerate(['Batter','Defense']):
        array=[actual.loc[actual.role.eq(role)&actual.sector.eq(side),'approach_out'].to_numpy() for side in ['left','right','top','bottom']]
        bp=axes[1].boxplot(array,positions=np.arange(4)+(j-.5)*.3,widths=.25,showfliers=False,patch_artist=True,
            boxprops=dict(facecolor=COLORS[role],alpha=.6),medianprops=dict(color='white'))
    axes[1].axhline(0,color='.5',lw=1)
    axes[1].set(xticks=range(4),xticklabels=['Left','Right','Top','Bottom'],ylabel='Normal approach (inches outward / foot forward)',title='Observed approach variation by boundary')
    fig.suptitle('Trajectory feasibility · exploration games only',fontsize=13)
    save(fig,'figure_01_sample_availability')

    fig,axes=plt.subplots(1,2,figsize=(10,4.2),layout='constrained',gridspec_kw={'width_ratios':[1.5,1]})
    remaining=np.linspace(10,0,200);end=-.15
    outward=end-.16*remaining+.004*remaining**2
    inward=end+.16*remaining-.004*remaining**2
    axes[0].axhspan(-2,0,color='#edf3f4');axes[0].axhline(0,ls='--',color='#16324f',label='Ball-center ABS boundary')
    axes[0].plot(remaining,outward,color=COLORS['Defense'],lw=2,label='Outward approach at plate')
    axes[0].plot(remaining,inward,color=COLORS['Batter'],lw=2,label='Inward approach at plate')
    axes[0].scatter([0],[end],s=55,color='#16324f',zorder=5)
    axes[0].annotate('Same crossing location',(0,end),xytext=(3,-1.45),arrowprops=dict(arrowstyle='->'),fontsize=10)
    axes[0].set(xlim=(10.3,-.4),ylim=(-2,2),xlabel='Feet remaining to the ABS plane',ylabel='Normal displacement relative to boundary (inches)')
    axes[0].legend(frameon=False,fontsize=8,loc='upper left')
    axes[1].axis('off');axes[1].text(0,.9,'Position ≠ direction ≠ curvature',fontsize=12,fontweight='bold')
    axes[1].text(0,.73,'Primary measure:\n'+r'$12\,(n_x v_x + n_z v_z)/(-v_y)$'+'\n\nPositive: outward at the plate\nNegative: inward at the plate\n\nThe unit is inches of outward travel\nper foot of forward travel.\n\nEmpirical effects compare local\nwithin-pitch-type quartiles, not\nthese invented example paths.',va='top',fontsize=10)
    fig.suptitle('SCHEMATIC · not observed pitches; not to scale',fontsize=13)
    save(fig,'figure_02_trajectory_schematic')

    rates=read('observed_adjusted_rates')
    fig,axes=plt.subplots(1,2,figsize=(10.5,4),layout='constrained',sharey=True)
    for role,ax in zip(['Batter','Defense'],axes):
        r=rates[rates.role.eq(role)]
        observed=r[r.kind.eq('Observed')];adjusted=r[r.kind.eq('Adjusted')]
        ax.errorbar(observed.percentile,100*observed.rate,yerr=100*np.array([observed.rate-observed.ci_low,observed.ci_high-observed.rate]),fmt='o',capsize=3,color='.55',label='Observed bins')
        ax.plot(adjusted.percentile,100*adjusted.rate,'o-',color=COLORS[role],label='Adjusted primary model')
        ax.set(title=role,xlabel='Approach percentile within local geometry / pitch type',xticks=[10,25,50,75,90])
        ax.legend(frameon=False,fontsize=9)
    axes[0].set_ylabel('Challenge-attempt probability (%)')
    fig.suptitle('More outward approach, holding final location and context fixed\nObserved bins have different composition; adjusted curves use a common target',fontsize=12)
    save(fig,'figure_03_observed_adjusted_rates')

    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
    order=['Location_context','Primary_type_speed','Player_shrinkage','Richer_location']
    for ax,metric,title in zip(axes,['logloss','brier'],['Log-loss improvement','Brier-score improvement']):
        for offset,role in zip([-.12,.12],['Batter','Defense']):
            m=metrics[metrics.role.eq(role)&metrics.variant.isin(order)].set_index('variant').reindex(order)
            ax.errorbar(1000*m[metric+'_gain'],np.arange(4)+offset,
                xerr=1000*np.array([m[metric+'_gain']-m[metric+'_gain_ci_low'],m[metric+'_gain_ci_high']-m[metric+'_gain']]),fmt='o',capsize=3,color=COLORS[role],label=role)
        ax.axvline(0,color='.5',lw=1);ax.set(yticks=range(4),yticklabels=[LABELS[v] for v in order],title=title,xlabel='Baseline minus trajectory loss × 1,000 (positive is better)')
        ax.invert_yaxis()
    axes[0].legend(frameon=False)
    fig.suptitle('Held-out exploration prediction · paired game-bootstrap 95% intervals',fontsize=12)
    save(fig,'figure_04_predictive_performance')

    order=['Location_context','Primary_type_speed','Player_shrinkage','Richer_location','Exclude_uncertain_half_inch','Radius_min','Radius_max']
    fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained',sharex=True)
    for ax,role in zip(axes,['Batter','Defense']):
        e=effects[effects.role.eq(role)&effects.variant.isin(order)].set_index('variant').reindex(order)
        ax.errorbar(100*e.estimate,np.arange(len(e)),xerr=100*np.array([e.estimate-e.ci_low,e.ci_high-e.estimate]),fmt='o',capsize=3,color=COLORS[role])
        ax.axvline(0,color='.5',lw=1);ax.set(yticks=range(len(e)),yticklabels=[LABELS[v] for v in order],title=role,xlabel='Local Q75 minus Q25 challenge probability (percentage points)');ax.invert_yaxis()
    fig.suptitle('Approach-direction marginal effects · conditional game-clustered 95% intervals\nEach contrast stays within the same local geometry, handedness, and pitch type',fontsize=12)
    save(fig,'figure_05_marginal_effects')

    val=read('trajectory_position_validation');fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
    tr=val[val.split.eq('training')].sort_values('plane_y_ft')
    ax.bar(range(3),tr.median_error_in,color=['#9aa9b0','#246f80','#9aa9b0'])
    for i,r in enumerate(tr.itertuples()):ax.text(i,r.median_error_in,f'{r.median_error_in:.3f} in',ha='center',va='bottom')
    ax.set(xticks=range(3),xticklabels=['Back tip (y=0)','ABS midpoint (y=17/24 ft)','Front (y=17/12 ft)'],ylabel='Median release-based reconstruction discrepancy (inches)',title='Training-only internal trajectory consistency',ylim=(0,1.2))
    ax.tick_params(axis='x',labelrotation=8)
    save(fig,'figure_06_reconstruction_check')


def reports():
    samples=read('sample_counts');common=read('common_support_sample');types=read('within_type_effect_sample');missing=read('field_missingness')
    effects=read('marginal_effects');metrics=read('predictive_performance');joint=js('primary_predictive_test');interaction=js('role_interaction');measurement=js('measurement_summary')
    primary=effects[effects.variant.eq('Primary_type_speed')].set_index('role')
    def interval(row):return f"{100*row.estimate:+.2f} percentage points (95% CI {100*row.ci_low:+.2f} to {100*row.ci_high:+.2f})"
    es=effects.copy();es[['estimate','ci_low','ci_high']]*=100
    view=es[es.feature.eq('approach_out')][['role','variant','estimate','ci_low','ci_high','evaluation_pitches','evaluation_games','evaluation_attempts','mean_contrast_physical_units']]
    view.to_csv(OUT/'marginal_effects_percentage_points.csv',index=False)
    diagnostic=read('primary_effective_df');coverage=read('player_adjustment_coverage')
    cal=read('calibration');cal_rows=[]
    for (role,model),sub in cal.groupby(['role','model']):
        w=sub.pitches/sub.pitches.sum()
        cal_rows.append(dict(role=role,model=model,opportunities=int(sub.pitches.sum()),
            observed_percent=100*float(w@sub.observed),predicted_percent=100*float(w@sub.predicted),
            weighted_absolute_bin_gap_pp=100*float(w@(sub.observed-sub.predicted).abs())))
    cal_summary=pd.DataFrame(cal_rows);cal_summary.to_csv(OUT/'calibration_summary.csv',index=False)
    frac=100*joint['logloss_gain']/joint['base_logloss']
    geometry=read('abs_geometry_validation_training').loc[lambda d:np.isclose(d.radius_in,1.45)].iloc[0]
    val=read('trajectory_position_validation');v=val[(val.split=='training')&np.isclose(val.plane_y_ft,17/24)].iloc[0]
    all_sample=samples[samples['sample'].eq('all_eligible')]
    validity=samples[samples['sample'].isin(['complete_motion','valid_motion'])][['split','role','sample','opportunities','attempts']]
    essential_missing=missing[missing.scope.eq('eligible_takes_nonreserved')][['column','rows','missing','valid']]
    physics=r"""With t=0 at y=50 ft, solve

`y(t) = 50 + vy0*t + ay*t^2/2 = 17/24 ft`.

Choose the physical near root. At that time `v_plate = v0 + a*t`. Release coordinates are at `release_pos_y`, so solve backward to that plane and infer `x50 = release_pos_x - vx0*t_release - ax*t_release^2/2` (and analogously z50). Propagate from x50/z50 to the midpoint and compare with recorded plate_x/plate_z. No endpoint anchoring is used to make this check succeed. An endpoint-anchored path can subsequently be drawn from the recorded crossing point and estimated velocities.

The rectangle is expanded by a modeled 1.45-inch baseball radius using Euclidean, rounded-corner geometry. Signed distance is negative inside the ball-center decision region. The nearest boundary point is `B = P - d*n`, with unit outward normal n. For an exterior rounded corner, n is radial; inside the rectangle it is the nearest outward face normal. Inside-face ties within 0.25 inch and corners are excluded from the primary analysis; corners enter a sensitivity.

**Primary approach:** `A = 12*(nx*vx_plate + nz*vz_plate)/(-vy_plate)`, in inches outward per foot of forward travel. Positive means the instantaneous transverse direction points outward relative to the local boundary; negative means inward. It is a direction ratio, not speed, curvature, total movement or a perception measurement. HAA/VAA are `atan2(vx or vz, -vy)` in degrees. A secondary fixed-normal curvature is `12*(a_normal/vy^2 - v_normal*ay/vy^3)` and late directional change is A(plate) minus A(10 ft earlier). Reported pfx_x/pfx_z are separate full-flight movement measures, never substituted for final-feet motion.
"""
    feasibility=f"""# Trajectory research: feasibility

## Data scope, availability and actual opportunities

The actual SQLite schema was re-inspected ([schema](schema_inspected.json)). All requested position, zone, velocity, acceleration, movement, release, spin, type and identifier fields exist. The join key is `(game_pk, at_bat_number, pitch_number)`. No table stores pre-pitch inventories: both are reconstructed chronologically with retained successes and losses debited after each challenged pitch, whether initiated on offense or defense.

Only **603 training and 1,339 exploration games** were queried. The 483 reserved games' records, outcomes and inventories were not queried or read. The current accessible sample has **{measurement['nonreserved_delivered']:,} regulation delivered pitches**. Earlier full-season totals are not re-used as evidence for this new hypothesis, and are not recomputed across protected games.

Inventory-supported ordinary-take opportunities, before motion requirements:

{markdown(all_sample)}

An initial called strike creates a batter opportunity if batting inventory is positive; an initial called ball creates one defensive team opportunity if fielding inventory is positive. Defense is not duplicated into separate catcher and pitcher denominators. Challenged pitches use `original_call`; final descriptions are not treated as initial judgments. Automatic calls, swings, HBP and pitchouts are excluded. Extra innings are excluded. The [official opportunity definition](https://baseballsavant.mlb.com/abs-metrics-documentation) also excludes position-player pitching and technical outages; the database cannot fully verify those per-pitch restrictions. Thus these are **inventory-supported**, not perfectly verified legally eligible opportunities. A training-speed/EP heuristic is only a sensitivity, not proof of player position.

{markdown(read('actual_challenger_counts'))}

Pitcher-initiated challenges are uncommon (97 exploration attempts across the full opportunity sample, versus 3,006 catcher attempts). The primary defensive model combines observed defensive attempts; a catcher-only sensitivity removes pitcher-attempt rows, with its changed target acknowledged. No separate high-dimensional pitcher-challenger model is justified.

## Measurement missingness and validity

{markdown(essential_missing)}

{markdown(validity)}

There are 273,118 complete-motion eligible takes and 273,106 passing the physical validity checks. Missing original/final calls, challenge results, challenger role/team/ID and challenge keys are zero within the 8,414 queried challenge records, including extras. The [full missingness table](field_missingness.csv) specifies its scope. Two catcher-ID discrepancies are flagged and excluded from primary samples. No raw data were changed.

## Reconstructed trajectory and ABS geometry

{physics}

Coordinates follow [Statcast's 2026 definitions](https://baseballsavant.mlb.com/csv-docs); the constant-acceleration conventions are documented in [Nathan's movement analysis](https://baseball.physics.illinois.edu/Movement.pdf). Velocities are evaluated from their y=50-ft reference, not mistakenly attached to the release plane. The training midpoint prediction discrepancy is median **{v.median_error_in:.3f} inch**, 99th percentile **{v.p99_error_in:.3f} inch**, on {int(v.pitches):,} pitches. Front/back alternatives show about one-inch median discrepancies. Primary quality requires discrepancy ≤0.25 inch, finite motion, negative plate vy, and physical flight time. This verifies **internal coefficient/coordinate consistency**, not true optical tracking precision or exact instantaneous acceleration. Fitted constant acceleration is an average model, and source tracking uncertainty remains.

Modeled ABS geometry agrees with **{int(geometry.challenges-geometry.disagreements):,}/{int(geometry.challenges):,}** official training challenged rulings. Radius endpoints reduce that agreement to about 99.4%. Unchallenged ABS classifications are estimates, never official rulings. The [geometry uncertainty table](geometry_uncertainty.csv) records radius-induced classification changes and counts within 0.25/0.5-inch tracking buffers. Final midpoint classification is distinct from whether the center is inside the unexpanded rectangle.

![Reconstruction check](../../figures/trajectory_research/figure_06_reconstruction_check.png)

## Trajectory overlap before modeling

The primary region reuses the frozen training human-call uncertainty band (20–80%), not a band selected for this effect. Shared cells require similar side, signed distance (one-inch bins), tangential location (0.3 ft or 0.15 zone-height bins) and handedness. Require 15 opportunities/5 games in training, 30/5 in exploration, and training approach IQR ≥0.1 in/ft. Outcome labels do not define support. These are coarse overlap cells, not exact location matches; continuous splines subsequently adjust within them.

{markdown(common)}

For the probability contrast, require additional same-pitch-type support (10 training opportunities/3 games, 15 exploration/3, and approach IQR ≥0.05 in/ft):

{markdown(types)}

The literal inward-versus-outward comparison is not available at every face: most pitches descend, so bottom and top have largely opposite signs for geometrical reasons. The tested contrast is **more versus less outward approach at similar locations**, using observed within-type quartiles. Side/location adjustment and training-only residualization prevent comparing a top-edge inward pitch with a bottom-edge outward pitch as though location were held fixed. [Direction-sign support](local_direction_sign_support.csv) makes this limitation inspectable.

![Sample availability](../../figures/trajectory_research/figure_01_sample_availability.png)

## Scientific feasibility conclusion

The kinematic measurement is sufficiently internally consistent, opportunities are observed, and there is within-location and within-type variation. The question is **testable as an observational prediction/association question** on a restricted supported population. Measurement validity does not identify a perceptual illusion. Strategic conservation, initial-call selection, catcher receiving, unrecorded umpire identity, rare-player pooling and unverified legality remain limitations. Official success/failure on challenged pitches is almost determined by final geometry, so a separate claim that trajectory causes ABS review success is not an informative branch. The executed secondary summaries quantify that near-determinism instead of forcing such a model.
"""
    (OUT/'feasibility_report.md').write_text(feasibility)
    models=metrics[metrics.variant.isin(['Location_context','Primary_type_speed','Player_shrinkage','Richer_location'])][['role','variant','pitches','attempts','training_pitches','training_attempts','parameters','base_logloss','trajectory_logloss','logloss_gain','logloss_gain_ci_low','logloss_gain_ci_high','base_brier','trajectory_brier']]
    effect_main=es[es.variant.eq('Primary_type_speed')][['role','estimate','ci_low','ci_high','evaluation_pitches','evaluation_games','evaluation_attempts','mean_contrast_physical_units','mde_80pct_pp']]
    stats=f"""# Trajectory research: exploratory statistical results

## Prespecified primary comparison

Training is confined to the 603 existing training games; performance is evaluated on different, previously designated exploration games. The reserved 483 games are not accessed. This exploration set was used for earlier questions and is not a new confirmatory sample. [Design](analysis_design.json), [effect support detail](estimand_support_detail.json), [specifications](model_specifications.json), and [fit diagnostics](fit_diagnostics.csv) record the analysis. No feature or alternative is promoted because it has the smallest p-value.

Separate ridge-logistic models predict batter challenges of initial strikes and defensive challenges of initial balls. The **primary baseline already includes pitch type and velocity**, alongside tensor-product horizontal/normalized-height splines, side-specific signed-distance splines, count, inning phase, both inventories, handedness, score, outs, runners and season day. Its paired trajectory model adds one boundary-normal direction measurement. The location/context-only pair is diagnostic, not the main result.

The approach predictor is centered using a training-only location regression and scaled by its training residual SD; this is a modeling parameterization of the same physical variable, not a substitute pitch-type variable. All knots, transformations, category pooling and identity encodings are trained without exploration outcomes. Main ridge penalty is 10 for standardized slopes, 50 for frequent-player intercepts; the intercept is unpenalized. Richer location and weaker-penalty fits are reported as sensitivities.

{markdown(diagnostic)}

There are 88 primary coefficients, mostly flexible location features, and only 371/527 training attempts. Ridge shrinkage and held-out evaluation are essential; these should not be presented as stable unpenalized estimates of dozens of psychological mechanisms. Effective degrees of freedom above quantify shrinkage. Player intercepts include only identities with ≥20 training opportunities; rarer/unseen players pool at zero. [Coverage](player_adjustment_coverage.csv) shows that pitcher intercepts cover only about 8% of evaluation opportunities, batter intercepts about 5%, and catcher intercepts about 79%. This sensitivity therefore provides useful catcher adjustment but weak protection against pitcher/batter identity confounding. Similar estimates do not establish that these confounders have been removed.

## Observed and adjusted approach patterns

The effect is the standardized challenge-probability difference at local **within-pitch-type** approach Q75 versus Q25, preserving final location and other measured context. Positive A means more outward travel per forward foot. Effect targets are 1,956 batter and 1,772 defensive opportunities; prediction targets are larger and must not be confused with those samples.

{markdown(effect_main)}

Batter: **{interval(primary.loc['Batter'])}**. Defense: **{interval(primary.loc['Defense'])}**. The physical mean differences are approximately 0.160 and 0.150 in/ft. That is roughly 3 and 6 fewer attempts per 1,000 comparable opportunities, not a measurement of visual-perception errors or of better strategy. A one-point risk difference is the explicit decision-scale yardstick; observed primary estimates are smaller.

![Observed and adjusted](../../figures/trajectory_research/figure_03_observed_adjusted_rates.png)

The approximate 80%-power detectable magnitudes are **{primary.loc['Batter','mde_80pct_pp']:.2f} pp** and **{primary.loc['Defense','mde_80pct_pp']:.2f} pp**, conditional on this model, support and feature definition. Sampling precision for one-point differences is reasonable, but does not eliminate systematic location/tracking uncertainty.

## Held-out predictive performance

{markdown(models)}

For the single combined primary comparison, log loss changes from **{joint['base_logloss']:.6f} to {joint['trajectory_logloss']:.6f}** on **{joint['pitches']:,}** opportunities ({joint['attempts']:,} attempts across {joint['games']:,} games). The gain is **{joint['logloss_gain']:.6f} nats/opportunity** (paired game-bootstrap 95% CI {joint['logloss_gain_ci_low']:.6f} to {joint['logloss_gain_ci_high']:.6f}), or **{frac:.3f}% relative improvement**. Brier score changes from **{joint['base_brier']:.6f} to {joint['trajectory_brier']:.6f}**. The one prespecified game-clustered normal approximation gives exploratory **p={joint['primary_normal_p']:.3f}** for zero mean paired log-loss gain. This is not confirmatory evidence after the broader project-level hypothesis search.

These metrics evaluate the frozen fitted models; their bootstrap resamples evaluation games 2,000 times with seed 2202026. They do not refit training models in each bootstrap. Classification accuracy is not used as the main criterion. Absolute gains are small even though the combined interval is positive. [Calibration](calibration.csv) is evaluated, never recalibrated, on exploration outcomes.

{markdown(cal_summary)}

The calibration summary uses the saved probability bins and pitch weights. Bin gaps are descriptive, depend on binning and can be unstable in the sparsely populated tails; adding direction is not a guarantee of improved calibration.

![Prediction comparison](../../figures/trajectory_research/figure_04_predictive_performance.png)

## Role difference and secondary outcomes

The explicit defense-minus-batter interaction is **{interaction['estimate']:+.3f} log-odds per +0.1 in/ft**, 95% CI **{interaction['ci_low']:+.3f} to {interaction['ci_high']:+.3f}**, retaining shared-training-game covariance. It does not establish different responses by role. The two roles necessarily face different initial calls, opportunity distributions and viewpoints; differing marginal-effect intervals are not an interaction test.

{markdown(read('conditional_failure_geometry'))}

Official failure conditional on an attempt agrees with the geometric rule on about 99.9% of these attempted calls. It is therefore largely a final-location consequence, not a free-standing trajectory/perception outcome. Raw [batter](failure_by_approach_batter.csv) and [defense](failure_by_approach_defense.csv) failure summaries are saved but not interpreted causally. A separate correct-initial-call sensitivity examines attempted disputes outside the half-inch uncertainty buffer; its effect is imprecise and does not establish visual error. Estimated unchallenged errors are saved separately and do not imply irrationality: preserving inventory can be sensible.

## Robustness, uncertainty and limitations

{markdown(view)}

![Effects and sensitivity](../../figures/trajectory_research/figure_05_marginal_effects.png)

Type/speed adjustment, richer location and limited player shrinkage leave the small primary estimates similar. **Excluding pitches within 0.5 inch changes the defensive estimate to about +0.25 pp (CI roughly −0.31 to +0.81), on only 396 effect-target opportunities.** This does not show the primary estimate is false, but it prevents claiming robustness to near-boundary uncertainty. Radius endpoints also weaken the defensive interval. Perturbing the evaluation plane by ±0.2 ft barely changes the approach estimates, and the midpoint remains the documented primary plane. Broadening uncertainty to 10–90% changes target populations and reduces average effects. Catcher-only results are similar, but that sensitivity conditions away pitcher attempts. All alternative HAA/VAA/late-change/pfx results are in [marginal_effects.csv](marginal_effects.csv) and [predictive_performance.csv](predictive_performance.csv); no alternative becomes a new primary result.

Effect CIs use a game-clustered influence calculation for the training ridge fit plus independent evaluation-game target variation. They condition on spline/basis choices, support cells and local quartile estimates; they omit regularization bias and specification-selection uncertainty. Report them as approximate conditional intervals. Unrecorded umpire/game judgment, selective taking of pitches, endogenous initial calls, player/style pooling, and incomplete legal eligibility limit interpretation. Internal trajectory consistency is not an external calibration of tracking noise. No result demonstrates a causal effect or an optical illusion.
"""
    (OUT/'statistical_results.md').write_text(stats)
    recommendation=f"""# Research recommendation: **REVISE**

**Keep a narrower observational question, and drop “The Trajectory Illusion” as a factual claim.** A suitable title is *Pitch Approach Direction and ABS Challenge Decisions*. The executed analysis finds a small conditional association and a small held-out prediction gain, not evidence that players visually misperceive the path.

1. **Novelty:** Potentially distinctive as a measurement/validation extension, not as the first study of pitch movement and ABS challenges. The closest independent analysis already asks the broad movement question; a 2026 preprint already models geometric opportunities and review use. The [targeted five-source review](literature_review.md) supports emphasizing local normal direction, within-type comparisons and held-out incremental prediction. Priority remains unproven.
2. **Measurement:** Feasible. All required v/a and release fields exist; the modeled midpoint crossing agrees internally to about 0.048 inch median. The rounded ABS reconstruction again matches 2,536/2,538 training rulings. These validate conventions and consistency, not true optical accuracy or literal instantaneous curvature.
3. **Overlap/precision:** Adequate for a limited association study, not arbitrary comparisons of inward/outward paths everywhere. Geometry-supported prediction uses 8,462 batter and 7,051 defensive evaluation opportunities. Within-type probability contrasts narrow to 1,956 and 1,772. Conditional detectable magnitudes are about 0.57/0.77 pp; model and measurement uncertainty can dominate sampling error.
4. **Additional information:** Yes, modestly in these frozen fits. Primary log-loss gain is {joint['logloss_gain']:.6f} nats/opportunity, **{frac:.3f}% relative**, with a positive paired evaluation-game interval. Absolute probability effects are **{interval(primary.loc['Batter'])}** and **{interval(primary.loc['Defense'])}**. Stronger evidence for one role's marginal interval is not evidence of a role interaction; the explicit interaction interval crosses zero.
5. **Baseball interest:** The primary shifts are about 3–6 challenge decisions per 1,000 comparable opportunities. This could inform how decisions relate to offered flight paths, but current predictive gains are too small to justify a strong practical or perceptual claim. No run/win value or improved decision quality is established.
6. **Project choice:** **REVISE**, rather than adopt an “illusion” discovery or reject the measurement entirely. The estimate persists after type/speed and limited player adjustments, but defense changes direction in the half-inch exclusion sensitivity, with sparse supported observations. A credible resubmission should center measurement, eligibility, confounding and the size of incremental information, not statistical significance alone.

**Before confirmation:** Freeze one primary trajectory definition, one robust location basis, the support rule, type/speed controls, the paired game-level predictive contrast and a materiality criterion. Examine coefficient/model calibration and source legality/umpire information without touching reserved outcomes. Retain all current sensitivities in the exploratory record. Use the 483 reserved games only after a written confirmatory specification is accepted; they were touched by earlier full-season aggregate descriptions and are not historically pristine. Replication in a new season would be stronger. No final confirmatory analysis was run.
"""
    (OUT/'research_recommendation.md').write_text(recommendation)
    proposal=f"""# Pitch Approach Direction and ABS Challenge Decisions

ABS evaluates where a pitch crosses the zone, but players decide whether to challenge after watching its flight. Two pitches can reach a similar location along different paths. I want to test whether approach direction helps explain which initial calls players dispute, beyond final location and game situation.

**Hypothesis:** Adding the pitch's boundary-normal approach direction improves out-of-game prediction of challenge attempts after controlling for final location, pitch type, velocity, count, inning, remaining inventory and relevant game context.

I reconstructed both teams' pre-pitch inventories and approximate pitch paths using the actual 2026 Statcast velocity, acceleration and release measurements. The accessible training/exploration data contain 273,270 inventory-supported called-pitch opportunities. Legal eligibility is not perfectly observed. Batter challenges of initial strikes and defensive challenges of initial balls are modeled separately. The 483 reserved games remain excluded.

My primary measure projects the estimated plate velocity onto the local outward normal of the radius-adjusted ABS boundary and divides by forward speed. It is a direction measure in inches per forward foot, not a pitch-type label or a measurement of perception. Midpoint reconstruction agrees internally with recorded locations to about 0.048 inch median. The analysis reuses the frozen training uncertainty region, with explicit corner, tracking and geometry checks.

I compare a flexible location/context/type/speed logistic model with the same model plus approach direction. Ridge shrinkage limits sparse-control estimates. Models are fitted in training games and evaluated in exploration games. Game-clustered probability contrasts stay within observed local pitch-type trajectory ranges. This extends prior broad movement and ABS-decision analyses with a specified physical variable and incremental held-out evaluation; it is not a first-ever claim.

**Established so far:** The supported prediction sample contains 15,513 exploration opportunities. More-outward versus less-outward approach quartiles differ by −0.30 percentage points for batters (95% CI −0.70 to +0.10) and −0.58 for defense (−1.12 to −0.05). Combined log loss improves by only {frac:.2f}% relative to baseline. Defense is sensitive to removing pitches closest to the boundary. These are exploratory associations, not proof of a trajectory illusion.

**Next test:** Before using reserved games, freeze the feature, supported population, fitted models and one primary paired log-loss comparison. Test zero mean log-loss improvement with a two-sided game-clustered test at 0.05, report its 95% interval and absolute probability changes, and compare effects with a one-percentage-point practical benchmark. A new-season replication would be preferable to repeated hypothesis searches.

**Recommended figure/caption:** [Marginal effects](../../figures/trajectory_research/figure_05_marginal_effects.png). “Adjusted change in challenge-attempt probability between local within-type approach quartiles, with conditional game-clustered 95% intervals. Models preserve final location and measured context; the half-inch exclusion shows the main measurement sensitivity.”
"""
    (OUT/'proposal_material.md').write_text(proposal)
    write_json(OUT/'research_decision.json',dict(recommendation='REVISE',primary_combined_relative_logloss_improvement_percent=frac,
        role_effect_pp={r:100*primary.loc[r,'estimate'] for r in ['Batter','Defense']},reserved_records_accessed=False,
        reason='Small conditional association and predictive gain; close prior work and near-boundary sensitivity preclude an illusion or strong practical claim.'))


def main():
    f=pd.read_pickle(ROOT/'analysis/.trajectory_cache/prepared.pkl.gz')
    diagnostic_tables(f);literature();figures(f);reports()
    print('Saved feasibility, statistical, recommendation, literature, proposal material and six PNG/SVG figures.')


if __name__=='__main__':main()
