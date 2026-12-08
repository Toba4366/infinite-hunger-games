"""Collect learning rows, promotion ledgers and tournament rows of the archived PPO learners into three CSVs.

Read-only over results/. Families: frontier (44 folders x cold+warm), batch64 (4), bar (5), legal (8 seeded + 2 one-seed).
"""
import glob, json, math, os, re, sys
import pandas as pd

REPO = "/private/tmp/claude-501/hg-repo"
OUT = os.path.dirname(os.path.abspath(__file__))
LADDER = ["survive", "survive the rules", "hunt 1 passive", "hunt 1 aggressive",
          "beat 1", "beat 3", "beat 7", "beat 11", "beat 23", "generalise"]

def folders():
    pats = {"frontier": "frontier_*_s*_2026*", "batch64": "batch64_s*", "bar": "bar_beat1_*",
            "legal": "legal_o*_2026*"}
    for fam, pat in pats.items():
        for d in sorted(glob.glob(f"{REPO}/results/{pat}")):
            if fam == "frontier" and not re.search(r"_s(16|19|20|21)_", d):
                continue  # the fifth seed (22) ran under the 0.11 rules and is outside the 88
            yield fam, d

def parse_name(fam, folder):
    name = re.sub(r"_\d{8}_\d{6}$", "", os.path.basename(folder))
    m = re.search(r"_s(\d+)$", name)
    seed = int(m.group(1)) if m else 0  # the two one-seed legal runs carry no seed suffix; they used seed 0
    setting = re.sub(r"_s\d+$", "", name)
    if fam == "frontier":
        setting = setting.replace("frontier_", "")
    return name, setting, seed

learners, ledgers, rows_all = [], [], []
for fam, d in folders():
    run, setting, seed = parse_name(fam, d)
    res = pd.read_csv(f"{d}/results.csv")
    led = pd.read_csv(f"{d}/promotions/promotions.csv")
    for rd in sorted(glob.glob(f"{d}/runs/*")):
        variant = re.sub(r"_\d{8}_\d{6}$", "", os.path.basename(rd))
        if not variant.startswith("ppo"):
            continue
        rows = json.load(open(f"{rd}/learning.json"))
        df = pd.DataFrame(rows)
        conf = df.get("extra_confirmation")
        def field(x, k):
            return x.get(k) if isinstance(x, dict) else None
        df["conf_passed"] = conf.apply(lambda x: field(x, "passed")) if conf is not None else None
        df["conf_games"] = conf.apply(lambda x: field(x, "games")) if conf is not None else None
        df["has_retention"] = df["extra_retention"].apply(lambda x: isinstance(x, dict)) if "extra_retention" in df else False
        keep = ["iteration", "lesson", "stage", "opponents", "judged", "judged_bar", "val_win_rate", "win_rate", "entropy",
                "mean_score", "mean_length", "kills", "hunt_rate", "loot_rate", "seconds", "cumulative_seconds",
                "memory_mb", "conf_passed", "conf_games", "has_retention"]
        df = df[[c for c in keep if c in df]]
        df.insert(0, "learner", f"{run}/{variant}")
        rows_all.append(df)
        r = res[res.variant == variant].iloc[0]
        learners.append(dict(learner=f"{run}/{variant}", family=fam, run=run, setting=setting, seed=seed, variant=variant,
                             wins=round(r.tournament_win_rate * 75), crit=bool(r.reached_criterion),
                             iters=int(r.iterations), train_seconds=float(r.train_seconds),
                             forced=r.failed_lessons if isinstance(r.failed_lessons, str) else "",
                             pop_wins=round(r.population_win_rate * 75), final_lesson=df.lesson.iloc[-1]))
        l = led[led.variant == variant].copy()
        l.insert(0, "learner", f"{run}/{variant}")
        ledgers.append(l)

L = pd.DataFrame(learners); L.to_csv(f"{OUT}/learners.csv", index=False)
pd.concat(ledgers).to_csv(f"{OUT}/ledgers.csv", index=False)
R = pd.concat(rows_all); R.to_csv(f"{OUT}/rows.csv", index=False)
print(L.groupby(["family", "variant"]).size())
print("rows", len(R), "ledger rows", sum(len(x) for x in ledgers))
assert len(L) == 88 + 4 + 5 + 10, len(L)
