"""Experiment 6F: the sleep correction for outcome O4, approved by the owner on 2026-12-22.

Why this exists: on 2026-12-21 macOS put the machine to sleep during the first cell. A sleeping process
resumes exactly where it stopped, so training is unchanged, but the runner's wall clock (`train_seconds`,
`seconds_to_criterion`, taken from `time.time()`) keeps counting while the machine sleeps. The orchestrator's
clock (`time.monotonic()`) does not advance during sleep on macOS. The difference between the two, for the
whole life of a cell, is the time the cell spent suspended.

The rule, the same for every run of the stage whatever its condition:
    suspended = (ledger end - ledger start, wall clock) - ledger monotonic seconds
    O4 corrected = O4 recorded - suspended, when suspended is above THRESHOLD seconds;
    otherwise O4 corrected = O4 recorded.
The script flags such cells but does not read the power log: for each flagged cell the lead checks by hand
that every sleep lies inside the training window, and records the check in EXP6F_LOG.md, before the
corrected value is used.
The recorded value is kept and reported as the sensitivity analysis. The frozen analysis script and the
run folders are not changed; this script only writes a table beside them.

Timing boundaries, the same for a censored run: O4 recorded is `seconds_to_criterion` for a run that met the
criterion and `train_seconds` (to the cap or the stall stop) for one that did not; both are timed by the
runner over the training window, from the first iteration to the stop, less the first-budget save. The
suspended time is taken over the cell's whole life, which equals the time suspended within the training
window only when the power log shows no sleep outside it; that is the manual check for a flagged cell.
For a run that met the criterion the window ends at the criterion iteration, so a sleep during setup, the
first-budget save, the final tournament or the saving afterwards falls outside it and fails the check.
A detected sleep between ROUNDING and THRESHOLD seconds is reported as sub-threshold and documented in
EXP6F_LOG.md, without a correction.

Usage: python3 -I sleep_adjust.py --results DIR --out FILE
"""

import argparse  # reads the command-line options
import csv  # writes the output table
import datetime as dt  # turns the ledger's time stamps into seconds
import json  # reads the ledger and each run's summary
from pathlib import Path  # builds file paths

THRESHOLD = 60.0  # seconds; at or below this no correction is made
ROUNDING = 2.0  # seconds; the ledger stamps are whole seconds, so a clean cell differs by up to about 2 s
STAMP = "%Y-%m-%dT%H:%M:%S"  # the format of the ledger's start and end stamps


def suspended_seconds(attempt: dict) -> float:
    """Wall-clock span of one attempt minus its monotonic span: the time the cell spent asleep."""
    start = dt.datetime.strptime(attempt["start"], STAMP)  # when the orchestrator launched the cell
    end = dt.datetime.strptime(attempt["end"], STAMP)  # when the cell's process exited
    return (end - start).total_seconds() - float(attempt["seconds"])  # wall span less monotonic span


def main() -> None:
    """Write one row per completed cell: recorded O4 seconds, suspended seconds and corrected O4 seconds."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # the command-line parser
    parser.add_argument("--results", type=Path, required=True)  # the folder holding the ledger and run folders
    parser.add_argument("--out", type=Path, required=True)  # the CSV file to write
    args = parser.parse_args()  # read the options
    ledger = json.loads((args.results / "exp6f_stage1.ledger.json").read_text())  # the orchestrator's ledger
    rows = []  # the output rows
    for name, cell in sorted(ledger["cells"].items()):  # every cell the orchestrator knows about
        done = [a for a in cell.get("history", []) if a.get("classification") == "completed"]  # finished attempts
        if not done:  # a cell that has not completed has nothing to correct yet
            continue
        attempt = done[-1]  # the attempt whose folder the analysis reads
        folder = args.results / Path(cell["folder"]).name  # the run folder by name, as analysis.py finds it
        summary = json.loads((folder / "summary.json").read_text())  # that run's summary
        result = summary["table"][0]  # the single variant's row
        reached = bool(result["reached_criterion"])  # did the run meet the win criterion
        recorded = float(result["seconds_to_criterion"] if reached else result["train_seconds"])  # O4 as recorded
        asleep = suspended_seconds(attempt)  # time suspended over the cell's whole life
        flagged = asleep > THRESHOLD  # only a real sleep is corrected; clock rounding is not
        below = ROUNDING < asleep <= THRESHOLD  # a detected sleep too short to correct, documented but not applied
        rows.append(  # one row for this cell
            {
                "cell": name,  # the cell's name
                "reached_criterion": reached,  # whether O4 is a time to the criterion or a censored time
                "o4_recorded_s": round(recorded, 1),  # the recorded value, kept for the sensitivity analysis
                "suspended_s": round(asleep, 1),  # wall minus monotonic seconds
                "flagged": flagged,  # True when the correction applies and the power log must be checked
                "sub_threshold": below,  # True for a detected sleep at or under the threshold, logged only
                "o4_corrected_s": round(recorded - asleep, 1) if flagged else round(recorded, 1),  # the primary
            }
        )
    if not rows:  # nothing has completed, so there is no table to write
        raise SystemExit("no completed cells in the ledger")
    with args.out.open("w", newline="") as handle:  # write the table
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))  # columns from the first row
        writer.writeheader()  # the header line
        writer.writerows(rows)  # one line per cell
    for row in rows:  # echo the flagged cells, which need the power-log check by hand
        if row["flagged"]:
            print(f"{row['cell']}: suspended {row['suspended_s']} s; check the power log against its training window")
        elif row["sub_threshold"]:  # a short sleep: recorded in EXP6F_LOG.md, not corrected
            print(f"{row['cell']}: suspended {row['suspended_s']} s, under the threshold; record it in the run log")


if __name__ == "__main__":  # run main() only when the file is executed, not when imported
    main()
