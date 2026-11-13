"""Publication figures and evidence-based feasibility documents."""
import os,json
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/stc220-abs-equity-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
from common import *

GROUPS=['Small','Middle','Large'];COLORS=['#326A95','#E09A34','#489485']
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def write(n,s):(OUT/(n+'.md')).write_text(s.strip()+'\n')
def estimate(r,unit='pp'):
    return f"{100*r['estimate']:+.2f} {unit} [{100*r['ci_low']:+.2f}, {100*r['ci_high']:+.2f}]"
def rate(r):return f"{100*r['estimate']:.2f}% [{100*r['ci_low']:.2f}, {100*r['ci_high']:.2f}]"
def table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
def export(fig,name,caption):
    fig.savefig(OUT/'figures'/(name+'.png'),dpi=220,bbox_inches='tight')
    fig.savefig(OUT/'figures'/(name+'.svg'),bbox_inches='tight')
    (OUT/'figures'/(name+'.txt')).write_text(caption+'\n')
    plt.close(fig)
def errors(ax,x,r,color,label=None,fmt='o'):
    ax.errorbar(x,100*r.estimate,yerr=np.vstack([100*(r.estimate-r.ci_low),100*(r.ci_high-r.estimate)]),fmt=fmt,c=color,capsize=4,label=label,ms=7)

def main():
    protect()
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelsize':11,'svg.fonttype':'none'})
    rates=read('group_rates');contrast=read('raw_contrasts');models=read('adjusted_models');support=read('group_support').set_index('height_group').reindex(GROUPS)
    cuts=json.loads((OUT/'training_group_cutoffs.json').read_text());audit=json.loads((OUT/'data_manifest.json').read_text());a=json.loads((OUT/'analysis_manifest.json').read_text())
    f=pd.read_pickle(OUT/'called_sample.pkl.gz');allowed(f);e=f[f.split.eq('exploration')];q=e[e.certain]
    def get(metric,g=None):
        z=rates[rates.metric.eq(metric)].set_index('group').reindex(GROUPS)
        return z if g is None else z.loc[g]
    def model(stage,model='Context',term='Large minus Small'):
        return models[models.stage.eq(stage)&models.model.eq(model)&models.term.eq(term)].iloc[0]
    def raw(metric):return contrast[contrast.metric.eq(metric)].iloc[0]
    fig,ax=plt.subplots(figsize=(8,5));r=get('adverse_per_called');x=np.arange(3)
    errors(ax,x,r,'#326A95');ax.set_xticks(x,[f'{g} zone\nn={int(r.loc[g,"denominator"]):,}' for g in GROUPS]);ax.set(ylabel='Estimated adverse errors per 100 called pitches',title='Estimated adverse umpire-error exposure',ylim=(0,3.4));ax.grid(axis='y',alpha=.2)
    fig.subplots_adjust(bottom=.22)
    fig.text(.12,.02,'Classifiable exploration calls · radius 1.45 in · exclude ±0.5 in · 95% clustered intervals',fontsize=9)
    export(fig,'01_error_exposure','Figure 1. Adverse = initial human strike with ball center >0.5 inches outside the rounded modeled ABS decision boundary. Denominator: all classifiable ordinary called pitches, including initial balls; gray-band pitches excluded. Groups use equal-batter training tertiles. Intervals use the conservative game/batter clustered variance envelope, conditional on cutoffs. These are estimated errors, not official rulings on unchallenged pitches.')
    dec=read('error_decomposition').set_index('height_group').reindex(GROUPS)
    fig,ax=plt.subplots(figsize=(9,5));bottom=np.zeros(3)
    cats=['Corrected by ABS','No challenge; inventory present','No inventory','Challenged, not overturned','Other / unknown'];cols=['#326A95','#AABBC7','#E09A34','#AA6672','#888888']
    for cat,color in zip(cats,cols):
        vals=100*dec[cat]/support.errors
        if vals.sum()>0:
            ax.bar(GROUPS,vals,bottom=bottom,color=color,label=cat,width=.65);bottom+=vals
    for j,g in enumerate(GROUPS):ax.text(j,102,f'n={support.loc[g,"errors"]:,}',ha='center',fontsize=10)
    ax.set(ylabel='Share of estimated adverse errors (%)',title='What happened to estimated adverse errors?',ylim=(0,110));ax.legend(loc='upper center',bbox_to_anchor=(.5,-.14),ncol=2,frameon=False,fontsize=10)
    fig.text(.12,.005,'Inventory present does not verify legal eligibility; position-player and outage flags are unavailable.',fontsize=9)
    export(fig,'02_error_decomposition','Figure 2. Shares sum to 100% within each geometry group. Exact counts in error_decomposition.csv. Corrected calls receive official overturns and also satisfy the same geometry criterion used for unchallenged errors. Challenged-not-overturned and other categories both have zero counts in this exploration subset. No-challenge with inventory includes unknown legal-eligibility circumstances; it does not establish a deliberate refusal or failure to notice.')
    fig,ax=plt.subplots(figsize=(8,5));x=np.arange(3)
    errors(ax,x-.08,get('realized_correction'),'#326A95','All estimated adverse errors')
    errors(ax,x+.08,get('inventory_correction'),'#E09A34','Inventory-supported errors',fmt='s')
    ax.set_xticks(x,GROUPS);ax.set(title='ABS correction shares by zone height',ylabel='Estimated adverse errors corrected (%)',ylim=(0,32));ax.legend(frameon=False,loc='lower right',fontsize=10);ax.grid(axis='y',alpha=.2)
    fig.text(.12,.005,'Different denominators · regulation ordinary called pitches · 95% clustered intervals',fontsize=9)
    export(fig,'03_realized_protection','Figure 3. Blue: corrected/all estimated adverse errors, including errors at zero inventory. Orange: corrected/estimated adverse errors with pre-pitch batting inventory >0. Inventory support is a proxy for legal eligibility. All numerators are geometry-identified adverse errors with official successful batter challenges. Intervals are game/batter variance-envelope intervals. No inference of equal welfare follows from either fraction.')
    br=read('boundary_rates');boundaries=['Upper','Lower','Inside','Outside','Corner'];fig,axes=plt.subplots(1,2,figsize=(12,5.2))
    for ax,metric,title,ylabel in zip(axes,['adverse_per_called','realized_correction'],['Adverse error exposure','Realized correction'],['Errors per 100 classifiable calls in region','Estimated adverse errors corrected (%)']):
        for j,g in enumerate(GROUPS):
            z=br[br.metric.eq(metric)&br.group.eq(g)].set_index('boundary').reindex(boundaries)
            errors(ax,np.arange(5)+(j-1)*.16,z,COLORS[j],g)
        ax.set_xticks(np.arange(5),boundaries,rotation=20);ax.set(title=title,ylabel=ylabel);ax.grid(axis='y',alpha=.2)
    axes[1].legend(frameon=False,fontsize=10);fig.suptitle('Patterns at the nearest modeled boundary',fontsize=15,fontweight='bold');fig.tight_layout(rect=(0,.06,1,.92))
    fig.text(.08,.005,'Inside/outside are batter-relative. Corners are separate. Sparse regional estimates remain exploratory.',fontsize=9)
    export(fig,'04_boundary_patterns','Figure 4. Each pitch is assigned to its nearest rounded-zone boundary; horizontal sides reverse with batting hand. Corner pitches are kept separate. Left-panel denominator: classifiable called pitches in that region/group. Right: estimated adverse errors in that region/group. Group-region counts and intervals are in boundary_rates.csv. These are multiple exploratory diagnostics, not separately confirmed discoveries; normal intervals can extend outside the probability range in small cells.')
    sr=read('common_support_contrast').iloc[0];logit=read('logistic_standardized_diagnostics');lr=logit[logit.stage.eq('Realized correction')].iloc[0]
    forest=[('Raw',raw('realized_correction')),('Context adjustment',model('Realized correction')),('Context + pitcher fixed effects',model('Realized correction','Context + pitcher FE')),('Shared opportunity cells',sr),('Weak-ridge logistic diagnostic',lr)]
    fig,ax=plt.subplots(figsize=(10,5));ys=np.arange(len(forest))[::-1]
    for yy,(label,r) in zip(ys,forest):ax.errorbar(100*r.estimate,yy,xerr=[[100*(r.estimate-r.ci_low)],[100*(r.ci_high-r.estimate)]],fmt='o',c='#326A95',capsize=4,ms=7)
    ax.axvline(0,c='#777777',lw=1);ax.set_yticks(ys,[x[0] for x in forest]);ax.set(xlabel='Largest minus smallest zone group (percentage points)',title='Correction-share contrast after accounting for opportunities');ax.grid(axis='x',alpha=.2)
    fig.subplots_adjust(bottom=.22)
    fig.text(.13,.02,'95% clustered intervals. Shared-cell target differs from full-sample regression targets.',fontsize=9)
    export(fig,'05_adjusted_differences','Figure 5. Raw and linear models use 4,818 estimated adverse errors; shared cells retain 4,188 errors across 22 cells. The latter conditions on inventory as well as coarse geometry and strike count. Logistic uses a fixed weak ridge and pooled covariate standardization; added as a disclosed functional-form diagnostic after checking the LPM. No causal interpretation. Comparing different targets is a sensitivity exercise, not voting among intervals.')

    rows=[]
    for g in GROUPS:
        rows.append([g,f'{int(get("adverse_per_called",g).denominator):,}',f'{support.loc[g,"errors"]:,}',f'{support.loc[g,"corrections"]:,}',rate(get('adverse_per_called',g)),rate(get('realized_correction',g)),rate(get('inventory_correction',g))])
    main_table=table(['Zone group','Classifiable calls','Adverse errors','Corrections','Adverse exposure (95% CI)','Realized correction (95% CI)','Inventory-supported correction (95% CI)'],rows)
    gstats=read('batter_geometry_audit');missing=read('field_missingness');ranges=read('tracking_ranges').set_index('index')
    write('data_audit',f'''
# Data audit

Only 603 training and 1,339 exploration games were queried. All three outcome-bearing SQL queries bind the explicit 1,942-game whitelist. Reserved identifiers were used solely for exclusion. SQLite was opened read-only with `query_only=ON`; schema inspection reads column metadata only. The database and prior artifacts are fingerprinted before and after work. See [query ledger](query_ledger.json), [SQL](queries.sql), [schema](database_schema.json), and [preservation manifest](preservation_manifest.json).

## Field availability and definitions

| Field | Finding |
| --- | --- |
| `plate_x`, `plate_z`, `sz_top`, `sz_bot` | Available; 12 training and 107 exploration ordinary called pitches lack geometry. No reversed or nonpositive observed lower bounds. |
| Batter/pitcher/catcher IDs, batter and pitcher hand | Available and complete on ordinary called pitches. |
| Pitch type and velocity | Pitch type missing on the same 119 untracked called pitches. Velocity missing on 13 training and 145 exploration calls before geometry exclusion; 39 missing speeds remain in the tracked combined sample. Models use the training median plus a missing indicator. |
| Original human call | Recovered using `abs_inventory.reconstruct`: challenged calls use `original_call`, otherwise ordinary Statcast descriptions. Final descriptions are not mistaken for initial calls. |
| Challenge result and pre-pitch inventory | Both roles' logs are reconciled to game totals. Successful challenges retain inventory; failed challenges debit the initiating team after the pitch. New human calls and both inventories match every one of the 573,061 permitted-cache rows. |
| Date, inning, count, outs, runners, score, home/away | Present. Runner-ID nulls mean unoccupied bases, not automatically missing context. |
| Authoritative ABS boundaries | Official documentation identifies these fields as ABS bounds from 2026. The imported values also satisfy the height-fraction identity and strongly agree with reviewed rulings. There is no separate authenticated calibration or per-pitch ball-radius record. |
| Independent measured player height | No such field in the inspected SQLite tables. Derived height from zone bounds would be the same information reused, not independent validation. |
| Legal availability, technical outage, position-player pitching | Explicit flags unavailable. `inventory > 0` establishes inventory support, not rulebook eligibility. Umpire identity is not usable in the imported schema. |

[Savant's field documentation](https://baseballsavant.mlb.com/csv-docs) distinguishes the 2026 ABS-bound/midplate definitions from earlier data. The [ABS dashboard](https://baseballsavant.mlb.com/abs) supplies the official height fractions. The [metric definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) identify eligibility exceptions. These checks support using **zone geometry** as the predictor; they do not supply a separate anthropometric measurement.

## Geometry and tracking validation

Use the existing rounded rectangle expanded by a 1.45-inch ball radius. Positive signed distance is outside. Comparing predicted final calls with all 8,245 tracked regulation reviews in permitted games gives 8,241 agreements (99.951%). Three disagreements lie within 0.005 inches; one training disagreement is 0.767 inches outside. All four are retained in [the disagreement audit](review_geometry_disagreements.csv). The main ±0.5-inch exclusion removes the three near-boundary cases from confidently classified outcomes, without manually repairing the fourth. Agreement on reviewed pitches is selected-sample evidence, not proof of accuracy for unchallenged calls or within each hitter.

The maximum discrepancy between `sz_top/.535` and `sz_bot/.27` is {audit['max_height_identity_residual_inches']:.2g} inches. Bounds are constant within every training hitter; only two exploration hitter records have more than one top value, and one hitter crosses a group cutoff. This confirms that the studied geometry is almost entirely between hitters. A batter fixed effect would absorb it. There are 25 exploration hitters absent from training; their groups use the same fixed geometry thresholds.

Observed zone heights range from {ranges.loc['min','zone_inches']:.2f} to {ranges.loc['max','zone_inches']:.2f} inches. Coordinates include far balls and apparent below-ground midplate locations (ranges in [tracking_ranges.csv](tracking_ranges.csv)); these are not automatically deleted as errors, since bounced/wild deliveries and tracked-plane extrapolation can produce extreme values. Models cap continuous coordinate inputs at fixed limits; outcomes and descriptive denominators remain unchanged. Public rounded/tracked coordinates are not independently calibrated here.

## Coverage

There are 294,182 ordinary called pitches before tracking exclusions: 91,138 training and 203,044 exploration. The tracked sample contains 91,126 and 202,937. Removing the ±0.5-inch uncertainty region leaves **192,370 exploration calls**, with **4,818 estimated adverse errors**, **4,461 inventory-supported errors**, and **986 corrections**. Group sizes appear in [group_support.csv](group_support.csv). Missingness is reported on the pre-exclusion population in [field_missingness.csv](field_missingness.csv), rather than only on complete cases.

571 exploration hitters have at least one estimated adverse error; 532 have fewer than 20, and 211 have no corrections. Group comparisons are feasible; individual correction rankings would mostly describe sampling noise. No independent player-height or legal-eligibility classifier is invented.
''')
    write('sample_construction',f'''
# Sample construction and estimands

This is an exploratory feasibility analysis. [The design](analysis_design.json) was saved after the novelty gate and before new group contrasts. [The diagnostic note](model_diagnostic_note.json) explicitly identifies the later bounded-link check. No final confirmatory protocol was written.

1. Select only the existing 603 training and 1,339 exploration identifiers, in every database query. The 483 reserved identifiers are exclusion metadata only. Do not read the earlier full-season pitch audit.
2. Reuse validated inventory and initial-call reconstruction. Validate challenge logs and cache agreement before analysis. Restrict to innings 1–9.
3. Retain ordinary called deliveries (`ball`, `blocked_ball`, `called_strike`) with an initial human ball/strike. Exclude automatic calls, swings, pitchouts and HBP. A successful challenged strike may have a final ball description; its original human strike remains the relevant call.
4. Require finite x/z/bounds and positive ordered bounds. Count untracked calls separately rather than declaring them correct.
5. Calculate signed distance from the rounded expanded zone. Main classifiable calls have `abs(distance) > 0.5 inches`; the remaining 10,567 tracked exploration calls are unresolved by this conservative classification and excluded from both numerator and denominator. They are not labeled correct.
6. Estimate adverse error when the initial human call is strike and signed distance exceeds +0.5 inches. Estimate any disagreement by also counting initial balls deeper than 0.5 inches inside. Use the same geometric rule for challenged and unchallenged calls.
7. Define groups using equal-weighted median zone heights of 633 training hitters. **Small ≤{cuts['lower_inches']:.5f} inches; Middle >{cuts['lower_inches']:.5f} and ≤{cuts['upper_inches']:.5f}; Large >{cuts['upper_inches']:.5f}.** These are zone-height tertiles, not verified physical-height labels. Apply them to exploration geometry without outcome-based thresholds. Also retain continuous height and separate batter-hand comparisons.

## Explicit denominators

| Quantity | Numerator | Denominator |
| --- | --- | --- |
| Adverse exposure | Estimated adverse errors | All classifiable ordinary called pitches |
| Adverse error share of strikes | Estimated adverse errors | Classifiable initial human strikes |
| Any-error exposure | Estimated adverse or favorable disagreements | All classifiable ordinary called pitches |
| Realized correction | Geometry-identified adverse errors with official successful batter review | All estimated adverse errors, including zero inventory |
| Inventory-supported correction | Same correction numerator at inventory >0 | Estimated adverse errors at inventory >0 |
| Inventory-supported attempt | Batter challenges of estimated adverse errors at inventory >0 | Estimated adverse errors at inventory >0 |
| No-inventory share | Estimated adverse errors at inventory 0 | All estimated adverse errors |
| Run-stake correction fraction | Sum of fixed training run stakes on corrected adverse errors | Sum of the same stakes on all estimated adverse errors |

Every official correction in the main exploration error subset is also a geometric overturn, but official results never determine the unchallenged denominator. Corrected calls, unchallenged inventory-supported errors, no-inventory errors, challenged-not-overturned errors and other/unknown cases form an exhaustive partition. The last two categories happen to be empty here. Inventory-present nonchallenges can include unobserved legal exceptions; they cannot all be identified as decisions to decline a legal review.

## Models, support and uncertainty

All group effects use exploration games; training defines cutoffs, nuisance levels and the existing RE288 run-stake ruler. The model compares Large minus Small (also reports Middle minus Small) and a separate continuous one-inch height association. Controls are fixed distance hinges and squared terms, boundary-specific distance terms, batter-relative x and normalized z with squares, pitch family, velocity, pitching hand, count, inning phase, outs, base occupancy, score group, home/away, month and starter proxy. Challenge-conditional models include one versus two remaining challenges. Realized correction is modeled both without and with inventory adjustment, which answer different questions. Pitcher fixed effects are a sensitivity, rather than pretending hitter fixed effects identify nearly constant geometry. Handedness models control zone height separately; switch hitters are classified by the hand used on that pitch.

Linear probability models describe average conditional associations. Exposure models produce many negative fitted values; those fits are not usable probability forecasts. A disclosed weak-ridge logistic diagnostic (fixed penalty 1, no tuning) checks correction associations and separately estimates miscalling among modeled-outside called pitches. That exposure diagnostic has a different, explicit denominator and does not replace the all-called exposure rate. Shrinkage bias is not included in its intervals. See [model diagnostics](logistic_standardized_diagnostics.csv).

Shared-cell correction comparisons require ≥10 adverse errors and ≥3 games per tertile in each boundary × distance-bin × two-strike × inventory-support cell. Distance bins are (0.5,1], (1,2], (2,3], (3,6], >6 inches. Pooled retained-cell weights define the standardized target. This rule retains 22 cells and 4,188 errors; see [retention](common_support_retention.csv). Coarse overlap does not establish full covariate balance.

Ratio influences are `(numerator - rate*denominator)/sum(denominator)`. Linear and logistic coefficients use sandwich influences. Aggregate at game, batter and game×batter levels; use game + batter − intersection covariance, with finite-cluster corrections. For each reported scalar, the variance is the maximum of that two-way estimate, game-only and batter-only variances. This deliberately conservative envelope avoids hiding a smaller or negative multiway variance. Normal 95% intervals condition on training cutoffs, training run stakes, selected common support and pooled standardization weights. They do not cover geometric misclassification, functional-form bias or unmeasured confounding. No multiplicity-adjusted confirmatory tests or player rankings are reported.

The full 4-buffer × 3-radius descriptive/adjusted correction grid is retained. Approximate detectable differences are `2.8*SE` (80% power, two-sided 5% normal approximation), interpreted as planning precision, not achieved power. The 5-pp correction-share and 1-pp exposure yardsticks were fixed before contrasts and are not externally established welfare thresholds.

Run-stake fractions reuse the earlier 603-game training-only RE288 ruler: smoothed remaining-run estimates and ball-versus-strike count transitions. It has 26 negative untruncated state differences. Main weights clip these to zero; signed-weight results are also reported, with 126 main-sample adverse errors in negative-stake states. This is an opportunity-value ruler, not observed runs saved. No exploration realized scoring or win changes train the ruler.
''')
    model_table=table(['Comparison','Estimate, 95% CI'],[[label,estimate(r)] for label,r in forest])
    sens=read('geometry_adjusted_sensitivities');sens=sens[sens.term.eq('Large minus Small')]
    brrows=[]
    for boundary in boundaries:
        cells=[]
        for g in GROUPS:
            z=br[br.boundary.eq(boundary)&br.group.eq(g)&br.metric.eq('realized_correction')].iloc[0]
            cells.append(f'{int(z.numerator)}/{int(z.denominator)} ({100*z.estimate:.1f}%)')
        brrows.append([boundary,*cells])
    write('preliminary_results',f'''
# Preliminary results

**A raw zone-height contrast is visible, but it becomes small and uncertain after opportunity adjustment.** These are exploratory associations, not verified error rates on unchallenged pitches or evidence of discrimination.

Main geometry uses radius 1.45 inches and excludes the ±0.5-inch uncertainty band. Results use 1,339 exploration games only. Groups were defined in the 603 training games.

{main_table}

## Exposure differs from correction

Small-zone hitters have an estimated adverse error on 2.72% of classifiable called pitches; large-zone hitters have 2.42%. The raw Large-minus-Small contrast is {estimate(raw('adverse_per_called'))}. Among initial strikes, rather than all called pitches, that contrast is {estimate(raw('adverse_per_strike'))}. Denominator choice therefore changes the question and its precision. The additive exposure model gives {estimate(model('Exposure'))}, but has poor probability-range behavior and must not be read as a calibrated risk model. The bounded-link outside-call diagnostic gives {estimate(logit[logit.stage.eq('Miscall among outside calls')].iloc[0])} for conditional miscalling, with a different denominator.

![Estimated adverse exposure](figures/01_error_exposure.png)

## Most estimated adverse errors remain uncorrected

Across groups, 986/4,818 (20.46%) estimated adverse errors are officially overturned. There are 3,475 errors without a challenge despite inventory support, and 357 errors with no inventory. Within the inventory-supported denominator, 986/4,461 (22.10%) are corrected. The apparent attempt/success identity is specific to these confidently outside estimated errors; it does **not** imply all batter challenges succeed or that every true error is challenged.

Small-zone hitters receive 292 corrections out of 1,575 estimated adverse errors, compared with 368/1,661 for large-zone hitters. The raw realized-correction contrast is {estimate(raw('realized_correction'))}. For inventory-supported errors alone it is {estimate(raw('inventory_correction'))}. The no-inventory share is 8.19% for Small versus 6.08% for Large: a {estimate(raw('no_inventory'))} difference. Availability explains part of the denominator contrast but is not the only composition difference.

![Correction decomposition](figures/02_error_decomposition.png)

![Realized and inventory-supported correction](figures/03_realized_protection.png)

## Adjusted correction differences are smaller

{model_table}

The context-adjusted realized contrast is about +0.8 pp, roughly one additional correction per 122 estimated adverse errors if interpreted descriptively. Its interval includes both a modest disadvantage and a several-point advantage. Pitcher fixed effects and the bounded-link check produce similar uncertainty. Conditioning additionally on inventory gives {estimate(model('Correction holding inventory'))}; the inventory-supported challenge contrast is {estimate(model('Attempt given inventory'))}. These are conditional associations among estimated errors, not a causal mediation analysis.

For the same 4,188-error common-support population, the unweighted correction contrast is {estimate(read('common_support_raw_contrasts').query("metric=='realized_correction'").iloc[0])}; after equalizing coarse opportunity composition it is {estimate(sr)}. This within-population change supports a composition explanation, without proving that all differences are explained. Shared-cell and full-sample models target different populations.

The continuous context-adjusted height association is {estimate(model('Realized correction',term='Zone height per inch'), 'pp per inch')}; with pitcher effects it is {estimate(model('Realized correction','Context + pitcher FE','Zone height per inch'), 'pp per inch')}. The raw tertile pattern is not evidence of a stable monotonic dose-response relationship.

![Adjusted differences](figures/05_adjusted_differences.png)

## Boundary, pitch-family and handedness diagnostics

{table(['Nearest boundary','Small corrected/errors','Middle corrected/errors','Large corrected/errors'],brrows)}

![Boundary-specific patterns](figures/04_boundary_patterns.png)

Boundary differences can reflect which calls become estimated errors, the distance of those misses, and the count at which they occur. Corners are separate; inside/outside use the batter's perspective. [Pitch-family tables](pitch_family_rates.csv) and [opportunity composition](opportunity_composition.csv) retain every supported diagnostic; no subgroup was selected by significance. Horizontal and vertical geography are not interchangeable height treatments.

A concrete composition difference is visible: upper-edge errors account for 571/1,575 (36.3%) of Small-zone errors but 221/1,661 (13.3%) of Large-zone errors. Lower-edge errors account for 16.8% versus 32.9%. Both groups correct a larger share of lower-edge than upper-edge errors. This helps explain why a raw correction contrast can appear without a large difference when comparing similar opportunities.

The raw realized-correction gap remains a description of the benefits these groups actually received. Adjusting for boundary and game context deliberately holds possible pathways fixed, including pathways through which geometry might affect error composition. The adjusted contrast therefore does not erase the raw difference or estimate the total causal effect of geometry. It asks whether a residual association remains among observationally similar estimated errors.

The raw L-minus-R realized-correction contrast is {estimate(read('handedness_contrasts').query("metric=='realized_correction'").iloc[0])}. Its context-adjusted counterpart (including zone height) is {estimate(model('Realized correction',term='L minus R'))}. These hand comparisons refer to hand used on a pitch, not a permanent binary classification of switch hitters.

## Geometry and value sensitivity

Across all 12 fixed buffer/radius variants, context-adjusted Large-minus-Small correction estimates range from **{100*sens.estimate.min():+.2f} to {100*sens.estimate.max():+.2f} pp**. Every interval includes zero. This is robustness of the conclusion that a substantial residual disparity is not established; it is not proof of equality. [Descriptive sensitivity grid](geometry_sensitivity_contrasts.csv) and [adjusted grid](geometry_adjusted_sensitivities.csv) include every variant, not only favorable results.

Raw training-run-stake correction fractions are 24.85%, 27.22% and 32.81% for Small, Middle and Large. The weighted Large-minus-Small contrast is {estimate(raw('weighted_correction'))}; using signed untruncated stakes gives {estimate(raw('signed_weighted_correction'))}. This larger raw contrast can arise from high-value counts and opportunity mix. It is a descriptive secondary result, not an adjusted fairness claim, validated welfare effect or causal estimate of runs saved. Training-ruler uncertainty is not propagated.

## What this does and does not establish

The data show raw group differences in error exposure and realized corrections. They do not establish a persistent zone-height difference in challenge behavior after the planned adjustments. Approximate 80%-power detectable Large-minus-Small correction differences are {100*model('Realized correction').detectable_80:.1f} pp for the main adjusted comparison and {100*sr.detectable_80:.1f} pp for shared cells. A 1–2 pp residual difference is not estimated precisely enough to exclude. Multiple exploratory comparisons, unobserved batter traits and missing legal-eligibility flags further limit interpretation.
''')
    write('research_feasibility',f'''
# Research feasibility and diagnosis

**Decision: technically feasible as a focused undergraduate replication and extension, but do not select the broad “Does ABS protect everyone equally?” proposal as the final project in its present form.** The data support useful group-level measurement. The strongest fairness interpretation, individual rankings and a claim of a robust geometry disparity are not supported.

| Question | Assessment |
| --- | --- |
| 1. Does the database support a meaningful study? | Yes, for a carefully qualified group-level study: 192,370 classifiable exploration calls, 4,818 estimated adverse errors, 986 corrections, and both positive- and zero-inventory denominators. |
| 2. Is it distinct from 2026 work? | Only narrowly. Existing work already covers geometric errors, recognition, context, inventory and player heterogeneity. The extension is the zone-group correction-share decomposition and composition adjustment. A broad first-discovery claim would be misleading. |
| 3. Is geometric correctness reliable enough? | Promising for exploration: 99.951% agreement on selected reviewed pitches, a transparent uncertainty buffer and a full sensitivity grid. It remains estimated on unchallenged pitches. |
| 4. Enough observations per group? | Yes for pooled tertiles (1,575–1,661 adverse errors; 292–368 corrections). No for reliable individual rankings or elaborate group-by-boundary-by-type models. |
| 5. Are raw correction differences measurable? | Yes: 18.54% to 22.16%, Large minus Small +3.62 pp [0.14, 7.09]. These are exploratory conditional-on-measurement intervals. |
| 6. Are differences robust to controls and geometry? | A persistent adjusted disparity is not established. Main adjustment gives +0.82 pp [−2.75, 4.39]; all 12 adjusted geometry variants include zero. |
| 7. Could opportunity composition explain them? | Yes. The contrast shrinks after adjustment and on identical coarse opportunity cells. That is compatible with composition; residual confounding and incomplete balance remain. |
| 8. Interesting if adjusted differences are absent? | Yes. Showing how raw protection rates mix exposure, available inventory and review behavior is useful. An imprecise null must not be sold as equal protection. |
| 9. Biggest remaining weakness? | The geometry predictor is almost fixed within hitter. Height-group comparisons therefore mix zone geometry with unobserved hitter recognition/style, team use, opponent selection and other traits. No credible design isolates geometry itself. Eligibility and unverified unchallenged correctness add measurement uncertainty. |
| 10. Select as final STC 220 project? | Not yet. Pursue only if the final contribution is explicitly a scoped descriptive extension and that level of originality meets the course's aims. For an originality-led causal or fairness project, choose another direction. |

## Precision and practical meaning

The adjusted Large-minus-Small contrast has a planning detectable difference of about 5.1 percentage points. Five points means five additional corrections per 100 estimated adverse errors, rather than per 100 pitches. That could matter, but it is not a validated value or welfare threshold. The present interval cannot exclude small effects, and individual hitters have too few errors to support strong claims. A continuous model is less consistent with a monotonic height relationship than the raw tertile comparison suggests.

## Model limits matter

The additive exposure LPM produces invalid probability predictions frequently; it is an association diagnostic. The conditional-outside logistic check uses a better-bounded response model but changes the exposure denominator. Correction-model logit and linear results agree closely, which supports the narrow correction finding. Neither model resolves between-hitter confounding. The weak-ridge diagnostic is transparently post-fit, with fixed penalty and conditional sandwich uncertainty, not a newly selected primary analysis.

Models use additive context controls and a pitcher-effect sensitivity, without highly sparse game or batter interactions. Game clustering allows within-game dependence; it does not remove game confounding. Unobserved umpire identity, position-player pitching, outages and player information can still matter. Shared-cell support covers 86.9% of estimated adverse errors but balances only coarse recorded circumstances. No private perception or challenge decision quality is identified.

## Scientific value

The best result is methodological and baseball-specific: a raw correction share can change because errors occur in different places, at different counts or when inventory differs. This is worth explaining whether the residual difference is small or large. It does not by itself establish discrimination, unequal treatment, optimal use of challenges, or an effect caused by limited inventory. Equal shares would also not establish equal run value or optimal welfare.

Adjustment also holds potential pathways fixed. A geometry-related change in which boundary produces errors could itself contribute to realized differences. We must therefore retain the raw realized gap as a substantive descriptive result, even when the comparable-opportunity contrast is smaller. These data do not separate that pathway from correlated hitter and team characteristics.

No reserved observations, final evaluation, final proposal, or confirmatory protocol were accessed or created. Earlier research is preserved. See [verification](verification_report.md), [literature](literature_review.md), and [preliminary results](preliminary_results.md).
''')
    write('recommended_question','''
# Recommended research question

**Among 2026 MLB ordinary called pitches more than half an inch from a reconstructed ABS boundary, how do estimated adverse-error exposure and realized correction shares vary across training-defined strike-zone-height groups, and how much do correction-share contrasts change after accounting for opportunity composition and challenge inventory?**

This is a descriptive replication plus extension. It asks what the available data can measure, includes zero-inventory errors, and permits a useful answer when adjusted contrasts are small. Avoid a title that promises a fairness verdict or a causal height effect.

Use the existing training/exploration split, uniform initial-call/geometry definitions, conservative boundary band and full sensitivity grid. Make the raw exposure-to-correction funnel the main figure, with both all-error and inventory-supported denominators. Report fixed-cutoff tertiles alongside continuous geometry and separate pitch-level handedness. Use a simple opportunity-adjusted correction model and shared-cell comparison; report both targets. Retain game/batter dependence, disclose conditional nuisance uncertainty and show all prespecified contrasts. Use partial pooling only if individual behavior becomes a separate, sufficiently supported research question; do not publish raw player rankings from this sample.

Treat the run-stake fraction as secondary until the ruler's uncertainty and opportunity composition are assessed. Do not infer perception, intentional bias, discrimination, causality or complete fairness from an adjusted coefficient. Additional originality checks should determine whether this precise decomposition adds to existing height and recognition work before choosing a final project. Better eligibility/calibration data would improve measurement, but are not currently available here.

Do not open the 483 reserved games or write a final confirmatory protocol before this feasibility study is reviewed. Nothing in this recommendation constitutes that review or authorization.
''')
    write('executive_summary','''
# Basic summary and diagnosis

I checked the prior research, audited the database, rebuilt the original calls and challenge inventories, validated the estimated ABS geometry against reviewed pitches, and compared hitters using zone-height groups defined in training games. I then examined raw differences, opportunity-adjusted differences, boundary patterns and geometry sensitivities. The analysis used only the existing 603 training and 1,339 exploration games. All earlier work was preserved; the 483 reserved games were excluded.

The main exploration sample contains 4,818 estimated adverse errors and 986 actual corrections. Small-zone hitters had 18.5% of those errors corrected, compared with 22.2% for large-zone hitters. That raw 3.6-point difference fell to about 0.8 points after adjustment, with a 95% interval from −2.7 to +4.4 points. The data therefore do not establish a consistent adjusted disadvantage for one zone-height group. They also cannot prove equal protection.

One reason the comparison changes is that small-zone errors occur much more often at the upper edge, whereas large-zone errors occur more often at the lower edge. Both groups have more lower-edge errors corrected. Adjusting for that mix answers a different question from the total benefit each group actually received; the raw difference still deserves to be reported.

My diagnosis is that this is feasible and useful as a narrow descriptive study, but the broad idea is less original than it first appears. Existing research already studies geometric errors, challenge recognition, inventory and player differences. The strongest contribution would be showing how raw correction rates mix umpire-error exposure, opportunity quality and review availability. I would not commit to it as the final project yet, especially if originality or a causal fairness claim is central. The biggest unresolved problem is separating zone geometry from the other characteristics of the hitters who have those zones.

[Full results](preliminary_results.md) · [Feasibility assessment](research_feasibility.md) · [Recommended question](recommended_question.md) · [Verification](verification_report.md)
''')
    write('README','''
# ABS equity feasibility package

Start with the [basic summary and diagnosis](executive_summary.md).

- [Literature and originality](literature_review.md)
- [Data audit](data_audit.md)
- [Sample construction and methods](sample_construction.md)
- [Actual preliminary results](preliminary_results.md)
- [Feasibility assessment](research_feasibility.md)
- [Recommended question](recommended_question.md)
- [Independent verification](verification_report.md)

Figures 1–5 are in `figures/`, each as PNG, SVG and a denominator/uncertainty caption. Scripts are in `analysis/abs_equity/` relative to the project root. The SQLite source is read-only and every outcome query includes the 1,942 permitted IDs. Reserved IDs are exclusion metadata only. Dependencies are pinned in `requirements.txt`.

Reproduce from the project root:

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/prepare.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/analyze.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/model_diagnostics.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/abs_equity -p 'test_*.py'
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/verify.py
```

Numerical outputs condition on training-defined cutoffs, the existing training-only run-stake ruler, and retained common-support weights. The later logistic diagnostic is disclosed in `model_diagnostic_note.json`. No final-test evaluation or final confirmatory protocol is included. No external 2026 game outcomes are inputs.
''')
    (OUT/'requirements.txt').write_text((ROOT/'analysis/requirements.txt').read_text())
    jsave('package_manifest',dict(code_hashes={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'analysis/abs_equity').glob('*.py')},reports={p.name:sha(p) for p in OUT.glob('*.md') if p.name!='verification_report.md'},figures={p.name:sha(p) for p in (OUT/'figures').glob('*')},cutoffs=cuts))
    protect();print('Wrote reports and five PNG/SVG/caption figure sets.',flush=True)
if __name__=='__main__': main()
