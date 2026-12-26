"""Learning rate against games since promotion for S64, S128 and S128g (experiment 6F, stage 2 design review).

It reads no run data. It evaluates the real `scheduled_learning_rate` for the three schedule cells, prints a table
of the rate at chosen training-game counts into a lesson, and draws the rate against games and against iterations.

Usage: python lr_trajectories.py --out OUT_DIR
"""

import argparse  # reads the output folder argument
import os  # joins paths and makes the folder

import matplotlib  # the plotting library

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # the plotting interface

from hunger_games.training.reinforce import RLConfig, scheduled_learning_rate  # the code being described

# The three schedule cells: name, training games per update, decay per iteration.
CELLS = [("S64", 64, 0.005), ("S128", 128, 0.005), ("S128g", 128, 0.010)]
# Training games since the lesson began at which the table is printed (all are multiples of 128).
GAME_POINTS = [0, 3_840, 7_680, 15_360, 25_600, 64_000, 128_000]


def rate_after_games(games: int, per_update: int, decay: float) -> float:
    """The rate at the first iteration that starts after `games` training games of the current lesson."""
    # The config only matters through its learning rate, schedule name and decay.
    rl = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=decay)
    # Iterations completed since the promotion: games divided by the games each iteration plays.
    iterations = games // per_update
    # The trainer's own function, with the promotion at iteration 0.
    return scheduled_learning_rate(rl, iterations, promotion_epoch=0)


def main() -> None:
    """Print the table and draw the figure."""
    # Command line: where to put the figure.
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    # Make the folder if it is missing.
    os.makedirs(args.out, exist_ok=True)
    # Header row of the table, in units of 1e-4 so the numbers stay short.
    print("games into lesson | " + " | ".join(name for name, _, _ in CELLS) + "   (rate x 1e-4)")
    # One row per game count.
    for games in GAME_POINTS:
        # The three rates at this game count.
        rates = [rate_after_games(games, per, decay) * 1e4 for _, per, decay in CELLS]
        # Print the row with one decimal.
        print(f"{games:>17} | " + " | ".join(f"{r:.4g}" for r in rates))
    # One figure with two panels: against iterations, against games.
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    # One curve per cell on both panels.
    for name, per, decay in CELLS:
        # Iterations 0 to 400 in the lesson.
        iterations = list(range(0, 401))
        # The rate at each of those iterations.
        rl = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=decay)
        rates = [scheduled_learning_rate(rl, i) for i in iterations]
        # Left: rate against iterations (the schedule's own clock).
        left.plot(iterations, rates, label=name)
        # Right: the same rates against the training games those iterations played.
        right.plot([i * per for i in iterations], rates, label=name)
    # Axis labels and titles.
    left.set_xlabel("iterations since promotion")
    right.set_xlabel("training games since promotion")
    left.set_ylabel("policy learning rate")
    left.set_title("against updates")
    right.set_title("against training games")
    # Only the games panel needs a legend; S64 and S128g overlap there.
    right.legend()
    # Save and close.
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "exp6f_stage2_lr_trajectories.png"), dpi=120)
    plt.close(fig)


# Run main when the file is executed, not when imported.
if __name__ == "__main__":
    main()
