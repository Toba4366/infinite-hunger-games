# `test_exp6f_stage2_analysis.py`

**Source:** [tests/test_exp6f_stage2_analysis.py](../../tests/test_exp6f_stage2_analysis.py)
**Tests:** [analyses/scripts/exp6f_stage2/analysis.py](../research/program/analyses/scripts/exp6f_stage2/analysis.py)
(no per-script page exists yet; see the module docstring)
**Plan it supports:** [EXP6F_STAGE2_FROZEN_PLAN.md](../research/program/designs/EXP6F_STAGE2_FROZEN_PLAN.md)

## Purpose

The stage 2 analysis script turns 28 finished runs into the confirmatory contrasts of experiment 6F. It must be right
before the first stage 2 run finishes, because its rules are fixed in advance. These tests run it on tiny synthetic run
folders written into a temporary directory, with known values, so each rule can be checked on its own. Nothing trains
and no process pool starts. The suite takes a few seconds.

## Concepts you need

**Arm.** One of four groups of runs: `s128g` (the new cell), `s128` and `s64` (stage 1 data), `ref128` (four stage 1
S128 cells rerun as a check, never data in a contrast).

**Holm family.** A set of tests whose p values are adjusted together. Stage 2 has two families of four (O1 to O4): S128g
against S128, and S128g against S64.

**Fixed horizon.** The cap on O2 to O4 is a number written into the script (stage 1's value). It is not recomputed from
the new data. A run that never reached the criterion enters at the horizon.

## Walkthrough

### Helpers
`noise` gives each seed a small deterministic offset so the eight seeds differ. `write_run` writes one run folder with
the files the frozen reader needs (`results.csv`, `learning.json`, two configs, `promotions.csv`, `complete.json`).
`build` writes all 28 runs and both ledgers; it can skip a run or change one run's values. `write_table` writes a
correction table in the format `sleep_adjust.py` produces.

### Tests
- `test_the_registered_drawing_matches_the_manifest`: the script's drawing with `default_rng(20261225)` gives the order
  and reference seeds in `experiments/manifests/exp6f_stage2.yaml`; two reference seeds are early, two late.
- `test_two_holm_families_of_four_and_the_sign_convention`: each family has O1 to O4, Holm p values equal the frozen
  `holm` of those four, S128g better on every outcome gives positive estimates and ratios below 1, and the files exist.
- `test_a_worse_s128g_gives_negative_estimates`: the sign flips when S128g is worse.
- `test_fixed_horizons_are_used_and_a_censored_run_is_capped`: a censored run enters at 2650, 4.75209e7 and 1.7205, has
  no event, and keeps its raw values in `runs.csv`; the frozen recomputation would give different horizons.
- `test_sensitivity_horizons_are_stage_ones`: the sensitivity rows use 4.79615e7 and 1.8195.
- `test_a_missing_cell_is_refused_and_nothing_is_written`, `test_an_unfinished_cell_is_refused`: no partial analysis.
- `test_a_wrong_decay_is_refused`: an S128g run recorded with decay 0.005 fails the protocol check.
- `test_the_determinism_check_passes_on_identical_reruns_and_flags_a_mismatch`: equal O1, O2, O3 pass; one changed
  rerun is flagged in the table and in `summary.md`.
- `test_the_drift_ratio_scales_stage_one_hours`: reruns 20 percent slower give a median ratio of 1.2.
- `test_the_o4_correction_is_applied_only_to_listed_cells`: only the listed cell's O4 changes; the recorded value is kept.
- `test_a_correction_table_is_validated_like_stage_one`: an unflagged, unknown or untabled cell is refused, and so is a
  corrections table given with no verified cell (it would otherwise be ignored without a word).
- `test_a_listed_cell_that_matches_no_run_is_refused`.
- `test_a_run_censored_below_tau_enters_at_tau_with_no_event`, `test_a_stage_one_censored_run_below_tau_is_refused`:
  stage 2's own capping (censored runs take tau) and the assertion that stage 1 values are unaffected.
- `test_require_ledger_needs_the_s64_correction_and_otherwise_the_run_is_labelled`: the registered command needs the
  `f_s64_s45` correction; otherwise the run is labelled non-registered.
- `test_a_determinism_mismatch_puts_a_banner_first_and_a_column_in_contrasts`: banner on line 1, determinism section
  before the contrasts, `determinism_ok` column.
- `test_the_drift_ratio_uses_only_matching_pairs_and_is_skipped_when_none_match`.
- `test_the_stage_two_sleep_script_reads_the_stage_two_ledger`: `sleep_adjust_stage2.py` on a synthetic stage 2 ledger.
- `test_confirmation_quantities_are_computed_and_the_decision_is_left_open`.
- `test_an_unrecognised_category_is_refused_not_read_as_inconclusive`: a category label the rules do not define raises
  an error instead of being read as inconclusive by default.

## How to extend

Add a tweak to `build` (a dict of `write_run` keywords for a named run) and assert on the returned tables.

## Gotchas

The synthetic runs are not realistic training runs; they check the arithmetic and the refusals, not the science. The
real stage 1 results are not read by any test.
