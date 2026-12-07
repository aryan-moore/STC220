"""Bounded official data pilots, not a season play-by-play download."""
from common import *
import urllib.request,urllib.parse,ssl,re
CAP=12_000_000
ledger=[]
def fetch(url,name):
 path=OUT/'sources'/name
 if path.exists():return json.loads(path.read_text())
 req=urllib.request.Request(url,headers={'User-Agent':'STC220-causal-feasibility/1.0'})
 record=dict(url=url,name=name)
 try:
  with urllib.request.urlopen(req,timeout=30,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem')) as response:
   body=response.read(CAP+1);assert len(body)<=CAP
   record.update(status=response.status,bytes=len(body),final_url=response.geturl())
  obj=json.loads(body);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
  record['sha256']=sha(path);ledger.append(record);dump('logs/download_ledger.json',ledger)
  print(name,len(body),flush=True);return obj
 except Exception as error:
  record.update(status='failed',error=str(error));ledger.append(record);dump('logs/download_ledger.json',ledger)
  raise
yes,no=auth()
if '--summaries' in sys.argv:
 from concurrent.futures import ThreadPoolExecutor,as_completed
 import gzip
 plan=pd.read_csv(OUT/'tables/compact_sample_plan.csv');assert len(plan)<=200
 assert not set(plan.game_pk)&no
 fields='gamePk,gameData,datetime,officialDate,status,detailedState,absChallenges,hasChallenges,away,home,usedSuccessful,usedFailed,remaining,teams,id,liveData,linescore,currentInning,inningState,innings,num'
 def getsummary(gid):
  full=OUT/'sources'/f'aaa2024_feed_{gid}.json'
  path=OUT/'sources/summaries'/f'aaa2024_summary_{gid}.json'
  url=f'https://statsapi.mlb.com/api/v1.1/game/{gid}/feed/live?'+urllib.parse.urlencode({'fields':fields})
  if path.exists():return dict(game_pk=gid,url=url,bytes=path.stat().st_size,sha256=sha(path),cached=True)
  if full.exists():body=full.read_bytes();source='prior_full_feed'
  else:
   req=urllib.request.Request(url,headers={'User-Agent':'STC220-causal-feasibility/1.0','Accept-Encoding':'gzip'})
   with urllib.request.urlopen(req,timeout=30,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem')) as response:
    raw=response.read(300_001);assert len(raw)<=300_000
    body=gzip.decompress(raw) if response.headers.get('Content-Encoding')=='gzip' else raw
   source='filtered_official_feed'
  obj=json.loads(body);path.parent.mkdir(parents=True,exist_ok=True)
  # Store only relevant official counters and game-completion metadata.
  obj=dict(gamePk=obj.get('gamePk',gid),gameData={k:obj['gameData'].get(k) for k in ['absChallenges','datetime','status','teams']},
   liveData={'linescore':obj.get('liveData',{}).get('linescore',{})})
  path.write_text(json.dumps(obj,separators=(',',':')))
  return dict(game_pk=gid,url=url,source=source,bytes=path.stat().st_size,sha256=sha(path))
 records=[]
 with ThreadPoolExecutor(max_workers=4) as pool:
  futures={pool.submit(getsummary,int(g)):int(g) for g in plan.game_pk}
  for future in as_completed(futures):
   try:r=future.result()
   except Exception as error:r=dict(game_pk=futures[future],status='failed',error=str(error))
   records.append(r)
   if len(records)%40==0:print('Official summaries',len(records),'/',len(plan),flush=True)
 dump('logs/summary_download_ledger.json',sorted(records,key=lambda r:r['game_pk']))
 print('Summary pilot complete',len(records),'records',sum(r.get('bytes',0) for r in records),'stored bytes')
 raise SystemExit(0)
if '--compact' in sys.argv:
 from concurrent.futures import ThreadPoolExecutor,as_completed
 import threading,gzip
 schedule=pd.read_csv(OUT/'tables/aaa_schedule.csv')
 d=pd.to_datetime(schedule.date)
 sample=schedule[schedule.status.eq('Final')&schedule.game_type.eq('R')&d.between('2024-05-03','2024-07-19')&d.dt.dayofweek.eq(4)
  &schedule.scheduled_innings.eq(9)&schedule.doubleheader.eq('N')&schedule.rescheduled_from.isna()&schedule.resume_date.isna()
  &schedule.home_league.eq(schedule.away_league)&schedule.home_league.isin([112,117])].drop_duplicates('game_pk').sort_values(['date','home_league','game_pk'])
 assert len(sample)<=200 and not set(sample.game_pk)&no
 save('tables/compact_sample_plan.csv',sample)
 dump('logs/phase2_protocol.json',dict(reason='Initial 12-game pilot verified review/outcome fields but required pitch/play deduplication. User explicitly prioritizes actual pre-trend diagnostics.',
  sampling='All completed ordinary nine-inning Friday games, May3-July19; no doubleheaders, resumed or rescheduled games. Fixed before examining expanded outcomes.',
  limit_games=200,selected_games=len(sample),fields='Pitch/call/review/count and PA metadata only; no trajectories or full-season pitch download',
  estimators='Pretrend and measurement diagnostics; any before-after contrast descriptive until assignment-level inference and parallel-trend assumptions are justified',
  protected_outcomes_accessed=False))
 fields='allPlays,about,inning,isTopInning,atBatIndex,result,description,eventType,playEvents,index,isPitch,pitchNumber,details,call,code,reviewDetails,isOverturned,inProgress,reviewType,challengeTeamId,count,balls,strikes,outs,matchup,pitcher,id'
 records=[];lock=threading.Lock()
 def getcompact(gid):
  path=OUT/'sources/compact'/f'aaa2024_pbp_{gid}.json'
  url=f'https://statsapi.mlb.com/api/v1/game/{gid}/playByPlay?'+urllib.parse.urlencode({'fields':fields})
  if path.exists():return dict(game_pk=gid,url=url,bytes=path.stat().st_size,sha256=sha(path),cached=True)
  req=urllib.request.Request(url,headers={'User-Agent':'STC220-causal-feasibility/1.0','Accept-Encoding':'gzip'})
  with urllib.request.urlopen(req,timeout=30,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem')) as response:
   raw=response.read(1_500_001);assert len(raw)<=1_500_000
   body=gzip.decompress(raw) if response.headers.get('Content-Encoding')=='gzip' else raw
  obj=json.loads(body);assert 'allPlays' in obj and 'playEvents' in obj['allPlays'][0]
  path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
  return dict(game_pk=gid,url=url,bytes=len(body),wire_bytes=len(raw),sha256=sha(path),cached=False)
 with ThreadPoolExecutor(max_workers=4) as pool:
  jobs={pool.submit(getcompact,int(gid)):int(gid) for gid in sample.game_pk}
  for future in as_completed(jobs):
   gid=jobs[future]
   try:record=future.result()
   except Exception as error:record=dict(game_pk=gid,status='failed',error=str(error))
   records.append(record)
   if len(records)%20==0:print('Compact pilot',len(records),'/',len(sample),flush=True)
 dump('logs/compact_download_ledger.json',sorted(records,key=lambda r:r['game_pk']))
 print('Compact sample complete',len(records),'records;',sum(r.get('bytes',0) for r in records),'uncompressed bytes',flush=True)
 raise SystemExit(0)
schedule=fetch('https://statsapi.mlb.com/api/v1/schedule?sportId=11&startDate=2024-03-01&endDate=2024-10-01&hydrate=team,league','aaa2024_schedule.json')
records=[]
for day in schedule.get('dates',[]):
 for g in day['games']:
  assert str(g['officialDate']).startswith('2024-') and g['gamePk'] not in no
  teams=g['teams'];home=teams['home']['team'];away=teams['away']['team']
  records.append(dict(game_pk=g['gamePk'],date=g['officialDate'],game_type=g['gameType'],status=g['status']['detailedState'],
   home_id=home['id'],away_id=away['id'],home=home['name'],away=away['name'],
   home_league=home.get('league',{}).get('id'),away_league=away.get('league',{}).get('id'),
   league_name=home.get('league',{}).get('name'),doubleheader=g.get('doubleHeader'),
   game_number=g.get('gameNumber'),scheduled_innings=g.get('scheduledInnings'),rescheduled_from=g.get('rescheduledFromDate'),
   resume_date=g.get('resumeDate')))
games=pd.DataFrame(records);save('tables/aaa_schedule.csv',games)
dates=['2024-05-17','2024-06-18','2024-06-21','2024-06-25','2024-06-28','2024-07-12']
selected=[]
for date in dates:
 for league in [117,112]:
  pool=games[games.date.eq(date)&games.home_league.eq(league)&games.away_league.eq(league)&games.game_type.eq('R')&games.status.eq('Final')].sort_values('game_pk')
  if len(pool):selected.append(int(pool.iloc[0].game_pk))
assert len(selected)<=18
dump('logs/selected_pilot_games.json',dict(aaa_games=selected,selection='Lowest game_pk per league/date; fixed dates spanning pre-weekday, two pre-weekends, post weekday and two post weekends. Not selected by outcomes.'))
for gid in selected:fetch(f'https://statsapi.mlb.com/api/v1.1/game/{gid}/feed/live',f'aaa2024_feed_{gid}.json')
# At most two already-permitted MLB games to trace review margin field names.
first=pd.read_pickle(OUT/'logs/first_reviews_unfiltered.pkl.gz')
for gid in sorted(first.game_pk.unique())[:2]:
 assert gid in yes and gid not in no
 fetch(f'https://statsapi.mlb.com/api/v1.1/game/{int(gid)}/feed/live',f'mlb2026_feed_{int(gid)}.json')
dump('logs/download_ledger.json',ledger)
print('Finished bounded pilots',len(selected),'AAA games and two permitted MLB games')
