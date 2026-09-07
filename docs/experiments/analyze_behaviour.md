# `analyze_behaviour.py`

**Source:** [experiments/analyze_behaviour.py](../../experiments/analyze_behaviour.py)
**Depends on:** `argparse`, `json`, `sys`, `pathlib`, `concurrent.futures` (standard library); `numpy`, `pandas`, `matplotlib`; [../config.md](../config.md) (`SimulationConfig`); [../research/telemetry.md](../research/telemetry.md) (`BehaviorTelemetry.merge`, the bin labels and action names); [../training/common.md](../training/common.md) (`LearnerSpec`, `learner_ids`); [../training/reinforce.md](../training/reinforce.md) (`_run_episode_job`); [render_champions.md](render_champions.md) (`champions_of`, `load_spec`)
**Used by:** the results pages of the reward experiments under [../results/README.md](../results/README.md)

## Purpose

A tournament win rate says who won; it does not say how. The reward-engineering brief that shapes the third experiment argues that two policies can share a kill rate and behave completely differently: one hides until the circle forces a fight, the other charges the cornucopia. This script replays every champion of a finished run on the tournament's own seeded games and reports what the telemetry sees, so a reward change can be judged by the behaviour it produced and not only by the score it was trained on.

## Concepts you need

**The evaluation vector.** One row per champion: the win rate, the draw rate (copies alive at the cutoff without being the sole survivor), mean survival and kills; the share of decisions that attack with most of the field alive and in the final few (early avoidance, late convergence); attack as a share of attack-or-flee decisions when hurt (health under 40 percent) and when healthy (over 60 percent), the injury response; the mean distance kept from the nearest visible tribute early and late; and deaths by cause. Every share comes with the count of decisions behind it.

**Unmeasured is not zero.** A share over no decisions (a policy that was never hurt with someone in sight) is reported as `nan` and printed as "unmeasured", following the project's fail-loudly rule: a zero would look like a real measurement.

**The bins.** The telemetry groups the alive fraction into five bins from "final few" to "most alive" and the health bar into five bins of 20 percent; `share` row-normalises those count tables.

## Walkthrough

### `run_config(run_folder)`

The run's `config.json` holds the base config under `base_config`; anything else raises `KeyError` naming the keys present.

### `play(spec, config, games, seed, workers)`

The tournament's jobs: six copies in the learner slots, seeds `50000` upward, greedy, no recording; a process pool when `workers` is above 1.

### `share(counts)`

Row-normalises a table of counts; a row with no counts becomes `nan` rather than dividing by zero.

### `evaluation_vector(results, ticks_per_game)`

Merges the games' telemetry with `BehaviorTelemetry.merge`, then builds the row described above from `action_by_alive`, `combat_by_health`, `proximity_sum` and `proximity_count`, the outcomes and `deaths_by_cause`. Two underscored entries carry the full attack-by-field and attack-versus-flee-by-health tables for the charts and are dropped from the report.

### `draw_charts(rows, folder)`

`attack_by_field.png`: the attack share by field size, one line per champion, from most alive on the left to the final few on the right, so late convergence rises to the right. `fight_or_flight.png`: attack as a share of attack-or-flee by health bin.

### `write_report(rows, folder, games)`

`behaviour.csv` and `behaviour.md` (a table with `nan` spelled out as "unmeasured" and a paragraph defining the columns).

### `analyze(run_folder, games=30, workers=1, out="behaviour", config=None)`

Every champion of the run (through `champions_of`, so the extension phase's final folders win), replayed and reported into `<run>/<out>/`. A folder with no champions raises `FileNotFoundError`. A test passes a smaller `config`; a real run uses the run's own.

### `main()`

Flags: the run folder, `--games` (30), `--workers` (1), `--out` (`behaviour`).

## How to use it / experiment

```bash
python experiments/analyze_behaviour.py results/rewards_farsighted_<stamp> --games 30 --workers 6
```

- Thirty games per champion is enough for the shares (thousands of decisions each); the win and draw rates are coarse at that count, so take those from the 75-game tournament instead.
- Compare the `attack_share_final_few` column across the reward variants: the brief's hypothesis is that a longer discount horizon or a survival reward that decays with the field turns early avoidance into late convergence.

## Gotchas

- **Time of first attack is not in the telemetry**, so the vector does not include it; adding it means a new counter in `BehaviorTelemetry`.
- **The replays are greedy**, as the tournament is; a policy's sampled behaviour during training can differ.
- **Cross-run comparisons** are fair only on the same base config, which every comparison shares.
