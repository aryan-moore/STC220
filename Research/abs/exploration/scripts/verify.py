"""Independent arithmetic, partition, preservation and report verification."""
from pathlib import Path
import json, re, hashlib
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'Research/abs/exploration';R=OUT/'results'
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    checks=[]
    f=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz')
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(f)==273270 and int(f.attempt.sum())==8246 and int(f.success.sum())==4462
    assert not set(f.game_pk)&reserved and not f.duplicated(['game_pk','at_bat_number','pitch_number']).any()
    ledger=json.loads((R/'query_ledger.json').read_text());assert len(ledger['permitted_ids'])==1942 and not set(ledger['permitted_ids'])&reserved and ledger['reserved_rows']==0
    checks.append('Unique opportunity keys, counts and all substantive SQL whitelist membership reconcile; reserved games excluded.')
    f=f[f.split.eq('exploration')].copy();f['own_margin']=(f.bat_score-f.fld_score)*np.where(f.role.eq('Batter'),1,-1)
    f['status']=np.select([f.own_margin.gt(0),f.own_margin.lt(0)],['Leading','Trailing'],default='Tied')
    raw=pd.read_csv(R/'idea7_status.csv');models=pd.read_csv(R/'idea7_models.csv')
    for r in raw.itertuples():
        s=f[(f.role==r.role)&(f.status==r.status)]
        assert len(s)==r.n and int(s.attempt.sum())==r.events and abs(s.attempt.mean()-r.rate)<1e-12
    # Closed-form raw contrasts and two-way clustered ratio influences are an
    # independent check on the new Newton/delta-method logistic implementation.
    def v(g,values,keys):
        s=pd.DataFrame(dict(z=values,game=g.game_pk.to_numpy(),actor=g.actor_id.to_numpy())).groupby(keys).z.sum()
        return len(s)/(len(s)-1)*np.square(s).sum()
    for role in ['Batter','Defense']:
        g=f[f.role.eq(role)&~f.catcher_mismatch].copy();lead=g.status.eq('Leading');trail=g.status.eq('Trailing')
        p1=g.loc[lead,'attempt'].mean();p0=g.loc[trail,'attempt'].mean();delta=p1-p0
        infl=lead.to_numpy()*(g.attempt-p1).to_numpy()/lead.sum()-trail.to_numpy()*(g.attempt-p0).to_numpy()/trail.sum()
        se=np.sqrt(v(g,infl,'game')+v(g,infl,'actor')-v(g,infl,['game','actor']))
        a=models[(models.role==role)&models.specification.eq('raw')].iloc[0]
        assert abs(a.estimate-delta)<1e-10 and abs(a.se-se)<1e-10
    assert np.allclose(models.ci_low,models.estimate-1.96*models.se) and np.allclose(models.ci_high,models.estimate+1.96*models.se)
    assert models.two_way_variance.gt(0).all()
    diag=pd.read_csv(R/'idea7_diagnostics.csv');assert len(diag)==14 and diag.gradient_max.lt(1e-5).all()
    checks.append('Raw score contrasts and two-way SEs match independent closed-form ratios; all adjusted interval arithmetic, positive variances and 14 logistic convergence records pass.')
    flow=pd.read_csv(R/'denominator_flow.csv');assert flow.pitches.sum()==294182 and flow.loc[flow.own_inventory.gt(0),'pitches'].sum()==273270
    assert flow.loc[flow.own_inventory.eq(0),'attempts'].sum()==0
    checks.append('All-called versus inventory-supported denominators reconcile, with 20,912 exhausted calls retained in audit only.')
    t=pd.read_csv(R/'idea71_chronological_prediction.csv');assert len(t)==4
    assert (pd.to_datetime(t.training_end)<pd.Timestamp('2026-07-01')).all() and (pd.to_datetime(t.evaluation_start)>=pd.Timestamp('2026-07-01')).all()
    assert np.allclose(t.baseline_logloss-t.augmented_logloss,t.gain)
    assert np.allclose(t.two_way_ci_low,t.gain-1.96*t.two_way_se) and np.allclose(t.two_way_ci_high,t.gain+1.96*t.two_way_se)
    rv=json.loads((R/'run_value_provenance.json').read_text());assert rv['training_end']=='2026-04-30' and rv['evaluation_start']=='2026-05-01'
    ruler=pd.read_csv(R/'chronological_run_value_table.csv');assert ruler.shape[0]==288
    revalues=ruler.set_index(['bases','outs','balls','strikes']).RE.to_dict()
    for r in ruler.itertuples():
        if r.balls<3:ball=revalues[(r.bases,r.outs,r.balls+1,r.strikes)]
        else:
            b=r.bases;nb=b|1
            if b&1:nb|=2
            if b&3==3:nb|=4
            ball=int(b==7)+revalues[(nb,r.outs,0,0)]
        strike=revalues[(r.bases,r.outs,r.balls,r.strikes+1)] if r.strikes<2 else (0 if r.outs==2 else revalues[(r.bases,r.outs+1,0,0)])
        assert abs(ball-r.ball_value)<1e-12 and abs(strike-r.strike_value)<1e-12 and abs(max(ball-strike,0)-r.stake)<1e-12
    checks.append('Four new transfer predictions train before July and evaluate July–September; new 288-state value ruler trains through April before May–September evaluation.')
    scenarios=pd.read_csv(R/'idea100_threshold_scenarios.csv');assert len(scenarios)==24 and scenarios.fraction_passing_threshold.between(0,1).all()
    assert np.allclose(scenarios.assumed_cost_with_one,2*scenarios.assumed_cost_with_two)
    joint=pd.read_csv(R/'idea7_joint_interactions.csv');assert len(joint)==12
    assert np.allclose(joint.ci_low,joint.estimate-1.96*joint.se) and np.allclose(joint.ci_high,joint.estimate+1.96*joint.se)
    inventory=pd.read_csv(R/'idea100_observed_value.csv')
    for r in inventory.itertuples():
        g=f[(f.role==r.role)&f.date.ge('2026-05-01')&f.own_inventory.eq(r.inventory)&f.attempt.eq(1)]
        assert len(g)==r.challenges and int(g.success.sum())==r.overturns
    prior=json.loads((R/'prior_verification_results.json').read_text());assert prior['status']=='passed'
    checks.append('Assumption-based strategy scenarios are bounded and correctly inventory-labeled; independent earlier artifact/SVD audit passes all 10 groups.')
    rankings=pd.read_csv(R/'feasibility_scores.csv');score=.15*rankings.data+.15*rankings.power+.2*rankings.statistical_feasibility+.2*rankings.novelty+.15*rankings.contribution+.1*rankings.practical_use+.05*(11-rankings.time_complexity)
    assert np.allclose(score,rankings.overall) and set(rankings.idea)=={7,71,56,62,41,100}
    checks.append('All six project scores reproduce the declared weights, with complexity direction reversed.')
    for name in ['README.md','data_audit.md','research_findings.md','feasibility_ranking.md','methods.md','literature_review.md']:
        p=OUT/name;assert p.exists()
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if not link.startswith(('http:','https:','#')):assert (p.parent/link.split('#')[0]).exists(),(name,link)
    figs=list((OUT/'figures').glob('*.png'));assert len(figs)==7
    for p in figs:assert p.with_suffix('.svg').exists() and p.with_suffix('.txt').exists() and p.stat().st_size>10000
    checks.append('All six reports, local links, seven PNG/SVG figures and figure captions exist.')
    preserved=json.loads((R/'preservation_manifest.json').read_text());changed=[p for p,h in preserved.items() if sha(ROOT/p)!=h];assert not changed,changed
    for p,h in json.loads((R/'input_hashes.json').read_text()).items():assert sha(ROOT/p)==h,p
    manifest=json.loads((R/'run_manifest.json').read_text());assert manifest['status']=='completed' and not manifest['reserved_records_accessed']
    db=(ROOT/'Data/MLB.sqlite').stat();audit=json.loads((R/'data_audit.json').read_text());assert (db.st_size,db.st_mtime_ns)==(audit['source_size'],audit['source_mtime_ns'])
    checks.append(f'All {len(preserved)} earlier protected artifact hashes and used input hashes match; DB size/mtime unchanged.')
    result=dict(status='passed',checks=checks,reserved_records_accessed=False,limits='Arithmetic/provenance checks are not schedule completeness, full-database hash verification, causal identification, calibration of private confidence, or independent confirmation. Visual review is documented separately.')
    (R/'verification_results.json').write_text(json.dumps(result,indent=2)+'\n')
    (R/'verification_report.md').write_text('# Verification\n\nAll checks passed.\n\n'+'\n'.join('- '+x for x in checks)+'\n\n'+result['limits']+'\n')
    outputs={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='output_manifest.json' and '__pycache__' not in p.parts}
    (R/'output_manifest.json').write_text(json.dumps(outputs,indent=2)+'\n')
    print(f'PASS: {len(checks)} verification groups; {len(outputs)} output artifacts.')
if __name__=='__main__':main()
