"""Independent training-only artifact audit; never opens the source database."""
from pathlib import Path
import hashlib
import json
import pickle
import re
import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/trajectory_development_v3'
KEY=['game_pk','at_bat_number','pitch_number']
MODELS=['A_fixed','B_fixed','A_tuned','B_selected','C_direction','D_surrogate','E_residual']


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return pd.read_csv(OUT/(name+'.csv'))
def foldof(g,salt,k):return int(hashlib.sha256(f'{salt}:{int(g)}'.encode()).hexdigest(),16)%k
def loss(y,p):return -np.asarray(y)*np.log(p)-(1-np.asarray(y))*np.log1p(-p)
def gamehash(ids):return hashlib.sha256(','.join(map(str,sorted(ids))).encode()).hexdigest()


def retained(train):
    t=train.groupby('support_cell').agg(n=('game_pk','size'),games=('game_pk','nunique'))
    q=train.groupby('support_cell').approach_out.quantile([.25,.75]).unstack()
    return set(t.index[t.n.ge(15)&t.games.ge(5)&(q[.75]-q[.25]).ge(.1)])


def selection(candidates,kind):
    s=candidates[candidates.kind.eq(kind)].copy();best=s.logloss.min()
    s=s[s.logloss.le(best+1e-5)].copy()
    s['complexity']=s.family.map({'A':-1,'linear':0,'sector':1,'spline':2,'surrogate':3})
    return s.sort_values(['complexity','alpha','multiplier'],ascending=[True,False,False]).iloc[0]


def verify_inner(paths,candidates,data):
    for context,sub in paths.groupby('context'):
        assert len(sub)==162 and set(sub.family)=={'A','linear','sector','spline','surrogate'}
        assert not sub.duplicated(['inner_fold','family','alpha','multiplier']).any()
        assert set(sub.alpha)=={1e-5,1e-4,.001,.01,.1,1.}
        if context.startswith('outer_'):
            _,repeat,fold,role=context.split('_')
            pool=data[data.role.eq(role)&data.game_pk.map(lambda g:foldof(g,f'v3-outer-{repeat}',5)).ne(int(fold))]
            salt=f'v3-inner-{repeat}-{fold}'
        else:
            role=context.rsplit('_',1)[1];pool=data[data.role.eq(role)];salt='v3-final-training-inner'
        for inner,ss in sub.groupby('inner_fold'):
            assignments=pool.game_pk.map(lambda g:foldof(g,salt,3))
            tr=pool[assignments.ne(inner)];cells=retained(tr)
            va=pool[assignments.eq(inner)&pool.support_cell.isin(cells)];tr=tr[tr.support_cell.isin(cells)]
            assert set(tr.game_pk).isdisjoint(set(va.game_pk))
            assert ss.train_n.eq(len(tr)).all() and ss.n.eq(len(va)).all()
            assert ss.fit_game_hash.eq(gamehash(tr.game_pk.unique())).all()
            assert ss.held_game_hash.eq(gamehash(va.game_pk.unique())).all()
        aggregate=sub.groupby(['family','alpha','multiplier']).agg(ls=('loss_sum','sum'),n=('n','sum'))
        saved=candidates[candidates.context.eq(context)].set_index(['family','alpha','multiplier'])
        assert len(saved)==54 and set(saved.index)==set(aggregate.index)
        saved=saved.reindex(aggregate.index)
        assert np.allclose(saved.logloss,aggregate.ls/aggregate.n,atol=1e-13)


def main():
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    allowed=set(split.loc[split.split.eq('training'),'game_pk'])
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    explore=set(split.loc[split.split.eq('exploration'),'game_pk'])
    assert (len(allowed),len(explore),len(reserved))==(603,1339,483)
    for name,expected in json.loads((OUT/'original_file_hashes.json').read_text()).items():assert sha(ROOT/name)==expected,name
    data_manifest=json.loads((OUT/'data_manifest.json').read_text())
    data=pd.read_pickle(OUT/'training_opportunities.pkl.gz')
    assert set(data.game_pk)==allowed and not set(data.game_pk)&(reserved|explore)
    assert not data.duplicated(KEY).any() and data_manifest['training_file_sha256']==sha(OUT/'training_opportunities.pkl.gz')
    assert len(data)==10122 and data.attempt.sum()==1376
    assert 'is_overturned' not in data and 'final_call' not in data
    assert data.loc[data.role.eq('Batter'),'human_call'].eq('S').all()
    assert data.loc[data.role.eq('Defense'),'human_call'].eq('B').all()
    ledger=json.loads((OUT/'query_ledger.json').read_text())
    assert {x['table'] for x in ledger}=={'pitches','abs_challenges','abs_games'}
    for query in ledger:
        assert set(query['game_parameters'])==allowed and query['training_only']
        assert "year=2026 AND game_type='R' AND game_pk IN (" in query['query']
    st=(ROOT/'Data/MLB.sqlite').stat()
    assert (st.st_size,st.st_mtime_ns)==(data_manifest['source_size'],data_manifest['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==data_manifest['split_sha256']
    manifest=json.loads((OUT/'run_manifest.json').read_text())
    for name,expected in manifest['code_hashes'].items():assert sha(ROOT/name)==expected
    assert sha(OUT/'development_design.json')==manifest['design_sha256']

    pred=pd.read_csv(OUT/'nested_oof_predictions.csv.gz')
    assert set(pred.game_pk)<=allowed and not pred.duplicated(['repeat']+KEY).any()
    for row in json.loads((OUT/'outer_split_audit.json').read_text()):
        assert set(row['fit_games'])<=allowed and set(row['validation_games'])<=allowed
        assert set(row['fit_games']).isdisjoint(row['validation_games'])
        for game in row['validation_games']:assert foldof(game,f'v3-outer-{row["repeat"]}',5)==row['fold']
    paths=read('inner_fold_paths');candidates=read('inner_candidate_scores')
    verify_inner(paths,candidates,data)
    final_paths=read('final_training_inner_paths');final_candidates=read('final_training_candidate_scores')
    verify_inner(final_paths,final_candidates,data)
    for row in read('outer_selections').itertuples():
        sub=candidates[candidates.context.eq(f'outer_{row.repeat}_{row.fold}_{row.role}')]
        a=selection(sub,'A');b=selection(sub,'B')
        assert (b.family,b.alpha,b.multiplier)==(row.B_family,row.B_alpha,row.B_multiplier)
        assert a.alpha==row.A_alpha
    perf=read('nested_performance');gains=read('nested_paired_gains')
    for r in perf.itertuples():
        repeat=int(r.context.split('_')[1]);sub=pred[pred['repeat'].eq(repeat)]
        if '_fold_' in r.context:sub=sub[sub.fold.eq(int(r.context.rsplit('_',1)[1]))]
        if r.role!='Combined':sub=sub[sub.role.eq(r.role)]
        y=sub.attempt.to_numpy();p=sub[r.model].to_numpy()
        assert (len(sub),int(y.sum()),sub.game_pk.nunique())==(r.n,r.events,r.games)
        assert np.isfinite(p).all() and ((p>0)&(p<1)).all()
        assert np.isclose(loss(y,p).mean(),r.logloss,atol=1e-13)
        assert np.isclose(np.square(y-p).mean(),r.brier,atol=1e-13)
        n1=y.sum();n0=len(y)-n1
        auc=(rankdata(p)[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
        assert np.isclose(auc,r.roc_auc,atol=1e-13)
    for r in gains.itertuples():
        lo,hi=r.comparison.split('_to_')
        p=perf[perf.context.eq(r.context)&perf.role.eq(r.role)].set_index('model')
        assert np.isclose(p.loc[lo,'logloss']-p.loc[hi,'logloss'],r.logloss_gain,atol=1e-13)
        assert np.isclose(p.loc[lo,'brier']-p.loc[hi,'brier'],r.brier_gain,atol=1e-13)
    complexity_pred=pd.read_csv(OUT/'complexity_oof_predictions.csv.gz')
    assert set(complexity_pred.game_pk)<=allowed
    assert not complexity_pred.duplicated(['repeat','family']+KEY).any()
    for r in read('complexity_outer_metrics').itertuples():
        sub=complexity_pred[complexity_pred['repeat'].eq(r.repeat)&complexity_pred.fold.eq(r.fold)&complexity_pred.role.eq(r.role)&complexity_pred.family.eq(r.family)]
        assert len(sub)==r.n and np.isclose(loss(sub.attempt,sub.prediction).sum(),r.loss_sum,atol=1e-10)

    # Reconstruct all evaluation-only pilot bootstrap draws independently.
    with (OUT/'bootstrap_pilot.pkl').open('rb') as stream:pilot=pickle.load(stream)
    frozen=pd.concat([p['fixed_predictions'] for p in pilot.values()],ignore_index=True)
    fit_games=sorted(set().union(*(set(p['train'].game_pk) for p in pilot.values())))
    eval_games=sorted(frozen.game_pk.unique());assert set(fit_games).isdisjoint(eval_games)
    draws=read('pilot_bootstrap_draws');selections=read('pilot_bootstrap_selections')
    assert len(draws)==3600 and len(selections)==200
    assert set(draws.replication)==set(range(100))
    assert draws.groupby(['role','comparison','mode']).size().eq(100).all()
    rng=np.random.default_rng(2202026+3100)
    for rep in range(100):
        rng.multinomial(len(fit_games),np.full(len(fit_games),1/len(fit_games)))
        weights=dict(zip(eval_games,rng.multinomial(len(eval_games),np.full(len(eval_games),1/len(eval_games)))))
        for role in ['Batter','Defense','Combined']:
            sub=frozen if role=='Combined' else frozen[frozen.role.eq(role)]
            for row in draws[draws.replication.eq(rep)&draws.role.eq(role)&draws['mode'].eq('evaluation_only')].itertuples():
                lo,hi=row.comparison.split('_to_');delta=loss(sub.attempt,sub[lo])-loss(sub.attempt,sub[hi])
                assert np.isclose(np.average(delta,weights=sub.game_pk.map(weights)),row.logloss_gain,atol=1e-13)
    for row in read('pilot_bootstrap_summary').itertuples():
        sub=draws[draws.role.eq(row.role)&draws.comparison.eq(row.comparison)&draws['mode'].eq(row.mode)].logloss_gain
        assert np.allclose([sub.mean(),sub.std(),sub.quantile(.025),sub.quantile(.975)],[row.mean,row.sd,row.low,row.high],atol=1e-13)

    matches=read('observed_matched_pairs');assert len(matches)==6
    assert matches.maximum_standardized_conventional_difference.le(.5).all()
    assert matches.signed_distance_difference.le(.25).all() and matches.tangent_difference.le(.15).all()
    assert matches.high_y.sum()+matches.low_y.sum()==0
    used=list(zip(matches.high_game,matches.high_at_bat,matches.high_pitch))+list(zip(matches.low_game,matches.low_at_bat,matches.low_pitch))
    assert len(set(used))==len(used) and set(matches.high_game)|set(matches.low_game)<=allowed
    observed=read('observed_support_summary')
    assert observed.inferential_effect_estimate.str.startswith('withheld').all()

    with (OUT/'frozen_training_models.pkl').open('rb') as stream:packets=pickle.load(stream)
    locked=read('final_training_selections');params=json.loads((OUT/'frozen_model_parameters.json').read_text())
    for row in locked.itertuples():
        p=packets[row.role];raw=data[data.role.eq(row.role)];cells=retained(raw);train=raw[raw.support_cell.isin(cells)]
        assert len(train)==row.training_n and int(train.attempt.sum())==row.training_events
        assert hashlib.sha256(train[KEY].to_csv(index=False).encode()).hexdigest()==row.training_key_hash
        chosen=selection(final_candidates[final_candidates.context.eq(f'final_training_{row.role}')],'B')
        assert (chosen.family,chosen.alpha,chosen.multiplier)==(row.B_family,row.B_alpha,row.B_multiplier)
        b=p['B'];assert np.array_equal(b.x_train,b.c_train[:,:-1])
        assert np.array_equal(p['models']['B_selected'].penalty,p['models']['C_direction'].penalty[:-1])
        assert set(b.names).isdisjoint({'is_overturned','final_call','attempt','post_bat_score'})
        assert np.allclose(params[row.role]['coefficients_B'],p['models']['B_selected'].beta)
        assert np.allclose(params[row.role]['coefficients_C'],p['models']['C_direction'].beta)
    protocol=json.loads((OUT/'frozen_final_protocol.json').read_text())
    assert protocol['practical_threshold_nats_per_opportunity']==.001
    for path,expected in protocol['artifacts'].items():assert sha(OUT/path)==expected
    assert 'NOT executed' in protocol['status']
    for path in OUT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not target.startswith(('http:','https:','#')) and target!='verification.json':
                assert (path.parent/target.split('#')[0]).exists(),(path,target)
    png=list((OUT/'figures').glob('*.png'));assert len(png)==4
    for path in png:assert path.stat().st_size>20000 and path.with_suffix('.svg').stat().st_size>10000
    record=dict(status='passed',training_games_only=True,reserved_records_accessed=False,
        exploration_records_accessed=False,database_opened_by_verifier=False,source_and_previous_files_unchanged=True,
        outer_cv_fits=20,inner_candidates_per_fit=54,primary_oof_prediction_rows=len(pred),
        bootstrap_refits=100,independent_pilot_evaluation_bootstraps_checked=100,
        final_model_penalties_and_keys_verified=True,matched_pairs=6,matched_events=0,
        frozen_protocol_verified=True,final_evaluation_executed=False,figures_checked=4,
        report_sha256=sha(ROOT/'analysis/report_trajectory_development_v3.py'),verifier_sha256=sha(Path(__file__)))
    write=OUT/'verification.json';write.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
