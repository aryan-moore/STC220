"""Three scientific figures and a concise originality/feasibility decision."""
import os,json,re,importlib.metadata
from pathlib import Path
import numpy as np
import pandas as pd
from prepare import ROOT,OUT,sha,save,jsave,protect
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'.matplotlib_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

FIG=OUT/'figures';BLUE='#2166ac';ORANGE='#be6728';GRAY='#777777'
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def write(n,t):
    if n.endswith('.md'):
        parts=re.split(r'(```[\s\S]*?```|`[^`]*`|https?://[^\s)]+|\]\([^)]*\))',t)
        for i in range(0,len(parts),2):
            a=re.sub(r'\b([A-Za-z]{2,})(?=\d)',r'\1 ',parts[i])
            parts[i]=re.sub(r'^-(?=\d)','- ',a,flags=re.M)
        t=''.join(parts).replace('CR 1','CR1').replace('SHA 256','SHA256')
    (OUT/n).write_text(t.strip()+'\n')
def table(f):return f.to_markdown(index=False,floatfmt='.4f')
def figures():
    FIG.mkdir(exist_ok=True);plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False})
    raw=read('monthly_metrics');std=read('standardized_monthly_metrics');contrasts=read('within_player_contrasts');support=read('longitudinal_support')
    def finish(fig,name,caption):
        fig.savefig(FIG/(name+'.png'),dpi=230,bbox_inches='tight',facecolor='white');fig.savefig(FIG/(name+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
        (FIG/(name+'.txt')).write_text(caption+'\n')
    fig,axes=plt.subplots(2,2,figsize=(11,7.5),layout='constrained')
    for j,role in enumerate(['Batter','Defense']):
        s=raw[raw.role.eq(role)].sort_values('month');color=BLUE if j==0 else ORANGE
        for i,(field,label) in enumerate([('attempt_rate','Requests / opportunities'),('value_capture_fraction','Estimated miss value captured')]):
            ax=axes[i,j];ax.errorbar(s.month,s[field],yerr=1.96*s[field+'_se'],fmt='o-',capsize=3,color=color)
            ax.set(xticks=range(4,10),xticklabels=['Mar/Apr','May','Jun','Jul','Aug','Sep'],ylabel=label,title=role if i==0 else '')
            ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='y',alpha=.13)
            if i==0:ax.text(.03,.97,f'{int(s.opportunities.sum()):,} opportunities\n{int(s.attempts.sum()):,} requests',transform=ax.transAxes,va='top',fontsize=9)
    fig.suptitle('More estimated miss value captured can accompany more frequent challenging\nFixed training-game run values; two-way game/person 95% intervals',fontsize=14)
    finish(fig,'01_frequency_and_value_capture','Exploration1339 games, regulation inventory-supported opportunities with valid geometry and absolute margin>0.5in. March pooled with April. Capture denominator is summed estimated correctable run value on actual inventory-supported pitches, not an optimal-policy value. Bands condition on a common training603 run-value ruler. Defense is collective fielding attributed to the receiver. Missing/legal eligibility and near-edge exclusions limit generalization.')

    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
    for ax,role in zip(axes,['Batter','Defense']):
        s=raw[raw.role.eq(role)].sort_values('month');a=std[std.role.eq(role)].sort_values('month')
        ax.errorbar(s.month-.07,s.runs_per_challenge,yerr=1.96*s.runs_per_challenge_se,fmt='o-',color=GRAY,capsize=3,label='Raw value per request; 95% CI')
        ax.errorbar(a.month+.07,a.runs_per_challenge,yerr=1.96*a.yield_se,fmt='s--',color=BLUE,capsize=3,label='Common-composition moments; 95% CI')
        ax.plot(s.month,s.fixed_policy_yield,':',color=ORANGE,lw=2,label='Fixed training policy on monthly mix')
        ax.set(xticks=range(4,10),xticklabels=['Mar/Apr','May','Jun','Jul','Aug','Sep'],ylabel='Correction runs per request',title=role,ylim=(.04,.15));ax.grid(axis='y',alpha=.13)
        ax.legend(fontsize=8,loc='upper left')
    fig.suptitle('No clear season-long increase in value targeted per challenge\nA partial allocation metric; it does not price lost inventory',fontsize=14)
    finish(fig,'02_value_targeting_and_composition','Common-composition estimates are ratios of two fixed within-actor moment models, standardized to the same pooled exploration opportunity/player distribution; individual linear predictions can be negative. Intervals use joint two-way game/person fitting influence, conditional on training rulers and target composition. The dotted policy is one training-only fixed ridge model without calendar terms, evaluated on each month actual covariates: a composition diagnostic with no plotted fitting interval, not an optimal policy or confirmatory test.')

    fig,ax=plt.subplots(figsize=(11,5),layout='constrained');labels=[]
    variants={'all_actors':'All actors; common composition','endpoint_continuers':'Present in Mar/Apr and September','incorrect_calls':'Incorrect-call-only sensitivity'}
    for i,r in enumerate(contrasts.itertuples()):
        color=BLUE if r.role=='Batter' else ORANGE
        ax.errorbar(r.estimate,i,xerr=1.96*r.se,fmt='o',color=color,capsize=4)
        labels.append(f'{r.role}: {variants[r.variant]}\n{r.players:,} actors; {r.attempts:,} requests')
    ax.axvline(0,color='.4',ls=':');ax.set(yticks=range(len(labels)),yticklabels=labels,ylim=(len(labels)-.4,-.7),xlabel='September − March/April correction runs per request',title='Within-player longitudinal contrasts remain imprecise\nTwo-way clustered 95% intervals; ruler-refit sensitivity reported separately')
    finish(fig,'03_within_player_changes','All three predeclared variants shown for each role. Endpoint-continuers restriction uses opportunity presence, never challenge counts;335 batters and54 receivers span both endpoint months. Incorrect-call-only targets a different geometric subpopulation. All intervals condition on the fixed training ruler. Zero estimates are not equivalence claims; sparse player-month requests preclude individual learning trajectories.')

def reports():
    raw=read('monthly_metrics');std=read('standardized_monthly_metrics');effects=read('within_player_contrasts');support=read('longitudinal_support');boot=read('training_ruler_refit_summary');diagnostics=read('working_model_diagnostics')
    rows=[]
    for role in ['Batter','Defense']:
        s=raw[raw.role.eq(role)].set_index('month');a=std[std.role.eq(role)].set_index('month');r=effects[effects.role.eq(role)&effects.variant.eq('all_actors')].iloc[0]
        rows.append(dict(Role=role,**{'Requests/opportunities, first→last':f'{s.at[4,"attempt_rate"]:.2%} → {s.at[9,"attempt_rate"]:.2%}',
            'Estimated miss value captured':f'{s.at[4,"value_capture_fraction"]:.1%} → {s.at[9,"value_capture_fraction"]:.1%}',
            'Raw runs/request':f'{s.at[4,"runs_per_challenge"]:.4f} → {s.at[9,"runs_per_challenge"]:.4f}',
            'Adjusted runs/request':f'{a.at[4,"runs_per_challenge"]:.4f} → {a.at[9,"runs_per_challenge"]:.4f}',
            'Adjusted change [95% CI]':f'{r.estimate:+.4f} [{r.ci_low:+.4f}, {r.ci_high:+.4f}]'}))
    summary=pd.DataFrame(rows);save('endpoint_summary',summary)
    support_table=support[['role','players','players_both_endpoints','players_all6months','observed_player_months','median_attempts_observed_months']].rename(columns={'role':'Role','players':'Players','players_both_endpoints':'Both endpoints','players_all6months':'All six months','observed_player_months':'Observed player-months','median_attempts_observed_months':'Median monthly requests'})
    write('feasibility_report.md',f'''# Final question decision: longitudinal ABS allocation

**Recommendation: neither the broad longitudinal adaptation question nor the existing H3 late-game question meets our stated originality priority.** Both are feasible empirical extensions, but the literature overlap is too direct. This recommendation is based on prior art and the estimand, not on whether our results exclude zero. No protected test was run or reassigned.

## The decisive literature finding

The full Pathak PDF is accessible through the direct `.pdf` link. Its Section9, Table8 and Figure6 already examine within-season behavioral trends and monthly value captured, while acknowledging that the behavioral channel is unresolved. This is the proposed question's central territory. [Full-text audit](literature_audit.md). Our within-player adjustment, common run-value ruler and benchmark-refitting checks would be a methodological replication/robustness extension, not a new broad research question.

*Challenge or Pass?* provides a dynamic run-value policy and temporal evaluation; game progression and conservation incentives also make H3's broad interpretation familiar. The new longitudinal analysis is more demanding statistically than H3 and does not create enough additional novelty to justify selecting it as our final original project.

## Actual new analysis and findings

The original603 training and1339 exploration games are unchanged. Preparation queries only explicit permitted IDs. This analysis uses258,709 tracked inventory-supported opportunities outside the inherited0.5-inch ambiguous band, of which178,788 are exploration observations:53,620 batter opportunities/2008 requests and125,168 fielding opportunities/2293 requests. Near-edge exclusions remove many requests, so these rates differ from previous all-opportunity seasonal tables and are not full-season headline rates. Defense is collective fielding behavior assigned to the receiving catcher, not isolated pitcher skill.

Run weights use160,513 pitches from9648 completed training half-innings. They are held fixed for all months. The quantities below concern observed correction value under this common ruler, not actual runs caused, true optimality or private perceptions.

{table(summary)}

The clearest distinction is that **defensive estimated miss-value capture rises from40.2% to55.2%, while raw correction runs per request fall slightly from0.1059 to0.1022**. More frequent challenging can explain substantially more captured value without establishing more selective value targeting. After common-composition adjustment, neither role shows a clear per-request improvement. The estimates still permit meaningful positive or negative changes; they do not establish a precise zero.

![Frequency and value capture](figures/01_frequency_and_value_capture.png)

## Metric and composition checks

The partial allocation-quality metric is correction runs per request: total frozen run stake on actual successful reviews divided by observed requests. Its complement is estimated miss-value capture: corrected value divided by the frozen geometric miss value available on **actual inventory-supported opportunities**. The denominator is **not optimal-policy value**. Reporting both prevents success percentage or greater activity from being mistaken for higher allocation quality.

Two within-player models estimate request probability and correction-value flow over all opportunities. Month indicators and the same controls adjust for both inventories, geometry, count, exact runner occupancy, outs, score, inning phase, handedness, pitch family/speed, opening/replacement pitcher and a training-derived leverage proxy. Their moments are standardized to one common pooled opportunity/player composition, then divided. A separate frozen training-only request-policy benchmark has no calendar terms; variation in its expected monthly yield shows how composition alone can move raw yield. None of these models optimizes strategy.

Among endpoint-continuing players, the adjusted change is +0.0091 runs/request for batters [−0.0111, +0.0292] and −0.0011 for defense [−0.0243, +0.0220]. Incorrect-call-only sensitivities are also inconclusive. These checks weaken a simple roster-composition story, but remaining model dependence and time-varying confounding prevent a causal interpretation of experience or a claim that composition has been eliminated entirely.

![Value targeting and composition](figures/02_value_targeting_and_composition.png)

## Longitudinal support and practical precision

{table(support_table)}

There is enough overlap for a pooled within-player calendar comparison:335 batters and54 receivers span March/April and September. They contribute80.9% and77.5% of endpoint opportunities, respectively. Of2742 batter-months with opportunities,1562 have zero requests;1128 additional calendar cells have no opportunities. Defense has465 observed player-months,46 with zero requests. Individual trajectories are much less precise than the pitch totals suggest. Zero-event players are retained, and no favorable minimum-request threshold is selected.

The endpoint SE is about0.010 runs/request for both roles, giving a rough80%-power detectable change around0.028–0.030 under the working model. Even the positive confidence bounds permit gains around one quarter of baseline yield. Thus an estimate near zero would be scientifically useful as a qualified replication, but is not tight evidence of no strategic change.

![Within-player contrasts](figures/03_within_player_changes.png)

## Statistical and data limitations

- Two-way game/person covariance accounts for correlated observations and fitting both moment equations. Ratio intervals use their joint covariance. They condition on the fixed training ruler and common target; individual pitches are not treated as independent.
-100 training-game resamples refit the run-value/leverage rulers and the same exploration equations. Endpoint point-estimate SDs are0.0027 batter/0.0022 defense runs per request. These distributions are ruler-fitting sensitivities, **not combined95% confidence intervals**. No replicate or model was selected by sign.
- Empirical run stakes are negative before clipping in26/288 cells, affecting6289 opportunities overall. The predeclared nonnegative rule sets these to zero;101 exploration requests/53 overturns receive zero weight for this reason. This is material benchmark approximation, not ground-truth utility.
- Linear moment fits produce many negative individual request/value predictions; only the standardized aggregate moments are interpreted. All aggregate means are positive, but functional-form uncertainty remains. The detailed counts are in [working_model_diagnostics.csv](working_model_diagnostics.csv).
- Legal eligibility remains approximate because position-player/outage flags are unavailable. Geometry can misclassify unreviewed calls. The inherited buffer changes the population. Run values assume no concurrent runner movement when flipping a call and do not charge the future cost of losing inventory.
- Calendar and accumulated experience cannot be separated causally. Safe-date histories omit the483 protected games and earlier leagues/seasons; they are not true exposure histories. Player effects cannot remove changing coaching, opponents, health or selective roster survival.

## Decision, including a zero effect

A well-estimated zero in a genuinely new question can be interesting: more use could fail to improve targeting despite a season of exposure. Here the intervals are not tight enough for a small-effect equivalence claim, and the broad question has already been studied directly. A null cannot supply originality that the question lacks.

H3 has cleaner measurement and stronger precision for its narrow risk difference; longitudinal allocation has a richer outcome but requires a noisy value ruler and more modeling. **Neither should be our final originality-led question in its current form.** Preserve these as transparent feasibility/replication work. A final original question needs a substantively different estimand or new information, not another significant contrast from this dataset. No confirmatory test or ownership change follows from this decision.
''')

    write('literature_audit.md','''# Literature audit: is the longitudinal question distinct?

## Pathak, October2026 — direct overlap

The initially visible alphaXiv page is an AI overview, not the paper. Following its actual PDF link resolved access: [full28-page PDF](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf). We read the data/valuation and behavioral methods, Sections8–10 and the monthly Figure6 caption. Section9 is titled **“Learning within the season.”** It adds monthly trends to behavioral channels, reports role-specific differences and tracks monthly value relative to its policy. It explicitly leaves the changing behavioral channel unidentified. This directly covers the broad candidate. Our player effects, fixed training ruler and composition-adjusted yield offer a narrower robustness extension; they do not establish a previously unstudied learning question. No published numerical2026 results enter our analysis.

## Pipping-Gamón, Sissman, Dodson and Wyner — dynamic allocation

[Challenge or Pass?](https://arxiv.org/html/2610.39452v1), Sections2–4,6 and AppendixA, reconstructs opportunities, estimates correction run stakes, and compares policies using current value and the future cost of inventory. Its temporal development/evaluation split evaluates policy generalization, rather than the same within-player monthly targeting contrast. Its limitations explicitly separate perception/action uncertainty and fixed-model bootstrap uncertainty. That leaves room for a scoped robustness study, but Pathak's direct season-trend analysis prevents treating the broad longitudinal question as new.

## Other relevant work and definitions

[Lee et al.2026](https://arxiv.org/html/2609.25525v1), especially the player-decision methods, already uses opportunity denominators, geometry and inventory. Monthly walk-forward prediction there is not itself evidence of players improving over the season. [Official Savant metrics](https://baseballsavant.mlb.com/abs-metrics-documentation) distinguish legal from reasonable opportunities and publish expected decisions/run-value measures. [CalledThird's primary metrics description](https://calledthird.com/metrics/) also weights challenges by count value, so value weighting alone is not novel. A targeted search found related KBO adaptation work, but a full-ABS setting does not by itself answer MLB challenge allocation. This is a focused audit, not a claim that no other study exists.

## What is and is not distinct

| Proposed element | Assessment |
|---|---|
|Did allocation improve during2026?|Directly overlaps Pathak's season-trend/value analysis|
|Estimate optimal ABS policy or inventory shadow price|Already central to both October papers|
|Explain H3 through less valuable inventory late|Already central to dynamic allocation; narrow empirical contrast remains an extension|
|Use within-player effects and common opportunity composition|A useful methodological refinement, not a fundamentally new broad question|
|Separate more value captured from higher value per request|Useful measurement distinction; our benchmark is a partial run-value ruler, not their solved policy|
|Identify actual perceptual learning|Not supported by this observational design|
|Replicate findings with restricted data and fit-aware uncertainty|Scientifically worthwhile if presented as replication; insufficient for our stated originality priority|

The earlier H3 proposal remains unchanged. This audit updates its novelty assessment after reading the newly located full Pathak paper. We should not continue calling the longitudinal question a fresh gap merely because the overview emphasized policy optimization.
''')

    write('metrics_and_methods.md',f'''# Reproducible metrics and estimation

All specifications were saved in [analysis_design.json](analysis_design.json) before new longitudinal fits. All new artifacts are isolated here and in`analysis/longitudinal/`.558 earlier artifacts are fingerprinted. The original split is unchanged; reserved IDs are used only to enforce exclusion.

## One ruler for all months

Only603 training games construct the ruler. Completed half-innings1–8 must have a following half observed; the final recorded batting score minus the pre-pitch score is the remaining-run target. This avoids walk-off truncation and yields9648 halves/160,513 observations. All288 base–out–count cells have data. We estimate `RE288=(sum remaining runs+100*base-out mean)/(n+100)` with a fixed, unsearched100-observation pooling strength. Repeated foul-count states remain observations; game resampling handles their dependence in ruler sensitivity.

The favorable-call stake is `G=max(V_ball−V_strike,0)`. For nonterminal calls, advance the count. Ball four resets the count and forces only required runners, adding one run with loaded bases. Strike three adds an out and resets the count; three outs have value0. Runners otherwise stay put. These are modeled count-state values, not the actual causal effect of changing a ruling in a live game. Negative raw stakes in26 cells are reported and clipped by the predeclared rule, not removed after inspecting month effects.

A leverage proxy estimates expected absolute Statcast win-expectancy movement using training games only, with fixed hierarchical pooling by inning phase, score bin, outs, occupancy and count, divided by the training mean absolute movement. It is an approximate conditional leverage measure, not official LI. Actual exploration win-expectancy changes are never predictors. Pre-pitch batting win-expectancy closeness and close-score/late context supplement it. No value coefficient, regularization or pooling choice uses exploration outcomes.

## Partial strategy-quality metrics

Let`A` indicate an observed request,`S` an actual successful request (zero for unchallenged pitches), and`M` estimated call error outside the0.5-inch band. Then:

- request frequency=`sum A/N`;
- success percentage=`sum S/sum A`;
- correction-value flow=`sum G*S/N`;
- correction value per request=`sum G*S/sum A`;
- estimated miss-value capture=`sum G*S/sum G*M`.

The last denominator follows actual observed inventory availability and a fixed recorded opportunity stream. It is not the attainable value of a truly optimal dynamic strategy. A geometric numerator `G*M*A` is saved separately as a consistency diagnostic; actual review outcomes define the main numerator. The metrics deliberately keep opportunities, value yield and request volume separate. Per-request yield can rise through excessive caution, so it must be read with capture and frequency. None subtracts future inventory cost or identifies private beliefs.

## Common-composition within-player comparison

Separate roles use the same two linear moment equations:

`A_i = actor intercept + month effects + fixed context + error`;
`G_i*S_i = actor intercept + month effects + same fixed context + error`.

March/April is the reference; May–September have five indicators. Fixed context includes the inherited training-defined count, inventory, geometry spline/sector, inning phase, score, outs/runners, handedness, family/speed controls plus exact base occupancy, starter proxy, pre-pitch win-expectancy closeness, close-score/late indicators, training leverage, run stakes and estimated available value. Redundant columns are pruned algebraically without outcomes. Train-only spline/scaling is preserved. Dynamic ruler columns can be partially regressed using a Schur complement; a separate SVD audit validates the full fit.

For outcome`Y`, pooled common-context month means are `mu_m=mean(Y)+(e_m−mean(month indicators))'gamma`. The same observed opportunity/player distribution is used for both equations and every month. Standardized yield is `mu_flow/mu_attempt`; the development contrast is September minus March/April. This estimates a working-model calendar association, not the effect of giving players experience. Endpoint-continuers and incorrect-call-only variants were specified in advance, and all are reported.

Uncertainty uses joint influence for both equations, including their covariance, clustered by game and actor with the game×actor intersection subtracted. The finite-sample factor is `(N−1)/(N−actor_count−within_rank)` with separate cluster-count corrections. Delta-method95% intervals condition on the training ruler and fixed pooled target. We do not clip individual linear fitted values to manufacture probabilities; all aggregate means are positive, but many individual predictions are negative:

{table(diagnostics)}

## Additional fitting uncertainty

One hundred whole-training-game resamples refit run-value/leverage rulers and the same exploration equations. The static design is cached; the changing three-column ruler block and both outcomes are refitted exactly. All replicates are retained. The resulting endpoint point-estimate variation is:

{table(boot)}

Those quantiles are ruler-fitting sensitivities, not confidence intervals combining exploration sampling with training fitting. The primary conditional interval and this sensitivity should be read together; there is no selected replacement interval. The frozen ridge request-policy benchmark has fixed lambda10, uses only training games and no calendar terms. Its curve is an unbanded composition diagnostic, not an inferential or optimality benchmark.

## Coverage and experience

Two-way uncertainty recognizes dependent opportunities; player counts and actual requests, not pitch totals alone, limit information. The incomplete prior-observed history is constructed from strictly earlier permitted dates and includes all prior supported calls, not just the buffered analysis subset. Reserved-game and prior-league histories remain missing. Calendar and exposure are closely related, so this is not an identified test of experience causing improvement.

Legal availability remains a proxy; position-player pitching and technical outages are not fully observed. The geometry buffer excludes many actual challenges. The inference is conditional on surviving players and a common additive model, and does not identify sensory learning, optimality, motive, or causal changes in game wins.
''')

    write('README.md','''# Longitudinal ABS allocation: final-decision package

- [Concise feasibility report and recommendation](feasibility_report.md)
- [Full-text literature audit](literature_audit.md)
- [Metric definitions, fitting uncertainty and limitations](metrics_and_methods.md)
- [Endpoint summary](endpoint_summary.csv), [monthly raw metrics](monthly_metrics.csv), [common-composition metrics](standardized_monthly_metrics.csv)
- [Within-player contrasts](within_player_contrasts.csv), [longitudinal support](longitudinal_support.csv), [training-ruler refits](training_ruler_refit_summary.csv)
- [Verification report](verification_report.md), [analysis design](analysis_design.json), [query ledger](query_ledger.json), [source manifest](source_manifest.json)

Three figures are saved as PNG plus editable SVG and individual captions under`figures/`. The conclusion is that neither current candidate has enough novelty for an originality-led final question; useful replication evidence is retained. No protected evaluation or test-set allocation change occurred. Earlier proposals and results remain unchanged.

## Reproduction

Run from repository root using the existing environment; exact dependencies are in[requirements.txt](requirements.txt). No new internet data are needed.

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/longitudinal/prepare.py
analysis/.venv/bin/python analysis/longitudinal/analyze.py
analysis/.venv/bin/python analysis/longitudinal/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/longitudinal -p 'test_*.py'
analysis/.venv/bin/python analysis/longitudinal/verify.py
```

Preparation queries training603 rows for run-value/leverage estimation and whitelisted training/exploration keys for pre-pitch context. Every query excludes reserved IDs explicitly by using the permitted list. The cached opportunity sample is independently guard-checked. There is no final-evaluation mode. Random seeds and all specifications are saved, with no exploration-driven hyperparameter search. Numerical results should reproduce within floating-point tolerance; gzip/pickle/image container metadata can vary across platforms.

The source papers were inspected as literature. No external full-season2026 player/game data or published numerical results were imported into the analysis. The direct Pathak PDF resolved an initially inaccessible JavaScript viewer. Its season-learning section is the decisive novelty finding.
''')
    write('requirements.txt','\n'.join(f'{n}=={importlib.metadata.version(n)}' for n in ['numpy','pandas','scipy','patsy','matplotlib','tabulate']))
    jsave('source_manifest',dict(access_date='2026-11-12',reserved_records_accessed=False,prior_results_modified=False,final_evaluation_executed=False,
        local_inputs=dict(database='Data/MLB.sqlite, read-only explicit permitted IDs',opportunities='results/late_game_abs_research/validated_opportunities.pkl.gz',history='results/abs_research_candidates/mlb_opportunities.pkl.gz'),
        papers=[dict(url='https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf',author='Poshak Pathak',inspected='Full PDF methods; Sections8-10, Table8 and Figure6. Section9 directly addresses within-season learning. Text accessible; PDF screenshots returned cache-miss.',
                access='Viewer returned Loading PDF; direct.pdf link succeeded. Earlier AI overview is not treated as primary evidence.'),
            dict(url='https://arxiv.org/html/2610.39452v1',authors='Pipping-Gamon, Sissman, Dodson, Wyner',inspected='Full HTML methods, dynamic policy, temporal evaluation, limitations and AppendixA; no same monthly within-player endpoint.')],
        other_sources=['https://arxiv.org/html/2609.25525v1','https://baseballsavant.mlb.com/abs-metrics-documentation','https://calledthird.com/metrics/'],
        restriction='Literature claims may describe whole-season research, but none of its protected games or numerical estimates was imported into our models. The current dataset is solely original603/1339.') )

if __name__=='__main__':
    protect();reports();figures()
    jsave('package_manifest',dict(reserved_records_accessed=False,final_evaluation_executed=False,
        code_hashes={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'analysis/longitudinal').glob('*.py'))},
        report_hashes={p.name:sha(p) for p in OUT.glob('*.md') if p.name!='verification_report.md'},
        figures=sorted(p.name for p in FIG.glob('*.png'))))
    print('Generated concise decision report, methods/literature audit and three PNG/SVG figures.',flush=True)
