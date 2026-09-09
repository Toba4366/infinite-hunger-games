# `test_rewards.py`

**Source:** [tests/test_rewards.py](../../tests/test_rewards.py)
**Tests:** [../config.md](../config.md) (`RewardConfig`: `survive_decay`, `kill_endgame`, `potential_thirst`, `potential_hunger`, `potential_health`, `potential_weapon`, `potential_hazard`, `potential_water_when_thirsty`, `potential_grass_when_hungry`), [../training/reinforce.md](../training/reinforce.md) (`play_rl_episode`, `potential`, `context_potential`)

## Purpose

The reward-engineering brief added two kinds of term to the flat per-tick reward `RewardConfig` already had: endgame schedules that scale a term by how much of the field has died, and potential-based shaping, a term with a mathematical guarantee that it cannot be farmed by a policy that oscillates instead of actually improving. These tests check the shaping math directly, in isolation from a real game, then check that its effect shows up correctly when a fixed policy actually plays.

## Concepts you need

**Potential-based shaping.** `potential(reward, thirst, hunger, health, weapon)` is `phi(state)`, a weighted sum of four bars (see [../config.md](../config.md) for the derivation and citation, Ng, Harada and Russell 1999). Every tick the episode player adds `discount * phi(after) - phi(before)` to the reward. Written out over a whole episode with `discount = 1`, consecutive terms cancel (telescope): the total collapses to `phi(end) - phi(start)`, independent of the path taken between them. That is what "cannot be farmed" means: a policy cannot collect shaping reward by repeatedly degrading and then re-improving a bar, because the middle terms always cancel.

**Contextual potential.** `context_potential(reward, context)` extends the same `phi` with three terms that only apply in context: a penalty while standing in the game makers' shrinking danger zone, and credit for being near water or grass, but only while actually thirsty or hungry respectively. `context` is the tuple `(water_distance, grass_distance, thirsty, hungry, in_danger)` as the perception scaled them; `None` (the first decision, with no previous state to compare) gives `0.0`.

**Endgame schedules.** `survive_decay` shrinks the flat survival tick as the field thins (`survive_tick * alive_fraction ** survive_decay`); `kill_endgame` grows the kill bonus as the field thins (`kill_endgame * dead_fraction` on top of the flat `kill` bonus). Both are `0.0` by default, which makes the exponent or the extra term vanish and leaves the classic constant reward unchanged.

**The test helpers.** `_config` builds a small, fast, four-tribute game, with the game makers' circle optional (needed so tributes die at different ticks — under thirst alone everyone would die on the same tick, which hides anything that depends on the field thinning). `_genome` is one fixed random policy. `_returns` plays that fixed genome greedily under one reward config and returns its outcomes. `_survival_only` builds a `RewardConfig` with every term zeroed except the ones the caller asks for, so a test can isolate exactly one mechanism.

**Running it.** `python -m pytest tests/test_rewards.py -q`. A few seconds; several small games are played.

## Walkthrough

### `test_potential_is_the_weighted_sum_of_the_bars_and_zero_by_default()`

With the default `RewardConfig` (every potential weight `0.0`), `potential` is `0.0` for any state. With all four weights set, it is exactly the weighted sum: weights `1, 2, 3, 4` on bars all at `0.5` give `5.0`.

### `test_survival_decay_pays_less_once_tributes_have_died()`

The same fixed policy plays the same game twice, with the circle on so a learner outlives another tribute's death: once with a constant survival tick (`survive_decay=0`) and once with `survive_decay=1.0`. Every learner's decayed return is at most its constant return (within floating-point tolerance), and at least one learner that outlived a death earns strictly less under decay. The survival tick counts are identical between the two runs, which confirms the reward config has no effect on what the fixed, greedy policy actually does — only on how that fixed trajectory is scored.

### `test_potential_shaping_telescopes_to_the_change_in_potential()`

Only the health potential is on, the flat survival tick is off, and the discount is `1.0` so the telescoping is exact. Every tribute starts at full health (`1.0`), so the total return is `final health - 1`, which is in `[-1, 0]`. A tribute that died has a terminal potential of `0` (the state has no bars once dead), so its return is exactly `-1.0`.

### `test_endgame_kill_bonus_and_new_fields_round_trip_through_the_config()`

`survive_decay`, `kill_endgame` and `potential_thirst` survive `SimulationConfig.to_dict()` / `from_dict()`. The defaults confirm every schedule and every potential weight is `0.0`, so a config that does not mention these fields plays exactly like the reward before this brief.

### `test_context_potential_is_zero_by_default_and_reads_the_context()`

With the default `RewardConfig`, `context_potential` is `0.0` for any context and for `None`. With `potential_hazard=2.0`, `potential_water_when_thirsty=1.0` and `potential_grass_when_hungry=1.0`, the context `(0.25, 0.5, True, False, True)` (water close, grass at half range, thirsty, not hungry, in the danger zone) gives `-2.0` (the hazard penalty) `+ 0.75` (the water term, gated on being thirsty) `+ 0.0` (the grass term is `0` because the tribute is not hungry, whatever the grass distance says). Turning `thirsty` off in the context makes the water term vanish even though the distance is unchanged, which is the gating the "contextual" name refers to.

### `test_contextual_shaping_runs_in_an_episode_and_survives_the_round_trip()`

An episode with all three contextual potentials on plays to completion and every learner's rewards stay finite (`np.isfinite`), and the three fields round-trip through `to_dict` / `from_dict`.

## Gotchas

- **A fixed genome under greedy play is unaffected by the reward config.** `_returns` relies on this: `greedy=True` makes `decide_index` take the argmax of the network's own logits, which never depend on `RewardConfig`, so the same genome produces the same trajectory whatever the reward weights are. Only the *scoring* of that trajectory changes. This is why the test can attribute every difference in `return` to the reward math, not to different play.
- **The circle must be on to see `survive_decay`'s effect.** With only thirst as a cause of death, every tribute in a fixed short game dies on the same tick, so the alive fraction never actually changes mid-game and the decay term never bites.
- **The contextual gates are on need, not on distance.** `potential_water_when_thirsty` and `potential_grass_when_hungry` only apply while the corresponding need is below half and unmet; a tribute standing on top of water while full gets no credit for it.
- **A dead tribute's terminal potential is `0`, not the last living value.** That is what makes `test_potential_shaping_telescopes_to_the_change_in_potential` land on exactly `-1.0` for the tributes that died, rather than on `final health - 1` computed from a health value that no longer exists.
