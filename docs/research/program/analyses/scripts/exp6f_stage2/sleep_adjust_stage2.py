"""Experiment 6F stage 2: the O4 sleep correction for the stage-2 cells (g_s128g_* and g_ref128_*).

The owner's 2026-12-22 rule, unchanged: suspended = (ledger end - start, wall clock) - monotonic seconds; a cell is
flagged when that exceeds 60 s, and the lead then checks the power log by hand before the corrected value is used.
The frozen ../exp6f/sleep_adjust.py reads only the stage-1 ledger by name, so this script is the same logic with the
ledger path as an option. It imports the frozen script's rule (`suspended_seconds`, the two thresholds) rather than
copying them, so the two cannot drift apart. It writes a table in the same format as the frozen script's, which
../exp6f_stage2/analysis.py reads through its --corrections option.

Usage: python3 -I sleep_adjust_stage2.py --results DIR --out FILE [--ledger FILE]
"""

import argparse  # reads the command-line options
import csv  # writes the output table
import importlib.util  # loads the frozen script by path
import json  # reads the ledger and each run's summary
from pathlib import Path  # builds file paths

FROZEN = Path(__file__).resolve().parent.parent / "exp6f" / "sleep_adjust.py"  # the stage-1 script


def load_frozen():
    """Import the frozen stage-1 sleep_adjust.py as a module, without running its main()."""
    spec = importlib.util.spec_from_file_location("exp6f_sleep_adjust", FROZEN)  # where it lives
    module = importlib.util.module_from_spec(spec)  # an empty module object
    spec.loader.exec_module(module)  # run its top level: imports, constants, function definitions
    return module  # the frozen rule, ready to use


def build_rows(ledger: dict, results: Path, frozen) -> list[dict]:
    """One row per completed cell of the ledger: recorded O4 seconds, suspended seconds, corrected O4 seconds."""
    rows = []  # the output rows
    for name, cell in sorted(ledger["cells"].items()):  # every cell the orchestrator knows about
        done = [a for a in cell.get("history", []) if a.get("classification") == "completed"]  # finished attempts
        if not done:  # a cell that has not completed has nothing to correct yet
            continue
        attempt = done[-1]  # the attempt whose folder the analysis reads
        folder = results / Path(cell["folder"]).name  # the run folder by name, as analysis.py finds it
        result = json.loads((folder / "summary.json").read_text())["table"][0]  # the single variant's row
        reached = bool(result["reached_criterion"])  # did the run meet the win criterion
        recorded = float(result["seconds_to_criterion"] if reached else result["train_seconds"])  # O4 as recorded
        asleep = frozen.suspended_seconds(attempt)  # time suspended over the cell's whole life
        flagged = asleep > frozen.THRESHOLD  # only a real sleep is corrected; clock rounding is not
        below = frozen.ROUNDING < asleep <= frozen.THRESHOLD  # detected but too short to correct, logged only
        rows.append(
            {
                "cell": name,
                "reached_criterion": reached,
                "o4_recorded_s": round(recorded, 1),
                "suspended_s": round(asleep, 1),
                "flagged": flagged,
                "sub_threshold": below,
                "o4_corrected_s": round(recorded - asleep, 1) if flagged else round(recorded, 1),
            }
        )
    return rows


def main(argv: list[str] | None = None) -> None:
    """Write the correction table for the stage-2 ledger and echo the cells that need the power-log check."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # the command-line parser
    parser.add_argument("--results", type=Path, required=True)  # the folder holding the run folders
    parser.add_argument("--out", type=Path, required=True)  # the CSV file to write
    parser.add_argument("--ledger", type=Path, default=None)  # default: RESULTS/exp6f_stage2.ledger.json
    args = parser.parse_args(argv)  # read the options
    ledger_path = args.ledger or args.results / "exp6f_stage2.ledger.json"  # the stage-2 ledger
    rows = build_rows(json.loads(ledger_path.read_text()), args.results, load_frozen())
    if not rows:  # nothing has completed, so there is no table to write
        raise SystemExit("no completed cells in the ledger")
    with args.out.open("w", newline="") as handle:  # write the table
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))  # columns from the first row
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:  # echo the cells that need attention
        if row["flagged"]:
            print(f"{row['cell']}: suspended {row['suspended_s']} s; check the power log against its training window")
        elif row["sub_threshold"]:
            print(f"{row['cell']}: suspended {row['suspended_s']} s, under the threshold; record it in the run log")


if __name__ == "__main__":  # run main() only when the file is executed, not when imported
    main()
