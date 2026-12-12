"""Produce the concise submission checklist and transparent supporting record."""
from pathlib import Path
import csv, hashlib, importlib.metadata, json, textwrap
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from drawing import NAVY, BLACK

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    v=read(R/'verification.json');assert v['all_checks_passed']
    visual=read(R/'visual_review.json')
    assert visual['pdf_sha256']==sha(OUT/'am3125_finalposter.pdf')
    assert visual['svg_sha256']==sha(OUT/'am3125_finalposter.svg')
    assert visual['full_page_inspected'] and visual['all_columns_inspected']
    D=read(R/'chart_data.json')
    claims=[]
    def add(location,claim,value,unit,source):claims.append(dict(location=location,claim=claim,value=value,units=unit,source=source))
    for q in D['baseline']:
        for k in ['estimate','ci_low','ci_high']:
            add('Section 2 / supporting difference intervals',q['role']+' '+q['outcome']+' '+k,q[k],q['units'],'abs_inventory_paper/tables/unified_outcomes.csv')
    for k,n,name in [(114908,129786,'eligible defensive called balls'),(797,3103,'defensive requests'),(198,1799,'defensive successful challenges')]:
        for label,value,unit in [('retained',k,'pitches or requests'),('original',n,'pitches or requests'),('retention',100*k/n,'%')]:
            add('Section 3',name+' '+label,value,unit,'abs_poster_final/logs/audited_rows_Defense.pkl.gz; scripts/audit_numbers.py')
    for q in D['counts']:
        for k in ['n','retained_n','corrections','retained_corrections','opportunity_pct','correction_pct']:
            add('Section 5 / count denominator supplement',f"{int(q['balls'])}-{int(q['strikes'])} {k}",q[k],'count or within-count %','results/count_denominators.csv; scripts/audit_numbers.py')
    for q in D['scatter']:
        for k in ['retention_pct','estimate','ci_low','ci_high']:
            add('Section 6 scatter',q['rule']+' '+k,q[k],'% or one-minus-two successes / 1000 called balls','FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv' if q['type']=='original_nine' else 'FINAL PRESENTATION/abs_hostile_review/results/relaxation_estimates.csv')
    for q in D['relaxations']:
        if q['rule'] in ['reference','omit_inning','omit_count','omit_geometry']:
            add('Section 4',q['rule']+' successful-challenge retention',q['correction_pct'],'%','results/recomputed_success_retention.csv')
    for q in D['bridge']:
        if q['outcome']=='yield_difference' and q['method'] in ['full_overlap','full_fit_matched_target']:
            for k in ['estimate','ci_low','ci_high']:add('Section 6',q['method']+' '+k,q[k],'one-minus-two successes / 1000 called balls','abs_poster_final/tables/bridge_results.csv')
    for name,value in [('paired change',4.970051937025491),('paired CI low',3.662025417300929),('paired CI high',6.278078456750053)]:
        add('Section 6',name,value,'successes / 1000 called balls','abs_methods_extension/results/selection_bridge_changes.csv')
    for name,value,source in [('point-magnitude reduction',D['shrink_pct'],'results/chart_data.json; 100*(1-abs(restricted/full))'),('0-0 retention',100*181/482,'results/count_denominators.csv'),('0-0 original composition',100*482/1799,'results/count_denominators.csv'),('0-0 retained composition',100*181/198,'results/count_denominators.csv'),('overturn-favoring geometry',100*5657/129786,'abs_poster_final/logs/audited_rows_Defense.pkl.gz')]:
        add('Sections 4-6',name,value,'%',source)
    for name,value in [('unweighted',.6639930353469329),('weighted',.015645972698984663)]:
        add('Section 1','defense maximum absolute standardized mean gap '+name,value,'fixed full-cohort pooled within-group SD units','results/recomputed_cohort_and_balance.csv; frozen model feature design')
    for name,value in [('explored games',1339),('batting opportunities',58503),('defense opportunities',129786),('protected games',483),('minimum opportunities per level',5),('minimum distinct games per level',3)]:
        add('Section 1 / footer',name,value,'count','results/numerical_audit.json; scripts/audit_numbers.py; game split metadata')
    with (R/'claim_ledger.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(claims[0]));w.writeheader();w.writerows(claims)

    checklist=[
      ('Foundation and preservation',[
        'PASS: User-authorized foundation: poster_abs_mlb_final.pdf. Three columns and six borderless sections preserved; earlier versions unchanged.',
        f"PASS: {v['prior_file_records_preserved']:,} earlier file records and {v['prior_poster_hashes_verified']} poster/figure hashes checked. All 483 reserved games remain unopened.",
      ]),
      ('Numerical and statistical checks',[
        'PASS: Independently rebuilt opportunity-only support masks, recovered saved weights and balance, and recomputed adjusted means from exploration-only pitch rows. No new model or hypothesis test.',
        'PASS: Retention 114,908/129,786 = 88.5%; 797/3,103 = 25.7%; 198/1,799 = 11.0%. Combining location bands retains 98.1% of successes.',
        'PASS: At 0-0, retention is 181/482 = 37.6%; composition among retained successes is 181/198 = 91.4%. Every heatmap denominator is positive; zeros indicate none retained.',
        'PASS: Fixed-function difference -5.41 to -0.44 per 1,000 called balls. Paired change +4.97 [3.66, 6.28]. The 92% reduction refers to point-estimate magnitude.',
        'PASS: All 12 marginal behavior intervals, six supporting difference intervals, and 12 sensitivity rules agree with original outputs. Exported marker and interval coordinates checked.',
      ]),
      ('Print and communication checks',[
        f"PASS: One 40 x 30 inch vector page; embedded fonts; editable SVG text; 12,000 x 9,000 preview at 300 dpi. {v['final_words']} words, unchanged from the foundation. No overlapping text or clipped elements.",
        'PASS: Full-page and close-up PDF renders inspected. Executive: event coverage and its practical relevance lead. Researcher: targets, denominators and uncertainty are explicit. Professor: prior work and limits are distinguished. Designer: aligned figures, dark text, restrained colors.',
      ]),
      ('Scientific limits that remain',[
        'One remaining challenge reflects a prior failure. These adjusted associations do not identify a causal scarcity effect or an optimal strategy. The support rule is an exploratory choice; changing the population does not establish less bias or greater accuracy. An interval including zero does not establish zero.',
        'Eligibility and geometry are proxies. Working intervals condition on support/preprocessing and omit research-selection uncertainty. The narrow empirical contribution is this ABS event-coverage audit; publication priority and independent confirmation are not established. Audience reviews are desk assessments, not human-comprehension tests.',
      ]),
    ]
    title='The Last Challenge - Final verification'
    lines=[title,'']
    for h,items in checklist:lines.extend([h,*['- '+x for x in items],''])
    (OUT/'final_verification_checklist.txt').write_text('\n'.join(lines)+'\n')
    c=canvas.Canvas(str(OUT/'final_verification_checklist.pdf'),pagesize=(612,792),initialFontName='Arial',initialFontSize=11)
    c.setTitle(title);c.setAuthor('Aryan Moore');y=750
    c.setFillColor(HexColor(NAVY));c.setFont('Arial-Bold',20);c.drawString(42,y,title);y-=30
    for heading,items in checklist:
        c.setFillColor(HexColor(NAVY));c.setFont('Arial-Bold',12);c.drawString(42,y,heading);y-=19
        for text in items:
            words=text.split();line='';wrapped=[]
            for word in words:
                candidate=(line+' '+word).strip()
                if pdfmetrics.stringWidth(candidate,'Arial',11)>518:wrapped.append(line);line=word
                else:line=candidate
            if line:wrapped.append(line)
            c.setFillColor(HexColor(BLACK));c.setFont('Arial',11)
            for line in wrapped:c.drawString(48,y,line);y-=14
            y-=5
        y-=8
    assert y>27,y
    c.showPage();c.save()
    d=pymupdf.open(OUT/'final_verification_checklist.pdf');assert len(d)==1
    d[0].get_pixmap(dpi=150).save(OUT/'build/checklist.png')
    (OUT/'verification.md').write_text('# Final verification\n\n'+ '\n\n'.join('## '+h+'\n\n'+'\n\n'.join(items) for h,items in checklist)+'\n\nThe detailed machine-readable records are in `results/verification.json`, `results/numerical_audit.json`, `results/visual_review.json` and `results/claim_ledger.csv`.\n')
    (OUT/'README.md').write_text('''# The Last Challenge - final submission

Use **am3125_finalposter.pdf** for submission. The user authorized the latest completed six-section `abs_mlb_poster_final/poster_abs_mlb_final.pdf` as the foundation. All previous versions remain unchanged.

- `am3125_finalposter.pdf`: one 40 x 30 inch vector page with embedded fonts.
- `am3125_finalposter.svg`: editable text and vector shapes; Arial font family.
- `am3125_finalposter_preview.png`: 12,000 x 9,000 pixels at 300 dpi.
- `final_verification_checklist.pdf` / `.txt`: concise checks and unresolved limits.
- `supporting_notes.md`: complete methods, raw/adjusted estimates and CIs, exact support bands, count denominators, sensitivity key, interpretation and literature.
- `figures/`: six reusable vector PDF/SVG and PNG exhibits.
- `results/`: independent numerical checks, claim ledger, export checks, hashes and visual-review record.
- `sources/`: frozen supporting tables, prior audit reports and the submission brief.

The composition remains three columns read top-to-bottom, then left-to-right. The revision clarifies prior work, motivation, exact groups, weighting/balance, marginal versus difference intervals, retained/original counts, the mechanism of sparse support, the two 0-0 denominators, and fixed-function population changes. Secondary sensitivity points and all original confidence intervals remain. No new research or analysis search was conducted.

## Reproduction

From the STC220 project root, using its existing Python environment:

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/audit_numbers.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/build.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/support.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/verify.py"
```

Inspect the full-page and three close-up renders under `build/`; record their final PDF/SVG hashes in `results/visual_review.json`. Then run `scripts/reports.py` and `scripts/package.py` with the same interpreter. Reports/package scripts require a visual-review record matching the final artifact hashes. The database and exploration-only caches remain local project inputs; this is not a standalone raw-data downloader. Fonts use the existing macOS Arial installation. SVG editability is structurally verified; no native-editor round trip is claimed.

## Reading the conclusion

This is an exploratory, measured example of unequal event coverage under a particular support rule. Conservation has prior research; target changes under restriction are established statistics. The contribution is the observed degree, geometry/count structure and constant-function estimate bridge in ABS data. It does not identify a causal challenge-availability effect, an optimal strategy or runs/wins gained. The 483 reserved games were not used for confirmation. Working intervals omit support/preprocessing and research-selection uncertainty.

The Princeton poster guide informed visual hierarchy, logical flow and concise text: https://libguides.princeton.edu/posters. Desk reviews against the executive, researcher, professor and designer questions are not actual audience tests or an assurance of a course grade.
''')
    old_report=(OUT/'numerical_audit_report.txt').read_text()
    start=old_report.index('PASS: Reconstructed')
    (OUT/'numerical_audit_report.txt').write_text('THE LAST CHALLENGE - NUMERICAL AUDIT\n\nStatus: complete. The user authorized poster_abs_mlb_final.pdf as the foundation; the final export is am3125_finalposter.pdf.\n\n'+old_report[start:])
    packages=['pandas','numpy','scipy','patsy','scikit-learn','reportlab','PyMuPDF','Pillow']
    versions={p:importlib.metadata.version(p) for p in packages}
    (R/'environment.json').write_text(json.dumps(versions,indent=2)+'\n')
    (OUT/'requirements.txt').write_text('\n'.join(k+'=='+val for k,val in versions.items())+'\n')
    print('Wrote one-page verification checklist, supporting record and',len(claims),'claim entries; bottom margin',round(y,1))

if __name__=='__main__':main()
