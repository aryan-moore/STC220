"""Generate candidate reports and publication figures from saved permitted artifacts.

No database or network access; no model selection in this reporting step.
"""
from pathlib import Path
import json
import importlib.metadata
from datetime import datetime,timezone
import os
import re
import numpy as np
import pandas as pd
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'results/abs_research_candidates/.matplotlib_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from prepare_abs_candidates import OUT,ROOT,sha,write_json,original_hashes,save

FIG=OUT/'figures'
COLORS={'Batter':'#176b9b','Defense':'#bd5b25','Catcher':'#bd5b25','Pitcher':'#65873a'}


def read(name):return pd.read_csv(OUT/(name+'.csv'))
def table(f,columns=None,digits=3):
    return f[columns].to_markdown(index=False,floatfmt=f'.{digits}f') if columns else f.to_markdown(index=False,floatfmt=f'.{digits}f')
def write(name,text):
    # Space prose numbers without changing URLs, filenames, code, or H1-H4.
    if name.endswith('.md'):
        pieces=re.split(r'(```[\s\S]*?```|`[^`]*`|https?://[^\s)]+|\]\([^)]*\))',text)
        for i in range(0,len(pieces),2):
            pieces[i]=re.sub(r'\b([A-Za-z]{2,})(?=\d)',r'\1 ',pieces[i])
            pieces[i]=re.sub(r'(?<=[%\]])(?=[A-Za-z])',' ',pieces[i])
        text=''.join(pieces).replace('CR 1','CR1')
    (OUT/name).write_text(text.strip()+'\n')
def interval(r,scale=100):return f"{scale*r.estimate:+.2f} [{scale*r.ci_low:+.2f}, {scale*r.ci_high:+.2f}]"
def savefig(fig,name,caption):
    fig.savefig(FIG/(name+'.png'),dpi=220,bbox_inches='tight',facecolor='white')
    fig.savefig(FIG/(name+'.svg'),bbox_inches='tight',facecolor='white')
    (FIG/(name+'.txt')).write_text(caption+'\n');plt.close(fig)


def figures():
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
        'axes.titleweight':'bold','axes.labelsize':10,'figure.titlesize':15,'legend.frameon':False})
    match=read('H1_matched_players');corr=read('H1_correlations')
    fig,axes=plt.subplots(2,2,figsize=(11,9),layout='constrained')
    for j,(role,label) in enumerate([('batter','Batters'),('catcher','Receiver-attributed fielding')]):
        s=match[match.role.eq(role)&match.n_challenges.ge(1)&match.mlb_challenges.ge(1)]
        c=corr[corr.role.eq(role)&corr.measure.eq('success')&corr.min_challenges_each.eq(1)].iloc[0]
        for i,(x,y,title) in enumerate([('aaa_success_raw','mlb_success_raw','Raw overturn rate'),('aaa_success_mean','mlb_success_eb','EB overturn rate')]):
            ax=axes[i,j];sizes=12+3*np.minimum(s.n_challenges,s.mlb_challenges).clip(upper=30)
            ax.scatter(s[x],s[y],s=sizes,alpha=.45,color=COLORS['Batter' if j==0 else 'Defense'],edgecolor='white',linewidth=.3)
            ax.plot([0,1],[0,1],':',color='.6',lw=1);ax.set(xlim=(-.03,1.03),ylim=(-.03,1.03),xlabel='2025 Triple-A',ylabel='2026 MLB, permitted games',title=f'{label}: {title}')
            ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1))
            if i==0:ax.text(.04,.96,f'n = {len(s)} players\nr = {c.pearson:.2f}, player-bootstrap 95% CI\n[{c.ci_low:.2f}, {c.ci_high:.2f}]',transform=ax.transAxes,va='top',fontsize=9)
    fig.suptitle('Cross-league success transfer is sensitive to sparse player records')
    savefig(fig,'01_cross_league_transfer','All players with >=1 challenge in each league; point area increases with the smaller challenge count. AAA prior estimated from AAA only; MLB display prior estimated from training games only. Correlation intervals resample player IDs, condition on cohort and aggregate counts, and omit shared-game dependence in either league. EB collapse reflects fitted pooling, not known absence of ability. Catcher attribution is not pure initiator skill.')

    raw=read('raw_monthly');std=read('standardized_time_rates')
    fig,axes=plt.subplots(2,2,figsize=(11,7.5),layout='constrained')
    for j,role in enumerate(['Batter','Defense']):
        s=raw[raw.split.eq('exploration')&raw.role.eq(role)].sort_values('month')
        for i,(outcome,field,label) in enumerate([('attempt','attempt','Attempts / opportunities'),('success','overturn','Overturns / challenges')]):
            ax=axes[i,j];c=COLORS[role]
            ax.errorbar(s.month,s[field+'_rate'],yerr=1.96*s[field+'_se'],fmt='o-',color=c,capsize=3,label='Raw; game-clustered 95% CI')
            a=std[std.hypothesis.eq('H2')&std.role.eq(role)&std.outcome.eq(outcome)].sort_values('month')
            ax.plot(a.month,a.standardized_rate,'s--',color='#343434',label='Within-player/context LPM points')
            ax.set(xticks=[4,5,6,7,8,9],xticklabels=['Mar/Apr','May','Jun','Jul','Aug','Sep'],ylabel=label,title=role)
            ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='y',alpha=.15)
            if i==0:ax.legend(fontsize=8,loc='upper left')
    fig.suptitle('Season patterns differ between challenge use and conditional success\n1,339 exploration games; 5,708 challenges',fontsize=14)
    savefig(fig,'02_season_patterns','Exploration games only (1339); 2605 batter and 3103 fielding challenges. March pooled with April. Raw bars cluster by game. Adjusted levels are LPM standardized working-model points; two-way game/person uncertainty applies to contrasts in time_adjusted_associations.csv, not to these unbanded levels. Geometry, context, and actor effects do not identify perceptual learning.')

    raw=read('raw_inning');std=read('standardized_time_rates');bounded=read('H3_bounded_standardized_rates')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,role in zip(axes,['Batter','Defense']):
        s=raw[raw.split.eq('exploration')&raw.role.eq(role)].sort_values('inning')
        ax.errorbar(s.inning,s.overturn_rate,yerr=1.96*s.overturn_se,fmt='o-',capsize=3,color=COLORS[role],label='Raw; game-clustered 95% CI')
        a=std[std.hypothesis.eq('H3')&std.role.eq(role)&std.specification.eq('geometry_context_player_FE')].sort_values('inning')
        ax.plot(a.inning,a.standardized_rate,'s--',color='.3',label='Geometry/context/player LPM')
        b=bounded[bounded.role.eq(role)].sort_values('inning')
        ax.errorbar(b.inning+.08,b.standardized_rate,yerr=1.96*b.se,fmt='^:',color='#6f4d89',capsize=2,label='Training-fit bounded check; 95% CI')
        for r in s.itertuples():ax.text(r.inning,.29,str(r.challenges),ha='center',fontsize=8,color='.4')
        ax.text(.02,.025,'Counts above x-axis',transform=ax.transAxes,fontsize=8,color='.4')
        ax.set(xticks=range(1,10),xlabel='Inning',ylabel='Overturns / challenges',ylim=(.25,.82),title=role)
        ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(fontsize=8,loc='upper right')
    fig.suptitle('The raw late-game decline largely disappears after geometry adjustment')
    savefig(fig,'03_inning_success','Exploration sample; raw intervals cluster by game. LPM conditions on fixed player and pitch context, with common exploration composition. Bounded check fits fixed ridge logistic models on training games and standardizes exploration covariates; approximate two-way intervals include training-fit and target uncertainty, conditional on specification and excluding shrinkage bias. These are different working-model targets. Location nearly determines overturn by construction, so disappearance is not causal explanation.')

    fig,axes=plt.subplots(2,3,figsize=(12,8),layout='constrained')
    cr=read('H4_repeatability_correlations')
    for j,role in enumerate(['Batter','Catcher','Pitcher']):
        s=read('H4_halves_'+role.lower());s=s[s.challenges_early.ge(1)&s.challenges_late.ge(1)]
        for i,(x,y,title) in enumerate([('early_raw','late_raw','Raw success'),('early_EB','late_EB','EB success')]):
            ax=axes[i,j];ax.scatter(s[x],s[y],s=15+np.minimum(s.challenges_early,s.challenges_late).clip(upper=30),alpha=.45,color=COLORS[role],edgecolor='white',linewidth=.4)
            ax.plot([0,1],[0,1],':',color='.6');ax.set(xlim=(-.03,1.03),ylim=(-.03,1.03),xlabel='Before July 1',ylabel='July 1 onward',title=f'{role}: {title} (n={len(s)})')
            ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1))
            if i==0:
                c=cr[cr.role.eq(role)&cr.variant.eq('raw')&cr.min_challenges_each.eq(1)].iloc[0]
                ax.text(.04,.96,f'r = {c.pearson:.2f}\n95% CI [{c.ci_low:.2f}, {c.ci_high:.2f}]',transform=ax.transAxes,va='top',fontsize=9)
    fig.suptitle('Individual success is not consistently repeatable in this season')
    savefig(fig,'04_player_repeatability','Actual initiating roles, all nonreserved games, disjoint calendar halves and >=1 challenge per half. Point area increases with minimum half sample. Raw correlation intervals resample players. EB uses early-training-only role priors for both axes: near-binomial catcher/pitcher priors collapse points. This is not evidence of exactly equal true ability. No posterior interval includes hyperparameter uncertainty; player/game resampling diagnostics are retained separately.')

    ranks=read('H4_player_rankings');fig,axes=plt.subplots(1,3,figsize=(12,4.4),layout='constrained')
    for ax,role in zip(axes,['Batter','Catcher','Pitcher']):
        s=ranks[ranks.role.eq(role)];bins=[-.5,.5,4.5,9.5,19.5,np.inf]
        counts=pd.cut(s.challenges,bins=bins,labels=['0','1–4','5–9','10–19','20+']).value_counts(sort=False)
        ax.bar(range(5),counts,color=COLORS[role],alpha=.85)
        for i,c in enumerate(counts):ax.text(i,c+max(counts)*.025,str(c),ha='center',fontsize=9)
        ax.set(xticks=range(5),xticklabels=counts.index,xlabel='Challenges per player',ylabel='Players',title=f'{role} (n={len(s)})',ylim=(0,max(counts)*1.16))
    fig.suptitle('Large pitch totals do not make precise individual success estimates')
    savefig(fig,'05_player_sample_sizes','All nonreserved inventory-supported opportunity players, including zero challenges. Actual initiator attribution defines challenge counts. Catchers and pitchers share potential defensive opportunities; their denominators must not be added. Sparse pitcher attribution makes individual skill unresolvable.')

    rates=read('selected_branch_opportunity_rates');fx=read('selected_branch_opportunity_associations');bd=read('selected_branch_bounded_associations')
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    for j,role in enumerate(['Batter','Defense']):
        for i,truth in enumerate(['estimated_wrong','estimated_correct']):
            ax=axes[i,j];s=rates[rates.role.eq(role)&rates.geometric_call.eq(truth)].set_index('period').loc[['early','late']]
            ax.errorbar([0,1],s.rate,yerr=1.96*s.se,fmt='o-',lw=2,capsize=4,color=COLORS[role])
            for pos,r in enumerate(s.itertuples()):ax.annotate(f'{r.events:,} / {r.denominator:,}',(pos,r.rate),xytext=(0,13),textcoords='offset points',ha='center',fontsize=9)
            a=fx[fx.role.eq(role)&fx.geometric_call.eq(truth)].iloc[0];b=bd[bd.role.eq(role)&bd.geometric_call.eq(truth)].iloc[0]
            ax.text(.02,.03,f'Adjusted late − early (pp)\nLPM: {interval(a)}\nBounded: {interval(b)}',transform=ax.transAxes,va='bottom',fontsize=9)
            ax.set(xticks=[0,1],xticklabels=['Innings 1–3','Innings 7–9'],xlim=(-.4,1.4),ylabel='Challenges / available opportunities',title=f'{role}: '+('estimated incorrect calls' if i==0 else 'estimated correct calls'))
            ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylim(0,max(s.rate+1.96*s.se)*1.45)
    fig.suptitle('Late-game challenge use rises on both sides of the measured boundary')
    savefig(fig,'06_opportunity_selection','Added exploratory branch after the four-candidate audit. Measured call classification more than 0.5 inch from rounded ABS boundary; near-edge/missing-geometry pitches excluded. Raw bars cluster by game. LPM contrasts use exploration data and two-way game/actor CR1; bounded robustness fits training603 only, fixed penalties, and approximately includes training-fit/target uncertainty. Increased correct-call challenge rate is an observed selection association, not proof of bad strategy or perceptual deterioration.')


def sources():
    manifest=json.loads((OUT/'sources/download_manifest.json').read_text());rows=[]
    for name,entry in manifest.items():
        path=OUT/'sources'/name
        assert sha(path)==entry['sha256']
        rows.append(dict(file=name,url=entry['url'],kind=entry['kind'],http_status=entry['status'],bytes=path.stat().st_size,sha256=sha(path),
            saved_mtime_utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),scope='2025 Triple-A only' if entry['kind']=='data' else 'Code or directory listing; not executed'))
    save(pd.DataFrame(rows),'data_source_manifest')
    pilot=json.loads((OUT/'sources/aaa2025_game781501_pilot.json').read_text());plays=pilot['liveData']['plays']['allPlays']
    events=[e for pa in plays for e in pa['playEvents']];pitch=[e for e in events if e.get('isPitch')]
    reviews=[pa['reviewDetails'] for pa in plays if 'reviewDetails' in pa]+[e['reviewDetails'] for e in events if 'reviewDetails' in e]
    audit=dict(game_pk=pilot['gamePk'],official_date=pilot['gameData']['datetime']['officialDate'],
        away=pilot['gameData']['teams']['away']['name'],home=pilot['gameData']['teams']['home']['name'],
        plate_appearances=len(plays),pitches=len(pitch),play_level_review_objects=sum('reviewDetails' in p for p in plays),
        event_level_review_objects=sum('reviewDetails' in e for e in events),review_fields=sorted(set(k for r in reviews for k in r)),
        pitch_coordinate_fields=sorted(set(k for e in pitch for k in e.get('pitchData',{}).get('coordinates',{}))),
        coverage='One 2025 AAA game pilot. Review objects are not yet a deduplicated season ABS event archive; no challenger individual ID in reviewDetails. Complete season opportunity coverage unverified.')
    write_json(OUT/'AAA_feed_pilot_audit.json',audit)
    write('data_source_manifest.md',f'''# Data-source manifest

Generated {datetime.now(timezone.utc).isoformat()}. Saved public snapshots are the reproducibility inputs; rerunning downloads may produce revised upstream tables. Every saved download's URL, HTTP status, byte count, SHA256 and filesystem save time are in [data_source_manifest.csv](data_source_manifest.csv). Filesystem times are not upstream publication dates.

- Local source: `Data/MLB.sqlite`, opened read-only with `query_only=ON`. Every substantive query has the explicit original 1942 training/exploration ID whitelist, year2026 and regular-season filter. See [query_ledger.json](query_ledger.json), [queried_games.csv](queried_games.csv), [data_manifest.json](data_manifest.json).
- Reserved 483 game identifiers were read from the existing split solely to enforce exclusion. No reserved game records, transformations, predictions, or plots were accessed. Public combined 2026 MLB datasets were not downloaded.
- Official Savant 2025 AAA role pages returned HTTP200 and embedded player IDs and counts. Parameters and each row were checked for 2025/AAA/regular-season. Player-board sums match the current 2025 dashboard: 9302 challenges and 4612 overturns. An older article reports 9432 challenges; the unresolved difference of130 is retained as a snapshot/coverage limitation, not explained away. No season-level distinct AAA game count is available from these aggregates.
- The 2025 pitcher board has only five records/attempts and is unusable as a complete pitcher exposure source. The catcher board assigns fielding challenges to receivers rather than resolving every initiating pitcher/catcher.
- Official StatsAPI June1,2025 AAA schedule returned15 completed games. One verified2025 feed (781501) returned84 plate appearances and352 pitches, seven event-level and two play-level review objects. These are not asserted to be nine unique validated ABS challenges. Review fields include team and overturn status, without individual challenger ID. Coordinates and zone bounds make a future pitch-context archive plausible; completeness, duplicated reviews, original-call reconstruction, coordinate planes and attribution remain unaudited across the full season. See [AAA_feed_pilot_audit.json](AAA_feed_pilot_audit.json).
- Third-party repository directories and `.py`/README methods were saved for novelty review only; none of that code was executed, and no combined league CSV or numerical outputs were imported.
- Initial download attempts encountered sandbox DNS and then Python certificate errors. Approved downloader execution and the system CA file resolved these; all sources in the CSV were ultimately accessible. The limitation is source completeness/semantics, not a claim that AAA data are inaccessible.

Literature pages were read through web browsing and are linked in [literature_review.md](literature_review.md). Their published numerical 2026 results are not inputs to our analysis.
''')


def reports():
    flow=read('sample_flow');primary=flow[flow.stage.eq('inventory_supported')]
    aaa=read('aaa_source_summary');overlap=read('H1_overlap_counts');samples=read('H4_sample_summary')
    comparison=pd.DataFrame([
        dict(rank=1,hypothesis='H3: late-game selection',games=1942,exploration_games=1339,opportunities=273270,challenges=8246,overturns=4462,unit='Opportunity; clustered game/person',identifiable='Adjusted association; no causal why',main_limitation='Geometry nearly determines ruling; legal eligibility proxy',decision='Develop refined opportunity-selection primary'),
        dict(rank=2,hypothesis='H2: season adaptation',games=1942,exploration_games=1339,opportunities=273270,challenges=8246,overturns=4462,unit='Within-player month; clustered game/person',identifiable='Calendar behavior; perception versus strategy not separated',main_limitation='No full experience history; roster/schedule/feedback confounding',decision='Secondary calendar branch'),
        dict(rank=3,hypothesis='H1: cross-league transfer',games=1942,exploration_games=1339,opportunities=144025,challenges=4236,overturns=2269,unit='398 batter / 78 receiver IDs;207 /71 challenged both',identifiable='Matched-cohort prediction; not pure skill transport',main_limitation='AAA aggregate attribution/geometry;52 batters with5+ each',decision='Feasible restricted replication; defer full skill project'),
        dict(rank=4,hypothesis='H4: individual repeatability',games=1942,exploration_games=1339,opportunities=273270,challenges=8246,overturns=4462,unit='509 batter /105 catcher /92 pitcher initiators',identifiable='Observed repeatability; latent skill weakly resolved',main_limitation='Sparse players, boundary variance, selected trials',decision='Diagnostic supporting analysis')])
    # Matched opportunity/challenge totals above are receiver- and batter-role
    # disjoint; copied from verified min0 overlap, never doubled pitcher counts.
    m=overlap[overlap.min_challenges_each.eq(0)]
    assert comparison.loc[2,'opportunities']==m.mlb_opportunities.sum()
    assert comparison.loc[2,'challenges']==m.mlb_challenges.sum()
    assert comparison.loc[2,'overturns']==m.mlb_overturns.sum()
    save(comparison,'comparative_feasibility')
    write('feasibility_report.md',f'''# Feasibility audit: four ABS research candidates

All findings here are exploratory. Original603 training games and1339 exploration games remain separate; the483 reserved games were excluded using identifiers only. Existing source code, proposals and research outputs were preserved. The new sample was constructed from the SQLite source with an explicit1942-game whitelist, not by loading a full-season public MLB dataset.

## Verified analysis population

Primary population: regulation innings1–9, delivered ordinary called pitches (`ball`, `blocked_ball`, `called_strike`), adverse **original human call**, and at least one own challenge remaining before the pitch. Calls were reconstructed before overturns; failed earlier challenges reduce inventory and successful ones retain it. Extra innings are excluded to avoid replenishment-rule ambiguity. This is an inventory-supported opportunity proxy: technical outages, position-player pitching, denied requests and team permission are not fully observed. It is not identical to the official legal-opportunity denominator.

From573061 whitelisted raw pitch rows,273270 supported opportunities remain:8246 challenges and4462 overturns. There are115 missing-geometry rows, retained with flags for main models; two receiver-ID discrepancies are flagged. H1 receiver linkage excludes the contradictory defensive identity; H4 always uses verified initiating IDs for actual challenges. See [sample_flow.csv](sample_flow.csv), [inventory_issues.csv](inventory_issues.csv), and the query ledger. No inventory reconciliation issues remained.

{table(primary,['split','role','opportunities','challenges','overturns','games'],0)}

Role rows share games. Batter opportunities are initially called strikes; Defense opportunities are initially called balls. Defense combines fielding decisions and is assigned to the receiving catcher for player effects; it is not pure catcher initiation. Person-level H4 splits actual batter/catcher/pitcher initiators. Catcher and pitcher potential opportunity denominators overlap and must never be summed.

The database contains stable IDs, game/date/inning/count, original and final call, actual challenger/type, pitcher/batter/receiver IDs, score/outs/runners, handedness, pitch type/speed, tracking location and zone bounds. We do not observe private perceptual confidence, coaching instructions, true complete prior exposure, rejected challenge requests, or the counterfactual benefit of saving inventory. Geometry is a measured proxy, not perfect official ABS truth.

## H1: real cross-league data and overlap

The [official 2025 AAA leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&season%5B%5D=2025&gameType%5B%5D=R) is accessible. Embedded JSON has stable numeric IDs and opportunity/challenge/overturn counts; all filters and count identities were verified. Saved HTML is parsed rather than relying on an ID-free visible table export.

{table(aaa,['role','players','opportunities','challenges','overturns','players_with_challenge','median_challenges','max_challenges'],0)}

AAA catcher-attributed fielding decisions can be compared to MLB fielding decisions recorded with that receiver, as a secondary team/receiver-policy comparison. The five-pitcher board is incomplete and cannot support pitcher transfer. Do not merge fundamentally different initiating roles or treat five wins as meaningful100% ability.

{table(overlap,['role','min_challenges_each','players','aaa_challenges','mlb_challenges','aaa_overturns','mlb_overturns'],0)}

At least one challenge in each league leaves207 batters and71 receiver IDs; requiring five leaves52 and49; requiring ten leaves13 and36. The much larger opportunity totals are not the effective sample size for player transfer. All matched batters have median3 AAA and2 MLB challenges; receiver medians are in [H1_challenge_count_distributions.csv](H1_challenge_count_distributions.csv). Published all-season AAA player aggregates do not supply distinct game counts or pitch-level difficulty adjustment.

This is enough for a restricted descriptive/predictive transfer study, especially usage, but not a precise general estimate of independent recognition skill. AAA→MLB selection, different pitch/umpire/opportunity distributions, changing roles, incomplete prior experience and historical rule/zone comparability remain. A verified single-game 2025 StatsAPI pilot proves pitch context is obtainable in at least one game; it does not establish a complete season archive or complete challenger attribution. The current dashboard total and older article differ by130 challenges; see [data_source_manifest.md](data_source_manifest.md).

## H2: season changes

Monthly exploration associations use188720 opportunities and5708 challenges over1339 games, not monthly independent player samples. March/April are pooled; May–September remain separate. Within-player models account for observed actor composition, count, inventory, inning phase, score, outs/runners, handedness, pitch family/speed and geometry. Known 2025 AAA overlap is a limited exposure indicator; absence does not mean ABS-naive. Strictly prior observed-date histories omit all protected games and cannot be called true cumulative experience.

Calendar behavior is estimable; perceptual learning versus strategy, changing incentives, coaching and feedback is not separately identified. Player effects remove stable differences, not time-varying opportunities or schedule/roster selection. The predeclared calendar analysis is primary within H2; no experience threshold was searched for a favorable trend.

## H3: inning patterns and selection

The decline premise is supported in exploration games. Early/late samples contain1786 batter challenges and2067 fielding challenges; the remaining middle innings are retained in all-inning tables. Individual opportunities provide a stronger behavioral denominator than success among selected challenges. The added >0.5-inch geometry branch has35569 batter and81523 fielding early/late opportunities; all near-edge exclusions and stratum sizes are reported. Within-player support and bounded-model checks are in [selected_branch_phase_support.csv](selected_branch_phase_support.csv) and [selected_branch_bounded_associations.csv](selected_branch_bounded_associations.csv).

This is the most tractable adjusted selection-policy question. Geometry-adjusted overturn probability is close to a reconstruction of the review rule, so its residual inning coefficient cannot explain causal mechanisms. Inventory is itself affected by earlier choices; conditioning defines the comparison but does not identify the effect of changing inning or conserving a challenge.

## H4: actual player samples

{table(samples,['role','opportunity_players','challenge_players','challenges','overturns','median_challenges_active','players_atleast5','players_atleast10','players_atleast20'],0)}

Early/late game-disjoint comparisons have326 batters,78 catchers and17 pitchers with at least one challenge in each half; five per half leaves89/68/0, ten leaves14/53/0. Raw and shrunken rankings are saved, including zero-attempt players without invented ranks. A training beta-binomial mixture can describe selected-trial heterogeneity, but sparse records and boundary variance fits do not identify a precise latent ability distribution. Full model-fitting/resampling diagnostics are retained, including a failed interpretation of the naive game-resampling distribution.

## Comparative feasibility and testing

{table(comparison,['rank','hypothesis','unit','identifiable','decision'],0)}

H1 fits training603 context/feature coefficients and scores exploration1339. H4 forecasts July-onward exploration outcomes using earlier nonreserved histories and early-training priors/context. These are legitimate developmental evaluations conditional on specifications and shared players, not final tests. H2/H3 are fitted descriptive associations on exploration data with fixed controls. No new model grid was selected against exploration outcomes. All candidate selection and later robustness work remain exploratory; no confirmatory p-value has been produced. Final testing requires a new written freeze and authorized future access, preferably a new season for generalization.
''')

    h1=read('H1_predictive_comparisons');h1c=read('H1_correlations');h4c=read('H4_repeatability_correlations');h4p=read('H4_predictive_comparisons')
    h2=read('time_adjusted_associations');h2=h2[h2.hypothesis.eq('H2')&h2.term.eq('month_9')].copy()
    h2['Sep_minus_Apr_pp_95CI']=[interval(r) for r in h2.itertuples()]
    h3=read('H3_early_late_decomposition');b3=read('H3_bounded_standardized_contrasts')
    sel=read('selected_branch_opportunity_associations');sel['late_minus_early_pp_95CI']=[interval(r) for r in sel.itertuples()]
    bs=read('selected_branch_bounded_associations');bs['late_minus_early_pp_95CI']=[interval(r) for r in bs.itertuples()]
    write('preliminary_results.md',f'''# Preliminary results: exploratory comparison

Recommendation: develop **late-game opportunity selection**, with seasonal policy change as a secondary branch. Transfer of challenge frequency is more apparent than transfer of context-adjusted success; repeatable individual success is unresolved. All four candidates, count thresholds and negative results are retained. These results do not show that players perceive calls less accurately late in games.

## Methods and uncertainty

The analysis design was saved before new outcome models. The fixed context specification uses count indicators, own/other inventory, score, outs/runners, handedness, pitch family/speed, geometry spline/sector and missingness; phase or month is included as specified. Numerical imputation/scaling/geometry knots use training603 only. Ridge slopes use fixed lambda10 and bounded-check actor intercepts lambda50; these were not optimized on exploration results. Within-actor fixed-effects linear probability models (LPMs) use fixed controls and exploration outcomes. Redundant nuisance columns are removed algebraically without using outcomes.

Raw rate intervals cluster by game. Adjusted contrasts use two-way game/actor CR1 covariance, accounting for model fitting under the fixed working specification; an explicit-dummy implementation validates the algebra. Player correlations use1000 player-record resamples; they condition on realized player aggregates and do not fully propagate shared-game dependence in either league. Predictive differences have2000 paired exploration-game resamples and additional two-way game/person intervals; these condition on fitted models/AAA aggregates. EB beta intervals condition on estimated hyperparameters. They are not full ability uncertainty. No candidate-level multiplicity adjustment makes these exploratory comparisons confirmatory.

## H1: frequency transfers more clearly than success

All raw-success threshold results (95% player-bootstrap intervals):

{table(h1c[h1c.measure.eq('success')],['role','min_challenges_each','players','pearson','ci_low','ci_high','observed_correlation_mde80'])}

The five-challenge batter subset has r=0.457, compared with0.097 in all207 qualifying batters. Raising the threshold changes the population and selects by realized trials in both leagues; it is not a valid way to choose the desired conclusion. The13-batter ten-challenge subset is especially imprecise. Rough independent-player80%-power detectable observed correlations are about0.19 for207 batters,0.38 for52 and0.71 for13. These are planning approximations without measurement-error or AAA game-dependence correction, not observed-power evidence.

Matched MLB training and exploration observations were identical between baseline and augmentation; success conditions on a challenge, usage uses opportunities. The augmentation is the AAA-only EB success or usage logit. Positive log-loss gain is better; units are nats per observation.

{table(h1,['role','measure','training_n','n','events','gain','two_way_ci_low','two_way_ci_high','brier_gain'],6)}

AAA records help predict **usage**, with batter gain0.001871 and receiver-fielding gain0.000378. Success gains are only0.000076 and0.000236, with intervals spanning zero. Both baselines already condition on measured geometry, which nearly determines ruling; this specifically tests residual incremental value, not every possible unadjusted notion of transfer. Fixed-model intervals omit training-fit and AAA-hyperparameter uncertainty and should not be treated as a definitive population skill test. Correlated measurement error, selection into MLB, and attribution mismatch remain.

![Cross-league raw and shrunken success](figures/01_cross_league_transfer.png)

## H2: no clear season-wide improvement in adjusted success

Raw batter attempts are4.29% in March/April and4.35% in September; conditional success46.17% and49.73%. Defense attempts rise from2.10% to2.80%, while success is58.41% and60.26%. Fixed within-player/context/geometry September-minus-April contrasts, in percentage points:

{table(h2,['role','outcome','n','Sep_minus_Apr_pp_95CI'],0)}

Defense use increases; adjusted conditional success is not clearly improving in either role. This does not fit a simple story of players becoming uniformly more conservative. Six monthly frequency-success correlations are0.88 for batters and0.49 for defense; six aggregated time points are not an independent learning test. Known-AAA opportunity shares change from43.1% to46.2% for batters and48.0% to51.3% for receivers between first and last month, with larger intervening shifts. Separate prior-AAA and April/September-continuing-actor diagnostics are saved; they do not eliminate time-varying selection or establish an experience effect. No-AAA-record players are not labeled novices.

![Seasonal use and success](figures/02_season_patterns.png)

## H3: late-game decline exists; causal explanation does not follow

Exploration early innings1–3 versus late7–9:

- Batters:375/711 (52.74%) versus482/1075 (44.84%); late-minus-early **−7.91pp**, two-way95% CI[−12.35,−3.46].
- Fielding:638/963 (66.25%) versus556/1104 (50.36%); **−15.89pp**, CI[−19.92,−11.85].

Context/player adjustment without geometry yields−6.25pp [−13.70,+1.21] and−17.64pp [−23.05,−12.22]. Adding measured geometry gives+0.94pp [−1.99,+3.86] and+1.07pp [−1.01,+3.14]. Raw-minus-adjusted composition associations are−8.84pp and−16.96pp; those are descriptive accounting contrasts, not percentages causally explained.

Late challenged pitches move toward less favorable measured call error: mean oriented margin changes from+0.085 to−0.248 inch for batters and+0.610 to−0.020 for defense. Last-challenge shares rise8.9%→45.5% and7.5%→40.9%. Count, speed and score composition also change; full inning×role×inventory counts/intervals are saved in [raw_inning_inventory.csv](raw_inning_inventory.csv).

The LPM geometry fits produce1089/2605 batter and1284/3103 defense individual predictions outside0–1. They are working linear associations, not calibrated individual probability models. A fixed training-only bounded logistic check agrees qualitatively: geometry-standardized late-minus-early **+0.40pp [−1.32,+2.11]** for batters and **+0.09pp [−1.36,+1.54]** for defense. Approximate intervals include training-fit and exploration-target influence, conditional on penalties and excluding shrinkage bias. Geometry predicts the review rule itself; the disappearing residual is not evidence of equal perception or a causal mechanism.

![Raw and standardized inning success](figures/03_inning_success.png)

## H4: leaderboards are noisy; latent ability is weakly resolved

Raw first/second-half success correlations at all specified thresholds:

{table(h4c[h4c.variant.eq('raw')],['role','min_challenges_each','players','pearson','ci_low','ci_high'])}

Catcher r=0.260 at ten challenges per half is not representative of the all-eligible r=−0.039; the context-adjusted ten-per-half catcher correlation is−0.008 [−0.328,+0.307]. Batters do not show stable raw repeatability. Pitchers have only17 repeaters with at least one per half and none with five per half. No one-season result establishes zero ability.

Full-training beta-binomial estimates put batter and pitcher concentration at the numerical binomial-limit cap (kappa1e6); catcher kappa265.25 gives a working latent SD of3.00pp. Median active-player reliabilities n/(n+kappa) are approximately0%,12.24%,0%. These estimates describe heterogeneous **selected challenge success**, not perception. Near-cap posterior intervals and almost tied EB ranks can look absurdly precise if hyperparameter uncertainty is ignored; do not publish their narrow bands as full skill intervals.

Early-training priors differ: batter kappa39.14 versus near-binomial catchers/pitchers. July-onward exploration forecasts show batter early-EB gain−0.001449 nats/challenge, two-way interval[−0.005191,+0.002292]; no useful improvement. Catcher gain is only0.000000598, despite its tiny fixed-fit interval excluding zero. It arises under almost complete pooling and has negligible practical magnitude. Context-adjusted early player-offset variances estimate zero in both batter/catcher training fits; adding those offsets does not distinguish predictions from context-only. Pitcher forecasting has only18 later challenges. All comparisons are in [H4_predictive_comparisons.csv](H4_predictive_comparisons.csv).

We explicitly refitted heterogeneity under100 training-game resamples. Their inferred SDs inflated to roughly27pp for batters and12pp for catchers, far above the original fits. Repeated sampled games duplicate correlated sparse-player trials, violating the independent-binomial mixture interpretation near a variance boundary. **That distribution is not a valid confidence interval for ability.** It is retained as an adverse estimator-stability diagnostic, rather than hidden or presented as reassuring precision.

Two additional100-draw checks resample whole player records without merging duplicated records, or simulate from the fitted beta-binomial at observed sample sizes. Their central95% refit ranges reach8.98pp/10.64pp for batters and7.05pp/7.57pp for catchers, often touching the binomial boundary. All final refits converged. These are conditional working-model diagnostics, neither a fully game-clustered latent-ability interval nor evidence those upper values are real skill. Sparse pitcher fits are particularly unstable. We cannot estimate precise person-level ability heterogeneity from these data and assumptions.

![Half-season repeatability](figures/04_player_repeatability.png)

![Player challenge samples](figures/05_player_sample_sizes.png)

## Selected branch: model the decision over available opportunities

This follow-up was added after the four-candidate audit, with its own saved specification. The >0.5-inch buffer, early/late contrast and role definitions were fixed before follow-up fitting. It excludes missing and near-edge measured geometry, does not search buffer widths, and reports estimated-correct and estimated-wrong strata regardless of results. The physical measurement is not the review outcome used as a label for unchallenged pitches.

Exploration FE/LPM contrasts, late-minus-early in percentage points:

{table(sel,['role','geometric_call','n','events','late_minus_early_pp_95CI'],0)}

Independent training603-only bounded logistic robustness, standardized to common exploration opportunity covariates:

{table(bs,['role','geometric_call','training_n','evaluation_n','late_minus_early_pp_95CI'],0)}

Raw batter correct-call challenge rates rise1.42%→3.31%; wrong-call capture19.84%→25.32%. Fielding rates rise0.50%→1.23% and35.47%→44.90%. Increased use on both strata is consistent with a changed selection policy and a possible end-of-game inventory incentive; it does not identify that motive or establish irrational strategy. Linear and bounded analyses agree in direction but use different samples/fitting targets and remain exploratory. There are many opportunities, but the wrong-call batter stratum has only2894 early/late opportunities and its LPM contrast interval is+0.19 to+8.92pp; subtle changes are poorly resolved.

Correct-call comparisons have strong within-player phase support; wrong-call strata are sparser. Exact actor overlap and training-known shares are retained. LPM out-of-range diagnostics are also retained. Modeling private confidence, fatigue or the value of unused inventory would require additional assumptions or data.

![Opportunity-based challenge selection](figures/06_opportunity_selection.png)

No finding here is a final confirmation. Approximate 80%-power detectable adjusted contrasts (2.80×SE) are6.24pp/7.24pp on incorrect-call batter/defense strata and0.62pp/0.27pp on correct-call strata. These are development precision estimates, not guarantees for the483 protected games. Future selection, new-season conditions and multiple hypotheses reduce transportability.
''')

    write('literature_review.md','''# Literature and novelty review

Sources were inspected at the level of methods, definitions or executable source text; no third-party source code was run and no public combined2026 game dataset was imported. This is a targeted review, not proof that no other study exists. Public notebooks are prior art but not peer-reviewed validation.

## Closest academic work

Kichang Lee, Gyeongmin Han, Sungmin Lee and JeongGil Ko, *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*, arXiv:2609.25525v1,22 September2026 ([full text](https://arxiv.org/html/2609.25525v1), [record](https://arxiv.org/abs/2609.25525)). We read measurement Section3, player-decision methods Section6.2, and discussion. Its player models use opportunity denominators, measured call error, inventory, and monthly forward prediction, distinguishing geometry-aware from observable-information specifications. Its feedback/criterion analysis concerns umpires; it does not identify within-player perceptual learning or cross-league latent ability. Consequently, opportunity-adjusted challenge modeling and geometry/inventory adjustment are established approaches. Our narrower contribution would be a transparent within-player early/late selection contrast, with calendar change secondary. Reproducing the generic finding that location or inventory predicts challenging is replication, not a new discovery. No paper dataset or numerical2026 result enters our estimation.

## Official metrics and strategy analysis

[Baseball Savant ABS metrics documentation](https://baseballsavant.mlb.com/abs-metrics-documentation) defines legal and reasonable opportunities separately. Its expected challenge outputs model average decisions over opportunities; expected gains are not expected wins conditional on a particular player's chosen challenges. Our inventory-supported denominator remains a proxy because outages and some legal exclusions cannot be reconstructed. These distinctions prevent a misleading success-minus-expected calculation.

The [2025 AAA dashboard](https://baseballsavant.mlb.com/abs?gameType=regular&level=aaa&year=2025) and [role leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&season%5B%5D=2025&gameType%5B%5D=R) provide the actual downloaded aggregates. The receiver-attribution warning limits individual catcher/pitcher interpretations. All embedded year/level/filter and count identities were checked locally. The pitcher page is incomplete for individual exposure; definitions are not interchangeable across roles or historical seasons.

MLB's2025 review already describes rising late-inning challenge use and declining overturn rates. [Mike Petriello,26 February2026](https://www.mlb.com/news/abs-challenge-system-statistical-breakdown-2025).

That broad premise is prior work. A detailed opportunity-conditioned comparison with player composition, inventory and explicit uncertainty is an extension. Current metric definitions alone do not verify identical rules or geometry in every2025 AAA game; a historical comparability audit is still needed before a stronger transfer claim.

## Direct prior work on H1 and H4

The public [ABS carryover project](https://github.com/yasumorishima/kaggle-datasets/tree/main/abs-challenges-carryover) directly studies AAA2025→MLB2026 transfer and reliability. We inspected [the saved methods source](https://raw.githubusercontent.com/yasumorishima/kaggle-datasets/main/abs-challenges-carryover/abs-challenges-carryover.py), including beta-binomial shrinkage, latent bivariate logit-normal correlations with binomial observation error, Gaussian-Hermite quadrature/profile likelihood, and EB-based prediction with leave-one-player-out recalibration and plate-discipline features. The notebook describes itself as exploratory and notes a small leave-one-out league-mean leak. It also includes permutation baselines and frozen later-season predictions. This is much closer than a generic leaderboard article: **combining H1 and H4 is already a directly implemented research design**.

We did not download its combined2026 CSV or use its numerical conclusions, because they may contain protected games. Novelty assessment relies on code and question design. Aggregate binomial counts do not address shared game dependence, individual pitch difficulty or all attribution mismatches. A carefully audited game/pitch-level, role-harmonized extension could add value, but requires a complete AAA archive and goes beyond the current undergraduate scope. Our preliminary exercise is a restricted replication and feasibility audit, not an original discovery of cross-league persistence.

## Existing role and pitch-composition work

The public [ABS analysis directory and README](https://github.com/yasumorishima/kaggle-datasets/tree/main/abs-challenges-dataset/analysis) link analyses of cross-league roles and plate discipline. We inspected [abs_fix.py](https://raw.githubusercontent.com/yasumorishima/kaggle-datasets/main/abs-challenges-dataset/analysis/abs_fix.py): it classifies challenged pitches by measured clarity and swaps batter/catcher pitch mixes. It also flags coordinate-plane limitations. This already establishes composition standardization as prior art. Its challenged-pitch analysis does not provide the same all-opportunity, within-player inning comparison; source-code scope, not published numerical outcomes, supports that distinction. Our emphasis on selection over available opportunities is a modest extension.

## Candidate-specific contribution assessment

| Candidate | Already addressed | Defensible remaining contribution | Classification |
|---|---|---|---|
| H1 transfer | Public direct AAA→MLB carryover with shrinkage and measurement-error models | Full pitch-context and game-dependent, role-harmonized replication; current aggregates inadequate | Restricted replication now; substantial data extension later |
| H2 learning/selectivity | Opportunity, inventory, feedback and policy modeling already exist | Within-player calendar changes in incorrect-call capture and correct-call challenges, with roster continuity and uncertainty | Most original potential here, but behavioral adaptation only |
| H3 late decline | Basic inning use/success pattern and pitch-composition reasoning exist | Separate conditional-success accounting from early/late all-opportunity selection, with measured geometry, inventory and two-way uncertainty | Best feasible focused extension |
| H4 repeatability | Leaderboard shrinkage and latent reliability are explicit in carryover code | Transparent failure/boundary diagnostics and adjusted temporal forecasting, with game dependence | Useful methods/negative-result replication |

No candidate justifies a first-ever claim from this targeted review. We should cite official and independent analyses prominently and present a scoped statistical extension. Neither predictive transfer nor stable player effects identify independent perceptual ability; selection strategy, teammates and opportunity quality can persist too.
''')

    write('project_comparison.md','''# Evidence-based project comparison

**Rank: H3 refined opportunity selection, H2 season adaptation, H1 transfer, H4 repeatability.** This ranking uses data quality, identifiable estimands, novelty relative to inspected methods, practical precision and undergraduate scope. It does not rank p-values. All four results remain in the record.

| Rank | Project | Originality | Data and precision | Identification and interpretation | Scope / decision |
|---|---|---|---|---|---|
|1|Late-game challenge selection|Basic decline known; focused all-opportunity/within-player extension|Full nonreserved opportunity context; correct-call contrasts precise enough for a useful behavioral study|Adjusted association identifiable; causal motives and perception are not|Best single project after refining the question|
|2|Season learning versus selectivity|Largest original potential in within-player policy adaptation, modest relative to existing prediction work|Same data; six month points, incomplete exposure, changing roster|Behavioral change estimable; actual learning versus conservatism not separable|Keep calendar branch secondary; avoid a learning claim|
|3|AAA→MLB transfer|Direct transfer+shrinkage study already exists|398/78 matched IDs but only52 batters/49 receivers with five challenges each; incomplete AAA role/context|Matched-cohort predictive relationship; no general pure-skill transport|Feasible limited replication, not preferred main project|
|4|Individual skill or noise|Reliability/shrinkage already directly studied|Median five batter and one pitcher challenge; catcher sample better|Repeatability test possible; latent ability poorly estimated, boundary fits|Retain as supporting negative/uncertain result|

H1 is not rejected because of a null p-value: it has genuine overlap and a useful usage-transfer signal. Its problems are attribution, limited effective player samples, historical environment comparability, missing complete AAA pitch context, and very close prior art. A positive success correlation in a selected52-batter subset does not solve those problems. Equally, H3 is not selected simply because the raw decline is precise: a conditional-success model alone is almost a restatement of pitch geometry. Its scientific value lies in the all-opportunity selection question, an estimand the permitted data actually support.

H1+H4 combine naturally into reliability-adjusted cross-league prediction, but that exact combination already exists. Rebuilding it without full AAA pitch context would be a useful replication, not the strongest original undergraduate project. A future season and complete role-harmonized AAA archive could justify revisiting it.

H2+H3 can share one data pipeline without becoming two competing primary stories. Use one primary early/late correct-call challenge contrast; report incorrect-call capture and defense as secondary checks, and calendar policy adaptation as a separate exploratory branch. Do not title the combined project a causal study of perception or learning. If course scope is tight, retain only the inning project and one calendar descriptive figure.

The most original *potential* is H2's within-player policy adaptation, but H3 has the best balance of a concrete question, usable data, uncertainty and interpretable limits. Both H2 and H3 have equally good raw data availability. The final report should make that distinction explicit.
''')

    write('recommended_project.md','''# Recommended project: late-game ABS challenge selection

**Proposed submission question:** “Among inventory-supported ABS challenge opportunities, how does challenge use on geometrically correct and incorrect calls differ between innings1–3 and7–9, after accounting for player composition, remaining challenges and game context?”

Proposed title: *Late-game ABS challenge selection: opportunity quality, inventory, and player composition.* This is an observational behavioral-policy project. Its expected contribution is a focused extension of established inning patterns using the opportunity denominator and explicit statistical uncertainty.

## Hypothesis and estimand

The primary hypothesis is that the adjusted probability of a **batter challenge on an estimated-correct called strike** is higher late than early. The primary metric is a common-covariate standardized late-minus-early probability difference in percentage points. Estimated-incorrect-call capture is a prespecified secondary metric; fielding is a collective corroborating analysis because pitcher/catcher initiation and receiver policy differ. More frequent challenges on correct calls do not by themselves imply worsening perception, bad strategy, or reduced decision value.

The principal result so far is a selection change: raw batter correct-call challenge use rises1.42%→3.31%, adjusted exploration within-player contrast+1.82pp [1.38,2.25]. The fixed training-only bounded check is+1.56pp [1.01,2.11]. Incorrect-call use also rises, with wider uncertainty. These are developmental estimates that motivated the project and cannot serve as confirmation.

## Implemented pipeline

1. Explicitly whitelist original603 training and1339 exploration game IDs in read-only SQL. Reconstruct original calls and pre-pitch inventories; verify challenges against game summaries. Retain regulation ordinary adverse calls with inventory available. Do not load reserved records.
2. Estimate call correctness from the inherited rounded ABS geometry. Require more than0.5 inch from the boundary for the main selection branch; omit missing geometry. Do not label unchallenged outcomes using observed challenge results. The buffer reduces ambiguity but does not prove perfect tracking or rule correspondence.
3. Save raw counts/rates by inning, role and inventory; compare early1–3 versus late7–9. Audit player phase overlap and all sample exclusions.
4. Fit a fixed within-player linear probability association with count, own/other inventory, month, score, outs/runners, handedness, pitch family/speed and geometry. All numerical transformations are training-defined. Use two-way game/player uncertainty and report out-of-range predictions as a limitation of the working linear association.
5. Run the already implemented bounded logistic check with fixed training-only coefficients/penalties and common exploration standardization. It qualitatively agrees; no model wins by significance. Later model development must use training-game cross-validation only and remain separate from this exploratory report.
6. Report selected-pitch overturn decomposition as background, explicitly noting its near-deterministic geometry dependence. Keep the calendar adaptation branch secondary and individual skill/transfer analyses as comparison/feasibility evidence.

![Opportunity-based decision pattern](figures/06_opportunity_selection.png)

![Raw versus geometry-adjusted inning success](figures/03_inning_success.png)

## Precision and alternative explanations

The correct-call batter branch has32675 early/late exploration opportunities and730 challenges; its adjusted SE is0.221pp. A rough two-sided80%-power detectable difference is0.62pp under the development design. The incorrect-call batter branch has2894 opportunities/652 challenges, SE2.23pp and a detectable difference around6.24pp. Neither number is an advance power guarantee for protected games; they omit future composition changes and specification uncertainty. Effective information is clustered by game and player, not32675 independent trials.

Possible explanations include changing value of preserving inventory, end-of-game urgency, leverage, fatigue, coaching, opposing pitching changes and player substitution. Some are represented imperfectly by count/score/inventory controls; none is identified causally. Within-player support is stronger for common correct-call opportunities than rare incorrect-call cells. Private confidence and counterfactual strategy value are absent. Changing inventory is a consequence of earlier choices; conditioning on it yields a descriptive comparison, not the total causal effect of game progression.

## Proposed future freeze and held-out strategy — not executed

This is a draft for discussion before any protected data access. Existing trajectory final-analysis documents remain untouched. Before choosing a final test, resolve which research question owns the protected set and specify multiplicity across any retained trajectory and new-candidate tests. Using the same483 games for several selected primaries would not be a single clean confirmation. A new season would provide stronger transportability evidence.

If this becomes the sole primary project, freeze:

- **Primary hypothesis/metric:** positive batter estimated-correct-call early/late adjusted risk difference; report estimate and two-sided95% interval. One primary test only; wrong-call capture, defense and month are secondary, labeled accordingly.
- **Population:** regular-season regulation delivered ordinary takes, original adverse call, pre-pitch own inventory>=1, innings1–3 or7–9, valid rounded-geometry inputs and >0.5-inch estimated-correct margin. Stable player IDs. Fixed missingness, discrepancy and legal-eligibility rules must be written before opening held-out records.
- **Baseline/model:** fixed within-batter effect working LPM with the already stated training-defined controls and a late indicator; report no-late-indicator model as the reference specification. Primary estimand is the fixed-control within-player risk difference. Bounded ridge standardization is a sensitivity analysis with fixed training-only penalties. Do not switch estimands/models according to final outcomes.
- **Uncertainty:** two-way game/batter CR1 with explicit algebra validation; retain all qualifying players, diagnose actor/phase support and covariance rank before interpretation. Fit the frozen estimating equation on authorized held-out observations only after freeze, with training-defined preprocessing. This is a predeclared association test, not predictive forecast accuracy. If the model/support fails, declare the primary inconclusive rather than silently changing it. Refit-aware influence/sandwich uncertainty is primary; fixed-model game bootstrap alone is insufficient.
- **Practical threshold:**+0.5 percentage point, chosen now as five additional challenges per1000 estimated-correct eligible calls; it is a transparent behavioral scale, not an established baseball utility cutoff. Do not claim economic importance without valuing inventory and run consequences.
- **Interpretation:** a lower95% bound above+0.5pp supports a practically material positive selection association; lower bound above0 but not above+0.5pp supports direction with uncertain practical magnitude; an upper bound below+0.5pp rules out that prespecified material increase under the model. An interval crossing relevant bounds is inconclusive. No case establishes perception, learning, rationality or causal inventory effects. Secondary findings remain secondary even if their p-values are smaller.

Next development steps are to finalize the novelty framing with the instructor, audit legal eligibility and tracking correctness, review phase/common-support diagnostics, and lock one primary question and full protocol. If model refinement is needed, use only original training-game folds and document the change before final access. The protected evaluation has not been run.
''')

    write('README.md','''# ABS research candidates: reproducibility

Start with [project_comparison.md](project_comparison.md) and [recommended_project.md](recommended_project.md). Data audit: [feasibility_report.md](feasibility_report.md). Findings: [preliminary_results.md](preliminary_results.md). Prior art: [literature_review.md](literature_review.md). Public source provenance: [data_source_manifest.md](data_source_manifest.md).

All work is exploratory. No reserved records were used and no final test was run. Prior source/results/proposals remain unchanged. `original_file_hashes.json` protects the earlier project files; `data_manifest.json` retains source DB metadata and split hash. `query_ledger.json` contains exact queries and permitted IDs. Saved source snapshots and generated table/prediction/model artifacts are retained.

## Regenerate from repository root

Use the existing `analysis/.venv` (version pins in `requirements_abs_candidates.txt`). The public source files are already saved; do not redownload them for exact reproducibility. A live redownload is a new upstream snapshot. No third-party downloaded `.py` is executed.

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/prepare_abs_candidates.py
analysis/.venv/bin/python analysis/analyze_abs_candidates.py
analysis/.venv/bin/python analysis/followup_abs_candidates.py
analysis/.venv/bin/python analysis/bounded_abs_candidates.py
analysis/.venv/bin/python analysis/validate_heterogeneity_abs_candidates.py
analysis/.venv/bin/python analysis/support_abs_candidates.py
analysis/.venv/bin/python analysis/report_abs_candidates.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python analysis/verify_abs_candidates.py
```

`prepare_abs_candidates.py` is the only analysis module here that queries SQLite; it explicitly restricts every substantive query to the original1942 permitted IDs. Reporting and validation use the saved nonreserved sample. Random seeds are fixed; numeric tables should reproduce to floating-point tolerance. Gzip/pickle/image container bytes and metadata need not be identical across Python/library platforms.

`analysis_design.json` records the initial design. `followup_design.json`, `probability_check_design.json`, `heterogeneity_validation_design.json`, and `opportunity_probability_check_design.json` label subsequent exploratory checks. They do not retrospectively make exploration confirmatory. The guarded downloader refuses external2026 MLB datasets and combined CSVs. Its existing-source URLs and checksum manifest describe the obtained inputs.

Figures are PNG and editable SVG with individual `.txt` captions. Tables include all prespecified challenge thresholds, sparse/boundary fits, negative predictive comparisons, model diagnostics, phase support, and the adverse game-resampling heterogeneity diagnostic. The latter is not a latent-ability confidence interval. The final verification report documents completed checks and their limits.
''')
    pins='\n'.join(f'{v}=={importlib.metadata.version(v)}' for v in ['numpy','pandas','scipy','statsmodels','patsy','matplotlib','tabulate'])+'\n'
    write('requirements_abs_candidates.txt',pins)


if __name__=='__main__':
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    sources();reports();figures()
    write_json(OUT/'report_manifest.json',dict(status='completed',reserved_records_accessed=False,code_sha256=sha(Path(__file__)),
        reports={n:sha(OUT/n) for n in ['feasibility_report.md','preliminary_results.md','literature_review.md','project_comparison.md','recommended_project.md']},
        source_code_hashes={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'analysis').glob('*candidates*.py'))},
        design_hashes={p.name:sha(p) for p in sorted(OUT.glob('*design.json'))},
        figures=[p.name for p in sorted(FIG.glob('*.png'))]))
    print('Generated five reports, reproducibility/source documentation, comparison table, and six PNG/SVG figure pairs.',flush=True)
