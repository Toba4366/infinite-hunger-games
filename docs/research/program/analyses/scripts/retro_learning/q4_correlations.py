"""Q4: validation win rate at beat 1 / 3 / 7 entry and the ledger's skill_at_exit against the solo tournament wins."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import spearmanr, pearsonr
from style import *

L, G, R = load()
def entry_val(les, k=5):
    d = R[R.lesson == les].sort_values(["learner", "iteration"]).groupby("learner").head(k)
    return d.groupby("learner").val_win_rate.mean()
X = L.set_index("learner").copy()
for les in ["beat 1", "beat 3", "beat 7", "beat 11", "beat 23"]:
    X[f"val_entry_{SHORT[les]}"] = entry_val(les)
    X[f"skill_exit_{SHORT[les]}"] = G[G.lesson == les].set_index("learner").skill_at_exit
    X[f"exit_{SHORT[les]}"] = G[G.lesson == les].set_index("learner").exit
X["final_stage"] = X.final_lesson.map({l: i for i, l in enumerate(LADDER)})
X["last_val_mean50"] = R.sort_values("iteration").groupby("learner").tail(50).groupby("learner").val_win_rate.mean()
X["n_merit"] = G[G.exit == "merit"].groupby("learner").size().reindex(X.index).fillna(0)
X.to_csv(f"{HERE}/q4_learners.csv")

def boot_spearman(x, y, n=3000, seed=0):
    m = x.notna() & y.notna(); x, y = x[m].values, y[m].values
    if len(x) < 6: return dict(n=len(x), rho=np.nan, lo=np.nan, hi=np.nan, p=np.nan)
    rho, p = spearmanr(x, y); rng = np.random.default_rng(seed); bs = []
    for _ in range(n):
        i = rng.integers(0, len(x), len(x)); bs.append(spearmanr(x[i], y[i]).statistic)
    return dict(n=len(x), rho=rho, lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5), p=p)

rows = []
for scope, sel in [("all 107 learners", X.index == X.index), ("frontier cold", X.group == "frontier cold"), ("frontier warm", X.group == "frontier warm"), ("cold 16-game (frontier cold+legal+bar)", X.group.isin(["frontier cold", "legal on", "legal off", "bar"]))]:
    d = X[sel]
    for col in ["val_entry_b1", "val_entry_b3", "val_entry_b7", "skill_exit_b1", "skill_exit_b3", "skill_exit_b7", "skill_exit_b11", "final_stage", "n_merit", "last_val_mean50"]:
        rows.append(dict(scope=scope, predictor=col, **boot_spearman(d[col], d.wins)))
C = pd.DataFrame(rows); C.to_csv(f"{HERE}/q4_spearman.csv", index=False); print(C.round(3).to_string())
# wins by final lesson reached
print(X.groupby("final_lesson").wins.agg(["size", "mean", "std", "min", "max"]).reindex([l for l in LADDER if l in X.final_lesson.unique()]).round(2))
# the skill_at_exit of forced vs merit exits at beat 1 and 3 against wins
for les in ["b1", "b3"]:
    print(les, X.groupby(f"exit_{les}").agg(n=("wins", "size"), wins=("wins", "mean"), skill=(f"skill_exit_{les}", "mean")).round(2))

fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
for ax, (col, lab) in zip(axes, [("val_entry_b1", "validation win rate in the first 5 iterations of beat 1"), ("val_entry_b3", "same, at beat 3 entry"), ("val_entry_b7", "same, at beat 7 entry")]):
    for grp, c in [("frontier cold", BLUE), ("frontier warm", ORANGE), ("batch64", AQUA), ("legal on", YELLOW), ("legal off", MAGENTA), ("bar", VIOLET)]:
        d = X[(X.group == grp) & X[col].notna()]
        if len(d) == 0: continue
        ax.scatter(d[col] + np.random.default_rng(1).uniform(-.008, .008, len(d)), d.wins + np.random.default_rng(2).uniform(-.2, .2, len(d)), s=22, color=c, label=f"{grp} (n={len(d)})", edgecolor=SURFACE, linewidth=.8)
    r = C[(C.scope == "all 107 learners") & (C.predictor == col)].iloc[0]
    ax.set_title(f"rho {r.rho:.2f} [{r.lo:.2f}, {r.hi:.2f}], n {r.n}", color=INK2, fontsize=9); ax.set_xlabel(lab, fontsize=8)
axes[0].set_ylabel("solo tournament wins of 75"); axes[0].legend(fontsize=6.5, loc="upper left")
fig.suptitle("Validation win rate on entering a beat lesson against the final tournament (Spearman with bootstrap 95% interval)", fontsize=9.5, color=INK2)
save(fig, "fig6_val_entry_vs_wins.png")
