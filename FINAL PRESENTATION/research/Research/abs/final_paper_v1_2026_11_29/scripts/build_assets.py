"""Present saved estimates; no raw-data analysis or model fitting."""
from pathlib import Path
import os,json,shutil,hashlib
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parents[2]
EQ=ROOT/'results/abs_equity_feasibility';BD=ROOT/'results/abs_boundary_exploratory';OLD=ROOT/'Research/abs/decision_2026_11_17/v2_instructor_review_2026-11-17'
os.environ['MPLCONFIGDIR']=str(BASE/'qa/.mplconfig')
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':11.2,'axes.labelsize':10.2,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
BLUE='#315d80';ORANGE='#c76b20';GREEN='#42786a';GRAY='#859ca7'
manifest=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,target):
 target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,target)
 manifest.append(dict(source=str(p.relative_to(ROOT)),output=str(target.relative_to(BASE)),sha256=sha(target),unchanged_copy=True))
def finalfig(fig,stem,data):
 for ext in ['png','svg','pdf']:
  fig.savefig(BASE/'figures'/(stem+'.'+ext),dpi=300,bbox_inches='tight',facecolor='white')
 data.to_csv(BASE/'figures'/(stem+'_data.csv'),index=False)
 plt.close(fig)

# Keep original saved figures alongside final presentation versions.
for p in (OLD/'figures').glob('*'):
 if p.suffix in ['.png','.svg']:copy(p,BASE/'sources/original_figures'/p.name)
# Tables needed to audit every substantive number in the paper.
for folder,names in [(EQ,['group_rates','group_support','sample_flow','error_decomposition']),
 (BD,['boundary_rates','boundary_by_height_rates','boundary_composition','raw_boundary_contrasts','boundary_models',
 'within_batter_support','bounded_logistic_diagnostic','boundary_decomposition','comparable_location_decomposition',
 'decomposition_common_cells','decomposition_retention','geometry_decompositions','geometry_detailed_decompositions',
 'geometry_detailed_support','geometry_sample_sizes','review_geometry_agreement','review_geometry_disagreements',
 'additional_boundary_sensitivities']),
 (OLD/'audit',['batter_profile_stability','profile_summary','varying_profile_records','group_reconciliation','decomposition_reconciliation'])]:
 for name in names:copy(folder/(name+'.csv'),BASE/'tables/source'/((('equity_' if folder==EQ else 'audit_' if folder==OLD/'audit' else '')+name)+'.csv'))
for p in [EQ/'training_group_cutoffs.json',EQ/'data_manifest.json',BD/'analysis_design.json',BD/'secondary_geometry_design.json',BD/'verification_results.json']:
 copy(p,BASE/'sources'/((p.parent.name+'_'+p.name)))

rates=pd.read_csv(EQ/'group_rates.csv');data=rates[rates.group_variable.eq('height_group')&rates.metric.isin(['realized_correction','inventory_correction'])].copy()
fig,ax=plt.subplots(figsize=(6.9,3.55),layout='constrained')
for metric,offset,color,label,marker in [('realized_correction',-.08,BLUE,'All estimated errors','o'),('inventory_correction',.08,ORANGE,'Inventory-supported errors','s')]:
 q=data[data.metric.eq(metric)].set_index('group').loc[['Small','Middle','Large']]
 ax.errorbar(np.arange(3)+offset,100*q.estimate,yerr=np.vstack([100*(q.estimate-q.ci_low),100*(q.ci_high-q.estimate)]),fmt=marker,color=color,label=label,capsize=4,ms=6,lw=1.5)
ax.set_xticks(range(3),['Small','Middle','Large']);ax.set_ylim(0,31);ax.set_xlim(-.35,2.35)
ax.set_ylabel('Estimated adverse errors corrected (%)');ax.set_xlabel('Recorded ABS zone-height profile')
ax.set_title('Realized correction shares use different denominators',loc='left',pad=10)
ax.legend(frameon=False,loc='lower right',fontsize=9.4);ax.grid(axis='y',alpha=.18)
finalfig(fig,'01_correction_shares',data)

comp=pd.read_csv(BD/'boundary_composition.csv');print('composition columns',comp.columns.tolist())
bg=pd.read_csv(BD/'boundary_by_height_rates.csv');print('boundary rates columns',bg.columns.tolist())
# Five-boundary mix counts come from the independent fixed-definition audit.
counts=pd.read_csv(BASE/'audit/boundary_counts_recomputed.csv')
order=['Upper','Lower','Inside','Outside','Corner'];groups=['Small','Middle','Large']
colors=['#365b79','#cd7d32','#4c8074','#7a9fb8','#a091ae']
fig,(ax,ay)=plt.subplots(2,1,figsize=(6.9,6.2),gridspec_kw={'height_ratios':[.9,1.2]},layout='constrained')
left=np.zeros(3)
for boundary,color in zip(order,colors):
 q=counts[counts.boundary.eq(boundary)].set_index('height_group').loc[groups]
 totals=counts.groupby('height_group').errors.sum().loc[groups]
 shares=100*q.errors.to_numpy()/totals.to_numpy()
 ax.barh(np.arange(3),shares,left=left,color=color,edgecolor='white',label=boundary,height=.6)
 for j,v in enumerate(shares):
  if v>=9:ax.text(left[j]+v/2,j,f'{v:.1f}%',ha='center',va='center',color='white',fontsize=9)
 left+=shares
ax.set_yticks(range(3),['Small (1,575 errors)','Middle (1,582)','Large (1,661)']);ax.invert_yaxis();ax.set_xlim(0,100)
ax.set_xlabel('Share of estimated errors in each profile (%)');ax.set_title('A. Profiles face different boundary mixes',loc='left')
ax.legend(ncol=5,frameon=False,fontsize=8.6,loc='upper left',bbox_to_anchor=(0,1.22),handlelength=1.2,columnspacing=1.1)
for group,color,off in [('Small',BLUE,-.17),('Middle',GRAY,0),('Large',ORANGE,.17)]:
 q=bg[bg.height_group.eq(group)&bg.metric.eq('correction_all')].set_index('group').loc[order]
 ay.errorbar(100*q.estimate,np.arange(5)+off,xerr=np.vstack([100*(q.estimate-q.ci_low),100*(q.ci_high-q.estimate)]),fmt='o',color=color,capsize=3,ms=4,label=group,lw=1.2)
ay.set_yticks(range(5),order);ay.invert_yaxis();ay.set_xlim(0,45);ay.set_xlabel('Official corrections / estimated errors (%)')
ay.set_title('B. Within-boundary correction shares remain uncertain',loc='left');ay.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.2),borderaxespad=0,fontsize=9);ay.grid(axis='x',alpha=.18)
finalfig(fig,'02_boundary_mix',bg)

panels=[]
for target,name in [('Five boundaries; all 3,236 errors','boundary_decomposition'),('23 shared cells; 2,843 errors','comparable_location_decomposition')]:
 q=pd.read_csv(BD/(name+'.csv')).query("cell=='TOTAL'").copy();q['target']=target;panels.append(q)
data=pd.concat(panels,ignore_index=True)
fig,ax=plt.subplots(figsize=(6.9,3.75),layout='constrained')
components=['Raw gap','Location composition','Within location']
for target,color,off,marker in [(panels[0].target.iloc[0],BLUE,-.13,'o'),(panels[1].target.iloc[0],ORANGE,.13,'s')]:
 q=data[data.target.eq(target)].set_index('component').loc[components]
 ax.errorbar(100*q.estimate,np.arange(3)+off,xerr=np.vstack([100*(q.estimate-q.ci_low),100*(q.ci_high-q.estimate)]),fmt=marker,color=color,capsize=4,ms=5,label=target,lw=1.5)
ax.set_yticks(range(3),['Raw large - small gap','Composition C','Within-location W']);ax.set_ylim(2.55,-.65);ax.set_xlim(-2.7,8)
ax.axvline(0,color='#777777',lw=.8);ax.set_xlabel('Difference or component (percentage points)');ax.grid(axis='x',alpha=.18)
ax.set_title('Coarse and detailed accounting target different populations',loc='left',pad=12)
ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.21),borderaxespad=0,fontsize=9)
finalfig(fig,'03_gap_decomposition',data)

coarse=pd.read_csv(BD/'geometry_decompositions.csv').query("cell=='TOTAL' and component=='Location composition'")
fine=pd.read_csv(BD/'geometry_detailed_decompositions.csv').query("cell=='TOTAL' and component=='Location composition'")
coarse=coarse.sort_values(['radius','buffer']).reset_index(drop=True);fine=fine.sort_values(['radius','buffer']).reset_index(drop=True)
fig,ax=plt.subplots(figsize=(6.9,5.5),layout='constrained')
for q,color,off,label in [(coarse,BLUE,-.12,'Five boundaries'),(fine,ORANGE,.12,'Detailed shared cells')]:
 y=np.arange(12)+off;ax.errorbar(100*q.estimate,y,xerr=np.vstack([100*(q.estimate-q.ci_low),100*(q.ci_high-q.estimate)]),fmt='o',color=color,capsize=2,ms=3.5,lw=1,label=label)
 main=np.isclose(q.radius,1.45)&np.isclose(q.buffer,.5)
 ax.scatter(100*q.loc[main,'estimate'],y[main],color=color,s=38,marker='D',zorder=4)
labels=[f'{r.radius:.4f} / {r.buffer:g}' for r in coarse.itertuples()]
ax.set_yticks(range(12),labels);ax.set_ylim(11.65,-.65);ax.set_xlabel('Composition component C (percentage points)')
ax.set_ylabel('Ball radius / ambiguity buffer (inches)');ax.axvline(0,color='#777777',lw=.8);ax.grid(axis='x',alpha=.18)
ax.set_title('All twelve saved geometry variants',loc='left',pad=10);ax.legend(frameon=False,fontsize=9,loc='upper center',bbox_to_anchor=(.5,-.16),borderaxespad=0,ncol=2)
combined=coarse.assign(target='Five boundaries').merge(fine[['radius','buffer','estimate','ci_low','ci_high']].rename(columns={'estimate':'fine_estimate','ci_low':'fine_ci_low','ci_high':'fine_ci_high'}),on=['radius','buffer'])
finalfig(fig,'04_geometry_composition',combined)

# Compact presentation tables, all derived only from saved values/reconciled counts.
group=pd.read_csv(BASE/'audit/group_counts_recomputed.csv').set_index('height_group').loc[groups]
group['correction_pct']=100*group.corrections/group.estimated_errors;group['supported_pct']=100*group.corrections/group.inventory_supported_errors
group.to_csv(BASE/'tables/01_profile_counts.csv')
counts.to_csv(BASE/'tables/02_boundary_counts.csv',index=False)
data.to_csv(BASE/'tables/03_decomposition_totals.csv',index=False)
grid=pd.concat([coarse.assign(target='Five boundaries'),fine.assign(target='Detailed cells')],ignore_index=True)
grid.to_csv(BASE/'tables/04_geometry_composition.csv',index=False)
(BASE/'audit/asset_provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Built four final figures from saved tables; originals copied unchanged.')
