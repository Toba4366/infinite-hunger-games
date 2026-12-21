"""The lesson schedule's decay per update, per training game and per gradient step (2026-12-21).

Answers the owner's question about the decay-matched cell S128g: which `lr_lesson_decay` at 128 games per update
gives the same decay per training game as 0.005 at 64 games. Three parts:

1. Checks that `scheduled_learning_rate` matches the rate a real 6D run recorded at every iteration.
2. Prints the decay per update, per game, per learner interaction and per gradient step for each condition.
3. Draws the learning rate against iterations and against training games for every proposed schedule condition.

Usage: python lr_decay.py --results RESULTS_DIR --out OUT_DIR
"""

import argparse  # reads the two folder arguments
import glob  # finds the run's learning.json under its timestamped folders
import json  # reads learning.json
import os  # joins paths

import matplotlib  # the plotting library

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # the plotting interface
import numpy as np  # arrays and exp

from hunger_games.training.reinforce import RLConfig, scheduled_learning_rate  # the code under test

BASE_LR = 1e-3  # the experiment-6 policy learning rate
MINIBATCH = 256  # PPO samples per gradient step (the experiment-6 config)
PASSES = 4  # PPO passes over the batch per update (no target-KL stop in the factorial)
# The conditions: (label, games per update, decay per iteration; None means the constant rate).
CONDITIONS = [
    ("C64 / C128 constant", 64, None),
    ("S64: 64 games, d 0.005", 64, 0.005),
    ("S128: 128 games, d 0.005 (matched per update)", 128, 0.005),
    ("S128g: 128 games, d 0.010 (matched per game)", 128, 0.010),
    ("withdrawn: 128 games, d 0.0025", 128, 0.0025),
]


def check_against_run(results: str) -> str:
    """Recompute every recorded rate of d_sched_s28 from the code and return the largest relative error."""
    path = glob.glob(os.path.join(results, "d_sched_s28_*", "runs", "ppo*", "learning.json"))[0]  # the 6D run
    with open(path) as handle:  # open the per-iteration record
        rows = json.load(handle)  # one dict per iteration
    rl = RLConfig(learning_rate=BASE_LR, lr_schedule="lesson", lr_lesson_decay=0.005)  # 6D's d_sched config
    promotion = 0  # the iteration the current lesson started
    worst = 0.0  # the largest relative error seen
    for i, row in enumerate(rows):  # walk the iterations in order
        if i > 0 and row["lesson"] != rows[i - 1]["lesson"]:  # a new lesson starts here
            promotion = row["iteration"]  # the clock restarts at this iteration
        expected = scheduled_learning_rate(rl, row["iteration"], promotion)  # the code's rate
        worst = max(worst, abs(row["extra_learning_rate"] - expected) / expected)  # compare with the record
    return f"{len(rows)} iterations of d_sched_s28 checked; largest relative error {worst:.1e}"


def per_unit_table(mean_length: float) -> list[str]:
    """Decay constants per update, per game, per interaction and per gradient step, as markdown rows."""
    lines = ["| Condition | per update | per training game | per learner interaction | per gradient step |"]  # header
    lines.append("| --- | --- | --- | --- | --- |")  # markdown rule
    for label, games, decay in CONDITIONS:  # one row per condition
        if decay is None:  # the constant rate has no decay
            lines.append(f"| {label} | 0 | 0 | 0 | 0 |")  # all zeros
            continue  # next condition
        interactions = games * mean_length  # learner decisions per update
        steps = PASSES * interactions / MINIBATCH  # gradient steps per update
        cells = [decay, decay / games, decay / interactions, decay / steps]  # the four decay constants
        lines.append(f"| {label} | " + " | ".join(f"{c:.3g}" for c in cells) + " |")  # format the row
    return lines  # the table


def draw(out: str, lesson_games: int) -> None:
    """Plot the rate through one lesson against iterations (left) and against training games (right)."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4), sharey=True)  # two panels, same rate axis
    for label, games, decay in CONDITIONS:  # one curve per condition
        iterations = np.arange(lesson_games // games + 1)  # the iterations the lesson lasts at this batch size
        rate = BASE_LR * np.exp(-(decay or 0.0) * iterations)  # the implemented formula, t from 0
        style = ":" if "withdrawn" in label else "--" if "S128g" in label else "-"  # dotted, dashed or solid
        width = 3.0 if label.startswith("S64") else 1.5  # S64 drawn wider so the curves on top of it stay visible
        left.plot(iterations, rate, style, lw=width, label=label)  # rate against updates
        right.plot(iterations * games, rate, style, lw=width, label=label)  # rate against training games
    left.set_xlabel("iterations since promotion (updates)")  # left axis label
    right.set_xlabel("training games since promotion")  # right axis label
    left.set_ylabel("policy learning rate")  # shared rate label
    left.set_title(f"one lesson of {lesson_games:,} training games")  # what the panels show
    right.legend(fontsize=7)  # the legend on the right panel
    fig.tight_layout()  # no overlapping labels
    fig.savefig(os.path.join(out, "lr_decay_per_game.png"), dpi=130)  # write the figure


def main() -> None:
    """Run the check, print the table, draw the figure."""
    parser = argparse.ArgumentParser(description=__doc__)  # the command line
    parser.add_argument("--results", required=True)  # the folder holding the 6D run folders
    parser.add_argument("--out", required=True)  # where the figure goes
    args = parser.parse_args()  # read the flags
    print(check_against_run(args.results))  # part 1
    print("\n".join(per_unit_table(mean_length=400.0)))  # part 2, at an illustrative 400 ticks a game
    draw(args.out, lesson_games=25_600)  # part 3: a lesson of 400 iterations at 64 games


if __name__ == "__main__":  # run only when called as a script
    main()  # go
