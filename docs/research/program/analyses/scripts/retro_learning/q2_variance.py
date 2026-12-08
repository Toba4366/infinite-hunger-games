"""Q2: two-way ANOVA (setting + seed) on tournament wins and on ladder timing, frontier cold and warm (11 x 4, one run per cell)."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import f as fdist
from style import *

L, G, R = load()
T = pd.read_csv(f"{HERE}/transitions.csv")
# ladder timing outcomes per learner: iteration of entering beat 1 (3150 if never), final stage index, iterations to pass hunt 1 passive (censored -> cap)
ent_b1 = T[T.lesson == "beat 1"].set_index("learner").entered
D = L.copy()
D["enter_beat1"] = D.learner.map(ent_b1).fillna(3150)
D["final_stage"] = D.final_lesson.map({l: i for i, l in enumerate(LADDER)})
hp = T[T.lesson == "hunt 1 passive"].set_index("learner")
D["t_pass_huntp_or_cap"] = D.learner.map(hp.t_batch + hp.entered).fillna(3150)
D["log_wins1"] = np.log(D.wins + 1)

def anova(df, y):
    """Balanced two-way ANOVA by hand (statsmodels.api does not import on this machine): y ~ setting + seed, one run per cell."""
    piv = df.pivot(index="setting", columns="seed", values=y); a, b = piv.shape
    gm = piv.values.mean()
    ss_set = b * ((piv.mean(axis=1) - gm) ** 2).sum(); ss_seed = a * ((piv.mean(axis=0) - gm) ** 2).sum()
    ss_tot = ((piv.values - gm) ** 2).sum(); ss_err = ss_tot - ss_set - ss_seed
    df_set, df_seed, df_err = a - 1, b - 1, (a - 1) * (b - 1)
    ms_set, ms_seed, ms_err = ss_set / df_set, ss_seed / df_seed, ss_err / df_err
    F_set, F_seed = ms_set / ms_err, ms_seed / ms_err
    v_set = max(0, (ms_set - ms_err) / b); v_seed = max(0, (ms_seed - ms_err) / a); vt = v_set + v_seed + ms_err
    return dict(outcome=y, n=a * b, eta2_setting=ss_set / ss_tot, eta2_seed=ss_seed / ss_tot, eta2_resid=ss_err / ss_tot,
                F_setting=F_set, p_setting=fdist.sf(F_set, df_set, df_err), F_seed=F_seed, p_seed=fdist.sf(F_seed, df_seed, df_err),
                vc_setting=v_set / vt, vc_seed=v_seed / vt, vc_resid=ms_err / vt, sd_resid=np.sqrt(ms_err))

rows = []
for grp in ["frontier cold", "frontier warm"]:
    df = D[D.group == grp]
    for y in ["wins", "log_wins1", "enter_beat1", "final_stage", "t_pass_huntp_or_cap"]:
        rows.append(dict(group=grp, **anova(df, y)))
# cold and warm pooled with the start as a third factor
# a quick check of the start as a factor: paired cold-warm difference by cell
df = D[D.family == "frontier"].pivot(index=["setting", "seed"], columns="variant", values="wins"); dd = df.ppo_warm - df.ppo_cold
print("warm minus cold wins per cell: mean", round(dd.mean(), 2), "sd", round(dd.std(), 2), "n", len(dd))
A = pd.DataFrame(rows); A.to_csv(f"{HERE}/q2_anova.csv", index=False); print(A.round(3).to_string())
# seed means of wins and of entering beat 1, with the four legal pairs and batch64 beside them
sm_ = D[D.family == "frontier"].groupby(["variant", "seed"]).agg(wins_mean=("wins", "mean"), wins_sd=("wins", "std"), enter_b1_mean=("enter_beat1", "mean"), n=("wins", "size")).round(1)
print(sm_); sm_.to_csv(f"{HERE}/q2_seed_means.csv")
print(D[D.family.isin(["batch64", "legal"])][["learner", "seed", "wins", "enter_beat1", "final_lesson"]].sort_values(["learner"]).to_string())
D.to_csv(f"{HERE}/q2_learners.csv", index=False)

# figure 3: variance shares (eta squared) per outcome, cold and warm
fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
labels = {"wins": "solo wins", "enter_beat1": "iteration entering beat 1", "final_stage": "final lesson reached", "t_pass_huntp_or_cap": "iteration passing hunt-p"}
for ax, grp in zip(axes, ["frontier cold", "frontier warm"]):
    a = A[(A.group == grp) & A.outcome.isin(labels)]
    y = np.arange(len(a)); left = np.zeros(len(a))
    for col, c, name in [("eta2_setting", BLUE, "setting (10 df)"), ("eta2_seed", ORANGE, "seed (3 df)"), ("eta2_resid", "#c3c2b7", "residual (30 df)")]:
        ax.barh(y, a[col], left=left, color=c, label=name, height=0.6, edgecolor=SURFACE, linewidth=2); left += a[col].values
    ax.set_yticks(y); ax.set_yticklabels([labels[o] for o in a.outcome]); ax.set_xlim(0, 1); ax.set_title(grp, color=INK2); ax.set_xlabel("share of the sum of squares")
axes[0].legend(loc="lower left", fontsize=7.5, bbox_to_anchor=(0, -0.55), ncol=3)
fig.suptitle("Two-way ANOVA of the frontier's 11 settings x 4 seeds (one run per cell): where the variance sits", fontsize=9.5, color=INK2)
save(fig, "fig3_variance_shares.png")
