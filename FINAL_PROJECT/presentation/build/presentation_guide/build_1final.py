"""Author final-poster learning reports from saved evidence. No statistical fits."""
from pathlib import Path
from copy import deepcopy
import re,json,hashlib
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak,Image
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[4]  # repo root
OUT=ROOT/'FINAL_PROJECT/presentation'
TMP=ROOT/'FINAL_PROJECT/presentation/build/1final'
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)

def load_authoring_content(name):
    path=ROOT/'FINAL_PROJECT/presentation/build/presentation_guide'/name
    code=path.read_text().split('def para(s,style):')[0]
    # Only the content declarations and authoring styles execute, before any build.
    code=code.replace("OUT=ROOT/'FINAL_PROJECT/presentation/earlier_versions'", "OUT=ROOT/'FINAL_PROJECT/presentation'")
    env={'__file__':str(path)}
    exec(compile(code,str(path),'exec'),env)
    return env

def block(k,s):return (k,s)
def section(title,source,blocks):return {'title':title,'source':source,'blocks':blocks}
def replace_all(pages,old,new):
    for pg in pages:
        pg['title']=pg['title'].replace(old,new)
        pg['source']=pg['source'].replace(old,new)
        pg['blocks']=[(k,v.replace(old,new) if isinstance(v,str) else v) for k,v in pg['blocks']]

env=load_authoring_content('build_guide.py')
m=deepcopy(env['pages'])
m.pop(24)  # The separate script replaces the old guide's speaking-script page.

cv1=section('Cross-validation: the actual procedure',
    'Sources: final poster [1]; saved model_complexity_cv.py, output CSVs and figure [CV]. Historical development only: 188,289 opportunities, 5,707 requests, 1,339 games.',[
    block('h','What question did this table answer?'),
    block('p','It asks how much recorded pitch geometry and context improve predictions of <b>requesting</b> a review on other development games. It does not predict whether a review succeeds, estimate a causal contribution, or re-test the reserved endpoint. The script uses the historical 188,289-row cohort and verifies that reserved game IDs are absent.'),
    block('table',(['Nested model','Terms','What is added'],[
        ['Base: role by inventory','4','Role intercepts, last, role_last'],
        ['Add pitch location','54','Geometry splines/product and edge categories, by role'],
        ['Add game state','112','Count, inning, outs, bases and score, by role'],
        ['Add other context','190','Team, hands, home, time, histories and opponent bank']], [130,50,270])),
    block('h','How five-fold game grouping works'),
    block('p','Existing game assignments divide the development games into five folds. For each fold, all of its pitches are withheld together. Each of the four models is fitted on the other four folds and predicts the withheld fold. This gives 20 fits and one out-of-fold probability per observation per model. A game never supplies both fitting and scoring rows within its fold.'),
    block('p','Encoders, numeric medians, centering/scaling and constant-column decisions are rebuilt on each training set. The spline specification and ridge rule stay fixed. No penalty or model is selected using reserved outcomes. All 20 saved fits have small accepted gradients; feature counts are 4, 54, 112 and 190 in every fold.'),
    block('h','What log loss measures'),
    block('eq','Loss_i = -[Y_i log(p_hat_i) + (1-Y_i) log(1-p_hat_i)]<br/>OOF log loss = sum Loss_i / N'),
    block('p','Lower is better. Confident wrong predictions receive a large penalty. For an actual request, predicting 1% costs -log(0.01)=4.605, while predicting 30% costs 1.204. For a nonrequest, those predictions cost 0.010 and 0.357. These examples explain the score; they are not fitted project estimates. Probabilities are clipped to [10^-15, 1-10^-15] for finite scoring.'),
    block('p','The displayed score pools all out-of-fold row losses, so opportunities receive equal weight. It is not an unweighted mean of five fold means. Game grouping limits within-game leakage, but recurring teams/players across folds and earlier development exploration remain.')])

cv2=section('Cross-validation: results and the 82% claim',
    'Sources: final poster table [1]; model_complexity_cv.csv and its game-linearization code [CV]. The confidence calculation uses a normal 1.96 reference, distinct from primary t-based inference.',[
    block('img',(str(ROOT/'FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/Model_Complexity/Model_Complexity_CV_LogLoss_Table.png'),450)),
    block('h','Reproduce the headline calculation'),
    block('eq','Location gain = 0.1342940618 - 0.0861660439 = 0.0481280179<br/>Total gain = 0.1342940618 - 0.0758677483 = 0.0584263135<br/>Location share = 0.0481280179 / 0.0584263135 = 82.37%'),
    block('p','The rounded poster claim is 82%. It is the share of the base-to-full decrease in log loss that occurs when location enters <b>first</b>. It is not 82% of decisions explained, 82% accuracy, 82% of variance explained, or a causal effect. With correlated blocks, changing their entry order can change their attributed gains.'),
    block('p','Game state adds another 0.00970294 reduction, and other context adds 0.00059535. Each displayed change is new loss minus previous loss, so negative values favor the expanded model. The saved 95% intervals for those paired changes are all below zero. “Most” does not mean the remaining blocks contribute nothing.'),
    block('h','Exactly how the change intervals were formed'),
    block('p','Let d_g be the sum, within game g, of paired new-minus-old losses and n_g its opportunities. With N total opportunities and G=1,339 games, the recorded code computes:'),
    block('eq','delta_hat = sum d_g / N<br/>U_g = (d_g - delta_hat n_g) / N<br/>SE = sqrt{[G/(G-1)] sum U_g^2}; CI = delta_hat +/- 1.96 SE'),
    block('p','Pairing uses the same held-out calls for both models. This is a game-cluster linearization of the mean score difference, treating the generated out-of-fold predictions as fixed for that calculation. It does not repeat training to capture all model-fitting or overlapping-training-fold uncertainty. It also does not establish that the inventory coefficient is causally identified.'),
    block('p','The separate reserved analysis fits the frozen 190-column specification on 483 other games and tests R. The CV table explains predictive performance within development; the reserved analysis evaluates the prespecified association in a separate sample.')])
m[9:9]=[cv1,cv2]
assert len(m)==30

replace_all(m,'Aryan Moore STC220 Research Poster Draft.pdf','Aryan Moore STC220 Final Poster - Google Slides.pdf')
replace_all(m,'Prepared December 9, 2026','Prepared December 10, 2026')
replace_all(m,'the December 9 poster [1]','the final December 9 poster [1]')
replace_all(m,'The sequence below is illustrative','The example sequence is illustrative')
replace_all(m,'location display on page 14','location display on page 16')
m[0]['title']='Final poster: exact statistical methods'
m[0]['blocks'][0]=block('p','<b>In-depth study report for Aryan Moore, STC 220</b>')
for i,(k,v) in enumerate(m[0]['blocks']):
    if k=='table':
        m[0]['blocks'][i]=block('table',(['Read for','Pages'],[
            ['Question, data, eligibility, inventory and geometry','2-6'],
            ['Logistic model, splines, ridge and cross-validation','7-11'],
            ['Odds ratios, standardization, reversal and uncertainty','12-15'],
            ['Walkthrough of the final poster result figures','16-18'],
            ['Smoothing, Bayesian analysis, tests and robustness','19-23'],
            ['Reserved-game validation and interpretation limits','24-26'],
            ['Likely questions and statistical vocabulary','27-28'],
            ['Exact project sources and related reading','29-30']], [350,100]))
    if isinstance(v,str) and 'This is a learning report' in v:
        m[0]['blocks'][i]=block('p','This report follows the <b>final</b> poster, including its new cross-validation table. Equations are explained in words and illustrative examples are labeled. The separate presentation script in this folder supplies the spoken walkthrough. Source numbers refer to pages 29-30.')
for i,pg in enumerate(m):
    if i:pg['title']=str(i+1)+'. '+re.sub(r'^\d+\.\s*','',pg['title'])

# Explicitly map each final-poster output to the population actually used.
for i,(k,v) in enumerate(m[2]['blocks']):
    if isinstance(v,str) and v.startswith('The poster’s Methods text gives'):
        m[2]['blocks'][i]=block('p','The final poster’s Methods text gives 188,046 opportunities: the cleaned matched sample used for the frozen holdout comparison. Its raw rates, adjusted probabilities, location curves <b>and cross-validation table</b> instead use the historical 188,289-row cohort. Cleanup removed 240 additionally identified position-player calls and three known count-anomaly rows, all nonrequests. These reports label each population instead of implying every panel shares one exact denominator.')

registry=next(pg for pg in m if pg['title'].endswith('Project source registry'))
for i,(k,v) in enumerate(registry['blocks']):
    if isinstance(v,str) and v.startswith('<b>[1] Poster.'):
        registry['blocks'][i]=block('p','<b>[1] Final poster.</b> Aryan Moore STC220 Final Poster - Google Slides.pdf, December 9 final export. All major panels were visually checked, including its added nested-model cross-validation table.')
registry['blocks'].insert(12,block('p','<b>[CV] Final-poster predictive check.</b> ChallengeSides/poster_figures/PosterReadyFigures/scripts/model_complexity_cv.py, model_complexity_cv.csv and model_complexity_cv_fits.csv; Model_Complexity/Model_Complexity_CV_LogLoss_Table.png. These record the 20 game-fold fits, exact pooled losses, paired intervals and the 82% calculation.'))

# Add a concise predictive interpretation answer without enlarging the dense FAQ.
faq=next(pg for pg in m if pg['title'].endswith('Likely questions and direct answers'))
for i,(k,v) in enumerate(faq['blocks']):
    if isinstance(v,str) and 'Neither. The specification and preprocessing were fixed' in v:
        faq['blocks'][i]=block('p','“The final poster has two checks. Five-fold game CV evaluates request predictions within development. The reserved test fixes preprocessing/specification, then fits coefficients on 483 reserved games to test the interaction. It is a same-season association replication, not a new-season forecast test.”')

guide_styles=env['styles']

def render_methods():
    story=[]
    for i,pg in enumerate(m):
        if i:story.append(PageBreak())
        story.append(Paragraph(pg['title'],guide_styles['GuideTitle' if i==0 else 'GuideH']))
        for k,v in pg['blocks']:
            if k in ('p','h','eq'):
                style={'p':'BodyGuide','h':'GuideSub','eq':'EquationGuide'}[k]
                if pg['title'].endswith('Project source registry') and k=='p':style='RegistryGuide'
                story.append(Paragraph(v,guide_styles[style]))
            elif k=='img':
                path,w=v;iw,ih=ImageReader(path).getSize()
                story.extend([Image(path,width=w,height=w*ih/iw),Spacer(1,9)])
            elif k=='table':
                heads,rows,widths=v
                cells=[[Paragraph(str(x),guide_styles['CellHeadGuide']) for x in heads]]+[[Paragraph(str(x),guide_styles['CellGuide']) for x in row] for row in rows]
                t=Table(cells,colWidths=widths or [450/len(heads)]*len(heads),hAlign='LEFT',repeatRows=1)
                t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9edf0')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9d9d9')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
                story.extend([t,Spacer(1,9)])
        story.append(Paragraph(pg['source'],guide_styles['SourceGuide']))
    def footer(c,d):
        c.saveState();c.setFont('Times-Roman',9);c.setFillColor(colors.HexColor('#555555'));c.drawString(72,35,'Aryan Moore, STC 220. Final-poster statistical methods');c.drawRightString(540,35,str(d.page));c.restoreState()
    path=OUT/'01_Exact_Statistical_Methods.pdf'
    SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=50,bottomMargin=53,title='Final poster: exact statistical methods',author='Prepared for Aryan Moore',subject='Methods, cross-validation, inference and results for the final STC 220 poster').build(story,onFirstPage=footer,onLaterPages=footer)
    return path

se=load_authoring_content('build_oral_script.py')
s=deepcopy(se['pages'])
replace_all(s,'Aryan Moore STC220 Research Poster Draft.pdf','Aryan Moore STC220 Final Poster - Google Slides.pdf')
replace_all(s,'December 9, 2026. Based','December 10, 2026. Based')
replace_all(s,'Title and Context','Title and Motivation')
replace_all(s,'Context and Objectives sections','Motivation section')
replace_all(s,'Objectives and Methods','Research question and Methods')
replace_all(s,'The companion 29-page study guide','The companion methods report')
replace_all(s,'the exact sample-version distinction is explained on page 9','the exact sample-version distinction is explained on page 10')
replace_all(s,'The exact sample-version distinction is explained on page 9','The exact sample-version distinction is explained on page 10')
s[0]['title']='Final poster: presentation script'
s[0]['source']='Prepared for Aryan Moore, December 10, 2026. Based on the final poster and completed analyses listed on page 12.'
s[0]['blocks'][0]=block('say','<b>A spoken walkthrough of “How ABS Inventory Relates to MLB Challenge Decisions”</b>')
for i,(k,v) in enumerate(s[0]['blocks']):
    if k=='say' and v.startswith('Regular black text'):
        s[0]['blocks'][i]=block('say','Regular black text on pages 2-7 is the main spoken script. Gray italic lines are delivery instructions; do not read those aloud. Small source and rehearsal notes are for preparation. This version includes the cross-validation table added to the final poster.')
    elif k=='say' and v.startswith('Read pages 2-6'):
        s[0]['blocks'][i]=block('say','Read pages 2-7 once while pointing at the final poster. Then use only the route on page 12 and tell the story in your own words. Slow down for the meaning of the 82% predictive improvement, the batting reversal and the absolute-versus-relative distinction.')
    elif k=='table':
        s[0]['blocks'][i]=block('table',(['Part','Use'],[
            ['Pages 2-7: full presentation','Roughly 10-12 minutes with pauses; estimate at normal speaking pace.'],
            ['Page 8: short version','About two minutes for a brief poster conversation.'],
            ['Pages 9-11: follow-up answers','Statistical methods, study design and the new cross-validation table.'],
            ['Page 12: cue card and sources','Pointing order, key numbers and exact evidence.']], [180,288]))

# A single full-script page explains model + CV; the next explains curves + R.
s[2]=section('2. Model and predictive performance',
    'Evidence: logistic design and penalty [S2, §4]; final-poster model-complexity check [S6]. Prediction scores are historical-development results, separate from the reserved R test.',[
    block('cue','Point to the equation at the bottom left. Explain what it estimates before discussing its symbols.'),
    block('say','I used logistic regression because the outcome is binary: a challenge was requested or it wasn’t. The model predicts that probability using inventory, role and their interaction, alongside pitch geometry and game context.'),
    block('say','The interaction asks whether the one-versus-two inventory association differs between batting and fielding. Other contextual relationships also differ by role. The model includes count, inning, outs, baserunners, score, team, handedness, season time and prior histories. Splines let location have a curved relationship, and ridge stabilizes the adjustment coefficients.'),
    block('cue','Point to the model-fit table at the bottom left. Trace Base, + Location, + Game state, then + Other context.'),
    block('say','This table asks a predictive question: how much do those adjustment blocks improve predictions on other development games? I used five-fold cross-validation grouped by game, so a game’s pitches are withheld together. For each fold, the models and preprocessing are fitted using the other four folds and then scored on the withheld games.'),
    block('say','Lower log loss means better probability predictions. The base score is about 0.1343. Adding location lowers it to 0.0862, game state lowers it to 0.0765, and the full model reaches 0.0759. Location therefore accounts for about 82% of the total improvement in this order of adding predictors.'),
    block('say','That is not 82% accuracy or 82% of behavior explained. It shows that location supplies most of the measured predictive gain in this comparison. The other blocks add smaller gains. This check uses development games; it is separate from the reserved association test I’ll show later.')])
curves=section('3. Location curves and the role comparison',
    'Evidence: exact location display [S3]; role interaction [S2, §§4-5,7]. These are predictions from the saved historical-development model.',[
    block('cue','Move to the location panels at the top of the middle column. Explain the axes before tracing the curves.'),
    block('say','These curves show fitted challenge probabilities near different pitch locations. Zero marks the reconstructed strike-zone boundary. Moving right makes the geometry more favorable for overturning the original call: outside the zone after a called strike, but inside the zone after a called ball.'),
    block('say','The solid line is two challenges left and the dashed line is one. Each pair averages predictions over the same real pitches near that location, changing only inventory. The one-left curve is lower in both panels. The shaded bands show pointwise 95% uncertainty under the development analysis.'),
    block('cue','Point to the odds-ratio definitions and boxed ratio immediately below the curves.'),
    block('say','To compare roles formally, I used the ratio of odds ratios. First I compare one-versus-two challenge-request odds within each role. Then I divide the fielding odds ratio by the batting odds ratio. A value of one means those two inventory odds associations are the same. A value below one means the association is more downward for fielding.'),
    block('say','This ratio is the primary statistical comparison. It is different from a difference in probability, or from the proportional probability declines shown in the results. That distinction matters when we interpret the next two figures.'),
    block('note','Algebra if asked: OR_batting = exp(beta); OR_fielding = exp(beta + gamma); R = exp(gamma). Curves use local averaging with fixed kernel weights; their bands are pointwise rather than simultaneous.')])
curves['main']=True
s[2]['main']=True
s.insert(3,curves)
# Renumber only the five numbered original full-script section titles.
for i,pg in enumerate(s):
    if pg.get('main'):pg['title']=str(i)+'. '+re.sub(r'^\d+\.\s*','',pg['title'])

cvqa=section('If asked about cross-validation',
    'Evidence: final poster [S1]; exact game-fold design, paired losses, 20 saved fits and reported table [S6].',[
    block('sub','“What does the 82% actually measure?”'),
    block('say','“It is the location-step decrease in out-of-fold log loss divided by the full base-to-final decrease. The exact gains are about 0.04813 and 0.05843, so the share is 82.37%. It depends on entering location first. It is not explained variance, classification accuracy or a causal contribution.”'),
    block('sub','“What does out-of-fold mean?”'),
    block('say','“Each game is assigned to one of five folds. Its probability predictions come from a model fitted on the other four folds. A game does not contribute fitting pitches to the model used to score that game. Encoders, medians and scales are also fitted within training folds.”'),
    block('sub','“Why not report accuracy?”'),
    block('say','“Requests are rare, so predicting no challenge almost everywhere could look accurate while saying little. Log loss evaluates the actual probabilities and penalizes confident mistakes. Lower is better.”'),
    block('sub','“How were the confidence intervals for improvements obtained?”'),
    block('say','“Each model is scored on the same withheld calls. I take the paired new-minus-old loss difference, aggregate it by game, and use the recorded game-cluster linearization with a normal reference. The intervals do not repeat every model fit to capture all training uncertainty.”'),
    block('sub','“Does good prediction establish that the inventory result is valid?”'),
    block('say','“It supports the usefulness of the measured predictors, but does not eliminate confounding or impossible matched histories. That is why I keep predictive performance separate from the interaction test and causal interpretation.”'),
    block('sub','“Is this the same as the 483-game validation?”'),
    block('say','“No. The CV table compares prediction models within the historical 1,339 development games. The reserved analysis fits the frozen design on 483 different games and tests whether the entire interval for the role-by-inventory odds-ratio ratio falls below one.”')])
s.insert(-1,cvqa)
assert len(s)==12

# Bring the brief version and remaining notes into line with the new final panel.
short=next(pg for pg in s if pg['title']=='Two-minute version')
short['blocks'][0]=block('cue','Use this for a brief poster conversation. Indicate the model-fit table, then the raw/adjusted, absolute/relative and reserved-validation results as you mention each.')
short['blocks'].insert(3,block('say','Five-fold cross-validation grouped by game showed that adding location accounted for about 82% of the base-to-full improvement in log loss. That is a predictive improvement in this model sequence, not 82% of behavior explained.'))
for i,(k,v) in enumerate(short['blocks']):
    if k=='note' and 'next two pages' in v:
        short['blocks'][i]=block('note','Pause after “inning composition matters” and “around one percentage point.” For a longer conversation, use the full script or follow-up answers on pages 9-11.')
qa=next(pg for pg in s if pg['title']=='If asked about interpretation or study design')
for i,(k,v) in enumerate(qa['blocks']):
    if k=='say' and v.startswith('“The cleaned development comparator'):
        qa['blocks'][i]=block('say','“The cleaned development comparator has 188,046 opportunities. The probability figures, location curves and new CV table use the earlier 188,289-row sample. Cleanup removed 240 identified position-player calls and three count-anomaly rows, all nonrequests. Both use 1,339 games. Reserved validation has 67,743 opportunities in 483 games.”')
card=s[-1]
for i,(k,v) in enumerate(card['blocks']):
    if k=='table':
        heads,rows,widths=v
        rows[0][0]='Title and Motivation'
        rows[1][0]='Question and Methods'
        rows.insert(3,['Cross-validation table','Game-grouped folds; lower log loss better; location supplies 82% of gain in this block order.'])
    if isinstance(v,str) and v.startswith('<b>[S1]'):
        card['blocks'][i]=block('note','<b>[S1]</b> Aryan Moore STC220 Final Poster - Google Slides.pdf, December 9 final export. Includes the added cross-validation table and revised explanations.')
    if isinstance(v,str) and v.startswith('Say ABS'):
        card['blocks'][i]=block('note','Say ABS as “A-B-S,” ridge as “rij,” and spline to rhyme with “line.” Read 1.02 percentage points as “one point zero two percentage points.” Say “the ratio” for R, and pause after giving paired numbers.')
card['blocks'].append(block('note','<b>[S6]</b> ChallengeSides/poster_figures/PosterReadyFigures/scripts/model_complexity_cv.py, model_complexity_cv.csv and model_complexity_cv_fits.csv. Exact nested specifications, five game folds, 20 fits, pooled log losses and paired change intervals.'))
for pg in s:
    for i,(k,v) in enumerate(pg['blocks']):
        if isinstance(v,str) and 'companion methods report explains these in detail' in v:
            pg['blocks'][i]=(k,v.replace('The companion methods report explains these in detail.','The companion report in this folder explains these in detail.'))

speech_styles=se['st']
def render_script():
    story=[]
    for i,pg in enumerate(s):
        if i:story.append(PageBreak())
        story.append(Paragraph(pg['title'],speech_styles['TitleSpeech' if i==0 else 'HeadingSpeech']))
        for k,v in pg['blocks']:
            if k!='table':story.append(Paragraph(v,speech_styles[{'say':'Speech','cue':'CueSpeech','sub':'SubSpeech','note':'NoteSpeech'}[k]]))
            else:
                heads,rows,widths=v
                t=Table([[Paragraph(str(v),speech_styles['HeadCellSpeech']) for v in heads]]+[[Paragraph(str(v),speech_styles['CellSpeech']) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
                t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf0f2')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9d9d9')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
                story.extend([t,Spacer(1,9)])
        story.append(Paragraph(pg['source'],speech_styles['NoteSpeech']))
    def footer(c,d):
        c.saveState();c.setFont('Times-Roman',9);c.setFillColor(colors.HexColor('#555555'));c.drawString(72,35,'Aryan Moore, STC 220. Final-poster presentation script');c.drawRightString(540,35,str(d.page));c.restoreState()
    path=OUT/'02_Presentation_Script.pdf'
    SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=50,bottomMargin=52,title='Final poster: presentation script',author='Prepared for Aryan Moore',subject='First-person final-poster presentation, CV walkthrough and follow-up answers').build(story,onFirstPage=footer,onLaterPages=footer)
    return path

def flatten(pages):
    parts=[]
    for pg in pages:
        parts.append(pg['title'])
        for k,v in pg['blocks']:
            if isinstance(v,str):parts.append(re.sub('<[^>]+>','',v.replace('<br/>','\n')))
            elif k=='table':
                head,rows,_=v;parts.append(' / '.join(head));parts.extend(' / '.join(map(str,row)) for row in rows)
        parts.append(pg['source'])
    return '\n\n'.join(parts)

pdfs=[render_methods(),render_script()]
(TMP/'methods_text.txt').write_text(flatten(m))
(TMP/'script_text.txt').write_text(flatten(s))
spoken=' '.join(re.sub('<[^>]+>','',v) for pg in s if pg.get('main') for k,v in pg['blocks'] if k=='say')
(TMP/'main_spoken_script.txt').write_text(spoken)
print(json.dumps({'pdfs':[str(p) for p in pdfs],'methods_planned_pages':len(m),'script_planned_pages':len(s),'main_script_words':len(spoken.split()),'minutes_at_130_wpm':round(len(spoken.split())/130,1)},indent=2))
