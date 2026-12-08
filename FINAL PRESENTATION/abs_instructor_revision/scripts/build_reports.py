"""Exact-annotation checklist, factual editorial handoff and claim provenance."""
from pathlib import Path
import json,html,shutil,hashlib
import pandas as pd
import pymupdf
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from drawing import NAVY,BLACK

OUT=Path(__file__).resolve().parents[1];R=OUT/'results';S=OUT/'sources';B=OUT/'build'
styles={
 'title':ParagraphStyle('title',fontName='Arial-Bold',fontSize=20,leading=24,textColor=HexColor(NAVY),spaceAfter=13),
 'head':ParagraphStyle('head',fontName='Arial-Bold',fontSize=12,leading=16,textColor=HexColor(NAVY),spaceBefore=8,spaceAfter=6,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='Arial',fontSize=10.5,leading=14,textColor=HexColor(BLACK),spaceAfter=9),
 'small':ParagraphStyle('small',fontName='Arial',fontSize=9,leading=12,textColor=HexColor(BLACK),spaceAfter=4),
}
def P(t,k='body'):return Paragraph(html.escape(str(t)),styles[k])
def table(headers,rows,widths):
 data=[[P(x,'small') for x in headers]]+[[P(x,'small') for x in row] for row in rows]
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Arial'),('BACKGROUND',(0,0),(-1,0),HexColor('#EAF0F4')),('LINEBELOW',(0,0),(-1,0),.7,HexColor(NAVY)),('LINEBELOW',(0,1),(-1,-1),.3,HexColor('#DCE0E3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
 return t
def foot(c,doc):
 c.saveState();c.setFont('Arial',8);c.drawString(42,22,'STC 220 | Actual instructor annotations | Review copy');c.drawRightString(570,22,str(doc.page));c.restoreState()
def write(name,story,plain):
 def factory(*a,**k):k.update(initialFontName='Arial',initialFontSize=10.5,invariant=1);return canvas.Canvas(*a,**k)
 SimpleDocTemplate(str(OUT/(name+'.pdf')),pagesize=(612,792),leftMargin=42,rightMargin=42,topMargin=38,bottomMargin=40,title=plain[0],author='STC 220 research working files').build(story,onFirstPage=foot,onLaterPages=foot,canvasmaker=factory)
 (OUT/(name+'.txt')).write_text('\n\n'.join(plain)+'\n')
 d=pymupdf.open(OUT/(name+'.pdf'))
 for i,p in enumerate(d):p.get_pixmap(dpi=105).save(B/f'{name}_{i+1}.png')
 print(name,len(d),'pages')

CONTEXT={
 1:'Overall spacing, section organization and text collisions.',
 2:'Question: "...and how does restricting comparable pitches change that relationship?"',
 3:'Mechanics: "Two shared team challenges; tracking checks the call. Overturn: keep it. Upheld call: lose one."',
 4:'Paragraph combining one/two comparison, overlap weights and five-pitch/three-game floors.',
 5:'"Same opportunity weights: corrections = requests × success fraction. Conservation is established prior work [1,2]."',
 6:'Subtitle term "comparison rules".',
 7:'Footer: "Fine location groups can exclude rare correction opportunities and change the estimated association."',
 8:'Mechanism paragraph term "Fine groups".',
 9:'Sticky note beside the alternative grouping bars: strict versus allowing different innings, counts or pitch-location bands.',
 10:'Heatmap description "Share retained".',
 11:'Forest caption "one minus two".',
 12:'Forest tick labels -8, -6, -4, -2, 0.',
 13:'Overall question/method/value criticism; request for a distinct conclusions section and clearer descriptions.',
}
ACTION={
 1:('All six sections','Rebuilt three columns with explicit section boundaries and gutters. Added coordinate overlap checks and visual inspection. Kept text sizes; used shared chart axes to recover space.'),
 2:('Section 1: two questions','Separated the association between challenge availability and review behavior from the effect of changing the included comparison population. Each question names what is compared and measured.'),
 3:('Sections 1, 2 and 5: mechanics and actual history','States a shared team allowance, successful-review preservation and failed-review consumption in complete factual sentences. The case now names Aranda’s earlier failed batting review, which left one for Feduccia’s defensive review. The larger sequence graphic and supplement verify the timing. Final personal wording remains pending.'),
 4:('Section 2: data and methods','Replaced the compressed paragraph with a branching flowchart: source rows, allowance replay, eligible calls, one/two comparison, original model and weights, full/supported populations, rates and sensitivity. Added covariate families and observed balance.'),
 5:('Section 3: worked calculation; Section 6: prior work','Names every rate and denominator. Shows defense with two left: 33.0 requests per 1,000 calls times 0.494 success = 16.3 overturns per 1,000; one left: 18.5 times 0.588 = 10.9. These use compatible original opportunity weights. Conservation is presented as corroboration, not a new result.'),
 6:('Subtitle; Methods; supporting rule table','Removed the undefined term from the title. Described a specific empirical grouping/support restriction, not a named universally optimal method. Exact five fields, floors, signed-margin cutpoints and alternatives are documented.'),
 7:('Section 6: Conclusions','Moved the takeaway into a dedicated conclusion section with behavior, contribution, rare-location/sparse-group mechanism, changed target, baseball relevance and observational limits.'),
 8:('Methods branch; Section 5 case; supplement','Replaced "fine groups" with same inning, count, batter hand, score band and signed location band. The actual 3-2 case gives the group definition and one-versus-zero support. Positive reconstructed margin is defined.'),
 9:('Section 4: coordinated rows; rule dictionary','All original nine rules and three single-field relaxations share axes with full reference. Labels name the changed field/floor. Legend identifies raw calls, requests and official overturns; right panel shows adjusted yield. Original model remains fixed. Full cutpoints and game floors are supplied.'),
 10:('Section 5: count matrices','Uses "raw retained / original within each count". Both matrices identify the counted units and original totals. Separates 181/482 retained at 0-0 from 181/198 composition of retained successes; all cell denominators are in results/count_denominators.csv.'),
 11:('Section 4 caption and Conclusions','Defines difference as yield with one challenge remaining minus yield with two; a negative number means fewer official overturns with one left. States units per 1,000 eligible defensive called balls.'),
 12:('Section 4: signed horizontal axis','Names the adjusted yield difference and its units. Zero is a reference line; horizontal bars are 95% working CIs. Full and strict endpoints and paired change are published in the claim table; inference limits remain visible.'),
 13:('Sections 1, 2, 5 and 6; all figure captions','Answers the stated question/method/baseball-value concerns through the split questions, flowchart, verified MLB case, explicit scales/denominators and dedicated conclusions. The annotated PDF did not require an automated meeting invitation; no external message was sent.'),
}
FACTS={
 'baseball_question':'State remaining team challenges (one or two), eligible called-pitch denominator, requests and observed official overturns. Use association language.',
 'methods_question':'State that a second step restricts groups using opportunity/game counts at BOTH availability levels. It changes the population, even if the fitted weights remain fixed.',
 'baseball_relevance':'A successful review changes a recorded call. Estimates about conservation depend on which eligible calls and successful reviews are represented. No runs/wins or optimal policy has been estimated.',
 'mechanics':'Regulation starts with two shared team challenges. Failed requests consume one after that pitch; successful ones preserve the allowance. One left implies a prior failed team request. Extra innings are outside the analysis.',
 'methods_covariates':'Name context, location/pitch traits, workload and player/team predictors. Saved ridge C=1 model is evaluated, never refit in this revision. Detailed feature specification and IDs are in the methods supplement and original model JSON.',
 'methods_balance':'Largest absolute feature mean gap divided by a fixed pooled within-level SD: defense 0.664 to 0.016. This tests measured marginal balance, not unmeasured history or local rare-event support.',
 'methods_scope':'An opportunity is an original ordinary called strike for batting or called ball for defense, with tracked geometry and one/two available challenges, in regulation. Official overturns are observed only among requested reviews.',
 'identity_intro':'Define frequency R=sum(w A)/sum(w), selected success Q=sum(w Y)/sum(w A), correction yield C=sum(w Y)/sum(w). Then C=R Q within the SAME role, availability level, population and opportunity weights. Percentage Q must be divided by 100.',
 'restriction_counts':'129,786 original defensive opportunities; strict 114,908. Requests 3,103 to 797. Official overturns 1,799 to 198. These are raw counts; adjusted rates are separate quantities.',
 'restriction_direction':'Weighted defensive correction yield with one remaining minus with two, per 1,000 eligible original called balls. Full -5.41 [-6.78,-4.04], strict -0.44 [-1.07,+0.19]; paired change +4.97 [3.66,6.28].',
 'restriction_key':'The ≥5 pitches and ≥3 distinct games are required at EACH level, using all opportunities before considering outcomes. Each original support variant still requires ≥3 games per level. Thresholds are exploratory heuristics, not optimal or preregistered.',
 'case_group':'Feduccia/TB, July 30, top 7 tied 2-2, Matz to Langford, 3-2, one left, ball four officially changed to strike three. Strict group: inning7/count3-2/R/score[-2,+2]/signed margin(0,0.5]in. One-left 1 pitch/1 game; two-left 0/0.',
 'case_history':'The same TB team allowance had already fallen from two to one after Jonathan Aranda’s failed batting request in the bottom of the fifth (PA42, pitch5, 0-2, official S-to-S). Feduccia’s later successful defensive review kept one (PA53, pitch6, 3-2, B-to-S). Availability reflects earlier choices and outcomes, so this is not randomized one-versus-two assignment.',
 'case_pool':'Pooling ONLY location bands gives 57 vs 56 pitches from 53 vs 55 games, same original weighting function. Case was selected deterministically from already-audited cells after results were known. It illustrates support, not a causal or individual effect.',
 'heat_composition':'181/482=37.6% of original 0-0 successes remain. The same 181 constitute 181/198=91.4% of all retained successes; originally 482/1799=26.8%. This says nothing about 0-0 challenge value or accuracy.',
 'conclusion_behavior':'Lower request frequency and correction yield with one left are adjusted associations. Defense selected success increases; batting success difference is uncertain. Prior conservation literature already exists.',
 'conclusion_contribution':'The measured ABS contribution is the event-coverage audit, rare-geometry/count explanation, verified case and fixed-fit target bridge. General population changes after restriction are established methodology. Publication priority is unproven.',
 'conclusion_targets':'The primary bridge holds original fitted coefficients fixed; the gap changes because observations/normalizations change. Rarer outcomes contribute to the smaller absolute gap. A smaller estimate does not prove lower bias, a zero association or less conservation.',
 'conclusion_use':'Audit pitch counts AND official-success coverage before interpreting a comparison. Availability reflects prior failures; location may be a mediator; unmeasured information remains. No causal effect, optimal strategy or complete umpire-error census follows.',
}

def response():
 ann=json.loads((R/'instructor_annotations.json').read_text())
 assert len(ann)==13
 sha=hashlib.sha256((S/'moorearyan_posterdraft_STFcomments.pdf').read_bytes()).hexdigest()
 intro='The supplied brief says 12 comments. The actual one-page PDF contains 13 unique substantive annotations by trevor (xref 64 through 88, every other object), including the final overall summary. Associated popup objects are not counted twice. Every /Contents field and the entire poster were read before editing.'
 rows=[]
 for a in ann:
  n=a['number'];where,change=ACTION[n]
  rows.append(dict(number=n,annotation_id=a['id'],xref=a['xref'],exact_comment=a['comment'],highlighted_text=a['highlighted_text'],poster_context=CONTEXT[n],revision_location=where,change=change,status='Implemented in review copy; personal wording approval pending'))
 pd.DataFrame(rows).to_csv(R/'annotation_response.csv',index=False)
 story=[P('Response to the actual instructor annotations','title'),P(intro),P('Source: moorearyan_posterdraft_STFcomments.pdf in STC220. SHA-256: '+sha,'small'),P('Status: layout and factual revisions are implemented. Student authorship or approval of new wording is NOT assumed. The editable SVG exposes all labels; author_review/poster_text.json contains the proposed factual blocks.','small')]
 story.append(table(['#','Exact instructor comment','Poster context','Specific response and new location'],[[r['number'],r['exact_comment'],r['poster_context'],r['revision_location']+'. '+r['change']] for r in rows],[25,155,123,225]))
 story.extend([PageBreak(),P("Maloof's four general priorities",'title')])
 m=[
 ['Natural student-authored writing','Retained clear original factual sentences where usable. Changed unclear definitions and chart labels, with factual proposals rather than a replacement essay or polished slogans. author_review/wording_brief.csv identifies what each passage must communicate; editable wording remains unapproved.'],
 ['Developed methodology','Dedicated flowchart, role-specific logistic overlap weights, covariates, observed balance, support floors and target branches. Six-page methods supplement contains ESS, model diagnostics, all limitations and uncertainty details. The ≥5/≥3 rule is an exploratory design stress test, not a validated optimum.'],
 ['Population plus individual case','Population rates and event coverage are paired with an actual Feduccia pitch and raw support table. Source pitch/game/review fields and inventory chronology are checked. Companion case analysis also includes the retained Heineman example and Aranda transition. Cases are illustrative.'],
 ['Dense, readable scientific figures','Combined retention, three single-field relaxations and nine support specifications into shared rows with three retention encodings and a yield forest plot. Kept the three behavior outcomes and count matrices. No font reduction was used to recover space; repeated axes and whitespace were consolidated.'],
 ]
 story.append(table(['Priority','Implemented response'],m,[132,396]))
 story.extend([P('Remaining honest limits','head'),P('Exploratory associations, endogenous availability, eligibility/geometry proxies, conditional working CIs and post-result illustrations remain. No new model fitting, hypothesis search, protected-outcome reads, submission, print order or instructor outreach was performed. Final personal wording needs the student’s review; numerical verification is a separate completed check.')])
 write('annotation_response',story,['Response to the actual instructor annotations',intro]+[f"{r['number']}. {r['exact_comment']}\nContext: {r['poster_context']}\n{r['revision_location']}: {r['change']}\n{r['status']}" for r in rows]+[str(x) for x in m])

def editorial():
 text=json.loads((OUT/'author_review/poster_text.json').read_text())
 old=' '.join((S/'annotated_poster_text.txt').read_text().split())
 retained=['Opportunities: called strikes for batting, called balls for defense. Success = official overturn.','Pitch location remains in the fitted weighting model; only the comparison groups change.','A different population does not establish less bias.']
 assert all(t in old for t in retained)
 assert all(t in ' '.join(text.values()) for t in retained)
 records=[dict(text_id=k,current_factual_proposal=text[k],required_information=v,student_wording_status='Pending student wording/review; no authorship claim') for k,v in FACTS.items()]
 pd.DataFrame(records).to_csv(OUT/'author_review/wording_brief.csv',index=False)
 (OUT/'author_review/review_status.json').write_text(json.dumps(dict(student_approved=False,student_authorship_claimed=False,approach='Factual definitions, labels and evidence blocks; no replacement essay supplied. Retain useful original sentences. Student writes or approves final transitions.',exact_original_sentences_retained=retained,edit_file='poster_text.json',all_svg_text_editable=True),indent=2)+'\n')
 plain=['Factual wording brief - for your own final language','This is an information checklist, not a replacement essay. Rewrite or approve the needed blocks in poster_text.json, then rebuild. All final wording remains pending your personal review. Numerical values and denominators should stay tied to the frozen results.']
 plain.extend(k+'\nFACTS TO COMMUNICATE: '+v for k,v in FACTS.items())
 (OUT/'author_review/wording_brief.txt').write_text('\n\n'.join(plain)+'\n')

def claims_report():
 claims=[
 ('Source and cohort','1,339 explored games; 395,843 source pitch/event rows; 58,503 batting and 129,786 defensive opportunities','Prior raw_audit.json; results/recomputed_cohort_and_balance.csv; original eligibility code'),
 ('Observed raw events','Batting: 2,604 requests, 1,294 official overturns. Defense: 3,103 and 1,799.','Recomputed cohort CSV; exploration-only audited_rows_{role}.pkl.gz'),
 ('Adjusted defense request rate','Two: 33.03 [30.82,35.24]; one: 18.55 [16.53,20.56] per 1,000 calls','results/plotted_adjusted_behavior.csv, request_two / request_one'),
 ('Adjusted defense selected success','Two: 49.41% [46.36,52.45]; one: 58.82% [54.85,62.79]','Same CSV, success_two / success_one; weighted request denominators'),
 ('Adjusted defense correction yield','Two: 16.32 [15.07,17.57]; one: 10.91 [9.53,12.29] per 1,000 calls','Same CSV, yield_two / yield_one; original overlap weights'),
 ('Adjusted batting outcomes','Requests 58.21 to 42.35; success 44.54% to 46.81%; correction yield 25.93 to 19.82, two to one','Same CSV, Batter rows; all marginal and contrast 95% CIs included'),
 ('Defense full contrast','-5.4099 [-6.7847,-4.0350] per 1,000 calls, one minus two','sources/chart_data.json baseline yield_difference; original unified_outcomes.csv'),
 ('Strict contrast','-0.4398 [-1.0722,+0.1926], original fitted weights fixed','results/plotted_coverage_and_estimates.csv, F5; original bridge_results.csv'),
 ('Paired target change','+4.9701 [3.6620,6.2781] per 1,000 calls','abs_methods_extension/results/selection_bridge_changes.csv; analytic paired influence interval'),
 ('Strict raw retention','114,908/129,786 = 88.5%; 797/3,103 = 25.7%; 198/1,799 = 11.0%','Rebuilt opportunity-only mask; results/plotted_coverage_and_estimates.csv, F5'),
 ('Rare geometry','5,657/129,786 = 4.36%; every one of 1,799 official defense successes has proxy margin >0','Exploration-only rows; results/numerical_audit.json; prior geometry audit'),
 ('Count denominators','0-0: 181/482 = 37.6%; retained composition 181/198 = 91.4%; original 482/1,799 = 26.8%','results/count_denominators.csv; all 12 cell denominators nonzero'),
 ('Measured balance','Maximum absolute standardized gap: defense 0.663993 to 0.015646; batting 0.658581 to 0.025450','Frozen saved coefficients recovered; original full-cohort pooled SD; recomputed cohort CSV'),
 ('Case and support','822946 / PA53 / p6: B to S (strikeout). Strict: 1(1) vs 0(0); pooled: 57(53) vs 56(55). Earlier TB failure: Aranda, PA42 / p5, 2 to 1.','Raw case pitch/review CSVs; case_support.csv; results/tb_case_chronology.csv. Both TB requests replayed from cached records.'),
 ('All specification rows','Full + nine original rules + three one-field relaxations; all original estimates and intervals included','results/plotted_coverage_and_estimates.csv; sources/original_nine_rule_protocol.md'),
 ]
 pd.DataFrame(claims,columns=['claim','value','evidence']).to_csv(R/'quantitative_claims.csv',index=False)
 story=[P('Quantitative claims and verification','title'),P('This revision rechecks the frozen observed data and saved coefficient function. No outcome model is fitted and no threshold is chosen using the new rendering. All quantities remain exploratory. Values below are rounded only for display; machine-readable files retain full precision.')]
 story.append(table(['Claim','Value / meaning','Reproducible evidence'],claims,[112,204,212]))
 story.extend([PageBreak(),P('Exact grouping and uncertainty','title')])
 for h,t in [
 ('Strict five-field grouping','Exact inning 1-9, exact balls/strikes, batter handedness, score bands below -2 / -2 through +2 / above +2, and signed location-margin bands with cuts -3, -1, -0.5, 0, 0.5, 1, 3 inches. Bands are right closed between infinite endpoints. Every retained cell needs at least five eligible opportunities from at least three distinct games at EACH availability level. Outcome success never defines support.'),
 ('Existing alternatives','F3/F10 change the opportunity floor. M3/M5/M10 use location cuts -3,-1,0,1,3 with the indicated floor. I5 combines innings 1-3,4-6,7-9. S5 pools all score bands. IM5 combines wider location and inning bands. Each requires three games per level. Three additional rules drop inning, count or location from grouping only, keeping the model unchanged. All results are shown, including intervals crossing zero and the small positive F10 estimate.'),
 ('Statistical target','The full estimate is an overlap-weighted association among eligible calls, emphasizing measured covariate configurations represented at one and two remaining challenges. The supported target is its empirically restricted counterpart, with weights renormalized at each level. Theoretical common targets depend on the availability-model specification; ridge balance is approximate. No primary outcome regression is present.'),
 ('Confidence intervals','Analytic first-order empirical-ratio and original ridge-fit influences, maximum marginal candidate game/player/team/crossed-cluster variance, t(29). Point-estimate rows and interval endpoints are checked against original tables and the t-based construction. Full influence derivations were previously audited and were not recomputed here. Preprocessing, support masks, penalty and research choices are fixed; intervals are not simultaneous bands or guaranteed conservative under arbitrary dependence.'),
 ('Cohort protection','Only exploration rows are read. The game-split manifest identifies 483 reserved games; no reserved outcome file or unrestricted raw database is opened. The two existing case-game extracts are exploration games. Prior file size/mtime and poster SHA-256 checks document preservation.'),
 ('Literature and contribution','Conservation is prior work: Lee et al. (2026), arXiv:2609.25525, section 6.3.3; Pipping-Gamón et al. (2026), arXiv:2610.39452, section 5.2. Overlap weighting and changed targets are established in Li, Morgan and Zaslavsky (2018), JASA, doi:10.1080/01621459.2016.1260466. The narrower ABS evidence is the scale/mechanism of official-success exclusion and a verified fixed-fit bridge. No publication-priority or causal claim is made.'),
 ('Human wording review','Actual instructor comments led to new factual definitions, an actual case exhibit and conclusion blocks. These are editable review proposals, not represented as personally written or approved by the student. Read author_review/wording_brief.txt, edit poster_text.json or SVG text, rebuild and inspect before submission.'),
 ]:story.extend([P(h,'head'),P(t)])
 write('verification_report',story,['Quantitative claims and verification']+[f'{a}: {b}\nEvidence: {c}' for a,b,c in claims])

def main():
 response();editorial();claims_report()
 # Reuse the already completed, verified factual supplements verbatim. Their
 # inputs are included; no claim is made that the case is newly discovered.
 for name in ['case_study_analysis','methods_evaluation']:
  for suffix in ['.pdf','.txt']:shutil.copy2(S/(name+suffix),OUT/(name+suffix))
  doc=pymupdf.open(OUT/(name+'.pdf'))
  for i,p in enumerate(doc):p.get_pixmap(dpi=105).save(B/f'{name}_{i+1}.png')
 print('Reused prior verified case study and methods evaluation verbatim.')

if __name__=='__main__':main()
