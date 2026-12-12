from common import *
import urllib.request,ssl

def main():
 p=event_states(pd.read_pickle(OUT/'results/pairs_2025.pkl.gz'));auth(p);rows=[]
 # Two anchors per hypothesis, one per exposure. Selection is by a fixed key hash, not response outcomes.
 selected=[]
 for h in ['H1','H2','H3']:
  for ex in [0,1]:
   q=p[p[h]&p[h+'_exposure'].eq(ex)].copy();q['hash']=q.apply(lambda r:hashlib.sha256(f'220-belief-audit-{int(r.game_pk)}-{int(r.at_bat_number)}'.encode()).hexdigest(),axis=1);r=q.sort_values('hash').iloc[0];selected.append((h,ex,r))
 for h,ex,r in selected:
  gid=int(r.game_pk);path=OUT/'sources'/f'feed_{gid}.json'
  if not path.exists():
   cached=ROOT/'pitch_surprise_execution_pilot/sources'/f'feed_{gid}.json'
   if cached.exists():path.write_bytes(cached.read_bytes())
   else:
    url=f'https://statsapi.mlb.com/api/v1.1/game/{gid}/feed/live'
    with urllib.request.urlopen(url,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem'),timeout=60) as rr:
     b=rr.read(6000001);assert len(b)<=6000000;path.write_bytes(b)
  d=json.loads(path.read_text());plays={a['about']['atBatIndex']+1:a for a in d['liveData']['plays']['allPlays']};a=plays[int(r.at_bat_number)];n=plays[int(r.next_at_bat_number)];nxt=[ev for ev in n['playEvents'] if ev.get('isPitch')][0]
  typ=nxt.get('details',{}).get('type',{}).get('code');family=__import__('prepare').MAP.get(typ,'Unknown');post=a['matchup'];bases=sum(v for name,v in [('postOnFirst',1),('postOnSecond',2),('postOnThird',4)] if post.get(name))
  row=dict(hypothesis=h,exposure=ex,game_pk=gid,at_bat_number=int(r.at_bat_number),next_at_bat_number=int(r.next_at_bat_number),event_local=r.end_events,event_api=a['result']['eventType'],anchor_pitcher_agrees=int(a['matchup']['pitcher']['id'])==int(r.pitcher),next_pitcher_agrees=int(n['matchup']['pitcher']['id'])==int(r.pitcher),next_batter_agrees=int(n['matchup']['batter']['id'])==int(r.next_batter),family_local=r.next_family,family_api=family,outs_after_api=a['count']['outs'],outs_next_local=int(r.next_outs_when_up),bases_after_api=bases,bases_next_local=int(r.next_bases),api_speed=nxt.get('pitchData',{}).get('startSpeed'),local_speed=r.next_release_speed)
  rows.append(row)
 v=pd.DataFrame(rows);save('sequence_validation.csv',v)
 assert v.event_local.eq(v.event_api).all();assert v.anchor_pitcher_agrees.all() and v.next_pitcher_agrees.all() and v.next_batter_agrees.all();assert v.family_local.eq(v.family_api).all();assert v.outs_after_api.eq(v.outs_next_local).all();assert v.bases_after_api.eq(v.bases_next_local).all();assert np.nanmax(abs(v.api_speed-v.local_speed))<.2
 dump('logs/sequence_validation.json',dict(checks=len(v),unique_anchors=len(v.drop_duplicates(['game_pk','at_bat_number'])),games=v.game_pk.nunique(),selection='Fixed hash of anchor keys, one per hypothesis/arm; no next-response selection',all_event_and_identity_checks=True,all_base_out_checks=True,scope='Independent spot check, not a proof of every game feed or historical scorer correctness',sources={str(p.relative_to(OUT)):sha(p) for p in (OUT/'sources').glob('feed_*.json')}));print(v.to_string(index=False));print(preserve())
if __name__=='__main__':main()
