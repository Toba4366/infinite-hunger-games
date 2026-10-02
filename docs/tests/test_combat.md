# `test_combat.py`

**Source:** [tests/test_combat.py](../../tests/test_combat.py)
**Tests:** [../brain/init.md](../brain/init.md) (`create_brain` with `voting_genes`), [../brain/voting.md](../brain/voting.md) (`GENE_NAMES`, `genes`), [../config.md](../config.md) (`SimulationConfig.voting_genes`, `from_dict`), [../training/common.md](../training/common.md) (`CurriculumConfig.lessons(combat=True)`, `Curriculum.observe`, `stage_config`, `stage_learners`), [../training/reinforce.md](../training/reinforce.md) (`opponent_kills`, `play_rl_episode`), [../training/genetic.md](../training/genetic.md) (`GeneticTrainer` in both opponent modes)

## Purpose

The combat lessons depend on several small mechanisms working together: the opponents' genes reaching the voting brains the game builds, those genes surviving the config's round trip, the curriculum judging a hunting lesson on the right measure, that measure counting the right kills, and the hunting lessons being able to play with fewer learner copies than the rest of the curriculum. Each test pins down one of them.

## Concepts you need

**Voting genes.** Eight floats (`GENE_NAMES` in the voting brain): five instinct weights, `aggression` (0 never attacks, 1 always), `caution` (0 never runs, 1 always) and `urgency_power`. The hand-tuned defaults have aggression and caution at 0.5.

**Hunt rate versus kills per copy.** A hunting lesson is judged on `hunt_rate`, the share of games in which *any* learner copy killed anyone (copies included), not on kills per learner copy per game. The two differ sharply against one shared opponent: with six copies chasing one voting tribute, kills-per-copy can reach at most `1/6 = 0.17` even if every game ends in a kill, which cannot clear a bar of `0.5`; `hunt_rate` reaches `1.0` in that same case, because it only asks whether *some* copy got the kill. The first combat run spent 3,000 iterations stuck on this lesson before the metric was changed from kills to `hunt_rate` for exactly this reason.

**`opponent_kills`.** A learner copy's `kills` field counts every elimination it made, including killing another copy — a hunting lesson could otherwise be "passed" by copies fighting each other instead of hunting the opponent. `opponent_kills(eliminations, learner_ids)` counts only eliminations where the killer is a learner and the victim is not, giving the kills against the actual opponent, per copy, as a separate and more specific number than the outcome's own `kills`.

**`hunt_learners`.** The hunting lessons can play fewer learner copies than the rest of the curriculum (`Stage.learners`, read through `stage_learners`), so a kill is not spread across as many copies competing for the same opponent.

**Learner-hunted.** `play_rl_episode`'s result carries `learner_hunted`, `True` when any learner copy's `kills` is positive over the whole episode — the game-level flag `hunt_rate` averages across episodes, parallel to `learner_won` for `win_rate`.

**Running it.** `python -m pytest tests/test_combat.py -q`. A few seconds.

## Walkthrough

### `test_create_brain_applies_the_configured_voting_genes()`

`create_brain("voting", ...)` with passive genes gives a brain whose aggression gene is 0 and caution gene is 1; without `voting_genes`, aggression is the default 0.5.

### `test_voting_genes_round_trip_through_the_config()`

A config with genes comes back from `from_dict(to_dict())` with the same tuple, and a config without stays `None`.

### `test_combat_lessons_sit_before_beat_one_and_are_judged_on_the_hunt_rate()`

With `combat=True` the lessons at indices 2, 3 and 4 are `hunt 1 passive`, `hunt 1 aggressive` and `beat 1`. Both hunting lessons are judged on `metric="hunt_rate"`; the passive lesson's `voting_genes` override carries aggression `0.0` (the opponent never attacks), the aggressive one aggression `1.0`. Both are played on a smaller, `hunt_arena`-sized arena (`width` and `height` overridden to `60`), so the lesson is about fighting rather than searching a large map for a tribute that runs; `beat 1` (index 4) has no `width` override, so the full-size arena returns once hunting is learned. On the passive lesson (`curriculum.stage = 2`), five iterations of perfect win rate and survival but zero `hunts` do not promote — winning and surviving are not the same as hunting — while five iterations with `hunts=1.0` pass the window (judged against the random brain's luck rate since 0.10.2) and owe a confirmation batch instead of promoting; `confirm(60, 60)` then moves the curriculum to stage 3.

### `test_hunting_lessons_can_play_fewer_copies()`

With `hunt_learners=2`, only the two hunting stages (indices 2 and 3) carry a `Stage.learners` of `2`; every other stage's `learners` stays `None` (the trainer's own `learners_per_game`). `stage_config` builds a 3-player roster for the hunting stage (2 learner copies plus 1 opponent) but a 7-player roster for `beat 1` (6 copies plus 1 opponent, `hunt_learners` not applying there). `stage_learners` reads the current stage: with the curriculum on stage 2 it returns `2`; off a hunting stage, or with no curriculum at all, it falls back to the trainer's default of `6`.

### `test_opponent_kills_ignore_copies_killing_each_other()`

Four hand-built elimination records against two learner copies (ids `0` and `4`) among a larger roster: a copy killing a voting tribute counts; a copy killing the other copy does not; a voting tribute killing a copy does not (the *victim* being a learner disqualifies it, regardless of who the killer is); an elimination with no killer (death by thirst) does not. `opponent_kills` returns `{0: 1, 4: 0}` — only the first record counted, and it counted for the killer, not the victim.

### `test_episode_outcomes_carry_opponent_kills_and_the_hunted_flag()`

A real six-tribute, two-learner-copy episode. Every outcome's `opponent_kills` is between `0` and its own `kills` (opponent kills are a subset of all kills, never more). `result["learner_hunted"]` agrees with `any(o["kills"] > 0 for o in outcomes.values())` — the two are computed differently (one from the game's elimination records, the other from the outcomes dictionary) but must describe the same fact. Without `combat=True`, `"hunt 1 passive"` is absent from `CurriculumConfig.lessons()`'s stage names, confirming the hunting lessons do not leak into the plain lesson ladder.

### `test_genetic_trainer_records_kills_hunts_and_loots_in_both_opponent_modes()`

One generation of a four-genome `GeneticTrainer` on a tiny 40-by-40 arena, once with `opponents="voting"` (each genome plays as the learner against voting opponents) and once with `opponents="self"` (the population plays each other). After `step()`, `_last_kills`, `_last_hunts` and `_last_loots` are all non-empty, the two flag lists hold only `0` and `1`, and the kill counts are non-negative. Until 0.9.0 the voting-mode results loop cleared these lists and never filled them, so the curriculum's `kills`, `hunt_rate` and `loot_rate` were always zero for a GA, and self mode could fail with `AttributeError` on its first generation because nothing created the lists; this test pins both fixes.

## Gotchas

- **The hunting lessons still count wins for the log line**, but promotion ignores them; the survival-share progress line does not show kills or hunts either, so watch for the promotion event.
- **The tournament always uses the default genes**, because it plays on the base config.
- **`opponent_kills` is stricter than it looks.** Both conditions (`killer_id in counts` and `victim_id not in counts`) must hold; a copy that dies to another copy is not "hunted" by that copy for this function's purposes, even though the outcome's plain `kills` field would count it.
- **`hunt_learners=None` (the default) does not mean "zero learners"; it means "use the trainer's `learners_per_game`."** `stage_learners` treats `None` on the current stage as "no override", not as an instruction to omit learners.
