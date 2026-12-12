# Pitch surprise × execution pilot

Start with [go_no_go.md](go_no_go.md). The recommendation is **NO-GO: keep the finished ABS poster unchanged**.

The five requested reports are included, along with three PNG/PDF figures, actual-data results, source metadata/code, independent UUID validation, and reproducible Python scripts. All results are exploratory. No protected-game outcomes or whole-season OpenCommand files were downloaded.

From the repository root, using the existing project environment:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python pitch_surprise_execution_pilot/scripts/run_all.py
```

The code reuses the original bounded OpenCommand 2025 gzip prefixes from `new_baseball_research_discovery/sources/`, and queries only 2025 regular-season pitches from `Data/MLB.sqlite` through a read-only connection. Source metadata and eight 2025 validation feeds are cached here. It never runs the earlier discovery scripts or writes into previous research folders. Reproduction requires those source files and the existing Statcast database; this folder is not a raw-data redistribution of the entire dataset.

- `audit.py` checks availability, sample denominators, quality flags, numeric tracking and independent UUID feeds. Seven API/local pitch-number differences are explained by timer awards. No outcome-dependent matching is used.
- `features.py` builds daily chronological pitch-family probabilities from prior days only and constructs all-pitch outcomes and glove-relative errors.
- `models.py` runs the outcome-free information gate, fixed-effects associations, target/pitcher sensitivity checks, four requested classifiers plus the interaction-only nested ablation, and paired loss intervals. There is no tuning or pitch-type selection.
- `report.py` builds the reports and numerical interaction contrasts. `figures.py` builds the three figures from saved results.
- `verify.py` checks source preservation, probability identities, independent SQL history counts, target-distance arithmetic, UUID validation and recomputed prediction metrics.

The sample is 76,380 pitches in 285 September 2025 games: 27,983 training pitches and 48,397 later evaluation pitches. Its source prefix is nonrandom and the later dates have already been explored. The result is a decision pilot, not season-wide confirmation or a causal coaching recommendation.

Numerical CSVs are in `results/`, including denominators, joint support, family-prediction diagnostics, association coefficients, all sensitivity contrasts, all four models' losses and paired improvements, and contact-data coverage. Prediction and analysis row pickles retain keys for independent reproduction. Figure 02's standardized curves are linear-model estimates without pointwise bands; the accompanying panel shows clustered uncertainty for the prespecified near/far slope contrast.

The target-inference source snapshot is reused only for its training-only calibration function. Its full-season export is excluded from primary predictive inputs. Raw pre-release glove position also remains an uncertain intent proxy and depends on retrospective camera geometry. Full assumptions are in [research_question.md](research_question.md).

Credit Tom Kim/OpenCommand. Source data: [Hugging Face](https://huggingface.co/datasets/tomdoyo/open-command), under CC BY-NC-SA 4.0; pipeline: [GitHub](https://github.com/tomdoyo/open-command). Literature sources and scope of inspection appear in [literature_gap.md](literature_gap.md).

`logs/preservation_before.json` records pre-existing file metadata; `logs/poster_hashes.json` records poster content hashes. Final checks are in `logs/verification.json`. Environment versions and input hashes are also recorded.
