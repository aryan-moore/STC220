from common import *
import urllib.request,ssl,fitz,re
url='https://ecommons.cornell.edu/bitstreams/7b8d3bf6-0cb8-4d68-823e-2d13a486c065/download';p=Path('/private/tmp/stc220-discovery-leonard2024.pdf')
if not p.exists():
 with urllib.request.urlopen(url,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem'),timeout=40) as r:
  b=r.read(10_000_001);assert len(b)<=10_000_000;p.write_bytes(b)
with fitz.open(p) as d:pages=[x.get_text() for x in d]
hits=[]
for i,t in enumerate(pages):
 for match in re.finditer(r'(?:previous|prior|preceding|next).{0,60}(?:at.bat|plate appearance|walk)|walk.{0,60}(?:previous|next|subsequent)|representativeness|anchoring',t,re.I):
  hits.append(dict(page=i+1,term=match.group(),context=t[max(match.start()-100,0):match.end()+150]))
dump('logs/thesis_fulltext_audit.json',dict(url=url,sha256=sha(p),pages=len(pages),hits=hits,scope='Targeted read for prior-PA walk carryover vs within-PA repeated outcome heuristics; absence of keyword is not proof of novelty.'))
print('Pages',len(pages),'targeted hits',len(hits))
for h in hits[:12]:print(h)
