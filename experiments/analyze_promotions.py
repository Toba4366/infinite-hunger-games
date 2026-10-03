"""analyze_promotions.py - the promotion ledger of a finished run: how every lesson was passed, or not.

Since 0.10.1 a lesson is passed in two steps: a window of validation games must beat luck, and a confirmation
batch on fresh seeds must beat it again. A reader of a run then needs four numbers per lesson and variant, not one:
when the first window passed, how many windows passed (candidate attempts), how many confirmation batches passed,
and how the lesson ended (earned, forced by the patience, or still being trained). Two more make the numbers
honest. The expected number of confirmations luck alone would have passed over those attempts (the sum of each
batch's chance tail), because a test repeated often enough is passed by luck eventually, and that is a stated
limitation of the design rather than a hidden one. And the skill at exit: the last window's judged value against
the bar, so a patience-forced promotion says how far from the bar the learner was pushed on, and the retention
panel can later say whether training on the next lesson repaired it.

    python experiments/analyze_promotions.py results/<run>          # writes <run>/promotions/
"""

# Command-line parsing.
import argparse

# The run's rows and settings.
import json

# The repo root on the path, so the script runs from anywhere.
import sys

# Paths.
from pathlib import Path

# Charts, drawn to files only.
import matplotlib

# No windows.
matplotlib.use("Agg")

# The plotting interface.
import matplotlib.pyplot as plt

# Means.
import numpy as np

# Tables.
import pandas as pd

# The package lives one folder up.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# The chance arithmetic and the lessons (to look a lesson's luck rate up by name).
from hunger_games.training.common import Curriculum, CurriculumConfig, binomial_tail, luck_chance  # noqa: E402

# Every lesson the curricula know, by name, so a row's lesson can be matched to its luck rate.
LESSONS = {
    stage.name: stage
    for kind in ({}, {"combat": True}, {"combat": True, "fine": True}, {"masked": True, "combat": True, "fine": True})
    for stage in Curriculum(CurriculumConfig.lessons(**kind)).stages
}


def lesson_chance(lesson: str, opponents: int, learners: int) -> float | None:
    """The share of games a lesson's metric reaches by luck: from the roster for wins, from the lesson for the rest."""
    # The lesson, when it is one the curricula know; the ladder's "beat N" stages are win lessons too.
    stage = LESSONS.get(lesson)
    # Its metric (an unknown lesson is taken to be judged on wins).
    metric = stage.metric if stage is not None else "win_rate"
    # Wins: the learner copies against the opponents.
    if metric == "win_rate":
        return luck_chance(opponents, learners) if opponents > 0 else None
    # A measured luck rate, when the lesson carries one; survival has none.
    return stage.chance if stage is not None else None


def ledger(rows: list[dict], learners: int = 1) -> list[dict]:
    """One entry per lesson a variant trained on: the four numbers, the expected lucky passes and the skill at exit."""
    # The rows of each stage, in order.
    by_stage: dict[int, list[dict]] = {}
    # Group them.
    for row in rows:
        by_stage.setdefault(int(row.get("stage", 0)), []).append(row)
    # One entry per stage.
    entries = []
    # Lowest stage first.
    for stage, items in sorted(by_stage.items()):
        # The lesson's name and opponents, as the rows record them.
        lesson = items[-1].get("lesson") or f"stage {stage}"
        # The opponents it faced.
        opponents = int(items[-1].get("opponents", 0))
        # The luck rate of its metric.
        chance = lesson_chance(lesson, opponents, learners)
        # The confirmation batches played on this lesson.
        batches = [row["extra_confirmation"] for row in items if row.get("extra_confirmation")]
        # Those that passed.
        passed = [batch for batch in batches if batch.get("passed")]
        # What luck alone would have passed over these attempts: the chance tail of each counted batch.
        lucky = sum(
            binomial_tail(int(batch["games"]), chance, int(batch["needed"]))
            for batch in batches
            if chance is not None and batch.get("p") is not None
        )
        # How the lesson ended: the last row of the stage is followed by a row of the next stage (a promotion) or not.
        last = rows.index(items[-1])
        # Still being trained when the run stopped.
        if last + 1 >= len(rows):
            exit_how = "still there"
        # Earned: the stage's last row carries a passed batch.
        elif items[-1].get("extra_confirmation") and items[-1]["extra_confirmation"].get("passed"):
            exit_how = "merit"
        # Otherwise the patience forced it.
        else:
            exit_how = "patience"
        # The skill at exit: the last window's judged values against the bar.
        judged = [row["judged"] for row in items[-5:] if row.get("judged") is not None]
        # The bar those values were judged against.
        bar = items[-1].get("judged_bar")
        # The first iteration a window passed.
        first = next((int(row["iteration"]) for row in items if row.get("extra_confirmation")), None)
        # The entry.
        entries.append(
            {
                "lesson": lesson,
                "entered": int(items[0]["iteration"]),
                "iterations": len(items),
                "first_candidate": first,
                "attempts": len(batches),
                "confirmed": len(passed),
                "expected_lucky": round(float(lucky), 3),
                "exit": exit_how,
                "skill_at_exit": round(float(np.mean(judged)), 3) if judged else None,
                "bar": round(float(bar), 3) if bar is not None else None,
                "chance": round(float(chance), 3) if chance is not None else None,
            }
        )
    # Done.
    return entries


def draw_funnel(entries: list[dict], title: str, path: Path) -> Path:
    """One bar group per lesson: windows that passed and batches that passed, with how the lesson ended above."""
    # The lessons in order.
    names = [entry["lesson"] for entry in entries]
    # Their positions.
    x = np.arange(len(names))
    # A figure wide enough for the names.
    fig, ax = plt.subplots(figsize=(max(6.0, 1.2 * len(names)), 3.8))
    # Attempts and confirmations side by side.
    ax.bar(x - 0.2, [entry["attempts"] for entry in entries], width=0.4, color="#c9dcf3", label="windows that passed")
    ax.bar(x + 0.2, [entry["confirmed"] for entry in entries], width=0.4, color="#2e8b57", label="batches that passed")
    # The exit written above each group.
    for index, entry in enumerate(entries):
        ax.text(index, max(entry["attempts"], entry["confirmed"]) + 0.5, entry["exit"], ha="center", fontsize=7)
    # Labels.
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("count")
    ax.set_title(f"{title}: candidate windows and confirmations per lesson", fontsize=10)
    ax.legend(fontsize=8)
    # Tidy.
    fig.tight_layout()
    # Save.
    fig.savefig(path, dpi=120)
    # Free the figure.
    plt.close(fig)
    # Done.
    return path


def analyze(run_folder: str | Path, out: str = "promotions") -> Path:
    """Write promotions.csv, promotions.md and one funnel chart per variant; returns the folder."""
    # The run.
    run = Path(run_folder)
    # Its settings, for each variant's learner count.
    setup = json.loads((run / "config.json").read_text())
    # The learners per game of every variant (one when the settings do not say).
    learners_of = {
        v["name"]: int((v.get("settings") or {}).get("learners_per_game", 1)) for v in setup.get("variants", [])
    }
    # The output folder.
    target = run / out
    target.mkdir(parents=True, exist_ok=True)
    # The tables of every variant, and the report's lines.
    frames = []
    lines = ["# Promotions", "", f"Run `{run.name}`.", ""]
    # Every variant folder with learning rows.
    folders = sorted((run / "runs").glob("*")) if (run / "runs").exists() else []
    for folder in folders:
        # No rows: nothing to read.
        if not (folder / "learning.json").exists():
            continue
        # The variant's name (the folder carries a date and a time stamp).
        name = folder.name.rsplit("_", 2)[0]
        # Its rows and its ledger.
        rows = json.loads((folder / "learning.json").read_text())
        entries = ledger(rows, learners_of.get(name, 1))
        # No curriculum: nothing to promote through.
        if len(entries) <= 1 and entries and entries[0]["lesson"].startswith("stage"):
            continue
        # The table.
        frame = pd.DataFrame(entries)
        frame.insert(0, "variant", name)
        frames.append(frame)
        # The chart and the section.
        chart = draw_funnel(entries, name, target / f"{name}.png")
        lines.append(f"## {name}")
        lines.append("")
        lines.append(frame.drop(columns=["variant"]).to_markdown(index=False))
        lines.append("")
        # The totals, with the expected lucky passes.
        lucky_total = float(frame["expected_lucky"].sum())
        lines.append(
            f"Windows that passed: {int(frame['attempts'].sum())}; batches that passed: {int(frame['confirmed'].sum())}; "
            f"confirmations luck alone would have passed over those attempts: {lucky_total:.2f} expected. "
            f"Chart: `{chart.name}`."
        )
        lines.append("")
    # The combined table.
    if frames:
        pd.concat(frames).to_csv(target / "promotions.csv", index=False)
    # What the columns mean.
    lines.append(
        "Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; "
        "`attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum "
        "over those batches of the probability luck alone passes one, a stated limitation of repeated testing; "
        "`exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged "
        "value against `bar`; `chance` the lesson's luck rate."
    )
    # The report.
    (target / "promotions.md").write_text("\n".join(lines))
    # Done.
    return target


def main() -> None:
    """Parse the arguments and analyse one run."""
    # The arguments.
    parser = argparse.ArgumentParser(description="the promotion ledger of a finished run")
    parser.add_argument("run", help="a comparison run folder")
    parser.add_argument("--out", default="promotions", help="output folder name inside the run")
    args = parser.parse_args()
    # Run, and say where the files went.
    print(analyze(args.run, args.out))


# Run.
if __name__ == "__main__":
    main()
