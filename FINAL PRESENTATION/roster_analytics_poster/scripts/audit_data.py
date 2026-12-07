"""Read-only audit of original workbook and frozen connected-source snapshots.

Run with system Python (pandas and openpyxl). No model fitting or database reads.
"""
from pathlib import Path
import hashlib
import json
import re
import pandas as pd

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
S = OUT / 'sources'
R = OUT / 'results'
R.mkdir(exist_ok=True)

def read(name):
    return json.loads((S / f'{name}.json').read_text())['values']

def money(x):
    return int(str(x).replace('$', '').replace(',', ''))

def cell(row, i):
    return row[i] if len(row) > i else None

def number(x):
    return float(x) if x not in (None, '') else None

def table(rows, header, start, end=None):
    cols = rows[header]
    return [dict(zip(cols, row + [None] * (len(cols)-len(row)))) for row in rows[start:end]]

def dump(name, value):
    (R / name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

inputs = [ROOT/'Data/FictionalSEC2026.xlsx', *sorted((ROOT/'Research/player_value').glob('*.py')),
          *sorted((ROOT/'Research/player_value').glob('*.xlsx')), *sorted((ROOT/'Assignments').rglob('*.pdf')),
          *sorted((ROOT/'FINAL PRESENTATION/poster').glob('*')),
          *sorted((ROOT/'FINAL PRESENTATION/final_robustness_audit').glob('poster_revised*')),
          *sorted(S.glob('*'))]
snapshot = {str(p.relative_to(ROOT)):digest(p) for p in inputs if p.is_file()}
manifest = R/'input_hashes.json'
if manifest.exists():
    before=json.loads(manifest.read_text())
    assert all(snapshot.get(k)==v for k,v in before.items()), 'Original source changed. Review explicitly before regenerating.'
    dump('input_hashes.json',snapshot)
else:
    dump('input_hashes.json',snapshot)

board_rows = [[None,None]+r for r in read('big_board_unformatted')]
board=[]
for rownum,row in enumerate(board_rows[4:],5):
    if not cell(row,3): continue
    board.append({'row':rownum,'rank':number(cell(row,2)), 'player':row[3], 'position':cell(row,4),
                  'school':cell(row,5),'metric':cell(row,7),'score':number(cell(row,8)),
                  'nil':money(cell(row,9)), 'sample':cell(row,10),'status':cell(row,11),
                  'drafted_by':cell(row,18)})
assert len({r['player'] for r in board})==len(board)
bd={r['player']:r for r in board}

pre=table(read('pre_draft_roster'),3,4)
post=table(read('post_draft_roster'),4,5)
assert len(pre)==18 and len(post)==34
pre_names={r['Player'] for r in pre}
post_names={r['Player'] for r in post}
assert len(pre_names)==18 and len(post_names)==34 and pre_names <= post_names
assert sum(money(r['NIL cost']) for r in pre)==420000
assert sum(money(r['NIL cost']) for r in post)==2975000

teams={}
depth_tables={}
for name,file in [('Texas A&M','depth_texas_am'),('Florida','depth_florida'),('LSU','depth_lsu'),
                  ('Mississippi State','depth_mississippi_state'),('Tennessee','depth_tennessee'),('Vanderbilt','depth_vanderbilt')]:
    rows=read(file)
    header=next(i for i,row in enumerate(rows) if row and row[0]=='Player')
    roster=table(rows,header,header+1,header+35)
    assert len(roster)==34 and len({r['Player'] for r in roster})==34
    reported=next(money(row[12]) for row in rows if row and str(row[0]).startswith('NIL total'))
    payroll=sum(money(r['NIL']) for r in roster)
    assert payroll==reported and payroll<=3000000
    teams[name]={'players':34,'payroll':payroll,'remaining':3000000-payroll,'roster':roster}
    depth_tables[name]=rows

official=teams['Texas A&M']['roster']
assert {r['Player'] for r in official}==post_names
for row in official:
    assert money(row['NIL'])==money(next(p['NIL cost'] for p in post if p['Player']==row['Player']))
    row['acquisition']='Retained' if row['Player'] in pre_names else 'Drafted'
    row['nil']=money(row['NIL'])
    row['pitcher']=row['May play']=='P'

drafted=[]
for p in post:
    if p['Player'] in pre_names: continue
    b=bd[p['Player']]
    assert b['drafted_by']=='TEXAS A&M' and b['nil']==money(p['NIL cost'])
    assert b['score']==number(p['Score'])
    drafted.append(b)
assert len(drafted)==16
drafted_pitch=[r for r in drafted if r['metric']=='Mix']
drafted_hit=[r for r in drafted if r['metric']=='Bat']
assert len(drafted_pitch)==7 and len(drafted_hit)==9
assert sum(r['nil'] for r in drafted_pitch)==900000
assert sum(r['nil'] for r in drafted_hit)==1655000
qualified_pitch=[r for r in board if r['metric']=='Mix' and r['sample']=='Qualified']
qualified_hit=[r for r in board if r['metric']=='Bat' and r['sample']=='Qualified']
topfour=sorted(qualified_pitch,key=lambda r:-r['score'])[:4]
assert [r['player'] for r in topfour]==['Hagen Smith','Kade Anderson','Gage Jump','Zach Root']
assert sum(r['drafted_by']=='TEXAS A&M' for r in topfour)==3
assert sum(r['nil'] for r in topfour if r['drafted_by']=='TEXAS A&M')==730000

# Use only direct typed log entries, never the board's reconstructed projected rounds.
rounds=read('draft_rounds')
direct=[{'order':int(r[13]),'player':r[9],'team':r[10],'position':r[11],'nil':money(r[12]),'source_row':i}
        for i,r in enumerate(rounds[4:],5) if cell(r,9) and cell(r,13) not in (None,'')]
tamu_log=[r for r in sorted(direct,key=lambda r:r['order']) if r['team']=='TEXAS A&M']
assert [r['player'] for r in tamu_log[:4]]==['Kade Anderson','Gage Jump','Andrew Fischer','Zach Root']
assert sum(r['position']=='SP' for r in tamu_log[:4])==3

needs=read('team_needs')
def needrow(label): return next(row for row in needs if row and row[0]==label)
colnames=needs[1][1:7]
alias={'Miss St.':'Mississippi State','TEXAS A&M':'Texas A&M','Vandy':'Vanderbilt'}
budget=[]
for i,label in enumerate(colnames,1):
    name=alias.get(label,label)
    retained=money(needrow('Pre-draft NIL')[i])
    draft=money(needrow('Draft NIL spent')[i])
    remaining=money(needrow('Budget remaining')[i])
    assert retained+draft+remaining==3000000
    assert retained+draft==teams[name]['payroll']
    budget.append({'team':name,'retained':retained,'drafted':draft,'remaining':remaining,'total':retained+draft})

# Official position assignments supersede the older provisional post-roster slots.
tr=depth_tables['Texas A&M']
lineup=[]
official_by_name={r['Player']:r for r in official}
for row in tr[6:15]:
    position,starter=row[:2]
    assert position in official_by_name[starter]['May play'].split(', ')
    lineup.append({'position':position,'starter':starter,'order':int(row[5]),
                   'backup1':cell(row,2),'backup2':cell(row,3),'backup3':cell(row,4),
                   'lhp_starter':cell(row,6),'lhp_order':cell(row,7),
                   'acquisition':'Retained' if starter in pre_names else 'Drafted'})
assert set(r['order'] for r in lineup)==set(range(1,10))
assert len({r['starter'] for r in lineup})==9
lhp=[]
for row in lineup:
    name=row['lhp_starter'] or row['starter']
    order=int(row['lhp_order'] or row['order'])
    assert row['position'] in official_by_name[name]['May play'].split(', ')
    lhp.append((name,order))
assert len({n for n,o in lhp})==9 and {o for n,o in lhp}==set(range(1,10))
pitch_roles=[{'role':r[0],'player':r[1]} for r in tr[18:25] if cell(r,0)]
relief_roles=[{'role':r[2],'player':cell(r,3)} for r in tr[18:30] if cell(r,2)]
missing_roles=[r['role'] for r in relief_roles if not r['player']]

# Reproduce historical all-game records, not conference-only wins.
source=ROOT/'Data/FictionalSEC2026.xlsx'
roster2026=pd.read_excel(source,sheet_name='All2026')
pitching=pd.read_excel(source,sheet_name='Pitching')
pitching=pitching[pitching.Season==2026]
rec=pitching.groupby('Team')[['W','L','GS']].sum().astype(int)
nil=roster2026.groupby('Team').NIL.sum().astype(int)
historical=[]
short={'Texas A&M University':'Texas A&M','Louisiana State University':'LSU','Mississippi State University':'Mississippi State'}
for name,row in rec.iterrows():
    assert row.GS==row.W+row.L
    historical.append({'team':short.get(name,name.replace('University of ','').replace(' University','')),
                       'source_team':name,'wins':int(row.W),'losses':int(row.L),'games':int(row.GS),
                       'win_pct':100*row.W/row.GS,'nil':int(nil[name]),
                       'roster_players':int(roster2026.Team.eq(name).sum())})
assert len(historical)==16 and len(roster2026)==576
tamu=next(r for r in historical if r['team']=='Texas A&M')
assert tamu['nil']==775000 and tamu['wins']==41 and tamu['losses']==16

summary={'scope':'Semi-fictional SEC course exercise, frozen connected snapshots retrieved December 6, 2026',
 'historical_teams':16,'historical_roster_players':576,'board_rows':len(board),
 'qualified_pitcher_board':len(qualified_pitch),'qualified_hitter_board':len(qualified_hit),
 'board_sample_rule':'PA >= 80 / IP >= 15; official sample if model sample unavailable; use saved Qualified flag',
 'pre_players':18,'post_players':34,'retained_nil':420000,'drafted_nil':2555000,'total_nil':2975000,
 'remaining_nil':25000,'cap':3000000,'cap_used_pct':100*2975000/3000000,
 'drafted_pitchers':7,'drafted_hitters':9,'drafted_pitcher_nil':900000,'drafted_hitter_nil':1655000,
 'top4_pitchers_acquired':3,'top4_pitchers_nil':730000,
 'top3_rotation':['Kade Anderson','Gage Jump','Zach Root'],
 'lineup_drafted_starters':sum(r['acquisition']=='Drafted' for r in lineup),
 'missing_official_roles':missing_roles,
 'final_simulation_results_available':False,
 'known_source_conflicts':[
  'Earlier provisional post-roster slots differ from official depth chart. Use official assignments.',
  'Team Needs is a draft working sheet; do not treat its open slots as final official depth.',
  'Round by Round contains reconstructed positions and empty rounds 17-20. Use direct J:N log only.',
  'Historical team totals are all games. SEC-only cost-per-win claim cannot be verified here.',
  'Later Bat/Mix board scores differ from early 0-100 quality heuristics and cannot be compared numerically.',
  'Hunter Ensley is unscored on the current board. Retain in roster and payroll; omit from score scatter.',
  'Model fitting code and raw validation pairs for submitted Bat/Mix claims are unavailable. Do not report validation R-squared, p-values or projected wins.']}
dump('summary.json',summary)
for name,data in [('board',board),('historical_teams',historical),('final_roster',official),('drafted_players',drafted),
                  ('budgets',budget),('lineup',lineup),('pitching_roles',pitch_roles),('relief_roles',relief_roles),
                  ('direct_draft_log',direct),('top_four_pitchers',topfour)]:
    dump(name+'.json',data)
    pd.DataFrame(data).to_csv(R/(name+'.csv'),index=False)
dump('verification.json',{'source_hashes_unchanged':True,'original_files_hashed':len(snapshot),
 'all_six_official_rosters_verified':True,'all_six_payroll_sums_verified':True,
 'tamu_roster_and_costs_crosschecked':True,'rh_and_lh_lineup_unique_orders_eligible':True,
 'direct_first_four_draft_entries_checked':True,'no_database_opened':True,'no_models_fit':True,
 'protected_abs_games_accessed':False,'missing_official_role':missing_roles})
print(json.dumps(summary,indent=2))
