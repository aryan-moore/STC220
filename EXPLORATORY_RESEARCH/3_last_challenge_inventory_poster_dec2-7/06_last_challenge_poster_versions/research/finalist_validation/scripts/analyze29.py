from common import *
from models import fit,overlap,tost
from statsmodels.stats.multitest import multipletests
o=pd.read_pickle(OUT/'logs/authorized_opportunities.pkl.gz');auth(o)
p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
d=p[p.delivered.eq(1)].sort_values(['game_pk','order']).copy();g=d.groupby(['game_pk','at_bat_number','pitcher','batter'],sort=False)
for c,new in [('family','prev_family'),('pitch_number','prev_pitch_number'),('release_speed','prev_speed'),('arm_side_move','prev_arm_move'),('vertical_move','prev_vert_move'),('order','prev_order')]:d[new]=g[c].shift()
families=['Fastball','Breaking','Offspeed'];ok=d.family.isin(families)&d.prev_family.isin(families)&d.pitch_number.gt(d.prev_pitch_number)&d.order.gt(d.prev_order)
d['family_switch']=d.family.ne(d.prev_family).astype(float).where(ok)
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].merge(d[KEY+['prev_family','prev_pitch_number','prev_order','prev_speed','prev_arm_move','prev_vert_move','family_switch']],on=KEY,validate='one_to_one')
e=e[e.family_switch.notna()].copy();e.to_pickle(OUT/'logs/project29_analysis_rows.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
support=e.groupby(['role','prev_family','family']).agg(n=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique'),pitchers=('pitcher','nunique')).reset_index();save('results/project29_transition_support.csv',support)
existing=pd.read_csv(OUT/'results/project29_models.csv') if (OUT/'results/project29_models.csv').exists() else pd.DataFrame()
if len(existing):
 bad=existing.status.eq('Not identified')&existing.model.str.startswith('entering_')
 existing.loc[bad&~existing.model.str.endswith('_unidentified_diagnostic'),'model']+='_unidentified_diagnostic'
 existing=existing[~existing.model.str.startswith('exact_overlap_')].copy()
rows=[existing] if len(existing) else [];infos=[];equiv=[]
def run(s,label,features=None,**kw):
 if len(existing) and label in set(existing.model):
  print(label,'reused identical completed fit',flush=True)
  return existing[existing.model.eq(label)]
 print(label,len(s),flush=True)
 if features is None:features={'family_switch':s.family_switch}
 r,inf,audit=fit(s,features,label,sequence=True,**kw);rows.append(r);infos.append(inf)
 save('results/project29_models.csv',pd.concat(rows,ignore_index=True))
 if audit is not None and label.startswith('primary_'):audit.to_pickle(OUT/('logs/project29_'+label+'_influence.pkl.gz'),compression={'method':'gzip','mtime':0})
 return r
for role in ['Batter','Defense']:
 q=e[e.role.eq(role)].copy();primary=run(q,'primary_'+role)
 run(q[q.margin.abs().gt(.5)],'buffer_'+role)
 run(q,'pitcher_game_'+role,groups=('batter','pitcher_game_fe','catcher'))
 run(q,'without_physics_'+role,movement=False)
 # Two prespecified directions, not all nine family combinations.
 s=q[q.family.eq('Fastball')].copy();run(s,'entering_fastball_'+role,prior_family=False)
 s=q[q.family.isin(['Breaking','Offspeed'])&(q.prev_family.eq('Fastball')|q.prev_family.eq(q.family))].copy();run(s,'entering_nonfastball_'+role,prior_family=False)
 r,cells=overlap(q,q.family_switch,['family','count_stand','stand','p_throws','phase','own_inventory'],'exact_overlap_'+role);rows.append(r);save('results/project29_overlap_cells_'+role+'.csv',cells)
 for record in [primary.iloc[0].to_dict(),r.iloc[0].to_dict()]:
  for name,bound in [('prior_proposed',.01 if role=='Batter' else .005),('strict_half_pp',.005)]:
   z={k:record.get(k,np.nan) for k in ['model','n','estimate','se','ci_low','ci_high','ci90_low','ci90_high','df']};z.update(role=role,threshold=name,**tost(record,bound));equiv.append(z)
allr=pd.concat(rows,ignore_index=True);allr['holm_p']=np.nan;mask=allr.p_value.notna();allr.loc[mask,'holm_p']=multipletests(allr.loc[mask,'p_value'],method='holm')[1]
equiv=[]
for record in allr[allr.model.str.startswith(('primary_','buffer_','pitcher_game_','without_physics_','exact_overlap_'))&allr.status.eq('Estimated')].to_dict('records'):
 role='Batter' if record['model'].endswith('Batter') else 'Defense'
 for name,bound in [('prior_proposed',.01 if role=='Batter' else .005),('strict_half_pp',.005)]:
  z={k:record.get(k,np.nan) for k in ['model','n','estimate','se','ci_low','ci_high','ci90_low','ci90_high','df']};z.update(role=role,threshold=name,**tost(record,bound));equiv.append(z)
save('results/project29_models.csv',allr)
primary_info=[]
for role in ['Batter','Defense']:
 path=OUT/('logs/project29_primary_'+role+'_influence.pkl.gz')
 if path.exists():
  audit=pd.read_pickle(path)
  for group in ['game_pk','catcher','pitcher','batter','team']:
   w=(audit.linear_weight**2).groupby(audit[group]).sum();w=w/w.sum();primary_info.append(dict(model='primary_'+role,term='family_switch',unit=group,nominal_units=len(w),information_effective_units=float(1/np.sum(w*w)),max_information_share=float(w.max())))
save('results/project29_information.csv',pd.concat([pd.DataFrame(primary_info)]+infos,ignore_index=True));save('results/project29_equivalence.csv',pd.DataFrame(equiv))
units=e.groupby('role').agg(n=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique'),catchers=('catcher','nunique'),pitchers=('pitcher','nunique'),batters=('batter','nunique'),teams=('team','nunique'),switches=('family_switch','sum')).reset_index();units['team_games']=2*units.games
units['prior_bound']=np.where(units.role.eq('Batter'),.01,.005);units['bound_requests_per_team_game']=units.n/units.team_games*units.prior_bound;units['bound_requests_per162']=162*units.bound_requests_per_team_game
save('results/project29_sample_and_materiality.csv',units)
dump('logs/project29_run.json',dict(models=allr.model.nunique(),scalar_results=len(allr),plan_sha256=sha(OUT/'logs/protocol.json'),preserved_files=preserve(),protected_outcomes_accessed=False))
print(allr[['model','n','estimate','ci_low','ci_high']].to_string(index=False));print(pd.DataFrame(equiv).to_string(index=False),flush=True)
