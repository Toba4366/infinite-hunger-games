"""The window's judged value against the confirmation batch's fresh-seed share, at every batch row; fixed against rotating panels.
Also the survive lesson's forced count at the level of distinct trajectories (six frontier settings share one trajectory per seed)."""
import glob, json, re, os, numpy as np, pandas as pd
from style import *
L = pd.read_csv(f"{HERE}/learners.csv")
REPO = "/private/tmp/claude-501/hg-repo"
rows = []
for _, l in L.iterrows():
    folder = glob.glob(f"{REPO}/results/{l.run}_2026*")[0]
    rd = glob.glob(f"{folder}/runs/{l.variant}_*")[0]
    cfg = json.load(open(f"{rd}/config.json"))
    rotating = bool(cfg.get("trainer", {}).get("rotate_validation", False))
    for r in json.load(open(f"{rd}/learning.json")):
        c = r.get("extra_confirmation")
        if isinstance(c, dict):
            rows.append(dict(learner=l.learner, family=l.family, variant=l.variant, seed=l.seed, rotating=rotating, lesson=r["lesson"], iteration=r["iteration"],
                             window=r["judged"], batch=c["wins"], games=c["games"], needed=c["needed"], passed=c["passed"], bar=r["judged_bar"]))
B = pd.DataFrame(rows); B["gap"] = B.window - B.batch
B["share_lesson"] = B.lesson.isin(["survive", "survive the rules"])
B.to_csv(f"{HERE}/q6_batches.csv", index=False)
print("batch rows", len(B), "learners", B.learner.nunique())
# on the survival lessons both numbers are shares; on hunt lessons both are rates; on beat lessons the window is a 30-game rate and the batch a 60-game count
B.loc[~B.share_lesson, "batch"] = B.batch / B.games  # counts of 60 games become rates, like the window's value
B["gap"] = B.window - B.batch
def summ(d):
    return pd.Series(dict(n_batches=len(d), n_learners=d.learner.nunique(), window_med=d.window.median(), batch_med=d.batch.median(), gap_med=d.gap.median(),
                          gap_q25=d.gap.quantile(.25), gap_q75=d.gap.quantile(.75), pass_rate=d.passed.mean()))
T = B.groupby(["rotating", "lesson"]).apply(summ).reset_index()
T["lesson_i"] = T.lesson.map({l: i for i, l in enumerate(LADDER)}); T = T.sort_values(["lesson_i", "rotating"])
pd.set_option("display.width", 250); print(T.round(3).to_string()); T.to_csv(f"{HERE}/q6_window_vs_batch.csv", index=False)
# per learner on survive: the learner is the unit; mean gap per learner then summarised by panel type
per = B[B.lesson == "survive"].groupby(["learner", "rotating", "variant"]).agg(gap=("gap", "mean"), n=("gap", "size"), window=("window", "mean"), batch=("batch", "mean")).reset_index()
print(per.groupby(["rotating", "variant"]).agg(learners=("learner", "size"), gap_mean=("gap", "mean"), gap_sd=("gap", "std"), batches_per_learner=("n", "median")).round(3))
# survive forced count at distinct-trajectory level (frontier cold and warm)
G = pd.read_csv(f"{HERE}/ledgers.csv"); sv = G[G.lesson == "survive"].drop(columns="variant").merge(L[["learner", "family", "setting", "seed", "variant"]], on="learner")
same = {"decay1_kill2", "decay2_kill2_g0.995", "kill_k2", "kill_k3", "no_damage", "no_placement"}
sv["trajectory"] = np.where(sv.setting.isin(same), "shared-six", sv.setting)
fr = sv[sv.family == "frontier"].drop_duplicates(["variant", "seed", "trajectory"])
print(fr.groupby(["variant", "seed"]).apply(lambda d: f"{(d.exit == 'patience').sum()} of {len(d)} forced").unstack())
print(fr[fr.exit == "patience"][["variant", "seed", "trajectory", "iterations", "attempts", "skill_at_exit"]].sort_values(["variant", "seed"]).to_string())
fr.to_csv(f"{HERE}/q6_survive_distinct.csv", index=False)
