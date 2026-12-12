"""Create a one-page proposal-ready feasibility brief from saved results only."""
from pathlib import Path
import json
import os
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "analysis/.mplconfig"))
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader

DATA = ROOT / "results/defensive_inventory"
FIG = ROOT / "figures/defensive_inventory"
OUTPUT = ROOT / "reports/pdf/defensive_abs_hypothesis_feasibility.pdf"


def ascii_text(text):
    for before, after in [("−", "-"), ("–", "-"), ("—", "-"), ("≥", ">="), ("≤", "<="), ("×", "x"), ("’", "'")]:
        text = text.replace(before, after)
    return text


def main():
    counts = pd.read_csv(DATA / "sample_counts.csv")
    effects = pd.read_csv(DATA / "primary_effects.csv")
    overlap = pd.read_csv(DATA / "primary_overlap.csv").set_index("fielding_inventory")
    specific = pd.read_csv(DATA / "specificity_regional_effects.csv")
    contrast = pd.read_csv(DATA / "specificity_contrast.csv").iloc[0]
    sensitivity = pd.read_csv(DATA / "boundary_sensitivity.csv")
    result = effects[effects.model.eq("Expanded controls")].iloc[0]
    hitter = effects[effects.model.eq("Within hitter")].iloc[0]
    pitcher = effects[effects.model.eq("Within pitcher")].iloc[0]
    counts = counts[counts.definition.eq("uncertainty_20_80")].set_index("fielding_inventory").reindex([2,1,0])
    def interval(r):
        return f"{100*r.estimate:+.2f} pp (95% CI {100*r.ci_low:+.2f} to {100*r.ci_high:+.2f})"
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8.4, "axes.spines.top":False, "axes.spines.right":False})
    fig, axes = plt.subplots(1,2,figsize=(7.5,2.35),layout="constrained",gridspec_kw={"width_ratios":[1.25,1]})
    for ax, data, labels, title in [(axes[0], effects, ["Cell-standardized","Expanded controls","Within hitter","Within pitcher"], "Adjusted comparisons"),
        (axes[1], specific, ["Borderline","Clearly inside","Clearly outside"], "Specificity analysis")]:
        y = np.arange(len(data))
        ax.errorbar(100*data.estimate,y,xerr=100*np.array([data.estimate-data.ci_low,data.ci_high-data.estimate]),
                    fmt="o",capsize=2.5,color="#246b78",markersize=4)
        ax.axvline(0,color=".4",lw=.8)
        ax.axvspan(-2,2,color="#e9f0f2",zorder=-1)
        ax.set(yticks=y,yticklabels=labels,title=title,xlabel="Swing difference: 0 minus 1 (pp)")
        ax.invert_yaxis()
    image_path = FIG / "one_page_evidence.png"
    fig.savefig(image_path,dpi=240,bbox_inches="tight")
    fig.savefig(FIG/"one_page_evidence.svg",bbox_inches="tight")
    plt.close(fig)

    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    c = canvas.Canvas(str(OUTPUT),pagesize=(612,792))
    c.setTitle("Defensive ABS inventory and hitter decisions - feasibility")
    c.setAuthor("STC 220 research project")
    margin, width = 36, 540
    navy, teal, muted = HexColor("#16324f"), HexColor("#246b78"), HexColor("#4e5b66")
    styles = {
        "body":ParagraphStyle("body",fontName="Helvetica",fontSize=9.4,leading=12,textColor=navy,spaceAfter=0),
        "small":ParagraphStyle("small",fontName="Helvetica",fontSize=8.1,leading=10,textColor=muted),
        "title":ParagraphStyle("title",fontName="Helvetica-Bold",fontSize=17,leading=19,textColor=navy),
        "head":ParagraphStyle("head",fontName="Helvetica-Bold",fontSize=10.1,leading=12,textColor=teal),
    }
    y = 756
    def paragraph(text, kind="body", gap=5):
        nonlocal y
        p=Paragraph(ascii_text(text),styles[kind]); _, height=p.wrap(width,1000)
        p.drawOn(c,margin,y-height); y -= height+gap
        assert y >= 28, f"Content exceeds one-page area: y={y}"
    paragraph("PRINCETON STC 220 | EXPLORATORY FEASIBILITY BRIEF", "head",7)
    paragraph("Does defensive ABS inventory change<br/>borderline swing decisions?", "title",8)
    paragraph("<b>Hypothesis:</b> Hitters take more borderline pitches when the <b>fielding team</b> has zero rather than one challenge, because a called ball cannot be overturned by that team. Batting-team inventory is separately controlled.",gap=8)

    rows = [["Fielding inventory","Borderline pitches","Games","Hitters","Pitchers"]]
    for state,r in counts.iterrows():
        rows.append([str(state),f"{int(r.pitches):,}",f"{int(r.games):,}",f"{int(r.hitters):,}",f"{int(r.pitchers):,}"])
    table=Table(rows,colWidths=[115,135,90,100,100],rowHeights=[19,17,17,17])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),navy),("TEXTCOLOR",(0,0),(-1,0),white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTNAME",(0,1),(-1,-1),"Helvetica"),
        ("FONTSIZE",(0,0),(-1,-1),8.6),("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ROWBACKGROUNDS",(0,1),(-1,-1),[HexColor("#edf3f5"),white]),
        ("LINEBELOW",(0,-1),(-1,-1),.5,HexColor("#cad6db"))]))
    tw,th=table.wrap(width,1000);table.drawOn(c,margin,y-th);y-=th+6
    paragraph(f"Frozen exploration games only (1,339); 483 reserved games were not accessed. Borderline = saved human-call probability 20-80%. Common support retains {int(overlap.loc[0,'retained']):,} zero- and {int(overlap.loc[1,'retained']):,} one-inventory pitches in 274 inning/count/batting-inventory/location cells.","small",5)

    picture=ImageReader(str(image_path)); iw,ih=picture.getSize(); height=width*ih/iw
    c.drawImage(picture,margin,y-height,width=width,height=height);y-=height+3
    paragraph("Bars are conditional game-clustered 95% intervals. Negative = more takes with defense exhausted. Shading marks a +/-2-point planning yardstick; player comparisons use different supported samples.","small",7)
    paragraph("Observed association and baseball relevance", "head",3)
    paragraph(f"Expanded estimate: <b>{interval(result)}</b>. A 2-point change is two altered decisions per 100 borderline pitches; its hitting value is unknown. Approximate 80%-power detectable magnitude is <b>{result.detectable_effect_80pct_pp:.2f} pp</b>, so 1-2-point effects remain hard to resolve. Within-hitter: {100*hitter.estimate:+.2f} pp; within-pitcher: {100*pitcher.estimate:+.2f} pp, with wide intervals.",gap=6)
    paragraph("Prespecified specificity and sensitivity", "head",3)
    paragraph(f"Borderline minus the equal-weight clear-inside/outside difference: <b>{interval(contrast)}</b>. This does not distinguish a boundary-specific response. All specified boundary/support sensitivities are shown separately; estimates range from {100*sensitivity.estimate.min():+.2f} to {100*sensitivity.estimate.max():+.2f} pp, on changing supported populations.",gap=6)
    paragraph("Project-selection recommendation", "head",3)
    paragraph("<b>Do not adopt this directional mechanism as the main hypothesis with the current sample.</b> An exploratory association study is feasible, but precision at a 2-point scale, within-player interpretation, and specificity are insufficiently clear. This is not evidence that the true effect is zero.",gap=6)
    paragraph("Adjustment uses exact inning/count/batting inventory/location cells plus continuous location, pitch characteristics, handedness and game situation. Exhaustion is endogenous; umpire IDs and verified per-pitch legal challenge eligibility are unavailable. Conditioning on offered pitches does not identify a total causal ABS effect.","small",4)
    paragraph('Source: validated MLB.sqlite and frozen training model. Rules: <link href="https://baseballsavant.mlb.com/abs" color="#246b78">MLB ABS</link>. Full counts, methods, and all sensitivities: results/defensive_inventory/. No p-value-based selection.',"small",0)
    assert y >= 30
    c.showPage();c.save()
    reader=PdfReader(str(OUTPUT));assert len(reader.pages)==1
    text=reader.pages[0].extract_text()
    for expected in ["37,070","14,739","3,916","-0.52","-2.57","+1.52","Do not adopt"]:
        assert expected in text,expected
    print(f"Created one-page PDF; remaining bottom space {y:.1f} points: {OUTPUT}")


if __name__=="__main__":
    main()
