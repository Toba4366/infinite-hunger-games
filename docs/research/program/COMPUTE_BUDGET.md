# Compute budget: experiment 6

The resource plan the charter requires before a long matrix launches
([RESEARCH_CHARTER.md](RESEARCH_CHARTER.md), Compute), for the design in
[designs/EXP6_DESIGN.md](designs/EXP6_DESIGN.md). Drafted 2026-12-07 at release 0.12.0 (`15deb68`); nothing has
run. Section 5 is the running total the operations role fills in.

**Authorised today:** two aggregate machine-hours for new pilots, no paid compute. **Spent since the mandate:** 0 h.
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
