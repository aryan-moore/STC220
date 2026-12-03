"""Post-result diagnostic isolating selected review anchors; not a new primary."""
from common import *
from methods import *

def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');p=pd.read_pickle(OUT/'authorized_events.pkl.gz');auth(f);auth(p)
    q=f[f.split.eq('exploration')].copy();q['pitcher_half']=q.pitcher_game.astype(str)+':'+q.half
    dump('selection_diagnostic_addendum',dict(status='Added after observing the planned review-exclusion sign reversal; explanatory diagnostic, not independently prespecified evidence',reason='Failed defense reviews select balls outside the ABS zone, failed batter reviews select strikes inside it; anchors are correctly assigned old inventory but can create endogenous differences.',specifications=['Remove only reviewed pitches, retaining the immediately following pitches','Repeat local-half comparison after removing only review anchors','Use both inventories at the first event of the half-inning, before current-half locations can cause losses','First pitch of every plate appearance, excluding anchors'],selection_based_on_outcomes=True,protected_outcomes_accessed=False))
    # Group first from full event stream, before delivered/location filtering.
    first=p.sort_values(KEY).groupby('game_half')[['bat_inventory','def_inventory']].first().add_prefix('half_start_')
    inherited=q.join(first,on='game_half')
    for c in ['bat_inventory','def_inventory']:inherited[c]=inherited['half_start_'+c]
    models=[('Exclude anchors',q[~q.review_anchor],['pitcher_game','batter']),('Local exclude anchors',q[~q.review_anchor],['pitcher_half','batter']),('Half-start inventory',inherited,['pitcher_game','batter']),('First PA pitches',q[q.pitch_number.eq(1)&~q.review_anchor],['pitcher_game','batter'])]
    rows=[]
    for name,s,groups in models:
        print('Selection diagnostic',name,len(s),flush=True)
        r,_,_,_=fit(s,ALL,groups,False,name);rows.append(r)
    r=pd.concat(rows,ignore_index=True);save('selection_diagnostics',r)
    # Show the very high anchor enrichment directly, with the denominator exposed.
    tab=q.assign(review_role=q.challenging_player_type.fillna('No review'),review_result=q.is_overturned.map({0:'Failed',1:'Overturned'}).fillna('No review')).groupby(['review_role','review_result']).agg(n=('game_pk','size'),outside2=('outside2','mean'),in_zone=('in_zone','mean'),edge2=('edge2','mean')).reset_index()
    save('anchor_location_enrichment',tab)
    preserve();print(r[r.outcome.eq('outside2')][['model','contrast','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
if __name__=='__main__':main()
