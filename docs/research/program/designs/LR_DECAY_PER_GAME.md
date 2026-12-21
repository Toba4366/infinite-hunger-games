# The lesson schedule's decay per training game, and the value that matches it at 128 games

Status: **verification for the owner, 2026-12-21; independently reviewed the same day ("correct after fixes",
fixes applied).** It answers the owner's question about
the optional cell S128g in designs/EXP6F_FACTORIAL_PROPOSAL.md. **The owner's reading is correct.** The proposal's
value of 0.0025 was wrong and is withdrawn. The value that matches 6D's decay per training game at 128 games per
update is **0.010**. S128g is not in stage 1 and is not frozen.

## 1. The equation the code implements

`scheduled_learning_rate` in `hunger_games/training/reinforce.py` returns, for the lesson schedule:

    eta(k) = eta_0 * exp(-d * (k - k_p))

- `eta_0` is `learning_rate`, which is 1e-3 in experiment 6.
- `d` is `lr_lesson_decay`.
- `k` is the trainer's epoch counter. In PPO one epoch is one iteration: one update over `episodes_per_epoch`
  training games.
- `k_p` is the iteration at which the current lesson began. It is set after every promotion, earned or forced
  ("patience ran out"); both paths go through the same `if promoted:` branch. A failed confirmation batch does not
  reset it.

The rate is set once at the start of each iteration and is the same for every game and every gradient step in that
iteration. The value optimiser is scaled by the same factor.

**Checked against a real run.** I recomputed the rate from the code at all 858 iterations of `d_sched_s28` (6D,
d = 0.005, 64 games). The largest relative difference from the recorded `extra_learning_rate` is below 1e-12 (the
script printed 0.0e+00, the same floats), so the run used exactly this formula. Script: `analyses/scripts/lr_decay/lr_decay.py`.

## 2. Decay per update, per game, per interaction, per gradient step

With G games per update, mean learner game length L ticks, minibatch 256 and 4 passes, one iteration has N learner
decision rows (G x L, with one learner per game) and 4 x ceil(N / 256) gradient steps (`ppo.py` shuffles all rows
each pass and steps through them 256 at a time, so the last minibatch of a pass is a short remainder and the count is
slightly above 4N / 256). A target-KL stop would cut passes; the factorial's cells set no `target_kl` (the PPO
default is none; 6D's d_kl and d_both arms used 0.0145). The rate falls by a factor
exp(-d) per iteration. So the decay constant per unit is:

| Condition | per update | per training game (d / G) | per interaction (d / GL), L = 400 | per gradient step, L = 400 |
| --- | --- | --- | --- | --- |
| C64, C128 (constant) | 0 | 0 | 0 | 0 |
| S64: 64 games, d 0.005 | 0.005 | 7.81e-05 | 1.95e-07 | 1.25e-05 |
| S128: 128 games, d 0.005 (matched per update) | 0.005 | 3.91e-05 | 9.77e-08 | 6.25e-06 |
| **S128g: 128 games, d 0.010 (matched per game)** | 0.010 | **7.81e-05** | 1.95e-07 | 1.25e-05 |
| withdrawn: 128 games, d 0.0025 | 0.0025 | 1.95e-05 (a quarter of S64) | 4.88e-08 | 3.13e-06 |

L = 400 is illustrative; the per-game column does not depend on it.

Matching per game requires d_128 / 128 = 0.005 / 64, so **d_128 = 0.010**. Halving d instead, to 0.0025, halves the
decay per update and also doubles the games per update, giving a quarter of the reference decay per game. That is
the error in the proposal, which also carried into the independent reviewer's "per gradient step" remark.

**Per interaction and per gradient step.** Gradient steps are proportional to interactions, because the minibatch
size and the passes are fixed. So d = 0.010 at 128 games matches S64 per interaction and per gradient step only when
the mean game length L is the same in both arms. It is not the same in general. L changes with the lesson (survival
lessons last longer than beat lessons) and with the learner's skill, so a fixed d cannot match per interaction
exactly. Within a lesson, at equal skill, the arms have similar L, so matching per game is approximately matching per
interaction. The analysis reports the realised rate against training games, against interactions and against
gradient steps for every run, so any departure is measured rather than assumed.

## 3. Trajectories

![The rate through one lesson against iterations and against training games](../analyses/figures/lr_decay_per_game.png)

The figure shows one lesson of 25,600 training games: 400 iterations at 64 games, 200 at 128.

- **Left (against updates).** S128 and S64 lie on the same curve. S128g falls twice as fast per update.
- **Right (against training games).** S128g lies on S64. S128 falls half as fast per game. The withdrawn 0.0025
  falls a quarter as fast per game.

## 4. Floors, resets, game length and promotion timing

- **Floors.** The lesson schedule has no floor; `lr_min` applies only to the linear and cosine schedules (a unit test
  pins this). In 6D the lowest rate `d_sched_s28` reached was 2.7e-4. A lesson at d = 0.010 and 128 games
  reaches the same rate after the same number of games as S64, so up to S64's own patience (64,000 games, 1,000 iterations at 64) S128g adds
  no new low-rate region; beyond it, see promotion timing below. Per
  update it reaches low rates in half the iterations. A floor is a separate question, RQ-080.
- **Curriculum resets.** Every promotion, earned or forced, restarts the clock in all schedule cells. A run therefore
  sees a saw-tooth of decays, one per lesson.
- **Promotion timing.** The two clocks differ in the rate a run has when it leaves a lesson. A 128-game run that
  needs the same N training games as a 64-game run to pass a lesson leaves it at:
  - exp(-0.005 x N / 128) under S128, a higher rate than S64's exp(-0.005 x N / 64);
  - exp(-0.010 x N / 128) = exp(-0.005 x N / 64) under S128g, the same as S64.
  Patience (1,000 iterations) is counted in iterations in every cell, so a forced promotion comes after 64,000
  training games at 64 and 128,000 at 128. At that point:
  - S64 has decayed by a factor exp(-5) = 6.7e-3, a rate of 6.7e-6;
  - S128 has also decayed to exp(-5), after twice the games;
  - S128g has decayed by exp(-10) = 4.5e-5, a rate of 4.5e-8. It follows S64's curve per game, but the doubled patience
    in games lets it run twice as far down that curve.
  Patience binds only on a lesson that is not earned: a lesson passed on merit before 1,000 iterations ends
  earlier, and there S128g matches S64 per game throughout. So the matching per game holds only until the patience
  bites. In a lesson that ends in a forced promotion, S128g
  spends far longer at rates below anything S64 reached, which is one more reason a learning-rate floor (RQ-080)
  interacts with this cell.
- **Game length.** See section 2. The realised rate is reported per interaction as well as per game.

## 5. Tests

Two new tests in `tests/test_ppo_options.py`:

- `test_lesson_decay_matched_per_game_doubles_with_the_batch` documents the arithmetic of the formula. The rate is a
  function of iterations, so d = 0.010 at 128 games reproduces d = 0.005 at 64 after 128, 1,280 and 25,600 games,
  and the withdrawn 0.0025 gives a quarter of the log-decay. It also pins that the lesson schedule ignores `lr_min`,
  which is a statement about the code's behaviour.
- `test_lesson_clock_counts_iterations_not_games` runs two real trainers at 1 and 2 games per update for two
  iterations and checks that both record the same rate, exp(-0.5) of eta_0, at the second. A clock that counted games
  would fail it.

The existing tests in the same file already pin the formula and the reset at promotion. The reviewer's first finding
was that the arithmetic test alone could not catch a games-counting clock; the second test was added for that.

## 6. What this changes

S128g, if run in stage 2, uses d = 0.010. Its question is "the games per update at equal decay per training game",
against S128's "at equal decay per update". The proposal is corrected with the original sentence kept
(EXP6F_FACTORIAL_PROPOSAL.md section 3). Stage 1 (C64, C128, S64, S128) is unaffected, because it uses d = 0.005 in
both schedule cells by definition. The S128g cost range (12 to 32 h) was argued from "a slower decay"; at d = 0.010
the decay per update is faster, so the reasoning is replaced in the stage-2 plan.
