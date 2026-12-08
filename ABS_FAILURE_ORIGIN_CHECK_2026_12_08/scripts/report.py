"""Short report plus the two requested figures; no further analysis."""
from pathlib import Path
import json,html,importlib.util
OUT=Path(__file__).resolve().parents[1]
import pandas as pd
def main():
    verify=json.loads((OUT/'results/verification.json').read_text());assert verify['passed']
    # Re-render only the existing two figures after editing presentation labels.
    sp=importlib.util.spec_from_file_location('failure_origin_check',OUT/'scripts/check.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    data=pd.read_csv(OUT/'results/comparisons.csv');support=pd.read_csv(OUT/'results/support.csv');m.figures(data,support)
    text='''Failed ABS reviews and subsequent behavior across team roles
December 8, 2026

This question is not new within our project. The November 28 “Early ABS Losses and Subsequent Team Behavior” investigation already compared later batting and defensive requests after an early first failure by a batter versus the defense. Its recommendation was to abandon the question as a main finding because the supported comparison excluded most relevant geometric opportunities. The closest reviewed ABS papers examine remaining inventory and shared offense/defense option value; this focused literature search did not locate the exact failure-origin comparison. That is not a publication-priority claim.

I checked the broader existing exploration cohort without fitting a new regression: 16,567 batting and 37,321 defensive eligible opportunities with exactly one challenge remaining. The first failed review’s origin was linked to every opportunity. Holding inventory at one separates the origin association from differences in the current number of challenges. It does not isolate a causal reaction to failure. Two-remaining opportunities have no prior failed review and cannot supply an otherwise identical failure-origin comparison.

Timing imposes a structural limitation. An opposite-role failure cannot have occurred in the current half-inning, while a same-role failure can. I therefore excluded 952 batting and 3,201 defensive opportunities in the failure’s own half-inning, leaving 49,735 opportunities. I compared common groups defined by count, innings 1–6 versus 7–9, three reconstructed margin bands, 1–30 versus 31+ physical pitches since failure, and score band. Each group needed at least five opportunities from three games after each origin. Estimates standardize both origins to the same pooled empirical group weights; they do not extrapolate into omitted groups.

For subsequent defense, adjusted challenge probability is 1.66% after a batting failure versus 1.30% after a defensive failure: +0.36 percentage points (pointwise 95% working clustered CI +0.05 to +0.66), about 3.6 additional requests per 1,000 supported opportunities. This is an increase relative to a defensive-origin failure, not evidence that a batting failure suppresses defense. For subsequent batting, probability is 3.28% after a defensive failure versus 3.51% after a batting failure: −0.23 points (−0.84 to +0.39). The reverse comparison is inconclusive; this is not a formal test that the two role associations differ.

The defensive association remains positive with and without score-band adjustment, but the comparison target is incomplete. Requiring common score bands retains 92%/97% of batting/defensive opportunities yet only 38%/45% of challenges on favorable pitches. Nearly half the favorable opportunities themselves are omitted. Within 30 pitches, the same-role reference groups each contain only seven requests. Exact half-inning separation also determines whether the failed review came from the same or opposite role, so matching exact role-cycle timing would remove origin variation altogether. Coarse elapsed-pitch adjustment cannot resolve all history differences.

The player-identity audit is decisive for the teammate interpretation. After a defensive failure, the failing player remains in the current pitcher–catcher pair on 93% of later defensive opportunities; 266 of the 307 subsequent defensive requests are made by that same player. Role switching therefore does not itself identify behavior across different teammates. Excluding opportunities where the failed player could still initiate the current review leaves only 1,184 defensive opportunities and 25 requests after defensive failures, compared with 16,153 opportunities and 360 requests after batting failures. Common context/location/time/score requirements reduce those distinct-reviewer groups to only 11 versus 77 requests. I stopped without fitting a teammate model. This conservative restriction is a support diagnostic, not the only possible definition of teammate behavior.

The interval supports a limited descriptive role-origin association in retained contexts, not a team-wide behavioral spillover. First-failure circumstances, participants, private confidence, intervening successes, and selective survival with one challenge remaining remain endogenous. Geometry is reconstructed, not an official verdict on unreviewed calls. The intervals condition on the comparison rules and do not correct the full project search. No operational gain, psychological response, or causal teammate effect is established.

Verdict: not a new or practically established teammate finding. A small defensive role-origin association is statistically detectable in restricted contexts, but an additional association specifically across different teammates is unsupported by adequate comparison data; the batting direction is inconclusive. No further complex modeling or MLB coaching recommendation is justified. Stop here. Reserved games and the poster remain untouched.

Sources
Prior local investigation: results/early_abs_coordination_2026_11_28/feasibility_report.txt and analysis/early_abs_coordination_2026_11_28/design.json.
Lee et al. (2026), When the Strike Zone Becomes Algorithmic, Section 6: https://arxiv.org/html/2609.25525v1#S6
Pipping-Gamón et al. (2026), Challenge or Pass?, Sections 3.3–3.4: https://arxiv.org/html/2610.39452v1
Both research papers are preprints. The focused search also checked related public ABS decision analyses; no claim of exhaustive literature coverage is made.
'''
    (OUT/'Short_Report.txt').write_text(text)
    # Keep a compact readable bundle alongside the standalone figure files.
    paras=text.split('\n\n');body='<h1>'+html.escape(paras[0]).replace('\n','<br>')+'</h1>'+''.join('<p>'+html.escape(p).replace('\n','<br>')+'</p>' for p in paras[1:])
    for n in ['01_origin_associations','02_teammate_support']:body+=f'<figure><img src="figures/{n}.png" alt="{n.replace("_"," ")}"></figure>'
    (OUT/'Report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ABS failed review origin and subsequent requests</title><style>body{max-width:1100px;margin:40px auto;padding:0 24px;font:17px/1.6 system-ui;color:#203441}h1{font-size:29px;line-height:1.25}p{max-width:950px}figure{margin:40px 0}img{width:100%;height:auto}</style><body>'+body+'</body></html>')
    print('Wrote short report and two figures. Investigation stopped; no regressions fitted.')
if __name__=='__main__':main()
