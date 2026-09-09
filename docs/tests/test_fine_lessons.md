# `test_fine_lessons.py`

**Source:** [tests/test_fine_lessons.py](../../tests/test_fine_lessons.py)
**Tests:** [../training/common.md](../training/common.md) (`actions_named`, `inputs_named`, `CurriculumConfig.lessons(fine=True)`, `Curriculum`), [../brain/neural.md](../brain/neural.md) (`ATTACK_INDEX`, `MENU_NAMES`), [../perception.md](../perception.md) (`VECTOR_NAMES`)

## Purpose

`lessons(fine=True)` splits the single `"survive"` lesson into three narrower ones, `hydrate`, `feed` and `recover`, each teaching one skill with only the inputs and actions relevant to it in view. These tests pin down that the split lessons are named and ordered correctly, that each one's input and action masks match what it claims to teach, and, separately, that the policy-gradient trainer's recorded entropy is normalised in a way that stays comparable across lessons whose menus are different sizes. They also check the name-lookup helpers that build every mask in words instead of bare numbers.

## Concepts you need

**Masks by name.** `inputs_named("thirst", "water distance")` and `actions_named("attack")` look names up against `VECTOR_NAMES` and `MENU_NAMES` (see [../brain/neural.md](../brain/neural.md) and [../perception.md](../perception.md)) and raise `ValueError` on a typo immediately, rather than letting a lesson silently mask the wrong input. Every lesson's `overrides["neural.input_mask"]` and `overrides["neural.action_mask"]` are built this way.

**`hydrate` and `feed`.** With `fine=True`, `hydrate` switches hunger off with a thousand-day hunger clock (so only thirst can kill), shows only water (not grass), and allows only `rest` and `drink` plus the moves — a lesson that can only be about finding water. `feed` switches hunger back on (no override at all, since the base config's normal clock already applies), adds grass to the view, and adds `eat` and `hunt` to the menu.

**Normalised entropy.** `IterationStats.extra["normalised_entropy"]` divides the policy's entropy by the log of however many menu items the current lesson's `action_mask` allows, instead of by the log of the full menu (16). A ten-item lesson's normalised entropy of `1.0` means "as spread out as it can possibly be given only ten choices", which is comparable across lessons even though their raw entropy ceilings (`ln(action_mask size)`) differ.

**Running it.** `python -m pytest tests/test_fine_lessons.py -q`. A few seconds; one tiny game is played for the entropy test.

## Walkthrough

### `test_names_resolve_to_indices_and_typos_fail()`

`inputs_named("thirst", "water distance")` returns the same two indices `VECTOR_NAMES.index` would give directly; `actions_named("attack")` returns `(ATTACK_INDEX,)`. `inputs_named("thrist")` (the typo) raises `ValueError`.

### `test_fine_lessons_split_survive_into_hydrate_and_feed()`

With `masked=True, combat=True, fine=True`, the first six stage names are `["hydrate", "feed", "recover", "survive the rules", "hunt 1 passive", "hunt 1 aggressive"]`. On `hydrate`: `hunger_days` is overridden to `1000.0` (hunger effectively cannot kill), "water distance" is in the input mask and "grass distance" is not, "drink" is in the action mask and "eat" is not. On `feed`: there is no `hunger_days` override at all (hunger behaves normally), "grass distance" is now visible, and both "eat" and "hunt" are allowed. Without `fine=True`, `"hydrate"` does not appear among the stage names at all — the lesson only exists when asked for.

### `test_normalised_entropy_is_recorded_between_zero_and_one()`

A one-epoch run on `lessons(masked=True, fine=True)`'s first lesson (`hydrate`) records a `normalised_entropy` between `0.0` and `1.0` (with a small tolerance above 1 for floating-point rounding). The lesson's `action_mask` has exactly ten entries — rest, drink and the eight moves — which is the denominator the normalisation divides by.

## Gotchas

- **`feed` has no `hunger_days` override, which is not the same as "hunger is off."** The absence of an override means the base config's ordinary hunger clock applies; a reader checking for `"hunger_days" not in feed.overrides` should not read that as hunger being disabled, only as it being back to normal after `hydrate` disabled it.
- **Normalised entropy changes meaning when the action mask changes.** Comparing raw `entropy` values across lessons with different mask sizes is misleading (a ten-item lesson's maximum entropy, `ln(10) = 2.30`, is lower than the full menu's `ln(16) = 2.77`); always compare `normalised_entropy` across lessons instead.
- **A typo in a lesson's mask names fails at lesson-construction time, not at training time.** `inputs_named` and `actions_named` raise as soon as `CurriculumConfig.lessons(...)` is called, well before any game is played, which is what makes `test_names_resolve_to_indices_and_typos_fail` a useful guard on its own.
