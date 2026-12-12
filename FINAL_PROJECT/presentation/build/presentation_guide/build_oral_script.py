from pathlib import Path
import re,json
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors

ROOT=Path(__file__).resolve().parents[4]  # repo root
OUT=ROOT/'FINAL_PROJECT/presentation/earlier_versions/Aryan_Moore_STC220_Oral_Presentation_Script.pdf'
TMP=ROOT/'FINAL_PROJECT/presentation/build/presentation_guide/oral_script'
TMP.mkdir(parents=True,exist_ok=True)
st=getSampleStyleSheet()
for name,font,size,leading,after in [
 ('Speech','Times-Roman',12,16.3,9),('TitleSpeech','Times-Bold',23,27,14),
 ('HeadingSpeech','Times-Bold',17,21,12),('SubSpeech','Times-Bold',12.5,16,6),
 ('CueSpeech','Times-Italic',10,13,9),('NoteSpeech','Times-Roman',9,11.8,7),
 ('CellSpeech','Times-Roman',10.5,13,0),('HeadCellSpeech','Times-Bold',10.5,13,0)]:
  st.add(ParagraphStyle(name=name,fontName=font,fontSize=size,leading=leading,spaceAfter=after,
      textColor=colors.HexColor('#555555') if name in ['CueSpeech','NoteSpeech'] else colors.black,
      spaceBefore=6 if name=='SubSpeech' else 0,keepWithNext=name=='SubSpeech'))
pages=[]
def new(title,source='',main=False):pages.append({'title':title,'source':source,'main':main,'blocks':[]})
def add(kind,s):pages[-1]['blocks'].append((kind,s))
def say(s):add('say',s)
def cue(s):add('cue',s)
def sub(s):add('sub',s)
def note(s):add('note',s)
def table(head,rows,widths):add('table',(head,rows,widths))

new('Your STC 220 oral presentation','Prepared for Aryan Moore, December 9, 2026. Based on the supplied poster and completed analyses listed on page 10.')
say('<b>A spoken walkthrough of “How ABS Inventory Relates to MLB Challenge Decisions”</b>')
say('This report gives you a presentation you can rehearse aloud. The main script follows the poster from context and methods through results, validation, conclusions and applications. It is written in the first person, with transitions that explain why each step matters.')
sub('How to read the pages')
say('Regular black text on pages 2-6 is the main spoken script. Gray italic lines are delivery instructions: point, pause, or move to another part of the poster. Do not read those instructions aloud. Small source notes and rehearsal notes are for preparation.')
table(['Part','Use'],[
 ['Pages 2-6: full presentation','Roughly 9-11 minutes with pauses. Timing is a rehearsal estimate, not a course requirement.'],
 ['Page 7: short presentation','About two minutes for someone stopping briefly at the poster.'],
 ['Pages 8-9: follow-up answers','Use if someone asks about the statistics, sample, validation or interpretation.'],
 ['Page 10: cue card and sources','A compact route, key numbers and the exact evidence behind the script.']], [180,288])
sub('The thread to carry through the whole talk')
say('“The inventory association was relatively more negative in fielding than batting after adjustment, and that conditional comparison reproduced in the reserved games. But the absolute declines were similar, and the study does not establish a causal or optimal-strategy explanation.”')
sub('How to rehearse')
say('Read pages 2-6 once while pointing at your poster. Then use only the route on page 10 and explain the story in your own words. Slow down for the raw-versus-adjusted reversal and the absolute-versus-relative distinction. Those are the places where your audience needs the most help.')
note('The exact sample-version distinction is explained on page 9. The spoken script uses “about 188,000” so it does not silently assign historical figure values to the cleaned validation comparator.')

new('1. Opening, context and research question','Evidence: poster [S1]; study purpose, denominator and inventory reconstruction [S2, §§1-3].',True)
cue('Start beside the poster. Indicate the title, then the Context and Objectives sections in the left column. Make eye contact before pointing.')
say('Hi, I’m Aryan Moore. My project looks at how a team’s remaining ABS challenges relate to its decision to challenge a ball or strike call, and whether that relationship differs when the team is batting versus fielding.')
say('Under the challenge system, the umpire makes the original call. An eligible player can request an automated review. Each team starts with two challenges. If a challenge succeeds, the team keeps it. If it fails, the team loses one. The same bank is shared between batting and fielding.')
say('That creates an interesting decision: do you challenge a questionable call now, or save your last challenge for a potentially more important situation later? My question was whether the one-versus-two inventory association looks different for batting and fielding.')
cue('Move down to Methods. When saying “opportunity,” point to the description of called strikes and called balls.')
say('I studied 2026 MLB pitch and review data. An opportunity was an original called strike for the batting side, or an original called ball for the fielding side. Fielding includes both catcher and pitcher requests. I kept nonrequests in the denominator, because I wanted the probability of requesting a challenge per opportunity, rather than just a count of challenges.')
say('The development analysis covered 1,339 games and about 188,000 qualifying opportunities in regulation innings. I reconstructed each team’s remaining challenges before the current decision. That timing matters: a review that spends a challenge must be classified using the bank the team had when it chose to challenge.')
say('The next step was to account for the fact that one-left and two-left opportunities occur in different situations.')

new('2. Explain the model and location curves','Evidence: model, ridge and role interaction [S2, §§4-5,7]; exact curve construction and bands [S3].',True)
cue('Point to the equation at the bottom left. Explain its purpose first; do not read every symbol aloud.')
say('I used logistic regression because the outcome is binary: a challenge was requested or it wasn’t. Logistic regression produces a probability between zero and one. The model includes inventory, role, and an interaction between them, along with recorded pitch geometry and game context.')
say('The interaction is the key term. It asks whether the one-versus-two inventory relationship differs between batting and fielding. I also allowed the other contextual relationships to differ by role, rather than assuming a count or pitch location matters identically to both.')
say('The adjustment includes count, inning, outs, baserunners, score, team, season time and earlier review histories. For pitch location, I used splines, which let the relationship curve smoothly instead of forcing a straight line. Ridge penalization stabilizes the adjustment coefficients when predictors are correlated or sparse.')
cue('Point to the two location panels at the top of the middle column. Trace the horizontal axis before tracing a curve.')
say('These curves show the model’s predicted challenge probability near different pitch locations. Zero is the reconstructed strike-zone boundary. Moving right means the location is more favorable for an overturn in either panel: outside the zone after a called strike, but inside the zone after a called ball.')
say('The solid curve is two challenges left, and the dashed curve is one. Each pair averages predictions over the same real pitches near that location, changing only the inventory term. The one-left curve is lower in both panels. The shaded bands show pointwise 95% uncertainty under the development analysis.')
say('To compare roles formally, I used a ratio of odds ratios: the fielding one-versus-two odds ratio divided by the batting one-versus-two odds ratio. A value of one means the two odds associations are the same. A value below one means the relationship is more downward for fielding.')
note('If someone wants the algebra: OR_batting = exp(beta), OR_fielding = exp(beta + gamma), and their ratio R = exp(gamma). This is an odds comparison, not a percent probability decline. Development bands account for within-game and selected repeated-participant dependence through the recorded cluster envelope.')

new('3. Walk through the two main result figures','Evidence: historical raw/adjusted values, inning composition and effect scales [S2, §§3,5-6]; exact plotted values [S5].',True)
cue('Point to the raw-versus-adjusted graph at the bottom of the middle column. Keep the batting panel as the focus first.')
say('The first result shows why adjustment matters. In the raw batting data, the challenge rate rises slightly from 4.41% with two left to 4.56% with one left. That small increase is uncertain. After adjustment, the predicted batting rate instead falls from 4.79% to 3.77%.')
say('A major reason for the reversal is inning composition. Batting opportunities with one left occur at an average inning of about 6.2, compared with 4.1 for two left. The raw comparison mixes inventory with when the opportunities happened. Accounting for inning and the other measured variables changes the comparison.')
say('The adjusted rates are made by predicting each opportunity twice, once under each inventory state, and averaging over the same context mix within that role. They are model-based summaries, not two additional observed groups.')
cue('Now point to the absolute-versus-relative figure at the upper right. Pause briefly after the next sentence.')
say('For fielding, the adjusted probability falls from 2.76% to 1.64%. That brings us to an important distinction: the fielding decline is larger proportionally, while the two absolute declines are quite similar.')
say('Batting falls about 1.02 percentage points, which is about 21% of its starting rate. Fielding falls about 1.11 points, which is about 40% of its smaller starting rate. So both declines are around 10 or 11 requests per 1,000 opportunities, even though their proportional reductions look different.')
say('The direct confidence interval for the difference between those absolute declines includes zero. I therefore do not establish a larger absolute defensive decline. The supported role difference is on the conditional relative odds scale, which is the comparison tested in the validation.')

new('4. Robustness and reserved-game validation','Evidence: alternative methods and sensitivities [S2, §§9-12]; frozen criterion and exact comparison [S2, §13; S4].',True)
cue('Briefly indicate the robustness paragraph in Methods cont. Then move to the reserved-validation figure in the right column.')
say('I checked whether the relative comparison depended on a particular modeling choice. The analysis varied specifications and eligibility rules, and refitted the model after removing each of the 30 teams in turn. The team-deletion point estimates all remained below one, so no single team drove the direction of the result.')
say('A Bayesian hierarchical analysis also supported the direction while partially pooling noisy team contrasts. However, these are checks on the same development outcomes. They are not independent replications, and the original empirical smoothing test was less conclusive. I don’t treat every alternative method as a successful confirmation.')
cue('Point first to Development, then Reserved games, then the vertical no-difference line at one.')
say('The stronger check was a separate analysis of 483 reserved games. Before accessing them for this test, I fixed the model specification, eligibility, preprocessing, uncertainty method and success criterion. The criterion was that the entire two-sided 95% confidence interval for the odds-ratio ratio had to fall below one.')
say('The matched development estimate was about 0.64. In the reserved games, it was about 0.67, with a 95% interval from 0.50 to 0.88 and a two-sided p-value of about 0.005. Because the whole interval is below one, the analysis met the declared reproduction criterion.')
say('This supports the conditional role-by-inventory association. It does not independently validate the exact 21% and 40% probability declines or every earlier figure. The model’s coefficients were fitted on the reserved games alone, so this was an association replication under a fixed design, rather than a forecast test using unchanged development coefficients.')

new('5. Conclusions, limitations and applications','Evidence: identification and scope [S2, §§8,13-14]; conclusions and applications [S1].',True)
cue('Move to Conclusions and Applications in the right column. Look back at your audience for the final takeaway.')
say('The main finding is that, after adjusting for recorded context and geometry, having one rather than two challenges is associated with a relatively more negative change in fielding challenge odds than in batting challenge odds. That conditional comparison reproduced under the fixed criterion in the reserved games.')
say('There are two important limits. First, this is observational. Having one left necessarily follows a failed review, so I cannot separate the bank itself from confidence, feedback or other consequences of that earlier failure. Second, eligibility is approximate and validation comes from the same season, with recurring teams and players. The reserved games were held out from the targeted fits but had appeared in earlier aggregate summaries.')
say('The similar absolute declines also limit the strategic interpretation. A larger proportional decline does not by itself mean fielders are making better or worse decisions. To judge strategy, we would need to estimate overturn probability, the value of correcting the current call, and the future value of keeping a challenge.')
say('A useful next step would be to test a fixed model in a new season and connect request behavior to those decision values. My study describes a relative pattern in observed behavior; it does not prove that conserving the last challenge is optimal.')
cue('Pause. Finish with the sentence below, then invite questions without immediately adding more detail.')
say('The takeaway is that inventory, game context and the scale of comparison all matter when interpreting challenge decisions. Thank you - I’m happy to take questions.')

new('Two-minute version','Evidence: poster [S1]; raw/adjusted and scale results [S2, §§3-6]; frozen validation [S4].')
cue('Use this instead of the full script for a brief poster conversation. Point only to the raw/adjusted result, absolute/relative result and reserved-validation figure.')
say('Hi, I’m Aryan Moore. I studied whether having one rather than two ABS challenges remaining relates differently to review requests when a team is batting versus fielding.')
say('I analyzed about 188,000 qualifying adverse-call opportunities across 1,339 development games. Called strikes were batting opportunities and called balls were fielding opportunities. I reconstructed inventory before each decision and modeled whether a review was requested, adjusting for pitch geometry and game context.')
say('The batting comparison reverses after adjustment. Raw request rates rise slightly from 4.41% to 4.56%, but adjusted probabilities fall from 4.79% to 3.77%. Opportunities with one left occur later in games, so inning composition matters.')
say('Adjusted fielding probabilities fall from 2.76% to 1.64%. That is about a 40% proportional decline versus 21% for batting. But both absolute changes are around one percentage point. I do not establish a larger absolute defensive decline.')
say('The formal role comparison is a ratio of inventory odds ratios. Under a fixed test in 483 reserved games, it was about 0.67, with a 95% interval of 0.50 to 0.88. The entire interval is below one, meeting the validation criterion.')
say('So the evidence supports a relatively more negative conditional inventory association in fielding. It remains observational, and the validation is from the same season. It does not establish why players behave differently or whether either role is using an optimal strategy.')
note('Delivery: take a short pause after “inning composition matters” and after “around one percentage point.” If the visitor wants detail, ask which part interests them and use the full script or answers on the next two pages.')

new('If asked about the statistical methods','Evidence: model and standardization [S2, §§4-5]; inference [S2, §7]; Bayesian/smoothing/wild checks [S2, §§9-11].')
sub('“What does a ratio of odds ratios actually mean?”')
say('“Within each role, I compare the odds of requesting a review with one left versus two. Then I divide the fielding odds ratio by the batting odds ratio. A result below one means the inventory odds multiplier is smaller for fielding. It does not mean a corresponding percentage decline in probability.”')
sub('“Why logistic regression, splines and ridge?”')
say('“The outcome is request or no request, so logistic regression gives valid probabilities. Splines allow location to relate nonlinearly to requesting. Ridge stabilizes the nuisance adjustment coefficients; it is not a correction for unmeasured confounding. The focal inventory and role-by-inventory terms are unpenalized.”')
sub('“How did you get the adjusted percentages?”')
say('“For each observed opportunity, I predicted once with one left and once with two, keeping its other covariates fixed. I averaged both sets over the same opportunities within the role. That compares predictions under a common measured context mix, rather than the different raw group mixtures.”')
sub('“Why cluster the confidence intervals?”')
say('“Pitches within a game are dependent, and teams and players recur. Development intervals use the largest of the recorded game and selected two-way cluster variance candidates, with a t reference based on 30 teams. The frozen validation uses game clustering. A robust interval handles specified dependence; it does not remove model bias or confounding.”')
sub('“Did Bayesian modeling and smoothing agree?”')
say('“The Bayesian team hierarchy gave a conditional odds-ratio summary around 0.62, with a credible interval below one. The empirical smoother estimated a different, shared-target risk-ratio ratio around 0.82; its original designated test was not significant. They support a similar direction with different assumptions, targets and precision, not universal agreement.”')
sub('“What about the p-values and multiple testing?”')
say('“The later development wild-score test had a Monte Carlo p-value of 0.00025 and seven-test Holm value 0.00175. That correction covers its named family, not all earlier exploration. The reserved result is a separately fixed primary test with p about 0.005; those two p-values should not be conflated.”')

new('If asked about interpretation or study design','Evidence: sample versions and history support [S2, §§1,8]; sensitivity and validation [S2, §§12-14; S4-S5].')
sub('“Which sample size should I use?”')
say('“The cleaned development comparator has 188,046 opportunities. The earlier fit used for the descriptive probability figures has 188,289. Cleanup removed 240 identified position-player calls and three count-anomaly rows, all nonrequests. Both versions use the same 1,339 games. The reserved sample is separate: 67,743 opportunities in 483 games.”')
sub('“Why does the raw batting rate rise if the adjusted rate falls?”')
say('“The groups contain different situations. One-left batting opportunities occur at a mean inning of about 6.2 versus 4.1. Inning adjustment produces the largest change in the recorded adjustment ladder. The adjusted decline is model-based; it is not a decline directly visible in the raw overall batting rates.”')
sub('“Does the 40% decline mean defense has a bigger strategic response?”')
say('“It is a bigger proportional probability decline from a smaller baseline. The absolute declines are about 1.02 and 1.11 percentage points, and their direct difference is uncertain. Strategic response would also require information about beliefs and decision value. These percentages alone don’t establish that.”')
sub('“Was the holdout completely independent?”')
say('“It was excluded from the targeted development fits after splitting, and the test was fixed before access for this analysis. But the games had appeared in earlier aggregate summaries, both samples come from 2026, and teams recur. So I describe it as a reserved same-season test, not a historically never-seen external replication.”')
sub('“Did you keep the development coefficients fixed?”')
say('“No. Preprocessing and the model specification were fixed, then coefficients were fitted on reserved outcomes alone. Development observations were not pooled into the primary fit. The test asks whether the association reproduces, rather than scoring unchanged predictions.”')
sub('“Why can’t you conclude that scarcity caused the change?”')
say('“One left necessarily follows a failed review. Inventory is tied to prior experience, and some histories cannot occur under both banks. Recorded adjustment cannot isolate scarcity from confidence, feedback or other unobserved differences. A future causal claim would need a more credible identification design.”')

new('Rehearsal cue card and evidence','Sources are relative to /Users/aryanmoore/Documents/Classes/STC220. This script introduces no new fits, tests or research findings.')
table(['Where to point','What to say'],[
 ['Title and Context','Limited bank; successful review retains it; failed review spends one.'],
 ['Objectives and Methods','Role-by-inventory question; request per adverse original call; bank before decision.'],
 ['Model equation','Binary response; role-specific context; splines; inventory interaction.'],
 ['Location curves','Right favors reversal; two-left versus one-left predictions; pointwise bands.'],
 ['Raw/adjusted graph','Batting raw 4.41 to 4.56; adjusted 4.79 to 3.77; inning mixture matters.'],
 ['Absolute/relative graph','Batting -1.02 points / -21%; fielding -1.11 points / -40%.'],
 ['Validation graph','483 games; R about 0.67; CI 0.50-0.88; p about 0.005; upper CI below one.'],
 ['Conclusions and Applications','Relative association; similar absolute changes; no causal or optimal-policy claim.']], [155,313])
sub('Pronunciation and pacing')
note('Say ABS as “A-B-S,” ridge as “rij,” spline as “spline,” and Bayesian as “BAY-zee-un.” Read 1.02 percentage points as “one point zero two percentage points.” Read R as “the ratio,” not as a probability. After giving two numbers, pause before interpreting them.')
sub('Evidence used for the script')
note('<b>[S1]</b> Aryan Moore STC220 Research Poster Draft.pdf, December 9 version. Poster order, labels and conclusions. Visually reviewed for the study guide.')
note('<b>[S2]</b> ChallengeSides/ResearchSummary/STATISTICAL_METHODS_REPORT.md, §§1-14, and FINDINGS_AND_TAKEAWAYS.md. Completed model, probabilities, uncertainty, alternative methods and limits. The companion 29-page study guide explains these in detail.')
note('<b>[S3]</b> ChallengeSides/poster_figures/ActualRegressionCurves/METHODOLOGY_NOTE.md and scripts/compute_curves.py. Saved-fit local standardization, location orientation and curve bands.')
note('<b>[S4]</b> ChallengeSides/HoldoutValidation/pre_analysis/PROTOCOL.md and tables/development_holdout_comparison.csv. Frozen design and criterion; development R=0.639626; holdout R=0.665698, CI [0.501669,0.883360], p=0.004904.')
note('<b>[S5]</b> ChallengeSides/poster_figures/PosterReadyFigures/scripts/source_values.csv. Historical raw rates, adjusted changes, sample labels and exact poster-figure source values.')

def para(s,style):return Paragraph(s,st[style])
story=[]
for i,pg in enumerate(pages):
 if i:story.append(PageBreak())
 story.append(para(pg['title'],'TitleSpeech' if i==0 else 'HeadingSpeech'))
 for kind,data in pg['blocks']:
  if kind!='table':story.append(para(data,{'say':'Speech','cue':'CueSpeech','sub':'SubSpeech','note':'NoteSpeech'}[kind]))
  else:
   head,rows,widths=data
   t=Table([[para(str(v),'HeadCellSpeech') for v in head]]+[[para(str(v),'CellSpeech') for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
   t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf0f2')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9d9d9')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
   story.extend([t,Spacer(1,9)])
 story.append(para(pg['source'],'NoteSpeech'))

def foot(c,d):
 c.saveState();c.setFont('Times-Roman',9);c.setFillColor(colors.HexColor('#555555'))
 c.drawString(72,35,'Aryan Moore, STC 220. Oral presentation script');c.drawRightString(540,35,str(d.page));c.restoreState()
SimpleDocTemplate(str(OUT),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=50,bottomMargin=52,
 title='STC 220 oral presentation walkthrough',author='Prepared for Aryan Moore',subject='First-person poster presentation script and follow-up answers').build(story,onFirstPage=foot,onLaterPages=foot)
main='\n\n'.join(re.sub('<[^>]+>','',s) for pg in pages if pg['main'] for kind,s in pg['blocks'] if kind=='say')
short='\n\n'.join(s for kind,s in pages[6]['blocks'] if kind=='say')
(TMP/'main_spoken_script.txt').write_text(main)
print(json.dumps({'pdf':str(OUT),'planned_pages':len(pages),'main_spoken_words':len(main.split()),'main_minutes_at_130_wpm':round(len(main.split())/130,1),'short_words':len(short.split())},indent=2))
