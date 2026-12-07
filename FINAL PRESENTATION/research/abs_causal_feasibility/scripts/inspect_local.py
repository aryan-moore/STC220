from common import *
import sqlite3
p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
yes,no=auth()
con=sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True)
con.execute('PRAGMA query_only=ON')
sql="SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in yes)+')'
r=pd.read_sql_query(sql,con,params=sorted(yes));auth(r);con.close()
dump('logs/local_query.json',dict(sql=sql,authorized_ids=sorted(yes),rows=len(r)))
dump('logs/local_schema.json',dict(columns=r.columns.tolist(),missing=r.isna().sum().to_dict(),edge_summary=r.edge_distance_ft.describe().to_dict(),edge_unique=r.edge_distance_ft.nunique(),negative=int(r.edge_distance_ft.lt(0).sum()),zero=int(r.edge_distance_ft.eq(0).sum())))
r.to_pickle(OUT/'logs/authorized_raw_reviews.pkl.gz',compression={'method':'gzip','mtime':0})
cols=KEY+['edge_distance_ft']
rr=p.loc[p.is_overturned.notna()].merge(r[cols],on=KEY,how='left',validate='one_to_one').sort_values(KEY)
rr['own_bank_before']=np.where(rr.challenge_team.eq(rr.home_team),rr.home_challenges_before,rr.away_challenges_before)
first=rr.drop_duplicates(['game_pk','challenge_team'],keep='first').copy()
dump('logs/first_review_initial.json',dict(permitted_games=p.game_pk.nunique(),reviews=len(rr),first_team_reviews=len(first),first_bank_counts=first.own_bank_before.value_counts().to_dict(),first_regulation=int(first.inning.le(9).sum()),first_edge_missing=int(first.edge_distance_ft.isna().sum()),source_edge_sign_outcome=pd.crosstab(np.sign(first.edge_distance_ft),first.is_overturned).to_dict(),minimum=float(first.edge_distance_ft.min()),maximum=float(first.edge_distance_ft.max())))
first.to_pickle(OUT/'logs/first_reviews_unfiltered.pkl.gz',compression={'method':'gzip','mtime':0})
print((OUT/'logs/first_review_initial.json').read_text());print((OUT/'logs/local_schema.json').read_text())
assert preserve()>0
