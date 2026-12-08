"""Retrospective behaviour analysis over the committed cells under docs/results (read-only).

Sections: collect, cluster, correlate, reward components, champion table, complexity. Each writes a CSV next to this
script and the charts to docs/research/program/analyses/figures/behaviour_*.png. Exploratory throughout.
Run: MPLBACKEND=Agg python retro_behaviour.py
"""

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from scipy.stats import f_oneway, spearmanr
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

REPO = Path("/private/tmp/claude-501/hg-repo")
RES = REPO / "docs/results"
OUT = Path(__file__).resolve().parent
FIG = REPO / "docs/research/program/analyses/figures"
FIG.mkdir(parents=True, exist_ok=True)
ONE_LEARNER = {
    "frontier",
    "batch64",
    "legal_mask",
    "archetypes",
    "bar_ablation",
    "baseline_lessons",
    "batch_size",
    "rewards2",
}
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 110, "font.size": 9})


def savefig(name):
    plt.tight_layout()
    plt.savefig(FIG / name)
    plt.close()
    assert (FIG / name).stat().st_size < 300_000, name


# ---------------------------------------------------------------- 1. collect
def method_of(variant):
    v = variant.lower()
    for m in ("imitation", "reinforce", "ppo", "neat", "evolution", "ga"):
        if m in v:
            return {"evolution": "ga"}.get(m, m)
    return v


def start_of(variant, exp):
    v = variant.lower()
    if "warm" in v:
        return "warm"
    if "cold" in v or exp in ONE_LEARNER:
        return "cold"
    return "cold" if method_of(v) in ("neat", "ga") else "n/a"


rows = []
for path in sorted(RES.glob("**/behaviour/behaviour.csv")):
    rel = path.relative_to(RES).parts
    exp = rel[0]
    cell = rel[2] if rel[1] == "cells" else (rel[1] if exp == "growth_neat" else exp)
    results_csv = path.parent.parent / "results.csv"
    beh = pd.read_csv(path)
    res = pd.read_csv(results_csv) if results_csv.exists() else pd.DataFrame()
    m = re.search(r"_s(\d+)$", cell)
    seed = int(m.group(1)) if m else (16 if exp in ONE_LEARNER else 0)
    for _, b in beh.iterrows():
        r = res[res["variant"] == b["variant"]].iloc[0] if len(res) and (res["variant"] == b["variant"]).any() else {}
        rows.append(
            {
                "experiment": exp,
                "cell": cell,
                "variant": b["variant"],
                "champion": f"{cell}/{b['variant']}" if cell != exp else f"{exp}/{b['variant']}",
                "rules": "one-learner" if exp in ONE_LEARNER else "six-copy",
                "seed": seed,
                "method": method_of(b["variant"]),
                "start": start_of(b["variant"], exp),
                "setting": re.sub(r"_s\d+$", "", cell),
                **{k: b[k] for k in beh.columns if k not in ("variant",)},
                "tournament_win_rate": r.get("tournament_win_rate", np.nan),
                "tournament_survival": r.get("tournament_survival", np.nan),
                "tournament_kills": r.get("tournament_kills", np.nan),
                "population_win_rate": r.get("population_win_rate", np.nan),
                "population_survival": r.get("population_survival", np.nan),
                "reached_criterion": r.get("reached_criterion", np.nan),
                "path": str(path.relative_to(REPO)),
            }
        )
long = pd.DataFrame(rows)
long["games"] = long["games"].astype(int)

DESC = [
    "kill_rate",
    "attack_share_most_alive",
    "attack_share_final_few",
    "flee_share_most_alive",
    "flee_share_final_few",
    "attack_vs_flee_hurt",
    "attack_vs_flee_healthy",
    "combat_hurt_per_game",
    "combat_healthy_per_game",
    "proximity_most_alive",
    "proximity_final_few",
    "first_attack_decisions",
    "attacked_share",
    "mean_placement",
    "mean_thirst_at_drink",
    "need_death_share",
    "draw_rate",
    "mean_survival",
]
long["combat_hurt_per_game"] = long["combat_decisions_hurt"] / long["games"]
long["combat_healthy_per_game"] = long["combat_decisions_healthy"] / long["games"]
X = long[DESC].copy()
# Missing descriptors mean "the event never happened": no hurt or healthy combat decision, never attacked, never
# reached the final few. Filled with the value that says so (0, the latest first attack seen, the early proximity).
X["attack_vs_flee_hurt"] = X["attack_vs_flee_hurt"].fillna(0)
X["attack_vs_flee_healthy"] = X["attack_vs_flee_healthy"].fillna(0)
X["attack_share_final_few"] = X["attack_share_final_few"].fillna(0)
X["flee_share_final_few"] = X["flee_share_final_few"].fillna(0)
X["first_attack_decisions"] = X["first_attack_decisions"].fillna(X["first_attack_decisions"].max())
X["proximity_final_few"] = X["proximity_final_few"].fillna(X["proximity_most_alive"])
X["mean_thirst_at_drink"] = X["mean_thirst_at_drink"].fillna(X["mean_thirst_at_drink"].max())  # never drank
# Experiment 3's vector (release 0.8.0) lacks attacked_share, mean_placement and need_death_share; those twelve
# champions are kept in the long table and left out of the clustering.
long["full_vector"] = X[["attacked_share", "mean_placement", "need_death_share"]].notna().all(axis=1)
for c in ("combat_hurt_per_game", "combat_healthy_per_game", "first_attack_decisions"):
    X[c] = np.log1p(X[c])
long[[f"x_{c}" for c in DESC]] = X.values
# Identical descriptor vectors are the same champion replayed again (the one imitation teacher of experiment 4, the
# byte-identical bar cells); one copy stays, the others are counted.
key = X.round(9).astype(str).agg("|".join, axis=1)
long["dup_group"] = key.factorize()[0]
long["dup_count"] = long.groupby("dup_group")["dup_group"].transform("size")
uniq = long[long.full_vector].drop_duplicates("dup_group").copy().reset_index(drop=True)
long.to_csv(OUT / "behaviour_long.csv", index=False)
print(f"behaviour rows {len(long)}, unique champions {len(uniq)}; one-learner {(uniq.rules == 'one-learner').sum()}")

# ---------------------------------------------------------------- 2. cluster
Z = StandardScaler().fit_transform(uniq[[f"x_{c}" for c in DESC]])
sil = {k: silhouette_score(Z, KMeans(k, n_init=20, random_state=0).fit_predict(Z)) for k in range(2, 9)}
k_best = max(sil, key=sil.get)
km = KMeans(k_best, n_init=20, random_state=0).fit(Z)
uniq["kmeans"] = km.labels_
link = linkage(Z, "ward")
uniq["ward"] = fcluster(link, k_best, "maxclust") - 1
ari = adjusted_rand_score(uniq["kmeans"], uniq["ward"])
pca = PCA(2, random_state=0).fit(Z)
uniq[["pc1", "pc2"]] = pca.transform(Z)
# Stable, reportable cluster names: order k-means clusters by mean kill rate.
order = uniq.groupby("kmeans")["kill_rate"].mean().sort_values().index.tolist()
uniq["kind"] = uniq["kmeans"].map({c: f"K{i + 1}" for i, c in enumerate(order)})
# Which descriptors separate the kinds: one-way F over the standardised descriptor by kind.
sep = []
for i, c in enumerate(DESC):
    groups = [Z[uniq["kind"] == g, i] for g in sorted(uniq["kind"].unique())]
    F, p = f_oneway(*groups)
    sep.append(
        {
            "descriptor": c,
            "F": F,
            "p": p,
            **{g: float(np.mean(grp)) for g, grp in zip(sorted(uniq["kind"].unique()), groups)},
        }
    )
sep = pd.DataFrame(sep).sort_values("F", ascending=False)
sep.to_csv(OUT / "cluster_separation.csv", index=False)
# Robustness: cluster on the one-learner champions alone, and with the outcome-flavoured descriptors removed.
PURE = [c for c in DESC if c not in ("mean_placement", "draw_rate", "mean_survival", "need_death_share")]
Zp = StandardScaler().fit_transform(uniq[[f"x_{c}" for c in PURE]])
sil_p = {k: silhouette_score(Zp, KMeans(k, n_init=20, random_state=0).fit_predict(Zp)) for k in range(2, 9)}
kp = max(sil_p, key=sil_p.get)
uniq["kmeans_pure"] = KMeans(kp, n_init=20, random_state=0).fit_predict(Zp)
ari_pure = adjusted_rand_score(uniq["kmeans"], uniq["kmeans_pure"])
one = uniq[uniq.rules == "one-learner"].copy()
Zo = StandardScaler().fit_transform(one[[f"x_{c}" for c in DESC]])
sil_o = {k: silhouette_score(Zo, KMeans(k, n_init=20, random_state=0).fit_predict(Zo)) for k in range(2, 7)}
ko = max(sil_o, key=sil_o.get)
one["kmeans_one"] = KMeans(ko, n_init=20, random_state=0).fit_predict(Zo)
uniq = uniq.merge(one[["champion", "kmeans_one"]], on="champion", how="left")
# Nearest neighbours of the batch64 champions in standardised space.
D = np.linalg.norm(Z[:, None] - Z[None], axis=2)
nn = []
for i in np.where(uniq.experiment == "batch64")[0]:
    js = np.argsort(D[i])[1:4]
    nn.append(
        {
            "champion": uniq.champion[i],
            "kind": uniq.kind[i],
            "neighbours": "; ".join(f"{uniq.champion[j]} ({D[i, j]:.2f})" for j in js),
        }
    )
pd.DataFrame(nn).to_csv(OUT / "batch64_neighbours.csv", index=False)
uniq.to_csv(OUT / "champions_clustered.csv", index=False)
json.dump(
    {
        "k_best": k_best,
        "silhouette": sil,
        "ari_kmeans_ward": ari,
        "k_pure": kp,
        "ari_pure": ari_pure,
        "k_one_learner": ko,
        "silhouette_one": sil_o,
        "pca_explained": pca.explained_variance_ratio_.tolist(),
        "pca_loadings": {c: [float(pca.components_[0, i]), float(pca.components_[1, i])] for i, c in enumerate(DESC)},
    },
    open(OUT / "cluster_summary.json", "w"),
    indent=1,
)
print(
    "k",
    k_best,
    "silhouette",
    {k: round(v, 3) for k, v in sil.items()},
    "ARI kmeans/ward",
    round(ari, 3),
    "ARI pure",
    round(ari_pure, 3),
)
print(pd.crosstab(uniq["kind"], [uniq["rules"], uniq["method"]]))
print(uniq[uniq.experiment == "batch64"][["champion", "kind", "ward", "kmeans_pure", "kmeans_one"]])

# Figure: dendrogram, leaves unlabelled (247 names do not fit); the strip under it marks the rule set of each leaf.
fig, (ax, strip) = plt.subplots(2, 1, figsize=(11, 6), gridspec_kw={"height_ratios": [12, 1]}, sharex=True)
dd = dendrogram(link, no_labels=True, color_threshold=link[-(k_best - 1), 2], ax=ax)
ax.set_ylabel("Ward distance (standardised descriptors)")
ax.set_title(f"Hierarchical clustering of {len(uniq)} champions on 18 behaviour descriptors (cut at k={k_best}); strip: dark = one-learner rules, light = six-copy rules")
leaves = uniq.iloc[dd["leaves"]]
strip.imshow([(leaves.rules == "one-learner").astype(int).values], aspect="auto", cmap="Greys", vmin=-0.3, vmax=1, extent=(0, 10 * len(uniq), 0, 1))
strip.set_yticks([])
for pos, name in zip(dd["leaves"], leaves.champion):
    if name.startswith("batch64"):
        strip.annotate(name.split("/")[0], (10 * dd["leaves"].index(pos) + 5, 0.5), fontsize=6, rotation=90, ha="center", va="center", color="w")
savefig("behaviour_dendrogram.png")

# Figure: embedding.
fig, ax = plt.subplots(figsize=(8, 6))
palette = {
    f"K{i + 1}": c
    for i, c in enumerate(["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB", "#000000"])
}
for (kind, rules), g in uniq.groupby(["kind", "rules"]):
    ax.scatter(
        g.pc1,
        g.pc2,
        c=palette[kind],
        marker="o" if rules == "one-learner" else "s",
        s=38,
        edgecolor="k",
        linewidth=0.4,
        label=f"{kind}, {rules}",
    )
b64 = uniq[uniq.experiment == "batch64"]
ax.scatter(b64.pc1, b64.pc2, s=160, facecolor="none", edgecolor="k", linewidth=1.2, label="batch64 champions")
for _, r in b64.iterrows():
    ax.annotate(r.cell, (r.pc1, r.pc2), fontsize=7, xytext=(4, 4), textcoords="offset points")
for _, r in uniq[uniq.method == "imitation"].head(1).iterrows():
    ax.annotate("imitation teacher", (r.pc1, r.pc2), fontsize=7, xytext=(4, -10), textcoords="offset points")
ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.0%} of variance)")
ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.0%})")
ax.legend(fontsize=7, loc="best")
ax.set_title("Champions in the first two principal components; circles one-learner rules, squares six-copy rules")
savefig("behaviour_embedding.png")

# Figure: kind profile heatmap (mean z-score per descriptor and kind).
prof = uniq.groupby("kind")[[f"x_{c}" for c in DESC]].mean()
prof = (prof - uniq[[f"x_{c}" for c in DESC]].mean()) / uniq[[f"x_{c}" for c in DESC]].std()
prof.columns = DESC
fig, ax = plt.subplots(figsize=(9, 4.2))
im = ax.imshow(prof.values, cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
ax.set_xticks(range(len(DESC)))
ax.set_xticklabels(DESC, rotation=70, ha="right", fontsize=7)
ax.set_yticks(range(len(prof)))
ax.set_yticklabels([f"{k} (n={int((uniq.kind == k).sum())})" for k in prof.index])
plt.colorbar(im, label="mean z-score of the kind")
ax.set_title("Behavioural profile of each kind (k-means)")
savefig("behaviour_kind_profiles.png")

# ---------------------------------------------------------------- 3. behaviour against performance
one = uniq[(uniq.rules == "one-learner")].copy()
corr = []
for c in DESC:
    for target in ("tournament_win_rate", "population_win_rate"):
        d = one[[f"x_{c}", target]].dropna()
        rho, p = spearmanr(d[f"x_{c}"], d[target])
        corr.append({"descriptor": c, "target": target, "rho": rho, "p": p, "n": len(d)})
    d = uniq[(uniq.rules == "six-copy")][[f"x_{c}", "tournament_win_rate"]].dropna()
    rho, p = spearmanr(d[f"x_{c}"], d["tournament_win_rate"])
    corr.append({"descriptor": c, "target": "six_copy_tournament_win_rate", "rho": rho, "p": p, "n": len(d)})
corr = pd.DataFrame(corr)
corr.to_csv(OUT / "descriptor_correlations.csv", index=False)
w = corr.pivot(index="descriptor", columns="target", values="rho").loc[DESC]
fig, ax = plt.subplots(figsize=(9, 4.5))
xs = np.arange(len(DESC))
ax.bar(
    xs - 0.27,
    w["tournament_win_rate"],
    0.27,
    label=f"solo tournament (one-learner, n={int(corr[corr.target == 'tournament_win_rate'].n.max())})",
    color="#4477AA",
)
ax.bar(xs, w["population_win_rate"], 0.27, label="six-copy population (one-learner)", color="#EE6677")
ax.bar(
    xs + 0.27,
    w["six_copy_tournament_win_rate"],
    0.27,
    label=f"six-copy tournament (experiments 3-4, n={int(corr[corr.target == 'six_copy_tournament_win_rate'].n.max())})",
    color="#CCBB44",
)
ax.axhline(0, color="k", linewidth=0.6)
ax.set_xticks(xs)
ax.set_xticklabels(DESC, rotation=70, ha="right", fontsize=7)
ax.set_ylabel("Spearman rho")
ax.legend(fontsize=7)
ax.set_title("Which behaviour descriptors go with wins (exploratory, unique champions)")
savefig("behaviour_correlations.png")
# Solo against population: ranks and disagreement.
one["solo_rank"] = one["tournament_win_rate"].rank(ascending=False)
one["pop_rank"] = one["population_win_rate"].rank(ascending=False)
one["rank_gap"] = one["pop_rank"] - one["solo_rank"]
rho_sp, p_sp = spearmanr(one["tournament_win_rate"], one["population_win_rate"])
one[
    [
        "champion",
        "kind",
        "method",
        "start",
        "tournament_win_rate",
        "population_win_rate",
        "solo_rank",
        "pop_rank",
        "rank_gap",
    ]
].sort_values("rank_gap").to_csv(OUT / "solo_vs_population.csv", index=False)
by_kind = one.groupby("kind").agg(
    n=("champion", "size"),
    solo=("tournament_win_rate", "mean"),
    solo_sd=("tournament_win_rate", "std"),
    pop=("population_win_rate", "mean"),
    pop_sd=("population_win_rate", "std"),
    kills=("kill_rate", "mean"),
)
by_kind.to_csv(OUT / "kind_performance.csv")
print("solo vs population Spearman", round(rho_sp, 3), round(p_sp, 4), "n", len(one))
print(by_kind)
fig, ax = plt.subplots(figsize=(7, 5.5))
for kind, g in one.groupby("kind"):
    ax.scatter(
        g.tournament_win_rate * 75,
        g.population_win_rate,
        c=palette[kind],
        s=40,
        edgecolor="k",
        linewidth=0.4,
        label=f"{kind} (n={len(g)})",
    )
ax.axvline(75 / 24, color="grey", linestyle=":", label="solo chance 1/24")
ax.axhline(0.207, color="grey", linestyle="--", label="population line 0.207")
for _, r in one[(one.rank_gap.abs() >= 12) | (one.experiment == "batch64")].iterrows():
    ax.annotate(
        r.champion.replace("frontier_", ""),
        (r.tournament_win_rate * 75, r.population_win_rate),
        fontsize=6,
        xytext=(3, 3),
        textcoords="offset points",
    )
ax.set_xlabel("solo tournament wins of 75")
ax.set_ylabel("six-copy population win rate")
ax.set_title(f"Solo against population, one-learner champions (Spearman {rho_sp:.2f}, n={len(one)})")
ax.legend(fontsize=7)
savefig("behaviour_solo_vs_population.png")


# ---------------------------------------------------------------- 4. reward components
def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


sweeps = []
for exp, f in [
    ("rewards_kill", "cells_kill.csv"),
    ("rewards_pareto", "cells_pareto.csv"),
    ("rewards_schedules", "cells_schedule.csv"),
    ("rewards_schedules", "cells_gamemaker.csv"),
    ("rewards_ablations", "cells_ablation.csv"),
    ("rewards_damage", "cells_damage.csv"),
    ("rewards_placement", "cells_placement.csv"),
]:
    d = pd.read_csv(RES / exp / f)
    d["experiment"] = exp
    sweeps.append(d[["experiment", "family", "run", "variant", "wins", "surv", "kills", "draw", "need"]])
sweeps = pd.DataFrame(pd.concat(sweeps))
sweeps["rules"] = "six-copy"
sweeps["seeds"] = 1
hz = pd.read_csv(RES / "horizon/cells.csv")
hz_pool = (
    hz.groupby(["discount", "variant"])
    .agg(
        wins=("wins", "sum"),
        seeds=("seed", "nunique"),
        surv=("surv", "mean"),
        kills=("kills", "mean"),
        wins_sd=("wins", "std"),
    )
    .reset_index()
)
hz_pool["games"] = hz_pool["seeds"] * 75
fr = pd.read_csv(RES / "frontier/cells_frontier.csv")
fr_pool = (
    fr.groupby(["setting", "variant"])
    .agg(
        wins=("wins", "sum"),
        seeds=("seed", "nunique"),
        wins_sd=("wins", "std"),
        surv=("surv", "mean"),
        kills=("kills", "mean"),
        pop_win=("pop_win", "mean"),
        pop_sd=("pop_win", "std"),
    )
    .reset_index()
)
fr_pool["games"] = fr_pool["seeds"] * 75
for d in (hz_pool, fr_pool):
    d["rate"] = d["wins"] / d["games"]
    d[["ci_low", "ci_high"]] = pd.DataFrame([wilson(k, n) for k, n in zip(d["wins"], d["games"])], index=d.index)
sweeps["games"] = 75
sweeps["rate"] = sweeps["wins"] / 75
sweeps[["ci_low", "ci_high"]] = pd.DataFrame([wilson(k, 75) for k in sweeps["wins"]], index=sweeps.index)
sweeps.to_csv(OUT / "reward_sweeps_exp4.csv", index=False)
hz_pool.to_csv(OUT / "horizon_pooled.csv", index=False)
fr_pool.to_csv(OUT / "frontier_pooled_by_setting.csv", index=False)
# Kills against wins across cells, per rule set and learner.
kw = []
for name, d, var in [
    ("exp4 sweeps (six-copy, seed 0)", sweeps, "ppo_cold"),
    ("exp4 sweeps (six-copy, seed 0)", sweeps, "reinforce_warm"),
    ("frontier cells (one-learner, 4 seeds)", fr, "ppo_cold"),
    ("frontier cells (one-learner, 4 seeds)", fr, "ppo_warm"),
]:
    g = d[d.variant == var]
    for y in ("wins", "surv"):
        rho, p = spearmanr(g["kills"], g[y])
        kw.append({"data": name, "variant": var, "y": y, "rho_with_kills": rho, "p": p, "n": len(g)})
    rho, p = spearmanr(g["surv"], g["wins"])
    kw.append(
        {"data": name, "variant": var, "y": "wins", "rho_with_kills": np.nan, "p": p, "n": len(g), "rho_surv_wins": rho}
    )
    g2 = g[g.kills > 0.1]  # sensitivity: the failed, never-fighting cells removed
    rho, p = spearmanr(g2["kills"], g2["wins"])
    kw.append({"data": name + ", kills > 0.1 only", "variant": var, "y": "wins", "rho_with_kills": rho, "p": p, "n": len(g2)})
kw = pd.DataFrame(kw)
kw.to_csv(OUT / "kills_survival_wins.csv", index=False)
print(kw)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharey=False)
for ax, (name, d) in zip(
    axes,
    [
        ("experiment 4 sweeps, six-copy rules, seed 0 (75 games a cell)", sweeps),
        ("experiment 5 frontier, one-learner rules (cells at 4 seeds, 75 games each)", fr),
    ],
):
    for var, col, mk in [
        ("ppo_cold", "#4477AA", "o"),
        ("ppo_warm", "#EE6677", "s"),
        ("reinforce_warm", "#228833", "^"),
        ("reinforce_cold", "#CCBB44", "v"),
        ("imitation", "k", "x"),
    ]:
        g = d[d.variant == var]
        if len(g):
            ax.scatter(g.kills, g.wins, c=col, marker=mk, s=30, label=var, alpha=0.8)
    ax.set_xlabel("tournament kills per copy (six-copy) or per tribute (solo)")
    ax.set_ylabel("tournament wins of 75")
    ax.set_title(name, fontsize=8)
    ax.legend(fontsize=7)
savefig("behaviour_kills_vs_wins.png")

# ---------------------------------------------------------------- 5. champion table (one-learner rules)
tabs = []
for exp, f, extra in [
    ("frontier", "cells_frontier.csv", {}),
    ("frontier", "cells_frontier_s22.csv", {"seed": 22}),
    ("batch64", "cells_batch64.csv", {"setting": "batch64"}),
    ("legal_mask", "cells_legal_mask_seeds.csv", {}),
    ("legal_mask", "cells_legal_mask.csv", {"seed": 16}),
    ("archetypes", "cells_archetypes.csv", {"seed": 16}),
    ("bar_ablation", "cells_bar_ablation.csv", {"seed": 16}),
    ("baseline_lessons", "cells_baseline_lessons.csv", {"seed": 16}),
    ("batch_size", "cells_batch_size.csv", {"seed": 16}),
    ("rewards2", "cells_rewards2.csv", {"seed": 16}),
]:
    d = pd.read_csv(RES / exp / f)
    d["experiment"] = exp
    for k, v in extra.items():
        d[k] = v
    if "setting" not in d:
        d["setting"] = d["run"].str.replace(r"_s\d+$", "", regex=True)
    d["rules_release"] = (
        d["code"]
        .map({"b7f8b1c": "0.10.3", "f24fbe2": "0.10.3", "d416034": "0.10.3", "ea579f6": "0.11.1"})
        .fillna(d["code"])
    )
    tabs.append(
        d[
            [
                "experiment",
                "run",
                "setting",
                "seed",
                "variant",
                "crit",
                "forced",
                "wins",
                "surv",
                "kills",
                "pop_win",
                "pop_surv",
                "rules_release",
            ]
        ]
    )
champ = pd.concat(tabs, ignore_index=True)
champ["method"] = champ["variant"].map(method_of)
champ["start"] = [start_of(v, "frontier") for v in champ["variant"]]
champ["solo_rate"] = champ["wins"] / 75
champ[["solo_ci_low", "solo_ci_high"]] = pd.DataFrame([wilson(k, 75) for k in champ["wins"]], index=champ.index)
champ["kind"] = champ.apply(
    lambda r: (
        uniq.loc[(uniq.cell == r.run) & (uniq.variant == r.variant), "kind"].iloc[0]
        if ((uniq.cell == r.run) & (uniq.variant == r.variant)).any()
        else ""
    ),
    axis=1,
)
champ = champ.sort_values(["wins", "pop_win"], ascending=False)
champ.to_csv(OUT / "champion_table.csv", index=False)
print("champion rows", len(champ), "with behaviour kind", (champ.kind != "").sum())


# ---------------------------------------------------------------- 6. complexity against performance
def mlp_params(hidden, n_in=50, n_out=16):
    sizes = [n_in, *hidden, n_out]
    return sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))


cx = []
for exp in ("sizes", "lessons_sizes"):
    d = pd.read_csv(RES / exp / "results.csv")
    for _, r in d.iterrows():
        shape = {"16": (16,), "64x32": (64, 32), "128x64": (128, 64)}[r.variant.split("_")[-1]]
        cx.append(
            {
                "experiment": exp,
                "variant": r.variant,
                "method": r.method,
                "net_shape": "x".join(map(str, shape)),
                "params": mlp_params(shape),
                "wins": round(r.tournament_win_rate * 75),
                "survival": r.tournament_survival,
                "kills": r.tournament_kills,
                "iterations": r.iterations,
                "note": "six-copy tournament, seed 0",
            }
        )
gg = pd.read_csv(RES / "growth_grow/results.csv")
gf = pd.read_csv(RES / "growth_fixed/results.csv")
for _, r in gg.iterrows():
    final_w = {"reinforce": 128, "ppo": 96}[r.variant]  # last 'shape after' in topology/growth_events.md
    cx.append(
        {
            "experiment": "growth_grow",
            "variant": r.variant,
            "method": r.method,
            "net_shape": f"{final_w} (grown from 16)",
            "params": mlp_params((final_w,)),
            "wins": round(r.tournament_win_rate * 75),
            "survival": r.tournament_survival,
            "kills": r.tournament_kills,
            "iterations": r.iterations,
            "note": "six-copy tournament, seed 0, Net2Wider",
        }
    )
for _, r in gf[gf.variant.isin(["reinforce_cold", "ppo_cold"])].iterrows():
    cx.append(
        {
            "experiment": "growth_fixed",
            "variant": r.variant,
            "method": r.method,
            "net_shape": "64x32",
            "params": mlp_params((64, 32)),
            "wins": round(r.tournament_win_rate * 75),
            "survival": r.tournament_survival,
            "kills": r.tournament_kills,
            "iterations": r.iterations,
            "note": "six-copy tournament, seed 0, fixed control for growth_grow",
        }
    )
for sub, hidden, conns in [
    ("plain", 185, 423),
    ("interface", 235, 483),
    ("cascade", 138, 1823),
]:  # growth_neat/README.md table 'Where each run got to'
    r = pd.read_csv(RES / f"growth_neat/{sub}/results.csv").iloc[0]
    cx.append(
        {
            "experiment": f"growth_neat/{sub}",
            "variant": "neat",
            "method": "neat",
            "net_shape": f"{hidden} hidden nodes",
            "params": conns,
            "wins": round(r.tournament_win_rate * 75),
            "survival": r.tournament_survival,
            "kills": r.tournament_kills,
            "iterations": r.iterations,
            "note": "enabled connections as the parameter count; six-copy tournament",
        }
    )
cx = pd.DataFrame(cx)
cx.to_csv(OUT / "complexity.csv", index=False)
rho_c, p_c = spearmanr(cx[cx.method != "neat"]["params"], cx[cx.method != "neat"]["wins"])
print("complexity: Spearman params vs wins (MLPs)", round(rho_c, 3), round(p_c, 3), "n", (cx.method != "neat").sum())
fig, ax = plt.subplots(figsize=(7.5, 4.8))
for (exp, meth), g in cx.groupby(["experiment", "method"]):
    ax.scatter(g.params, g.wins, s=45, label=f"{exp} {meth}", edgecolor="k", linewidth=0.4)
    for _, r in g.iterrows():
        ax.annotate(r.net_shape, (r.params, r.wins), fontsize=6, xytext=(3, 3), textcoords="offset points")
ax.set_xscale("log")
ax.set_xlabel("trainable parameters (MLP weights and biases; NEAT enabled connections)")
ax.set_ylabel("six-copy tournament wins of 75")
ax.set_title(f"Policy complexity against wins, seed 0 (MLPs: Spearman {rho_c:.2f}, n={(cx.method != 'neat').sum()})")
ax.legend(fontsize=6, ncol=2)
savefig("behaviour_complexity.png")
print("figures:", sorted(p.name for p in FIG.glob("behaviour_*.png")))
