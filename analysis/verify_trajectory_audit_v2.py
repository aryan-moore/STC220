"""Independent saved-result reconciliation; no database connection or reserved rows."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/trajectory_audit_v2'
KEY=['game_pk','at_bat_number','pitch_number']


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):return pd.read_csv(OUT/(name+'.csv'))


def main():
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    allowed=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
    training=set(split.loc[split.split.eq('training'),'game_pk'])
    exploration=set(split.loc[split.split.eq('exploration'),'game_pk'])
    assert (len(training),len(exploration),len(reserved))==(603,1339,483)
    assert allowed.isdisjoint(reserved) and training.isdisjoint(exploration)
    assert set(read('queried_games').game_pk)==allowed
    protected=json.loads((OUT/'original_file_hashes.json').read_text())
    for name,sha in protected.items():assert digest(ROOT/name)==sha,name
    manifest=json.loads((OUT/'run_manifest.json').read_text())
    assert manifest['split_sha256']==digest(ROOT/'results/exploratory_directions/game_split.csv')
    for name,sha in manifest['code_hashes'].items():assert digest(ROOT/name)==sha,name
    st=(ROOT/'Data/MLB.sqlite').stat()
    assert (st.st_size,st.st_mtime_ns)==(manifest['source_size'],manifest['source_mtime_ns'])
    ledger=json.loads((OUT/'query_ledger.json').read_text())
    assert {r['table'] for r in ledger}=={'pitches','abs_challenges','abs_games'}
    for r in ledger:
        assert r['parameter_count']==1942 and r['reserved_records']==0
        assert "year=2026 AND game_type='R' AND game_pk IN (" in r['query_template']
    checks=json.loads((OUT/'implementation_checks.json').read_text())
    assert checks['source_unchanged'] and checks['original_files_unchanged'] and checks['original_models_reproduced']
    assert checks['prefix_invariance_passed'] and not checks['reserved_records_accessed']
    assert checks['inventory_issues']==checks['duplicate_keys']==checks['unmatched_challenges']==0
    assert read('raw_sample_flow').rows.sum()==checks['whitelisted_raw_events']
    assert read('raw_sample_flow').attempts.sum()==checks['whitelisted_challenges']
    assert len(read('missing_trajectory_opportunities'))==checks['missing_eligible_motion']==152

    pred=pd.read_csv(OUT/'exploration_predictions.csv.gz')
    assert set(pred.game_pk)<=exploration and set(pred.game_pk).isdisjoint(reserved)
    assert not pred.duplicated(KEY).any() and len(pred)==15513 and pred.attempt.sum()==1905
    perf=read('model_performance');pairs=read('paired_predictive_differences')
    sample=read('model_samples')
    for _,sub in sample.groupby(['scenario','role','split']):
        assert sub.keys_sha256.nunique()==1
        for col in ['opportunities','attempts','games']:
            assert sub[col].nunique()==1
    for r in perf.itertuples():
        sub=sample[sample.scenario.eq(r.scenario)&sample.role.eq(r.role)&sample.model.eq(r.model)]
        tr=sub[sub.split.eq('training')].iloc[0];te=sub[sub.split.eq('exploration')].iloc[0]
        assert (tr.opportunities,tr.attempts,tr.games)==(r.train_opportunities,r.train_events,r.train_games)
        assert (te.opportunities,te.attempts,te.games)==(r.opportunities,r.events,r.games)
    # Reconcile every scenario's role-specific paired mean against its own model
    # metrics, so no reporting variant can silently compare different samples.
    for r in pairs[pairs.role.ne('Combined')].itertuples():
        lo,hi=r.comparison.split('_to_')
        sub=perf[perf.scenario.eq(r.scenario)&perf.role.eq(r.role)].set_index('model')
        assert np.isclose(sub.loc[lo,'logloss']-sub.loc[hi,'logloss'],r.logloss_gain,atol=1e-13)
        assert np.isclose(sub.loc[lo,'brier']-sub.loc[hi,'brier'],r.brier_gain,atol=1e-13)
    # All primary predictions/scores, discrimination and paired clustered CIs
    # recomputed without calling the implementation's metrics functions.
    for role in ['Batter','Defense','Combined']:
        sub=pred if role=='Combined' else pred[pred.role.eq(role)]
        y=sub.attempt.to_numpy();loss={};brier={}
        for model in ['A','B','C','A_plus_original_direction','C_location_centered']:
            p=sub[model].to_numpy()
            assert np.isfinite(p).all() and ((p>0)&(p<1)).all()
            loss[model]=-y*np.log(p)-(1-y)*np.log(1-p)
            brier[model]=(y-p)**2
            if role!='Combined':
                row=perf[perf.scenario.eq('primary')&perf.role.eq(role)&perf.model.eq(model)].iloc[0]
                assert np.isclose(loss[model].mean(),row.logloss,atol=1e-13)
                assert np.isclose(brier[model].mean(),row.brier,atol=1e-13)
                n1=y.sum();n0=len(y)-n1
                auc=(rankdata(p)[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
                assert np.isclose(auc,row.roc_auc,atol=1e-13)
                order=np.argsort(-p,kind='stable');ys=y[order];ps=p[order]
                end=np.r_[np.flatnonzero(np.diff(ps)),len(ps)-1]
                tp=np.cumsum(ys)[end];n=end+1
                ap=np.sum(np.diff(np.r_[0,tp])*tp/n)/n1
                assert np.isclose(ap,row.average_precision,atol=1e-13)
        for lo,hi in [('A','B'),('B','C'),('A','A_plus_original_direction'),('B','C_location_centered')]:
            row=pairs[pairs.scenario.eq('primary')&pairs.role.eq(role)&pairs.comparison.eq(lo+'_to_'+hi)].iloc[0]
            frame=pd.DataFrame({'game':sub.game_pk.to_numpy(),'n':1,
                'logloss':loss[lo]-loss[hi],'brier':brier[lo]-brier[hi]}).groupby('game').sum()
            assert (len(sub),len(frame),int(y.sum()))==(row.pitches,row.games,row.attempts)
            rng=np.random.default_rng(2202026)
            weights=rng.multinomial(len(frame),np.full(len(frame),1/len(frame)),size=2000)
            for metric in ['logloss','brier']:
                estimate=frame[metric].sum()/len(sub)
                influences=(frame[metric]-estimate*frame.n)/len(sub)
                se=np.sqrt(len(frame)/(len(frame)-1)*np.square(influences).sum())
                boot=(weights@frame[metric].to_numpy())/(weights@frame.n.to_numpy())
                ci=np.quantile(boot,[.025,.975])
                assert np.isclose(estimate,row[metric+'_gain'],atol=1e-13)
                assert np.isclose(se,row[metric+'_gain_se'],atol=1e-13)
                assert np.allclose(ci,[row[metric+'_gain_ci_low'],row[metric+'_gain_ci_high']],atol=1e-13)
    legacy=pd.read_csv(ROOT/'results/trajectory_research/primary_exploration_predictions.csv.gz')
    joined=pred.merge(legacy,on=KEY,suffixes=('','_original'),validate='one_to_one')
    assert len(joined)==len(pred)
    assert np.max(np.abs(joined.A-joined.baseline_prediction))<2e-8
    assert np.max(np.abs(joined.A_plus_original_direction-joined.trajectory_prediction))<2e-8
    # Effect arithmetic and reproduction of BOTH prespecified comparisons.
    effects=read('adjusted_effects')
    for name in ['adjusted_effects','reversal_decomposition','conditional_residual_quartile_diagnostic','near_far_contrast_differences']:
        e=read(name)
        assert np.isfinite(e[['estimate','se','ci_low','ci_high']]).all().all()
        assert np.allclose(e.ci_low,e.estimate-1.96*e.se,atol=1e-12)
        assert np.allclose(e.ci_high,e.estimate+1.96*e.se,atol=1e-12)
    orig=pd.read_csv(ROOT/'results/trajectory_research/marginal_effects.csv')
    for scenario,variant in [('primary','Primary_type_speed'),('exclude_half_inch','Exclude_uncertain_half_inch')]:
        for role in ['Batter','Defense']:
            a=orig[orig.variant.eq(variant)&orig.role.eq(role)].iloc[0]
            if scenario=='primary':b=effects[effects.scenario.eq(scenario)&effects.role.eq(role)&effects.model.eq('A_plus_original_direction')].iloc[0]
            else:b=read('reversal_decomposition').loc[lambda t:t.role.eq(role)&t.model.eq('A_plus_original_direction')&t.stage.eq('07_far_refit_own_target_far_quartiles')].iloc[0]
            assert np.allclose(a[['estimate','se']].to_numpy(dtype=float),b[['estimate','se']].to_numpy(dtype=float),atol=1e-10)
    config_files=list((OUT/'model_configurations').glob('*.json'))
    assert len(config_files)==len(perf)
    for path in config_files:
        cfg=json.loads(path.read_text())
        assert len(cfg['names'])==len(cfg['coefficients'])
        assert cfg['lambda_ridge']==10 and np.isfinite(cfg['coefficients']).all()
    diagnostics=read('fit_diagnostics');assert diagnostics.status.eq('converged').all()
    assert read('all_original_sensitivity_effects').shape[0]==orig.shape[0]
    # Links and images are deliverables, not just incidental output existence.
    for path in OUT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not target.startswith(('http:','https:','#')):
                if target=='verification.json':continue  # Written only after all checks pass.
                assert (path.parent/target.split('#')[0]).exists(),(path,target)
    images=list((OUT/'figures').glob('*.png'))
    assert len(images)==4
    for path in images:
        assert path.stat().st_size>20000 and path.with_suffix('.svg').stat().st_size>10000
    record=dict(status='passed',reserved_records_accessed=False,database_opened_by_verifier=False,
        primary_predictions_checked=len(pred),model_configurations_checked=len(config_files),
        original_predictions_reproduced=True,original_half_inch_effects_reproduced=True,
        all_models_use_identical_paired_keys=True,original_files_unchanged=True,source_unchanged=True,
        primary_cluster_bootstrap_independently_reproduced=True,figures_checked=4,
        code_hashes={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),ROOT/'analysis/report_trajectory_audit_v2.py',ROOT/'analysis/test_trajectory_audit_v2.py']})
    (OUT/'verification.json').write_text(json.dumps(record,indent=2)+'\n')
    assert (OUT/'verification.json').exists()
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
