"""Shared figure style: the dataviz skill's validated default palette, thin marks, recessive axes."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = "/private/tmp/claude-501/hg-repo/docs/research/program/analyses/figures"
os.makedirs(FIG, exist_ok=True)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#4a3aa7"
SERIES = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, VIOLET]
INK, INK2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
LADDER = ["survive", "survive the rules", "hunt 1 passive", "hunt 1 aggressive", "beat 1", "beat 3", "beat 7",
          "beat 11", "beat 23", "generalise"]
SHORT = {"survive": "survive", "survive the rules": "rules", "hunt 1 passive": "hunt-p", "hunt 1 aggressive": "hunt-a",
         "beat 1": "b1", "beat 3": "b3", "beat 7": "b7", "beat 11": "b11", "beat 23": "b23", "generalise": "gen"}
plt.rcParams.update({"figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "axes.edgecolor": "#c3c2b7",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": MUTED, "ytick.color": MUTED, "font.size": 9, "axes.titlesize": 10,
                     "axes.titleweight": "normal", "legend.frameon": False, "lines.linewidth": 2, "savefig.dpi": 110})

def load():
    L = pd.read_csv(f"{HERE}/learners.csv"); G = pd.read_csv(f"{HERE}/ledgers.csv"); R = pd.read_csv(f"{HERE}/rows.csv")
    # one label per family and start: the frontier's cold and warm learners are different populations
    L["group"] = L.family.where(L.family != "frontier", L.variant.str.replace("ppo_", "frontier "))
    L.loc[L.family == "legal", "group"] = "legal " + L.setting.str.replace("legal_", "")
    G = G.merge(L[["learner", "group", "family", "setting", "seed", "variant", "wins"]], on="learner")
    return L, G, R

def save(fig, name):
    fig.tight_layout(); p = f"{FIG}/{name}"; fig.savefig(p); plt.close(fig)
    kb = os.path.getsize(p) / 1024; assert kb < 300, (name, kb); print("saved", name, f"{kb:.0f} KB")
