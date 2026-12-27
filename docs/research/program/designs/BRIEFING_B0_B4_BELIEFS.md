# Briefing: belief rules B0 to B4

For the owner, December 2026. Nothing here is implemented and no run is launched. The formulas are the proposal in
[SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md), section "Minimum persistent health-belief system". The mechanics
are in [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) sections 4 and 15.4. Every parameter value is a proposed value for
independent review.

A **belief** is what a tribute assumes about an opponent it cannot see right now. B0 to B4 are five hand-written rules for
that assumption. None of them is learned.

## Read this first: six points found while preparing this briefing

The specification and decisions pages have since been updated to deal with them. Nothing is implemented.

1. **Risk sign (fixed).** The first proposal had the sign reversed. The parameter is now `k_averse`: the opponent's
   strength is taken as estimate `+ k_averse * std`. Positive is risk-averse, negative risk-seeking, 0 the risk-neutral
   baseline.
2. **Threat input (fixed).** Spec 4.2 said "the threat number is noised the same way". v1 threat is
   `0.4 survival + 0.4 weapon + 0.2 health`, so noising it separately would have left a weak second signal of true health
   (weight 0.2). Threat is now rebuilt from reported or believed health at every level. Leakage test 7 checks it.
3. **Scripted rule (specified).** The v1 voting brain never reads opponent health. A new `BeliefVotingBrain` does; v1
   voting is unchanged. **It may not fit in M2's 3 to 5 lane-days.**
4. **Time-dependent prior (arm dropped).** Its mean, `1 - 0.25 * t / 576`, is a function of the "day fraction" input
   (index 40), so a retrained N-time arm adds no information. It is dropped. The scripted rule never targets an opponent
   with no location, so N-time has no scripted effect either. It stays implemented and unit-tested, with no experiment.
5. **B2 and B3 are invertible.** A policy that sees the belief mean and the time since seen can recover the last reading.
   For B2 this is exact on paper and weak in practice (at 96 ticks a difference in readings is multiplied by 0.018).
   Scripted contrasts are therefore the primary test of differences between update rules.
6. **A design hazard, not a fault in the proposal.** Deleting an opponent's record when it dies would tell the observer who
   died. Records are never deleted on death. Deaths are known only through public inputs, which v1 updates on the same tick.

## 1. The five levels

Notation. `h` is the last health the observer read (a noisy reading). `dt` is the number of ticks since that reading.
A day is 24 ticks. A game is at most 576 ticks.

| Level | Name | Mean belief for an opponent seen before and now out of sight | Variance | Parameters (proposed) | Matches the owner's variant |
| --- | --- | --- | --- | --- | --- |
| B0 | No memory | none; the opponent is absent from the observation | none | none | baseline |
| B1 | Full-health reset | 1.0 for any `dt` of 1 or more | shared rule | none | full-health assumption applied to a seen opponent |
| B2 | Recovery toward full health | `h + (1 - h) * (1 - exp(-dt / tau))` | shared rule | tau 24, range 6 to 96 | previously observed: recovery |
| B3 | Deterioration | `h * exp(-dt / tau_b)` if `h < 0.5`, else `h` | shared rule | tau_b 96, range 24 to 384 | previously observed: deterioration |
| B4 | Last observation kept | `h` | shared rule | none | previously observed: persistence |

**Shared variance rule** (B1 to B4): `var = sigma_last^2 + q * dt`, capped at `1/12`. `sigma_last` is the noise level of
the last reading. `q = 0.0005` per tick. `1/12` is the variance of a uniform guess between 0 and 1. The spec's text for B1
says "uncertainty maximal"; the decisions page uses the shared rule. This briefing follows the decisions page, so the
rules differ only in the mean.

**Never-encountered opponents** (your two variants). This is a separate switch from B1 to B4. It also applies to records
dropped by the memory limit. Variance is `1/12`.

- **N-full:** mean 1.0.
- **N-time:** mean `1 - c * t / 576`, with `c = 0.25` (range 0 to 0.5) and `t` the current tick.

**Against v1 physics.** In v1 a tribute below health 0.5 loses 0.004 per tick and resting does not heal it. It recovers
only with a medkit. So B2 is optimistic about wounded opponents (a reading of 0.3 becomes 0.97 after 75 ticks, when an
untreated opponent would be dead). B3 is closer but slower than the real bleed. This is acceptable: these are rival
assumptions to compare. The physics-based rule is B5, which is deferred.

### The five layers at each level

| Level | True state | Perceived | Remembered | Inferred | Uncertainty |
| --- | --- | --- | --- | --- | --- |
| B0 | simulator only | noisy health and threat of tributes within 8 cells | nothing about opponents | none | none |
| B1 | same | same | `ever_encountered`, `last_seen_tick`, last position, `last_sigma`; the health reading is stored but ignored | 1.0 | shared rule |
| B2 | same | same | B1 fields plus the health reading | recovery formula | shared rule |
| B3 | same | same | same as B2 | deterioration formula | shared rule |
| B4 | same | same | same as B2 | `h` | shared rule |

True state is never passed to the observation builder at any level.

**Perception** is the same at every level. Reported health is `clip(h_true + eps, 0, 1)`, with
`eps ~ Normal(0, sigma)` and `sigma = sigma_0 * exp(-0.25 z_I) * (1 + 0.5 d / 8)`. `sigma_0 = 0.10` (range 0 to 0.30),
`d` is the distance in cells, `z_I` is intelligence in standard deviations. At `z_I = 0` sigma runs from 0.10 to 0.15.
The v1 benchmark (all flags off) still reads exact health. B0 with noise on is therefore not the same as v1.

**Memory limit.** A record is dropped when `dt > base * (1 + 0.3 z_I)`. `ever_encountered` is kept. `base = 192` ticks is
**provisional** (range 24 to unlimited, with unlimited as the control). It equals the chest-memory value and is not measured.

## 2. What enters the observation

The v1 observation has 50 numbers (indices 0 to 49). B1 to B4 append 16. The new size is 66, assuming the attribute block
is off (it adds 4). No action is added.

| Index | Content | B0 | B1 to B4 |
| --- | --- | --- | --- |
| 0 to 28 and 34 to 49 | v1 own state, terrain, loot, circle, clock, field | as v1 | as v1 |
| 29 to 31 | nearest visible tribute: offset x, offset y, distance | exact | exact |
| 32 | nearest visible tribute: threat | rebuilt from reported health | same |
| 33 | nearest visible tribute: health | noisy | same |
| 50 to 64 | three record slots (K = 3, chosen by last seen location), each: offset x, offset y, time since seen, belief mean, belief standard deviation | zeros (size kept at 66 for the study) | the record |
| 65 | never-encountered prior mean at this tick | zero | 1.0 or `1 - 0.25 t / 576` |

The slot order, and the scaling of offset and time, are not specified anywhere. The index layout above is my proposal.

Choices still to write down:

- Whether a visible opponent also takes a record slot (with `dt = 0`). As written, it does.
- How an empty slot is told apart from a real record with value zero. A "slot filled" flag would add 3 inputs.

**Withheld at every level:** true health of any opponent; inventory, thirst and hunger of opponents; the position of
anyone out of sight (only the last seen position); opponent intelligence and strength; other tributes' records; the
Gamemaker's undisclosed plans.

## 3. Implementation requirements

- **Prerequisites:** M0 (flags, separate random generators, golden gate) and M1 (intelligence sets noise and memory).
- **Record store:** one struct of arrays shaped (24 observers, 23 targets, F fields): `ever_encountered`,
  `last_seen_tick`, `last_health_reported`, `last_sigma`, `last_survival`, `last_weapon`, `last_x`, `last_y`.
  Survival and weapon are kept so that threat can be rebuilt. Written only inside the perception call and
  by events the observer was part of.
- **Belief rules:** one pure function per rule, `estimate(record, now) -> (mean, variance)`. No rule reads `z_I`.
- **Two priors:** N-full and N-time, selected by a flag.
- **Flags:** `beliefs.perception_noise`, `beliefs.entity_records`, `beliefs.belief_update`. All default off.
- **Scripted rule:** `BeliefVotingBrain` replaces only the danger vote. It targets the nearest opponent in sight or on
  record, uses `threat_used = clip(0.4 survival + 0.4 weapon + 0.2 h + k_averse * std, 0, 1)`, attacks only visible targets
  in reach, and otherwise approaches or flees the last seen cell.
- **Changes:** `config.py`, a new belief module, `perception.py` (noisy report, threat from reported health, new block),
  `game.py`, `brain/voting.py` (the new class), `brain/neural.py` (input size and masks), tests, a docs page, a changelog line.
- **Randomness:** noise comes from the belief family's own generator, never `Game.rng`.
- **Engineering estimate:** 3 to 5 lane-days for M2 including chest-location records (a lane-day is one working day of one
  implementation lane). The new scripted rule is counted inside M2 but may not fit in that estimate.

## 4. Leakage tests

The rule: an observation may depend only on the tribute's own observations, own actions and public announcements.

| Test | What it does | Pass condition |
| --- | --- | --- |
| 1. Shuffle | Permute the hidden state of every tribute out of the observer's sight; 200 observers over 20 games per rule | byte-identical observation |
| 2. Perturbation | Change one hidden value by a large amount | no feature changes |
| 3. Narrow builder | Rebuild from (own records, own state, public state) only, with sentinels that raise if an unseen player is read | byte-identical and no sentinel fires |
| 4. Boundary and record source | Assert the builder holds no `Player` or `Game`; assert every record write followed a perception or event | no violation |
| 5. Negative control | A deliberately leaky builder | it must fail tests 1 to 3 |
| 6. Intelligence independence | Two observers differing only in `z_I`, same records and clock | identical beliefs |
| 7. True-health leak (new) | Beliefs on, every reported value held fixed; change the true health of all others, visible ones included | the whole observation, threat included, byte-identical |
| 8. Death timing (new) | Kill an unseen tribute | the **record slots** are unchanged; public inputs (alive fraction, field strength) may change at once |

Tests 1 to 3 cannot catch a true-health leak through a target in sight; test 7 does.

## 5. Computational cost

**Per tick, per living tribute:** one array write for each visible opponent (0.38 on average in scripted v1 games), a
distance ranking over at most 23 records, and three arithmetic expressions.

**Memory:** 24 x 23 x 8 values, about 35 kB per game at 8 bytes each. The observation grows by 32 percent (50 to 66), and
so does the observation part of the training buffer.

**Network:** with hidden layers (64, 32) and 16 outputs, weights and biases go from 5,872 to 6,896 (up 17 percent).

**Micro-benchmark: rough estimate only.** Run on the current code on an 8-core laptop heavily loaded by other work (load
average about 180). The method is only partly described here and the script is not kept in the repository: CPU time from
`time.process_time`, 20 scripted games (seeds 0 to 19), and 20,000 repeats of a stand-alone prototype of the record step
(6 fields per record, without the two threat fields).

| Measure | Result |
| --- | --- |
| v1 scripted game, 20 games, 8,668 ticks | about 680 microseconds of CPU per tick |
| Share of that in perception and vector building | about 43 percent |
| Prototype record update plus B2 belief for one observer, plain NumPy, one at a time | about 28 microseconds |
| One policy forward pass, 50, 66 and 80 inputs | about 5.6 microseconds each; no visible difference |

With about 11 tributes alive on average, the unoptimised prototype would add about 300 microseconds per tick (28 x 11),
**roughly 45 percent** of a scripted game tick (300 / 680). The spec estimates 5 to 15 percent. I have not shown that estimate is wrong: a
batched update across all observers should be much cheaper. I have also not shown it is right. **Training overhead was not
measured.** The game is only part of a training iteration, so the training overhead should be smaller than the game
overhead (estimate). Benchmark both in M0 before fixing the run-hour figures. The gate of at most 2 percent applies only
with all flags off.

## 6. Recommended experimental comparisons

### Keeping the four mechanisms apart

| Mechanism | Switch | Held fixed when not under study |
| --- | --- | --- |
| Perception accuracy | `sigma_0` | 0.10 |
| Memory | `base` memory ticks | 192 (suggested) |
| Belief updating | rule B1 to B4 and prior | as the arm says |
| Risk attitude | scalar `k_averse` | 0, the risk-neutral baseline |

**Endowed against learned.** Noise level, memory length, belief rule and `k_averse` are all given to the agent by us. Only the
policy is learned. No B0 to B4 result shows that an agent learned a better belief; learned beliefs are B8 and B9, deferred.
Intelligence stays at `z_I = 0` for everyone in this study.

### Seeds and what they can detect

One "seed" is one training run of the S64 working configuration: 1.06 h expected, 1.56 h conservative, cooldown included.
The only measured between-run spread is for log O3 (training interactions to the win criterion): single-run SD 0.278, so
the SD of a difference is 0.394, with 0.45 as the conservative value. The table gives the **minimum detectable effect**
(the smallest true effect found 80 percent of the time) by simulation, 400,000 draws, two-sided 5 percent test,
seed-matched differences. "Ratio" is exp of the log effect.

| Seeds per arm | 1 contrast, unadjusted: log (ratio), SD 0.394 / 0.45 | 3 contrasts, Bonferroni | 5 contrasts, Bonferroni |
| --- | --- | --- | --- |
| 5 | 0.66 (1.94) / 0.76 (2.13) | 0.90 (2.46) / 1.03 (2.80) | 1.04 (2.81) / 1.18 (3.27) |
| 8 | 0.46 (1.58) / 0.52 (1.68) | 0.57 (1.77) / 0.65 (1.92) | 0.63 (1.88) / 0.72 (2.05) |
| 12 | 0.35 (1.42) / 0.40 (1.49) | 0.43 (1.53) / 0.49 (1.62) | 0.46 (1.58) / 0.53 (1.69) |

Limits of this table. The decisions page names **days survived** as the primary outcome, and no between-run SD exists for
it, so no power statement can be made for it yet. The SD was measured in v1, not with noise on. It assumes all runs reach
the criterion. A null result at these sizes is inconclusive, not evidence of no effect.

Both designs are recorded in the decisions page. **Design B is recommended.**

### Design A: as first proposed

Arms N0 (enlarged input, no noise, new inputs zero), B0, R = B2, P = B4, D = B3 (all with N-full), P+T = B4 with N-time.
6 arms x 5 seeds = **30 runs, 31.8 h expected, 46.8 h conservative**. With five contrasts it detects only ratios near 2.8
or more. The P+T arm is uninformative (point 4) and is now dropped as a retrained arm. B1 is run only with scripted agents.

### Design B: recommended

Retrained arms **N0, B0, B1, B4** (N-full), 8 seeds each: **32 runs, 33.9 h expected, 49.9 h conservative**. Three
contrasts, each adding one thing:

| Contrast | What it isolates |
| --- | --- |
| B0 against N0 | perception noise |
| B1 against B0 | remembering where and when an opponent was seen |
| B4 against B1 | remembering how healthy it was |

The detectable ratio is about 1.77 (1.92 conservative). B2 and B3 are compared with scripted agents, games only, using
`BeliefVotingBrain`. B1 is retrained because it is the only level that separates "I remember the opponent" from "I remember
the opponent's health".

**What design B changes in the registry.** RQ-120 registers design A as its candidate design, so it would need updating.
H-145 names retrained B2, B3 or B4 against B0, and H-146 compares B2 with B4 and B3. Design B retrains neither B2 nor B3, so
both hypotheses would need rewording (H-146 could become a scripted contrast). RQ-120 now lists leakage tests 1 to 8 as a
prerequisite.

### Risk attitude

Games only, no training. Scripted agents, `k_averse` in {-1, 0, +1} crossed with **B4 and B2** (6 cells; B0 has no belief
mean or variance to act on). `k_averse = 0` is the baseline in every other study. Then a **probe** on the retrained
policies: hold the belief mean fixed, vary the standard deviation, record how the action probabilities move. The probe
measures risk behaviour; it does not set it. Cost not measured; a few hours (estimate).

### Also report

Zero the belief inputs at evaluation. If no retrained policy changes its actions, the policy ignores the feature, and the
arm comparison says nothing about beliefs.

## 7. What you are asked to decide

1. Approve the B0 to B4 formulas and the two priors, with tau 24, tau_b 96, c 0.25, q 0.0005 and memory base 192 (all
   provisional).
2. Accept `k_averse`, the threat rebuild, `BeliefVotingBrain` and the rule that records are never deleted on death.
3. Choose design A or design B. Design B also means rewording RQ-120's design, H-145 and H-146.
