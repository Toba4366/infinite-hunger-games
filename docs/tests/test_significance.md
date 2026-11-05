# `test_significance.py`

**Source:** [tests/test_significance.py](../../tests/test_significance.py)
**Tests:** [../training/common.md](../training/common.md) (`luck_chance`, `binomial_tail`, `significant_wins`, `CurriculumConfig.alpha`, `confirmation_games`, `games_per_iteration`, `Curriculum.observe`, `pending_confirmation`, `confirm`, `last_confirmation`), [../training/reinforce.md](../training/reinforce.md), [../training/genetic.md](../training/genetic.md), [../training/neat.md](../training/neat.md), [../training/imitation.md](../training/imitation.md) (`play_confirmation`, the curriculum counts set in `__init__`), [../research/comparison.md](../research/comparison.md) (`_criterion_for`, `_window_passes`, `_confirmed`, `criteria`, `confirmations`, the report and `config.json`), [../experiments/tournament_from_champions.md](../experiments/tournament_from_champions.md) (`criterion(..., confirmed=True)`)

## Purpose

A promotion or the win criterion must be earned by learning, not by luck. These tests pin the rule that makes that so: the window's wins must be a count luck would reach less than one time in a hundred, and a passed window must then be confirmed by fresh games that pass the same test. The second test is the one that matters most: a learner that wins exactly as often as a coin flip, judged for three hundred iterations, is never promoted.

## Concepts you need

**Chance.** With L learner copies among N opponents, a game is won by luck with probability L / (N + L): 1 / 2 against one opponent, 1 / 24 against twenty-three.

**A binomial tail.** The probability of at least k wins in n games at chance p. `significant_wins` is the smallest k whose tail is at most alpha.

**Repeated checks.** The window is checked every iteration, so a test that fails one time in a hundred is passed by luck within a few hundred checks. The confirmation batch is checked once per passed window, on fresh seeds, which is what keeps luck at about one in a hundred per attempt.

## Walkthrough

### `test_significant_wins_is_the_count_luck_would_not_reach()`

The chances (1 / 24, 6 / 29, 1.0 with nobody to beat); the counts at one percent (5 of 30 and 8 of 60 against 23, 9 of 30 against 7, 22 of 30 against one); an unreachable `games + 1` when no count is significant (2 of 1, 4 of 3); and the tails behind them.

### `test_a_learner_at_chance_never_earns_a_promotion()`

The ladder, one learner, six validation games per iteration. Three hundred iterations of win rates drawn at a coin flip: a few windows pass the first test and owe a batch, every batch (also at chance) fails, and the learner stays on beat 1. The judged bar reads 22 of 30 as a rate.

### `test_a_strong_learner_is_promoted_after_the_confirmation_and_the_old_rule_still_exists()`

Five winning iterations leave a batch owed and the window spent; a batch of 20 wins fails and the learner stays; after a fresh window a batch of 55 wins promotes, and `last_confirmation` records the stage, 55, 60, 42 needed (the second attempt on the lesson is judged at alpha / 6 under alpha spending, since 0.11.0), the p-value, the level and the pass. With no batch the window alone promotes; with no significance level the point bar of half the games promotes as before 0.10.1; the patience still forces a promotion and records the failed lesson.

### `test_hunt_and_loot_lessons_are_judged_against_luck_with_their_bar_as_a_floor()`

The fine combat lessons carry the voting brain's levels as bars (survival 0.93 and 0.95, loot in every game, kills in 0.44 and 0.25 of games) and the measured luck rates (0.03 on the hunting lessons, 0.42 on the loot lesson); the survival lessons have no luck rate. On the hunting lesson luck alone would need fewer than 14 kills in 30 games, so the teacher's 0.44 (14 of 30) is the bar: 13 of 30 does not pass, 14 does and owes a batch. On the loot lesson the significant count would be 20 of 30, but the teacher loots in every game, so 29 of 30 does not pass and 30 does; a batch of 59 of 60 fails and 60 passes. A survival window at 0.92 does not pass the 0.93 bar; one at 0.95 does and owes a batch whose mean must reach the bar too: 0.90 fails (no p-value, it is a share), 0.93 passes.

### `test_a_tribute_alone_plays_the_whole_game_and_loot_counts_successes_only()`

A one-player game with no circle and no gifts runs to the time limit (until 0.10.2 it ended at tick 0); a two-player game still ends at the limit or before. A pick-up on an empty cell counts nothing, a pick-up on a stocked cell counts one, a heal without a medkit counts nothing, a heal with one counts one.

### `test_every_trainer_plays_a_confirmation_batch_and_sets_the_curriculum_counts()`

REINFORCE, the genetic algorithm and NEAT on the ladder with two validation games: each tells its curriculum two games per iteration and one learner, and each plays three fresh games and reports a count of wins, two more counted on the hunt and loot metrics, and two scored as a mean survival share; imitation plays them too, for the comparison's criterion.

### `test_comparison_requires_significant_window_wins_then_a_confirmed_batch(tmp_path)`

One REINFORCE variant on the ladder: the criterion's numbers are 30 window games, 5 needed, 8 of 60 for the batch, and a window bar of 5 / 30. Four wins in thirty fail the window test and five pass. A batch of 7 wins fails and is recorded; a second attempt in the same window is refused; after a fresh window a batch of 9 passes (the second attempt is judged at alpha / 6 under alpha spending, 9 of 60) and lands in the learning row. The rebuild script's `criterion` reads that row and never the window alone. A real one-iteration run writes the bar into `config.json` and the report names both counts. Without a significance level the bar is the stated half and five of thirty do not pass.

## Gotchas

- **The chance-level test is seeded** (`default_rng(0)`), so the number of windows that pass is fixed; what the test asserts is that none of the confirmations passed.
- **A `_FakeTrainer` stands in for the confirmation games** in the comparison test, so the test is about the bookkeeping, not about any policy winning; the trainers' own `play_confirmation` is covered by the trainer test.
