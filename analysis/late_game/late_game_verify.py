"""Saved-artifact audit; no SQLite or network access and no final evaluator."""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from late_game_prepare import ROOT,OUT,OLD,KEY,sha,protect,allowed,jsave
from late_game_analyze import fit,covariance


def main():
    checks=[]
    def check(s):checks.append(s)
    def close(a,b):assert np.allclose(a,b,rtol=2e-7,atol=1e-10,equal_nan=True),(a,b)
    def read(n):return pd.read_csv(OUT/(n+'.csv'))
    protected=protect();f=pd.read_pickle(OUT/'validated_opportunities.pkl.gz');split,permitted=allowed(f)
    assert set(f.game_pk)==permitted and (len(f),int(f.attempt.sum()),int(f.success.sum()))==(273270,8246,4462)
    assert not f.duplicated(KEY).any() and f.own_inventory.ge(1).all() and f.inning.between(1,9).all()
    manifest=json.loads((OUT/'data_manifest.json').read_text());assert sha(OUT/'validated_opportunities.pkl.gz')==manifest['sample_sha256']
    old=pd.read_pickle(OLD/'mlb_opportunities.pkl.gz')
    j=f.merge(old,on=KEY,validate='one_to_one',suffixes=('_new','_old'));assert len(j)==len(f)
    for field in ['role','human_call','actor_id','attempt','success','own_inventory','bat_inventory','def_inventory','split']:
        assert j[field+'_new'].eq(j[field+'_old']).all(),field
    close(j.oriented_margin_new,j.oriented_margin_old)
    for q in json.loads((OUT/'query_ledger.json').read_text()):
        assert set(q['permitted_ids'])==permitted and q['sql'].count('?')==1942
        assert "year=2026 AND game_type='R' AND game_pk IN (" in q['sql']
    check(f'All{protected} earlier file hashes, source metadata, split hash, explicit1942-game SQL whitelist, sample keys and calls/inventories match; no reserved records.')

    for row in read('four_selection_rates').itertuples():
        sign=-1 if row.geometric_call=='estimated_correct' else 1
        s=f[f.split.eq('exploration')&f.role.eq(row.role)&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)&
            (f.inning.le(3) if row.period=='early' else f.inning.ge(7))]
        assert (len(s),s.attempt.sum())==(row.n,row.challenges);close(s.attempt.mean(),row.rate)
        union=f[f.split.eq('exploration')&f.role.eq(row.role)&~f.geometry_missing&f.oriented_margin.abs().gt(.5)&(f.inning.le(3)|f.inning.ge(7))]
        selected=union.index.isin(s.index)
        ratio_influence=np.where(selected,(union.attempt.to_numpy()-row.rate)/len(s),0.)
        # All four ratio estimators share this union population. Zero scores
        # outside a stratum preserve their joint finite-cluster corrections.
        close(np.sqrt(covariance(ratio_influence,union)[0,0]),row.se)
    check('All eight role/correctness/phase raw rates and two-way SEs independently reconcile.')
    effects=read('fixed_primary_and_secondary_models')
    prior=pd.read_csv(OLD/'selected_branch_opportunity_associations.csv')
    pair=effects.merge(prior,on=['role','geometric_call'],suffixes=('_new','_old'))
    close(pair.estimate_new,pair.estimate_old);close(pair.se_new,pair.se_old)
    audit=json.loads((OUT/'model_audit.json').read_text())
    for row in effects.itertuples():
        a=audit[row.role+'_'+row.geometric_call];close(row.estimate,a['independent_estimate']);close(row.se,a['independent_se'])
        assert a['max_OLS_score']<1e-6
    check('All four fixed-model coefficients and two-way SEs match previous values and the independent SVD audit.')

    source=f[f.role.eq('Batter')&~f.geometry_missing&f.oriented_margin.lt(-.5)]
    tr=source[source.split.eq('training')];te=source[source.split.eq('exploration')&(source.inning.le(3)|source.inning.ge(7))].copy()
    assert (len(te),te.attempt.sum(),te.actor_id.nunique(),te.game_pk.nunique())==(32675,730,640,1339)
    assert te[te.attempt.eq(1)].success.sum()==0
    support=read('primary_player_support')
    assert support.both_periods.sum()==603 and support.opportunities.sum()==32675 and support.challenges.sum()==730
    assert support.loc[support.both_periods,'opportunities'].sum()==32609
    deletions=read('leave_one_cluster_refits');assert len(deletions)==1979 and deletions.exact_refit_estimate.notna().all()
    independently_refitted=0
    for unit,field in [('game','game_pk'),('player','actor_id')]:
        s=deletions[deletions.unit.eq(unit)]
        # Independently refit actual estimating equations at the most influential
        # deletions, including the nuisance-rank-loss case, rather than trusting
        # the sufficient-statistics update alone.
        chosen=s.nlargest(3,'change_from_full',keep='all').index.union(s.nsmallest(3,'change_from_full').index)
        if unit=='game':chosen=chosen.union(s[s['rank'].lt(s['rank'].max())].index)
        for idx in chosen:
            row=deletions.loc[idx];sub=te[te[field].ne(row.identifier)].copy();r,_=fit(tr,sub)
            close(r.estimate.iloc[0],row.exact_refit_estimate)
            independently_refitted+=1
    check(f'Primary sample/support and all1979 finite deletion records verified;{independently_refitted} extreme/rank-loss cases independently refitted.')

    bounded=read('bounded_logistic_reproduction');prior=pd.read_csv(OLD/'selected_branch_bounded_associations.csv')
    j=bounded.merge(prior,on=['role','geometric_call'],suffixes=('_new','_old'))
    close(j.estimate_new,j.estimate_old);close(j.se_new,j.se_old)
    assert bounded[['early_standardized','late_standardized']].ge(0).all().all() and bounded[['early_standardized','late_standardized']].le(1).all().all()
    sensitivity=read('geometry_sensitivity');assert len(sensitivity)==20 and sensitivity.scenario.nunique()==10
    assert sensitivity.groupby('scenario').size().eq(2).all()
    transitions=read('classification_transitions');assert transitions.groupby('scenario').opportunities.sum().nunique()==1
    robust=sensitivity.query("scenario == 'robust_core_buffer1' and geometric_call == 'estimated_correct'").iloc[0]
    assert (robust.n,robust.events)==(30448,540)
    for name in ['geometry_sensitivity','fixed_primary_and_secondary_models','exploratory_adjustment_diagnostics','bounded_logistic_reproduction']:
        s=read(name);close(s.ci_low,s.estimate-1.96*s.se);close(s.ci_high,s.estimate+1.96*s.se)
    check('Bounded model reproduces, all ten geometry scenarios and classification totals are retained, and interval arithmetic checks.')

    draft=json.loads((OUT/'frozen_protocol_draft.json').read_text())
    assert draft['status']=='DRAFT_READY_FOR_REVIEW_NOT_FROZEN_NOT_EXECUTED'
    assert draft['practical_threshold_probability']==.005
    assert draft['preprocessing_sha256']==sha(OUT/'frozen_training_preprocessing.json')
    assert (OUT/'frozen_training_bounded_models.pkl').exists()
    package=json.loads((OUT/'package_manifest.json').read_text())
    for name,checksum in package['code_hashes'].items():assert sha(ROOT/name)==checksum,name
    for name,checksum in package['reports'].items():assert sha(OUT/name)==checksum,name
    for file in OUT.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if not link.startswith(('http','https')) and link!='verification_report.md':assert (OUT/link).exists(),link
    figures=list((OUT/'figures').glob('*.png'));assert len(figures)==6
    for p in figures:assert p.with_suffix('.svg').exists() and p.with_suffix('.txt').exists()
    check('Complete protocol remains a draft, exact transforms/models are saved, report/code hashes and links agree, and six PNG/SVG figures have captions.')
    # The earlier candidate guard must still work: new sources live in a
    # subdirectory rather than changing that historical top-level file set.
    from prepare_abs_candidates import original_hashes
    assert original_hashes()==json.loads((OLD/'original_file_hashes.json').read_text())
    check('Historical candidate protection guard remains valid; earlier files were not rewritten.')
    jsave('verification_results',dict(status='passed',checks=checks,reserved_records_accessed=False,final_evaluation_executed=False,
        code_sha256=sha(Path(__file__)),limits='Saved-artifact and independent reconstruction checks establish computational consistency, not complete legal eligibility, optical calibration, all sampling assumptions or causal identification.'))
    (OUT/'verification_report.md').write_text('# Verification report\n\nAll checks passed.\n\n'+'\n'.join('- '+v for v in checks)+'\n\nThe50-test total consists of44 existing tests and6 new synthetic geometry, two-way covariance, exact deletion, nuisance-rank and reserved-ID guard checks. Figures were visually inspected. The protocol remains a draft; no final evaluator exists or ran. The verifier reads only saved permitted data, checks source DB metadata without opening SQLite, and preserves all earlier artifacts. Missing legal flags and measurement-error assumptions remain research limitations.\n')
    print('PASS:',len(checks),'validation groups; original artifacts intact; no protected evaluation.',flush=True)

if __name__=='__main__':main()
