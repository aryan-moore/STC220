from pathlib import Path
import os, json, html, re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[4]  # repo root
OUT=ROOT/'FINAL_PROJECT/presentation/earlier_versions'
OUT.mkdir(parents=True, exist_ok=True)
TMP=ROOT/'FINAL_PROJECT/presentation/build/presentation_guide'
PDF=OUT/'Aryan_Moore_STC220_Poster_Study_Guide.pdf'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyGuide',fontName='Times-Roman',fontSize=11.2,leading=14.5,spaceAfter=7))
styles.add(ParagraphStyle(name='GuideTitle',fontName='Times-Bold',fontSize=23,leading=27,spaceAfter=13))
styles.add(ParagraphStyle(name='GuideH',fontName='Times-Bold',fontSize=17,leading=20,spaceAfter=12))
styles.add(ParagraphStyle(name='GuideSub',fontName='Times-Bold',fontSize=12.1,leading=15,spaceBefore=6,spaceAfter=5,keepWithNext=True))
styles.add(ParagraphStyle(name='EquationGuide',fontName='Times-Italic',fontSize=11.2,leading=15,spaceBefore=5,spaceAfter=9,leftIndent=12))
styles.add(ParagraphStyle(name='SourceGuide',fontName='Times-Roman',fontSize=8.5,leading=11,spaceBefore=7,spaceAfter=4,textColor=colors.HexColor('#454545')))
styles.add(ParagraphStyle(name='CellGuide',fontName='Times-Roman',fontSize=10,leading=12.3,spaceAfter=0))
styles.add(ParagraphStyle(name='CellHeadGuide',fontName='Times-Bold',fontSize=10,leading=12.3,spaceAfter=0))
styles.add(ParagraphStyle(name='RegistryGuide',fontName='Times-Roman',fontSize=9.6,leading=12,spaceAfter=6))
pages=[]
def page(title,source=''):
    p={'title':title,'source':source,'blocks':[]};pages.append(p);return p
def p(t): pages[-1]['blocks'].append(('p',t))
def h(t): pages[-1]['blocks'].append(('h',t))
def eq(t): pages[-1]['blocks'].append(('eq',t))
def table(headers,rows,widths=None):pages[-1]['blocks'].append(('table',(headers,rows,widths)))
def img(path,width=450):pages[-1]['blocks'].append(('img',(str(ROOT/'FINAL_PROJECT'/path),width)))

page('Understanding your ABS research poster','Basis: the December 9 poster [1], completed ChallengeSides methods and results [2-4], and saved code. Prepared December 9, 2026. No new statistical fits or tests were conducted for this guide.')
p('<b>Presentation study guide for Aryan Moore, STC 220</b>')
p('Your project asks whether having one rather than two ABS challenges remaining is associated with a different change in challenge-request behavior when a team is batting versus fielding. The strongest result is a model-adjusted <b>relative comparison between roles</b>, which also met a fixed validation criterion in 483 reserved games.')
p('In the development analysis, adjusted request probabilities fall from 4.79% to 3.77% for batting and from 2.76% to 1.64% for fielding. Those are about 21% and 40% proportional reductions, but both are close to a one-percentage-point absolute reduction. The raw batting rate actually rises slightly. Understanding these three statements together is the heart of presenting this poster accurately.')
h('How to use this guide')
table(['Read for','Pages'],[
 ['The question, data, eligibility, inventory and geometry','2-6'],
 ['Logistic regression, splines, ridge, interactions and probabilities','7-12'],
 ['Confidence intervals and every main poster result figure','13-16'],
 ['Smoothing, Bayesian modeling, tests and robustness','17-21'],
 ['What the reserved-game validation did and did not test','22-23'],
 ['Causal limits, speaking script, questions and vocabulary','24-27'],
 ['Exact project sources and external reading','28-29']], [350,100])
h('One sentence to keep in mind')
p('“After adjusting for recorded game context and pitch geometry, the one-versus-two inventory association was relatively more negative in fielding than batting; that conditional odds-ratio comparison reproduced in the reserved games.”')
p('This is a learning report, not a replacement poster or a new research paper. Equations are explained in words, and illustrative calculations are labeled. Source numbers refer to the registry on pages 28-29.')

page('2. The research question and study design','Sources: poster [1]; methods [2, §§1-2,14]; findings [3, A-B]; official MLB/Savant background [15-17].')
h('What is the baseball problem?')
p('A team has a limited challenge bank shared between its batting and fielding decisions. An unsuccessful review spends a challenge; an overturned call preserves it. Saving the last challenge may matter because future calls could be more valuable. The question is whether the observed inventory relationship differs by role after accounting for the situations in which opportunities arise.')
p('MLB introduced the challenge format for 2026. Batters and pitchers/catchers initiate reviews. Our study restricts attention to innings 1-9, so it does not model the extra-inning inventory provisions. The human umpire makes the original call; automated review can change it. [15-16]')
h('What exactly is one observation?')
p('One row is a retained <b>original adverse called pitch</b>: a called strike for the batting side, or a called ball for the fielding side, with one or two challenges available. We observe whether the eligible side requests review. The outcome Y is 1 for a request and 0 for a nonrequest. Both successful and unsuccessful requests count as Y=1.')
table(['Quantity','Meaning in this project'],[
 ['Outcome','Whether a review was requested'],
 ['Exposure','One challenge remaining versus two, before the decision'],
 ['Role','Batting after a called strike; fielding after a called ball'],
 ['Adjustment variables','Recorded geometry, count, game context, team and prior histories'],
 ['Primary estimand','Fielding inventory odds ratio divided by batting inventory odds ratio']], [115,335])
h('What kind of research is this?')
p('It is an observational analysis of recorded decisions. Inventory was not randomly assigned. “Controlling for” variables means including their modeled relationships; it does not mean we experimentally held everything constant. We study <b>request propensity</b>, not directly perception, overturn accuracy, run value, or optimal strategy.')
p('A lower adjusted request probability with one left is consistent with greater selectivity, but it does not by itself reveal why players behaved that way. The earlier failed review that produced the smaller bank may also matter.')

page('3. The samples and the poster’s numbers','Sources: [2, §§1,3,13]; sample and result ledgers [4-6]; exact figure values [12].')
table(['Analysis population','Games','Calls','Requests'],[
 ['Historical development','1,339','188,289','5,707'],
 ['Cleaned matched development','1,339','188,046','5,707'],
 ['Reserved validation','483','67,743','2,099']], [210,65,90,85])
p('The first two rows are versions of the <b>same development sample</b>. Do not add them. The original split also contained 603 training games used in earlier work; those are not another validation sample for this poster. Development covers the 2026 regular-season period recorded in the project, March 26 through September 27.')
h('A small version distinction you should know')
p('The poster’s Methods text gives 188,046 opportunities. That is the cleaned matched sample prepared for the frozen holdout comparison. Its raw rates, adjusted probability summaries and location curves instead use the historical 188,289-opportunity analysis. Cleanup removed 240 additionally identified position-player calls and three known count-anomaly rows, all nonrequests.')
p('The cleaned development interaction estimate is 0.639626; the historical estimate is 0.643458. Both round to about 0.64, but their confidence intervals also use different uncertainty conventions. The guide preserves those labels rather than treating all figures as outputs from one identical analysis.')
h('Historical observed groups')
table(['Role and inventory','Requests / opportunities','Raw rate'],[
 ['Batting, two left','1,849 / 41,936','4.409%'],
 ['Batting, one left','755 / 16,567','4.557%'],
 ['Fielding, two left','2,357 / 92,465','2.549%'],
 ['Fielding, one left','746 / 37,321','1.999%']], [160,190,100])
p('Historical fielding requests include 3,006 catcher requests and 97 pitcher requests. “Fielding” is therefore broader than “catcher.” The role denominators are different because called balls and called strikes occur at different frequencies and locations.')
p('<b>Answer if asked about the sample count:</b> “The cleaned development comparison has 188,046 opportunities. Some descriptive figures retain the earlier 188,289-opportunity fit; the 243 removed rows were all nonrequests.”')

page('4. From raw records to eligible opportunities','Sources: [2, §2]; frozen eligibility protocol and pipeline [5]; saved sample funnels [6]; official definition [17].')
p('The underlying records came from the local MLB.sqlite database and saved Statcast/review caches. Pitch and review records are linked using the game ID, plate-appearance number and pitch number. A unique key prevents one review from duplicating rows or inflating a denominator.')
table(['Development filter stage','Records','Requests'],[
 ['All stored events','395,843','5,831'],
 ['Regulation innings','390,457','5,708'],
 ['Ordinary original called pitches after upstream screening','202,636','5,708'],
 ['Usable geometry','202,533','5,707'],
 ['Own inventory one or two: historical sample','188,289','5,707'],
 ['Remove additionally identified position-player calls','188,049','5,707'],
 ['Remove three known count-anomaly keys','188,046','5,707']], [300,75,75])
p('Stored events are not all ordinary delivered pitches. The retained analysis excludes swings, automatic calls, pitchouts, extras, unusable geometry and exhausted-bank observations. A team with zero challenges cannot make the same decision, so those calls are not coded as voluntary nonrequests.')
h('Why restore the original call?')
p('A saved pitch description may reflect the corrected call after a successful review. A batter who overturns a strike would then appear to have challenged a ball. The pipeline restores the original human call from the review ledger <b>before</b> assigning batting or fielding opportunity status. This prevents the outcome of a review from changing its own denominator.')
h('Why call eligibility a proxy?')
p('Official Savant definitions exclude position-player pitching and technical ABS unavailability. The study screens for position players and checks recorded opportunities, but cannot certify every outage or historical roster exception. Missing essential location or zone bounds are excluded, not filled in to manufacture eligibility. This leaves a measurable opportunity proxy, not a complete legal-opportunity census. [17]')
p('The identity correction distinguishes 240 position-player calls from 80 genuine-pitcher calls caught by a low-speed screen. Two requests occurred among those genuine-pitcher calls. Low velocity alone therefore was not a reliable exclusion rule.')

page('5. Reconstructing inventory without leakage','Sources: methods [2, §2]; inventory/history protocol and code [5,7]. The example sequence is illustrative, not an observed game.')
p('Inventory must be measured immediately <b>before</b> the current decision. Each team starts regulation with two. Reviews are replayed in game, plate-appearance and pitch order. Batting and fielding draw on the same team bank.')
eq('Bank after a pitch = bank before it - 1{an unsuccessful review occurred}.')
table(['Example event','Bank before','Bank after'],[
 ['No review requested','2','2'],
 ['Batter requests; call is overturned','2','2'],
 ['Catcher requests; original call stands','2','1'],
 ['Later batter opportunity; no request','1','1'],
 ['Pitcher requests; call stands','1','0']], [300,75,75])
p('The first unsuccessful review belongs in the two-left group because the team had two when it chose to challenge. The next unsuccessful review belongs in the one-left group. Reducing inventory before classifying the current request would make the exposure depend on its own outcome.')
h('Prior histories also have to be genuinely prior')
p('The model uses earlier own and opponent successful reviews, earlier opportunities, and the opportunity gap since the last own review. These are formed from strictly earlier pitch keys. Current review outcomes and future events cannot enter current predictors. Review records outside geometry eligibility can still matter for the team’s inventory and prior-success history.')
p('The inherited gap is -1 before any own review, then transformed with log[1+max(gap,0)]. This makes the transformed value the same for “never reviewed” and a zero gap. It is a limitation of the retained coding, not an extra indicator that perfectly distinguishes those histories.')
h('Why inventory is intrinsically hard to interpret causally')
p('Within regulation, two left means zero prior failed reviews; one left means exactly one. A failed review can affect confidence or behavior as well as the bank. Adding prior failures as a control cannot independently separate these two things: failure count mechanically determines inventory. Including review totals plus successes would similarly encode the exposure.')
p('The reconstruction was checked against independent rebuilds and sequence checks. Correct chronology supports label accuracy; it cannot make resource scarcity randomly assigned.')

page('6. Measuring where a pitch was','Sources: geometry specification [2, §4; 5,7]; location-curve note [8]; public Statcast field definitions [18].')
p('A pitch’s location strongly relates to whether players challenge. Comparing inventory groups without geometry could confuse different pitches with different decisions. The project reconstructs a zone using a 17-inch-wide rectangle, recorded lower/upper batter zone bounds, and a modeled ball radius of 1.45 inches.')
h('Signed distance and ball contact')
p('The center of a ball can lie outside the rectangle while the ball’s edge still touches it. The boundary is therefore expanded by the ball radius, with rounded corners. Distances are calculated in inches. Let plate_x and plate_z be recorded coordinates in feet, and bottom/top the zone bounds:')
eq('u = 12 |plate_x| - 8.5<br/>v = 12 max(bottom - plate_z, plate_z - top)<br/>d = sqrt[max(u,0)<super>2</super> + max(v,0)<super>2</super>] + min[max(u,v),0] - 1.45')
p('The first distance term handles points outside a side or corner. At corners, Euclidean distance matters: using just the nearest horizontal or vertical distance would misclassify some balls. The min term supplies a negative distance inside the rectangle. Subtracting the radius moves the zero boundary to modeled ball contact.')
table(['Role','Challenger-oriented margin M','Positive M means'],[
 ['Batting after strike','M = d','Outside the reconstructed zone; reversal looks favorable'],
 ['Fielding after ball','M = -d','Inside the reconstructed zone; reversal looks favorable']], [105,115,230])
p('Zero is the reconstructed boundary. Positive always favors the side that could challenge, but physical inside/outside directions reverse between roles. This is why the poster has different physical labels under the two panels.')
h('More than one location variable')
p('Horizontal position is normalized to the plate half-width and mirrored by batter stance. Vertical position is (plate_z-bottom)/(top-bottom), so 0 and 1 mark the reported bottom and top. The model also includes an x-by-z product and nearest-edge category. These describe where a pitch sits, beyond its distance from any boundary.')
p('This is recorded/reconstructed geometry, not the player’s private visual impression or an official ABS ruling for an unreviewed pitch. Measurement and zone-definition errors remain possible.')

page('7. Logistic regression from the ground up','Sources for the fitted model: [2, §4; 7]. The numerical example here teaches the link function and is not a fitted project result.')
h('Why this kind of regression?')
p('The response is binary: request or no request. Ordinary linear regression can produce probabilities below 0 or above 1. Logistic regression first models an unrestricted numerical score eta, then converts it to a valid probability:')
eq('p = logistic(eta) = 1 / [1 + exp(-eta)]<br/>odds = p / (1-p)<br/>logit(p) = log[p/(1-p)] = eta')
p('A 4% probability means 4 requests per 100 opportunities on average. Its odds are 0.04/0.96 = 0.04167, or about one request for every 24 nonrequests. Odds are not probabilities; the distinction grows when probabilities are large.')
h('How coefficients work')
p('If a binary predictor adds beta to eta, it multiplies the odds by exp(beta). For example, starting at p=0.04 and applying an odds ratio of 0.70 gives new odds 0.70 x 0.04167 = 0.02917. Converting back gives p=0.02917/1.02917 = 2.83%. The odds fall 30%, while probability falls about 29.2%.')
h('How the model learns')
p('For a request, the Bernoulli likelihood contributes p; for a nonrequest, it contributes 1-p. The fit finds coefficients that make the observed sequence plausible, subject to the ridge penalty explained on page 9. It uses every retained nonrequest as well as each request. That denominator is essential.')
eq('Likelihood contribution = p<super>Y</super>(1-p)<super>1-Y</super><br/>Negative log likelihood = sum[log(1+exp(eta)) - Y eta]')
p('A fitted probability is an estimated average for opportunities with those modeled attributes. It is not a claim that a player internally calculated that number. A high probability means requesting was relatively common in similar modeled contexts; it does not mean the call was certainly wrong.')
h('What adjustment means here')
p('The model estimates an inventory association while including recorded location and game-context terms. It does not match every one-left pitch to a single identical two-left pitch. Where contexts are sparse or histories infeasible, the comparison relies more heavily on the assumed regression structure.')

page('8. The exact primary model','Sources: full specification [2, §4]; frozen design and penalty protocol [5]; executable design [7].')
eq('logit(p_i) = alpha_role + f_role(X_i) + beta L_i + gamma L_i D_i')
table(['Symbol','Meaning'],[
 ['p_i','Probability of requesting review on opportunity i'],
 ['L_i','1 with one challenge left; 0 with two left'],
 ['D_i','1 for fielding; 0 for batting'],
 ['alpha_role','A separate baseline intercept for each role'],
 ['f_role(X_i)','Recorded geometry/context relationships, allowed to differ by role'],
 ['beta','One-versus-two change in batting log odds'],
 ['gamma','Additional inventory change for fielding; primary interaction']], [95,355])
h('What went into X?')
p('<b>Geometry:</b> cubic spline bases for oriented margin, mirrored normalized horizontal position, and normalized height; their x-by-z product; and edge category (corner, inside, outside, above, below).')
p('<b>Categorical context:</b> ball-strike count, inning, outs, occupied-base pattern, eligible team, batter stance and pitcher hand. Categories are represented by indicator columns relative to reference levels, rather than assuming, for example, a linear count effect.')
p('<b>Numeric context:</b> home indicator, the eligible team’s score differential clipped to -5 through +5, and continuous days since March 25 divided by 100. Opponent one-left and exhausted-bank indicators are included.')
p('<b>Strictly prior histories:</b> own successes, opponent successes, earlier opportunities and the gap since the last own review. The history variables use log[1+max(value,0)], reducing the leverage of large counts.')
h('Why separate context functions by role?')
p('A full count or a pitch below the zone may relate differently to batter and catcher/pitcher behavior. Role-specific nuisance terms allow that flexibility instead of forcing both roles to share all contextual slopes. There are 190 retained design columns in the primary specification. That count includes the basis functions and indicator columns, not 190 unrelated raw measurements.')
p('Individual participant intercepts are an added sensitivity, not part of this main model. The exact primary design contains two intercepts and two role-specific opponent-exhausted columns without penalty, as well as the unpenalized L and L-by-D terms. Other retained nuisance coefficients have ridge penalty 1.')

page('9. Splines, ridge and numerical fitting','Sources: model and optimizer [2, §4; 5,7]. No smoothing parameter or penalty was selected anew for this report.')
h('Splines let location have a curved relationship')
p('A straight-line location effect would assume each extra inch changes log odds equally everywhere. That is restrictive near a strike-zone boundary. A cubic B-spline expresses a smooth curve as a weighted sum of basis functions, with pieces joined at fixed knots. Fitting their coefficients determines the curve; a knot is not a separate category or a jump in probability.')
table(['Variable','Interior knots','Clipping bounds'],[
 ['Margin, inches','-3, -1, 0, 1, 3','-12 to 12'],
 ['Normalized horizontal position','-1, 0, 1','-2.5 to 2.5'],
 ['Normalized vertical position','0, 0.5, 1','-0.75 to 1.75']], [170,160,120])
p('Clipping limits extreme tails before constructing the bases. It stabilizes the fit but assumes no further change in that particular component beyond its bound. The model is flexible, not assumption-free. The primary inventory log-odds shifts remain constant within each role; it does not need an inventory-by-location interaction to produce different-looking probability gaps.')
h('Ridge stabilizes the nuisance adjustment')
eq('Objective(b) = sum[log(1+exp(x_i b)) - Y_i x_i b] + (1/2) sum lambda_j b_j<super>2</super>')
p('The penalty discourages large coefficients, especially when spline or categorical columns are correlated or sparse. Penalized columns are centered and scaled using the fitting design. Focal inventory coefficients are unpenalized. Penalty 1 refers to the <b>summed</b> loss convention; it is not interchangeable with penalty 1 added to an average loss. No cross-validation penalty search selected this primary fit.')
h('How optimization was checked')
p('Newton steps use the gradient and penalized Hessian H = X′WX + P, where W has p_i(1-p_i) on its diagonal and P contains penalties. A line search prevents an oversized step from worsening the objective. The rule allows 60 iterations and requires maximum score gradient below 0.0002.')
p('The historical primary maximum gradient was about 5.08 x 10<super>-8</super>. The holdout was about 1.08 x 10<super>-8</super>. Independent optimization and derivative checks support numerical correctness. A converged answer can still be scientifically biased if the data or conditional mean model are inadequate.')

page('10. Deriving the ratio of odds ratios','Sources: conditional estimates and scale reconciliation [2, §§4-5; 4,9]. The 5% example is illustrative.')
p('The interaction term is the core of the poster. For batting, D=0, so changing L from 0 to 1 adds beta. For fielding, D=1, so the same change adds beta+gamma:')
eq('OR_batting = exp(beta)<br/>OR_fielding = exp(beta + gamma)<br/>R = OR_fielding / OR_batting = exp(gamma)')
p('Under no difference between the two inventory odds associations, gamma=0 and R=1. If R&lt;1, the inventory odds association is more downward in fielding. If R&gt;1, it is more downward in batting, or more upward in fielding, depending on the individual associations.')
table(['Historical adjusted quantity','Estimate'],[
 ['Batting inventory OR','0.7221'],
 ['Fielding inventory OR','0.4646'],
 ['Fielding / batting OR ratio R','0.6435'],
 ['95% development working CI for R','0.5227 to 0.7921']], [300,150])
p('The calculation 0.4646/0.7221 is approximately 0.6435. Saying “R is 0.64” means the fielding one-versus-two <b>odds multiplier</b> is about 64% of the batting multiplier. It does not mean fielders challenge 36% less often overall, that the probability decline is 36 percentage points, or that the absolute defensive decline is 36% greater.')
h('A worked probability translation')
p('Suppose, just for illustration, each role started at 5% for a specific context. Applying the historical batting OR gives p_one = 0.7221 x 0.05 / [0.95 + 0.7221 x 0.05] = 3.66%. Applying the fielding OR instead gives 2.39%. Actual project standardized probabilities differ because the roles have different contexts and baselines.')
h('Why test the interaction directly?')
p('“Significant for defense but not for batting” would not establish a significant difference between roles. The interaction estimates the <b>difference itself</b>, using its covariance. Likewise, overlapping error bars for two separate estimates do not substitute for a confidence interval on their difference.')
p('The historical log interaction is -0.44090. Exponentiating it gives R. The cleaned development estimate of about 0.640 and reserved estimate of about 0.666 use the same interpretation.')

page('11. Adjusted probabilities and effect scales','Sources: standardization, derivatives and scale decomposition [2, §5; 4,9]. These estimates use historical development, n=188,289.')
h('How standardization was actually computed')
p('For every opportunity of a role, predict twice from the fitted model: once setting inventory to two, and once setting it to one. Keep its other covariates fixed. Average each prediction set over the <b>same</b> observed opportunities within that role. This avoids comparing the actual one-left mixture with a different two-left mixture.')
eq('p_role(l) = sum w_i logistic[eta_i with inventory l], with sum w_i = 1<br/>RD = p(1)-p(2); RR = p(1)/p(2); relative decline = 1-RR')
table(['Historical summary','Batting','Fielding'],[
 ['Adjusted two-left probability','4.7867%','2.7563%'],
 ['Adjusted one-left probability','3.7697%','1.6447%'],
 ['Absolute change, percentage points','-1.0170','-1.1116'],
 ['Risk ratio, one / two','0.7875','0.5967'],
 ['Relative decline','21.25%','40.33%']], [240,105,105])
p('One percentage point equals a probability change of 0.01, or 10 requests per 1,000 opportunities. A 21% relative decline is a fraction of the starting rate. Fielding starts lower, so roughly the same absolute drop is a larger proportion of its baseline.')
h('The direct between-role probability comparisons')
p('The fielding-minus-batting difference in RDs is -0.0946 percentage points, 95% interval [-0.5430, +0.3538]. A greater absolute defensive decline is not established. This also does not prove equality. The ratio of the two standardized RRs is 0.7577 [0.6551, 0.8763].')
h('Why that 0.758 is different from the primary 0.643')
p('R=0.643 is a conditional logit-coefficient contrast. Q=0.758 is calculated after averaging probabilities over heterogeneous role-specific contexts. Logistic odds ratios are noncollapsible: an averaged odds comparison can differ from a conditional one even without a new confounder. In the saved decomposition, the marginal OR ratio is 0.7571, already near the marginal RR ratio 0.7577. Most of the shift occurs during averaging, not the final odds-to-risk conversion.')
p('Substituting inventory makes a model-based contrast, not necessarily a feasible intervention on every recorded history. “Adjusted” does not turn these predictions into observed groups or causal effects.')

page('12. Why the batting direction reverses','Sources: adjustment ladder and inning decomposition [2, §6; 9]. Historical development; sequence was fixed for audit-response comparisons.')
p('Raw batting requests are 4.409% with two left and 4.557% with one: a small, uncertain increase of 0.148 percentage points. After adjustment, the comparison becomes 4.787% versus 3.770%, a decrease. The inventory groups contain different mixtures of situations.')
p('Mean inning is 4.109 for batting opportunities with two left and 6.188 with one. The one-left group is concentrated later. A pooled rate can rise even when many within-inning comparisons fall, if the group shifts toward innings with higher underlying request rates. This is the type of composition issue often illustrated by Simpson’s paradox.')
table(['Fixed adjustment stage','Batting RR','R, conditional'],[
 ['Raw role/inventory model','1.034','0.753'],
 ['Add geometry and edge','1.007','0.769'],
 ['Add count','0.997','0.755'],
 ['Add inning','0.791','0.682'],
 ['Add other context, team and time','0.758','0.658'],
 ['Add opponent bank','0.757','0.659'],
 ['Add prior histories: full model','0.788','0.643']], [290,80,80])
p('The largest batting change occurs when inning enters. The between-role relative comparison stays below one throughout. The ladder is explanatory sensitivity analysis; the contribution attributed to a variable depends on entry order and correlations.')
h('A decomposition that does not require the full logistic model')
p('The raw difference can be split exactly into a within-inning term and an inning-composition term using average group weights and average group rates. For batting, in percentage points:')
eq('-1.0812 within innings + 1.2294 composition = +0.1482 overall')
p('Seven of nine innings show a lower batting rate with one left. Giving both groups the pooled inning distribution produces 4.7657% with two versus 3.6975% with one. These are inning-standardized rates, distinct from the full model. They also explain how an adjusted two-left rate can exceed both raw rates: it averages predictions under a different mixture.')
p('<b>Say:</b> “The batting decline emerges after adjustment, especially for inning composition.” Avoid saying that the raw data directly show both roles conserving, or that the decomposition establishes a causal inning mechanism.')

page('13. Confidence intervals and clustered uncertainty','Sources: inference specification and components [2, §7; 5,7,9]. Intervals are working model-based procedures, not guarantees against every source of error.')
h('Why 188,289 pitches are not independent observations')
p('Pitches in a game share conditions and personnel. Teams, catchers and pitchers also recur across games. Treating all rows as independent Bernoulli draws can give an overly optimistic standard error. Cluster methods let row contributions move together within the chosen repeated units.')
h('The sandwich calculation, step by step')
p('For an estimate with coefficient-gradient vector g, the code uses the penalized Hessian H and each row’s residual to calculate its approximate influence. For the log interaction, g selects gamma. For an average prediction, g is the derivative of that average; this is the delta method.')
eq('a_i = (x_i′ H<super>-1</super> g)(Y_i - p_hat_i), then center a_i<br/>U_c = sum of a_i within cluster c<br/>V_C = [C/(C-1)] sum U_c<super>2</super>')
p('For crossing game and team clusters, the working variance is V_game + V_team - V_game,team. Subtraction avoids double-counting intersections. Historical development uses the largest scalar candidate among game only, game+team, game+catcher and game+pitcher, then a t reference with 29 degrees of freedom. Game+catcher is largest for the primary interaction (SE=0.10160).')
eq('95% CI for R = exp[gamma_hat +/- t_0.975,df x SE(gamma_hat)]')
h('What “95%” and a p-value mean')
p('A frequentist 95% confidence procedure is designed to cover the fixed parameter in 95% of repeated samples under its assumptions. It is not literally a 95% posterior probability for this interval. A two-sided p-value asks how unusual a test statistic at least this extreme would be under the null and working assumptions. It is not the probability that the null is true.')
p('For ratios, no difference is 1. For RDs, it is 0. An interval containing the null is inconclusive, not proof of no association. Statistical significance does not establish practical importance or causality.')
p('The frozen validation uses game-only clustering and t(G-1), and the matched development comparator uses that same rule. Historical and validation interval widths therefore reflect different conventions. Neither method removes omitted-variable bias, measurement error, fixed-penalty bias or earlier hypothesis selection.')

page('14. Reading the poster’s location curves','Sources: original curve asset, saved predictions, method note and compute code [8]; development uncertainty [2, §7].')
img(Path('ChallengeSides/poster_figures/ActualRegressionCurves/Fitted_Location_Curves.png'))
p('<b>Read the axes first.</b> The vertical axis is predicted probability of requesting a challenge. The horizontal axis is challenger-oriented distance from the reconstructed boundary. Moving right makes the geometry more favorable for a reversal in either panel. Physical inside/outside directions are reversed for batting and fielding.')
p('<b>Read the curves next.</b> Solid two-left and dashed one-left curves are predictions from the same saved historical model. The one-left curve lies below the two-left curve. Its gap is in probability units, not the primary odds-ratio-ratio scale. A varying vertical gap can arise from a constant log-odds shift through the nonlinear logistic transformation.')
h('How each plotted point was made')
p('At location m, actual pitches near m receive Gaussian weights with SD 0.35 inches. The model predicts each of those real pitches twice, changing only inventory, and averages with the same weights. It does <b>not</b> set every pitch’s margin to m while leaving inconsistent x/z coordinates and edge labels untouched. This preserves physically consistent geometry.')
p('Points are shown only where a +/-0.5-inch window contains at least 300 opportunities, 30 requests and 75 opportunities at each inventory level. Supported ranges are -4.6 to +3.0 inches for batting and -3.9 to +2.8 for fielding. The panels average different role populations.')
p('Shading is a pointwise 95% coefficient-uncertainty band using the development cluster envelope. Kernel weights are treated as fixed. The bands are not a simultaneous 95% guarantee for both entire curves, and the reserved test did not validate these curves separately.')

page('15. Reading the raw-versus-adjusted result','Sources: poster [1]; historical rate and standardization tables [4,9]; original explanatory figure [13].')
img(Path('ChallengeSides/ResearchSummary/FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.png'))
p('This source figure expands the same raw-versus-adjusted result shown in the poster. Follow each series from two challenges left to one. Raw batting moves slightly upward, 4.41% to 4.56%; adjusted batting moves downward, 4.79% to 3.77%. Fielding moves downward in both series: raw 2.55% to 2.00%, adjusted 2.76% to 1.64%.')
p('<b>Observed rates</b> divide requests by the actual opportunities in each group. <b>Adjusted probabilities</b> average two sets of fitted predictions over the same within-role opportunities. They are different summaries of the same development observations, not two independent experiments.')
h('What the uncertainty supports')
p('The raw batting one-minus-two difference is +0.148 percentage points, with 95% working interval [-0.261, +0.557]. The small observed increase is uncertain. The historical adjusted batting difference is -1.017 points, interval [-1.404, -0.630]. The point reversal is real in the recorded summaries, but its interpretation depends on the model and target.')
p('The different adjusted and raw baselines are expected: standardization changes the context mixture being averaged. Do not describe the model as changing actual past decisions or “correcting” individual choices. It estimates a comparison accounting for specified measured variables.')
h('A sentence to use while pointing')
p('“The observed batting line rises slightly, but the model-adjusted line falls. Teams with one challenge left tend to be observed later in games, so comparing their raw averages mixes inventory with inning and other context. The cross-role relative association remains more downward for fielding.”')
p('The intervals here use the historical development convention. The poster’s cleaned 188,046 count should not be used as the exact denominator for these older plotted percentages.')

page('16. Reading absolute versus relative change','Sources: poster [1]; historical probability contrasts and original explanatory figure [4,9,13].')
img(Path('ChallengeSides/ResearchSummary/FIGURES/Figure_2_Absolute_and_Relative_Changes.png'),425)
p('The poster’s upper-right result emphasizes that the measurement scale changes the story. On the absolute scale, adjusted batting falls 1.02 percentage points and fielding 1.11 points. On the relative probability scale, those changes are about -21% and -40% because the fielding baseline is smaller.')
h('Do the arithmetic yourself')
eq('Batting: (3.7697 - 4.7867) / 4.7867 = -21.25%<br/>Fielding: (1.6447 - 2.7563) / 2.7563 = -40.33%')
p('The absolute changes are differences between percentages, so their unit is <b>percentage points</b>. They translate to approximately 10.17 and 11.12 fewer requests per 1,000 modeled opportunities. A roughly one-point decline is not a 1% relative reduction.')
h('Use the direct between-role interval')
p('The difference between the absolute changes is -0.095 points, interval [-0.543, +0.354]. Because it crosses zero, a greater absolute defensive drop is not established. The interval also allows meaningful differences in either direction; “not established” does not mean “proven identical.”')
p('The standardized RR ratio is 0.758. The primary conditional OR ratio is about 0.643. Those numbers are different estimands. The poster correctly uses the conditional OR ratio for its formal role-interaction validation, while these probability summaries explain what the fitted behavior looks like on a more intuitive scale.')
p('<b>Say:</b> “Fielding shows the larger proportional decline, but the absolute changes are quite similar. Our statistically validated role comparison is on the conditional odds-ratio scale, so this does not establish a greater absolute strategic response.”')

page('17. The empirical smoothing check','Sources: smoother specification, support and results [2, §9; 10]. Distinct from the regression-based location display on page 14.')
h('What assumption was being challenged?')
p('Regression borrows information through its specified logit and spline/context functions. The empirical alternative estimates local request fractions directly around similar margin and inning values, with count and broad score band held exact. It reduces dependence on that logistic form, while using fewer adjustment variables and a narrower population. It is not assumption-free or automatically preferable.')
p('There are four groups: batting-two, batting-one, fielding-two and fielding-one. Margin uses half-inch bins, with tails clipped at -12 and +6 inches. Gaussian neighborhoods have SD 1 inch in margin and 1.5 innings in progression, truncated at about 2.5 SD. Counts and three score bands are not mixed across one another.')
eq('Local rate_k,c = (kernel-weighted requests_k,c) / (kernel-weighted opportunities_k,c)<br/>r_k = sum common_target_weight_c x local rate_k,c<br/>Q = (r_fielding,one / r_fielding,two) / (r_batting,one / r_batting,two)')
h('What does common support mean?')
p('A target neighborhood must contain effective opportunity N of at least 30 and effective game N of at least 10 in <b>all four groups</b>. Effective counts account for concentration of weights; 30 nominal neighbors are not necessarily 30 equally informative observations. Support is defined using opportunities, not by choosing locations with favorable test results.')
p('The target retains 117,671 of 188,289 opportunities (62.5%) and 3,755 of 5,707 requests (65.8%). About 86-88% of batting calls remain versus only 51-52% of fielding calls. Neighboring observations outside the target can still help estimate local rates. This is a different target from each full role population.')
h('What did it find?')
p('The empirical shared-target RR ratio is Q=0.82348, pointing toward a more negative relative fielding association. The original designated empirical H1 interval was approximately [0.632, 1.073], p=0.1443 and seven-test Holm p=0.8657: <b>not statistically significant</b>. A regression standardized to the shared grid gave Q about 0.727. Matching scale and target helps comparison but does not erase differences in adjustment or assumptions.')
p('Smoother bias, incomplete local support and uncertainty choices remain. Directional agreement is supporting context, not another independently successful primary test.')

page('18. Why smoothing uncertainty became an issue','Sources: corrected variance reconciliation [2, §9; 10]; historical test-family ledger [9-11].')
p('The same empirical point estimate can have different confidence intervals when uncertainty procedures embody different dependence assumptions. An audit kept the estimate, mask and bandwidth fixed and compared procedures rather than quietly changing the result.')
table(['Fixed-target method','SE of log Q','95% interval'],[
 ['Game linearization','0.07231','0.710-0.955'],
 ['Team linearization','0.07910','0.701-0.968'],
 ['Two-way inclusion-exclusion','0.07800','0.702-0.966'],
 ['Crossed product bootstrap','0.13161','0.629-1.078'],
 ['Bootstrap component combination','0.07701','0.704-0.964']], [245,85,120])
h('The important algebra')
p('Two-way clustering combines variance as V_game + V_team - V_intersection. The crossed product bootstrap instead multiplies independent game resampling weights by team resampling weights. Its first-order variance approximately adds the intersection contribution. Relative to inclusion-exclusion, this can insert roughly two extra intersection terms.')
p('That can make product resampling conservative when intersection-level noise matters. It is not universally invalid, and it does not show that repeated teams alone dramatically widen uncertainty here: the game-only and team-only SEs are close. Allowing target weights to vary also changes the two-way SE little, to about 0.07833, so target-weight estimation was not the main explanation.')
h('What the diagnostics accomplished')
p('Analytic derivatives were checked by finite differences; component bootstraps used 1,000 resamples per scheme. Limited linear-score simulations used the observed game/team incidence and 6,000 replicates per scenario. These support the variance explanation, not universal coverage for the full nonlinear smoother.')
p('The post-audit two-way p is about 0.0188, while the crossed sensitivity is about 0.1508. Neither retroactively changes the original H1 designation or its nonsignificant decision. Selecting the favorable interval after seeing results would misrepresent the sequence.')
p('<b>Presentation answer:</b> “The less parametric estimate points in the same direction, but its original test was inconclusive. An audit showed that uncertainty depended strongly on how crossing game/team clusters were resampled. We report that disagreement openly.”')

page('19. What the Bayesian hierarchy contributed','Sources: Bayesian model, computation and saved checks [2, §10; 11]. This is a same-development-data supporting analysis.')
h('Why use a hierarchy?')
p('Separate team estimates can be noisy. A hierarchical model allows team-specific role/inventory contrasts to vary while partially pooling them toward a common mean. Teams with less precise information are pulled more strongly toward that mean. Partial pooling limits overinterpretation of extreme noisy estimates; it does not create new observations.')
h('Two stages, not a full pitch-level Bayesian refit')
p('Stage one fits 60 team-by-role inventory slopes using the context/geometry regression. These form 30 fielding-minus-batting log-OR contrasts, collected in vector b, with full game-cluster covariance S. The second-stage approximation is:')
eq('b | theta ~ Normal(theta, S)<br/>theta_j | mu, tau ~ Normal(mu, tau<super>2</super>)<br/>mu ~ Normal(0, 1); tau ~ HalfNormal(0.5)')
p('b represents noisy first-stage estimates. theta_j is team j’s latent contrast; mu is their population mean on the log scale; tau measures between-team heterogeneity. The prior on mu centers at no role difference but allows substantial variation. Tau is nonnegative. Prior sensitivities examine how pooling assumptions influence the result.')
h('Result and interpretation')
p('The posterior median of exp(mu) is about 0.6219, with approximate 95% credible interval [0.5125, 0.7536]. This is the exponentiated mean log contrast, not the arithmetic average of team OR ratios. It supports a negative conditional relative association under the approximate likelihood and priors.')
p('A credible interval contains 95% of posterior mass under this model. That is different from the repeated-sampling definition of a confidence interval. The Bayesian result inherits the first-stage regression and its covariance approximation; agreement with the frequentist fit is not independent confirmation.')
h('How it was computed')
p('Computation used an 801-point tau grid from 0 to 2, analytic integration for mu and 8,000 direct draws. This was quadrature and direct sampling, not Markov chain Monte Carlo, so R-hat is not an applicable diagnostic. An optional 1,200-draw Gaussian completion produced marginal probabilities, but it is more approximate and was not the frozen validation endpoint.')
p('<b>Say:</b> “The Bayesian analysis allows noisy team contrasts to share information and summarizes uncertainty under explicit priors. It supports the regression direction, but uses the same development outcomes.”')

page('20. Wild-score tests and multiple comparisons','Sources: methods and Monte Carlo correction [2, §11; 11]; historical test families [9-11].')
h('What was resampled?')
p('The wild-score check fits the restricted null model with no role-by-inventory interaction. It adjusts interaction scores for nuisance estimation, sums and centers the efficient scores by game, then multiplies each cluster’s score by a random +1 or -1 sign. A separate team sensitivity was also evaluated.')
p('This generates a reference distribution under the working null without pretending inventory labels were randomly assigned. It is <b>not</b> an inventory permutation test. Its validity still depends on the conditional mean and cluster assumptions.')
eq('p_MC = (K+1)/(B+1)<br/>With B=3,999 draws and K=0 exceedances: p_MC = 1/4,000 = 0.00025')
p('The plus-one calculation prevents a simulated p-value of zero. The reported value is at the Monte Carlo resolution floor; it is not an exact bound on the underlying tail. A separate one-sided binomial 95% upper limit for that simulation tail is about 0.000749. This describes simulation precision, not protection against confounding.')
h('Why correct for multiple tests?')
p('Trying many hypotheses increases the chance of some small p-value by chance. Holm’s method orders m p-values and applies progressively less stringent thresholds alpha/(m-j+1), with monotone adjusted values. With valid input tests, it controls familywise error for the specified family without requiring independence.')
table(['Historical analysis family','Role result'],[
 ['Earlier five-investigation family','Working p=0.000161; Holm p=0.000807'],
 ['Later seven-test empirical H1','p=0.1443; Holm p=0.8657; inconclusive'],
 ['Later seven-test model-based H2','Wild p=0.00025; Holm p=0.00175']], [245,205])
p('These families used the same previously explored games. The seven-test plan named both H1 and the model-based alternative H2 before those tests; H2 was not invented only after H1 failed. Nevertheless, neither correction accounts for the unknown full earlier search. Bayesian reanalysis, wild scores and robust regression are related checks, not three independent replications.')
p('The reserved analysis later fixed one endpoint and one success rule. Its two-sided primary p=0.004904 is not the historical Holm-adjusted p-value.')

page('21. Robustness and leaving teams out','Sources: complete specification and deletion tables [2, §12; 9]; identity correction and frozen policy [5,9].')
h('What did the alternative specifications test?')
p('The saved set varied histories, season-time representation, score treatment, context interactions, common-support fit population, eligibility and participant effects. The saved table contains the primary plus nine historical alternatives, although the poster describes “10 alternative regression specifications.”')
table(['Saved specification','Conditional R'],[
 ['Primary','0.6435'],['Omit history adjustment','0.6587'],
 ['Categorical month','0.6439'],['Quadratic season time','0.6441'],
 ['Score bands','0.6408'],['Progression-context extension','0.6735'],
 ['Refit on common-support mask','0.6726'],['Exclude low-speed proxy calls','0.6411'],
 ['Exclude known count-anomaly rows','0.6435'],['Participant intercepts','0.6369']], [330,120])
p('Working intervals for these saved rows are below one, with points about 0.637-0.674. They show stability across the recorded set. They do not cover every plausible model. The progression-context summary is evaluated at inning 5 outside late-close context; its coefficient is not an invariant all-game effect.')
h('What does leave-one-team-out mean?')
p('Remove all opportunities assigned to one eligible team, refit with the fixed full-cohort feature basis and penalty, record R, then repeat for each of 30 teams. The point estimates range from 0.6243 to 0.6658; all remain below one. This checks whether one team drives the point estimate. It is not a held-out prediction exercise, and deletion estimates do not come with saved deletion confidence intervals.')
p('Additional exact deletions examined three influential games and two catchers. No cluster was removed from the primary merely because its deletion looked favorable. Not every robustness/deletion refit received a complete independent rerun.')
h('What the eligibility refinement adds')
p('The later verified identity exclusion removes 240 nonrequest calls, giving n=188,049 and R=0.6396 [0.5214, 0.7846] under historical inference. Adding the three known anomalous keys gives the 188,046 matched comparator. Its narrower interval uses game-only inference. These populations and conventions must remain distinct.')

page('22. How the reserved-game test was protected','Sources: frozen protocol and audit trail [5]; validation methods [2, §13]; independent review [14].')
p('The 483 reserved games were excluded from targeted development fits after the original split. Before accessing them for this analysis, the project sealed a specific protocol at <b>December 8, 2026, 8:37:38 p.m. EST</b>. It fixed the target hypothesis, eligibility, preprocessing, model, penalty, inference and success rule. The freeze was local/self-sealed, not external preregistration.')
h('What was held fixed?')
p('The development-derived 190-column design fixed categories, reference levels, medians, centering/scaling, spline knots and constant-column mask. Eligibility used regulation, ordinary original calls, usable geometry, positive own inventory, the same-game fielder screen and the 30 development-verified position-player IDs. Only the three exact already-known count-anomaly keys were excluded; none occurred in the reserved games.')
p('The pipeline required all 483 games, consistent reviews and chronology, finite design and variance, at least 50 contributing games, and at least 100 opportunities and 20 requests in every role/inventory cell. It did not learn holdout-specific exclusions or tune a new penalty after seeing results.')
h('What was fitted?')
p('The <b>specification</b> was frozen, but coefficients were estimated using reserved outcomes alone. Development rows were not pooled into the primary estimating equation. This is association replication under the same model structure, not a test of how well unchanged development coefficients forecast requests.')
eq('Primary endpoint: R = exp(gamma)<br/>Reproduced if: upper endpoint of the two-sided 95% CI for R &lt; 1')
p('Inference was game-clustered with a t(G-1) reference. The cleaned development comparator was computed before access under the same convention. A separate descriptive magnitude rule asked whether the holdout CI contained the matched development point; this is not a formal equality or equivalence test.')
h('Why the historical information barrier is imperfect')
p('The split’s earlier record says the reserved games appeared in initial aggregate/full-season summaries. They were held apart from the targeted fits, but were not historically never seen. Teams and players also recur across samples, and both are from 2026. The single-use reserve is now consumed. Older preserved documents saying it remained closed describe an earlier stage.')

page('23. Reading the reserved-validation result','Sources: frozen fit, group counts and comparison table [5-6]; original validation figure [13]; auditor sensitivity [14].')
img(Path('ChallengeSides/ResearchSummary/FIGURES/Figure_3_Development_and_Reserved_Validation.png'),430)
table(['Frozen-convention result','Development','Reserved'],[
 ['Games / opportunities','1,339 / 188,046','483 / 67,743'],
 ['Conditional R','0.639626','0.665698'],
 ['95% game-cluster interval','0.5376-0.7610','0.5017-0.8834'],
 ['Two-sided p','0.000000514','0.004904']], [210,120,120])
p('The no-difference reference is 1. The holdout upper endpoint is 0.8834, so the declared reproduction rule is met. The poster uses a log axis, where equal multiplicative distances occupy equal space. The expanded source figure above uses a linear axis.')
p('For the holdout, gamma=-0.406919, SE=0.143975 and df=482. The test statistic is about -2.826. Exponentiating gamma plus/minus the t critical value times its SE yields the displayed interval. The holdout interval contains 0.639626, meeting the descriptive compatibility rule; it does not prove equal magnitudes.')
p('The reserved sample has 2,099 requests: batting two 672/14,787, batting one 277/5,996, fielding two 868/33,173 and fielding one 282/13,787. The raw batting rate again rises slightly with one left.')
p('An independent rebuild reproduced the frozen endpoint. A separately labeled post hoc multiway/t29 sensitivity gives the same R with CI [0.4812, 0.9209], p=0.0158. It is wider and still below one, but does not replace the frozen test. Validation did not independently test the 21%/40% probability summaries, location curves, Bayesian hierarchy or optimal strategy.')

page('24. What the research can and cannot establish','Sources: identification and interpretation [2, §§8,14; 3]; eligibility [17]. The expected-value expression is explanatory, not a fitted poster model.')
h('The defensible finding')
p('The specified model estimates a relatively more negative one-versus-two inventory odds association in fielding than batting. That comparison met its fixed reserved-sample criterion. Raw and adjusted relative comparisons point in the same general direction, while within-batting magnitude and direction depend substantially on adjustment.')
h('Why this is not a causal scarcity estimate')
p('One remaining follows a failed challenge. The prior failure, the circumstances that led to it, confidence, coaching or other unobserved factors may also affect later requests. Roughly 65% of historical two-left calls occurred before any team review; no one-left call can have that history. Even restricting to prior-review observations leaves impossible matched histories, such as reviewed zero-success histories under both banks. Geometry overlap is not complete history overlap.')
p('Other limits include imperfect outage/position-player eligibility, reconstructed geometry, fixed model and penalty choices, only 30 teams, repeated participants across games, earlier exploratory selection and the same-season validation. A numerically reproducible fit can retain all these scientific limitations.')
h('Why fewer requests do not establish better strategy')
p('A player may pass because they doubt the call is wrong, because it has little immediate value, or because they value saving a challenge. Frequency alone cannot distinguish these. Even a higher overturn fraction among selected challenges would not establish an optimal policy; it conditions on decisions already made and omits potentially valuable passed calls.')
eq('Illustrative gain from challenging versus passing:<br/>q x [current correction value + future value after success - future value after pass]<br/>+ (1-q) x [future value after failure - future value after pass]')
p('Here q is the player-relevant chance of success. With success the bank is retained; with failure it falls. Estimating those values requires a model of beliefs, game states and future opportunities, plus evaluation of its assumptions. That is why expected-value modeling is an application/future direction on this poster, not an achieved strategic conclusion.')
p('<b>Use “associated with,” “consistent with greater selectivity,” and “under the specified model.”</b> Avoid “losing a challenge caused caution,” “defenders are smarter,” or “we proved teams should challenge more.”')

page('25. A presentation script you can adapt','Sources for every result in this script: poster [1], consolidated methods/results [2-4], frozen comparison [5-6] and curve note [8].')
h('Opening: the question')
p('“My project studies how a team’s remaining ABS challenges relate to whether it requests a review, and whether that relationship differs when the team is batting or fielding. Teams start with two challenges. Failed reviews consume one, so a player deciding whether to use the last challenge faces a different resource situation.”')
h('Point to the data and model')
p('“I treated original called strikes as batting opportunities and original called balls as fielding opportunities, keeping nonrequests in the denominator. I reconstructed the team’s bank before every decision. The cleaned development comparison has 188,046 opportunities in 1,339 games; some descriptive figures retain the earlier 188,289-opportunity fit.”')
p('“I modeled whether a challenge was requested using ridge logistic regression, with separate context relationships for each role. It includes pitch geometry, count, inning, baserunners, score, team and prior histories. Splines allow nonlinear location relationships. The role-by-inventory interaction compares the one-versus-two odds ratios directly.”')
h('Point to the location and raw/adjusted figures')
p('“Challenge probability rises as location becomes more favorable for an overturn. These curves average predictions over real pitches near each location. The batting result changes after adjustment: the raw rate rises slightly from 4.41% to 4.56%, while adjusted probabilities fall from 4.79% to 3.77%. Inning composition explains much of that reversal.”')
h('Point to absolute and relative change')
p('“Adjusted fielding probabilities fall from 2.76% to 1.64%. That is about a 40% decline versus about 21% for batting, but both absolute drops are close to one percentage point. The direct difference in absolute declines is uncertain. So the role difference depends on the scale used.”')
h('Point to validation, then finish with scope')
p('“The primary conditional odds-ratio ratio is about 0.64 in development. We froze one model and test before fitting 483 reserved games. The ratio there was 0.67, with 95% interval 0.50 to 0.88 and p about 0.005, meeting the criterion that the full interval be below one.”')
p('“This supports a relative conditional association, not a causal or optimal-strategy conclusion. One challenge left necessarily follows a failed review, eligibility is approximate, and validation comes from the same season. The alternative empirical analysis was less conclusive. The result is useful for understanding observed behavior and motivating more careful challenge-value models.”')

page('26. Likely questions and direct answers','Sources: [2-11,14]. Answers preserve the endpoint, population and uncertainty distinctions in the completed research.')
h('Why not compare raw challenge totals?')
p('“Roles and inventory groups have different numbers of opportunities. Rates per adverse call give a denominator, and adjustment accounts for measured differences in the mix of calls.”')
h('What exactly does R=0.67 mean?')
p('“The one-versus-two inventory odds multiplier for fielding is about two-thirds of the batting multiplier, conditional on the specified model. It is a ratio of odds ratios, not a 33% probability decline.”')
h('Why does batting reverse after adjustment?')
p('“One-left batting opportunities tend to occur later. The mean inning is about 6.2 versus 4.1. Accounting for that composition makes the modeled within-context comparison more negative.”')
h('Why use ridge if there are so many pitches?')
p('“There are correlated spline and sparse categorical columns, and requests are relatively rare. Ridge stabilizes nuisance coefficients. It does not remove confounding, and the focal inventory terms are unpenalized.”')
h('Does the Bayesian analysis prove the same thing independently?')
p('“No. It partially pools team contrasts from the same development observations under an approximate likelihood and explicit priors. It supports a related conditional association.”')
h('Did every method agree?')
p('“They generally point in the same direction, but not with the same precision or target. The original empirical smoother test was not significant, and its interval depends on the variance procedure. We retain that qualification.”')
h('Was the holdout a prediction test or a new-season replication?')
p('“Neither. The specification and preprocessing were fixed, then coefficients were fitted on the reserved games alone. It was an association replication within 2026. Those games had appeared in older aggregates and share teams with development.”')
h('Do similar absolute drops prove there is no role difference?')
p('“No. The absolute-difference interval includes zero, which is inconclusive rather than equivalence. The supported conditional relative comparison is a different estimand.”')
h('What would you improve next?')
p('“Validate a fixed endpoint in a genuinely new season, certify eligibility and geometry more fully, and obtain better information about beliefs and game value before making causal or strategic claims.”')

page('27. Vocabulary and a final comprehension check','Definitions are tailored to the fitted methods [2,5,7-11]. These explanations add no new empirical findings.')
table(['Term','Meaning you should be able to explain'],[
 ['Opportunity / denominator','A retained adverse original called pitch with one or two challenges available; a nonrequest still counts.'],
 ['Conditional association','The comparison within the specified modeled context, not a randomized effect.'],
 ['Estimand','The precise quantity, scale and population a method targets.'],
 ['Nuisance term','An adjustment relationship needed for the focal comparison but not itself the main question.'],
 ['Interaction','A term allowing one predictor’s relationship to differ across values of another; here inventory by role.'],
 ['Spline / knot','A smooth curve represented by basis functions joined at specified locations.'],
 ['Ridge / shrinkage','A squared-coefficient penalty that stabilizes selected fitted relationships.'],
 ['Standardization','Averaging both inventory predictions over the same specified context distribution.'],
 ['RD / RR / OR','Probability difference, probability ratio, and odds ratio; they are not interchangeable.'],
 ['Cluster-robust uncertainty','Uncertainty allowing dependence within specified repeated units.'],
 ['Delta method','First-order propagation of coefficient uncertainty through a prediction or contrast.'],
 ['Partial pooling','Combining noisy group estimates through a shared distribution instead of fully separate or identical effects.'],
 ['Common support','Measured situations represented adequately in every comparison group; it need not imply feasible identical histories.'],
 ['Holm correction','A familywise multiple-testing adjustment for a named set of tests.'],
 ['Replication versus reproduction','Here: a reserved-sample association test versus a computational check on the same saved outcomes.']], [115,335])
h('Check that you can answer these without reading')
p('1. Why is a zero-bank call excluded rather than coded as a nonrequest?<br/>2. Why must inventory be recorded before the current review?<br/>3. Why does positive margin mean different physical directions by role?<br/>4. How can a 21% and a 40% decline both be about one percentage point?<br/>5. What was the exact reserved success rule, and which poster claims did it not test?')
p('Answers: no available decision; avoid outcome leakage; reverse the sign to align favorable reversals; different baselines; the full two-sided R interval below 1, with no separate validation of marginal probabilities, curves or optimal strategy.')

page('28. Project source registry','All paths below are relative to /Users/aryanmoore/Documents/Classes/STC220. Sources were read for this guide; statistical outputs were not refitted or overwritten.')
p('<b>[1] Poster.</b> Aryan Moore STC220 Research Poster Draft.pdf. One-page December 9 poster, visually checked including rasterized equations and result panels.')
p('<b>[2] Consolidated methods.</b> ChallengeSides/ResearchSummary/STATISTICAL_METHODS_REPORT.md. Sections 1-14 provide the completed specification, estimands, inference, history-support issue and validation chronology.')
p('<b>[3] Findings.</b> ChallengeSides/ResearchSummary/FINDINGS_AND_TAKEAWAYS.md. Baseball interpretation and figure explanations. Earlier ChallengeSides/RESULTS_SUMMARY.md and METHODS_AND_ASSUMPTIONS.md preserve the pre-validation corrected release.')
p('<b>[4] Consolidated numerical ledgers.</b> ChallengeSides/ResearchSummary/DATA/primary_results.csv, summary_statistics.csv, holdout_results.csv, robustness_results.csv, explanatory_details.csv and DATA_DICTIONARY.md. Read with their population and interval labels.')
p('<b>[5] Frozen validation.</b> ChallengeSides/HoldoutValidation/pre_analysis/PROTOCOL.md; code/model_core.py, pipeline.py, inventory.py and inference.py; START_HERE.md. These define the fixed model, bank replay, filtering, one-time fit and success rule.')
p('<b>[6] Validation tables.</b> ChallengeSides/HoldoutValidation/tables/development_pipeline_funnel.csv, holdout_funnel.csv, development_holdout_comparison.csv and holdout_role_inventory_counts.csv. Exact comparison values and sample funnels used here.')
p('<b>[7] Executable development methods.</b> ChallengeSides/code/core.py; EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py; EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/analyze.py. Design matrices, ridge objective, histories, standardization and influence calculations.')
p('<b>[8] Location figure.</b> ChallengeSides/poster_figures/ActualRegressionCurves/METHODOLOGY_NOTE.md; scripts/compute_curves.py; curves.csv; Fitted_Location_Curves.png. This is local standardization of saved regression predictions, not the separate empirical estimator.')
p('<b>[9] Development results and corrections.</b> ChallengeSides/tables/raw_probability_effects.csv, regression_probability_effects.csv, scale_decomposition.csv, adjustment_ladder_conditional.csv, inning_decomposition.csv, robustness_conditional.csv, cluster_deletion_refits.csv and verified_position_player_sensitivity.csv; code/corrections.py.')
p('<b>[10] Empirical uncertainty.</b> ChallengeSides/code/correction_variance.py and reconciliation.py; tables/smoothing_variance_comparison.csv and smoothing_variance_components.csv; EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/grids.py.')
p('<b>[11] Bayesian and wild tests.</b> EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/role_models.py; ChallengeSides/tables/historical_test_families.csv and wild_score_resolution_audit.csv; methods [2], §§10-11.')
p('<b>[12] Poster figure provenance.</b> ChallengeSides/poster_figures/PosterReadyFigures/scripts/source_values.csv. Identifies which probabilities and contrasts belong to the historical development target.')
p('<b>[13] Reused explanatory figures.</b> ChallengeSides/ResearchSummary/FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.png, Figure_2_Absolute_and_Relative_Changes.png and Figure_3_Development_and_Reserved_Validation.png. Their layouts expand poster results; they are not new analyses.')
p('<b>[14] Independent holdout review.</b> IndependentAudit/HoldoutReview, as recorded in [2, §13] and [4]’s labeled auditor rows. Independent numerical reproduction and post hoc multiway sensitivity are distinct from the frozen primary test.')

page('29. External background and related research','External pages checked December 9, 2026. The poster’s project findings come from local saved analyses, not from live dashboard totals.')
p('<b>[15] MLB, official ABS rollout announcement (September 23, 2025).</b> <link href="https://www.mlb.com/press-release/press-release-mlb-announces-abs-challenge-system-coming-to-the-major-leagues-beginning-in-the-2026-season" color="#174b74">Read the announcement</link>.')
p('<b>[16] MLB/Baseball Savant ABS Dashboard.</b> Official explanation of initiators, starting bank, zone and position-player exception. <link href="https://baseballsavant.mlb.com/abs?gameType=regular&amp;level=mlb&amp;year=2026" color="#174b74">ABS Dashboard</link>.')
p('<b>[17] Baseball Savant, ABS Metrics Documentation.</b> Opportunity definition distinguishes legal availability from whether challenging is wise, and excludes position-player pitching and technical unavailability. The project approximates that concept with recorded filters. <link href="https://baseballsavant.mlb.com/abs-metrics-documentation" color="#174b74">Metric definitions</link>.')
p('<b>[18] Baseball Savant, Statcast CSV Documentation.</b> Describes pre-pitch count and context fields, locations and zone fields used in public pitch data. <link href="https://baseballsavant.mlb.com/csv-docs" color="#174b74">CSV field documentation</link>.')
h('How the work fits prior research')
p('<b>[19] Lee, Han, Lee and Ko (2026), preprint.</b> <i>When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review</i>, especially §6 and Figure 9. It studies role-oriented challenge behavior and inventory-related patterns. The local focused review did not locate this project’s specific conditional role-by-inventory ratio test in that section; this is a narrow distinction, not an exhaustive priority claim. <link href="https://arxiv.org/html/2609.25525v1#S6" color="#174b74">Read the paper</link>.')
p('<b>[20] Pipping-Gamón, Sissman, Dodson and Wyner (2026), preprint.</b> <i>Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System</i>. It models offense/defense decisions, perceived location and future inventory value to derive a dynamic policy. That is a strategic policy estimand requiring stronger assumptions than this poster’s request-association comparison. <link href="https://arxiv.org/html/2610.39452v1" color="#174b74">Read the paper</link>.')
p('<b>[21] Pascal Institute (2026).</b> <i>The Challenge Threshold</i> methodology studies hitter requests using geometry, context and inventory models, including chronological evaluation. Its primary modeled population is reconstructed incorrect called strikes, unlike this poster’s all-adverse-call role comparison. Different denominators prevent direct comparison of effect magnitudes. <link href="https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/" color="#174b74">Read the methodology</link>.')
p('The contribution to describe is a direct, carefully scaled role-by-inventory comparison, with transparent composition and uncertainty checks and a frozen reserved-game regression test. Existing work already examines inventory, role differences and challenge value. A claim to first discovery or a newly proved optimal strategy would go beyond the evidence.')

def para(s,style):return Paragraph(s,styles[style])
story=[]
for i,pg in enumerate(pages):
    if i:story.append(PageBreak())
    story.append(para(pg['title'],'GuideTitle' if i==0 else 'GuideH'))
    for kind,data in pg['blocks']:
        if kind in ['p','h','eq']:
            style={'p':'BodyGuide','h':'GuideSub','eq':'EquationGuide'}[kind]
            if i==27 and kind=='p':style='RegistryGuide'
            story.append(para(data,style))
        elif kind=='img':
            path,w=data
            iw,ih=ImageReader(path).getSize()
            story.extend([Image(path,width=w,height=w*ih/iw),Spacer(1,9)])
        elif kind=='table':
            heads,rows,widths=data
            cells=[[para(str(x),'CellHeadGuide') for x in heads]]+[[para(str(x),'CellGuide') for x in row] for row in rows]
            t=Table(cells,colWidths=widths or [450/len(heads)]*len(heads),hAlign='LEFT',repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9edf0')),
                ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#d9d9d9')),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),
                ('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
            ]))
            story.extend([t,Spacer(1,9)])
    story.append(para(pg['source'],'SourceGuide'))

def footer(c,d):
    c.saveState();c.setFont('Times-Roman',9);c.setFillColor(colors.HexColor('#555555'))
    c.drawString(72,35,'Aryan Moore, STC 220. Presentation study guide')
    c.drawRightString(540,35,str(d.page));c.restoreState()
doc=SimpleDocTemplate(str(PDF),pagesize=(612,792),rightMargin=72,leftMargin=72,topMargin=50,bottomMargin=53,
    title='Understanding your ABS research poster',author='Prepared for Aryan Moore',subject='STC 220 statistical methods and presentation study guide')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
plain=[]
for i,pg in enumerate(pages,1):
    plain.append(f'PAGE {i}: {pg["title"]}')
    for kind,data in pg['blocks']:
        if kind in ['p','h','eq']:plain.append(re.sub('<[^>]+>','',data.replace('<br/>','\n')))
        elif kind=='table':
            heads,rows,_=data;plain.append(' / '.join(heads));plain.extend(' / '.join(map(str,r)) for r in rows)
    plain.append(pg['source'])
(TMP/'guide_text.txt').write_text('\n\n'.join(plain))
print(PDF)
print('Planned pages:',len(pages))
