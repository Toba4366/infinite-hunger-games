"""brain/neural.py - the neural-network brain.

The network (an `MLP` from brain/mlp.py) reads the perception vector and
produces one score per item on a fixed action menu. It starts untrained.
Two things can train it: the genetic algorithm (training/genetic.py), which
evolves the flat `genome()`, and the policy-gradient learner
(training/reinforce.py), which backpropagates rewards through the same
network. The layer widths, activation and initializer come from
`NeuralConfig` in config.py, which the dashboard edits.
"""

# numpy for the maths.
import numpy as np

# The menu of actions and the compass directions.
from hunger_games.actions import DIRECTIONS, SIMPLE_ACTIONS, Action, ActionType

# The base class.
from hunger_games.brain.base import Brain

# The maths engine.
from hunger_games.brain.mlp import MLP

# The neural settings.
from hunger_games.config import NeuralConfig

# The perception type and the size of its flattened vector.
from hunger_games.perception import VECTOR_SIZE, Perception

# The network chooses from this menu: 6 simple actions, attack, flee, 8 moves.
MENU_SIZE = len(SIMPLE_ACTIONS) + 2 + len(DIRECTIONS)
# What a hidden input reads as: the value the perception uses for "nothing there". Most inputs use 0, but the
# scaled distances (water 15, grass 18, nearby loot 27, threat 31) use 1.0 for "none in range", the alive
# fraction (41) starts at 1.0, and the rank (45) is 0.5 when unknown; masking to zero would teach a false sense.
MASK_NEUTRAL = np.zeros(VECTOR_SIZE)
MASK_NEUTRAL[[15, 18, 27, 31, 41]] = 1.0
MASK_NEUTRAL[45] = 0.5
# Menu index of every simple action, by kind (the legality mask needs drink, eat, heal and pick up).
KIND_INDEX = {action.kind: i for i, action in enumerate(SIMPLE_ACTIONS)}
# Index of the "attack nearest" menu item.
ATTACK_INDEX = len(SIMPLE_ACTIONS)
# Index of the "flee nearest" menu item.
FLEE_INDEX = ATTACK_INDEX + 1
# Index of the first "move in direction" menu item.
FIRST_MOVE_INDEX = FLEE_INDEX + 1
# Human-readable names of the menu items, in order (used by the dashboard and the research plots).
MENU_NAMES = (
    [action.kind.value for action in SIMPLE_ACTIONS]
    + ["attack", "flee"]
    + [f"move {name}" for name in ("up-left", "up", "up-right", "left", "right", "down-left", "down", "down-right")]
)


def legal_mask(vector: np.ndarray) -> np.ndarray:
    """Which menu items the world can carry out this tick, read from the raw (unmasked) perception vector.

    Drinking needs water underfoot (input 9), eating food in hand (7), healing a medkit (8), picking up loot on this
    square (22, whose "nothing" value is 0), and attacking or fleeing someone in sight (31, the scaled distance to
    the nearest tribute, whose "nobody" value is 1.0). Rest, hunt and the eight moves are always legal, so every
    state keeps at least one action. The lesson's mask is combined with this one by logical AND.
    """
    # Everything allowed to begin with.
    legal = np.ones(MENU_SIZE, dtype=bool)
    # The four simple actions with a precondition.
    legal[KIND_INDEX[ActionType.DRINK]] = bool(vector[9] > 0.0)
    legal[KIND_INDEX[ActionType.EAT]] = bool(vector[7] > 0.0)
    legal[KIND_INDEX[ActionType.HEAL]] = bool(vector[8] > 0.0)
    legal[KIND_INDEX[ActionType.PICK_UP]] = bool(vector[22] > 0.0)
    # Attack and flee need someone in sight.
    someone = bool(vector[31] < 1.0)
    legal[ATTACK_INDEX] = someone
    legal[FLEE_INDEX] = someone
    return legal


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """Turn raw scores into probabilities that sum to one."""
    # Divide by temperature; subtract the max for numerical safety.
    scaled = np.asarray(logits, dtype=float) / max(temperature, 1e-6)
    # Exponentiate relative to the maximum (per row if batched).
    weights = np.exp(scaled - scaled.max(axis=-1, keepdims=True))
    # Normalise.
    return weights / weights.sum(axis=-1, keepdims=True)


class NeuralBrain(Brain):
    """Perception vector -> hidden layers -> one score per action."""

    # Label for the results CSV.
    name = "neural"

    def __init__(
        self,
        chaos: float = 0.0,
        config: NeuralConfig | None = None,
        genome: np.ndarray | None = None,
        rng: np.random.Generator | None = None,
    ) -> None:
        """Build a network from the config (or load a genome)."""
        # Store the chaos dial.
        super().__init__(chaos)
        # Use the given settings or the defaults.
        self.config = config if config is not None else NeuralConfig()
        # Layer sizes: input, each hidden layer, then the output menu.
        self.layer_sizes = [VECTOR_SIZE, *self.config.hidden_layers, MENU_SIZE]
        # The network itself.
        self.network = MLP(
            self.layer_sizes,
            self.config.activation,
            self.config.initializer,
            self.config.init_scale,
            self.config.sparsity,
            rng,
        )
        # The last decision's probabilities, kept so the dashboard can show what the network "thought".
        self.last_probabilities: np.ndarray | None = None
        # The last chosen menu index (the reinforcement learner reads this).
        self.last_index: int = 0
        # Load a genome if one was supplied.
        if genome is not None:
            self.set_genome(genome)

    # ---------------------------------------------------------- genome API

    @property
    def parameter_count(self) -> int:
        """How many numbers the genome holds."""
        # Delegate.
        return self.network.parameter_count

    @property
    def weights(self) -> list[np.ndarray]:
        """The weight matrices (a view into the network)."""
        # Delegate.
        return self.network.weights

    @property
    def biases(self) -> list[np.ndarray]:
        """The bias vectors (a view into the network)."""
        # Delegate.
        return self.network.biases

    def genome(self) -> np.ndarray:
        """All weights and biases flattened into one vector."""
        # Delegate.
        return self.network.genome()

    def set_genome(self, genome: np.ndarray) -> None:
        """Load a flat vector of weights and biases."""
        # Delegate (raises a clear error on a size mismatch).
        self.network.set_genome(genome)

    # ---------------------------------------------------------- deciding

    def forward(self, inputs: np.ndarray) -> np.ndarray:
        """Run the network: return one raw score ("logit") per menu item."""
        # Delegate.
        return self.network.forward(inputs)

    def probabilities(self, logits: np.ndarray) -> np.ndarray:
        """The chance of each menu item given the chaos dial (a one-hot at chaos 0)."""
        # No chaos: the best item is certain.
        if self.chaos <= 0.0:
            # A one-hot vector.
            certain = np.zeros(MENU_SIZE)
            # On the best item.
            certain[int(np.argmax(logits))] = 1.0
            return certain
        # Otherwise a softmax with chaos as the temperature.
        return softmax(logits, self.chaos)

    def set_masks(self, input_keep: np.ndarray | None, action_allowed: np.ndarray | None, legal: bool = False) -> None:
        """Keep only the marked inputs (others are zeroed), allow only the marked menu items, and with `legal` only
        what the world can carry out this tick.
        """
        # Stored as arrays, or None for "everything".
        self.input_keep = None if input_keep is None else np.asarray(input_keep, dtype=float)
        self.action_allowed = None if action_allowed is None else np.asarray(action_allowed, dtype=bool)
        # The legality switch (the config's `legal_mask` also turns it on).
        self.legal = legal

    def see(self, perception: Perception) -> np.ndarray:
        """The perception vector as this brain sees it: hidden inputs take their "nothing there" value."""
        # The full vector.
        vector = perception.to_vector()
        # Hide what the lesson hides, with the neutral value each input uses for "none" (not always zero).
        return (
            vector if getattr(self, "input_keep", None) is None else np.where(self.input_keep > 0, vector, MASK_NEUTRAL)
        )

    def decide_index(self, perception: Perception, rng: np.random.Generator) -> int:
        """Pick a menu index (the reinforcement learner needs the index, not just the action)."""
        # The raw vector (legality reads the world), and the vector as this brain sees it (a lesson may hide some).
        raw = perception.to_vector()
        seen = raw if getattr(self, "input_keep", None) is None else np.where(self.input_keep > 0, raw, MASK_NEUTRAL)
        # Scores from the (possibly masked) inputs.
        logits = self.forward(seen)
        # What may be chosen: the lesson's mask, and with legality on, only what the world can carry out now.
        allowed = getattr(self, "action_allowed", None)
        if getattr(self, "legal", False) or getattr(self.config, "legal_mask", False):
            legal = legal_mask(raw)
            allowed = legal if allowed is None else (allowed & legal)
        # Remembered for the learners, which store the mask with every transition.
        self.last_allowed = allowed
        # Forbidden menu items get a score so low they are never chosen.
        if allowed is not None:
            logits = np.where(allowed, logits, -1e9)
        # Probabilities.
        probabilities = self.probabilities(logits)
        # Remember for the dashboard.
        self.last_probabilities = probabilities
        # Certain: take it; otherwise sample.
        index = int(np.argmax(probabilities)) if self.chaos <= 0.0 else int(rng.choice(MENU_SIZE, p=probabilities))
        # Remember it.
        self.last_index = index
        # Done.
        return index

    def decide(self, perception: Perception, rng: np.random.Generator) -> Action:
        """Run the network forward and turn the chosen output into an action."""
        # Choose an index.
        index = self.decide_index(perception, rng)
        # Convert it into a concrete action.
        return self.menu_to_action(index, perception)

    @staticmethod
    def menu_to_action(index: int, perception: Perception) -> Action:
        """Map a menu index to an `Action`, filling in targets from the perception."""
        # Simple actions map straight across.
        if index < len(SIMPLE_ACTIONS):
            return SIMPLE_ACTIONS[index]
        # The nearest other player, if any.
        threat = perception.nearest_threat
        # "Attack nearest": attack if in reach, close in if not, rest if alone.
        if index == ATTACK_INDEX:
            # Alone: nothing to attack.
            if threat is None:
                return Action(ActionType.REST)
            # Within reach: attack.
            if threat.distance <= perception.reach:
                return Action.attack(threat.player_id)
            # Otherwise step toward them.
            return Action.move(*threat.direction_toward())
        # "Flee nearest": step away if anyone is in sight, rest otherwise.
        if index == FLEE_INDEX:
            # Alone: nothing to flee from.
            if threat is None:
                return Action(ActionType.REST)
            # Step away.
            return Action.flee(*threat.direction_away())
        # Everything else is a move in one of the eight directions.
        dx, dy = DIRECTIONS[index - FIRST_MOVE_INDEX]
        # Build the move.
        return Action.move(dx, dy)

    @staticmethod
    def action_to_menu_index(action: Action) -> int:
        """The reverse of menu_to_action: which menu item an action corresponds to (for imitation labels)."""
        # Simple actions map straight across.
        for index, simple in enumerate(SIMPLE_ACTIONS):
            if action.kind is simple.kind:
                return index
        # Attack and flee.
        if action.kind is ActionType.ATTACK:
            return ATTACK_INDEX
        if action.kind is ActionType.FLEE:
            return FLEE_INDEX
        # A move: find its direction; a zero move is a rest.
        if (action.dx, action.dy) in DIRECTIONS:
            return FIRST_MOVE_INDEX + DIRECTIONS.index((action.dx, action.dy))
        # Anything else counts as resting.
        return 0

    def describe(self) -> str:
        """A one-line summary for the dashboard."""
        # Delegate.
        return self.network.describe()
