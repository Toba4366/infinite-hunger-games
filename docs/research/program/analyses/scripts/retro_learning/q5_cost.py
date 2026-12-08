"""Q5: seconds per iteration by lesson and the share of each run's wall clock spent per lesson and in confirmation batches."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from style import *

L, G, R = load()
R = R.merge(L[["learner", "group"]], on="learner")
R["has_batch"] = R.conf_passed.notna()
plain = R[~R.has_batch & ~R.has_retention]
S = plain.groupby(["group", "lesson"]).seconds.agg(median="median", q25=lambda s: s.quantile(.25), q75=lambda s: s.quantile(.75), n="size").reset_index()
S["lesson_i"] = S.lesson.map({l: i for i, l in enumerate(LADDER)}); S = S.sort_values(["group", "lesson_i"])
S.to_csv(f"{HERE}/q5_seconds_by_lesson.csv", index=False); print(S.round(2).to_string())
# the cost of a confirmation batch and a retention panel: seconds of such a row minus the lesson's plain median, per learner x lesson
med = plain.groupby(["learner", "lesson"]).seconds.median().rename("plain_median")
Rb = R.merge(med, on=["learner", "lesson"], how="left"); Rb["excess"] = Rb.seconds - Rb.plain_median
ex = Rb[Rb.has_batch | Rb.has_retention].copy()
ex["kind"] = np.select([ex.has_batch & ex.has_retention, ex.has_batch], ["batch+retention", "batch"], "retention")
E = ex.groupby(["group", "kind"]).excess.agg(median="median", mean="mean", n="size").reset_index(); print(E.round(2).to_string()); E.to_csv(f"{HERE}/q5_excess_cost.csv", index=False)
# share of wall clock per learner: by lesson, and the confirmation/retention excess
tot = R.groupby("learner").seconds.sum().rename("total_s")
by_les = R.groupby(["learner", "lesson"]).seconds.sum().unstack(fill_value=0)
by_les = by_les[[l for l in LADDER if l in by_les.columns]]
share = by_les.div(tot, axis=0)
exs = ex.groupby("learner").excess.sum().reindex(tot.index).fillna(0)
exs_b = ex[ex.has_batch].groupby("learner").excess.sum().reindex(tot.index).fillna(0)
W = pd.DataFrame(dict(total_h=tot / 3600, batch_rows=R[R.has_batch].groupby("learner").size().reindex(tot.index).fillna(0), excess_share_all=exs / tot, excess_share_batches=exs_b / tot)).join(L.set_index("learner")[["group", "wins"]])
W = W.join(share.add_prefix("share_")); W.to_csv(f"{HERE}/q5_wallclock.csv")
print(W.groupby("group")[["total_h", "batch_rows", "excess_share_batches", "excess_share_all"]].agg(["median", "min", "max"]).round(3).to_string())
G_share = share.join(L.set_index("learner").group).groupby("group").mean()
print(G_share.round(3).to_string()); G_share.to_csv(f"{HERE}/q5_share_by_group.csv")
# learners per game (opponents): seconds vs opponents, 16-game cold
print(plain[plain.group == "frontier cold"].groupby("opponents").seconds.median().round(2))

fig, ax = plt.subplots(figsize=(8, 3.4))
x = np.arange(len(LADDER[:9])); w = 0.27
for i, (grp, c) in enumerate([("frontier cold", BLUE), ("frontier warm", ORANGE), ("batch64", AQUA)]):
    d = S[S.group == grp].set_index("lesson").reindex(LADDER[:9])
    ax.bar(x + (i - 1) * w, d["median"], w * 0.92, color=c, label=f"{grp} ({'64' if grp == 'batch64' else '16'} games an iteration)")
    ax.errorbar(x + (i - 1) * w, d["median"], yerr=[d["median"] - d.q25, d.q75 - d["median"]], fmt="none", ecolor=INK2, elinewidth=0.8, capsize=0)
ax.set_xticks(x); ax.set_xticklabels([SHORT[l] for l in LADDER[:9]]); ax.set_ylabel("seconds per iteration (median, IQR)")
ax.legend(fontsize=8); ax.set_title("Seconds per training iteration by lesson, rows without a confirmation batch or retention panel", color=INK2)
save(fig, "fig7_seconds_per_iteration.png")

fig, ax = plt.subplots(figsize=(8, 3.2))
grps = ["frontier cold", "frontier warm", "legal off", "legal on", "bar", "batch64"]
d = G_share.reindex(grps).fillna(0); left = np.zeros(len(grps))
cols = [BLUE, "#86b6ef", ORANGE, "#f5b89c", AQUA, YELLOW, MAGENTA, VIOLET, "#e34948", "#c3c2b7"]
for les, c in zip(LADDER, cols):
    if les not in d: continue
    ax.barh(np.arange(len(grps)), d[les], left=left, color=c, label=SHORT[les], height=0.6, edgecolor=SURFACE, linewidth=2); left += d[les].values
ax.set_yticks(np.arange(len(grps))); ax.set_yticklabels([f"{g} (n={int((L.group == g).sum())})" for g in grps]); ax.set_xlim(0, 1); ax.set_xlabel("mean share of the run's training seconds")
ax.legend(ncol=10, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.25)); ax.set_title("Where the wall clock went: share of training seconds by lesson, mean over learners", color=INK2)
save(fig, "fig8_wallclock_share.png")
