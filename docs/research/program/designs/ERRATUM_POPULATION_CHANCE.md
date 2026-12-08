# Erratum proposal: the population tournament's chance line is 0.25, not 0.207

Prepared 2026-12-08 by the erratum lane for the owner's decision (RESEARCH_DECISIONS.md, 2026-12-07 late;
TECHNICAL_DEBT.yaml TD-071). Nothing here has been applied. Every edit below is a proposal; no page under
`docs/results/`, no `README.md`, no `CHANGELOG.md` line and no FINDINGS entry has been changed.

Evidence grade of this document: the code reading and the recomputation are **measurement** (a deterministic
reading of committed code and committed CSV files; anyone can rerun it). The paragraph on how the wrong line came
to be written is **inference** from the commit history. The regrades are **proposals**.

## 1. Summary

The population tournament seats six copies of a champion in the ordinary 24-tribute field, so 18 voting tributes
play against them and a copy's team wins 6/24 = 0.25 of games by luck. Eleven published pages, the README's
claims table, two FINDINGS entries and one retrospective analysis state the line as 6/29 = 0.207, "six copies
among 23 voters" or "among 29". The correction raises the line, so:

- "Every six-copy team was under the line" becomes stronger: 185 of 188 champion rows of experiments 5 and 5b
  are under 0.25; the three at 0.28 (21 of 75) each have a one-sided p of 0.31 against 0.25.
- The batch64 page's "first teams at or above the population chance line" (75 of 300 = 0.25 against 0.207,
  p 0.04) becomes "exactly at the line" (p 0.52 at or above, p 0.53 at or below; exact 95% interval 0.202 to
  0.303). The sentence and the README claims row that repeat it must change.
- The two "exceptions" of experiment 5 (warm REINFORCE far-sighted 0.28; cold PPO at 32 games 0.213) stop being
  exceptions: the second is under 0.25 and the first is a 0.31 tail.
- F-063 drops its "batch64 teams at the line" exception and its preliminary grade on it; F-062 already uses 0.25 and
  only loses its annotation.
- No solo result, promotion, criterion or retention-panel number changes (section 6).

## 2. The code reading, confirmed

`hunger_games/research/comparison.py`, `_play_tournament` (line 729 at main 5989356):

```python
config = SimulationConfig(**{**self.base_config.to_dict_raw(), "seed": self.comparison.seed})
ids = learner_ids(config.num_players, learners)
```

`run_tournament` (line 738) calls it twice per champion: with `tournament_learners` (1, the solo benchmark) and
with `population_tournament_learners` (6, the population measure; `ComparisonConfig`, lines 173 to 178). The
field is `config.num_players`, never `num_players + learners`. `learner_ids(num_players, learners)` in
`hunger_games/training/common.py` (line 1027) picks `learners` slots out of `num_players`; it does not grow the
roster. `SimulationConfig.num_players` defaults to 24 (`hunger_games/config.py`, line 161). So the population
tournament is 6 copies plus 18 voting tributes in a 24-tribute game, and the chance that any copy is the victor is
6/24 = 0.25 (`luck_chance(18, 6)`, common.py line 237).

The tournament has seated copies this way since before the solo benchmark existed: at tag `v0.9.0`
`run_tournament` already read `learner_ids(config.num_players, self.comparison.tournament_learners)` (line 383
of that version). The retention panel does the same (`hunger_games/training/retention.py`, line 56:
`learner_ids(config.num_players, learners)`).

**Did any experiment run with a different `num_players`?** Every run-level `docs/results/*/config.json` records
`"num_players": 24` (159 files, one value). Under `results/` (read only) the run-level files also say 24; the 219
files that say 29, and the others that say 2, 4, 8, 12, 13 and 17, are the per-run lesson configs
(`runs/*/config.json`, 183 files, and `runs_first_budget/*/config.json`, 36 files) of every experiment-1-to-4 run
folder, 80 folders dated 2026-09-03 to 2026-09-28 (`results/full_methods_*`, `lessons_*`, `growth_*`, `kill_*`,
`pareto_*`, `damage_*`, `placement_*`, `schedule_*`, `gamemaker_*`, `rewards_farsighted_*`, `ablation_*`,
`horizon_*`; for example `results/ablation_baseline_s0_20260915_024522`, `results/horizon_g0.95_s1_20260912_180856`),
all six-copy lesson configs: a lesson's roster is
the learner count plus the stage's opponents (`stage_config`, common.py line 394: `players = min(learners, 24) +
stage.opponents`), so the beat-23 lesson with six learner copies was a 29-tribute game. That is the only place a
29-tribute field has ever existed. The tournament and the retention panel never used it.

**Where 0.207 came from (inference).** The 0.10.0 changelog (CHANGELOG.md line 737) holds six copies on the
lessons "to 0.414", twice `luck_chance(23, 6)` = 6/29 = 0.207, which is right for the six-copy beat-23 lesson
(23 opponents plus 6 copies). F-020's limitation ("P(at least 5 of 10) = 0.038 per window at a 0.207 rate") is the
same lesson figure and is also right. The figure was carried onto the population tournament's pages by analogy
when experiment 5 was written up: `git log -S"0.207" -- docs/results` places its first appearance on the results
pages at commit c860e18 (the experiment-5 write-up) and its repetition at c640ef0 (5b). Nothing in the code ever
computed the population tournament's line; the pages state it by hand.

## 3. Every sentence to correct

The pattern `0.207|6 in 29|among 29|among 23 voters|against 23 voters|6-in-29|6/29|23 voting tributes` was
searched over `docs/results`, `README.md`, `docs/research/program`, `CHANGELOG.md` and the two papers; the
matches in `summary.json`, `trends.csv`, `stats.md`, `behaviour.csv` and `champions_clustered.csv` are unrelated
numbers (losses, scores, a 0.2078 survival share) and are left alone. A second search for `population`,
`six-copy`, `six copies` and `the line` on the same pages found the sentences that depend on the line without
quoting it (3.13, 3.14, 3.16 below). Replacements keep the author's wording and change only what the line changes.

Pages that say "one champion among 23 voting tributes" for the **solo** tournament are correct and are not listed:
one learner in a 24 field has 23 voters.

### 3.1 `docs/results/frontier/README.md`, line 12 (last sentence)

Current: "... and the population tournament (six copies against 23 voters)."
Proposed: "... and the population tournament (six copies among 18 voters in the same 24-tribute field; a copy's team wins 6 in 24 by luck)."

### 3.2 `docs/results/frontier/README.md`, line 91

Current: "**The population tournament says every learner is worse than one voter.** Six copies among 23 voters win 6 in 29 games by luck (0.207). The imitation control's copies won 0.18 and the PPO learners' between 0.00 and 0.19 (the pooled table in `pooled.csv`), all under the chance line, where the solo champion of the same network is at or above it."
Proposed: "**The population tournament says every learner is worse than one voter.** Six copies among 18 voters in the 24-tribute field win 6 in 24 games by luck (0.25). The imitation control's copies won 0.18 and the PPO learners' between 0.00 and 0.19 (the pooled table in `pooled.csv`), all under the chance line (the highest, warm PPO without the injury penalty at 56 of 300, is under it at p 0.006), where the solo champion of the same network is at or above it."

### 3.3 `docs/results/frontier/paper.md`, line 25

Current: "... and the 75-game population tournament (six copies among 23 voters; chance 6 in 29)."
Proposed: "... and the 75-game population tournament (six copies among 18 voters in the same 24-tribute field; chance 6 in 24)."

### 3.4 `docs/results/frontier/paper.md`, line 92

Current: "Their six copies won 0.17, 0.17, 0.19 and 0.08 of the population games against a chance line of 0.207."
Proposed: "Their six copies won 0.17, 0.17, 0.19 and 0.08 of the population games against a chance line of 0.25."

### 3.5 `docs/results/frontier/paper.md`, line 100

Current: "... its six copies won 0.280 of the population games, the experiment's highest population rate and one of two above the chance line (p 0.08; the other is cold PPO at 32 games per update, 0.213)."
Proposed: "... its six copies won 0.280 of the population games, the experiment's highest population rate and the only one above the 0.25 chance line (21 of 75, p 0.31)."

### 3.6 `docs/results/frontier/paper.md`, line 116

Current: "Six copies of no champion beat the voting brain. The imitation control's copies won 0.13 to 0.21 of the population games by seed and the frontier's PPO learners between 0.00 and 0.19 (pooled by setting), all under the 6-in-29 chance line; the two rates above it, warm REINFORCE under the far-sighted reward at 0.28 (p 0.08) and cold PPO at 32 games per update at 0.213, are not significant. A solo champion at twice the solo chance rate makes a team under the team chance rate."
Proposed: "Six copies of no champion beat the voting brain. The imitation control's copies won 0.13 to 0.21 of the population games by seed and the frontier's PPO learners between 0.00 and 0.19 (pooled by setting), all under the 6-in-24 chance line of 0.25; the one rate above it, warm REINFORCE under the far-sighted reward at 0.28 (21 of 75, p 0.31), is not significant. A solo champion at twice the solo chance rate makes a team under the team chance rate."

### 3.7 `docs/results/frontier/paper.md`, line 175

Current: "... and the four six-copy teams won 75 of 300 population games (0.25 against the 0.207 chance line, p 0.04), the first teams at or above it."
Proposed: "... and the four six-copy teams won 75 of 300 population games (0.25, exactly the 6-in-24 chance line; interval 0.202 to 0.303), the first teams not under it."

### 3.8 `docs/results/batch64/README.md`, line 19

Current: "Chance is 3 of 75 solo wins and 0.207 of the population games (six copies among 29)."
Proposed: "Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters in the 24-tribute field)."

### 3.9 `docs/results/batch64/README.md`, line 25

Current: "**The six-copy teams are the first at or above the population chance line.** 0.28, 0.20, 0.24 and 0.28 of the population games, 75 of 300 pooled (0.25 against 0.207, p 0.04, uncorrected). Every six-copy team in experiment 5 was under the line but two, neither significantly."
Proposed: "**The six-copy teams are the first not under the population chance line.** 0.28, 0.20, 0.24 and 0.28 of the population games, 75 of 300 pooled (0.25, exactly the 6-in-24 line; interval 0.202 to 0.303). Every six-copy team in experiment 5 was under the line but one, warm REINFORCE under the far-sighted reward at 0.28 (p 0.31)."

### 3.10 `docs/results/batch_size/README.md`, line 25

Current: "Chance is 3 of 75 solo wins and 0.207 of the population games."
Proposed: "Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters)."

### 3.11 `docs/results/batch_size/README.md`, line 39 (last sentence)

Current: "... and are the only two whose six copies came near the population chance line (0.213, just above it, and 0.173, against 0.207)."
Proposed: "... and are the only two whose six copies came near the population chance line (0.213 and 0.173, against 0.25)."

### 3.12 `docs/results/bar_ablation/README.md`, line 20; `docs/results/legal_mask/README.md`, line 17; `docs/results/rewards2/README.md`, line 25

Current (each): "Chance is 3 of 75 solo wins and 0.207 of the population games."
Proposed (each): "Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters)."

### 3.13 `docs/results/rewards2/README.md`, line 27 (last clause)

Current: "... its six copies won 0.280 of the population games, the highest population rate in the experiment and the only one above the 0.207 chance line (21 of 75, p 0.08)."
Proposed: "... its six copies won 0.280 of the population games, the highest population rate in the experiment and the only one above the 0.25 chance line (21 of 75, p 0.31)."

### 3.14 `docs/results/baseline_lessons/README.md`, lines 24 and 26

Current (24): "Chance for one tribute among 24 is 3 of 75 solo wins and 0.207 of the population games (six copies among 29)."
Proposed (24): "Chance for one tribute among 24 is 3 of 75 solo wins; for six copies among 18 voters in the same field it is 0.25 of the population games."
Current (26): "The control's six copies won 0.133 of the population games, under the 0.207 chance line, as did every learner's."
Proposed (26): "The control's six copies won 0.133 of the population games, under the 0.25 chance line (10 of 75, p 0.01), as did every learner's."

### 3.15 `docs/results/archetypes/README.md`, line 22

Current: "The tournaments are against the same archetype field, so chance is still 3 of 75 for the solo champion and 0.207 for six copies, ..."
Proposed: "The tournaments are against the same archetype field, so chance is still 3 of 75 for the solo champion and 0.25 for six copies, ..."

### 3.16 `docs/results/README.md`, lines 36 and 40

Current (36, last clause): "the far-sighted warm REINFORCE's six copies at 0.28 are the experiment's one population rate above chance (p 0.08)."
Proposed (36): "the far-sighted warm REINFORCE's six copies at 0.28 are the experiment's one population rate above the 0.25 chance line (p 0.31)."
Current (40): "six-copy teams at 0.25 against the 0.207 line;"
Proposed (40): "six-copy teams at 0.25, exactly the chance line;"
Line 33 ("no six-copy team significantly above the population chance line") stays true and is not changed.

### 3.17 `README.md`, lines 227 and 228 (claims table)

Current (227): "| Six copies of no champion beat the voting brain | Every learner's population win rate (six copies among 23 voters) was under the 6-in-29 chance line, the imitation control's included, with two exceptions that are not significant: warm REINFORCE under the far-sighted reward at 0.28 (p 0.08) and cold PPO at 32 games per update at 0.213 ([docs/results/frontier/paper.md](docs/results/frontier/paper.md)). |"
Proposed (227): "| Six copies of no champion beat the voting brain | Every learner's population win rate (six copies among 18 voters in the 24-tribute field) was under the 6-in-24 chance line of 0.25, the imitation control's included, with one exception that is not significant: warm REINFORCE under the far-sighted reward at 0.28 (21 of 75, p 0.31) ([docs/results/frontier/paper.md](docs/results/frontier/paper.md)). |"
Current (228, last clause): "and its six-copy teams won 0.25 of the population games against a chance line of 0.207"
Proposed (228): "and its six-copy teams won 0.25 of the population games, exactly the chance line"

### 3.18 Program documents (the lead's to edit once the owner decides)

- `FINDINGS.md` lines 622 to 637: the two annotations become the regrades in section 5 (F-063 is rewritten; F-062
  already read 0.25 and only loses its annotation).
- `THEORY_NOTES.md` line 213: "the batch64 teams at 0.25 against the documented 0.207 (p 0.04 uncorrected, F-063; exactly chance once the erratum lands)" becomes "the batch64 teams at 0.25, exactly the 6-in-24 line (F-063)".
- `RESEARCH_HISTORY.md` line 278: "(0.25 against the 0.207 line, p 0.04)" becomes "(0.25, exactly the chance line; the page first stated 0.207, corrected by the erratum of <date>)".
- `analyses/RETRO_BEHAVIOUR.md` lines 36 to 38 and 278: drop the "documented" hedge; the table of champions "at or above the documented 0.207 population line" is re-cut at 0.25, which keeps batch64_s16, batch64_s21 and rewards2's far-sighted warm REINFORCE and drops the rest of that criterion's rows.
- `analyses/scripts/retro_behaviour/retro_behaviour.py` line 370: `ax.axhline(0.207, ...)` becomes `0.25`, with the label.
- `OPEN_QUESTIONS.md` line 95 and `TECHNICAL_DEBT.yaml` TD-071 close with the date of the decision.
- `RESEARCH_QUESTIONS.yaml` line 1694 ("Six copies among 23 voters win 6 in 29 by chance") becomes "Six copies among 18 voters in the 24-tribute field win 6 in 24 by chance".
- `designs/EXP6_DESIGN.md` line 367 and `designs/EXP7_DESIGN.md` section 2.1 already carry the correct line and stay.

The same pattern search over `docs/research/program` also hits these lines, which the review of 2026-12-08 found
unlisted. To rewrite once the erratum lands:

- `THEORY_NOTES.md` line 205 ("documented 0.207 chance line ... erratum pending") and line 493 (the note asking the
  registry maintainer to split F-063's grade; F-063's rewrite in 5.2 settles it).
- `RESEARCH_QUESTIONS.yaml` line 1699 ("every team under 0.207 except two", "0.25, p 0.04 uncorrected") and line
  1757 ("documented under a 6-in-29 line ... erratum pending").
- `designs/EXP7_DESIGN.md` line 51 (the same text as RESEARCH_QUESTIONS.yaml 1757).
- `RESEARCH_STATUS.md` line 37, `LITERATURE_REVIEW_ADDENDUM.md` line 347 and `TECHNICAL_DEBT.md` line 90 (the
  Markdown mirror of TD-071): each says "documented 0.207 ... erratum pending" and takes the date of the decision.

History that stays as written: `designs/EXP7_DESIGN.md` lines 241 to 243, 521, 525 and 710 (the design's record of
finding the discrepancy) and `RESEARCH_DECISIONS.md` 2026-12-07 late (the decision record). F-020's figure and the
0.207 lesson rate at `RESEARCH_QUESTIONS.yaml` lines 190 and 389 are the six-copy lesson's and are right (section 6).

### 3.19 The erratum note for the top of each affected page

One paragraph after the title line of each of the ten `docs/results` pages (frontier README and paper, batch64,
batch_size, bar_ablation, legal_mask, rewards2, baseline_lessons, archetypes, and `docs/results/README.md`), with
the date the owner applies it:

> **Erratum, <date>.** This page first stated the population tournament's chance line as 6 in 29 (0.207), "six
> copies among 23 voters". The tournament seats the six copies in the ordinary 24-tribute field, so they play 18
> voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`;
> `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates
> themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in
> `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

## 4. Every population statistic, recomputed against 0.25

Method. Each `pop_win` in the committed `cells_*.csv` is a rate over 75 games rounded to three decimals; the win
count is `round(pop_win * 75)`, which is exact because 1/75 = 0.0133 is bigger than the rounding. Tests are exact
binomial tails: "at or above" is P(X >= k) under the line, the direction the pages used for their p 0.08 and p 0.04
(both reproduce: 21 of 75 against 0.207 gives 0.0815; 75 of 300 against 0.207 gives 0.0409). "At or below" is
P(X <= k), the direction the "every team under the line" claims need. Intervals are exact Clopper-Pearson at 95%.
The script is `pop_recompute.py` in this session's scratchpad; it reads only the CSVs named below.

Files read: `docs/results/frontier/cells_frontier.csv` (132 rows), `frontier/cells_frontier_s22.csv` (6),
`frontier/pooled.csv` (33), `batch64/cells_batch64.csv` (4), `batch_size/cells_batch_size.csv` (14),
`bar_ablation/cells_bar_ablation.csv` (5), `legal_mask/cells_legal_mask.csv` (2),
`legal_mask/cells_legal_mask_seeds.csv` (8), `rewards2/cells_rewards2.csv` (10),
`baseline_lessons/cells_baseline_lessons.csv` (5), `archetypes/cells_archetypes.csv` (2): 188 champion rows, the
same count RETRO_BEHAVIOUR.md uses. The imitation control is the same champion in every setting of a seed, so its
44 frontier rows are four champions repeated eleven times; the two-row legal_mask file is the one-seed page's pair (mask off 4, mask on 13 of 75) and differs from seed 16 of the
eight-row follow-up (5 and 13), so the two are counted as separate rows.

### 4.1 The overall picture

| line | rows at or above it | rows above it | which |
| --- | --- | --- | --- |
| 0.207 (as published) | 18 of 188 | 18 | batch64 s16, s20, s21; legal_on_s19; frontier no_damage_s21 warm PPO; batch_e32 PPO; rewards2 far-sighted warm REINFORCE; the seed-19 imitation control (16 of 75, 0.213) in its eleven repeats |
| 0.25 (the code) | 3 of 188 | 3 | batch64_s16 (21 of 75), batch64_s21 (21 of 75), rewards2 far-sighted warm REINFORCE (21 of 75); each p 0.31 at or above |

No single 75-game cell is significantly above 0.25 (the smallest tail is 0.31). Many are significantly below it:
every frontier PPO setting pooled over four seeds (table 4.4), the imitation control pooled (54 of 300 per seed set,
0.18, interval 0.138 to 0.228, p 0.002 at or below), and the baseline_lessons control (10 of 75, p 0.01).

### 4.2 batch64 (`cells_batch64.csv`)

| seed | team wins of 75 | rate | p at or above 0.25 | p at or below 0.25 | against the old 0.207 line |
| --- | --- | --- | --- | --- | --- |
| 16 | 21 | 0.280 | 0.31 | 0.77 | above (p 0.08) |
| 19 | 15 | 0.200 | 0.87 | 0.20 | under |
| 20 | 18 | 0.240 | 0.62 | 0.48 | above (p 0.28) |
| 21 | 21 | 0.280 | 0.31 | 0.77 | above (p 0.08) |
| pooled | 75 of 300 | 0.250 | 0.52 | 0.53 | above (p 0.04) |

Pooled exact 95% interval 0.202 to 0.303. The pooled rate is the chance line to three decimals. The published
"p 0.04" was the right tail against 0.207 and is correct arithmetic for the wrong line.

### 4.3 The frontier's cells at or above 0.207 (`cells_frontier.csv`)

| run | learner | team wins of 75 | rate | p at or above 0.25 |
| --- | --- | --- | --- | --- |
| frontier_no_damage_s21 | ppo_warm | 18 | 0.240 | 0.62 |
| eleven settings at seed 19 | imitation (one champion) | 16 | 0.213 | 0.81 |

Every other frontier cell is under 0.207 and so under 0.25. The seed-22 cells (`cells_frontier_s22.csv`) are all
under both lines (imitation 14 of 75 twice; PPO 4, 4, 8, 8).

### 4.4 The frontier pooled by setting (`cells_frontier.csv`, four seeds, 300 games; matches `pooled.csv`'s `pop_win` to rounding)

| setting | learner | team wins of 300 | rate | exact 95% interval | p at or below under 0.25 |
| --- | --- | --- | --- | --- | --- |
| imitation control (every setting) | imitation | 54 | 0.180 | 0.138 to 0.228 | 0.002 |
| no_damage | ppo_warm | 56 | 0.187 | 0.144 to 0.235 | 0.006 |
| kill_k2 | ppo_warm | 49 | 0.163 | 0.123 to 0.210 | 0.0002 |
| pareto_s0_w20 | ppo_warm | 43 | 0.143 | 0.106 to 0.188 | 5 x 10^-6 |
| kill_k3 | ppo_warm | 39 | 0.130 | 0.094 to 0.173 | 2 x 10^-7 |
| decay2_kill2_g0.995 | ppo_cold | 39 | 0.130 | 0.094 to 0.173 | 2 x 10^-7 |
| no_placement | ppo_warm | 37 | 0.123 | 0.088 to 0.166 | 4 x 10^-8 |
| kill_k2 | ppo_cold | 34 | 0.113 | 0.080 to 0.155 | 3 x 10^-9 |
| no_damage | ppo_cold | 33 | 0.110 | 0.077 to 0.151 | 1 x 10^-9 |
| decay1_kill2 | ppo_cold | 30 | 0.100 | 0.068 to 0.140 | 4 x 10^-11 |
| decay1_kill2 | ppo_warm | 28 | 0.093 | 0.063 to 0.132 | 4 x 10^-12 |
| no_placement | ppo_cold | 27 | 0.090 | 0.060 to 0.128 | 1 x 10^-12 |
| decay2_kill2_g0.995 | ppo_warm | 26 | 0.087 | 0.057 to 0.124 | 4 x 10^-13 |
| pareto_s0_w10 | ppo_cold | 26 | 0.087 | 0.057 to 0.124 | 4 x 10^-13 |
| decay2_kill2_g0.9975 | ppo_cold | 25 | 0.083 | 0.055 to 0.121 | 1 x 10^-13 |
| kill_k3 | ppo_cold | 24 | 0.080 | 0.052 to 0.117 | 3 x 10^-14 |
| decay2_kill2_g0.98 | ppo_cold | 24 | 0.080 | 0.052 to 0.117 | 3 x 10^-14 |
| decay2_kill2_g0.98 | ppo_warm | 21 | 0.070 | 0.044 to 0.105 | 4 x 10^-16 |
| decay2_kill2_g0.9975 | ppo_warm | 20 | 0.067 | 0.041 to 0.101 | 9 x 10^-17 |
| pareto_s0_w20 | ppo_cold | 16 | 0.053 | 0.031 to 0.085 | 1 x 10^-19 |
| potential | ppo_warm | 11 | 0.037 | 0.018 to 0.065 | 8 x 10^-24 |
| pareto_s0_w10 | ppo_warm | 8 | 0.027 | 0.012 to 0.052 | 8 x 10^-27 |
| potential | ppo_cold | 0 | 0.000 | 0.000 to 0.012 | 3 x 10^-38 |

All 88 frontier PPO cells pooled: 616 of 6,600 (0.093, interval 0.086 to 0.101). The frontier README's "0.18" for
the control and "0.00 to 0.19" for the PPO learners are unchanged by the erratum; only the line they are compared
with moves. Two small rounding differences in `pooled.csv` (kill_k2 ppo_cold 0.114, no_placement ppo_warm 0.124)
come from averaging rounded cell rates; the counts above are 34 and 37 of 300 (0.113 and 0.123).

### 4.5 The smaller pages (`cells_*.csv` of each)

batch_size (`cells_batch_size.csv`; one seed):

| run | learner | team wins of 75 | rate | p at or above 0.25 | p at or below 0.25 | old line |
| --- | --- | --- | --- | --- | --- | --- |
| batch_e64 | ppo | 13 | 0.173 | 0.96 | 0.08 | under |
| batch_e32 | ppo | 16 | 0.213 | 0.81 | 0.28 | above (p 0.49) |
| batch_e16 | ppo | 5 | 0.067 | 1.00 | 0.000 | under |
| batch_e8 | ppo | 5 | 0.067 | 1.00 | 0.000 | under |
| batch_e4 | ppo | 0 | 0.000 | 1.00 | 0.000 | under |
| batch_e4 | ppo, entropy 0.001 | 10 | 0.133 | 1.00 | 0.010 | under |
| batch_e4 | ppo, retention 5 | 8 | 0.107 | 1.00 | 0.002 | under |
| every REINFORCE cell (7) | reinforce | 0, 0, 0, 0, 0, 0, 1 | 0.000 to 0.013 | 1.00 | 0.000 | under |

bar_ablation (`cells_bar_ablation.csv`): 15, 3, 7, 7, 7 of 75 (0.200, 0.040, 0.093 x 3); all under 0.25 (p at or
below 0.20 for the 0.55 bar, under 0.001 for the rest).

legal_mask (`cells_legal_mask_seeds.csv`, four seeds): mask on 13, 18, 5, 6 of 75 (0.173, 0.240, 0.067, 0.080;
pooled 42 of 300, 0.140, interval 0.103 to 0.184); mask off 5, 11, 11, 8 (pooled 35 of 300, 0.117). legal_on_s19 at
0.240 was above 0.207 (p 0.28) and is under 0.25 (p at or above 0.62). The two-row `cells_legal_mask.csv` (the one-seed page) has mask on 13 and mask off 4 of 75,
both under either line.

rewards2 (`cells_rewards2.csv`): far-sighted warm REINFORCE 21 of 75 (0.280; p 0.31 at or above 0.25, was p 0.08
against 0.207); the imitation control 10 of 75 (0.133) in both blocks; shaped warm REINFORCE 13 (0.173); every
other cell 0 to 3 of 75.

baseline_lessons (`cells_baseline_lessons.csv`): imitation 10, warm REINFORCE 10, cold PPO 6, warm PPO 4, cold
REINFORCE 0 of 75; the control's 0.133 is under 0.25 at p 0.01 (was under 0.207 at p 0.07).

archetypes (`cells_archetypes.csv`): coward field 6 of 75 (0.080), brawler field 0; both under either line.

### 4.6 Statements that change sign or grade

| statement | as published | corrected |
| --- | --- | --- |
| batch64 teams "first at or above the population chance line", pooled 0.25 against 0.207, p 0.04 | above the line | exactly at the line (p 0.52 / 0.53; interval 0.202 to 0.303); the "p 0.04" goes |
| experiment 5 "two exceptions" above the line (0.28, p 0.08; 0.213) | two, neither significant | one (0.28, 21 of 75, p 0.31); 0.213 is under the line |
| legal_on_s19 team 0.240 | above the line | under the line |
| batch_e32 team 0.213 "just above" the line | above | under |
| frontier no_damage_s21 warm PPO 0.240 | above (not stated on the page) | under |
| seed-19 imitation control 0.213 (RETRO_BEHAVIOUR's "0.13 to 0.21 by seed") | above | under |
| frontier "every team under the line" | true at 0.207 | true at 0.25 and stronger: every pooled setting is under it at p 0.006 or less |
| "no six-copy team significantly above the population chance line" (docs/results/README.md line 33) | true | true |
| F-063 grade | preliminary (for the batch64 exception) | see 5.2 |
| F-062 grade | supported | unchanged (it already used 0.25) |

Nothing that was called significant becomes non-significant or the reverse: no population-tournament comparison on
any page reached a significance claim in either direction, and the one p-value quoted as evidence (0.04) was for a
"first at or above" reading rather than a significance claim.

## 5. Draft texts

### 5.1 FINDINGS.md, F-062 (replace the annotation)

Keep the entry as it stands (type inference, grade supported; its numbers already read "six copies among 24 equal
tributes would win 0.25") and replace the 2026-12-07 annotation with:

> - Erratum (<date>): the population tournament's chance line is 6/24 = 0.25, confirmed in
>   `hunger_games/research/comparison.py` (`_play_tournament`, `learner_ids(config.num_players, learners)`,
>   `num_players` 24 in every run's `config.json`). This entry's 0.25 was already the right line; the published
>   pages that said 0.207 are corrected (`designs/ERRATUM_POPULATION_CHANCE.md`). Grade unchanged.

### 5.2 FINDINGS.md, F-063 (rewrite)

> ### F-063 Six copies of no solo champion beat the voting brain; the batch64 teams are the first at the line
> - Type: measurement. Grade: supported (188 champion rows of experiments 5 and 5b; four seeds for the batch64
>   statement).
> - Experiment 5 and 5b; `docs/results/frontier/paper.md` 3.10; `docs/results/frontier/cells_frontier.csv`,
>   `docs/results/batch64/cells_batch64.csv` (pop_win 0.28, 0.20, 0.24, 0.28); `designs/ERRATUM_POPULATION_CHANCE.md`
>   section 4.
> - Numbers: the chance line for six copies among 18 voters in the 24-tribute field is 6/24 = 0.25. 185 of 188
>   champion rows are under it; the three at 0.28 (21 of 75: batch64 seeds 16 and 21, warm REINFORCE under the
>   far-sighted reward) each have p 0.31. Every frontier setting pooled over four seeds is under the line (the
>   highest, warm PPO without the injury penalty, 56 of 300, p 0.006; the imitation control 54 of 300, 0.18, p 0.002).
>   The batch64 teams pooled are 75 of 300, 0.25 (interval 0.202 to 0.303): exactly the line, neither above nor below.
> - Limitations: the population rate is a team capture rate (F-065); six copies share one network and one field, so
>   the 75 games of a cell are not 75 independent trials of one copy; the crowding explanation is speculation
>   (THEORY_NOTES.md 1.13).
> - History: first published against a 0.207 line ("six copies among 29"), which was the six-copy lesson's line
>   (23 opponents plus 6 copies) carried onto the tournament by hand; corrected <date>. Under 0.207 the batch64 teams
>   read as "the first at or above the line, p 0.04" and two experiment-5 teams as exceptions; neither reading
>   survives the correct line.
> - Bears on: RQ-059, RQ-015, H-082.

### 5.3 README.md claims table (lines 227 and 228)

The two replacement rows are in 3.17. Nothing else in the table mentions the population line.

### 5.4 CHANGELOG.md, under Unreleased, Fixed

> ### Fixed
> - The population tournament's chance line on the results pages. The pages of experiments 5 and 5b, the README's
>   claims table and F-063 stated it as 6 in 29 (0.207), "six copies among 23 voters" (F-062 already read 0.25); the tournament seats
>   the six copies in the ordinary 24-tribute field (`_play_tournament`, `learner_ids(config.num_players, 6)`;
>   `num_players` 24 in every run), so they play 18 voters and the line is 6 in 24 (0.25). 0.207 is the line of the
>   six-copy beat-23 lesson of experiments 1 to 4 (23 opponents plus 6 copies), carried onto the tournament by hand.
>   Consequences, from the committed `cells_*.csv`: 185 of 188 teams are under the corrected line (the three at
>   0.28 each have p 0.31); the batch64 teams' pooled 75 of 300 is exactly the line rather than "the first at or
>   above it, p 0.04"; experiment 5 has one non-significant team above the line, not two. No population rate, solo
>   result, promotion, criterion or retention number changes. Found in the experiment-7 design review
>   (RESEARCH_DECISIONS.md 2026-12-07 late; TD-071); the dated erratum note sits at the top of each corrected page.

## 6. What does not change, and why

- **The population rates themselves.** `population_win_rate` is a measured share of 75 games; the roster was 24 in
  every run (every `config.json`), so the games were played as the pages say they were played, only the line drawn
  next to them was wrong.
- **Every solo result.** The solo tournament is one champion among 23 voters in the same 24 field; its line, 1 in 24,
  has been right on every page. The solo p-values, intervals, Fisher tests against the control and Bonferroni lines
  (frontier paper 3.3 to 3.8, batch64 "37 of 300") are untouched.
- **Promotions and the criterion.** Since 0.10.0 every lesson and the criterion play one learner (`learners_per_game`
  1), and their chance is computed by the code (`luck_chance(final_opponents, learners)` in `comparison.py`, line 402;
  `significant_wins`) from the real roster, never by hand. Under 0.10.0 to 0.10.3 the beat-23 lesson's null rate was
  `luck_chance(23, 1)` = 1/24 for one learner (the bar was twice it, 2/24, in 0.10.0, CHANGELOG.md line 736, and a
  one-percent significance test on it from 0.10.1, lines 698 to 710), and before 0.10.0 the six-copy lesson's 0.207 was right because the
  lesson roster was 23 plus 6 (`stage_config`). No ledger, window, batch or forced-promotion count moves.
- **The retention panel.** `retention.py` seats `learner_ids(config.num_players, learners)` with one learner; its
  numbers never mention the population line.
- **Experiments 1 to 4.** Their six-copy tournaments were also played in the 24 field (`v0.9.0`, `run_tournament`,
  line 383). Their pages do not state a chance line for the tournament (checked: `full_methods/paper.md`,
  `lessons_methods/paper.md`, `growth_fixed/paper.md` and README), and F-062 reads them against 0.25 already.
- **The experiment-6 campaign.** 6A is running under frozen manifests with `population_tournament_learners` 6 in a
  24 field (`designs/EXP6_CONTROL_REUSE.md`, row 52); its stage pages will state 0.25 from the start
  (`designs/EXP6_DESIGN.md` line 367 already does). control_s22's 0.213 (16 of 75, COMPUTE_BUDGET.md line 185) is
  under 0.25; the pilot ran no population tournament (COMPUTE_BUDGET.md line 45; `designs/EXP6_CONTROL_REUSE.md`
  row 52).
- **F-020's "0.207 rate".** That is the six-copy lesson window of experiment 2, where the roster was 29. It is correct
  and stays.

## 7. Limitations of this proposal

- The win counts are recovered from three-decimal rates in the committed CSVs, not read from `summary.json`; the
  recovery is exact for 75 games (section 4), but the owner may prefer to confirm one cell against its run folder's
  `results.csv` (`population_win_rate`) before applying.
- The "at or below" tests treat the 75 games of a team as independent Bernoulli trials at 0.25. They are not quite:
  one network plays six seats and the games share the seeds 50000 to 50074 across every champion (so the champions'
  rates are paired on a common panel, not independent of each other). The p-values are the same kind the pages
  already quote and are offered on the same footing.
- The frontier's imitation control appears eleven times per seed in `cells_frontier.csv`; pooled statements use its
  four distinct champions (300 games), not 3,300.

## 8. Review

Independent review of 2026-12-08. Verdict: the code reading, the recomputation and the regrades stand; five
medium findings corrected wording and provenance, none changed a number in section 4. Every fix is applied; no
finding was declined.

Fixes applied:

1. Section 6, promotions bullet: 1/24 was the beat-23 lesson's null rate, not its bar (the bar was 2/24 in 0.10.0,
   CHANGELOG.md line 736, and a one-percent significance test from 0.10.1, lines 698 to 710). The bullet's
   conclusion, that the lessons never used 0.207 by hand, is unchanged.
2. Section 5.4 CHANGELOG draft and section 3.18: F-062 never stated 0.207 (FINDINGS.md lines 619 to 620 read 0.25;
   only its annotation mentions 0.207), so the Fixed line names F-063 alone and notes F-062 already read 0.25.
3. Section 6, experiment-6 bullet: the pilot arm ran no population tournament (COMPUTE_BUDGET.md line 45,
   EXP6_CONTROL_REUSE.md row 52); the 0.213 is control_s22's only.
4. Section 3.18: the pattern search also hits THEORY_NOTES.md 205 and 493, RESEARCH_QUESTIONS.yaml 1699 and 1757,
   EXP7_DESIGN.md 51, RESEARCH_STATUS.md 37, LITERATURE_REVIEW_ADDENDUM.md 347 and TECHNICAL_DEBT.md 90, now listed
   to rewrite; EXP7_DESIGN.md 241 to 243, 521, 525, 710 and RESEARCH_DECISIONS.md 2026-12-07 are listed as history
   that stays.
5. Section 2: the 219 `config.json` files at 29 are the per-run lesson configs of every experiment-1-to-4 run
   folder (80 folders, 2026-09-03 to 2026-09-28; 183 under `runs/`, 36 under `runs_first_budget/`; recounted
   2026-12-08 with `grep -rl '"num_players": 29' results --include=config.json`), not only the two September
   folders first named. The conclusion that no tournament or retention run used 29 is unchanged.

Findings declined: none.
