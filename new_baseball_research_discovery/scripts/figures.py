from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BLUE='#23647d';ORANGE='#d96810';GRAY='#a9b1b6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
manifest=[]
def export(fig,name,caption):
 fig.text(.025,.018,caption,va='bottom',fontsize=9,color='#444444')
 for ext in ['svg','pdf','png']:
  path=OUT/'figures'/(name+'.'+ext);path.parent.mkdir(exist_ok=True);fig.savefig(path,dpi=300,facecolor='white')
 manifest.append(dict(figure=name,caption=caption));plt.close(fig)

r=pd.read_csv(OUT/'rankings_100.csv');s=r.head(15).iloc[::-1]
fig,ax=plt.subplots(figsize=(12,8));fig.subplots_adjust(left=.39,right=.96,bottom=.16,top=.89)
ax.barh(range(15),s.weighted_score_10,color=[BLUE if x==0 else GRAY for x in s.priority_tier]);ax.set_yticks(range(15),['#'+str(i)+' '+n for i,n in zip(s.id,s.name)],fontsize=9);ax.set_xlim(0,10);ax.set_xlabel('Weighted editorial score (1–10)');ax.grid(axis='x',alpha=.15)
fig.suptitle('Five bounded proposals lead the gate-aware ranking',fontsize=17)
export(fig,'01_top15_ranking','Scores are judgments under the requested weights, not statistical evidence. Blue: documented possible gap plus a usable narrow target.\nNo independently verified publication priority or unconditional GO. Gray: exact novelty remains unresolved.')

a=pd.read_csv(OUT/'results/command_sequence_associations.csv');s=a[a.id.eq(29)].copy()
fig,axes=plt.subplots(1,2,figsize=(12,5.8));fig.subplots_adjust(left=.22,right=.97,bottom=.24,top=.82,wspace=.5)
ys=[1,0];axes[0].errorbar(100*s.estimate,ys,xerr=[100*(s.estimate-s.ci_low),100*(s.ci_high-s.estimate)],fmt='o',capsize=4,color=BLUE);axes[0].set_yticks(ys,['Current pitch quality','Plus glove-miss proxy']);axes[0].axvline(0,color=GRAY,ls='--');axes[0].scatter([100*s.raw_estimate.iloc[0]],[2],marker='D',color=ORANGE);axes[0].set_yticks([2,1,0],['Raw association','Current pitch quality','Plus glove-miss proxy']);axes[0].set_ylim(-.5,2.5);axes[0].set_xlabel('Whiff difference (percentage points / bit)');axes[0].grid(axis='x',alpha=.15)
t=a[a.id.eq(28)];axes[1].errorbar(100*t.estimate,ys,xerr=[100*(t.estimate-t.ci_low),100*(t.ci_high-t.estimate)],fmt='o',capsize=4,color=BLUE);axes[1].axvline(0,color=GRAY,ls='--');axes[1].set_yticks(ys,['Current quality','Plus glove miss']);axes[1].set_ylim(-.5,1.5);axes[1].set_xlabel('Whiff difference (pp): repeat minus change');axes[1].grid(axis='x',alpha=.15)
fig.suptitle('Current-pitch adjustment removes the raw surprise association',fontsize=17)
export(fig,'02_surprise_and_execution','2025 pilot: 19,537 swings, 180 games, 477 pitchers, 445 batters. Nominal working game/batter/pitcher-cluster 95% intervals.\nRaw diamond is descriptive without an interval. No causal interpretation; no universal rejection of sequencing or physical tunneling.')

a=pd.read_csv(OUT/'results/command_prediction.csv')
fig,ax=plt.subplots(figsize=(10.5,5.4));fig.subplots_adjust(left=.31,right=.97,bottom=.25,top=.82)
ax.errorbar(1e4*a.brier_gain,[1,0],xerr=[1e4*(a.brier_gain-a.gain_ci_low),1e4*(a.gain_ci_high-a.brier_gain)],fmt='o',capsize=5,color=BLUE);ax.axvline(0,color=GRAY,ls='--');ax.set_yticks([1,0],['Both player identities held\n803 swings','Known players\n12,197 swings']);ax.set_ylim(-.5,1.5);ax.set_xlabel('Baseline Brier − augmented Brier (×10⁻⁴); positive is better');ax.grid(axis='x',alpha=.15)
fig.suptitle('Surprise adds no demonstrated chronological predictive gain',fontsize=16)
export(fig,'03_surprise_forward_test','Fixed logistic baseline includes location, count, type, physical quality and raw glove miss. Augmented model adds type surprise.\nTraining: 7,203 earlier swings. Player-bootstrap 95% intervals condition on fixed fits; post-selection exploratory comparison.')

b=pd.read_csv(OUT/'results/command_blocks.csv');b=b[b.targets.eq(10)].dropna(subset=['disp','miss','release_drift_in']);b['spread_in']=12*b.disp
bx=b.spread_in-b.groupby('player').spread_in.transform('mean');by=b['miss']-b.groupby('player')['miss'].transform('mean');corr=float(bx.corr(by))
fig,axes=plt.subplots(1,2,figsize=(12,5.6));fig.subplots_adjust(left=.08,right=.97,bottom=.24,top=.80,wspace=.30)
axes[0].scatter(b.spread_in,b['miss'],s=10,alpha=.22,color=BLUE);axes[0].set_xlabel('Within-block location SD (inches)');axes[0].set_ylabel('Mean raw glove-target miss (inches)');axes[0].set_title('Different observed measurements')
axes[1].scatter(bx,by,s=10,alpha=.22,color=BLUE);axes[1].axhline(0,color=GRAY,lw=.7);axes[1].axvline(0,color=GRAY,lw=.7);axes[1].set_xlabel('Player-centered location SD (inches)');axes[1].set_ylabel('Player-centered glove miss (inches)');axes[1].set_title(f'Within-player correlation: {corr:.2f}')
fig.suptitle('Location dispersion is not accuracy to a pre-pitch target proxy',fontsize=17)
export(fig,'04_location_vs_target_proxy',f'{len(b):,} complete 10-four-seam blocks with all 10 targets, selected 2025 starter outings. Descriptive correlation only.\nRaw glove targets can differ from intended destinations; no inferred full-season target calibration is used.')
save('results/location_target_diagnostic.csv',pd.DataFrame([dict(blocks=len(b),pitchers=b.player.nunique(),raw_correlation=float(b.spread_in.corr(b['miss'])),within_player_correlation=corr)]))

a=pd.read_csv(OUT/'results/forecast_screen.csv');a=a[a.cohort.eq('held_players')&a.id.isin([17,32,34,81,83])].copy();a=a.set_index('id').loc[[32,34,17,81,83]].reset_index();scale=100/(a.baseline_rmse**2)
fig,ax=plt.subplots(figsize=(11,6));fig.subplots_adjust(left=.35,right=.97,bottom=.22,top=.82)
ax.errorbar(a.mse_gain*scale,range(5),xerr=[(a.mse_gain-a.gain_ci_low)*scale,(a.gain_ci_high-a.mse_gain)*scale],fmt='o',capsize=4,color=BLUE);ax.axvline(0,color=GRAY,ls='--');ax.set_yticks(range(5),['#32 Release drift → location SD\n78 blocks / 19 held pitchers','#34 Movement loss → velocity\n78 blocks / 19 held pitchers','#17 Length variability → exit velocity\n123 blocks / 62 held batters','#81 Bat-speed change → contact\n123 blocks / 62 held batters','#83 Speed variability → contact proxy\n123 blocks / 62 held batters']);ax.invert_yaxis();ax.set_xlabel('MSE reduction as % of baseline MSE; positive is better');ax.grid(axis='x',alpha=.15)
fig.suptitle('Mechanical warning features do not show reliable added forecast value',fontsize=15)
export(fig,'05_early_warning_forecasts','Chronological August 2026 evaluation; training players and responses are separate. All features learned from earlier observed history.\nNominal player-bootstrap intervals condition on fitted models; future complete-block selection and exploratory model choice remain.')

a=pd.read_csv(OUT/'results/promoted_priority_associations.csv');s=a[a.id.eq(73)].iloc[0]
fig,ax=plt.subplots(figsize=(10,4.9));fig.subplots_adjust(left=.18,right=.96,bottom=.27,top=.80)
ax.axvspan(-.5,.5,color=GRAY,alpha=.12);ax.errorbar([12*s.estimate],[0],xerr=[[12*(s.estimate-s.ci_low)],[12*(s.ci_high-s.estimate)]],fmt='o',capsize=6,color=BLUE,ms=8);ax.axvline(0,color=GRAY,ls='--');ax.set_yticks([]);ax.set_ylim(-1,1);ax.set_xlim(-.7,.7);ax.set_xlabel('Next tracked swing-length difference (inches)\nPrior runners-on strikeout minus bases-empty strikeout');ax.grid(axis='x',alpha=.15)
fig.suptitle('Little measured swing shortening after a runners-on strikeout',fontsize=16)
export(fig,'06_strikeout_followup_mechanics','35,314 tracked swings in 1,648 games; 610 batters and 747 pitchers. Adjusted nominal clustered 95% interval.\nShading: ±0.5-inch post-pilot planning yardstick. Measured length depends on timing; no claim about intended mechanics or causation.')
dump('results/figure_manifest.json',manifest);print('Exported',len(manifest),'scientific/decision diagnostics in SVG, vectorPDF and300dpiPNG')
