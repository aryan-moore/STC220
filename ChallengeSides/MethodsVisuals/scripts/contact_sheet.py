"""Contact sheet of the six main figures plus the optional seventh (review aid, not a poster)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent
FIGS = sorted(OUT.glob("[A-E]_*/[A-E]_*.png"))
assert len(FIGS) == 5, FIGS
COLW, PAD, LAB = 1300, 50, 60
try:
    font = ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", 34)
except OSError:
    font = ImageFont.load_default()
thumbs = []
for p in FIGS:
    im = Image.open(p).convert("RGB")
    tw = round(COLW * im.width / 3300)              # preserve relative print size
    im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
    thumbs.append((p, im))
cols = [thumbs[0::2], thumbs[1::2]]
heights = [sum(im.height + LAB + PAD for _, im in c) for c in cols]
sheet = Image.new("RGB", (2 * COLW + 3 * PAD, max(heights) + PAD), "white")
d = ImageDraw.Draw(sheet)
for ci, c in enumerate(cols):
    x, y = PAD + ci * (COLW + PAD), PAD
    for p, im in c:
        tag = p.stem.replace("_", " ") + ("   (optional)" if "Optional" in p.stem else "")
        d.text((x, y), tag, fill="#555555", font=font)
        y += LAB
        sheet.paste(im, (x, y))
        d.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline="#cccccc", width=2)
        y += im.height + PAD
sheet.save(OUT / "CONTACT_SHEET.png")
print("wrote CONTACT_SHEET.png", sheet.size)
