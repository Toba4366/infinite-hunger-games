# Erratum, 2026-12-11: the population tournament's chance line is 0.25, not 0.207

**Status.** Approved by the owner (`docs/research/program/RESEARCH_DECISIONS.md`, 2026-12-11, item 4) and applied
on 2026-12-11 by an independent correction agent, to be reviewed separately before it is committed. This page is the
transparent record the owner asked for: what was wrong, where it came from, every document and finding it touched,
the original and corrected claims side by side, the methodology the corrected claims rest on, what the correction
does to the broader conclusions, the commits, and how to reproduce every number. The proposal it applies is
[docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md](../research/program/designs/ERRATUM_POPULATION_CHANCE.md)
(code reading, recomputation, draft texts, independent review of 2026-12-08), and the run-level regrades applied in
the same change come from
[docs/research/program/analyses/RETRO_RUN_LEVEL_TESTS.md](../research/program/analyses/RETRO_RUN_LEVEL_TESTS.md)
section 5 (TD-036).

Evidence grade of this page: the code reading and every recomputed figure are **measurement** (deterministic readings
of committed code and committed CSV files). The account of how the wrong line was written is **inference** from the
commit history. The consequences in section 6 are the lead's reading of those measurements.

## 1. What was wrong, in one paragraph

The population tournament seats six copies of a champion in the ordinary 24-tribute field. The other 18 tributes are
voting brains, and a copy's team wins 6 of 24 games by luck: the chance line is 0.25. Eleven published pages, the
README's claims table and one FINDINGS entry stated the line as 6 in 29 (0.207), "six copies among 23 voters" or
"among 29". That figure is the chance line of a different game: the six-copy beat-23 **lesson** of experiments 1
to 4, where six learner copies were added to 23 opponents and the roster was 29. The tournament never used that
roster. The population rates themselves were measured correctly; only the line drawn beside them was wrong.

## 2. Source of the error

Two rosters have to be kept apart.

- **The six-copy beat-23 lesson (experiments 1 to 4; 29 tributes).** A lesson's roster is the learner count plus
  the stage's opponents (`stage_config` in `hunger_games/training/common.py`, line 397: `players = min(learners if
  stage.learners is None else stage.learners, 24) + stage.opponents`). With six copies and 23 opponents that is 29 tributes, and a copy's team wins 6 in 29 = 0.207 of
  games by luck (`luck_chance(23, 6)`). The 0.10.0 changelog entry and F-020 use this figure for the lesson, and
  both are right. Under `results/`, the per-lesson configs (`runs/*/config.json` and `runs_first_budget/*/config.json`)
  of the 80 experiment-1-to-4 folders record 29 in the 219 files of the six-copy beat-23 lesson and smaller rosters
  for the other lessons (1, 2, 4, 6, 7, 8, 9, 12, 13, 17 and 24: the solo stages and the six copies with fewer
  opponents); the run-level `config.json` of every folder records 24. Those 219 lesson files are the only place a
  29-tribute field has ever existed.
- **The population tournament (every experiment; 24 tributes).** `_play_tournament` in
  `hunger_games/research/comparison.py` builds the game from the run's base configuration and calls
  `learner_ids(config.num_players, learners)`; `learner_ids` in `hunger_games/training/common.py` picks the learner
  seats out of `num_players` and does not grow the roster. `run_tournament` calls it twice per champion, once with
  one learner (the solo tournament, 23 voters, chance 1 in 24) and once with six (the population tournament, 18
  voters, chance 6 in 24 = 0.25, `luck_chance(18, 6)`). `num_players` is 24 in every run-level `config.json` under
  `docs/results/` (159 files, one value) and in every tournament run under `results/`. The retention panel seats its
  learner the same way. The tournament has seated copies this way since before the solo benchmark existed (tag
  `v0.9.0`).

How the lesson's figure reached the tournament pages (inference): nothing in the code ever computed the population
tournament's line; the pages state it by hand. `git log -S"0.207" -- docs/results` places its first appearance on a
results page at commit c860e18 (2026-10-29, the experiment-5 write-up: the fifth paper and six run pages) and its
repetition at c640ef0 (2026-11-23, the experiment-5b write-up). The figure was carried from the six-copy lesson onto
the six-copy tournament by analogy, and from the first page onto each later page by copy. The discrepancy was found in
the experiment-7 design review (`designs/EXP7_DESIGN.md` section 2.1; RESEARCH_DECISIONS.md 2026-12-07 late;
TD-071).

## 3. Affected documents and findings

Every file this correction changed, with what changed in it. No file under `results/` and no `cells_*.csv` was
touched; the pages' population rates are unchanged.

| File | Change |
| --- | --- |
| `docs/results/frontier/README.md` | erratum note; 2 sentences (the tournament description; the population paragraph) |
| `docs/results/frontier/paper.md` | erratum note; 5 sentences (sections on the tournaments, the criterion passes, rewards2, the population result, batch64) |
| `docs/results/batch64/README.md` | erratum note; 2 sentences (the chance line; the six-copy paragraph) |
| `docs/results/batch_size/README.md` | erratum note; 2 sentences (the chance line; the 0.213 and 0.173 teams) |
| `docs/results/bar_ablation/README.md` | erratum note; 1 sentence (the chance line) |
| `docs/results/legal_mask/README.md` | erratum note; 1 sentence (the chance line) |
| `docs/results/rewards2/README.md` | erratum note; 2 sentences (the chance line; the far-sighted warm REINFORCE team) |
| `docs/results/baseline_lessons/README.md` | erratum note; 2 sentences (the chance line; the control's team) |
| `docs/results/archetypes/README.md` | erratum note; 1 sentence (the chance line) |
| `docs/results/README.md` | erratum note; 2 index rows (rewards2; batch64) |
| `README.md` | 2 claims-table rows ("Six copies of no champion beat the voting brain"; "Sixty-four games per update is the project's best cold setting") |
| `docs/research/program/FINDINGS.md` | F-063 rewritten (grade preliminary to supported); F-062's annotation replaced (grade unchanged); F-018, F-047 and F-060 regraded at the run level; the original text of each kept under "Original" |
| `CHANGELOG.md` | one line under Unreleased, Fixed |
| `docs/results/ERRATUM_2026-12.md` | this page |

Program documents that still carry the old line or an "erratum pending" hedge and are the lead's to rewrite after
this package is reviewed (listed in `designs/ERRATUM_POPULATION_CHANCE.md` section 3.18): `THEORY_NOTES.md` (lines
205, 213, 493), `RESEARCH_HISTORY.md` (line 278), `analyses/RETRO_BEHAVIOUR.md` (the table cut at 0.207) and its
script `retro_behaviour.py` (the 0.207 axis line), `RESEARCH_QUESTIONS.yaml` (lines 1694, 1699, 1757),
`designs/EXP7_DESIGN.md` (line 51), `RESEARCH_STATUS.md`, `LITERATURE_REVIEW_ADDENDUM.md`, `TECHNICAL_DEBT.yaml`
and `.md` (TD-071 closes with this date), `OPEN_QUESTIONS.md`. F-069's proposed Limitations edit
(`RETRO_RUN_LEVEL_TESTS.md` section 5) was not in this task and is also left to the lead.

## 4. Original and corrected claims, side by side

Every p-value is an exact binomial tail unless it says otherwise; "above" means P(X >= k) under the line, the
direction the pages used, and "under" means P(X <= k). Win counts are `round(pop_win x 75)` from the committed
`cells_*.csv`, which is exact because 1/75 is wider than the three-decimal rounding.

| Where | Original | Corrected |
| --- | --- | --- |
| Every page: the line | 6 in 29 = 0.207, "six copies among 23 voters" or "among 29" | 6 in 24 = 0.25, six copies among 18 voters in the 24-tribute field |
| frontier README, paper 3.10, README claims row: experiment 5's exceptions | "all under the chance line" with two non-significant exceptions: warm REINFORCE far-sighted 0.28 (p 0.08) and cold PPO at 32 games 0.213 | all under the line with one exception that is not significant: warm REINFORCE far-sighted 0.28 (21 of 75, p 0.31); 0.213 (16 of 75) is under 0.25 |
| frontier README: the PPO settings | "all under the chance line" | still all under it, and significantly: the highest pooled setting, warm PPO without the injury penalty, 56 of 300 is under 0.25 at p 0.006; the imitation control 54 of 300 (0.18) at p 0.002 |
| batch64 README, paper 5, README claims row, docs/results index: the batch64 teams | "the first at or above the population chance line", 75 of 300 = 0.25 against 0.207, p 0.04 uncorrected | 75 of 300 = 0.25, exactly the 6-in-24 line (p 0.52 at or above, p 0.53 at or below; exact 95% interval 0.202 to 0.303), "the first teams not under it"; the p 0.04 goes |
| batch64 README: experiment 5 | "Every six-copy team in experiment 5 was under the line but two, neither significantly" | "under the line but one, warm REINFORCE under the far-sighted reward at 0.28 (p 0.31)" |
| batch_size README: the 32- and 64-game teams | 0.213 "just above" the line and 0.173, against 0.207 | 0.213 and 0.173, both under 0.25 |
| rewards2 README, paper 3.4: far-sighted warm REINFORCE | "the only one above the 0.207 chance line (21 of 75, p 0.08)" | "the only one above the 0.25 chance line (21 of 75, p 0.31)" |
| baseline_lessons README: the control | 0.133 "under the 0.207 chance line" | 0.133 under the 0.25 line (10 of 75, p 0.01) |
| F-063 | grade preliminary (for the batch64 exception); "every experiment-5 team under the 6-in-29 line except [two]; batch64 teams 75 of 300, 0.25, p 0.04 uncorrected" | grade supported; 185 of 188 champion rows under 0.25, the three at 0.28 each p 0.31; the batch64 teams pooled exactly at the line |
| F-062 | already read 0.25; carried an "erratum pending" annotation | unchanged; annotation closed |

The p 0.08 and p 0.04 the pages quoted were correct arithmetic for the wrong line (21 of 75 against 0.207 gives
0.081; 75 of 300 against 0.207 gives 0.041). Nothing that was called significant becomes non-significant or the
reverse: no population comparison on any page had reached a significance claim in either direction.

## 5. The corrected statistical methodology

**Units.** The charter's experimental unit is the independent training run, not the game. One trained policy plays
all 75 games of a tournament, and six copies of it share one network and one field, so a cell's 75 population games
are 75 looks at one champion, not 75 independent draws. The pooled binomial tests the pages quote (and this page
quotes beside them) treat games as independent and are therefore anti-conservative whenever champions differ more
than binomial sampling allows. That is the problem TD-036 names.

**What this erratum changes and what it does not.** The chance-line correction moves only the null rate of the
pooled binomials from 0.207 to 0.25; the tests are the same kind the pages already used and are offered on the same
footing (exact binomial tails, exact Clopper-Pearson 95% intervals). The run-level regrades of F-018, F-047 and
F-060 are a separate correction, applied in the same change, that redoes the experiment-5 and 5b tests with the run
as the unit: one-sample and paired t on four runs (3 df), exact sign-flip permutation and Wilcoxon (which cannot go
below p 0.125 two-sided with four pairs), Welch and Mann-Whitney for unpaired groups, a dispersion check (phi =
Pearson chi-square over df; 1 is binomial) and quasi-binomial and beta-binomial corrections of the pooled tests.
Every published figure the retro corrects was reproduced first (5.4e-9, 0.001036, 0.001095, 7.2e-5, 0.1491, 0.0405).

**Tests used on this page.** For a single 75-game team against the line: exact binomial, one-sided in the direction
stated. For pooled teams: exact binomial on the summed wins, with the caveat above; where the retro gives a run-level
figure it is quoted alongside (the batch64 teams against 0.25: t p 1.0, mean exactly 18.75 of 75). Dispersion within
the four-run groups of experiments 5 and 5b is at or under binomial everywhere except the legality block (phi 4.7 and
4.1), so the pooled population p-values quoted here are not shown to be inflated by the data; they are shown to rest
on four champions.

## 6. Consequences for the broader conclusions

**Strengthens.** "Six copies of no champion beat the voting brain" (F-063, the README claims row, frontier paper 3.10).
The higher line puts more distance under every team: 185 of 188 champion rows are under 0.25 (18 of 188 were at or
above 0.207); every frontier setting pooled over four seeds is under the line at p 0.006 or less; the imitation
control's teams are under it at p 0.002; the baseline_lessons control at p 0.01. F-063 goes from preliminary to
supported.

**Weakens.** The batch64 teams' population result. "The first at or above the population chance line, p 0.04" becomes
"exactly at the line": 75 of 300, interval 0.202 to 0.303, and at the run level t p 1.0 against 0.25. The batch64 teams
are still the only cold teams not under the line, and they are 12.4 of 75 above the frontier's 44 cold teams (Welch
p 0.001, every batch64 team above every frontier cold team; exploratory, because the comparison crosses the 0.10/0.11
rule change, TD-039), but the page can no longer say they beat chance.

**Falls.** The "two exceptions" of experiment 5. Cold PPO at 32 games per update (16 of 75, 0.213) is under 0.25, and
warm REINFORCE under the far-sighted reward (21 of 75, 0.28) is a p 0.31 tail, not a p 0.08 one. legal_on_s19 (18 of
75, 0.240), frontier no_damage_s21 warm PPO (18 of 75) and the seed-19 imitation control (16 of 75), which were above
0.207 without being named as exceptions on any page, are under 0.25.

**Unchanged, and in which direction nothing moves.** No solo result (the solo line, 1 in 24, was right on every page;
every solo p-value, interval, Fisher test and Bonferroni line stands). No promotion, window, confirmation batch or
criterion pass (since 0.10.0 the lessons play one learner and compute their chance from the real roster in code;
before 0.10.0 the six-copy lesson's 0.207 was right because its roster was 29). No retention-panel number. No
population **rate**: the games were played in the 24 field as the pages describe them. Experiments 1 to 4 state no
tournament chance line on their pages, and F-062 already read them against 0.25. The experiment-6 campaign states 0.25
from the start (`designs/EXP6_DESIGN.md`).

**The run-level regrades applied alongside.** F-018 keeps "best cold setting at four seeds" (Mann-Whitney p 0.005
against the frontier's 44 cold runs) and its grade; its pooled p 0.0011 against the control and p 0.001 against the
0.072 null are kept and labelled game-level figures (run level 0.02 to 0.06 and 0.09). F-047 keeps its direction (all
twelve champions above chance) and "none beats the control"; "after Bonferroni" holds only at the game level
(run-level corrected p 0.23, 0.82, 1.0). F-060's headline stands; its "mask-on p 0.0004 against chance" becomes
p 0.035 to 0.29 depending on the correction, because the legality block is the one place with real overdispersion.
No grade moves to contradicted.

## 7. The three distinctions the owner asked for

The owner required that observed-above-chance, statistically-supported-above-chance and aggregate performance be kept
apart. Applied to the three teams at 21 of 75 (batch64 seeds 16 and 21; warm REINFORCE under the far-sighted reward):

1. **Observed above the benchmark.** Each won 21 of 75 (0.280) against a line of 18.75 of 75 (0.25). That is an
   observation about three tournaments, and it is true.
2. **Not statistically supported.** Against 0.25 each has a one-sided exact binomial p of 0.31; the smallest tail among
   all 188 champion rows is 0.31. If every team were at chance, about half the rows (P(X >= 19 of 75) = 0.518 under
   0.25, so roughly 97 of 188) would sit above the line; three is far fewer, which is why the program-wide reading in
   section 6 is "under the line". Each of the three is well inside the null's central mass (one-sided p 0.31). No
   team is statistically above the line.
3. **The aggregate of independently trained policies sits exactly on the line.** The four batch64 champions are four
   independently trained policies (seeds 16, 19, 20, 21). Pooled they won 75 of 300 = 0.25, the line to three
   decimals, interval 0.202 to 0.303; at the run level the mean is exactly 18.75 of 75 (t p 1.0). This is an aggregate
   statement about a setting, not about any one team, and it says the setting's teams are at chance as a group.

The corrected language, used on every page this correction touched: **no team is statistically above the line;
three of 188 are observed above it; the batch64 teams pooled sit exactly on it.** No page now says that every team is
under the line while three teams are at 0.28; where a page's scope is experiment 5 alone (the frontier pages, the
claims row that cites the fifth paper) it names its one observed exception and the README's claims row carries the
program-wide statement.

## 8. Affected tables and figures

- `README.md`, the claims table: two rows (section 3).
- `docs/results/README.md`, the index table: the rewards2 and batch64 rows.
- `docs/results/*/cells_*.csv`, `frontier/pooled.csv`, `frontier/pooled_tests.csv`: **not changed**; they hold
  rates and solo tests, not the population line.
- Figures under `docs/results/`: none draws the population chance line. `batch64/by_seed.png` and
  `frontier/by_setting.png` plot solo wins with the solo line (3 of 75) only; checked 2026-12-11.
- `docs/research/program/analyses/scripts/retro_behaviour/retro_behaviour.py` draws a 0.207 axis line and
  `analyses/RETRO_BEHAVIOUR.md` cuts a table at 0.207; both are the lead's to redo (section 3).

## 9. Commits

| Commit | Date | What |
| --- | --- | --- |
| c860e18 | 2026-10-29 | `docs(results): experiment 5 written up, the fifth paper and six run pages`: first appearance of 0.207 on a results page |
| c640ef0 | 2026-11-23 | `docs(results): experiment 5b written up, the follow-ups on the 0.11 rules`: the line repeated on the batch64, bar_ablation and legal_mask pages and in the README claims row |
| 08be68c | 2026-12-11 | this correction, after independent review (the record itself and the round-3 designs follow in the next commit) |

## 10. Reproduction

Everything on this page comes from committed files. From the repository root:

```bash
# The run-level reanalysis (TD-036): rewrites run_level_tests.csv and runs.csv next to the script, 243 test rows.
MPLBACKEND=Agg python docs/research/program/analyses/scripts/retro_run_level/run_level_tests.py

# The chance-line recomputation (the erratum's section 4): 188 champion rows, the three above 0.25, and the tails.
python - <<'EOF'
import pandas as pd
from scipy.stats import binom, beta
R = "docs/results/"
files = ["frontier/cells_frontier.csv", "frontier/cells_frontier_s22.csv", "batch64/cells_batch64.csv",
         "batch_size/cells_batch_size.csv", "bar_ablation/cells_bar_ablation.csv", "legal_mask/cells_legal_mask.csv",
         "legal_mask/cells_legal_mask_seeds.csv", "rewards2/cells_rewards2.csv",
         "baseline_lessons/cells_baseline_lessons.csv", "archetypes/cells_archetypes.csv"]
rows = pd.concat([pd.read_csv(R + f).assign(src=f) for f in files], ignore_index=True)
rows["k"] = (rows.pop_win * 75).round().astype(int)
print(len(rows), "rows;", (rows.pop_win > 0.25).sum(), "above 0.25;", (rows.pop_win >= 0.207).sum(), "at or above 0.207")
print(rows[rows.pop_win > 0.25][["src", "run", "variant", "k"]])
print("21 of 75 at or above 0.25: p", round(binom.sf(20, 75, 0.25), 3), "; against 0.207:", round(binom.sf(20, 75, 6 / 29), 3))
print("75 of 300 at or above 0.25: p", round(binom.sf(74, 300, 0.25), 3), "; at or below:", round(binom.cdf(75, 300, 0.25), 3))
print("75 of 300 exact 95% interval:", round(beta.ppf(0.025, 75, 226), 3), round(beta.ppf(0.975, 76, 225), 3))
print("56 of 300 at or below 0.25: p", round(binom.cdf(56, 300, 0.25), 4), "; 54 of 300:", round(binom.cdf(54, 300, 0.25), 4))
print("10 of 75 at or below 0.25: p", round(binom.cdf(10, 75, 0.25), 3))
EOF

# The code reading.
grep -n "learner_ids(config.num_players" hunger_games/research/comparison.py hunger_games/training/retention.py
grep -n "def learner_ids\|def luck_chance\|stage.opponents" hunger_games/training/common.py
find docs/results -name config.json -exec grep -h '"num_players"' {} + | sort | uniq -c   # 159 files, all 24
```

Expected output of the recomputation, as run on 2026-12-11 (pandas 1.5.3, scipy 1.16.2): 188 rows; 3 above 0.25
(batch64_s16, batch64_s21, rewards2_farsighted reinforce_warm, each k 21); 18 at or above 0.207; p 0.314 and 0.081;
p 0.522 and 0.531; interval 0.202 to 0.303; p 0.0057 and 0.0024; p 0.010.

## 11. Limits of this record

- The win counts are recovered from three-decimal rates in the committed CSVs rather than read from each run folder's
  `results.csv`; the recovery is exact at 75 games, and the owner may confirm any cell against its run folder.
- The one-sided binomial tails treat a team's 75 games as independent trials at 0.25; they are not quite (one network
  plays six seats; every champion plays the same seeds 50000 to 50074), which is the pooled-test problem of section 5.
  The run-level figures quoted beside them are the honest ones and are weak for a different reason: four runs.
- The experiment-6 cells now running will report their population tournaments against 0.25 from the start; this page
  does not anticipate them.

## 12. Review

**Date.** 2026-12-11, independent review of the applied package (README.md, CHANGELOG.md, FINDINGS.md F-018, F-047,
F-060, F-062, F-063 and their annotations, and this page), applied by an editor agent in a separate pass.

**Verdict.** Accepted with two corrections, both on this page; no other file in the package needed a change. The
code reading (section 2), the side-by-side table (section 4), the methodology (section 5), the consequences
(section 6) and the reproduction block (section 10) were checked against the figures recomputed on 2026-12-11 and
stand.

**Fixes applied.**

1. Section 7, item 2 (high). The sentence "Three rows at or above the line out of 188 is also what the line itself
   predicts for teams at chance" stated the wrong expectation. Under the null of 0.25 per team over 75 games,
   P(X >= 19) = 0.518 (`scipy.stats.binom.sf(18, 75, 0.25)`), so if every team were at chance about 97 of the 188
   rows would sit above the line; three is far fewer, which is the "Strengthens" point of section 6, not a
   consequence of the line. The sentence was replaced with the correct expectation; the conclusion "No team is
   statistically above the line" is kept.
2. Section 2, first bullet (medium). The bullet said every `runs/*/config.json` of the 80 experiment-1-to-4 folders
   records 29. A read-only grep of `results/*/runs/*/config.json` and `results/*/runs_first_budget/*/config.json`
   on 2026-12-11 gives 29 in 219 files and 1, 2, 4, 6, 7, 8, 9, 12, 13, 17 or 24 in the rest (the smaller lessons
   and the solo stages); the 188 run-level `results/*/config.json` all say 24. The bullet was reworded to match the
   design document (`designs/ERRATUM_POPULATION_CHANCE.md`, section 2 and review item 5). The conclusion that 29 is
   the beat-23 lesson's roster and never the tournament's is unaffected.

**Declined.** None.

**Evidence grade of this section.** Measurement: both figures are deterministic readings of committed CSV files,
of `results/` configs (read only) and of a binomial tail.

Published to the public repository by the owner on 2026-12-11 (`git push origin main`, 02d787b..dc5496f).
