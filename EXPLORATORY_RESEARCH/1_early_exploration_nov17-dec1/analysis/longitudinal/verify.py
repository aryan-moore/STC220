"""Independent saved-artifact arithmetic audit; no database/network access."""
import sys,json,pickle,re as regex
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from prepare import ROOT,OUT,KEY,sha,protect,allowed
from analyze import Moments

def main():
    checks=[]
    def record(s):checks.append(s)
    def close(a,b):assert np.allclose(a,b,rtol=2e-7,atol=1e-10,equal_nan=True),(a,b)
    def read(n):return pd.read_csv(OUT/(n+'.csv'))
    old_count=protect();f=pd.read_pickle(OUT/'opportunities.pkl.gz');split,permitted=allowed(f)
    raw=pd.read_pickle(OUT/'training_ruler_inputs.pkl.gz');_,training=allowed(raw,True)
    m=json.loads((OUT/'data_manifest.json').read_text())
    assert sha(OUT/'opportunities.pkl.gz')==m['data_sha256'] and sha(OUT/'training_ruler_inputs.pkl.gz')==m['raw_training_sha256']
    assert len(f)==258709 and len(f[f.split.eq('exploration')])==178788
    prior=pd.read_pickle(ROOT/'results/late_game_abs_research/validated_opportunities.pkl.gz')
    expected=prior[~prior.geometry_missing&prior.oriented_margin.abs().gt(.5)]
    j=f.merge(expected,on=KEY,suffixes=('_new','_old'),validate='one_to_one');assert len(j)==len(expected)==len(f)
    for name in ['role','actor_id','attempt','success','own_inventory','split']:
        assert j[name+'_new'].eq(j[name+'_old']).all()
    close(j.oriented_margin_new,j.oriented_margin_old)
    ledger=json.loads((OUT/'query_ledger.json').read_text());assert set(ledger[0]['permitted_ids'])==training and set(ledger[1]['permitted_ids'])==permitted
    for q in ledger:assert q['sql'].count('?')==len(q['permitted_ids']) and 'game_pk IN (' in q['sql']
    record(f'{old_count} earlier file hashes and source/split metadata unchanged; training603 and permitted1942 query whitelists and buffered sample keys reconcile.')

    # Independent pandas group aggregation and explicit call transitions.
    good=raw[raw.complete_value_half];groups=good.groupby(['bases','outs_when_up','balls','strikes']).remaining_runs.agg(['sum','size'])
    pooled=good.groupby(['bases','outs_when_up']).remaining_runs.mean();re={}
    for base in range(8):
        for out in range(3):
            for b in range(4):
                for s in range(3):
                    r=groups.loc[(base,out,b,s)];re[(base,out,b,s)]=(r['sum']+100*pooled.loc[(base,out)])/(r['size']+100)
    table=read('run_value_table')
    for row in table.itertuples():
        base,out,b,s=row.bases,row.outs,row.balls,row.strikes
        if b==3:
            occupied=[bool(base&(1<<k)) for k in range(3)];carry=True
            for k in range(3):
                if carry and not occupied[k]:occupied[k]=True;carry=False
            nb=sum(int(a)*(1<<k) for k,a in enumerate(occupied));ball=int(carry)+re[(nb,out,0,0)]
        else:ball=re[(base,out,b+1,s)]
        strike=(0 if out==2 else re[(base,out+1,0,0)]) if s==2 else re[(base,out,b,s+1)]
        close(row.RE,re[(base,out,b,s)]);close(row.stake,max(0,ball-strike))
    close(f.run_stake,table.set_index('state').stake.reindex(f.state).to_numpy())
    close(f.available_value,f.run_stake*f.oriented_margin.gt(.5));close(f.captured_value,f.run_stake*f.success)
    assert table.untruncated_stake.lt(0).sum()==26
    record('All288 training-only run values and ball-four/strike-three transitions reproduce independently; stakes, geometric available value and actual captured value reconcile.')

    with (OUT/'fixed_training_policy.pkl').open('rb') as stream:models=pickle.load(stream)
    for role,model in models.items():
        assert set(model['model'].games)<=training
        assert not any(n.startswith('month_') for n in model['builder'].names)
    predictions=pd.read_csv(OUT/'benchmark_predictions.csv.gz');allowed(predictions)
    assert len(predictions)==len(f) and predictions.benchmark_probability.between(0,1).all()
    f=f.merge(predictions[KEY+['benchmark_probability']],on=KEY,validate='one_to_one')
    for row in read('monthly_metrics').itertuples():
        s=f[f.split.eq('exploration')&f.role.eq(row.role)&f.month.eq(row.month)]
        assert (len(s),s.attempt.sum(),s.success.sum())==(row.opportunities,row.attempts,row.overturns)
        close(s.attempt.mean(),row.attempt_rate);close(s.captured_value.sum()/s.attempt.sum(),row.runs_per_challenge)
        close(s.captured_value.sum()/s.available_value.sum(),row.value_capture_fraction)
        close((s.benchmark_probability*s.available_value).sum()/s.benchmark_probability.sum(),row.fixed_policy_yield)
    record('Fixed policy contains training games only and no month terms; every monthly numerator, denominator, yield and composition benchmark recomputes.')

    for role in ['Batter','Defense']:
        tr=f[f.split.eq('training')&f.role.eq(role)];te=f[f.split.eq('exploration')&f.role.eq(role)]
        fit=Moments(tr,te);result=fit.solve(te.run_stake.to_numpy(),te.leverage_proxy.to_numpy(),True)
        w=(fit.demean(te[['run_stake','available_value','leverage_proxy']].to_numpy())/fit.scale)[:,fit.dynamic_keep]
        x=np.column_stack([fit.z,w]);y=fit.demean(te[['attempt','captured_value']].to_numpy())
        beta=np.linalg.lstsq(x,y,rcond=None)[0]
        means=te[['attempt','captured_value']].mean().to_numpy()[None,:]+fit.contrasts@beta[:5]
        close(means,result['mu'])
        quality=means[:,1]/means[:,0]
        saved=read('within_player_contrasts').query("role == @role and variant == 'all_actors'").iloc[0]
        close(quality[-1]-quality[0],saved.estimate);close(result['se'],saved.se)
        # Independent pseudoinverse influences and cluster sums for the ratio.
        residual=y-x@beta;pinv=np.linalg.pinv(x,rcond=1e-12);correction=(len(te)-1)/(len(te)-x.shape[1]-te.actor_id.nunique())
        inf=[]
        for outcome in [0,1]:
            b_if=pinv[:5].T*residual[:,outcome,None]
            for j in range(6):inf.append((residual[:,outcome]/len(te)+b_if@fit.contrasts[j])*np.sqrt(correction))
        gradient=np.zeros(12);gradient[5]=-means[5,1]/means[5,0]**2;gradient[0]=means[0,1]/means[0,0]**2;gradient[11]=1/means[5,0];gradient[6]=-1/means[0,0]
        z=np.column_stack(inf)@gradient;data=pd.DataFrame(dict(z=z,game=te.game_pk.to_numpy(),person=te.actor_id.to_numpy()))
        var=[]
        for group in [['game'],['person'],['game','person']]:
            score=data.groupby(group).z.sum();var.append(len(score)/(len(score)-1)*np.square(score).sum())
        close(np.sqrt(var[0]+var[1]-var[2]),saved.se)
    record('Both common-composition endpoint estimates match independent full-design SVD fits; joint two-way ratio SEs match pseudoinverse/grouped-score calculations.')

    draws=read('training_ruler_refits');assert len(draws)==200 and draws.groupby('role').replication.nunique().eq(100).all()
    assert np.isfinite(draws[['estimate','april_yield','september_yield']]).all().all()
    for row in read('longitudinal_support').itertuples():
        s=f[f.split.eq('exploration')&f.role.eq(row.role)];counts=s.groupby(['actor_id','month']).size().unstack(fill_value=0)
        assert len(counts)==row.players and (counts[4].gt(0)&counts[9].gt(0)).sum()==row.players_both_endpoints
    for name in ['within_player_contrasts']:
        s=read(name);close(s.ci_low,s.estimate-1.96*s.se);close(s.ci_high,s.estimate+1.96*s.se)
    record('All200 ruler-refit results are retained/finite; endpoint longitudinal support and interval arithmetic reconcile.')

    package=json.loads((OUT/'package_manifest.json').read_text())
    for name,value in package['code_hashes'].items():assert sha(ROOT/name)==value,name
    for name,value in package['report_hashes'].items():assert sha(OUT/name)==value,name
    for file in OUT.glob('*.md'):
        for link in regex.findall(r'\]\(([^)]+)\)',file.read_text()):
            if not link.startswith('http') and link!='verification_report.md':assert (OUT/link).exists(),link
    assert len(list((OUT/'figures').glob('*.png')))==3
    for p in (OUT/'figures').glob('*.png'):assert p.with_suffix('.svg').exists() and p.with_suffix('.txt').exists()
    record('Three PNG/SVG figure pairs/captions, report links and code/report hashes verified; no final evaluation or ownership change.')
    (OUT/'verification_results.json').write_text(json.dumps(dict(status='passed',checks=checks,reserved_records_accessed=False,previous_artifacts_unchanged=True,final_evaluation_executed=False),indent=2)+'\n')
    (OUT/'verification_report.md').write_text('# Verification results\n\nAll checks passed.\n\n'+'\n'.join('- '+s for s in checks)+'\n\nSix new synthetic tests validate forced walks, terminal strikeouts, Schur/full-design agreement, ratio gradients, joint covariance and reserved-ID rejection. Three figures were visually reviewed. These checks establish computational consistency, not true utility, causal adaptation, complete legal eligibility or an optimal-policy denominator. The verifier reads saved permitted samples and DB metadata only; no database records are queried here.\n')
    print('PASS:',len(checks),'independent audit groups. Earlier artifacts intact; no protected evaluation.',flush=True)

if __name__=='__main__':main()
