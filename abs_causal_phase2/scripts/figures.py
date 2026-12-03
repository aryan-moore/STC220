from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BLUE='#23647d';ORANGE='#d96810';GREY='#b8b8b8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.titlesize':14,'axes.labelsize':12,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
manifest=[]
def export(fig,name,caption):
 fig.text(.025,.02,caption,fontsize=9,color='#444444',va='bottom')
 for ext in ['svg','pdf','png']:
  path=OUT/'figures'/(name+'.'+ext);path.parent.mkdir(parents=True,exist_ok=True);fig.savefig(path,dpi=300,facecolor='white')
 manifest.append(dict(figure=name,caption=caption));plt.close(fig)
entry=pd.read_csv(OUT/'results/extra_entry_team_games.csv')
fig,ax=plt.subplots(figsize=(10,5.5));fig.subplots_adjust(left=.10,right=.97,bottom=.25,top=.83)
counts=entry.end9_inventory.value_counts().sort_index();ax.bar([0,1,2],counts,color=[ORANGE,BLUE,BLUE],width=.6)
for i,n in counts.items():ax.text(i,n+3,str(n),ha='center',weight='bold',fontsize=15)
ax.set_xticks([0,1,2],['0: replenished to 1','1: retains 1','2: retains 2']);ax.set_ylabel('Team-games entering the tenth');ax.set_ylim(0,190);ax.grid(axis='y',alpha=.15)
fig.suptitle('112 of 342 extra-inning team entries receive a challenge',fontsize=17)
export(fig,'01_extra_entry_inventory','171 permitted extra-inning games; 112 recipient team-games occur in 92 games. Shared offensive/defensive bank.\nGrants are replayed under the verified rule, not independently randomized assignments.')

w=pd.read_csv(OUT/'results/extra_windows_by_end9_inventory.csv');w=w[w.end9_inventory.eq(0)&w.window.isin(['8','9','10'])].set_index('window').loc[['8','9','10']]
threshold=pd.read_csv(OUT/'results/extra_availability_thresholds.csv');threshold=threshold[threshold.end9_inventory.eq(0)]
fig,axes=plt.subplots(1,2,figsize=(13,5.8));fig.subplots_adjust(left=.07,right=.98,bottom=.25,top=.78,wspace=.28)
x=np.arange(3);axes[0].bar(x,w.available_take_proxy,color=BLUE,label='Positive bank');axes[0].bar(x,w.unavailable_takes,bottom=w.available_take_proxy,color=GREY,label='Bank exhausted')
for i,n in enumerate(w.available_take_proxy):axes[0].text(i,n/2,str(n),ha='center',va='center',color='white',weight='bold')
axes[0].set_xticks(x,['8th','9th','10th']);axes[0].set_ylabel('Original adverse takes');axes[0].set_title('Same end-nine-exhausted cohort');axes[0].legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,1.29),ncol=2,fontsize=10)
axes[1].bar(range(4),threshold.team_games,color=ORANGE)
for i,n in enumerate(threshold.team_games):axes[1].text(i,n+2,str(n),ha='center',weight='bold')
axes[1].set_xticks(range(4),['All','≥1','≥5','≥10']);axes[1].set_ylim(0,133);axes[1].set_ylabel('Recipient team-games');axes[1].set_title('Tenth-inning available-take counts');axes[1].set_xlabel('Inventory-supported opportunity threshold')
for ax in axes:ax.grid(axis='y',alpha=.15)
fig.suptitle('Replenishment restores access; follow-up availability still varies',fontsize=17,y=.98)
export(fig,'02_extra_opportunity_accounting','112 recipients remain in the main sample, including two with no tenth-inning adverse take. Thresholds are diagnostics only.\nPositive bank plus adverse take is an eligibility proxy. End-nine grouping selects on past decisions; these are not causal pre-trends.')

rd=pd.read_csv(OUT/'results/rd_bandwidth_support.csv');d=json.loads((OUT/'results/rd_outlier_trace.json').read_text())
fig,axes=plt.subplots(1,2,figsize=(12,5.6));fig.subplots_adjust(left=.08,right=.98,bottom=.25,top=.80,wspace=.29)
for j,(role,col) in enumerate([('Batter',ORANGE),('Defense',BLUE)]):
 s=rd[rd.role.eq(role)].sort_values('bandwidth_inches');axes[0].bar(np.arange(3)+(j-.5)*.35,s.n,.35,label=role,color=col)
 for i,n in enumerate(s.n):axes[0].text(i+(j-.5)*.35,n+18,str(n),ha='center',fontsize=10)
axes[0].set_xticks(range(3),['±0.25','±0.5','±1.0']);axes[0].set_xlabel('Independent proxy bandwidth (inches)');axes[0].set_ylabel('First reviews');axes[0].set_ylim(0,1200);axes[0].legend(frameon=False,fontsize=10)
axes[1].axvline(0,color=GREY,ls='--');axes[1].barh([1,0],[d['local_independent_margin'],d['feed_coordinate_margin']],color=[ORANGE,BLUE],height=.45)
axes[1].set_yticks([1,0],['Local Statcast\ninputs','Live-feed\ninputs'],fontsize=10);axes[1].set_xlabel('Same geometry formula, margin (inches)');axes[1].set_xlim(-.65,1.05)
for y,v in [(1,d['local_independent_margin']),(0,d['feed_coordinate_margin'])]:axes[1].text(v+(.03 if v>0 else -.03),y,f'{v:+.3f}',ha='left' if v>0 else 'right',va='center')
axes[1].set_title('One permitted review: officially confirmed')
fig.suptitle('RD support exists; exact assignment measurement remains unresolved',fontsize=16,y=.97)
export(fig,'03_rd_support_and_provenance','Outlier: game 825000, PA 31, pitch 3. Both margins are reconstructed; neither is a verified official signed assignment score.\nThe official feed confirms the existing failed-review label. No outcome-signed running variable or outcome RD was used.')

s=json.loads((OUT/'results/sequential_summary.json').read_text());fig,ax=plt.subplots(figsize=(11,4.6));fig.subplots_adjust(left=.09,right=.97,bottom=.28,top=.70)
known=s['available_requests'];unknown=s['unrequested_available_takes'];ax.barh([0],known,color=ORANGE,label='Reviewed: official result observed');ax.barh([0],unknown,left=known,color=BLUE,label='Not reviewed: potential review result unknown')
ax.text(known+unknown/2,0,f'{unknown:,} unchosen verdicts unknown',ha='center',va='center',color='white',weight='bold');ax.set_yticks([]);ax.set_xlabel('Inventory-supported regulation adverse takes');handles,labels=ax.get_legend_handles_labels();fig.legend(handles,labels,frameon=False,loc='upper center',bbox_to_anchor=(.5,.88),ncol=2,fontsize=9)
fig.suptitle('273,270 observed decision opportunities do not supply all potential verdicts',fontsize=15,y=.98)
export(fig,'04_sequential_outcome_observation',f'{known:,} reviews have official outcomes. Unreviewed review-mediated correction counts are zero; success under a hypothetical request is unknown.\nG-methods could infer missing potential verdicts under exchangeability/support; those causal assumptions are not established here.')

c=pd.read_csv(OUT/'results/extra_first_pitch_context.csv');fig,ax=plt.subplots(figsize=(10,5.2));fig.subplots_adjust(left=.10,right=.97,bottom=.25,top=.83)
ax.bar(c.inning.astype(str),100*c.runner_second_fraction,color=[BLUE,BLUE,ORANGE])
for i,row in enumerate(c.itertuples()):ax.text(i,100*row.runner_second_fraction+2,f'{row.runner_second}/{row.half_innings}',ha='center',weight='bold')
ax.set_ylim(0,115);ax.set_ylabel('Runner on second at first delivered pitch (%)');ax.set_xlabel('Inning, within the same 171 extra-inning games');ax.grid(axis='y',alpha=.15)
fig.suptitle('The ninth-to-tenth boundary also changes the game state',fontsize=17)
export(fig,'05_extra_boundary_context','First complete pitch record of each half-inning; missing baserunners remain missing, not filled from later pitches.\nThis state change obstructs a smooth-time scarcity comparison; no causal request-rate discontinuity is estimated.')

a=pd.read_csv(OUT/'results/extra_known_zero_accounting.csv');fig,ax=plt.subplots(figsize=(10,5.2));fig.subplots_adjust(left=.27,right=.96,bottom=.26,top=.83)
ax.errorbar(a.mean_enabled_per_recipient,[1,0],xerr=[a.mean_enabled_per_recipient-a.working_ci_low,a.working_ci_high-a.mean_enabled_per_recipient],fmt='o',color=BLUE,capsize=5,ms=8);ax.axvline(0,color=GREY,ls='--');ax.set_yticks([1,0],['Own-team requests','Successful ABS corrections']);ax.set_xlabel('Enabled tenth-inning count per actual recipient team-game');ax.set_ylim(-.5,1.5);ax.grid(axis='x',alpha=.15)
fig.suptitle('A narrow access effect has a known-zero no-eligibility baseline',fontsize=16)
export(fig,'06_known_zero_access_accounting','112 recipient team-games in 92 games: 36 requests and 17 successful corrections. No-grant own-request count is zero by rule.\nWorking game/team-cluster 95% sampling intervals; not randomized-policy uncertainty, a scarcity-rate effect or a run/win benefit.')
dump('results/figure_manifest.json',manifest)
print('Exported',len(manifest),'diagnostic figures in SVG/PDF/300-dpi PNG')
