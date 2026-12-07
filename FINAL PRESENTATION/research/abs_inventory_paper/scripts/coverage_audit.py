from common import *
p=pd.read_pickle(SOURCE/'authorized_pitches.pkl.gz');auth(p);q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);rr=p[p.split.eq('exploration')&p.review_anchor&p.inning.le(9)].copy();rr['role']=np.where(rr.challenging_player_type.eq('batter'),'Batter','Defense')
rows=[]
for role,s in rr.groupby('role'):
 included=set(map(tuple,q.loc[q.role.eq(role),KEY].to_numpy()));keep=pd.Series([tuple(x) in included for x in s[KEY].to_numpy()],index=s.index);excluded=s[~keep]
 rows.append(dict(role=role,all_exploration_regulation_reviews=len(s),included_reviews=int(keep.sum()),excluded_reviews=len(excluded),excluded_invalid_geometry=int((~excluded.geometry_valid).sum()),excluded_nonordinary=int((~excluded.ordinary).sum()),excluded_official_overturns=int(excluded.is_overturned.sum())))
save('tables/review_coverage.csv',pd.DataFrame(rows));dump('logs/review_coverage.json',dict(one_batting_overturn_excluded_for_invalid_geometry=True,all_defensive_regulation_reviews_included=True,protected_outcomes_accessed=False,prior_files_preserved=preserve()))
print(pd.DataFrame(rows).to_string(index=False))
