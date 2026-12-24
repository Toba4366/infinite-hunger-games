"""Experiment 6F: run the frozen analysis with the owner-approved sleep correction applied to O4 only.

Approved by the owner on 2026-12-22 (RESEARCH_DECISIONS.md). The frozen script `analysis.py` is imported,
not edited. One of its functions, `read_run`, which builds the table row of one run, is wrapped: the
original runs first, then the row's O4 (hours to the criterion, or hours to the stop when censored) is
replaced by the corrected hours for the cells listed with --verified. O4 is the only field assigned, so the
rest of the row is the frozen script's own. Before substituting, the wrapper checks that the table's recorded
O4 matches the frozen row (so a stale table or a different attempt cannot slip in) and that the corrected
value is finite, positive, no larger than the recorded one, and smaller by exactly the suspended time. The
listed cells are also looked up among the finished runs before the analysis writes anything. Because the frozen `horizons` reads O4 from those rows, tau_4 is recomputed by the
frozen definition (the smallest O4 among censored runs) from the corrected values; nothing else is altered.

Inputs: the table written by sleep_adjust.py, and the cells whose power-log check passed (EXP6F_LOG.md).
The uncorrected analysis is the frozen script run on its own, kept as the sensitivity analysis.

Usage: python3 -I analysis_o4_sleep.py --corrections FILE --verified f_s64_s45 [...] -- <analysis.py options>
"""

import argparse  # reads this wrapper's own options
import csv  # reads the correction table
import importlib.util  # loads analysis.py from its file path
import math  # isfinite, to refuse missing or infinite values
import sys  # passes the remaining options on to the frozen script
from pathlib import Path  # finds analysis.py next to this file

HERE = Path(__file__).resolve().parent  # the folder holding this wrapper and the frozen analysis.py


def load_frozen():
    """Import the frozen analysis.py from this folder as a module, without running its main()."""
    spec = importlib.util.spec_from_file_location("exp6f_analysis", HERE / "analysis.py")  # where it lives
    module = importlib.util.module_from_spec(spec)  # an empty module object
    spec.loader.exec_module(module)  # run its top level: imports, constants, function definitions
    return module  # the frozen analysis, ready to use


def read_corrections(path: Path, verified: list[str]) -> dict[str, dict[str, float]]:
    """Recorded, corrected and suspended seconds for the verified, flagged cells, keyed by cell name."""
    with path.open(newline="") as handle:  # the table sleep_adjust.py wrote
        table = {row["cell"]: row for row in csv.DictReader(handle)}  # every row, keyed by cell name
    out = {}  # the corrections to apply
    for name in verified:  # only cells whose power-log check passed
        row = table.get(name)  # its row in the table
        if row is None or row["flagged"] != "True":  # a listed cell must exist and be flagged
            raise SystemExit(f"{name}: not a flagged cell in {path}")
        recorded = float(row["o4_recorded_s"])  # O4 as the runner recorded it, seconds
        corrected = float(row["o4_corrected_s"])  # O4 less the suspended time, seconds
        suspended = float(row["suspended_s"])  # the suspended time itself, seconds
        if not all(math.isfinite(v) for v in (recorded, corrected, suspended)):  # no NaN or infinity
            raise SystemExit(f"{name}: a value in {path} is not a finite number")
        if not 0 < corrected <= recorded:  # a correction can only shorten O4, and never to zero or below
            raise SystemExit(f"{name}: corrected O4 {corrected} s is not in (0, {recorded}] s")
        if abs(recorded - corrected - suspended) > 0.2:  # the three columns must agree, allowing rounding
            raise SystemExit(f"{name}: recorded less corrected is not the suspended time")
        out[name] = {"recorded": recorded, "corrected": corrected}  # the two values the wrapper needs
    return out


def main() -> None:
    """Wrap the frozen row builder so it corrects O4 for the verified cells, then run the frozen analysis."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # this wrapper's options
    parser.add_argument("--corrections", type=Path, required=True)  # sleep_adjust.py's table
    parser.add_argument("--verified", nargs="+", required=True)  # cells whose power-log check passed
    args, rest = parser.parse_known_args()  # the rest belongs to analysis.py
    rest = [r for r in rest if r != "--"]  # drop the separator; analysis.py does not expect it
    corrections = read_corrections(args.corrections, args.verified)  # seconds to check and substitute
    frozen = load_frozen()  # the frozen analysis
    results = argparse.ArgumentParser(add_help=False)  # a small parser to see analysis.py's --results
    results.add_argument("--results", required=True)  # the folder the frozen analysis will read
    folders, _, _ = frozen.find_runs(results.parse_known_args(rest)[0].results)  # the frozen script's own lookup
    found = {f"f_{cell}_s{seed}" for cell, seed in folders}  # the finished runs, by orchestrator name
    missing = sorted(set(corrections) - found)  # listed cells with no finished run folder
    if missing:  # refuse before anything is written, so no output folder looks complete
        raise SystemExit(f"listed cells not found among the finished runs: {missing}")
    original = frozen.read_run  # its row builder, kept to call first
    applied = []  # cells actually corrected, to confirm every listed cell was used

    def read_run(cell, seed, folder, ledger, require_ledger=False):
        """The frozen read_run, then O4 replaced for a verified cell after checking it is the same run."""
        row, curve = original(cell, seed, folder, ledger, require_ledger)  # the frozen row, unchanged
        name = f"f_{cell}_s{seed}"  # the orchestrator's name for this run
        if name in corrections:  # a verified, flagged cell
            fix = corrections[name]  # its recorded and corrected seconds
            if abs(row["O4"] * 3600 - fix["recorded"]) > 0.5:  # the table must describe this very run
                raise SystemExit(f"{name}: table O4 {fix['recorded']} s does not match the run's {row['O4'] * 3600} s")
            print(f"sleep correction: {name} O4 {row['O4']:.4f} h -> {fix['corrected'] / 3600:.4f} h")  # logged
            row["O4"] = fix["corrected"] / 3600  # the corrected hours; the only field assigned
            applied.append(name)  # record it
        return row, curve  # the frozen curve is never touched

    frozen.read_run = read_run  # main() looks read_run up in the module, so it now uses the wrapper
    sys.argv = [str(HERE / "analysis.py"), *rest]  # analysis.py's own options
    frozen.main()  # the frozen analysis, end to end
    unused = sorted(set(corrections) - set(applied))  # a second guard: listed cells the analysis never read
    if unused:  # should not happen after the check above; the output folder must then be discarded
        raise SystemExit(f"listed cells never read by the analysis, discard the output: {unused}")


if __name__ == "__main__":  # run main() only when executed, not when imported
    main()
