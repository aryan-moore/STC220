from common import *
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
fd=OUT/'figures';fd.mkdir(exist_ok=True)
def finish(fig,name):
 fig.subplots_adjust(bottom=.24)
 for ext in ['png','svg']:fig.savefig(fd/(name+'.'+ext),dpi=190,bbox_inches='tight')
 plt.close(fig)

g=pd.read_csv(OUT/'results/prediction_gains.csv');boot=pd.read_csv(OUT/'results/prediction_refit_summary.csv')
fig,axes=plt.subplots(1,2,figsize=(11,4.9))
for ax,metric,title in zip(axes,['log_loss','brier'],['Log-loss reduction','Brier-score reduction']):
 for k,role in enumerate(['Batter','Defense']):
  z=g[g.role.eq(role)&g.variant.eq('current_pitch_baseline')&g.metric.eq(metric)].iloc[0];bs=boot[boot.role.eq(role)&boot.metric.eq(metric)].iloc[0]
  ax.plot([z.ci_low*1e5,z.ci_high*1e5],[1-k+.09]*2,lw=2,color='#205f82');ax.plot(z.gain_baseline_minus_extended*1e5,1-k+.09,'o',color='#205f82')
  ax.plot([bs.ci_low*1e5,bs.ci_high*1e5],[1-k-.09]*2,lw=2,color='#b46c24');ax.plot(bs['median']*1e5,1-k-.09,'s',color='#b46c24',ms=4)
 ax.axvline(0,color='black',lw=.8);ax.set(yticks=[1,0],yticklabels=['Batting','Defense'],title=title,xlabel='Baseline − extended score (×10⁻⁵ per opportunity)');ax.grid(axis='x',alpha=.15);ax.set_ylim(-.4,1.4)
axes[0].plot([],[],color='#205f82',marker='o',label='Fixed-fit clustered 95% CI');axes[0].plot([],[],color='#b46c24',marker='s',label='Refit bootstrap median / central 95% range');fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.105),ncol=2,fontsize=8,frameon=False)
fig.suptitle('Does one family-change flag improve forward prediction?',y=1.02,fontsize=13)
fig.text(.5,.01,'Positive favors the extension. Orange: 100 paired refits, preprocessing fixed. Blue: conditional uncertainty.\nEvaluation reuses explored 2026 data; neither interval establishes independent future-season performance.',ha='center',fontsize=8.5)
finish(fig,'01_predictive_increment')

cal=pd.read_csv(OUT/'results/calibration_bins.csv');fig,axes=plt.subplots(1,2,figsize=(10.4,5.1),sharex=True,sharey=True)
for ax,role in zip(axes,['Batter','Defense']):
 ax.plot([0,1],[0,1],ls='--',color='#777',lw=1)
 for model,color,marker in [('baseline','#216589','o'),('extended','#bd7a29','s')]:
  s=cal[cal.role.eq(role)&cal.variant.eq('current_pitch_baseline')&cal.model.eq(model)&cal.n.ge(30)].sort_values('mean_prediction')
  ax.errorbar(s.mean_prediction,s.observed,yerr=np.vstack([s.observed-s.ci_low,s.ci_high-s.observed]),fmt=marker+'-',color=color,capsize=2,ms=4,lw=1,label=model)
 ax.set(title=role,xlabel='Mean predicted request probability',xlim=(0,.85),ylim=(0,1));ax.grid(alpha=.15)
axes[0].set_ylabel('Observed request rate');axes[0].legend(fontsize=9)
fig.suptitle('Calibration curves nearly overlap; absolute calibration is imperfect',y=1.02,fontsize=13)
fig.text(.5,.01,'Fixed probability bins with at least 30 evaluation observations; clustered pointwise rate intervals.\nDiagnostic curves do not recalibrate scored predictions. Calibration slopes are below 1 in both roles.',ha='center',fontsize=8.5)
finish(fig,'02_calibration')

eq=pd.read_csv(OUT/'results/equivalence.csv');fig,axes=plt.subplots(1,2,figsize=(10.8,4.8),sharey=True)
for ax,role,bound in zip(axes,['Batter','Defense'],[10,5]):
 z=eq[eq.model.eq('primary_'+role)&eq.margin_name.eq('original')].iloc[0]
 ax.axvspan(-bound,bound,color='#e3ece1',label='Original margin')
 for val,color in [(5,'#c69342'),(2.5,'#99546e')]:
  ax.axvline(-val,color=color,ls=':',lw=1.1);ax.axvline(val,color=color,ls=':',lw=1.1)
 ax.axvline(0,color='black',lw=.8)
 ax.plot([z.ci_low*1000,z.ci_high*1000],[0,0],color='#778894',lw=1.5);ax.plot([z.ci90_low*1000,z.ci90_high*1000],[0,0],color='#205f82',lw=5);ax.plot(z.estimate*1000,0,'o',color='#205f82')
 ax.set(title=role,xlabel='Request difference per 1,000 eligible opportunities',yticks=[],ylim=(-.5,.5),xlim=(-11,11) if role=='Batter' else (-6,6));ax.grid(axis='x',alpha=.15)
fig.suptitle('Equivalence depends on the stated baseball margin',y=1.02,fontsize=13)
fig.text(.5,.01,'Thick: 90% CI for TOST; thin: 95% CI for effect uncertainty. Dotted: ±5 and ±2.5 requests per 1,000.\nOriginal margins pass; primary batting ±5 and both role-specific ±2.5 margins do not.',ha='center',fontsize=8.5)
finish(fig,'03_equivalence_margins')

it=pd.read_csv(OUT/'results/interaction_tests.csv');fig,ax=plt.subplots(figsize=(9.4,5.5));labels=[]
for j,z in enumerate(it.itertuples()):
 y=len(it)-1-j;ax.errorbar(z.estimate*100,y,xerr=np.array([[z.estimate-z.ci_low],[z.ci_high-z.estimate]])*100,fmt='o',color='#356984',capsize=3)
 labels.append(z.test+' ('+z.role+')');ax.text(7.0,y,f'Holm p={z.holm_p:.3f}',va='center',fontsize=9)
ax.axvline(0,color='black',lw=.8);ax.set(yticks=np.arange(len(it))[::-1],yticklabels=labels,xlabel='Formal interaction difference (percentage points), 95% CI',xlim=(-4.2,9),title='No prespecified interaction survives the five-test Holm correction');ax.grid(axis='x',alpha=.15)
fig.text(.5,.01,'Direction: F→Offspeed minus Offspeed→F; breaking excluded. Late-close: inning ≥7, |score| ≤2.\nLate-close is a pressure proxy, not an actual leverage index. Wide intervals do not establish no subgroup relationship.',ha='center',fontsize=8.5)
finish(fig,'04_interactions')
dump('logs/figure_manifest.json',{p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in fd.iterdir() if p.suffix in ['.png','.svg']})
print('Four figures saved as PNG and SVG')
