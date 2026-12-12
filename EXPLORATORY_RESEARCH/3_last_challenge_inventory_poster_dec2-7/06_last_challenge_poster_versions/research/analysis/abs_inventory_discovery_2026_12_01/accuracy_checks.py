"""Avoid promoting a selected-challenge accuracy coefficient without stress tests."""
from common import *
from methods import *
def main():
    preserve();o=pd.read_pickle(OUT/'opportunities.pkl.gz');auth(o);rows=[]
    for role in ['Batter','Defense']:
        s=o[o.role.eq(role)&o.own_inventory.isin([1,2])&o.attempt.eq(1)]
        ev=s[s.split.eq('exploration')];g=ev[['game_pk','game_date']].drop_duplicates().sort_values(['game_date','game_pk']);parts=np.array_split(g.game_pk.to_numpy(),2)
        specs=[('Training reproduction',s[s.split.eq('training')],('actor','other_actor')),('Early exploration',ev[ev.game_pk.isin(parts[0])],('actor','other_actor')),('Late exploration',ev[ev.game_pk.isin(parts[1])],('actor','other_actor')),('Three-player FEs',ev,('actor','other_actor','pitcher' if role=='Defense' else 'catcher'))]
        for label,q,groups in specs:
            print('Accuracy',role,label,len(q),flush=True)
            try:r,_,_=fit(q,['success'],'challenge',False,False,groups,label)
            except ValueError as e:
                rows.append(pd.DataFrame([dict(model=label,role=role,status=str(e))]));continue
            r['role']=role;rows.append(r)
    save('accuracy_robustness',pd.concat(rows,ignore_index=True));preserve();print(pd.concat(rows)[['role','model','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
if __name__=='__main__':main()
