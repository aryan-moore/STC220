"""Identification repair and one additional corner feasibility family; no tuning."""
from common import *
from models import fit
from statsmodels.stats.multitest import multipletests
dump('logs/finalist_gate_plan.json',{
 '46_repair':'Original other_actor meant pitcher for batters and batter for catchers: it nested role and made role unidentified. Use pitcher identity in both roles, actual initiator FE, identical controls. Retain invalid original fits as diagnostics.',
 '19_64':'One corner family: request by role and estimated initial error across calls, within 3 inches; cubic location and distance, remove sector dummy that defines corner. Sensitivity excludes <=0.5 inch. No causal or perceptual inference; no additional corner definitions.'})
o=pd.read_pickle(OUT/'logs/opportunities.pkl.gz');auth(o)
c=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz');auth(c)
o=o.merge(c[KEY+['challenging_player_id','person_role']],on=KEY,how='left',validate='one_to_one')
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy()
old=pd.read_csv(OUT/'logs/missing_screen_results.csv');old.loc[old.model.str.startswith('46_'),'stage']='unidentified_diagnostic'
rows=[old]
q=e[e.attempt.eq(1)&e.person_role.isin(['Batter','Catcher'])].copy();q['actor']=q.challenging_player_id
ids=q.groupby('actor').person_role.nunique();q=q[q.actor.isin(ids[ids.eq(2)].index)].copy();q['other_actor']=q.pitcher
q['catcher_role']=q.person_role.eq('Catcher').astype(float)
for sensitivity in [False,True]:
 s=q[q.margin.abs().le(3)] if sensitivity else q
 r=fit(s,{'catcher_role':s.catcher_role},['success_official'],omit=('role',),geometry='absolute',label='46_pitcher_identity'+('_near' if sensitivity else ''),stage='sensitivity' if sensitivity else 'primary');rows.append(r)
save('logs/paired_role_raw.csv',q.groupby('person_role').agg(n=('attempt','size'),wins=('won_request','sum')).reset_index())
for sensitivity in [False,True]:
 q=e[e.margin.abs().le(3)&(~e.margin.abs().le(.5) if sensitivity else True)].copy()
 for role in ['Batter','Defense']:
  s=q[q.role.eq(role)].copy()
  rows.append(fit(s,{'corner':s.corner.astype(float)},['attempt'],omit=('sector',),rich=True,label='19_corner_'+role+('_buffer' if sensitivity else ''),stage='sensitivity' if sensitivity else 'primary'))
 q=o[o.split.eq('exploration')&o.distance.abs().le(3)&(~o.distance.abs().le(.5) if sensitivity else True)].copy()
 q['actor']=q.batter;q['other_actor']=q.pitcher;q['team']=q.batting_team;q['own_inventory']=q.bat_inventory;q['other_inventory']=q.def_inventory;q['own_score']=q.bat_score-q.fld_score;q['margin']=q.distance
 rows.append(fit(q,{'corner':q.corner.astype(float)},['wrong_initial'],omit=('sector','role'),rich=True,label='64_corner_initial_error'+('_buffer' if sensitivity else ''),stage='sensitivity' if sensitivity else 'primary'))
r=pd.concat(rows,ignore_index=True);mask=r.p_value.notna()&~r.model.str.startswith('6_57_')
r['holm_p']=np.nan;r.loc[mask,'holm_p']=multipletests(r.loc[mask,'p_value'],method='holm')[1];save('logs/missing_screen_results.csv',r)
dump('logs/finalist_gate_verification.json',dict(preserved_files=preserve(),valid_new_scalar_contrasts=int(mask.sum()),reserved_outcomes_accessed=False))
print(r[r.model.str.startswith(('46_pitcher','19_','64_'))][['model','n','estimate','ci_low','ci_high','p_value','holm_p','status']].to_string(index=False))
