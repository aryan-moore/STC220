# Revised poster copy

The Last Challenge

Shared support retains most opportunities but excludes most corrections

Aryan Moore, STC 220

Research question

How much does shared support change the one-versus-two ABS correction comparison?

How ABS works

Automated Ball-Strike review lets players dispute a call. Teams start regulation with two challenges. Failure uses one, an overturn retains it. Batting and defense share the bank.

Data and outcomes

2026 regulation, 1,339 explored games.
188,289 tracked adverse-call opportunities.
58,503 batting and 129,786 defense.
5,707 requests, 3,093 official corrections.
483 protected games excluded.
Yield uses opportunities. Success uses requests.
MLB pitch tracking and review records [3].

Reference shared-cell rule

Same inning, count/stance, margin bin and score band. Each cell needs at least 5 opportunities and 3 games per bank.
Margin is signed distance from the reconstructed zone.
Margin cutpoints (in): −3, −1, −0.5, 0, 0.5, 1, 3.
Score bands: below −2, −2 to +2, above +2.

What weighting represents

Overlap weights compare measured situations represented in both bank states [4].
This target differs from the unweighted league population. We weight actual requests and official corrections.

Why events disappear

Corrections occur on rare overturn-favoring geometry. Fine cells often lack enough opposite-bank counterparts.
Of 198 retained defensive corrections, 181 occur at 0–0. Geometry is reconstructed, not an official unreviewed verdict.

Limits and contribution

Prior failure determines bank one.
No causal scarcity or strategy result.
Geometry and eligibility use proxies.
Intervals condition on support and preprocessing.
All results reuse explored data.
Conservation is prior work [1–3]. Our contribution is the event-coverage audit.

Reference rule F5: row coverage hides correction-event loss

88.5%

11.0%

defensive opportunities retained

official corrections retained

114,908 / 129,786

198 / 1,799

Across nine predefined rules: 82.1–96.7% of defensive opportunities survive, versus 1.8–46.8% of corrections. Restricted contrasts range from −2.75 to +0.02 per 1,000. The exact magnitude depends on the rule.

Same fitted function, different target

−5.41 to −0.44 per 1,000

Paired change +4.97 [3.66, 6.28]

95% working clustered interval. All-row overlap versus F5 shared rows. The restricted CI [−1.07, +0.19] does not establish zero. Original F5 refit: −0.63 per 1,000.

Raw and overlap contrasts

Raw

Overlap

Batting requests / 1,000

+1.48

−15.87

Defense success, pp

+0.44

+9.41

Defense corrections / 1,000

−3.10

−5.41

One minus two remaining. Different targets, not causal effects.

Report retained correction events and target populations alongside retained opportunities.

[1] Lee et al. (2026), §6.3.3. arxiv.org/html/2609.25525v1
[2] Pipping-Gamón et al. (2026), §5.2. arxiv.org/html/2610.39452

[3] MLB Baseball Savant. baseballsavant.mlb.com/abs-metrics-documentation
[4] Li, Morgan & Zaslavsky (2018), JASA. doi.org/10.1080/01621459.2016.1260466

Exploratory observed-data audit. Prior literature establishes conservation and success–value tradeoffs. No new statistical method or causal strategy claim.
