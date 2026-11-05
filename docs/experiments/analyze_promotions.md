# `analyze_promotions.py`

**Source:** [experiments/analyze_promotions.py](../../experiments/analyze_promotions.py)
**Depends on:** `argparse`, `json`, `sys`, `pathlib` (standard library); `matplotlib`, `numpy`, `pandas`; [../training/common.md](../training/common.md) (`Curriculum`, `CurriculumConfig`, `binomial_tail`, `luck_chance`)
**Used by:** the results pages of runs trained since 0.10.1 (experiment 5 onward) under [../results/README.md](../results/README.md); `tests/test_analyze_promotions.py`

## Purpose

Since 0.10.1 a lesson is passed in two steps: a window of validation games must beat luck, and a confirmation batch on fresh seeds must beat it again. One number per lesson no longer tells the story. This script reads every variant's learning rows and writes a ledger with, per lesson: when the lesson began, when the first window passed, how many windows passed (candidate attempts), how many batches passed, and how the lesson ended (merit, patience, or still being trained). Two more columns keep the ledger honest. `expected_lucky` is the sum, over the batches played, of the probability that luck alone passes one: a test repeated often enough is passed by luck eventually, and this column states how much of that the run risked instead of hiding it. `skill_at_exit` is the last window's judged value against the bar, so a patience-forced promotion records how far from the bar the learner was pushed on, and the retention panel ([analyze_retention.md](analyze_retention.md)) can later say whether training on the next lesson repaired it.

The first run under the new bars (experiment 5's baseline, seed 16) is why this exists: cold PPO had 95 windows pass the first test and 3 batches pass the second. Most of its apparent mastery events were sampling fluctuations, and a reader should see that funnel per lesson.

## Concepts you need

**Candidate window.** Five iterations of validation games whose count on the lesson's metric reaches the significant count (or, on a survival lesson, whose mean reaches the bar). It owes a confirmation batch.

**Expected lucky passes.** If a batch of 60 games at chance `c` needs `k` to pass, luck passes it with probability `binomial_tail(60, c, k)`. Summed over the batches a learner actually played, that is the expected number of its confirmations that owe nothing to skill. Against one opponent it is 0.0067 per batch; against the full field 0.0034. Survival batches have no chance rate and contribute nothing.

**The recorded level.** Since 0.11.0 every batch record carries `alpha`, the level the attempt was judged at (`alpha / (k (k + 1))` for the k-th attempt on a lesson under alpha spending; `None` on a survival lesson or under a `--lesson-bar` override), and `needed` is the count at that level. The ledger does not read `alpha` itself: `expected_lucky` uses each batch's recorded `games` and `needed` against the lesson's plain luck rate (`lesson_chance`, never the margin), so a batch judged at a smaller spent level, or against chance plus a margin, has a higher `needed` and contributes a smaller tail. That is the right reading: the column asks how often luck alone would have passed what the run actually asked for.

**Exit.** A lesson whose last row carries a passed batch was earned; one followed by a new stage without a passed batch was forced by the patience; the last lesson of a run is still being trained.

## Walkthrough

### `LESSONS`

Every lesson the four curricula know, by name, so a row's lesson name maps to its stage (its metric and its luck rate).

### `lesson_chance(lesson, opponents, learners)`

The luck rate of a lesson's metric: `luck_chance(opponents, learners)` for a win lesson with opponents, the stage's measured `chance` for the hunting and loot lessons, `None` for survival.

### `ledger(rows, learners=1)`

Groups the rows by stage and, per stage, builds the entry: `lesson`, `entered`, `iterations`, `first_candidate`, `attempts`, `confirmed`, `expected_lucky`, `exit`, `skill_at_exit` (the mean judged value of the stage's last five rows), `bar` and `chance`.

### `draw_funnel(entries, title, path)`

One bar group per lesson: windows that passed beside batches that passed, with the exit written above.

### `analyze(run_folder, out="promotions")`

Reads `config.json` for each variant's `learners_per_game`, builds the ledger of every variant with a curriculum, writes `promotions.csv`, `promotions.md` (a table and the totals per variant, including the expected lucky passes) and one chart per variant into `<run>/promotions/`.

## How to use it

```bash
python experiments/analyze_promotions.py results/<run>          # writes <run>/promotions/
```

## Gotchas

- **Runs before 0.10.1 have no batches.** Their ledgers show zero attempts and every promotion as patience or merit by the old rule; the script is for runs trained on the significance test.
- **`skill_at_exit` is a window mean on the fixed validation seeds**, which is what the lesson was judged on; a batch on fresh seeds can read lower, which is the point of the batch.
- **The expected lucky count is a sum of small probabilities**, not a probability; 0.12 means about one lucky confirmation in eight such runs.
- **A 0.11.0 run's `needed` varies from batch to batch on one lesson** (alpha spending), and a lesson under a `--lesson-bar` override has a `needed` that is a plain rate and a `p` that is still luck's tail. The ledger's `chance` column is always the lesson's luck rate; the level and the margin a batch was judged at are in the row's `extra_confirmation` (`alpha`) and the run's `config.json` (`criteria`, `comparison.margin`).
