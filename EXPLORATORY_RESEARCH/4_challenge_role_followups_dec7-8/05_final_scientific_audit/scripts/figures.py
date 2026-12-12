from baseline import *
os.environ['MPLCONFIGDIR']=str(OUT/'build/mplconfig')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
F=OUT/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','pdf.fonttype':42,'svg.fonttype':'none','axes.labelcolor':'#203047','text.color':'#203047','axes.edgecolor':'#9da9b5'})
BLUE='#215f91';ORANGE='#c56634';GRAY='#758394';roles=['Batter','Defense']
def finish(fig,name,note):
 fig.text(.02,.015,note,fontsize=8,color='#546273',va='bottom');fig.subplots_adjust(bottom=.18,top=.87,wspace=.34)
 for ext in ['pdf','svg','png']:fig.savefig(F/(name+'.'+ext),dpi=300,bbox_inches='tight')
 plt.close(fig)
def main():
 est=pd.read_csv(R/'model_estimates.csv');raw=pd.read_csv(R/'raw_request_estimates.csv');old=pd.read_csv(R/'primary_reproduction.csv')
 fig,axes=plt.subplots(1,2,figsize=(11,4.7),sharex=True,sharey=True);fig.suptitle('One remaining challenge is associated with fewer requests after adjustment',fontsize=14,fontweight='bold')
 for ax,role in zip(axes,roles):
  rows=[]
  z=raw.query('role==@role and quantity=="difference"').iloc[0];rows.append(('Raw observed rates',1000*z.estimate,1000*z.game_low,1000*z.game_high,BLUE))
  for model,label in [(1,'M1: game context'),(2,'M2: + continuous geometry'),(3,'M3: + location interactions')]:
   z=est.query('role==@role and model==@model and region=="all" and target=="pooled" and quantity=="difference"').iloc[0];rows.append((label,1000*z.estimate,1000*z.game_low,1000*z.game_high,BLUE))
  z=old.query('role==@role and method=="overlap_geometry" and outcome=="request_difference"').iloc[0];rows.append(('Original overlap target*',z.estimate,z.source_ci_low,z.source_ci_high,ORANGE))
  for y,(label,v,lo,hi,c) in enumerate(rows):ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o',color=c,capsize=3)
  ax.set(yticks=range(len(rows)),yticklabels=[v[0] for v in rows],title=role,xlabel='One minus two requests per 1,000 opportunities',xlim=(-23,8),ylim=(4.3,-.3));ax.axvline(0,color=GRAY,ls=':',lw=1);ax.axhline(3.5,color='#d3d9df',lw=1)
 axes[1].tick_params(labelleft=False)
 finish(fig,'01_request_model_comparison','M1-M3: same pooled opportunities, game-clustered 95% working CIs. *Different target and original interval convention. Exploratory.')
 regions=['Call-favoring far','Call-favoring near','Borderline','Overturn-favoring'];labels=['Call-favoring\nfar','Call-favoring\nnear','Borderline','Overturn-\nfavoring']
 fig,axes=plt.subplots(1,2,figsize=(11,4.5));fig.suptitle('A larger probability gap can occur with a common inventory odds shift',fontsize=14,fontweight='bold')
 for ax,role in zip(axes,roles):
  for model,offset,color,label in [(2,-.10,BLUE,'M2: common odds shift'),(3,.10,ORANGE,'M3: location interactions')]:
   q=est.query('role==@role and model==@model and target=="pooled" and quantity=="difference"').set_index('region').loc[regions]
   ax.errorbar(np.arange(4)+offset,100*q.estimate,yerr=[100*(q.estimate-q.game_low),100*(q.game_high-q.estimate)],fmt='o-',color=color,label=label,capsize=3)
  ax.set(xticks=range(4),xticklabels=labels,title=role,ylabel='One minus two request probability (percentage points)');ax.axhline(0,color=GRAY,ls=':');ax.legend(frameon=False,fontsize=8)
 finish(fig,'02_spatial_selectivity','Same within-region opportunity targets; pointwise game-clustered 95% CIs. Location interactions do not improve average game-fold scores.')
 ladder=pd.read_csv(R/'support_ladder.csv');comp=pd.read_csv(R/'support_composition.csv')
 fig,axes=plt.subplots(1,2,figsize=(11,4.8));fig.suptitle('Fine common cells mainly delete the calls where corrections occur',fontsize=14,fontweight='bold')
 ax=axes[0];q=ladder.query('role=="Defense"').set_index('rule').loc[['reference_5p_3g','same_cells_1p_1g','drop_band','coarse']]
 for offset,col,label,c in [(-.20,'pitch_coverage','Opportunities',BLUE),(0,'request_coverage','Requests',GRAY),(.20,'correction_coverage','Official corrections',ORANGE)]:ax.bar(np.arange(4)+offset,100*q[col],width=.2,label=label,color=c)
 ax.set(xticks=range(4),xticklabels=['Original\n5 pitches / 3 games','Same cells\n1 pitch / 1 game','Remove\ndistance cells','Coarser\ncomparisons'],ylabel='Retained fraction (%)',ylim=(0,105),title='Defensive support sensitivity');ax.legend(frameon=False,fontsize=8)
 ax=axes[1];q=comp.query('role=="Defense" and dimension=="overall" and target!="all"').set_index('target').loc[['retained','excluded']]
 ax.bar([0,1],q.correction_per1000,color=[BLUE,ORANGE],width=.55)
 for i,r in enumerate(q.itertuples()):ax.text(i,r.correction_per1000+3,f'{r.correction_per1000:.2f}\n{r.corrections:,}/{r.n:,}',ha='center',fontsize=10)
 ax.set(xticks=[0,1],xticklabels=['Retained','Excluded'],ylabel='Official corrections per 1,000 opportunities',ylim=(0,130),title='Actual event rates in the two populations')
 finish(fig,'03_support_sensitivity','Methodological diagnostic, not a baseball mechanism. No uncertainty interval is needed for exact coverage of this finite observed cohort.')
 cv=pd.read_csv(R/'cv_metrics.csv');cal=pd.read_csv(R/'cv_calibration.csv')
 fig,axes=plt.subplots(1,2,figsize=(10,4.7));fig.suptitle('Continuous geometry adds prediction; inventory-location terms add little',fontsize=14,fontweight='bold')
 ax=axes[0]
 for i,role in enumerate(roles):
  q=cv.query('role==@role').set_index('model').loc[[0,1,2,3]];ax.plot(range(4),q.logloss,'o-',label=role,color=[BLUE,ORANGE][i])
 ax.set(xticks=range(4),xticklabels=['M0\nInventory','M1\nContext','M2\nGeometry','M3\nInteractions'],ylabel='Out-of-fold log loss (lower is better)',title='Five game-grouped folds');ax.legend(frameon=False)
 ax=axes[1];ax.plot([0,.7],[0,.7],color=GRAY,ls=':',lw=1)
 for i,role in enumerate(roles):
  q=cal.query('role==@role and model==2');ax.plot(q.predicted,q.observed,'o-',label=role,color=[BLUE,ORANGE][i])
 ax.set(xlabel='Mean predicted request probability',ylabel='Observed request frequency',title='M2 calibration, fixed probability bins');ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(frameon=False)
 finish(fig,'04_grouped_validation','Internal validation on previously explored games. Good calibration does not establish causal identification or independent confirmation.')
 q=pd.read_csv(R/'potential_value.csv');fig,axes=plt.subplots(1,2,figsize=(10.5,4.7));fig.suptitle('Potential unrequested corrections have value, but scarcity differences are unresolved',fontsize=13,fontweight='bold')
 for ax,role in zip(axes,roles):
  for bank,c in [(1,ORANGE),(2,BLUE)]:
   z=q.query('role==@role and bank==@bank and dimension=="phase"').set_index('group').loc[['1-3','4-6','7-9']];ax.plot(range(3),z.pB_per1000_opportunities,'o-',color=c,label=f'{bank} remaining')
  ax.set(xticks=range(3),xticklabels=['Innings 1-3','Innings 4-6','Innings 7-9'],ylabel='Modeled potential run equivalents / 1,000 calls',title=role,ylim=(0,None));ax.legend(frameon=False)
 finish(fig,'05_potential_value','M>1 inch and unchallenged; p x historical run value. Descriptive composition; not verified ABS errors, lost runs or policy value. No phase tests.')
 fig,axes=plt.subplots(1,2,figsize=(11,4.7));fig.suptitle('Strategic conclusions depend on future value and assumed information',fontsize=14,fontweight='bold')
 ax=axes[0];b=np.linspace(.005,.75,250)
 for c,color in [(.05,BLUE),(.20,ORANGE),(.40,GRAY)]:ax.plot(b,c/(b+c),label=f'Future cost C = {c:.2f}',color=color)
 ax.set(xlabel='Immediate correction benefit B (run equivalents)',ylabel='Required overturn probability',title='Challenge when p > C / (B + C)',ylim=(0,1));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(frameon=False,fontsize=8)
 ax=axes[1];prior=pd.read_csv(ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/results/calibrated_policy_comparison.csv');z=prior.query('policy=="Expected-value rule" and contrast=="Minus fixed 0.50"').set_index('scenario').loc[['calibrated_tracking','calibrated_uncertainty_1in','calibrated_uncertainty_2in']]
 ax.errorbar(range(3),z.estimate,yerr=[z.estimate-z.ci_low,z.ci_high-z.estimate],fmt='o',color=ORANGE,capsize=3)
 ax.set(xticks=range(3),xticklabels=['Tracking\ncentered','Assumed 1-inch\nuncertainty','Assumed 2-inch\nuncertainty'],ylabel='EV rule minus fixed 50% rule\n(run equivalents per team-game)',title='Previously explored policy replay');ax.axhline(0,color=GRAY,ls=':')
 finish(fig,'06_decision_assumptions','Left: assumed C, not estimated player beliefs. Right: prior fixed-pitch replay, conditional game intervals; not actual runs or wins gained.')
if __name__=='__main__':main()
