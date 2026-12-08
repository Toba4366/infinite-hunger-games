"""The batch is played after the row's `seconds` is taken (reinforce.py _record_iteration), so its cost is in train_seconds minus the rows' sum.
Regress that remainder on the counts of batch rows and retention rows per learner."""
import numpy as np, pandas as pd
from style import HERE
R = pd.read_csv(f"{HERE}/rows.csv"); L = pd.read_csv(f"{HERE}/learners.csv")
per = R.groupby("learner").agg(sum_s=("seconds", "sum"), n_batch=("conf_passed", lambda s: s.notna().sum()), n_ret=("has_retention", "sum"),
                               batch_games=("conf_games", "sum")).join(L.set_index("learner")[["train_seconds", "family", "variant"]])
per["rest"] = per.train_seconds - per.sum_s; per["rest_share"] = per.rest / per.train_seconds
print(per.groupby("family")[["rest", "rest_share", "n_batch", "n_ret"]].median().round(3))
for fam, d in per.groupby(per.family.where(per.family != "frontier", per.variant)):
    X = np.c_[np.ones(len(d)), d.n_batch, d.n_ret]; beta, res, *_ = np.linalg.lstsq(X, d.rest.values, rcond=None)
    pred = X @ beta; r2 = 1 - ((d.rest - pred) ** 2).sum() / ((d.rest - d.rest.mean()) ** 2).sum()
    print(f"{fam:10s} n={len(d):3d}  intercept {beta[0]:7.1f} s  per batch {beta[1]:5.2f} s  per retention panel {beta[2]:5.2f} s  R2 {r2:.2f}  median per-batch (rest/n_batch, intercept 0) {(d.rest / d.n_batch).median():.2f}")
per.to_csv(f"{HERE}/q5_unrecorded.csv")
