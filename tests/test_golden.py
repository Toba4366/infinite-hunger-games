"""Tests for the golden baseline (experiments/capture_golden.py): seeded games must replay bit for bit.

The ordinary run replays fifty games across the matrix, one PPO epoch on one and on two workers, a genetic run
against the voting brain, an imitation epoch and the checkpoint round trip, in about a minute. With HG_GOLDEN_FULL=1
the whole matrix and every trainer record are replayed, which is the release gate:
`HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q`. With HG_GOLDEN_NETWORK_TOLERANT=1 the network
section's clear floats are compared with a relative tolerance of 1e-9 (for a machine with a different BLAS); the
simulation section is always exact.
"""

# The baseline file.
import json

# The on-demand switches.
import os

# The experiments folder is not a package; import the script by path.
import sys
from pathlib import Path

# Skipping the full gate unless asked.
import pytest

# The flags container and the settings, for the all-flags-off replay.
from hunger_games.config import SimulationConfig
from hunger_games.extensions import ExtensionConfig

# The script under test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import capture_golden as golden

# The baseline captured from the untouched code.
BASELINE = Path(__file__).resolve().parent / "golden" / "baseline.json"


def _baseline() -> dict:
    """The baseline as a dictionary."""
    # Read it fresh in every test, so one test cannot hand another a mutated copy.
    return json.loads(BASELINE.read_text())


def _assert_same(baseline: dict, fresh: dict) -> None:
    """Every field equal, or a failure that names each differing field with its section, its game and both values."""
    # The script's own comparison, on the JSON round trip of the fresh capture (tuples read back as lists).
    findings = golden.compare(baseline, golden.round_trip(fresh))
    # One line per field: "simulation[config|learner|seed].field: expected ..., got ...", or "network.group[...]".
    simulation = sum(line.startswith("simulation[") for line in findings)
    assert not findings, (
        f"{len(findings)} golden fields differ ({simulation} in the simulation section, "
        f"{len(findings) - simulation} in the network section):\n" + "\n".join(findings)
    )


def _assert_same_but_workers(baseline: dict, group: str, reference: str, record: dict) -> None:
    """A record captured on several workers equals the baseline's one-worker `reference`, the worker count aside."""
    # The worker count is the one field allowed to differ.
    record = dict(golden.round_trip(record))
    record["workers"] = baseline["network"][group][reference]["workers"]
    _assert_same(
        {"network": {group: {reference: baseline["network"][group][reference]}}},
        {"network": {group: {reference: record}}},
    )


def _section_of(row: tuple[str, str, int]) -> str:
    """Where a matrix row is stored: the simulation section when nobody learns, else the network section's games."""
    # The learner name decides.
    return "simulation" if row[1] == "none" else "network"


def test_baseline_file_is_small_and_describes_its_matrix():
    """The file stays under 2 MB and its header lists the matrix, the subset and every stored trainer record."""
    # Size.
    assert BASELINE.stat().st_size < 2 * 1024 * 1024
    # Header and sections.
    data = _baseline()
    assert set(data) == {"header", "simulation", "network"}
    # The header says where the file came from.
    assert {"commit", "date", "python", "numpy", "platform"} <= set(data["header"])
    # Every matrix row has its game in its section, and the header's matrix and subset are the script's.
    rows = golden.matrix_rows()
    assert [tuple(row) for row in data["header"]["matrix"]] == rows
    assert [tuple(row) for row in data["header"]["smoke"]] == golden.smoke_rows()
    assert set(data["simulation"]) == {golden.row_key(*row) for row in rows if _section_of(row) == "simulation"}
    assert set(data["network"]["games"]) == {golden.row_key(*row) for row in rows if _section_of(row) == "network"}
    # The policies the learners played with are the ones the script builds now.
    assert data["header"]["xavier_genome"] == golden.digest(golden.xavier_policy())
    for name in golden.CHAMPIONS:
        assert data["header"]["champions"][name]["genome"] == golden.digest(golden.load_champion(name)[0])
    # Every trainer record the header lists is stored, and nothing else is.
    listed = {group: list(names) for group, names in golden.NETWORK_RECORDS.items()}
    assert data["header"]["network_records"] == listed
    stored = {group: sorted(records) for group, records in data["network"].items() if group != "games"}
    assert stored == {group: sorted(names) for group, names in listed.items()}
    # The smoke records are a subset of them.
    for group, names in golden.SMOKE_RECORDS.items():
        assert set(names) <= set(listed[group])


def test_checkpoint_record_shows_the_restored_champion_plays_the_live_games():
    """The stored checkpoint record says the champion read back from champion.json equals the live one and chose
    the same actions in the replayed game.
    """
    # No games are played: the record was checked when it was captured, and it is replayed by the subset test.
    record = _baseline()["network"]["checkpoint"]["ppo_one_epoch"]
    assert record["match"] is True
    assert record["champion_genome"] == record["restored_genome"]
    assert record["live_actions"] == record["restored_actions"]


def test_golden_subset_replays_bit_for_bit():
    """Fifty games across the matrix, PPO on one and on two workers, a genetic run, an imitation epoch and the
    checkpoint round trip equal the baseline.
    """
    # The stored baseline.
    baseline = _baseline()
    # The subset's games and trainer records, laid out as the file is.
    rows = golden.smoke_rows()
    assert 30 <= len(rows) <= 50
    fresh = golden.assemble(golden.capture_games(rows), golden.network_captures(full=False))
    # Only the subset's rows and records are compared (compare skips what one side lacks).
    _assert_same(baseline, fresh)
    # Two workers must play the same games as one.
    _assert_same_but_workers(baseline, "ppo", "workers_1", golden.capture_ppo(2))


def test_every_simulation_game_records_its_final_generator_state():
    """Each stored game keeps `rng_final`, and the new brain fields are in the matrix (simulator v2, RQ-056)."""
    # The stored file.
    data = _baseline()
    games = [*data["simulation"].values(), *data["network"]["games"].values()]
    assert games and all(len(game["rng_final"]) == 64 for game in games)
    # The brains and modes the first matrix never played as a whole field.
    configs = {row[0] for row in golden.matrix_rows()}
    assert {"random field", "neat field", "blocks survivor", "blocks brawler", "voting endgame"} <= configs
    # The plain REINFORCE trainer has a record.
    assert "epochs_1" in data["network"]["reinforce"]


def test_games_with_every_v2_flag_explicitly_off_replay_the_baseline(monkeypatch):
    """Mode two of the v2 exit gate: the same games with `extensions` written out, all off, equal the baseline,
    final generator state included.
    """
    # Wrap the row builder so every config carries an explicit all-off extension block.
    original = golden.row_config

    def with_flags_off(config_name, learner, seed):
        # The usual row config, copied with the block set explicitly.
        config = original(config_name, learner, seed)
        return SimulationConfig(**{**config.to_dict_raw(), "extensions": ExtensionConfig()})

    monkeypatch.setattr(golden, "row_config", with_flags_off)
    # The games nobody learns in, one seed of each config (the field alone), which is the simulation section.
    rows = [row for row in golden.smoke_rows() if row[1] == "none"]
    fresh = golden.assemble(golden.capture_games(rows), {})
    _assert_same({"simulation": _baseline()["simulation"]}, {"simulation": fresh["simulation"]})


@pytest.mark.skipif(os.environ.get("HG_GOLDEN_FULL") != "1", reason="the full matrix runs with HG_GOLDEN_FULL=1")
def test_golden_full_matrix_replays_bit_for_bit():
    """Every game of the matrix and every trainer record equal the baseline, and the multi-worker records equal
    their one-worker references game for game.
    """
    # The stored baseline.
    baseline = _baseline()
    # Everything the capture script writes, without the header.
    fresh = golden.assemble(golden.capture_games(golden.matrix_rows()), golden.network_captures(full=True))
    _assert_same(baseline, fresh)
    # Four and six PPO workers must equal one; the genetic trainer on two workers must equal one, in both modes.
    _assert_same_but_workers(baseline, "ppo", "workers_1", fresh["network"]["ppo"]["workers_4"])
    _assert_same_but_workers(baseline, "ppo", "workers_1", fresh["network"]["ppo"]["workers_6"])
    _assert_same_but_workers(baseline, "genetic", "voting_workers_1", fresh["network"]["genetic"]["voting_workers_2"])
    _assert_same_but_workers(baseline, "genetic", "self_workers_1", fresh["network"]["genetic"]["self_workers_2"])


def test_compare_names_the_section_the_field_the_game_and_both_values():
    """A differing field is reported with its section, the row key (config, learner, seed) or record name, the
    field path and both values.
    """
    # Two captures that differ in one learner action, one winner and one genome digest.
    before = {
        "simulation": {"beat 1|none|16": {"winner": 0}},
        "network": {
            "games": {"beat 1|xavier|16": {"trajectory": {"actions_head": [1, 2, 3]}}},
            "ppo": {"workers_1": {"policy_genome": "aa"}},
        },
    }
    after = {
        "simulation": {"beat 1|none|16": {"winner": 1}},
        "network": {
            "games": {"beat 1|xavier|16": {"trajectory": {"actions_head": [1, 9, 3]}}},
            "ppo": {"workers_1": {"policy_genome": "bb"}},
        },
    }
    findings = golden.compare(before, after, tolerant=False)
    assert findings == [
        "simulation[beat 1|none|16].winner: expected 0, got 1",
        "network.games[beat 1|xavier|16].trajectory.actions_head[1]: expected 2, got 9",
        "network.ppo[workers_1].policy_genome: expected 'aa', got 'bb'",
    ]
    # Equal captures report nothing.
    assert golden.compare(before, json.loads(json.dumps(before)), tolerant=False) == []


def test_tolerant_mode_accepts_network_float_jitter_and_rejects_everything_else(monkeypatch):
    """With the tolerance on, a network float moved by one part in 1e10 passes; a simulation change, a network hash
    change and a bigger float change still fail; the default (and the switch off) stays exact.
    """
    # A baseline with one clear float in each section.
    before = {
        "simulation": {"default|none|16": {"ticks": 400, "winner": 3}},
        "network": {"ppo": {"workers_1": {"metrics": {"policy_loss": 0.5}, "policy_genome": "aa"}}},
    }
    # A network float perturbed by 1e-10 relative.
    jitter = json.loads(json.dumps(before))
    jitter["network"]["ppo"]["workers_1"]["metrics"]["policy_loss"] = 0.5 * (1 + 1e-10)
    assert golden.compare(before, jitter, tolerant=True) == []
    assert len(golden.compare(before, jitter, tolerant=False)) == 1
    # The default reads the environment variable: off is strict, "1" is tolerant.
    monkeypatch.delenv("HG_GOLDEN_NETWORK_TOLERANT", raising=False)
    assert len(golden.compare(before, jitter)) == 1
    monkeypatch.setenv("HG_GOLDEN_NETWORK_TOLERANT", "1")
    assert golden.compare(before, jitter) == []
    # A simulation change is never tolerated.
    changed = json.loads(json.dumps(before))
    changed["simulation"]["default|none|16"]["winner"] = 4
    assert golden.compare(before, changed, tolerant=True) == ["simulation[default|none|16].winner: expected 3, got 4"]
    # Nor a network hash, nor a float outside the tolerance.
    changed = json.loads(json.dumps(before))
    changed["network"]["ppo"]["workers_1"]["policy_genome"] = "bb"
    changed["network"]["ppo"]["workers_1"]["metrics"]["policy_loss"] = 0.5 * (1 + 1e-8)
    assert len(golden.compare(before, changed, tolerant=True)) == 2
