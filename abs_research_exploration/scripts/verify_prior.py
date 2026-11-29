"""Independent arithmetic/provenance audit of saved nonreserved artifacts.

Never opens SQLite or downloads data. Does not invoke the analysis estimators.
Context is reused only to reconstruct the frozen design matrix; the selected
branch coefficient and cluster variance are recomputed with independent SVD.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"analysis"))
NEW=Path(__file__).resolve().parents[1]/"results"
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
from abs_candidates_methods import Context
from prepare_abs_candidates import ROOT,OUT,sha,original_hashes,write_json


def main():
    checks=[]
    def record(label):checks.append(label)
    def read(n):return pd.read_csv(OUT/(n+'.csv'))
    def close(a,b):assert np.allclose(a,b,rtol=2e-7,atol=1e-10,equal_nan=True),(a,b)
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    permitted=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(permitted)==1942 and len(reserved)==483 and not permitted&reserved
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    manifest=json.loads((OUT/'data_manifest.json').read_text());stat=(ROOT/'Data/MLB.sqlite').stat()
    assert (stat.st_size,stat.st_mtime_ns)==(manifest['source_size'],manifest['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==manifest['split_sha256']
    assert sha(OUT/'mlb_opportunities.pkl.gz')==manifest['model_data_sha256']
    record('Earlier protected file hashes, source DB size/mtime, unchanged split and saved sample SHA256 match.')
    ledger=json.loads((OUT/'query_ledger.json').read_text())
    assert {v['table'] for v in ledger}=={'pitches','abs_games','abs_challenges'}
    for q in ledger:
        assert set(q['permitted_ids'])==permitted and q['reserved_rows']==0
        assert "year=2026 AND game_type='R' AND game_pk IN (" in q['sql']
        assert q['sql'].count('?')==1942
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz')
    assert set(f.game_pk)==permitted and not set(f.game_pk)&reserved
    assert not f.duplicated(['game_pk','at_bat_number','pitch_number']).any()
    assert (len(f),int(f.attempt.sum()),int(f.success.sum()))==(273270,8246,4462)
    assert f.own_inventory.ge(1).all() and f.inning.between(1,9).all()
    assert f.description.isin(['ball','blocked_ball','called_strike']).all()
    assert (f.success<=f.attempt).all()
    assert f.geometry_missing.sum()==115 and f.catcher_mismatch.sum()==2
    matched=f[['game_pk','split']].drop_duplicates().merge(split,on='game_pk',suffixes=('_saved','_original'))
    assert matched.split_saved.eq(matched.split_original).all()
    record('All query ledgers explicitly whitelist only1942 IDs; saved rows, split labels and opportunity totals reconcile with no reserved IDs.')

    downloads=json.loads((OUT/'sources/download_manifest.json').read_text());decoder=json.JSONDecoder()
    for name,d in downloads.items():
        assert d['status']==200 and sha(OUT/'sources'/name)==d['sha256']
        assert d['kind']=='metadata' or d['requested_season']==2025
    for role in ['batter','catcher','pitcher']:
        text=(OUT/'sources'/f'aaa2025_{role}.html').read_text()
        params=decoder.raw_decode(text.split('const serverParams = ',1)[1])[0]
        assert params['season']==['2025'] and params['level']=='aaa' and params['gameType']==['R']
        rows=pd.DataFrame(decoder.raw_decode(text.split('const absData = ',1)[1])[0])
        assert rows.year.eq(2025).all() and rows.level.eq('AAA').all() and rows.id.is_unique
        assert rows.n_fails.eq(rows.n_challenges-rows.n_overturns).all()
    aa=read('aaa2025_players');assert (aa.n_challenges.sum(),aa.n_overturns.sum())==(9302,4612)
    record('Public input checksums and official2025 AAA parameters/count identities reconcile; no imported2026 MLB data source.')
    overlap=read('H1_overlap_counts');cohort=read('H1_matched_players')
    for row in overlap.itertuples():
        s=cohort[cohort.role.eq(row.role)&cohort.n_challenges.ge(row.min_challenges_each)&cohort.mlb_challenges.ge(row.min_challenges_each)]
        assert len(s)==row.players and s.player_id.is_unique
        for col in ['aaa_opportunities','mlb_opportunities','aaa_challenges','mlb_challenges','aaa_overturns','mlb_overturns']:
            src={'aaa_opportunities':'n_total_sample','aaa_challenges':'n_challenges','aaa_overturns':'n_overturns'}.get(col,col)
            assert int(s[src].sum())==getattr(row,col)
    for row in read('H1_correlations').itertuples():
        s=cohort[cohort.role.eq(row.role)&cohort.n_challenges.ge(row.min_challenges_each)&cohort.mlb_challenges.ge(row.min_challenges_each)]
        close(s['aaa_'+row.measure+'_raw'].corr(s['mlb_'+row.measure+'_raw']),row.pearson)
    record('Stable-ID overlap, all challenge thresholds and raw cross-league correlations recompute from saved player records.')

    for tab,dim in [('raw_monthly','month'),('raw_inning','inning')]:
        for row in read(tab).itertuples():
            s=f[f.split.eq(row.split)&f.role.eq(row.role)&f[dim].eq(getattr(row,dim))]
            assert (len(s),s.attempt.sum(),s.success.sum())==(row.opportunities,row.challenges,row.overturns)
            close(row.attempt_rate,s.attempt.mean());close(row.overturn_rate,s.success.sum()/s.attempt.sum())
    for row in read('selected_branch_opportunity_rates').itertuples():
        sign=1 if row.geometric_call=='estimated_wrong' else -1
        phase=f.inning.le(3) if row.period=='early' else f.inning.ge(7)
        s=f[f.split.eq('exploration')&f.role.eq(row.role)&phase&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)]
        assert (len(s),s.attempt.sum())==(row.denominator,row.events)
        close(row.rate,s.attempt.mean())
    record('Monthly, inning and selected-opportunity counts/rates independently match saved sample.')

    # Predictive arithmetic and two-way fixed-fit uncertainty, independently.
    for base,metrics,dimensions,outcome in [('H1_exploration_predictions','H1_predictive_comparisons',['role','measure'],'y'),
            ('H4_late_exploration_predictions','H4_predictive_comparisons',['role','comparison'],'success')]:
        pred=pd.read_csv(OUT/(base+'.csv.gz'));assert set(pred.game_pk)<=set(split.loc[split.split.eq('exploration'),'game_pk'])
        if base.startswith('H4'):
            keys=pred[['game_pk','at_bat_number','pitch_number']].drop_duplicates()
            assert keys.merge(f,on=['game_pk','at_bat_number','pitch_number'],validate='one_to_one').half.eq('late').all()
        assert pred[['baseline','augmented']].ge(0).all().all() and pred[['baseline','augmented']].le(1).all().all()
        for row in read(metrics).itertuples():
            mask=np.ones(len(pred),dtype=bool)
            for d in dimensions:mask&=pred[d].eq(getattr(row,d))
            s=pred[mask];y=s[outcome].to_numpy();p0=s.baseline.to_numpy();p1=s.augmented.to_numpy()
            def loss(p):
                p=np.clip(p,1e-9,1-1e-9);return -y*np.log(p)-(1-y)*np.log1p(-p)
            delta=loss(p0)-loss(p1)
            assert len(s)==row.n and s.game_pk.nunique()==row.games and y.sum()==row.events
            close(delta.mean(),row.gain);close(loss(p0).mean(),row.baseline_logloss);close(loss(p1).mean(),row.augmented_logloss)
            close(np.mean((y-p0)**2-(y-p1)**2),row.brier_gain)
            actor='player_id' if 'player_id' in s else 'challenging_player_id'
            z=pd.DataFrame(dict(influence=(delta-delta.mean())/len(s),game=s.game_pk.to_numpy(),actor=s[actor].to_numpy()))
            def meat(groups):
                a=z.groupby(groups).influence.sum();return len(a)/(len(a)-1)*np.square(a).sum()
            se=np.sqrt(max(0,meat('game')+meat('actor')-meat(['game','actor'])))
            close(se,row.two_way_se)
    record('H1 and H4 evaluation membership, log loss/Brier gains and two-way fixed-fit SEs recompute independently.')

    for role in ['Batter','Catcher','Pitcher']:
        actual=f[f.attempt.eq(1)&f.person_role.eq(role)]
        counts=read('H4_player_rankings');s=counts[counts.role.eq(role)]
        assert s.challenges.sum()==len(actual) and s.overturns.sum()==actual.success.sum()
        assert s[s.challenges.eq(0)].raw_rank.isna().all() and s[s.challenges.eq(0)].EB_rank.isna().all()
        h=read('H4_halves_'+role.lower())
        assert h.challenges_early.sum()+h.challenges_late.sum()==len(actual)
        for row in read('H4_repeatability_correlations').query("role == @role and variant == 'raw'").itertuples():
            keep=h.challenges_early.ge(row.min_challenges_each)&h.challenges_late.ge(row.min_challenges_each)
            assert int(keep.sum())==row.players
            r=h.loc[keep,'early_raw'].corr(h.loc[keep,'late_raw']) if row.players>1 else np.nan
            close(r,row.pearson)
        prior=read('H4_EB_priors').query("role == @role and period == 'all_training'").iloc[0]
        close(s.EB_mean,(s.overturns+prior.alpha)/(s.challenges+prior.kappa))
        close(s.EB_reliability,s.challenges/(s.challenges+prior.kappa))
    for n in ['H4_EB_priors','H4_game_resampled_heterogeneity','H4_heterogeneity_validation_draws']:
        assert read(n).optimization_success.all()
    record('Actual initiating IDs, half counts/correlations, unranked zero-attempt players, EB means/reliability and refit convergence verified.')

    # Independent SVD on the full (possibly redundant) within-player matrix.
    # Does not use the analysis coefficient solver or cluster meat function.
    for row in read('selected_branch_opportunity_associations').itertuples():
        sign=1 if row.geometric_call=='estimated_wrong' else -1
        src=f[f.role.eq(row.role)&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)]
        tr=src[src.split.eq('training')];te=src[src.split.eq('exploration')&(src.inning.le(3)|src.inning.ge(7))].copy().reset_index(drop=True)
        context=Context(tr,geometry=True,phase=False,month=True)
        x=np.column_stack([te.inning.ge(7).astype(float),context.transform(te)])
        x-=pd.DataFrame(x).groupby(te.actor_id.to_numpy()).transform('mean').to_numpy()
        y=te.attempt.to_numpy(dtype=float)-te.groupby('actor_id').attempt.transform('mean').to_numpy()
        u,s,vh=np.linalg.svd(x,full_matrices=False);good=s>1e-7;rank=int(good.sum())
        inv=(vh[good].T/s[good])@u[:,good].T
        coef=inv@y;resid=y-x@coef;close(coef[0],row.estimate)
        scores=pd.DataFrame(dict(z=inv[0]*resid,game=te.game_pk.to_numpy(),actor=te.actor_id.to_numpy()))
        def variance(groups):
            a=scores.groupby(groups).z.sum();return len(a)/(len(a)-1)*np.square(a).sum()
        correction=(len(te)-1)/(len(te)-rank-te.actor_id.nunique())
        se=np.sqrt(correction*(variance('game')+variance('actor')-variance(['game','actor'])))
        close(se,row.se)
    record('All four selected-branch FE coefficients and two-way SEs reproduced by independent full-design SVD.')

    bounded=pd.read_csv(OUT/'H3_bounded_exploration_predictions.csv.gz')
    assert len(bounded)==5708 and bounded.bounded_prediction.between(0,1).all()
    assert set(bounded.game_pk)<=set(split.loc[split.split.eq('exploration'),'game_pk'])
    for name in ['time_adjusted_associations','selected_branch_opportunity_associations','selected_branch_bounded_associations','H3_bounded_standardized_contrasts']:
        s=read(name);close(s.ci_low,s.estimate-1.96*s.se);close(s.ci_high,s.estimate+1.96*s.se)
    record('Bounded predictions use only exploration challenges and lie in0–1; adjusted interval arithmetic checks.')
    for name in ['feasibility_report.md','preliminary_results.md','literature_review.md','project_comparison.md','recommended_project.md','README.md','data_source_manifest.md']:
        path=OUT/name;assert path.exists()
        for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not link.startswith(('http','https')):assert (path.parent/link).exists(),link
    pngs=list((OUT/'figures').glob('*.png'));assert len(pngs)==6
    for path in pngs:assert path.with_suffix('.svg').exists() and path.with_suffix('.txt').exists()
    reporting=json.loads((OUT/'report_manifest.json').read_text())
    for name,checksum in reporting['source_code_hashes'].items():assert sha(ROOT/name)==checksum
    for name,checksum in reporting['design_hashes'].items():assert sha(OUT/name)==checksum
    for name,checksum in reporting['reports'].items():assert sha(OUT/name)==checksum
    record('All required reports, local links, six PNG/SVG figures and captions exist.')
    write_json(NEW/'prior_verification_results.json',dict(status='passed',checks=checks,reserved_records_accessed=False,final_evaluation_executed=False,
        original_files_unchanged=True,verifier_code_sha256=sha(Path(__file__)),
        limits='Metadata/hash checks and saved queries document provenance; this verifier does not open SQLite, independently recover raw calls, validate all historical ABS rules, establish complete AAA season coverage, or turn exploratory fits into confirmation.'))
    (NEW/'prior_verification_report.md').write_text('# Verification results\n\nAll saved-artifact checks passed.\n\n'+'\n'.join('- '+s for s in checks)+'\n\nThis rerun checks saved earlier results; it does not rerun the earlier test suite or visual review. The verifier does not open SQLite or access reserved records. Source DB size/mtime and earlier protected hashes match, but the multi-gigabyte database was not rehashed end-to-end. These checks validate arithmetic, membership and reproducibility safeguards; they do not establish causal identification, complete AAA coverage, or precise latent player ability. No final evaluation was run.\n')
    print(f'PASS: {len(checks)} audit groups; no database access by verifier.',flush=True)


if __name__=='__main__':main()
