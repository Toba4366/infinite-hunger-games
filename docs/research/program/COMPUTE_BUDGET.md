# Compute budget: experiment 6

The resource plan the charter requires before a long matrix launches
([RESEARCH_CHARTER.md](RESEARCH_CHARTER.md), Compute), for the design in
[designs/EXP6_DESIGN.md](designs/EXP6_DESIGN.md). Drafted 2026-12-07 at release 0.12.0 (`15deb68`); nothing has
run. Section 5 is the running total the operations role fills in.

**Superseded 2026-12-26:** the fixed allocation below is historical; planning is deadline-driven (section 7).

**Authorised on 2026-12-07:** two aggregate machine-hours for new pilots, no paid compute. **Spent since the mandate:** 0 h.
**Needs approval:** everything in section 3.

## 1. Unit costs and where they come from

| Quantity | Value | Source |
| --- | --- | --- |
| Iteration, 64 games x 6 workers, warm | 4.41 s (4.34 to 4.68) | 0.12.0 release benchmark, section 07 table; `CHANGELOG.md` 0.12.0 |
| Iteration, 128 games x 6 workers, warm | 8.05 s (7.80 to 8.25) | same |
| Iteration, 16 games x 6 workers, warm | 1.65 s | same (not used by experiment 6, the reference point) |
| Fit at 6 workers | 0.66 s + 0.058 s a game (R^2 >= 0.997) | release report, the fixed-and-per-game table |
| Environment steps a game | about 4,700 (+/- 200) | release report: about 70,000 steps/s at 14.5 to 15.5 games/s; `docs/experiments/profile_training.md` smoke run: 6,073 steps/s at 1.32 games/s |
| Iterations per run | 3,150 cap; control mean 2,736 (two of four stopped at 1,808 and 2,836) | `docs/results/batch64/cells_batch64.csv` |
| Validation games an iteration | 6 | `RLConfig.validation_games` default, `hunger_games/training/reinforce.py` |
| Confirmation attempts a run | 60 to 153, mean 107, at 60 games each | the four ledgers `docs/results/batch64/cells/batch64_s*/promotions/promotions.csv` |
| Retention games | 5 a passed lesson after every promotion, about 200 a run | `--cold-set retention_games=5`; the ledgers' nine promotions |
| Tournament games a run | 75 solo + 75 population | the launcher's `--games 75`; `population_tournament_learners` 6 |
| Measured wall clock of the control on 0.11.1 | 3.0 to 6.1 h a cell on a free machine, 12.8 h shared; "about two hours per thousand iterations" | `docs/results/batch64/README.md`, Cost |
| Speedup 0.11.1 to 0.12.0 at 64 x 6 | 2.10x | release benchmark |
| Parent peak RSS | 180 to 265 MB (more workers, more) | release report, section 09 |
| Worker RSS | 109 to 121 MB each, no growth over 800 batches | release report, section 09 |
| Disk a run | 16 MB (`du` of `results/batch64_s16_*`) to about 50 MB (the launcher's comment); `results/` is 8.4 GB over 188 folders | the repository on 2026-12-07 |
| Free disk | about 13 GB; the runner refuses below `--min-free-gb 5` | `RESEARCH_STATUS.md`, Compute; the launcher |
| Machine | Apple M1, 8 cores, 16 GB, macOS 14, Python 3.11.4, numpy 1.26.4 | release benchmark |

Cores busy: the per-game cost falls from 0.222 s at one worker to 0.058 s at six, a ratio of 3.8, so about four
cores are busy on the games plus the parent; CPU-hours are taken as 4.2 x wall-clock hours (the profiler's own
`cpu_util` column lags a persistent pool and is not used).

## 2. Cost of one run

| Run shape | Iterations | Training games | Validation | Confirmation | Retention + tournament | Games total | Env steps | Wall clock | Peak RSS | Disk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 64 games, at the cap (planning figure) | 3,150 | 201,600 | 18,900 | 6,420 | 350 | 227,270 | 1.07 x 10^9 | 3.86 h of iterations + about 10 min of batches, tournaments and the report = **4.0 h** | about 1.0 GB (parent 0.27 + 6 x 0.12) | 16 to 50 MB |
| 64 games, expected (control's stop rate) | 2,736 | 175,100 | 16,400 | 5,600 | 350 | 197,450 | 0.93 x 10^9 | **3.5 h** | same | same |
| 128 games, at the cap | 3,150 | 403,200 | 18,900 | 6,420 | 350 | 428,870 | 2.0 x 10^9 | 7.04 h + 0.2 = **7.3 h** | about 1.1 GB | 16 to 50 MB |
| 128 games, expected | 2,736 | 350,200 | 16,400 | 5,600 | 350 | 372,550 | 1.75 x 10^9 | **6.4 h** | same | same |
| Pilot arm (300 iterations, 30-game tournament, no population tournament) | 300 | 19,200 | 1,800 | about 900 | about 80 | 21,980 | 1.0 x 10^8 | 22 min + 2 = **24 min** | about 1.0 GB | under 16 MB |

The 0.11.1 measurement scaled by the speedup gives a lower figure (0.95 h a thousand iterations, 3.0 h a capped
run) than the benchmark arithmetic (3.86 h): the benchmark's cell is the default arena with a full field, while
the early lessons play a smaller field. The plan uses the higher figure.

## 3. The plan

Two plans are costed: **A**, the design's recommendation (five screening seeds for 6A to 6C, eight confirmatory
seeds for 6D and 6E), and **B**, five seeds throughout (the owner's starting point). Both assume the pilot's
reproduction check passes and the four 5b control cells are reused, so the screening control needs one new run
(seed 22). If the check fails, add four runs and 16 h to the screening control in either plan.

### 3.1 Plan A, recommended

| Stage | Configurations | Independent runs | Training games | Validation games | Tournament games | Env steps | Wall clock, cap | Wall clock, expected | CPU-h, cap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pilot | 4 arms x seed 16 x 300 iterations | 4 | 76,800 | 7,200 | 120 | 4.1 x 10^8 | 1.6 h | 1.6 h | 7 |
| Control at S1 (seed 22) | 1 | 1 | 201,600 | 18,900 | 150 | 1.1 x 10^9 | 4.0 h | 3.5 h | 17 |
| 6A target-KL | 2 levels x 5 seeds | 10 | 2.02 x 10^6 | 189,000 | 1,500 | 1.07 x 10^10 | 40 h | 35 h | 168 |
| 6B schedules | 2 x 5 | 10 | 2.02 x 10^6 | 189,000 | 1,500 | 1.07 x 10^10 | 40 h | 35 h | 168 |
| 6C lesson schedule | 2 x 5 | 10 | 2.02 x 10^6 | 189,000 | 1,500 | 1.07 x 10^10 | 40 h | 35 h | 168 |
| 6D 2 x 2 factorial at S2 | 4 cells x 8 seeds | 32 | 6.45 x 10^6 | 604,800 | 4,800 | 3.42 x 10^10 | 128 h | 112 h | 538 |
| 6E 128 games at S2 | 1 x 8 (the 64 arm is 6D's) | 8 | 3.23 x 10^6 | 151,200 | 1,200 | 1.61 x 10^10 | 58 h | 51 h | 244 |
| **Total** | | **75** | **16.0 x 10^6** | **1.35 x 10^6** | **10,770** | **8.4 x 10^10** | **312 h = 13.0 days** | **273 h = 11.4 days** | **1,310** |

Confirmation games, about 460,000 in all, are inside the wall-clock figures and outside the training count.
Disk: 75 runs x 16 to 50 MB = 1.2 to 3.8 GB under `results/`, and as much again if every cell is mirrored under
`docs/results/` as 5b's were. Peak memory about 1.0 to 1.1 GB, one run at a time, on a 16 GB machine.

Branches: if 6A screens nothing, 6D is {control, S*} at 8 seeds (16 runs, 64 h) and the total falls to 248 h cap;
if neither 6A nor a schedule screens, 6D is skipped, 6E needs its own 64-game arm at S2 (8 runs, 32 h) and the
total is 216 h.

### 3.2 Plan B, five seeds throughout

| Stage | Configurations | Runs | Training games | Env steps | Wall clock, cap | Wall clock, expected | CPU-h, cap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Pilot | 4 x 1 | 4 | 76,800 | 4.1 x 10^8 | 1.6 h | 1.6 h | 7 |
| Control at S1 | 1 | 1 | 201,600 | 1.1 x 10^9 | 4.0 h | 3.5 h | 17 |
| 6A, 6B, 6C | 2 x 5 each | 30 | 6.05 x 10^6 | 3.2 x 10^10 | 120 h | 105 h | 504 |
| 6D at S2 (seeds 23 to 27) | 4 x 5 | 20 | 4.03 x 10^6 | 2.14 x 10^10 | 80 h | 70 h | 336 |
| 6E at S2 | 1 x 5 | 5 | 2.02 x 10^6 | 1.0 x 10^10 | 37 h | 32 h | 155 |
| **Total** | | **60** | **12.4 x 10^6** | **6.5 x 10^10** | **242 h = 10.1 days** | **212 h = 8.8 days** | **1,020** |

Validation games 1.08 x 10^6, tournament games 8,520, disk 1.0 to 3.0 GB. What plan B buys for 70 fewer hours is
the loss described in the design's section 1.6: at five seeds 6D can confirm only a main effect of about 4.5 wins
of 75 (10 against 10 runs pooled over the other factor) and no interaction under 7.7, and 6E can confirm only a
difference of 6.3 wins.

### 3.3 Uncertainty of the estimates

- The benchmark's two passes agree within 5 percent in 30 of 32 cells, but it is a laptop figure with a background
  daemon on half a core; the 5b control cells took 3.0 to 6.1 h for the same work on a "free" machine and 12.8 h on
  a shared one. Take the wall-clock totals as **0.75x to 1.5x** the cap figures: plan A 230 to 470 h, plan B 180 to
  360 h.
- Early stops shorten the stages in proportion to how many runs meet the criterion; the "expected" column assumes
  the control's two-of-four rate for every arm, which a successful lever would beat and a harmful one would miss.
- Steps a game is a release-benchmark figure for the default arena; the lessons' smaller early fields have fewer
  living tributes a tick, so the step totals are upper figures (within about 15 percent).
- CPU-hours use an inferred 4.2 cores busy; the true figure is between 3.8 and 5.
- Disk per run varies by a factor of three between the measured folder and the launcher's allowance.

### 3.4 Bottlenecks

1. **The simulation, not the network.** Opponents' voting brains take 43 percent of a profiled tick and perception
   34 percent (`docs/experiments/profile_training.md`, the breakdown); the PPO update is 0.3 percent. No lever in
   experiment 6 changes the per-iteration cost except the batch size in 6E.
2. **One machine, runs in series.** Six workers saturate the 8 cores; two runs at once would roughly double each
   other's wall clock. The whole of plan A is eleven to thirteen days of a laptop that must stay awake
   (`caffeinate`, as the 5b launcher does) and otherwise idle.
3. **The unexplained stall** (one of eleven profiler invocations, `CHANGELOG.md` 0.12.0; `RESEARCH_STATUS.md`,
   Uncertain): every cell runs under a watchdog of three times its expected hours (12 h at 64 games, 21 h at 128)
   until 0.12.1's stall detection lands; a killed cell is rerun at the same seed, which adds its hours to the total.
4. **Disk guard.** `--min-free-gb 5` against about 13 GB free: plan A fits, but archiving old `results/` folders
   before 6D is prudent, and anything that writes replays or GIFs into the runs is not.
5. **Infrastructure.** The 0.12.1 orchestrator is pending; until it ships the stages run from `run_experiment5b.sh`-
   style launchers with `saved` guards, resumed by rerunning.

## 4. The two-machine-hour pilot

| Item | Value |
| --- | --- |
| Arms | control; KL monitor (`target_kl=10.0`); cosine (`lr_min=1e-4`, `lr_horizon=300`); lesson (`lr_lesson_decay=0.005`) |
| Shape | seed 16, 64 games, 6 workers, 150 + 150 iterations, 30-game solo tournament, no population tournament |
| Games | 4 x about 22,000 = 88,000 (76,800 training) |
| Env steps | 4.1 x 10^8 |
| Wall clock | about 24 min an arm, 96 min in all; watchdog 40 min an arm; the cap is 120 min |
| CPU-h | about 7 |
| Memory | about 1.0 GB |
| Disk | under 64 MB |
| Charged to | the standing two-hour authorisation (`RESEARCH_CHARTER.md`, Compute) |

The flags are in [designs/EXP6_DESIGN.md](designs/EXP6_DESIGN.md), section 5. The roadmap's 150 + 300 shape
was dropped because 4 x 450 x 4.41 s is 2.2 h before tournaments.

## 5. Running total (operations fills in)

| Stage | Runs planned | Runs finished | Runs rerun (watchdog) | Wall h planned (cap) | Wall h actual | CPU-h actual | Disk MB | Started | Finished | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pilot | 4 | | | 1.6 | | | | | | charged to the 2 h authorisation |
| Control at S1 | 1 (or 5) | | | 4.0 (or 20) | | | | | | reproduction check result: |
| 6A | 10 | | | 40 | | | | | | k_mild = , k_strong = |
| 6B | 10 | | | 40 | | | | | | |
| 6C | 10 | | | 40 | | | | | | |
| Decision point | | | | | | | | | | A* = , S* = (written to RESEARCH_DECISIONS.md on ) |
| 6D | 32 (or 16, or 0) | | | 128 | | | | | | |
| 6E | 8 | | | 58 | | | | | | |
| **Total** | **75** | | | **312** | | | | | | |

Authorisation ledger: pilot hours used ___ of 2.0; plan approved by the owner on ___ (A / B / other); hours used
against the approved plan ___.

Pilot launch: `exp6_pilot.yaml` started 2026-12-07 21:07 on commit 78b57dd (0.12.1), estimate 1.6 h of the 2.0 h cap; actual hours to be entered from its ledger.

### Pilot actuals (2026-12-07)

| Cell | Start | End | Hours | Iterations | Peak RSS | Disk |
| --- | --- | --- | --- | --- | --- | --- |
| control_s16 | 21:07 | 21:16 | 0.15 | 300 | 412 MB | 8.7 MB |
| klmonitor_s16 | 21:16 | 21:25 | 0.16 | 300 | 442 MB | 8.7 MB |
| cosine_s16 | 21:25 | 21:34 | 0.15 | 300 | 427 MB | 8.9 MB |
| lesson_s16 | 21:34 | 21:46 | 0.19 | 300 | 423 MB | 8.7 MB |
| **Pilot total** | | | **0.64 of the 2.0 h cap** | 1,200 | | 35 MB |

Spent against the authorised pilot budget: 0.64 h; remaining under the cap: 1.36 h. Plan A's control seeds: the reproduction check
passed, so the four archived `batch64` cells serve as S1 control seeds and the plan's total falls by about 16 hours (to about 296 h at the cap figure).

## 6. Authorisation (2026-12-07, the owner)

Plan A approved with an initial allocation of **296 aggregate machine-hours** for experiment 6; stage budgets as reviewed;
the 0.75x to 1.5x band is uncertainty, not permission to exceed; redistribution between stages is allowed when it does not
compromise a confirmatory design; exceeding the allocation is escalated with the work done, the findings, the cells left,
updated estimates, the consequences of stopping or shrinking, and a recommended addition. Spent against it: 0 h at approval
(the pilot's 0.64 h was under the separate two-hour pilot cap). The orchestrator's ledgers are the source of the running total.

### 6.1 Measured during 6A (updated as cells finish)

| Cell | Started | Hours | Iterations | Outcome | Notes |
| --- | --- | --- | --- | --- | --- |
| control_s22 | 2026-12-07 23:31 | 2.40 (2.32 training) | 3,150 (cap) | no criterion; beat 23 at the cap; 4 of 75 solo, 0.213 population | first 0.12.1 control at full length |
| k_strong_s16 | 2026-12-08 01:55 | 2.12 (2.10 training) | 3,150 (cap) | no criterion; hunt 1 passive, beat 1 and beat 3 forced by patience; beat 7 at the cap; 8 of 75 solo, 0.240 population | KL stop fired on 83 percent of updates, 2.5 of 4 epochs on average |
| k_strong_s19 | 2026-12-08 04:03 | 1.67 | 3,150 (cap) | no criterion; hunt 1 passive and beat 1 forced; beat 3 at the cap; 10 of 75 solo, 0.160 population | KL stop on 66 percent of updates, 2.7 of 4 epochs |
| k_strong_s20 | 2026-12-08 05:43 | 1.67 | 3,150 | criterion no; forced: hunt 1 passive, beat 1; beat 3 at the end; 2 of 75 solo, 0.200 population | KL stop on 62 percent of updates, 2.9 of 4 epochs |
| k_strong_s21 | 2026-12-08 07:23 | 1.62 | 3,150 | criterion no; forced: hunt 1 passive, beat 1; beat 3 at the end; 0 of 75 solo, 0.120 population | KL stop on 65 percent of updates, 2.7 of 4 epochs |
| k_strong_s22 | 2026-12-08 09:00 | 1.91 | 2,102 | criterion yes at 2102; forced: beat 23; generalise at the end; 7 of 75 solo, 0.227 population | KL stop on 86 percent of updates, 2.5 of 4 epochs |
| k_mild_s16 | 2026-12-08 10:55 | 2.65 | 3,150 | criterion no; forced: beat 3; generalise at the end; 5 of 75 solo, 0.173 population | KL stop on 43 percent of updates, 3.4 of 4 epochs |
| k_mild_s19 | 2026-12-08 13:34 | 1.79 | 2,691 | criterion yes at 2691; forced: none; generalise at the end; 12 of 75 solo, 0.307 population | KL stop on 43 percent of updates, 3.2 of 4 epochs |
| k_mild_s20 | 2026-12-08 15:22 | 2.33 | 3,150 | criterion no; forced: hunt 1 passive, beat 1; beat 23 at the end; 11 of 75 solo, 0.213 population | KL stop on 51 percent of updates, 3.1 of 4 epochs |
| k_mild_s21 | 2026-12-08 17:41 | 2.55 | 3,150 | criterion no; forced: none; generalise at the end; 11 of 75 solo, 0.200 population | KL stop on 39 percent of updates, 3.5 of 4 epochs |
| k_mild_s22 | 2026-12-08 20:15 | 1.61 | 3,150 | criterion no; forced: hunt 1 passive; beat 3 at the end; 11 of 75 solo, 0.160 population | KL stop on 58 percent of updates, 2.8 of 4 epochs |

Cost per iteration by lesson in `control_s22` (seconds, six workers, 64 games per update; the session's own agents
shared the CPU for the first two hours): survive 2.42, survive the rules 3.12, hunt 1 passive 1.46, hunt 1 aggressive
0.66, beat 1 1.54, beat 3 1.88, beat 7 2.66, beat 11 3.32, beat 23 5.33. A run that spends its last 1,000 iterations
on beat 23 costs about 1.5 h there alone; a run that stops at the criterion before beat 23 costs under 2 h.

Projection: the manifest's 4.5 h a cell was set from the 0.12.0 benchmark at the full field; the measured whole-run
cost is 2.4 h for a cell that reaches the cap, so 6A's eleven cells project to about 24 to 30 h (the manifest
estimate of 49.5 h stands as the upper bound until more cells finish), and 6A to 6C together to about 75 to 90 h of
the 296 h. The estimate is revised here after every finished cell; the ledger `results/exp6a_target_kl.ledger.json`
holds the actual hours.

CPU sharing during 6A: the parallel-track agents (2026-12-07 23:35 to 2026-12-08 01:00) and the 0.12.2 lanes'
targeted tests (from 02:10, niced) share the machine with the running cell, so 6A's per-cell hours carry that
perturbation; the stage pages report wall clock as a secondary outcome against control_s22 and say so.

Spent against the 296 h authorisation at 2026-12-08 05:45: pilot 0.64 h (under the earlier two-hour cap) and 6A 22.33 h, complete (eleven cells, mean 2.03 h a cell against the planned 4.5 h; the stage used 45 percent of its 49.5 h estimate). Remaining of the 296 h: 273.0 h.

### 6.2 Revised projections (2026-12-11)

Revised after the owner's approvals of 2026-12-11 ([RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md), item 3: "the
compute projections are revised"). Two kinds of per-cell figure appear below and are labelled on every row:

- **Measured on 0.12.1.** From the orchestrator ledgers: 6A's eleven cells took 22.33 h, mean 2.03 h a cell
  (`results/exp6a_target_kl.ledger.json`; section 6.1); 6B's five complete cells (the linear cells) took 6.32 h
  (`results/exp6b_lr_schedule.ledger.json`; [analyses/EXP6B_LOG.md](analyses/EXP6B_LOG.md)). The 1.9 h a cell used
  for the cells still to run on 0.12.1 is the planning mean adopted in this revision: 6A's ten treatment cells
  averaged 1.99 h and 6B's five linear cells 1.27 h (every linear run met the criterion and stopped early), and a
  cosine or lesson-reset cell that misses the criterion runs to the cap and costs about what a 6A cell did, so
  1.9 h sits near the 6A figure and above the linear one.
- **Standardised estimate on 0.12.2.** The 0.12.1 measurement divided by 1.25, the speedup the release candidate
  measured on one workload: a warm full-field 64-game iteration at six workers, three repetitions, the idle machine,
  2026-12-08 22:10, 4.41 s to 3.53 s (the release branch's `CHANGELOG.md`, 0.12.2 Measured;
  [ENGINEERING_HEALTH.md](ENGINEERING_HEALTH.md) section 11). Early-ladder iterations and the tournament were not
  measured, and the plan's workload-weighted expectation was 1.13 to 1.15x a run
  ([designs/MAINT_0122_PLAN.md](designs/MAINT_0122_PLAN.md) 4.3), so the 0.12.2 rows may understate hours by up to
  about a tenth (6D 57 h and 6E 28 h at 1.14x). Nothing has yet run on 0.12.2; these rows become measurements when
  it does.

| Stage | Cells | Per-cell basis | Hours | Status (2026-12-11) |
| --- | --- | --- | --- | --- |
| 6A | 11 | measured on 0.12.1 | **22.33** actual | complete 2026-12-08 21:51 |
| 6B | 10 | five cells complete and measured on 0.12.1 (the linear cells, 6.32 h); five cosine cells (cosine_s16 running) at 1.9 h | **about 16** (6.32 spent, 9.5 projected) | running; resumed 2026-12-11 13:09 after the disk suspension |
| 6C | 10 | 1.9 h a cell on 0.12.1 | **about 19** | next, on 0.12.1 under its frozen manifest |
| 0.12.2 verification and merge | 0 | profiler and reproduction checks, minutes to an hour, with nothing running | not campaign hours | between 6C and 6D |
| 7D cross-tournament | tournaments only | the owner's separate authorisation (item 8) | **up to 4**, tracked apart, not in the total | between 6C and 6D, after P2, P3 and P8 are validated and the design is frozen and reviewed |
| 6D | 32 | 2.03 h / 1.25 = 1.62 h, standardised estimate on 0.12.2 | **about 52** | after the merge, on 0.12.2 with fresh controls at seeds 23 to 30 |
| 6E | 8 | a 128-game cell at about twice a 64-game cell (the 0.12.0 fit gives 8.05 / 4.41 = 1.83 per iteration, section 1), 3.25 h, standardised estimate on 0.12.2 | **about 26** | after 6D, on 0.12.2 |
| **Remaining, 6B to 6E** | 60 | | **about 113** | of the 273.0 h that remained after 6A |

Arithmetic: 6.32 + 5 x 1.9 = 15.8; 10 x 1.9 = 19; 32 x 2.03 / 1.25 = 52.0; 8 x 2 x 2.03 / 1.25 = 26.0; 15.8 + 19 +
52 + 26 = 112.8. Against plan A's remaining stage caps (6B 40, 6C 40, 6D 128, 6E 58; 266 h) the projection is
42 percent. Spent against the 296 h at 2026-12-11 13:09: 22.97 h at 6A's close plus 6B's 6.32 h, 29.29 h;
266.7 h unspent. If the projection holds and nothing reruns, about 160 h of the authorisation stay unspent. The
section 3.3 band still applies to the projection itself (0.75x to 1.5x: 85 to 170 h).

**The owner's rule on savings** (RESEARCH_DECISIONS.md 2026-12-11, items 3 and 12): machine-hours saved against the
authorisation are not authorisation for new campaigns. Every new campaign needs its own authorisation; the 7D
cross-tournament's four hours are the only addition approved, and they are tracked separately from the 296 h.
Unspent hours are reported, not spent.

### 6.3 6B actuals (2026-12-11)

Ten schedule cells, ledger hours 12.43 (control_s22's 2.40 h sits in 6A's ledger; training clocks, the wall clock includes a 3.5 h sleep in cosine_s16 and the
suspension of 2026-12-09 to 2026-12-11). Per cell 0.80 to 2.65 h; schedule runs that met the criterion early stopped
at 1,568 to 2,405 iterations, which is why the stage cost under a third of its 40.5 h estimate. Spent against the
296 h at 2026-12-11 22:45: pilot 0.64, 6A 22.33, 6B 12.43, in all 35.40 h; remaining 260.6 h. 6C's projection at the
6B pace: about 12 to 20 h on 0.12.1.

### 6.4 6C actuals (2026-12-12)

Ten treatment cells, 14.51 ledger hours (0.80 to 2.32 h a cell; every run met the criterion and stopped early, at
1,555 to 2,850 iterations). Screening stages 6A to 6C together: 49.27 h against plan A's 120 h cap. Spent against the
296 h at 2026-12-12 19:00: pilot 0.64, 6A 22.33, 6B 12.43, 6C 14.51, in all 49.91 h; remaining 246.1 h. 6D (32 cells)
and 6E (8 cells at 128 games) on 0.12.2 project to about 78 h. 7D is tracked separately (up to 4 h; about 3.1 h
planned at the measured lower-bound rate).

### 6.5 7D actuals (2026-12-12, separate 4 h authorisation)

Tier 1 19:48 to 20:39 (51,900 games, 0.85 h), the anchor block 20:39 to 21:00 (3,300 games, 0.35 h; the coward and
brawler fields play slower games), tier 2 21:01 to 21:49 (36,150 games, 0.8 h, admitted by rule A): 2.0 h of the 4 h,
about 17 to 21 games a second on 0.12.2 plus the outcome recording against the 5 a second planned. Experiment 6's
296 h are untouched by 7D: 49.91 h spent, 246.1 h remaining.

### 6.6 6D actuals (2026-12-14)

32 cells, 41.46 ledger hours (`results/exp6d_interaction.ledger.json`; 0.46 to 2.33 h a cell), against the manifest's
128 h cap and the 52 h projection of 6.2. By arm, wall hours from EXP6D_LOG.md: d_control 13.57, d_kl 12.80, d_sched
6.71, d_both 8.39; the schedule arms stopped on the criterion early. Spent against the 296 h at 2026-12-14 15:29:
pilot 0.64, 6A 22.33, 6B 12.43, 6C 14.51, 6D 41.46, in all 91.37 h; remaining 204.6 h. 6E (eight new 128-game cells)
waited for the owner's choice of base configuration (analyses/EXP6D_RESULTS.md 5.3); it was superseded on
2026-12-21 by 6F (6.7).

### 6.7 6F stage 1 plan (2026-12-21, approved, not launched)

Within the 296 h authorisation, 204.6 h remaining at approval. Calibration rerun done: 0.52 h of wall clock plus
about 1 minute of profiling, so 91.91 h spent and about 204.1 h remaining at the launch of stage 1
(analyses/EXP6F_CALIBRATION.md). Stage 1, 32 cells: expected about
58 h (C64 13.4, C128 25.5, S64 6.6, S128 12.6, from 6D's measured cells), upper planning figure 91.2 h, manifest
`max_hours` 95 h, escalation line 75 h enforced by the lead (no new cell past it without the owner),
`max_hours_per_cell` 12 h. About 109 h remain after a stage at the cap. Stage 2 (S128g, about 12 to 32 h plus 6 to
10 h of reference reruns) is not authorised; it is put to the owner after stage 1 (designs/EXP6F_DESIGN.md 8, 9).

Launched 2026-12-21 13:53:39 from a06797a. Two figures are kept separately, as the owner directed on
2026-12-22: active compute time, the orchestrator's monotonic clock (excludes system sleep on macOS), and elapsed
wall-clock time from the ledger's start and end stamps, including interruptions. Spend against the 296 h is
counted on elapsed wall clock, the larger figure. Only f_s64_s45 differs by more than rounding (2,230.5 s asleep,
analyses/EXP6F_LOG.md, deviation 1).

| Block | Seed | Cells | Active (h) | Elapsed (h) | Interruptions (h) | Cumulative elapsed | Remaining of 296 h |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 45 | f_s64 1.19 (1.81 elapsed), f_c64 1.73, f_c128 2.03, f_s128 1.44 | 6.40 | 7.02 | 0.62 | 7.02 | about 197.1 h |
| 2 | 43 | f_s64 0.97, f_c128 2.46, f_c64 1.83, f_s128 1.60 | 6.87 | 6.87 | 0.00 | 13.89 | about 190.2 h |
| 3 | 44 | f_s64 1.09, f_c128 6.05, f_s128 2.54, f_c64 2.06 | 11.74 | 11.74 | 0.00 | 25.63 | about 178.5 h |
| 4 | 39 | f_s128 1.72, f_s64 0.75, f_c64 1.37, f_c128 5.12 | 8.97 | 8.97 | 0.00 | 34.60 | about 169.5 h |
| 5 | 46 | f_s64 0.49, f_c128 5.43, f_s128 1.04, f_c64 1.88 | 8.84 | 8.84 | 0.00 | 43.44 | about 160.7 h |
| 6 | 41 | f_c128 3.55, f_s128 1.26, f_c64 2.38, f_s64 0.70 | 7.89 | 7.89 | 0.00 | 51.32 | about 152.8 h |
| 7 | 40 | f_c64 1.87, f_s64 0.93, f_c128 1.96, f_s128 0.59 | 5.34 | 5.34 | 0.00 | 56.66 | about 147.4 h |
| 8 | 42 | f_s64 0.78, f_c64 2.58, f_s128 1.13, f_c128 3.59 | 8.07 | 8.07 | 0.00 | 64.74 | about 139.4 h |

Block 1 against the plan's per-block expectation (58 h / 8 = 7.25 h): 6.40 h active, 7.02 h elapsed. The
orchestrator's own between-cell gaps (about 5 s each) are not counted in either figure.
Block 2: 6.87 h active and 6.87 h elapsed (the four cells differ by 2.0 s in all, rounding), no sleep. Two blocks
average 6.95 h elapsed, which projects to about 55.6 h for the stage, under the 58 h expectation and the 75 h
escalation line; the C64 and C128 cells dominate and vary by seed, so this projection is rough.
Block 3: 11.74 h active and 11.74 h elapsed, no sleep; f_c128_s44 ran 6.05 h, censored after 2,000 iterations on
the 23-opponent lesson at normal speed per iteration. Three blocks average 8.54 h elapsed, which projects to about
68.3 h for the stage: still under the 75 h escalation line, but above the 58 h expectation. The projection is
recomputed at each block boundary, and the owner is told before it reaches 75 h.
Block 4: 8.97 h active and 8.97 h elapsed, no sleep; f_c128_s39 ran 5.12 h, censored after 2,000 iterations on the
23-opponent lesson, the same course as f_c128_s44. Four blocks average 8.65 h elapsed, which projects to about
69.2 h for the stage, under the 75 h escalation line.
Block 5: 8.84 h active and 8.84 h elapsed, no sleep; f_c128_s46 ran 5.43 h to the 3,150-iteration cap. Five blocks
average 8.69 h elapsed, which projects to about 69.5 h for the stage, under the 75 h escalation line.
Block 6: 7.89 h active and 7.89 h elapsed, no sleep. Six blocks average 8.55 h elapsed, which projects to about
68.4 h for the stage, under the 75 h escalation line.
Block 7: 5.34 h active and 5.34 h elapsed, no sleep, the fastest block. Seven blocks average 8.09 h elapsed, which
projects to about 64.8 h for the stage, under the 75 h escalation line.
Block 8: 8.07 h active and 8.07 h elapsed, no sleep inside any cell; f_c128_s42 ran 3.59 h to the 3,150-iteration
cap. Stage 1 total: 64.11 h active and 64.74 h elapsed over 32 cells (the difference, 0.62 h, is f_s64_s45's sleep),
against the plan's 57 to 61 h expectation and under the 75 h escalation line; about 139.4 h of the 296 h remain.
The machine slept at 06:40:58 on 2026-12-24, 17 s after the last cell ended at 06:40:41 and caffeinate exited with
the orchestrator; that sleep is outside every cell and is not counted.

**Ledger verification, 2026-12-25 (the owner's item 9).** Every orchestrator ledger under `results/` was summed two
ways: active (monotonic seconds) and elapsed (wall span from each attempt's start and end stamps).

| Stage | Ledger attempts | Active (h) | Elapsed (h) | Note |
| --- | --- | --- | --- | --- |
| Pilot | 4 | 0.64 | 0.64 | |
| 6A | 11 | 22.33 | 22.33 | |
| 6B | 10 | 12.43 | 15.84 | cosine_s16 slept about 3.41 h (lid closed; analyses/EXP6B_LOG.md); counted at active time when spent |
| 6C | 10 | 14.51 | 14.51 | |
| 6D | 32 | 41.46 | 41.48 | d_kl_s30 differs by 35 s, below the 60 s threshold; not noted before, recorded here |
| 6F calibration | (not in a ledger) | 0.54 | 0.54 | 0.52 h rerun plus about 1 minute of profiling |
| 6F stage 1 | 32 | 64.11 | 64.74 | f_s64_s45's sleep, deviation 1 |
| **All** | | **156.02** | **160.08** | |

The running figure of about 139.4 h remaining (139.35 h) mixes the two clocks: 6B is counted at active time and 6F
stage 1 at elapsed time. On one clock throughout, about 139.98 h remain on active time and about 135.92 h on elapsed
time. Earlier stage totals are left as recorded; the lead proposes the elapsed figure, 135.9 h, as the conservative
planning number from here, and the owner decides which figure is authoritative.

### 6.8 6F stage 2 actuals (2026-12-26)

The owner set the official remaining budget at 135.92 elapsed machine-hours on 2026-12-25 (RESEARCH_DECISIONS.md)
and allocated a stage 2 ceiling of 33 h, 40 h for confirmation and replication, and 62.92 h for exploratory work.

| Category | Hours | Note |
| --- | --- | --- |
| Elapsed (launch 00:30:24 to end 17:28:41) | 16.97 | the official clock |
| Active (ledger, monotonic) | 16.95 | |
| Sleep and interruptions | 0.00 | no sleep entry in the power log during the stage; largest per-run gap 1.4 s |
| Training, evaluation and confirmation (eight S128g runs) | 11.00 | 1.65 + 1.33 + 1.06 + 0.81 + 2.13 + 1.32 + 1.74 + 0.96 |
| Calibration and benchmark (four S128 reference reruns) | 5.95 | 1.06 + 1.58 + 0.61 + 2.70; timing and determinism checks, not replications |
| Recovery and reruns | 0.00 | no run failed, stalled or was retried |
| Analysis | under 0.1 | the registered analysis and the sleep check, not on a ledger |

Remaining after stage 2, elapsed clock: 135.92 - 16.97 = 118.95 h. Unused stage 2 allocation (33 - 16.97 = 16.03 h)
returns to the unallocated budget, as the owner directed. The confirmation and replication reserve (40 h) and the
exploratory reserve (62.92 h) are untouched; together with the returned 16.03 h they account for the 118.95 h.
Neither reserve authorises a campaign.

## 7. Deadline-driven resource planning (from 2026-12-26)

The owner replaced the fixed cumulative allocation with deadline-driven planning (RESEARCH_DECISIONS.md, 2026-12-26,
item 2). Sections 1 to 6 stay as the historical record. The 118.95 elapsed machine-hours "remaining" after 6F stage 2
is historical accounting and no longer limits execution. The planning question is now: what is the most rigorous
research that fits before June 14, 2027?

### 7.1 Machine capacity to June 14, 2027

From 2026-12-27 to 2027-06-14 inclusive there are 170 days. The machine runs one heavy experiment at a time (concurrency 1;
stage timings assume the six-worker pool). With the mandatory 210 s cooldown between runs, the capacity is set by
the hours the machine can be left running, not by an allocation:

| Assumption | Hours a day | Days | Machine-hours | Note |
| --- | --- | --- | --- | --- |
| Conservative | 12 | 170 | about 2,040 | the owner uses the laptop the rest of the time |
| Expected | 16 | 170 | about 2,720 | overnight plus idle daytime |
| Upper | 20 | 170 | about 3,400 | rarely achievable; thermal holds and travel reduce it |

Every figure is gross. The cooldown takes 210 s a run: about 2 to 6 percent of a 1 to 3 h run. Thermal extensions,
sleeps and the owner's own use come off it too. The roadmap plans against the conservative figure and escalates if
the planned load exceeds it.

**2026-12-28.** The 6G forecasts were recomputed with the measured diagnostic overhead: P0 + P1 is 1,409.8 h expected and
2,078.6 h conservative against 2,163.2 and 1,622.4 h plannable from December 28 ([designs/ROADMAP_JUNE_2027.md](designs/ROADMAP_JUNE_2027.md) 14.7).

### 7.2 What each experiment records (unchanged in kind, extended)

Elapsed machine-hours (the official clock); active compute (ledger, monotonic); CPU-hours where measurable;
accelerator-hours if any are used; training, evaluation and confirmation time; sleep and interruptions; thermal
holds and cooldown time (new, separate from scientific stopping); peak memory and disk; benchmark and calibration
cost; efficiency (for example machine-hours per seed and per confirmatory contrast); expected against actual
completion.

### 7.3 Experiment-level limits

Each manifest keeps its own ceiling (`max_hours`), per-run limit (`max_hours_per_cell`), progress watchdog and retry
policy. A projection that would exceed the experiment's ceiling pauses the experiment and goes to the owner before
the ceiling is crossed. The ledger and this page are updated after every experiment.

### 7.4 Downtime by cause (standing requirement, owner 2026-12-28)

Cooldowns, thermal holds and sleep are recorded by the orchestrator in each ledger's `thermal` block; technical failures
are the failed attempts in each cell's `history`. Approval delays are recorded here by hand: the time the machine sat
idle because a launch waited for an owner decision. Idle time between orchestrator invocations for other reasons
(engineering, analysis, documentation) is recorded here too.

| From | To | Hours | Cause | Waiting for |
| --- | --- | --- | --- | --- |
| 2026-12-27 evening | 2026-12-28 (6G stage 1 launch) | to be filled at launch | approval and pre-launch gates | the 6G stage 1 budget decision, gates 5 and 6 |
