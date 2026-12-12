"""One-line leave-one-team-out formula: R_(-t) = exp(gamma_hat_(-t)), t = 1,...,30.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ModelEquation/scripts/build_loto_formula.py
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(HERE / ".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42, "mathtext.fontset": "stix"})
fig = plt.figure(figsize=(4, 0.5))
fig.text(0.5, 0.5, r"$R_{(-t)} = \exp\left(\hat{\gamma}_{(-t)}\right),\qquad t = 1, \ldots, 30$",
         fontsize=16, color="#1a1a1a", ha="center", va="center")
for ext in ("svg", "pdf", "png"):
    fig.savefig(HERE.parent / f"LOTO_Formula.{ext}", dpi=300, facecolor="white",
                bbox_inches="tight", pad_inches=0.06)
print("wrote", HERE.parent / "LOTO_Formula")
