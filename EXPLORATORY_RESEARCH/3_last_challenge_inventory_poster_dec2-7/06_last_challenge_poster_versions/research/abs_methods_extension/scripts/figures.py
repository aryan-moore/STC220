from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
COLORS=['#187C80','#BC5233'];LABELS={'full_standardization':'Full standardization','doubly_robust_full':'AIPW sensitivity','overlap_full':'Full overlap','strict_cells':'Strict shared cells','fixed_fit_selected':'Fixed fit, selected','selected_refit_overlap':'Selected overlap refit'}
def out(name,fig):
 fig.savefig(OUT/'figures'/f'{name}.png',bbox_inches='tight');fig.savefig(OUT/'figures'/f'{name}.pdf',bbox_inches='tight');plt.close(fig)
def main():
 f=pd.read_csv(OUT/'results/weighting_estimates.csv');b=pd.read_csv(OUT/'results/balance.csv');d=pd.read_csv(OUT/'results/frequency_accuracy.csv')
 fig,axes=plt.subplots(1,2,figsize=(11,4.5))
 order=list(LABELS)
 for ax,role in zip(axes,['Batter','Defense']):
  g=f[f.role.eq(role)&f.outcome.eq('yield_difference')].set_index('method').loc[order];v=g.estimate.to_numpy();ax.errorbar(v,np.arange(len(g)),xerr=[v-g.ci_low.to_numpy(),g.ci_high.to_numpy()-v],fmt='o',capsize=3,color=COLORS[0]);ax.set_yticks(range(len(g)),[LABELS[x] for x in order]);ax.invert_yaxis();ax.axvline(0,color='gray',lw=.8);ax.set_title(role);ax.set_xlabel('One minus two: corrections per 1,000')
 fig.suptitle('The target population changes the inventory association\nExploratory estimates; 95% working clustered intervals',fontsize=12);fig.tight_layout();out('01_estimator_comparison',fig)
 fig,axes=plt.subplots(1,2,figsize=(10,4))
 for ax,role in zip(axes,['Batter','Defense']):
  for label in ['overlap_full','strict_cells','doubly_robust_full']:
   g=b[b.role.eq(role)&b.method.eq(label)];v=np.sort(abs(g.smd_after));ax.plot(np.linspace(0,1,len(v)),v,label=LABELS[label])
  ax.axhline(.1,color='gray',ls='--',lw=.7);ax.set_title(role);ax.set_xlabel('Fraction of design columns');ax.set_ylabel('Absolute weighted SMD');ax.legend(fontsize=8)
 fig.suptitle('Balance across the complete rich design\nAIPW line describes inverse residual weights only',fontsize=12);fig.tight_layout();out('02_balance',fig)
 r=pd.read_csv(OUT/'results/retained_excluded_rates.csv');fig,axes=plt.subplots(1,2,figsize=(10,4))
 for ax,role in zip(axes,['Batter','Defense']):
  g=r[r.role.eq(role)&r.bank.eq('all')&r.retained.isin(['True','False'])].set_index('retained');yes=g.loc['True'];total=g.loc['True']+g.loc['False'];vals=[yes.n/total.n,yes.requests/total.requests,yes.corrections/total.corrections];ax.bar(['Opportunities','Requests','Corrections'],np.array(vals)*100,color=[COLORS[0],COLORS[1],'#725C8B']);ax.set_ylim(0,100);ax.set_title(role);ax.set_ylabel('Percent retained');
  for k,v in enumerate(vals):ax.text(k,v*100+2,f'{v*100:.1f}%',ha='center')
 fig.suptitle('Retaining opportunities does not ensure event coverage',fontsize=12);fig.tight_layout();out('03_retention',fig)
 c=pd.read_csv(OUT/'results/survival_curves.csv');fig,axes=plt.subplots(2,2,figsize=(11,7))
 for i,role in enumerate(['Batter','Defense']):
  for bank,color in zip([1,2],COLORS):
   g=c[c.role.eq(role)&c.bank.eq(bank)]
   ax=axes[i,0];ax.step(g.time,g.challenge_cif,where='post',color=color,label=f'{bank} remaining');ax.fill_between(g.time,g.cif_low,g.cif_high,step='post',color=color,alpha=.15)
   ax=axes[i,1];ax.step(g.time,g.active_survival,where='post',color=color,label=f'{bank}: active survival');ax.fill_between(g.time,g.active_low,g.active_high,step='post',color=color,alpha=.1);ax.step(g.time,g.km_net_survival,where='post',ls='--',color=color,label=f'{bank}: KM net survival')
  axes[i,0].set_title(f'{role}: request before termination');axes[i,1].set_title(f'{role}: active versus hypothetical continuation')
  for ax in axes[i]:ax.set_ylim(0,1);ax.set_xlabel('Subsequent role-specific eligible-proxy opportunities');ax.legend(fontsize=8);ax.set_ylabel('Probability')
 fig.suptitle('Post-request waiting times with competing game ends and bank changes\nShading: pointwise 95% game-bootstrap intervals; KM assumes independent censoring',fontsize=12);fig.tight_layout();out('04_survival',fig)
 fig,axes=plt.subplots(1,2,figsize=(11,4.5))
 for ax,role in zip(axes,['Batter','Defense']):
  for offset,quantity,color in [(-.13,'frequency_component',COLORS[0]),(.13,'accuracy_component',COLORS[1])]:
   g=d[d.role.eq(role)&d.quantity.eq(quantity)].set_index('method').loc[order];v=g.estimate.to_numpy();ax.errorbar(v,np.arange(len(g))+offset,xerr=[v-g.ci_low.to_numpy(),g.ci_high.to_numpy()-v],fmt='o',color=color,capsize=2,label=quantity.replace('_component',''))
  ax.set_yticks(range(len(order)),[LABELS[x] for x in order]);ax.invert_yaxis();ax.axvline(0,color='gray',lw=.8);ax.set_title(role);ax.set_xlabel('Component: corrections per 1,000');ax.legend(fontsize=8)
 fig.suptitle('Compatible frequency–accuracy decomposition\nComponents sum exactly; intervals must account for covariance',fontsize=12);fig.tight_layout();out('05_frequency_accuracy',fig)
 cal=pd.read_csv(OUT/'results/survival_calibration.csv');fig,axes=plt.subplots(2,2,figsize=(10,7),sharey='row')
 labels=['1–5','6–10','11–20','21–40','41+']
 for i,role in enumerate(['Batter','Defense']):
  for j,bank in enumerate([1,2]):
   ax=axes[i,j];g=cal[cal.role.eq(role)&cal.bank.eq(bank)].copy();g['lower']=g.time_band.map(lambda v:float(v.split(',')[0].strip('(')));g=g.sort_values('lower');xx=np.arange(len(g))
   ax.plot(xx,g.observed,'o-',color=COLORS[j],label='Observed');ax.plot(xx,g.predicted,'s--',color='#48545B',label='Model');ax.set_xticks(xx,labels[:len(g)]);ax.set_title(f'{role}: {bank} remaining');ax.set_xlabel('Subsequent opportunity band');ax.set_ylabel('Requests / opportunities');ax.set_ylim(bottom=0);ax.legend(fontsize=8)
   for k,row in enumerate(g.itertuples()):ax.annotate(f'n={row.n:,}',(k,0),xytext=(0,5),textcoords='offset points',fontsize=7,ha='center')
 for i,role in enumerate(['Batter','Defense']):
  cg=cal[cal.role.eq(role)];mx=max(cg.observed.max(),cg.predicted.max())*1.18
  for ax in axes[i]:ax.set_ylim(0,mx)
 fig.suptitle('Discrete hazard calibration by bank and opportunity band\nObserved versus fitted rates; in-sample diagnostic',fontsize=12);fig.tight_layout();out('06_hazard_calibration',fig)
if __name__=='__main__':main()
