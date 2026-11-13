"""Training-only run-value/leverage rulers; never query protected games."""
from pathlib import Path
import json,hashlib,sqlite3,pickle
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/longitudinal_abs'
KEY=['game_pk','at_bat_number','pitch_number']
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as s:
        for b in iter(lambda:s.read(1048576),b''):h.update(b)
    return h.hexdigest()
def jsave(name,obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(name,frame):frame.to_csv(OUT/(name+'.csv'),index=False)
def protect():
    old=json.loads((OUT/'earlier_file_hashes.json').read_text())
    assert all(sha(ROOT/p)==v for p,v in old.items())
    m=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text());s=(ROOT/'Data/MLB.sqlite').stat()
    assert (s.st_size,s.st_mtime_ns)==(m['source_size'],m['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256']
    return len(old)
def allowed(f,training_only=False):
    s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    permitted=set(s.loc[s.split.eq('training') if training_only else s.split.isin(['training','exploration']),'game_pk'])
    reserved=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
    assert len(reserved)==483 and not permitted&reserved and set(f.game_pk)<=permitted
    return s,permitted
def features(f):
    f=f.copy();f['bases']=sum(f['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    f['state']=((f.bases*3+f.outs_when_up)*4+f.balls)*3+f.strikes
    f['phase']=((f.inning-1)//3).clip(upper=2).astype(int)
    f['score_bin']=(f.bat_score-f.fld_score).clip(-5,5).astype(int)
    f['leverage_parent']=(f.phase*11+(f.score_bin+5))*3+f.outs_when_up
    f['leverage_base']=f.leverage_parent*8+f.bases
    f['leverage_cell']=f.leverage_base*12+f.balls*3+f.strikes
    return f
def walk(base):
    nxt=base|1
    if base&1:nxt|=2
    if base&3==3:nxt|=4
    return nxt,int(base==7)
def stakes(re):
    rows=[]
    for base in range(8):
        for out in range(3):
            for balls in range(4):
                for strikes in range(3):
                    idx=((base*3+out)*4+balls)*3+strikes
                    if balls==3:
                        nb,run=walk(base);ball=run+re[((nb*3+out)*4)*3]
                    else:ball=re[((base*3+out)*4+balls+1)*3+strikes]
                    strike=(0 if out==2 else re[((base*3+out+1)*4)*3]) if strikes==2 else re[idx+1]
                    rows.append(dict(state=idx,bases=base,outs=out,balls=balls,strikes=strikes,RE=re[idx],ball_value=ball,strike_value=strike,untruncated_stake=ball-strike,stake=max(0,ball-strike)))
    return pd.DataFrame(rows).sort_values('state').reset_index(drop=True)
def tables(raw,game_weights=None):
    weights=np.ones(len(raw)) if game_weights is None else raw.game_pk.map(game_weights).fillna(0).to_numpy()
    good=raw.complete_value_half.to_numpy();v=raw.loc[good];w=weights[good]
    baseout=(v.bases*3+v.outs_when_up).to_numpy(dtype=int)
    n=np.bincount(baseout,weights=w,minlength=24);s=np.bincount(baseout,weights=w*v.remaining_runs,minlength=24)
    pooled=np.divide(s,n,out=np.full(24,np.sum(s)/np.sum(n)),where=n>0)
    ns=np.bincount(v.state.astype(int),weights=w,minlength=288);ss=np.bincount(v.state.astype(int),weights=w*v.remaining_runs,minlength=288)
    re=(ss+100*np.repeat(pooled,12))/(ns+100)
    # Pre-pitch leverage ruler trained only on actual training-game WP movement.
    valid=raw.delta_home_win_exp.notna().to_numpy();r=raw.loc[valid];ww=weights[valid];y=r.delta_home_win_exp.abs().to_numpy()
    mean=float(np.sum(ww*y)/ww.sum())
    def agg(col,length):
        return np.bincount(r[col].astype(int),weights=ww,minlength=length),np.bincount(r[col].astype(int),weights=ww*y,minlength=length)
    n0,s0=agg('leverage_parent',99);mu0=(s0+100*mean)/(n0+100)
    n1,s1=agg('leverage_base',792);mu1=(s1+100*np.repeat(mu0,8))/(n1+100)
    n2,s2=agg('leverage_cell',9504);mu2=(s2+100*np.repeat(mu1,12))/(n2+100)
    return stakes(re),mu2/mean
def apply_rulers(f,rv,leverage):
    f=f.copy();f['run_stake']=rv.stake.to_numpy()[f.state.astype(int)]
    f['leverage_proxy']=leverage[f.leverage_cell.astype(int)]
    f['available_value']=f.run_stake*f.oriented_margin.gt(.5)
    f['captured_value']=f.run_stake*f.success
    f['geometric_captured_value']=f.available_value*f.attempt
    return f

def main():
    protect();split,ids=allowed(pd.DataFrame({'game_pk':[]}));train_ids=sorted(split.loc[split.split.eq('training'),'game_pk'].astype(int));ids=sorted(ids)
    cols=KEY+['inning','inning_topbot','bat_score','fld_score','post_bat_score','balls','strikes','outs_when_up','on_1b','on_2b','on_3b','delta_home_win_exp']
    ledger=[]
    with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        def query(fields,identifiers,extra=''):
            sql='SELECT '+fields+" FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in identifiers)+')'+extra
            f=pd.read_sql_query(sql,c,params=identifiers);allowed(f,identifiers==train_ids)
            ledger.append(dict(sql=sql,permitted_ids=identifiers,rows=len(f)))
            return f
        raw=query(','.join(cols),train_ids)
        wp=query(','.join(KEY+['bat_win_exp']),ids," AND inning<=9 AND description IN ('ball','blocked_ball','called_strike')")
    raw=features(raw[raw.inning.le(9)].copy())
    assert raw[['state','post_bat_score','bat_score']].notna().all().all()
    assert raw.state.between(0,287).all()
    raw['half_order']=(raw.inning-1)*2+raw.inning_topbot.eq('Bot').astype(int)
    halves=set(zip(raw.game_pk,raw.half_order))
    raw['complete_value_half']=[inning<=8 and (game,half+1) in halves for game,half,inning in raw[['game_pk','half_order','inning']].itertuples(index=False,name=None)]
    final=raw.groupby(['game_pk','half_order']).post_bat_score.transform('max')
    raw['remaining_runs']=final-raw.bat_score
    assert raw.loc[raw.complete_value_half,'remaining_runs'].ge(0).all()
    raw.to_pickle(OUT/'training_ruler_inputs.pkl.gz',compression={'method':'gzip','mtime':0})
    f=pd.read_pickle(ROOT/'results/late_game_abs_research/validated_opportunities.pkl.gz');allowed(f)
    f=f.merge(wp,on=KEY,how='left',validate='one_to_one');f=features(f)
    f=f[~f.geometry_missing&f.oriented_margin.abs().gt(.5)].copy().reset_index(drop=True)
    assert f.success.le(f.attempt).all()
    rv,lev=tables(raw);f=apply_rulers(f,rv,lev)
    save('run_value_table',rv);save('leverage_table',pd.DataFrame(dict(cell=np.arange(9504),leverage_proxy=lev)))
    f.to_pickle(OUT/'opportunities.pkl.gz',compression={'method':'gzip','mtime':0})
    jsave('query_ledger',ledger)
    save('sample_summary',f.groupby(['split','role','month']).agg(opportunities=('attempt','size'),attempts=('attempt','sum'),overturns=('success','sum'),players=('actor_id','nunique'),games=('game_pk','nunique')).reset_index())
    jsave('data_manifest',dict(reserved_records_accessed=False,training_games=len(train_ids),permitted_games=len(ids),opportunities=len(f),
        training_value_pitches=int(raw.complete_value_half.sum()),training_value_halves=int(raw.loc[raw.complete_value_half,['game_pk','half_order']].drop_duplicates().shape[0]),
        zero_count_cells=int((raw.loc[raw.complete_value_half].groupby('state').size().reindex(range(288),fill_value=0)==0).sum()),
        negative_stake_states=int(rv.untruncated_stake.lt(0).sum()),negative_stake_opportunities=int(f.state.isin(rv.loc[rv.untruncated_stake.lt(0),'state']).sum()),
        missing_win_expectancy=int(f.bat_win_exp.isna().sum()),data_sha256=sha(OUT/'opportunities.pkl.gz'),raw_training_sha256=sha(OUT/'training_ruler_inputs.pkl.gz'),
        interpretation='Correction run stakes are common descriptive rulers from training603, not causal run gains or optimal policy value. Leverage is a training-derived proxy; actual exploration WP changes are never inputs.'))
    protect();print(pd.read_csv(OUT/'sample_summary.csv').to_string(index=False),flush=True)

if __name__=='__main__':main()
