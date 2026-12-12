from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde,norm
from textwrap import fill
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#273f4d','text.color':'#273f4d','figure.facecolor':'white'})
BLUE='#176b86';ORANGE='#ba6232';GRAY='#80939f';LIGHT='#d8e3e9'
CAPTIONS=[]
def finish(fig,name,caption):
 fig.text(.5,.015,'\n'.join(fill(line,145) for line in caption.split('\n')),ha='center',va='bottom',fontsize=8.5,color='#526773')
 for ext in ['png','svg']:fig.savefig(F/f'{name}.{ext}',dpi=220,bbox_inches='tight')
 plt.close(fig);CAPTIONS.append((name,caption))
def err(ax,row,j,m=1,color=BLUE):
 x=row.estimate*m;ax.errorbar(x,j,xerr=[[max(0,x-row.low*m)],[max(0,row.high*m-x)]],fmt='o',capsize=3,color=color,ms=6)
def main():
 q=load();grid=pd.read_csv(R/'grid_surfaces.csv');gr=pd.read_csv(R/'grid_results.csv');support=pd.read_csv(R/'grid_support.csv')
 # Empirical probability surfaces, a standalone research figure.
 fig,axes=plt.subplots(2,2,figsize=(11.4,7.6),sharex=True,sharey=True);fig.subplots_adjust(bottom=.20,top=.89,right=.88,wspace=.13,hspace=.25)
 for group,ax in enumerate(axes.flat):
  z=grid[grid.direction.eq('A')&grid.group.eq(group)&grid.margin.between(-4,4)];a=z.pivot(index='inning',columns='margin',values='probability');mask=z.pivot(index='inning',columns='margin',values='supported');aa=np.ma.masked_where(~mask.to_numpy(),100*a.to_numpy());cmap=plt.colormaps['viridis'].copy();cmap.set_bad('#e7ecef');im=ax.imshow(aa,origin='lower',aspect='auto',extent=[-4.25,4.25,.5,9.5],vmin=0,vmax=40,cmap=cmap);ax.axvline(0,ls='--',lw=.8,color='white');ax.set_title(['Batting · two remaining','Batting · one remaining','Defense · two remaining','Defense · one remaining'][group]);ax.set_yticks([1,3,5,7,9])
  if group>=2:ax.set_xlabel('Challenger-oriented margin (inches)')
  if group%2==0:ax.set_ylabel('Inning')
 cb=fig.add_axes([.90,.29,.016,.52]);fig.colorbar(im,cax=cb,label='Smoothed request probability (%)')
 fig.suptitle('Empirical challenge probabilities on shared role/inventory support',fontsize=14)
 finish(fig,'01_empirical_probability_grids','188,289 eligible calls in 1,339 explored regulation games. Count and score band held exact; 1-inch / 1.5-inning neighborhood smoothing.\nEach plotted value averages only count/score strata supported in all four groups (effective N≥30, effective games≥10). Gray: no shared support. Values above 40% saturate. Local surfaces are descriptive; aggregate intervals are reported separately.')
 # Bayesian role posterior and contextual extensions.
 fig,ax=plt.subplots(1,2,figsize=(11.4,4.8));fig.subplots_adjust(bottom=.26,wspace=.40,top=.84)
 xx=np.linspace(.35,1.1,300)
 for label,color in [('primary',BLUE),('tighter',GRAY),('wider',ORANGE)]:
  draw=np.exp(np.load(R/f'role_bayes_{label}.npz')['mu']);ax[0].plot(xx,gaussian_kde(draw)(xx),label=label,color=color)
 ax[0].axvline(.8,ls=':',color=GRAY);ax[0].axvline(1,ls='--',color=GRAY);ax[0].set_xlabel('Hierarchical defensive/batting inventory OR ratio');ax[0].set_ylabel('Posterior density');ax[0].legend(frameon=False,title='Prior');ax[0].set_title('Approximate Bayesian team hierarchy')
 curves=pd.read_csv(R/'context_curves.csv')
 for close,color in [(0,BLUE),(1,ORANGE)]:
  z=curves[curves.lateclose.eq(close)];ax[1].plot(z.inning,np.exp(z.estimate),'o-',color=color,label='Other contexts' if close==0 else 'Late and close');ax[1].fill_between(z.inning,np.exp(z.low),np.exp(z.high),color=color,alpha=.12)
 ax[1].axhline(1,ls='--',color=GRAY);ax[1].set_xlabel('Inning');ax[1].set_ylabel('Defensive/batting inventory OR ratio');ax[1].legend(frameon=False);ax[1].set_title('No established contextual modification')
 fig.suptitle('Model-based role asymmetry persists; its mechanism remains unresolved',fontsize=14)
 finish(fig,'02_bayesian_role_and_context','Full exploration cohort; 30 teams. Left: normal-likelihood hierarchy with full first-stage game covariance, not a full pitch-level posterior.\nRight: pointwise 95% repeated-unit working intervals from two prespecified extensions; late-and-close means inning≥7, |score|≤2. It is not a validated leverage index.')
 # Opportunity distributions and support/event retention.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.26,wspace=.38,top=.84)
 for role,color in [('Batter',BLUE),('Defense',ORANGE)]:
  a=np.sort(q.loc[q.role.eq(role),'M']);ax[0].plot(a,np.arange(1,len(a)+1)/len(a),color=color,label=role)
 ax[0].set_xlim(-30,8);ax[0].set_xlabel('Challenger-oriented margin (inches)');ax[0].set_ylabel('Empirical cumulative probability');ax[0].legend(frameon=False);ax[0].set_title('The roles face different pitch populations')
 s=support[support.bandwidth.eq(1)];labels=['A: bat, two','A: bat, one','A: defense, two','A: defense, one','B: available','B: exhausted'];x=np.arange(6)
 ax[1].barh(x-.16,s.target_coverage*100,height=.30,color=GRAY,label='Opportunities');ax[1].barh(x+.16,s.event_coverage*100,height=.30,color=BLUE,label='Requests');ax[1].set_yticks(x,labels);ax[1].invert_yaxis();ax[1].set_xlim(0,100);ax[1].set_xlabel('Share inside common-support target (%)');ax[1].legend(frameon=False);ax[1].set_title('Support rules remove informative events')
 fig.suptitle('Target-population changes are a major part of the method comparison',fontsize=14)
 finish(fig,'03_distributions_and_support','Full cohort: batting 58,503 / defense 129,786 calls. Left shows a limited axis window; distances in the report use the full observed range.\nRight: event and opportunity coverage, not a claim that excluded rows contributed nothing to neighboring smooth estimates. B retains only 15.5% / 25.4% of requests in its two comparison groups.')
 # Opponent contrasts and posterior probability within margin.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.26,wspace=.45,top=.84)
 oldr=pd.Series(dict(estimate=-.0000077759,low=-.003069,high=.003053));err(ax[0],oldr,0,m=100,color=GRAY);r=gr[(gr.direction=='B')&gr.bandwidth.eq(1)&gr.quantity.eq('contrast')].iloc[0];err(ax[0],r,1,m=100)
 subs=pd.read_csv(R/'opponent_subgroups.csv')
 for j,(_,rr) in enumerate(subs.iterrows(),2):err(ax[0],rr,j,m=100,color=ORANGE)
 ax[0].set_yticks(range(6),['Earlier regression','New shared-support grid','Own bank: two','Own bank: one','Late innings','Late and close']);ax[0].invert_yaxis();ax[0].axvspan(-.5,.5,color=BLUE,alpha=.07);ax[0].axvline(0,ls='--',color=GRAY);ax[0].set_xlabel('Exhausted minus available request probability (pp)');ax[0].set_title('Empirical equivalence is unresolved')
 post=pd.read_csv(R/'opponent_equivalence.csv');xx=np.linspace(-1,1.5,300)
 for (_,rr),color in zip(post.iterrows(),[GRAY,BLUE,ORANGE]):ax[1].plot(xx,norm.pdf(xx,rr['mean']*100,rr.sd*100),label=f'Prior SD {rr.prior_sd*100:.1f} pp; inside {rr.prob_within_margin:.0%}',color=color)
 ax[1].axvspan(-.5,.5,color=BLUE,alpha=.07);ax[1].set_xlabel('Exhausted minus available probability (pp)');ax[1].set_ylabel('Approximate posterior density');ax[1].legend(frameon=False,fontsize=8.5);ax[1].set_title('Bayesian margin assessment is conditional')
 fig.suptitle('Opponent inventory: empirical common support does not establish equivalence',fontsize=14)
 finish(fig,'04_opponent_inventory','New empirical primary target: 46,365 calls, including 503 requests; the full defense cohort contains 3,103 requests.\nLeft bars: pointwise 95% bootstrap sensitivity envelopes. Targets/adjustment differ by row. Right: bootstrap-normal likelihood; shaded ±0.5 pp margin. Posterior probabilities are not frequentist equivalence tests.')
 # Catcher shrinkage and conditional reliability.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.26,wspace=.35,top=.84)
 cp=pd.read_csv(R/'catcher_posteriors.csv');ax[0].scatter(cp.raw_offset,cp.posterior_mean,s=10+cp.n/35,alpha=.55,color=BLUE);ax[0].plot([-3,3],[-3,3],ls='--',color=GRAY);ax[0].axhline(0,lw=.7,color=GRAY);ax[0].axvline(0,lw=.7,color=GRAY);ax[0].set_xlabel('Unpooled context-offset estimate (capped at ±3)');ax[0].set_ylabel('Posterior mean catcher offset (log odds)');ax[0].set_title('Small samples shrink toward the population')
 rel=pd.read_csv(R/'catcher_reliability_curve.csv');pg=np.load(R/'catcher_posterior_grid.npz');cdf=pg['sigma_weights'].cumsum();slo=np.interp(.025,cdf,pg['sigma_grid']);shi=np.interp(.975,cdf,pg['sigma_grid']);info=rel.n*rel.reference_risk*(1-rel.reference_risk);ax[1].fill_between(rel.n,slo*slo*info/(1+slo*slo*info),shi*shi*info/(1+shi*shi*info),color=BLUE,alpha=.12);ax[1].plot(rel.n,rel.posterior_mean_reliability,'o-',color=BLUE);ax[1].set_xscale('log');ax[1].axhline(.5,ls=':',color=GRAY);ax[1].axhline(.8,ls=':',color=GRAY);ax[1].set_xlabel('Hypothetical opportunities at 2.19% baseline risk');ax[1].set_ylabel('Conditional information-based reliability');ax[1].set_ylim(0,1);ax[1].set_title('Reliability requires many opportunities')
 fig.suptitle('Catcher heterogeneity can be estimated without producing useful rankings',fontsize=14)
 finish(fig,'05_catcher_shrinkage_reliability','Training: 88,641 defensive calls, 912 games, 104 catchers, 1,945 catcher requests. Offset and variance posteriors condition on a fitted context model.\nMarker area reflects opportunities; band is conditional 95% posterior uncertainty. Illustrative 50% reliability requires about 683 opportunities; 80% about 2,733. These projections do not guarantee persistent skill or future predictive gain.')
 # Regression to the mean and actual prospective performance.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.28,wspace=.43,top=.84)
 rt=pd.read_csv(R/'catcher_regression_to_mean.csv');groups=['Low early','Middle low','Middle high','High early'];x=np.arange(4)
 for period,color,delta in [('early',GRAY,-.07),('later',BLUE,.07)]:
  z=rt[rt.period.eq(period)].set_index('group').loc[groups];ax[0].errorbar(x+delta,100*z.excess_rate,yerr=[100*(z.excess_rate-z.low),100*(z.high-z.excess_rate)],fmt='o-',capsize=3,color=color,label=period)
 ax[0].set_xticks(x,['Low','Mid-low','Mid-high','High']);ax[0].axhline(0,lw=.8,color=GRAY);ax[0].set_xlabel('Early adjusted catcher quartile');ax[0].set_ylabel('Observed minus context-expected requests (pp)');ax[0].legend(frameon=False);ax[0].set_title('Early extremes become less extreme')
 comp=pd.read_csv(R/'catcher_prediction_comparisons.csv');names=['context_to_Bayes_0.25','context_to_Bayes_0.5','context_to_Bayes_1.0','context_to_unpooled_offset']
 for j,name in enumerate(names):rr=comp[comp.comparison.eq(name)&comp.metric.eq('logloss')].iloc[0];err(ax[1],rr,j,m=1000,color=BLUE if j<3 else ORANGE)
 ax[1].set_yticks(range(4),['Prior scale .25','Primary scale .50','Prior scale 1.00','Unpooled offsets']);ax[1].invert_yaxis();ax[1].axvline(0,ls='--',color=GRAY);ax[1].axvspan(-.5,.5,color=BLUE,alpha=.07);ax[1].set_xlabel('Later log-loss improvement × 1,000');ax[1].set_title('Shrinkage prevents overfitting; gain remains tiny')
 fig.suptitle('Measurable cross-sectional variation does not ensure useful future information',fontsize=14)
 finish(fig,'06_catcher_regression_prediction','Left: 81 catchers with ≥30 early and later calls; groups selected using early observations only. Bars: conditional game-bootstrap intervals.\nRight: August–September test, 41,145 calls / 427 games; pointwise 95% game/repeated-unit interval envelope. Positive favors adding catcher effects. Shading: ±0.0005 log-loss margin; nuisance/model-selection uncertainty is omitted.')
 # Failure-origin overlap versus outcome regression, plus propensity balance.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.27,wspace=.46,top=.84)
 oldr=pd.Series(dict(estimate=.003855,low=-.000158,high=.007869));err(ax[0],oldr,0,m=100,color=GRAY);rr=pd.read_csv(R/'origin_overlap_results.csv');r=rr[rr.quantity.eq('difference')].iloc[0];err(ax[0],r,1,m=100);ax[0].set_yticks([0,1],['Earlier outcome regression','New overlap weighting']);ax[0].invert_yaxis();ax[0].axvline(0,ls='--',color=GRAY);ax[0].set_xlabel('Batting-origin minus defense-origin difference (pp)');ax[0].set_title('Association remains imprecise')
 bal=pd.read_csv(R/'origin_balance.csv');bal=bal.reindex(bal.raw_SMD.abs().sort_values(ascending=False).index).head(10);x=np.arange(len(bal));ax[1].scatter(abs(bal.raw_SMD),x,color=GRAY,label='Before weighting');ax[1].scatter(abs(bal.weighted_SMD),x,color=BLUE,label='After weighting');ax[1].set_yticks(x,[fill(n.replace('_',' '),20) for n in bal.feature],fontsize=8);ax[1].invert_yaxis();ax[1].axvline(.1,ls=':',color=GRAY);ax[1].set_xlabel('Absolute standardized mean difference');ax[1].legend(frameon=False,fontsize=8.5);ax[1].set_title('Measured mean balance improves')
 fig.suptitle('Failed-review origin: better measured balance does not establish spillover',fontsize=14)
 finish(fig,'07_origin_overlap','23,276 calls / 424 requests in 1,102 games and 1,573 team-games. Same frozen follow-up window, inventory one.\nPointwise 95% intervals; weighted and pooled targets differ. Balance concerns measured features, not unobserved confidence, reviewer persistence, exact role-cycle timing or causal exchangeability.')
 # Predictive models, no post-test model-class selection.
 fig,ax=plt.subplots(1,2,figsize=(11.4,5));fig.subplots_adjust(bottom=.27,wspace=.34,top=.84)
 met=pd.read_csv(R/'prediction_metrics.csv');pc=pd.read_csv(R/'prediction_comparisons.csv');models=['logistic','tree','forest','boosting']
 for block,color,delta in [('B',BLUE,-.06),('C',ORANGE,.06)]:
  z=met[met.block.eq(block)].set_index('model').loc[models];ax[0].scatter(z.logloss,np.arange(4)+delta,color=color,label=block)
 ax[0].set_yticks(range(4),['Logistic (selected)','Decision tree','Random forest','Gradient boosting']);ax[0].invert_yaxis();ax[0].set_xlabel('August–September log loss (lower is better)');ax[0].legend(title='Feature block',frameon=False);ax[0].set_title('The simpler model performs best')
 for j,kind in enumerate(models):r=pc[pc.comparison.eq(kind+'_B_to_C')&pc.metric.eq('logloss')].iloc[0];err(ax[1],r,j,m=1000)
 ax[1].set_yticks(range(4),['Logistic','Decision tree','Random forest','Gradient boosting']);ax[1].invert_yaxis();ax[1].axvline(0,color=GRAY,ls='--');ax[1].axvspan(-.5,.5,color=BLUE,alpha=.07);ax[1].set_xlabel('B minus C log loss × 1,000\nPositive favors pitch characteristics');ax[1].set_title('No reliable incremental pitch-information gain')
 fig.suptitle('Chronological model comparison: complexity does not establish added information',fontsize=14)
 finish(fig,'08_predictive_model_comparison','Identical 41,145 calls in 427 games. B: geometry/context/inventory/history/time; C: + fixed pitch-characteristic block.\nArchitecture/tuning selected on June/July expanding validation only. Pointwise paired game/repeated-unit 95% intervals condition on trained models. A zero tree contrast means the fitted tree used no additional pitch features; it is not population equivalence.')
 (OUT/'figures'/'captions.md').write_text('# Research figure captions\n\n'+'\n\n'.join(f'## {name}\n\n{caption}' for name,caption in CAPTIONS)+'\n')
 print('Generated eight standalone research figures (PNG/SVG).',flush=True)
if __name__=='__main__':main()
