# `test_validation_seeds.py`

**Source:** [tests/test_validation_seeds.py](../../tests/test_validation_seeds.py)
**Tests:** [../training/common.md](../training/common.md) (`validation_seeds`), [../training/reinforce.md](../training/reinforce.md) (`RLConfig.rotate_validation`, the validation step of `step_epoch`), [../training/genetic.md](../training/genetic.md) (`TrainingConfig.rotate_validation`, `validate_with_wins`), [../training/neat.md](../training/neat.md) (`NeatTrainerConfig.rotate_validation`, `validate`), [../training/imitation.md](../training/imitation.md) (`ImitationConfig.rotate_validation` and `teacher_genes`, `_validate`, `collect_demonstration_game`, `collect`), with [../config.md](../config.md) (`SimulationConfig`, `NeuralConfig`)

## Purpose

Release 0.11.0 changed two things about how a learner is measured, both asked for by experiment 5's write-up (docs/results/frontier/paper.md, section 5). First, every trainer's validation games now play a fresh block of seeds each iteration instead of the same six seeds, because the baseline learner had passed 53 windows on the fixed seeds while the fresh-seed confirmation batches failed: it had learned the six games, not the game. Second, the imitation teacher is built from its own `teacher_genes` setting rather than the config's `voting_genes`, which belong to the opponents.

These tests pin the seed arithmetic, prove that all four trainers go through it with the right iteration counter and switch, and prove that the teacher's genes reach the brain factory of every demonstration game.

## Concepts you need

**Validation seeds.** A seed fixes a game's randomness (map, loot, every other tribute's dice). Playing the same seeds every iteration gives a steady curve but lets a learner memorise them; playing new seeds gives an honest measurement at the cost of a noisier curve.

**Reserved seed ranges.** Three ranges hang off `validation_seed`: the fixed validation seeds (`base + i`), the retention panel (`base + 1000` onward) and the confirmation batches (`base + 100_000` onward, stepping by up to `10_000` per batch). The rotated range must not land in any of them, or a "fresh" confirmation game would be one the learner was just validated on.

**Monkeypatching.** `monkeypatch.setattr(module, name, replacement)` swaps a module's function for the length of one test and restores it afterwards. The trainer tests wrap each trainer's job function to record the seed of every greedy game, and the teacher test wraps `create_brain` to record its `voting_genes` argument.

## Walkthrough

### `test_validation_seeds_are_fixed_or_a_fresh_block_per_iteration()`

With `rotate=False`, iterations 0 and 7 both give `[90000, ..., 90005]`. With `rotate=True`, iterations 0 and 1 each give six seeds with none in common. Zero games give an empty list either way.

### `test_rotated_seeds_never_meet_the_retention_or_confirmation_ranges()`

For one to ten games per iteration, the lowest rotated seed (iteration 0) lies above the retention range `base + 1000 .. base + 1100` and above the confirmation range `base + 100_000 .. base + 2_100_000` (two hundred batches of ten learners), and the highest (iteration 20,000) lies above the lowest. Because each block is contiguous and later blocks sit higher, those two bounds cover every seed in between. The fixed seeds still sit below the retention range.

### `test_every_trainer_rotates_its_validation_seeds_only_when_asked(monkeypatch)`

For `rotate_validation` on and then off: a REINFORCE trainer, a genetic trainer, a NEAT trainer and an imitation trainer, each with one validation game on a 40 by 40 one-day arena. `_record_seeds` wraps `_run_episode_job` (REINFORCE, and the genetic trainer's voting mode imports the same function), `_neat_job` and `_validation_job` to keep the seed of every greedy game. `_validation_rounds` sets the trainer's counter (`epoch` or `generation`) to 0, runs its validation (`step_epoch` for REINFORCE, which validates inside the epoch; `validate_with_wins`, `validate` and `_validate` for the others), then sets it to 1 and runs again. Each round played exactly one game; rotating gives different seeds, fixed gives `[90000]` both times. The whole test runs in well under a second.

### `test_teacher_genes_reach_the_demonstration_factory(monkeypatch)`

`create_brain` is wrapped to record its `voting_genes` argument. On a config whose opponents carry their own genes (`(0.0,) * 8`, as a hunting lesson's would), `collect_demonstration_game` with no `teacher_genes` builds every tribute with `None` (the hand-tuned voter), and with a chosen tuple builds every tribute with that tuple. An `ImitationTrainer` with `teacher_genes` set threads it through `collect`. `ImitationConfig().teacher_genes` is `None`, and a demonstration game with chosen genes still returns a real sample matrix with one integer label per row.

## Gotchas

- **The genetic trainer records into the REINFORCE recorder.** Its voting mode imports `_run_episode_job` from `reinforce` inside the method, so patching `reinforce._run_episode_job` catches it; `_validation_rounds` clears the shared list before its first round for that reason.
- **The trainer test checks seeds, not outcomes.** Whether the learner won on a fresh seed is not asserted; that is the job of the trainer tests in `test_methods.py` and `test_significance.py`.
- **Starting the rotated range at `base + 1_000_000` would fail the range test**: it sits inside the confirmation range at two hundred batches of ten learners. The helper uses `base + 10_000_000`.
