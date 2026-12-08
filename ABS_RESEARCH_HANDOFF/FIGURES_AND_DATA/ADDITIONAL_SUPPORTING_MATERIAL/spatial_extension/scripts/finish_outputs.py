"""Finish declared descriptive checks and figures from the frozen fitted models.

No new model, threshold, player search, or reserved-game outcome is used.
"""
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize,TwoSlopeNorm
from matplotlib.patches import Rectangle

NAVY='#174660';ORANGE='#C36D34';GREY='#6E7881'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white'})

def cross_role():
 packs={r:np.load(R/f'primary_cluster_scores_{r}.npz') for r in ROLES};est={};sums={}
 for r,p in packs.items():
  keys=list(p['keys']);k=len(keys);v=np.zeros(2*k)
  for key,sign in [('region_3',1),('region_2',-1)]:v[k+keys.index(key)]=sign;v[keys.index(key)]=-sign
  est[r]=float(p['values']@v)
 for group in ['game','actor','team','game_team']:
  ids=sorted(set(packs['Batter']['ids_'+group])|set(packs['Defense']['ids_'+group]));lookup={v:i for i,v in enumerate(ids)};a=np.zeros((len(ids),1))
  for r,sign in [('Defense',1),('Batter',-1)]:
   p=packs[r];keys=list(p['keys']);k=len(keys);v=np.zeros(2*k)
   for key,s in [('region_3',1),('region_2',-1)]:v[k+keys.index(key)]=s;v[keys.index(key)]=-s
   a[[lookup[x] for x in p['ids_'+group]],0]+=sign*(p['sum_'+group]@v)
  sums[group]=a
 row=inference([est['Defense']-est['Batter']],sums)[0]
 row.update(contrast='Defense minus batting: (clear-minus-borderline difference in one-minus-two request probabilities)',scope='Different role-specific empirical opportunity targets; descriptive, with aligned shared-game/team/actor covariance.')
 save('cross_role_comparison',pd.DataFrame([row]))

def case():
 q=load('Defense');rows=[];diffs=[];totals=[]
 for label,m in [('Hunter Feduccia',q.catcher.eq(676439)),('Other catchers',q.catcher.ne(676439))]:
  s=q.loc[m].copy()
  for b in [1,2]:
   a=s[s.own_inventory.eq(b)];totals.append(dict(catcher=label,bank=b,n=len(a),games=a.game_pk.nunique(),catcher_requests=int(a.catcher_attempt.sum()),pitcher_requests=int(a.pitcher_attempt.sum()),all_defensive_requests=int(a.attempt.sum())))
  for name,mask in [('Call-favoring: M<-1',s.M.lt(-1)),('Borderline: |M|<=1',s.M.between(-1,1)),('Overturn-favoring: M>1',s.M.gt(1))]:
   rs,rd,_=raw_pair(s,mask,'catcher_attempt',only_game=label=='Hunter Feduccia')
   for row in rs:rows.append(dict(catcher=label,region=name,**row))
   diffs.append(dict(catcher=label,region=name,**rd))
 save('catcher_case_rates',pd.DataFrame(rows));save('catcher_case_differences',pd.DataFrame(diffs));save('catcher_case_totals',pd.DataFrame(totals))
 return pd.DataFrame(rows)

def coverage():
 out=[];cv=[]
 for role in ROLES:
  q=load(role);a=pd.read_csv(R/f'target_support_{role}.csv');s=a[a.kind.eq('spatial')];good=set(s.loc[s.supported,'key']);mask=q.spatial_cell.map(lambda v: f's_{v//16}_{v%16}' in good if v>=0 else False).to_numpy()
  # Independently verify the aggregate from the published cell table.
  assert mask.sum()==s.loc[s.supported,'pooled_n'].sum()
  for name,m in [('All eligible',np.ones(len(q),bool)),('Inside displayed grid',q.spatial_cell.ge(0)),('Supported grid cells',mask)]:
   x=q.loc[m];out.append(dict(role=role,display=name,opportunities=len(x),requests=int(x.attempt.sum()),official_overturns=int(x.won_request.sum()),opportunity_pct=100*len(x)/len(q),request_pct=100*x.attempt.sum()/q.attempt.sum(),overturn_pct=100*x.won_request.sum()/q.won_request.sum(),supported_cells=int(s.supported.sum()) if name=='Supported grid cells' else np.nan))
  a=pd.read_csv(R/f'cv_{role}.csv')
  for spec,x in a.groupby('spec'):cv.append(dict(role=role,spec=spec,n=int(x.n.sum()),logloss=float(np.average(x.logloss,weights=x.n)),brier=float(np.average(x.brier,weights=x.n))))
 save('display_coverage',pd.DataFrame(out));save('cv_aggregate',pd.DataFrame(cv))

def finish(fig,name,caption):
 F.mkdir(exist_ok=True);fig.text(.025,.018,caption,va='bottom',ha='left',fontsize=9,color='#3D4449',linespacing=1.45)
 for suffix in ['pdf','svg','png']:fig.savefig(F/(name+'.'+suffix),dpi=220,bbox_inches='tight',pad_inches=.12)
 plt.close(fig)

def maps(adjusted=False):
 fig,axs=plt.subplots(2,3,figsize=(13,9.6));prob=LinearSegmentedColormap.from_list('prob',['#FFFFFF','#92B0C0',NAVY]);prob.set_bad('#E0E2E4');div=LinearSegmentedColormap.from_list('diff',[NAVY,'#FFFFFF',ORANGE]);div.set_bad('#E0E2E4')
 images=[];diffim=None
 for rr,role in enumerate(ROLES):
  rates=pd.read_csv(R/f'{"adjusted" if adjusted else "raw"}_rates_{role}.csv');diff=pd.read_csv(R/f'{"adjusted" if adjusted else "raw"}_differences_{role}.csv')
  if adjusted:rates=rates[rates.spec.eq('primary')];diff=diff[diff.spec.eq('primary')]
  rates=rates[rates.kind.eq('spatial')];diff=diff[diff.kind.eq('spatial')]
  for cc,bank in enumerate([2,1,None]):
   ax=axs[rr,cc];x=diff if bank is None else rates[rates.bank.eq(bank)];arr=np.full((len(ZE)-1,len(XE)-1),np.nan)
   for _,r in x.iterrows():
    if r.supported:arr[int(r.zb),int(r.xb)]=100*r.estimate
   im=ax.pcolormesh(XE,ZE,arr,cmap=div if bank is None else prob,norm=TwoSlopeNorm(vmin=-40,vcenter=0,vmax=40) if bank is None else Normalize(0,70),shading='flat',rasterized=True)
   if bank is None:
    diffim=im
    for _,r in x.iterrows():
     if r.supported and (not np.isfinite(r.ci_low) or r.ci_low<=0<=r.ci_high):ax.add_patch(Rectangle((XE[int(r.xb)],ZE[int(r.zb)]),.25,.125,facecolor='none',hatch='..',edgecolor='#8C9398',linewidth=0))
   else:images.append(im)
   ax.add_patch(Rectangle((-1,0),2,1,fill=False,edgecolor='#151C20',lw=1.4));ax.set_aspect(1.6);ax.set_xlim(XE[0],XE[-1]);ax.set_ylim(ZE[0],ZE[-1]);ax.set_xticks([-1,0,1],['Outside edge','Center','Inside edge']);ax.set_yticks([0,.5,1],['Zone bottom','Midpoint','Zone top']);ax.tick_params(labelsize=9)
   ax.set_title(('Batting' if role=='Batter' else 'Defense')+': '+('One minus two' if bank is None else ('Two' if bank==2 else 'One')+' remaining'),fontsize=12)
   if cc:ax.set_yticklabels([])
 fig.suptitle(('Adjusted' if adjusted else 'Observed raw')+' request probability per eligible called pitch',fontsize=17,y=.99)
 fig.subplots_adjust(top=.90,bottom=.27,left=.09,right=.96,wspace=.10,hspace=.30)
 c1=fig.add_axes([.15,.195,.44,.016]);fig.colorbar(images[0],cax=c1,orientation='horizontal',label='Challenge probability (%)',ticks=[0,10,30,50,70]);c2=fig.add_axes([.72,.195,.23,.016]);fig.colorbar(diffim,cax=c2,orientation='horizontal',label='Difference (percentage points)',ticks=[-40,-20,0,20,40])
 finish(fig,'02_adjusted_spatial_probabilities' if adjusted else '01_raw_spatial_probabilities','Exploratory; batting n=58,503 original called strikes; defense n=129,786 original called balls. Denominator: eligible opportunities, not requests.\nGray: fewer than 20 opportunities or five games at either availability. Dots: 95% pointwise CI includes zero or raw interval unavailable; no simultaneous claims.\n'+('Adjusted: same pooled empirical covariates within each cell, primary request model. ' if adjusted else 'Raw: state-specific observed pitch distributions within each cell. ')+'Common scales across both maps.\nSupported cells cover 98.7% of batting calls / 91.4% of requests; 50.4% of defensive calls / 85.4% of requests. Models use all calls; coverage is tabulated.\nStance-mirrored horizontal position / half-plate width; normalized height. Outline is the reported 17-inch rectangle, not the official ABS boundary.')

def curves():
 fig,axs=plt.subplots(2,2,figsize=(12,9.5),sharex='col')
 for c,role in enumerate(ROLES):
  a=pd.read_csv(R/f'adjusted_rates_{role}.csv');a=a[a.spec.eq('primary')&a.kind.eq('curve')].sort_values('center');r=pd.read_csv(R/f'raw_rates_{role}.csv');r=r[r.kind.eq('curve')&r.supported].sort_values('center')
  for bank,col in [(2,NAVY),(1,ORANGE)]:
   x=a[a.bank.eq(bank)];axs[0,c].plot(x.center,x.estimate*100,color=col,lw=2,label=f'{bank} remaining: adjusted');axs[0,c].fill_between(x.center,x.ci_low*100,x.ci_high*100,color=col,alpha=.15);raw=r[r.bank.eq(bank)];axs[0,c].plot(raw.center,raw.estimate*100,color=col,lw=1,ls=':',label=f'{bank} remaining: raw')
  d=pd.read_csv(R/f'adjusted_differences_{role}.csv');d=d[d.kind.eq('curve')].sort_values('center');x=d[d.spec.eq('primary')];axs[1,c].plot(x.center,x.estimate*100,color=NAVY,lw=2,label='Primary location interactions');axs[1,c].fill_between(x.center,x.ci_low*100,x.ci_high*100,color=NAVY,alpha=.15);x=d[d.spec.eq('additive')];axs[1,c].plot(x.center,x.estimate*100,color=GREY,ls='--',label='No availability × location terms')
  axs[0,c].set_title('Batting: original called strikes' if role=='Batter' else 'Defense: original called balls');axs[0,c].set_ylim(0,85);axs[1,c].set_ylim(-40,7);axs[1,c].axhline(0,color='#555555',lw=.8)
  for ax in axs[:,c]:ax.axvline(0,color='#555555',lw=.8);ax.grid(axis='y',alpha=.2)
  axs[1,c].set_xlabel('Reconstructed challenger-oriented margin M (inches)\nPositive favors overturn; zero is modeled ball-center boundary',fontsize=10)
 axs[0,0].set_ylabel('Request probability (%)');axs[1,0].set_ylabel('One minus two (percentage points)');axs[0,0].legend(fontsize=9,loc='upper left',frameon=False);axs[1,0].legend(fontsize=9,loc='lower left',frameon=False)
 fig.suptitle('Availability differences are larger where request probability is higher',fontsize=16,y=.99);fig.tight_layout(rect=[0,.15,1,.96],h_pad=1.7)
 finish(fig,'03_signed_distance_curves','Fixed +/-0.5-inch windows; overlapping windows are correlated. Shading: primary pointwise 95% working clustered CIs, not simultaneous bands.\nAdjusted curves average both availability predictions over the same observed covariates in each window. Only availability changes, not pitch geometry.\nThe dashed comparator permits probability-gap variation from the logistic link and context composition without availability-by-location terms.\nReconstructed geometry is not an official ruling or players\' private confidence. Games were previously explored; no causal interpretation.')

def case_figure(a):
 fig,axs=plt.subplots(1,2,figsize=(12,6.8),sharey=True);regions=a.region.drop_duplicates().tolist()
 for ax,label in zip(axs,['Hunter Feduccia','Other catchers']):
  for bank,col,dx in [(2,NAVY,-.075),(1,ORANGE,.075)]:
   x=a[a.catcher.eq(label)&a.bank.eq(bank)].set_index('region').loc[regions];yy=x.estimate.to_numpy()*100;lo=(x.estimate-x.ci_low).to_numpy()*100;hi=(x.ci_high-x.estimate).to_numpy()*100
   ax.errorbar(np.arange(3)+dx,yy,yerr=np.vstack([lo,hi]),fmt='o-',color=col,capsize=4,lw=1.5,label=f'{bank} remaining')
   for i,(_,row) in enumerate(x.iterrows()):ax.text(i+dx,(-6 if bank==2 else -11),f'{int(row.requests)}/{int(row.n)}',ha='center',va='top',fontsize=9,color=col)
  ax.set_xticks(range(3),['Call-favoring\nM < -1','Borderline\n|M| ≤ 1','Overturn-favoring\nM > 1']);ax.tick_params(axis='x',pad=34,labelsize=10);ax.set_ylim(0,105);ax.grid(axis='y',alpha=.2);ax.set_title(label);ax.legend(frameon=False,fontsize=10,loc='upper left')
 axs[0].set_ylabel('Catcher-initiated request probability (%)');fig.suptitle('An actual catcher case: Hunter Feduccia, with opportunity denominators',fontsize=15,y=.99);fig.subplots_adjust(top=.87,bottom=.37,left=.08,right=.98,wspace=.12)
 totals=pd.read_csv(R/'catcher_case_totals.csv');s=totals[totals.catcher.eq('Hunter Feduccia')]
 finish(fig,'04_feduccia_case','Counts below each panel: catcher requests / all eligible defensive opportunities while receiving (blue: two; orange: one).\nFeduccia: '+f'{int(s.n.sum()):,} opportunities, {int(s.catcher_requests.sum())} catcher requests, {int(s.pitcher_requests.sum())} pitcher requests (excluded from this outcome). '+'CIs: games for him; working cluster candidates for peers.\nPreselected because of the existing verified case, not a favorable new pattern. Individual estimates are descriptive, sparse and unadjusted.\nJuly 30, 2026: TB–TEX, top 7, tied 2–2; Matz to Langford, 3–2, one remaining. Feduccia changed ball four to strike three.\nThat pitch has reconstructed M=+0.035 inches and fails the old fine comparison rule. It illustrates the rule, not an individual scarcity effect.')

def main():
 cross_role();a=case();coverage();maps(False);maps(True);curves();case_figure(a)
 print('Finished cross-role, case, coverage, internal model comparison and four figures.')
if __name__=='__main__':main()
