"""Publication figures, undergraduate proposal and unexecuted protocol draft."""
import os,json,sys,re,importlib.metadata
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from late_game_prepare import ROOT,OUT,OLD,sha,save,jsave,protect
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'.matplotlib_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

FIG=OUT/'figures';BLUE='#2166ac';ORANGE='#c76c25';GRAY='#777777'
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def write(n,t):
    if n.endswith('.md'):
        blocks=re.split(r'(```[\s\S]*?```|`[^`]*`|https?://[^\s)]+|\]\([^)]*\))',t)
        for i in range(0,len(blocks),2):
            a=re.sub(r'\b([A-Za-z]{2,})(?=\d)',r'\1 ',blocks[i])
            a=re.sub(r'(?<=\d)(pp|in)\b',r' \1',a)
            a=re.sub(r'\b([A-Za-z]{2,})(?=[+−])',r'\1 ',a)
            a=re.sub(r'(?<=;)(?=\S)',' ',a)
            a=re.sub(r'^-(?=\d)','- ',a,flags=re.M)
            blocks[i]=a
        t=''.join(blocks).replace('CR 1','CR1').replace('SHA 256','SHA256')
    (OUT/n).write_text(t.strip()+'\n')
def tab(f):return f.to_markdown(index=False,floatfmt='.3f')
def pp(r):return f'{100*r.estimate:+.2f} [{100*r.ci_low:+.2f}, {100*r.ci_high:+.2f}]'
def interval_table(f,cols):
    s=f[cols].copy();s['Difference, pp [95% CI]']=[pp(r) for r in f.itertuples()];return tab(s)
def savefig(fig,name,caption):
    fig.savefig(FIG/(name+'.png'),dpi=220,bbox_inches='tight',facecolor='white')
    fig.savefig(FIG/(name+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
    (FIG/(name+'.txt')).write_text(caption+'\n')

def figures():
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False})
    strata=read('stratified_rates');raw=read('four_selection_rates');models=read('fixed_primary_and_secondary_models');bounded=read('bounded_logistic_reproduction')
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    for i,role in enumerate(['Batter','Defense']):
        for j,truth in enumerate(['estimated_correct','estimated_wrong']):
            ax=axes[i,j];s=strata[strata.dimension.eq('inning')&strata.role.eq(role)&strata.geometric_call.eq(truth)].copy();s['inning']=s.level.astype(int);s=s.sort_values('inning')
            ax.errorbar(s.inning,s.rate,yerr=1.96*s.se,fmt='o-',capsize=3,color=BLUE if j==0 else ORANGE)
            ax.axvspan(.5,3.5,color='.92');ax.axvspan(6.5,9.5,color='.92')
            label=role if role=='Batter' else 'Defense (secondary)'
            ax.set(xticks=range(1,10),xlim=(.6,9.4),xlabel='Inning',ylabel='Challenges / opportunities',title=f'{label}: '+('estimated-correct calls' if j==0 else 'estimated-incorrect calls'))
            ax.yaxis.set_major_formatter(PercentFormatter(1));ax.text(.03,.97,f'{int(s.opportunities.sum()):,} opportunities\n{int(s.challenges.sum()):,} challenges',transform=ax.transAxes,va='top',fontsize=9)
    fig.suptitle('Challenge selection by inning and measured call correctness\nExploration games; bars are two-way game/person 95% intervals',fontsize=14)
    savefig(fig,'01_rates_by_inning','Original inventory-supported sample, valid geometry, absolute oriented margin>0.5in. Shading marks primary early1–3 and late7–9 periods; middle innings descriptive. Two-way game/batter (or receiver) normal intervals, no independent-pitch assumption. Defense is secondary collective fielding attribution.')

    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
    for ax,truth in zip(axes,['estimated_correct','estimated_wrong']):
        s=raw[raw.role.eq('Batter')&raw.geometric_call.eq(truth)].set_index('period').loc[['early','late']]
        color=BLUE if truth=='estimated_correct' else ORANGE
        ax.errorbar([0,1],s.rate,yerr=1.96*s.se,fmt='o-',lw=2,capsize=4,color=color)
        for i,r in enumerate(s.itertuples()):ax.annotate(f'{r.challenges:,} / {r.n:,}\n{100*r.rate:.2f}%',(i,r.rate+1.96*r.se),xytext=(0,8),textcoords='offset points',ha='center',va='bottom',fontsize=10)
        ax.set(xticks=[0,1],xticklabels=['Innings 1–3','Innings 7–9'],xlim=(-.35,1.35),ylim=(0,float((s.rate+1.96*s.se).max())*1.35),ylabel='Batter challenges / opportunities',title='Estimated-correct strikes' if truth=='estimated_correct' else 'Estimated-incorrect strikes')
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    fig.suptitle('Batters challenge more often late in both geometric strata\nRaw rates with two-way game/batter 95% intervals',fontsize=14)
    savefig(fig,'02_early_late_selection','Batter primary population. Numerators are observed requests; denominators include challenged and unchallenged initial called strikes with inventory, tracking and >0.5in buffer. Classification uses measured geometry identically for both. These are conditional opportunity rates, not true-positive/false-positive measures of perception.')

    changes=read('selection_changes');fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    for ax,truth in zip(axes,['estimated_correct','estimated_wrong']):
        r=changes[changes.role.eq('Batter')&changes.contrast.eq('correct_late_minus_early' if truth=='estimated_correct' else 'wrong_late_minus_early')].iloc[0]
        a=models[models.role.eq('Batter')&models.geometric_call.eq(truth)].iloc[0];b=bounded[bounded.role.eq('Batter')&bounded.geometric_call.eq(truth)].iloc[0]
        for i,(label,row,color) in enumerate([('Raw difference',r,GRAY),('Fixed within-batter LPM',a,BLUE),('Training-fit bounded check',b,ORANGE)]):
            ax.errorbar(100*row.estimate,i,xerr=1.96*100*row.se,fmt='o',capsize=4,color=color,label=label)
        ax.axvline(0,color='.5',ls=':');
        if truth=='estimated_correct':threshold=ax.axvline(.5,color='#7b5291',ls='--',label='Practical threshold: 0.5 pp')
        ax.set(yticks=[0,1,2],yticklabels=['Raw','Within-batter LPM','Bounded logistic'],xlabel='Late − early challenge probability (percentage points)',title='Estimated-correct strikes' if truth=='estimated_correct' else 'Estimated-incorrect strikes',ylim=(2.5,-.5))
        if truth=='estimated_correct':ax.legend(handles=[threshold],fontsize=8,loc='upper left')
    fig.suptitle('Raw and adjusted contrasts agree in direction',fontsize=15)
    savefig(fig,'03_raw_adjusted_contrasts','LPM uses exploration data, unchanged specification, and two-way game/batter CR1 uncertainty. Bounded logistic fits only original training603 with fixed lambda10 slopes/lambda50 player intercepts and standardizes common exploration covariates; its approximate interval includes fit and target uncertainty, omits penalization bias. Working-model targets differ. Practical threshold applies to the correct-call primary only; all estimates exploratory.')

    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
    for ax,truth in zip(axes,['estimated_correct','estimated_wrong']):
        s=strata[strata.dimension.eq('own_inventory')&strata.role.eq('Batter')&strata.geometric_call.eq(truth)]
        for inventory,color in [('1',ORANGE),('2',BLUE)]:
            a=s[s.level.eq(inventory)].set_index('period').reindex(['early_or_middle','late'])
            ax.errorbar([0,1],a.rate,yerr=1.96*a.se,fmt='o-',capsize=3,color=color,label=f'{inventory} remaining')
        ax.set(xticks=[0,1],xticklabels=['Innings 1–3','Innings 7–9'],xlim=(-.2,1.2),ylabel='Batter challenges / opportunities',title='Estimated-correct strikes' if truth=='estimated_correct' else 'Estimated-incorrect strikes')
        ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(fontsize=9)
        ax.text(.03,.97,f'{int(s.opportunities.sum()):,} opportunities',transform=ax.transAxes,va='top',fontsize=9)
    fig.suptitle('Challenge use rises within both remaining-inventory groups\nRaw two-way game/batter 95% intervals',fontsize=14)
    savefig(fig,'04_inventory_patterns','Only early/late batter opportunities, stratified by pre-pitch own inventory. Inventory is shared between offense and defense and depends on earlier failed challenges. These selected-state comparisons do not identify the causal value of preserving a challenge. Interactions and within-inventory adjusted results are in the diagnostic table.')

    s=read('geometry_sensitivity');s=s[s.geometric_call.eq('estimated_correct')]
    labels={'nominal':'Primary: radius 1.45 in; buffer 0.5 in','radius_min':'Radius 1.4324 in (9 in circumference)','radius_max':'Radius 1.4722 in (9.25 in circumference)',
        'margin_minus_quarter':'Signed call-error margin −0.25 in','margin_plus_quarter':'Signed call-error margin +0.25 in','margin_minus_half':'Signed call-error margin −0.50 in','margin_plus_half':'Signed call-error margin +0.50 in',
        'z_minus_quarter':'Vertical location −0.25 in','z_plus_quarter':'Vertical location +0.25 in','robust_core_buffer1':'Robust core: buffer 1.0 in'}
    fig,ax=plt.subplots(figsize=(10,6),layout='constrained')
    for i,r in enumerate(s.itertuples()):ax.errorbar(100*r.estimate,i,xerr=1.96*100*r.se,fmt='o',capsize=3,color=BLUE if r.scenario=='nominal' else GRAY)
    ax.axvline(0,color='.4',ls=':');ax.axvline(.5,color='#7b5291',ls='--')
    ax.text(.49,.98,'+0.5 pp threshold',rotation=90,transform=ax.get_xaxis_transform(),va='top',ha='right',fontsize=8,color='#7b5291')
    ax.set(yticks=range(len(s)),yticklabels=[labels[n] for n in s.scenario],ylim=(len(s)-.5,-.6),xlabel='Adjusted late − early correct-call challenge probability (pp)',title='Prespecified geometric stress checks retain the primary direction\nBatter correct-call stratum; two-way clustered 95% intervals')
    savefig(fig,'05_geometry_stress_checks','All ten planned scenarios, no preferred threshold chosen. Same fixed model form; each scenario changes classifications and learns transformations from training games only. Quarter/half-inch coherent shifts are stress magnitudes, not calibrated confidence limits for optical error. Robust core guarantees the label remains beyond the0.5in boundary buffer under absolute signed-margin error<=0.5in. Margins remain measured proxies.')

    players=read('primary_player_support');influence=read('leave_one_cluster_refits');fig,axes=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
    counts=pd.cut(players.opportunities,[0,9,24,49,99,np.inf],labels=['1–9','10–24','25–49','50–99','100+']).value_counts(sort=False)
    axes[0].bar(range(len(counts)),counts,color=BLUE,alpha=.8);axes[0].set(xticks=range(len(counts)),xticklabels=counts.index,xlabel='Correct-call opportunities per batter',ylabel='Batters',title='Support: 640 batters; 603 in both phases')
    full=models[models.role.eq('Batter')&models.geometric_call.eq('estimated_correct')].estimate.iloc[0]*100
    for ax,unit in zip(axes[1:],['game','player']):
        a=influence[influence.unit.eq(unit)].exact_refit_estimate*100
        ax.hist(a,bins=25,color=ORANGE if unit=='game' else BLUE,alpha=.8);ax.axvline(full,color='black',ls='--')
        ax.set(xlabel='Exact refitted late − early effect (pp)',ylabel='Cluster deletions',title=f'Leave one {unit} out (n={len(a):,})')
    fig.suptitle('The primary association is not driven by one player or game',fontsize=14)
    savefig(fig,'06_support_and_influence','Full primary sample includes zero-challenge batters, no challenge-count restriction. Exact point refits delete each game or batter while holding training transformations fixed; remaining player effects are reabsorbed after game deletion. One vanished nuisance indicator is removed algebraically while the primary coefficient remains estimable. Histograms diagnose influence, not confidence distributions.')


def protocol():
    prep_sha=sha(OUT/'frozen_training_preprocessing.json')
    spec=dict(status='DRAFT_READY_FOR_REVIEW_NOT_FROZEN_NOT_EXECUTED',date='2026-11-12',
        owner='H3 late-game batter challenge selection; sole proposed primary for original483 IDs. Historical trajectory protocols preserved; ownership decision documented separately.',
        primary_population='2026 regular-season regulation initial called strikes, ordinary delivered take, own pre-pitch inventory>=1, inning1-3 or7-9, valid measured ABS geometry, oriented margin< -0.5in. Include zero-challenge and single-phase batters.',
        primary_hypothesis='Positive within-batter late-minus-early challenge probability difference',
        model='Unpenalized OLS with batter fixed intercepts, late indicator, exact existing Context nuisance basis. Fit estimating equation on protected sample only; training603 defines all transforms.',
        metric='Late-indicator coefficient in probability points; report percentage points',
        uncertainty='Two-way game/batter cluster CR1 with game+batter-game×batter subtraction and (N-1)/(N-A-q) correction; normal1.95996398454 critical value, two-sided alpha0.05.',
        practical_threshold_probability=.005,
        preprocessing_file='frozen_training_preprocessing.json',preprocessing_sha256=prep_sha,
        support_failure=dict(min_games=50,min_batters=50,min_both_period_batters=50,min_both_period_opportunity_share=.95,min_opportunities_each_phase=100,min_challenges_each_phase=20,
            rule='A prespecified adequacy gate, never a filter on individual players. Failure makes primary inference inconclusive; report counts and estimate if identifiable, no replacement primary.'),
        numerical_failure='Late collinear, rank failure, N<=A+q, condition number>1e8 after nuisance pruning, nonpositive primary two-way variance, or nonfinite values: inconclusive, no alternate inference chosen.',
        secondaries='Incorrect-call batter contrast; adjusted wrong-minus-correct change with joint covariance; fielding; inventory/month/starter diagnostics; fixed bounded training-only model; all ten existing geometry scenarios. Descriptive, no extra confirmatory claims.',
        execution='No evaluator provided or run; all current scripts reject reserved game IDs.')
    jsave('frozen_protocol_draft',spec)
    write('test_set_ownership_decision.md','''# Protected-test ownership decision record

The user's current instruction selects H3, late-game ABS challenge selection, as the primary research direction and requests a483-game protocol draft. This draft therefore nominates H3's **batter estimated-correct-call early/late coefficient as the single primary endpoint** for that set. It is a documented proposed allocation, not a completed freeze or evaluation.

Earlier trajectory protocols remain unchanged as historical artifacts. They are not additional primary tests under this proposed H3 allocation. If both research directions are later retained for confirmatory claims, a new multiplicity/allocation decision must be written before any protected records are accessed. There is no clean opportunity to choose the preferred hypothesis after evaluating the same test set.

Status: ready for review, not frozen; no483-game outcomes or feature records accessed; no final evaluator executed. No new game split or reserved IDs were created.
''')
    write('frozen_protocol_draft.md',f'''# Protected483-game protocol — draft for review and freezing

**Status: not frozen and not executed.** This specifies one association test. The protected sample remains unopened. See [test-set ownership](test_set_ownership_decision.md); the old trajectory protocols are historical and are not concurrent primaries under this proposal.

## One primary question, model and endpoint

For batters on estimated-correct called strikes, test whether the late-inning coefficient is positive in

`challenge_i = batter_intercept[batter_i] + tau × late_i + X_i beta + error_i`.

`late=0` for innings1–3 and `late=1` for innings7–9. The primary effect is `tau`, reported as100×tau percentage points. The null for the single two-sided test is tau=0; a statistically positive result requires a positive estimate and a95% interval entirely above0. Alpha is0.05. A statistically negative result contradicts the directional hypothesis. There is one primary, with no choice between model families, roles, buffers, endpoints or test directions after final access.

## Protected population and exclusions

Use exactly the original483 `reserved_confirmation` IDs in the unchanged split; no redraw or replacement. At a future authorized run, load the complete pitch/challenge sequence for those games to reconstruct calls/inventories, then select2026 regular-season regulation ordinary delivered takes (`ball`, `blocked_ball`, `called_strike`), **initial human called strike**, own pre-pitch inventory>=1, inning1–3 or7–9, and finite `plate_x`, `plate_z`, `sz_top`, `sz_bot` with top>bottom. Exclude automatic/non-delivered events, swings and extra-inning observations. Inventory reconstruction must use both teams' earlier challenges on offense and defense, with unsuccessful current-pitch challenges charged afterward. Each team begins regulation with two; success retains inventory.

The analysis population is deliberately **inventory-supported**, not every rulebook-legal opportunity. Authoritative per-pitch position-player pitching and technical-outage flags are unavailable. Retain the established proxy; do not invent a legal classifier after reading final outcomes. Prior in-game fielding and<=70mph exclusions are diagnostic sensitivities only. No player minimum challenge count applies; retain zero-event and single-phase players in the primary fitting population. Record both-phase support separately.

Use the exact `(game_pk,at_bat_number,pitch_number)` match. Restore challenged pitches from `original_call`; use the ordinary description for unchallenged pitches. A review outcome is the **attempt** label and is never used to decide geometric correctness. For actual batter requests, recorded challenger ID must equal the pitch's batter ID. Catcher discrepancies are flagged without changing the batter actor or team inventory. Unmatched/duplicate/unresolved/internally inconsistent logs, missing game starts or impossible inventory halt the primary pending a documented blinded source correction; do not silently drop unfavorable games.

## Fixed geometry and preprocessing

Use2026 saved Statcast midpoint coordinates and ABS bounds exactly as stored, without replacing them using roster height or refitting a zone from calls. The rectangle is17in wide, centered at x=0. Compute signed Euclidean distance to that rectangle, then subtract a **modeled1.45in ball radius**, giving a rounded corner boundary. Distance<0 means the ball center is within the expanded strike region. Batter oriented margin equals that distance. The primary estimated-correct stratum requires margin **strictly below−0.5in**. Exact±0.5in observations belong to the omitted ambiguous band. Missing geometry is excluded and counted; it is not imputed into a correctness stratum.

Every transform is the saved original-training603 correct-call stratum transform, fitted on all regulation innings, including middle innings, and independent of final games. [Exact numerical parameters](frozen_training_preprocessing.json), primary key `Batter_estimated_correct`, SHA256 `{prep_sha}`. No transformation, knot, scaling or category is learned from exploration or final games. The serialized contexts and immutable source checksums are retained.

`X` is the existing `Context(geometry=True,phase=False,month=True)` basis:

-11 count indicators for all pre-pitch ball/strike states except0–0, with valid balls0–3 and strikes0–2;
- own inventory=1; opposing inventory=0 or1, reference2;
- May–September indicators; March pooled with April;
- batting score minus fielding score clipped to[−5,5], outs and number of occupied bases;
- batter-right and pitcher-right indicators; other valid category is left;
- breaking, offspeed and other pitch-family indicators, with fastball reference. Fastball=`FF,SI,FC`; breaking=`SL,ST,CU,KC,SV`; offspeed=`CH,FS,FO`; all other/missing pitch types=`Other`;
- release speed linearly, training-median imputation for missing speed, and a missing-speed indicator;
- the existing five-column cubic B-spline of oriented margin, clipped to[−8,+8]in, using exact training knots;
- sector indicators left/right/top/corner, bottom reference, from the original nearest-face/corner convention.

Continuous/design-column centering and scales are exactly the saved training values. The intercept and all-zero geometry-missing indicator are absorbed/redundant. Use the current deterministic two-pass Gram-Schmidt nuisance-pruning order, exposure column first, tolerance1e−7, with no outcome-based selection. Constant/redundant nuisance columns may be dropped by this rule; the late indicator must remain identifiable. Batter intercepts use stable numeric IDs, not names. Unknown/nonfinite required core fields, invalid counts/handedness/month/team context or nonfinite transformed values halt the primary; do not quietly encode unknown hands as left. Missing speed uses the fixed rule; infinite speed is a data failure.

Fit this unpenalized model on protected observations only; do not append development outcomes. Its slopes/intercepts are estimated by the predeclared estimating equation, so the endpoint is an adjusted association rather than held-out forecast accuracy. The no-late model is the reference specification; no predictive-score contest decides the primary.

## Two-way fitting uncertainty and reporting

Absorb batter means, obtaining within-batter design `Z` and residuals `u`. Let `A` be the number of batter intercepts and `q` the rank of retained within columns including late. Define cluster scores `S_g=sum(Z_i u_i)` by game, by batter, and by game×batter intersection. With `B=(Z'Z)^−1`, use

`V = ((N−1)/(N−A−q)) B [G/(G−1) sum_g S_g S_g' + P/(P−1) sum_p S_p S_p' − H/(H−1) sum_h S_h S_h'] B`.

Here G/P/H are the respective observed cluster counts. Report tau±1.95996398454×sqrt(V_tau,tau), two-sided normal p-value, counts by phase, players/games, both-phase support, design rank/condition, and all out-of-range LPM predictions. This sandwich includes fixed-specification outcome-model fitting uncertainty, conditional on training preprocessing. Do not use independent-pitch SEs, clip individual fitted values, replace a negative variance by zero, apply an ad hoc PSD repair, or switch to one-way clustering for a desired conclusion. Team-level/serial dependence beyond these clusters remains a limitation.

## Adequacy and failure rules

Before primary inference, require at least50 contributing games,50 batters,50 batters observed in both phases, at least95% of primary opportunities from both-phase batters, at least100 opportunities and20 challenges in **each phase**, and N>A+q. These are fixed rare-event/cluster adequacy gates, not player selection filters and not formal power guarantees. Rank failure of the late column, within-design condition number>1e8, nonfinite quantities or nonpositive primary two-way variance also makes primary inference unavailable. A nuisance-only vanished category is pruned algebraically; it does not itself invalidate an estimable late coefficient.

If any gate fails, report descriptive counts and the point estimate if identifiable, label the primary **inconclusive due to inadequate support/inference**, and do not promote a secondary model. Document source corrections and reruns transparently; no adjustments based on whether outcomes favor the hypothesis. Primary LPM predictions outside0–1 are reported as an expected working-model limitation; they do not trigger a model switch. The frozen bounded check remains a sensitivity analysis.

## Practical and statistical interpretation

The practical threshold is **+0.5pp**, or five additional challenges per1000 estimated-correct eligible calls. This is a behavioral scale, not an established run-value or rationality threshold.

| Result | Interpretation |
|---|---|
| Lower95% bound>+0.5pp | Positive association, with the prespecified material increase supported |
| Lower bound>0 but<=+0.5pp | Positive direction supported; material magnitude remains uncertain |
| Interval includes0 and upper bound>=+0.5pp | Inconclusive about both direction and the material increase |
| Upper bound<+0.5pp | The prespecified material increase is not supported and is ruled out under this model/interval; this is not proof tau=0 |
| Upper bound<0 | Negative association, contrary to the directional hypothesis |
| Any adequacy/numerical failure | Primary inconclusive, without substituting another endpoint |

Report the full interval so overlapping categories are clear: an interval can exclude a material increase while still allowing a small positive effect. Do not describe a nonsignificant result as proof of no difference. None of these cases establishes causation, worse perception, irrational choices or realized run consequences.

## Secondary analyses — never replacement primaries

Report the estimated-incorrect batter contrast and the jointly clustered difference between wrong- and correct-call changes; raw probability-gap and log-odds-separation summaries; collective defense; fixed inventory, month and first-recorded-pitcher diagnostics; all ten geometry scenarios; and the bounded logistic sensitivity. Secondary intervals are descriptive and unadjusted for multiplicity, with no additional confirmatory claims.

The bounded model is the already defined logistic specification trained on603 training games restricted to the corresponding early/late geometric stratum, lambda10 standardized slopes and lambda50 actor intercepts, unpenalized intercept. Use the saved [training models](frozen_training_bounded_models.pkl) without refitting on protected outcomes, and standardize by toggling late over common protected covariates. New batters get the population actor contribution0. Approximate two-way training-fit plus final-target influence intervals omit shrinkage bias; this differing estimand cannot overturn the primary classification by selection. No hyperparameter tuning or calibration uses final data.

Current code deliberately accepts only training/exploration IDs. No protected evaluator has been provided or executed. The source, transforms and this complete draft should be reviewed, assigned a version/date and cryptographic digest, and frozen **before** any future authorized access.
''')


def reports():
    audit=json.loads((OUT/'data_quality_audit.json').read_text());ma=json.loads((OUT/'model_audit.json').read_text());s=ma['primary_support']
    rates=read('four_selection_rates');effects=read('fixed_primary_and_secondary_models');sens=read('geometry_sensitivity');diag=read('exploratory_adjustment_diagnostics');influence=read('influence_summary')
    rate_table=rates.copy();rate_table['Rate [95% CI]']=[f'{100*r.rate:.2f}% [{100*r.ci_low:.2f}, {100*r.ci_high:.2f}]' for r in rates.itertuples()]
    rt=tab(rate_table[['role','geometric_call','period','challenges','n','Rate [95% CI]']].rename(columns={'role':'Role','geometric_call':'Estimated call','period':'Period','challenges':'Challenges','n':'Opportunities'}))
    sensitivity=sens[sens.geometric_call.eq('estimated_correct')]
    st=interval_table(sensitivity,['scenario','n','events'])
    joint=read('adjusted_discrimination_contrast')
    dt=diag.copy();dt['Estimate, pp [95% CI]']=[pp(r) for r in dt.itertuples()]
    write('validated_preliminary_analysis.md',f'''# Validated preliminary analysis

**The reported primary result reproduces exactly.** Early estimated-correct batter challenges are264/18,606 (1.42%); late466/14,069 (3.31%). The unchanged within-batter model gives **+1.816pp, two-way95% CI[+1.384,+2.249]**, on32,675 opportunities/730 challenges. This remains exploratory.

## Independent reconstruction and sample

All substantive SQL queries explicitly whitelist the original603 training and1339 exploration IDs. No reserved game records were read. Independent challenge-key joins, search-based pre-pitch inventory counts, and a separate signed-rectangle geometry implementation reproduce every opportunity key, initial call, actor, inventory, attempt, success and finite margin in the earlier sample. The source has573,061 permitted raw pitch rows and8414 challenges:168 occur in extra innings, leaving the8246 regulation challenges retained among273,270 inventory-supported opportunities. There were no unmatched/duplicate challenge keys, unresolved results, illegal inventories or batter/pitcher identity mismatches. Four thousand five hundred thirty-five descriptions reflect corrected calls and must be restored from the initial-call log; all final calls match the descriptions.

Full flow is in [detailed_sample_flow.csv](detailed_sample_flow.csv). Missing geometry excludes115 opportunities from classification, without labeling them correct/incorrect. Two catcher discrepancies do not change the batter result or team inventory. Reviews are used to recover initial calls and identify attempts; the same geometry formula labels challenged and unchallenged pitches. “Unchallenged” does not mean “correct.”

Savant's [CSV definitions](https://baseballsavant.mlb.com/csv-docs) identify2026 positions as middle-of-plate and2026 bounds as ABS-defined. The saved top/bottom imply the same batter height to less than0.000001in under the27%/53.5% rule, a consistency check rather than an independent height validation. The [official ABS specification](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) supports the17in rectangle, midpoint plane and any-ball-contact rule. A1.45in modeled radius expands the rectangle with rounded corners; it is not a claim about every ball's exact diameter. [Rule3.01](https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf) gives circumference9–9.25in, corresponding to radii1.4324–1.4722in.

Measured classification agrees with8241/8245 tracked review outcomes. Four disagreements are saved; three are within0.005in, one estimated-incorrect batter call at+0.7667in was upheld. Beyond the0.5in band there is one disagreement among6140 reviewed pitches, **none in the primary estimated-correct batter stratum**. This selected review sample cannot establish optical accuracy for all unchallenged calls. Source edge-distance magnitudes agree to tiny rounding differences and are not an independent measurement system.

Authoritative position-player-pitching and outage flags are absent. A prior in-game nonpitcher-fielding flag identifies366 opportunities with zero challenges;35 enter the primary sample. Excluding those35 leaves+1.814pp, almost unchanged. This incomplete diagnostic is not a legal classifier. A<=70mph exclusion also barely changes the result but cannot identify every position player. The proposal must continue to say **inventory-supported opportunities**, rather than claiming a fully rulebook-legal denominator.

## Four selection probabilities and changes

{rt}

All displayed intervals here cluster in both game and actor; they are slightly wider than the earlier game-only raw-rate intervals. Point rates and the primary adjusted interval do not change.

![Selection by inning](figures/01_rates_by_inning.png)

For batters the raw correct-call increase is+1.89pp [1.53,2.26] and the raw incorrect-call increase+5.48pp [2.42,8.53]. Under the unchanged separate within-player models, these become+1.82pp [1.38,2.25] and+4.55pp [0.19,8.92]. Pairing shared games/players across strata gives an adjusted difference between those changes of **+2.74pp [−1.64,+7.11]**. The incorrect-call stratum is much less precise.

The raw wrong-minus-correct probability gap rises18.42→22.00pp, while wrong-versus-correct log-odds separation falls by0.552 [−0.778,−0.327]. Those summaries use different scales and are not contradictory. More use on both strata supports a broad increase in observed challenge aggressiveness; a scale-invariant improvement in discrimination is not established. Neither these geometric groups nor their changes identify perceptual sensitivity, private confidence or decision quality.

Defense is secondary: adjusted correct-call increase+1.02pp [0.83,1.21], incorrect-call increase+14.56pp [9.49,19.63]. The receiver represents collective fielding behavior, not isolated catcher perception. No defensive endpoint is promoted to primary.

## Fixed-model reliability and support

The primary model uses640 batters and1339 games;603 batters appear in both periods. They supply32,609/32,675 opportunities (99.80%) and all730 challenges. There are498 batters with at least five opportunities in each period. The median batter has39 primary opportunities and one challenge;311 have none. All are retained. [Player support](primary_player_support.csv) includes phase-specific opportunities/challenges and design weights.

After absorbing batter effects, the retained design has39 columns and condition number101.94. Independent SVD coefficients and independently grouped two-way covariance match the primary implementation to numerical precision. The fitted linear equation includes12,384/32,675 predictions below0 or above1 (37.90%); [model_audit.json](model_audit.json) gives the full range and breakdown. This is a working linear risk-difference association, not a calibrated individual probability model. Predictions are not clipped and no alternate primary is chosen.

The already defined training-only bounded logistic check reproduces **+1.56pp [1.01,2.11]**. Its common-covariate predicted levels and approximate fit/target intervals have a different target and shrinkage bias; agreement is useful sensitivity evidence, not proof that either model is correctly specified.

Exact deletion of every game and every batter refits the estimating equation, holding training transforms fixed and reabsorbing remaining player effects. All1979 primary coefficients remain identifiable. One deleted game removes a nuisance missing-speed indicator, handled algebraically; it does not justify dropping that deletion. Game-deletion estimates range1.788–1.854pp; player-deletion estimates1.763–1.857pp. Largest changes are0.038pp and0.053pp. No single cluster accounts for the finding. These refit distributions are influence diagnostics, not bootstrap confidence intervals.

Squared partialled-late design variation has inverse-concentration values373.2 batters and914.2 games; the largest shares are0.657% and0.296%. These summarize design concentration, not the number of independent observations or a formal effective sample size. Covariance remains two-way clustered.

![Support and cluster deletion](figures/06_support_and_influence.png)

## Alternative explanations — all new specifications exploratory

{tab(dt[['diagnostic','term','n','events','Estimate, pp [95% CI]']])}

Adding count/inventory, the other fixed controls and geometry changes the estimate modestly. Restricting to both-phase batters or those with five opportunities per phase also leaves it similar. Adding the first-recorded-pitcher indicator gives+1.50pp [0.79,2.20], with more uncertainty. That indicator distinguishes the opening pitcher from replacements, not workload, pitcher quality or true starter role on opener days; early/late collinearity limits interpretation.

Separate adjusted inventory estimates are+2.03pp with one remaining and+1.76pp with two. The late×last-inventory interaction is+0.24pp [−0.51,+1.00], so a distinct last-challenge amplification is uncertain. Inventory does not statistically remove the association. It also does not identify the proposed motive: inventory depends on previous choices and is shared between offense/defense. Less future value near the end is a plausible mechanism, alongside substitutions, changing pitch quality, leverage, fatigue and coaching.

[stratified_rates.csv](stratified_rates.csv) reports both geometric strata by count, score sign and closeness, inventory, pitch family, training-defined velocity terciles, boundary distance, month and opening/replacement pitcher. Sparse or zero-event cells retain counts but have explicitly unavailable asymptotic intervals; no such cell is hidden or used to choose a specification. All fixed primary controls remain unchanged. The primary uses linear clipped score/speed, count indicators, a distance spline and boundary sectors, not a fully saturated model of every game situation.

![Inventory patterns](figures/04_inventory_patterns.png)

## Geometry sensitivity — all ten planned checks

{st}

Regulation radius endpoints are independently defined. Symmetric quarter/half-inch signed-margin shifts bracket modest systematic displacement and the inherited buffer scale; vertical quarter-inch shifts check direction-specific error. They were specified before fitting and are stress scenarios, not estimated error distributions. MLB describes tracking error near one-sixth inch; our larger shifts are stress checks. [Technology overview](https://www.mlb.com/news/ball-strike-challenge-system-2026).

Across these scenarios the adjusted correct-call increase ranges **1.50–2.04pp**. The robust core uses a1.0in buffer, guaranteeing the label remains more than0.5in from the boundary under signed-margin error bounded by0.5in; it yields+1.50pp [1.11,1.89]. Classification counts change, so the intervals do not form a combined measurement-error confidence band. Coherent shifts do not cover arbitrary differential error by inning, player or stadium. All incorrect-call results, including wider intervals crossing zero in some scenarios, remain in [geometry_sensitivity.csv](geometry_sensitivity.csv). No favorable radius, offset or buffer is selected.

![Geometric stress checks](figures/05_geometry_stress_checks.png)

## Assessment

The primary behavioral association is reproducible, has strong within-player phase support, survives these prespecified checks and is not driven by one cluster. Submission is defensible as a **focused empirical extension with an openly approximate eligibility/geometry definition**. It is not a new discovery that preserving inventory has value, nor evidence of deteriorating perception or suboptimal decisions. The newer dynamic-policy literature narrows novelty; see [literature update](literature_and_framing.md). No reserved evaluation has been run.
''')

    write('literature_and_framing.md','''# Literature update and research framing

Reviewed12 November2026. These are primary papers, official definitions and inspected methods, not a numerical benchmark imported from a full-season public dataset. No external2026 player/game records were downloaded. This targeted review cannot establish first-ever novelty.

**Lee, Han, Lee and Ko (2026).** [When the Strike Zone Becomes Algorithmic](https://arxiv.org/html/2609.25525v1), especially Sections3 and6.2, already reconstructs opportunities and studies geometry, observable information, and remaining challenges. Our contribution is a narrowly defined within-batter early/late association separated by measured call correctness, with explicit geometry, support and refit checks. Opportunity-based modeling itself is not new.

**Pipping-Gamón, Sissman, Dodson and Wyner (2026).** [Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System](https://arxiv.org/html/2610.39452v1),29 October, was not included in the earlier candidate comparison. We inspected Sections2,3.3–3.4,4.2 and5.2 plus AppendixA.2. It reconstructs original calls, spherical/rounded geometry and opportunities, calibrates choice uncertainty with contextual probit models, and uses dynamic programming to value a lost challenge. Its policy explicitly varies with game stage and remaining inventory. It separates sensory and action uncertainty as an identification issue and acknowledges fixed-fit bootstrap limits. This is direct prior work on our proposed opportunity-cost mechanism. We therefore claim neither the mechanism nor a novel optimal strategy. Our simpler observational question measures an early/late correct-call risk difference with within-player controls and two-way fitting uncertainty; it does not estimate run-value optimality. No published numerical results or datasets from that paper enter our analysis.

**Official metrics.** [Savant definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) distinguish legal opportunities from strategically reasonable pitches and model-based expected decisions. Our denominator approximates legal eligibility because position-player/outage flags are missing. Our geometric strata include all qualifying pitches, not just reviewed or strategically reasonable ones. We do not use official expected challenges as expected success conditional on a player's selected pitches.

**Earlier independent work.** The saved [candidate literature review](../abs_research_candidates/literature_review.md) documents aggregate transfer/shrinkage and challenged-pitch composition analyses. Basic late-inning success decline is already known. Those artifacts remain unchanged; this update supersedes an overly broad novelty reading of the selected candidate.

The defensible contribution is an undergraduate empirical extension: independently audit the opportunity denominator, estimate one interpretable within-batter risk difference, examine call-classification uncertainty, and test a frozen association on an untouched sample. It is useful to distinguish more willingness to challenge from more accurate perception. A player can reasonably accept more failed requests as the remaining chance to use inventory shrinks, but the observed association cannot identify that motive. Even a confirmed effect would not measure strategy value without private beliefs, correction values and counterfactual future opportunities.
''')

    write('research_proposal.md','''# Late-Game ABS Challenge Selection: Opportunity Quality and Remaining Inventory

## Research question

Among inventory-supported ABS challenge opportunities, how does challenge use on geometrically correct and incorrect calls differ between innings1–3 and7–9, after accounting for player composition, remaining challenges, and game context?

## Motivation and baseball relevance

An ABS challenge is a limited resource. A failed request costs the team a challenge that might be useful later, while a successful request preserves it. A player facing an uncertain call early in the game may therefore make a different choice from one facing a similar call near the end. Lower late-game overturn rates alone cannot tell us whether players recognize calls less accurately, face different opportunities, or become more willing to challenge.

I will study the decision over all observed opportunities, including pitches players leave unchallenged. The primary outcome is the chance that a batter challenges a called strike estimated to be correct. That rate does not measure poor decision-making: a player does not observe the tracking system's coordinates, and the value of saving a challenge can change. Incorrect-call challenge use provides a complementary description of the policy.

## Existing literature

Lee et al. [1] already study opportunity-based challenge decisions using pitch geometry, available information and inventory. The more recent *Challenge or Pass?* [2] directly models dynamic challenge allocation. Our study is a focused empirical extension, with a simple within-batter contrast and an independently audited measurement pipeline. It does not introduce the opportunity-cost mechanism or an optimal policy. Savant's definitions [3] also distinguish legal opportunity from whether a challenge is strategically attractive.

## Hypothesis

The primary hypothesis is that batters are more likely to challenge **estimated-correct called strikes in innings7–9 than in innings1–3**, after the fixed adjustment. I will also describe changes in challenging estimated-incorrect strikes. These outcomes can indicate broader observed challenge use, but cannot separately identify perceptual accuracy, private confidence or rationality. Defensive decisions are secondary.

## Data and sample

The existing2026 SQLite database contains pitch tracking, original and reviewed calls, stable player IDs, challenge outcomes and game context. Development uses the original603 training and1339 exploration games. The483 reserved games remain unopened. Across the permitted games there are273,270 regulation inventory-supported opportunities and8246 challenges. The primary preliminary analysis contains32,675 early/late estimated-correct batter opportunities and730 challenges in the exploration games.

I reconstruct each original human call before selecting opportunities, because the stored pitch description can reflect an overturned ruling. A batter opportunity requires an ordinary delivered take initially called a strike and at least one own challenge remaining before the pitch. Failed earlier requests reduce inventory; current-pitch losses apply afterward. I exclude extra innings, automatic calls, swings and missing/invalid tracking from geometric comparisons. Technical outages and authoritative position-player pitching status are unavailable, so I use the explicit term inventory-supported rather than claim a perfectly legal denominator.

Geometric correctness uses the saved2026 middle-of-plate coordinates and ABS zone bounds [4]. I expand the17-inch rectangle by a modeled1.45-inch ball radius, retaining rounded corners. Pitches within0.5 inch of the boundary are left unclassified. The same rule applies whether a pitch was challenged or left alone. This is estimated correctness, not an observed ABS ruling on every pitch.

## Methodology

I will first report attempt rates by inning, estimated correctness and remaining inventory. The primary model is a within-batter linear probability model with a late-inning indicator. It retains the existing controls for count, both teams' inventory, game month, score, outs, runners, handedness, pitch family, speed and flexible measured boundary distance/sector. Numerical transformations use only the original training games. The coefficient is an adjusted late-minus-early probability difference, reported in percentage points.

Two-way game/batter clustered intervals account for correlated observations and fitting the fixed estimating equation. I will report phase overlap, sparse cells, influence and out-of-range predictions. A linear model need not produce calibrated individual probabilities; I retain the already specified training-only bounded logistic model as a sensitivity check, without choosing a winner from its results. Geometry checks use all ten independently specified radius/offset/buffer scenarios. Inventory interactions and an opening-versus-replacement pitcher indicator are labeled exploratory diagnostics, not changes to the primary model.

## Preliminary findings — exploratory

Batters challenge264/18,606 estimated-correct opportunities early (1.42%) and466/14,069 late (3.31%). The raw increase is1.89 percentage points; the unchanged adjusted estimate is **+1.82 points (95% CI1.38 to2.25)**. The bounded check gives+1.56 points (1.01 to2.11). An independent call, inventory, key and geometry reconstruction reproduces the counts and effect.

![Figure1. Early/late batter challenge rates in both measured correctness strata. Numerators/denominators are shown; bars are two-way game/batter95% intervals. All results are exploratory.](figures/02_early_late_selection.png)

Incorrect-call use also rises, from19.84% to25.32%; its adjusted increase is+4.55 points (0.19 to8.92). The adjusted difference between the incorrect- and correct-call changes is+2.74 points, with an interval spanning zero (−1.64 to7.11). Absolute probability separation and relative-odds separation move differently. The evidence supports more frequent challenge use in both strata; it does not establish improved or deteriorating discrimination.

![Figure2. Raw and adjusted contrasts. LPM and bounded estimates use different working-model targets; the0.5-point practical threshold applies only to the estimated-correct primary.](figures/03_raw_adjusted_contrasts.png)

Support is substantial:603 of640 batters appear in both periods and supply99.8% of the primary opportunities. Excluding any one batter or game changes the estimate by at most0.054 point. Geometric stress estimates range1.50–2.04 points. These checks improve confidence in the descriptive association, while remaining part of development rather than confirmation.

## Limitations and alternative explanations

The primary LPM produces37.9% of individual fitted values outside0–1, so it should be read as a working linear association, with the bounded check reported alongside it. The sparse incorrect-call stratum is less stable. Tracking classifications are imperfect; high agreement on selected reviewed pitches does not validate every unchallenged pitch. The approximate legal denominator remains a limitation even though available position-switch/speed exclusions barely change the primary result.

Remaining inventory, count, score and pitch composition do not statistically remove the association. A diagnostic controlling opening/replacement pitchers gives a somewhat smaller estimate and greater uncertainty. The additional late effect with only one challenge remaining is itself uncertain. Changing inventory is the result of earlier decisions, and game stage also changes pitching, substitutions, leverage, fatigue and incentives. These observations cannot causally identify declining inventory value as the explanation.

![Figure3. Challenge rates within each inventory group. Inventory is a selected state determined by earlier requests; these patterns are descriptive.](figures/04_inventory_patterns.png)

## Planned confirmatory analysis

Before accessing protected records, I will review and freeze [one complete protocol](frozen_protocol_draft.md). It assigns one primary to the unchanged483-game set: the estimated-correct batter late coefficient in the fixed within-player model, with training-defined preprocessing and two-way clustered95% uncertainty. A positive result requires a positive estimate and an interval above zero; practical support requires the lower bound above **+0.5 percentage point**. Support or numerical failures make the primary inconclusive rather than trigger another model. Other correctness strata, defense, inventory and geometric sensitivities remain secondary.

The primary development SE is0.221 point. Simple square-root game-count scaling suggests roughly0.37-point SE and about a1.03-point80%-power detectable difference in483 games, but this is only a planning illustration: shared players, composition changes and specification uncertainty can invalidate that approximation. No protected counts or outcomes were used for it. Earlier trajectory tests will not remain concurrent primaries under this proposed allocation; ownership is documented separately. No final evaluation has been run.

## Expected contribution

This project will provide a transparent account of how late-game challenge selection differs across measured opportunities, with a clear separation between observed behavior and proposed motives. Its contribution is a careful undergraduate empirical extension and reproducible validation, rather than a claim to discover changing perception or the best challenge strategy. A null or inconclusive protected result will be reported under the same rules.

## References

1. Lee, K., Han, G., Lee, S., and Ko, J. (2026). [When the Strike Zone Becomes Algorithmic](https://arxiv.org/abs/2609.25525). Preprint.
2. Pipping-Gamón, J., Sissman, Z., Dodson, L., and Wyner, A.J. (2026). [Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System](https://arxiv.org/abs/2610.39452). Preprint. See the [literature update](literature_and_framing.md) for the inspected methods and precise scope distinction.
3. MLB, Baseball Savant. [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation).
4. MLB, Baseball Savant. [Statcast CSV Documentation](https://baseballsavant.mlb.com/csv-docs).
''')
    write('submission_assessment.md','''# Submission assessment

**Yes: the question is strong enough to submit as a focused undergraduate empirical proposal, with the stated limits.** The primary result reproduces independently, both-phase batter support is strong, individual cluster deletions are small, and all planned geometry checks retain its direction. The bounded probability sensitivity agrees without replacing the primary.

The submission should explicitly retain four qualifications: inventory-supported eligibility is approximate; geometric correctness is measured rather than universally reviewed; the LPM is a working association with many out-of-range individual predictions; and neither aggressiveness nor discrimination summaries identify perception or strategy quality. Sparse incorrect-call comparisons are secondary and less precise.

The newest dynamic-policy paper is close prior work. This proposal should be presented as a narrow empirical extension and reproducibility contribution, not an original inventory-value theory or optimal strategy. That modest contribution is scientifically defensible for STC220, subject to the instructor's requirements.

Before freezing, review the exact protocol, practical0.5-point threshold, adequacy gates and documented ownership of the protected set. No new specification needs to be chosen from the exploration outcomes. Additional code should be validated with synthetic/development inputs before any protected run. The protocol is ready for review; it is not yet frozen and has not been executed.
''')
    write('README.md','''# Late-game ABS research package

All new work is isolated here and in `analysis/late_game/`. Earlier artifacts remain unchanged; the483 reserved games were not accessed.

- [Research proposal](research_proposal.md) — submission draft in a direct undergraduate voice.
- [Validated preliminary analysis](validated_preliminary_analysis.md) — reconstruction, all four probabilities, fitting uncertainty, alternative explanations, geometric checks and limitations.
- [Protocol draft](frozen_protocol_draft.md) and [machine-readable draft](frozen_protocol_draft.json) — ready for review/freezing; not executed.
- [Test-set ownership decision](test_set_ownership_decision.md) — one proposed H3 primary; earlier trajectory protocols preserved.
- [Literature and framing](literature_and_framing.md) — includes the newer dynamic-policy paper and narrower novelty claim.
- [Submission assessment](submission_assessment.md).
- [Verification report](verification_report.md), [data-quality audit](data_quality_audit.json), [query ledger](query_ledger.json), [design](validation_design.json), and [source manifest](source_manifest.json).

## Reproduction

Use the existing `analysis/.venv`; exact versions are recorded in [requirements.txt](requirements.txt). No network download or protected-data access is needed. Run from repository root:

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/late_game/late_game_prepare.py
analysis/.venv/bin/python analysis/late_game/late_game_analyze.py
analysis/.venv/bin/python analysis/late_game/late_game_report.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python -m unittest discover -s analysis/late_game -p 'test_*.py'
analysis/.venv/bin/python analysis/late_game/late_game_verify.py
```

Preparation opens SQLite read-only with explicit1942-game whitelists and reconstructs calls/inventories independently. Analysis rejects any ID outside training/exploration and never implements a final-evaluation stage. Frozen numerical transforms, bounded training models and all tables are retained. Late-game code is in a subdirectory so earlier top-level-source protection checks continue to work.

Publication figures are PNG plus editable SVG under `figures/`, with individual text captions. They show inning rates, early/late selection, raw/adjusted contrasts, inventory patterns, all geometric checks and support/influence. Main diagnostic outputs are `exploratory_adjustment_diagnostics.csv`, `geometry_sensitivity.csv`, `classification_transitions.csv`, `stratified_rates.csv`, `primary_player_support.csv` and all1979 exact cluster-deletion refits.

Byte hashes protect493 earlier files. Source DB size/mtime and original split hash are checked, rather than rereading or hashing the entire multi-gigabyte DB. Check manifests record current code/outputs and make no claim that statistical assumptions or causal identification have been proven. Deterministic numerical results should reproduce within floating-point tolerance; platform-dependent pickle/image/gzip metadata need not be byte-identical.
''')
    write('requirements.txt','\n'.join(f'{n}=={importlib.metadata.version(n)}' for n in ['numpy','pandas','scipy','statsmodels','patsy','matplotlib','tabulate']))
    jsave('source_manifest',dict(inspected_on='2026-11-12',local_database='Data/MLB.sqlite: read-only explicit1942-game whitelist',
        original_split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),earlier_inputs={n:sha(OLD/n) for n in ['mlb_opportunities.pkl.gz','selected_branch_opportunity_associations.csv','selected_branch_bounded_associations.csv']},
        web_sources=[dict(url=u,use=use) for u,use in [
            ('https://baseballsavant.mlb.com/csv-docs','2026 coordinates/bounds definitions'),
            ('https://baseballsavant.mlb.com/abs-metrics-documentation','Legal eligibility versus reasonable pitches'),
            ('https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf','Official2026 ABS geometry and inventory announcement'),
            ('https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf','Rule3.01 circumference, PDFpage16'),
            ('https://www.mlb.com/news/ball-strike-challenge-system-2026','Tracking-error context only; no calibration sample'),
            ('https://arxiv.org/html/2609.25525v1','Opportunity/geometry/inventory methods'),
            ('https://arxiv.org/html/2610.39452v1','Full methods Sections2,3.3-3.4,4.2,5.2,AppendixA.2; dynamic opportunity cost already studied')]],
        web_access='Read through browser research tools; no external2026 game/player records or numerical paper results imported. URLs are live citations, not archived snapshots.',
        unavailable='Authoritative per-pitch position-player status, outages, private confidence, coaching and counterfactual strategic value.'))


if __name__=='__main__':
    protect();protocol();reports();figures()
    jsave('package_manifest',dict(status='generated',reserved_records_accessed=False,final_evaluation_executed=False,
        code_hashes={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'analysis/late_game').glob('*.py'))},
        reports={p.name:sha(p) for p in sorted(OUT.glob('*.md')) if p.name!='verification_report.md'},
        numerical_transforms_sha256=sha(OUT/'frozen_training_preprocessing.json'),figures=sorted(p.name for p in FIG.glob('*.png'))))
    print('Generated proposal, validation report, literature update, protocol draft and six PNG/SVG figures.',flush=True)
