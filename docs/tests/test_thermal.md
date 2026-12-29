# `test_thermal.py`

**Source:** [tests/test_thermal.py](../../tests/test_thermal.py)
**Tests:** [../research/thermal.md](../research/thermal.md) and the cooldown and gate in [../experiments/orchestrate.md](../experiments/orchestrate.md); the budget defaults in [../research/manifest.md](../research/manifest.md)

## Purpose

The thermal policy has to be tested without a hot machine and without sleeping 210 seconds. The orchestrator takes its reader from a module-level name, so each test replaces `orchestrate.read_state` with a fake that returns a scripted sequence of states (`_sequence`, which repeats its last entry for ever), and sets a cooldown of a second or less in the manifest. The fake runner and manifest writer are borrowed from `test_orchestrator.py`.

## Walkthrough

- `test_pmset_text_maps_to_a_state`: six texts through `parse_pmset`: the no-warning notes (nominal), a speed limit of 100 (nominal), 70 (serious), a warning level (fair), unrecognised text and a non-numeric limit (unavailable).
- `test_reader_order_severity_and_fallback`: `severity` orders the states; pyobjc's answer wins and pmset is not called; an unavailable pyobjc defers to pmset; the real `read_state` returns a known name on this machine.
- `test_a_missing_pmset_is_unavailable`: `subprocess.run` raises `FileNotFoundError`; the reader returns "unavailable".
- `test_the_cooldown_separates_cells_and_is_recorded`: two cells with a 1 s cooldown; the first records 0 s waited, the second between 0.9 and 3 s, the same in its `history` item and the run totals, and the status file prints the line.
- `test_fair_and_serious_hold_until_two_nominal_readings`: serious, fair, nominal, nominal at 0.4 s rechecks with `progress_timeout: 1`: one hold of about 1.2 s, the cell still completes (the progress watchdog is not tripped by a hold), the sample counts and worst state are right and the log narrates it.
- `test_one_nominal_reading_between_hot_ones_does_not_release_the_hold`: nominal after serious resets nothing until two in a row; five readings taken before the cell.
- `test_unavailable_falls_back_to_the_fixed_cooldown`: the cell runs, no hold, samples counted as "unavailable", the log says the cooldown is the only protection.
- `test_unavailable_extends_a_short_cooldown_to_the_conservative_one`: with the 210 s minimum patched to 1 s, a 0.1 s cooldown and no reading, the second cell waits about a second, recorded as cooldown with no hold, and the log says the cooldown was extended.
- `test_no_history_and_no_reading_waits_the_conservative_cooldown_before_the_first_cell`: with the minimum patched to 1 s, no ledger history and an unavailable state, the only cell waits about a second, recorded as cooldown.
- `test_a_readable_nominal_state_keeps_the_short_cooldown`: the same setup with a nominal reading waits only the short cooldown, so the minimum applies only when the state cannot be read.
- `test_samples_during_a_cell_are_counted_and_critical_never_kills_it`: a three-second cell sampled every 0.2 s sees fair, serious and critical; it completes; the maximum, the ledger alert and the status banner are set.
- `test_a_hold_past_the_limit_pauses_the_queue_with_a_banner`: constant serious with a 0.5 s limit: exit code 4, no cell started, `thermal.paused` and the status banner set; a rerun with a nominal reader completes and clears the flag.
- `test_the_gate_can_be_switched_off_and_never_reads_the_state`: `thermal_gate: false` never calls the reader.
- `test_an_old_ledger_without_thermal_keys_still_loads`: a ledger with no thermal fields works with `--status`.
- `test_frozen_manifests_load_with_defaults_and_keep_their_bytes`: the two frozen 6F manifests load with `cooldown_seconds` 210, their sha256 equals the hash of the file, and the file text does not mention cooldown.
- `test_bad_thermal_settings_are_rejected`: six invalid budget values raise `ManifestError`.
- `test_a_reader_that_raises_is_unavailable_not_fatal`: a fake `Foundation` whose call raises `AttributeError`, a raising pmset parser and a raising sub-reader all give "unavailable".
- `test_a_restart_pays_the_rest_of_the_cooldown_and_a_stale_alert_is_cleared`: a ledger whose last cell ended one second ago with a 2 s cooldown makes the first cell wait about a second, and an old alert is cleared from the report and the ledger's current alert.
- `test_a_restart_after_a_crash_cools_from_the_dead_cells_last_sign`: a ledger with a cell that never ended and a long-paid older end; with no reading (the 210 s minimum patched to 1.5 s) or a nominal one (1.5 s cooldown), with or without the dead cell's log, the next cell waits about 1.5 s. Four cases.
- `test_a_dead_cells_old_log_owes_nothing_even_after_it_was_marked_ended`: a log written 500 s ago with a 2 s cooldown owes nothing.
- `test_a_live_orphan_holds_the_other_cells_until_it_ends_and_cools`: a 1.5 s stand-in runner from a dead orchestrator and a 1 s cooldown; the next cell finishes no sooner than 2.4 s after the start.

## Gotchas

- Timings use tenths of a second, so the lower bounds allow for clock grain and the upper bounds are loose.
- The tests prove the policy against scripted states. They do not show how a real hot machine reports; see the measured note in [thermal.md](../research/thermal.md).
- `test_crossing_the_escalation_line_alerts_once_and_the_queue_continues`: with `escalate_hours` far below one cell's cost and a large enforced `max_hours`, both cells complete, `thermal.escalated` is set and the alert history holds exactly one escalation.
- `test_the_queue_holds_a_sleep_assertion_and_releases_it` (macOS only): the run log names the caffeinate pid, the process is gone after the queue, and the report shows sleep time and restarts.
- `test_prevent_sleep_false_starts_no_caffeinate_and_a_dead_one_is_restarted`: switched off, no caffeinate starts; with a stand-in that exits at once, `keep_awake()` restarts it and counts one restart with an alert.
- `test_a_sleep_between_loop_passes_is_counted_as_sleep`: a 30 s jump of the wall clock against the monotonic clock is counted as one sleep of about 30 s; a small jitter is not.
- `test_the_assertion_and_the_power_source_are_verified_with_pmset`: with stand-in pmset output, our caffeinate pid listed and mains power give a clean check; another pid and battery power give both flags false and one alert.
