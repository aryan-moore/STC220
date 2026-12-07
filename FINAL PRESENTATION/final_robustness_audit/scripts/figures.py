from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
fontManager.addfont('/System/Library/Fonts/Supplemental/Arial.ttf')
plt.rcParams.update({'font.family':'Arial','font.size':12,'axes.titlesize':15,'axes.labelsize':12,
                     'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
BLUE,ORANGE,GREY='#245F78','#D96613','#777777'
out=OUT/'figures';data=[]
def finish(fig,name,caption):
 fig.text(.02,.025,caption,fontsize=10,color='#444444',va='bottom')
 for ext in ['png','pdf','svg']:fig.savefig(out/(name+'.'+ext),dpi=300,facecolor='white')
 plt.close(fig)
a=pd.read_csv(OUT/'results/matching_sensitivity.csv');inf=pd.read_csv(OUT/'results/influence_concentration.csv')
decomp=pd.read_csv(OUT/'results/composition_decompositions.csv');dist=pd.read_csv(OUT/'results/raw_weighted_covariates.csv')
labels=['F5  Original rule','F3  Minimum 3','F10  Minimum 10','M3  Wider bins, minimum 3','M5  Wider bins, minimum 5',
        'M10  Wider bins, minimum 10','I5  Three inning bands','S5  Pool score bands','IM5  Wider bins and inning bands']

fig,(ax,ar)=plt.subplots(1,2,figsize=(16,7.4),gridspec_kw={'width_ratios':[1.05,1]})
fig.subplots_adjust(left=.23,right=.98,top=.78,bottom=.19,wspace=.20)
d=a[a.role.eq('Defense')].set_index('rule').loc[[r[0] for r in RULES]].reset_index();yy=np.arange(9)
ax.plot(d.opportunity_retention*100,yy,'o',color=GREY,label='Opportunities',markersize=7)
ax.plot(d.correction_retention*100,yy,'o',color=BLUE,label='Official corrections',markersize=7)
for j,r in d.iterrows():
 ax.plot([r.correction_retention*100,r.opportunity_retention*100],[j,j],color='#BBBBBB',lw=1,zorder=0)
 color=ORANGE if j==0 else BLUE
 ar.errorbar(r.contrast,j,xerr=[[r.contrast-r.ci_low],[r.ci_high-r.contrast]],fmt='o',color=color,capsize=3,markersize=6)
 ar.text(.65,j,f'{r.contrast:+.2f}',ha='left',va='center',fontsize=11,color=color)
 if j in [0,8]:
  ax.annotate(f'{r.correction_retention*100:.1f}%',(r.correction_retention*100,j),xytext=(0,-15),textcoords='offset points',ha='center',fontsize=10,color=BLUE)
 ax.scatter(r.opportunity_retention*100,j,color=ORANGE if j==0 else GREY,s=48,zorder=4)
ax.set_yticks(yy,labels);ar.set_yticks(yy,['']*9)
for aa in [ax,ar]:aa.set_ylim(8.65,-.65);aa.grid(axis='x',alpha=.14)
ax.set_xlim(0,103);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Percent of the original defensive cohort retained')
ax.set_title('Event loss persists as comparability is relaxed',pad=18)
hh,ll=ax.get_legend_handles_labels();fig.legend(hh,ll,frameon=False,loc='upper center',bbox_to_anchor=(.53,.915),ncol=2,fontsize=11)
ar.axvspan(-6.784710894954268,-4.035026929597503,color='#E5E5E5',alpha=.6);ar.axvline(-5.409868912275885,color=GREY,ls='--',lw=1.2,label='Original overlap contrast')
ar.axvline(0,color='#999999',lw=1);ar.set_xlim(-7.2,1.65);ar.set_xlabel('Restricted one minus two, corrections per 1,000')
ar.set_title('The restricted magnitude depends on the rule',pad=18)
fig.suptitle('Defensive support sensitivity across nine predefined rules',fontsize=20,fontweight='bold',y=.975)
finish(fig,'01_matching_sensitivity','Orange marks the original rule. Gray band: original overlap 95% interval; other intervals are same-fit restricted targets.\nMinimum three games per bank throughout. All results exploratory; intervals condition on masks and preprocessing. Both roles are fully tabulated.')

fig,axs=plt.subplots(1,2,figsize=(12,6.3));fig.subplots_adjust(left=.15,right=.97,bottom=.23,top=.78,wspace=.38)
cols=['game_pk','pitcher','catcher','team'];labs=['One game','One pitcher','One catcher','One eligible team']
for ax,kind,baseline,title in zip(axs,['full','change'],[-5.409868912275885,4.970051937025491],['Full overlap contrast','Paired restriction change']):
 q=inf[inf.role.eq('Defense')&inf.quantity.eq(kind)&inf.top.eq(1)].set_index('unit').loc[cols]
 for j,r in enumerate(q.itertuples()):
  ax.plot([r.deletion_min,r.deletion_max],[j,j],color=BLUE,lw=5,solid_capstyle='round')
  ax.plot([r.deletion_min,r.deletion_max],[j,j],'|',color=BLUE,markersize=12)
  ax.text(baseline,j-.22,f'[{r.deletion_min:.2f}, {r.deletion_max:.2f}]',ha='center',fontsize=10.5,bbox=dict(facecolor='white',edgecolor='none',pad=1.5),zorder=5)
 ax.axvline(baseline,color=ORANGE,ls='--');ax.set_yticks(range(4),labs if kind=='full' else ['']*4)
 ax.set_ylim(3.5,-.8);ax.set_title(title);ax.set_xlabel('Corrections per 1,000 opportunities');ax.grid(axis='x',alpha=.12)
fig.suptitle('No single recorded cluster reverses the defensive point conclusion',fontsize=17,fontweight='bold',y=.96)
finish(fig,'02_cluster_deletion','Bars are ranges after deleting each cluster in turn, not confidence intervals. Dashed lines are the original point estimates.\nWeights and the original support mask stay fixed. These diagnostics do not refit the model or establish out-of-sample robustness.')

unified=pd.read_csv(ROOT/'abs_inventory_paper/tables/unified_outcomes.csv')
fig,axs=plt.subplots(1,3,figsize=(14.5,5.8));fig.subplots_adjust(left=.065,right=.985,bottom=.24,top=.77,wspace=.40)
for ax,(role,metric,title,unit) in zip(axs,[('Batter','request','Batting request contrast','Requests per 1,000'),('Defense','success','Defensive success contrast','Percentage points'),('Defense','yield','Defensive correction contrast','Corrections per 1,000')]):
 for j,(method,label,color) in enumerate([('raw','Raw',GREY),('overlap_geometry','Overlap target',BLUE)]):
  r=unified[unified.role.eq(role)&unified.method.eq(method)&unified.outcome.eq(metric+'_difference')].iloc[0]
  ax.errorbar(j,r.estimate,yerr=[[r.estimate-r.ci_low],[r.ci_high-r.estimate]],fmt='o',capsize=5,color=color,markersize=8)
  ax.annotate(f'{r.estimate:+.2f}',(j,r.estimate),xytext=(13,6),textcoords='offset points',ha='left',va='center',fontsize=12)
  data.append(dict(figure=3,role=role,outcome=metric,method=method,estimate=r.estimate,ci_low=r.ci_low,ci_high=r.ci_high))
 ax.axhline(0,color='#999999',lw=1);ax.set_xticks([0,1],['Raw','Overlap\ntarget']);ax.set_xlim(-.45,1.45);ax.set_title(title);ax.set_ylabel(unit);ax.grid(axis='y',alpha=.14);ax.margins(y=.25)
fig.suptitle('Raw and adjusted contrasts describe different covariate distributions',fontsize=18,fontweight='bold',y=.965)
finish(fig,'03_raw_and_adjusted','All differences are one minus two remaining. Intervals are pointwise 95% working clustered intervals.\nOverlap adjustment reweights the observed outcomes; it does not estimate the full unweighted league population or identify a causal effect.')

fig,(ax,ar)=plt.subplots(1,2,figsize=(13.5,6.3));fig.subplots_adjust(left=.08,right=.975,bottom=.24,top=.75,wspace=.30)
dd=dist[dist.role.eq('Batter')&dist.outcome.eq('request')&dist.partition.eq('inning')].copy();dd['late']=dd.level.astype(int).ge(7)
for j,(bank,color) in enumerate([(1,ORANGE),(2,BLUE)]):
 r=dd[dd.bank.eq(bank)&dd.late];vals=[100*r.raw_share.sum(),100*r.weighted_share.sum()]
 ax.bar(np.arange(2)+(j-.5)*.30,vals,width=.28,color=color,label=f'{bank} remaining')
 for k,v in enumerate(vals):ax.text(k+(j-.5)*.30,v+1,f'{v:.1f}%',ha='center',fontsize=12,fontweight='bold')
ax.set_xticks([0,1],['Raw','Overlap weighted']);ax.set_ylim(0,65);ax.set_ylabel('Batting opportunities in innings 7-9 (%)');ax.set_title('One remaining is much more common late');ax.legend(frameon=False,ncol=2,loc='upper right',fontsize=11)
dd=dist[dist.role.eq('Defense')&dist.outcome.eq('success')&dist.partition.eq('geometry_side')&dist.level.eq('Overturn-favoring proxy')]
for j,(bank,color) in enumerate([(1,ORANGE),(2,BLUE)]):
 r=dd[dd.bank.eq(bank)].iloc[0];vals=[100*r.raw_share,100*r.weighted_share]
 ar.plot([0,1],vals,'o-',color=color,label=f'{bank} remaining',lw=2,markersize=7)
 for k,v in enumerate(vals):ar.annotate(f'{v:.1f}%',(k,v),xytext=(-14 if bank==1 else 14,10 if bank==1 else -18),textcoords='offset points',ha='center',fontsize=12)
ar.set_xticks([0,1],['Raw requests','Weighted requests']);ar.set_xlim(-.30,1.30);ar.set_ylim(40,66);ar.set_ylabel('Requests on overturn-favoring geometry (%)');ar.set_title('The selected request mix changes');ar.legend(frameon=False,loc='upper right',fontsize=11)
fig.suptitle('Two descriptive explanations for the raw-to-adjusted movement',fontsize=19,fontweight='bold',y=.96)
finish(fig,'04_composition_explanation','Left: late-inning composition among batting opportunities. Right: reconstructed geometry among actual defensive requests.\nPartitions overlap and are not additive causal explanations. Geometry almost determines observed reviewed outcomes, but not unreviewed official verdicts.')
save('figure_source_data.csv',pd.DataFrame(data))
dump('logs/figure_exports.json',dict(figures=4,formats=['PNG 300 dpi','PDF','SVG'],files={str(p.relative_to(OUT)):sha(p) for p in out.glob('*') if p.suffix in ['.png','.pdf','.svg']}))
print('Exported four diagnostic figures.')
