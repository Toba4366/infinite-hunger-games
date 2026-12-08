"""check_runs.py - which run folders under results/ are finished, which were killed, and which hold a broken file.

Since 0.12.1 a comparison ends by writing `complete.json` (see docs/research/artifacts.md) with the size and hash of
every record file, and each variant's folder under `runs/` ends the same way. This script reads those markers back
and sorts every run folder into one of three classes:

- complete: the marker is there and every file it lists is present at the recorded size;
- incomplete: there is no marker (the run was killed, or it predates 0.12.1). The detail lists which of the expected
  files exist and how many variant folders under `runs/` are complete;
- corrupt: a listed file's size differs from the marker, or a JSON file does not parse (a write cut short).

Folders written before 0.12.1 have no marker, so by the marker's standard they are all incomplete. `--legacy` judges
them the way the launchers' `saved` guard did until then: `results.csv`, `summary.json` and a `learning.json` in every
`runs/*/` folder make a run complete.

    python experiments/check_runs.py results                     # every run folder under results/
    python experiments/check_runs.py results/<run> results/<run> # named folders
    python experiments/check_runs.py results --legacy --strict   # exit 1 when anything is not complete

It writes nothing into the folders it reads.
"""

# Command line.
import argparse

# The marker and the record files are JSON.
import json

# Make the package importable when run from the repo root.
import sys
from pathlib import Path

# The repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# The marker reader.
from hunger_games.research.artifacts import is_complete, read_complete_marker  # noqa: E402

# The record files a finished comparison writes at the top of its folder.
EXPECTED = ["config.json", "results.csv", "summary.json", "results_table.tex", "report.md"]


def parses(path: Path) -> bool:
    """True when a JSON file reads and parses (a truncated one does not)."""
    # Any failure to read or parse is a no.
    try:
        json.loads(path.read_text())
    except (OSError, ValueError):
        return False
    return True


def run_folders(targets: list[str]) -> list[Path]:
    """The run folders named: a folder holding `config.json` is a run; any other folder is a results folder of runs."""
    # Collected in the order given.
    folders: list[Path] = []
    for target in targets:
        root = Path(target)
        # A run folder itself.
        if (root / "config.json").exists() or (root / "runs").exists():
            folders.append(root)
        # Otherwise every child folder that looks like a run (log files and loose files are skipped).
        else:
            folders.extend(
                child
                for child in sorted(root.iterdir())
                if child.is_dir() and ((child / "config.json").exists() or (child / "runs").exists())
            )
    return folders


def classify(folder: Path, legacy: bool = False) -> tuple[str, str]:
    """One folder's (status, detail): "complete", "incomplete" or "corrupt", and a short reason a reader can act on."""
    # The marker, if any; one that does not parse is itself a broken file.
    try:
        marker = read_complete_marker(folder)
    except ValueError:
        return "corrupt", "complete.json does not parse"
    # The variant folders and how many of them are complete, part of the detail either way.
    variants = (
        sorted(child for child in (folder / "runs").glob("*") if child.is_dir()) if (folder / "runs").exists() else []
    )
    finished = sum(1 for child in variants if is_complete(child))
    # A variant folder with a marker whose files no longer match is a broken file inside the run.
    broken = [child.name for child in variants if (child / "complete.json").exists() and not is_complete(child)]
    if broken:
        return "corrupt", f"variant folder {broken[0]} differs from its marker"
    # With a marker: every listed file at its size, and every listed JSON file parsing.
    if marker is not None:
        for name, entry in marker.get("files", {}).items():
            path = folder / name
            if not path.exists() or path.stat().st_size != entry["size"]:
                return "corrupt", f"{name} is {'missing' if not path.exists() else 'not the size the marker recorded'}"
            if name.endswith(".json") and not parses(path):
                return "corrupt", f"{name} does not parse"
        return (
            "complete",
            f"{len(marker.get('files', {}))} files, {finished}/{len(variants)} variants, {marker.get('commit')}",
        )
    # No marker: a JSON record that exists but does not parse was cut short.
    for name in ("config.json", "summary.json"):
        if (folder / name).exists() and not parses(folder / name):
            return "corrupt", f"{name} does not parse"
    # Which of the expected files are there.
    present = [name for name in EXPECTED if (folder / name).exists()]
    detail = f"no marker; has {', '.join(present) or 'none of the record files'}; {finished}/{len(variants)} variants complete"
    # The pre-0.12.1 standard: the two result files and a learning.json in every variant folder.
    if legacy and {"results.csv", "summary.json"} <= set(present) and variants:
        if all((child / "learning.json").exists() for child in variants):
            return "complete", f"legacy: results.csv, summary.json and {len(variants)} learning.json, no marker"
    return "incomplete", detail


def main(argv: list[str] | None = None) -> int:
    """Classify every folder named, print the table, return the exit code (1 with --strict and a problem)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("targets", nargs="+", help="a results folder, or run folders")
    parser.add_argument(
        "--legacy", action="store_true", help="count a pre-0.12.1 folder with its result files as complete"
    )
    parser.add_argument("--strict", action="store_true", help="exit 1 when any folder is incomplete or corrupt")
    args = parser.parse_args(argv)
    # Every folder, classified.
    rows = [(folder, *classify(folder, args.legacy)) for folder in run_folders(args.targets)]
    # The table: status, folder, detail.
    width = max((len(str(folder)) for folder, _, _ in rows), default=10)
    for folder, status, detail in rows:
        print(f"{status:<10} {str(folder):<{width}}  {detail}")
    # The counts.
    counts = {status: sum(1 for _, s, _ in rows if s == status) for status in ("complete", "incomplete", "corrupt")}
    print(
        f"{len(rows)} folders: {counts['complete']} complete, {counts['incomplete']} incomplete, {counts['corrupt']} corrupt"
    )
    # The exit code.
    return 1 if args.strict and (counts["incomplete"] or counts["corrupt"]) else 0


# Run as a script.
if __name__ == "__main__":
    sys.exit(main())
