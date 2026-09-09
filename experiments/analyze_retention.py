"""analyze_retention.py - the retention matrix of every variant in a finished run.

Trainers run with `retention_games` above 0 replay the passed lessons after every promotion and keep the panel
in the iteration's extras, which `learning.json` stores as `extra_retention`. This script gathers those rows
into one matrix per variant (rows: the iteration of each promotion; columns: the lessons), marks every cell
whose judged value fell below the lesson's bar, and writes a table and a heatmap. A variant with no retention
rows (it never promoted, or ran without the setting) is listed as such rather than skipped silently.

    python experiments/analyze_retention.py results/<run>          # writes <run>/retention/
"""

# Command line.
import argparse

# The learning rows.
import json

# Paths.
from pathlib import Path

# Charts, headless.
import matplotlib

# The Agg backend draws to files without a display.
matplotlib.use("Agg")
# The plotting API.
import matplotlib.pyplot as plt  # noqa: E402

# Arrays and tables.
import pandas as pd  # noqa: E402


def retention_rows(learning: list[dict]) -> list[tuple[int, dict]]:
    """The (iteration, panel) pairs of every promotion that measured retention."""
    # Rows that carry a panel.
    return [(int(row["iteration"]), row["extra_retention"]) for row in learning if row.get("extra_retention")]


def matrix(rows: list[tuple[int, dict]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Two tables: the judged value per (promotion, lesson), and whether that value is below the lesson's bar."""
    # The lessons, in the order they first appear (the curriculum's order).
    lessons: list[str] = []
    for _, panel in rows:
        lessons += [name for name in panel if name not in lessons]
    # Values and forgetting flags, NaN where a lesson was not yet passed at that promotion.
    values = pd.DataFrame(index=[it for it, _ in rows], columns=lessons, dtype=float)
    forgotten = pd.DataFrame(index=values.index, columns=lessons, dtype=object)
    for iteration, panel in rows:
        for name, cell in panel.items():
            values.loc[iteration, name] = cell["judged"]
            forgotten.loc[iteration, name] = bool(cell["judged"] < cell["threshold"])
    # Name the index.
    values.index.name = "promoted at iteration"
    forgotten.index.name = values.index.name
    return values, forgotten


def draw(values: pd.DataFrame, forgotten: pd.DataFrame, title: str, path: Path) -> Path:
    """A heatmap of the judged values, forgotten cells outlined."""
    fig, ax = plt.subplots(figsize=(1.2 + 0.9 * len(values.columns), 1.0 + 0.5 * len(values)))
    image = ax.imshow(values.to_numpy(dtype=float), aspect="auto", vmin=0.0, vmax=1.0, cmap="viridis")
    ax.set_xticks(range(len(values.columns)), values.columns, rotation=30, ha="right", fontsize=8)
    ax.set_yticks(range(len(values)), [str(i) for i in values.index], fontsize=8)
    ax.set_ylabel(values.index.name)
    ax.set_title(title)
    # Outline every forgotten cell.
    for r in range(len(values)):
        for c in range(len(values.columns)):
            if forgotten.iloc[r, c] is True:
                ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False, edgecolor="red", linewidth=2))
    fig.colorbar(image, ax=ax, label="judged value (the lesson's own metric)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def analyze(run_folder: str | Path, out: str = "retention") -> Path:
    """Write retention.md and one heatmap per variant that measured retention; returns the folder."""
    # The run.
    folder = Path(run_folder)
    target = folder / out
    target.mkdir(parents=True, exist_ok=True)
    # Every variant's final learning rows.
    lines = ["# Retention matrices", ""]
    found = 0
    for learning_file in sorted((folder / "runs").glob("*/learning.json")):
        name = learning_file.parent.name
        rows = retention_rows(json.loads(learning_file.read_text()))
        # Say when there is nothing, rather than skipping.
        if not rows:
            lines += [f"## {name}", "", "No retention rows: no promotion measured retention in this run.", ""]
            continue
        found += 1
        values, forgotten = matrix(rows)
        chart = draw(values, forgotten, name, target / f"{name}.png")
        lines += [f"## {name}", "", values.to_markdown(floatfmt=".2f"), ""]
        slipped = [(it, col) for it in values.index for col in values.columns if forgotten.loc[it, col] is True]
        lines += [
            (f"Forgotten (below the bar): {slipped}" if slipped else "No passed lesson fell below its bar."),
            "",
            f"![{name}]({chart.name})",
            "",
        ]
    (target / "retention.md").write_text("\n".join(lines))
    # A run with no rows at all is probably the wrong run; say so on the way out.
    if found == 0:
        print(f"warning: no variant under {folder / 'runs'} carries retention rows (retention_games was 0?)")
    return target


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", help="a comparison run folder")
    parser.add_argument("--out", default="retention", help="output folder name inside the run")
    args = parser.parse_args()
    print(f"retention written to {analyze(args.run, args.out)}")


# Run as a script.
if __name__ == "__main__":
    main()
