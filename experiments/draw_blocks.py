"""draw_blocks.py - draw block programs (brain/blocks.py) as diagrams for the papers.

    python experiments/draw_blocks.py                         # the three presets into docs/results/block_presets/
    python experiments/draw_blocks.py my_brain.blocks.json    # a saved program, next to it as a PNG
    python experiments/draw_blocks.py coward --out figures    # a preset into another folder
    python experiments/draw_blocks.py coward --situation threatened   # the coward thinking, values on every block

Each diagram is one row per rule: its conditions, its score and the action it proposes (`plots.rule_diagram`);
with `--wiring` it is every block and wire instead, banded rule by rule as the dashboard's block editor lays
them out (`plots.block_diagram`), which is long for a preset of 180 blocks. With `--situation` the
program is evaluated on a staged perception (a seeded game's first perception with a few bars and neighbours
set by hand) and the diagram shows every block's value, the conditions that hold and the proposal that won.
"""

# Command-line arguments.
import argparse

# The repo root on the path, so the script runs from anywhere.
import sys

# Paths.
from pathlib import Path

# The package lives one folder up.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# The presets and the program loader.
from hunger_games.brain.blocks import PRESETS, BlockProgram, preset

# A seeded game, to perceive from.
from hunger_games.config import SimulationConfig
from hunger_games.game import Game

# A neighbour to stage.
from hunger_games.perception import NearbyPlayer

# The diagram.
from hunger_games.research.plots import block_diagram, rule_diagram


def situation(name: str):
    """A staged perception by name: the first tribute's view at the start of a seeded game, then edited.

    `calm`: as perceived. `thirsty`: thirst 0.3 on dry land with water five cells east. `hungry`: hunger 0.3
    with no rations, off the grass with grass to the north. `threatened`: healthy and armed with a tribute two
    cells away. `hurt`: health 0.2 with that same tribute. `fog`: standing in the game makers' danger zone.
    """
    # The seeded view.
    game = Game(SimulationConfig(width=60, height=60, seed=5))
    player = game.players[0]
    perception = player.perceive(game.arena, game.players, False, 0.0, 1.0, game.config.vision_radius)
    # Alone and comfortable to start with.
    perception.nearby_players = []
    perception.thirst = perception.hunger = perception.health = 0.9
    # The edits.
    if name == "thirsty":
        perception.thirst, perception.in_water = 0.3, False
        perception.water_direction, perception.water_distance = (1, 0), 5.0
    elif name == "hungry":
        perception.hunger, perception.food_count = 0.3, 0
        perception.grass_direction, perception.grass_distance = (0, -1), 4.0
        perception.terrain_here = type(perception.terrain_here).SAND
    elif name in ("threatened", "hurt"):
        perception.weapon_quality = 0.8
        perception.nearby_players = [NearbyPlayer(99, 2, 0, 2.0, 0.5, 0.9)]
        if name == "hurt":
            perception.health = 0.2
    elif name == "fog":
        perception.in_danger_zone, perception.safe_direction = True, (-1, 0)
    elif name != "calm":
        raise SystemExit(f"unknown situation {name!r}: calm, thirsty, hungry, threatened, hurt or fog")
    # Done.
    return perception


def main() -> None:
    """Parse the arguments and draw each program."""
    # The arguments.
    parser = argparse.ArgumentParser(description="draw block programs as diagrams")
    parser.add_argument("programs", nargs="*", help="preset names or .blocks.json files; none means every preset")
    parser.add_argument("--out", default="docs/results/block_presets", help="folder for the PNGs")
    parser.add_argument(
        "--wiring", action="store_true", help="draw every block and wire (the editor's view) instead of the rules"
    )
    parser.add_argument(
        "--situation",
        default=None,
        help="evaluate on a staged perception: calm, thirsty, hungry, threatened, hurt, fog",
    )
    args = parser.parse_args()
    # The perception to show the program thinking on, if asked.
    vector = situation(args.situation).to_vector() if args.situation else None
    # The output folder.
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # Every preset by default.
    names = args.programs or list(PRESETS)
    # Each one.
    for name in names:
        # A file or a preset.
        if name.endswith(".json"):
            program, stem = BlockProgram.load(name), Path(name).name.split(".")[0]
        else:
            program, stem = preset(name), name
        # Draw it, named by the situation when there is one.
        suffix = f"_{args.situation}" if args.situation else ""
        title = f"{stem}: {len(program.nodes)} blocks" + (f", {args.situation}" if args.situation else "")
        draw = block_diagram if args.wiring else rule_diagram
        name = f"{stem}{suffix}{'_wiring' if args.wiring else ''}.png"
        path = draw(program, out / name, title=title, vector=vector)
        print(path)


# Run.
if __name__ == "__main__":
    main()
