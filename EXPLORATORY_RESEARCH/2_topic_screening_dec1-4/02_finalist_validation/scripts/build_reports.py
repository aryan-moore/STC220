"""Decision briefs assembled from frozen numerical results; no new outcome models."""
from common import *
from models import rate
r19=pd.read_csv(OUT/'results/project19_models.csv');r29=pd.read_csv(OUT/'results/project29_models.csv');eq=pd.read_csv(OUT/'results/project29_equivalence.csv');gate=json.loads((OUT/'results/project46_gate.json').read_text())
i19=pd.read_csv(OUT/'results/project19_information.csv');i29=pd.read_csv(OUT/'results/project29_information.csv')
units29=pd.read_csv(OUT/'results/project29_sample_and_materiality.csv')
def row(frame,model,outcome='attempt'):
 return frame[frame.model.eq(model)&frame.outcome.eq(outcome)].iloc[0]
def effect(z):return f"{z.estimate*100:+.2f}pp [{z.ci_low*100:+.2f},{z.ci_high*100:+.2f}]"
def write(name,text):(OUT/name).write_text(prose(text.strip())+'\n')
def table(frame,names):
 out=[]
 for model,label in names:
  z=row(frame,model);out.append(dict(Comparison=label,N=int(z.n),Effect_95CI=effect(z)))
 return pd.DataFrame(out).to_markdown(index=False)
o=pd.read_pickle(OUT/'logs/authorized_opportunities.pkl.gz');auth(o);e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])];q=subset19(e)
sequence=pd.read_pickle(OUT/'logs/project29_analysis_rows.pkl.gz');auth(sequence)
missing=[dict(role=role,field=c,n=len(g),missing=int(g[c].isna().sum())) for role,g in sequence.groupby('role') for c in ['release_speed','prev_speed','arm_side_move','vertical_move','prev_arm_move','prev_vert_move']]
save('results/project29_physics_missingness.csv',pd.DataFrame(missing))
strata=[]
for wrong,label in [(True,'Estimated adverse error'),(False,'Estimated correct call')]:
 for corner,s in q[q.margin.gt(0).eq(wrong)].groupby('corner_exposure'):
  strata.append(dict(stratum=label,corner=corner,**rate(s)))
save('results/project19_estimated_error_capture_raw.csv',pd.DataFrame(strata))
support=pd.read_csv(OUT/'results/project19_geometry_support.csv');cons=pd.read_csv(OUT/'results/project19_consistency.csv')
primary=row(r19,'primary');score=row(r19,'review_score_overlap');b=row(r29,'primary_Batter');d=row(r29,'primary_Defense')

write('project19_brief.md',f'''# Project19: corner-related defensive challenge selection

**Decision: do not choose this as the final main project.** A broad conditional association survives, but the local comparison, review-score comparison and alternative corner definition estimate materially different relationships. There is no robust, identified missed-correction or actionable training conclusion.

## Question and primary geometry

The primary question is whether defensive request probability differs between rounded-corner sectors and **adjacent** straight-edge sectors at comparable measured distance and game context. The protocol was recorded before these new outcomes were examined; the earlier broad signal was already known. All results remain exploratory.

Use inches, with ball center(x,z), half plate widthw=8.5, recorded bottom b and top t, and modeled ball radiusr=1.45. Define u=|x|−w and v=max(b−z,z−t). Signed distance from the base rectangle is

`s = min(max(u,v),0) + sqrt(max(u,0)^2 + max(v,0)^2)`;

the ball-center ABS distance is `d=s−r`, with d≤0 estimated strike. The ball-center boundary is a rectangle expanded by a disk, including four quarter-circle arcs. A primary corner has **u>0 and v>0**; a straight-edge sector has only one positive offset. This is not an independently chosen rectangular corner box.

Primary comparison: adjacent straight sectors within3in tangentially of a base vertex; common d∈[−1.25,+3]in; exclude |d|≤0.5in. Arc sectors cannot have d<−r, so comparing them with arbitrarily deep straight-edge strikes would violate geometric support. The local comparator also avoids treating distant mid-edge pitches as interchangeable with corners. Each hitter's own bounds are used. The diagram's zone height is illustrative.

![Primary geometric definition](figures/01_primary_geometry.png)

Alternatives were fixed in advance: all straight edges in the common domain; strict arcs with both offsets≥0.25in; a2in two-boundary neighborhood; quarter-inch exclusion; quadratic location controls; game effects; and exclusion of the three largest corner-exposure catchers or teams. The neighborhood definition includes some straight-edge pitches and therefore changes the estimand.

## Sample, controls and uncertainty

Primary n={int(primary.n):,}:4,926 arc calls/107 requests/31 official wins and6,554 adjacent-face calls/477 requests/213 wins. There are1,339 games,110 catchers,741 pitchers,609 batters and30 defensive teams. Information concentration corresponds to approximately1,009 games,67 catchers,330 pitchers,336 batters and29 teams; these are concentration diagnostics, not newly independent observations. Team-limited reference df=29.

Models include catcher, pitcher **and batter** fixed effects, count/stance, current pitch type/speed, throwing and batting hand, inning, score, bases/outs, both inventories, workload, month/park/team, quadratic/cubic position terms, signed-distance hinges and upper/lower×horizontal quadrant. Clustered uncertainty allows game, actor, pitcher, batter and team dependence. No umpire identity is available. A corner indicator is determined by position, so its conditional coefficient depends on the spatial working model and does not identify a causal treatment.

## Absolute results and sensitivity

{table(r19,[('primary','Primary adjacent-face comparison'),('broad','All straight edges'),('strict','Strict curved sector'),('vertex2','Two-boundary neighborhood'),('buffer_quarter','Quarter-inch exclusion'),('quadratic_spatial','Quadratic location terms'),('game_fixed_effects','Add game effects'),('exclude_top3_catchers','Remove3 highest-exposure catchers'),('exclude_top3_teams','Remove3 highest-exposure teams'),('review_score_overlap','Review-score/context overlap')])}

All intervals are pointwise95%. Within-project Holm results are in the CSV. The primary is {effect(primary)}; it is neither a demonstrated deficit nor equivalence. A coefficient of−0.50pp means roughly one fewer request per200 comparable calls under this working model; it is not one missed correction. The broad and local targets differ in sample, overlap and comparator; their difference cannot be attributed causally to adding any one control.

The primary official-correction contrast is {effect(row(r19,'primary','won_request'))} per opportunity. The failed-request contrast is {effect(row(r19,'primary','lost_request'))}. Neither establishes a practically valuable intervention or an increase in recoverable runs.

![Corner sensitivity results](figures/02_corner_robustness.png)

## Similar estimated overturn probabilities

A distance-only ridge logistic score was trained on permitted **training** defensive reviews and applied to exploration. The comparison matched score decile,count,inventory,family,stance,throwing hand and phase, requiring at least5 pitches and3 games per group per cell. It retained8,338/{len(q):,} calls(72.6%) under harmonic overlap weights and found {effect(score)}.

This is important conflicting evidence, not an independent confirmation of a corner mechanism. The matched target has coarser location adjustment and no individual player effects; the primary spatial model conditions on more information. The score also comes from **selected reviews**, not an experiment on unchallenged calls. In the selected exploration reviews it has perfect ordering(AUC1.00), reflecting how nearly deterministic the measured ABS boundary is in these records; its Brier score is0.0118. That is rule agreement, not proof it transports to unreviewed pitches or measures a player's private confidence. Conditional uncertainty in the match does not propagate calibration fitting/support uncertainty.

## Fewer requests versus missed opportunities

The primary sample contains204 **geometrically estimated** corner errors and782 estimated face errors. Raw request capture is31/204=15.2% versus213/782=27.2%; the descriptive, clustered intervals are saved separately. This difference mixes counts, players, location and opportunity selection. After the declared player effects and controls, the error-only model has only12 residual degrees of freedom and is **not estimated**. We did not remove controls or add shrinkage to manufacture a useful result.

Official success exists only when a request occurred. Geometry agrees with the official outcomes on the selected primary reviews, but that does not certify all unreviewed labels or legal availability. The study cannot count known correctable mistakes, identify why a player abstained, value a coaching intervention, or estimate net game wins.

## Corners, successful requests and consistency

The four adjusted quadrant contrasts are: lower x-negative+0.80pp [−2.70,+4.31]; lower x-positive−0.35pp [−3.29,+2.59]; upper x-negative−1.07pp [−4.01,+1.86]; upper x-positive−1.39pp [−4.76,+1.98]. None isolates a clear corner-specific association. Horizontal labels use catcher coordinates; they are not claimed to represent one fixed batter-inside side across stances.

Arc sectors contain42.9% of primary opportunities,18.3% of actual requests and12.7% of official successful requests. Different denominators and geometric-error prevalence produce different spatial distributions; a lower success share is not a performance ranking.

![Spatial distributions across different denominators](figures/05_successful_review_distribution.png)

Raw corner-minus-face differences are negative for all30 teams and84/110 catchers. Those are unadjusted shape/composition comparisons; they do not establish a universal adjusted player effect. Removing the three highest-exposure catchers or teams leaves primary estimates imprecise. Player and team support/intervals are reported without ranking skill.

## Contribution and additional data

Existing geometry-aware opportunity research and Savant's distinction between legal opportunities and reasonable challenges make the general premise established. The narrower potential contribution is a careful demonstration that a broad corner request deficit changes when the geometric comparator and target change. That could be a methods appendix, but present evidence does not justify a main baseball story about poor corner judgment or missed corrections.

Material improvements would be official unreviewed ABS classifications and complete legal-availability flags; many more corner errors across independent seasons; validated player information/confidence; and a spatial design with adequate overlap. More flexible models alone would not solve the missing-ground-truth or support problem. See[literature comparison](literature_comparison.md) and[methods](methods.md).
''')

write('project29_brief.md',f'''# Project29: pitch-family transitions and challenge requests

**Decision: pursue this as a narrowly framed STC220 paper about bounded average associations.** It supplies the strongest combination of a distinct, feasible question and precision that answers more than a non-significant test. It does not establish that sequencing, deception or perception is irrelevant, and it does not rule out meaningful differences for every specific transition.

## Precise question and construction

Among eligible adverse called pitches, does a change from the previous delivered pitch's family predict the current request, conditional on players, current/previous pitch physics and baseball context? Consecutive pitches must share game,PA,pitcher and batter and have increasing pitch number/event order. First deliveries, unknown families and Other families are excluded. Swinging/foul pitches can be the preceding delivery; using the last called pitch instead would misstate the sequence.

Fastball,breaking and offspeed are the frozen families. The main exposure is any family change versus repetition. The two secondary contrasts are entering fastball from a nonfastball versus repeating fastball, and entering breaking/offspeed from fastball versus repeating that same nonfastball family. They were fixed before new outcomes, not chosen from an exhaustive transition scan.

## Data and effective information

|Role|Called opportunities|Requests|Games|Batters|Pitchers|Catchers|Teams|
|---|---:|---:|---:|---:|---:|---:|---:|
|Batting|31,246|2,122|1,339|636|774|110|30|
|Defense|93,900|2,313|1,339|643|783|110|30|

There are14,600 batting and51,914 defensive switch opportunities. Game-information concentration corresponds to about1,167/1,268 effective games; batter information354/381,pitcher information370/399,catcher information72/71 andteam information29/30. These are not iid sample sizes. All participants recur; inference uses cluster dependence and df29. The smaller33/125-row reduction relative to the old pilot follows the explicit three-family definition.

## Model and robustness

Separate role LPMs absorb hitter,pitcher and receiver identities. Controls include current type, prior family, current/prior speed and horizontal/vertical movement, location and boundary distance, hands,count,inning,score,base/out state,both inventories,workload and park/month/team. Current and prior speed/movement span their differences algebraically; no extra feature search is needed. This is a conditional comparison, not a total effect of strategically changing pitches.

{table(r29,[('primary_Batter','Batting: primary'),('primary_Defense','Defense: primary'),('buffer_Batter','Batting: exclude±0.5in'),('buffer_Defense','Defense: exclude±0.5in'),('pitcher_game_Batter','Batting: pitcher-game effects'),('pitcher_game_Defense','Defense: pitcher-game effects'),('without_physics_Batter','Batting: without speed/movement'),('without_physics_Defense','Defense: without speed/movement'),('exact_overlap_Batter','Batting: exact context overlap'),('exact_overlap_Defense','Defense: exact context overlap')])}

The main contrasts are {effect(b)} batting and {effect(d)} defense. Removing the physics controls, excluding ambiguous boundary calls, absorbing pitcher-game context, and matching common count/current-family/hand/phase/inventory cells leave the overall associations bounded. The overlap comparison retains29,129/31,246 batting and92,485/93,900 defensive opportunities. Different support and weights mean it is a robustness target, not an identical estimand.

## Equivalence and baseball importance

The prior decision report proposed±1pp batting and±0.5pp defense **before this validation**. They are approximately a fifth of the prior overall role-specific request rates. One extra request per100 batting or200 defensive adverse calls is a substantial change; across this sample's opportunity density the bounds correspond to about19 and28 requests per162 team-games. This is a scale illustration, not a causal season forecast or added wins.

TOST uses clustered t tests with alpha.05 and the corresponding90% interval. Primary90% intervals are batting[−0.50,+0.54]pp and defense[−0.04,+0.30]pp. TOST p=.00160 and.000383 respectively; both pass the prior proposed bounds. Every listed overall robustness specification also passes those bounds. This establishes working-model equivalence at the declared coarse scale, not exact zero.

The stricter±0.5pp batting test **fails**(p=.063; the overlap version also fails). The data therefore cannot dismiss roughly ten-request-per-season batting-scale differences, depending on opportunity mix. Defense does meet±0.5pp. Choosing the wider batting margin after seeing these results would be unacceptable; its earlier provenance and the stricter failure are both disclosed.

![Effects and equivalence bounds](figures/03_sequence_equivalence.png)

## Specific transitions and limits on the null

{table(r29,[('entering_fastball_Batter','Batting: entering fastball'),('entering_nonfastball_Batter','Batting: entering nonfastball'),('entering_fastball_Defense','Defense: entering fastball'),('entering_nonfastball_Defense','Defense: entering nonfastball')])}

These intervals are wider. In particular, the batting nonfastball-entry interval allows an association as large as+4.75pp. The pooled average can be small while particular transitions differ. No transition-specific equivalence or universal no-effect claim is supported.

The first restricted transition fits were unidentified because prior-family dummies exactly encoded switch status. Those diagnostics remain in the results. The repaired comparisons remove that redundant main-effect control only in the two predeclared restricted contrasts; they retain current type, prior physics and all other controls. This is an estimand/identification repair, not selection of a more significant model. None of the four repaired contrasts survives multiplicity as a discovered effect.

Other limits: family labels are coarse; no tunneling, perceived surprise or eye tracking is measured; pitch choice is endogenous; and restricting to called pitches can select a different subset after different sequences. Even the less-conditioned sensitivity still conditions on current type/location and eligibility. Thus this study does not estimate sequencing effects on swings, umpire calls, all pitches, or private perception. A linear conditional coefficient is a working association, not a randomized average treatment effect or a calibrated individual decision rule.

## Original contribution, paper scope and useful extra data

Pitch sequencing/visual-deception research already exists, as do ABS models using current pitch characteristics. The narrower contribution is an opportunity-based, participant-controlled test of whether a coarse prior-current family transition has an appreciable **average association with requesting a review**, with explicit equivalence and limits on transition-specific claims. No exact duplicate was located in the inspected primary sources; priority remains unverified. This is a modest original extension suitable for STC220, not proof of a new universal principle.

A coherent paper would have this question, one primary request estimand per role, the prespecified bounds, a short sensitivity table and the two planned transition contrasts. Do not broaden it into optimal pitch selection, success prediction, a pitch-mixing intervention or an expanded search for a positive sequence effect.

Independent seasons with the same legal-opportunity definitions would improve precision and external replication. More batting calls and requests would help resolve±0.5pp and individual directions. Validated tunnel/surprise measures could support a **different** future question, not silently replace this exposure. Official availability flags and umpire identity would improve adjustment. See[literature comparison](literature_comparison.md) and[methods](methods.md).
''')

write('project46_brief.md',f'''# Project46: same initiating player as catcher and batter

**Decision: stop. No additional outcome models were fitted.** The precision gate fails, and within-player effects cannot identify a pure change-of-viewpoint effect when role also determines original call direction and pitch selection.

## Gate applied before further modeling

Actual initiating IDs and official role labels, joined by game/PA/pitch, identify73 players with at least one batter request and one catcher request in exploration. The earlier reported estimate is reused rather than refitted.

|Quantity|Batting role|Receiving/catcher role|
|---|---:|---:|
|Inventory-supported eligible opportunities|6,638|108,573|
|Actual own initiated requests|293|2,548|
|Official wins|143|1,479|
|Median own requests per paired player|2|35|

Only23 players have at least5 own requests in each role. There are1,159 games among the paired selected requests and73 paired individual units, not2,841 independent trials. Opportunity counts are a legal-availability proxy, not authenticated exclusions for every outage. Selecting players with requests in both roles also selects on realized behavior.

The most optimistic independent-binomial calculation has an80%-power detectable difference of8.64pp, but assumes iid trials and ignores adjustment. The existing adjusted model's detectable difference is **{gate['prior_adjusted_mde80_pp']:.2f}pp**, above the10pp target. Its selected-success difference is **+5.59pp [−3.45,+14.64]**, leaving both no role difference and a substantial advantage compatible with the data. The optimistic calculation is not a reason to disregard the more realistic precision problem.

![Paired sample support](figures/04_paired_role_support.png)

## Pitcher initiation and attribution

There are70 pitcher-initiated defensive requests while these paired catchers were receiving. They are counted as receiving-team activity in an exposure audit but **not** as the catcher's own initiating decisions. Receiver-ID versus actual initiating-catcher ID mismatches are zero for the paired requests. The catcher opportunity denominator can be used for a team-action rate, but cannot turn every defensive request into individual catcher behavior.

## What within-player comparison adds—and cannot add

Paired comparison removes stable differences among people from the broad role gap and can describe selected success for the same individual. It does not make a called ball on defense comparable to a called strike on offense. The umpire's selection, location/error direction, pitcher familiarity, game stakes, confidence and information change with role. Both the sign and availability of a favorable correction differ.

Matching absolute distance or controlling count is insufficient to isolate visual expertise. Conditioning on signed correctness would nearly encode the ABS rule itself, leaving a different residual outcome. A complicated hierarchical model cannot create the missing role-overlap or independent trials. No new shrinkage/interaction model was fitted to manufacture a result.

The published broad catcher advantage has direct prior art. An additional primary source also explicitly discusses catchers challenging from the batter's box([Branton,April2026](https://www.dugoutedge.com/articles/abs-challenge-analysis-2026)). A formal paired fixed-effects analysis is a refinement, not a new premise. That reduces the potential originality reward for overcoming this sample limitation.

## Additional data and paper viability

Substantially more own batting reviews from paired catchers, preferably independent seasons, would help precision. Under an unrealistic constant-information scaling, moving12.8pp detectable precision to10pp requires about63% more information; resolving5pp requires about6.5times the present information. Repeated seasons do not guarantee that scaling. Actual initiator labels and complete opportunity context must remain consistent.

A controlled viewing/decision experiment or carefully designed common-stimulus study would be required to isolate a viewpoint mechanism. With current data, this is a short descriptive appendix or caution about sample size and attribution, not the main final paper. Full per-player counts and the stop decision are saved in `results/project46_player_role_support.csv` and `results/project46_gate.json`.
''')

comparison=pd.DataFrame([
 dict(project='19',novelty='Provisional comparator/coverage extension; broad geometry prior art',statistical_strength='Primary−0.50pp [−2.31,+1.31]; broad and overlap targets differ',practical_importance='Missed-correction/value claim not supported; error-only adjusted model underpowered',feasibility='Descriptive methods appendix; weak main-paper story',decision='Do not pursue as main paper'),
 dict(project='29',novelty='Provisional ABS prior-current transition extension; sequencing itself established',statistical_strength='Overall equivalence at prior bounds; batting half-pp and specific transitions unresolved',practical_importance='Bounds large average changes; no pitch-mixing or perception prescription',feasibility='Good bounded STC220 paper with a modest contribution',decision='PURSUE'),
 dict(project='46',novelty='Broad role and catcher-as-hitter discussion already public; formal paired refinement',statistical_strength='293 batting reviews; adjustedMDE12.8pp exceeds10pp gate',practical_importance='Cannot isolate view/skill or give useful individual recommendations',feasibility='Stopped before additional models',decision='Stop'),
 dict(project='Inventory benchmark',novelty='Direct inventory/decision prior art; selectivity extension/replication',statistical_strength='Strong repeated request association; defensive selected success+9.49pp',practical_importance='Behavioral tradeoff; optimal allocation/training value not identified',feasibility='Strongest empirical fallback but overlaps existing work',decision='Retain as benchmark, do not return now')])
save('results/final_comparison.csv',comparison)
write('final_recommendation.md',f'''# Final recommendation: pursue Project29

**Choose #29 for the STC220 paper, framed as a bounded observational study of average pitch-family-transition associations with ABS requests.** It is the most defensible combination of a distinct question, useful precision and manageable scope. The contribution is modest: ruling out a substantial average request shift after accounting for context, not proving that sequencing never matters. Do not choose #19 because its broad coefficient is smaller in p-value, and do not return to inventory merely because it has the most prior development.

## The decision evidence

**#19 did not pass the substantive validation gate.** The broad corner deficit remains−2.35pp [−3.53,−1.17], but the predeclared local adjacent-edge contrast is {effect(primary)}. Strict arcs,game effects and exclusion of high-exposure catchers/teams do not make the primary comparison decisive. Review-score matching gives−2.59pp [−3.33,−1.85] on a different, coarser-adjustment overlap target. We should report that disagreement rather than choose the favorable specification. The204 estimated corner errors are too sparse for the declared adjusted capture model(12 residual df). No missed-correction or actionable training conclusion is established.

**#29 passed a meaningful but explicitly limited precision gate.** On31,246 batting opportunities the request contrast is {effect(b)}; on93,900 defensive opportunities it is {effect(d)}. Clustered TOST establishes equivalence within the bounds proposed before validation:±1pp batting and±0.5pp defense. All listed overall robustness fits remain within those bounds. Those sizes correspond to roughly19/28 request-per162-game-scale changes at the observed opportunity density; they are not trivial zero thresholds. The batting±0.5pp test fails, and the batting nonfastball-entry interval permits a much larger specific association. The paper must carry both limitations.

**#46 stopped at its sample gate.** There are73 paired initiators but only293 batting reviews(median2). The existing adjusted detectable difference is12.8pp, above the10pp target. Seventy pitcher-initiated reviews must not be attributed to those catchers' decisions. Same-person comparison also cannot remove opposing original-call populations. No further outcome models were run.

## Why #29 is a baseball contribution

Pitchers may mix families for swing deception, but it does not follow that the same coarse transition produces an appreciable average change in contesting an adverse call. This study directly tests that narrower connection using actual decision opportunities, strictly ordered deliveries, participant control and explicit equivalence. It helps distinguish an attractive baseball intuition from an estimable behavior claim. It does **not** recommend how to sequence pitches, claim equal perception, or demonstrate that adding the feature can never improve a prediction model.

Existing pitch-sequencing research concerns visual deception/tunneling and swing behavior; current-pitch ABS models cover adjacent inputs. No exact duplicate of this transition-to-request test was located in the inspected sources. That is a **provisional gap**, not verified first-ever originality. The literature comparison includes sources that narrow our claim and a newly located catcher-as-hitter discussion that further weakens #46's novelty.

## Winner versus the inventory benchmark

The earlier inventory project has stronger established positive empirical evidence: one-versus-two banks reduce requests by about1.55pp batting and1.30pp defense, with defensive selected success+9.49pp [4.45,14.53]. Strict common-context request gaps shrink to about0.37/0.45pp. These are different estimands and older working models; comparing p-values or effect sizes across them is not a project-selection test.

Inventory is easier to turn into a strong descriptive replication and may have greater immediate strategic interest. Its broad premise and geometry/context modeling already have direct public overlap; net baseball value and optimal saving remain unmeasured. #29 adds a more distinct measured connection and a clearer claim about what magnitude is excluded. That is why it wins **for this course project**, even with a null-oriented conclusion. If the requirement were a major actionable club policy discovery, neither currently qualifies; the recommendation should not be marketed at that level.

## Freeze the paper's scope

Suggested question: **Are coarse pitch-family transitions associated with materially different ABS request rates after accounting for pitch location, players and game context?**

Use separate role opportunity models as the two primary estimates, the pre-existing equivalence bounds with the stricter batting sensitivity, one short robustness table and only the two declared directional transition comparisons. A suitable title is *Pitch-family transitions and ABS challenge requests: a bounded opportunity-based analysis*. Keep the conditional-called-pitch selection and unmeasured tunneling limitations central. Do not start another feature search to find a positive subgroup.

Additional independent-season data would most improve the batting half-point and transition-specific precision. Official availability flags and consistent event/initiator definitions would improve measurement. A further season would provide replication rather than another reuse of the same explored data. The483 protected games remain excluded and their existing confirmation ownership is unchanged; they have not been reassigned to this paper.

This validation package completes the requested research decision. It does not automatically start writing the full paper or testing a new hypothesis. See the three briefs,[methods](methods.md),[literature comparison](literature_comparison.md),CSV results and five figures. Verification records source hashes, exact geometry/sequence checks, numerical reproduction and preservation of prior files.

## Final comparison

{comparison.to_markdown(index=False)}
''')
dump('logs/decision.json',dict(recommendation='PURSUE29',scope='Bounded average conditional request association; not universal sequence irrelevance',project19='Do not pursue as main paper; comparator dependence and error-capture precision limit',project46='STOP; no new outcome models',inventory='Benchmark/replication fallback, not preferred for originality',reserved_outcomes_accessed=False,preserved_files=preserve()))
print('Built three briefs, comparison and final recommendation')
