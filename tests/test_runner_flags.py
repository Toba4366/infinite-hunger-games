"""Tests for the comparison runner's setting flags: --set parsing and the per-side --cold-set / --warm-set."""

# Regular expressions, to read the launcher scripts.
import re

# Splitting a shell command line into words.
import shlex

# The experiments folder must be put on the import path by hand.
import sys

# Paths.
from pathlib import Path

# pytest.raises checks that the script stops with SystemExit on bad input.
import pytest

# A Variant names a method, its settings and (for warm starts) the variant it starts from.
from hunger_games.research.comparison import Variant

# `experiments/` is not a package, so import the runner script by folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

# The runner under test (nothing runs at import time; main() is behind a guard).
import run_comparison as runner  # noqa: E402


def test_parse_settings_reads_literals_and_strings():
    """Numbers and booleans parse as Python literals; anything else stays a string; commas separate values."""
    # Three specs: two floats from one flag, a boolean, and a plain string.
    pairs = runner.parse_settings(["learning_rate=1e-3,3e-3", "record_showcase=False", "name=abc"])
    # Each value keeps the order it was given and its parsed type.
    assert pairs == [("learning_rate", 0.001), ("learning_rate", 0.003), ("record_showcase", False), ("name", "abc")]
    # A spec without "=" is a usage error.
    with pytest.raises(SystemExit):
        runner.parse_settings(["nonsense"])


def test_side_settings_reach_only_their_side():
    """--cold-set changes cold variants, --warm-set changes warm ones, imitation is left alone."""
    # One imitation variant, two cold variants and one warm variant.
    variants = [
        Variant("imitation", "imitation"),
        Variant("reinforce_cold", "reinforce"),
        Variant("reinforce_warm", "reinforce", warm_from="imitation"),
        Variant("ppo_cold", "ppo"),
    ]
    # Cold: a batch size for every method and a learning rate for REINFORCE only; warm: an entropy bonus.
    runner.apply_side_settings(
        variants,
        cold_specs=["episodes_per_epoch=16", "reinforce.learning_rate=3e-3"],
        warm_specs=["entropy_bonus=0.02"],
    )
    # Look variants up by name.
    by_name = {v.name: v for v in variants}
    # Imitation is neither cold nor warm, so it never gets a settings object.
    assert by_name["imitation"].settings is None
    # Both cold variants get the batch size; only REINFORCE gets the prefixed learning rate.
    assert by_name["reinforce_cold"].settings.episodes_per_epoch == 16
    assert by_name["reinforce_cold"].settings.learning_rate == 0.003
    assert by_name["ppo_cold"].settings.episodes_per_epoch == 16
    assert by_name["ppo_cold"].settings.learning_rate == 0.001
    # The warm variant keeps the default batch size (24 games of one learner since 0.10.0) and gets its own bonus.
    assert by_name["reinforce_warm"].settings.episodes_per_epoch == 24
    assert by_name["reinforce_warm"].settings.entropy_bonus == 0.02


def test_check_known_rejects_unknown_fields_and_methods():
    """A setting no chosen method has, or a prefix naming a method not being run, stops the script."""
    # Both of these name real fields of methods that are being run.
    runner.check_known(["episodes_per_epoch=16", "reinforce.learning_rate=3e-3"], ["reinforce", "ppo"])
    # No method has a field called nonsense.
    with pytest.raises(SystemExit):
        runner.check_known(["nonsense=1"], ["reinforce", "ppo"])
    # REINFORCE is not among the methods being run.
    with pytest.raises(SystemExit):
        runner.check_known(["reinforce.learning_rate=3e-3"], ["ppo"])


def test_config_overrides_parse_paths_and_literals():
    """--config values are single literals on real dotted paths; unknown paths stop the script."""
    # A shaping weight and a tuple-valued layer shape, both real settings.
    from hunger_games.config import SimulationConfig

    base = SimulationConfig()
    overrides = runner.parse_config_overrides(["reward.approach=0.5", "neural.hidden_layers=(16,)"], base)
    assert overrides == {"reward.approach": 0.5, "neural.hidden_layers": (16,)}
    # A path that does not exist on the config is an error.
    with pytest.raises(SystemExit):
        runner.parse_config_overrides(["reward.nonsense=1"], base)


def test_side_config_reaches_only_its_side():
    """--config reaches every variant, --cold-config only cold ones, --warm-config only warm ones."""
    # Imitation, one cold variant and one warm variant.
    variants = [
        Variant("imitation", "imitation"),
        Variant("ppo_cold", "ppo"),
        Variant("ppo_warm", "ppo", warm_from="imitation"),
    ]
    runner.apply_side_config(variants, {"max_days": 12}, {"reward.approach": 0.5}, {"reward.approach": 0.1})
    by_name = {v.name: v for v in variants}
    # Everyone gets the shared override; each side gets its own shaping weight; imitation gets no side value.
    assert by_name["imitation"].config_overrides == {"max_days": 12}
    assert by_name["ppo_cold"].config_overrides == {"max_days": 12, "reward.approach": 0.5}
    assert by_name["ppo_warm"].config_overrides == {"max_days": 12, "reward.approach": 0.1}


def _expand(text: str) -> str:
    """Join continuations and substitute the script's own NAME=... assignments.

    A $COMMON-style string then reads as the flags it carries; loop variables such as $lam stay as literal
    text, which is fine because only the setting's name is checked.
    """
    # A continuation is a backslash before the newline.
    text = text.replace("\\\n", " ")
    # Assignments: NAME="..." or NAME=${NAME:-default} or NAME=bare, one per line.
    names = {}
    # Every line that looks like an assignment.
    for line in text.splitlines():
        # NAME=... at the start of the line: the name and everything after the equals sign.
        match = re.match(r"^(\w+)=(.*)$", line.strip())
        # Not an assignment.
        if match is None:
            continue
        # The value, with quotes and the ${NAME:-default} wrapper removed.
        value = match.group(2).strip()
        # ${NAME:-default} means "the environment's NAME, else default": the default is what the script runs with.
        default = re.match(r"^\$\{\w+:-(.*)\}$", value)
        # Keep the default when there was a wrapper, else the value as written.
        value = default.group(1) if default else value
        # Store it without its surrounding quotes, so it splits into flags later.
        names[match.group(1)] = value.strip('"')
    # Substitute until nothing changes (a value may name another variable), with a cap of twenty rounds so a value
    # that names itself (a `NAME=$NAME ... command` line, which bash reads as an environment prefix but this reads
    # as an assignment) fails the test instead of growing the text forever.
    previous = None
    rounds = 0
    # Loop until stable.
    while previous != text:
        rounds += 1
        assert rounds <= 20, f"{sorted(names)}: a variable's value names itself; write such a line with env"
        # Remember this round's text, to see whether the substitutions below change anything.
        previous = text
        # Every known name, longest first so $PATIENCE is not eaten by $P.
        for name in sorted(names, key=len, reverse=True):
            text = re.sub(r"\$\{" + name + r"(?::-[^}]*)?\}|\$" + name + r"\b", lambda _m, n=name: names[n], text)
    # Done.
    return text


def _invocations(script: Path) -> list[list[str]]:
    """The word lists of every run_comparison.py call in a launcher script."""
    # The script with its variables written out.
    text = _expand(script.read_text())
    # Each call runs from the runner's name to the end of its line.
    return [shlex.split(m) for m in re.findall(r"experiments/run_comparison\.py(.*)$", text, re.M)]


@pytest.mark.parametrize(
    "script", sorted(Path(__file__).resolve().parent.parent.glob("experiments/*.sh")), ids=lambda p: p.name
)
def test_every_launcher_passes_the_runner_setting_checks(script: Path):
    """No launcher names a --set, --cold-set or --warm-set the runner would refuse for the methods of that run.

    Experiment 4's first launcher shared one settings string across blocks, and the runner refused the PPO-only
    and evolution-only runs in one second each because the string named a REINFORCE learning rate and two batch
    settings none of their methods has. This test replays the runner's check on every invocation of every script.
    """
    # Every call in the script (a script with no runner call has nothing to check).
    calls = _invocations(script)
    # Each call's methods and settings, checked the way main() checks them.
    for words in calls:
        # The methods of this run.
        methods = words[words.index("--methods") + 1].split(",") if "--methods" in words else []
        # A run without --methods uses the runner's default list; nothing to check against.
        if not methods:
            continue
        # The sweep settings, checked against every method; the per-side ones against the non-imitation methods.
        sets = [words[i + 1] for i, w in enumerate(words) if w == "--set"]
        sides = [words[i + 1] for i, w in enumerate(words) if w in ("--cold-set", "--warm-set")]
        # The runner raises SystemExit on a bad setting; a passing script raises nothing.
        runner.check_known(sets, methods)
        runner.check_known(sides, [m for m in methods if m != "imitation"])
