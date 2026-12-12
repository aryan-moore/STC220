"""Package completed review artifacts without replacing any earlier file."""
from pathlib import Path
import json,hashlib,shutil,zipfile

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 v=json.loads((R/'verification.json').read_text());assert v['passed']
 visual=json.loads((R/'visual_review.json').read_text());assert visual['passed']
 assert visual['poster_sha256']==sha(OUT/'am3125_instructor_revision.pdf'),'Inspect the current PDF before packaging.'
 old=json.loads((R/'prior_files.json').read_text())
 copies=[]
 for ext in ['.pdf','.svg','_preview.png']:
  name='am3125_instructor_revision'+ext;target=ROOT/name
  assert name not in old,('Refusing to replace a pre-existing original',name)
  shutil.copy2(OUT/name,target);assert sha(target)==sha(OUT/name)
  copies.append(dict(file=str(target.relative_to(ROOT)),sha256=sha(target)))
 (R/'root_delivery_copies.json').write_text(json.dumps(copies,indent=2)+'\n')
 readme="""THE LAST CHALLENGE - ACTUAL INSTRUCTOR REVISION

Main review copy: am3125_instructor_revision.pdf (40 inches wide x 30 high).
The same PDF, editable SVG, and 300-dpi preview are also in the STC220 root.
These new files do not replace any original poster.

What changed
  Six sections in three columns, read down left, then center, then right.
  Separate baseball and comparison-population questions.
  Real methods flowchart with the original fitted weights fixed across masks.
  Population rates, compatible frequency-success calculation, shared coverage
  and sensitivity rows, actual Feduccia case, count matrices, and conclusions.
  Explicit denominators, signed-difference units and confidence intervals.
  The continuation adds Aranda's earlier failed TB batting review to the case
  and a standalone team-allowance sequence graphic. All plotted rate/contrast
  tables are byte-identical to the previous revision. That complete revision
  is preserved in ../abs_instructor_revision_archives/revision_01_package.zip.

Read these
  annotation_response.pdf / .txt: all 13 actual comments plus Maloof's priorities.
  case_study_analysis.pdf / .txt: the verified Feduccia and Heineman examples,
    group support and actual shared-team challenge history. Reused verbatim
    from the prior verified Maloof analysis; no claim of a new discovery.
  methods_evaluation.pdf / .txt: six-page existing methods/diagnostic evaluation.
  verification_report.pdf / .txt: claim values, sources, definitions and limits.
  results/verification.json: numerical, preservation and export checks.
  results/quantitative_claims.csv: claim-by-claim evidence mapping.
  results/plotted_coverage_and_estimates.csv: all 13 displayed specifications.
  results/plotted_adjusted_behavior.csv: means, differences and 95% intervals.
  results/count_denominators.csv: all heatmap numerators and denominators.
  figures/: standalone vector figures, editable SVGs and PNGs.
  figures/06_team_challenge_history.pdf / .svg / .png: both actual TB reviews,
    reconstructed allowance 2 to 1 to 1, and the strict versus pooled support.
  results/case_history_verification.json: raw-record replay and source hashes.
  presentation_notes.txt: factual cues and likely questions for your own spoken
    explanation; not a generated presentation script or an authorship claim.

Your wording
  author_review/poster_text.json is the editable factual text source.
  author_review/wording_brief.txt and .csv specify what each unclear passage
    needs to communicate. They are an information checklist, not a new essay.
  Clear original factual sentences have been retained where possible.
  New wording remains a factual proposal, not a claim of your authorship or
    approval. Write or approve the final language personally before submission.
  SVG labels are real editable text. Longer edits may require reflow.

Reproduce in the existing STC220 workspace
  From STC220, run:
  PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_instructor_revision/scripts/run_all.py'

  This runs the frozen numerical audit, builds PDF/SVG/PNG and reports, and
  checks support, exported coordinates, all original files and protected-game
  separation. It does not optimize coefficients, tune rules or read reserved
  outcomes. It relies on the existing exploration-only audited rows, original
  model coefficients and prior result tables elsewhere in STC220. The exact
  input paths/hashes are in results/input_hashes.json. This archive is a
  reproducible extension of that workspace, not a complete raw-data release.

  Python dependencies: numpy, pandas, scipy, scikit-learn, patsy, reportlab,
  PyMuPDF, Pillow. Arial regular/bold are read from macOS Supplemental fonts.
  The prior case/diagnostic source code is preserved in sources/. The copied
  supplements/diagnostic exhibit are reused evidence, not newly fitted outputs.
  PDF metadata are deterministic for newly generated artifacts.

  After changing text, rerender and visually inspect. Do not assume a previous
  visual-review record covers new edits. package.py refreshes the root copies
  and archive only after verification and an appropriate visual-review record.

Scope
  All results are exploratory. Availability is endogenous to prior failures.
  Overlap weighting balances measured features approximately; causal effects,
  optimal challenge strategy and all umpire errors are not identified.
  Rare-event exclusion depends on the specified grouping design. A smaller
  absolute gap is not proof of reduced bias or no association. Working CIs
  condition on grouping/preprocessing and are not simultaneous bands.
  All 483 reserved games remain protected. No new hypothesis search, model
  fitting, raw-database query, instructor message or external submission.

The brief mentions 12 comments; the actual PDF has 13 unique substantive
annotations, including Trevor's overall summary. All 13 were read and addressed.
"""
 (OUT/'README.txt').write_text(readme)
 manifest={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json' and '__pycache__' not in p.parts}
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 target=OUT.parent/'abs_instructor_revision_package.zip'
 with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for p in sorted(OUT.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts:z.write(p,arcname=str(Path(OUT.name)/p.relative_to(OUT)))
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  for name,h in manifest.items():assert hashlib.sha256(z.read(str(Path(OUT.name)/name))).hexdigest()==h
 print(json.dumps(dict(poster_in_stc220=str(ROOT/'am3125_instructor_revision.pdf'),package=str(target),content_hashes=len(manifest),bytes=target.stat().st_size),indent=2))

if __name__=='__main__':main()
