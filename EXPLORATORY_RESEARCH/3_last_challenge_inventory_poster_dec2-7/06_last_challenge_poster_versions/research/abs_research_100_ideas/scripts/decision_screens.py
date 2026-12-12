"""Fixed, limited missing decision screens. No reserved-game outcomes or model search.
Run after audit_prepare.py. Exposure/outcome definitions frozen in decision_screen_plan.json.
"""
from common import *
from models import fit
from scipy.stats import pearsonr
from statsmodels.stats.multitest import multipletests

PLAN={
 '6_57':'Team-specific one-minus-two request gaps, early/late chronological persistence, each role; exploratory team profiles only.',
 '29':'Previous delivered pitch family changed within same PA and pitcher; request primary, selected success secondary; half-inch buffer sensitivity.',
 '46':'Within same actual initiating player, catcher versus batter official selected success; absolute geometry; common count sensitivity.',
 '3_53':'Previous own review win vs loss, current and post-prior inventory both one, within 40 event slots; 20-slot sensitivity; request only.',
 '98':'Previous own same-game PA strikeout vs other ordinary out; no ABS in previous PA; request only; same pitcher sensitivity.',
 '96_97':'Night and temperature per 10F, jointly; request primary and selected success secondary, each role; park/month/player/pitcher controlled.',
 'stopping_rule':'No exposure cutpoint search; no model additions after results. Correct all new scalar tests together by Holm; team persistence two role tests separately. Support-only assessment for remaining ideas.'}
dump('logs/decision_screen_plan.json',PLAN)
o=pd.read_pickle(OUT/'logs/opportunities.pkl.gz');auth(o)
p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
c=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz');auth(c)
o=o.merge(c[KEY+['challenging_player_id','person_role']],on=KEY,how='left',validate='one_to_one')
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy()
rows=[];supports=[]
def run(q,features,outcomes,label,**kw):
 print(label,len(q),flush=True)
 r=fit(q,features,outcomes,label=label,**kw);rows.append(r)
 save('logs/missing_screen_results.csv',pd.concat(rows,ignore_index=True))
 return r
def support(label,q,**kw):
 supports.append(dict(screen=label,n=len(q),games=q.game_pk.nunique(),actors=q.actor.nunique(),attempts=int(q.attempt.sum()),**kw))
 save('logs/missing_screen_support.csv',pd.DataFrame(supports))

# Sequence always uses previous DELIVERED pitch, same PA and pitcher, never previous called pitch.
d=p[p.delivered.eq(1)].sort_values(['game_pk','order']).copy()
g=d.groupby(['game_pk','at_bat_number','pitcher'],sort=False)
d['prev_family']=g.family.shift();d['prev_pitch_number']=g.pitch_number.shift()
d['family_switch']=np.where(d.prev_family.notna()&d.family.notna()&d.pitch_number.gt(d.prev_pitch_number),d.family.ne(d.prev_family).astype(float),np.nan)
e=e.merge(d[KEY+['family_switch']],on=KEY,how='left',validate='one_to_one')
for role in ['Batter','Defense']:
 q=e[e.role.eq(role)&e.family_switch.notna()].copy();support('29_'+role,q,switches=int(q.family_switch.sum()))
 run(q,{'family_switch':q.family_switch},['attempt'],'29_request_'+role)
 s=q[q.attempt.eq(1)];run(s,{'family_switch':s.family_switch},['success_official'],'29_success_'+role,geometry='absolute')
 q=q[q.margin.abs().gt(.5)];run(q,{'family_switch':q.family_switch},['attempt'],'29_buffer_'+role,stage='sensitivity')

# Paired role comparison uses actual initiator, not a catcher's opportunities credited with pitcher requests.
q=e[e.attempt.eq(1)&e.person_role.isin(['Batter','Catcher'])].copy();q['actor']=q.challenging_player_id
ids=q.groupby('actor').person_role.nunique();ids=ids[ids.eq(2)].index;q=q[q.actor.isin(ids)].copy()
q['catcher_role']=q.person_role.eq('Catcher').astype(float);support('46_paired',q,paired_players=len(ids))
save('logs/paired_role_player_support.csv',q.groupby(['actor','person_role']).size().rename('requests').reset_index())
run(q,{'catcher_role':q.catcher_role},['success_official'],'46_paired',geometry='absolute',omit=('role',))
common=set(q[q.catcher_role.eq(0)]['count'])&set(q[q.catcher_role.eq(1)]['count']);s=q[q['count'].isin(common)&q.margin.abs().le(3)]
run(s,{'catcher_role':s.catcher_role},['success_official'],'46_common_counts_near_boundary',geometry='absolute',stage='sensitivity',omit=('role',))

# Previous ACTUAL same-player review, strict past; selected reviews from all authorized pitches.
rev=p.merge(c.loc[c.attempt.eq(1),KEY+['challenging_player_id','person_role','success']],on=KEY,how='inner',validate='one_to_one')
rev['actor']=rev.challenging_player_id
rev['prior_bank_after']=np.where(rev.person_role.eq('Batter'),rev.bat_inventory,rev.def_inventory)-(1-rev.success)
right=rev[['game_pk','actor','order','success','prior_bank_after']].rename(columns={'order':'prior_review_order','success':'own_prior_win'}).sort_values('prior_review_order')
left=e.sort_values('order')
left['actor']=pd.to_numeric(left.actor).astype(float);right['actor']=pd.to_numeric(right.actor).astype(float)
f=pd.merge_asof(left,right,left_on='order',right_on='prior_review_order',by=['game_pk','actor'],direction='backward',allow_exact_matches=False)
f['lag_events']=f.order-f.prior_review_order
f=f[f.own_inventory.eq(1)&f.prior_bank_after.eq(1)&f.lag_events.between(1,40)].copy()
support('3_53_own_feedback',f,prior_wins=int(f.own_prior_win.sum()),prior_losses=int(f.own_prior_win.eq(0).sum()))
save('logs/feedback_role_support.csv',f.groupby(['role','own_prior_win']).agg(n=('attempt','size'),requests=('attempt','sum')).reset_index())
for lag in [40,20]:
 q=f[f.lag_events.le(lag)];run(q,{'prior_own_win':q.own_prior_win},['attempt'],'3_53_feedback_'+str(lag),stage='primary' if lag==40 else 'sensitivity')

# Prior PA: complete same-game historical order, not previous observed game across protected gaps.
pa=p.sort_values(['game_pk','order']).groupby(['game_pk','at_bat_number'],sort=False).agg(batter=('batter','first'),pitcher_prev=('pitcher','last'),event=('events','last'),review=('review_anchor','max'),end_order=('order','max')).reset_index()
pa=pa.sort_values(['game_pk','end_order']);gg=pa.groupby(['game_pk','batter'],sort=False)
for src,dest in [('event','prev_event'),('review','prev_pa_review'),('pitcher_prev','prev_pa_pitcher'),('end_order','prev_pa_end')]:pa[dest]=gg[src].shift()
q=e[e.role.eq('Batter')].merge(pa[['game_pk','at_bat_number','prev_event','prev_pa_review','prev_pa_pitcher','prev_pa_end']],on=['game_pk','at_bat_number'],validate='many_to_one')
ordinary=['strikeout','field_out','force_out','grounded_into_double_play','double_play','fielders_choice_out','sac_fly','sac_bunt','strikeout_double_play']
q=q[q.prev_event.isin(ordinary)&q.prev_pa_review.eq(0)&q.order.gt(q.prev_pa_end)].copy();q['prior_k']=q.prev_event.str.startswith('strikeout').astype(float)
support('98_prior_PA',q,after_strikeout=int(q.prior_k.sum()))
run(q,{'prior_strikeout':q.prior_k},['attempt'],'98_request')
s=q[q.pitcher.eq(q.prev_pa_pitcher)];run(s,{'prior_strikeout':s.prior_k},['attempt'],'98_same_pitcher',stage='sensitivity')

# Environmental metadata are game-level; event count must not masquerade as independent weather replications.
for role in ['Batter','Defense']:
 q=e[e.role.eq(role)&e.temperature.notna()&e.night.notna()].copy();support('96_97_'+role,q)
 feat=lambda z:{'night':z.night,'temperature_10F':(z.temperature-70)/10}
 run(q,feat(q),['attempt'],'96_97_request_'+role)
 s=q[q.attempt.eq(1)];run(s,feat(s),['success_official'],'96_97_success_'+role,geometry='absolute')

# Team profile persistence is a two-half descriptive diagnostic; no rankings of noisy team extremes.
profiles=[];persist=[]
for role in ['Batter','Defense']:
 for half in ['early','late']:
  q=e[e.role.eq(role)&(pd.to_datetime(e.game_date).lt('2026-07-01') if half=='early' else pd.to_datetime(e.game_date).ge('2026-07-01'))].copy()
  features={str(team):q.team.eq(team).astype(float)*q.own_inventory.eq(1) for team in sorted(q.team.unique())}
  r=run(q,features,['attempt'],'6_57_'+role+'_'+half,omit=('inventory',));r['role']=role;r['half']=half;profiles.append(r)
 z=pd.concat(profiles).query('role==@role').pivot(index='term',columns='half',values='estimate').dropna()
 a=pearsonr(z.early,z.late);ci=a.confidence_interval()
 persist.append(dict(role=role,teams=len(z),correlation=float(a.statistic),p_value=float(a.pvalue),ci_low=float(ci.low),ci_high=float(ci.high)))
save('logs/team_profiles.csv',pd.concat(profiles,ignore_index=True));save('logs/team_persistence.csv',pd.DataFrame(persist))

# Support audit for entire portfolio, not new association searches.
sup=[]
for role in ['Batter','Defense']:
 q=e[e.role.eq(role)];s=q[q.attempt.eq(1)]
 for dim in ['actor','sector','pitch_type','count','month','review_order','home_role','starter']:
  z=q.groupby(dim,dropna=False).agg(opportunities=('attempt','size'),requests=('attempt','sum'),wins=('won_request','sum')).reset_index();z['role']=role;z['dimension']=dim;z['level']=z[dim].astype(str);sup.append(z.drop(columns=[dim]))
 for dims,name in [(['actor','sector'],'actor_sector'),(['actor','other_actor'],'actor_opponent')]:
  z=q.groupby(dims,dropna=False).agg(opportunities=('attempt','size'),requests=('attempt','sum')).reset_index();z['role']=role;z['dimension']=name;z['level']=z[dims].astype(str).agg(':'.join,axis=1);sup.append(z.drop(columns=dims))
save('logs/portfolio_support.csv',pd.concat(sup,ignore_index=True))
r=pd.concat(rows,ignore_index=True);mask=r.p_value.notna()&~r.model.str.startswith('6_57_')
r['holm_p']=np.nan;r.loc[mask,'holm_p']=multipletests(r.loc[mask,'p_value'],method='holm')[1];save('logs/missing_screen_results.csv',r)
dump('logs/decision_screen_verification.json',dict(authorized_games=1942,reserved_games=483,reserved_outcomes_accessed=False,models=r.model.nunique(),scalar_contrasts=int(mask.sum()),preserved_files=preserve(),plan_sha256=sha(OUT/'logs/decision_screen_plan.json')))
print('DONE',r.shape,flush=True)
