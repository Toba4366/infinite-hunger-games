# Design: chance benchmarks derived from configuration

Prepared 2026-12-11 by the engineering-design lane for the owner's decision item 6 of 2026-12-11
(RESEARCH_DECISIONS.md: "Chance benchmarks are to be derived from configuration and propagated programmatically,
with regression tests for other field sizes and copy counts; no silent change to promotion rules"). It builds on
[ERRATUM_POPULATION_CHANCE.md](ERRATUM_POPULATION_CHANCE.md) (the erratum, item 4) and on section 2.1 of
[EXP7_DESIGN.md](EXP7_DESIGN.md) (the three measures and their three chance rates).

**Evidence grade of this document: design.** Section 2 (the inventory) is a reading of committed code and pages at
main f4d2d63, which anyone can repeat with the grep commands in section 2.5; the numbers in sections 4 and 7 were
computed with the functions in `hunger_games/training/common.py` as they stand. Everything from section 3 on is a
proposal. Nothing here has been applied: no file under `hunger_games/`, `experiments/` or `tests/` was edited, and
no file under `results/` was touched. Experiment 6B is running from this checkout, so the build plan in section 10
puts every code change on an isolated branch and merges it only when nothing is running.

## 1. The problem in one paragraph

A chance benchmark is the win rate a learner of no skill would reach by luck. The project has two of them that are
both right and look alike. A **lesson** seats the learner copies on top of the stage's opponents (`stage_config`:
roster = copies + opponents), so six copies on the beat-23 lesson play a 29-tribute game and win 6 in 29 (0.207) by
luck. A **tournament** seats the copies inside the ordinary 24-tribute field (`_play_tournament`: roster =
`num_players`, copies replace voters), so six copies play 18 voters and win 6 in 24 (0.25) by luck. The code computes
the first (the curriculum calls `luck_chance(stage.opponents, learners)`) and never computes the second: every
tournament chance line on every published page was typed by hand, and eleven pages typed the lesson's figure. The
fix is to compute the tournament's line from the same configuration the tournament is played from, write it next to
the win rates it is compared with, and draw it from that record rather than from memory.

## 2. Inventory: every place a chance threshold is computed or typed

"Convention" says which roster the number belongs to: **lesson** (copies plus opponents) or **tournament** (copies
inside a fixed field). "Source" says whether the value is derived from configuration at run time or hand-entered.
Line numbers are at main f4d2d63.

### 2.1 Code that computes a chance value (all correct for their convention)

| File and line | What it does | Formula | Source | Convention |
| --- | --- | --- | --- | --- |
| `hunger_games/training/common.py` 237 to 240, `luck_chance(opponents, learners)` | The one arithmetic core | `max(1, L) / (max(0, N) + max(1, L))` | derived from its arguments | lesson (its argument is an opponent count) |
| `common.py` 255 to 270, `significant_wins(games, chance, alpha)` | The count luck reaches with probability at most alpha | exact binomial tail | derived | either |
| `common.py` 285 to 302, `games_for_power(null_rate, target_rate, alpha, power)` | The batch size at which a target rate passes | exact binomial | derived | either |
| `common.py` 394 to 398, `stage_config` | The lesson roster | `players = min(learners, 24) + stage.opponents` | derived | lesson (the reason the lesson line is L/(N+L)) |
| `common.py` 886 to 898, `Curriculum.chance(stage)` | A win lesson's luck rate | `stage.chance` if set, else `luck_chance(stage.opponents, learners)` | derived | lesson |
| `common.py` 865 to 884, `Curriculum.needed(stage, games, alpha)` | The count a counted lesson must reach | `significant_wins(games, chance + margin, alpha)`, floored for hunt and loot | derived | lesson |
| `common.py` 808 and 818, `Curriculum.judge` | The bar recorded as `judged_bar` on every learning row | `bar = needed / games`; `last_judged = (metric, judged, bar)` | derived | lesson |
| `common.py` 223 to 229, `VOTING_BASELINE` | The non-win lessons' bars (survive 0.93, survive the rules 0.95, recover 1.0, hunt 1 passive 0.44, hunt 1 aggressive 0.25) | measured on 2026-10-02 over 100 seeded games | hand-entered constant from a measurement | lesson (not a chance line: the teacher's level) |
| `common.py` 232 to 236, `LOOT_CHANCE` | The loot lesson's luck rate, 0.42 | measured 42 of 100 seeded games, 2026-10-02 | hand-entered constant from a measurement | lesson (empirical random-policy rate) |
| `hunger_games/research/comparison.py` 389 to 430, `_criterion_for` | The win criterion's null rate | `final_opponents = curriculum.stages[-1].opponents` with a curriculum, else `config.num_players - learners`; `chance = luck_chance(final_opponents, learners) + margin` | derived | lesson with a curriculum; **tournament** without one (line 399 already uses the fixed-field convention) |
| `comparison.py` 417 and 418 | Window and confirmation counts | `significant_wins(games, chance, alpha)` | derived | follows `_criterion_for` |
| `comparison.py` 456, 538, 568, 670, 806 | `win_bars[name] = criteria[name]["rate"]`; `_window_passes`; `config.json["win_bars"]` and `["criteria"]` | the criterion as a rate and its arithmetic | derived | follows `_criterion_for` |
| `comparison.py` 791 and 1123 | Power warning and report sentence | `games_for_power(criteria["chance"], target_rate, alpha)` | derived | follows `_criterion_for` |
| `experiments/analyze_promotions.py` 57 to 67, `lesson_chance` | A lesson's luck rate for the promotion audit | `luck_chance(opponents, learners)` for wins, `stage.chance` otherwise | derived | lesson |
| `experiments/tournament_from_champions.py` 145 and 180 | The rebuild's `win_bar` column | `config.json["win_bars"][name]`, else `until_win_rate` | read from the run's record | follows `_criterion_for` |

### 2.2 Code that plays or reports a tournament and computes no chance value

| File and line | What it does | What is missing |
| --- | --- | --- |
| `comparison.py` 173 to 178, `ComparisonConfig.tournament_learners` (1) and `population_tournament_learners` (6) | The two copy counts | no chance field beside them |
| `comparison.py` 729 to 735, `_play_tournament(spec, learners)` | `config.num_players` field, `learner_ids(config.num_players, learners)`, seeds 50000 + i | the inputs of the line are all here; the line is not computed |
| `comparison.py` 737 to 749, `run_tournament` | Solo then population | no line |
| `comparison.py` 187 to 200, `summarise_tournament(results)` | `win_rate = mean(learner_won)`, score, survival, kills, games | no `chance`, no draw count |
| `comparison.py` 839 to 878, `table()` | `results.csv` columns `win_bar`, `tournament_win_rate`, `population_win_rate` and the rest | no `tournament_chance`, no `population_chance` column |
| `comparison.py` 880 to 893, `write()` | `summary.json` = `{"table", "tournament", "population_tournament", "learning"}` | no chance block |
| `comparison.py` 992 to 1010, `write()` | `plots.bars(...)` for `tournament_win_rate.png` and `population_win_rate.png` | no reference line on either figure |
| `comparison.py` 1036 to 1130, `report()` | The ranking table, the population table ("a game is won when any copy wins"), the criterion sentence | the criterion sentence states the null rate in words ("luck alone" or "luck plus a margin"); neither tournament table states its chance |
| `hunger_games/research/plots.py` 921 to 932, `bars(labels, values, title, ylabel, path)` | The bar chart used for every tournament figure | no `axhline`; there is no chance line anywhere in `plots.py` (`grep -n "axhline\|chance\|luck" hunger_games/research/plots.py` returns nothing) |
| `experiments/analyze_comparison.py` 127 to 138, `tournament_intervals`; 199 to 240, `draw_charts`; 241, `write_stats` | Wilson intervals per champion, `tournament_win_rate_ci.png` with error bars, `stats.md` | the interval chart has no chance line; `stats.md` has no chance row; the population tournament is not analysed at all |
| `hunger_games/training/retention.py` 56 to 64 | `learner_ids(config.num_players, learners)` with one learner; `win_rate = mean(learner_won)` | no chance (one learner in the field: 1/24 by the tournament convention) |
| `hunger_games/ui/app.py` 1449 to 1455 | "Load champion into the learner slots and watch": six starred slots, everyone else the voting brain | the dashboard has **no tournament display and no chance display**: `grep -n -i "tournament\|judged\|win_bar\|chance" hunger_games/ui/app.py hunger_games/ui/session.py` finds only `sponsor_gift_chance`. The CLI progress line (`comparison.py` 209) is the only live display of `judged` against `judged_bar` |

### 2.3 Hand-typed chance values on published and program pages

| File and line | Literal | Convention it uses | Right or wrong for the page's tournament |
| --- | --- | --- | --- |
| `docs/results/bar_ablation/README.md` 20; `legal_mask/README.md` 17; `rewards2/README.md` 25; `batch_size/README.md` 25 | "Chance is 3 of 75 solo wins and 0.207 of the population games." | 3 of 75: tournament, 1/24 (right; the exact expectation is 3.125). 0.207: lesson (wrong for the tournament) | solo right, population wrong; erratum 3.10 and 3.12 |
| `docs/results/batch_size/README.md` 39 | "came near the population chance line (0.213, just above it, and 0.173, against 0.207)" | lesson | wrong; erratum 3.11 |
| `docs/results/rewards2/README.md` 27 | "the only one above the 0.207 chance line (21 of 75, p 0.08)" | lesson | wrong; erratum 3.13 |
| `docs/results/batch64/README.md` 19 and 25 | "0.207 ... (six copies among 29)"; "first at or above the population chance line ... p 0.04" | lesson | wrong; erratum 3.8 and 3.9 |
| `docs/results/baseline_lessons/README.md` 24 and 26 | "0.207 of the population games (six copies among 29)"; "under the 0.207 chance line" | lesson | wrong; erratum 3.14 |
| `docs/results/archetypes/README.md` 22 | "3 of 75 for the solo champion and 0.207 for six copies" | lesson | wrong, and the archetype field's line is unknown in any case (EXP7_DESIGN.md line 279: the lines assume exchangeable tributes); erratum 3.15 |
| `docs/results/frontier/README.md` 12 and 91 | "six copies against 23 voters"; "6 in 29 games by luck (0.207)" | lesson | wrong; erratum 3.1 and 3.2 |
| `docs/results/frontier/paper.md` 25, 92, 100, 116, 175 | "chance 6 in 29"; "0.207"; "6-in-29 chance line"; "0.25 against the 0.207 chance line, p 0.04" | lesson | wrong; erratum 3.3 to 3.7 |
| `docs/results/README.md` 36 and 40 | "above chance (p 0.08)"; "0.25 against the 0.207 line" | lesson | wrong; erratum 3.16 |
| `README.md` 227 and 228 (claims table) | "6-in-29 chance line"; "against a chance line of 0.207" | lesson | wrong; erratum 3.17 |
| `docs/research/program/analyses/scripts/retro_behaviour/retro_behaviour.py` 369 and 370 | `ax.axvline(75 / 24, ..., label="solo chance 1/24")`; `ax.axhline(0.207, ..., label="population line 0.207")` | 369 tournament (right); 370 lesson (wrong) | the only chance line ever drawn on a figure in this repository, and it is hand-typed; erratum 3.18 |
| `docs/research/program/designs/EXP6_DESIGN.md` 367 | "chance 0.25, not 0.207" | tournament | right, hand-typed |
| `docs/research/program/designs/EXP7_DESIGN.md` 218 to 222 | "1/24 = 0.0417 (3.1 of 75)"; "K/24: 0.125 at 3, 0.25 at 6" | tournament | right, hand-typed |
| `CHANGELOG.md` 737 (0.10.0) | "six copies are held to 0.414" (twice 6/29) | lesson | right for the six-copy beat-23 lesson it describes |
| `FINDINGS.md` F-020 | "a 0.207 rate" per window | lesson | right (experiment 2's six-copy lesson window) |
| `FINDINGS.md` F-063, line 662 | "every experiment-5 team under the 6-in-29 line (0.207)"; "batch64 teams 75 of 300, 0.25, p 0.04 uncorrected" | lesson | wrong; erratum 5.2 rewrites F-063, and 5.1 replaces F-062's annotation (lines 622 to 637), which mentioned 0.207 while F-062's text already read 0.25 |
| Program documents, as erratum 3.18 lists them: `THEORY_NOTES.md` 205, 213, 493; `RESEARCH_HISTORY.md` 278; `analyses/RETRO_BEHAVIOUR.md` 36 to 38 and 278; `RESEARCH_QUESTIONS.yaml` 1694, 1699, 1757; `designs/EXP7_DESIGN.md` 51; `RESEARCH_STATUS.md` 37; `LITERATURE_REVIEW_ADDENDUM.md` 347; `TECHNICAL_DEBT.md` 90; `OPEN_QUESTIONS.md` 95; `TECHNICAL_DEBT.yaml` TD-071 | "documented 0.207 ... erratum pending"; "0.25 against the 0.207 line, p 0.04"; "six copies among 23 voters win 6 in 29" | lesson, most of them labelled as the documented value with the erratum pending | hedged rather than wrong where labelled, wrong where not (`RESEARCH_HISTORY.md` 278, `RESEARCH_QUESTIONS.yaml` 1694); each takes the rewrite and the date erratum 3.18 gives it. The grep in 2.5 hits every one; `EXP7_DESIGN.md` 241 to 243, 521, 525, 710 and `RESEARCH_DECISIONS.md` 2026-12-07 are history and stay |
| `tests/test_significance.py` 47 | `luck_chance(23, 6) == 6 / 29` | lesson | right: it tests the lesson convention and must stay |
| `tests/test_criterion.py` 111, 128, 129, 143, 210, 304 | `1 / 24`, `1 / 4` as the criterion's null | lesson with a curriculum (`beat 23`: 23 opponents, one learner) | right |

Counted by sentence, not by page: the results pages and `README.md` hold 22 hand-typed wrong sentences in eleven
files (erratum 3.1 to 3.17, every one in the table above), the analysis script one wrong line (erratum 3.18), and
the program documents the lines erratum 3.18 lists. The first draft of this section listed 20 of the 22 sentences
and section 9 said "nineteen"; the review of 2026-12-11 (section 12) added `batch_size/README.md` 39 and
`rewards2/README.md` 27, F-063 and the 3.18 documents.

No script generates the "Chance is" sentences: `grep -rn "Chance is\|chance line" experiments hunger_games
docs/research/program/analyses/scripts` returns nothing. The sentences on the results pages were written by hand in
each experiment's write-up (the erratum's section 2 traces 0.207 to commits c860e18 and c640ef0). The tables under
`docs/results/*/cells_*.csv` carry `pop_win` rates and no chance column, so a reader of the CSV alone has no line
to compare against.

### 2.4 What the inventory shows

1. One arithmetic core, `luck_chance`, serves every derived value; its argument is an opponent count. The two
   conventions differ only in how the opponent count is obtained: `stage.opponents` (lesson) or
   `num_players - copies` (tournament). `_criterion_for` line 399 already uses the second when there is no
   curriculum, so both conventions coexist in the code today.
2. The tournament computes no line at all. Every tournament line in the project is hand-typed, in prose, in one
   analysis script, and in two design pages. The 22 wrong sentences on eleven pages, the wrong script line and the two
   right design-page values have the same source: a person typing from memory.
3. The record of a run (`config.json`, `summary.json`, `results.csv`, `report.md`, the figures) holds the win rates
   and holds every input of the line (`base_config.num_players`, `tournament_learners`,
   `population_tournament_learners`) but not the line. A reader must compute it, and the pages show what happens
   when readers compute it from memory.
4. The dashboard displays no tournament, so there is nothing to propagate there today.
5. Draws exist and count as team losses: `Game.result` (`hunger_games/game.py` 549 and 550) sets `winner` to the
   sole survivor or `None`; the episode packaging (`hunger_games/training/reinforce.py` 452 and 461) sets each
   copy's `won` to `alive and len(alive_players) == 1` and `learner_won` to `any(won)`. A game with no sole
   survivor (a double death on the last day, or the day cap) gives every tribute `won` 0. Nothing records how many
   tournament games ended that way, so the pure L/N line is an upper bound on the equal-competence team rate by an
   unknown margin.

### 2.5 Reproducing the inventory

```
cd "<repository root>"
grep -rn "luck_chance\|win_bar\|significant_wins\|games_for_power\|judged_bar\|axhline" hunger_games experiments tests --include=*.py
grep -rn "Chance is\|chance line\|0\.207\|6 in 29\|6 in 24\|3 of 75" docs/results README.md docs/research/program --include=*.md
grep -rn "0\.207\|75 / 24" docs/research/program/analyses/scripts
```

## 3. Proposal: one configuration-derived function

### 3.1 Where it lives and what it is called

`hunger_games/training/common.py`, next to `luck_chance`, so the lesson and the tournament share one module and one
arithmetic core. Proposed name `tournament_chance`. It is a thin, named wrapper whose purpose is to make the roster
convention explicit at the call site: a reader who sees `tournament_chance(copies=6, num_players=24)` cannot
mistake it for `luck_chance(23, 6)`.

```python
def tournament_chance(copies: int, num_players: int, rule: str = "team", draw_rate: float = 0.0) -> float:
    """The share of tournament games a team of `copies` equal-competence copies, seated inside a `num_players`
    field, wins by luck alone.

    `rule` "team": a game is won when any copy is the victor (`learner_won`), so copies / num_players.
    `rule` "individual": the per-copy rate at K, the share of games one named copy wins, 1 / num_players under
    equal competence (`luck_chance(num_players - 1, 1)`: one tribute against the rest of the roster, the other
    K - 1 copies included). The standardised solo rate of EXP7_DESIGN.md 2.1 (one copy among 23 voters) is the
    K = 1 team case, `tournament_chance(1, num_players)`: the same number, 1 / num_players, from a different game.
    `draw_rate`: the share of games with no sole survivor (a draw or a wipe-out counts as a loss for everyone),
    which scales the line by (1 - draw_rate); 0 by default, the theoretical one-winner line.
    """
```

Proposed body: validate (`num_players >= 2`, `1 <= copies <= num_players`, `0 <= draw_rate <= 1`, `rule` in the two
names, else `ValueError`), then

```python
    if rule == "team":
        return (1.0 - draw_rate) * luck_chance(num_players - copies, copies)
    return (1.0 - draw_rate) * luck_chance(num_players - 1, 1)
```

The two branches differ in what counts as an opponent. Under "team" the K copies hold K tickets against N - K
voters, K / N. Under "individual" one copy holds one ticket against everyone else on the roster, the other K - 1
copies included, so its opponent count is N - 1 and its rate is 1 / N. The first draft of this section wrote the
individual branch as `luck_chance(num_players - copies, 1)`, which is 1 / (N - K + 1): at six copies in a 24 field
that is 1/19 = 0.0526 rather than 1/24 = 0.0417, and the team rate would be 4.75 times the individual rate rather
than 6 times, so regression test 2 of section 7 would have failed against it (corrected in the review of
2026-12-11, section 12). Calling `luck_chance` rather than dividing directly keeps a single formula in the codebase
and makes the identities `tournament_chance(K, N) == luck_chance(N - K, K)` and
`tournament_chance(K, N, "individual") == luck_chance(N - 1, 1) == 1 / N` tested facts rather than comments.

### 3.2 Assumptions, stated in the docstring and the docs page

- **Symmetric players.** Every tribute, copy or voter, is equally likely to be the sole survivor. This is the
  equal-competence null, the same assumption `luck_chance` makes. It holds exactly only if the copies are no better
  and no worse than the voters; it is what "beats chance" tests against.
- **One winner per decided game.** Wins are exclusive (EXP7_DESIGN.md 2.1), so the team rate is exactly K times
  the individual rate.
- **Draws as the rule says.** `learner_won` is False in a drawn game, so draws lower every team's observed rate
  below L/N by the draw share. The default line (`draw_rate` 0) is the theoretical one-winner benchmark and is an
  upper bound on the equal-competence team rate; the measured draw share, when recorded (section 5.1), gives the
  adjusted line, and the empirical random-policy line (section 6) absorbs draws without modelling them.
- **The roster is the field.** `num_players` is the game's roster, read from the same `SimulationConfig` the
  tournament plays with (`_play_tournament` line 731), not from a lesson or a default.
- **Exchangeable opponents.** Against a field that is not the voting brain (the archetype pages, a mixed field in
  7D) the equal-competence line is unknown, as EXP7_DESIGN.md line 279 says. The function returns the symmetric
  value regardless; the record must name the field (`summary.json["chance"]["field"]`, section 5.1) so a reader
  can see when the assumption does not apply.

### 3.3 Does the curriculum share the function? Confirmed: it shares the core, not the wrapper

The curriculum's `judged_bar` for win lessons is `needed / games` (`common.py` 808), where `needed` comes from
`significant_wins(games, chance + margin, alpha)` and `chance` from `luck_chance(stage.opponents, learners)`
(`common.py` 890). Its roster is the lesson's: copies on top of opponents (`stage_config`, line 397). That is the
right convention for a lesson and it must not change (section 8). So:

- The curriculum and the tournament **share `luck_chance`**, the one place the formula is written.
- They **do not share `tournament_chance`**, because the lesson has no fixed field; its roster grows with the copy
  count. Making the lesson call `tournament_chance(learners, learners + stage.opponents)` would be the same number
  by another route and would make the lesson's semantics harder to read, not easier.
- `_criterion_for` without a curriculum (line 399, `config.num_players - learners`) is a tournament-convention
  computation written inline. It should call `tournament_chance(learners, config.num_players)` so the convention is
  named; the value is unchanged (the regression test in section 7 pins this).

One function for the arithmetic, two named entry points for the two rosters. A reader meeting either name knows which
game it describes.

## 4. The values the function returns (computed with `luck_chance` at f4d2d63)

| `num_players` | copies 1 | copies 3 | copies 6 |
| --- | --- | --- | --- |
| 2 | 0.5 | not valid (copies exceed the field) | not valid |
| 6 | 0.1667 | 0.5 | 1.0 |
| 24 | 0.0417 (1/24) | 0.125 | 0.25 |
| 29 | 0.0345 | 0.1034 | 0.2069 |

The 29-field, six-copy cell is 6/29 = 0.2069: the same number as `luck_chance(23, 6)`, the six-copy beat-23 lesson's
line, reached by the other convention. That cell is the regression test's record of how the erratum happened: the
lesson's roster is a 29-field, the tournament's is not.

Counts at the project's tournament sizes, for the docs page and the report sentence (`significant_wins` at f4d2d63):

| Tournament | Line | Expected wins | Wins luck reaches with p at most 0.05 | at most 0.01 |
| --- | --- | --- | --- | --- |
| solo, 75 games, 24 field | 1/24 = 0.0417 | 3.125 | 7 | 9 |
| population, six copies, 75 games, 24 field | 6/24 = 0.25 | 18.75 | 26 | 29 |
| population pooled, 300 games | 0.25 | 75 | 88 | 94 |

A six-copy team at 21 of 75 (0.28, the three highest rows of experiments 5 and 5b) has an exact tail of 0.314 at or
above 0.25, matching the erratum's 0.31. The "3 of 75" the pages quote for the solo line is the expectation 3.125
rounded down; the record should carry the rate and the expectation, and the pages can round as they like.

## 5. Propagation: where the value is written so that nothing is typed again

The principle: compute once at the point the tournament is configured, write it into every record that holds a win
rate, and make every display read the record. A hand-typed line should become a reviewable defect: if a page's
number differs from its run folder's `summary.json`, the page is wrong.

### 5.1 Per run (comparison.py and the rebuild)

| Record | Proposed addition | Where in code |
| --- | --- | --- |
| `summary.json` | a top-level `"chance"` block: `{"solo": {"copies": 1, "num_players": 24, "rule": "team", "rate": 0.0417, "expected_wins": 3.125, "games": 75, "field": "voting"}, "population": {"copies": 6, ..., "rate": 0.25, "expected_wins": 18.75, ...}}`, and in each of `"tournament"` and `"population_tournament"` per champion a `"draws"` count (games with no sole survivor) once the episode result exposes it (5.4) | `write()` 887 to 893; the block built by a new method `_chance_record()` that reads `self.base_config.num_players`, `self.comparison.tournament_learners`, `self.comparison.population_tournament_learners`, `self.comparison.tournament_games` |
| `results.csv` | two columns, `tournament_chance` and `population_chance` (NaN when the population tournament did not run), placed beside `tournament_win_rate` and `population_win_rate`; optionally `tournament_draws`, `population_draws` | `table()` 839 to 878 |
| `config.json` | nothing new is needed: it already records `base_config.num_players` and both copy counts, which are the inputs. Add the two rates under `"tournament_chance"` only if the owner wants the line visible before the run ends | `_setup` 801 to 815 |
| `report.md` | one sentence after the first paragraph: "Chance for one champion among 23 voters is 1 in 24 (3.1 of 75 expected); for six copies among 18 voters in the same 24-tribute field it is 6 in 24 (0.25, 18.75 of 75)." and the line named in the population table's heading | `report()` 1038 to 1077 |
| the figures | `plots.bars` gains optional `line: float | None = None, line_label: str = ""` and draws a dashed `axhline` with a legend entry when given; `write()` passes the solo line to `tournament_win_rate.png` and the population line to `population_win_rate.png` | `plots.py` 921; `comparison.py` 992 to 1010 |
| the rebuild | `experiments/tournament_from_champions.py` writes the same `chance` block and columns from the run's `config.json`, so a rebuilt folder matches a fresh one | lines 140 to 185 |
| `experiments/analyze_comparison.py` | `tournament_intervals` gains a `chance` column read from `summary.json["chance"]["solo"]["rate"]` (fallback: compute from `config.json` for folders written before this change); `draw_charts` draws the line on `tournament_win_rate_ci.png`; `write_stats` adds a row stating the line and, per champion, the exact one-sided tail at or above it; a parallel `population_intervals` for the population tournament, which is not analysed today | 127, 199, 241 |

### 5.2 Research tables and pages

- Future `cells_*.csv` tables under `docs/results/` carry `solo_chance` and `pop_chance` columns copied from each
  run's `summary.json`, so the CSV is self-describing. The analysis scripts under
  `docs/research/program/analyses/scripts/` read the column rather than typing a constant;
  `retro_behaviour.py` lines 369 and 370 become reads of the run's record (or, until the record exists for old
  folders, a call to `tournament_chance(6, 24)` with the call visible in the figure's label).
- The `results` skill and the `docpage` skill (local harness, git-ignored) should quote the line from
  `summary.json["chance"]`; that is a harness note for the lead, not a repository change.
- Historical run folders under `results/` and `docs/results/` do not get a `summary.json` rewrite: they are frozen
  artefacts. Their pages are corrected by the erratum (section 9), and a one-off helper
  (`experiments/chance_for_run.py`, optional) can print the line for any old folder from its `config.json` so
  that nobody computes it by hand again.

### 5.3 The dashboard

Nothing to propagate: `ui/app.py` has no tournament display (section 2.2). If one is added, it reads
`summary.json["chance"]`. The live training feed shows `judged` against `judged_bar` only on the CLI progress line
(`comparison.py` 209); the dashboard's training panel (`app.py` 2030) shows win rate without a bar. Adding the
lesson's `judged_bar` to that panel would be a separate, small UI change and is not part of this design.

### 5.4 The draw count (a recorded value, no behaviour change)

`summarise_tournament` cannot count draws because the episode result has no winner field. Proposed: the episode
packaging in `reinforce.py` (around line 460) adds `"decided": game winner is not None` (or equivalently
`len(alive_players) == 1` at the end), and `summarise_tournament` adds `"draws": games - sum(decided)`. This is a
recorded fact about a game already played; it changes no decision, reward, seed or action. Gate: the golden baseline
(`tests/test_golden.py`) digests simulation outputs through `capture_golden.py`; whether the episode result dict's
keys are part of the digest must be checked before the field is added, and if they are, the field goes behind the
network-tolerant comparison or the golden is recaptured as a documented, behaviour-preserving change (the charter
separates behaviour-preserving from semantic changes; this is the former). P2 (per-game and per-copy outcome data,
owner item 7) will record the same fact per game; this design only needs the count per tournament and should take
P2's field name once P2's design fixes it.

## 6. Theoretical benchmark against empirical random-policy performance

These are two different lines and both belong on the record, labelled.

- **The theoretical line** (`tournament_chance`) is the equal-competence probability under symmetric players and
  one winner. It is what a significance test needs as its null, and it is exact given its assumptions.
- **The empirical random line** is what a policy with no learned behaviour actually wins against the voting field.
  It is lower than L/N for two reasons that the theory does not model: draws, and the fact that a random tribute
  is not the voters' equal (a voter arms, eats and flees; a random tribute walks into fights). The project already
  has one such measurement, `LOOT_CHANCE` 0.42 (`common.py` 232), measured over 100 seeded games on 2026-10-02 and
  used as the loot lesson's null; the hunt and survive lessons use the teacher's level instead (`VOTING_BASELINE`).

`hunger_games/brain/random_brain.py` provides `RandomBrain`. Proposal: measure its solo and six-copy tournament rates
in the standard 24-tribute voting field on the tournament seeds (50000 to 50074, the same 75 games every champion
plays), record the counts, and write them into the record as a second, labelled line.

- **Script.** `experiments/measure_random_line.py` (new): seats `RandomBrain` copies with `learner_ids(24, K)` for
  K in (1, 6), plays the 75 tournament seeds through `run_jobs` as `_play_tournament` does, and writes
  `docs/results/random_line/summary.json` with wins, games, draws, the Wilson interval and the theoretical line
  beside each. Seeds and the field are stated in the file.
- **Sample size.** 75 games put a 95% Wilson interval of about plus or minus 0.10 on a rate near 0.25 and about
  plus or minus 0.05 near 0.04; 300 games (four blocks of seeds) halve those. Propose 300 games per K, 600 games
  in all, which is a few minutes of CPU on one worker (a 24-tribute game is well under a second) and far inside the
  pilot cap. Evidence grade of the measurement would be measurement; its use as a line is a proposal until the
  statistics lane agrees what the line is for.
- **How it is used.** It is reported, not tested against. "Above the theoretical line" remains the claim the
  pages make; "above what a random tribute wins" is a weaker, descriptive statement that the empirical line
  supports. The figures draw both when both exist, with distinct styles and labels ("equal-competence 6/24";
  "random brain, 300 games"). `summary.json["chance"]` gains `"random": {"solo": {...}, "population": {...},
  "source": "docs/results/random_line/summary.json"}` copied in by the comparison when that file exists, so the
  record names where the number came from.
- **What it does not replace.** The significance tests of the criterion and the lessons keep the theoretical null
  (`luck_chance` plus the margin). Replacing a null with a measured rate would be a change to promotion rules
  (section 8).

## 7. Regression tests

New file `tests/test_chance_benchmarks.py`, page `docs/tests/test_chance_benchmarks.md`. Every test is pure
arithmetic or a tiny run, and runs in seconds.

1. **The table of section 4.** `tournament_chance(K, N)` for N in (2, 6, 24, 29) and K in (1, 3, 6) where K <= N,
   against the fractions K/N written as fractions (`1 / 24`, `6 / 29`), not decimals.
2. **The identity with the core.** For every valid (K, N): `tournament_chance(K, N) == luck_chance(N - K, K)`;
   `tournament_chance(K, N, "individual") == luck_chance(N - 1, 1) == 1 / N`; team equals K times individual. This
   test is the one the first draft's body would have failed at every K > 1 (section 3.1), so it stays as written.
3. **The erratum, as a test.** `tournament_chance(6, 29) == luck_chance(23, 6)` and
   `tournament_chance(6, 24) == luck_chance(18, 6) == 0.25 != luck_chance(23, 6)`, with a docstring that says
   which is the lesson and which the tournament.
4. **Draws.** `tournament_chance(6, 24, draw_rate=0.2) == 0.8 * 0.25`; `draw_rate` 1 gives 0; `draw_rate` outside
   [0, 1] raises.
5. **Validation.** `copies` 0, `copies` > `num_players`, `num_players` < 2 and an unknown `rule` raise `ValueError`.
   (Note the contrast with `learner_ids`, which clamps silently to `min(learners, num_players)`; the test records
   that the two disagree on purpose, so that a mis-sized tournament fails loudly at the line rather than quietly
   at the seating.)
6. **The counts.** `significant_wins(75, tournament_chance(1, 24), 0.01) == 9`,
   `significant_wins(75, tournament_chance(6, 24), 0.01) == 29`, `significant_wins(300, 0.25, 0.01) == 94`, and
   `binomial_tail(75, 0.25, 21)` rounds to 0.31.
7. **`_criterion_for` is unchanged.** Without a curriculum and with `learners_per_game` 6 in a 24 field, the
   criterion's `chance` equals `tournament_chance(6, 24) + margin` and equals what line 399 computed before
   (`luck_chance(24 - 6, 6) + margin`); with the `beat 23` curriculum and one learner it is still
   `luck_chance(23, 1) + margin`. This pins both conventions where they meet.
8. **The record.** A tiny comparison (as `tests/test_solo.py` 169 to 210 does: two short variants,
   `population_tournament_learners` 2, few games) writes `summary.json["chance"]` whose `solo.rate` is
   `1 / num_players` and `population.rate` is `2 / num_players`, `results.csv` columns matching, the report
   sentence present, and `population_chance` NaN when the population tournament is off. The rebuild
   (`tests/test_tournament_rebuild.py` style) produces the same block.
9. **The figure.** `plots.bars` with a `line` writes a file and the axes contain one horizontal line at that value
   (matplotlib's `ax.lines`), none without.
10. **Existing tests stay as they are.** `tests/test_significance.py` 47 (`luck_chance(23, 6) == 6 / 29`) and the
    `1 / 24` assertions of `tests/test_criterion.py` are lesson-convention facts and are not edited.

## 8. What must not change

- **Promotion rules.** `Curriculum.chance`, `Curriculum.needed`, `judged_bar`, `significant_wins`, `spent_alpha`,
  the margin, `VOTING_BASELINE`, `LOOT_CHANCE`, and `_criterion_for`'s values. Adding a recorded tournament line
  changes no decision the code takes during training. Any proposal to change a lesson's null rate (for example to a
  measured random-brain rate) is a separate, prospective decision for the owner with its own design, because it
  changes which learners are promoted and would make every ledger before it incomparable.
- **Frozen manifests and running experiments.** `experiments/manifests/exp6b_lr_schedule.yaml` and
  `exp6c_lesson_reset.yaml` run on their pinned code; no change here enters them (charter: "no software change
  enters a running experiment"). 6B cells finished before the merge have no `chance` block; cells after it would,
  if the version changed mid-stage, which is one more reason the merge waits for an idle machine and the next
  version boundary (owner item 3's pattern for 0.12.2).
- **The goldens.** `tests/golden/baseline.json` digests seeded simulation outputs. Writing a derived number into
  `summary.json` touches no simulation. The one item that could touch the golden is the `decided` field of 5.4,
  which is why it is gated separately there.
- **Historical records.** No `results/` folder, no `docs/results/*/summary.json`, `results.csv` or `cells_*.csv`
  is rewritten. Old folders simply lack the block; readers compute the line with the helper or read it from the
  page's erratum note.
- **The retention panel.** One learner in the field; no line is drawn or stated; nothing changes.
- **The tournament seeds and seating.** `learner_ids`, the seeds 50000 + i and `num_players` 24 are what make
  every champion comparable across experiments; the design reads them and never alters them.
- **Column order where a consumer depends on it.** `orchestrate.py` checksums `results.csv` and `summary.json` per
  cell (`RESULT_FILES`, line 78) and compares nothing across cells; `check_runs.py` classifies folders by presence
  and parseability. Adding columns and a block breaks neither, but the two docs pages say so after the change.

## 9. Migration note for the published pages

The erratum ([ERRATUM_POPULATION_CHANCE.md](ERRATUM_POPULATION_CHANCE.md), approved under item 4) corrects the 22
hand-typed sentences of section 2.3 on the results pages and `README.md` (its items 3.1 to 3.17; counted by
sentence, in eleven files) and the program-document lines of its item 3.18, places a dated note at the top of the
ten affected `docs/results` pages (its item 3.19), rewrites F-063 and replaces F-062's annotation (its items 5.2 and
5.1), fixes `retro_behaviour.py` line 370 and adds the CHANGELOG line. This design adds nothing to that list and
changes none of its proposed wording. Two notes for whoever applies it:

- After the erratum, the pages state 0.25 by hand, which is right but still hand-typed. The migration is
  complete only when the next results page quotes its line from its run folder's `summary.json["chance"]` and
  says so; the `results` skill should be told to do that. Until then the erratum note on each page is the reader's
  pointer to where the line comes from.
- The erratum's recomputation (its section 4) was done from `cells_*.csv` rates; once `analyze_comparison.py`
  writes the population tail per champion (5.1), the same numbers come from the analysis folder of each run, and a
  future audit (TD-036, item 5) can cite the file rather than a scratchpad script.

## 10. Build plan

Branch: an isolated branch off main (the P2, P3, P8 pattern of owner item 7), never the running checkout. Merge
only when nothing is running. Version: with 0.12.2 if the owner groups it with the engineering work there,
otherwise 0.13.0 with P2 and P3; the summary.json block is a schema addition and belongs at a version boundary.

| Step | Files | Tests | Docs pages | Hours |
| --- | --- | --- | --- | --- |
| 1. The function | `hunger_games/training/common.py` (`tournament_chance` beside `luck_chance`) | `tests/test_chance_benchmarks.py` items 1 to 6 | `docs/training/common.md` (new subsection: the two rosters and why they differ), `docs/tests/test_chance_benchmarks.md`, row in `docs/README.md` | 1.5 |
| 2. The record | `hunger_games/research/comparison.py` (`_chance_record`, `write`, `table`, `report`, `_criterion_for` line 399 named) | items 7 and 8; `tests/test_solo.py` and `tests/test_tournament_rebuild.py` extended rather than duplicated | `docs/research/comparison.md` (`summary.json` and `results.csv` tables, the report walkthrough) | 2.5 |
| 3. The figures | `hunger_games/research/plots.py` (`bars` with `line`), the two calls in `write()` | item 9 | `docs/research/plots.md` | 1.0 |
| 4. The rebuild and the analysis | `experiments/tournament_from_champions.py`, `experiments/analyze_comparison.py` (`chance` column, line on the CI chart, `stats.md` row, population intervals) | `tests/test_analysis_scripts.py` extended (fixture `summary.json` gains the block; a folder without it still analyses) | `docs/experiments/tournament_from_champions.md`, `docs/experiments/analyze_comparison.md` | 2.0 |
| 5. The draw count (gated) | `hunger_games/training/reinforce.py` episode packaging (`decided`), `summarise_tournament` (`draws`) | golden suite unchanged, or the recapture documented; `test_solo.py` asserts `draws` is an integer in [0, games] | `docs/training/reinforce.md`, `docs/research/comparison.md` | 1.0, plus 1.0 if the golden digest includes result keys |
| 6. The empirical line | `experiments/measure_random_line.py` (new); `docs/results/random_line/` (new, small: one `summary.json`, one README) | `tests/test_analysis_scripts.py`: the script's arithmetic on a fixture | `docs/experiments/measure_random_line.md`, `docs/results/README.md` row | 1.5, plus a few minutes of compute (600 games, one worker; logged in COMPUTE_BUDGET.md) |
| 7. Program pages | `retro_behaviour.py` line 370 (the erratum's fix; here it becomes a call), `RESEARCH_DECISIONS.md` entry, `TECHNICAL_DEBT.yaml` (close TD-071's code half; new item if the dashboard ever shows tournaments), `CHANGELOG.md` Added lines, `README.md` if the defaults table or a command changes (it should not) | none | as named | 1.0 |
| 8. Review and gates | independent engineering review of the branch by an agent that did not write it; the statistics lane confirms the assumptions text of 3.2 and the use of the empirical line in section 6 | `ruff format --check . && ruff check .`; `python -m pytest tests` whole suite; goldens byte-identical (or the documented recapture of step 5); the security review and the marker before the commit; nothing running on the machine at merge | 1.5 |

Total: about 12 engineering hours plus 1 if the golden digest needs the step-5 recapture; compute under ten
minutes, inside the two-hour pilot cap and recorded against it.

Order: 1, 2, 3 (one commit each, or one commit for 1 to 3 as "feat(research): record the tournament chance line
from configuration" since the four-step rule wants code, tests, page and changelog together), then 4, then 5 if its
gate passes, then 6, then 7, then 8 before any merge. Step 6 can run in parallel with 2 to 5 since it adds only a
script and a small results folder.

Done means: a fresh comparison folder's `summary.json`, `results.csv`, `report.md` and both tournament figures all
carry the same line, computed once; a rebuilt folder matches; `grep -rn "0\.25\|0\.207" hunger_games experiments`
finds no hand-typed chance constant; the regression table of section 4 is a passing test; and no promotion rule,
golden or frozen manifest moved.

## 11. Limitations of this design

- The function is deliberately small. A general-purpose "chance under rule R with a non-exchangeable field" is
  not designed because the project has no such field with a known line (EXP7_DESIGN.md line 279); the `field`
  label in the record is the honest substitute.
- The empirical random line's interpretation (what it is evidence for, how far below the theoretical line it
  falls, whether it should ever be a null) is for the statistics lane; this design only arranges for the number
  to be measured and labelled.
- The draw count depends on a field the episode result does not yet carry, and P2 may name it differently; the
  design defers to P2's name.
- Line numbers are at main f4d2d63 and will drift; the grep commands in 2.5 regenerate the inventory.

## 12. Review

Independent review of 2026-12-11. Verdict: the inventory's code reading (sections 2.1 and 2.2), the values table of
section 4, the propagation plan and the "must not change" list stand; one high finding corrected the proposed
function body, which as first drafted contradicted its own docstring and regression test, and one medium finding
completed the inventory of hand-typed values against the erratum it builds on. Both fixes are applied; no finding
was declined. No number in section 4 or 7 changed; no file outside this one was edited.

Fixes applied:

1. Section 3.1 (high): the proposed body `luck_chance(num_players - copies, copies if rule == "team" else 1)`
   returned 1 / (N - K + 1) for the "individual" rule, not the 1 / N the docstring and regression test 2 assert.
   Recomputed with `hunger_games/training/common.py` at f4d2d63: `luck_chance(24 - 6, 1)` = 1/19 = 0.0526, against
   the claimed 1/24 = 0.0417; the team rate would have been 4.75 times the individual rate, not 6 times. The
   individual branch is now `luck_chance(num_players - 1, 1)` (one tribute against the rest of the roster), the
   docstring names "individual" as the per-copy rate at K and the standardised solo rate of EXP7_DESIGN.md 2.1 as
   the K = 1 team case, and test 2 asserts the identity through `luck_chance(N - 1, 1)` as well as the fraction.
2. Sections 2.3, 2.4 item 2 and 9 (medium): the inventory omitted erratum 3.11 (`batch_size/README.md` 39), 3.13
   (`rewards2/README.md` 27), F-063 itself (`FINDINGS.md` 662) and the program documents of erratum 3.18, all of
   which the design's own grep in 2.5 hits; the count "nineteen" in section 9 matched neither the design's list (20
   sentences plus the script line) nor the erratum's (22 sentences, items 3.1 to 3.17). Rows were added for each,
   the count now reads 22 sentences in eleven files and says what is counted, 2.4 item 2 counts sentences rather
   than "values", and section 9 names F-062's annotation (erratum 5.1) beside F-063's rewrite (5.2) and the page
   note (3.19).

Declined: none.
