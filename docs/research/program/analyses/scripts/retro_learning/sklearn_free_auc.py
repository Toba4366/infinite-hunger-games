"""Rank AUC with a bootstrap interval, no sklearn."""
import numpy as np
from scipy.stats import mannwhitneyu
def auc_ci(pos, neg, n_boot=2000, seed=0):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    u = mannwhitneyu(pos, neg, alternative="two-sided")
    auc = u.statistic / (len(pos) * len(neg))
    rng = np.random.default_rng(seed); bs = []
    for _ in range(n_boot):
        p = rng.choice(pos, len(pos)); n = rng.choice(neg, len(neg))
        bs.append(mannwhitneyu(p, n).statistic / (len(p) * len(n)))
    return auc, np.percentile(bs, 2.5), np.percentile(bs, 97.5), u.pvalue
