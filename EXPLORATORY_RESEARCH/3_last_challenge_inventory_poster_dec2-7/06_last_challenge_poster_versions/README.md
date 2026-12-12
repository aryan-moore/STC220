# STC 220 Final Presentation

This folder collects the finished ABS poster, its supporting evidence, and three new reports. The poster is **The Last Challenge**, subtitled **Why the pitches we compare change the ABS inventory estimate**. All results remain exploratory. The 483 protected games remain excluded.

## Read these first

- [Previous literature](reports/previous_literature.pdf) — one page, with linked primary references.
- [Our contribution](reports/our_contribution.pdf) — one page explaining the result and its limits.
- [Statistical methods](reports/statistical_methods.pdf) — three pages covering the poster analysis and later sensitivity supplement.
- [Print poster](poster/poster_print.pdf) — unchanged 40 by 30 inch landscape PDF.
- [Editable poster](poster/poster_editable.pptx) and [preview](poster/poster_preview.png).
- [Additional supporting visuals](supporting_visuals/README.md) — four new explainers, a browsing sheet, captions, source tables, and recommended existing companion figures.

Editable Markdown versions of all three reports are beside their PDFs in `reports/`. The reports summarize completed analyses; assembling this folder fits no new models and does not turn explored data into independent confirmation.

## Where to find the evidence

| Folder | Contents and purpose |
| --- | --- |
| `poster/` | Relocated finished PDF, PowerPoint, and preview. Their contents match the originals exactly. |
| `figures/poster/` | All five poster scientific figures as PNG, PDF, and SVG, plus numerical figure source data. The poster uses figures 2, 3, and 5. |
| `figures/paper/` | Four companion figures from the earlier integrated ABS paper. |
| `figures/methods_extension/` | Six exploratory sensitivity figures covering targets, balance, selection, survival, and accounting. |
| `figures/causal_feasibility/` and `figures/causal_phase2/` | Historical diagnostic figures for designs that did not justify replacing the poster. These are background, not additional poster findings. |
| `results/poster/` | Exact retention, composition, support, balance, and estimator bridge tables. |
| `results/paper/` | Raw and adjusted outcomes, intervals, denominators, diagnostics, and existing robustness results. |
| `results/methods_extension/` | All numerical extension results, including ESS, balance, paired changes, and survival diagnostics. |
| `research/` | Copies of complete relevant ABS research packages, original source code, permitted caches, protocols, logs, and earlier decision records. |
| `verification/` | Copy hashes and provenance, poster relocation hashes, preservation checks, report page checks, and visual review record. |
| `scripts/` | Package assembly, report rendering, and verification code. |
| `supporting_visuals/` | Additional diagrams and alternative views of the existing results, supplied separately from the unchanged poster. |

## Research scope

The archive preserves `abs_poster_final`, `abs_inventory_paper`, `abs_methods_extension`, `abs_causal_feasibility`, `abs_causal_phase2`, `abs_research_100_ideas`, and the historical `Research/abs` material. The historical searches and rejected causal designs are included to disclose research history, not as a menu of additional discoveries. The copied source analyses and results use their original relative directory structure under `research/`.

The package includes the permitted source caches needed to document the final inventory analysis. It does not duplicate the large full Statcast database, virtual environments, unrelated class work, or alternative non-ABS projects. Those remain in their original folders. Earlier drafts may contain broader novelty language; the new literature and contribution reports, and the finished poster's originality assessment, provide the current interpretation.

## Reproduction and preservation

Original research files remain at their previous locations. Only the three finished poster artifacts are relocated; compatibility symlinks at the original paths keep existing references working. No poster text, layout, chart, or embedded workbook is changed. A research archive link also points to each relocated poster rather than creating another competing final copy.

Original analysis scripts are preserved without path edits. Their instructions assume execution from the STC220 repository root with the existing `analysis/.venv`; see [paper reproduction](research/abs_inventory_paper/reproduction.md) and [extension instructions](research/abs_methods_extension/README.md). The archive is a provenance copy, not a fully portable raw-data download. Historical preservation snapshots describe the filesystem when those analyses ran; creating this new package adds files and does not retroactively alter those snapshots. Do not rerun frozen builds merely to view the results.

To rebuild only these reports from the STC220 root:

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/scripts/build_reports.py'
```

The renderer uses ReportLab, PyMuPDF, and macOS Times New Roman fonts. It checks page counts and creates internal preview images in `verification/report_previews/`. The existing research environment versions are recorded in `research/abs_methods_extension/logs/environment.json`. Source references in the reports were checked directly during preparation; the literature review is bounded rather than an exhaustive priority search.

Before submission, the finished poster still needs the author and affiliation/advisor placeholders completed. They remain unchanged in this package, as requested. No submission or external message has been sent.
