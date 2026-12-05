# New baseball research discovery

**Best conditional candidate: new idea 29, separating pitch surprise from execution. Alternatives: 73 and 3. No unconditional GO and no automatic poster replacement.** The credible narrow gap uses public pre-pitch glove measurements; general sequencing is already studied. The existing ABS poster remains the safer deliverable for Sunday, December 6 unless the limited new measurement/validation question is the intended contribution.

All 100 exact IDs were operationalized, given source links, audited and ranked. 41 ideas have an executed effect/forecast fit (22 shares29’s contrast). The remaining rows explicitly have feasibility/audit evidence only. No effect was fabricated for missing lead, steal, injury or coach data. 48 scalar contrasts and 20 chronological forecast comparisons are logged; nulls and failed numerical runs are retained. This is exploratory discovery, not confirmation.

Start with `final_recommendation.md`, then `top_5_proposals.md` and `rankings_100.csv`. `literature_screen.md` has source access status and all 100 literature dispositions. `data_feasibility.md` describes populations/coverage. `empirical_screening.md` reports every retained scalar contrast. `top_15_analysis.md` covers the ranked15 plus disposition of the user’s original15.

## Reproduction

Use `analysis/.venv/bin/python` from the repository root. Set `OPENBLAS_NUM_THREADS=1` and `VECLIB_MAXIMUM_THREADS=1` for the sparse fits. Initial `common.py` freeze must not be rerun. `registry.py` is the original pre-fit registry generator; the immutable CSV/hash is under `logs/`, and `build_reports.py` updates final evidence from that copy.

Run: `audit.py`, `historical_audit.py`, `fetch_command_pilot.py`, `command_join_audit.py`, `screen.py`, `forecast.py`, `focused_audits.py`, `command_extension.py`, `command_sequence.py`, `command_prediction.py`, `walk_robustness.py`, `more_priority.py`, `build_reports.py`, `figures.py`, `verify.py` in `scripts/`. Network fetches are bounded and cached. For a fresh literature full-text audit use `literature_thesis.py`, then `clean_literature_log.py`; the paper cache stays in `/private/tmp`, outside deliverables. The source/URL log is provided; literature judgment itself is not a mechanical reproducible search ranking.

No2026 protected game outcome was accessed. All 483 protected IDs are excluded. New response screens use permitted2026 games through August; September availability was audited but no new September 2026 response models were run. Existing ABS work already explored these data, so neither that period nor retrospective reanalysis is independent confirmation. New 2025 source prefixes are exploratory too. An unqueried2024/2025 endpoint/period can be reserved after checking historical access, or2027 can be prospective; the latter cannot support this Sunday’s poster.

The local MLB database is read-only. TM.sqlite is unused because public provenance was not established. All 3,854 pre-existing snapshot files, including the finished poster, remain unchanged. No poster was built.

`logs/confirmation_reserve.json` explicitly reserves prospective2027 MLB outcomes. They remain untouched and are unavailable for Sunday. Earlier local seasons are not certified independent confirmation.
