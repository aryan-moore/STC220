"""Generate the complete exploratory report and standalone scientific figures."""
from pathlib import Path
import json
import os
os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/stc220-boundary-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
from analyze import OUT, ROOT, preservation
from boundary_methods import BOUNDARIES, PAIRS

COLORS = dict(Upper='#3D5975', Lower='#D78337', Inside='#547F76', Outside='#759BB7', Corner='#9C8AA5')
GROUP_COLORS = ['#3D5975', '#879CA8', '#D78337']


def read(name):
    return pd.read_csv(OUT/(name+'.csv'))


def pct(row):
    return f"{100*row.estimate:.2f}% [{100*row.ci_low:.2f}, {100*row.ci_high:.2f}]"


def pp(row):
    return f"{100*row.estimate:+.2f} [{100*row.ci_low:+.2f}, {100*row.ci_high:+.2f}]"


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str, row))+' |' for row in rows])


def finish(fig, name):
    for ax in fig.axes:
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='x', color='#DDE3E7', alpha=.6)
        ax.set_axisbelow(True)
    fig.savefig(OUT/'figures'/(name+'.png'), dpi=190, bbox_inches='tight', facecolor='white')
    fig.savefig(OUT/'figures'/(name+'.svg'), bbox_inches='tight', facecolor='white')
    plt.close(fig)


def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'axes.titlesize':13,
                         'axes.labelsize':10, 'svg.fonttype':'none'})
    rates = read('boundary_rates')
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    for ax, metric, title in zip(axes, ['correction_all', 'correction_inventory'],
                                ['All estimated adverse errors', 'Errors with positive challenge inventory']):
        q = rates[rates.metric.eq(metric)].set_index('group').loc[BOUNDARIES]
        y = np.arange(5)
        for j, (boundary, row) in enumerate(q.iterrows()):
            ax.errorbar(100*row.estimate, j, xerr=100*np.array([[row.estimate-row.ci_low], [row.ci_high-row.estimate]]),
                        fmt='o', color=COLORS[boundary], capsize=3, markersize=7)
            ax.text(44, j, f'{int(row.events)}/{int(row.n)}', va='center', ha='right', fontsize=9)
        ax.set_title(title); ax.set_xlim(0, 46); ax.set_xlabel('Officially corrected share (%)')
        ax.set_yticks(y, BOUNDARIES); ax.invert_yaxis()
    axes[0].set_ylim(4.5, -.6)
    fig.suptitle('Lower-edge errors receive more practical protection', fontsize=16, x=.5, y=1.02)
    fig.text(.08, -.025, 'Exploration games only · radius 1.45 in · exclude ±0.5 in · pointwise 95% clustered intervals', fontsize=9)
    fig.tight_layout(); finish(fig, '01_boundary_correction_rates')

    distribution = read('error_location_distributions')
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), gridspec_kw={'width_ratios':[1.15, 1]})
    left = np.zeros(3)
    for boundary in BOUNDARIES:
        q = distribution[distribution.boundary.eq(boundary)].set_index('height_group').loc[['Small', 'Middle', 'Large']]
        widths = 100*q.estimate.to_numpy()
        axes[0].barh(np.arange(3), widths, left=left, color=COLORS[boundary], label=boundary, edgecolor='white', height=.65)
        for j, width in enumerate(widths):
            if width > 8:
                axes[0].text(left[j]+width/2, j, f'{width:.1f}%', ha='center', va='center', color='white', fontsize=9)
        left += widths
    axes[0].set_yticks(range(3), ['Small (1,575 errors)', 'Middle (1,582)', 'Large (1,661)'])
    axes[0].invert_yaxis(); axes[0].set_xlim(0, 100); axes[0].set_xlabel('Distribution of estimated adverse errors (%)')
    axes[0].set_title('Groups encounter different error locations')
    axes[0].legend(loc='upper center', bbox_to_anchor=(.5, -.19), ncol=3, frameon=False)
    rates = read('boundary_by_height_rates')
    for gi, group in enumerate(['Small', 'Middle', 'Large']):
        q = rates[rates.height_group.eq(group)&rates.metric.eq('correction_all')].set_index('group').loc[BOUNDARIES]
        yy = np.arange(5)+(gi-1)*.2
        axes[1].errorbar(100*q.estimate, yy,
                        xerr=100*np.vstack([q.estimate-q.ci_low, q.ci_high-q.estimate]),
                        fmt='o', color=GROUP_COLORS[gi], capsize=2, label=group, markersize=4)
    axes[1].set_yticks(range(5), BOUNDARIES); axes[1].invert_yaxis(); axes[1].set_xlim(0, 48)
    axes[1].set_title('Within-boundary rates overlap'); axes[1].set_xlabel('Corrected share (%, 95% interval)')
    axes[1].legend(frameon=False, loc='upper right')
    fig.suptitle('Zone-height groups differ sharply in where errors occur', fontsize=16, y=1.02)
    fig.tight_layout(); finish(fig, '02_error_location_and_group_rates')

    dec = read('boundary_decomposition'); fine = read('comparable_location_decomposition')
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.7), sharex=True)
    components = ['Raw gap', 'Location composition', 'Within location']
    for ax, data, title in zip(axes, [dec, fine], ['Five boundaries: full sample', 'Comparable cells: retained sample']):
        q = data[data.cell.eq('TOTAL')].set_index('component').loc[components]
        for j, (_, row) in enumerate(q.iterrows()):
            color = ['#3D5975', '#D78337', '#547F76'][j]
            ax.errorbar(100*row.estimate, j, xerr=1.96*100*row.se, fmt='o', color=color, capsize=4, markersize=8)
            ax.text(100*row.estimate, j-.16, f'{100*row.estimate:+.2f} pp', ha='center', fontsize=10)
        ax.axvline(0, color='#69757D', linewidth=1); ax.set_title(title)
        ax.set_yticks(range(3), ['Raw Large − Small', 'Location composition', 'Within location'])
        ax.set_ylim(2.5, -.6); ax.set_xlim(-3, 8); ax.set_xlabel('Correction-rate gap (percentage points)')
    fig.suptitle('Boundary composition accounts for part of the correction gap', fontsize=16, y=1.02)
    fig.text(.08, -.025, 'Symmetric Kitagawa decomposition · components add to the gap within each panel · 95% clustered intervals', fontsize=9)
    fig.tight_layout(); finish(fig, '03_gap_decomposition')

    models = read('boundary_models')
    labels = ['Raw', 'Distance only', 'Context with inventory', 'Inventory-supported context',
              'Within batter', 'Within batter and pitcher', 'Pair-only within batter; min1', 'Pair-only within batter; min3']
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharey=True)
    for ax, (hi, lo) in zip(axes, PAIRS):
        q = models[models.comparison.eq(f'{hi} minus {lo}')].set_index('model').loc[labels]
        ax.errorbar(100*q.estimate, range(len(q)), xerr=1.96*100*q.se, fmt='o', color=COLORS[hi], capsize=3)
        ax.axvline(0, color='#69757D', linewidth=1); ax.set_title(f'{hi} minus {lo}')
        ax.set_yticks(range(len(q)), labels); ax.set_ylim(len(q)-.5, -.5)
        ax.set_xlabel('Adjusted difference (pp, pointwise 95% interval)')
    fig.suptitle('The vertical association persists within hitters', fontsize=16, y=1.01)
    fig.tight_layout(); finish(fig, '04_adjusted_boundary_contrasts')

    grid = read('geometry_boundary_models')
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    radii = sorted(grid.radius.unique()); offsets = [-.055, 0, .055]
    for ax, (hi, lo) in zip(axes, PAIRS):
        for radius, offset, color in zip(radii, offsets, GROUP_COLORS):
            q = grid[grid.comparison.eq(f'{hi} minus {lo}')&grid.model.eq('Context with inventory')&grid.radius.eq(radius)].sort_values('buffer')
            ax.errorbar(q.buffer+offset, 100*q.estimate, yerr=1.96*100*q.se, fmt='o-', color=color,
                        capsize=3, linewidth=1, label=f'Radius {radius:.3f} in')
        ax.axhline(0, color='#69757D', linewidth=1); ax.set_title(f'{hi} minus {lo}')
        ax.set_xlabel('Excluded boundary band (inches)'); ax.set_xticks([0, .25, .5, 1])
    axes[0].set_ylabel('Context-adjusted correction difference (pp)'); axes[1].legend(frameon=False, fontsize=9)
    fig.suptitle('Geometry uncertainty preserves the vertical pattern', fontsize=16, y=1.02)
    fig.tight_layout(); finish(fig, '05_geometry_sensitivity')


def main():
    preservation(); figures()
    audit = json.loads((OUT/'data_audit.json').read_text())
    rates = read('boundary_rates'); models = read('boundary_models'); raw = read('raw_boundary_contrasts')
    dec = read('boundary_decomposition'); fine = read('comparable_location_decomposition')
    distribution = read('error_location_distributions'); support = read('within_batter_support')
    grid = read('geometry_boundary_models'); gd = read('geometry_decompositions')
    def get_model(model, comparison='Lower minus Upper'):
        return models[models.model.eq(model)&models.comparison.eq(comparison)].iloc[0]
    totals = dec[dec.cell.eq('TOTAL')].set_index('component')
    ft = fine[fine.cell.eq('TOTAL')].set_index('component')
    rate_rows = []
    for boundary in BOUNDARIES:
        q = rates[rates.group.eq(boundary)].set_index('metric')
        allrate, inv, availability = q.loc['correction_all'], q.loc['correction_inventory'], q.loc['availability']
        rate_rows.append([boundary, f'{int(allrate.events)}/{int(allrate.n)}', pct(allrate),
                          f'{int(availability.events)}/{int(availability.n)}; '+pct(availability), pct(inv)])
    retained_cell_count = int(read('decomposition_common_cells').retained.sum())
    model_rows = [[model, pp(get_model(model)), pp(get_model(model, 'Inside minus Outside'))]
                  for model in ['Raw', 'Distance only', 'Context without inventory', 'Context with inventory',
                                'Inventory-supported context', 'Within batter', 'Within batter and pitcher',
                                'Boundary-specific distance slopes', 'Within batter with boundary slopes',
                                'Pair-only within batter; min1', 'Pair-only within batter; min3']]
    decomposition_rows = [[component, pp(totals.loc[component]), pp(ft.loc[component])]
                          for component in ['Raw gap', 'Location composition', 'Within location']]
    dist_rows = []
    for group in ['Small', 'Middle', 'Large']:
        q = distribution[distribution.height_group.eq(group)].set_index('boundary')
        dist_rows.append([group]+[f'{int(q.loc[b,"errors"])}/{int(q.loc[b,"n"])} ({100*q.loc[b,"estimate"]:.1f}%)' for b in BOUNDARIES])
    primary = get_model('Context with inventory'); within = get_model('Within batter')
    logit = read('bounded_logistic_diagnostic')
    common = read('boundary_common_standardization')
    geom = grid[grid.comparison.eq('Lower minus Upper')&grid.model.eq('Context with inventory')]
    comp_grid = gd[gd.cell.eq('TOTAL')&gd.component.eq('Location composition')]
    within_grid = gd[gd.cell.eq('TOTAL')&gd.component.eq('Within location')]
    detailed_grid = read('geometry_detailed_decompositions')
    detailed_comp = detailed_grid[detailed_grid.cell.eq('TOTAL')&detailed_grid.component.eq('Location composition')]
    band = read('two_sided_band_models').set_index(['side', 'comparison'])
    text = f'''# Boundary location and practical ABS protection

Exploratory STC 220 follow-up · November 13, 2026

**Recommendation: do not adopt the proposed question as a novel, mechanism-driven final project.** The low-versus-high opportunity-based challenge pattern is already published. Our permitted-game analysis supports that association and adds a useful descriptive decomposition, but cannot determine whether perception, expectations or strategy causes it. This can support a clearly labeled replication-and-extension class project if that scope is acceptable; it does not support a first-discovery or perceptual-mechanism claim.

## What the literature changes

[The Challenge Threshold](https://www.pascalinitiative.com/insights/the-challenge-threshold/) directly compares upper/lower and inside/outside opportunities and reports a vertical behavioral difference. Its [methods appendix](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) makes the estimated-error denominator and adjustment explicit. Thus the main boundary hypothesis has direct public prior art, although that article is not established here as peer reviewed. Our exact exhausted-error denominator and height-group decomposition were not found in the inspected sources. That is a bounded extension, not proof of originality. See the [targeted literature audit](literature_audit.md) for source-by-source distinctions, academic overlaps and search scope.

## Sample, definitions and restrictions

All reported estimates use the **1,339 exploration games** already authorized for exploratory work. The hash-verified earlier cache contains 294,063 ordinary called pitches from 603 training and 1,339 exploration games. Exploration contributes 202,937 called pitches before boundary exclusions and **4,818 estimated adverse errors**, from 1,271 games and 571 batters. There are **986 official corrections** and **4,461 errors with positive batting-team inventory**. The database was never opened. The 483 reserved games were not accessed, and no final confirmatory evaluation was run. All {audit['earlier_files_verified']} recorded earlier files, including database metadata, were preserved.

An estimated adverse error is an original human called strike whose tracked ball center lies more than 0.5 inches beyond a 17-inch zone expanded by a 1.45-inch ball radius. Rounded corners follow the ball/rectangle intersection rule; corners remain their own category. Inside/outside follow batting side, not the pitcher's or a permanently assigned player hand. These estimates are **not official incorrect-call labels for unreviewed pitches**. A correction always requires an actual batter challenge and an official overturn. Original human calls were reconstructed in the prior validated inventory audit, so an overturned strike remains an initial strike in the denominator.

Positive reconstructed pre-pitch inventory is an availability proxy. We lack technical-outage and position-player-pitching flags required by the [official legal-opportunity definition](https://baseballsavant.mlb.com/abs-metrics-documentation). Call these errors *inventory supported*, not legally verified challenge opportunities. We cannot establish the true legal denominator for every boundary.

## Boundary-specific correction and availability

Entries show pointwise 95% clustered intervals in brackets. Correction denominators include errors after exhaustion; the final column conditions on positive inventory.

{table(['Boundary', 'Corrected/errors', 'All-error correction % [95% CI]', 'Inventory present; % [95% CI]', 'Inventory-supported correction % [95% CI]'], rate_rows)}

All 986 attempts in the primary beyond-half-inch adverse-error sample were officially overturned, so inventory-supported attempt and correction rates coincide here. This identity does not extend to all challenges or all geometric variants. At zero buffer, some estimated errors are officially upheld; those remain attempts and are never counted as corrections.

The raw Lower-minus-Upper difference is **{pp(get_model('Raw'))} pp**. Inside-minus-Outside is **{pp(get_model('Raw', 'Inside minus Outside'))} pp**. Lower-boundary availability is 93.81% versus 90.98% at the upper boundary; the vertical correction gap remains when conditioning on inventory. The high corner correction share is descriptive and imprecise; its geometry and count mix differ, and it is not a third preselected focal contrast.

![Boundary-specific rates](figures/01_boundary_correction_rates.png)

## Adjustment and within-batter comparisons

The fixed linear probability models control piecewise-linear outside distance, individual pitch type, velocity and missingness, all 12 counts, inning, inventory, batting hand, zone height, pitching hand, outs, base state, score margin, late-close situation, batting home status, month, starter proxy and batting team. Distance knots are 1, 2, 3 and 6 inches; distance is capped at 12 inches. Training data supply category encodings and the one missing velocity imputation, with no unseen exploration categories. The full specification and all alternatives were recorded before these adjusted estimates. This is a follow-up motivated by previous results, not preregistration or independent confirmation.

{table(['Specification', 'Lower − Upper, pp [95% CI]', 'Inside − Outside, pp [95% CI]'], model_rows)}

The main context-plus-inventory vertical estimate is **{pp(primary)} pp**. Its 97.5% interval, accounting for the two focal comparisons within this specification, is [{100*primary.focal_family_ci_low:.2f}, {100*primary.focal_family_ci_high:.2f}] pp. The corresponding within-batter estimate is **{pp(within)} pp**. Batter effects absorb stable batter traits under the additive model, but changing pitch cues, catcher presentation, prior calls and team instructions remain unobserved. Adding pitcher effects changes the magnitude and does not remove the association. It does not create random assignment of boundary. Boundary-slope sensitivity rows average contrasts at the pooled distance distribution of the compared pair; their target differs from a fixed-distance coefficient.

Direct upper/lower within-batter support exists for **286 batters and 1,769 errors** with at least one error at each boundary; only **56 batters and 578 errors** have at least three at each. The stricter sample has a wide interval crossing zero. Horizontal support is 258 batters/1,492 errors at the one-per-side rule and 29/276 at the three-per-side rule. The sparse stricter subsets cannot precisely establish or exclude moderate differences. The full fixed-effect model also uses information linking other boundaries; pair-only fits show the direct comparisons.

Linear models are association summaries, not calibrated probabilities: the full context model predicts {int(primary.predictions_below_zero)}/{int(primary.n)} values below zero. Within-batter models have more out-of-range predictions. The fixed weak-ridge logistic diagnostic keeps probabilities bounded and gives {pp(logit.iloc[0])} pp vertically and {pp(logit.iloc[1])} pp horizontally. It conditions uncertainty on the fixed penalty and covariate target; shrinkage bias is not covered. The common-cell boundary comparison gives {pp(common.iloc[0])} pp vertically using 2,215 of 2,316 upper/lower errors in nine shared distance/count/inventory cells. Horizontally it gives {pp(common.iloc[1])} pp using 2,047 errors. These support the broad conclusion without relying only on the additive linear model.

![Adjusted and within-batter comparisons](figures/04_adjusted_boundary_contrasts.png)

## Where zone-height groups encounter errors

Groups use the unchanged training-derived cutoffs of 18.7987 and 19.2942 inches of vertical zone height. They are pitch-level geometry groups, not independently observed body-height categories or immutable player traits. All three groups are shown; the decomposition compares the extremes as requested.

{table(['Zone group', 'Upper', 'Lower', 'Inside', 'Outside', 'Corner'], dist_rows)}

Small-zone hitters encounter relatively more upper errors; large-zone hitters encounter relatively more lower errors. Upper/lower correction rates themselves are similar across height groups in the raw boundary table. The largest observed within-boundary height contrast is at corners, with only 93 Small and 118 Large errors; do not turn that diagnostic into a selected new hypothesis.

![Location distributions and within-boundary rates](figures/02_error_location_and_group_rates.png)

## Descriptive decomposition of the correction gap

Let p_gk be group g's share of estimated errors at location k, and r_gk its official correction rate there. The symmetric Kitagawa identity is:

`R_L − R_S = Σ_k (p_Lk − p_Sk)(r_Lk + r_Sk)/2 + Σ_k (p_Lk + p_Sk)(r_Lk − r_Sk)/2`.

The first term measures location composition using the average of the two groups' rates. The second measures within-location rate differences using average group shares. This symmetric convention avoids choosing either group as the reference; it is an accounting identity, not a causal mediation estimate. Both terms can reflect omitted context. Their intervals incorporate uncertainty in both the location shares and the correction rates, including covariance between terms.

{table(['Component', 'Five boundaries, full sample; pp [95% CI]', 'Detailed shared cells, retained sample; pp [95% CI]'], decomposition_rows)}

The full sample reproduces 292/1,575 corrections for Small and 368/1,661 for Large. **Boundary composition accounts for {100*totals.loc['Location composition','estimate']:.2f} pp**, or {100*totals.loc['Location composition','estimate']/totals.loc['Raw gap','estimate']:.1f}% of the raw gap by point estimate. The remaining {100*totals.loc['Within location','estimate']:.2f} pp is uncertain. Do not interpret the percentage as a stable fraction: the raw gap is imprecise, and dividing by a gap close to zero is unstable. There is no defensible conclusion that boundary completely explains the difference.

Five boundaries are coarse locations. The stricter analysis adds distance bins (0.5–1, 1–2, 2–3, 3–6, >6 inches), two-strike status and inventory availability. Cells require at least 10 errors and three games in each extreme group. It retains **1,392/1,575 Small errors and 1,451/1,661 Large errors** (2,843/3,236 total, 87.9%), across {retained_cell_count} cells. Its own raw gap is {100*ft.loc['Raw gap','estimate']:.2f} pp; composition is {100*ft.loc['Location composition','estimate']:.2f} pp and the within-cell term is {100*ft.loc['Within location','estimate']:.2f} pp, both uncertain. Those cells improve comparability for measured location/count/inventory, but do not exactly match every pitch and game characteristic. The result cannot be applied to excluded errors, and the two decomposition columns target different populations. Retained-cell uncertainty conditions on the support rule's selected cells; boundary-only decomposition is the full-population primary accounting.

![Decomposition](figures/03_gap_decomposition.png)

## Behavior does not identify perception

Upper-edge estimated errors receive fewer challenges even after observable adjustment. Mean outside distance is 1.83 inches at Upper versus 1.43 at Lower, while two-strike shares are 5.9% versus 12.3%; context matters, and distance alone does not remove the pattern. This supports **less frequent upper-edge challenge action**, not a demonstrated deficit in seeing the top of the zone.

In a prespecified descriptive band 0.5–2 inches from either side of the boundary, with inventory present, the context-adjusted Lower-minus-Upper attempt difference is {pp(band.loc[('Estimated ball','Lower minus Upper')])} pp for estimated balls and {pp(band.loc[('Estimated strike','Lower minus Upper')])} pp for estimated strikes. More lower-edge action on both sides is consistent with a different challenge threshold, prior belief or expectation as well as perceptual uncertainty. It does not isolate perceptual sensitivity. These band models are secondary diagnostics with linear-model limitations and exploratory intervals, not a signal-detection experiment. [Pathak's structural analysis](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf) also notes the observational ambiguity between perception and changing criteria. Independent perception/confidence measurements or an exogenous intervention would be needed to distinguish those explanations.

## Geometry validation and statistical limits

All 12 radius/buffer specifications are reported: radii 1.4324, 1.4500 and 1.4722 inches (the ball-circumference endpoints and midpoint approximation), crossed with exclusions of 0, 0.25, 0.5 and 1 inch. The context-adjusted vertical contrast ranges from **{100*geom.estimate.min():.2f} to {100*geom.estimate.max():.2f} pp**; every pointwise and two-focal-comparison interval stays positive. Within-batter estimates range from 8.09 to 9.95 pp and retain positive intervals. Every horizontal interval includes zero. This supports robustness to these specified geometric assumptions; it does not cover all correlated tracking or zone-height errors.

Full-boundary composition components range from {100*comp_grid.estimate.min():.2f} to {100*comp_grid.estimate.max():.2f} pp across the grid. The 95% lower endpoint comes as close to zero as {100*comp_grid.ci_low.min():.3f} pp; do not describe every decomposition interval as strong evidence. Within-boundary components range from {100*within_grid.estimate.min():.2f} to {100*within_grid.estimate.max():.2f} pp and all include zero. Reassigning corners to their dominant adjacent edge and excluding the 45 errors beyond six inches preserve the vertical association. No geometry setting was chosen because of significance.

An additional audit applies the same 12 geometries to the secondary detailed-cell decomposition. This extension was recorded after the primary analysis to complete the geometric checks; it changes no primary model or support threshold. Its composition term ranges from {100*detailed_comp.estimate.min():.2f} to {100*detailed_comp.estimate.max():.2f} pp, with intervals crossing zero in some variants. Support changes with the error definition (13–28 retained cells), so the grid does not target one invariant population. Every detailed within-location interval includes zero. The fine-cell accounting therefore does not support a geometry-independent precise fraction of the raw gap attributable to location. See `geometry_detailed_decompositions.csv`, `geometry_detailed_support.csv` and `secondary_geometry_design.json`.

The main rounded reconstruction agrees with 8,241/8,245 official reviewed outcomes in the permitted cache. Exploration agreement is 5,705/5,707, with both disagreements within 0.003 inches; no exploration disagreement exceeds the 0.5-inch main buffer. One training corner disagreement lies 0.767 inches out. All four disagreements are retained in the audit, without manual repair. Agreement among selectively reviewed pitches cannot establish the classification accuracy of every unchallenged pitch. At alternate radii, reviewed agreement declines near the edge, which is why the full sensitivity grid matters.

Uncertainty uses influence functions clustered by game and batter: the interval variance is the maximum of game-only, batter-only and two-way (game+batter−game×batter) variances. Regression intervals include residual degrees-of-freedom factors. Decomposition derivatives include estimated mixture shares, rather than treating them as fixed. Training cutoffs/encodings are held fixed. Common-standardization weights are treated as fixed; logistic targets and penalties are conditional. Focal 97.5% intervals address two comparisons within one model, **not the entire exploratory model and sensitivity grid**. No p-value search or selected specification is used. Games and batters are not independent pitch-level observations, and unmodeled serial team or umpire effects can remain.

The main vertical interval is narrow enough to support a substantial descriptive association: about nine additional official corrections per 100 estimated adverse errors at the lower edge, after the specified adjustment. The main horizontal interval [{100*get_model('Context with inventory','Inside minus Outside').ci_low:.2f}, {100*get_model('Context with inventory','Inside minus Outside').ci_high:.2f}] pp cannot rule out a several-point difference. Exploratory reuse, the missing legal-eligibility flags and unmeasured behavioral cues limit any wider inference. The evidence for a positive boundary-composition contribution is stronger than the evidence that it is the complete explanation of hitter-group disparities.

![Geometry sensitivity](figures/05_geometry_sensitivity.png)

## Final project decision

**No, the refined question should not become the final project in its present novelty-and-mechanism framing.** The core boundary association has direct prior art, and these data cannot identify why upper-edge errors receive fewer challenges. The new decomposition is interpretable and moderately sized, but is descriptive, specification-dependent in its detailed version, and leaves a wide residual interval.

If the course accepts replication with a bounded extension, a defensible title is **“Where ABS protection falls short: replicating boundary differences and decomposing zone-height correction gaps.”** Its contribution would be transparent denominators, uncertainty, and an explicit distinction between raw incidence, composition and within-location behavior. Present the vertical finding as replicated, the roughly 1.9-point composition term as the main local extension, and the perceptual mechanism as unresolved. Do not spend the reserved games or run a final confirmatory test to decide whether this exploratory result becomes interesting.

Reproduction instructions and complete CSV outputs are listed in [README](README.md). This report is generated from the retained analysis tables; all five figures are supplied as PNG and SVG.
'''
    (OUT/'report.md').write_text(text)
    summary = f'''# Decision and principal findings

**Recommendation: no to this as a novel boundary-recognition or perceptual-mechanism project.** The direct opportunity-based comparison is already published in [The Challenge Threshold](https://www.pascalinitiative.com/insights/the-challenge-threshold/). A replication plus descriptive zone-height decomposition remains a viable, modest class-project scope if explicitly accepted as such.

| Finding | Exploration result |
| --- | --- |
| Upper correction | 190/1,153 = 16.48% [13.91, 19.05] |
| Lower correction | 321/1,163 = 27.60% [24.73, 30.47] |
| Context + inventory Lower − Upper | {pp(primary)} pp |
| Within-batter Lower − Upper | {pp(within)} pp |
| Context + inventory Inside − Outside | {pp(get_model('Context with inventory','Inside minus Outside'))} pp |
| Large − Small raw gap | {pp(totals.loc['Raw gap'])} pp |
| Boundary-composition component | {pp(totals.loc['Location composition'])} pp |
| Within-boundary component | {pp(totals.loc['Within location'])} pp |

Intervals are pointwise 95%, allowing game/batter clustering. The vertical association survives the complete radius/buffer grid, bounded-link and within-player diagnostics. A stricter direct within-batter subset is too small for precision. The detailed-cell decomposition is less decisive than the five-boundary accounting. The data establish observed challenge behavior, not a perceptual deficit or a complete explanation of the hitter-group gap.

Only the existing permitted-game cache was read. No reserved-game records or database queries; no final confirmatory evaluation. Earlier work preserved. See [full report](report.md), [literature audit](literature_audit.md), and [figures](figures/).
'''
    (OUT/'executive_summary.md').write_text(summary)
    preservation()
    print('Report and five PNG/SVG figures generated.')


if __name__ == '__main__':
    main()
