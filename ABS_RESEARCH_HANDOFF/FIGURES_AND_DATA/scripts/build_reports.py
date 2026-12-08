"""Two conventional research reports, with hard 3-page and 5-page limits."""
from pathlib import Path
import html,json
import pandas as pd
import pymupdf
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT=Path(__file__).resolve().parents[2];D=OUT/'FIGURES_AND_DATA/data';B=OUT/'FIGURES_AND_DATA/ADDITIONAL_SUPPORTING_MATERIAL/verification/report_previews'
B.mkdir(parents=True,exist_ok=True)
for n,f in [('TNR','Times New Roman.ttf'),('TNR-Bold','Times New Roman Bold.ttf'),('TNR-Italic','Times New Roman Italic.ttf')]:pdfmetrics.registerFont(TTFont(n,'/System/Library/Fonts/Supplemental/'+f))
ST={
 'title':ParagraphStyle('title',fontName='TNR-Bold',fontSize=18,leading=21,spaceAfter=12,textColor=HexColor('#111111')),
 'heading':ParagraphStyle('heading',fontName='TNR-Bold',fontSize=14,leading=17,spaceBefore=10,spaceAfter=7,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='TNR',fontSize=12,leading=14,spaceAfter=7,textColor=HexColor('#111111')),
 'small':ParagraphStyle('small',fontName='TNR',fontSize=10.4,leading=12.2,spaceAfter=5,textColor=HexColor('#111111')),
 'table':ParagraphStyle('table',fontName='TNR',fontSize=10.6,leading=12.5,spaceAfter=0,textColor=HexColor('#111111')),
}
def P(s,k='body'):return Paragraph(html.escape(str(s)),ST[k])
def tbl(headers,rows,widths):
 t=Table([[P(x,'table') for x in headers]]+[[P(x,'table') for x in r] for r in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'TNR'),('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),HexColor('#ECEEEF')),('LINEBELOW',(0,0),(-1,0),.6,HexColor('#444444')),('LINEBELOW',(0,1),(-1,-1),.3,HexColor('#D9D9D9')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
 return t
def footer(c,doc):
 c.saveState();c.setFont('TNR',9);c.drawString(72,39,'STC 220 research handoff');c.drawRightString(540,39,str(doc.page));c.restoreState()
def write(name,pages,limit):
 story=[];plain=[];wordcounts=[]
 for i,blocks in enumerate(pages):
  if i:story.append(PageBreak())
  words=0
  for kind,content in blocks:
   if kind=='table':
    head,rows,widths=content;story.append(tbl(head,rows,widths));story.append(Spacer(1,7));plain.append('\n'.join('\t'.join(map(str,r)) for r in [head]+rows));words+=sum(len(str(x).split()) for r in [head]+rows for x in r)
   elif kind=='refs':
    for number,label,url in content:
     body=f'[{number}] {html.escape(label)} <link href="{html.escape(url,quote=True)}" color="#16415F">Source</link>.'
     story.append(Paragraph(body,ST['small']));plain.append(f'[{number}] {label} {url}');words+=len(label.split())
   else:story.append(P(content,kind));plain.append(content);words+=len(content.split())
  wordcounts.append(words);plain.append('\n[Page break]\n')
 def factory(*a,**kw):kw.update(initialFontName='TNR',initialFontSize=12,invariant=1);return canvas.Canvas(*a,**kw)
 SimpleDocTemplate(str(OUT/(name+'.pdf')),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=62,bottomMargin=60,title=name.replace('_',' '),author='STC 220 research files').build(story,onFirstPage=footer,onLaterPages=footer,canvasmaker=factory)
 (OUT/(name+'.txt')).write_text('\n\n'.join(plain).replace('\n\n[Page break]\n\n','\n\n--- PAGE BREAK ---\n\n')+'\n')
 doc=pymupdf.open(OUT/(name+'.pdf'));assert len(doc)<=limit,(name,len(doc),wordcounts)
 for i,p in enumerate(doc):p.get_pixmap(dpi=125).save(B/f'{name}_page_{i+1}.png')
 return dict(file=name+'.pdf',pages=len(doc),maximum_pages=limit,body_font_points=12,page_word_counts=wordcounts)

REFS=[
 (1,'Lee, Han, Lee and Ko (2026). When the Strike Zone Becomes Algorithmic, sections 6.2-6.3 and Figure 9. Preprint.','https://arxiv.org/html/2609.25525v1#S6'),
 (2,'Pipping-Gamón, Sissman, Dodson and Wyner (2026). Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System, section 5.2 and Appendix A.4. Preprint.','https://arxiv.org/html/2610.39452v1'),
 (3,'MLB. ABS Metrics Documentation and the ABS leaderboard methodology overview. Accessed December 7, 2026.','https://baseballsavant.mlb.com/abs-metrics-documentation'),
 (4,'Li, Morgan and Zaslavsky (2018). Balancing Covariates via Propensity Score Weighting. JASA 113, 390-400.','https://doi.org/10.1080/01621459.2016.1260466'),
 (5,'Pascal Institute (2026). The Challenge Threshold: ABS Challenge-Decision Methodology. Public analysis; not established here as peer reviewed.','https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/'),
 (6,'MLB (2026). New ABS dashboard and ABS challenge leaderboard, February 26; expected-challenge model inputs.','https://baseballsavant.mlb.com/changelog/2026-02-26-abs-challenge-dashboard-leaderboard'),
]

def research():
 source=pd.read_csv(D/'primary_six_contrasts.csv');rows=[]
 def ci(role,outcome):
  r=source[(source.role==role)&(source.outcome==outcome)].iloc[0]
  return f'{r.estimate:+.1f} [{r.ci_low:+.1f}, {r.ci_high:+.1f}]'
 for role,name in [('Batter','Batting'),('Defense','Defense')]:rows.append([name,ci(role,'request_difference'),ci(role,'success_difference'),ci(role,'yield_difference')])
 p1=[
 ('title','ABS challenge use and comparison populations'),
 ('heading','What we researched'),
 ('body','The project asks how teams use ABS reviews with one rather than two challenges remaining, and whether that answer changes when the analysis keeps only comparable pitch situations. The adjusted comparison finds fewer requests and fewer official overturns per eligible pitch with one remaining. Conservation itself is already studied. The project’s narrower contribution is an audited example of how a comparison can retain most pitches while excluding most successful reviews.'),
 ('body','The sample contains 1,339 previously explored 2026 regular-season games, innings 1-9: 58,503 batting opportunities (original called strikes) and 129,786 defensive opportunities (original called balls). There were 2,604 batting requests and 1,294 official overturns, versus 3,103 defensive requests and 1,799 overturns. These are tracked, ordinary-call eligibility proxies, not a certified census of every legally challengeable pitch.'),
 ('heading','What the comparison shows'),
 ('body','The table reports adjusted differences with one challenge remaining minus two. Overlap weighting emphasizes opportunities whose measured characteristics are represented at both levels. All three outcomes use compatible weights. Brackets are pointwise 95% working clustered confidence intervals.'),
 ('table',(['Side','Requests per 1,000 opportunities','Selected success, percentage points','Overturns per 1,000 opportunities'],rows,[58,132,132,134])),
 ('body','Raw comparisons tell a different story. Batting requests occur at 45.6 versus 44.1 per 1,000 opportunities with one versus two remaining; after weighting, the rates are 42.3 versus 58.2. Adjustment therefore changes the comparison population as well as the estimate. It does not establish that the raw difference is a causal effect.'),
 ('body','For defense, the adjusted request rate falls from 33.0 to 18.5 per 1,000, while selected success rises from 49.4% to 58.8%. Their product gives correction yield: 16.3 versus 10.9 overturns per 1,000. Higher success among selected reviews does not imply more corrected calls overall. Batting’s success difference remains uncertain.'),
 ]
 p2=[
 ('heading','The project’s distinct contribution'),
 ('body','The reference restriction keeps only groups with enough observations at both availability levels, sharing inning, count, batter handedness, score band and pitch-location band. Its coverage looks adequate if measured only by pitch count. It looks very different when the events of interest are counted.'),
 ('table',(['Defensive observation','Original','Retained','Retained / original'],[['Eligible called balls','129,786','114,908','88.5%'],['Review requests','3,103','797','25.7%'],['Official overturns','1,799','198','11.0%']],[168,86,86,116])),
 ('body','Retained calls contain 1.7 official overturns per 1,000 pitches; excluded calls contain 107.6. The restriction is therefore not a smaller version of the original opportunity population. With the original fitted weighting function held fixed, the defensive correction-yield difference moves from -5.41 [-6.78, -4.04] to -0.44 [-1.07, +0.19] per 1,000. The paired change is +4.97 [3.66, 6.28]. A smaller absolute difference does not establish less bias or a zero association.'),
 ('body','The mechanism is joint sparsity. Only 4.4% of defensive called balls have reconstructed locations favoring an overturn. Splitting those rare calls by count, inning, handedness and score leaves many groups without enough observations at both availability levels. Combining location bands retains 98.1% of official overturns while location remains in the weighting model. The result diagnoses this particular restriction; it does not show that comparable-situation analysis is generally invalid.'),
 ('body','The count composition also changes: 0-0 pitches supply 482 of 1,799 original successes (26.8%), but 181 of 198 retained successes (91.4%). Those are composition percentages, not challenge accuracy or proof that first-pitch reviews are more valuable.'),
 ('heading','Why the result matters in baseball'),
 ('body','Hunter Feduccia’s July 30 review against Texas illustrates what can disappear. In a tied game, top seven, Steven Matz’s 3-2 pitch to Wyatt Langford was changed from ball four to strike three. TB had one challenge after Jonathan Aranda’s earlier failed batting review. Feduccia’s strict group contains one opportunity with one remaining and none with two; combining location bands supplies 57 versus 56 opportunities. This explains the restriction in baseball terms without treating one case as population proof.'),
 ]
 p3=[
 ('heading','What existing research already says'),
 ('body','Lee and colleagues already estimate opportunity-based challenge use by geometric margin and compare one- and two-challenge states by predicted overturn probability [1]. Pipping-Gamón and colleagues model the future value of preserving a challenge and the frequency-success trade-off [2]. MLB defines opportunity-based metrics [3] and uses location, availability and game context in expected challenge statistics [6]. Overlap weighting and changing statistical targets are established methodology [4]. Public hitter analyses also combine geometry, count, context and inventory [5].'),
 ('body','The contribution is consequently empirical and specific: documenting the size of successful-event loss, verifying its geometry/count mechanism, and separating a changed population from refitting the weighting model. No exact public duplicate of that audit was identified in the sources inspected, but this is not proof of publication priority or a new statistical theorem.'),
 ('heading','Scope, usefulness and remaining limits'),
 ('body','An analyst comparing ABS behavior should report how many eligible calls, requests and official overturns each method represents, and which counts and locations are lost. The same lesson matters when evaluating players on selected successes or restricting rare-event comparisons. The study does not estimate an optimal challenge policy, runs or wins gained, every unreviewed umpire mistake, or a causal effect of an extra challenge. Availability reflects prior failed reviews; private confidence and other unmeasured differences remain.'),
 ('body','The newer spatial follow-up directly studies opportunity-denominator request probabilities rather than merely controlling for location. It extends earlier coarse correct/missed-call comparisons, so it is retained as supporting research rather than used to inflate the main originality claim. Its maps, uncertainty and model checks are packaged separately. All results are exploratory after extensive prior analysis; all 483 reserved games remain untouched. There is no independent confirmation.'),
 ('heading','Sources and evidence'),
 ('refs',REFS),
 ('small','Numerical evidence: FIGURES_AND_DATA/data. Start with primary_six_contrasts.csv, defensive_coverage_and_estimates.csv, count_specific_retention.csv and case_support.csv. Figures 01-05 explain the main findings; the file index identifies each source.'),
 ]
 return write('01_Research_Contribution_and_Literature',[p1,p2,p3],3)

def technical():
 p1=[
 ('title','Technical and statistical methods'),
 ('heading','1. Observations, eligibility and timing'),
 ('body','The observational unit is an ordinary tracked called pitch, in regulation innings 1-9, with one or two challenges remaining for the side receiving the adverse original call. Batting opportunities are original called strikes; defensive opportunities are original called balls. Defense includes catcher- and pitcher-initiated requests. Each pitch belongs to one side’s opportunity set. The analysis uses only the 1,339 exploration games, March 26-September 27, 2026; 603 earlier training games and 483 reserved games are not additional primary observations.'),
 ('body','Pitch, game and ABS-review records were joined by game, plate appearance and pitch number. Official review logs restore the original umpire call when Statcast records the corrected call. Source-key duplicates and unmatched reviews were audited. Each team starts regulation with two shared challenges. Reviews are replayed chronologically; only an unsuccessful review reduces the allowance, and the reduction is applied after its pitch. Successful reviews retain the challenge. Zero-allowance calls and extra innings are excluded from the one-versus-two comparison.'),
 ('body','Swings, automatic calls, pitchouts, invalid geometry and a conservative position-player-pitching proxy are excluded. One batting overturn lacks usable geometry and is consistently excluded; all 3,103 defensive regulation requests are included. Per-pitch ABS outages and every exceptional legal condition are not independently authenticated. The denominator is therefore a reproducible eligibility proxy, qualified against MLB’s definition [3].'),
 ('heading','2. Outcomes, denominators and estimands'),
 ('body','Let A indicate an actual request and Y an official overturn, with Y <= A. For availability level s and included population S, request probability r_s = sum(SwA)/sum(Sw); correction yield c_s = sum(SwY)/sum(Sw); selected success q_s = sum(SwY)/sum(SwA). Report requests and corrections per 1,000 eligible opportunities, and selected success per 100 weighted requests. Every contrast is one remaining minus two remaining.'),
 ('body','With the same opportunity weights and population, c_s = r_s × q_s when q_s is a fraction. Independently standardizing success among selected reviews and multiplying it by a separately standardized request rate need not preserve this identity. Official success is observed only on reviewed calls; reconstructed geometry does not create an official result for an unreviewed pitch.'),
 ('body','One remaining challenge entails an earlier failed team review. Exact prior failure history cannot be adjusted away while retaining a one-versus-two comparison. The estimands are descriptive or adjusted associations in stated populations, not identified causal effects.'),
 ]
 p2=[
 ('heading','3. Reconstructed geometry'),
 ('body','All geometry uses physical pitch-center coordinates and the recorded batter-specific lower and upper zone limits. The reference rectangle is 17 inches wide. With q_x = |x| - 8.5 and q_z = max(bottom - z, z - top), in inches, signed distance is D = sqrt(max(q_x,0)^2 + max(q_z,0)^2) + min(max(q_x,q_z),0) - 1.45. This is the signed distance to a rectangle expanded by a modeled 1.45-inch ball, including rounded corners. Positive D is outside. The challenger-oriented margin is M = D for batting and M = -D for defense, so positive M favors overturn in the reconstruction.'),
 ('body','These are public-data reconstructed locations, not official ABS determinations for unreviewed pitches or a measure of players’ private confidence. For display, normalized height is (plate_z - sz_bot)/(sz_top - sz_bot). The spatial extension also scales horizontal position by 8.5 inches and mirrors it using actual batting stance. Physical distance is calculated before normalization; no average-height rectangle is substituted for each batter’s geometry.'),
 ('heading','4. Original overlap weighting'),
 ('body','A separate ridge logistic model for each role predicts e(X), the probability that one challenge remains. The original penalty is fixed at C=1, equivalent to one-half the squared coefficient norm added to the summed Bernoulli loss; the intercept is unpenalized. Numeric predictors are standardized. The recorded feature basis and coefficients are preserved. The original models have 1,813 batting and 1,829 defensive design features, including participant and team indicators.'),
 ('body','Predictors include count-by-stance, inning, outs, bases, score, month, eligible team, opposing allowance, batter/pitcher hands, starter and workload proxies, plate-appearance pitch number, zone height, location tensor splines, oriented-margin hinges, sector, pitch type, speed and missingness. Batter, pitcher, catcher, team and home-team identity indicators are included. The primary overlap estimate does not fit an outcome regression.'),
 ('body','The cubic location splines use physical-x knots -1, -0.5, 0, 0.5, 1 feet, and normalized-height knots 0, 0.25, 0.5, 0.75, 1, with their tensor products. Coordinates are clipped to [-2.5,2.5] feet and [-0.75,1.75] normalized height for fitting. Margin is clipped to +/-12 inches, with hinges at -6,-3,-1,-0.5,0,0.5,1,3,6 and an indicator for positive margin.'),
 ('body','Weights are 1-e(X) with one remaining and e(X) with two. This emphasizes measured situations represented at both levels, rather than standardizing to the entire unweighted pitch population [4]. It requires a sufficiently useful availability specification for that target interpretation; ridge balance is approximate.'),
 ('body','Measured balance is checked using the same full-cohort pooled within-level standard deviation before and after weighting. Maximum absolute standardized feature gaps fall from 0.659 to 0.025 for batting and from 0.664 to 0.016 for defense. Good average feature balance does not establish local support for rare correction events, eliminate omitted history, or identify a causal effect. Current-pitch location may itself respond to availability, so conditioning on it is not a total causal-effect design.'),
 ]
 p3=[
 ('heading','5. Support restriction and changing the target'),
 ('body','The reference groups share exact inning, all 12 ball-strike counts, batter handedness, score band (below -2, within +/-2, above +2) and signed-margin band. Margin cutpoints are -3, -1, -0.5, 0, 0.5, 1 and 3 inches between infinite endpoints, with right-closed intervals. A group is retained only when EACH availability level contains at least five eligible opportunities from at least three distinct games. Support is constructed from all opportunities, never from request or success counts.'),
 ('body','This is an exploratory common-cell restriction, not nearest-neighbor propensity matching. Five pitches and three games are heuristic floors, not optimized baseball constants, a power calculation or proof of reliable local inference. The original nine rules vary opportunity floors (3/5/10), location-band widths, inning bands and score pooling. Three additional checks pool inning, count or location separately. All results are supplied; related specifications are not independent experiments.'),
 ('body','The main bridge keeps the ORIGINAL fitted weighting function, preprocessing and outcomes fixed, applies each support mask, and renormalizes those weights within availability level. The defensive correction contrast changes from -5.4099 to -0.4398 per 1,000; its paired target change is +4.9701 [3.6620,6.2781]. Because no model is refitted in that bridge, it isolates an estimator change due to included observations and normalization, not a causal population-selection effect.'),
 ('body','Refitting the availability model only on the selected sample gives -0.6323 [-1.1822,-0.0824]. Harmonic common-cell weighting gives -0.6882 [-1.2433,-0.1331]. These are different estimators/targets, not an accuracy ranking. Under the fixed-fit restriction, yields also fall from 10.91/16.32 to 1.72/2.16 per 1,000 with one/two remaining. Much rarer outcomes help explain the smaller absolute difference; a confidence interval crossing zero is not equivalence.'),
 ('body','Full-sample standardization averages outcome predictions over all observed opportunities. AIPW averages mu_s(X) + I(allowance=s)[Y-mu_s(X)]/e_s(X), where e_s is the modeled probability of that allowance, without propensity clipping. Request and correction models are fitted separately; success is their ratio. These full-target sensitivity estimators neither create overlap nor establish causal identification.'),
 ('heading','6. Compatible frequency-success accounting'),
 ('body','For each fixed role and target, the symmetric identity is Δc = Δr × (q_1+q_2)/2 + (r_1+r_2)/2 × Δq. With rates expressed per 1,000 and success as a fraction, defense’s frequency contribution is -7.84 [-9.00,-6.68] and its selected-success contribution is +2.43 [+1.35,+3.50], giving -5.41 overall. Shared observations and fitted weights create covariance; components are not independent and are not causal pathways.'),
 ('body','The Feduccia case was chosen from already-audited cells after results were known, using a documented deterministic rule. Its raw call, official ruling, pitch geometry and team allowance were rechecked. One case explains the algorithm; it neither estimates an individual player effect nor supplies independent confirmation.'),
 ]
 p4=[
 ('heading','7. Dependence, confidence intervals and information'),
 ('body','Primary intervals use analytic first-order influences for empirical weighted ratios plus estimation of the original ridge availability coefficients. Ratio derivatives preserve dependence among request rate, selected success, correction yield and accounting components. Target-change intervals use paired influences; they are not obtained by subtracting confidence-interval endpoints.'),
 ('body','Candidate covariance structures include game, decision actor, pitcher, batter and team clusters, two-way game/actor and game/team, and three-way game/actor/pitcher. For each marginal quantity the largest candidate variance is paired with t(29), reflecting 30 teams. This is a working dependence sensitivity, not a guaranteed conservative procedure under arbitrary correlation or a single coherent joint covariance across all displayed quantities.'),
 ('body','Feature construction, support masks, penalty, eligibility decisions and prior research choices are treated as fixed. Shrinkage bias, complete preprocessing uncertainty and exploratory selection are not covered. Intervals across support specifications are pointwise, not simultaneous bands. The existing six-comparison Holm and simultaneous results are retained in the data, but they cannot correct the project’s full earlier search history.'),
 ('body','Effective sample size is ESS = (sum w)^2 / sum(w^2). Request- and success-weight ESS use wA and wY. ESS describes weight concentration, not independent games or extra observations. Full defensive opportunity ESS is 32,082 with one left and 52,721 with two; the restricted values are 29,247 and 47,193. Restricted success-weight ESS is only 50 and 100, despite the large pitch totals.'),
 ('heading','8. Audits and limits of model fitness'),
 ('body','The audits check unique keys, restored calls, pre-review inventory, denominators, all count cells, independently reconstructed geometry and support masks. A documented count-transition anomaly outside a defensive review remains disclosed; it was not silently repaired.'),
 ('body','The availability model’s same-sample AUC/Brier/calibration describe prediction of availability, not successful adjustment or challenge decision quality. A high AUC can reflect strong separation of one- and two-challenge histories. Relevant fitness checks are measured balance, event-level support, weight concentration, stability of a stated target and explicit unmeasured differences. No classifier score establishes exchangeability.'),
 ('body','The separate survival supplement uses 11,946 spells from 1,922 already explored games (595 training, 1,327 exploration), unlike the primary cohort. Follow-up starts after a review and counts role-specific eligible opportunities. Game/regulation endings and inventory transitions are competing exits. Aalen-Johansen challenge-incidence curves use 500 game-cluster resamples. A discrete logistic hazard includes log(opportunity), allowance, their interaction, start inning and score. These selected-landmark comparisons are descriptive.'),
 ('body','The 483 reserved games were not read, tuned on or used for confirmation. All reported results remain exploratory. Missing legal-eligibility flags, uncertain geometry, umpire identity and private information limit interpretation. No causal scarcity effect, optimal policy or complete missed-error rate is identified.'),
 ]
 p5=[
 ('heading','9. Direct spatial extension: a separate request model'),
 ('body','The new location question uses the same exploration cohort but fits actual request outcomes. Prior location controls in an availability model do not answer it. The repository audit found earlier one-versus-two models within reconstructed correct-call and missed-call subsets, plus a broad near-boundary restriction; the new maps and continuous-location interactions are an extension of that work, not a completely unexamined hypothesis.'),
 ('body','Raw cell probabilities are requests divided by eligible opportunities, separately by role and availability. Horizontal position is scaled by half-plate width and mirrored toward the batter; height is normalized within the reported zone. Distance windows span +/-0.5 inches around centers -3 to +3 by 0.25. Primary regions are M<-3, -3<=M<-1, |M|<=1 and M>1; the >3-inch tail is descriptive. Displays require at least 20 calls from five games at EACH level, without event-based filtering. All coverage losses are reported.'),
 ('body','Separate C=1 ridge logistic request models include context, pitch traits, participant indicators, history and a location basis. Availability interacts with count/inning and with signed-distance hinges and edge sector. Prespecified sensitivities add full spatial interactions or game intercepts. An additive comparator omits availability-by-location interactions while retaining context heterogeneity. A larger probability difference in a high-baseline region can occur under the same conditional odds shift; it does not by itself demonstrate distinct location selectivity.'),
 ('body','Adjusted cell/window rates average the two availability predictions over the SAME pooled empirical covariates within that cell/window. Only availability changes; distance is not artificially changed while incompatible coordinates stay fixed. This pooled target differs from the original overlap target. Intervals include fitted request-model and empirical-target influences, condition on preprocessing/penalty/support, and use the declared working cluster convention. Zero-event raw cells are not treated as precise zero probabilities.'),
 ('body','Three-fold game-grouped internal checks compare calibration, log loss and Brier score with the comparator. These games were already explored, so the checks are not fresh validation. The prechosen Feduccia receiving context is compared with other catchers using catcher-initiated requests and all eligible defensive opportunities; pitcher initiations are reported separately. Sparse individual data are not replaced with a more favorable case.'),
 ('heading','10. Reproduction and evidence files'),
 ('body','FIGURES_AND_DATA contains complete audited exploration rows, compact CSVs, original weights, fitted-estimator influences, coefficient/feature lists and the main numerical tables. Run scripts/reproduce_key_results.py to rebuild primary rates, working intervals, reference masks and the paired target change without refitting. It reproduces all 18 primary mean/contrast intervals to numerical tolerance. Original fitting/covariance code and broader exploratory material are in ADDITIONAL_SUPPORTING_MATERIAL. The spatial folder contains its frozen protocol, code, maps and diagnostics.'),
 ('small','Literature and definitions: references [1]-[6] in the research report. All numerical claims map to named CSVs in file_index.csv; complete machine checks and file hashes accompany the package.'),
 ]
 return write('02_Technical_and_Statistical_Methods',[p1,p2,p3,p4,p5],5)

def main():
 info=[research(),technical()];(B/'report_page_counts.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2))
if __name__=='__main__':main()
