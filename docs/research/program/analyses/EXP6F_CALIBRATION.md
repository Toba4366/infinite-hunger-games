# Experiment 6F calibration: 6D's `d_sched_s28` rerun on 0.12.3

Run on 2026-12-21, before stage 1, as the owner approved. The run reproduced 6D exactly in behaviour, so the
0.12.3 code and this machine compute what 6D computed. On wall clock, the early iterations of a separate 30-iteration run were
within about 3 percent of 6D on a quiet machine, under a profiler. The full rerun took 11.9 percent longer, and that excess coincided with competing load. One
rerun is evidence about one workload at one time, not proof that the machine is stable for every workload.

## What was run

- **Command:** `d_sched_s28`'s exact command from the 6D ledger, with `--name cal_d_sched_s28`:
  - cold PPO on the combat lessons, 150 + 3,000 iterations, 75 tournament games, six workers, patience 1,000;
  - `episodes_per_epoch` 64, entropy bonus 0.001, retention games 5, lesson schedule 0.005, discount 0.995;
  - `--until-win 0.5 --window 5`, seed 28.
  It was launched directly with `run_comparison.py`, not through the orchestrator. The literal command:

      python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat --iterations 150
        --extend-iterations 3000 --games 75 --workers 6 --lesson-patience 1000 --cold-set episodes_per_epoch=64
        --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --cold-set lr_schedule=lesson
        --cold-set lr_lesson_decay=0.005 --config reward.discount=0.995 --until-win 0.5 --window 5
        --min-free-gb 5 --seed 28 --name cal_d_sched_s28 --results <repository>/results
- **Source:** commit ff5d273, `git describe` v0.12.3, clean tree at launch. The run folder's `config.json` records
  `{commit: ff5d273, describe: v0.12.3}`.
  - During the run the lead edited the tracked design page `designs/EXP6F_DESIGN.md`, a documentation file the trainer
    never reads. Any finish-time tree state therefore reflects documentation edits only.
  - This is the kind of provenance noise stage 1 must avoid; see "Lessons for stage 1".
- **Folder:** `results/cal_d_sched_s28_20261221_122521` (git-ignored), from 12:25:21 to 12:56:49.
- **Hardware:** Apple M1, 8 cores, 16 GB memory, macOS 14.7.6 (23H626), on AC power.
- **Software:** Python 3.11.4, numpy 1.26.4, scipy 1.16.2. numba 0.62.1 is installed but imported by no code in the
  package or the experiment scripts, so it played no part.
- **Workers:** six, as in 6D.

## Trajectory equivalence

Both records have 858 iterations. The run met the criterion at iteration 858 in both.

| Check | 6D `d_sched_s28` | Calibration | Result |
| --- | --- | --- | --- |
| Learning columns compared (all shared columns except `seconds`, `cumulative_seconds`, `memory_mb`) | 27 | 27 | identical at every iteration |
| Solo tournament win rate | 0.1067 (8 of 75) | 0.1067 | identical |
| Population win rate | 0.2933 | 0.2933 | identical |
| Reached the criterion, iteration | yes, 858 | yes, 858 | identical |

The calibration record carries the three 0.12.3 columns, which 6D's lacks. Over the run it simulated 16,758,779
environment steps in training games (`extra_game_ticks`) and 1,506,891 in validation games
(`extra_validation_game_ticks`), for 14,645,200 learner decisions (`extra_learner_decisions`; the design calls them
learner interactions). This is the first measurement of these counts.

## Timing

| Measure | 6D | Calibration | Ratio |
| --- | --- | --- | --- |
| `train_seconds` | 1,622.4 s | 1,815.7 s | 1.119 |
| Median seconds per iteration, iterations 2 to 30 | 1.470 | 1.567 | 1.066 |
| Mean seconds per iteration, iterations 2 to 30 | 1.384 | 2.085 | 1.51 |

Per lesson (seconds, sums of the per-iteration `seconds` column). These sum to 1,573.3 s (6D) and 1,765.8 s
(calibration), about 50 s below `train_seconds`: work outside the iteration clock.

| Lesson | 6D | Calibration | Ratio |
| --- | --- | --- | --- |
| survive | 208.7 | 278.3 | 1.33 |
| survive the rules | 18.8 | 22.4 | 1.19 |
| hunt 1 passive | 290.0 | 294.8 | 1.02 |
| hunt 1 aggressive | 2.9 | 2.8 | 0.98 |
| beat 1 | 123.4 | 114.2 | 0.93 |
| beat 3 | 274.5 | 344.5 | 1.25 |
| beat 7 | 12.5 | 13.1 | 1.04 |
| beat 11 | 46.2 | 42.3 | 0.92 |
| beat 23 | 135.5 | 143.0 | 1.06 |
| generalise | 460.7 | 510.5 | 1.11 |

**Background load.**
- At 12:21 the one-minute load was 2.9, with a macOS media-analysis service (mediaanalysisd) at 143 percent CPU
  (`results/calibration/env_before.txt`). The lead waited for it to go quiet. The wait loop recorded a one-minute
  load of 1.60 with no process above 4 percent CPU at about 12:25. At launch (12:25:20) the load was 1.83, 2.73 and
  3.00 (one, five and fifteen minutes).
- During the first minutes (the survive lesson), the lead's own review agents ran stand-in analysis scripts. These are
  short single-process jobs of a few seconds each.
- At the finish (12:56:49) the load was 10.23, 11.34 and 11.33. The five- and fifteen-minute figures are above what
  the run alone produces (six workers and the main process, about 7), so other work competed for the CPU through much
  of the run. The finish snapshot shows IMDPersistenceAgent at 68 percent, imagent at 26, mds_stores at 12 and
  contactsd at 8, all macOS services.

The large mean ratio early (1.51) against a modest median (1.07) is the signature of intermittent competing load, not
of a uniformly slower machine.

**A quiet check.** After the run the lead waited for the load to settle: one-minute load 1.59, with the five- and
fifteen-minute figures 4.31 and 7.69, still falling. Iterations 2 to 30 of the same
configuration then ran under `cProfile`, a profiler that adds its own overhead. Median 1.515 s per iteration against
6D's 1.470 (ratio 1.03), mean 1.412 against 1.384 (1.02). This run's first 30 learning rows are also identical to 6D's.

**Memory.** Peak `memory_mb` was 586 MB, against 663 MB in 6D.

## Profile (30 iterations, main process only)

File: `results/calibration/profile_30it.prof` (git-ignored), 53.7 s in all.
- `step_epoch` took 42.7 s, 1.42 s per iteration.
- Collecting games in the worker pool took 23.4 s of that. In the main process this time shows as waiting on the
  pool's lock (22.9 s of self time). The workers' own time is not profiled, because `cProfile` sees only the main
  process.
- The PPO update `_update` took 18.9 s, 0.63 s per iteration. Within it:
  - `MLP.forward_cached` 6.7 s;
  - `MLP.backward` 5.6 s self, 7.0 s with callees;
  - the Adam step 1.5 s.
- Saving figures took time too: Pillow's `ImagingEncoder.encode` 1.66 s in all (43 PNG saves and 2 GIF saves),
  inside `save_run` at 7.56 s cumulative.

Roughly, an iteration at 64 games is half waiting for the six workers to play the games and half the update in the main
process. That matters for C128 and S128: both halves scale with the games per update.

## Lessons for stage 1

- No analysis scripts, reviews that run code, tests or benchmarks run beside a stage-1 cell, including the lead's own
  agents.
- The tree stays clean for the whole stage: documentation edits wait or are made outside the repository, so every
  ledger entry records `dirty` false.
- Timing is compared within condition across the campaign (EXP6F_DESIGN.md section 7). The survive lesson's seconds
  per iteration of each cell is the repeated light benchmark.
