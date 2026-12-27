"""Read the machine's thermal state, so the experiment orchestrator can pause while the computer is too hot.

macOS reports one of four states through `NSProcessInfo.thermalState`: nominal (0), fair (1), serious (2) and
critical (3). The system raises the state when it is about to slow the processor down to shed heat, so a serious
reading during a training run means the run's timings are about to be distorted. This module only reads the state;
the policy for what to do about it lives in `experiments/orchestrate.py`.

Two readers are tried in order, and the module never needs either to be installed:

1. pyobjc (`import Foundation`), which calls the documented Apple API directly. Fast and gives all four states.
2. `pmset -g therm`, the documented command-line tool. It is coarser: it reports a recorded thermal warning level and
   a CPU speed limit, so it can tell "nominal", "throttled" (reported here as "serious") and "warning" (reported as
   "fair"), but it cannot tell serious from critical.

When neither works (another operating system, no pmset), the state is "unavailable" and the caller falls back to its
fixed cooldown. No temperature sensor is read: those need undocumented interfaces or root.
"""

# Running the pmset command.
import subprocess

# The states in order from coolest to hottest, then the marker for "could not read".
STATES = ("nominal", "fair", "serious", "critical")
UNAVAILABLE = "unavailable"
# How long pmset may take before the reading counts as unavailable (it normally answers in about ten milliseconds).
PMSET_TIMEOUT_SECONDS = 5.0


def severity(state: str) -> int:
    """How hot a state is, 0 (nominal) to 3 (critical); -1 for anything else, such as "unavailable"."""
    # The position in the ordered tuple, or -1 for a name that is not a real state.
    return STATES.index(state) if state in STATES else -1


def read_pyobjc() -> str:
    """The thermal state from Apple's own API, or "unavailable" when pyobjc is not importable."""
    # pyobjc is optional, and its call can fail in ways of its own (AttributeError, objc.error): any failure just
    # means "try the next reader", never an exception in the orchestrator's loop.
    try:
        import Foundation

        # The API returns the integers 0 to 3; anything else is not a state this module knows.
        value = int(Foundation.NSProcessInfo.processInfo().thermalState())
    except Exception:
        return UNAVAILABLE
    return STATES[value] if 0 <= value < len(STATES) else UNAVAILABLE


def parse_pmset(text: str) -> str:
    """Turn the text of `pmset -g therm` into a state name; "unavailable" when the text is not recognisable."""
    # Lower case once so the matching is simple.
    lowered = text.lower()
    # A CPU speed limit below 100 percent means the system is already throttling the processor.
    for line in lowered.splitlines():
        if "cpu_speed_limit" in line and "=" in line:
            try:
                limit = int(line.split("=")[1].strip())
            except ValueError:
                return UNAVAILABLE
            if limit < 100:
                return "serious"
    # A recorded warning level that is not the "no warning" note means a warning exists.
    if "thermal warning level" in lowered and "no thermal warning level has been recorded" not in lowered:
        return "fair"
    # The tool says nothing is wrong: either an explicit full-speed limit or the "no warning recorded" notes.
    if "cpu_speed_limit" in lowered or "no thermal warning level has been recorded" in lowered:
        return "nominal"
    # Anything else is output this parser has not seen.
    return UNAVAILABLE


def read_pmset() -> str:
    """The thermal state from `pmset -g therm`, or "unavailable" when the command is missing, slow or odd."""
    # A missing tool or a hung call must not stop an experiment.
    try:
        done = subprocess.run(["pmset", "-g", "therm"], capture_output=True, text=True, timeout=PMSET_TIMEOUT_SECONDS)
        return parse_pmset(done.stdout)
    except Exception:
        return UNAVAILABLE


def read_state() -> str:
    """The current thermal state: pyobjc first, then pmset, else "unavailable"."""
    # A final catch-all: whatever a reader does, this function returns a name and never raises.
    try:
        # The precise reader wins whenever it works.
        state = read_pyobjc()
        if state != UNAVAILABLE:
            return state
        # Otherwise the coarse one.
        return read_pmset()
    except Exception:
        return UNAVAILABLE
