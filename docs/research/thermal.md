# `thermal.py`

**Source:** [hunger_games/research/thermal.py](../../hunger_games/research/thermal.py)
**Depends on:** `subprocess` (standard library); `Foundation` (pyobjc) only when it is installed
**Used by:** [experiments/orchestrate.py](../experiments/orchestrate.md) (the cooldown gate and the per-cell samples); `tests/test_thermal.py` ([test_thermal.md](../tests/test_thermal.md))

## Purpose

A laptop that trains for days slows its processor down when it gets hot, and a slowed run measures the heat as much as the learner. The orchestrator wants to know, between runs and during them, whether the machine is under thermal pressure. This module answers that one question with a state name and nothing more. What to do about the answer (sleep, hold, pause) is the orchestrator's policy, not this module's.

## Concepts you need

**Thermal state.** macOS exposes four levels through `NSProcessInfo.thermalState`: nominal (0), fair (1), serious (2), critical (3). The system raises the level when it is about to throttle. It is a coarse signal from the operating system, not a temperature.

**pyobjc.** A Python bridge to Apple's frameworks. `import Foundation` works when it is installed (it is in the project's Anaconda interpreter; the stock `/usr/bin/python3` on the development machine does not have it). The project does not require it.

**pmset.** The command-line power tool that ships with macOS. `pmset -g therm` prints either "No thermal warning level has been recorded" notes or lines such as `CPU_Speed_Limit = 70`.

## Walkthrough

### Constants

`STATES` is the ordered tuple `("nominal", "fair", "serious", "critical")`. `UNAVAILABLE` is the string `"unavailable"`, returned when no reader works. `PMSET_TIMEOUT_SECONDS` (5) bounds the command; it normally answers in about ten milliseconds.

### `severity(state)`

The position of a state in `STATES`, 0 to 3, or -1 for anything else. The orchestrator uses it to keep the worst state seen.

### `read_pyobjc()`

Imports `Foundation` inside the function, so a missing package is an ordinary `ImportError` turned into `"unavailable"`. Otherwise it reads the integer and returns the matching name; an integer outside 0 to 3 is also unavailable.

### `parse_pmset(text)`

Pure text to name, so it is tested without the command. A `CPU_Speed_Limit` below 100 is `serious` (the processor is already slowed); a recorded warning level is `fair`; the "no warning recorded" note or a speed limit of 100 is `nominal`; text it does not recognise, or a limit that is not a number, is unavailable. This reader cannot tell serious from critical, and it never reports `critical`.

### `read_pmset()`

Runs `pmset -g therm` with the timeout and returns `parse_pmset` of its output. A missing command or a timeout is `"unavailable"`.

### `read_state()`

pyobjc first; when that is unavailable, pmset. This is the function the orchestrator calls (tests inject a fake in its place).

## Using it

```python
from hunger_games.research.thermal import read_state
print(read_state())   # "nominal" on a cool machine
```

## Measured on the development machine (MacBookPro17,1, macOS 14.7.6)

pyobjc under the Anaconda `python3` returned 0 (nominal). `pmset -g therm` took 0.01 s and printed the three "No ... recorded" notes, which `parse_pmset` reads as nominal. `swift -e` was tried as a third reader and rejected: this toolchain answers "option '-e' is only supported in swift-driver" and the command took 7 s before failing. Neither reader was exercised under real throttling, so what the states look like in a hot run is untested; only the parsing and the policy are tested.

## Gotchas

- No temperature is read. Temperature sensors need `powermetrics` (root) or undocumented interfaces, which this project does not use.
- pmset is coarser than pyobjc, so on an interpreter without pyobjc a "fair" level from the API shows up as nominal until the CPU speed limit drops.
- "unavailable" is not "cool". The orchestrator treats it as "only the fixed cooldown protects this run" and logs that.
