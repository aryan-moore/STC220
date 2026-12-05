from common import *
from models import fit,PRIMARY

def main():
 checks=preserve();r=pd.read_csv(OUT/'results/estimates.csv');ss=json.loads((OUT/'logs/common_support.json').read_text());allvalid=[]
 for year in range(2021,2027):
  p=event_states(pd.read_pickle(OUT/f'results/pairs_{year}.pkl.gz'));auth(p);assert not p.duplicated(KEY[:2]).any()
  for h in ['H1','H2','H3']:
   z=p[p[h]].copy();assert z.at_bat_number.add(1).eq(z.next_at_bat_number).all();assert z.same_half.all() and z.same_pitcher.all();assert z.next_pitcher.eq(z.pitcher).all();assert z.batter.ne(z.next_batter).all();assert z.next_balls.eq(0).all() and z.next_strikes.eq(0).all();assert not z.has_auto.any()
   if h=='H1':assert z.next_outs_when_up.eq(z.end_outs_when_up+1).all() and z.runs.eq(0).all()
   if h=='H2':assert z.bases.eq(0).all() and z.next_bases.eq(1).all() and z.next_outs_when_up.eq(z.outs_when_up).all() and z.runs.eq(0).all()
   if h=='H3':
    assert z.end_bb_type.eq('ground_ball').all();assert z.end_hit_location.isin([3,4,5,6]).all();assert z.loc[z.H3_exposure.eq(1),'error_position'].notna().all()
   assert z.loc[z.next_walk_y.notna(),'next_pitcher_n'].eq(1).all()
   flow=p[p[h+'_candidate']].assign(same_pitcher_next=lambda f:f.has_next&f.same_half&f.same_pitcher).groupby(['game_year',h+'_exposure']).agg(candidates=('game_pk','size'),next_same_half=('same_half','sum'),same_pitcher=('same_pitcher_next','sum'),valid_event_pairs=(h,'sum')).reset_index();flow['hypothesis']=h;allvalid.append(flow)
 for h in ['H1','H2','H3']:
  f=pd.concat([x for x in allvalid if x.hypothesis.iloc[0]==h]);save(f'event_state_flow_{h}.csv',f)
  z=pd.read_pickle(OUT/f'results/cohort_{h}.pkl.gz');auth(z)
  if h=='H1':assert z.end_bb_type.isin(ss['H1_contact_types']).all()
  if h=='H3':assert z.transition.isin(ss['H3_transitions']).all()
  for period,g in [('development_2021_2024',z[z.game_year.le(2024)])]+[(str(y),z[z.game_year.eq(y)]) for y in range(2021,2027)]:
   g=g[g[PRIMARY[h]].notna()];row=r[(r.hypothesis==h)&(r.period==period)&r.model.eq('raw')&r.outcome.eq(PRIMARY[h])].iloc[0];a=g.loc[g[h+'_exposure'].eq(1),PRIMARY[h]].mean();b=g.loc[g[h+'_exposure'].eq(0),PRIMARY[h]].mean();assert abs(a-b-row.estimate)<1e-12 and len(g)==row.n
 main=r[r.model.eq('main')];assert main.projection_error.lt(1e-5).all() and main.absorption_error.lt(1e-7).all();assert np.isfinite(r[['estimate','se','ci_low','ci_high']].to_numpy()).all()
 seq=pd.read_csv(OUT/'results/sequence_validation.csv');assert seq.event_local.eq(seq.event_api).all() and seq.next_pitcher_agrees.all() and seq.next_batter_agrees.all();assert seq.bases_after_api.eq(seq.bases_next_local).all() and seq.outs_after_api.eq(seq.outs_next_local).all()
 for p in (OUT/'scripts').glob('*.py'):compile(p.read_text(),str(p),'exec')
 assert len(list((OUT/'figures').glob('*.png')))==3
 checks.update(seasons=list(range(2021,2027)),fixed_primary_hypotheses=3,raw_primary_estimates_independently_recomputed=True,event_sequences_verified=True,independent_feed_checks=len(seq),unique_feed_anchors=len(seq.drop_duplicates(['game_pk','at_bat_number'])),adjusted_projection_and_absorption_checks=True,no_independent_confirmation_claimed=True,figures_per_project=1,poster_modified=False)
 dump('logs/verification.json',checks);dump('logs/delivery_manifest.json',{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.csv','.png','.pdf']});print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
