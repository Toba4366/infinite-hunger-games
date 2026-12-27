"""Measure how often v1 tributes see each other again, and how health changes while they are out of sight.

Plays seeded games of the default v1 simulator (scripted voting brains, no training) and reads what each brain
was shown through `Game.decision_hooks`. Run from the repository root:

    python docs/research/program/analyses/scripts/belief_tau/measure_belief_tau.py --out OUTPUT_FOLDER
"""

# Command-line options.
import argparse

# The report is written as JSON.
import json

# Exponentials for the belief curves.
import math

# The import path, so the script finds the checkout it sits in.
import sys

# Paths.
from pathlib import Path

# Arrays and percentiles.
import numpy as np

# The repository root is six folders above this file.
sys.path.insert(0, str(Path(__file__).resolve().parents[6]))

from hunger_games.config import SimulationConfig  # noqa: E402 - needs the path line above
from hunger_games.game import Game  # noqa: E402

# Elapsed-tick values at which persistence and the belief curves are reported.
ELAPSED = (6, 12, 24, 48, 96, 192)
# Every belief rule scored against the truth: (last reading h, ticks since it) -> believed health.
RULES = {
    "B1 reset to 1.0": lambda h, dt: 1.0,
    "B2 tau 24": lambda h, dt: h + (1.0 - h) * (1.0 - math.exp(-dt / 24)),
    "B3 tau 48": lambda h, dt: h * math.exp(-dt / 48) if h < 0.5 else h,
    "B3 tau 96": lambda h, dt: h * math.exp(-dt / 96) if h < 0.5 else h,
    "B4 keep h": lambda h, dt: h,
}


def play(seed: int) -> dict:
    """One game; returns every re-encounter, every out-of-sight tick and every final sighting."""
    game = Game(SimulationConfig(seed=seed))
    # (observer, target) -> [tick last seen, health read then, tick last looked, true health then].
    records = {}
    # Rows: (ticks since last seen, health read then, health now).
    reencounters, hidden = [], []
    # Rows: (health read at last sighting, true change over one out-of-sight tick).
    deltas = []
    # Healing events and living tribute-ticks (one decision is one living tribute-tick).
    counts = {"tribute_ticks": 0, "medkit_uses": 0, "effective_rests": 0, "continuing": 0, "dead_hidden": {}}

    def on_decision(player, perception, action):
        """Compare what this tribute sees now with what it saw before."""
        tick = game.tick
        counts["tribute_ticks"] += 1
        # The v1 healing rules: a carried medkit always works; rest only heals minor wounds.
        counts["medkit_uses"] += action.kind.name == "HEAL" and player.medicine > 0
        counts["effective_rests"] += action.kind.name == "REST" and 0.5 <= player.health < 1.0
        seen = {entry.player_id: entry.health for entry in perception.nearby_players}
        for target_id, health in seen.items():
            record = records.get((player.player_id, target_id))
            if record is not None:
                elapsed = tick - record[0]
                if elapsed == 1:
                    counts["continuing"] += 1
                else:
                    reencounters.append((elapsed, record[1], health))
            records[player.player_id, target_id] = [tick, health, tick, health]
        for (observer_id, target_id), record in records.items():
            if observer_id != player.player_id or target_id in seen:
                continue
            target = game.player_by_id[target_id]
            elapsed = tick - record[0]
            if not target.alive:
                # Counted by elapsed ticks so the share of dead targets can be reported.
                counts["dead_hidden"][elapsed] = counts["dead_hidden"].get(elapsed, 0) + 1
                continue
            hidden.append((elapsed, record[1], target.health))
            if tick - record[2] == 1:
                deltas.append((record[1], target.health - record[3]))
            record[2], record[3] = tick, target.health

    game.decision_hooks.append(on_decision)
    game.run()
    # For each pair's last sighting: ticks until the target died or the game ended, and which came first.
    finals = []
    for (observer_id, target_id), record in records.items():
        target_end = game.death_ticks.get(target_id, game.tick)
        observer_end = game.death_ticks.get(observer_id, game.tick)
        finals.append((target_end - record[0], target_id in game.death_ticks, observer_end < target_end))
    return {
        "reencounters": np.array(reencounters, float).reshape(-1, 3),
        "hidden": np.array(hidden, float).reshape(-1, 3),
        "deltas": np.array(deltas, float).reshape(-1, 2),
        "finals": np.array(finals, float).reshape(-1, 3),
        **counts,
    }


def quantiles(values: np.ndarray) -> dict:
    """Count, quartiles and 90th percentile."""
    q25, median, q75, q90 = np.percentile(values, [25, 50, 75, 90])
    return {"n": int(values.size), "q25": q25, "median": median, "q75": q75, "q90": q90}


def ratio(games: list, part) -> dict:
    """A pooled mean over games with a 95 percent interval from resampling whole games (events share a game)."""
    # `part` gives each game's (sum, count).
    totals = np.array([part(game) for game in games], float)
    picks = np.random.default_rng(0).integers(len(games), size=(2000, len(games)))
    sums = totals[picks].sum(axis=1)
    low, high = np.percentile(sums[:, 0] / sums[:, 1], [2.5, 97.5])
    return {"value": totals[:, 0].sum() / totals[:, 1].sum(), "ci": [low, high], "n": int(totals[:, 1].sum())}


def share(table: str, keep, value) -> callable:
    """Build the (sum, count) function for `ratio` from a row filter and a per-row value."""

    def part(game):
        rows = game[table][keep(game[table])]
        return value(rows).sum(), len(rows)

    return part


def summarise(games: list) -> dict:
    """Every number the design file quotes."""
    stack = {name: np.concatenate([g[name] for g in games]) for name in ("reencounters", "finals", "deltas")}
    gaps, finals, deltas = stack["reencounters"], stack["finals"], stack["deltas"]
    # Seen continuously is not a new encounter, so every gap is at least two ticks.
    assert gaps[:, 0].min() >= 2
    every = lambda rows: np.ones(len(rows), bool)  # noqa: E731
    wounded = lambda rows: rows[:, 1] < 0.5  # noqa: E731
    out = {
        "games": len(games),
        "gap_ticks": quantiles(gaps[:, 0]),
        "gap_ticks_last_read_below_half": quantiles(gaps[wounded(gaps), 0]),
        "continuing_sightings": sum(g["continuing"] for g in games),
        "last_sighting_to_target_death_or_end": quantiles(finals[:, 0]),
        "last_sighting_target_died_share": finals[:, 1].mean(),
        "last_sighting_observer_died_first_share": finals[:, 2].mean(),
        "gap_within": {
            str(limit): ratio(games, share("reencounters", every, lambda r, t=limit: r[:, 0] <= t))
            for limit in (48, 96, 192)
        },
    }
    for label, keep in (("all", every), ("below_half", wounded)):
        rows = deltas[deltas[:, 0] < 0.5] if label == "below_half" else deltas
        change = rows[:, 1]
        out[f"hidden_tick_change_{label}"] = {
            "n": len(change),
            "mean": change.mean(),
            "share_unchanged": np.mean(np.abs(change) < 1e-9),
            "share_bleed": np.mean(np.isclose(change, -0.004)),
            "share_big_drop": np.mean(change < -0.05),
            "share_up": np.mean(change > 1e-9),
        }
        out[f"persistence_{label}"] = {
            str(t): ratio(
                games,
                share(
                    "hidden",
                    lambda r, t=t, keep=keep: (r[:, 0] == t) & keep(r),
                    lambda r: np.abs(r[:, 2] - r[:, 1]) <= 0.1 + 1e-9,
                ),
            )
            for t in ELAPSED
        }
        # Mean true health of living, unseen targets against the mean each rule would believe at the same moments.
        out[f"curve_{label}"] = {}
        for t in ELAPSED:
            hidden = np.concatenate([g["hidden"] for g in games])
            rows = hidden[(hidden[:, 0] == t) & keep(hidden)]
            dead = sum(g["dead_hidden"].get(t, 0) for g in games)
            out[f"curve_{label}"][str(t)] = {
                "n": len(rows),
                "dead_share_all_readings": dead / (dead + int((hidden[:, 0] == t).sum())),
                "true": rows[:, 2].mean(),
                **{name: float(np.mean([rule(h, t) for h in rows[:, 1]])) for name, rule in RULES.items()},
            }
        # Mean absolute error at the moment of re-encounter, within the 192-tick memory limit.
        out[f"mae_at_reencounter_{label}"] = {
            name: ratio(
                games,
                share(
                    "reencounters",
                    lambda r, keep=keep: (r[:, 0] <= 192) & keep(r),
                    lambda r, rule=rule: np.array([abs(rule(h, dt) - now) for dt, h, now in r]),
                ),
            )
            for name, rule in RULES.items()
        }
    # Paired differences in absolute error between rules, on the same re-encounters of wounded-last-read opponents.
    out["mae_difference_below_half"] = {
        f"{first} minus {second}": ratio(
            games,
            share(
                "reencounters",
                lambda r: (r[:, 0] <= 192) & (r[:, 1] < 0.5),
                lambda r, a=RULES[first], b=RULES[second]: np.array(
                    [abs(a(h, dt) - now) - abs(b(h, dt) - now) for dt, h, now in r]
                ),
            ),
        )
        for first, second in (("B3 tau 48", "B3 tau 96"), ("B3 tau 48", "B4 keep h"), ("B3 tau 96", "B4 keep h"))
    }
    ticks = sum(g["tribute_ticks"] for g in games)
    out["healing"] = {
        "living_tribute_ticks": ticks,
        "medkit_uses": int(sum(g["medkit_uses"] for g in games)),
        "effective_rests": int(sum(g["effective_rests"] for g in games)),
    }
    return out


def main() -> None:
    """Play the seeds and write summary.json into the output folder."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="a folder outside the repository")
    parser.add_argument("--first-seed", type=int, default=1000)
    parser.add_argument("--games", type=int, default=200)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    games = [play(seed) for seed in range(args.first_seed, args.first_seed + args.games)]
    text = json.dumps(summarise(games), indent=1, default=float)
    (args.out / "summary.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
