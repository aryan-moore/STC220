"""Follow up the two FDR discoveries outside the challenge/correction family."""
from common import *
from methods import *
def main():
    preserve();p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');pa=pd.read_pickle(OUT/'plate_appearances.pkl.gz');auth(p);auth(pa)
    cases=[('Walks at PA start',pa,True,['pa_walk']),('Swing at in-zone pitch',p[p.eligible&~p.possible_position_pitcher&p.in_zone.eq(1)],False,['swing'])]
    rows=[]
    for name,allq,ispa,outs in cases:
        ev=allq[allq.split.eq('exploration')];games=ev[['game_pk','game_date']].drop_duplicates().sort_values(['game_date','game_pk']);parts=np.array_split(games.game_pk.to_numpy(),2)
        for label,q,groups in [('Training reproduction',allq[allq.split.eq('training')],('pitcher','batter')),('Early exploration',ev[ev.game_pk.isin(parts[0])],('pitcher','batter')),('Late exploration',ev[ev.game_pk.isin(parts[1])],('pitcher','batter')),('Within pitcher appearance',ev,('pitcher_game','batter'))]:
            print('Other discovery',name,label,len(q),flush=True)
            r,_,_=fit(q,outs,'broad',not ispa,ispa,groups,label);r['candidate']=name;rows.append(r)
    save('other_discovery_robustness',pd.concat(rows,ignore_index=True));preserve()
    print(pd.concat(rows)[['candidate','model','contrast','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
if __name__=='__main__':main()
