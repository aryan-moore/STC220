from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','font.family':'DejaVu Sans'})
BLUE='#176a8b';ORANGE='#b15928';GREY='#858585'
a=pd.read_csv(OUT/'tables/unified_three_outcomes.csv');d=pd.read_csv(OUT/'tables/accounting_decomposition.csv');legacy=pd.read_csv(OUT/'tables/legacy_reproduction.csv');ret=pd.read_csv(OUT/'tables/common_support_retention.csv')
figdir=OUT/'figures';figdir.mkdir(exist_ok=True)
def finish(fig,name,caption):
 fig.text(.02,.015,caption,fontsize=8,color='#444444');fig.tight_layout(rect=[0,.085,1,.94])
 for ext in ['png','svg']:fig.savefig(figdir/(name+'.'+ext),dpi=220,facecolor='white')
 plt.close(fig)
fig,axs=plt.subplots(2,3,figsize=(12,7));fig.suptitle('Inventory and the three outcome denominators',x=.02,ha='left',fontweight='bold')
for j,role in enumerate(['Batter','Defense']):
 for k,(outcome,title,unit) in enumerate([('request','Review requests','per 1,000 opportunities'),('success','Conditional overturn success','per 100 challenges'),('yield','Successful correction yield','per 1,000 opportunities')]):
  ax=axs[j,k]
  for method,off,color in [('raw',-.07,GREY),('overlap_geometry',.07,BLUE)]:
   r=a[a.role.eq(role)&a.method.eq(method)&a.outcome.eq(outcome)].iloc[0]
   xx=np.array([0,1])+off;yy=np.array([r.one,r.two]);lo=np.array([r.one_low,r.two_low]);hi=np.array([r.one_high,r.two_high])
   ax.errorbar(xx,yy,yerr=[yy-lo,hi-yy],fmt='o-',lw=1.5,capsize=3,color=color)
  ax.set_xticks([0,1],['One left','Two left']);ax.set_xlim(-.3,1.3);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.16);ax.set_title(role+': '+title,fontsize=11);ax.set_ylabel(unit)
fig.legend([Line2D([0],[0],color=GREY,marker='o'),Line2D([0],[0],color=BLUE,marker='o')],['Raw','Context + geometry overlap target'],loc='upper right',ncol=2,frameon=False,bbox_to_anchor=(.99,.985))
finish(fig,'01_three_outcomes','Pointwise 95% clustered intervals. Raw and weighted targets differ. Selected success uses weighted challenges as its denominator.\nAll data exploratory; realized corrections measure changed calls, not the share of all incorrect calls corrected.')

methods=['raw','overlap_geometry','overlap_context','overlap_history','exact_common_cells'];names=['Raw','Overlap: geometry','Overlap: context','Overlap: history subset','Strict shared cells'];groups=[(m,r) for m in methods for r in ['Batter','Defense']]
fig,axs=plt.subplots(1,3,figsize=(13,7));fig.suptitle('One versus two remaining: contrast and target-population sensitivity',x=.02,ha='left',fontweight='bold')
for k,(outcome,title) in enumerate([('request','Requests per 1,000 opportunities'),('success','Success difference (percentage points)'),('yield','Corrections per 1,000 opportunities')]):
 ax=axs[k]
 for j,(method,role) in enumerate(groups):
  r=a[a.role.eq(role)&a.method.eq(method)&a.outcome.eq(outcome)].iloc[0];ax.errorbar(r.difference,j,xerr=[[r.difference-r.ci_low],[r.ci_high-r.difference]],fmt='o',capsize=3,color=BLUE if role=='Batter' else ORANGE)
 ax.axvline(0,color='#888888',lw=.9);ax.invert_yaxis();ax.set_title(title,fontsize=10);ax.grid(axis='x',alpha=.16);ax.set_yticks(range(len(groups)),[(names[methods.index(m)]+' · '+('batting' if r=='Batter' else 'defense')) if k==0 else '' for m,r in groups]);ax.set_xlabel('One minus two')
finish(fig,'02_target_sensitivity','Pointwise 95% clustered intervals; primary six-test Holm results are tabulated. History and matching restrictions change the target population.\nDifferences across methods are not new causal effects or independent replications.')

fig,axs=plt.subplots(1,2,figsize=(10,5.7));fig.suptitle('Accounting for the correction-yield difference',x=.02,ha='left',fontweight='bold')
for ax,role in zip(axs,['Batter','Defense']):
 r=d[d.role.eq(role)&d.method.eq('overlap_geometry')].iloc[0];f=r.frequency_component_per1000;s=r.accuracy_component_per1000;net=r.net_yield_per1000
 ax.bar(0,f,color=BLUE,width=.6);ax.bar(1,s,bottom=f,color=ORANGE,width=.6);ax.plot([.3,.7],[f,f],color='#777777',lw=1);ax.plot([1.3,1.7],[net,net],color='#777777',lw=1)
 ax.errorbar(2,net,yerr=[[net-r.net_low],[r.net_high-net]],fmt='o',color='#222222',capsize=5);ax.axhline(0,color='#888888',lw=.8);ax.set_xticks([0,1,2],['Frequency\ncomponent','Success\ncomponent','Net yield\ndifference']);ax.set_title(role);ax.set_ylabel('Corrections per 1,000 opportunities');ax.grid(axis='y',alpha=.16)
 ax.set_ylim(-10.2,.6);ax.set_xlim(-.6,2.65)
 ax.text(0,f/2,f'{f:.2f}',ha='center',va='center',color='white',fontweight='bold');ax.text(1,f+s/2,f'+{s:.2f}',ha='center',va='center',color='white',fontweight='bold');ax.text(2.18,net,f'{net:.2f}',ha='left',va='center',fontsize=10)
finish(fig,'03_yield_accounting','Primary overlap target. Symmetric product decomposition: components sum exactly to the net difference. Only the net has a plotted 95% interval.\nComponents are descriptive accounting terms, not identified causal mechanisms or policy benefits.')

fig,axs=plt.subplots(1,2,figsize=(12,5.8));fig.suptitle('Conditioning and common support change the interpretation',x=.02,ha='left',fontweight='bold')
ax=axs[0];labs=[]
for j,(role,kind) in enumerate([(r,k) for r in ['Batter','Defense'] for k in ['context','geometry']]):
 label='Selected context + three participants' if kind=='context' else 'Selected geometry + three participants';r=legacy[legacy.role.eq(role)&legacy.model.eq(label)].iloc[0]
 ax.errorbar(r.estimate*100,j,xerr=[[(r.estimate-r.ci_low)*100],[(r.ci_high-r.estimate)*100]],fmt='o',capsize=4,color=BLUE if kind=='context' else GREY);labs.append(role+' / '+kind)
ax.set_yticks(range(4),labs);ax.invert_yaxis();ax.axvline(0,color='#888888',lw=.8);ax.set_xlabel('Selected-success difference (percentage points)');ax.set_title('Same three participants; different conditioning',fontsize=11);ax.grid(axis='x',alpha=.16)
ax=axs[1]
for role,off,color in [('Batter',-.18,BLUE),('Defense',.18,ORANGE)]:
 r=ret[ret.role.eq(role)].iloc[0];vals=100*np.array([r.opportunity_fraction,r.request_fraction,r.correction_fraction]);bars=ax.bar(np.arange(3)+off,vals,width=.33,color=color,label=role)
 for bar,value in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,value+1.5,f'{value:.1f}%',ha='center',fontsize=9)
ax.set_xticks(range(3),['Opportunities','Actual reviews','Corrections']);ax.set_ylim(0,105);ax.set_ylabel('Percent retained by strict shared cells');ax.set_title('Matching removes most observed corrections',fontsize=11);ax.legend(frameon=False);ax.grid(axis='y',alpha=.16)
finish(fig,'04_selection_and_support','Left: pointwise 95% intervals; geometry nearly determines official success and changes the question. Near-zero residuals do not disprove selection.\nRight: retained fractions are empirical counts; the matched target represents a small share of observed reviews and corrections.')
dump('logs/figure_manifest.json',dict(figures=[p.name for p in sorted(figdir.glob('*'))],protected_outcomes_accessed=False))
print('Saved four figures as PNG and SVG')
