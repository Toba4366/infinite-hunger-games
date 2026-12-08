"""Q1: time from entering a lesson to its first passed window and to its passed batch; by lesson, seed, setting; entry predicts exit?"""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from statsmodels.duration.survfunc import SurvfuncRight, survdiff
from statsmodels.duration.hazard_regression import PHReg
from scipy.stats import spearmanr
from style import *

L, G, R = load()
# first passed batch per learner x stage, from the learning rows
fb = (R[R.conf_passed == True].groupby(["learner", "lesson"]).iteration.min().rename("first_batch").reset_index())
T = G.merge(fb, on=["learner", "lesson"], how="left")
T["t_window"] = T.first_candidate - T.entered
T["t_batch"] = np.where(T.exit == "merit", T.first_batch - T.entered, T.iterations)  # censored at the lesson's length
T["passed"] = (T.exit == "merit").astype(int)
T["gap"] = T.first_batch - T.first_candidate  # window to batch, passed lessons only
chk = T[T.exit == "merit"]; assert (chk.first_batch.notna()).all()
print("merit lessons where promotion iteration != first_batch - entered + 1:", ((chk.iterations - (chk.first_batch - chk.entered)) != 1).sum(), "of", len(chk))
T.to_csv(f"{HERE}/transitions.csv", index=False)

def km_row(d):
    if len(d) == 0: return None
    sf = SurvfuncRight(d.t_batch.values, d.passed.values)
    med = sf.quantile(0.5)
    try: lo, hi = sf.quantile_ci(0.5)
    except Exception: lo = hi = np.nan
    return dict(n=len(d), passed=int(d.passed.sum()), forced=int((d.exit == "patience").sum()), cap=int((d.exit == "still there").sum()),
                median_t_window=d.t_window.median(), km_median_t_batch=med, ci_lo=lo, ci_hi=hi,
                median_gap=d.gap.median(), q25_t_batch_passed=d[d.passed == 1].t_batch.quantile(.25), q75_t_batch_passed=d[d.passed == 1].t_batch.quantile(.75))

rows = []
for grp in ["frontier cold", "frontier warm", "batch64", "legal on", "legal off", "bar"]:
    for les in LADDER:
        d = T[(T.group == grp) & (T.lesson == les)]
        r = km_row(d)
        if r: rows.append(dict(group=grp, lesson=les, **r))
BY = pd.DataFrame(rows); BY.to_csv(f"{HERE}/q1_by_group_lesson.csv", index=False)
print(BY.round(1).to_string())

# by seed (frontier cold and warm separately), log-rank across seeds per lesson
seed_rows = []
for grp in ["frontier cold", "frontier warm"]:
    for les in LADDER[:7]:
        d = T[(T.group == grp) & (T.lesson == les)]
        if d.seed.nunique() < 2 or len(d) < 8: continue
        try: stat, p = survdiff(d.t_batch, d.passed, d.seed)
        except Exception: stat, p = np.nan, np.nan  # a seed with no event makes the log-rank matrix singular
        meds = {s: SurvfuncRight(x.t_batch.values, x.passed.values).quantile(0.5) for s, x in d.groupby("seed")}
        seed_rows.append(dict(group=grp, lesson=les, n=len(d), logrank_chi2=stat, p=p, **{f"km_median_s{s}": m for s, m in meds.items()},
                              **{f"passed_s{s}": int(x.passed.sum()) for s, x in d.groupby("seed")}))
SEED = pd.DataFrame(seed_rows); SEED.to_csv(f"{HERE}/q1_by_seed.csv", index=False); print(SEED.round(3).to_string())
# by setting, log-rank across the 11 settings
set_rows = []
for grp in ["frontier cold", "frontier warm"]:
    for les in LADDER[:7]:
        d = T[(T.group == grp) & (T.lesson == les)]
        if len(d) < 8: continue
        try: stat, p = survdiff(d.t_batch, d.passed, d.setting)
        except Exception: stat, p = np.nan, np.nan
        set_rows.append(dict(group=grp, lesson=les, n=len(d), logrank_chi2=stat, p=p))
SET = pd.DataFrame(set_rows); SET.to_csv(f"{HERE}/q1_by_setting.csv", index=False); print(SET.round(3).to_string())

# does the entry iteration predict the exit? Cox model per lesson, cold 16-game learners pooled (frontier cold, legal, bar) and warm
cox = []
for grp, sel in [("cold, 16 games (frontier cold + legal + bar)", T.group.isin(["frontier cold", "legal on", "legal off", "bar"])), ("frontier warm", T.group == "frontier warm")]:
    for les in LADDER[1:8]:
        d = T[sel & (T.lesson == les)]
        if d.passed.sum() < 5 or d.entered.std() == 0: continue
        m = PHReg(d.t_batch.values, (d.entered.values / 100.0).reshape(-1, 1), status=d.passed.values).fit()
        hr = float(np.exp(m.params[0])); lo, hi = np.exp(m.conf_int()[0])
        rho, pr = spearmanr(d[d.passed == 1].entered, d[d.passed == 1].t_batch) if d.passed.sum() >= 5 else (np.nan, np.nan)
        cox.append(dict(group=grp, lesson=les, n=len(d), passed=int(d.passed.sum()), hr_per_100_iters=hr, ci_lo=lo, ci_hi=hi, p=float(m.pvalues[0]),
                        spearman_entered_vs_t_batch_passed=rho, p_spearman=pr))
COX = pd.DataFrame(cox); COX.to_csv(f"{HERE}/q1_entry_predicts_exit.csv", index=False); print(COX.round(3).to_string())

# figure 1: KM curves of time-to-passed-batch, frontier cold vs warm, six lessons
fig, axes = plt.subplots(2, 3, figsize=(9.5, 5.6), sharex=True, sharey=True)
for ax, les in zip(axes.flat, ["survive", "hunt 1 passive", "hunt 1 aggressive", "beat 1", "beat 3", "beat 7"]):
    for grp, c in [("frontier cold", BLUE), ("frontier warm", ORANGE), ("batch64", AQUA)]:
        d = T[(T.group == grp) & (T.lesson == les)]
        if len(d) == 0: continue
        sf = SurvfuncRight(d.t_batch.values, d.passed.values)
        ax.step(np.r_[0, sf.surv_times], np.r_[0, 1 - sf.surv_prob], where="post", color=c, label=f"{grp} (n={len(d)})")
    ax.set_title(f"{les}"); ax.set_ylim(0, 1.02); ax.set_xlim(0, 1000)
axes[0, 0].legend(loc="lower right", fontsize=7.5)
for ax in axes[1]: ax.set_xlabel("iterations since entering the lesson")
for ax in axes[:, 0]: ax.set_ylabel("share that passed the batch")
fig.suptitle("Cumulative share of learners that passed each lesson's confirmation batch (Kaplan-Meier; censored at the patience or the cap)", fontsize=9.5, color=INK2)
save(fig, "fig1_time_to_batch_km.png")

# figure 2: per-seed KM medians for frontier cold, the first six lessons
fig, ax = plt.subplots(figsize=(8, 3.6))
les6 = ["survive", "survive the rules", "hunt 1 passive", "hunt 1 aggressive", "beat 1", "beat 3"]
x = np.arange(len(les6)); w = 0.19
for i, (s, c) in enumerate(zip([16, 19, 20, 21], SERIES[:4])):
    vals = []
    for les in les6:
        d = T[(T.group == "frontier cold") & (T.lesson == les) & (T.seed == s)]
        m = SurvfuncRight(d.t_batch.values, d.passed.values).quantile(0.5) if len(d) else np.nan
        vals.append(1000 if np.isnan(m) else m)
    bars = ax.bar(x + (i - 1.5) * w, vals, w * 0.92, color=c, label=f"seed {s}")
    for b, v in zip(bars, vals):
        if v >= 1000: ax.text(b.get_x() + b.get_width() / 2, 500, "no median", ha="center", va="center", fontsize=6, color=SURFACE, rotation=90)
ax.set_xticks(x); ax.set_xticklabels(les6); ax.set_ylabel("KM median iterations to the passed batch"); ax.set_ylim(0, 1050)
ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8); ax.set_title("Frontier cold PPO: KM median iterations to pass each lesson, by seed (11 learners per seed; a full bar reads 'no median': fewer than half passed)", color=INK2, fontsize=8.5)
save(fig, "fig2_time_to_batch_by_seed.png")
