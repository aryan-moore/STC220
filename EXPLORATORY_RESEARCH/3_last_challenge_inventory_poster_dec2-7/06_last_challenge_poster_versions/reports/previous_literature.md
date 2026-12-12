# Previous Literature on ABS Challenge Decisions

The closest research already establishes that remaining challenges matter for review decisions and that a high overturn percentage does not necessarily produce more corrections or more baseball value. Our ABS project therefore makes a narrow empirical contribution: it examines how the population used for comparison changes the inventory association. It does not introduce challenge conservation, overlap weighting, or the frequency-times-success identity.

Lee, Han, Lee, and Ko (2026) study umpire judgment and player decisions under challenge-based ABS [1]. Section 6.3.3 compares challenge use with one versus two challenges remaining while holding estimated observable overturn probability fixed. The curves show limited separation across much of the probability range, with somewhat greater use of two-challenge inventory at the upper end. The authors interpret this as modest conservation. Their analysis is the closest prior work on our inventory question, so finding fewer requests with one remaining is principally a replication. Their distinction between exact pitch geometry and information available to players also matters: a retrospective analyst's location measurements do not reproduce a player's confidence at decision time.

Pipping-Gamón, Sissman, Dodson, and Wyner (2026) address challenge strategy through a dynamic policy [2]. They combine uncertain perceptions of location, the run value of reversing a call, and the future cost of losing a challenge. Section 5.2 reports that their modeled policy makes more requests and accepts a lower overturn percentage while producing more successful reviews and correction value. This already establishes the central success–value tradeoff. Their policy evaluation depends on modeling assumptions; it does not identify the causal effect of our observed inventory states. Both recent baseball papers are preprints.

MLB's Baseball Savant dashboard and metric documentation already define and report challenge use, success, opportunities, and strategic value [3]. Official opportunity requirements include an adverse called pitch, available inventory, and exclusions for position-player pitching and technical outages. Our cached fields cannot authenticate every legal exception, so we describe our denominator as an eligible-opportunity proxy. A new chart of frequency and success alone would add little to these public resources.

The statistical method is also established. Li, Morgan, and Zaslavsky (2018) develop balancing weights, including overlap weights that emphasize covariate regions represented in both groups [4]. Their framework makes the target population central to interpretation. We apply it to bank-state associations and check balance empirically. Because our logistic fit is penalized, we do not claim the exact mean-balance property of an unpenalized fit.

Within these inspected sources, we did not find our exact audit of correction-event retention or the same-fit bridge between full and restricted populations. That is a bounded literature comparison, not proof of publication priority. The defensible gap is an application showing why retaining most opportunities can still discard most successful events.

## References

[1] Lee et al. (2026). When the Strike Zone Becomes Algorithmic. Section 6.3.3. [arXiv 2609.25525v1](https://arxiv.org/html/2609.25525v1).

[2] Pipping-Gamón et al. (2026). Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System. Sections 5.2–6. [arXiv 2610.39452](https://arxiv.org/html/2610.39452).

[3] MLB Baseball Savant. [ABS Dashboard](https://baseballsavant.mlb.com/abs) and [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation).

[4] Li, Morgan, and Zaslavsky (2018). Balancing Covariates via Propensity Score Weighting. JASA, 113, 390–400. [Author manuscript](https://arxiv.org/abs/1404.1785). doi:10.1080/01621459.2016.1260466.
