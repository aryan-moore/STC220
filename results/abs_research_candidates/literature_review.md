# Literature and novelty review

Sources were inspected at the level of methods, definitions or executable source text; no third-party source code was run and no public combined 2026 game dataset was imported. This is a targeted review, not proof that no other study exists. Public notebooks are prior art but not peer-reviewed validation.

## Closest academic work

Kichang Lee, Gyeongmin Han, Sungmin Lee and JeongGil Ko, *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*, arXiv:2609.25525v1,22 September 2026 ([full text](https://arxiv.org/html/2609.25525v1), [record](https://arxiv.org/abs/2609.25525)). We read measurement Section 3, player-decision methods Section 6.2, and discussion. Its player models use opportunity denominators, measured call error, inventory, and monthly forward prediction, distinguishing geometry-aware from observable-information specifications. Its feedback/criterion analysis concerns umpires; it does not identify within-player perceptual learning or cross-league latent ability. Consequently, opportunity-adjusted challenge modeling and geometry/inventory adjustment are established approaches. Our narrower contribution would be a transparent within-player early/late selection contrast, with calendar change secondary. Reproducing the generic finding that location or inventory predicts challenging is replication, not a new discovery. No paper dataset or numerical 2026 result enters our estimation.

## Official metrics and strategy analysis

[Baseball Savant ABS metrics documentation](https://baseballsavant.mlb.com/abs-metrics-documentation) defines legal and reasonable opportunities separately. Its expected challenge outputs model average decisions over opportunities; expected gains are not expected wins conditional on a particular player's chosen challenges. Our inventory-supported denominator remains a proxy because outages and some legal exclusions cannot be reconstructed. These distinctions prevent a misleading success-minus-expected calculation.

The [2025 AAA dashboard](https://baseballsavant.mlb.com/abs?gameType=regular&level=aaa&year=2025) and [role leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&season%5B%5D=2025&gameType%5B%5D=R) provide the actual downloaded aggregates. The receiver-attribution warning limits individual catcher/pitcher interpretations. All embedded year/level/filter and count identities were checked locally. The pitcher page is incomplete for individual exposure; definitions are not interchangeable across roles or historical seasons.

MLB's2025 review already describes rising late-inning challenge use and declining overturn rates. [Mike Petriello,26 February 2026](https://www.mlb.com/news/abs-challenge-system-statistical-breakdown-2025).

That broad premise is prior work. A detailed opportunity-conditioned comparison with player composition, inventory and explicit uncertainty is an extension. Current metric definitions alone do not verify identical rules or geometry in every 2025 AAA game; a historical comparability audit is still needed before a stronger transfer claim.

## Direct prior work on H1 and H4

The public [ABS carryover project](https://github.com/yasumorishima/kaggle-datasets/tree/main/abs-challenges-carryover) directly studies AAA 2025→MLB 2026 transfer and reliability. We inspected [the saved methods source](https://raw.githubusercontent.com/yasumorishima/kaggle-datasets/main/abs-challenges-carryover/abs-challenges-carryover.py), including beta-binomial shrinkage, latent bivariate logit-normal correlations with binomial observation error, Gaussian-Hermite quadrature/profile likelihood, and EB-based prediction with leave-one-player-out recalibration and plate-discipline features. The notebook describes itself as exploratory and notes a small leave-one-out league-mean leak. It also includes permutation baselines and frozen later-season predictions. This is much closer than a generic leaderboard article: **combining H1 and H4 is already a directly implemented research design**.

We did not download its combined 2026 CSV or use its numerical conclusions, because they may contain protected games. Novelty assessment relies on code and question design. Aggregate binomial counts do not address shared game dependence, individual pitch difficulty or all attribution mismatches. A carefully audited game/pitch-level, role-harmonized extension could add value, but requires a complete AAA archive and goes beyond the current undergraduate scope. Our preliminary exercise is a restricted replication and feasibility audit, not an original discovery of cross-league persistence.

## Existing role and pitch-composition work

The public [ABS analysis directory and README](https://github.com/yasumorishima/kaggle-datasets/tree/main/abs-challenges-dataset/analysis) link analyses of cross-league roles and plate discipline. We inspected [abs_fix.py](https://raw.githubusercontent.com/yasumorishima/kaggle-datasets/main/abs-challenges-dataset/analysis/abs_fix.py): it classifies challenged pitches by measured clarity and swaps batter/catcher pitch mixes. It also flags coordinate-plane limitations. This already establishes composition standardization as prior art. Its challenged-pitch analysis does not provide the same all-opportunity, within-player inning comparison; source-code scope, not published numerical outcomes, supports that distinction. Our emphasis on selection over available opportunities is a modest extension.

## Candidate-specific contribution assessment

| Candidate | Already addressed | Defensible remaining contribution | Classification |
|---|---|---|---|
| H1 transfer | Public direct AAA→MLB carryover with shrinkage and measurement-error models | Full pitch-context and game-dependent, role-harmonized replication; current aggregates inadequate | Restricted replication now; substantial data extension later |
| H2 learning/selectivity | Opportunity, inventory, feedback and policy modeling already exist | Within-player calendar changes in incorrect-call capture and correct-call challenges, with roster continuity and uncertainty | Most original potential here, but behavioral adaptation only |
| H3 late decline | Basic inning use/success pattern and pitch-composition reasoning exist | Separate conditional-success accounting from early/late all-opportunity selection, with measured geometry, inventory and two-way uncertainty | Best feasible focused extension |
| H4 repeatability | Leaderboard shrinkage and latent reliability are explicit in carryover code | Transparent failure/boundary diagnostics and adjusted temporal forecasting, with game dependence | Useful methods/negative-result replication |

No candidate justifies a first-ever claim from this targeted review. We should cite official and independent analyses prominently and present a scoped statistical extension. Neither predictive transfer nor stable player effects identify independent perceptual ability; selection strategy, teammates and opportunity quality can persist too.
