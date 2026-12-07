# `analyze_behaviour.py`

**Source:** [experiments/analyze_behaviour.py](../../experiments/analyze_behaviour.py)
**Depends on:** `argparse`, `json`, `sys`, `pathlib`, `concurrent.futures` (standard library); `numpy`, `pandas`, `matplotlib`; [../config.md](../config.md) (`SimulationConfig`); [../research/telemetry.md](../research/telemetry.md) (`BehaviorTelemetry.merge`, the bin labels and action names); [../training/common.md](../training/common.md) (`LearnerSpec`, `learner_ids`); [../training/reinforce.md](../training/reinforce.md) (`_run_episode_job`); [render_champions.md](render_champions.md) (`champions_of`, `load_spec`)
**Used by:** the results pages of the reward experiments under [../results/README.md](../results/README.md)

## Purpose

A tournament win rate says who won; it does not say how. The reward-engineering brief that shapes the third experiment argues that two policies can share a kill rate and behave completely differently: one hides until the circle forces a fight, the other charges the cornucopia. This script replays every champion of a finished run on the tournament's own seeded games and reports what the telemetry sees, so a reward change can be judged by the behaviour it produced and not only by the score it was trained on.

## Concepts you need

**The evaluation vector.** One row per champion: the win rate, the draw rate (copies alive at the cutoff without being the sole survivor), mean survival and kills; the share of decisions that attack with most of the field alive and in the final few (early avoidance, late convergence); attack as a share of attack-or-flee decisions when hurt (health under 40 percent) and when healthy (over 60 percent), the injury response; the mean distance kept from the nearest visible tribute early and late; and deaths by cause. Every share comes with the count of decisions behind it.

**Timing, placement and resource competence.** Five columns added once the telemetry started tracking them. `first_attack_decisions` is the mean number of decisions a copy made before its first attack, counted only over the copies that attacked at all in a given replay; `attacked_share` is the share of copies, across every replayed game, that attacked at least once, so the first number is never read against copies that stayed passive the whole game. `mean_placement` is the mean of every copy's finish (1 is the win; tied survivors at the time cutoff all share the number of survivors as their placement, so a three-way stalemate places every one of the three at 3, not at 1, 2 and 3). `mean_thirst_at_drink` is the thirst bar's value (1.0 is full, 0.0 is dead, per [../player.md](../player.md)) at the moment a copy chose to drink, estimated from the ten histogram bins the telemetry keeps (bin centres 0.05 up to 0.95, steps of 0.1): a low mean means the champion waits until the bar is nearly empty before it drinks, a high mean means it drinks early and often. `need_death_share` is the share of a champion's own deaths, not games, whose cause was thirst or hunger rather than combat or anything else; the check matches the cause string against `("thirst", "hunger", "dehydration", "starvation")`, but [../player.md](../player.md)'s `tick_needs` only ever sets `"dehydration"` or `"starvation"` as a cause, so the other two names in that tuple are defensive and never fire in this game.

**Unmeasured is not zero.** A share over no decisions (a policy that was never hurt with someone in sight) is reported as `nan` and printed as "unmeasured", following the project's fail-loudly rule: a zero would look like a real measurement.

**The bins.** The telemetry groups the alive fraction into five bins from "final few" to "most alive" and the health bar into five bins of 20 percent; `share` row-normalises those count tables.

## Walkthrough

### `run_config(run_folder)`

The run's `config.json` holds the base config under `base_config`; anything else raises `KeyError` naming the keys present.

### `play(spec, config, games, seed, workers)`

The tournament's jobs: the run's `tournament_learners` copies in the learner slots (one since 0.10.0, six before), seeds `50000` upward, greedy, no recording; played through `run_jobs` in [../training/common.md](../training/common.md) (the persistent worker pool) when `workers` is above 1, in sequence otherwise.

### `share(counts)`

Row-normalises a table of counts; a row with no counts becomes `nan` rather than dividing by zero.

### `evaluation_vector(results, ticks_per_game)`

Merges the games' telemetry with `BehaviorTelemetry.merge`, then builds the row described above from `action_by_alive`, `combat_by_health`, `proximity_sum` and `proximity_count`, the outcomes and `deaths_by_cause`. Two underscored entries carry the full attack-by-field and attack-versus-flee-by-health tables for the charts and are dropped from the report.

The five newer columns come from three more telemetry tables. `first_attack` holds, per copy per game, the number of decisions made before the first attack, or `-1` if it never attacked; `first_attack_decisions` averages that count over the entries that are not `-1`, and `attacked_share` divides how many entries are not `-1` by how many entries there are. `placements` holds one finishing place per copy per game; `mean_placement` is its plain mean, or `nan` when the list is empty. `thirst_at_drink` is a ten-bin histogram of the thirst bar's value whenever a copy drank; `mean_thirst_at_drink` multiplies each bin's count by that bin's centre (`(index + 0.5) / 10`), sums, and divides by the total count, giving a weighted average with no result when nobody ever drank. `deaths_by_cause`, already in the row, is also reduced here: `need_death_share` sums the counts under the four need-related cause strings and divides by the sum of every cause, `nan` when there were no deaths at all.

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
- The reward sweeps launched from `run_growth.sh` are judged on this vector, not on training return: `experiments/run_damage_sweep.sh` reads `attack_vs_flee_hurt` and `attack_vs_flee_healthy` (does a harsher injury penalty trade health for kills or make the champion hide), and `experiments/run_placement_sweep.sh` reads `mean_placement` and `draw_rate` (does a bigger placement bonus reward stalling out a two-person draw instead of finishing the game).

## Gotchas

- **`first_attack_decisions` is `nan` whenever `attacked_share` is 0**: a champion that never attacks in any replay has no decisions-before-attack to average. `need_death_share` is `nan` when a champion's copies never die (every one survives to the cutoff), for the same reason: no deaths to take a share of.
- **`mean_thirst_at_drink` is bucketed, not exact.** It is built from a ten-bin histogram, so it is a weighted average of bin centres and cannot resolve finer than the 0.1-wide bins.
- **The replays are greedy**, as the tournament is; a policy's sampled behaviour during training can differ.
- **Cross-run comparisons** are fair only on the same base config, which every comparison shares.
