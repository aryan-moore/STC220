"""Bounded read-only official-source pilots. Never requests protected MLB games."""
import urllib.request,urllib.error,re,time,ssl,certifi
from common import *
def get(url,path,limit=8000000):
 req=urllib.request.Request(url,headers={'User-Agent':'STC220 academic feasibility audit; limited public-data requests'})
 with urllib.request.urlopen(req,timeout=30,context=ssl.create_default_context(cafile=certifi.where())) as r:
  blob=r.read(limit+1);assert len(blob)<=limit,'Pilot response too large'
 (OUT/path).parent.mkdir(parents=True,exist_ok=True);(OUT/path).write_bytes(blob)
 return blob
def main():
 preserve();split,yes,no=auth(pd.DataFrame({'game_pk':[]}));p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
 games=p[['game_pk','game_date']].drop_duplicates().sort_values(['game_date','game_pk'])
 selected=games.iloc[[10,len(games)//2,len(games)-11]].game_pk.astype(int).tolist()
 ledger=[];summary=[]
 for game in selected:
  assert game in yes and game not in no
  url=f'https://statsapi.mlb.com/api/v1.1/game/{game}/feed/live'
  path=f'logs/pilots/mlb_{game}.json'
  if (OUT/path).exists():raw=(OUT/path).read_bytes()
  else:raw=get(url,path)
  d=json.loads(raw);assert int(d['gamePk'])==game
  gd=d.get('gameData',{});ld=d.get('liveData',{})
  officials=ld.get('boxscore',{}).get('officials',[])
  plate=[v.get('official',{}) for v in officials if v.get('officialType','').lower() in ['home plate','home plate umpire']]
  events=[v for pa in ld.get('plays',{}).get('allPlays',[]) for v in pa.get('playEvents',[]) if v.get('isPitch')]
  reviews=[v for v in events if v.get('reviewDetails')]
  summary.append(dict(game_pk=game,plate_umpire_id=plate[0].get('id') if plate else None,officials=len(officials),pitch_events=len(events),pitch_start_times=sum(bool(v.get('startTime')) for v in events),pitch_end_times=sum(bool(v.get('endTime')) for v in events),review_objects=len(reviews),attendance=gd.get('gameInfo',{}).get('attendance'),duration_minutes=gd.get('gameInfo',{}).get('gameDurationMinutes'),temperature=gd.get('weather',{}).get('temp'),clock_seconds_field=any('clock' in str(k).lower() for v in events for k in v),review_keys=sorted({k for v in reviews for k in v['reviewDetails']})))
  ledger.append(dict(url=url,path=path,bytes=len(raw),sha256=sha(OUT/path),scope='Single whitelisted MLB2026 game; not a protected game'))
  dump('logs/source_pilots_partial.json',dict(selected_games=selected,ledger=ledger,summary=summary))
 for label,year,level,gtype,role in [('aaa2026_batter',2026,'aaa','regular','batter'),('aaa2026_catcher',2026,'aaa','regular','catcher'),('spring2026_batter',2026,'mlb','spring','batter')]:
  # No regular-season MLB2026 board is permitted: its aggregate would include protected games.
  assert level=='aaa' or gtype=='spring'
  url=f'https://baseballsavant.mlb.com/leaderboard/abs-challenges?level={level}&year={year}&gameType={gtype}&challengeType={role}&minChal=0&minOppChal=0&page=0&pageSize=100'
  path=f'logs/pilots/{label}.html'
  if not (OUT/path).exists():get(url,path)
  text=(OUT/path).read_text(errors='replace')
  ledger.append(dict(url=url,path=path,bytes=(OUT/path).stat().st_size,sha256=sha(OUT/path),scope='AAA2026 aggregate or spring2026 aggregate pilot; no MLB2026 regular-season player aggregate',embedded_json_candidates=len(re.findall(r'(?:var|const|let)\s+\w+\s*=\s*\[',text))))
 save('logs/mlb_feed_pilot_support.csv',pd.DataFrame(summary))
 dump('logs/source_pilots.json',dict(selected_games=selected,ledger=ledger,summary=summary,protected_outcomes_accessed=False))
 preserve();print(pd.DataFrame(summary).to_string(index=False),flush=True)
if __name__=='__main__':main()
