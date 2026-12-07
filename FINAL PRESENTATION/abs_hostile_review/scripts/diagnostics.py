from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t

plt.rcParams.update({'font.family':'Arial','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
NAVY='#14263D';RED='#B33A3A';SLATE='#64748B'
def export(fig,name):
 for ext in ['pdf','svg','png']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=180)
 plt.close(fig)
def raw_ci(s,y,conditional=False):
 if conditional:s=s[s.attempt.eq(1)]
 v=s[y].to_numpy();p=v.mean();score=(v-p)/len(v);ss=pd.Series(score).groupby(s.game_pk.to_numpy()).sum();g=len(ss)
 se=np.sqrt(ss@ss*g/(g-1)) if g>1 else np.nan
 return p,max(0,p-t.ppf(.975,g-1)*se),min(1,p+t.ppf(.975,g-1)*se)
def main():
 s=load('Defense');profiles=[];iv=[];margin=[]
 fig,axs=plt.subplots(1,2,figsize=(11,4.6))
 for bank,col in [(2,NAVY),(1,RED)]:
  vals=[]
  for inning,g in s[s.own_inventory.eq(bank)].groupby('inning'):
   p,lo,hi=raw_ci(g,'attempt');vals.append((inning,p,lo,hi));iv.append(dict(bank=bank,inning=inning,n=len(g),requests=int(g.attempt.sum()),rate=p,ci_low=lo,ci_high=hi,ci_scope='game-cluster raw interval within inning; no adjustment'))
  a=np.array(vals);axs[0].errorbar(a[:,0],a[:,1]*1000,yerr=[(a[:,1]-a[:,2])*1000,(a[:,3]-a[:,1])*1000],label=f'{bank} challenge'+('' if bank==1 else 's'),color=col,marker='o',capsize=2)
  gg=s[s.own_inventory.eq(bank)].groupby('inning').size();axs[1].plot(gg.index,gg.values,color=col,marker='o',label=f'{bank} challenge'+('' if bank==1 else 's'))
 axs[0].set(xlabel='Inning',ylabel='Requests per 1,000 eligible called balls',title='Raw review frequency changes with game stage');axs[1].set(xlabel='Inning',ylabel='Eligible called balls',title='One-challenge opportunities are scarce early');axs[0].legend();axs[1].legend();fig.tight_layout();export(fig,'supporting_inning_frequency')
 fig,axs=plt.subplots(1,2,figsize=(11,4.6),sharey=True)
 labels=['≤−3','−3 to −1','−1 to −0.5','−0.5 to 0','0 to 0.5','0.5 to 1','1 to 3','>3']
 for panel,flag in enumerate([True,False]):
  q=s[s.retained.eq(flag)&s.attempt.eq(1)];vals=[]
  for band in range(8):
   g=q[q.margin_bin.eq(band)]
   if len(g):p,lo,hi=raw_ci(g,'won_request');vals.append((band,p,lo,hi));margin.append(dict(retained=flag,margin_bin=band,n=len(g),corrections=int(g.won_request.sum()),success=p,ci_low=lo,ci_high=hi))
  a=np.array(vals);axs[panel].errorbar(a[:,0],a[:,1]*100,yerr=[(a[:,1]-a[:,2])*100,(a[:,3]-a[:,1])*100],fmt='o',color=RED if flag else SLATE,capsize=2)
  axs[panel].set(xticks=range(8),xticklabels=labels,ylim=(-4,104),ylabel='Official overturns / requested reviews (%)',title=('Retained' if flag else 'Excluded')+f' reviews: n={len(q):,}')
  axs[panel].tick_params(axis='x',rotation=45);axs[panel].set_xlabel('Signed reconstructed margin band (inches)')
 fig.suptitle('Observed success is almost determined by reconstructed margin sign\nZero-width intervals at 0/100% do not prove population certainty',fontsize=13);fig.tight_layout();export(fig,'supporting_margin_success')
 save('inning_frequency.csv',pd.DataFrame(iv));save('margin_success.csv',pd.DataFrame(margin))
 # Export the full density-location diagnostic already measured; no outcome claims from visual density.
 q=s[s.won_request.eq(1)].copy();save('correction_locations.csv',q[KEY+['balls','strikes','inning','own_inventory','stand','plate_x','plate_z','sz_top','sz_bot','z_norm','margin','retained']])
 fig,axs=plt.subplots(1,2,figsize=(9,5),sharex=True,sharey=True)
 for ax,flag,col in zip(axs,[True,False],[RED,SLATE]):
  g=q[q.retained.eq(flag)];ax.scatter(g.plate_x*12,g.z_norm,s=5,alpha=.6,color=col)
  from matplotlib.patches import Rectangle
  ax.add_patch(Rectangle((-8.5,0),17,1,fill=False,color=NAVY,lw=1.5));ax.set(xlim=(-12,12),ylim=(-.15,1.15),xlabel='Horizontal position (inches)',title=('Retained' if flag else 'Excluded')+f' successes: n={len(g):,}')
 axs[0].set_ylabel('Height relative to recorded zone (0=bottom, 1=top)');fig.suptitle('Broad location overlap; unequal group sizes limit density comparison\nRectangle is the core zone, not the radius-expanded ABS decision boundary',fontsize=12);fig.tight_layout();export(fig,'supporting_observed_locations')
 # All seven relaxations plus side-only refinement, without outcome selection.
 r=pd.read_csv(OUT/'results/restriction_relaxations.csv').query('role=="Defense"');est=pd.read_csv(OUT/'results/relaxation_estimates.csv').query('role=="Defense"')
 names={'reference':'Original fine cells','omit_inning':'Pool all innings','omit_count':'Pool all counts','omit_stance':'Pool batter stances','omit_score':'Pool score bands','omit_geometry':'Pool geometry bands','minimum_opportunities_1':'Min 1 opportunity (≥3 games)','minimum_games_1':'Min 1 game (≥5 opportunities)','geometry_side_only':'Use only geometry side'}
 fig,axs=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[1,1.15]})
 yy=np.arange(len(r));axs[0].barh(yy,r.correction_pct,color=[RED]+[NAVY]*8);axs[0].set(yticks=yy,yticklabels=[names[n] for n in r.rule],xlim=(0,106),xlabel='Successful defensive challenges retained (%)');axs[0].invert_yaxis()
 for i,row in enumerate(r.itertuples()):axs[0].text(row.correction_pct+1,i,f'{row.correction_pct:.1f}',va='center',fontsize=9)
 e=est.set_index('rule').loc[r.rule];axs[1].errorbar(e.estimate,yy,xerr=[e.estimate-e.ci_low,e.ci_high-e.estimate],fmt='o',color=NAVY,capsize=3);axs[1].axvline(0,color=SLATE,lw=1);axs[1].invert_yaxis();axs[1].set(yticks=yy,yticklabels=[],xlabel='One minus two: corrections / 1,000 opportunities\n95% fit-aware clustered working intervals')
 fig.suptitle('Relax one requirement at a time; keep the original fitted weights\nExploratory mechanism audit. These relaxations change the population, not the causal identification.',fontsize=13);fig.tight_layout();export(fig,'supporting_all_relaxations')
 # A worked observed support example, selected by context and count, not outcomes.
 cells=pd.read_csv(OUT/'results/cells_Defense.csv');ex=cells[(cells.inning==7)&(cells.stance=='R')&(cells.score==0)&(cells.geometry==4)&cells['count'].isin([0,11])].copy()
 assert len(ex)==2
 ex['count_label']=np.where(ex['count']==0,'0–0','3–2');ex['selection']='Illustrative fixed context: inning 7, R batter, score within 2, margin (0, 0.5] inches. Not a representative cell.'
 save('worked_support_example.csv',ex)
 print('Built four supporting diagnostic figures; retained every requested diagnostic table.')
if __name__=='__main__':main()
