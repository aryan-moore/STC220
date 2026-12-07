# Presentation defense

## Twelve hard questions

**1 What is actually original?** The statistical methods and conservation idea already exist. Our narrow contribution is an empirical coverage audit: most opportunities survive the support restriction, while many observed corrections do not. We quantify the resulting change while holding the fitted weighting function fixed.

**2 Is different samples giving different estimates obvious?** Yes, that general principle is expected. What is informative here is the scale and composition: 88.5% row retention conceals only 11.0% correction retention in the reference rule. The audit shows why a high retained-row percentage is not enough to justify transporting the estimate.

**3 Why does matching eliminate almost 90% of corrections?** Under our reference grid, the rare reconstructed geometry favoring overturn has sparse opposite-bank support across inning, count and score. Of 1,601 excluded defensive corrections, 662 have no opposite-bank row in their cell and 939 fail the minimum-count rule. The mask does not inspect the outcome when deciding support.

**4 Did the rule manufacture the result?** It strongly affects the exact numbers. We froze nine alternatives before calculating their results. All retain most opportunities and exclude most corrections, but correction retention ranges from 1.8% to 46.8%, not always 11%. Restricted estimates also vary, so we report that sensitivity.

**5 Why does the raw batting result have the opposite sign?** One remaining occurs much later: about 50% of its opportunities are in innings seven through nine, versus about 21% with two remaining. Weighting makes that mix about 41% for both. Requests are generally more common late, so the raw comparison mixes game stage with inventory. The raw positive point estimate was also imprecise.

**6 What population does overlap weighting represent?** Opportunities whose measured covariates are represented in both bank states. The fitted propensity determines that target. It is not the full unweighted league population, and restricting shared cells changes the target again.

**7 Why does defensive success rise in the adjusted comparison?** The weighted bank-one success percentage changes little. Most of the larger gap comes from the weighted bank-two requests containing fewer overturn-favoring pitches. This is a change in selected request composition, not evidence that one-bank players become better judges.

**8 Does this prove teams are too conservative?** No. We observe requests and official corrections. We do not know every unrequested verdict, private confidence, future policy consequences or the run value of each forgone decision. Fewer corrections alone does not establish worse strategy.

**9 Why no causal claim?** The bank reaches one after an earlier failed review. Failure also changes feedback and history, and the opportunity context evolves. Our covariate adjustment does not supply a counterfactual that separates scarcity from those factors.

**10 Why should a baseball analyst care?** A dashboard can show impressive success percentages or high matched-row retention while representing few of the correction opportunities of interest. Report frequency, corrections and retained events together, and state the target before making a strategic interpretation.

**11 Is a handful of games driving it?** No single recorded game reverses the full contrast or original paired shift under fixed-weight deletion. Removing one game gives shifts from +4.89 to +5.07 per 1,000. Team and catcher concentration is larger: the top five teams account for about 47% of squared team influence. We therefore retain cluster-aware uncertainty and do not claim independence or full-refit stability.

**12 What would better data or a better design change?** Authenticate eligibility and independent ABS geometry, obtain information available to players before requesting, measure value and inventory histories, and evaluate a prospectively frozen comparison on genuinely unexamined data. Causal strategy claims would need a defensible intervention or assignment design, not another adjustment model.

## Natural sixty second explanation

“Our project asks how the pitches we choose to compare change an ABS inventory result. We used about 188,000 adverse-call opportunities from 1,339 games and compared one versus two challenges remaining. The original shared-cell rule kept 88.5 percent of defensive opportunities, which sounds like good coverage. But it kept only 11 percent of actual successful corrections. Holding the fitted weighting function fixed, restricting the comparison changed the correction contrast from minus 5.41 to minus 0.44 per thousand opportunities. We then tested nine predefined support rules. The disproportionate event loss persisted, although the exact retention and estimate changed substantially. Our conclusion is a reporting lesson: count which correction events survive, not only how many rows survive. These are exploratory associations. We cannot conclude that scarcity caused the behavior or that a different challenge strategy would be better.”

## Three minute presentation

“Under ABS, a team starts regulation with two challenges. An unsuccessful review uses one, while an overturn keeps the bank unchanged. Batting and defense share it. Our initial question was how requests, selected success and realized corrections differ with one versus two remaining.

We analyzed 188,289 tracked adverse-call opportunities from 1,339 previously explored games. We kept 483 protected games excluded. We distinguish a request, an official correction, and success among the requests actually made. We never assign a hypothetical successful review to every unrequested pitch.

The initial adjusted defensive comparison shows higher selected success with one remaining but fewer corrections per opportunity. That general tradeoff already exists in the literature. Our main contribution is what happened when we required stronger shared support between the bank states.

The reference rule groups pitches by inning, count and stance, margin from the reconstructed boundary, and score. Each cell needs at least five observations and three games in each bank. This rule retains 114,908 of 129,786 defensive opportunities: 88.5 percent. Yet it retains only 198 of 1,799 successful corrections: 11 percent. Most surviving corrections occur at zero-zero. The retained target is a different collection of correction opportunities.

We held the original fitted weighting function fixed and renormalized it on the retained rows. The correction contrast changed from minus 5.41 to minus 0.44 per thousand. The paired change is plus 4.97, with a working 95 percent interval from 3.66 to 6.28. Most of the original bridge movement happens before refitting, although this is a descriptive path rather than a causal decomposition.

We challenged the rule itself with nine alternatives fixed in advance. Every defensive rule retains most opportunities and excludes most corrections. But correction retention ranges from roughly two to 47 percent, and the restricted contrast ranges from minus 2.75 to approximately zero. That supports the broad coverage lesson and qualifies the exact headline. The result is not nine independent replications.

Fixed-weight deletion checks show no single game or recorded team reverses the original point conclusions, but team dependence remains important. We also explain raw-versus-adjusted differences: one remaining is much more common late in games, and reweighting changes the situations and selected requests represented.

Our conclusion is modest: report retained correction events and the comparison target alongside request and success rates. We do not identify a causal scarcity effect, prove that teams are too conservative, or introduce a new statistical method.”

## Five numerical findings to remember

1. **188,289 opportunities in 1,339 games**, with **483 protected games excluded**.
2. Reference defense: **88.5% of opportunities retained, 11.0% of corrections retained** — **198 of 1,799 corrections**.
3. Original full overlap **-5.41**, restricted same fit **-0.44** per 1,000; paired change **+4.97 [3.66, 6.28]**.
4. Across nine rules: **82.1-96.7% opportunity retention**, **1.8-46.8% correction retention**, restricted contrast **-2.75 to +0.02**.
5. Removing one eligible team at a time under frozen weights gives paired shifts **+4.67 to +5.26**. This is a deletion diagnostic, not a confidence interval or full refit.
