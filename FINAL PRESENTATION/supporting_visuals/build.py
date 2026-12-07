"""Additional ABS visuals from frozen tables only; no new models or pitch data."""
from pathlib import Path
import hashlib, json, importlib.util
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import fontManager
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
ROOT = PACK.parent
FIG = HERE / 'figures'
DATA = HERE / 'source_data'
for p in [FIG, DATA]: p.mkdir(parents=True, exist_ok=True)
fontManager.addfont('/System/Library/Fonts/Supplemental/Arial.ttf')
plt.rcParams.update({'font.family':'Arial', 'font.size':13, 'axes.titlesize':15,
                     'axes.labelsize':13, 'xtick.labelsize':12, 'ytick.labelsize':12,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'pdf.fonttype':42, 'svg.fonttype':'none'})
BLUE, ORANGE, GREY, INK = '#245F78', '#D96613', '#717984', '#17212A'
PALE = '#F1F5F7'
inputs = {}
exports = []
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(path):
    p = PACK / path
    inputs[str(p.relative_to(PACK))] = sha(p)
    return pd.read_csv(p)
def box(ax, x, y, w, h, color='white', edge=BLUE):
    b = FancyBboxPatch((x-w/2,y-h/2), w,h, boxstyle='round,pad=0.012,rounding_size=0.018',
                       facecolor=color, edgecolor=edge, linewidth=1.6, transform=ax.transAxes)
    ax.add_patch(b)
def arrow(ax, a, b, color=GREY, **kw):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=15,
                                linewidth=1.8,color=color,transform=ax.transAxes,**kw))
def title(fig, text, sub):
    fig.text(.045,.952,text,ha='left',va='top',fontsize=22,fontweight='bold',color=INK)
    fig.text(.045,.892,sub,ha='left',va='top',fontsize=12,color='#444444')
def finish(fig, name, caption):
    fig.text(.045,.035,caption,fontsize=10.5,color='#444444',va='bottom')
    for ext in ['png','pdf','svg']:
        p = FIG / (name+'.'+ext)
        fig.savefig(p,dpi=300,facecolor='white')
        exports.append(dict(file=str(p.relative_to(HERE)),sha256=sha(p)))
    plt.close(fig)

# 1. Source-derived schematic, not a fitted or simulated trajectory.
p = PACK / 'research/abs_poster_final/poster_content.md'
inputs[str(p.relative_to(PACK))] = sha(p)
fig, ax = plt.subplots(figsize=(12,6.75)); ax.set_axis_off(); fig.subplots_adjust(0,0,1,1)
title(fig,'How the shared challenge bank changes','Regulation-only schematic for one team; successful reviews retain the available bank.')
for x, num, sub, color in [(.19,'2','Start of regulation',BLUE),(.50,'1','After one failed review',ORANGE),(.81,'0','No requests available',GREY)]:
    box(ax,x,.47,.22,.25,color=PALE if num!='0' else '#F2F2F2',edge=color)
    ax.text(x,.50,num,ha='center',va='center',fontsize=48,fontweight='bold',color=color,transform=ax.transAxes)
    ax.text(x,.397,sub,ha='center',va='center',fontsize=12,transform=ax.transAxes)
for x0,x1 in [(.305,.385),(.615,.695)]:
    arrow(ax,(x0,.47),(x1,.47),ORANGE)
    ax.text((x0+x1)/2,.54,'Failure',ha='center',fontsize=12,color=ORANGE,transform=ax.transAxes)
for x in [.19,.50]:
    arrow(ax,(x-.07,.60),(x+.07,.60),BLUE,connectionstyle='arc3,rad=-1.1')
    ax.text(x,.765,'Overturn\nkeep bank',ha='center',va='center',fontsize=13,color=BLUE,transform=ax.transAxes)
box(ax,.50,.20,.78,.095,color='#EAF1F4',edge='#EAF1F4')
ax.text(.50,.20,'Batting and defense draw from the same team bank',ha='center',va='center',fontsize=17,color=BLUE,transform=ax.transAxes)
finish(fig,'01_shared_bank_diagram','Schematic, not observed frequencies. Extra-inning replenishment is outside the poster population.\nBank state reflects earlier failed reviews; this diagram does not identify a causal scarcity effect.')
pd.DataFrame([dict(bank_before=2,result='official overturn',bank_after=2),dict(bank_before=2,result='failure',bank_after=1),
              dict(bank_before=1,result='official overturn',bank_after=1),dict(bank_before=1,result='failure',bank_after=0)]).to_csv(DATA/'01_bank_rules.csv',index=False)

# 2. Full denominator flow from the frozen data audit.
flow = read('results/paper/denominator_flow.csv')
assert flow[flow.stage.eq('all_raw')].n.eq(395843).all()
flow.to_csv(DATA/'02_cohort_flow.csv',index=False)
fig,ax=plt.subplots(figsize=(12,6.75));ax.set_axis_off();fig.subplots_adjust(0,0,1,1)
title(fig,'From the pitch stream to the analysis sample','1,339 previously explored games; all 483 protected games excluded.')
box(ax,.50,.785,.67,.065,color=PALE)
ax.text(.50,.785,'395,843 source rows in one shared pitch stream',ha='center',va='center',fontsize=15,transform=ax.transAxes)
stages=[('original_adverse','Original adverse called pitches'),('ordinary_regulation','Ordinary regulation pitches'),
        ('geometry_valid','Valid tracked geometry'),('positive_bank','One or two challenges available')]
ys=[.64,.49,.34,.19]
for x,role,color,heading in [(.26,'Batter',BLUE,'Batting: original called strikes'),(.74,'Defense',ORANGE,'Defense: original called balls')]:
    arrow(ax,(.50,.75),(x,.710),color)
    q=flow[flow.role.eq(role)].set_index('stage')
    for k,((stage,label),y) in enumerate(zip(stages,ys)):
        box(ax,x,y,.395,.105,color='white' if k<3 else PALE,edge=color)
        ax.text(x,y+.017,f'{int(q.loc[stage,"n"]):,}',ha='center',va='center',fontsize=20,fontweight='bold',color=color,transform=ax.transAxes)
        ax.text(x,y-.028,heading if k==0 else label,ha='center',va='center',fontsize=11.3,transform=ax.transAxes)
        if k<3:arrow(ax,(x,y-.066),(x,ys[k+1]+.063),color)
fig.text(.5,.085,'Final cohort: 188,289 opportunities | 5,707 requests | 3,093 official corrections',ha='center',fontsize=13,fontweight='bold',color=INK)
finish(fig,'02_analysis_sample_flow','The two branches share the initial source stream; do not add their initial row counts. Eligibility uses audited proxies.\nNumbers are observed cohort counts, not population estimates. Source: the saved denominator audit.')

# 3. Count-based exclusions: each row has its own event denominator.
reasons=read('results/poster/selection_reasons.csv')
tot=read('results/poster/retention_totals.csv').set_index('role')
order=['Retained','Fewer than5 per bank','No opposite-bank row']
labels=['Retained shared cells','Fewer than 5 per bank','No opposite-bank row']
colors=[BLUE,GREY,ORANGE]
rows=[]
fig,axs=plt.subplots(1,2,figsize=(12,6.75),sharex=True)
fig.subplots_adjust(left=.16,right=.975,bottom=.25,top=.76,wspace=.52)
title(fig,'Most rows survive; most correction events do not','The same support rule partitions opportunities, requests, and official corrections differently.')
for ax,role in zip(axs,['Batter','Defense']):
    q=reasons[reasons.role.eq(role)].set_index('reason')
    cols=['opportunities','requests','corrections']; den=[int(q[c].sum()) for c in cols]
    expected=[int(tot.loc[role,c]) for c in ['n','requests','corrections']]
    assert den==expected
    left=np.zeros(3)
    for reason,label,color in zip(order,labels,colors):
        ns=np.array([q.loc[reason,c] for c in cols],float); vals=ns/np.array(den)*100
        ax.barh(np.arange(3),vals,left=left,height=.55,color=color,label=label)
        for j,(v,n,d,l) in enumerate(zip(vals,ns,den,left)):
            rows.append(dict(role=role,event=cols[j],reason=label,count=int(n),denominator=d,percent=v))
            if v>=8:
                ax.text(l+v/2,j,f'{v:.1f}%',ha='center',va='center',color='white',fontsize=11.2,fontweight='bold')
        left+=vals
    assert np.allclose(left,100)
    ax.set_yticks(range(3),[f'{lab}\n(n={n:,})' for lab,n in zip(['Opportunities','Requests','Corrections'],den)])
    ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Percent of each observed event total')
    ax.set_title('Batting' if role=='Batter' else 'Defense',fontweight='bold',pad=18)
    ax.spines[['left','bottom']].set_visible(False);ax.tick_params(axis='both',length=0)
handles,labs=axs[0].get_legend_handles_labels();fig.legend(handles,labs,loc='lower center',bbox_to_anchor=(.52,.13),frameon=False,ncol=3,fontsize=11)
finish(fig,'03_event_retention_by_exclusion','Support uses bank counts and game support, not outcomes; no cell failed solely the three-game rule.\nObserved cohort composition, without sampling intervals. Unlabeled small segments are fully tabulated in the source CSV.')
pd.DataFrame(rows).to_csv(DATA/'03_event_retention.csv',index=False)

# 4. Paired differences, not a comparison of separate confidence intervals.
changes=read('results/methods_extension/selection_bridge_changes.csv')
changes.to_csv(DATA/'04_paired_bridge_changes.csv',index=False)
fig,axs=plt.subplots(1,2,figsize=(12,6.75),sharex=True)
fig.subplots_adjust(left=.25,right=.97,bottom=.25,top=.73,wspace=.20)
title(fig,'The largest contrast change occurs when the target is restricted','Paired changes in the one-minus-two correction contrast; 95% working clustered intervals.')
steps=[('overlap_full','fixed_fit_selected','Restrict rows\nhold full fit fixed'),
       ('fixed_fit_selected','selected_refit_overlap','Refit on\nretained rows'),
       ('selected_refit_overlap','strict_cells','Use harmonic\ncell weights')]
for ax,role in zip(axs,['Batter','Defense']):
    q=changes[changes.role.eq(role)]
    for j,(before,after,label) in enumerate(steps):
        r=q[q.before.eq(before)&q.after.eq(after)].iloc[0]
        color=ORANGE if j==0 else BLUE
        ax.errorbar(r.change,j,xerr=[[r.change-r.ci_low],[r.ci_high-r.change]],fmt='o',color=color,capsize=4,markersize=8,lw=2)
        ax.annotate(f'{r.change:+.2f} [{r.ci_low:+.2f}, {r.ci_high:+.2f}]',(r.change,j),xytext=(0,16),textcoords='offset points',ha='center',fontsize=10.8,color=INK)
    ax.set_ylim(2.55,-.6);ax.set_xlim(-1.9,8.8);ax.axvline(0,color='#999999',lw=1);ax.grid(axis='x',alpha=.14)
    ax.set_yticks(range(3),[s[2] for s in steps] if role=='Batter' else ['']*3)
    ax.set_xlabel('Change in corrections per 1,000 opportunities')
    rr=tot.loc[role]
    ax.set_title(('Batting' if role=='Batter' else 'Defense')+f'\nFull n={rr["n"]:,}; retained n={rr.retained:,}',fontsize=12,fontweight='bold',pad=15)
finish(fig,'04_paired_population_bridge','Positive values increase the contrast. Steps telescope along this fixed analytical path; they are not causal components.\nIntervals retain covariance and condition on support and preprocessing. All data were previously explored.')

# A four-page vector review booklet, plus a compact browsing sheet.
import pymupdf
book=pymupdf.open()
for name in ['01_shared_bank_diagram','02_analysis_sample_flow','03_event_retention_by_exclusion','04_paired_population_bridge']:
    with pymupdf.open(FIG/(name+'.pdf')) as part:book.insert_pdf(part)
book.save(HERE/'supporting_figures.pdf')
fig,axs=plt.subplots(2,2,figsize=(14,8.5))
for ax,p in zip(axs.flat,sorted(FIG.glob('*.png'))):
    ax.imshow(plt.imread(p));ax.axis('off')
fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.01,wspace=.02,hspace=.02)
fig.savefig(HERE/'contact_sheet.png',dpi=180,facecolor='white');plt.close(fig)

# Reuse the package's read-only checks. No frozen analysis script is executed.
spec=importlib.util.spec_from_file_location('final_package_check',PACK/'scripts/finalize.py')
checkmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(checkmod)
verification=checkmod.check()
verification.update(new_supporting_figures=4,new_models_fit=0,protected_outcomes_opened=False,
                    inputs=inputs,exports=exports,
                    diagram_is_schematic=True,statistical_figures_use_existing_tables_only=True)
(HERE/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps({k:verification[k] for k in ['new_supporting_figures','prior_files_preserved','copied_files_hash_verified','poster_package_hashes_verified','protected_games','new_models_fit']},indent=2))
