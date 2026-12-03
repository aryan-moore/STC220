from common import *
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'plot_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch,Rectangle
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
figdir=OUT/'figures';figdir.mkdir(exist_ok=True)
def finish(fig,name):
 if any(t.get_position()[1]<.1 for t in fig.texts):fig.subplots_adjust(bottom=.24)
 fig.savefig(figdir/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(figdir/(name+'.svg'),bbox_inches='tight');plt.close(fig)

# Illustrative20-inch base-zone height. Actual analysis uses each batter's recorded bounds.
xx=np.linspace(-14,14,460);zz=np.linspace(-5,25,490);x,z=np.meshgrid(xx,zz);u=abs(x)-8.5;v=np.maximum(-z,z-20);rho=np.hypot(np.maximum(u,0),np.maximum(v,0));inside=(u<=0)&(v<=0)
d=np.where(inside,-np.minimum(-u,-v)-1.45,rho-1.45);corner=(u>0)&(v>0);tangent=np.where(u>0,-v,-u);face=~corner&(tangent>=0)&(tangent<=3);domain=(d>=-1.25)&(d<=3)&(abs(d)>.5)
a=np.zeros_like(x);a[domain&face]=1;a[domain&corner]=2
fig,ax=plt.subplots(figsize=(7.1,6.6));ax.imshow(a,extent=[xx.min(),xx.max(),zz.min(),zz.max()],origin='lower',cmap=ListedColormap(['white','#f3be68','#739ac6']),vmin=0,vmax=2,aspect='equal',interpolation='nearest')
ax.contour(x,z,d,levels=[0],colors=['#17344a'],linewidths=1.5);ax.add_patch(Rectangle((-8.5,0),17,20,fill=False,ls='--',ec='#555',lw=1))
ax.set(xlabel='Horizontal ball-center position (inches, catcher coordinates)',ylabel='Vertical position above base-zone bottom (inches)',title='Primary corner comparison: curved sectors and adjacent faces')
ax.legend(handles=[Patch(color='#739ac6',label='Rounded-corner sectors'),Patch(color='#f3be68',label='Adjacent straight-edge sectors')],loc='center',framealpha=.96)
fig.text(.5,.015,'Solid line: ball-center ABS boundary (radius 1.45 in). Dashed: base rectangle.\nWhite strip excludes ±0.5 in; common signed-distance range [−1.25,+3] in.\nIllustrative height 20 in; actual analysis uses batter-specific bounds.',ha='center',fontsize=8.5)
finish(fig,'01_primary_geometry')

r=pd.read_csv(OUT/'results/project19_models.csv')
names=[('primary','Primary: adjacent faces'),('broad','Broad: all straight edges'),('strict','Strict curved sector'),('vertex2','Two-boundary neighborhood*'),('quadratic_spatial','Quadratic location terms'),('game_fixed_effects','Game fixed effects'),('exclude_top3_catchers','Exclude3 highest-exposure catchers'),('exclude_top3_teams','Exclude3 highest-exposure teams'),('review_score_overlap','Review-score overlap target*')]
fig,ax=plt.subplots(figsize=(8.5,5.5));y=np.arange(len(names))[::-1]
for yy,(name,label) in zip(y,names):
 a=r[(r.model.eq(name))&r.outcome.eq('attempt')].iloc[0];color='#1a5e83' if name=='primary' else '#6d7479'
 ax.errorbar(a.estimate*100,yy,xerr=np.array([[a.estimate-a.ci_low],[a.ci_high-a.estimate]])*100,fmt='o',capsize=3,color=color)
ax.axvline(0,color='black',lw=.8);ax.set(yticks=y,yticklabels=[x[1] for x in names],xlabel='Difference in defensive request rate (percentage points), 95% CI',title='Corner association depends on comparator and model')
ax.grid(axis='x',alpha=.15);fig.text(.5,.01,'*Different exposure/overlap target. Review score is trained on selected reviews; it is not unchallenged truth.\nAll estimates exploratory; intervals are pointwise. Fewer requests does not establish missed corrections.',ha='center',fontsize=8.5)
finish(fig,'02_corner_robustness')

r=pd.read_csv(OUT/'results/project29_models.csv');fig,axes=plt.subplots(1,2,figsize=(11.4,4.8),sharey=True)
models=['primary','buffer','pitcher_game','without_physics','exact_overlap'];labels=['Primary, with pitch physics','Exclude half-inch ambiguity','Pitcher-game fixed effects','Without velocity/movement','Exact context overlap']
for ax,role,bound in zip(axes,['Batter','Defense'],[1,.5]):
 ax.axvspan(-bound,bound,color='#deebdf',alpha=.8);ax.axvline(0,color='black',lw=.8)
 for j,model in enumerate(models):
  a=r[r.model.eq(model+'_'+role)].iloc[0];yy=len(models)-j-1
  ax.plot([a.ci_low*100,a.ci_high*100],[yy,yy],color='#6b7882',lw=1.3)
  ax.plot([a.ci90_low*100,a.ci90_high*100],[yy,yy],color='#175c85',lw=4)
  ax.plot(a.estimate*100,yy,'o',color='#175c85',ms=4)
 ax.set(title=role+' opportunities',xlabel='Change-minus-repeat request rate (pp)',yticks=np.arange(5)[::-1],yticklabels=labels);ax.grid(axis='x',alpha=.15)
axes[0].set_xlim(-1.15,1.15);axes[1].set_xlim(-.65,.65)
fig.suptitle('Pitch-family transitions: bounded overall associations',y=1.02,fontsize=13)
fig.text(.5,.01,'Thin intervals: 95%; thick: 90% for TOST. Shading: bounds ±1 pp batting / ±0.5 pp defense.\nBatting equivalence within ±0.5 pp is not established. Conditional associations, not total sequencing effects.',ha='center',fontsize=8.5)
finish(fig,'03_sequence_equivalence')

s=pd.read_csv(OUT/'results/project46_player_role_support.csv').pivot(index='player',columns='role',values='own_requests')
fig,ax=plt.subplots(figsize=(6.9,5.4));ax.scatter(s.Batter,s.Catcher,s=28,alpha=.7,color='#365e83');ax.axvline(5,ls='--',color='#888');ax.axhline(5,ls='--',color='#888');ax.set_xscale('log');ax.set_yscale('log');ax.set(xlabel='Actual batter-initiated requests per paired player',ylabel='Actual catcher-initiated requests per paired player',title='Paired-role sample: batting reviews are the bottleneck')
fig.text(.5,.015,'73 paired players; 293 batting requests and 2,548 catching.\nOnly 23 have ≥5 requests in both roles. No new outcome model fitted.',ha='center',fontsize=9);ax.grid(alpha=.15)
finish(fig,'04_paired_role_support')

a=pd.read_csv(OUT/'results/project19_spatial_distribution.csv').query("definition=='primary'")
f=[]
for col,label in [('opportunities','All primary opportunities'),('requests','Actual defensive requests'),('wins','Successful defensive requests')]:
 f.append((label,float(a.loc[a.corner.eq(1),col].sum()/a[col].sum()),int(a[col].sum())))
fig,ax=plt.subplots(figsize=(7.7,4.4));bars=ax.barh(np.arange(3)[::-1],[x[1]*100 for x in f],color=['#779bbc','#4d7e9f','#24566f'])
for bar,(_,fraction,n) in zip(bars,f):ax.text(bar.get_width()+.7,bar.get_y()+bar.get_height()/2,f'{fraction:.1%} (denominator {n:,})',va='center',fontsize=9)
ax.set(yticks=np.arange(3)[::-1],yticklabels=[x[0] for x in f],xlabel='Share located in rounded-corner sectors (%)',xlim=(0,66),title='Successful reviews have a different spatial distribution')
fig.text(.5,.01,'These denominators differ. Spatial composition and request selection prevent interpreting this as lost value\nor a causal effect of corner location. Official success is observed only for actual reviews.',ha='center',fontsize=8.5)
finish(fig,'05_successful_review_distribution')
dump('logs/figure_manifest.json',{p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(figdir.iterdir()) if p.suffix in ['.png','.svg']})
print('Saved five figures in PNG and SVG')
