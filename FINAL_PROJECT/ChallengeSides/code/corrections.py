"""Execute only the fixed audit-correction comparisons in sources/corrections_analysis_plan.md."""
from core import *
from analysis import conditional,targets
from reconciliation import effects
from scipy.special import logit
from scipy.stats import beta

def jacobian(p):
 b0,b1,d0,d1=p;I=np.eye(4);g0,g1,g2,g3=I;rr=(d1/d0)/(b1/b0)
 return np.array([g0,g1,g2,g3,g1-g0,g3-g2,g1/b0-g0*b1/b0**2,g3/d0-g2*d1/d0**2,(g3-g2)-(g1-g0),rr*(g3/d1-g2/d0-g1/b1+g0/b0)])

def raw_summary(q,label='Raw_observed'):
 masks=[q.role.eq(r).to_numpy()&q.own_inventory.eq(b).to_numpy() for r in ['Batter','Defense'] for b in [2,1]];p=np.array([q.attempt[m].mean() for m in masks]);u=np.column_stack([m*(q.attempt.to_numpy()-v)/m.sum() for m,v in zip(masks,p)]);J=jacobian(p);v=effects(p);a=u@J.T;names=['bat_two','bat_one','def_two','def_one','bat_RD','def_RD','bat_RR','def_RR','RD_difference','RR_ratio'];rows=[]
 for j,name in enumerate(names):
  z=prev.interval(v[j],a[:,j],q)
  if name in ['bat_RR','def_RR','RR_ratio']:
   zz=prev.interval(np.log(v[j]),a[:,j]/v[j],q);z.update(low=np.exp(zz['low']),high=np.exp(zz['high']),p=zz['p'])
  rows.append(dict(method=label,quantity=name,**z))
 g=np.array([1,-1,-1,1])/(p*(1-p));theta=logit(p)@np.array([1,-1,-1,1]);z=prev.interval(theta,u@g,q);return rows,dict(method=label,OR_ratio=np.exp(theta),low=np.exp(z['low']),high=np.exp(z['high']),se=z['se'],working_p=z['p'])

class SliceDesign:
 def __init__(self,d,stage):
  self.d=d;groups=[]
  for n in d.names:
   s=n.split(':',1)[-1]
   if n in ['last','role_last'] or s=='intercept':group=0
   elif s.startswith('geo') or s.startswith('edge_'):group=1
   elif s.startswith('count_'):group=2
   elif s.startswith('inning_'):group=3
   elif s in ['opp_one','exhausted']:group=5
   elif s in prev.HIST or s.startswith('missing:') and s[len('missing:'):] in prev.HIST:group=6
   else:group=4
   groups.append(group)
  self.keep=np.array(groups)<=stage;self.names=[n for n,k in zip(d.names,self.keep) if k];self.pen=d.pen[self.keep]
 def transform(self,q):return self.d.transform(q)[:,self.keep]

def wild(f):
 j=f.d.names.index('role_last');keep=np.arange(len(f.b))!=j
 class Restricted:
  names=np.array(f.d.names)[keep].tolist();pen=f.d.pen[keep]
  def transform(self,z):return f.d.transform(z)[:,keep]
 null=fit(f.q,design=Restricted());X=null.x;w=null.p*(1-null.p);z=f.x[:,j];proj=np.linalg.solve(null.h,X.T@(w*z));u=(z-X@proj)*(null.y-null.p);rows=[];rng=np.random.default_rng(2201209)
 for kind in ['game_pk','team']:
  group=f.q[[kind]].copy();group['u']=u;scores=group.groupby(kind,sort=False).u.sum().to_numpy();obs=scores.sum();center=scores-scores.mean();var=center@center*len(center)/(len(center)-1);stat=obs*obs/var;B=3999;draw=(rng.choice([-1,1],(B,len(scores)))@center)**2/var;k=int((draw>=stat).sum());rows.append(dict(cluster=kind,clusters=len(scores),B=B,exceedances=k,statistic=stat,plus_one_MC_p=(k+1)/(B+1),MC_resolution=1/(B+1),binomial_tail_upper95=beta.ppf(.95,k+1,B-k) if k<B else 1,holm7_plus_one=min(1,7*(k+1)/(B+1)),holm7_tail_upper95=min(1,7*beta.ppf(.95,k+1,B-k)) if k<B else 1))
 save('wild_score_resolution_audit',rows)

def main():
 q=load();raw,rawor=raw_summary(q);save('raw_probability_effects',raw);save('raw_conditional_effect',[rawor]);d=Design(q);labels=['Raw intercepts','Geometry + edge','Plus count','Plus inning','Plus game/team/time context','Plus opponent bank','Plus prior histories (full)'];resume='--finish-only' in sys.argv;ladder=pd.read_csv(T/'adjustment_ladder_conditional.csv').query('stage < 6').to_dict('records') if resume else [];lr=pd.read_csv(T/'adjustment_ladder_probability_effects.csv').query("method != 'L6'").to_dict('records') if resume else [];base=None
 for stage,label in enumerate(labels):
  if resume and stage<6:continue
  dd=SliceDesign(d,stage);f=fit(q,design=dd,start=pd.read_csv(T/'primary_coefficients.csv').beta.to_numpy() if resume else None);r=conditional(f,'L'+str(stage));r.update(stage=stage,label=label);ladder.append(r);rr,_,_=summarize(f,weights_for(q),'L'+str(stage));lr+=rr;print(label,r['OR_ratio'],flush=True)
  if stage==6:base=f
  save('adjustment_ladder_conditional',ladder);save('adjustment_ladder_probability_effects',lr)
 check=pd.read_csv(T/'regression_probability_effects.csv');a=check[check.method.eq('Regression_full_role')].set_index('quantity').estimate;b=pd.DataFrame(lr);b=b[b.method.eq('L6')].set_index('quantity').estimate;assert np.max(abs(a-b))<1e-8
 # Exact descriptive inning decomposition and history composition.
 inn=q.groupby(['role','own_inventory','inning']).attempt.agg(['size','sum','mean']).reset_index().rename(columns={'size':'opportunities','sum':'requests','mean':'rate'});inn['bank_inning_share']=inn.opportunities/inn.groupby(['role','own_inventory']).opportunities.transform('sum');save('raw_inning_distribution',inn);dec=[]
 for role in ['Batter','Defense']:
  z=inn[inn.role.eq(role)];two=z[z.own_inventory.eq(2)].set_index('inning').sort_index();one=z[z.own_inventory.eq(1)].set_index('inning').sort_index();w2=two.bank_inning_share.to_numpy();w1=one.bank_inning_share.to_numpy();r2=two.rate.to_numpy();r1=one.rate.to_numpy();pool=(two.opportunities.to_numpy()+one.opportunities.to_numpy());pool=pool/pool.sum();within=((w1+w2)/2*(r1-r2)).sum();composition=((r1+r2)/2*(w1-w2)).sum();rawdiff=w1@r1-w2@r2;assert abs(rawdiff-within-composition)<1e-12
  dec.append(dict(role=role,raw_two=w2@r2,raw_one=w1@r1,raw_RD=rawdiff,symmetric_within_inning_component=within,symmetric_composition_component=composition,pooled_inning_standardized_two=pool@r2,pooled_inning_standardized_one=pool@r1,pooled_inning_RD=pool@(r1-r2),pooled_inning_RR=(pool@r1)/(pool@r2),innings_one_rate_lower=int((r1<r2).sum())))
 save('inning_decomposition',dec)
 history=[]
 for (role,bank),z in q.groupby(['role','own_inventory']):history.append(dict(role=role,bank=bank,n=len(z),requests=z.attempt.sum(),prior_review_n=int(z.since_review_opportunities.ge(0).sum()),never_reviewed_share=z.since_review_opportunities.lt(0).mean(),zero_prior_success_share=z.own_successes.eq(0).mean(),mean_inning=z.inning.mean(),mean_prior_successes=z.own_successes.mean(),mean_prior_opportunities=z.opportunities_before.mean()))
 save('history_composition',history)
 reviewed=q.since_review_opportunities.ge(0).to_numpy();rr,_,_=summarize(base,weights_for(q,reviewed),'Full_model_prior_review_target');save('prior_review_target_effects',rr);ret=[]
 for (role,bank),z in q.assign(retained=reviewed).groupby(['role','own_inventory']):ret.append(dict(role=role,bank=bank,n=len(z),requests=z.attempt.sum(),retained_n=int(z.retained.sum()),retained_requests=int(z.loc[z.retained,'attempt'].sum()),opportunity_retention=z.retained.mean(),request_retention=z.loc[z.retained,'attempt'].sum()/z.attempt.sum(),reviewed_zero_success_rows=int((z.retained&z.own_successes.eq(0)).sum())))
 save('prior_review_target_retention',ret);rr,ro=raw_summary(q[reviewed].reset_index(drop=True),'Raw_prior_review_rows');save('prior_review_observed_effects',rr)
 # Check the screen independently from appearance medians in the authorized exploration-only cache.
 events=pd.read_pickle(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');split=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv');reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk']);assert not set(events.game_pk)&reserved;events=events[events.game_pk.isin(set(q.game_pk))].copy();assert set(events.game_pk)==set(q.game_pk)
 med=events.groupby(['game_pk','pitcher']).release_speed.median().rename('median_speed').reset_index();z=q[K+['pitcher','attempt','role','own_inventory']].merge(med,on=['game_pk','pitcher'],how='left',validate='many_to_one');flag=z.median_speed.lt(75);ids=read_identities=pd.read_csv(T/'verified_player_identities.csv');audit=pd.read_csv(ROOT/'FINAL_PROJECT/IndependentAudit/results/lowspeed_flagged_appearances.csv');ids=ids.merge(pd.read_csv(ROOT/'FINAL_PROJECT/IndependentAudit/results/lowspeed_flagged_pitchers.csv')[['pitcher','pa']],on='pitcher',validate='one_to_one');ids['identified_position_player']=ids.primary_position.ne('P')&ids.pa.ge(10);assert (ids.identified_position_player==ids.pa.ge(10)).all();pos=set(ids.loc[ids.identified_position_player,'pitcher']);drop=flag&z.pitcher.isin(pos);assert flag.sum()==320 and drop.sum()==240 and q.loc[drop.to_numpy(),'attempt'].sum()==0
 # Independently observed batter PA counts in exploration events support the 30 identities, without any new database query.
 observed=events[events.batter.isin(pos)].groupby('batter')[['game_pk','at_bat_number']].apply(lambda x:x.drop_duplicates().shape[0]);ids['exploration_observed_batter_PAs']=ids.pitcher.map(observed).fillna(0).astype(int);save('eligibility_identity_evidence',ids);save('position_player_excluded_records',z.loc[drop]);save('legitimate_pitcher_screen_records',z.loc[flag&~drop]);qq=q[~drop.to_numpy()].reset_index(drop=True);f=fit(qq);save('verified_position_player_sensitivity',[conditional(f,'exclude_240_identified_position_player_calls')]);rr,_,_=summarize(f,weights_for(qq),'Exclude_identified_position_players');save('verified_position_player_probability_effects',rr);dump('correction_data_checks',dict(analytical_rows=len(q),games=q.game_pk.nunique(),teams=q.team.nunique(),low_speed_rows=int(flag.sum()),identified_position_player_calls=int(drop.sum()),position_player_requests=int(q.loc[drop.to_numpy(),'attempt'].sum()),legitimate_pitcher_calls=int((flag&~drop).sum()),legitimate_pitcher_requests=int(q.loc[(flag&~drop).to_numpy(),'attempt'].sum()),position_player_ids=len(pos),official_identity_records=len(ids),reserved_outcomes_read=False,raw_database_opened=False))
 wild(base);print('Correction models complete',flush=True)
if __name__=='__main__':main()
