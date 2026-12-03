from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties,fontManager
fontManager.addfont('/System/Library/Fonts/Supplemental/Arial.ttf')
plt.rcParams.update({'font.family':'Arial','font.size':16,'axes.titlesize':20,'axes.labelsize':17,'xtick.labelsize':15,'ytick.labelsize':15,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
BLUE='#245F78';ORANGE='#D96613';GREY='#666666'
a=pd.read_csv(PAPER/'tables/unified_outcomes.csv');a=a[a.method.eq('overlap_geometry')];b=pd.read_csv(OUT/'tables/bridge_results.csv');tot=pd.read_csv(OUT/'tables/retention_totals.csv');geo=pd.read_csv(OUT/'tables/geometry_selection.csv');data=[]
figdir=OUT/'figures';figdir.mkdir(exist_ok=True)
def state(role,name,bank):return a[a.role.eq(role)&a.outcome.eq(name+'_'+('one' if bank==1 else 'two'))].iloc[0]
def add(fig,panel,role,label,x,r,n=None,target='Primary covariate overlap'):
 data.append(dict(figure=fig,panel=panel,role=role,series=label,x=x,estimate=float(r['estimate']),ci_low=r.get('ci_low',np.nan),ci_high=r.get('ci_high',np.nan),n=n if n is not None else r.get('n',np.nan),units=r.get('units','percent'),target=target,source=r.get('source','abs_inventory_paper/tables/unified_outcomes.csv')))
def finish(fig,stem,caption):
 fig.text(.015,.02,caption,fontsize=12,color='#444444');fig.tight_layout(rect=[0,.12,1,.96])
 for ext in ['svg','pdf','png']:fig.savefig(figdir/(stem+'.'+ext),dpi=300,facecolor='white')
 plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(11,5.5))
for ax,role,color in zip(axs,['Batter','Defense'],[BLUE,ORANGE]):
 rr=[state(role,'request',k) for k in [1,2]];y=np.array([r.estimate for r in rr]);lo=np.array([r.ci_low for r in rr]);hi=np.array([r.ci_high for r in rr])
 ax.errorbar([1,2],y,yerr=[y-lo,hi-y],fmt='o-',capsize=5,lw=2.3,color=color,markersize=8);ax.set_xticks([1,2],['One left','Two left']);ax.set_xlim(.6,2.4);ax.set_ylim(0,80);ax.set_title('Batting' if role=='Batter' else 'Defense');ax.set_ylabel('Requests per 1,000 opportunities');ax.grid(axis='y',alpha=.15)
 for k,r in zip([1,2],rr):
  ax.annotate(f'{r.estimate:.1f}',(k,r.estimate),xytext=(0,22),textcoords='offset points',ha='center',fontsize=16,fontweight='bold');add(1,'request',role,'one' if k==1 else 'two',k,r)
finish(fig,'01_challenge_rates','Standardized rates with 95% clustered confidence intervals. Exploratory associations, not causal effects.')

fig,axs=plt.subplots(1,3,figsize=(18,5.6))
for ax,(name,title,unit,ylim) in zip(axs,[('request','Challenge requests','per 1,000 opportunities',70),('success','Conditional success','overturns per 100 challenges',75),('yield','Successful corrections','per 1,000 opportunities',33)]):
 for role,color,off in [('Batter',BLUE,-.025),('Defense',ORANGE,.025)]:
  rr=[state(role,name,k) for k in [1,2]];y=np.array([r.estimate for r in rr]);lo=np.array([r.ci_low for r in rr]);hi=np.array([r.ci_high for r in rr]);ax.errorbar(np.array([1,2])+off,y,yerr=[y-lo,hi-y],fmt='o-',color=color,capsize=4,lw=2.3,markersize=8,label='Batting' if role=='Batter' else 'Defense')
  for k,r in zip([1,2],rr):add(2,name,role,'one' if k==1 else 'two',k,r)
 ax.set_title(title);ax.set_ylabel(unit);ax.set_xticks([1,2],['One left','Two left']);ax.set_xlim(.6,2.4);ax.set_ylim(0,ylim);ax.grid(axis='y',alpha=.16)
axs[0].legend(frameon=False,loc='upper left',fontsize=15)
finish(fig,'02_frequency_success_corrections','Same opportunity weights for requests and corrections. Conditional success = weighted corrections / weighted requests.\nMarginal 95% clustered intervals. All observations were previously explored.')

methods=['full_overlap','full_fit_matched_target','matched_refit_overlap','strict_cell_weighting'];labs=['Full population\noriginal overlap','Shared rows\nsame full fit','Shared rows\nrefitted overlap','Shared rows\nstrict cell weights']
fig,(ax,ar)=plt.subplots(1,2,figsize=(13,6.0),gridspec_kw={'width_ratios':[1.25,1]})
for j,(m,label) in enumerate(zip(methods,labs)):
 r=b[b.role.eq('Defense')&b.method.eq(m)&b.outcome.eq('yield_difference')].iloc[0];ax.errorbar(r.estimate,j,xerr=[[r.estimate-r.ci_low],[r.ci_high-r.estimate]],fmt='o',color=ORANGE,capsize=4,markersize=8);add(3,'yield_bridge','Defense',m,j,{**r.to_dict(),'source':'abs_poster_final/tables/bridge_results.csv'},n=r.target_n,target=m)
 ax.annotate(f'{r.estimate:.2f}',(r.estimate,j),xytext=(7,9),textcoords='offset points',fontsize=14)
ax.set_yticks(range(4),labs);ax.invert_yaxis();ax.set_xlim(-7.4,1);ax.axvline(0,lw=1,color='#999999');ax.set_xlabel('One minus two, corrections per 1,000');ax.set_title('Defensive yield comparison',fontsize=20);ax.grid(axis='x',alpha=.15)
r=tot[tot.role.eq('Defense')].iloc[0];values=[r.retained/r.n,r.requests_retained/r.requests,r.corrections_retained/r.corrections];ns=[r.retained,r.requests_retained,r.corrections_retained];den=[r.n,r.requests,r.corrections]
bars=ar.bar(range(3),np.array(values)*100,color=[GREY,ORANGE,BLUE],width=.6)
for k,(bar,v,num,total) in enumerate(zip(bars,values,ns,den)):
 ar.text(k,v*100+3,f'{100*v:.1f}%',ha='center',fontweight='bold',fontsize=19);add(3,'retention','Defense',['Opportunities','Requests','Corrections'][k],k,dict(estimate=100*v,source='abs_poster_final/tables/retention_totals.csv'),n=int(total),target='Strict common support')
ar.set_xticks(range(3),['Opportunities','Reviews','Corrections']);ar.set_ylim(0,105);ar.set_ylabel('Percent retained');ar.set_title('What strict matching retains',fontsize=20);ar.grid(axis='y',alpha=.15)
finish(fig,'03_matching_discrepancy','Shared rows = the strict common-support sample. Holding the full fitted function fixed changes the target without refitting it.\nRefitted overlap and cell weighting use the same rows but different weights. Intervals condition on selected support.')

fig,axs=plt.subplots(1,2,figsize=(12,5.5));groups=['Favors original call in reconstruction','Favors overturn in reconstruction'];short=['Original-call side','Overturn side']
for j,(role,color,off) in enumerate([('Batter',BLUE,-.18),('Defense',ORANGE,.18)]):
 rr=[geo[geo.role.eq(role)&geo.geometry_side.eq(g)].iloc[0] for g in groups];share=[r.population_share*100 for r in rr];ret=[r.retained_fraction*100 for r in rr]
 for ax,vals,panel in zip(axs,[share,ret],['population_share','within_geometry_retention']):
  bars=ax.bar(np.arange(2)+off,vals,width=.32,color=color,label='Batting' if role=='Batter' else 'Defense')
  for k,(bar,v,r) in enumerate(zip(bars,vals,rr)):
   ax.text(bar.get_x()+bar.get_width()/2,v+2,f'{v:.1f}%',ha='center',fontsize=15,fontweight='bold');add(4,panel,role,groups[k],k,dict(estimate=v,source='abs_poster_final/tables/geometry_selection.csv'),n=r.n,target='Observed geometry groups')
for ax in axs:ax.set_xticks([0,1],short);ax.set_ylim(0,108);ax.grid(axis='y',alpha=.15)
axs[0].set_title('Which opportunities are common?');axs[0].set_ylabel('Share of all opportunities (%)');axs[0].legend(frameon=False,fontsize=14,loc='upper right');axs[1].set_title('Which opportunities survive?');axs[1].set_ylabel('Within-group retention (%)')
finish(fig,'04_geometry_and_retention','Groups use signed distance to a reconstructed ABS boundary. Positive distance favors an overturn in that reconstruction.\nGeometry is estimated for unreviewed calls. Actual successful corrections come only from official review outcomes.')
profiles=pd.read_csv(OUT/'tables/profile_summary.csv');cc=profiles[profiles.role.eq('Defense')&profiles.dimension.eq('count_label')];first=cc[cc.group.eq('0-0')].iloc[0]
den=[int(cc.corrections.sum()),int(cc.corrections_retained.sum())];num=[int(first.corrections),int(first.corrections_retained)];pct=np.array(num)/np.array(den)*100
fig,ax=plt.subplots(figsize=(11,5.5))
ax.barh([0,1],pct,color=ORANGE,height=.5,label='0–0 count');ax.barh([0,1],100-pct,left=pct,color=BLUE,height=.5,label='Other counts')
for j,(v,n,N) in enumerate(zip(pct,num,den)):
 ax.text(v/2,j,f'{v:.1f}%',ha='center',va='center',color='white',fontweight='bold',fontsize=21);ax.text(101,j,f'{n:,} / {N:,}',va='center',fontsize=16);add(5,'count_composition','Defense',['All observed corrections','Retained corrections'][j],j,dict(estimate=v,source='abs_poster_final/tables/profile_summary.csv'),n=N,target='Observed successful defensive reviews')
ax.set_yticks([0,1],['All observed\ncorrections','Retained\ncorrections']);ax.invert_yaxis();ax.set_xlim(0,129);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Percent of successful defensive reviews');ax.set_title('Matching concentrates corrections on the first pitch');ax.legend(frameon=False,loc='center',bbox_to_anchor=(.45,.5),ncol=2,fontsize=16);ax.spines[['left','top','right']].set_visible(False)
finish(fig,'05_count_composition','Counts describe actual official overturns. The 0–0 share rises from 26.8% to 91.4% after the shared-cell restriction.\nThis is a selection diagnostic, not a newly established behavioral effect.')
save('figure_source_data.csv',pd.DataFrame(data));dump('logs/figure_export.json',dict(figures=5,formats=['SVG','PDF','300dpi PNG'],fifth_figure=True,reason='Verified count-composition shift:181/198 retained versus482/1799 original successful defensive reviews are0-0. No extra models or hypothesis search.'))
print('Exported five figures in SVG, PDF and 300dpi PNG')
