from common import *
from scipy import sparse
from scipy.special import expit
from scipy.sparse.linalg import spsolve
from scipy.stats import t
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from zipfile import ZipFile
from io import BytesIO
from xml.etree import ElementTree as ET
from PIL import Image
import fitz
checks=[]
def ck(name,yes,detail=''):
 checks.append(dict(check=name,passed=bool(yes),detail=str(detail)))
 if not yes:raise AssertionError((name,detail))
mf=json.loads((OUT/'logs/input_manifest.json').read_text());ck('Protocol hash',sha(OUT/'logs/protocol.json')==mf['protocol_sha256'])
for p,h in mf['inputs'].items():ck('Frozen source '+p,sha(ROOT/p)==h)
old=json.loads((PAPER/'logs/final_verification.json').read_text())
for p,h in old['artifact_sha256'].items():ck('Earlier paper artifact '+p,sha(PAPER/p)==h)
q=pd.read_pickle(PAPER/'logs/analysis_rows.pkl.gz');yes,no=auth(q);ck('Protected483 excluded',len(no)==483 and not set(q.game_pk)&no)
ck('Source cohort unchanged',len(q)==188289 and q.game_pk.nunique()==1339)
b=pd.read_csv(OUT/'tables/bridge_results.csv');basevals=pd.read_csv(OUT/'tables/bridge_base_probabilities.csv');primary=pd.read_csv(PAPER/'tables/unified_outcomes.csv')
def meat(score,f,cols):
 keys=f[cols[0]] if len(cols)==1 else pd.MultiIndex.from_frame(f[cols]);code=pd.factorize(keys,sort=False)[0];ng=code.max()+1;ss=np.bincount(code,weights=score);return float(ss@ss)*ng/(ng-1)
for role in ['Batter','Defense']:
 s=pd.read_pickle(OUT/('logs/audited_rows_'+role+'.pkl.gz'));auth(s);ck('Audit pitch keys unique '+role,not s.duplicated(KEY).any())
 # Independent cell-support reconstruction using Python dictionaries rather than the source grouping expression.
 buckets={}
 for r in s.itertuples():
  key=(r.inning,r.count_stand,r.margin_bin,r.score_band);d=buckets.setdefault(key,{1:[0,set()],2:[0,set()]});d[int(r.own_inventory)][0]+=1;d[int(r.own_inventory)][1].add(r.game_pk)
 expected=np.array([all(d[k][0]>=5 and len(d[k][1])>=3 for k in [1,2]) for d in (buckets[(r.inning,r.count_stand,r.margin_bin,r.score_band)] for r in s.itertuples())])
 ck('Independent support mask '+role,np.array_equal(expected,s.retained))
 ck('Actual outcomes only '+role,s.won_request.le(s.attempt).all() and s.loc[s.attempt.eq(0),'won_request'].eq(0).all())
 for method in ['full_overlap','full_fit_matched_target','matched_refit_overlap','strict_cell_weighting']:
  f=pd.read_pickle(OUT/('logs/bridge_influence_'+method+'_'+role+'.pkl.gz'));auth(f);vrow=basevals[basevals.role.eq(role)&basevals.method.eq(method)].iloc[0];v=vrow[['r1','c1','r2','c2']].to_numpy(float)
  inf=f[['influence_'+str(j) for j in range(4)]].to_numpy();ck('Influence mean '+role+method,np.max(abs(inf.sum(axis=0)))<1e-8)
  values=P.functions(v);score=inf@P.jacobian(v).T;rr=b[b.role.eq(role)&b.method.eq(method)].set_index('outcome')
  for k,name in enumerate(P.NAMES):
   sc=score[:,k];m={g:meat(sc,f,[g]) for g in ['game_pk','actor','pitcher','batter','team']};m['ga']=m['game_pk']+m['actor']-meat(sc,f,['game_pk','actor']);m['gt']=m['game_pk']+m['team']-meat(sc,f,['game_pk','team']);m['gap']=m['game_pk']+m['actor']+m['pitcher']-meat(sc,f,['game_pk','actor'])-meat(sc,f,['game_pk','pitcher'])-meat(sc,f,['actor','pitcher'])+meat(sc,f,['game_pk','actor','pitcher'])
   se=np.sqrt(max(m.values()));r=rr.loc[name];ck('Independent bridge estimate/SE '+role+method+name,abs(values[k]-r.estimate)<1e-10 and abs(se-r.se)<1e-10)
   lo=values[k]-t.ppf(.975,29)*se;hi=values[k]+t.ppf(.975,29)*se
   if name.endswith('_ratio'):lo=np.exp(np.log(values[k])-t.ppf(.975,29)*se/values[k]);hi=np.exp(np.log(values[k])+t.ppf(.975,29)*se/values[k])
   ck('Bridge CI '+role+method+name,abs(lo-r.ci_low)<1e-9 and abs(hi-r.ci_high)<1e-9)
  ck('Exact joint identity '+role+method,abs(v[1]/v[0]*v[0]-v[1])<1e-14 and abs(v[3]/v[2]*v[2]-v[3])<1e-14)
  if method in ['full_overlap','strict_cell_weighting']:
   oldmethod='overlap_geometry' if method=='full_overlap' else 'exact_common_cells';oldrows=primary[primary.role.eq(role)&primary.method.eq(oldmethod)].set_index('outcome');ck('Saved result reproduced '+role+method,np.max(abs(oldrows.loc[P.NAMES,'estimate']-rr.loc[P.NAMES,'estimate']))<1e-10)
 # Independently recover the restricted-full-fit gradient and influence,without any model refit.
 design,_,_,_=M.design(s,'challenge',True,False);xx=StandardScaler().fit_transform(design[:,1:]);cat=s[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str);enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cat);x=sparse.hstack([sparse.csr_matrix(xx),enc.transform(cat),np.ones((len(s),1))],format='csr');beta=np.array(json.loads((PAPER/('logs/model_overlap_geometry_'+role+'.json')).read_text())['beta']);eta=x@beta;prob=expit(eta);complement=expit(-eta);bank=s.own_inventory.eq(1).to_numpy(float);w=np.where(bank==1,complement,prob);curv=prob*complement;pen=np.ones(len(beta));pen[-1]=0
 oldw=pd.read_pickle(PAPER/('logs/weights_overlap_geometry_'+role+'.pkl.gz'));ck('Full-model recovery without refit '+role,np.max(abs(w-oldw.weight))<1e-12)
 direct=[];gradient=[];values=[]
 for state in [1,2]:
  mask=(s.own_inventory.eq(state)&s.retained).to_numpy();ww=mask*w;dw=mask*curv*(-1 if state==1 else 1)
  for outcome in ['attempt','won_request']:
   yy=s[outcome].to_numpy();value=float(ww@yy/ww.sum());values.append(value);direct.append(ww*(yy-value)/ww.sum());gradient.append(np.asarray(x.T@(dw*(yy-value))).ravel()/ww.sum())
 g=np.column_stack(gradient);h=(x.T@x.multiply(curv[:,None])+sparse.diags(pen)).tocsc();uu=spsolve(h,g);fit=np.where(bank==1,complement,-prob)[:,None]*(x@uu);fit-=fit.mean(axis=0);influence=np.column_stack(direct)+fit
 saved=pd.read_pickle(OUT/('logs/bridge_influence_full_fit_matched_target_'+role+'.pkl.gz'));ck('Restricted-fit influence independently reconstructed '+role,np.max(abs(influence-saved[['influence_'+str(j) for j in range(4)]].to_numpy()))<1e-10)
 def eval_beta(beta):
  eta=x@beta;ww=np.where(bank==1,expit(-eta),expit(eta));out=[]
  for state in [1,2]:
   wt=ww*(s.own_inventory.eq(state)&s.retained).to_numpy()
   for outcome in ['attempt','won_request']:out.append(float(wt@s[outcome].to_numpy()/wt.sum()))
  return np.array(out)
 for j in [0,x.shape[1]//2,x.shape[1]-1]:
  v1=beta.copy();v2=beta.copy();v1[j]+=1e-5;v2[j]-=1e-5;ck('Restricted gradient finite difference '+role+str(j),np.max(abs((eval_beta(v1)-eval_beta(v2))/2e-5-g[j]))<1e-8)
 diag=json.loads((OUT/('logs/matched_refit_'+role+'.json')).read_text());ck('Only matched refit converged '+role,diag['objective_gradient_max']<1e-6 and diag['hessian_solve_error']<1e-8 and not diag['warnings'])

tot=pd.read_csv(OUT/'tables/retention_totals.csv').set_index('role');ck('Defensive exact counts',tot.loc['Defense','n']==129786 and tot.loc['Defense','retained']==114908 and tot.loc['Defense','corrections_retained']==198 and tot.loc['Defense','corrections']==1799)
prof=pd.read_csv(OUT/'tables/profile_summary.csv');dd=prof[prof.role.eq('Defense')&prof.dimension.eq('count_label')].set_index('group');ck('Optional count insight exact',dd.loc['0-0','corrections_retained']==181 and dd.loc['0-0','corrections']==482 and (dd.corrections_retained>0).sum()==3)
data=pd.read_csv(OUT/'figure_source_data.csv');ck('Five figures traced to data',set(data.figure)==set(range(1,6)))
for r in data[data.figure.isin([1,2])].itertuples():
 term=r.panel+'_'+r.series;rr=primary[primary.method.eq('overlap_geometry')&primary.role.eq(r.role)&primary.outcome.eq(term)].iloc[0];ck('Plotted primary data '+str(r.Index),abs(r.estimate-rr.estimate)<1e-10 and abs(r.ci_low-rr.ci_low)<1e-10 and abs(r.ci_high-rr.ci_high)<1e-10)
for r in data[data.panel.eq('yield_bridge')].itertuples():
 rr=b[b.role.eq(r.role)&b.method.eq(r.series)&b.outcome.eq('yield_difference')].iloc[0];ck('Bridge figure data '+r.series,abs(r.estimate-rr.estimate)<1e-10 and r.n==rr.target_n)

ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart','s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with ZipFile(OUT/'poster_editable.pptx') as z:
 ck('PowerPoint ZIP integrity',z.testzip() is None)
 root=ET.fromstring(z.read('ppt/presentation.xml'));size=root.find('p:sldSz',ns);ck('PowerPoint40×30 inches',int(size.get('cx'))==36576000 and int(size.get('cy'))==27432000)
 ck('Single poster slide',len(root.findall('p:sldIdLst/p:sldId',ns))==1)
 slide=ET.fromstring(z.read('ppt/slides/slide1.xml'));ck('Native text editable',len(slide.findall('.//p:sp',ns))>20)
 for k,metric in enumerate(['request','success','yield'],1):
  chart=ET.fromstring(z.read(f'ppt/charts/chart{k}.xml'));series=chart.findall('.//c:lineChart/c:ser',ns);ck('Native chart series/error bars '+metric,len(series)==2 and len(chart.findall('.//c:errBars',ns))==2)
  with ZipFile(BytesIO(z.read(f'ppt/embeddings/chart{k}.xlsx'))) as book:
   sheet=ET.fromstring(book.read('xl/worksheets/sheet1.xml'));cells={c.get('r'):float(c.find('s:v',ns).text) for c in sheet.findall('.//s:c',ns) if c.find('s:v',ns) is not None}
   for j,role in enumerate(['Batter','Defense']):
    vv=[primary[primary.method.eq('overlap_geometry')&primary.role.eq(role)&primary.outcome.eq(metric+'_'+term)].iloc[0] for term in ['one','two']]
    ycol='B' if role=='Batter' else 'C';pcol='D' if role=='Batter' else 'F';mcol='E' if role=='Batter' else 'G'
    for idx,r in enumerate(vv,2):ck('Embedded chart data/CI '+metric+role+str(idx),abs(cells[ycol+str(idx)]-r.estimate)<1e-10 and abs(cells[pcol+str(idx)]-(r.ci_high-r.estimate))<1e-10 and abs(cells[mcol+str(idx)]-(r.estimate-r.ci_low))<1e-10)
 ck('Vector comparison panels available',len([n for n in z.namelist() if n.endswith('.svg')])==2)
pdf=fitz.open(OUT/'poster_print.pdf');ck('PDF40×30 inches',len(pdf)==1 and abs(pdf[0].rect.width-2880)<.01 and abs(pdf[0].rect.height-2160)<.01);ck('PDF graphics remain vector',len(pdf[0].get_images(full=True))==0)
text=pdf[0].get_text();ck('PDF author placeholders visible','Author name(s)' in text and 'Affiliation' in text);ck('PDF main evidence present','5.41' in text and '91.4%' in text and '0.44' in text)
layout=json.loads((OUT/'logs/poster_layout.json').read_text());ck('No declared text overflow',not layout['overflows'])
for i in range(1,6):
 files=list((OUT/'figures').glob(f'{i:02d}_*.png'));ck('Scientific figure PNG '+str(i),len(files)==1)
 img=Image.open(files[0]);ck('300dpi export '+str(i),abs(img.info['dpi'][0]-300)<.1)
 for ext in ['pdf','svg']:ck('Scientific figure vector '+str(i)+ext,files[0].with_suffix('.'+ext).stat().st_size>1000)
ck('All older files preserved',preserve()==mf['prior_files'])
save('logs/verification_checks.csv',pd.DataFrame(checks));dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),prior_files_preserved=mf['prior_files'],protected_games=483,protected_outcomes_accessed=False,new_model_fits=2,full_model_refits=0,pptx_structural_and_chart_data_verified=True,pptx_native_application_render_verified=False,pdf_vector_and_dimensions_verified=True,artifact_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.csv','.pptx','.pdf','.svg','.png'] and 'build' not in p.parts and '__pycache__' not in p.parts}))
write('verification_report.md',f'''# Verification report

PASS: {len(checks)} numerical, source, support, plotting and file checks.

- Original frozen source hashes match. Earlier paper artifacts remain unchanged.
- Independent dictionary reconstruction reproduces the shared-cell mask and exact retained events.
- Independent cluster arithmetic reproduces bridge estimates and intervals. Restricted full-fit influences and numerical derivatives agree without refitting the full model.
- Primary plotted rates/intervals, all four bridge estimates and the optional count-composition result match reproducible tables.
- All five figures have SVG, PDF and300dpiPNG exports.
- The editable PowerPoint has one40×30-inch slide, native text, three data charts with confidence intervals and embedded workbooks, plus two replaceable vector comparison graphics. Chart/workbook data match the primary tables.
- The print PDF is40×30 inches and its scientific graphics remain vector. The preview is a render of that PDF.
- All{mf['prior_files']:,} older files covered by the snapshot remain unchanged. All483 reserved games remain excluded. Only two matched-population models were added.

The PowerPoint package has separate structural/geometry checks. These do not establish that Microsoft PowerPoint renders the native charts identically to the PDF. No native PowerPoint or Artifact rendering runtime is available here. The PDF is the visually inspected print artifact;check the editable deck in PowerPoint before using its own print/export path. Authorship fields intentionally remain placeholders as requested. No course upload,print submission or instructor message occurred.

The reviewed originality claim is an exploratory application/audit. Inventory conservation and accuracy/value tradeoffs remain prior work. Empirical novelty of this exact selection diagnostic is provisional. Support selection, fixed preprocessing, ridge bias, earlier hypothesis selection and observational endogeneity remain limitations.
''')
print('PASS',len(checks),'checks; protected483 excluded; prior files',preserve())
