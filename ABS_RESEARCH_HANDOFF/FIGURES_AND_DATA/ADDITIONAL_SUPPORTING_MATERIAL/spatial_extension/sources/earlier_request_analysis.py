"""Keep the complete broad screen; rank only after multiplicity adjustment."""
import gc,pickle
from common import *
from methods import *

CHALLENGE_OUT=['attempt','won_request','lost_request','wrong_unchallenged','correct_challenged']
PA_OUT=['pa_strikeout','pa_walk','pa_hit','pa_xbh','pa_hr','pa_hbp','pa_reach','pa_delivered','pa_runs','pa_full_count']
def main():
    preserve();p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');o=pd.read_pickle(OUT/'opportunities.pkl.gz')
    for s in [p,o]:auth(s)
    q=p[p.split.eq('exploration')&p.eligible&~p.possible_position_pitcher].copy()
    allmain=[];allfits=[];diagnostics=[]
    for role in ['Batter','Defense']:
        s=o[o.split.eq('exploration')&o.role.eq(role)&o.own_inventory.isin([1,2])].copy()
        specifications=[('Challenge context',False,('actor','other_actor')),('Challenge geometry',True,('actor','other_actor')),('Challenge within actor-game',True,('actor_game','other_actor'))]
        for label,geo,fe in specifications:
            print('Fitting',role,label,len(s),flush=True)
            r,d,di=fit(s,CHALLENGE_OUT,'challenge',geo,False,fe,label,scores=label=='Challenge geometry')
            r['role']=role;allfits.append(r)
            if label=='Challenge geometry':
                allmain.append(r)
                with (OUT/f'challenge_scores_{role}.pkl').open('wb') as w:pickle.dump(d,w)
            diagnostics.append(dict(role=role,model=label,**di));gc.collect()
            print(r[['outcome','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
        for name,ss,outs,geo in [('Wrong-call request',s[s.wrong.eq(1)],['attempt'],True),('Correct-call request',s[s.wrong.eq(0)],['attempt'],True),('Selected request success',s[s.attempt.eq(1)],['success','request_abs_margin','request_wrong'],False)]:
            print('Fitting',role,name,len(ss),flush=True)
            r,_,di=fit(ss,outs,'challenge',geo,False,('actor','other_actor'),name)
            r['role']=role;allmain.append(r);allfits.append(r);diagnostics.append(dict(role=role,model=name,**di))
        save('challenge_models',pd.concat(allfits,ignore_index=True))
    # The screen's predictor choices distinguish location-conditioned behavior from PA-start outcomes.
    pa=pd.read_pickle(OUT/'plate_appearances.pkl.gz');auth(pa)
    screens=[('Pitch behavior',q,['swing','whiff','contact','foul','in_play','hbp'],True,False),('Swings only',q[q.swing.eq(1)],['whiff','foul','in_play'],True,False),('Chase outside',q[q.in_zone.eq(0)],['swing'],True,False),('Swing inside',q[q.in_zone.eq(1)],['swing'],True,False),('Original calls',q[q.ordinary],['initial_strike','wrong_initial','wrong_final','unreviewed_wrong'],True,False),('Batted balls',q[q.in_play.eq(1)],['launch_speed','launch_angle','hard_hit','ground_ball','fly_ball','line_drive','popup'],False,False),('PA-start outcomes',pa[pa.split.eq('exploration')],PA_OUT,False,True)]
    for label,s,outs,geo,ispa in screens:
        print('Screen',label,len(s),flush=True)
        r,_,di=fit(s,outs,'broad',geo,ispa,('pitcher','batter'),label)
        r['role']='Both';r=r[r.contrast.isin(['bat_0_vs_1','bat_1_vs_2','def_0_vs_1','def_1_vs_2'])]
        allmain.append(r);diagnostics.append(dict(model=label,**di));gc.collect()
        save('screen_progress',pd.concat(allmain,ignore_index=True))
    allmain=adjust(pd.concat(allmain,ignore_index=True));save('primary_screen',allmain)
    save('ranked_associations',allmain.sort_values(['q_bh','p_value'],na_position='last'))
    dump('model_diagnostics',diagnostics)
    dump('screen_manifest',dict(primary_rows=len(allmain),tested_rows=int(allmain.p_value.notna().sum()),fdr05=int(allmain.q_bh.lt(.05).sum()),holm05=int(allmain.p_holm.lt(.05).sum()),protected_outcomes_accessed=False))
    preserve();print(allmain.sort_values('p_value')[['model','role','contrast','outcome','estimate','ci_low','ci_high','q_bh','p_holm']].head(35).to_string(index=False),flush=True)
if __name__=='__main__':main()
