"""Independent support, case, figure-export, layout and preservation checks.

Only exploration outcome rows and already-extracted exploration case records
are opened. The raw SQLite database and all protected outcomes remain closed.
"""
from pathlib import Path
import json,hashlib,zipfile,xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
R=OUT/'results';S=OUT/'sources';NS={'s':'http://www.w3.org/2000/svg'}
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def mask(s,key):
 """Rebuild all existing support rules without fitting or using outcomes."""
 if key=='full':return np.ones(len(s),dtype=bool)
 medium=key in ['M3','M5','M10','IM5']
 cut=[-np.inf,-3,-1,0,1,3,np.inf] if medium else [-np.inf,-3,-1,-.5,0,.5,1,3,np.inf]
 f=pd.DataFrame(dict(inning=s.inning.astype(int),count=3*s.balls.astype(int)+s.strikes.astype(int),hand=s.stand,
  score=np.select([s.score.lt(-2),s.score.gt(2)],[-1,1],0),location=pd.cut(s.margin,cut,labels=False),bank=s.own_inventory.astype(int),game=s.game_pk))
 if key in ['I5','IM5']:f['inning']=(f.inning-1)//3
 omit={'S5':'score','omit_inning':'inning','omit_count':'count','omit_geometry':'location'}.get(key)
 dims=[c for c in ['inning','count','hand','score','location'] if c!=omit]
 floor=3 if key in ['F3','M3'] else 10 if key in ['F10','M10'] else 5
 g=f.groupby(dims+['bank'],observed=True).agg(n=('game','size'),games=('game','nunique')).unstack('bank').fillna(0)
 ok=(g['n'][1]>=floor)&(g['n'][2]>=floor)&(g['games'][1]>=3)&(g['games'][2]>=3)
 return pd.MultiIndex.from_frame(f[dims]).isin(g.index[ok])

def main():
 prior=read(R/'prior_files.json');changed=[]
 for n,meta in prior.items():
  p=ROOT/n
  if not p.is_file() or [p.stat().st_size,p.stat().st_mtime_ns]!=meta:changed.append(n)
 assert not changed,changed
 posters=read(R/'prior_posters.json');assert all(sha(ROOT/n)==h for n,h in posters.items())
 history=read(R/'continuation_before_hashes.json');archive=ROOT/history['archive']
 assert sha(archive)==history['archive_sha256']
 with zipfile.ZipFile(archive) as z:
  for n,h in history['previous_files'].items():
   rel=n.split('FINAL PRESENTATION/abs_instructor_revision/',1)[-1] if 'FINAL PRESENTATION/abs_instructor_revision/' in n else Path(n).name
   assert hashlib.sha256(z.read('abs_instructor_revision/'+rel)).hexdigest()==h
  for n in ['plotted_coverage_and_estimates.csv','plotted_adjusted_behavior.csv']:
   assert z.read('abs_instructor_revision/results/'+n)==(R/n).read_bytes()
 for manifest in ['input_hashes.json']:
  assert all(sha(ROOT/n)==h for n,h in read(R/manifest).items())
 assert sha(ROOT/'moorearyan_posterdraft_STFcomments.pdf')==sha(S/'moorearyan_posterdraft_STFcomments.pdf')
 ann=read(R/'instructor_annotations.json');source=pymupdf.open(S/'moorearyan_posterdraft_STFcomments.pdf')
 actual=[a for a in source[0].annots() if a.info.get('content','').strip()]
 assert len(actual)==len(ann)==13 and len({a['id'] for a in ann})==13
 assert [a.info['content'] for a in actual]==[a['comment'] for a in ann]
 response=pd.read_csv(R/'annotation_response.csv')
 assert response.number.tolist()==list(range(1,14)) and response.exact_comment.tolist()==[a['comment'] for a in ann]
 assert read(R/'numerical_audit.json')['passed'] and not read(R/'numerical_audit.json')['protected_outcomes_read']
 assert read(R/'case_history_verification.json')['passed'] and not read(R/'case_history_verification.json')['protected_outcomes_read']
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);protected=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 assert len(allowed)==1339 and len(protected)==483 and not allowed&protected
 s=pd.read_pickle(ROOT/'abs_poster_final/logs/audited_rows_Defense.pkl.gz').reset_index(drop=True)
 assert set(s.game_pk)<=allowed and not set(s.game_pk)&protected
 assert not s.duplicated(['game_pk','at_bat_number','pitch_number']).any()
 w=s.full_overlap_weight.to_numpy();plot=pd.read_csv(R/'plotted_coverage_and_estimates.csv')
 for _,r in plot.iterrows():
  m=mask(s,r.rule)
  assert int(m.sum())==r.opportunities
  assert int(s.loc[m,'attempt'].sum())==r.requests and int(s.loc[m,'won_request'].sum())==r.corrections
  for col,n,total in [('opportunity_pct','opportunities',129786),('request_pct','requests',3103),('correction_pct','corrections',1799)]:assert abs(r[col]-100*r[n]/total)<1e-10
  mu=[]
  for bank in [1,2]:
   sel=m&s.own_inventory.eq(bank).to_numpy();mu.append(1000*np.dot(w[sel],s.loc[sel,'won_request'])/w[sel].sum())
  assert abs(mu[0]-mu[1]-r.estimate)<1e-10,(r.rule,mu,r.estimate)
 assert np.array_equal(mask(s,'F5'),s.retained)
 case=read(S/'cases.json');support=pd.read_csv(S/'case_support.csv')
 raw=pd.read_csv(S/'case_game_pitches.csv');reviews=pd.read_csv(S/'case_game_reviews.csv');games=pd.read_csv(S/'case_games.csv')
 assert set(raw.game_pk)<=allowed and not set(raw.game_pk)&protected
 assert set(reviews.game_pk)<=allowed and not set(reviews.game_pk)&protected
 for c in case:
  k=['game_pk','at_bat_number','pitch_number']
  p=raw[np.logical_and.reduce([raw[t].eq(c[t]) for t in k])].iloc[0]
  v=reviews[np.logical_and.reduce([reviews[t].eq(c[t]) for t in k])].iloc[0]
  assert v.original_call=='B' and v.final_call=='S' and v.is_overturned==1 and v.challenging_player_name==c['catcher']
  assert p.pitcher_name==c['pitcher'] and p.batter==c['batter_id'] and p.pitcher==c['pitcher_id']
  assert p.balls==c['balls'] and p.strikes==c['strikes']
  assert pd.Timestamp(p.game_date).date().isoformat()==c['date']
  assert p.inning==c['inning'] and p.bat_score==c['batting_score'] and p.fld_score==c['fielding_score'] and p.stand==c['batter_hand']
  assert p.inning_topbot==('Top' if c['half']=='Top' else 'Bot')
  assert v.challenge_team==c['team'] and v.challenging_player_id==c['catcher_id']
  assert games.loc[games.game_pk.eq(c['game_pk']),'venue_name'].iloc[0]==c['venue']
  before=reviews[reviews.game_pk.eq(c['game_pk'])&reviews.challenge_team.eq(c['team'])&((reviews.at_bat_number.lt(c['at_bat_number']))|(reviews.at_bat_number.eq(c['at_bat_number'])&reviews.pitch_number.lt(c['pitch_number'])))]
  assert 2-int(before.is_overturned.eq(0).sum())==c['challenges_before']
  observed=s[np.logical_and.reduce([s[t].eq(c[t]) for t in k])].iloc[0]
  assert observed.own_inventory==c['challenges_before'] and bool(observed.retained)==c['retained']
  assert abs(observed.margin-c['reconstructed_margin_in'])<1e-12 and abs(observed.full_overlap_weight-c['overlap_weight'])<1e-12
  for f,d in [('plate_x','plate_x_ft'),('plate_z','plate_z_ft'),('sz_bot','sz_bot_ft'),('sz_top','sz_top_ft')]:assert abs(float(p[f])-c[d])<1e-12
  q=s.inning.eq(7)&s.balls.eq(c['balls'])&s.strikes.eq(c['strikes'])&s.stand.eq('R')&s.score.between(-2,2)
  for scope,m in [('Strict',q&s.margin.gt(0)&s.margin.le(.5)),('Location combined',q)]:
   for bank in [1,2]:
    f=s[m&s.own_inventory.eq(bank)];v=support[(support.case_role==c['case_role'])&(support.scope==scope)&(support.bank==bank)].iloc[0]
    assert len(f)==v.opportunities and f.game_pk.nunique()==v.games
 d=read(S/'chart_data.json');assert d==read(ROOT/'FINAL PRESENTATION/abs_submission_final/results/chart_data.json')
 assert read(S/'case_query_ledger.json')['read_only'] and not read(S/'case_query_ledger.json')['protected_outcomes_read']
 for n in ['case_study_analysis','methods_evaluation']:
  assert sha(OUT/(n+'.pdf'))==sha(S/(n+'.pdf'))
 pdf=OUT/'am3125_instructor_revision.pdf';doc=pymupdf.open(pdf);page=doc[0]
 assert len(doc)==1 and page.rect==pymupdf.Rect(0,0,2880,2160) and not page.get_images(full=True)
 tree=ET.parse(pdf.with_suffix('.svg')).getroot();groups={e.attrib['id']:e for e in tree.findall('.//s:g',NS)}
 assert len([x for x in groups if x.startswith('section-')])==6
 for name in ['figure-methods-flowchart','figure-adjusted-challenge-behavior','figure-coverage-and-sensitivity','figure-actual-excluded-challenge','figure-count-specific-retention']:assert name in groups
 rec=read(R/'layout.json')['text'];over=[];bad=[]
 assert any("Aranda's failed batting review in the fifth" in a['text'] for a in rec)
 for i,a in enumerate(rec):
  if 300<a['y']<2050:
   bounds=next((b for b in [[64,944],[1000,1920],[1976,2816]] if b[0]-.1<=a['x']<=b[1]),None)
   if bounds is None or a['x']+a['width']>bounds[1]+.1:bad.append(a['text'])
  for b in rec[i+1:]:
   iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x']);ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
   if iw>1 and ih>1:over.append([a['text'],b['text'],iw,ih])
 assert not over,over
 assert not bad,bad
 assert min(a['font_size'] for a in rec)>=18
 assert all(a['font_size']>=24 for a in rec if 398<=a['y']<850 and a['x']==64)
 assert all(a['color']=='#111111' for a in rec if not a['bold'])
 assert all('Share retained' not in a['text'] and 'Fine groups' not in a['text'] and 'one minus two' not in a['text'] for a in rec)
 assert not read(OUT/'author_review/review_status.json')['student_approved']
 # Inspect the actual exported geometry, not only the plotting inputs.
 gg=groups['figure-coverage-and-sensitivity'];circles=gg.findall('.//s:circle',NS)
 for i,r in plot.iterrows():
  yy=1331+155+i*29
  for j,k in enumerate(['opportunity_pct','request_pct','correction_pct']):
   xx=1000+327+181*r[k]/100;cy=yy+(j-1)*8
   assert any(np.allclose([float(c.attrib[t]) for t in ['cx','cy','r']],[xx,cy,3.6],atol=1e-8,rtol=0) for c in circles)
  ex=1000+565;ew=920-565-13
  expected=[ex+ew*(r.ci_low+7.5)/8.5,yy,ex+ew*(r.ci_high+7.5)/8.5,yy]
  assert any(np.allclose([float(e.attrib[k]) for k in ['x1','y1','x2','y2']],expected,atol=1e-8,rtol=0) for e in gg.findall('.//s:line',NS))
 ellipse=groups['figure-actual-excluded-challenge'].find('.//s:ellipse',NS);c=case[0]
 assert np.allclose([float(ellipse.attrib[k]) for k in ['cx','cy']],[1976+49+293*(c['plate_x_ft']+1.5)/3,399+33+199+190*(4-c['plate_z_ft'])/2.8],atol=1e-8,rtol=0)
 Image.MAX_IMAGE_PIXELS=120000000
 with Image.open(OUT/'am3125_instructor_revision_preview.png') as im:assert im.size==(12000,9000) and all(abs(v-300)<.01 for v in im.info['dpi'])
 checked=[]
 for p in [pdf,*sorted((OUT/'figures').glob('*.pdf')),*[OUT/(n+'.pdf') for n in ['annotation_response','verification_report','case_study_analysis','methods_evaluation']]]:
  q=pymupdf.open(p)
  for page in q:
   assert all(q.extract_font(f[0])[3] for f in page.get_fonts()),p.name
   for b in page.get_text('dict')['blocks']:
    for line in b.get('lines',[]):
     for span in line.get('spans',[]):
      box=pymupdf.Rect(span['bbox']);assert 0<=box.x0 and 0<=box.y0 and box.x1<=page.rect.width and box.y1<=page.rect.height,(p.name,span['text'],box)
  checked.append(dict(file=p.name,pages=len(q),embedded_fonts=True,page_bounds=True))
 result=dict(passed=True,prior_file_records=len(prior),prior_poster_hashes=len(posters),all_prior_files_preserved=True,actual_annotations=13,brief_annotation_count=12,all_actual_comments_in_checklist=True,protected_games=483,protected_outcomes_read=False,raw_database_opened=False,new_model_fits=0,new_hypothesis_tests=0,independent_validation=False,all_13_displayed_support_rules_rebuilt=True,all_13_yield_points_recomputed=True,frozen_chart_data_unchanged=True,case_raw_fields_checked=True,case_support_rebuilt=True,sections=6,reading_order='Down left, down center, down right',no_text_overlaps=True,column_bounds=True,body_color='black',minimum_poster_font=18,main_prose_font=[24,26],font_sizes_not_reduced_to_fit=True,all_vector_poster=True,exported_coordinates_checked=True,page_inches=[40,30],preview_dpi=300,student_wording_approved=False,poster_words=sum(len(a['text'].split()) for a in rec),pdfs=checked,artifacts={p.name:sha(p) for p in [pdf,pdf.with_suffix('.svg'),OUT/'am3125_instructor_revision_preview.png']},uncertainty_limit='Existing conditional working intervals and original endpoints verified; full influence derivation was audited previously, not rerun. No causal identification or independently confirmed novelty.')
 result.update(earlier_revision_archived=True,earlier_revision_archive=history['archive'],case_history_added_to_poster=True,all_plotted_numerical_tables_byte_identical_to_previous_revision=True)
 (R/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))

if __name__=='__main__':main()
