# `test_legal.py`

**Source:** [tests/test_legal.py](../../tests/test_legal.py)
**Tests:** [../brain/neural.md](../brain/neural.md) (`legal_mask`, `ATTACK_INDEX`, `FLEE_INDEX`, `KIND_INDEX`, `MENU_SIZE`, `NeuralBrain`), [../config.md](../config.md) (`NeuralConfig.legal_mask`), [../game.md](../game.md) (`Game`), [../training/reinforce.md](../training/reinforce.md) (`ReinforceTrainer`, `RLConfig`, `play_rl_episode`)

## Purpose

Six of the sixteen menu items can be picked and do nothing: drinking with no water in reach, eating with no food carried, healing with no medkit, picking up with nothing underfoot, attacking or fleeing with nobody in sight. `legal_mask` reads the raw perception vector and says which items the world can actually carry out this tick, so a network stops wasting decisions on no-ops. These tests check the mask reads the vector correctly, that sampling with legality on never lands on a forbidden item, and that the mask travels all the way through an episode into the training update.

## Concepts you need

**The raw vector versus the seen vector.** A lesson can hide some inputs from the network (`NeuralBrain.see`, in [../brain/neural.md](../brain/neural.md)); legality is not fooled by that. `legal_mask` always reads the raw, unmasked perception, because whether water is in reach is a fact about the world, not about what the network happens to be shown.

**The four preconditioned actions and their tells.** Drink needs input 9 (in water) positive, eat needs input 7 (food carried) positive, heal needs input 8 (medkits carried) positive, pick up needs input 22 (loot here) positive. Attack and flee both need input 31 (scaled distance to the nearest tribute) below `1.0`, the value that means "nobody in sight". Rest, hunt and the eight moves have no precondition and are always legal, which is what keeps every state choosable.

**`last_allowed`.** `NeuralBrain.decide_index` remembers the mask it used for the decision just made, in the same shape as the menu (`MENU_SIZE`). The episode player stores one such row per stored perception vector, and the training update masks the same logits again before computing gradients, so a forbidden item never gets pushed up or down.

## Walkthrough

### `test_legal_mask_reads_the_world_from_the_vector()`

A raw vector of all zeros except input 31 set to `1.0` (nobody in sight): drink, eat, heal and pick up are illegal (their tells are all `0.0`), attack and flee are illegal (nobody in sight), and rest, hunt and every move are legal. Then every tell is turned on (food, medkit, water, loot present) and input 31 is set to `0.2` (someone close): `legal_mask` now returns all `True`. This pins the mapping from vector index to menu item down to the exact indices the brain reads.

### `test_a_brain_with_legality_on_never_picks_an_impossible_item()`

A real perception from a small, empty game (`Game(config)`, one tribute's view of the others), so the state is dry and lonely rather than hand-built. With `legal_mask=True` on the config and a high chaos (`5.0`, so sampling spreads across many items instead of collapsing to one), 300 decisions are drawn and every one of them is a legal index under `legal_mask` on that same perception. `brain.last_allowed` is also checked: it exists and has shape `(MENU_SIZE,)`, confirming the brain actually recorded a mask rather than leaving it `None`.

### `test_the_episode_records_one_mask_per_step_and_the_update_uses_it()`

`play_rl_episode` with `legal_mask=True` on a 6-tribute, 2-day game. For every learner, `result["allowed"][pid]` has one boolean row per stored perception vector, shaped `(len(vectors), MENU_SIZE)`, and the "rest" column is `True` in every row (rest has no precondition, so legality can never forbid it). Then a real `ReinforceTrainer.step()` is run on top of this and its `mean_score` comes back finite, checking that masked logits (`-1e9` on forbidden items) do not poison the gradient with `nan` or `inf`.

## Gotchas

- **Legality reads the raw vector, not the seen one.** A lesson that hides "food carried" from the network's view does not also hide the fact that there is no food; eating stays illegal either way. Do not expect `legal_mask` results to change because an unrelated lesson mask changed.
- **Input 31's "nobody" value is `1.0`, not `0.0`.** The distance fields in the perception vector use `1.0` for "out of range" and count down toward `0.0` as something gets closer, which is the opposite of a beginner's first guess that "nothing there" reads as zero.
- **The legal mask and a lesson's `action_mask` combine by logical AND.** Turning `legal_mask` on does not undo a lesson that has already hidden an action for a different reason; both restrictions apply at once.
