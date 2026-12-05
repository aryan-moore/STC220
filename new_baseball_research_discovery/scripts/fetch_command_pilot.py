from common import *
import urllib.request,ssl,zlib,io
ctx=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
ledger=[]
for name,url,limit in [
 ('opencommand_readme.txt','https://raw.githubusercontent.com/tomdoyo/open-command/main/README.md',100000),
 ('opencommand_tree2025.json','https://huggingface.co/api/datasets/tomdoyo/open-command/tree/main/2025',100000),
 ('opencommand_target_inference.py.txt','https://raw.githubusercontent.com/tomdoyo/open-command/main/src/target_inference.py',200000),
 ('targets_2025_prefix.gz','https://huggingface.co/datasets/tomdoyo/open-command/resolve/main/2025/targets.csv.gz',262144),
 ('pbp_2025_prefix.gz','https://huggingface.co/datasets/tomdoyo/open-command/resolve/main/2025/pbp_info.csv.gz',262144)]:
 path=OUT/'sources'/name;path.parent.mkdir(exist_ok=True)
 if not path.exists():
  req=urllib.request.Request(url,headers={'User-Agent':'STC220-bounded-data-audit/1.0','Range':f'bytes=0-{limit-1}'})
  with urllib.request.urlopen(req,context=ctx,timeout=40) as r:
   body=r.read(limit);path.write_bytes(body)
 ledger.append(dict(file=name,url=url,bytes=path.stat().st_size,sha256=sha(path),partial=name.endswith('.gz'),season=2025 if '2025' in name else None))
 if name.endswith('.gz'):
  dec=zlib.decompressobj(16+zlib.MAX_WBITS).decompress(path.read_bytes()).decode();lines=dec.splitlines();text='\n'.join(lines[:-1])+'\n';q=pd.read_csv(io.StringIO(text));assert not set(q.game_pk)&auth()[1]
  save('results/'+name.replace('_prefix.gz','_pilot.csv'),q);print(name,q.shape,list(q.columns),flush=True)
dump('logs/new_downloads.json',ledger)
print('Bounded public 2025 pilot only; no 2026 command dataset or protected game downloaded')
