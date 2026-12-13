"""Exactness tests for the 0.12.2 speedups of the voting brain's draw, the interned actions and `field_knowledge`.

Release 0.12.2 replaced the `rng.choice(n, p=...)` call in `Ballot.winner` with the arithmetic numpy 1.26.4 runs
inside that call, keyed the ballot by plain tuples, handed out pre-built MOVE and FLEE actions, and made the game
summarise the field's training scores once per tick. None of that may change a value or a random draw. This file
keeps the ORIGINAL formulations as reference functions and compares the live code against them on random inputs:
a million random ballots for the draw (the index and the generator's state after it), the interned actions against
freshly built ones, and `field_knowledge` with its per-tick summary against the per-tribute pass on random fields
with ties and dead tributes.
"""

# numpy for the generators and the reference draw.
import numpy as np

# The code under test.
from hunger_games.actions import DIRECTIONS, FLEE_ACTIONS, MOVE_ACTIONS, STEPS, Action, ActionType
from hunger_games.brain.voting import Ballot
from hunger_games.config import SimulationConfig
from hunger_games.game import Game

# How many random ballots the draw is checked on.
BALLOTS = 1_000_000
# How many of them also go through `Ballot.winner` itself (slower: it builds a ballot per draw).
BALLOTS_THROUGH_WINNER = 50_000


def reference_winner(totals: list[float], rng: np.random.Generator, chaos: float) -> int:
    """The 0.12.1 `Ballot.winner` chaos path, kept as the reference: the index numpy's `choice` draws."""
    # The totals as an array.
    counts = np.array(totals, dtype=float)
    # The favourite by numpy's argmax.
    best = int(np.argmax(counts))
    # Proportional chances.
    proportional = counts / counts.sum()
    # The one-hot on the favourite.
    certain = np.zeros_like(proportional)
    certain[best] = 1.0
    # The blend.
    probabilities = (1.0 - chaos) * certain + chaos * proportional
    # numpy's own weighted draw.
    return int(rng.choice(len(totals), p=probabilities))


def live_winner(totals: list[float], rng: np.random.Generator, chaos: float) -> int:
    """The live chaos path of `Ballot.winner`, on a list of totals, returning the drawn index."""
    # A ballot whose candidates are distinguishable actions: one ATTACK per target id.
    ballot = Ballot()
    for target, votes in enumerate(totals):
        ballot.cast(Action.attack(target), votes)
    # The winner's target id is the drawn index.
    return ballot.winner(rng, chaos).target_id


def reference_field_knowledge(game: Game, player, alive) -> tuple[bool, float, float, float]:
    """The 0.12.1 `Game.field_knowledge`, kept as the reference."""
    # Cannon and sky off: unknown.
    if not game.config.cannon_and_sky:
        return False, 0.0, 0.0, 0.5
    # The others' scores.
    others = [p.training_score for p in alive if p is not player]
    # Alone.
    if not others:
        return True, 0.0, 0.0, 1.0
    # Mean, max, rank.
    mean_score = sum(others) / len(others) / 12.0
    strongest = max(others) / 12.0
    rank = sum(1 for score in others if score < player.training_score) / len(others)
    return True, mean_score, strongest, rank


def random_ballot(rng: np.random.Generator) -> tuple[list[float], float]:
    """Random vote totals (1 to 16 candidates, positive, with ties about a third of the time) and a chaos in (0, 1]."""
    # Between one and sixteen candidates.
    size = int(rng.integers(1, 17))
    # Vote-like totals: positive floats; every third ballot rounds them so ties happen.
    totals = rng.uniform(0.01, 60.0, size)
    if rng.random() < 0.34:
        totals = np.maximum(1.0, np.round(totals))
    # Chaos in (0, 1]: one minus a draw in [0, 1).
    return totals.tolist(), 1.0 - rng.random()


def test_draw_index_and_generator_state_match_numpy_choice_over_a_million_ballots():
    """The inlined cumsum-and-searchsorted draw returns numpy's index and leaves the generator in numpy's state."""
    # The ballots come from their own generator, so the two generators under test see only the draws.
    ballots = np.random.default_rng(2026)
    # Two generators started from the same seed and advanced in lockstep, one per formulation.
    reference_rng = np.random.default_rng(1226)
    live_rng = np.random.default_rng(1226)
    # Count mismatches instead of asserting inside the loop, so one failure reports them all.
    index_mismatches = 0
    state_mismatches = 0
    for _ in range(BALLOTS):
        totals, chaos = random_ballot(ballots)
        # The same draw through both forms.
        expected = reference_winner(totals, reference_rng, chaos)
        probabilities = _live_probabilities(totals, chaos)
        cdf = probabilities.cumsum()
        cdf /= cdf[-1]
        got = int(cdf.searchsorted(live_rng.random(), side="right"))
        index_mismatches += expected != got
        state_mismatches += reference_rng.bit_generator.state != live_rng.bit_generator.state
    assert index_mismatches == 0 and state_mismatches == 0, (
        f"{index_mismatches} index and {state_mismatches} generator-state mismatches over {BALLOTS} ballots"
    )


def _live_probabilities(totals: list[float], chaos: float) -> np.ndarray:
    """The probability vector exactly as `Ballot.winner` builds it (the same operations in the same order)."""
    # The totals as an array.
    counts = np.array(totals, dtype=float)
    # The favourite, the first of equal totals.
    best = max(range(len(totals)), key=totals.__getitem__)
    # Proportional, one-hot, blend.
    proportional = counts / counts.sum()
    certain = np.zeros_like(proportional)
    certain[best] = 1.0
    return (1.0 - chaos) * certain + chaos * proportional


def test_ballot_winner_itself_matches_the_reference_draw():
    """`Ballot.winner` end to end (tuple keys, Python argmax, inlined draw, rebuilt action) agrees with the reference."""
    # Ballots and the two lockstep generators.
    ballots = np.random.default_rng(7)
    reference_rng = np.random.default_rng(77)
    live_rng = np.random.default_rng(77)
    for _ in range(BALLOTS_THROUGH_WINNER):
        totals, chaos = random_ballot(ballots)
        assert live_winner(totals, live_rng, chaos) == reference_winner(totals, reference_rng, chaos)
        assert live_rng.bit_generator.state == reference_rng.bit_generator.state
    # Chaos zero takes the favourite: the first of equal totals, as `np.argmax` picks.
    assert live_winner([3.0, 7.0, 7.0, 1.0], live_rng, 0.0) == 1
    # An empty ballot rests.
    assert Ballot().winner(live_rng, 0.5) == Action(ActionType.REST)


def test_ballot_keeps_insertion_order_and_sums_votes_per_action():
    """Casting for the same action twice sums into one candidate, and candidates stay in first-cast order."""
    ballot = Ballot()
    ballot.cast(Action.move(1, 0), 2.0)
    ballot.cast(Action(ActionType.REST), 0.5)
    ballot.cast(Action.move(1, 0), 3.0)
    ballot.cast(Action.attack(4), 0.0)
    # Two candidates in first-cast order, the move's votes summed, the zero vote ignored.
    assert list(ballot.votes.items()) == [((ActionType.MOVE, 1, 0, None), 5.0), ((ActionType.REST, 0, 0, None), 0.5)]


def test_interned_actions_equal_and_hash_like_fresh_ones():
    """The tabled MOVE and FLEE actions are equal to, and hash like, freshly constructed dataclasses."""
    # Every step in the table, both kinds.
    for dx, dy in STEPS:
        for kind, table, make in (
            (ActionType.MOVE, MOVE_ACTIONS, Action.move),
            (ActionType.FLEE, FLEE_ACTIONS, Action.flee),
        ):
            fresh = Action(kind, dx=dx, dy=dy)
            # The shortcut hands out the table's instance, equal and hash-equal to a fresh one.
            assert make(dx, dy) is table[(dx, dy)]
            assert make(dx, dy) == fresh and hash(make(dx, dy)) == hash(fresh)
            # A dictionary keyed by one finds the other.
            assert {fresh: 1}[make(dx, dy)] == 1
    # The eight compass directions are all in the table.
    assert all((dx, dy) in MOVE_ACTIONS for dx, dy in DIRECTIONS)
    # A step outside the table still builds an ordinary action.
    assert Action.move(5, 0) == Action(ActionType.MOVE, dx=5, dy=0)
    # A MOVE and a FLEE with the same step stay distinct.
    assert Action.move(1, 1) != Action.flee(1, 1)


def test_field_knowledge_summary_matches_the_per_tribute_pass():
    """The once-per-tick summary gives every living tribute the reference's exact values, ties and deaths included."""
    rng = np.random.default_rng(3)
    # One full field of 24 tributes, re-scored and re-killed at random each round (an arena is costly to build).
    game = Game(SimulationConfig(seed=16))
    for _ in range(500):
        # Scores in 1..12, so ties are frequent; a death rate of none, some or nearly all.
        death_rate = rng.choice([0.0, 0.3, 0.9])
        for player in game.players:
            player.training_score = int(rng.integers(1, 13))
            player.alive = bool(rng.random() >= death_rate)
        # At least one tribute lives.
        game.players[0].alive = True
        alive = game.alive_players
        summary = game.field_summary(alive)
        assert summary is not None
        # Every living tribute, through the summary and through the old pass, bit for bit.
        for player in alive:
            assert game.field_knowledge(player, alive, summary) == reference_field_knowledge(game, player, alive)
        # A dead tribute asking without a summary reads the field directly, as before.
        for player in game.players:
            if not player.alive:
                assert game.field_knowledge(player, alive) == reference_field_knowledge(game, player, alive)
    # Cannon and sky off: the unknown-field answer either way.
    game = Game(SimulationConfig(seed=1, num_players=4, cannon_and_sky=False))
    alive = game.alive_players
    assert game.field_knowledge(alive[0], alive, game.field_summary(alive)) == (False, 0.0, 0.0, 0.5)


def test_field_summary_refuses_a_float_score_so_the_direct_form_is_used():
    """A non-integer score (a hand-edited scenario) disables the summary; `field_knowledge` then reads the field."""
    game = Game(SimulationConfig(seed=1, num_players=4))
    # One float score in the field.
    game.players[0].training_score = 7.5
    alive = game.alive_players
    assert game.field_summary(alive) is None
    # Without a summary every tribute gets the reference answer.
    for player in alive:
        assert game.field_knowledge(player, alive, None) == reference_field_knowledge(game, player, alive)
