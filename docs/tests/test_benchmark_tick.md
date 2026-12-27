# `test_benchmark_tick.py`

**Source:** [tests/test_benchmark_tick.py](../../tests/test_benchmark_tick.py)
**Tests:** [experiments/benchmark_tick.py](../experiments/benchmark_tick.md)

## Purpose

Checks the benchmark on a 30 by 30 arena with four tributes and one day. No wall-clock number is asserted, since timings vary by machine.

## What each test shows

- `test_tiny_a_a_run_writes_a_complete_report`: two rounds of the same tree twice; the same seeds and tick counts on both sides, no verdict under 20 rounds, thermal states and the environment id.
- `test_paired_ratio_finds_a_known_slowdown`: samples 3 percent slower give 1.03 and fail the gate.
- `test_tick_mismatches_fail_and_dirty_trees_get_no_verdict`: faked rounds; a dirty tree needs `--allow-dirty`, and unequal ticks always fail.
- `test_cooldown_waits_then_polls_until_below_serious`: with a fake thermal reader and a recording sleep, the fixed wait comes first and polling stops when the state clears.
- `test_a_short_cooldown_is_topped_up_to_210_s_when_the_state_cannot_be_read`: a 30 s cooldown with an unavailable state sleeps 30 then 180 s; with a nominal state only 30 s.
