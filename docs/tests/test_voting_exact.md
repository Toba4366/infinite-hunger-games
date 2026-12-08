# `test_voting_exact.py`

**Source:** [tests/test_voting_exact.py](../../tests/test_voting_exact.py)
**Tests:** [../brain/voting.md](../brain/voting.md) (`Ballot.cast`, `Ballot.winner`), [../actions.md](../actions.md) (`Action.move`, `Action.flee`, `MOVE_ACTIONS`, `FLEE_ACTIONS`, `STEPS`), [../game.md](../game.md) (`Game.field_summary`, `Game.field_knowledge`)

## Purpose

Release 0.12.2 made three parts of a full-field game cheaper: the voting brain's chaos draw no longer goes through `rng.choice` (whose argument validation was about 16 percent of a game), the ballot is keyed by tuples and the move and flee actions are shared instances (the dataclass hashing was another 8 to 10 percent), and the referee summarises the field's training scores once per tick instead of once per tribute (4 to 5 percent). The rule for the release, as for 0.12.0, is that no value anywhere may change: `tests/golden/baseline.json` was not recaptured and must replay bit for bit.

This file is the targeted proof for each of the three. Like `test_arena_equivalence.py` it keeps the original formulations as reference functions and compares the live code against them on random inputs. The golden tests then catch anything the targeted tests missed across whole games.

## Concepts you need

**The chaos draw and the generator's state.** `Ballot.winner` draws one index with probabilities `probabilities`. A numpy `Generator` is a deterministic machine: its next output depends only on its state, and every draw advances the state. For a replay to stay identical the new code must return the same index *and* leave the generator in the same state, so that every later draw in the game is the same too. `rng.bit_generator.state` is that state as a dictionary; two generators with equal state dictionaries will produce identical futures.

**Lockstep generators.** The draw tests start two generators from one seed and feed the same ballots to both, one through the old form and one through the new. If either form consumed a different amount of randomness the states would diverge, and the test checks the states after every single draw, not only at the end.

**Why the reference is the old code and not numpy.** `reference_winner` is the 0.12.1 body of `Ballot.winner`, `rng.choice` included. The live code is compared with it, not with a hand-written model of numpy, so the test pins the behaviour the goldens were captured under. The equivalence holds for the installed numpy, 1.26.4, whose `choice` runs `cdf = p.cumsum(); cdf /= cdf[-1]; uniform = self.random(shape); idx = cdf.searchsorted(uniform, side='right')` after validating `p`.

**Frozen dataclass identity.** `Action` is `@dataclass(frozen=True)`, so equality and the hash come from the fields. A shared instance from a table and a freshly built one with the same fields are equal, hash the same and find each other in a dictionary. The test asserts exactly those three properties.

**Integer exactness.** Training scores are Python ints. Integer addition and subtraction are exact, so `total - mine` equals `sum(others)` to the bit and the division that follows sees the same numerator and denominator in both forms. The test covers the two places a wrong derivation would show: ties (the rank's strict `<`) and a tribute alone at the top (the maximum of the others is the second largest score).

## Walkthrough

### `reference_winner(totals, rng, chaos) -> int`

The 0.12.1 chaos path: array, `np.argmax`, `proportional`, one-hot `certain`, the blend, `rng.choice(len(totals), p=probabilities)`. Returns the drawn index.

### `live_winner(totals, rng, chaos) -> int`

Builds a `Ballot`, casts one ATTACK per candidate (target id `i` gets `totals[i]` votes) and returns the winner's `target_id`, which is the drawn index. This exercises the whole live method: the tuple keys, the Python `max`, the inlined draw and the rebuilt `Action`.

### `reference_field_knowledge(game, player, alive)`

The 0.12.1 `Game.field_knowledge`: `others`, `sum / len / 12`, `max / 12`, the strict count.

### `random_ballot(rng) -> (totals, chaos)`

One to sixteen candidates with positive totals drawn uniformly from 0.01 to 60; about a third of the ballots are rounded to whole numbers (floored at 1) so ties between totals are frequent, which is where the argmax tie-break matters. Chaos is `1.0 - rng.random()`, which lies in (0, 1].

### `_live_probabilities(totals, chaos)`

The probability vector exactly as the live `Ballot.winner` builds it, with the Python `max` for the favourite. Used by the million-ballot test so that the loop does not have to build a `Ballot` per draw.

### `test_draw_index_and_generator_state_match_numpy_choice_over_a_million_ballots()`

A million random ballots (`BALLOTS`). For each, the reference generator goes through `rng.choice` and the live generator through `cumsum`, `/= cdf[-1]`, `random()`, `searchsorted(side="right")`. Mismatches in the index and in the state dictionary are counted and reported together in one assertion. This is the test the plan's acceptance gate names; it takes about 50 s and stays in the suite as the pin.

### `test_ballot_winner_itself_matches_the_reference_draw()`

Fifty thousand ballots (`BALLOTS_THROUGH_WINNER`) through `live_winner`, index and state checked after every draw. Then two fixed cases: chaos 0 on `[3, 7, 7, 1]` returns index 1 (the first of the tied maxima, as `np.argmax` would), and an empty ballot returns `Action(REST)`.

### `test_ballot_keeps_insertion_order_and_sums_votes_per_action()`

Two casts for the same move sum into one key, a zero vote is ignored, and `votes.items()` lists the candidates in first-cast order with their tuple keys written out.

### `test_interned_actions_equal_and_hash_like_fresh_ones()`

For each of the nine `STEPS` and both kinds: `Action.move(dx, dy) is MOVE_ACTIONS[(dx, dy)]`, it equals a fresh `Action(kind, dx=dx, dy=dy)`, the hashes match, and a dictionary keyed by the fresh one finds the shared one. Also: every `DIRECTIONS` entry is in the table, `Action.move(5, 0)` still builds an ordinary action, and a MOVE and a FLEE with the same step are different.

### `test_field_knowledge_summary_matches_the_per_tribute_pass()`

One 24-tribute game (an arena is costly to build), re-scored and re-killed 500 times: scores uniform in 1..12 (ties are frequent), and each round kills none, about 30 percent, or about 90 percent of the field with the first tribute always alive. For every living tribute the summarised `field_knowledge` must equal the reference tuple exactly (`==` on floats, no tolerance). Dead tributes are asked without a summary, the direct form, and must also match. Finally a game with `cannon_and_sky=False` returns `(False, 0.0, 0.0, 0.5)` through the summary path.

### `test_field_summary_refuses_a_float_score_so_the_direct_form_is_used()`

Sets one tribute's score to `7.5`: `field_summary` returns `None`, and `field_knowledge(player, alive, None)` gives the reference answer for everyone.

## How to run it

```bash
MPLBACKEND=Agg python -m pytest tests/test_voting_exact.py -q
```

About a minute, nearly all of it the million-ballot loop. Lower `BALLOTS` while developing; put it back before committing.

## Gotchas

- The million-ballot test counts mismatches rather than asserting inside the loop, so a failure reports the total count. If it ever fails, the first thing to check is the installed numpy version: the equivalence is with 1.26.4's `choice`, and a numpy that changed `choice` internally would show up here while the goldens stayed green (the live code keeps the old behaviour).
- `random_ballot` draws from its own generator so that the two lockstep generators see only the draws under test. Reordering the draws in `random_ballot` changes which ballots are tested but not what the test proves.
- The field test mutates `training_score` and `alive` on a real `Game`'s players and never steps the game. It is not a simulation; it only exercises the two forms of one method.
