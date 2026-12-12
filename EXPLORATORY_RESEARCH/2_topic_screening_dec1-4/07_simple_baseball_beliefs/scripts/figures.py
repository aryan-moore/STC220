from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'figure.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
PRIMARY={'H1':'repeat','H2':'next_geo_zone','H3':'next_geo_zone'}
TITLE={'H1':'Hard-hit versus weak outs: next-pitch family repetition','H2':'Walk versus bases-empty single: next-first-pitch zone rate','H3':'Infield error versus infield single: next-first-pitch zone rate'}
def main():
 r=pd.read_csv(OUT/'results/estimates.csv');order=['development_2021_2024']+[str(y) for y in range(2021,2027)]
 for h in PRIMARY:
  z=r[r.hypothesis.eq(h)&r.outcome.eq(PRIMARY[h])&r.model.isin(['raw','main'])];fig,ax=plt.subplots(figsize=(10,5.5));margin=3 if h=='H1' else 2
  ax.axvspan(-margin,margin,color='#187C80',alpha=.08,label=f'Operational ±{margin}-point margin');ax.axvline(0,color='gray',lw=.8)
  for model,offset,color,label in [('raw',-.12,'#AEB2B5','Raw'),('main',.12,'#187C80','Adjusted')]:
   g=z[z.model.eq(model)].set_index('period').loc[order];b=g.estimate.to_numpy()*100;lo=g.ci_low.to_numpy()*100;hi=g.ci_high.to_numpy()*100;ax.errorbar(b,np.arange(len(g))+offset,xerr=[b-lo,hi-b],fmt='o',capsize=3,color=color,label=label)
  g=z[z.model.eq('main')].set_index('period').loc[order];labels=[f'2021–24 pooled (n={int(g.loc[order[0],"n"]):,})']+[f'{y} (n={int(g.loc[str(y),"n"]):,})' for y in range(2021,2027)]
  ax.set_yticks(range(len(order)),labels);ax.invert_yaxis();ax.axhline(.5,color='gray',lw=.6,ls='--');ax.set_xlabel('Exposure minus comparison (percentage points)');ax.set_title(TITLE[h]);ax.legend(fontsize=8,loc='best')
  fig.suptitle('Exploratory associations; 95% working game/pitcher-clustered intervals',fontsize=11);fig.text(.5,.005,'Pooled development includes 2021–24 annual rows. Later seasons are exploratory replications, not independent confirmation.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.035,1,.97]);fig.savefig(OUT/'figures'/f'{h}_primary.png',bbox_inches='tight');fig.savefig(OUT/'figures'/f'{h}_primary.pdf',bbox_inches='tight');plt.close(fig)
  save(f'figure_{h}_data.csv',z)
 print('Three figures built, one per project')
if __name__=='__main__':main()
