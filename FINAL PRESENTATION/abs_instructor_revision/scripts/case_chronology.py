"""Replay the already-extracted TB reviews; draw a factual sequence exhibit.

Only two previously explored games are present in these cached raw extracts.
No raw-database query, coefficient fit, or hypothesis test is performed.
"""
from pathlib import Path
import json,hashlib
import pandas as pd
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];S=OUT/'sources';R=OUT/'results';F=OUT/'figures'

def main():
 cases=json.loads((S/'cases.json').read_text());case=next(c for c in cases if c['case_role']=='Excluded')
 reviews=pd.read_csv(S/'case_game_reviews.csv');pitches=pd.read_csv(S/'case_game_pitches.csv')
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);protected=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 assert len(protected)==483 and set(reviews.game_pk)<=allowed and not set(reviews.game_pk)&protected
 q=reviews[reviews.game_pk.eq(case['game_pk'])&reviews.challenge_team.eq(case['team'])].sort_values(['at_bat_number','pitch_number'])
 q=q[(q.at_bat_number.lt(case['at_bat_number']))|(q.at_bat_number.eq(case['at_bat_number'])&q.pitch_number.le(case['pitch_number']))]
 state=2;rows=[]
 for _,r in q.iterrows():
  p=pitches[pitches.game_pk.eq(r.game_pk)&pitches.at_bat_number.eq(r.at_bat_number)&pitches.pitch_number.eq(r.pitch_number)]
  assert len(p)==1;p=p.iloc[0]
  before=state;success=int(r.is_overturned);state-=int(not success)
  rows.append(dict(game_pk=int(r.game_pk),at_bat_number=int(r.at_bat_number),pitch_number=int(r.pitch_number),team=r.challenge_team,
   challenger=r.challenging_player_name,role=r.challenging_player_type,inning=int(p.inning),half=p.inning_topbot,
   balls=int(p.balls),strikes=int(p.strikes),original=r.original_call,final=r.final_call,official_overturn=success,before=before,after=state))
 seq=pd.DataFrame(rows)
 assert seq.challenger.tolist()==['Jonathan Aranda','Hunter Feduccia']
 assert seq.before.tolist()==[2,1] and seq.after.tolist()==[1,1]
 old=pd.read_csv(S/'case_sequence.csv').query('case_role=="Excluded"').reset_index(drop=True)
 for k in ['game_pk','at_bat_number','pitch_number','challenger','inning','balls','strikes','original','final','before','after']:assert seq[k].tolist()==old[k].tolist()
 seq.to_csv(R/'tb_case_chronology.csv',index=False)
 support=pd.read_csv(S/'case_support.csv');support=support[support.case_role.eq('Excluded')]
 a=Art(F/'06_team_challenge_history',1000,850)
 a.text(30,30,'How Tampa Bay reached one challenge remaining',34,True,NAVY)
 a.text(30,83,'TEX at TB | July 30, 2026 | Shared batting and defensive allowance',25)
 centers=[150,500,850]
 for xc,title,sub,value in [(centers[0],'Start of regulation','Two team challenges',2),(centers[1],'Jonathan Aranda','Batting review: bottom 5',1),(centers[2],'Hunter Feduccia','Defensive review: top 7',1)]:
  a.text(xc,148,title,26,True,NAVY,align='center');a.text(xc,186,sub,23,align='center')
  a.point(xc,266,39,NAVY,open=True);a.text(xc,245,str(value),43,True,NAVY,align='center')
 for lo,hi in zip(centers[:-1],centers[1:]):a.arrow(lo+45,266,hi-45,266,NAVY,2)
 a.text(325,227,'Unsuccessful',24,align='center');a.text(675,227,'Successful',24,align='center')
 a.text(325,287,'2 → 1',28,True,ORANGE,align='center');a.text(675,287,'1 → 1',28,True,NAVY,align='center')
 a.text(150,330,'Challenges remaining',23,align='center');a.text(150,363,'after each stage',23,align='center')
 for xc,r in [(500,seq.iloc[0]),(850,seq.iloc[1])]:
  a.text(xc,330,f'Pre-pitch count: {r.balls}–{r.strikes}',24,align='center')
  a.text(xc,363,'Strike → strike' if not r.official_overturn else 'Ball → strike',24,align='center')
 a.line(30,413,970,413,NAVY,1.4)
 yy=a.para(30,442,'Feduccia’s review changed ball four to strike three. His pitch is excluded because its group has no calls with two challenges remaining.',940,26,leading=32)
 a.text(30,yy+20,'Grouping for Feduccia’s pitch',25,True,NAVY)
 a.text(687,yy+20,'One left',24,True,align='right');a.text(970,yy+20,'Two left',24,True,align='right')
 for i,(scope,label) in enumerate([('Strict','Strict comparison group'),('Location combined','Location bands combined')]):
  yy0=yy+69+i*48;a.text(30,yy0,label,25)
  for bank,xx in [(1,687),(2,970)]:
   s=support[(support.scope==scope)&support.bank.eq(bank)].iloc[0]
   nc,ng=int(s.opportunities),int(s.games)
   a.text(xx,yy0,f'{nc} '+('call' if nc==1 else 'calls')+f' ({ng} '+('game' if ng==1 else 'games')+')',25,True,ORANGE if scope=='Strict' else NAVY,align='right')
 y0=yy+181
 y0=a.para(30,y0,'Strict cell: inning 7; count 3–2; R batter; score within ±2 runs; signed location margin (0, 0.5] inches. Each level needs ≥5 calls from ≥3 games.',940,23,leading=28)
 y0=a.para(30,y0+10,'Location stays in the fitted weighting model. This illustrates empirical support and earlier review history, not a causal effect or a player-effect estimate.',940,23,leading=28)
 assert y0<825,y0
 a.save();d=pymupdf.open(F/'06_team_challenge_history.pdf');d[0].get_pixmap(matrix=pymupdf.Matrix(1.4,1.4)).save(F/'06_team_challenge_history.png')
 result=dict(passed=True,read_only_cached_exploration_extracts=True,raw_database_opened=False,protected_outcomes_read=False,protected_games=483,game_pk=822946,team='TB',all_team_requests_through_focal_pitch=2,before=[2,1],after=[1,1],original_sequence_reproduced=True,new_model_fits=0,new_hypothesis_tests=0,source_hashes={n:hashlib.sha256((S/n).read_bytes()).hexdigest() for n in ['case_game_reviews.csv','case_game_pitches.csv','case_sequence.csv','case_support.csv']})
 (R/'case_history_verification.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Replayed both TB reviews from cached raw records and built the sequence exhibit.')

if __name__=='__main__':main()
