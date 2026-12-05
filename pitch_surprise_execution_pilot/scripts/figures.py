from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'figure.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
COL=['#187C80','#B65434','#78658A','#476A9A']
def out(name,fig):
 fig.savefig(OUT/'figures'/f'{name}.png',bbox_inches='tight');fig.savefig(OUT/'figures'/f'{name}.pdf',bbox_inches='tight');plt.close(fig)
def main():
 q=pd.read_pickle(OUT/'results/analysis.pkl.gz');j=pd.read_pickle(OUT/'results/joined.pkl.gz');j=j[j.usable];flow=pd.read_csv(OUT/'results/coverage_flow.csv');r=pd.read_csv(OUT/'results/association_results.csv');cont=pd.read_csv(OUT/'results/interaction_contrasts.csv')
 fig,ax=plt.subplots(1,2,figsize=(11,4.5));ff=flow[flow.stage.ne('Target prefix')];ax[0].barh(range(len(ff)),ff.n,color=COL[0]);ax[0].set_yticks(range(len(ff)),ff.stage);ax[0].invert_yaxis();ax[0].set_xlabel('Observed rows');ax[0].set_title('Bounded September 2025 sample')
 for i,row in enumerate(ff.itertuples()):ax[0].text(row.n+500,i,f'{row.n:,}',va='center',fontsize=9)
 ax[0].set_xlim(0,100000)
 bins=np.arange(0,42,2);ax[1].hist(j.miss,bins=bins,density=True,histtype='step',lw=2,color=COL[0],label='Raw glove miss (primary)');ax[1].hist(j.inferred_miss,bins=bins,density=True,histtype='step',lw=2,color=COL[1],label='Season-calibrated export');ax[1].set_xlabel('Distance from target proxy (inches)');ax[1].set_ylabel('Density within displayed range');ax[1].set_title('Proxy distributions, not intent validation');ax[1].legend(fontsize=8)
 fig.suptitle('Data feasibility and target measurement\nCalibrated exports use same-season locations; primary analysis avoids those exports',fontsize=12);fig.tight_layout();out('01_data_and_targets',fig)
 diag=[]
 for col in ['miss','inferred_miss','miss_x','miss_z']:
  a=j[col].dropna();diag.append(dict(measure=col,n=len(a),mean=a.mean(),sd=a.std(),p05=a.quantile(.05),median=a.median(),p95=a.quantile(.95),outside_display_40in=int(a.gt(40).sum())))
 save('target_measurement_diagnostics.csv',pd.DataFrame(diag))
 coef=r[(r.specification=='primary_raw')&(r.outcome=='whiff')].set_index('term').estimate;ss=q.surprise-q.surprise.mean();ee=(q.miss-10)/10;grid=np.linspace(q.surprise.quantile(.1),q.surprise.quantile(.9),50);predrows=[]
 fig,ax=plt.subplots(1,2,figsize=(11,4.5))
 for error,color in zip([5,10,15],COL):
  s=grid-q.surprise.mean();e=(error-10)/10;pred=q.whiff.mean()+coef.surprise*s+coef.miss10*(e-ee.mean())+coef.miss10_squared*(e*e-(ee**2).mean())+coef.surprise_x_miss10*(s*e-(ss*ee).mean());ax[0].plot(grid,pred*100,color=color,label=f'{error}-inch miss')
  predrows.extend([dict(surprise=x,error_inches=error,predicted_whiff=y) for x,y in zip(grid,pred)])
 ax[0].set_xlabel('Past-only family surprise (natural-log units)');ax[0].set_ylabel('Adjusted whiffs per 100 eligible pitches');ax[0].set_title('Linear-model partial standardization');ax[0].legend(fontsize=8)
 use=['primary_raw','target_noise_2in','target_noise_4in','training_only_calibrated','raw_same_calibrated_rows'];g=cont[cont.outcome.eq('whiff')&cont.specification.isin(use)].set_index('specification').loc[use];v=g.near_minus_far_pp.to_numpy();ax[1].errorbar(v,np.arange(len(g)),xerr=[v-g.low_pp.to_numpy(),g.high_pp.to_numpy()-v],fmt='o',color=COL[0],capsize=3);ax[1].set_yticks(range(len(g)),['Raw glove (primary)','2-inch target perturbation','4-inch target perturbation','Training-only calibration','Raw, same calibrated rows']);ax[1].invert_yaxis();ax[1].axvline(0,color='gray',lw=.8);ax[1].axvline(1,color='gray',lw=.8,ls=':');ax[1].set_xlabel('Near-minus-far surprise slope (percentage points)');ax[1].set_title('5-inch versus 15-inch miss: 95% working CIs')
 fig.suptitle('Surprise × execution: exploratory conditional associations\nLeft curves show estimates only; right intervals quantify the slope contrast. No causal interpretation.',fontsize=12);fig.tight_layout();out('02_surprise_execution',fig);save('partial_standardization_curves.csv',pd.DataFrame(predrows))
 m=pd.read_csv(OUT/'results/predictive_metrics.csv');gains=pd.read_csv(OUT/'results/predictive_gains.csv');m=m[m.target.eq('raw')].set_index('model');names=['A','B','C','D'];fig,ax=plt.subplots(1,3,figsize=(12,4.5))
 for axis,loss in zip(ax[:2],['logloss','brier']):
  vals=m.loc[names,loss];axis.bar(names,vals,color=COL);axis.set_title('Held-out '+loss.replace('logloss','log loss'));axis.set_ylim(0,vals.max()*1.15)
  for i,v in enumerate(vals):axis.text(i,v+vals.max()*.02,f'{v:.6f}',ha='center',fontsize=8)
  axis.set_xlabel('A: base; B: +surprise\nC: +execution; D: both + interaction')
 xs=[];los=[];his=[]
 for loss in ['logloss','brier']:
  z=gains[(gains.target=='raw')&(gains.before=='D_additive')&(gains.loss==loss)].iloc[0];den=m.loc['D_additive',loss];xs.append(z.gain/den*100);los.append(z.ci_low/den*100);his.append(z.ci_high/den*100)
 ax[2].errorbar(xs,[0,1],xerr=[np.array(xs)-los,np.array(his)-xs],fmt='o',capsize=3,color=COL[0]);ax[2].set_yticks([0,1],['Log loss','Brier']);ax[2].axvline(0,color='gray',lw=.8);ax[2].set_xlabel('Relative loss reduction (%)');ax[2].set_title('Interaction only: D vs additive');ax[2].text(.5,.48,'Operational 0.1% threshold\nfar outside this scale',transform=ax[2].transAxes,ha='center',fontsize=8)
 fig.suptitle('48,397 chronological evaluation pitches: interaction adds negligible prediction\nPaired 95% cluster-bootstrap intervals; all results exploratory',fontsize=12);fig.tight_layout();out('03_heldout_performance',fig)
if __name__=='__main__':main()
