from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
a=pd.read_csv(OUT/'tables/risk_difference_summary.csv')
b=pd.read_csv(OUT/'tables/interaction_family_display_pp.csv').tail(4)
fig,axs=plt.subplots(1,2,figsize=(13,5.5),gridspec_kw={'width_ratios':[1,1.15]})
ax=axs[0]
for j,r in a.iterrows():
 color='#176a8b' if r.estimand.startswith('Original') else '#ab5a21'
 ax.errorbar(r.estimate_pp,j,xerr=[[r.estimate_pp-r.low95_pp],[r.high95_pp-r.estimate_pp]],fmt='o',color=color,capsize=4,lw=1.7)
ax.set_yticks(range(len(a)),[r.role+' / '+('adjusted LPM' if r.estimand.startswith('Original') else 'standardized ridge') for r in a.itertuples()]);ax.invert_yaxis();ax.axvline(0,color='#888888',lw=.8);ax.set_xlim(-1,1)
ax.set_title('Average switch–repeat differences',loc='left',fontweight='bold');ax.set_xlabel('Percentage points; pointwise 95% interval')
ax=axs[1]
for j,r in enumerate(b.itertuples()):
 ax.errorbar(r.difference_pp,j,xerr=[[r.difference_pp-r.low95_pp],[r.high95_pp-r.difference_pp]],fmt='o',color='#176a8b',capsize=4,lw=1.7)
ax.set_yticks(range(len(b)),[r.role+' / '+('bank 1−2' if r.test.startswith('Inventory') else 'late−early') for r in b.itertuples()]);ax.invert_yaxis();ax.axvline(0,color='#888888',lw=.8)
ax.set_title('Four missing interaction contrasts',loc='left',fontweight='bold');ax.set_xlabel('Difference in switch associations (percentage points)')
for ax in axs:
 ax.grid(axis='x',alpha=.18);ax.spines[['top','right']].set_visible(False)
fig.suptitle('Pitch-family transitions: completed exploratory validation',fontweight='bold',fontsize=14,x=.02,ha='left',y=.98)
fig.text(.02,.025,'Left: different samples, controls and estimands; model-specific and noncausal. Right: no Holm discovery in the full nine-test family.\nAll data previously explored; 483 reserved games excluded. Subgroup intervals do not establish equivalence.',fontsize=9,color='#444444')
fig.tight_layout(rect=[0,.12,1,.94]);(OUT/'figures').mkdir(exist_ok=True)
for ext in ['png','svg']:fig.savefig(OUT/('figures/final_validation.'+ext),dpi=200,facecolor='white')
plt.close(fig)
print('Saved final validation figure')
