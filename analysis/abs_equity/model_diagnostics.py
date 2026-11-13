"""Prespecified model families retained; bounded-link diagnostic added after checking fits.

The additive exposure LPM predicts outside [0,1] often. Do not use it as a
probability forecast. Diagnose miscalling separately among modeled outside
called pitches, where there is no structural-zero inside-zone population.
This diagnostic does not replace the original all-called exposure estimand.
"""
from common import *
from methods import *

def main():
    protect();f=pd.read_pickle(OUT/'called_sample.pkl.gz');allowed(f)
    design=Design(f[f.split.eq('training')]);q=f[f.split.eq('exploration')&f.certain].copy()
    a=q[q.adverse.eq(1)];rows=[]
    note=dict(reason='Original additive exposure LPM has many negative predictions; bounded-link sensitivity evaluates that functional-form weakness. Added after preliminary LPM results, explicitly exploratory.',
        diagnostic='Weak-ridge logistic with fixed penalty1; no tuning. Standardize group predictions over pooled covariates. No hidden replacement of original models.',
        exposure='Model P(initial strike | estimated outside, called pitch, >0.5in from boundary). This is a conditional miscall rate, not errors/all-called exposure.',
        uncertainty='Same game/batter variance envelope; conditional covariate target and fixed penalty; ignores shrinkage bias and nuisance training uncertainty.')
    jsave('model_diagnostic_note',note)
    for stage,v,y,inv in [('Miscall among outside calls',q[q.distance.gt(.5)],'adverse',False),('Realized correction',a,'corrected',False),('Correction holding inventory',a,'corrected',True),('Attempt given inventory',a[a.available.eq(1)],'attempt',True)]:
        r=logistic_standardization(v,design,y,inv);r['stage']=stage;rows.append(r)
        print(stage,r[['estimate','ci_low','ci_high']].to_dict('records'),flush=True)
    save('logistic_standardized_diagnostics',pd.concat(rows,ignore_index=True))
    # Ensure the separate handedness models account for between-hitter geometry.
    m=pd.read_csv(OUT/'adjusted_models.csv');m=m[~m.target.eq('hand')].copy();hr=[]
    for stage,v,y,inv in [('Exposure',q,'adverse',False),('Attempt given inventory',a[a.available.eq(1)],'attempt',True),('Realized correction',a,'corrected',False),('Correction holding inventory',a,'corrected',True),('Correction given inventory',a[a.available.eq(1)],'corrected',True)]:
        r=fit(v,design,y,'hand',inv,'Context',False,False);r['stage']=stage;hr.append(r)
    save('adjusted_models',pd.concat([m,*hr],ignore_index=True));protect()
if __name__=='__main__': main()
