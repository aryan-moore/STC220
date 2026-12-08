from pathlib import Path
import hashlib,json,zipfile
OUT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    v=json.loads((OUT/'results/verification.json').read_text());assert v['passed']
    r=json.loads((OUT/'results/visual_review.json').read_text())
    assert r['poster_sha256']==sha(OUT/'am3125_maloof_revision.pdf')
    assert r['full_page_and_all_columns_inspected'] and r['all_report_pages_inspected']
    assert all(sha(OUT/n)==h for n,h in r['reports'].items())
    manifest={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts and p.name!='delivery_manifest.json'}
    (OUT/'results/delivery_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    target=OUT.parent/'abs_maloof_revision_package.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts:z.write(p,str(Path(OUT.name)/p.relative_to(OUT)))
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for n,h in manifest.items():assert hashlib.sha256(z.read(OUT.name+'/'+n)).hexdigest()==h
    print('Verified',len(manifest),'content hashes; package',target.stat().st_size,'bytes.')
if __name__=='__main__':main()
