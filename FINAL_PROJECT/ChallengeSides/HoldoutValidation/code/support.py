from pathlib import Path
import json,hashlib,datetime,os
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1]
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write_json(p,obj):
 def cv(x):
  if hasattr(x,'tolist'):return x.tolist()
  if hasattr(x,'item'):return x.item()
  return str(x)
 Path(p).write_text(json.dumps(obj,indent=2,default=cv,allow_nan=False)+'\n')
def event(name,**data):
 p=OUT/'audit/events.jsonl';prev='0'*64
 if p.exists():prev=json.loads(p.read_text().splitlines()[-1])['event_hash']
 v=dict(timestamp_utc=utc(),event=name,previous_hash=prev,**data);v['event_hash']=hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 with p.open('a') as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 return v
