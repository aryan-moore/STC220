# Repository layout and cleanup record

The November 28, 2026 reorganization groups course submissions, research packages,
and finished reports. Shared `analysis/`, `results/`, and `figures/` directories
remain in place because multiple studies depend on them.

## Main path changes

| Previous location | Current location |
| --- | --- |
| Loose SEC scripts, tests, and workbooks in `Research/` | `Research/player_value/` |
| `outputs/` | `Research/player_value/outputs/` |
| `abs_research_exploration/` | `Research/abs/exploration/` |
| `phase2/` | `Research/abs/score_role_phase2/` |
| `final_project_decision/` | `Research/abs/decision_2026_11_17/` |
| `output/pdf/` | `reports/pdf/` |
| Three loose research-proposal PDFs | `reports/proposals/` |
| `proposal_outputs/` | `reports/proposals/trajectory_revision/` |
| Loose Prompt 3 and team-proposal submissions | `Assignments/Prompt03/` and `Assignments/TeamProposal/` |
| Empty scratch directory and leftover output metadata | `.local/` |

Moved scripts' root calculations, data/output paths, report destinations, run
instructions, and local Markdown links were updated. No research model was
rerun, and no statistical specification, numerical result, figure, PDF, or frozen
protocol was revised. The nested `STC221/` Git checkout, source databases,
SQLite sidecars, and `analysis/.venv` remain at their original locations.

## Preservation and historical verification

- [manifest.json](reorganization_2026_11_28/manifest.json) records directory moves,
  each relocated file, and the before/after hashes of edited text files.
- [before.json](reorganization_2026_11_28/before.json) records pre-cleanup file
  metadata without opening databases or pitch caches.
- [original_text.zip](reorganization_2026_11_28/original_text.zip) preserves the
  exact original bytes of every edited existing text file, under its old path.
- [verification.json](reorganization_2026_11_28/verification.json) records cleanup
  checks, syntax validation, local links, and relevant existing test results.

Frozen research manifests retain their original paths and hashes. Their old
preservation checks can therefore flag the intentional path and documentation
edits from this cleanup. Translate old paths using the relocation manifest and
consult the original-text archive to audit those differences. Do not replace
historical research manifests merely to make their old source hashes match.

No data analysis is needed to verify this reorganization: unchanged files retain
their inode, device, byte size, and modification time; edited text is checked
against its archived original and recorded current hash. The verification scope
excludes Git internals, virtual-environment contents, and Python bytecode caches.

## Conventions for future work

1. Start at the root README and add each new study to the research index.
2. Keep shared methods in `analysis/`; use dated subdirectories for new study code
   and matching `results/` directories for its outputs, following the recent work.
3. Keep standalone packages under `Research/abs/` and workbook work under
   `Research/player_value/`.
4. Put finished feasibility PDFs in `reports/pdf/` and submitted proposals in
   `reports/proposals/`. Keep study-specific drafts with their study.
5. Put disposable local scratch work in ignored `.local/`. Preserve frozen split
   files and research provenance. New ABS analyses remain limited to the
   previously authorized 1,942 training/exploration games.
