"""Recover pitch and terminal-play ABS records, without counting replay reviews."""
from common import *
CALLS={'B':'B','C':'S','*B':'B'}
def parse(obj,gid,date,home,away,league):
 plays=obj['liveData']['plays']['allPlays'] if 'liveData' in obj else obj['allPlays']
 rows=[];audit=[]
 for pl in plays:
  at=int(pl['atBatIndex'])+1;about=pl['about'];bat=away if about['isTopInning'] else home;fld=home if about['isTopInning'] else away
  events=pl.get('playEvents',[]);pitches=[e for e in events if e.get('isPitch')]
  # Review objects on a terminal play may duplicate a pitch review or be the
  # only location storing it. Only explicit pitch-result descriptions qualify.
  pr=pl.get('reviewDetails');terminal=None;duplicate=None
  if pr and ('pitch result' in pl.get('result',{}).get('description','').lower()):
   matching=[e for e in pitches if e.get('reviewDetails') and all(e['reviewDetails'].get(k)==pr.get(k) for k in ['challengeTeamId','isOverturned'])]
   if matching:duplicate=matching[-1]
   elif pitches:terminal=pitches[-1]
   else:audit.append(dict(game_pk=gid,at_bat_number=at,issue='Pitch-result review without pitch'))
  elif pr and not any(e.get('reviewDetails') for e in pitches):
   audit.append(dict(game_pk=gid,at_bat_number=at,issue='Unresolved play review without explicit pitch-result description'))
  previous={'balls':0,'strikes':0,'outs':0}
  for e in pitches:
   details=e.get('details',{});code=details.get('call',{}).get('code',details.get('code'))
   er=e.get('reviewDetails');r=er
   source='pitch' if r else ''
   if duplicate is e:source='pitch+play'
   if terminal is e:
    if r:
     if any(r.get(k)!=pr.get(k) for k in ['challengeTeamId','isOverturned']):audit.append(dict(game_pk=gid,at_bat_number=at,issue='Conflicting duplicate review'))
     source='pitch+play'
    else:r=pr;source='play_only'
   # A review at a pitch is ABS only when the called pitch and team are known.
   review=bool(r and code in CALLS and r.get('challengeTeamId') in [home,away] and isinstance(r.get('isOverturned'),bool) and not r.get('inProgress',False))
   if r and not review:audit.append(dict(game_pk=gid,at_bat_number=at,issue='Excluded nonteam/noncalled or unresolved pitch review',code=code))
   initial=CALLS.get(code);expected_final=None
   if review:
    original='S' if r['challengeTeamId']==bat else 'B'
    expected_final=('B' if original=='S' else 'S') if r['isOverturned'] else original
    if initial!=expected_final:audit.append(dict(game_pk=gid,at_bat_number=at,issue='Pitch code inconsistent with review/team',code=code))
    # Play-only records do not identify the reviewed pitch reliably. The last
    # pitch is only a bookkeeping anchor; do not silently relabel its call.
    initial=original if er else None
   count=e.get('count',{})
   rows.append(dict(game_pk=gid,date=date,league=int(league),home=home,away=away,at_bat_number=at,
    pitch_number=e.get('pitchNumber'),event_index=e.get('index'),inning=about['inning'],
    batting_team=bat,fielding_team=fld,original_call=initial,code=code,request=int(review),
    challenge_team=r['challengeTeamId'] if review else None,won=int(r['isOverturned']) if review else 0,
    review_source=source if review else '',anchor_exact=bool(er) if review else True,post_balls=count.get('balls'),post_strikes=count.get('strikes'),
    prior_balls=previous.get('balls'),prior_strikes=previous.get('strikes'),
    pitcher_identity_available='pitcher' in pl.get('matchup',{}),
    pitch_geometry=bool(e.get('pitchData',{}).get('coordinates'))))
   previous=count
 return rows,audit
def main():
 schedule=pd.read_csv(OUT/'tables/aaa_schedule.csv')
 schedule=schedule[schedule.status.eq('Final')].drop_duplicates('game_pk').set_index('game_pk')
 rows=[];issues=[];files={}
 for folder,pat in [('sources','aaa2024_feed_*.json'),('sources/compact','*.json')]:
  for path in (OUT/folder).glob(pat):
   gid=int(path.stem.split('_')[-1]);files[gid]=path
 for gid,path in sorted(files.items()):
  s=schedule.loc[gid];obj=json.loads(path.read_text())
  rr,aa=parse(obj,gid,s.date,int(s.home_id),int(s.away_id),int(s.home_league));rows+=rr;issues+=aa
 p=pd.DataFrame(rows);p['post']=pd.to_datetime(p.date).ge('2024-06-25');p['weekday']=pd.to_datetime(p.date).dt.day_name()
 # Restrict regulation consistently; opportunity denominators below are proxies.
 p=p[p.inning.le(9)].copy();p['challenge_mode_assumed']=p.post|p.weekday.isin(['Friday','Saturday','Sunday'])
 p['allowance']=np.where(p.post&p.league.eq(117),2,3)
 summaries=[]
 for (gid,team),z in pd.concat([p.assign(team=p.home),p.assign(team=p.away)],ignore_index=True).groupby(['game_pk','team']):
  z=z.sort_values(KEY);own=z.request.eq(1)&z.challenge_team.eq(team);loss=own&z.won.eq(0)
  bank=z.allowance.iloc[0]-loss.cumsum()+loss.astype(int)
  offered=(z.batting_team.eq(team)&z.original_call.eq('S'))|(z.fielding_team.eq(team)&z.original_call.eq('B'))
  legalproxy=offered&bank.gt(0)&z.challenge_mode_assumed
  if ((bank<=0)&own).any():issues.append(dict(game_pk=int(gid),issue='Own request after assumed allowance exhausted',team=int(team)))
  req=int(own.sum());wins=int(z.loc[own,'won'].sum())
  s=schedule.loc[gid]
  summaries.append(dict(game_pk=gid,team=team,date=z.date.iloc[0],league=int(z.league.iloc[0]),post=bool(z.post.iloc[0]),
   weekday=z.weekday.iloc[0],challenge_mode_assumed=bool(z.challenge_mode_assumed.iloc[0]),allowance=int(z.allowance.iloc[0]),
   pitches=len(z),adverse_takes=int(offered.sum()),bank_eligible_proxy=int(legalproxy.sum()),requests=req,corrections=wins,
   pitch_only_requests=int((own&z.review_source.eq('pitch')).sum()),terminal_play_only=int((own&z.review_source.eq('play_only')).sum()),
   duplicate_locations=int((own&z.review_source.eq('pitch+play')).sum()),
   max_losses=int(loss.sum()),home=bool(team==z.home.iloc[0]),
   scheduled_innings=int(s.scheduled_innings),doubleheader=s.doubleheader,rescheduled_from=s.rescheduled_from))
 save('tables/pilot_pitch_events.csv',p);save('tables/pilot_team_games.csv',pd.DataFrame(summaries))
 save('tables/parser_issues.csv',pd.DataFrame(issues,columns=['game_pk','at_bat_number','issue','code','team']))
 dump('logs/parser_summary.json',dict(games=len(files),regulation_pitches=len(p),requests=int(p.request.sum()),corrections=int(p.won.sum()),
  terminal_play_only=int(p.review_source.eq('play_only').sum()),duplicate_locations=int(p.review_source.eq('pitch+play').sum()),
  issues=len(issues),legal_denominator_verified=False,denominator_limit='No historical outage or legal position-player-pitching exclusion flag; raw called-pitch availability is a proxy.'))
 print(json.dumps(json.loads((OUT/'logs/parser_summary.json').read_text()),indent=1))
if __name__=='__main__':main()
