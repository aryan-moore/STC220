# Additional ABS Figures and Supporting Images

These visuals explain the completed ABS project using its existing verified tables. They add no new models, hypotheses, protected-game outcomes, or poster edits. All empirical results remain exploratory.

Start with the [contact sheet](contact_sheet.png) to browse, or the [four-page PDF](supporting_figures.pdf) to review the new figures at full size. Each individual figure is supplied as a 300 dpi PNG, vector PDF, and editable SVG with text retained. The PDFs and SVGs work best for print; the PNGs work well in documents and slides. Each figure is 12 by 6.75 inches, matching a 16 by 9 slide shape.

## New supporting visuals

| Figure | Best use | Files |
| --- | --- | --- |
| 1 Shared challenge bank | Briefly explain the system before discussing inventory. This is a schematic, not a result. | [PNG](figures/01_shared_bank_diagram.png) · [PDF](figures/01_shared_bank_diagram.pdf) · [SVG](figures/01_shared_bank_diagram.svg) |
| 2 Analysis sample flow | Explain the dataset and opportunity denominator in a methods appendix. | [PNG](figures/02_analysis_sample_flow.png) · [PDF](figures/02_analysis_sample_flow.pdf) · [SVG](figures/02_analysis_sample_flow.svg) |
| 3 Event retention by exclusion | Show why retaining most rows does not mean retaining most corrections. This separates sparse-cell exclusion from having no opposite-bank row. | [PNG](figures/03_event_retention_by_exclusion.png) · [PDF](figures/03_event_retention_by_exclusion.pdf) · [SVG](figures/03_event_retention_by_exclusion.svg) |
| 4 Paired population bridge | Answer whether the shift between estimates comes mostly at the restriction or refitting step, with uncertainty on each change directly. | [PNG](figures/04_paired_population_bridge.png) · [PDF](figures/04_paired_population_bridge.pdf) · [SVG](figures/04_paired_population_bridge.svg) |

Figures 3 and 4 are the most useful additional scientific figures for discussion or an appendix. Figure 1 is the clearest introduction for an audience unfamiliar with ABS. Figure 2 documents the sample rather than supplying a new finding. These are alternative explanations of the existing project; they do not establish a new reason to replace or expand the finished poster.

## Captions and accessible descriptions

**Figure 1 caption.** Regulation-only schematic of a team's shared challenge bank. Teams begin with two challenges; an official overturn retains the bank, while an unsuccessful request removes one challenge. Batting and defense share the same team bank. Zero remaining prevents another request in regulation. Extra-inning replenishment is outside the poster population. Inventory reflects prior failed reviews and cannot by itself identify a causal scarcity effect.

**Figure 1 accessible description.** Three boxes show two, one, and zero challenges. Failure arrows connect two to one and one to zero. Success loops keep the positive bank unchanged. A banner explains that batting and defense use the same bank.

**Figure 2 caption.** Construction of the tracked exploration sample from 1,339 previously explored games. One shared stream of 395,843 source rows branches into original called-strike batting opportunities and original called-ball defensive opportunities. Ordinary regulation, valid tracking, and positive-bank restrictions yield 58,503 batting and 129,786 defensive opportunities. The combined sample contains 5,707 requests and 3,093 official corrections. Counts are observed cohort totals; the eligibility definition uses audited proxies. The initial source stream must not be counted twice.

**Figure 2 accessible description.** Two parallel flows apply four inclusion stages to the same game sample. Batting counts decline from 63,638 original adverse calls to 58,503 included opportunities; defensive counts decline from 141,892 to 129,786. The branches combine to 188,289 included opportunities.

**Figure 3 caption.** Distribution of opportunities, requests, and official corrections across retained cells, cells with fewer than five rows per bank, and cells without an opposite-bank row. Each bar uses its own role-specific event total. Defensive retention is 114,908 of 129,786 opportunities, 797 of 3,103 requests, and 198 of 1,799 corrections. Support rules use bank counts and game support, not the current outcome; no additional cell fails solely the three-game requirement. These are descriptive cohort compositions, with no sampling intervals plotted. All counts and percentages, including small unlabeled segments, are supplied in the source CSV.

**Figure 3 accessible description.** Stacked bars for both roles show that most opportunities remain in retained cells, while most requests and corrections fall in excluded cells. Defensive opportunities are 88.5% retained, compared with 25.7% of requests and 11.0% of corrections. The excluded correction events are split between sparse cells and cells with no opposite-bank observation.

**Figure 4 caption.** Paired changes in the one-minus-two correction-yield contrast along the fixed estimator bridge. First, the full fitted weighting function is restricted and renormalized on shared rows; next, the same specification is refit on those rows; finally, harmonic cell weights replace overlap weights. The defensive changes are +4.97 [3.66, 6.28], −0.19 [−0.58, 0.20], and −0.06 [−0.41, 0.30] corrections per 1,000 opportunities. Intervals are 95% working clustered intervals that retain covariance between adjacent estimates, conditional on support and preprocessing. The path is descriptive and order-dependent, rather than a partition of causal mechanisms. These data were already explored.

**Figure 4 accessible description.** Two panels show the three paired estimate changes for batting and defense. In each panel, the initial population restriction moves the contrast upward by about five corrections per 1,000. Later changes are small and have intervals spanning zero. Positive values increase the one-minus-two contrast.

## Strong existing companion figures

These are already present in the final package and have been visually checked. Linking them here avoids creating competing versions.

| Existing figure | What it helps explain | Important limitation |
| --- | --- | --- |
| [Geometry and retention](../figures/poster/04_geometry_and_retention.png) · [PDF](../figures/poster/04_geometry_and_retention.pdf) | Why fine-cell restrictions lose many opportunities on the reconstructed overturn-favoring side. | Geometry is reconstructed; it does not label unreviewed official verdicts. This figure is supplied with the poster assets but is not on the finished poster. |
| [Request rates by role](../figures/poster/01_challenge_rates.png) · [PDF](../figures/poster/01_challenge_rates.pdf) | A simple introduction to the overlap-standardized request association. | The comparison concerns the overlap target and is observational. The finished poster already includes this outcome within its three-outcome panel. |
| [Covariate balance](../figures/methods_extension/02_balance.png) · [PDF](../figures/methods_extension/02_balance.pdf) | Methods questions about residual measured imbalance across the full feature design. | The AIPW line concerns inverse residual-weight diagnostics; good balance does not establish causal identification. The horizontal 0.1 reference is not a pass/fail identification test. |

The historical search figures, rejected causal-design plots, and older proposal images remain in the research archive. They are not recommended for the final presentation because they answer different questions or use earlier framing. No stock photograph, official screenshot, or decorative image is needed to explain the current finding.

## Sources and reproducibility

The source CSVs are in `source_data/`. Figure 1 uses the existing poster's regulation rule description. Figure 2 uses `results/paper/denominator_flow.csv`; Figure 3 uses `results/poster/selection_reasons.csv` and `retention_totals.csv`; Figure 4 uses `results/methods_extension/selection_bridge_changes.csv`. Input hashes and all individual figure hashes are recorded in `verification.json`.

From the STC220 repository root:

```sh
MPLCONFIGDIR=/private/tmp/stc220_supporting_visuals_mpl PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/supporting_visuals/build.py'
```

The script reads only existing tables and the poster description, generates the new assets within this subfolder, and invokes the package's read-only preservation and numeric checks. It does not run the original model-fitting or poster-building scripts. Its checks verify that the original 4,628 files and 81 poster-package content hashes are preserved and the primary cohort excludes all 483 protected games.
