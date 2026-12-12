"""Calibrated final exhibits; the first-pass figures remain separately preserved."""
from common import *
import shutil
old=module('baseline_figure_tools',Path(__file__).parent.relative_to(ROOT)/'07_figures.py')
prose=module('figure_prose','ABS_METHODS_AUDIT_2026_12_08/scripts/pdf_reports.py').prose
plt=old.plt;NAVY=old.NAVY;ORANGE=old.ORANGE;GREY=old.GREY;TEAL=old.TEAL
DEST=F/'final_calibrated';DEST.mkdir(exist_ok=True);FD=OUT/'figure_data';FD.mkdir(exist_ok=True)

def finish(fig,name,caption):
 caption=caption.replace('decision_summary.csv','calibrated_decision_summary.csv')
 fig.text(.02,.018,prose(caption),ha='left',va='bottom',fontsize=9.4,linespacing=1.4)
 for t in fig.findobj(old.matplotlib.text.Text):
  if '$' not in t.get_text():t.set_text(prose(t.get_text()))
 for ext in ['pdf','svg','png']:fig.savefig(DEST/(name+'.'+ext),dpi=230,bbox_inches='tight',pad_inches=.15)
 plt.close(fig)
def prep():
 for p in list(F.glob('*.*')):
  if p.suffix in ['.png','.svg','.pdf']:
   b=F/'baseline_logistic';b.mkdir(exist_ok=True);shutil.move(p,b/p.name)
 mapping={'calibrated_tracking':'tracking_upper_benchmark','calibrated_uncertainty_1in':'margin_uncertainty_1in','calibrated_uncertainty_2in':'margin_uncertainty_2in'}
 for src,dst in [('calibrated_future_values.csv','future_values.csv'),('calibrated_policy_comparison.csv','policy_comparison.csv')]:
  x=pd.read_csv(R/src);x['scenario']=x.scenario.replace(mapping);x.to_csv(FD/dst,index=False)
 x=pd.read_csv(R/'calibrated_decision_summary.csv');x['scenario']=x.scenario.replace(mapping);x=x.rename(columns={'requests':'actual_requests','positive':'positive_EV_n'});x['positive_rate']=x.positive_EV_n/x.n;x['support']='All modeled calls';x.to_csv(FD/'decision_summary.csv',index=False)
 shutil.copy2(R/'calibrated_cost_intervals.csv',FD/'future_value_intervals.csv');shutil.copy2(R/'calibrated_joint_intervals.csv',FD/'joint_bootstrap_intervals.csv');shutil.copy2(R/'local_decision_intervals.csv',FD/'local_decision_intervals.csv')
 old.R=FD;old.F=DEST;old.finish=finish

def probability():
 params=json.loads((R/'monotone_calibration_parameters.json').read_text());ci=pd.read_csv(R/'calibrated_curve_intervals.csv');pred=pd.read_csv(R/'calibrated_overturn_predictions.csv.gz');raw=json.loads((R/'probability_models.json').read_text());fig,axs=plt.subplots(2,2,figsize=(12,9),sharex='col',gridspec_kw={'height_ratios':[3,1]})
 for c,role in enumerate(ROLES):
  a=ci[ci.role.eq(role)];m=a.M.to_numpy();par=params[role];pp=np.interp(m,par['margin_knots'],par['probabilities']);b=raw[str((role,'margin_primary'))];rp=expit(b['beta'][0]+(np.clip(m,-6,6)/3-b['mean'][0])/b['scale'][0]*b['beta'][1]);ax=axs[0,c];ax.plot(m,100*pp,color=NAVY,lw=2.5,label='Monotone calibrated model');ax.fill_between(m,100*a.ci_low,100*a.ci_high,color=NAVY,alpha=.18,label='100 training-game resamples');ax.plot(m,100*rp,color=GREY,ls='--',lw=1.7,label='Raw ridge logistic')
  z=pred[pred.role.eq(role)&pred.evaluation.eq('Previously explored evaluation')].copy();z['bin']=pd.cut(z.M,np.arange(-1.025,1.026,.05),labels=False);z=z.groupby('bin').agg(M=('M','mean'),n=('game_pk','size'),success=('official_success','mean')).reset_index();ax.scatter(z.M,100*z.success,color=ORANGE,s=18,label='Actual reviewed outcomes');axs[1,c].bar(z.M,z.n,width=.04,color=GREY);ax.set_title('Batting reviews' if role=='Batter' else 'Defensive reviews');ax.set_ylim(-2,102);ax.grid(axis='y',alpha=.2);axs[1,c].set_xlabel('Challenger-oriented margin M (inches)\nPositive favors overturn in the reconstruction',fontsize=10);axs[1,c].set_ylabel('Reviews')
  for ax in axs[:,c]:ax.set_xlim(-1,1);ax.axvline(0,color='black',lw=.8)
 axs[0,0].set_ylabel('Official success among requested reviews (%)');axs[0,0].legend(fontsize=9,frameon=False,loc='upper left');fig.suptitle('Calibration changes the model near the boundary',fontsize=17,y=.99);fig.tight_layout(rect=[0,.15,1,.95])
 finish(fig,'01_calibrated_overturn_probability','Actual official review labels only; curve fitted on requested reviews in the 603 training games. The evaluation games were already explored for related questions.\nThe raw logistic model was underconfident in middle probability bins. Monotone calibration improves reviewed-data scores; it does not validate unreviewed outcomes.\nBands exclude measurement/selection bias and private player information. Values near 0 or1 are model predictions, not official determinations or certainty about players\' knowledge.')
def future_values():
 f=pd.read_csv(R/'calibrated_future_values.csv').query('scenario == "calibrated_tracking" and home == 1 and band == 0 and outs == 1');ci=pd.read_csv(R/'calibrated_cost_intervals.csv');fig,axs=plt.subplots(1,2,figsize=(12,6.4));top=ci.C1_ci_high.max()*1.1
 for ax,role in zip(axs,ROLES):
  a=f[f.role.eq(role)].sort_values('inning');z=ci[ci.role.eq(role)].set_index('inning').loc[a.inning]
  for k,col,style,label in [(1,NAVY,'-','Loss of last challenge'),(2,ORANGE,'--','Loss of second challenge')]:ax.plot(a.inning,a[f'C{k}'],style,color=col,lw=2.5,label=label);ax.fill_between(a.inning,z[f'C{k}_ci_low'],z[f'C{k}_ci_high'],color=col,alpha=.17)
  ax.set_ylim(0,top);ax.set_xlim(1,9);ax.set_xticks([1,3,5,7,9]);ax.set_xlabel('Inning');ax.set_title('Batting half' if role=='Batter' else 'Defensive half');ax.grid(axis='y',alpha=.2);ax.legend(fontsize=10,frameon=False)
 axs[0].set_ylabel('Marginal future value C\n(run-equivalent replay units)');fig.suptitle('Tracking information makes a second challenge nearly redundant',fontsize=16,y=.99);fig.tight_layout(rect=[0,.20,1,.94])
 finish(fig,'02_calibrated_future_value','Reference: home team, tied score, one out, after the current call. Both roles\' future opportunities contribute; horizon ends after regulation.\nThe model often predicts almost certain success or failure from tracking geometry; success preserves inventory. This explains the tiny modeled value of a second challenge.\nBands: 100 joint training-game resamples, probability and future-process fits rebuilt; historical run values, model choices and information assumptions fixed.')
def spatial():
 from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
 from matplotlib.patches import Rectangle
 q=read();a=q[q.game_pk.eq(822946)&q.at_bat_number.eq(53)&q.pitch_number.eq(6)].iloc[0];case=pd.read_csv(R/'calibrated_case_comparison.csv').query('scenario == "calibrated_tracking" and game_pk == 822946').iloc[0];params=json.loads((R/'monotone_calibration_parameters.json').read_text())['Defense'];xe=np.linspace(-1.8,1.8,73);ze=np.linspace(-.4,1.4,55);xx,zz=np.meshgrid((xe[:-1]+xe[1:])/2,(ze[:-1]+ze[1:])/2);g=pd.DataFrame(dict(plate_x=xx.ravel()*(17/24)*(-1 if a.stand=='R' else 1),plate_z=a.sz_bot+zz.ravel()*(a.sz_top-a.sz_bot),sz_bot=a.sz_bot,sz_top=a.sz_top));m=-distance(g);p=np.interp(m,params['margin_knots'],params['probabilities']);bins=pd.cut(m,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False);support=pd.read_csv(R/'overturn_support.csv').query('role == "Defense"').set_index('margin_band').review_supported;ok=np.array([support.get(int(b),False) for b in bins]);cmap=LinearSegmentedColormap.from_list('ev',[ORANGE,'white',NAVY]);cmap.set_bad('#DFE1E3');fig,axs=plt.subplots(1,2,figsize=(12,7))
 for ax,k in zip(axs,[1,2]):
  net=p*case.B_run-(1-p)*case[f'C{k}'];net[~ok]=np.nan;im=ax.pcolormesh(xe,ze,net.reshape(xx.shape),cmap=cmap,norm=TwoSlopeNorm(vmin=-.75,vcenter=0,vmax=.75),shading='flat',rasterized=True);ax.contour((xe[:-1]+xe[1:])/2,(ze[:-1]+ze[1:])/2,net.reshape(xx.shape),levels=[0],colors='black',linewidths=1.2);ax.add_patch(Rectangle((-1,0),2,1,fill=False,edgecolor='black',lw=1.2));ax.scatter(a.xn,a.zn,color='black',edgecolor='white',marker='D',s=55,zorder=4);ax.set_title(f'{k} remaining');ax.set_xlabel('Mirrored horizontal position / half-plate width',fontsize=10);ax.set_yticks([0,.5,1],['Zone bottom','Midpoint','Zone top']);ax.set_aspect(1.6)
 fig.suptitle('Retrospective model EV for the verified Feduccia state',fontsize=16,y=.99);fig.subplots_adjust(left=.09,right=.88,top=.88,bottom=.29,wspace=.17);ca=fig.add_axes([.91,.35,.02,.45]);fig.colorbar(im,cax=ca,label='Net run-equivalent value')
 finish(fig,'04_calibrated_spatial_EV','Conditional model surfaces, not empirical challenge probabilities. Actual state: top7, tied2–2, 3–2, one out, runner on first; diamond is the reviewed pitch.\nGray: training margin band lacks20 reviews/10 games. This is reviewed-label support, not certified local x/z or unreviewed-outcome support.\nCommon scales; black curve is EV=0. The reconstructed rectangle/ball geometry and hindsight tracking information do not establish a deployable player rule.')
def cases():
 oldcase=pd.read_csv(R/'feduccia_cases.csv');new=pd.read_csv(R/'calibrated_case_comparison.csv');names=pd.read_csv(R/'case_names.csv');fig,axs=plt.subplots(1,2,figsize=(13,7));fixed=oldcase[oldcase.case_selection.eq('Existing verified Feduccia review')].iloc[0];switch=oldcase[oldcase.case_selection.eq('Earliest inventory-dependent recommendation')].iloc[0]
 for ax,r,label in zip(axs,[fixed,switch],['The actual successful review','The original inventory-flip example']):
  ax.axis('off');ax.set_title(label,loc='left',fontweight='bold',fontsize=13);n=names[names.game_pk.eq(r.game_pk)&names.at_bat_number.eq(r.at_bat_number)&names.pitch_number.eq(r.pitch_number)].iloc[0];z=new[new.game_pk.eq(r.game_pk)&new.at_bat_number.eq(r.at_bat_number)&new.pitch_number.eq(r.pitch_number)];cal=z[z.scenario.eq('calibrated_tracking')].iloc[0];noise=z[z.scenario.eq('calibrated_uncertainty_1in')].iloc[0]
  text=[f'Hunter Feduccia | {str(n.get("game_date",""))[:10]}',f'{n.get("pitcher_name","")} to {n.get("batter_name","")}',f'Inning {int(r.inning)} | {int(r.balls)}–{int(r.strikes)} | margin {r.M:+.3f}in',f'Current-call benefit: {r.B_run:.3f} run-equivalents','',f'Raw logistic p={r.probability:.1%}',f'One-left EV {r.EV_one:+.3f}; two-left EV {r.EV_two:+.3f}','',f'Calibrated tracking p={cal.p:.1%}',f'One-left EV {cal.EV_one:+.3f}; two-left EV {cal.EV_two:+.3f}','',f'Assumed1-inch margin uncertainty: p={noise.p:.1%}',f'One-left EV {noise.EV_one:+.3f}; two-left EV {noise.EV_two:+.3f}','',('Actual: review; ball four changed to strike three.' if r.attempt else 'Actual: no request. Original flip is not robust.')]
  ax.text(0,.95,'\n'.join(text),transform=ax.transAxes,va='top',fontsize=11.2,linespacing=1.55)
 fig.suptitle('Keep the same real pitches when the model changes',fontsize=17,y=.99);fig.subplots_adjust(left=.04,right=.98,top=.87,bottom=.19,wspace=.18)
 finish(fig,'06_fixed_case_model_sensitivity','The second pitch was selected under the original logistic model as the earliest supported Feduccia inventory-flip example. We keep it after recalibration.\nIts apparent one/two recommendation difference disappears with better reviewed-data calibration. No replacement player or more favorable pitch was chosen.\nAll values are model outputs, not catcher effects, player mistakes or wins gained. Fixed original-case uncertainty and all fitted scenarios are published.')
def main():
 prep();probability();future_values();old.boundary();old.spatial=None;spatial();old.behavior();cases();print('Built final calibrated exhibits without removing the baseline figures.')
if __name__=='__main__':main()
