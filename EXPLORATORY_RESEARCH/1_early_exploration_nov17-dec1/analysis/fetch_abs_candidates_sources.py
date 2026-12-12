"""Obtain 2025 Triple-A sources and source-code metadata, never 2026 MLB data."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import ssl
import urllib.request
from urllib.parse import urlparse,parse_qs

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/abs_research_candidates/sources'


def validate(url,kind):
    host=urlparse(url).netloc
    assert host in ['baseballsavant.mlb.com','api.github.com','raw.githubusercontent.com','statsapi.mlb.com']
    if kind=='data':
        if host=='statsapi.mlb.com':
            parsed=urlparse(url);query=parse_qs(parsed.query)
            if parsed.path=='/api/v1/schedule':
                assert query.get('sportId')==['11'] and query.get('date',[''])[0].startswith('2025-')
                return
            match=re.fullmatch(r'/api/v1\.1/game/(\d+)/feed/live',parsed.path)
            assert match
            schedule=json.loads((OUT/'aaa2025_schedule_pilot.json').read_text())
            permitted={int(g['gamePk']) for day in schedule['dates'] if day['date'].startswith('2025-') for g in day['games']}
            assert int(match.group(1)) in permitted
            import csv
            with (ROOT/'results/exploratory_directions/game_split.csv').open() as stream:
                protected={int(r['game_pk']) for r in csv.DictReader(stream) if r['split']=='reserved_confirmation'}
            assert int(match.group(1)) not in protected
            return
        assert host=='baseballsavant.mlb.com'
        query=parse_qs(urlparse(url).query)
        years=query.get('year',[])+query.get('season[]',[])+query.get('season',[])
        assert years==['2025'] and query.get('level')==['aaa'],url
    else:
        path=urlparse(url).path
        assert path.endswith(('.js','.py','.md')) or (host=='api.github.com' and '/contents/' in path),url


def fetch(url,name,kind):
    validate(url,kind);OUT.mkdir(parents=True,exist_ok=True)
    record=dict(url=url,kind=kind,requested_season=2025 if kind=='data' else None,
        requested_level='aaa' if kind=='data' else None)
    path=OUT/name
    try:
        context=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
        request=urllib.request.Request(url,headers={'User-Agent':'STC220-research-audit/1.0'})
        with urllib.request.urlopen(request,timeout=45,context=context) as response:
            body=response.read();record.update(status=response.status,final_url=response.geturl(),bytes=len(body))
        path.write_bytes(body);record['sha256']=hashlib.sha256(body).hexdigest()
        print(name,record['status'],record['bytes'],flush=True)
    except Exception as error:
        record.update(status='blocked',error=str(error));print(name,type(error).__name__,str(error),flush=True)
    manifest=OUT/'download_manifest.json'
    records=json.loads(manifest.read_text()) if manifest.exists() else {}
    records[name]=record;manifest.write_text(json.dumps(records,indent=2)+'\n')
    return record


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--url');parser.add_argument('--name');parser.add_argument('--kind',choices=['data','metadata'],default='metadata');args=parser.parse_args()
    if args.url:
        assert args.name and '/' not in args.name
        fetch(args.url,args.name,args.kind)
    else:
        fetch('https://api.github.com/repos/yasumorishima/kaggle-datasets/contents/abs-challenges-dataset','github_repository_directory.json','metadata')
        for role in ['batter','catcher','pitcher']:
            fetch(f'https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&year=2025&gameType=regular&challengeType={role}&minChal=0&minOppChal=0&page=0&pageSize=5000',f'aaa2025_{role}.html','data')
