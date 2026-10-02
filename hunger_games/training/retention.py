"""training/retention.py - does a learner still pass the lessons it has already passed?

A curriculum teaches one lesson at a time, and a network that keeps training on a later lesson can lose an
earlier skill: catastrophic forgetting (McCloskey and Cohen 1989; French 1999). The growing-network programme
makes progressive columns (Rusu et al. 2016) conditional on measuring forgetting first, so this module measures
it. After every promotion the trainer calls `retention_panel`, which replays a few games of the champion
on every lesson already passed and reports, per lesson, the win rate, the survival share and the kills per copy,
plus the value of the metric that lesson is judged on and its bar. Over a run those rows form a retention
matrix (one row per promotion, one column per lesson); a lesson whose judged value has fallen below its bar has
been forgotten. `experiments/analyze_retention.py` draws the matrix from a finished run.
"""

# Parallel replay.
from concurrent.futures import ProcessPoolExecutor

# Arrays for the means.
import numpy as np

# Settings.
from hunger_games.config import SimulationConfig

# Custom setups.
from hunger_games.scenario import Scenario

# Lessons, learner specs, slots and the stage config builder.
from hunger_games.training.common import LearnerSpec, Stage, learner_ids, stage_config


def retention_panel(
    base: SimulationConfig,
    stages: tuple[Stage, ...] | list[Stage],
    spec: LearnerSpec,
    learners: int,
    games: int,
    seed: int,
    scenario: Scenario | None = None,
    workers: int = 1,
    greedy: bool = False,
) -> dict[str, dict]:
    """Replay `games` games of `spec` on every lesson in `stages`; one row of numbers per lesson.

    `base` is the config the curriculum started from (each lesson's roster and rules are built on it, exactly as
    training did), `learners` the learner copies per game, and `seed` the first game seed (game i uses seed + i,
    the same for every lesson and every promotion, so rows are comparable). `greedy` picks the policy's most
    likely action every tick; the default, False, samples actions as training does, so a lesson is retested the
    way its promotion was judged (in experiment 4, five greedy games read below the bar at the very promotion
    that passed a lesson, because the sampled policy and the greedy one are different policies). The evolutionary
    trainers pass True: their genomes played greedily when they were judged.
    """
    # The episode job, imported here so this module does not import the trainer that imports it.
    from hunger_games.training.reinforce import _run_episode_job

    # One row per lesson.
    rows: dict[str, dict] = {}
    for stage in stages:
        # The lesson's config: its opponents, its rules, its masks.
        config = stage_config(base, stage, learners)
        # The learner slots on that roster.
        ids = learner_ids(config.num_players, learners)
        # The jobs: fixed seeds, no recording, sampled play unless `greedy` (see the docstring).
        jobs = [(config, scenario, spec, ids, seed + i, greedy, False) for i in range(games)]
        # Play, in parallel when asked.
        if workers > 1 and len(jobs) > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(_run_episode_job, jobs))
        else:
            results = [_run_episode_job(job) for job in jobs]
        # Every learner copy's outcome.
        outcomes = [o for r in results for o in r["outcomes"].values()]
        # The three measures every lesson is judged on somewhere.
        win_rate = float(np.mean([r["learner_won"] for r in results]))
        survival = float(np.mean([o["survival"] for o in outcomes])) / max(1, config.ticks_per_game)
        kills = float(np.mean([o["kills"] for o in outcomes]))
        # The game-level rates the hunting and recover lessons are judged on: any kill, any pick-up or heal.
        hunt_rate = float(np.mean([r.get("learner_hunted", False) for r in results]))
        loot_rate = float(np.mean([r.get("learner_looted", False) for r in results]))
        # The one this lesson is judged on (a score lesson is judged on return, which is not comparable across
        # lessons; report its win rate and say so through the metric name).
        judged = {
            "win_rate": win_rate,
            "survival": survival,
            "kills": kills,
            "hunt_rate": hunt_rate,
            "loot_rate": loot_rate,
            "score": win_rate,
        }[stage.metric]
        # The row.
        rows[stage.name] = {
            "metric": stage.metric,
            "threshold": float(stage.threshold),
            "judged": judged,
            "win_rate": win_rate,
            "survival": survival,
            "kills": kills,
            "hunt_rate": hunt_rate,
            "loot_rate": loot_rate,
            "games": len(results),
        }
    # Done.
    return rows
