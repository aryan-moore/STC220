"""Static scientific diagnostics of the existing availability weighting model."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
def main():
    plt.rcParams.update({'font.family':'Arial','font.size':11,'text.color':'#111111','axes.labelcolor':'#111111','xtick.color':'#111111','ytick.color':'#111111','pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
    s=pd.read_pickle(ROOT/'abs_poster_final/logs/audited_rows_Defense.pkl.gz')
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);assert set(s.game_pk)<=allowed
    fit=pd.read_csv(OUT/'results/model_fit_diagnostics.csv').query('role=="Defense"').iloc[0]
    cal=pd.read_csv(OUT/'results/calibration_descriptive.csv').query('role=="Defense"')
    bal=pd.read_csv(OUT/'results/balance_by_family.csv').query('role=="Defense"')
    fig=plt.figure(figsize=(8,8.4));gs=fig.add_gridspec(2,2,height_ratios=[1,1.25],hspace=.55,wspace=.40)
    a=fig.add_subplot(gs[0,0]);bins=np.linspace(0,1,21)
    for bank,col in [(1,'#14263D'),(2,'#A84C00')]:
        a.hist(s.loc[s.own_inventory.eq(bank),'full_propensity'],bins=bins,density=True,histtype='step',linewidth=2,color=col,label=f'{bank} remaining')
    a.set(xlabel='Fitted Pr(one remaining)',ylabel='Within-group density',xlim=(0,1),title='A  Defensive availability')
    a.legend(frameon=False,fontsize=10);a.text(.02,.02,f'In-sample AUC {fit.auc:.3f}\nBrier {fit.brier:.3f} (constant {fit.constant_brier:.3f})',transform=a.transAxes,fontsize=10,va='bottom',bbox={'facecolor':'white','edgecolor':'none','alpha':.90})
    a=fig.add_subplot(gs[0,1]);a.plot([0,1],[0,1],color='#111111',linestyle='--',linewidth=1)
    a.plot(cal.mean_fitted,cal.observed_one,'o-',color='#14263D',markersize=5)
    a.set(xlabel='Mean fitted probability',ylabel='Observed fraction one remaining',xlim=(0,1),ylim=(0,1),title='B  In-sample calibration')
    a.text(.03,.94,'10 fixed quantile bins\nDescriptive; no held-out test',transform=a.transAxes,va='top',fontsize=10)
    a=fig.add_subplot(gs[1,:]);families=['Game context / workload','Count / handedness','Pitch location / zone','Pitch type / speed','Player identities','Team identities']
    full=bal.query('rule=="full"').set_index('family').reindex(families);strict=bal.query('rule=="reference"').set_index('family').reindex(families)
    y=np.arange(len(families));raw=full.unweighted_max.to_numpy();fw=full.weighted_max.to_numpy();sw=strict.weighted_max.to_numpy()
    for off,val,color,marker,label in [(-.2,raw,'#14263D','o','Unweighted'),(0,fw,'#A84C00','D','Original weights'),(.2,sw,'#7F8993','s','Strict, original weights')]:a.scatter(val,y+off,color=color,marker=marker,label=label,s=28)
    a.set_yticks(y,families);a.invert_yaxis();a.set(xlim=(-.015,.90),xlabel='Largest |standardized mean gap| in family')
    a.set_title('C  Measured covariate balance',loc='left',pad=15)
    a.set_xticks([0,.2,.4,.6]);a.grid(axis='x',color='#DCE0E3',linewidth=.6);a.set_axisbelow(True)
    fmt=lambda x:'<.001' if x<.0005 else f'{x:.3f}'
    for j in range(len(families)):a.text(.71,j,f'{fmt(raw[j])} | {fmt(fw[j])} | {fmt(sw[j])}',va='center',fontsize=8.6)
    a.text(.71,-.75,'Raw | weighted | strict',fontsize=9.2)
    a.legend(loc='upper center',bbox_to_anchor=(.5,-.23),ncol=3,frameon=False,fontsize=8.5)
    fig.text(.03,.015,'Fixed full-cohort pooled within-group SDs. A family maximum may refer to different features before and after weighting.\nLow measured mean gaps coexist with the observed loss of rare successful challenges. No causal or validation claim.',fontsize=9)
    fig.subplots_adjust(left=.27,right=.98,top=.95,bottom=.20)
    for ext in ['pdf','svg','png']:fig.savefig(OUT/'figures'/('07_weighting_diagnostics.'+ext),dpi=220,facecolor='white')
    plt.close(fig);print('Saved one three-panel diagnostic figure; no model refit.')
if __name__=='__main__':main()
