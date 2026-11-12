"""Concise development report, figures and a frozen draft protocol; no DB access."""
from pathlib import Path
import hashlib
import json
import os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parent/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/trajectory_development_v3'
FIG=OUT/'figures'


def read(name):return pd.read_csv(OUT/(name+'.csv'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write_json(path,value):path.write_text(json.dumps(value,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def table(f):
    def fmt(x):
        if pd.isna(x):return '—'
        if isinstance(x,(int,np.integer)):return f'{x:,}'
        return str(x).replace('|','\\|')
    return '\n'.join(['| '+' | '.join(f.columns)+' |','| '+' | '.join(['---']*len(f.columns))+' |']+
        ['| '+' | '.join(fmt(x) for x in row)+' |' for row in f.itertuples(index=False,name=None)])


def summarize():
    gains=read('nested_paired_gains');primary=gains[gains.context.str.fullmatch('repeat_[01]')]
    main=primary.pivot(index=['role','comparison'],columns='context',values='logloss_gain').reset_index()
    main['mean_gain']=(main.repeat_0+main.repeat_1)/2
    save=main.copy();save.to_csv(OUT/'development_summary.csv',index=False)
    pred=pd.read_csv(OUT/'nested_oof_predictions.csv.gz')
    redundancy=[]
    for (repeat,role),sub in pred.groupby(['repeat','role']):
        for sector,ss in [('all',sub)]+list(sub.groupby('sector')):
            error=ss.approach_out-ss.g_direction
            redundancy.append(dict(repeat=repeat,role=role,sector=sector,n=len(ss),
                r2=float(1-np.sum(error**2)/np.sum((ss.approach_out-ss.approach_out.mean())**2)),
                rmse=float(np.sqrt(np.mean(error**2))),residual_sd=float(error.std())))
    pd.DataFrame(redundancy).to_csv(OUT/'nonlinear_direction_redundancy.csv',index=False)
    pairs=read('observed_matched_pairs');support_rows=[]
    for role in ['Batter','Defense']:
        sub=pairs[pairs.role.eq(role)]
        events=int(sub.high_y.sum()+sub.low_y.sum())
        support_rows.append(dict(role=role,pairs=len(sub),challenge_events=events,
            games=len(set(sub.high_game)|set(sub.low_game)),
            mean_residual_direction_gap=float(sub.residual_direction_difference.mean()) if len(sub) else 0.,
            inferential_effect_estimate='withheld: insufficient observed event support' if len(sub)<20 or events<20 else 'descriptive only; further joint-support validation required'))
    pd.DataFrame(support_rows).to_csv(OUT/'observed_support_summary.csv',index=False)
    return main,pd.DataFrame(redundancy),pd.DataFrame(support_rows)


def figures():
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.titleweight':'bold','svg.fonttype':'none','figure.facecolor':'white'})
    colors={'Batter':'#246b86','Defense':'#a54832','Combined':'#303744'}
    def save(fig,name):
        fig.savefig(FIG/(name+'.png'),dpi=220,bbox_inches='tight');fig.savefig(FIG/(name+'.svg'),bbox_inches='tight');plt.close(fig)
    gains=read('nested_paired_gains');g=gains[gains.context.str.fullmatch('repeat_[01]')]
    comparisons=['A_tuned_to_B_selected','B_selected_to_C_direction','D_surrogate_to_E_residual']
    titles=['Conventional B versus tuned A','Direction beyond selected B','Actual direction beyond nonlinear surrogate']
    fig,axes=plt.subplots(1,3,figsize=(14,4.8),layout='constrained')
    for ax,comparison,title in zip(axes,comparisons,titles):
        for y,role in enumerate(['Batter','Defense','Combined']):
            for repeat,offset,marker in [(0,-.07,'o'),(1,.07,'^')]:
                value=g[g.role.eq(role)&g.comparison.eq(comparison)&g.context.eq(f'repeat_{repeat}')].logloss_gain.iloc[0]
                ax.plot(value*1000,y+offset,marker=marker,color=colors[role],ms=7,label=f'Repetition {repeat+1}' if y==0 else None)
        ax.axvline(0,color='#888888',lw=.9);ax.set(yticks=range(3),yticklabels=['Batter','Defense','Combined'],
            xlabel='Paired log-loss gain\n(nats per 1,000 opportunities)',title=title);ax.invert_yaxis()
    axes[0].legend(frameon=False,loc='best',fontsize=9)
    fig.suptitle('Training-game nested cross-validation: gains are small and mostly reproducible from conventional inputs',fontsize=13)
    fig.supxlabel('Positive favors the augmented model. Two repetitions of five outer game folds; points are not independent confidence intervals.',fontsize=9)
    save(fig,'nested_comparisons')

    candidates=read('final_training_candidate_scores')
    selected=read('final_training_selections')
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.6),layout='constrained')
    palette={'A':'#303744','linear':'#246b86','sector':'#b8792a','spline':'#80507b','surrogate':'#40845c'}
    for ax,role in zip(axes,['Batter','Defense']):
        sub=candidates[candidates.context.eq(f'final_training_{role}')]
        for family in ['A','linear','sector','spline','surrogate']:
            line=sub[sub.family.eq(family)].sort_values('logloss').drop_duplicates('alpha').sort_values('alpha')
            ax.plot(line.alpha,line.logloss,'o-',color=palette[family],label=family)
        r=selected[selected.role.eq(role)].iloc[0]
        ax.plot(r.B_alpha,r.B_inner_logloss,'*',color='black',ms=12,zorder=10)
        ax.set(xscale='log',xlabel='Mean-likelihood ridge penalty α',ylabel='Inner-CV log loss',title=role)
    axes[1].legend(frameon=False,fontsize=9)
    fig.suptitle('Final training-only penalty paths; star marks the locked conventional baseline',fontsize=13)
    fig.supxlabel('For each family and α, the better predeclared movement-block multiplier is shown. Final selection uses only these inner predictions.',fontsize=9)
    save(fig,'regularization_paths')

    summary=read('pilot_bootstrap_summary')
    fig,axes=plt.subplots(1,2,figsize=(11.7,4.6),layout='constrained')
    for ax,comparison,title in zip(axes,['B_selected_to_C_direction','D_surrogate_to_E_residual'],
        ['Direction beyond selected B','Actual direction beyond surrogate']):
        for y,mode in enumerate(['evaluation_only','refit_only','refit_and_evaluation']):
            r=summary[summary.role.eq('Combined')&summary.comparison.eq(comparison)&summary['mode'].eq(mode)].iloc[0]
            ax.plot([1000*r.low,1000*r.high],[y,y],lw=3,color='#246b86')
            ax.plot(1000*r['mean'],y,'o',color='#246b86')
        ax.axvline(0,color='#888888',lw=.9);ax.set(yticks=range(3),
            yticklabels=['Evaluation games only','Fit games + reselect models','Fit + evaluation games'],xlabel='Paired log-loss gain\n(nats per 1,000 opportunities)',title=title);ax.invert_yaxis()
    fig.suptitle('Model fitting and selection add uncertainty beyond fixed-model evaluation',fontsize=13)
    fig.supxlabel('Means and 2.5–97.5% ranges of 100 paired game resamples in one training-only pilot split. Conditional diagnostic, not a universal CV confidence interval.',fontsize=9)
    save(fig,'refitting_uncertainty')

    complexity=read('complexity_outer_metrics');details=read('outer_fit_stability');performance=read('nested_performance')
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.7),layout='constrained')
    for ax,role in zip(axes,['Batter','Defense']):
        for family in ['linear','sector','spline','surrogate']:
            sub=complexity[complexity.role.eq(role)&complexity.family.eq(family)]
            x=sub.effective_df.mean();y=sub.loss_sum.sum()/sub.n.sum()
            ax.plot(x,y,'o',color=palette[family],ms=8)
            offset=(-8,-14) if role=='Defense' and family=='surrogate' else (5,4)
            alignment='right' if role=='Defense' and family=='surrogate' else 'left'
            ax.annotate(family,(x,y),xytext=offset,textcoords='offset points',ha=alignment,fontsize=9)
        a=performance[performance.role.eq(role)&performance.model.eq('A_tuned')&performance.context.str.fullmatch('repeat_[01]')]
        x=details[details.role.eq(role)&details.model.eq('A_tuned')].effective_df.mean()
        y=np.average(a.logloss,weights=a.n)
        ax.plot(x,y,'s',color=palette['A'],ms=8);ax.annotate('A tuned',(x,y),xytext=(5,-10),textcoords='offset points',fontsize=9)
        ax.set(xlabel='Mean fitted effective degrees of freedom',ylabel='Outer-CV log loss',title=role)
        ax.margins(x=.35,y=.3)
    fig.suptitle('Every conventional family evaluated after its own training-only penalty selection',fontsize=13)
    fig.supxlabel('Outer-fold diagnostic scores do not select the final model. Lower log loss is better; effective df includes shrinkage.',fontsize=9)
    save(fig,'complexity_comparison')


def frozen_protocol():
    selections=read('final_training_selections')
    parameters=json.loads((OUT/'frozen_model_parameters.json').read_text())
    protocol=dict(status='Frozen draft for review; final evaluation NOT executed',
        primary_hypothesis='Boundary-relative physical approach improves challenge-attempt prediction beyond the locked, training-selected conventional baseline.',
        null='Delta = E[logloss(B)-logloss(C)] = 0; two-sided alpha 0.05. A positive effect is required to describe improvement.',
        primary_metric='Combined pitch-weighted mean paired natural-log loss gain across separate batter and defensive models.',
        practical_threshold_nats_per_opportunity=.001,
        practical_threshold_status='Planning yardstick frozen before new v3 CV results; one nat per 1000 opportunities. Not a validated strategic/run/win utility threshold.',
        training='Only the original 603 training games; no final refit on exploration or reserved games. Serialized parameters, preprocessing, surrogate and support are fixed.',
        model_selection='Predeclared nested-development procedure; final family/alpha/block multiplier selected by 3-fold game CV on the 603 training games, never by outer or exploration results.',
        baseline={r.role:dict(family=r.B_family,alpha=float(r.B_alpha),movement_penalty_multiplier=float(r.B_multiplier),
            training_opportunities=int(r.training_n),training_events=int(r.training_events),training_key_hash=r.training_key_hash) for r in selections.itertuples()},
        augmented='Exactly the same B columns, sample, transforms and penalties, plus training-full-B-residualized physical approach. Added-column penalty equals the selected conventional-block penalty; no new direction-specific tuning.',
        sample='2026 regular-season delivered ordinary takes, regulation innings 1-9, initial adverse human call, own pre-pitch inventory >=1; original complete finite kinematics/release/location/zone inputs, radial reconstruction <=0.25 inch, plate time in [0.1,1.2] s, forward vy, release y in [45,61]; no known catcher mismatch, unique noncorner normal; frozen human-call score in [0.2,0.8]; complete original controls; support cells on the saved per-role list. No evaluation-count filters.',
        eligibility='Inventory-supported opportunity proxy, not certified legal eligibility; no data-dependent position-player or outage flag invented. Unmatched/duplicate/inconsistent source records trigger a stopped audit and documented protocol amendment, not selective deletion after viewing effects.',
        geometry='Original y=17/24 ft, 17-inch rectangle, saved ABS height bounds and modeled 1.45-inch ball radius; original boundary-normal in/ft approach. No new physical-quartile intervention endpoint.',
        missing='Conventional measurements use serialized training-only medians/clipping/scales and training-defined indicators; no B-versus-C complete-case discrepancy.',
        uncertainty='Primary conditional 95% percentile interval from 10000 paired game bootstrap draws, seed 2202026; both roles in a game resampled together, pitch-weighted ratio recomputed. Secondary fitting sensitivity: 1000 independent training-game resamples, rebuild preprocessing and refit at frozen architecture/penalties, plus independent paired final-game resampling. Full end-to-end refit interval is a sensitivity and does not replace the primary endpoint.',
        interpretation={'positive':'Primary interval entirely above zero supports held-out predictive improvement in this opportunity proxy; does not establish perception or causality.',
            'material':'Interval lower bound >0.001 nats/opportunity supports improvement above the planning threshold; point estimate above threshold alone is insufficient.',
            'below_materiality':'Interval upper bound <0.001 rules out that planning magnitude at this interval precision, not all possible value.',
            'inconclusive':'Interval spanning zero or the planning threshold is inconclusive for the corresponding claim; a small point estimate is not a discovery.',
            'negative':'Report degradation if estimates/interval favor B; never swap baseline or promote a secondary result.'},
        secondary='Role-specific log loss/Brier/ROC AUC/average precision, frozen half-inch region diagnostics and nonlinear-surrogate comparisons. No confirmatory local causal or physical-quartile effect; no multiple-secondary discovery claims.',
        multiplicity='One combined primary comparison. All secondary comparisons descriptive; no switching roles, metric, region, support or centering based on final outcomes.',
        access='No final records are read by development/report/verification scripts. A future explicit request is required to execute the final evaluation; no execution occurs here.',
        historical_caveat='Reserved games informed older full-season aggregate descriptions before their reservation. The future test is prospectively frozen for this pipeline, not a historically pristine holdout.',
        artifacts={name:sha(OUT/name) for name in ['development_design.json','frozen_training_models.pkl','frozen_model_parameters.json','training_opportunities.pkl.gz']},
        split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'))
    path=OUT/'frozen_final_protocol.json'
    if path.exists():assert json.loads(path.read_text())==protocol,'Frozen draft changed; create a new protocol version instead'
    else:write_json(path,protocol)
    parameter_table=selections[['role','B_family','B_alpha','B_multiplier','training_n','training_events','training_games']].copy()
    parameter_table.columns=['Role','Baseline family','α','Movement multiplier','Training n','Events','Games']
    text=f'''# Frozen draft final-analysis protocol

**STC 220 · version 3 · Final evaluation has not been executed**

This document resolves the draft to exact training-selected models. The machine-readable [protocol](frozen_final_protocol.json) contains all rules and artifact hashes. Changes require a new version before any final-record access.

## Primary question and endpoint

Does the frozen physical boundary-relative approach variable improve challenge-attempt prediction beyond the frozen conventional baseline? Separate batter/defense models contribute to **one combined, pitch-weighted mean paired log-loss difference**, `Delta = mean(logloss_B − logloss_C)`, in nats/opportunity. Positive favors approach. Test zero difference using a two-sided **0.05** criterion; describe improvement only when the interval lies above zero. Brier, AUC, average precision and role-specific results are secondary.

The practical planning threshold is **0.001 nats/opportunity**, fixed in the development design before the new CV results: one nat per 1,000 opportunities. This is a transparent research yardstick, not a validated run/win valuation. Practical improvement requires the interval's lower bound to exceed it. An upper bound below it rules out that magnitude at the achieved precision. Otherwise materiality is uncertain.

## Frozen training and model specification

{table(parameter_table)}

Only the original 603 training games fit these artifacts. Final selection uses the fixed three-fold group-CV procedure and grid in [development_design.json](development_design.json). Neither outer-CV scores nor exploration outcomes select the final specification. A baseline family named `surrogate` includes the cross-fitted quadratic conventional-only approximation to direction; its prediction on a new pitch uses conventional inputs, not that pitch's actual approach. All final transforms and auxiliary models are serialized in [frozen_training_models.pkl](frozen_training_models.pkl); [frozen_model_parameters.json](frozen_model_parameters.json) lists exact B/C coefficients, penalties, support and physical residualization.

C adds the original physical approach after projecting it on the full B training design and standardizing the residual with its training SD. B's columns and penalties are identical in C. The added column receives the selected conventional-block penalty. No penalty or calibration is retuned on final games, and no exploration games are added to fitting.

## Population, sample and missingness

Use the original regular-season called-pitch opportunity proxy: delivered takes in innings 1–9, initial adverse human call restored from the raw challenge log, and relevant pre-pitch inventory ≥1. Reconstruct inventory with successful challenges retained and current-pitch failure losses applied afterward. Keep original finite trajectory/release/location/valid-zone requirements, reconstruction discrepancy ≤0.25 inch, plate time 0.1–1.2 seconds, forward velocity and release y 45–61 ft. Keep the original 17/24-ft middle plane, 17-inch zone rectangle, saved ABS height bounds and modeled 1.45-inch ball radius. Exclude known catcher mismatches, corner/ambiguous normals and rows outside the **frozen 20–80% human-call region**. Retain complete original controls and only the saved training-supported geometry/handedness cells. There are no final-game cell-count, outcome-rate or local-quartile filters.

Apply serialized training medians, clipping, scaling and indicators to conventional missing measurements. B/C use identical keys. Because reliable per-pitch legal-status flags are unavailable, claims concern inventory-supported opportunities. Do not invent a position-player/outage classifier after reading final data. Duplicate/unmatched/inconsistent logs stop the run for a documented data-integrity decision; they do not justify silently removing unfavorable games.

## Uncertainty and reporting

The primary **conditional** 95% interval resamples whole final games **10,000 times**, seed 2202026, retaining both roles together and recomputing the pitch-weighted ratio each time. A separate **1,000-replicate training-refit sensitivity** resamples the original training games, rebuilds transforms and refits at the **frozen architecture and penalties**, with independent paired final-game resampling. Report it separately so model-fitting uncertainty is visible; it does not replace the primary endpoint or trigger a new winning specification.

Report opportunities, events, games, calibration and all prespecified secondary metrics even if results are unfavorable. Frozen within/outside-half-inch diagnostics reuse primary fitted predictions. Actual-direction-after-surrogate comparisons are secondary checks on representation, not alternate primary tests. Do not promote a role, boundary region, model or metric after inspecting results. No confirmatory physical-quartile or causal effect is proposed because multivariate observed support is inadequate.

A positive primary interval establishes conditional predictive evidence only. It cannot establish that players perceive direction independently: the variables share tracking provenance and nonlinear geometry. A small or zero result is informative. The 483 reserved games had informed older full-season aggregate summaries before reservation; disclose that historical limitation.

## Lock and execution status

The split, development design, models, parameters and training-data fingerprints are recorded in [frozen_final_protocol.json](frozen_final_protocol.json). **No reserved pitch, challenge or feature records were accessed; no final evaluation was run.** Development scripts accept training-only stages. A future explicit instruction can authorize a separate final evaluation against this lock.
'''
    (OUT/'frozen_final_protocol.md').write_text(text)


def report(main,redundancy,observed):
    selected=read('final_training_selections');selections=read('outer_selections')
    gains=read('nested_paired_gains');folds=gains[gains.context.str.contains('_fold_')]
    primary=main[main.comparison.isin(['A_fixed_to_B_fixed','A_tuned_to_B_selected','B_selected_to_C_direction','B_selected_to_D_surrogate','D_surrogate_to_E_residual'])].copy()
    for col in ['repeat_0','repeat_1','mean_gain']:primary[col]=primary[col].map(lambda v:f'{v:+.6f}')
    primary=primary[['role','comparison','repeat_0','repeat_1','mean_gain']]
    primary.columns=['Role','Paired gain comparison','Repeat 1','Repeat 2','Mean']
    s=selected[['role','B_family','B_alpha','B_multiplier','training_n','training_events','training_games']].copy()
    s.columns=['Role','Locked conventional family','α','Movement multiplier','Training n','Events','Games']
    freq=selections.groupby(['role','B_family']).size().rename('Selections out of 10').reset_index()
    r=redundancy[redundancy.sector.eq('all')][['repeat','role','n','r2','rmse']].copy()
    r['repeat']=r['repeat']+1
    r.r2=r.r2.map(lambda v:f'{v*100:.2f}%');r.rmse=r.rmse.map(lambda v:f'{v:.4f}')
    r.columns=['Repeat','Role','Held-out n','Direction variance explained','RMSE, in/ft']
    boot=read('pilot_bootstrap_summary')
    bt=boot[boot.role.eq('Combined')&boot.comparison.isin(['B_selected_to_C_direction','D_surrogate_to_E_residual'])].copy()
    bt['Mean [2.5–97.5% resampling range]']=bt.apply(lambda r:f'{r["mean"]:+.6f} [{r.low:+.6f}, {r.high:+.6f}]',axis=1)
    bt=bt[['comparison','mode','Mean [2.5–97.5% resampling range]']]
    complexity=read('complexity_outer_metrics')
    cc=complexity.groupby(['role','family']).agg(loss_sum=('loss_sum','sum'),n=('n','sum'),df=('effective_df','mean'),train=('train_logloss','mean')).reset_index()
    cc['outer_logloss']=cc.loss_sum/cc.n
    cc.outer_logloss=cc.outer_logloss.map(lambda v:f'{v:.6f}');cc.df=cc.df.map(lambda v:f'{v:.1f}');cc.train=cc.train.map(lambda v:f'{v:.6f}')
    cc=cc[['role','family','outer_logloss','df','train']];cc.columns=['Role','Family','Outer log loss','Mean effective df','Mean training log loss']
    stability=[]
    for role in ['Batter','Defense','Combined']:
        for comparison in ['B_selected_to_C_direction','D_surrogate_to_E_residual']:
            values=folds[folds.role.eq(role)&folds.comparison.eq(comparison)].logloss_gain
            stability.append(dict(Role=role,Comparison=comparison,Positive_folds=f'{int(values.gt(0).sum())}/10',
                Fold_gain_range=f'[{values.min():+.6f}, {values.max():+.6f}]'))
    pilotdata=read('pilot_bootstrap_selections')
    pilotfreq=pilotdata.groupby(['role','B_family']).size().rename('Bootstrap selections').reset_index()
    obs=observed[['role','pairs','challenge_events','games','mean_residual_direction_gap']].copy()
    obs.mean_residual_direction_gap=obs.mean_residual_direction_gap.map(lambda v:f'{v:.4f}')
    body=f'''# Training-only model development: approach direction and ABS challenges

**STC 220 · Development v3 · All new statistical results use only the original 603 training games**

## Conclusion

Better specification does **not** make the conventional baseline outperform tuned A in this development sample. Direction retains a small incremental prediction gain, but a nonlinear function of conventional inputs captures most of it. Actual direction added **after** that surrogate worsens average nested-CV log loss in both repetitions. Observed matching provides only **six pairs and zero challenges**, so no defensible movement-independent effect estimate is reported. The question remains useful as a measurement/model-comparison project; current evidence does not support an independent perceptual mechanism or a practically important predictive contribution.

The [final-analysis protocol](frozen_final_protocol.md) is a frozen **draft**, with exact training-selected models and an explicit interpretation rule. **It was not executed.** No new exploration records or reserved-game records were read. Previous files and results are preserved.

## What changed and how selection was protected

The [development design](development_design.json) was saved before new outcome-model comparisons. Two salted repetitions of five **game-level outer folds** assess the complete selection pipeline. Three inner game folds choose ridge strength, conventional complexity and its block penalty. Medians, clipping, knots, scaling, categories, surrogate training and geometry support are relearned inside each fitting partition. All candidate models share the same observations within each split; no validation-count filter is used. The earlier frozen call-location model remains a fixed sampling instrument learned from these training games; CV is conditional on that instrument, rather than a refit of the entire earlier research history.

The primary population has **5,166 batter / 4,956 defensive opportunities**, with **550 / 826 challenges** before support. Outer-CV support retains **6,299 opportunities / 787 events** in repetition 1 and **6,288 / 795** in repetition 2, including both roles. These are smaller, training-only populations; their scores are not directly interchangeable with prior exploration results. A held-out game never contributes to its outcome-model fit, tuning or auxiliary direction-model fit. Bootstrap duplicates of an original game stay in the same inner fold.

The predeclared B families are six-field linear, sector slopes, the v2 spline/sector block, and sector slopes plus a nonlinear conventional-only direction surrogate. Mean-likelihood ridge α spans **10⁻⁵ to 1**; conventional-block multipliers are **1 or 10**. Select minimum pooled inner log loss, using a fixed 10⁻⁵ tie tolerance and preferring simpler/stronger-shrunk candidates on ties. A is tuned separately. C uses B's selected penalties unchanged and appends one full-B-residualized direction column; its penalty is **not chosen for a favorable gain**. Arm angle remains excluded under the v2 training-availability decision. Every candidate is retained in the saved paths.

Final development selection, using only three-fold CV on the full training pool, locks:

{table(s)}

These final inner scores select the model; outer scores diagnose generalization and never select the winning specification. Selection stability across the 10 outer fits per role is:

{table(freq)}

Nested evaluation guards against tuning optimism; treating overlapping fold scores as independent confidence intervals would be unjustified. See [Cawley and Talbot](https://www.jmlr.org/beta/papers/v11/cawley10a.html) on selection bias and [Bengio and Grandvalet](https://jmlr.csail.mit.edu/papers/v5/grandvalet04a.html) on cross-validation variance. The ranges below are development diagnostics, not confirmatory tests.

## Why B underperforms, and whether tuning rescues it

Positive paired gain favors the right-hand model; units are **nats/opportunity**. D adds the conventional-only surrogate to selected B, unless already included; E adds actual direction after D.

{table(primary)}

The old fixed-λ B is worse than old A on these same outer observations. Its mean training loss is lower (batter **0.2605 vs 0.2664**; defense **0.3483 vs 0.3522**), while mean effective df rises from about **51/52 to 75/76**. Lower training loss with worse held-out loss is consistent with unnecessary variance in the v2 specification.

Joint tuning reduces the degradation in some repetitions, but selected B still loses to tuned A in **both repetitions**. Tuning reduces B's mean effective df to about **37/43**, versus tuned A's **39/45**. The remaining loss therefore cannot simply be attributed to more effective parameters. Model-selection variability and altered regularization of correlated location/movement terms remain plausible explanations; choosing a stronger global penalty for B can shrink useful A terms too. The finite candidate grid does not establish that every conventional specification is useless. A larger scientific control set and a stronger generalizing predictor are different claims.

Each family below has its own **inner-selected** penalty before outer validation; no family was selected from these outer scores:

{table(cc)}

This separates the v2 fixed-penalty result from a general claim about movement: the sample does not demonstrate that the new variables improve generalization after the stated tuning procedure, and flexibility still carries variance. It would be inappropriate to extend the grid after seeing these scores until B wins. [Penalty paths](final_training_candidate_scores.csv), [every inner fold](inner_fold_paths.csv), [outer family scores](complexity_outer_metrics.csv) and [fit stability](outer_fit_stability.csv) preserve the full evidence.

![Nested comparisons](figures/nested_comparisons.png)

![Complexity](figures/complexity_comparison.png)

## Direction versus a nonlinear re-expression of movement

The surrogate predicts physical direction from **only conventional movement/release/spin/speed plus final location and zone bounds**, using a quadratic ridge model separately by boundary. Its auxiliary target is approach in fitting games; it uses neither challenge labels nor a new pitch's measured direction at prediction. Three-way game cross-fitting creates its outcome-training feature. Raw velocity/acceleration and HAA/VAA are excluded. This tests whether an apparent gain can be reproduced by a nonlinear representation of already available variables; it is not an independent physical validation.

{table(r)}

C's combined gains are about **0.000216 and 0.000109**, while conventional-only D gains are **0.000181 and 0.000090**. E's residual actual-direction gains are **−0.000042 and −0.000041**. Thus most of the small apparent improvement is reproducible from conventional inputs; the remaining measured component shows no consistent average advantage here. Shared tracking provenance, auxiliary regression error and limited model classes prevent claiming strict mathematical identity or a zero effect in all settings. They also prevent interpreting any predictive gain as evidence that players perceive direction independently.

{table(pd.DataFrame(stability))}

## Fitting uncertainty and realistic comparisons

The **100 paired game bootstrap replications** use the first outer fold of the first repetition as a training-only 80/20 pilot split. Each replication resamples fitting games, **reselects** family/regularization, and refits preprocessing, nonlinear auxiliaries and all models. Its validation pool and pilot support are held fixed. Independent validation-game resampling separately measures evaluation-only and joint variability, preserving both roles within a game.

{table(bt)}

These are finite-bootstrap **resampling ranges**, not universal nested-CV confidence intervals. They are conditional on one pilot split/support; 100 draws give coarse tail precision. A mean or positive fraction is not a p-value. [All draws](pilot_bootstrap_draws.csv) and [bootstrap selections](pilot_bootstrap_selections.csv) distinguish fitting/selection variability from a fixed-model game bootstrap. Fold, repetition and bootstrap instability are reported rather than hidden by one exploration CI.

{table(pilotfreq)}

Instead of changing direction while holding a nearly deterministic set of conventional covariates fixed, the observed-pair diagnostic matches **actual held-out pitches** on role, boundary, handedness, pitch type, count and own inventory. Calipers require each conventional field/speed within 0.5 fitting SD, boundary distance within 0.25 inch and normalized tangent within 0.15. High/low direction residuals are defined using fitting-only medians. Greedy matching does not read challenge outcomes and never reuses a pitch. Calipers were not relaxed to obtain more events.

{table(obs)}

There are three pairs per role and **no challenge events**. The predeclared minimum of 20 pairs and 20 events is not met, so no effect interval, zero-effect claim or causal interpretation is justified. The residual direction separations are tiny. The present data cannot identify a stable, interpretable movement-independent decision effect under these realistic joint-support requirements. Returning to physical-quartile interventions would rely on unsupported extrapolation.

![Refitting uncertainty](figures/refitting_uncertainty.png)

## Previous findings, final-test readiness and next steps

V2 found a defense-led exploration gain **0.000445** (fixed-model game interval **0.000242–0.000660**), B worse than A, high redundancy, and unsupported physical-quartile contrasts. V3 uses **new training-only nested evaluation**, not fresh exploration evaluation. It preserves the B-underperformance/redundancy conclusions, explains most of the remaining gain through a conventional-only transformation, and demonstrates that fitting/selection variability and sparse conditional events matter. Frozen within/outside-half-inch diagnostics are saved in [boundary diagnostics](frozen_prediction_boundary_diagnostics.csv); they reuse predictions and are not equivalent to v2's restricted-data refit. No favorable region becomes primary.

The [frozen draft protocol](frozen_final_protocol.md) retains one combined log-loss comparison, two-sided 0.05, and a **0.001 nats/opportunity practical planning threshold** fixed before these CV results. Both repeat-level gains are below that yardstick. It freezes exact B/C artifacts, sample/support rules, penalties, missingness and a primary conditional game-bootstrap interval, with separate training-refit sensitivity. Role/region/surrogate comparisons remain secondary; no perceptual or physical-quartile claim is confirmatory. Historical whole-season descriptions and imperfect legal eligibility still limit eventual confirmation.

**Worth pursuing?** Yes as a modest, reproducible measurement and predictive-representation question where null or redundant results are useful. The present evidence gives little reason to expect a practically material improvement or to invest the reserved sample in a claim of an independent direction effect. The draft makes a future limited test concrete; an external season or independent tracking validation would be more informative about generality and mechanism. Do not inspect final records to decide whether to proceed.

## Reproduction and safeguards

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/develop_trajectory_v3.py --stage all`, then `analysis/.venv/bin/python analysis/report_trajectory_development_v3.py` and `analysis/.venv/bin/python analysis/verify_trajectory_development_v3.py`. Stages `prepare`, `nested`, `complexity`, `bootstrap`, `final` can be run separately. They have **no final-evaluation stage**. Preparation reuses the fingerprint-verified training cache when available. The report generator reads saved artifacts only. Source database metadata, the split, previous source/results and new model/data hashes are checked. The original 483 reserved IDs are read only in the split for exclusion; their records are never queried.

New artifacts are all under `results/trajectory_development_v3/` and new v3 analysis modules. [Design](development_design.json), [query ledger](query_ledger.json), [data manifest](data_manifest.json), [previous-file fingerprints](original_file_hashes.json), [run manifest](run_manifest.json), [verification](verification.json), [frozen protocol](frozen_final_protocol.json), [serialized models](frozen_training_models.pkl), [coefficient/penalty lists](frozen_model_parameters.json), [numerical notes](numerical_notes.md) and [all numerical tables](publication_tables.md) support review.
'''
    (OUT/'development_report.md').write_text(body)
    (OUT/'publication_tables.md').write_text('# Development tables\n\n## Nested paired gains\n\n'+table(primary)+'\n\n## Complexity\n\n'+table(cc)+'\n\n## Nonlinear reconstruction\n\n'+table(r)+'\n\n## Refit ranges\n\n'+table(bt)+'\n\n## Conditional support\n\n'+table(obs)+'\n')


if __name__=='__main__':
    main,redundancy,observed=summarize()
    frozen_protocol();figures();report(main,redundancy,observed)
    print('Wrote concise development report, frozen draft protocol, tables and four figures; no final evaluation.')
