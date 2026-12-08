"""Standalone research figures, independent of any poster layout."""
from pathlib import Path
import os
BASE=Path(__file__).resolve().parents[1];OUT=BASE.parent
os.environ.setdefault('MPLCONFIGDIR',str(BASE/'ADDITIONAL_SUPPORTING_MATERIAL/verification/mplconfig'))
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

D=BASE/'data';F=BASE/'figures';NAVY='#183650';ORANGE='#B75A11';GREY='#74818B'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#111111','text.color':'#111111','pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white'})
def finish(fig,name,caption):
 fig.text(.02,.015,caption,ha='left',va='bottom',fontsize=9.3,linespacing=1.4)
 for ext in ['pdf','svg','png']:fig.savefig(F/(name+'.'+ext),dpi=250,bbox_inches='tight')
 plt.close(fig)
def outcomes():
 d=pd.read_csv(D/'all_original_rate_estimates.csv');fig,axs=plt.subplots(3,2,figsize=(12,10),sharex=True)
 for col,role in enumerate(['Batter','Defense']):
  for row,(key,title,unit) in enumerate([('request','Requests','per 1,000 eligible calls'),('success','Success among requests','official overturns per 100 weighted requests'),('yield','Correction yield','official overturns per 1,000 eligible calls')]):
   ax=axs[row,col]
   for method,dx,color,mark,label in [('raw',-.055,GREY,'o','Observed raw rates'),('overlap_geometry',.055,NAVY,'D','Adjusted overlap target')]:
    q=d[(d.role==role)&(d.method==method)].set_index('outcome');rs=q.loc[[key+'_two',key+'_one']];y=rs.estimate.to_numpy();low=y-rs.ci_low.to_numpy();high=rs.ci_high.to_numpy()-y
    ax.errorbar(np.arange(2)+dx,y,yerr=np.vstack([low,high]),fmt=mark+'-',color=color,capsize=4,lw=1.7,ms=5,label=label)
   ax.set_title(('Batting: original called strikes' if role=='Batter' else 'Defense: original called balls')+'\n'+title,fontsize=12)
   ax.set_ylabel(['Requests / 1,000 calls','Overturns / 100 requests','Overturns / 1,000 calls'][row],fontsize=10);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.22);ax.set_xticks([0,1],['Two remaining','One remaining']);ax.set_xlim(-.25,1.25)
   if row==2:ax.set_xlabel('Team challenges remaining before the pitch')
 handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',ncol=2,bbox_to_anchor=(.5,.975),frameon=False)
 fig.suptitle('Challenge frequency, selected success and correction yield',fontsize=17,y=1.005)
 fig.tight_layout(rect=[0,.065,1,.95],h_pad=2)
 finish(fig,'01_challenge_use_raw_and_adjusted','All 1,339 exploration games, innings 1–9. Batting n = 58,503; defense n = 129,786. Bars: pointwise 95% working clustered CIs.\nRaw and adjusted estimates describe different covariate distributions. Conditional success uses the same opportunity weights as request rate and correction yield.')
def coverage():
 d=pd.read_csv(D/'defensive_coverage_and_estimates.csv').set_index('rule');keys=['full','F5','omit_inning','omit_count','omit_geometry'];labels=['All eligible calls','Reference restriction','Combine innings','Combine counts','Combine location bands'];y=np.arange(5)
 fig,(ax,bx)=plt.subplots(1,2,figsize=(13,5.6),gridspec_kw={'width_ratios':[1.1,1]})
 for j,(key,col,name) in enumerate([('opportunity_pct',NAVY,'Eligible called balls'),('request_pct',GREY,'Requests'),('correction_pct',ORANGE,'Official overturns')]):
  ax.barh(y+(j-1)*.22,d.loc[keys,key],height=.19,color=col,label=name)
 ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,105);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Retained / original (%)');ax.set_title('Observed coverage');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
 for i,key in enumerate(keys):
  r=d.loc[key];col=ORANGE if key=='F5' else NAVY
  bx.errorbar(r.estimate,i,xerr=[[r.estimate-r.ci_low],[r.ci_high-r.estimate]],fmt='D',color=col,capsize=4,ms=6)
  bx.text(.98,i+.32,f'{r.estimate:+.2f} [{r.ci_low:+.2f}, {r.ci_high:+.2f}]',transform=bx.get_yaxis_transform(),ha='right',fontsize=9,bbox=dict(facecolor='white',edgecolor='none',pad=1.2))
 bx.set_yticks(y,[]);bx.set_ylim(4.5,-.5);bx.set_xlim(-8,1);bx.axvline(0,color='#333333',lw=1);bx.set_xlabel('Official overturns per 1,000 eligible called balls\nOne remaining minus two remaining');bx.set_title('Adjusted correction-yield difference');bx.grid(axis='x',alpha=.2)
 fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.91),ncol=3,frameon=False)
 fig.suptitle('A support restriction can keep pitches while excluding successful reviews',fontsize=16,y=.99)
 fig.tight_layout(rect=[0,.14,1,.84],w_pad=2)
 finish(fig,'02_coverage_and_fixed_fit_estimates','Original defensive denominators: 129,786 called balls; 3,103 requests; 1,799 official overturns. Reference retains 114,908, 797 and 198.\nRight: original fitted weighting function held fixed; only included pitches change. Bars: pointwise 95% working CIs, not simultaneous bands.\nNegative values mean fewer observed overturns with one remaining in that weighted population. Pooling changes grouping only; location stays in the model.')
def counts():
 d=pd.read_csv(D/'count_specific_retention.csv');fig,axs=plt.subplots(1,2,figsize=(11,6));cmap=LinearSegmentedColormap.from_list('retention',['#F8FAFB','#7593AA'])
 for ax,key,title,den,ret in [(axs[0],'opportunity_pct','Eligible called balls',129786,114908),(axs[1],'correction_pct','Official overturns',1799,198)]:
  a=np.array([[d[(d.balls==b)&(d.strikes==s)].iloc[0][key] for s in range(3)] for b in range(4)])
  im=ax.imshow(a,vmin=0,vmax=100,cmap=cmap,aspect='auto')
  for b in range(4):
   for s in range(3):ax.text(s,b,f'{a[b,s]:.1f}%',ha='center',va='center',fontweight='bold',fontsize=13)
  ax.set_xticks([0,1,2],['0','1','2']);ax.set_yticks([0,1,2,3],['0','1','2','3']);ax.set_xlabel('Strikes before pitch');ax.set_ylabel('Balls before pitch');ax.set_title(f'{title}\nOriginal n = {den:,}; retained n = {ret:,}',fontsize=12)
 fig.suptitle('Reference-rule retention within each ball-strike count',fontsize=16,y=.98)
 fig.subplots_adjust(left=.07,right=.91,top=.83,bottom=.24,wspace=.28);cax=fig.add_axes([.94,.28,.018,.5]);fig.colorbar(im,cax=cax,label='Retained / original at this count (%)')
 finish(fig,'03_count_specific_event_coverage','Observed counts, both availability levels combined. All twelve original official-success denominators are nonzero.\nAt 0–0, 181/482 successes remain (37.6%). The same 181 comprise 181/198 of all retained successes (91.4%), versus 482/1,799 (26.8%) originally.\nThis is event composition, not challenge accuracy, and does not establish that first-pitch reviews are more valuable.')
def decomposition():
 d=pd.read_csv(D/'frequency_accuracy_decomposition.csv');d=d[d.method.eq('overlap_geometry')];fig,ax=plt.subplots(figsize=(10.5,4.8));names=[]
 for i,role in enumerate(['Batter','Defense']):
  r=d[d.role==role].iloc[0]
  for j,(label,col,key,lo,hi) in enumerate([('Frequency contribution',NAVY,'frequency_component_per1000','frequency_low','frequency_high'),('Selected-success contribution',ORANGE,'accuracy_component_per1000','accuracy_low','accuracy_high'),('Net yield difference','#333333','net_yield_per1000','net_low','net_high')]):
   yy=i*4+j;ax.errorbar(r[key],yy,xerr=[[r[key]-r[lo]],[r[hi]-r[key]]],fmt='o' if j<2 else 'D',color=col,capsize=4);names.append(('Batting' if role=='Batter' else 'Defense')+': '+label)
 ax.set_yticks([0,1,2,4,5,6],names);ax.invert_yaxis();ax.axvline(0,color='#333333',lw=1);ax.set_xlabel('Contribution to official overturns per 1,000 eligible opportunities');ax.set_title('Compatible frequency–accuracy accounting of the correction-yield gap',fontsize=15);ax.grid(axis='x',alpha=.2)
 fig.tight_layout(rect=[0,.16,1,1])
 finish(fig,'05_frequency_accuracy_accounting','All contrasts are one remaining minus two, in the original overlap-weighted target.\nSymmetric identity: ΔC = ΔR × average(Q) + average(R) × ΔQ, using success fractions and common opportunity weights.\nPointwise 95% working intervals preserve joint covariance. Components are descriptive accounting, not causal pathways.')
def main():outcomes();coverage();counts();decomposition();print('Built four standalone core figures in PDF, editable SVG and PNG.')
if __name__=='__main__':main()
