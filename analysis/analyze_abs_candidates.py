"""Execute all four predeclared ABS candidate analyses; never query reserved games."""
from pathlib import Path
import hashlib
import json
import pickle
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy import sparse
from abs_candidates_methods import (Context,beta_binomial,posterior,correlation,clustered_ratio,
    paired_gain,fixed_effects,ridge_context,residual_variance_prior,player_offsets,two_way_meat)
from prepare_abs_candidates import OUT,ROOT,sha,write_json,save,original_hashes
from trajectory_models import RidgeLogit


def person_opportunities(f):
    frames=[]
    for role,mask,field in [('Batter',f.role.eq('Batter'),'batter'),('Catcher',f.role.eq('Defense'),'catcher'),('Pitcher',f.role.eq('Defense'),'pitcher')]:
        sub=f[mask].copy();sub['person_id']=sub[field].astype(int);sub['analysis_role']=role
        sub['role_attempt']=(sub.attempt.eq(1)&sub.person_role.eq(role)).astype(int)
        # Actual challenge rows must follow the verified initiating ID, including
        # the one source catcher discrepancy. Potential-opportunity IDs apply to
        # the remaining pitches; no challenge is reassigned by a name match.
        actual=sub.role_attempt.eq(1)
        sub.loc[actual,'person_id']=sub.loc[actual,'challenging_player_id'].astype(int)
        sub['role_success']=sub.success*sub.role_attempt
        frames.append(sub[['game_pk','split','half','date','month','person_id','analysis_role','role_attempt','role_success']])
    return pd.concat(frames,ignore_index=True)


def H1(f,aaa):
    counts=[];corrs=[];priors=[];predictions=[];metrics=[];models={};matched=[];distributions=[]
    for aaa_role,role,field in [('batter','Batter','batter'),('catcher','Defense','catcher')]:
        aa=aaa[aaa.role.eq(aaa_role)].copy()
        # Preserve the initial inclusive overlap audit; identity analyses exclude
        # the known contradictory defensive catcher record only.
        sample=f[f.role.eq(role)&(~f.catcher_mismatch|f.role.eq('Batter'))].copy()
        aggregate=sample.groupby(field).agg(mlb_opportunities=('attempt','size'),mlb_challenges=('attempt','sum'),mlb_overturns=('success','sum'),mlb_games=('game_pk','nunique'))
        j=aa.merge(aggregate,left_on='player_id',right_index=True,how='inner',validate='one_to_one')
        for measure,k,n in [('success','n_overturns','n_challenges'),('usage','n_challenges','n_total_sample')]:
            prior=beta_binomial(aa[k],aa[n]);priors.append(dict(role=aaa_role,measure=measure,**prior))
            post=posterior(j[k],j[n],prior)
            for key,values in post.items():j['aaa_'+measure+'_'+key]=values
        j['aaa_success_raw']=j.n_overturns/j.n_challenges.replace(0,np.nan)
        j['mlb_success_raw']=j.mlb_overturns/j.mlb_challenges.replace(0,np.nan)
        j['aaa_usage_raw']=j.n_challenges/j.n_total_sample.replace(0,np.nan)
        j['mlb_usage_raw']=j.mlb_challenges/j.mlb_opportunities
        # Working-binomial MLB intervals on descriptive plot, not AAA clustered CI.
        training_person=sample[sample.split.eq('training')&sample[field].isin(j.player_id)].groupby(field).agg(n=('attempt','sum'),k=('success','sum'))
        model_prior=beta_binomial(training_person.k,training_person.n)
        mlb_post=posterior(j.mlb_overturns,j.mlb_challenges,model_prior)
        j['mlb_success_eb']=mlb_post['mean'];j['mlb_success_low']=mlb_post['low'];j['mlb_success_high']=mlb_post['high']
        j['role']=aaa_role;matched.append(j)
        for minimum in [0,1,5,10]:
            sub=j[j.n_challenges.ge(minimum)&j.mlb_challenges.ge(minimum)]
            counts.append(dict(role=aaa_role,min_challenges_each=minimum,players=len(sub),
                aaa_opportunities=int(sub.n_total_sample.sum()),mlb_opportunities=int(sub.mlb_opportunities.sum()),
                aaa_challenges=int(sub.n_challenges.sum()),mlb_challenges=int(sub.mlb_challenges.sum()),
                aaa_overturns=int(sub.n_overturns.sum()),mlb_overturns=int(sub.mlb_overturns.sum())))
            if minimum:
                for measure in ['success','usage']:
                    corrs.append(dict(role=aaa_role,min_challenges_each=minimum,measure=measure,
                        **correlation(sub,'aaa_'+measure+'_raw','mlb_'+measure+'_raw')))
        for scope,col in [('AAA','n_challenges'),('MLB_nonreserved','mlb_challenges')]:
            distributions.append(dict(role=aaa_role,scope=scope,matched_players=len(j),median=float(j[col].median()),
                p25=float(j[col].quantile(.25)),p75=float(j[col].quantile(.75)),p90=float(j[col].quantile(.9)),
                zero=int(j[col].eq(0).sum()),under5=int(j[col].lt(5).sum()),under10=int(j[col].lt(10).sum())))
        ids=set(j.player_id)
        data=sample[sample[field].isin(ids)].merge(j[['player_id','aaa_success_mean','aaa_usage_mean']],left_on=field,right_on='player_id',validate='many_to_one')
        for measure,outcome in [('usage','attempt'),('success','success')]:
            d=data if measure=='usage' else data[data.attempt.eq(1)]
            train=d[d.split.eq('training')];test=d[d.split.eq('exploration')]
            feature='aaa_'+measure+'_mean'
            xextra=logit(np.clip(train[feature].to_numpy(),1e-6,1-1e-6));zextra=logit(np.clip(test[feature].to_numpy(),1e-6,1-1e-6))
            base,base_model=ridge_context(train,test,outcome=outcome)
            aug,aug_model=ridge_context(train,test,outcome=outcome,extra_train=xextra,extra_test=zextra)
            result=paired_gain(test,test[outcome].to_numpy(),base,aug)
            result.update(role=aaa_role,measure=measure,training_n=len(train),training_events=int(train[outcome].sum()),
                training_players=train[field].nunique(),evaluation_players=test[field].nunique(),
                effect_log_odds_per_training_SD=float(aug_model['model'].beta[-1]),
                caveat='Fixed-model held-out-game interval; conditional on cohort/AAA estimates. Receiving-catcher comparison is not initiator-specific skill.')
            metrics.append(result)
            p=test[['game_pk','at_bat_number','pitch_number','player_id',outcome]].copy().rename(columns={outcome:'y'})
            p['baseline']=base;p['augmented']=aug;p['role']=aaa_role;p['measure']=measure;predictions.append(p)
            models[(aaa_role,measure)]=(base_model,aug_model)
    save(pd.concat(matched,ignore_index=True),'H1_matched_players');save(pd.DataFrame(counts),'H1_overlap_counts')
    save(pd.DataFrame(corrs),'H1_correlations');save(pd.DataFrame(priors),'H1_AAA_shrinkage_priors')
    save(pd.DataFrame(distributions),'H1_challenge_count_distributions');save(pd.DataFrame(metrics),'H1_predictive_comparisons')
    pd.concat(predictions,ignore_index=True).to_csv(OUT/'H1_exploration_predictions.csv.gz',index=False,compression='gzip')
    with (OUT/'H1_models.pkl').open('wb') as stream:pickle.dump(models,stream,protocol=5)
    print('H1 predictive comparisons\n'+pd.DataFrame(metrics)[['role','measure','n','events','gain','ci_low','ci_high']].to_string(index=False),flush=True)


def raw_time_tables(f):
    rows=[]
    for grouping,name in [(['split','role','month'],'monthly'),(['split','role','inning'],'inning'),(['split','role','inning','own_inventory'],'inning_inventory')]:
        for keys,sub in f.groupby(grouping):
            row=dict(zip(grouping,keys));a=clustered_ratio(sub,'attempt');challenged=sub[sub.attempt.eq(1)]
            w=clustered_ratio(challenged,'success')
            row.update(opportunities=len(sub),challenges=int(sub.attempt.sum()),overturns=int(sub.success.sum()),actors=sub.actor_id.nunique(),games=sub.game_pk.nunique())
            for prefix,stats in [('attempt',a),('overturn',w)]:
                for field in ['rate','se','ci_low','ci_high']:row[prefix+'_'+field]=stats[field]
            rows.append((name,row))
    for name in ['monthly','inning','inning_inventory']:save(pd.DataFrame([row for label,row in rows if label==name]),'raw_'+name)
    # Prior-record experience is an incomplete nonreserved history, never true
    # total exposure. Published AAA presence is a known prior-experience flag.
    aaa=pd.read_csv(OUT/'aaa2025_players.csv')
    known={role:set(aaa.loc[aaa.role.eq(source),'player_id']) for role,source in [('Batter','batter'),('Defense','catcher')]}
    exp=f[f.split.eq('exploration')].copy();exp['AAA_2025_observed']=[p in known[r] for r,p in zip(exp.role,exp.actor_id)]
    roster=[]
    for (role,month),sub in exp.groupby(['role','month']):
        roster.append(dict(role=role,month=int(month),actors=sub.actor_id.nunique(),opportunities=len(sub),
            prior_observed_challenges_mean=float(sub.prior_observed_challenges.mean()),
            known_AAA_opportunity_fraction=float(sub.AAA_2025_observed.mean()),
            median_prior_observed_opportunities=float(sub.prior_observed_opps.median())))
    save(pd.DataFrame(roster),'H2_roster_experience_composition')
    experience=[];continuers=[]
    for (role,known,month),sub in exp.groupby(['role','AAA_2025_observed','month']):
        attempt=clustered_ratio(sub,'attempt');win=clustered_ratio(sub[sub.attempt.eq(1)],'success')
        experience.append(dict(role=role,AAA_2025_observed=bool(known),month=int(month),opportunities=len(sub),challenges=int(sub.attempt.sum()),
            attempt_rate=attempt['rate'],overturn_rate=win['rate'],actors=sub.actor_id.nunique(),
            interpretation='No observed AAA2025 record does not mean no prior ABS experience'))
    for role,sub in exp.groupby('role'):
        present=set(sub.loc[sub.month.eq(4),'actor_id'])&set(sub.loc[sub.month.eq(9),'actor_id'])
        for month,ss in sub[sub.actor_id.isin(present)].groupby('month'):
            a=clustered_ratio(ss,'attempt');w=clustered_ratio(ss[ss.attempt.eq(1)],'success')
            continuers.append(dict(role=role,month=int(month),continuing_actors=len(present),opportunities=len(ss),challenges=int(ss.attempt.sum()),attempt_rate=a['rate'],overturn_rate=w['rate']))
    save(pd.DataFrame(experience),'H2_prior_AAA_group_rates');save(pd.DataFrame(continuers),'H2_continuing_actor_rates')
    month_correlations=[]
    for role,sub in exp.groupby('role'):
        g=sub.groupby('month').agg(n=('attempt','size'),attempts=('attempt','sum'),overturns=('success','sum'))
        month_correlations.append(dict(role=role,months=len(g),frequency_success_correlation=float((g.attempts/g.n).corr(g.overturns/g.attempts)),
            interpretation='Descriptive six-month relationship; shared players/composition, not a perceptual learning test'))
    save(pd.DataFrame(month_correlations),'H2_frequency_success_relation')
    # Measurement-buffer diagnostic fixed in prior research; no optimized band.
    stable=exp[exp.oriented_margin.abs().gt(.5)&~exp.geometry_missing].copy()
    stable['geometric_call']=np.where(stable.oriented_margin.gt(0),'estimated_wrong','estimated_correct')
    signal=[]
    for (role,month,truth),sub in stable.groupby(['role','month','geometric_call']):
        signal.append(dict(role=role,month=int(month),geometric_call=truth,**clustered_ratio(sub,'attempt')))
    save(pd.DataFrame(signal),'H2_geometric_selection_rates')


def model_time(f):
    effects=[];standardized=[];decompositions=[];diagnostics=[]
    for role in ['Batter','Defense']:
        train=f[f.split.eq('training')&f.role.eq(role)].copy()
        exp=f[f.split.eq('exploration')&f.role.eq(role)].copy()
        for outcome in ['attempt','success']:
            tr=train if outcome=='attempt' else train[train.attempt.eq(1)]
            data=exp if outcome=='attempt' else exp[exp.attempt.eq(1)]
            builder=Context(tr,geometry=True,phase=True)
            x=builder.transform(data)
            e=np.column_stack([data.month.eq(month).to_numpy() for month in range(5,10)]).astype(float)
            names=[f'month_{month}' for month in range(5,10)]
            result,fit=fixed_effects(data,data[outcome],e,names,x,builder.names)
            result['hypothesis']='H2';result['role']=role;result['outcome']=outcome;result['specification']='geometry_context_player_FE'
            effects.append(result)
            deltas={4:0.,**{int(name.split('_')[1]):float(fit['beta'][fit['names'].index(name)]) for name in names}}
            mean_delta=sum(deltas[int(month)]*weight for month,weight in data.month.value_counts(normalize=True).items())
            for month in range(4,10):
                standardized.append(dict(hypothesis='H2',role=role,outcome=outcome,month=month,
                    standardized_rate=float(data[outcome].mean()+deltas[month]-mean_delta),
                    reference_contrast=deltas[month],target='Pooled exploration opportunities/attempts with fixed actor and context composition; rate points, contrast CIs in association table'))
            diagnostics.append(dict(hypothesis='H2',role=role,outcome=outcome,n=len(data),omitted='|'.join(fit['omitted']),
                LPM_fitted_outside_0_1=fit['outside_probability_range']))
        # H3: all inning points, context and location nested; main early-late
        # contrast estimated on early/late only so it has an explicit target.
        for geometry in [False,True]:
            tr=train[train.attempt.eq(1)];data=exp[exp.attempt.eq(1)].copy()
            builder=Context(tr,geometry=geometry,phase=False,month=True)
            x=builder.transform(data)
            e=np.column_stack([data.inning.eq(inning).to_numpy() for inning in range(2,10)]).astype(float)
            names=[f'inning_{inning}' for inning in range(2,10)]
            result,fit=fixed_effects(data,data.success,e,names,x,builder.names)
            specification='geometry_context_player_FE' if geometry else 'context_player_FE'
            result['hypothesis']='H3';result['role']=role;result['outcome']='success';result['specification']=specification;effects.append(result)
            deltas={1:0.,**{int(name.split('_')[1]):float(fit['beta'][fit['names'].index(name)]) for name in names}}
            mean_delta=sum(deltas[int(i)]*weight for i,weight in data.inning.value_counts(normalize=True).items())
            for inning in range(1,10):standardized.append(dict(hypothesis='H3',role=role,outcome='success',inning=inning,
                specification=specification,standardized_rate=float(data.success.mean()+deltas[inning]-mean_delta),
                reference_contrast=deltas[inning],target='Pooled challenged-pitch context/actor distribution; conditional on selected challenges'))
            # Explicit early-late estimator and paired composition uncertainty.
            main=data[data.inning.le(3)|data.inning.ge(7)].copy()
            xx=builder.transform(main);late=main.inning.ge(7).to_numpy(dtype=float)
            rr,ff=fixed_effects(main,main.success,late[:,None],['late_minus_early'],xx,builder.names)
            raw_early=float(main.loc[main.inning.le(3),'success'].mean());raw_late=float(main.loc[main.inning.ge(7),'success'].mean())
            raw_diff=raw_late-raw_early;nglate=int(late.sum());ngearly=len(main)-nglate
            raw_if=late*(main.success.to_numpy()-raw_late)/nglate-(1-late)*(main.success.to_numpy()-raw_early)/ngearly
            vector=np.zeros(len(ff['beta']));vector[ff['names'].index('late_minus_early')]=1
            adjusted_if=(ff['x']@(ff['bread']@vector))*ff['residual']
            vv,clusters=two_way_meat(np.column_stack([raw_if,raw_if-adjusted_if]),main.game_pk,main.actor_id)
            raw_se=float(np.sqrt(vv[0,0])) if vv[0,0]>=0 else np.nan
            component=raw_diff-float(rr.estimate.iloc[0]);component_se=float(np.sqrt(vv[1,1]*ff['correction'])) if vv[1,1]>=0 else np.nan
            decompositions.append(dict(role=role,specification=specification,n=len(main),events=int(main.success.sum()),
                early_challenges=ngearly,late_challenges=nglate,early_success=raw_early,late_success=raw_late,
                raw_difference=raw_diff,raw_se=raw_se,raw_ci_low=raw_diff-1.96*raw_se,raw_ci_high=raw_diff+1.96*raw_se,
                adjusted_difference=float(rr.estimate.iloc[0]),adjusted_se=float(rr.se.iloc[0]),adjusted_ci_low=float(rr.ci_low.iloc[0]),adjusted_ci_high=float(rr.ci_high.iloc[0]),
                composition_association=component,composition_ci_low=component-1.96*component_se,composition_ci_high=component+1.96*component_se,
                mde80_pp=100*(1.96+.8416)*float(rr.se.iloc[0]),**clusters))
            diagnostics.append(dict(hypothesis='H3',role=role,specification=specification,n=len(data),omitted='|'.join(fit['omitted']),LPM_fitted_outside_0_1=fit['outside_probability_range']))
    save(pd.concat(effects,ignore_index=True),'time_adjusted_associations')
    save(pd.DataFrame(standardized),'standardized_time_rates');save(pd.DataFrame(decompositions),'H3_early_late_decomposition')
    save(pd.DataFrame(diagnostics),'time_model_diagnostics')
    # Explain changed challenged pitch composition, without assuming causation.
    c=f[f.split.eq('exploration')&f.attempt.eq(1)].copy()
    c['period']=np.where(c.inning.le(3),'early',np.where(c.inning.ge(7),'late','middle'))
    composition=c.groupby(['role','period']).agg(challenges=('attempt','size'),mean_oriented_margin=('oriented_margin','mean'),
        median_oriented_margin=('oriented_margin','median'),last_inventory_fraction=('own_inventory',lambda a:float(a.eq(1).mean())),
        full_count_fraction=('balls',lambda a:np.nan),mean_speed=('release_speed','mean'),mean_abs_score=('score_diff',lambda a:float(a.abs().mean()))).reset_index()
    for row in composition.itertuples():
        sub=c[c.role.eq(row.role)&c.period.eq(row.period)]
        composition.loc[(composition.role.eq(row.role)&composition.period.eq(row.period)),'full_count_fraction']=float((sub.balls.eq(3)&sub.strikes.eq(2)).mean())
    save(composition,'H3_challenged_pitch_composition')
    print('H3 decomposition\n'+pd.DataFrame(decompositions)[['role','specification','raw_difference','adjusted_difference','adjusted_ci_low','adjusted_ci_high']].to_string(index=False),flush=True)


def H4(f):
    opp=person_opportunities(f);summary=[];priors=[];ranks=[];correlations=[];prediction_metrics=[];predictions=[];offset_priors=[]
    for role in ['Batter','Catcher','Pitcher']:
        d=opp[opp.analysis_role.eq(role)].copy()
        full=d.groupby('person_id').agg(opportunities=('role_attempt','size'),challenges=('role_attempt','sum'),overturns=('role_success','sum'))
        training=d[d.split.eq('training')].groupby('person_id').agg(challenges=('role_attempt','sum'),overturns=('role_success','sum'))
        prior=beta_binomial(training.overturns,training.challenges);priors.append(dict(role=role,period='all_training',**prior))
        post=posterior(full.overturns,full.challenges,prior)
        full['raw_rate']=full.overturns/full.challenges.replace(0,np.nan)
        for key,value in post.items():full['EB_'+key]=value
        full['raw_rank']=full.raw_rate.rank(ascending=False,method='min');full['EB_rank']=np.nan
        active=full.challenges.gt(0)
        full.loc[active,'EB_rank']=full.loc[active,'EB_mean'].rank(ascending=False,method='min')
        full['role']=role;ranks.append(full.reset_index())
        summary.append(dict(role=role,opportunity_players=len(full),challenge_players=int(full.challenges.gt(0).sum()),
            opportunities=int(full.opportunities.sum()),challenges=int(full.challenges.sum()),overturns=int(full.overturns.sum()),
            median_challenges_all=float(full.challenges.median()),median_challenges_active=float(full.loc[full.challenges.gt(0),'challenges'].median()),
            players_atleast5=int(full.challenges.ge(5).sum()),players_atleast10=int(full.challenges.ge(10).sum()),
            players_atleast20=int(full.challenges.ge(20).sum()),median_reliability_active=float(full.loc[full.challenges.gt(0),'EB_reliability'].median())))
        early_train=d[d.split.eq('training')&d.half.eq('early')].groupby('person_id').agg(challenges=('role_attempt','sum'),overturns=('role_success','sum'))
        early_prior=beta_binomial(early_train.overturns,early_train.challenges);priors.append(dict(role=role,period='early_training',**early_prior))
        halves=[]
        for half in ['early','late']:
            # First/second-half descriptive comparison uses all safe records;
            # predictive metrics below are restricted to late exploration games.
            group=d[d.half.eq(half)].groupby('person_id').agg(opportunities=('role_attempt','size'),challenges=('role_attempt','sum'),overturns=('role_success','sum'))
            group=group.add_suffix('_'+half);halves.append(group)
        j=halves[0].join(halves[1],how='outer').fillna(0).reset_index()
        j['early_raw']=j.overturns_early/j.challenges_early.replace(0,np.nan)
        j['late_raw']=j.overturns_late/j.challenges_late.replace(0,np.nan)
        early_post=posterior(j.overturns_early,j.challenges_early,early_prior)
        j['early_EB']=early_post['mean'];j['early_EB_low']=early_post['low'];j['early_EB_high']=early_post['high'];j['early_reliability']=early_post['reliability']
        late_post=posterior(j.overturns_late,j.challenges_late,early_prior)
        j['late_EB']=late_post['mean'];j['late_EB_low']=late_post['low'];j['late_EB_high']=late_post['high'];j['role']=role
        j.to_csv(OUT/f'H4_halves_{role.lower()}.csv',index=False)
        for minimum in [1,5,10]:
            sub=j[j.challenges_early.ge(minimum)&j.challenges_late.ge(minimum)]
            for variant,x,y in [('raw','early_raw','late_raw'),('shrunken','early_EB','late_EB')]:
                correlations.append(dict(role=role,min_challenges_each=minimum,variant=variant,early_challenges=int(sub.challenges_early.sum()),late_challenges=int(sub.challenges_late.sum()),**correlation(sub,x,y)))
        actual=f[f.attempt.eq(1)&f.person_role.eq(role)].copy()
        late=actual[actual.split.eq('exploration')&actual.half.eq('late')].copy()
        early_lookup=j.set_index('person_id')
        late['early_challenges']=late.challenging_player_id.map(early_lookup.challenges_early).fillna(0)
        late=late[late.early_challenges.ge(1)].copy()
        if len(late)>=10:
            pb=np.full(len(late),early_prior['mu']);pe=late.challenging_player_id.map(early_lookup.early_EB).to_numpy()
            metric=paired_gain(late,late.success,pb,pe);metric.update(role=role,comparison='early_EB_vs_early_league_rate',early_players=int(j.challenges_early.gt(0).sum()),evaluation_players=late.challenging_player_id.nunique());prediction_metrics.append(metric)
            p=late[['game_pk','at_bat_number','pitch_number','challenging_player_id','success']].copy();p['baseline']=pb;p['augmented']=pe;p['role']=role;p['comparison']='early_EB_vs_early_league_rate';predictions.append(p)
        # Adjusted repeatability: context/geometry baseline estimated ONLY on
        # early original-training games. Hypervariance also training early only.
        early_actual=actual[actual.half.eq('early')].copy()
        tr=early_actual[early_actual.split.eq('training')]
        if len(tr)<30 or len(late)<10:continue
        ptrain,packet=ridge_context(tr,tr,outcome='success')
        variance=residual_variance_prior(tr,ptrain);offset_priors.append(dict(role=role,**variance))
        builder=packet['builder'];model=packet['model']
        pearly=model.predict(sparse.csr_matrix(builder.transform(early_actual)))
        offsets=player_offsets(early_actual,pearly,variance['variance'])
        pbase=model.predict(sparse.csr_matrix(builder.transform(late)))
        off=late.challenging_player_id.map(offsets).fillna(0).to_numpy()
        paug=expit(logit(np.clip(pbase,1e-7,1-1e-7))+off)
        result=paired_gain(late,late.success,pbase,paug);result.update(role=role,comparison='early_context_EB_offset',early_players=early_actual.challenging_player_id.nunique(),evaluation_players=late.challenging_player_id.nunique());prediction_metrics.append(result)
        p=late[['game_pk','at_bat_number','pitch_number','challenging_player_id','success']].copy();p['baseline']=pbase;p['augmented']=paug;p['role']=role;p['comparison']='early_context_EB_offset';predictions.append(p)
        # Independent half-specific context-adjusted residual summaries. Offset
        # estimates use early-fitted context probabilities for BOTH halves.
        augmented_halves=[]
        for half in ['early','late']:
            sub=actual[actual.half.eq(half)];prob=model.predict(sparse.csr_matrix(builder.transform(sub)))
            t=pd.DataFrame(dict(person_id=sub.challenging_player_id.to_numpy(),residual=sub.success.to_numpy()-prob)).groupby('person_id').residual.agg(['mean','size']).add_suffix('_'+half)
            augmented_halves.append(t)
        adj=augmented_halves[0].join(augmented_halves[1],how='inner');adj['role']=role;adj.reset_index().to_csv(OUT/f'H4_adjusted_halves_{role.lower()}.csv',index=False)
        for minimum in [1,5,10]:
            sub=adj[adj.size_early.ge(minimum)&adj.size_late.ge(minimum)]
            correlations.append(dict(role=role,min_challenges_each=minimum,variant='context_adjusted_residual',early_challenges=int(sub.size_early.sum()),late_challenges=int(sub.size_late.sum()),**correlation(sub,'mean_early','mean_late')))
    save(pd.DataFrame(summary),'H4_sample_summary');save(pd.DataFrame(priors),'H4_EB_priors');save(pd.concat(ranks,ignore_index=True),'H4_player_rankings')
    save(pd.DataFrame(correlations),'H4_repeatability_correlations');save(pd.DataFrame(prediction_metrics),'H4_predictive_comparisons');save(pd.DataFrame(offset_priors),'H4_context_offset_priors')
    pd.concat(predictions,ignore_index=True).to_csv(OUT/'H4_late_exploration_predictions.csv.gz',index=False,compression='gzip')
    print('H4 sample summary\n'+pd.DataFrame(summary).to_string(index=False),flush=True)
    print('H4 predictive comparisons\n'+pd.DataFrame(prediction_metrics)[['role','comparison','n','gain','ci_low','ci_high']].to_string(index=False),flush=True)


def main():
    hashes=json.loads((OUT/'original_file_hashes.json').read_text());assert hashes==original_hashes()
    manifest=json.loads((OUT/'data_manifest.json').read_text())
    assert sha(OUT/'mlb_opportunities.pkl.gz')==manifest['model_data_sha256']
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz');aaa=pd.read_csv(OUT/'aaa2025_players.csv')
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    assert not set(f.game_pk)&set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    raw_time_tables(f);H1(f,aaa);model_time(f);H4(f)
    assert original_hashes()==hashes
    write_json(OUT/'analysis_manifest.json',dict(status='analyses_completed',reserved_records_accessed=False,original_files_unchanged=True,
        seed=2202026,design_sha256=sha(OUT/'analysis_design.json'),
        code_hashes={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'analysis/prepare_abs_candidates.py',ROOT/'analysis/abs_candidates_methods.py']},
        versions={m:__import__(m).__version__ for m in ['numpy','pandas','scipy','patsy','statsmodels']}))
    print('All four preliminary branches completed; no final confirmation.',flush=True)


if __name__=='__main__':main()
