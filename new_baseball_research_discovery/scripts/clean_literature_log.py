from common import *
import re
for p in (OUT/'logs').glob('lit_*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,str):
  entries=[dict(title=m.group(1),url=m.group(2)) for m in re.finditer(r'^([^\n]+?) \((https?://[^\n)]+)\)',v,re.M)]
  dump(str(p.relative_to(OUT)),dict(raw_response_sha256=hashlib.sha256(v.encode()).hexdigest(),entries=entries,scope='Search/open provenance only. Article text and unrelated search hits are not evidence unless included in the canonical source catalog. Full source prose not redistributed.'))
p=OUT/'logs/thesis_fulltext_audit.json';j=json.loads(p.read_text());j['hits']=[dict(page=h['page'],category='Keyword/context check') for h in j['hits']];j['verified_scope']='PDF page30 context-indicator definition and PDF page35 Table6.1 explicitly include previous-PA walk and strikeout predictors of current swings. Exact overlap with generic idea72; do not claim novelty.';dump(str(p.relative_to(OUT)),j)
pdf=OUT/'sources/leonard2024.pdf'
if pdf.exists():pdf.replace(Path('/private/tmp/stc220-discovery-leonard2024.pdf'))
print('Kept URL/title logs and targeted source audit; omitted article text from deliverables')
