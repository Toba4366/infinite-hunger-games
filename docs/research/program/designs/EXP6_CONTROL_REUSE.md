# Experiment 6: may the archived 5b `batch64` cells serve as control seeds 16, 19, 20 and 21?

*Independent scientific validation (track F; evidence grade: validation, no new run), 2026-12-07 night, written against main at `02d787b` (release 0.12.1)
while stage 6A's `control_s22` was running. Every claim below names the file it was read from; nothing under
`results/` was modified. The question: may `results/batch64_s16_20261106_143422`, `batch64_s19_20261107_032040`,
`batch64_s20_20261107_092533` and `batch64_s21_20261107_122812` (run on 0.11.1, commit `ea579f6`, 2026-11-06 to
11-07) stand as the control arm's seeds 16, 19, 20 and 21 in stages 6A, 6B and 6C, whose control is the same
configuration run on 0.12.1 (`control_s22`, running now)?*

**Verdict: approved with conditions.** The configuration is identical field for field on everything that reaches
the simulator, the optimiser, the curriculum and the tournament; the five 0.12.0 fields that did not exist in 0.11.1
are at their off defaults; the artefacts are complete; the four cells were the only 64-game cells ever run at those
seeds and were fixed before experiment 6 existed. The reproduction evidence is narrower than the write-ups imply
(one seed, 300 of 3,150 iterations, learning rows only, the early ladder), and the wall-clock outcome cannot use the
archived cells at all. The conditions in section 6 close those gaps at a cost of minutes, not hours.

## 1. What was compared, and how

| Source | Role |
| --- | --- |
| `results/batch64_s<seed>_*/config.json`, four files | the archived cells |
| `results/exp6_pilot/control_s16_20261207_210722/config.json` | the pilot's control (F-077, check 2) |
| `results/control_s22_20261207_233152/config.json` | stage 6A's new control, started 23:31 on `02d787b` |
| `experiments/manifests/exp6a_target_kl.yaml`, `exp6b_lr_schedule.yaml`, `exp6c_lesson_reset.yaml`, expanded with `python3 experiments/orchestrate.py <manifest> --dry-run --results <scratch>` | the commands the stages run |
| `experiments/run_experiment5b.sh`, block 1 | the command the archived cells ran |
| `hunger_games/config.py`, `training/reinforce.py` (`RLConfig`), `training/ppo.py` (`PPOConfig`) | the field lists |
| `git diff --stat ea579f6 02d787b -- hunger_games/` and the diff of `training/reinforce.py`, `common.py`, `retention.py` | what changed in the code between the two versions |
| `CHANGELOG.md` 0.12.0 and 0.12.1, `docs/research/README.md` "Experiment compatibility" | what the golden baseline does and does not cover |

The 96 flattened keys of the six `config.json` files were diffed by a small script; the 300-row reproduction of
check 2 was replayed independently (section 3); the stage commands were compared with the launcher's as sets of
flag-value pairs.

## 2. Field-by-field verification

Only fields that differ, or that are new since 0.11.1, are listed. Every other key of `config.json` (the whole
`base_config` block: `SimulationConfig` with `max_days` 24, 24 players, the voting field, `cannon_and_sky` on,
`endgame_instinct` off, `NeuralConfig.hidden_layers` (64, 32), `legal_mask` False, `input_mask` and `action_mask`
None, `RewardConfig` at defaults (`discount` 0.98); the `criteria` and `win_bars` blocks; and 21 of the 26
PPO settings) is byte-identical across the four archived cells, the pilot control and `control_s22`.

| Field | Archived `batch64_s*` (0.11.1) | `control_s22` (6A, 0.12.1) | Pilot `control_s16` | Reading |
| --- | --- | --- | --- | --- |
| `code.commit` / `describe` | `ea579f6` / `v0.11.1` | `02d787b` / `v0.12.1-3-g02d787b` | `78b57dd` / `v0.12.1` | The three commits after the tag (`e067687`, `f9d49b5`, `02d787b`) touch no file under `hunger_games/` (`git diff --stat 78b57dd 02d787b -- hunger_games/` is empty). |
| `variants[0].settings.lr_schedule` | absent | `constant` | `constant` | New in 0.12.0; `constant` is the 0.11.1 behaviour (`scheduled_learning_rate` returns `learning_rate`). |
| `lr_min`, `lr_horizon`, `lr_lesson_decay` | absent | 0.0, None, 0.0 | same | New; inert under `constant`. |
| `target_kl` | absent | None | None | New; None means four unconditional passes, as in 0.11.1 (`PPOConfig`, `training/ppo.py` line 42). |
| `comparison.seed` | 16, 19, 20, 21 | 22 | 16 | The design's S1. |
| `comparison.name` | `batch64_s<seed>` | `control_s22` | `control_s16` | Names only. |
| `comparison.results_dir` | `results` | absolute path | absolute path | The orchestrator passes `--results`; no effect on outcomes. |
| `comparison.tournament_games` | 75 | 75 | **30** | The pilot did not play the archived tournament configuration. |
| `comparison.population_tournament_learners` | 6 | 6 | **0** | Both the launcher and the manifests leave `--population-learners` at the runner's default, 6, in 0.11.1 (`git show ea579f6:hunger_games/research/comparison.py`, line 166) and in 0.12.1 (`experiments/run_comparison.py` line 335). The pilot turned it off by design. |
| `comparison.extended_iterations` | 3000 | 3000 | **150** | The pilot's 150 + 150. |
| `finished_at`, `resumed_from`, `resumed_variants` | absent | present (0.12.1 atomic artefacts) | present | Bookkeeping; `complete.json` is a new file, not a new column. |

Everything the task asked to check, with where it was read:

- **Curriculum and promotion criteria.** `comparison.alpha` 0.01, `margin` 0.03, `spend_alpha` True,
  `confirmation_games` 60, `lesson_patience` 1000, `win_window` 5, `until_win_rate` 0.5, `stall_windows` 2,
  `lesson_bars` {}, `hunt_learners` None, curriculum `lessons_combat`: identical in all six files. `criteria.ppo`:
  chance 0.0717, margin 0.03, 7 of 30 then 10 of 60, identical.
- **Reward function.** `base_config.reward` is at `RewardConfig` defaults in all six files (discount 0.98, `approach`
  0, potentials 0). The 0.995 discount the cells train with is the variant's `config_overrides` entry
  (`{"reward.discount": 0.995}`, from the launcher's `--config reward.discount=0.995`), identical across the six
  files and applied in every run folder's `config.json` (`simulation.reward.discount` 0.995).
- **Action masks and observation features.** `neural.legal_mask` False, `input_mask` and `action_mask` None in all
  six; `lessons_combat` carries no mask (the launcher's block 2 is the masked `lessons_full` pair, not these cells).
- **Architecture and optimiser.** `hidden_layers` (64, 32), `learning_rate` 1e-3, `value_learning_rate` 3e-3,
  `entropy_bonus` 0.001, `max_grad_norm` 5.0, `clip_ratio` 0.2, `update_epochs` 4, `minibatch_size` 256,
  `gae_lambda` 0.95, `episodes_per_epoch` 64, `learners_per_game` 1, `value_hidden` (32,), `retention_games` 5:
  identical.
- **Seed policies.** `validation_games` 6, `validation_seed` 90000, `rotate_validation` True: identical. The
  tournament plays game seeds `50000 + i` for `i` in 0 to 74 in both versions (`comparison.py` line 733 on main,
  line 633 at `ea579f6`); `play_rl_episode` replaces the config's seed with that game seed
  (`training/reinforce.py` line 277), so **every run of every arm, archived or new, plays the same 75 solo and the
  same 75 population games**. This makes the archived tournaments directly comparable with the new ones. It also
  means the design's section 4 sentence "the runner draws the tournament's game seeds from the run seed" is wrong:
  the run seed does not enter the tournament's games (condition 4).
- **Stopping criteria and budgets.** 150 + 3,000 iterations, `--until-win 0.5`, window 5, patience 1,000, stall
  windows 2: identical. The dry-run expansion of each manifest's `control_s22` cell equals the launcher's block-1
  command as a set of flag-value pairs (the only difference is `--name`); the treatment cells add exactly one
  `--cold-set` (6A), two (6C: schedule, decay) or three (6B: schedule, floor, horizon).
- **Metric definitions.** `results.csv` has the same 24 columns in all five finished folders (`variant` through
  `lines_of_code`); the 0.12.1 runner added `complete.json` and `verdict.json`, not columns. The archived
  `learning.json` rows lack `extra_kl`, `extra_learning_rate`, `extra_update_epochs` and `extra_early_stopped`;
  the 0.12.1 control's rows carry `extra_learning_rate` 1e-3 and the other three as NaN, false or 4. An analysis
  that reads the control's `extra_kl` has no values from any control run, archived or new (condition 5).
- **Artefact completeness.** `python3 experiments/check_runs.py --legacy <folder>` reports all four complete
  ("results.csv, summary.json and 1 learning.json, no marker"). Each has `results.csv`, `summary.json` (table,
  tournament, population_tournament, learning), `report.md`, `results_table.tex`, `runs/ppo_*/{champion.json,
  config.json, learning.json, history.json, events.txt}`, `runs_first_budget/ppo_*/` (150 rows), `promotions/
  promotions.csv`, `retention/`, `behaviour/` and `analysis/`. Row counts: 3,150; 3,150; 1,808; 2,836.
- **Absence of outcome-based selection.** The seeds 16, 19, 20 and 21 are the frontier's, fixed in October before
  5b (`docs/results/frontier/paper.md`, cited by `EXP6_DESIGN.md` 1.2); block 1 of `run_experiment5b.sh` runs
  exactly `FRONTIER_SEEDS="16 19 20 21"` under a `saved` guard; `results/experiment5b_log.txt` records one
  "saved to" line per cell (lines 18930, 22085, 23899, 26741) and no Traceback, kill or resume. A grep of
  `results/*/config.json` for `episodes_per_epoch: 64` finds only these four, experiment 5's single-seed
  `batch_e64_20261006_065053` (seed 16, `d416034`, 0.10 rules, a different budget: not a candidate control) and
  the 2026-12-07 pilot and 6A folders. The reproduction check named `batch64_s16` in the design (section 5, check
  2) before the pilot ran. Experiment 6 was designed on 2026-12-07, a month after the cells finished. There was no
  pool of candidate cells to choose from.

## 3. The reproduction evidence, and its exact scope

Replayed independently today: the archived `batch64_s16` rows 0 to 149 (`runs_first_budget/ppo_20261106_145233/
learning.json`) and 150 to 299 (`runs/ppo_20261107_031950/learning.json`, which holds all 3,150) against the pilot
control's 150 + 150 rows, on 25 keys (`best_score`, `copy_kills`, `entropy`, `extra_confirmation`,
`extra_hidden_layers`, `extra_morph_kl`, `extra_normalised_entropy`, `extra_policy_loss`, `extra_retention`,
`extra_value_loss`, `hunt_rate`, `iteration`, `judged`, `judged_bar`, `judged_metric`, `kills`, `lesson`,
`loot_rate`, `mean_length`, `mean_score`, `opponents`, `stage`, `val_score`, `val_win_rate`, `win_rate`),
excluding `seconds`, `cumulative_seconds`, `memory_mb` and the four new extras, NaN equal to NaN: **300 rows, 0
mismatches.** F-077's check 2 holds.

What those 300 rows exercised, from `batch64_s16/promotions/promotions.csv`: the `survive` lesson (12 confirmation
attempts, so the alpha-spending bar up to k = 12), its promotion at iteration 114, `survive the rules` (2 attempts),
its promotion at 124, and 176 iterations of `hunt 1 passive` with its validation rotation and retention rows. Equal
`extra_confirmation` and `extra_retention` values mean the confirmation batches and the retention panel were
replayed, not only the training games.

What was **not** reproduced, by anyone, on 0.12.x:

| Not reproduced | Covered elsewhere? | Which comparison it touches |
| --- | --- | --- |
| Lessons `hunt 1 aggressive` to `beat 23` under a trainer (iterations 300 to 3,149) | The golden baseline plays every combat lesson's games bit for bit with a `batch64_s21` champion, and PPO's update on 1, 4 and 6 workers; it does **not** cover a trainer with a `Curriculum` attached (`docs/research/README.md`, "What is still not covered") | time-to-criterion, ladder climb, per-lesson durations |
| Forced promotions by the patience (each archived cell had one or two) and the `stall_windows` rule | Not by the goldens. The diff of `training/reinforce.py`, `common.py` and `retention.py` between `ea579f6` and `02d787b` contains no changed line mentioning confirm, patience, alpha, spend, forced or promotion other than the new `_promotion_epoch` for the schedules; the changes are the worker pool, stall detection, atomic artefacts and `scheduled_learning_rate` | per-lesson durations, forced-promotion counts (6A's H2, 6C's H1) |
| The runner's own criterion at the top (seed 20 passed at 1,808, seed 21 at 2,836) | Not by the goldens; same code-diff argument | time-to-criterion, the primary efficiency outcome |
| The 75-game solo tournament and the 75-game six-copy population tournament through the runner | The goldens cover the champion loader and a saved champion playing a seeded game action for action; `summarise_tournament` and the tournament loop are "research tooling that reads a run folder", uncovered | solo wins (the primary competence outcome, 11, 9, 5, 12 of 75) and population wins |
| Seeds 19, 20, 21 at any iteration | By induction from determinism: the simulator and update are seeded, outcomes are identical across worker counts (goldens) and across a month and two releases (the 300 rows) | all |

The induction is sound for a deterministic program whose relevant code paths did not change, and the code diff
says they did not; but "did not change by inspection" is weaker than "replayed and equal". The one outcome that
carries the stages' competence primary, the tournament, has never been replayed through the 0.12.x path for these
champions, and it can be, cheaply (condition 2).

Machine load is not a confounder for outcomes: seed 16's 12.8 hours on a shared machine produced the same rows as
the pilot's 0.15 hours. It is a confounder for wall clock (section 5).

## 4. Which comparisons depend on the reused controls

Each of 6A, 6B and 6C has two treatment arms at S1 = {16, 19, 20, 21, 22} against one control arm. Per stage:

| Analysis (design 1.7) | Depends on the archived cells | Does not |
| --- | --- | --- |
| Paired-by-seed differences and their bootstrap | 8 of 10 pairs: `<arm>_s16` against `batch64_s16`, `_s19`, `_s20`, `_s21` likewise, for both arms | the two pairs at seed 22 (`<arm>_s22` against `control_s22`) |
| Welch and Mann-Whitney on per-run solo wins | 4 of the 5 control runs (11, 9, 5, 12) | `control_s22` |
| Pooled count, Wilson, Fisher | 300 of the control's 375 games | 75 |
| Kaplan-Meier, log-rank, restricted mean time to criterion | 4 of 5 control runs: events at 1,808 and 2,836, censored at 3,150 twice | `control_s22` |
| Ladder climb (iterations to enter beat 23) | 4 of 5: 2,362; 2,566; 1,710; 1,745 | `control_s22` |
| Per-lesson durations, stratified log-rank | 4 of 5 ledgers | `control_s22` |
| Wall clock (hours to criterion, total hours, iterations per hour) | **cannot use the archived cells** (section 5) | `control_s22` only |
| Mechanism diagnostics | entropy, forced promotions and confirmation attempts are in the archived rows and ledgers; `extra_kl` is in no control run | |
| The ranking statistic for 6D's arm choice (mean solo wins over S1) | the control's mean is four fifths archived | |

Across the three stages that is 24 of 30 paired contrasts and, in every run-level test, four of five control
observations. 6D and 6E run a fresh control at S2 (design 2.4) and depend on the archived cells only through the
choice of A* and S*, which the design fixes from S1 data before any S2 run.

A second, non-statistical dependence: the control's values at these seeds are known (11, 9, 5, 12 of 75; criterion at
1,808 and 2,836), and the levels of 6A were chosen on 2026-12-07 with that knowledge available. The protection is the
one the design already has: the arms and levels are written in manifests frozen by hash before the first run
(`results/exp6a_target_kl.ledger.json`, `manifest.sha256`), the levels came from the pilot's KL monitor and not
from the control's outcomes, and there are no interim looks. It is worth one sentence in each stage's write-up.

## 5. Wall clock: the archived cells are not a control

0.12.0 made the 64-game, six-worker iteration 2.10 times faster (9.26 s to 4.41 s, `CHANGELOG.md` line 413), and
the archived cells took 12.8 (shared machine), 6.1, 3.0 and 5.9 hours (`docs/results/batch64/cells_batch64.csv`,
`train_seconds` 45,910; 21,833; 10,904; 21,066). Any hours-based secondary outcome of 6A to 6C compared against
those four would attribute the release's speedup to the lever. The design already notes that for 6A to 6D wall
clock is iterations times a constant (1.3: "a lever can only change wall clock by reaching the criterion sooner"),
so nothing is lost: report the wall-clock secondary as iterations converted at the launch-week per-iteration cost,
or against `control_s22` alone, and say which.

## 6. Verdict and conditions

**Approved with conditions.** The four archived cells may serve as the control arm's seeds 16, 19, 20 and 21 in
6A, 6B and 6C for every iteration-based and tournament-based outcome, subject to:

1. **Wall clock.** No hours-based comparison of a 6A, 6B or 6C arm against the archived cells. Hours to criterion,
   total hours and iterations per hour are reported against `control_s22` only, or derived from iterations at the
   launch-week cost (`profile_training.py --quick`, as design 1.7 item 3 already asks), and each stage page says so.
2. **Replay the archived tournaments through the 0.12.1 path before the first stage analysis is reported.**
   `experiments/tournament_from_champions.py` replays "the same seeded tournament (75 games from seed 50000, six
   copies of each champion, the run's own base config)" and recomputes the criterion columns; it **writes
   `results.csv`, `summary.json` and `REBUILT.md` into the folder it is given** (lines 197 to 211), so it must be run
   on a scratch copy of each archived folder (`config.json`, `runs/`, `runs_first_budget/`), never on `results/`.
   Pass: the replayed `tournament_win_rate` and `population_win_rate` equal 0.1467/0.28, 0.12/0.20, 0.0667/0.24 and
   0.16/0.28 and `iterations_to_criterion` equals NaN, NaN, 1808, 2836. Cost: 4 x 150 games on six workers, minutes,
   to be run between cells or after 6A so it does not share the CPU with a running cell (the watchdog is time-based).
   The script plays both tournaments from the run's own `config.json` (`tournament_learners` 1, then
   `population_tournament_learners` 6; lines 156 to 159), so no flag is needed beyond `--workers`. A mismatch
   withdraws this approval for the competence outcome and goes
   to the owner, since it would also bear on every 0.12.x comparison with experiments 5 and 5b.
3. **State the reuse in every stage write-up and in the registry entry**: the control arm is four 0.11.1 runs plus
   one 0.12.1 run; the reproduction evidence is one seed, 300 of 3,150 iterations, learning rows and confirmation
   batches on the first three lessons, equal on 25 keys; the tournament replay of condition 2; the control's
   outcomes were known when the arms were frozen.
4. **Correct `EXP6_DESIGN.md` section 4**: the tournament's game seeds are 50000 to 50074 for every run; the run seed
   does not reach them. The by-seed pairing of tournament wins is therefore a pairing of training seeds on a common
   test panel, which is a stronger design than the one described, not a weaker one, but the text should say what
   the code does.
5. **Analysis code reads the archived rows with the four 0.12.0 extras absent** (NaN), and no control-arm statistic
   uses `extra_kl`: the 0.12.1 control writes NaN there too (F-077), so the KL diagnostic is treatment-only by
   construction and the write-up should say so rather than show an empty control column.
6. **`check_runs.py` in the manifests' `after_manifest` hook runs without `--legacy`** and will list the four
   archived folders as incomplete when pointed at `results/`. That is cosmetic; the stage operations log should note
   it so nobody reruns a "missing" control.

**A redundant full rerun is not recommended.** One more seed replayed through 0.12.1 for 3,150 iterations would cost
3 to 6 hours (seed 20, the shortest at 1,808 iterations and the one with a criterion pass, would be the best value
at about 3 hours: it exercises the runner's criterion, a forced promotion on beat 3 and the stopping path). Its
expected result is identity, by determinism, the goldens and the code diff; what it adds beyond condition 2 is a
replay of the forced-promotion and criterion paths, whose code did not change. Against a 296-hour authorisation it
is affordable, but it would serialise behind the stages (`max_concurrent` 1) or share their CPU, and condition 2
buys the part of the assurance that matters for the primary competence outcome for minutes. If the owner wants a
belt-and-braces check anyway, run `batch64_s20`'s command on 0.12.1 under a different `--name` after 6C, compare
`learning.json` row for row and the tournament counts, and record it as a replication of F-077 at full length; do
not make the stages wait for it.

## 7. Documents consulted and gaps

Read: `RESEARCH_CHARTER.md`, `RESEARCH_STATUS.md`, `designs/EXP6_DESIGN.md`, `FINDINGS.md` (F-077),
`EXPERIMENT_REGISTRY.yaml` (EXP-5b, EXP-6-pilot), `TECHNICAL_DEBT.yaml` (TD-036, TD-039), `RESEARCH_QUESTIONS.yaml`
(RQ-048), `HYPOTHESES.yaml` (H-011), `RESEARCH_DECISIONS.md` (2026-12-07), `COMPUTE_BUDGET.md` (sections 3, 5, 6),
`docs/results/batch64/README.md` and `cells_batch64.csv`, `docs/research/README.md` ("Experiment compatibility"),
`CHANGELOG.md` 0.12.0 and 0.12.1, the three stage manifests, `experiment5b.yaml`, `exp6_pilot.yaml`, the pilot and
6A ledgers, `run_experiment5b.sh`, `run_comparison.py`, `comparison.py`, `reinforce.py`, `ppo.py`, `config.py`,
`check_runs.py`, `tournament_from_champions.py`.

Gaps: `LITERATURE_REVIEW.md` has no entry on historical or non-concurrent controls (its two mentions of determinism
are about counterfactual replays and the simulator's cost); the design's reuse rule (1.1, item 2) rests on the
project's own determinism argument, which this document finds sufficient given conditions 1 and 2. The working
tree's `TECHNICAL_DEBT.yaml` now records the uncovered tournament path and the wall-clock incomparability as TD-068
(target: before the 6A analysis) and the `check_runs.py --legacy` report of condition 6 as TD-069.

## Review

2026-12-07. Verdict: the document stands; the independent review found two field-naming errors in section 2 and no
change to the reuse verdict.

Fixes applied:

- Section 2, preamble and "Reward function" bullet: `base_config.reward.discount` is 0.98 (the `RewardConfig`
  default, `hunger_games/config.py` line 120) in all six `config.json` files, not 0.995. The 0.995 lives in
  `variants[0].config_overrides` and in each run folder's `config.json`; both are identical across the six files, so
  the effective discount and the verdict are unchanged. The text now names the right field.
- Section 2, "Stopping criteria and budgets" bullet: 6C's treatment cells carry two `cold_set` keys
  (`lr_schedule`, `lr_lesson_decay`; `experiments/manifests/exp6c_lesson_reset.yaml` lines 31 and 35), and the
  orchestrator emits one `--cold-set` per key, so 6C adds two flags, not one.

Findings declined: none.
