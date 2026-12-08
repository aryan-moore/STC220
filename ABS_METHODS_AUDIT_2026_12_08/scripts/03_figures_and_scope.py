from common import *
os.environ.setdefault('MPLCONFIGDIR',str(B/'mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pymupdf
from pdf_reports import prose
NAVY='#164B63';ORANGE='#C06730';GREY='#707980'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':'black','axes.labelcolor':'black','pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
def finish(fig,name,caption):
 fig.text(.02,.018,prose(caption),fontsize=9.4,va='bottom',linespacing=1.35)
 for t in fig.findobj(matplotlib.text.Text):
  if '$' not in t.get_text():t.set_text(prose(t.get_text()))
 for ext in ['pdf','svg','png']:fig.savefig(F/(name+'.'+ext),dpi=230,bbox_inches='tight',pad_inches=.15)
 plt.close(fig)
def box(ax,x,y,w,h,text,color=NAVY):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.008,rounding_size=.006',edgecolor=color,facecolor='white',linewidth=1.3));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=11,linespacing=1.5)
def arrow(ax,x0,y0,x1,y1):ax.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle='-|>',color='black',lw=1.1))
def flow():
 fig,ax=plt.subplots(figsize=(13,11));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
 box(ax,.25,.89,.5,.07,'Permitted source: 573,061 event/pitch rows\n1,942 games = 603 training + 1,339 exploration')
 box(ax,.01,.77,.29,.07,'Training: 177,218 rows\n603 games; no primary estimates')
 box(ax,.35,.77,.38,.07,'Exploration: 395,843 rows\n1,339 games; primary source')
 box(ax,.76,.77,.23,.07,'483 reserved game IDs\nNo outcomes read',GREY);arrow(ax,.4,.89,.2,.84);arrow(ax,.6,.89,.54,.84)
 box(ax,.35,.66,.38,.07,'Regulation: 390,457 rows\nRemove 5,386 extra-inning rows');arrow(ax,.54,.77,.54,.73)
 box(ax,.35,.55,.38,.07,'Delivered regulation: 389,569\nRemove 888 automatic events');arrow(ax,.54,.66,.54,.62)
 stages=[('Original called strikes\n62,944','Original called balls\n140,100'),('Remove position-player proxy112\n62,832','Remove position-player proxy296\n139,804'),('Remove missing/invalid geometry29\n62,803','Remove missing/invalid geometry74\n139,730'),('Remove zero allowance4,300\n58,503 eligible batting opportunities','Remove zero allowance9,944\n129,786 eligible defensive opportunities')]
 for i,(left,right) in enumerate(stages):
  y=.44-i*.095;box(ax,.06,y,.40,.064,left);box(ax,.55,y,.40,.064,right)
  if i:arrow(ax,.26,y+.095,.26,y+.064);arrow(ax,.75,y+.095,.75,y+.064)
 arrow(ax,.48,.55,.26,.504);arrow(ax,.60,.55,.75,.504)
 fig.suptitle('Verified sample construction: count opportunities before outcomes',fontsize=17,y=.99)
 finish(fig,'01_sample_construction_flow','The first stream is shared; do not add its row counts across roles. No additional rows are removed by ordinary-description or pitchout filters within these called-pitch branches.\nFinal batting: one/two left16,567/41,936; requests755/1,849; official overturns352/942. Defense:37,321/92,465; requests746/2,357; overturns435/1,364.\nSource: results/sample_construction.csv, raw_counts.csv and independent inventory replay. Eligibility remains a tracked/ordinary-call proxy, not every certified legal opportunity.')
def methods_flow():
 fig,ax=plt.subplots(figsize=(13,8));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off');box(ax,.25,.84,.5,.10,'Eligible adverse original calls; pre-review allowance\nZ=1: one remaining; Z=0: two remaining')
 box(ax,.03,.61,.42,.13,'Availability model: predict e(X)=P(Z=1|X)\nC=1 ridge; context, geometry, player/team IDs\nThis predicts allowance, not request/success')
 box(ax,.54,.61,.42,.13,'Raw counts: requests A and official overturns Y\nSame opportunity denominator, Y≤A\nUnreviewed pitches have no official error label');arrow(ax,.4,.84,.25,.74);arrow(ax,.6,.84,.75,.74)
 box(ax,.03,.38,.42,.13,'Overlap weights: one→1−e; two→e\nWithin each allowance: R=ΣwA/Σw; C=ΣwY/Σw\nSelected success Q=ΣwY/ΣwA; C=R×Q');arrow(ax,.24,.61,.24,.51);arrow(ax,.75,.61,.45,.45)
 box(ax,.54,.38,.42,.13,'Opportunity-derived common cells\nInning × count × stance × score × margin band\nAt each allowance: ≥5 calls in ≥3 games');arrow(ax,.75,.61,.75,.51)
 box(ax,.26,.15,.48,.13,'Full-fit function held fixed; apply support mask\nRenormalize weights over a different population\nFit-aware paired intervals; grouping choices fixed');arrow(ax,.24,.38,.40,.28);arrow(ax,.75,.38,.60,.28)
 fig.suptitle('What the primary analysis actually does',fontsize=17,y=.99)
 finish(fig,'02_methodology_flow','The primary weighting model has no challenge-outcome regression. Full empirical standardization/AIPW, restricted refitting and direct spatial request models are separate analyses.\nAll contrasts are one minus two. Models do not randomize availability; prior failed requests distinguish the states. Sources: original methods and results/data_model_audit.json.')
def balance():
 b=pd.read_csv(R/'balance_all_features.csv');fig,axs=plt.subplots(1,2,figsize=(13,7.8))
 for ax,role in zip(axs,ROLES):
  a=b[b.role.eq(role)].assign(rank=lambda x:x.smd_before.abs()).nlargest(12,'rank').sort_values('rank');y=np.arange(len(a));ax.scatter(a.smd_before.abs(),y,color=GREY,label='Before weighting',s=40);ax.scatter(a.smd_after.abs(),y,color=NAVY,label='After weighting',s=40);ax.hlines(y,np.minimum(a.smd_before.abs(),a.smd_after.abs()),np.maximum(a.smd_before.abs(),a.smd_after.abs()),color='#AEB5BA',lw=1);ax.set_yticks(y,a.feature.str.replace('location_','x/z basis ',regex=False),fontsize=9);ax.set_xlim(0,.72);ax.axvline(.1,color=ORANGE,ls=':',lw=1);ax.set_title(('Batting' if role=='Batter' else 'Defense')+f'\nAll-feature maximum {b[b.role.eq(role)].smd_before.abs().max():.3f} → {b[b.role.eq(role)].smd_after.abs().max():.3f}',fontsize=12);ax.set_xlabel('Absolute standardized mean difference');ax.grid(axis='x',alpha=.2);ax.legend(frameon=False,fontsize=9)
 fig.suptitle('Overlap weights improve measured feature balance',fontsize=17,y=.99);fig.tight_layout(rect=[0,.16,1,.94],w_pad=2)
 finish(fig,'03_covariate_balance','Twelve largest BEFORE-weighting gaps per role, selected from covariates only; every nonconstant design feature is in balance_all_features.csv.\nDenominator is the same full-cohort pooled within-state SD before/after. Dotted0.10 is a descriptive reference, not a test of identification.\nSmall feature gaps do not establish balance of private information, prior failures, rare correction events or unmeasured confounders.')
def scope():
 inventory=[];posters=[]
 for path,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in ['.git','.venv','__pycache__','ABS_METHODS_AUDIT_2026_12_08','ABS_EXPECTED_VALUE_EXTENSION_2026_12_08']]
  for name in fs:
   p=Path(path)/name
   if not p.is_file():continue
   rel=str(p.relative_to(ROOT));inventory.append(dict(path=rel,bytes=p.stat().st_size,suffix=p.suffix,content_reviewed='Relevant analysis code/results inspected; other files inventoried only'))
   if p.suffix=='.pdf' and ('poster' in name.lower()):
    try:
     d=pymupdf.open(p);text='\n'.join(x.get_text() for x in d);posters.append(dict(path=rel,pages=len(d),text_characters=len(text),has_one_two_comparison=('one' in text.lower() and 'two' in text.lower()),contains_retention_claim='88.5' in text,contains_11_percent='11.0' in text,scope='Text/content inventory; layout is not redesigned.'));(S/('poster_text_'+str(len(posters))+'.txt')).write_text(rel+'\n\n'+text)
    except Exception as e:posters.append(dict(path=rel,error=str(e)))
 save('repository_inventory',pd.DataFrame(inventory));save('poster_version_inventory',pd.DataFrame(posters));print('Inventoried',len(inventory),'files; read',len(posters),'poster PDFs. Reserved/full-season pitch artifacts were not decoded.')
def main():flow();methods_flow();balance();scope();print('Built exact flowcharts, balance exhibit and review scope.')
if __name__=='__main__':main()
