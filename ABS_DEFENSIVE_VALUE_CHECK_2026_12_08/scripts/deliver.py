"""Three exhibits and one short report; all numbers come from analyzed rows."""
from pathlib import Path
import os,json,html
OUT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(OUT/'build/mplconfig')
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

RED='#ae3e36';BLUE='#25699b';GRAY='#61707b'
plt.rcParams.update({'font.size':11,'axes.titlesize':13,'axes.spines.top':False,'axes.spines.right':False})
def read(name):return pd.read_csv(OUT/'results'/f'{name}.csv')
def save(fig,name):
    for ext in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=190,bbox_inches='tight',facecolor='white')
    plt.close(fig)
def main():
    assert json.loads((OUT/'results/verification.json').read_text())['passed']
    freq=read('frequency_comparisons');value=read('value_comparisons');effects=read('targeted_interactions');bins=read('value_bands')
    def row(df,name):
        s=df[df.method.eq(name)];assert len(s)==1,(name,len(s));return s.iloc[0]
    methods=[('Existing rich interaction','Original rich spatial model'),('Existing simple additive','Existing simple geometry model'),('Simple favorable additive | all','Simple favorable-only model'),('Coarse count × early/late','Coarse count × early/late cells'),('Raw favorable pitches','Unadjusted observed rates')]
    fig,ax=plt.subplots(figsize=(11.5,6.2))
    fig.subplots_adjust(left=.31,right=.98,top=.83,bottom=.25)
    for j,(name,label) in enumerate(methods):
        r=row(freq,name);x=100*r.difference_estimate;lo=100*r.difference_ci_low;hi=100*r.difference_ci_high
        color=BLUE if name.startswith('Coarse') else GRAY
        ax.errorbar(x,j,xerr=[[x-lo],[hi-x]],fmt='o',color=color,capsize=4,ms=7)
        ax.text(1,j,f'{100*r.one_estimate:.1f}% / {100*r.two_estimate:.1f}%',va='center',fontsize=11)
    ax.set_yticks(range(len(methods)),[s[1] for s in methods]);ax.invert_yaxis();ax.axvline(0,color='#a0a0a0',ls='--');ax.set_xlim(-27,9)
    ax.set_xlabel('Challenge probability difference, one minus two (percentage points)',labelpad=12)
    fig.suptitle('The favorable-pitch decline survives simpler comparisons',fontsize=17,y=.98)
    ax.text(1,-.6,'One / two remaining',fontsize=10,color=GRAY)
    ax.grid(axis='x',alpha=.15)
    fig.text(.5,.025,'Bars: pointwise 95% working clustered intervals. Target: called balls >1 inch into the reconstructed overturn-favorable region.\nCoarse cells retain 2,068/2,098 opportunities (98.6%); each has ≥5 pitches from ≥3 games per inventory.\nThe direction is robust; the original 20.2-point magnitude is sensitive to adjustment. Previously explored games only.',ha='center',fontsize=9.5,color=GRAY)
    save(fig,'01_frequency_robustness')

    fig,axes=plt.subplots(1,2,figsize=(11.5,6.3))
    fig.subplots_adjust(left=.12,right=.98,wspace=.38,top=.80,bottom=.32)
    colors=['#b7c8d4','#6790ad','#245c7b'];labels=['Low: <0.10','Medium: 0.10–<0.30','High: ≥0.30']
    for ax,quantity,title in [(axes[0],'passes','Share of unchallenged pitches'),(axes[1],'potential_stakes_unrequested','Share of their potential correction stakes')]:
        for j,bank in enumerate([1,2]):
            s=bins[bins.inventory.eq(bank)].set_index('band').loc[labels];shares=100*s[quantity]/s[quantity].sum();left=0
            for k,(share,c) in enumerate(zip(shares,colors)):
                ax.barh(j,share,left=left,height=.53,color=c,edgecolor='white')
                ax.text(left+share/2,j,f'{share:.0f}%',ha='center',va='center',color='white' if k==2 else '#172c3c',fontweight='bold',fontsize=11);left+=share
        ax.set_yticks([0,1],['One remaining\n337 passes','Two remaining\n799 passes']);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel('Percent');ax.set_title(title,pad=18);ax.grid(axis='x',alpha=.13)
    fig.suptitle('Low-value pitches dominate passes, but not their potential stakes',fontsize=16,y=.98)
    fig.legend(handles=[Patch(facecolor=c,label=l+' potential runs') for c,l in zip(colors,labels)],loc='lower center',bbox_to_anchor=(.5,.20),ncol=3,frameon=False,fontsize=9)
    m=row(value[value.quantity.eq('mean_B_among_passes')],'All favorable')
    c=row(value,'Coarse count × early/late')
    fig.text(.5,.025,f'Mean stake per pass: {m.one_estimate:.3f} vs {m.two_estimate:.3f}; difference {m.difference_estimate:+.3f} [{m.difference_ci_low:+.3f}, {m.difference_ci_high:+.3f}].\nCoarse-standardized unrequested stakes per 100 favorable opportunities: {100*c.one_estimate:.2f} vs {100*c.two_estimate:.2f};\ndifference {100*c.difference_estimate:+.2f} [{100*c.difference_ci_low:+.2f}, {100*c.difference_ci_high:+.2f}]. Brackets: 95% working intervals. Historical RE288 ruler.\nPotential stakes conditional on correction, not verified missed corrections, recoverable gains, or actual runs lost.',ha='center',fontsize=9.5,color=GRAY)
    save(fig,'02_value_of_passes')

    fig,axes=plt.subplots(1,2,figsize=(11.5,6.8))
    fig.subplots_adjust(left=.08,right=.98,wspace=.30,top=.83,bottom=.29)
    name='Simple favorable value/late interactions'
    for ax,df,scale,title,ylabel in [(axes[0],freq,100,'Challenge probability','Adjusted challenge probability (%)'),(axes[1],value,100,'Unrequested potential correction stakes','Potential stakes per 100 favorable opportunities')]:
        for bank,color,side,offset in [(1,RED,'one',-.1),(2,BLUE,'two',.1)]:
            rr=[row(df,name+' | '+p) for p in ['Early/middle 1-6','Late 7-9']]
            y=np.array([r[side+'_estimate'] for r in rr])*scale;lo=np.array([r[side+'_ci_low'] for r in rr])*scale;hi=np.array([r[side+'_ci_high'] for r in rr])*scale
            ax.errorbar(np.arange(2)+offset,y,yerr=[y-lo,hi-y],fmt='o-',color=color,capsize=4,label=f'{bank} remaining',lw=2)
        ax.set_xticks([0,1],['Early/middle\nInnings 1–6','Late\nInnings 7–9']);ax.set_ylabel(ylabel);ax.set_title(title,pad=14);ax.set_xlim(-.45,1.45);ax.grid(axis='y',alpha=.15);ax.legend(frameon=False)
    axes[0].set_ylim(0,75);axes[1].set_ylim(0,11)
    fig.suptitle('No clear evidence that the scarcity gap changes late in games',fontsize=16,y=.98)
    r=effects[(effects.model.eq(name))&effects.term.eq('late_minus_early_risk_difference')].iloc[0]
    fig.text(.5,.035,f'Adjusted challenge gaps: −12.0 pp early/middle and −11.8 pp late. Late minus early: {100*r.estimate:+.2f} pp\n(95% interval {100*r.ci_low:+.2f} to {100*r.ci_high:+.2f}); no equivalence claim. Opportunities: early/middle 301 / 1,259; late 255 / 283 (one / two).\nSame simple model; only inventory-by-value and inventory-by-late terms added. Bars: pointwise 95% working intervals.\nPotential stakes are conditional on correction, not verified errors or realized runs lost.',ha='center',fontsize=9.5,color=GRAY)
    save(fig,'03_early_late')

    report='''Defensive challenge scarcity and potential correction value
December 8, 2026

I tested the existing 2,098 defensive opportunities more than one inch into the reconstructed overturn-favorable region, within 129,786 eligible calls from 1,339 explored games. I reused the simpler fitted geometry models, standardized observed rates across broad count-by-inning groups, and fitted one favorable-only model with two modifiers: potential correction value and late innings. Historical RE288 values measure the expected run change conditional on a correction; they are not verified ABS outcomes or actual runs lost.

The decline survives, with smaller estimates under simpler comparisons. The rich model gives 51.36% with two remaining versus 31.17% with one. The existing simpler geometry model gives 50.29% versus 34.72%, and the favorable-only model 49.01% versus 37.12%. The coarse comparison gives 48.88% versus 36.64%: a 12.24-percentage-point decline (95% CI 7.30–17.18). It retains 98.6% of favorable opportunities. Alternative opportunity floors, broad margin bands, and inning thirds give declines of roughly 11–13 points. Thus the frequency association is credible; “20 points” is model-dependent.

Players with one remaining pass up more potential stakes per comparable favorable opportunity, but not demonstrably more valuable individual pitches. Among unchallenged favorable calls, mean potential correction value is 0.124 versus 0.119 runs, a difference of 0.005 (95% CI −0.011 to +0.020). Low-value calls (<0.10 potential runs) account for 60% and 56% of passes. Nevertheless, calls worth at least 0.10 potential runs account for about 70% of unrequested stakes in both inventories. High-value calls (≥0.30) are only 7% and 6% of passes but carry 28% and 21% of those stakes. These bands are descriptive, not recommended challenge thresholds.

After coarse standardization, unrequested potential stakes are 7.84 versus 6.04 per 100 favorable opportunities: an excess of 1.81 (95% CI 0.67–2.95) with one remaining. Other coarse definitions and the simple model retain a positive difference. This is mainly a frequency result. The inventory-by-value interaction is uncertain: odds multiplier 1.04 per 0.10-run increase (0.88–1.24). For ≥0.30-run calls alone, challenge rates are 59.7% versus 68.5%, but the difference interval crosses zero. The high-value subgroup is too small for a firm separate claim.

The pattern is similar in innings 1–6 and 7–9. Adjusted challenge gaps are −12.0 and −11.8 points; their difference is +0.2 points (95% CI −12.6 to +12.9). Value and timing interactions do not improve three-fold game-grouped prediction. Late-game uncertainty is substantial; absence of a clear interaction does not establish equal behavior.

For an MLB team, this is a credible review target, not evidence of a costly strategic mistake. Across all eligible defensive calls, the unadjusted excess is only 0.087 potential stakes per 1,000 calls (95% CI −0.133 to +0.308), because favorable opportunities are rare and their frequency differs by inventory. The conditional favorable-pitch result cannot be converted into season runs saved. Private confidence, earlier failed reviews, and the future value of retaining a challenge remain unresolved. Intervals condition on the historical run ruler, geometry, support rules, penalty, and exploratory choices; they do not cover every source of uncertainty. Reserved games and the poster were untouched.

Verdict: partially supported. One remaining challenge is associated with more unrequested potential correction value per comparable favorable pitch. A shift toward passing up more valuable individual pitches, a distinct late-game change, and a practically important net team loss are not established.
'''
    (OUT/'Short_Report.txt').write_text(report)
    paras=report.strip().split('\n\n');body='<h1>'+html.escape(paras[0]).replace('\n','<br>')+'</h1>'+''.join('<p>'+html.escape(p)+'</p>' for p in paras[1:])
    for name in ['01_frequency_robustness','02_value_of_passes','03_early_late']:body+=f'<figure><img src="figures/{name}.png" alt="{name.replace("_"," ")}"></figure>'
    (OUT/'Report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Defensive challenge scarcity and potential correction value</title><style>body{max-width:1100px;margin:40px auto;padding:0 24px;font:17px/1.6 system-ui;color:#203441}h1{font-size:29px;line-height:1.25}p{max-width:950px}figure{margin:40px 0}img{width:100%;height:auto}</style><body>'+body+'</body></html>')
    print('Wrote short report and three figures.')

if __name__=='__main__':main()
