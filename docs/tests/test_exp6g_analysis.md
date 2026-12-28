# `test_exp6g_analysis.py`

**Source:** [tests/test_exp6g_analysis.py](../../tests/test_exp6g_analysis.py)
**Tests:** [analyses/scripts/exp6g/analysis.py](../research/program/analyses/scripts/exp6g/analysis.py)
(no per-script page, as for the 6F scripts; see the module docstring)
**Design it follows:** [EXP6G_MECHANISM_DESIGN.md](../research/program/designs/EXP6G_MECHANISM_DESIGN.md)

## Purpose

The 6G stage 1 script is frozen before the first run, so its rules are checked on synthetic run folders with known
answers. Nothing trains. The tests take a few seconds.

## Concepts you need

**Arm.** `u2g` is the new cell (two updates of 64 games per judged iteration). `ref64`, `ref128` and `ref128g` are
reruns of 6F runs. `s64`, `s128` and `s128g` are the stored 6F runs.

**Determinism gate.** Every rerun must reproduce its stored run exactly: O1, O2, O3, the learning rows (without clock and
diagnostic columns) and a hash of the champion. Any difference stops the script before it writes a file.

**Contrasts.** A is U2g against S128g; its O3 estimate is g = log(S128g / U2g). B is S64 against U2g; its O3 estimate
is j = log(U2g / S64). Holm's adjustment covers these two O3 tests only.

**Reading rule.** c = g / (g + j), the share of the gap that U2g closes, with a bootstrap interval and a label.

## Walkthrough

### Helpers
`noisy` gives each seed a small wobble. `write_run` writes one run folder. `build` writes the 24 stored runs, the 20 new
runs, the stored `runs.csv`, the ledger, the sleep table and the heavy-work log; it can skip a cell, slow a cell or mark a cell as
slept.

### Tests
- `test_the_known_effect_is_recovered_and_holm_is_over_the_two_o3_tests`: g and j within 0.03 of their built-in values,
  Holm over two, U2g's O2 counted in updates, both stage 2 triggers, the output files.
- `test_the_five_quantities_are_kept_apart`: `efficiency.csv` has one row a run; updates and optimiser steps to the
  criterion come from the runs; only instrumented runs get an estimated level-off time, with a range from the overhead
  ratio; stored runs, observed at level off, get none (design section 5.3).
- `test_the_drift_ratio_is_also_given_without_the_overhead`: the descriptive drift estimate equals the median of each determinism pair's hours ratio divided by its arm's gate 4 overhead, recomputed from `determinism.csv`; the summary calls it descriptive and says the registered ratio includes the overhead.
- `test_a_determinism_mismatch_refuses_and_writes_nothing`.
- `test_missing_and_extra_cells_refuse`.
- `test_an_unverified_sleep_table_refuses`: a flagged cell needs `--verified`, and then its hours are corrected.
- `test_the_sensitivity_analysis_excludes_overlapped_cells`: the seed and the reference pair leave the second O4 table.
- `test_scientific_censoring_and_the_algorithmic_stop_are_told_apart`.
- `test_a_run_short_of_the_cap_with_no_stall_refuses`.
- `test_a_thermal_resume_counts_as_complete_only_when_resume_is_validated`: the refusal is tested by setting the constant
  to False.
- `test_a_cap_mark_that_disagrees_with_the_count_refuses`: marked capped below the cap, or past the cap without the mark.
- A failed cell whose retry was suspended and resumed is tested with the orchestrator's own ledger, in
  `test_once_policy_thermal_stops_keep_the_retry_and_only_a_suspension_resumes` (`test_orchestrator.py`).
- `test_an_operational_interruption_retried_successfully_is_complete`: and a resumed retry is refused.
- `test_a_cell_missing_after_its_retry_is_listed_and_bounded`: the 6 h stop, a kill, an exception and a refusal.
- `test_one_retry_owed_refuses_and_so_do_two_retries`.
- `test_incomplete_runs_are_never_analysed_silently`: no `results.csv`, empty rows, a partial folder.
- `test_a_missing_reference_rerun_refuses`.
- `test_an_attempt_lost_with_the_orchestrator_is_still_counted`: an attempt the dead orchestrator counted but never wrote is counted once, and a user's interrupt, which the orchestrator does write to the history, is not counted twice.
- `test_a_terminated_thermal_attempt_is_thermal_and_not_a_retry`.
- `test_exactly_two_missing_pairs_block_the_verdict`.
- `test_the_bounds_decide_the_reading_rule_and_the_stale_trigger`.
- `test_differential_interruption_blocks_the_verdict_and_is_flagged`: 3 of 8 U2g cells against none elsewhere.
- `test_other_reference_seeds_are_refused`.
- `test_an_unset_or_wrong_stored_hash_refuses`.
- `test_category_and_reading_rule_boundaries`: the margin, the four reading labels and the U2g-stale threshold.

## How to use the script

Run `python3 -I analysis.py --help` for the options. Make the sleep table with
`exp6f_stage2/sleep_adjust_stage2.py --ledger RESULTS/exp6g_stage1.ledger.json`. The heavy-work file has the header
`cell,start,end` (ISO times), with no rows when nothing overlapped. `--ref-seeds` takes the four seeds written in the manifest, which must be the design's draw (43 40 45 41).
The script covers stage 1 only.

## Gotchas

- The 6G manifest must use the prefixes `h_u2g`, `h_ref64`, `h_ref128`, `h_ref128g`. The script's docstring lists
  the lead's decisions of 2026-12-26.
- `STORED_RUNS_SHA256` is unset until the freeze, so the script refuses to run before then.
- The stopping categories and the missingness rule are in section 8a of the design. `CHECKPOINT_RESUME_VALIDATED` is
  True: the validation was reviewed and merged in 6e85972. The ledger is always required.
- The synthetic runs check arithmetic and refusals, not science.
