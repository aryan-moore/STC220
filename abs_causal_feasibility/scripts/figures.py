from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
BLUE='#216681';ORANGE='#dc680b';GREY='#696969'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42,'axes.titlesize':14,'axes.labelsize':12})
records=[]
def export(fig,name,caption):
 fig.text(.02,.015,caption,fontsize=9,color='#444444',va='bottom')
 for ext in ['svg','pdf','png']:
  path=OUT/'figures'/(name+'.'+ext);path.parent.mkdir(parents=True,exist_ok=True);fig.savefig(path,dpi=300,facecolor='white')
 records.append(dict(figure=name,caption=caption));plt.close(fig)
w=pd.read_csv(OUT/'tables/did_weekly_outcomes.csv');w['day']=pd.to_datetime(w.date)
metrics=[('requests_per_team_game','Requests per team-game'),('corrections_per_team_game','Source-reported corrections\nper team-game'),('success_percent','Conditional success (%)')]
fig,axes=plt.subplots(1,3,figsize=(15,5.4));fig.subplots_adjust(left=.06,right=.98,bottom=.24,top=.82,wspace=.32)
for ax,(metric,label) in zip(axes,metrics):
 for league,color,name in [(117,ORANGE,'International'),(112,BLUE,'Pacific Coast')]:
  s=w[w.league.eq(league)].sort_values('date');ax.plot(s.day,s[metric],'-o',label=name,color=color,lw=2,ms=5)
 ax.axvline(pd.Timestamp('2024-06-25'),color=GREY,ls='--',lw=1.2);ax.set_ylabel(label);ax.set_ylim(bottom=0)
 ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.FR,interval=2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'));ax.tick_params(axis='x',rotation=35);ax.grid(axis='y',alpha=.15)
axes[0].legend(frameon=False,fontsize=10);fig.suptitle('Friday-game pilot: an observed change, with noisy pre-policy trends',fontsize=17,y=.96)
export(fig,'01_did_weekly_trends','168 games, all 30 clubs; eight pre-policy and four post-policy Fridays. June 25 dashed. Official source counters, not independently certified totals.\nNo assignment-valid confidence interval is implied by these descriptive lines. Zero-request games remain included.')

pre=pd.read_csv(OUT/'tables/did_pretrend_diagnostics.csv')
fig,axes=plt.subplots(1,3,figsize=(15,5.4));fig.subplots_adjust(left=.07,right=.98,bottom=.27,top=.76,wspace=.34)
for ax,(metric,label) in zip(axes,metrics):
 z=w[~w.post].pivot(index='week',columns='league',values=metric);gap=z[117]-z[112];r=pre[pre.outcome.eq(metric)].iloc[0]
 ax.axhline(0,color='#999999',lw=1);ax.plot(gap.index,gap,'o-',color=BLUE);ax.plot(gap.index,gap.mean()+r.gap_slope_per_week*(gap.index-gap.index.to_numpy().mean()),'--',color=ORANGE)
 short={'requests_per_team_game':'Requests / team-game','corrections_per_team_game':'Corrections / team-game','success_percent':'Success (percentage points)'}
 ax.set_xlabel('Pre-policy week (May 3 = 0)');ax.set_ylabel('IL minus PCL gap\n'+short[metric]);ax.set_title(f'Slope {r.gap_slope_per_week:+.3f} per week\nWorking 95% interval [{r.ci_low:.3f}, {r.ci_high:.3f}]',fontsize=11);ax.grid(axis='y',alpha=.15)
fig.suptitle('Pre-trend tests are too imprecise to establish close parallel trends',fontsize=17,y=.96)
export(fig,'02_did_pretrend_gaps','Intervals use a working HAC(1) time-series model with t(6), not valid inference from two league assignments.\nFailure to reject a pre-trend is not evidence of equivalence or a causal identification test passed.')

m=pd.read_csv(OUT/'tables/did_measurement_summary.csv')
fig,axes=plt.subplots(1,2,figsize=(12,5.5));fig.subplots_adjust(left=.07,right=.98,bottom=.23,top=.76,wspace=.25)
labels=['PCL pre','PCL post','IL pre','IL post'];x=np.arange(4)
for ax,field,title in zip(axes,['requests','corrections'],['Requests per team-game','Corrections per team-game']):
 ax.bar(x-.18,m['counter_'+field]/m.team_games,.36,color=BLUE,label='Official source counters')
 ax.bar(x+.18,m['parsed_'+field]/m.team_games,.36,color=ORANGE,label='Recovered review records')
 ax.set_xticks(x,labels);ax.set_ylabel(title);ax.grid(axis='y',alpha=.15)
handles,labels_legend=axes[0].get_legend_handles_labels();fig.legend(handles,labels_legend,frameon=False,fontsize=10,ncol=2,loc='upper center',bbox_to_anchor=(.5,.88));fig.suptitle('Measurement is available, but the two record sources need reconciliation',fontsize=16,y=.96)
export(fig,'03_did_measurement_audit','Only games ending by inning 9, so both summaries cover regulation. Conservative review recovery includes explicit pitch-result play objects.\nSource counters are not treated as ground truth; uncertain or stale review objects and unverified rule exceptions remain unresolved.')

fig,ax=plt.subplots(figsize=(12,4.3));fig.subplots_adjust(left=.20,right=.97,bottom=.25,top=.83)
for y,name,col,after in [(1,'International League',ORANGE,2),(0,'Pacific Coast League',BLUE,3)]:
 ax.plot([0,.98],[y,y],color=col,lw=18,solid_capstyle='butt');ax.plot([1.02,2],[y,y],color=col,lw=18,solid_capstyle='butt')
 ax.text(.5,y,'3 challenges',ha='center',va='center',color='white',weight='bold',fontsize=14);ax.text(1.5,y,f'{after} challenges',ha='center',va='center',color='white',weight='bold',fontsize=14)
ax.axvline(1,color=GREY,ls='--');ax.set_yticks([0,1],['Pacific Coast League','International League']);ax.set_xticks([.5,1,1.5],['Before','June 25, 2024','After']);ax.set_xlim(0,2);ax.set_ylim(-.6,1.6);ax.spines[['left','bottom']].set_visible(False);ax.tick_params(length=0)
fig.suptitle('A league-level allowance change, alongside a shared system change',fontsize=16,y=.97)
export(fig,'04_policy_design','Before: challenge system scheduled Friday–Sunday; other weekdays full ABS. After: challenge system scheduled every day.\nPilot compares Fridays throughout. Both leagues also began the second half on June 25. Assignment units: one treated league, one control league.')

q=pd.read_csv(OUT/'tables/rd_first_reviews.csv')
fig,axes=plt.subplots(2,2,figsize=(12,8));fig.subplots_adjust(left=.08,right=.98,bottom=.16,top=.91,hspace=.32,wspace=.23)
for j,(role,color) in enumerate([('Batter',ORANGE),('Defense',BLUE)]):
 s=q[q.role.eq(role)&q.margin_proxy.abs().le(1)];axes[0,j].hist(s.margin_proxy,bins=np.linspace(-1,1,21),color=color,alpha=.9);axes[0,j].set_title(role);axes[0,j].set_ylabel('First own-team reviews')
 centers=np.arange(-.95,1,.1);ys=[];ns=[]
 for c in centers:
  v=s[s.margin_proxy.ge(c-.05)&s.margin_proxy.lt(c+.05)];ys.append(v.is_overturned.mean());ns.append(len(v))
 axes[1,j].plot(centers,ys,'o-',color=color);axes[1,j].set_ylim(-.03,1.03);axes[1,j].set_ylabel('Observed overturn proportion');axes[1,j].set_xlabel('Independently reconstructed signed margin (inches)')
 for ax in axes[:,j]:ax.axvline(0,color=GREY,ls='--');ax.set_xlim(-1,1);ax.grid(axis='y',alpha=.12)
fig.suptitle('RD screening uses an independent geometry proxy, not outcome-signed distance',fontsize=16,y=.98)
export(fig,'05_rd_margin_diagnostics','3,547 first reviews with two challenges before the index. Positive proxy margin favors overturn. Geometry uses tracked location and modeled ball radius.\nThe official source distance is unsigned; the exact signed assignment measure remains unverified. These are feasibility diagnostics, not a causal RD.')

b=pd.read_csv(OUT/'tables/rd_covariate_diagnostics.csv');b=b[b.role.eq('Pooled')&b.bandwidth_inches.eq(.5)].copy()
for i,r in b.iterrows():
 sd=q.loc[q.margin_proxy.abs().lt(.5),r.covariate].std();b.loc[i,['jump','ci_low','ci_high']]/=sd
fig,ax=plt.subplots(figsize=(10,6));fig.subplots_adjust(left=.24,right=.96,bottom=.20,top=.88)
y=np.arange(len(b));ax.errorbar(b.jump,y,xerr=[b.jump-b.ci_low,b.ci_high-b.jump],fmt='o',color=BLUE,capsize=4);ax.axvline(0,color=GREY,ls='--');ax.set_yticks(y,b.covariate);ax.invert_yaxis();ax.set_xlabel('Local-linear jump / pooled covariate SD');ax.grid(axis='x',alpha=.15)
fig.suptitle('RD pre-review covariate diagnostics at ±0.5 inch',fontsize=16)
export(fig,'06_rd_covariate_diagnostics','Triangular local-linear fits on both sides of the independent geometry proxy. Working 95% intervals use max(game, team) cluster variance and t(29).\nMultiple unadjusted diagnostics, not proof of balance, randomization, valid running-variable measurement or a causal effect.')
dump('logs/figure_manifest.json',records)
print('Exported',len(records),'diagnostic figures, each SVG/PDF/300-dpi PNG')
