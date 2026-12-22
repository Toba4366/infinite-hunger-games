"""Experiment 6F: run the frozen analysis with the owner-approved sleep correction applied to O4 only.

Approved by the owner on 2026-12-22 (RESEARCH_DECISIONS.md). The frozen script `analysis.py` is imported,
not edited. One of its functions, `read_run`, which builds the table row of one run, is wrapped: the
original runs first, then the row's O4 (hours to the criterion, or hours to the stop when censored) is
replaced by the corrected hours for the cells listed with --verified. Every other field of the row is
checked to be unchanged. Because the frozen `horizons` reads O4 from those rows, tau_4 is recomputed by the
frozen definition (the smallest O4 among censored runs) from the corrected values; nothing else is altered.

Inputs: the table written by sleep_adjust.py, and the cells whose power-log check passed (EXP6F_LOG.md).
The uncorrected analysis is the frozen script run on its own, kept as the sensitivity analysis.

Usage: python3 -I analysis_o4_sleep.py --corrections FILE --verified f_s64_s45 [...] -- <analysis.py options>
"""

import argparse  # reads this wrapper's own options
import csv  # reads the correction table
import importlib.util  # loads analysis.py from its file path
import math  # isnan, to compare missing values
import sys  # passes the remaining options on to the frozen script
from pathlib import Path  # finds analysis.py next to this file

HERE = Path(__file__).resolve().parent  # the folder holding this wrapper and the frozen analysis.py


def load_frozen():
    """Import the frozen analysis.py from this folder as a module, without running its main()."""
    spec = importlib.util.spec_from_file_location("exp6f_analysis", HERE / "analysis.py")  # where it lives
    module = importlib.util.module_from_spec(spec)  # an empty module object
    spec.loader.exec_module(module)  # run its top level: imports, constants, function definitions
    return module  # the frozen analysis, ready to use


def same(a, b) -> bool:
    """True when two row values are equal, counting two missing values (NaN) as equal, since NaN != NaN."""
    both_missing = isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b)  # NaN pair
    return both_missing or a == b  # equal, or both missing


def read_corrections(path: Path, verified: list[str]) -> dict[str, float]:
    """Corrected O4 hours for the verified, flagged cells, keyed by cell name such as f_s64_s45."""
    table = {row["cell"]: row for row in csv.DictReader(path.open())}  # every row of the table
    out = {}  # the corrections to apply
    for name in verified:  # only cells whose power-log check passed
        row = table.get(name)  # its row in the table
        if row is None or row["flagged"] != "True":  # a listed cell must exist and be flagged
            raise SystemExit(f"{name}: not a flagged cell in {path}")
        out[name] = float(row["o4_corrected_s"]) / 3600  # corrected seconds to hours, as O4 is in hours
    return out


def main() -> None:
    """Wrap the frozen row builder so it corrects O4 for the verified cells, then run the frozen analysis."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # this wrapper's options
    parser.add_argument("--corrections", type=Path, required=True)  # sleep_adjust.py's table
    parser.add_argument("--verified", nargs="+", required=True)  # cells whose power-log check passed
    args, rest = parser.parse_known_args()  # the rest belongs to analysis.py
    corrections = read_corrections(args.corrections, args.verified)  # hours to substitute
    frozen = load_frozen()  # the frozen analysis
    original = frozen.read_run  # its row builder, kept to call first
    applied = []  # cells actually corrected, to confirm every listed cell was found

    def read_run(cell, seed, folder, ledger, require_ledger=False):
        """The frozen read_run, then O4 replaced for a verified cell; any other change is refused."""
        row, curve = original(cell, seed, folder, ledger, require_ledger)  # the frozen row, unchanged
        name = f"f_{cell}_s{seed}"  # the orchestrator's name for this run
        if name in corrections:  # a verified, flagged cell
            before = dict(row)  # a copy, to prove only O4 changes
            row["O4"] = corrections[name]  # the corrected hours
            changed = [k for k in row if k != "O4" and not same(row[k], before[k])]  # anything else that moved
            if changed:  # cannot happen with the line above; a guard against later edits
                raise SystemExit(f"{name}: fields other than O4 changed: {changed}")
            applied.append(name)  # record it
            print(f"sleep correction: {name} O4 {before['O4']:.4f} h -> {row['O4']:.4f} h")  # visible in the log
        return row, curve  # the frozen curve is never touched

    frozen.read_run = read_run  # main() looks read_run up in the module, so it now uses the wrapper
    sys.argv = [str(HERE / "analysis.py"), *[r for r in rest if r != "--"]]  # analysis.py's own options
    frozen.main()  # the frozen analysis, end to end
    missing = sorted(set(corrections) - set(applied))  # listed cells the analysis never read
    if missing:  # a typo or a missing run folder must not pass silently
        raise SystemExit(f"listed cells not found among the runs: {missing}")


if __name__ == "__main__":  # run main() only when executed, not when imported
    main()
