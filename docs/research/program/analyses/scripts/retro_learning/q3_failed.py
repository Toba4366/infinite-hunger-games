"""Q3: the cold learners the patience forced through the first survival lesson against those that passed it; an early signature?"""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from sklearn_free_auc import auc_ci  # local helper below
from style import *
L, G, R = load()
cold = L[L.variant.isin(["ppo_cold", "ppo"])]  # every cold learner: frontier cold, batch64, bar, legal
sv = G[G.lesson == "survive"].set_index("learner")
cold = cold.assign(survive_exit=cold.learner.map(sv.exit), survive_iters=cold.learner.map(sv.iterations), survive_skill=cold.learner.map(sv.skill_at_exit))
forced = cold[(cold.group == "frontier cold") & (cold.survive_exit == "patience")]
print("frontier cold forced through survive:", len(forced)); print(forced[["learner", "seed", "setting", "wins", "final_lesson", "survive_skill", "forced"]].to_string())
print("by seed:", forced.seed.value_counts().to_dict(), " by setting:", forced.setting.value_counts().to_dict())
print("other cold learners forced on survive:", cold[(cold.group != "frontier cold") & (cold.survive_exit == "patience")][["learner", "wins", "final_lesson"]].to_string())
fc = cold[cold.group == "frontier cold"].copy(); fc["forced_survive"] = fc.survive_exit == "patience"
print(fc.groupby("forced_survive").agg(n=("wins", "size"), wins_mean=("wins", "mean"), wins_sd=("wins", "std"), final=("final_lesson", lambda s: s.value_counts().to_dict())).to_string())
print("passed survive: iterations to pass, quartiles", fc[~fc.forced_survive].survive_iters.describe().round(0).to_dict())
# the lessons after: how the forced learners did on survive the rules and hunt 1 passive
nxt = G[G.learner.isin(forced.learner) & G.lesson.isin(["survive the rules", "hunt 1 passive", "hunt 1 aggressive", "beat 1"])]
print(nxt.groupby("lesson", sort=False).exit.value_counts().unstack(fill_value=0))

# curves: survival share (judged on the survive lesson), entropy, mean_length over the first 1000 iterations, forced against passed
Rc = R[R.learner.isin(fc.learner)].merge(fc[["learner", "forced_survive"]], on="learner")
early = Rc[Rc.iteration < 1000]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
for ax, (col, lab) in zip(axes, [("judged", "judged value of the current lesson"), ("entropy", "policy entropy (nats)"), ("mean_length", "mean game length (ticks)")]):
    for flag, c, name in [(False, BLUE, "passed survive (n=31)"), (True, ORANGE, "forced through survive (n=13)")]:
        d = early[early.forced_survive == flag]
        if col == "judged": d = d[d.lesson == "survive"]  # the survival share is only comparable while on the lesson
        q = d.groupby(d.iteration // 20 * 20)[col].quantile([.25, .5, .75]).unstack()
        ax.plot(q.index, q[.5], color=c, label=name); ax.fill_between(q.index, q[.25], q[.75], color=c, alpha=.15, linewidth=0)
    ax.set_xlabel("iteration"); ax.set_title(lab, color=INK2)
axes[0].axhline(0.93, color=MUTED, linewidth=1); axes[0].text(600, 0.94, "bar 0.93", color=MUTED, fontsize=7)
axes[0].set_title("survival share while on 'survive'", color=INK2); axes[0].legend(fontsize=7.5, loc="lower right")
fig.suptitle("Frontier cold PPO, first 1,000 iterations: median and interquartile band, learners forced through the first lesson against those that passed it", fontsize=9.5, color=INK2)
save(fig, "fig4_forced_survive_curves.png")

# early signature at iteration 100
def feat(d):
    w = d[(d.iteration >= 90) & (d.iteration <= 110)]
    return pd.Series(dict(judged_100=w[w.lesson == "survive"].judged.mean(), entropy_100=w.entropy.mean(), length_100=w.mean_length.mean(),
                          judged_max_0_100=d[(d.iteration <= 100) & (d.lesson == "survive")].judged.max(), still_on_survive_100=(d[d.iteration == 100].lesson == "survive").all()))
F = Rc.groupby("learner").apply(feat).join(fc.set_index("learner")[["forced_survive", "seed", "setting", "wins"]])
F.to_csv(f"{HERE}/q3_features.csv")
rows = []
for col in ["judged_100", "entropy_100", "length_100", "judged_max_0_100"]:
    pos, neg = F[F.forced_survive][col].dropna(), F[~F.forced_survive][col].dropna()
    auc, lo, hi, p = auc_ci(pos, neg)
    rows.append(dict(feature=col, n_forced=len(pos), n_passed=len(neg), median_forced=pos.median(), median_passed=neg.median(), auc_forced_higher=auc, ci_lo=lo, ci_hi=hi, p_mannwhitney=p))
S = pd.DataFrame(rows); S.to_csv(f"{HERE}/q3_signature.csv", index=False); print(S.round(3).to_string())
print("still on survive at iteration 100:", F.groupby("forced_survive").still_on_survive_100.mean().to_dict())
# threshold rule: judged_max_0_100 below x
for thr in [0.5, 0.6, 0.7, 0.8, 0.93]:
    pred = F.judged_max_0_100 < thr
    tp = (pred & F.forced_survive).sum(); fp = (pred & ~F.forced_survive).sum(); fn = (~pred & F.forced_survive).sum()
    print(f"rule max survival share by iteration 100 < {thr}: flags {pred.sum()}, true forced {tp}, false alarms {fp}, missed {fn}")

fig, ax = plt.subplots(figsize=(5.5, 3.6))
for flag, c, name in [(False, BLUE, "passed survive"), (True, ORANGE, "forced through survive")]:
    d = F[F.forced_survive == flag]
    ax.scatter(d.judged_max_0_100, d.entropy_100, s=34, color=c, label=f"{name} (n={len(d)})", edgecolor=SURFACE, linewidth=1)
ax.axvline(0.93, color=MUTED, linewidth=1); ax.text(0.935, ax.get_ylim()[1] * 0.98, "bar", color=MUTED, fontsize=7, va="top")
ax.set_xlabel("best survival share in any iteration up to 100"); ax.set_ylabel("entropy at iteration 100 (nats)"); ax.legend(fontsize=8)
ax.set_title("An early signature of the forced survival lesson, frontier cold PPO", color=INK2)
save(fig, "fig5_early_signature.png")

# the same test on distinct trajectories: six settings share one survive trajectory per seed (q6_window_batch.py), so collapse them
same = {"decay1_kill2", "decay2_kill2_g0.995", "kill_k2", "kill_k3", "no_damage", "no_placement"}
F["trajectory"] = np.where(F.setting.isin(same), "shared-six", F.setting)
e300 = Rc[(Rc.iteration >= 290) & (Rc.iteration <= 310)].groupby("learner").agg(entropy_300=("entropy", "mean"), judged_300=("judged", "mean"))
F = F.join(e300)
Fd = F.reset_index().drop_duplicates(["seed", "trajectory"]).set_index("learner")
print("distinct trajectories:", len(Fd), "forced", int(Fd.forced_survive.sum()))
rows = []
for col in ["judged_100", "entropy_100", "length_100", "judged_max_0_100", "entropy_300", "judged_300"]:
    pos, neg = Fd[Fd.forced_survive][col].dropna(), Fd[~Fd.forced_survive][col].dropna()
    auc, lo, hi, p = auc_ci(pos, neg)
    rows.append(dict(feature=col, n_forced=len(pos), n_passed=len(neg), median_forced=pos.median(), median_passed=neg.median(), auc_forced_higher=auc, ci_lo=lo, ci_hi=hi, p_mannwhitney=p))
S2 = pd.DataFrame(rows); S2.to_csv(f"{HERE}/q3_signature_distinct.csv", index=False); print(S2.round(3).to_string())
