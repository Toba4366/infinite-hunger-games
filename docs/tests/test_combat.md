# `test_combat.py`

**Source:** [tests/test_combat.py](../../tests/test_combat.py)
**Tests:** [../brain/init.md](../brain/init.md) (`create_brain` with `voting_genes`), [../brain/voting.md](../brain/voting.md) (`GENE_NAMES`, `genes`), [../config.md](../config.md) (`SimulationConfig.voting_genes`, `from_dict`), [../training/common.md](../training/common.md) (`CurriculumConfig.lessons(combat=True)`, `Curriculum.observe` with kills)

## Purpose

The combat lessons depend on three small mechanisms: the opponents' genes reaching the voting brains the game builds, those genes surviving the config's round trip, and the curriculum judging a hunting lesson on kills rather than on wins or survival. Each test pins one of them down.

## Concepts you need

**Voting genes.** Eight floats (`GENE_NAMES` in the voting brain): five instinct weights, `aggression` (0 never attacks, 1 always), `caution` (0 never runs, 1 always) and `urgency_power`. The hand-tuned defaults have aggression and caution at 0.5.

**Kills per copy.** The mean number of kills a learner copy made per game, which every trainer now passes to `observe`.

**Running it.** `python -m pytest tests/test_combat.py -q`. Under a second.

## Walkthrough

### `test_create_brain_applies_the_configured_voting_genes()`

`create_brain("voting", ...)` with passive genes gives a brain whose aggression gene is 0 and caution gene is 1; without `voting_genes`, aggression is the default 0.5.

### `test_voting_genes_round_trip_through_the_config()`

A config with genes comes back from `from_dict(to_dict())` with the same tuple, and a config without stays `None`.

### `test_combat_lessons_sit_before_beat_one_and_are_judged_on_kills()`

With `combat=True` the lessons at indices 2, 3 and 4 are `hunt 1 passive`, `hunt 1 aggressive` and `beat 1`; the passive lesson's overrides carry aggression 0 and the aggressive one aggression 1. On the passive lesson, five iterations with perfect wins and survival but no kills do not promote, and five with one kill per copy promote exactly once, to stage 3. Without `combat`, no hunting lesson exists.

## Gotchas

- **The hunting lessons still count wins for the log line**, but promotion ignores them; the survival-share progress line does not show kills either, so watch for the promotion event.
- **The tournament always uses the default genes**, because it plays on the base config.
