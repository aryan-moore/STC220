from common import *
import urllib.request,ssl,re
yes,no=auth();gid=825000;assert gid in yes and gid not in no
html=(ROOT/'results/abs_research_candidates/sources/aaa2025_batter.html').read_text()
links=re.findall(r'<script[^>]+src="([^"]+)"',html)
js=[u for u in links if u.startswith('https://builds.mlbstatic.com/') and u.endswith('/abs.js')]
assert len(js)==1
targets=[(f'https://statsapi.mlb.com/api/v1.1/game/{gid}/feed/live','permitted_outlier_825000.json'),(js[0],'official_abs_static.js')]
ledger=[]
for url,name in targets:
 path=OUT/'sources'/name
 if not path.exists():
  req=urllib.request.Request(url,headers={'User-Agent':'STC220-final-feasibility/1.0'})
  with urllib.request.urlopen(req,timeout=35,context=ssl.create_default_context(cafile='/etc/ssl/cert.pem')) as response:
   body=response.read(2_000_001);assert len(body)<=2_000_000
  path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
 ledger.append(dict(url=url,file=name,bytes=path.stat().st_size,sha256=sha(path)))
 print(name,path.stat().st_size,flush=True)
dump('results/provenance_downloads.json',ledger)
