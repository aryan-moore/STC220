from common import *
from trajectory_features import abs_geometry
from scipy.stats import norm
o=load();auth(o)
g=abs_geometry(o.plate_x,o.plate_z,o.sz_bot,o.sz_top)
o['distance_original']=o.distance;o['distance']=g.distance_inches.to_numpy();o['margin']=np.where(o.role.eq('Batter'),o.distance,-o.distance)
o['corner_arc']=g.corner.to_numpy();o['sector_geom']=g.sector.to_numpy()
x=o.plate_x*12;z=o.plate_z*12;bot=o.sz_bot*12;top=o.sz_top*12
o['u']=x.abs()-8.5;o['v']=np.maximum(bot-z,z-top)
o['near_top']=(top-z).abs().le((z-bot).abs());o['quadrant']=np.where(o.near_top,'Upper','Lower')+'_'+np.where(x.ge(0),'Xpositive','Xnegative')
o['face_tangent']=np.where(o.u.gt(0),-o.v,-o.u)
o['adjacent_face']=~o.corner_arc&o.face_tangent.between(0,3)
o['strict_arc']=o.u.ge(.25)&o.v.ge(.25)
o['vertex2']=o.u.abs().le(2)&o.v.abs().le(2)
o['game_fe']=o.game_pk.astype(str);o['pitcher_game_fe']=o.game_pk.astype(str)+':'+o.pitcher.astype(str)
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy()
q=e[e.attempt.eq(1)&e.person_role.isin(['Batter','Catcher'])].copy()
ids=q.groupby('challenging_player_id').person_role.nunique();paired=set(ids[ids.eq(2)].index)
req=q[q.challenging_player_id.isin(paired)]
records=[]
for player in sorted(paired):
 for role in ['Batter','Catcher']:
  op=e[e.batter.eq(player)&e.role.eq('Batter')] if role=='Batter' else e[e.catcher.eq(player)&e.role.eq('Defense')]
  own=req[req.challenging_player_id.eq(player)&req.person_role.eq(role)]
  records.append(dict(player=player,role=role,eligible_opportunities=len(op),games=op.game_pk.nunique(),own_requests=len(own),own_wins=int(own.won_request.sum()),receiver_attributed_requests=int(op.attempt.sum()),pitcher_initiated_while_receiving=int((op.attempt.eq(1)&op.person_role.eq('Pitcher')).sum()),catcher_id_mismatches=int((own.person_role.eq('Catcher')&own.catcher.ne(player)).sum())))
support=pd.DataFrame(records);save('results/project46_player_role_support.csv',support)
old=pd.read_csv(ROOT/'abs_research_100_ideas/logs/missing_screen_results.csv');old=old[old.model.eq('46_pitcher_identity')].iloc[0]
n0=len(req[req.person_role.eq('Batter')]);n1=len(req[req.person_role.eq('Catcher')]);se_opt=np.sqrt(.25/n0+.25/n1)
gate=dict(paired_players=len(paired),batter_requests=n0,catcher_requests=n1,batter_opportunities=int(support.query("role=='Batter'").eligible_opportunities.sum()),catcher_opportunities=int(support.query("role=='Catcher'").eligible_opportunities.sum()),batter_median_requests=float(support.query("role=='Batter'").own_requests.median()),catcher_median_requests=float(support.query("role=='Catcher'").own_requests.median()),players_with_at_least5_each=int(support.pivot(index='player',columns='role',values='own_requests').ge(5).all(axis=1).sum()),pitcher_initiated_attributed_to_paired_receivers=int(support.pitcher_initiated_while_receiving.sum()),catcher_id_mismatches=int(support.catcher_id_mismatches.sum()),optimistic_independent_binomial_mde80_pp=float((norm.ppf(.975)+norm.ppf(.8))*se_opt*100),prior_adjusted_effect_pp=float(old.estimate*100),prior_adjusted_ci_pp=[float(old.ci_low*100),float(old.ci_high*100)],prior_adjusted_mde80_pp=float(old.mde80*100),target_difference_pp=10,new_outcome_models_fitted=0,decision='STOP: prior adjusted detectable effect exceeds10pp; roles remain selected opposing call populations; no pure viewpoint estimand',source='abs_research_100_ideas/logs/missing_screen_results.csv model46_pitcher_identity')
dump('results/project46_gate.json',gate)
# The primary geometry/comparator was already recorded before these new outcome summaries.
def subset19(d,definition='primary',buffer=.5):
 z=d[d.role.eq('Defense')&d.distance.between(-1.25,3)&d.distance.abs().gt(buffer)].copy()
 if definition=='primary':z=z[z.corner_arc|z.adjacent_face];z['corner_exposure']=z.corner_arc.astype(float)
 elif definition=='broad':z['corner_exposure']=z.corner_arc.astype(float)
 elif definition=='strict':z=z[z.strict_arc|z.adjacent_face];z['corner_exposure']=z.strict_arc.astype(float)
 elif definition=='vertex2':z['corner_exposure']=z.vertex2.astype(float)
 else:raise ValueError(definition)
 return z.copy()
o.to_pickle(OUT/'logs/authorized_opportunities.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
support19=[]
for definition in ['primary','broad','strict','vertex2']:
 a=subset19(e,definition)
 for key,b in a.groupby('corner_exposure'):
  support19.append(dict(definition=definition,corner=key,n=len(b),requests=int(b.attempt.sum()),won=int(b.won_request.sum()),estimated_errors=int(b.margin.gt(0).sum()),games=b.game_pk.nunique(),catchers=b.catcher.nunique(),pitchers=b.pitcher.nunique(),batters=b.batter.nunique(),teams=b.team.nunique()))
save('results/project19_geometry_support.csv',pd.DataFrame(support19))
dump('logs/preparation_audit.json',dict(rows=len(o),games=o.game_pk.nunique(),protected_games=483,reserved_outcomes_accessed=False,geometry_distance_max_difference=float(abs(o.distance-o.distance_original).max()),corner_agreement_with_old=float(o.corner_arc.eq(o.corner.eq(1)).mean()),paired46_stopped=True,preserved_files=preserve()))
print(json.dumps(gate,indent=2));print(pd.DataFrame(support19).to_string(index=False))
