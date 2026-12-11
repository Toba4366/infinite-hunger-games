# P2, P8 and P3: build specification for the experiment-7 prerequisites

Written 2026-12-11 against main at f4d2d63 (0.12.1 plus the program's documents), under the owner's decision of
2026-12-11 item 7 ([../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)): P2 (per-game and per-copy outcome data),
P8 (held-out seed bank) and P3 (cross-tournament with provenance) are built now on an isolated branch toward
0.13.0. It turns the one-paragraph entries of [EXP7_DESIGN.md](EXP7_DESIGN.md) section 6 and
[PREREQUISITE_GRAPH.md](PREREQUISITE_GRAPH.md) section 2 into schemas, interfaces, tests, gates and an hour
estimate, and it answers item 11 (the overhead of P2 and P3). Every line number below was read from the named file
at f4d2d63. Evidence grade: design. Where this document chooses between options, the choice is marked **decision**
and the reason given; where it goes beyond what the owner or the two design documents asked for, it is marked
**proposal**. Nothing here changes a default in `config.py`, a frozen manifest or a running experiment.

Terminology follows [../FINDINGS.md](../FINDINGS.md): a *solo tournament* plays one copy of a champion among 23
voting brains; a *population tournament* plays six copies among 18; a *confirmation batch* is the 60 fresh games a
passed window owes; S1 is seeds 16, 19, 20, 21, 22 and S2 is seeds 23 to 30.

## 0. The three in one table

| Item | What it adds | Touches | Depends on | Unlocks |
| --- | --- | --- | --- | --- |
| P2 | `games.csv` and `copies.csv` beside every tournament and confirmation batch, with a JSON sidecar and SHA-256s in `complete.json` | a new module `hunger_games/research/outcomes.py`; three call sites in `comparison.py` and `reinforce.py`; four read-only keys added to the episode result | nothing | 7A to 7E, RQ-054's run-level reanalysis on the next tournament, P10, P23 |
| P8 | a versioned seed bank with categories, a leakage check, and `tournament_seed_base` on the runner and launcher | a new module `hunger_games/research/seeds.py`; one field on `ComparisonConfig`; one flag on the launcher; two scripts that hard-code 50000 | nothing | every confirmatory evaluation from 7D on |
| P3 | `experiments/cross_tournament.py` with a manifest, P2 tables per structure, a payoff matrix, rankings and a provenance manifest | a new script and a new module `hunger_games/research/ranking.py` | P2, P8; P1's heterogeneous-slots slice for panel and pairwise | 7D first pass (solo, team) now; 7D second pass and 7E's league field after the slice |

Build order: P8, then P2, then P3 (section 4.1). P8 is hours and P3's manifest names banks, so it goes first.

## 1. P2: per-game and per-copy outcome recording

### 1.1 Purpose

Every tournament and confirmation batch today is reduced to means before anything is written. `summarise_tournament`
(`comparison.py` lines 187 to 200) keeps six numbers per champion; `count_confirmations` (`common.py` lines 309
to 320) keeps one count per batch; the 75 game results that produced them are dropped when `_play_tournament`
returns (`comparison.py` line 736), and `docs/research/comparison.md`'s resume table says so ("they are not saved
per champion"). The charter's unit is the training run, and the run-level analyses the program owes (TD-036,
RQ-054) need the game and the copy underneath the run: which seeds a champion won, how the copies of one game
depended on one another (EXP7 2.1's rho), and the per-game descriptors domain H starts from. P2 writes those rows.
It is a recording change only: no number the runner computes today changes, and no game is played differently.

### 1.2 Where each value exists today

The owner asked for a game-level table and a copy-level table with identifier fields and outcome fields. The two
tables below map every column to the place its value exists at f4d2d63, or mark it **new**. A new column is read
from game state after `game.run()` returns, in the worker, and added to the dictionary `play_rl_episode` returns
(`reinforce.py` lines 460 to 483); reading state after the game ends cannot change the game, and the golden gate
of section 4.4 is the proof. The parent (the comparison process or the trainer) builds the rows from the returned
dictionaries it already receives from `run_jobs`.

**Identifier fields**, shared by both tables.

| Column | Type | Exists today | Notes |
| --- | --- | --- | --- |
| `schema_version` | int | **new** | 1 for this specification; bumped when a column's meaning changes, never when one is added |
| `run_id` | str | `self.run_dir.name` (`comparison.py` line 772, `make_run_dir`) | the results folder's name, e.g. `control_s22_20261207_233152` |
| `variant` | str | the key of `self.champions` and `self.tournament` (`comparison.py` line 741) | the champion's variant name |
| `champion_file` | str | derivable: `runs/<variant>_<stamp>/champion.json`, the folder `_finish_variant` wrote | relative to the run folder; `tournament_from_champions.py` finds it the same way (`variant_folders`, lines 99 to 109) |
| `commit`, `describe` | str | `code_version()` (`comparison.py` lines 222 to 240), already in `config.json` under `code` | repeated per row so a table joined across runs carries its source |
| `structure` | str | **new** | `solo`, `population` (the runner's two tournaments), `confirmation`, and P3's `team`, `panel`, `pairwise` |
| `tournament_id` | str | **new**, derived | `<structure>_<bank>_<learners>_<games>`, e.g. `solo_legacy50000_1_75`; one value per table file |
| `learners` | int | the `learners` argument of `_play_tournament` (line 729) | K, the copies per game |
| `num_players` | int | `config.num_players` (line 732) | 24 in every run folder (EXP7 2.1) |
| `seed_bank` | str | **new** (P8) | the bank's name and version, `legacy_tournament_50000@1` for every run to date |
| `game_index` | int | the loop index `i` (line 733) | 0 to games - 1 |
| `seed` | int | `50000 + i` (line 733); after P8 `tournament_seed_base + i` | the game's seed; the pairing key across champions (EXP7 2.2 item 3) |
| `greedy` | bool | the job tuple's sixth element, `True` in tournaments (line 733) | sampled play in training batches |

**Game-level table** `games.csv`, one row per game.

| Column | Type | Exists today | Notes |
| --- | --- | --- | --- |
| `learner_won` | int | `result["learner_won"]` (`reinforce.py` line 461) | any copy was the sole survivor |
| `learner_hunted` | int | `result["learner_hunted"]` (line 465) | any copy killed anyone, copies included |
| `learner_looted` | int | `result["learner_looted"]` (line 469) | any copy took stocked loot or used a medkit |
| `ticks` | int | **new**: `game.tick` after `game.run()` | game length; a draw is `ticks >= config.ticks_per_game` with no winner |
| `days` | int | **new**: `game.day_number` | |
| `alive_at_end` | int | **new**: `len(game.alive_players)` | 1 when there was a winner |
| `winner_slot` | int or empty | **new**: the single alive player's id, else empty | the winning tribute, learner or voter |
| `eliminations` | int | **new**: `len(game.eliminations)` | |
| `decisions` | int | derivable: the lengths of `result["indices"][pid]` summed over copies (line 471) | learner action steps this game: the per-game form of P5's transition counter, which costs nothing here |
| `attack_decisions`, `flee_decisions` | int | `result["telemetry"]["action_counts"]` at the attack and flee indices (`telemetry.py` `summary`, line 278) | one `BehaviorTelemetry` per episode (`reinforce.py` line 317), so these are per game already |
| `combat_hurt_attack`, `combat_hurt_flee`, `combat_healthy_attack`, `combat_healthy_flee` | int | `telemetry["combat_by_health"]`, rows 0 to 1 and 3 to 4 summed, columns 0 and 1 (`analyze_behaviour.py` lines 107 to 110 do the same sum) | the injury-response counts domain H reads |
| `proximity_sum_<b>`, `proximity_count_<b>` for alive bins b = 0 to 4 | float, int | `telemetry["proximity_sum"]`, `telemetry["proximity_count"]` | ten columns; nearest visible tribute by alive bin, the only distance the recorder has (`telemetry.py` line 86) |
| `entropy` | float | `telemetry["entropy"]` | the game's action entropy in nats |

The full telemetry summary (five 5 x 11 action tables, three heat maps of `HEATMAP_CELLS` squared cells, the
histograms) is not written per game by P2; that is P10's recorder and its versioned characterisation. P2 keeps
the scalar counts a per-game behaviour descriptor needs and an analyst would otherwise have to replay 30 games
for. **Proposal**: the list above is the P2 telemetry set; P23 adds the copy-aware columns.

**Copy-level table** `copies.csv`, one row per game and learner copy, the identifiers plus:

| Column | Type | Exists today | Notes |
| --- | --- | --- | --- |
| `slot` | int | the key of `result["outcomes"]` (line 450) | the roster index `learner_ids` gave the copy (`common.py` lines 1027 to 1032) |
| `copy_index` | int | derivable: the position of `slot` in the job's `learner_ids` | 0 to K - 1 |
| `won` | int | `outcomes[pid]["won"]` (line 453) | |
| `survival` | int | `outcomes[pid]["survival"]` (line 452) | ticks alive; `game.tick` for a survivor |
| `placement` | int | `result["telemetry"]["placements"]`, in `game.players` order over tracked ids (`telemetry.py` line 245) | 1 is the victor; survivors at the cutoff share the number of survivors. **Decision**: read it from `player.placement` after the game as a new key `outcomes[pid]["placement"]` instead, because `Game._finish` sets survivors' placements after the telemetry's hook fires and the explicit read removes the order coupling |
| `kills` | int | `outcomes[pid]["kills"]` (line 454) | every tribute the copy killed, copies included |
| `opponent_kills` | int | `outcomes[pid]["opponent_kills"]` (line 455; `opponent_kills` at lines 220 to 232) | voting opponents only |
| `copy_kills` | int | derivable: `kills - opponent_kills` | the fratricide count EXP7 1.2 asks for |
| `return` | float | `outcomes[pid]["return"]` (line 451) | the shaped training return, kept because the reward-against-competence tables (domain D) need it beside `won` |
| `loots` | int | `outcomes[pid]["loots"]` (line 457) | |
| `decisions` | int | derivable: `len(result["indices"][pid])` | the copy's action steps |
| `cause_of_death` | str or empty | **new**: `player.cause_of_death` (`player.py` line 124) | the weapon or cause string the elimination record carries (`records.py` line 47); empty for a survivor |
| `death_method` | str or empty | **new**: the `method` of the copy's `Elimination` record (`records.py` line 45) | `player_vs_player`, `gamemaker` or `natural_causes` |
| `killer_slot` | int or empty | **new**: `killer_id` of the same record | lets the join "killed by a copy" be made without P23 |
| `first_attack` | int | `telemetry["first_attack"]`, appended in `game.players` order over tracked ids (`telemetry.py` line 250) | decisions before the first attack, -1 for never. **Decision**: `on_game_end` clears `_attacked_at` at line 254 before the hook returns, and the hook runs inside the last tick (line 225), so an accessor over `_attacked_at` would read an empty dictionary once `game.run()` has returned. The accessor instead reads a per-game copy, `last_first_attack: dict[int, int]`, that `on_game_end` takes from `_attacked_at` immediately before the reset; `summary()` is unchanged, so no recorded output moves (review of 2026-12-11, finding 3) |

Four new keys in the episode result carry the game-level `ticks`, `days`, `alive_at_end`, `winner_slot`,
`eliminations` and the copy-level `placement`, `cause_of_death`, `death_method`, `killer_slot`: **decision**, a
single new key `result["game"]` holding the first five and three new entries per copy in `result["outcomes"]`.
The dictionary grows; nothing that reads it today reads by position or by key count (`_outcome_means`,
`summarise_tournament`, `count_confirmations`, `_update` and the golden capture read named keys).

### 1.3 Stable identifiers

A row is identified by (`run_id`, `variant`, `structure`, `seed_bank`, `learners`, `seed`) and, in `copies.csv`,
`slot`. Every part is deterministic for a given champion, so a rebuilt tournament (`tournament_from_champions.py`)
produces rows with the same keys and the same values, which is the check section 4.4 uses. `game_index` is kept as
a convenience and is not part of the key: a bank can be played in any order. There is no surrogate integer id;
**decision**, because a composite key survives concatenation across run folders without renumbering, and a
hash-of-key column would add 64 bytes a row for nothing a `groupby` cannot do.

### 1.4 Files, format and the sidecar

**Decision: CSV with a JSON sidecar, not Parquet.** The project declares numpy, matplotlib, pandas, pillow,
dearpygui, pyobjc, psutil and pyyaml (`pyproject.toml` lines 7 to 16). pandas 1.5.3 writes Parquet only through
pyarrow or fastparquet; pyarrow 23.0.0 happens to be installed in this environment and fastparquet is not, but
neither is a declared dependency, so Parquet is a new dependency and the owner's condition for it fails. At the
sizes measured in 1.5 Parquet is also not smaller: 15.5 KB against 13.3 KB of CSV for one 75-game solo table.
CSV is what `results.csv` and the `docs/results/*/cells_*.csv` tables already are, it is readable line by line,
and `atomic_to_csv` (`artifacts.py` line 67) already writes it whole-or-absent.

Layout in a run folder, **decision**:

```
<run>/
  outcomes/
    solo_games.csv            solo_copies.csv            (tournament_learners copies, 75 games)
    population_games.csv      population_copies.csv      (population_tournament_learners copies, when played)
    outcomes.json                                        (the sidecar, one per folder)
  runs/<variant>_<stamp>/
    confirmations_games.csv   confirmations_copies.csv   (every confirmation batch the variant played)
```

The sidecar `outcomes.json` holds: `schema_version`; the column list of each table with a type and a one-line
meaning (generated from one dictionary in `outcomes.py`, so the sidecar and the code cannot drift); the structure,
bank name and version, `learners`, `games`, `seed_base` of each table; the commit and `describe`; the row count,
byte size and SHA-256 of each CSV; and `written_at`. The confirmation tables' sidecar entries live in the variant
folder's own `outcomes.json`.

Integrity: `MethodComparison.write` lists its record files for `write_complete_marker` (`comparison.py` line
1032, `records = [...]`); the outcomes files join that list, so `complete.json` carries their size and
SHA-256 and `is_complete` (`artifacts.py` line 136) refuses a folder with a truncated one. The variant folder's
`complete.json` (written by `save_run`, `docs/training/runs.md`) lists the confirmation tables the same way. The
sidecar duplicates the hashes so a folder copied without its marker is still checkable; `outcomes.verify(folder)`
compares both.

### 1.5 Storage, measured

Measured from existing folders (read only) and from a synthetic frame with the columns of 1.2 filled with values
of realistic width (the session scratchpad, 2026-12-11; the figures are byte counts
of `DataFrame.to_csv`):

| Object | Rows | Bytes | Source |
| --- | --- | --- | --- |
| one copy row | 1 | about 177 | synthetic frame, 19 columns |
| one game row | 1 | about 142 | synthetic frame, 18 columns before the ten proximity columns; about 200 with them |
| solo tournament, 75 games, K = 1 | 75 + 75 | about 28 KB | both tables |
| population tournament, 75 games, K = 6 | 75 + 450 | about 95 KB | both tables |
| confirmation batches of one 64-game control run | about 6,420 games (COMPUTE_BUDGET.md line 41) at K = 1 | about 2.2 MB | both tables |
| one run folder's `summary.json` today | | 3,475,564 (`control_s22_20261207_233152`), 2,745,713 (`batch64_s21_20261107_122812`), 8,823,230 (`frontier_kill_k2_s19_20261012_041735`, three variants) | `ls -l`; `complete.json` of the first records the same size |
| one run folder's `learning.json` | 3,150 rows | 3,062,735 (`control_s22`, `runs/ppo_20261208_015507`) | about 970 bytes a learning row in `summary.json` |

So P2 adds about 0.12 MB a run for the two tournaments and about 2.2 MB for the confirmation batches of a run that
reaches the cap, against the 3.5 to 8.8 MB `summary.json` already in the folder and the 16 to 50 MB a run
COMPUTE_BUDGET.md plans (line 41): a quarter to a half again on the folder's largest file, under a tenth of the
planned folder. Validation games (18,900 a run, line 41) would add about 6 MB and are not written by default
(`record_validation_outcomes`, 1.6). For 7D (section 3.6): about 100 members x (150 solo + 150 team at K 6 + 150
panel) games is 45,000 game rows (about 9 MB) and 120,000 copy rows (about 21 MB); the pairwise subset, 465 pairs
x 75 games, adds about 7 MB and 12 MB. The whole of 7D's tables is under 50 MB. gzip would cut the copy tables by
about six (13.3 KB to 2.3 KB in the synthetic test) and is not worth the loss of `head` and `grep`; **decision**,
plain CSV, revisited if a table passes 100 MB.

### 1.6 The write path, and why the simulation cannot change

Interfaces, all new, in `hunger_games/research/outcomes.py`:

```python
GAME_COLUMNS: dict[str, tuple[str, str]]     # column -> (type, meaning); the sidecar is generated from it
COPY_COLUMNS: dict[str, tuple[str, str]]

@dataclass
class OutcomeContext:                        # the identifiers every row shares
    run_id: str; variant: str; champion_file: str; commit: str; describe: str
    structure: str; seed_bank: str; learners: int; num_players: int; greedy: bool

def tournament_rows(results: list[dict], seeds: list[int], learner_ids: list[int], context: OutcomeContext,
                    ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """games and copies frames from the episode results `run_jobs` returned, in job order."""

def write_outcomes(folder: Path, name: str, games: pd.DataFrame, copies: pd.DataFrame, context) -> list[str]:
    """Atomically write <name>_games.csv, <name>_copies.csv, update outcomes.json; return the file names written."""

def verify(folder: Path) -> list[str]:       # the files whose sha256 disagrees with the sidecar or the marker
def read_outcomes(folder: Path, name: str) -> tuple[pd.DataFrame, pd.DataFrame]
```

Call sites, three:

1. `_play_tournament` (`comparison.py` lines 729 to 736) returns the raw `results` list instead of the summary;
   `run_tournament` (lines 738 to 752) calls `summarise_tournament(results)` as before and, when
   `record_outcomes` is on, `tournament_rows` then `write_outcomes(run_dir / "outcomes", "solo" | "population", ...)`.
   The job tuples (line 733) are unchanged apart from P8's seed base. `summarise_tournament` is unchanged.
2. `ReinforceTrainer.play_confirmation` (`reinforce.py` lines 912 to 918) has the episode list `_collect`
   returned; when recording is on it appends `tournament_rows(...)` for the batch (structure `confirmation`,
   with the batch's first seed and the lesson name in two extra columns, `batch` and `lesson`) to an in-memory
   buffer; `save_run` writes the buffer as the variant folder's two confirmation tables. Buffering costs about 60
   rows a batch; a run that reaches the cap holds about 6,400 rows, under 2 MB in memory.
3. `tournament_from_champions.py` `play_tournament` (lines 112 to 120) gets the same hook, so a rebuilt folder
   has the same tables; `analyze_behaviour.py` does not write them (it is an analysis, not a record).

The flag: `ComparisonConfig.record_outcomes: bool = True` and `RLConfig.record_outcomes: bool = True`, with
`record_validation_outcomes: bool = False` on `RLConfig`. **Decision**, on by default: the flag is new, so no
documented default changes; recording after the fact does not touch any game; and the data is the reason for the
item. The isolated branch means 6B's pinned checkout never sees it (section 4.1). The planning gate's list of
decided defaults is untouched.

Why the simulation cannot change: every game is played inside `play_rl_episode` in a worker from a job tuple that
P2 does not alter; `run_jobs` returns the results in job order (`common.py` lines 1280 to 1346) and holds no state
across batches; P2 reads the returned dictionaries in the parent after the batch is complete. The four new result
keys are reads of finished game state. Nothing P2 does runs before or during a game, and nothing it writes is read
by a trainer or a game. The identity test of 1.7 and the golden gate of 4.4 are the proofs, not this paragraph.

### 1.7 Tests

`tests/test_outcomes.py` (page `docs/tests/test_outcomes.md`):

- **Identity on and off.** Two `MethodComparison` runs of the smallest PPO variant with a one-lesson curriculum
  that reaches a confirmation batch (the shape `tests/test_comparison.py` `test_comparison_trains_fights_and_reports`
  uses), same seed, `record_outcomes` on and off: `summary.json`, `results.csv`, every `learning.json` and every
  `champion.json` byte-identical between the two folders; the only difference in the folder listings is the
  `outcomes/` folder and the confirmation tables. This is the test the owner asked for.
- **Aggregates agree.** `summarise_tournament(results)` equals the means recomputed from the two frames
  `tournament_rows(results, ...)` returned, to the last float; `count_confirmations` equals the sum of
  `learner_won` over the batch's rows.
- **Keys are stable.** The frames from a tournament and from `tournament_from_champions.rebuild` of the same
  folder are equal row for row.
- **Integrity.** `complete.json` lists every outcomes file with the hash `sha256_of` computes; truncating one
  makes `is_complete` false and `outcomes.verify` name it; the sidecar's column list equals `GAME_COLUMNS` and
  `COPY_COLUMNS`.
- **New result keys read finished state.** A seeded game played through `play_rl_episode` has
  `result["game"]["ticks"] == max survival` of any copy that survived, `winner_slot` equal to the slot of the copy
  with `won` 1 when there is one, and `cause_of_death` empty for every survivor.

## 2. P8: the seed bank

### 2.1 Purpose

The charter keeps training, validation, selection and confirmatory test environments apart and says the test
panel is not tuned against. Today the separation is a set of conventions spread over four files and one number:
the trainer's run seed drives the training games, `validation_seed` 90000 drives validation, retention and
confirmation, and the tournament is 50000 + i, hard-coded in `comparison.py` line 733, `tournament_from_champions.py`
line 46 and `analyze_behaviour.py` line 67. Every champion the program has published was evaluated on, and every
setting was chosen on, seeds 50000 to 50074 (LITERATURE_REVIEW.md lines 967 to 968; EXP7 section 4), so that bank
is screening data and cannot serve as 7D's confirmatory test. P8 names the banks, their categories and their
status, records them in every folder that uses one, and refuses a bank that overlaps another category.

### 2.2 The seeds in use at f4d2d63, inventoried from the code

| Use | Seeds | Where the code says so |
| --- | --- | --- |
| Training games | drawn each epoch by the trainer's own generator, `self.rng.integers(2**31 - 1)`, seeded by the run seed | `reinforce.py` line 969 |
| Run seeds (the "training seeds" of the registry) | S1 = {16, 19, 20, 21, 22}; S2 = {23 to 30}; S3 = {31 to 38} reserve | EXP6_DESIGN.md, EXP7 2.2; `ComparisonConfig.seed` |
| Validation, fixed | 90000 + i, i < `validation_games` | `common.py` lines 1045 to 1047; `RLConfig.validation_seed` line 115 |
| Validation, rotating (the default since 0.11.0) | 90000 + 10,000,000 + iteration x games + i; at 3,150 iterations of six games the block ends at 10,108,899 | `common.py` lines 1048 to 1050 |
| Retention panel | 90000 + 1000 + i | `common.py` lines 1040 to 1041 (docstring); `retention.py` line 58 plays `seed + i` from the base passed in |
| Confirmation batches | 90000 + 100,000 + batch x K x 1000, so 191,000 upward at K = 1 and up to 2,190,000 at 200 batches of ten learners | `reinforce.py` lines 906 to 910; `common.py` lines 1041 to 1042 |
| Tournaments (solo and population) | 50000 to 50074 | `comparison.py` line 733; `tournament_from_champions.py` line 46; `analyze_behaviour.py` line 67 (30 games from 50000) |
| 7D's proposed fresh bank | 60000 to 60149 | EXP7_DESIGN.md section 4 |
| Golden matrix | the seeds `experiments/capture_golden.py` fixes | a test resource, not an evaluation bank |

One honest limitation falls out of the first row. The training games' seeds are drawn from the whole 31-bit
range, so a training game can land on a tournament or validation seed by chance. Over one 64-game run of 3,150
iterations the expected number of collisions with a 75-seed bank is 201,600 x 75 / 2^31, about 0.007; with the
150-seed bank about 0.014. The bank can record this and cannot prevent it retroactively. **Proposal**, not built
now: an option `exclude_bank_seeds_from_training` that redraws a training seed inside any registered bank; it
changes the training stream and so waits for a stage boundary and its own golden check (off by default).

### 2.3 Categories and the retroactive classification

Five categories, as the owner listed them: `training`, `validation` (the criterion's own data: validation,
retention and confirmation; never read as competence, the 0.11 separation), `screening_selection`,
`confirmatory_test`, `robustness_generalisation`. Each bank is a record:

```python
@dataclass(frozen=True)
class Bank:
    name: str              # e.g. "legacy_tournament_50000"
    category: str          # one of the five
    base: int | None       # a contiguous bank: base, base + 1, ...; None for a drawn bank
    count: int
    seeds: tuple[int, ...] # explicit when drawn; the range when contiguous
    version: int           # starts at 1; a bank is never edited, a new version is a new record
    drawn_on: str          # ISO date the record was made
    provenance: str        # "fixed base, comparison.py line 733 since 0.8" | "drawn: default_rng(<draw seed>) over [lo, hi)"
    status: str            # "fresh" | "in_use" | "used" | "retired"
    used_by: tuple[str, ...]  # experiment ids from EXPERIMENT_REGISTRY.yaml, kept current by the lead
    notes: str
```

The retroactive classification, which the first version of `seeds.py` ships with:

| Bank | Category | Seeds | Status | Notes |
| --- | --- | --- | --- | --- |
| `train_s1` | training | run seeds 16, 19, 20, 21, 22 | used | every screening stage of experiments 5, 5b and 6A, 6B |
| `train_s2` | training | run seeds 23 to 30 | in_use | experiment 6's confirmation set; becomes used when 6D runs |
| `train_s3` | training | run seeds 31 to 38 | fresh | the reserve EXP7 2.2 names |
| `validation_90000` | validation | 90000 + i fixed, and the rotating block 10,090,000 to 10,108,899 at the control's shape | in_use | derived from `RLConfig.validation_seed`; the bank record stores the formula and the shape it was evaluated at |
| `retention_91000` | validation | 91000 + i | in_use | |
| `confirmation_190000` | validation | 190,000 to 2,190,000 by the formula | in_use | |
| `legacy_tournament_50000` | screening_selection | 50000 to 50074 | used | every champion since experiment 1 was evaluated on it and every setting chosen on it; results on it stay reportable, labelled legacy (EXP7 section 4) |
| `confirmatory_T2_60000` | confirmatory_test | 60000 to 60149 | fresh | declared in EXP7_DESIGN.md section 4 on 2026-12-07, before any 7D game; **decision**: kept as declared rather than redrawn, because a reviewed pre-registration already names it and a redraw after the fact would be a change to a frozen design |
| `robustness_T3` | robustness_generalisation | 150 seeds drawn by `default_rng(20261211)` over [70000, 80000), recorded explicitly | fresh | **proposal**: for 7E's held-out fields and for the arena families of P17; drawn, not chosen, so that nobody can pick it |

A bank's `used_by` is edited only in a reviewed commit, together with the registry entry of the experiment that
used it; the record of what was evaluated on what lives in one place.

**Held-out arena characteristics and opponent populations** are named configurations in the same module, with the
same categories and statuses, because an evaluation is a bank crossed with a field:

```python
@dataclass(frozen=True)
class Field:
    name: str                      # "voters_default", "voters_teacher", "block_survivor", "block_brawler", "block_coward"
    overrides: dict                # the SimulationConfig keys: brain_name, voting_genes, block_program
    category: str                  # "training" for the field the champion trained in, else "robustness_generalisation"
    notes: str
```

The five fields above exist today as config values (`config.py` lines 163, 211, 215; `teacher_genes` in
`imitation.py` line 105); the arena families P17 adds (terrain seeds, layouts, presets) take the same shape later.
A field is in-distribution for a champion whose `config.json` trained against it and held out otherwise; P3's
`members.csv` records which (section 3.3).

### 2.4 Interface and the leakage check

`hunger_games/research/seeds.py` (page `docs/research/seeds.md`):

```python
BANKS: dict[str, Bank]; FIELDS: dict[str, Field]; BANK_VERSION: int
def bank(name: str) -> Bank
def seeds_of(name: str, games: int | None = None) -> list[int]      # the first `games` seeds of a bank
def classify(seed: int) -> list[str]                                 # every bank a seed belongs to
def check_disjoint(*names: str) -> None                              # raises SeedLeakage naming the overlap and the categories
def check_against_run(name: str, validation_seed: int, learners: int, games: int, iterations: int) -> None
                                                                      # the configured tournament bank against the run's own
                                                                      # validation, retention and confirmation ranges
def record(folder: Path, names: list[str]) -> Path                   # writes seed_bank.json: the records used, BANK_VERSION, commit
```

`SeedLeakage` is raised, not warned: a bank that intersects a bank of a different category, or a tournament bank
that intersects the run's validation, retention or confirmation ranges, stops the run before any game. Two banks
of the same category may overlap (the rotating validation block is a superset of the fixed one by design).

The runner: `ComparisonConfig.tournament_seed_base: int = 50000` and `tournament_bank: str | None = None`. When
`tournament_bank` is set its seeds are used and `tournament_seed_base` is ignored; when it is not, the base is
used and the rows record the bank `classify(base)` finds, or `unregistered_<base>`. The default reproduces today's
tournament exactly, so no run folder's numbers move. `_play_tournament` line 733 becomes
`seeds = self._tournament_seeds()` and `seeds[i]`. `MethodComparison.__init__` calls `check_against_run`.
`write` adds `seed_bank.json` to the record files. The launcher `experiments/run_comparison.py` gains
`--tournament-seed-base` and `--tournament-bank` beside `--games` (line 225). `tournament_from_champions.py` and
`analyze_behaviour.py` read `comparison["tournament_seed_base"]` from `config.json` with 50000 as the fallback for
folders written before P8, so a folder evaluated on T2 is rebuilt on T2. The orchestrator's `tournament_seed_base:`
manifest field is P9's and is not built here.

### 2.5 Tests

`tests/test_seed_bank.py` (page `docs/tests/test_seed_bank.md`): the shipped banks are pairwise disjoint across
categories; `check_against_run` passes for the default shape and raises for a base inside the rotating validation
block; `seeds_of("legacy_tournament_50000", 75)` is `[50000, ..., 50074]`; a comparison with the default config
builds the same job tuples as before (the seeds `50000 + i`); `seed_bank.json` is listed in `complete.json`;
`tournament_from_champions.rebuild` on a folder whose `config.json` names base 60000 plays seeds from 60000. The
existing `tests/test_validation_seeds.py` `test_rotated_seeds_never_meet_the_retention_or_confirmation_ranges`
(line 36) is the model and stays.

## 3. P3: the cross-tournament script

### 3.1 Purpose

7D ranks every saved champion against the fixed reference and against each other, with provenance good enough that
a reader two experiments later can tell which file, from which run, at which commit, produced each row. The
runner's tournament evaluates the champions of one run; nothing evaluates champions across runs with a recorded
manifest (RQ-050's evidence gap: "no cross-tournament run or script; tournament_from_champions.py writes a
different column set"). P3 is that script, and it writes P2's tables so every downstream join has one shape.

### 3.2 The manifest

`experiments/cross_tournament.py <manifest.yaml> --out docs/results/cross/<name>/ [--workers N] [--resume]`.
The manifest, YAML, with every field the owner listed:

```yaml
schema_version: 1
name: exp7d_pass1
champions:                                   # by path; everything else is resolved and recorded in members.csv
  - id: batch64_s21                          # a stable short id, unique in the manifest
    path: results/batch64_s21_20261107_122812/runs/ppo_20261107_122812/champion.json
    experiment: EXP-5b                       # from EXPERIMENT_REGISTRY.yaml
    run: batch64_s21_20261107_122812
    commit: <from the run's config.json "code" unless overridden>
    checkpoint: final                        # "final" today; an iteration number once P6 exists
    role: evaluated                          # evaluated | panel | reserve | reference
    training_field: voters_default           # a Field name from seeds.py, for the in/out-of-distribution label
  - id: voting_default
    kind: voting                             # a reference without a file: voting | voting_teacher | blocks:<preset>
    role: reference
structures:
  - kind: solo                               # one copy among num_players - 1 voters
    games: 150
  - kind: team                               # K copies, field held at num_players (EXP7 2.1)
    learners: 6
    games: 150
  - kind: panel                              # one copy of the evaluated member plus the panel, same slots every seed
    panel: [imitation_s16, batch64_s21, frontier_noinjury_s19, coward_field, brawler_blocks]
    reserves: [reserve_a, reserve_b]
    seat_permutation_seed: 7                 # the permutation of panel members over the reserved slots, drawn once
    games: 150
    requires: heterogeneous_slots            # refused by the script until P1's slice exists
  - kind: pairwise                           # A and B, one copy each, plus voters
    members: top30_plus_references           # a declared rule or an explicit list
    games: 75
    requires: heterogeneous_slots
seed_bank: confirmatory_T2_60000             # every structure plays the first `games` seeds of this bank
field: voters_default                        # the opponent composition: a Field name from seeds.py
copies: {solo: 1, team: 6, panel: 1, pairwise: 1}   # exactly one copy of each evaluated policy in cross-play (EXP7 2.4)
workers: 6
outputs: [games, copies, pairwise, ranking, provenance]
```

The script resolves every path, reads each champion's run `config.json` for its commit, seed, setting and
training field, hashes each `champion.json`, and refuses to start when a path is missing, an id repeats, the bank
is not `confirmatory_test` or `robustness_generalisation` (a `screening_selection` bank is allowed only with
`--legacy`, which labels every output row `legacy`), or a structure's `requires` is not met by the installed code.

### 3.3 Outputs

Written under `--out`, each atomically, with `complete.json` last:

- `members.csv`: one row per champion with the manifest fields, the resolved absolute path, the `champion.json`
  SHA-256, the run's commit and `describe`, run seed, method, setting, rule regime (the two regimes of FINDINGS.md),
  the training field, and `in_distribution` per field in the manifest.
- `<structure>_games.csv` and `<structure>_copies.csv`: P2's tables (section 1.2) with three more columns:
  `member_id`, `slots` (a JSON string mapping every non-voter slot to a member id, so the panel's seating and the
  pairwise opponent are in the row) and `field`.
- `pairwise.csv`: one row per ordered pair (A, B): games, A outlasted B, B outlasted A, ties (same death tick or
  both alive at the cutoff), the outlast rate with a Wilson interval, and the bootstrap-over-seeds interval.
- `ranking.csv`: one row per member: solo wins and rate with its interval; team captures and rate at K/24; mean
  finishing rank in the panel; Bradley-Terry strength with its interval; alpha-rank mass at each swept intensity
  (optional); rank under each method; and, where a setting has several seeds, the run-level mean and interval over
  its seeds.
- `nontransitivity.json`: the cyclic-triple count, the count expected under the transitive fit and its bootstrap
  interval, and the rank correlation between the solo ranking and the Bradley-Terry ranking.
- `provenance.json`: the manifest as resolved; the commit and `describe` of the running tree; `seed_bank.json`'s
  content; Python, numpy and pandas versions; the workers used; wall clock per structure; games played; and the
  SHA-256 of every file written. `complete.json` repeats the hashes through `write_complete_marker`.
- `README.md` stub: the manifest's name, the structures run, the counts, and the sentence "legacy bank" when
  `--legacy` was used.

`--resume` reads `complete.json` of a partial output folder and skips structures whose tables are whole; the
tournament itself is seeded, so a rerun gives the same rows (the property `docs/research/comparison.md`'s resume
table relies on).

### 3.4 Payoff-matrix methods

All in `hunger_games/research/ranking.py`, numpy only (scipy 1.16.2 is installed here but is not a declared
dependency, `pyproject.toml` lines 7 to 16; the exact binomial the project needs already lives in `common.py`
`binomial_tail`, lines 243 to 253):

1. **Win rates with intervals per pair and per member.** Wilson score intervals for a rate over n games, and a
   percentile bootstrap over seeds (resampling the 75 or 150 seeds with replacement, 2,000 draws, fixed draw seed
   recorded in `provenance.json`) for anything that is not a plain Bernoulli mean. Pooled-count rates are reported
   beside the run-level ones, labelled, never instead of them (EXP7 2.2).
2. **Bradley-Terry, not Elo.** The outlast matrix is fitted by the minorisation-maximisation iteration of Hunter
   (2004), a few lines of numpy, with strengths normalised to sum to one and intervals from the bootstrap over
   seeds. Elo is not offered: it is an online update whose result depends on the order games are fed and assumes a
   transitive two-player game (EXP7 2.4 says "never by Elo"); Bradley-Terry is the same logistic model fitted
   jointly. **Decision**: Bradley-Terry, with the sentence above in the docs page so nobody adds Elo later for
   convenience.
3. **Alpha-rank, optional** (`--alpha-rank`, off by default): the single-population Markov chain of Omidshafiei
   (2019) over the outlast matrix, the stationary distribution by power iteration, with the ranking-intensity
   parameter swept over a recorded grid and every sweep point written, as EXP7 section 8 requires. The
   implementation is a few dozen lines; the sweep is the cost.
4. **Non-transitivity.** The count of cyclic triples (A beats B, B beats C, C beats A at the majority of seeds)
   against its expectation under the fitted Bradley-Terry model, by simulating the matrix from the fit 2,000
   times; the empirical minus expected count with its interval is H-098's statistic.
5. **Solo against population.** For every member: the solo rate at the 1/24 line and the team-at-K capture rate at
   the K/24 line in one row, both as excess over chance with intervals, and the Spearman correlation between the
   two rankings over members with its bootstrap interval; the comparison RQ-059 asks for, on the same bank.

Each method has a test on a synthetic matrix with a known answer (section 4.3).

### 3.5 What today's runner cannot do, and what 7D's first pass can

The job tuple is `(config, scenario, spec, learner_ids, seed, greedy, record)` (`comparison.py` line 733;
`play_rl_episode`'s signature, `reinforce.py` lines 262 to 270). It carries one `LearnerSpec`; every slot in
`learner_ids` gets that policy and every other slot gets `create_brain(config.brain_name, ..., config.voting_genes,
config.block_program)` (lines 293 to 312). Two different policies cannot be in one game. P1's heterogeneous-slots
slice is defined in [OPPONENT_POOL_ARCHITECTURE.md](OPPONENT_POOL_ARCHITECTURE.md) section 2.2, and this
specification uses that definition rather than one of its own: an eighth, trailing tuple element
`opponents: dict[int, LearnerSpec] | None`, default `None`, mapping a roster slot to the frozen spec that fills it,
consulted by the factory before `create_brain`. A frozen member's play at chaos 0 (greedy) is a recorded field of
the member record in that design (`chaos`, its line 72) and reaches the factory as `build_learner(spec,
member_chaos, rng)` (its line 88), so no separate per-slot `greedy` element is needed. EXP7_DESIGN.md's P1 entry
(line 626) wrote the element as `opponents: list[LearnerSpec | str] | None`, and an earlier draft of this paragraph
called it `slot_specs`; the mapping form of OPPONENT_POOL_ARCHITECTURE.md 2.2 supersedes both, because the slot a
member sits in is part of the game (that section's second paragraph), and it is the one name to build. The slice is
a hard dependency of the panel and pairwise structures, and this specification adds one requirement to it so that
P3 can use it without a second change: the episode result must carry `death_ticks` and `placement` for every slot
named in `opponents`, not only for `learner_ids`, because the pairwise outcome is which of A and B outlasted the
other and the panel's mean finishing rank needs the panel's placements. Those are reads of finished state, like
P2's new keys. OPPONENT_POOL_ARCHITECTURE.md 2.2 does not yet carry this requirement (checked 2026-12-11: the file
has no `death_ticks` or `placement` entry); this review writes only to this file, so recording it there is a
hand-off to that document's next revision, listed in 4.6.

What runs without the slice: **solo** (one spec, K = 1, the field from `brain_name`, `voting_genes`,
`block_program`) and **team at K** (one spec, K copies), on any registered bank and any of the five fields of 2.3,
because the uniform fields are config values the tuple already carries. That is 7D's first pass (solo benchmark and
team of six at the 6/24 line on T2, every champion) and 7E's uniform fields, both with no training. The script
ships with `panel` and `pairwise` as declared structures that raise `NotImplementedError("requires the
heterogeneous-slots slice of P1")` until the slice lands, and the ranking methods 3.4 items 2 to 4 wait for the
pairwise table; items 1 and 5 run on the first pass.

### 3.6 Execution cost (owner item 11)

Unit cost: 10 games a second on six workers, the midpoint EXP7_DESIGN.md section 5 takes for tournament and
cross-play games (line 554: 5 to 15 games a second, "taken as 10"), between the release benchmark's 14.5 to 15.5
games a second (COMPUTE_BUDGET.md line 19) and the frontier's implied rate near 5. EXP7's own 7D row (line 560)
plans 4 h (2 to 8 h) for the same 79,875 games, which is about 5.5 games a second, not 10; the two figures in that
section disagree, and this specification keeps the 10 as the band's midpoint while planning the authorisation
against the 4 h row. Team games of six copies
play the same 24 tributes, so no surcharge is applied; the measured rate per structure is written to
`provenance.json` so the next estimate is a measurement.

| Pass | Games | At 10 a second | Band (5 to 15 a second) |
| --- | --- | --- | --- |
| First pass: about 100 members x (150 solo + 150 team) | 30,000 | 50 min | 33 min to 1.7 h |
| Second pass, panel: 100 x 150 | 15,000 | 25 min | 17 to 50 min |
| Second pass, pairwise: 465 pairs x 75 | 34,875 | 58 min | 39 min to 1.9 h |
| Both passes | 79,875 | 2.2 h | 1.5 to 4.4 h |

The owner's four machine-hours for 7D (decision item 8) cover both passes only above about 5.5 games a second
(79,875 games in 4 h), the rate EXP7's 7D row implies: at the planning midpoint of 10 both passes take 2.2 h, at the
band's low end of 5 they take 4.4 h and exceed the authorisation, while the first pass alone fits at any rate in the
band (1.7 h at 5 a second). The lane therefore runs the first pass, records its measured rate in `provenance.json`,
and re-estimates the second pass against the hours remaining before launching it; if the remaining hours do not
cover it, the second pass waits for the owner, not for a wider band.
The 100-member count is EXP7 3.4's; the run folders under `results/` hold 1,019 `champion.json` files at f4d2d63,
most from experiments 1 to 4 under the old rules, and the manifest, not the file system, decides who plays.

P2's collection overhead, estimated and to be measured by the lane with `experiments/profile_training.py` at the
64-game shape: building the row dictionaries for 120,000 copy rows took 0.17 s, the `DataFrame` 0.35 s and
`to_csv` 0.40 s in this environment (scratchpad timing, 2026-12-11), so a 75-game tournament's rows cost
milliseconds against the 7 to 15 s the games take, and a confirmation batch's 60 rows cost under a millisecond
against the batch's 4 to 6 s; the per-game `sha256` is of the finished file, once. The four new result keys add
about a hundred bytes to each pickled result crossing the pool. The expected overhead is below one part in a
thousand of training wall clock; the acceptance gate (4.4) is that the profiler's iteration time at 64 games does
not move outside its run-to-run noise with recording on.

## 4. The build plan

### 4.1 Branch, isolation and order

- A git worktree of branch `prereq-0.13` in a folder of its own, never checked out in the main working tree while
  6B runs: the orchestrator starts every cell as a new process that imports from the checkout, so a change on
  main's tree would enter 6B's later cells (charter: no software change enters a running experiment). Nothing
  merges to main before 6B's stage boundary, and merging is the owner's call under decision item 3's version rule.
- Order: Lane B (P8) first, Lane A (P2) second, Lane C (P3) third, each with its own reviewer who did not write it.
  Lane D (P1's slice) is designed in OPPONENT_POOL_ARCHITECTURE.md 2.2, with the one requirement this document's
  3.5 adds, and built only when the owner schedules it (decision item
  9 says P1's implementation waits for 6E; the slice is the smallest piece and the owner may choose to pull it
  forward for 7D's second pass; this specification does not assume it).

### 4.2 Lanes, files, pages

| Lane | New files | Changed files | Docs pages | Tests |
| --- | --- | --- | --- | --- |
| B: P8 | `hunger_games/research/seeds.py` | `research/comparison.py` (field, `_tournament_seeds`, the check, `seed_bank.json` in the records), `experiments/run_comparison.py` (two flags), `experiments/tournament_from_champions.py` and `experiments/analyze_behaviour.py` (read the base from `config.json`) | new `docs/research/seeds.md`; `docs/research/comparison.md`, `docs/experiments/run_comparison.md`, `docs/experiments/tournament_from_champions.md`, `docs/experiments/analyze_behaviour.md` updated; the README's defaults table gains the new field at 50000; `docs/README.md` table | `tests/test_seed_bank.py`, page `docs/tests/test_seed_bank.md` |
| A: P2 | `hunger_games/research/outcomes.py` | `training/reinforce.py` (the four result keys; the confirmation buffer; `record_outcomes` on `RLConfig`), `research/comparison.py` (`_play_tournament` returns results; `run_tournament` writes; the records list), `experiments/tournament_from_champions.py` (the same hook), `research/telemetry.py` (`on_game_end` keeps a per-game copy of `_attacked_at` as `last_first_attack` before the reset at line 254, and a per-tribute accessor reads it; `summary()` unchanged, section 1.2) | new `docs/research/outcomes.md`; `docs/training/reinforce.md`, `docs/research/comparison.md` (the resume table's "not saved per champion" row changes), `docs/research/telemetry.md`, `docs/research/artifacts.md` (the marker's new entries) | `tests/test_outcomes.py`, page `docs/tests/test_outcomes.md` |
| C: P3 | `experiments/cross_tournament.py`, `hunger_games/research/ranking.py`, `experiments/manifests/exp7d_pass1.yaml` (members listed, bank T2, solo and team) | `docs/README.md` table | new `docs/experiments/cross_tournament.md`, `docs/research/ranking.md` | `tests/test_cross_tournament.py`, `tests/test_ranking.py`, pages under `docs/tests/` |
| each | | `CHANGELOG.md` under Unreleased (Added), one line per lane naming the owner's decision | | |

### 4.3 Tests per lane

Lane B: section 2.5. Lane A: section 1.7. Lane C:

- `test_ranking.py`: Bradley-Terry recovers the strengths of a matrix generated from known strengths (to within the
  bootstrap interval); a perfectly transitive matrix has zero cyclic triples and its expected count's interval
  covers zero; a rock-paper-scissors matrix has one cyclic triple and a Bradley-Terry fit that ties the three;
  alpha-rank on the same two matrices gives a uniform stationary distribution for rock-paper-scissors and a
  point mass for the transitive chain at high intensity; the Wilson interval at n = 75 and 12 wins matches a
  hand-computed value.
- `test_cross_tournament.py`: a manifest of two tiny champions (the golden folder's `champion_batch64_s21.json`
  and `champion_legal_on_s19.json`, `tests/golden/`) on a three-seed bank at `solo` and `team` writes every
  output of 3.3 with `complete.json` listing their hashes; `members.csv` carries each file's SHA-256; a
  `screening_selection` bank is refused without `--legacy`; a `panel` structure is refused with the named error
  until the slice exists; `--resume` on the finished folder plays nothing and changes no hash; the `solo` rows
  for the batch64 champion on seeds 50000 to 50002 equal the rows `tournament_from_champions.rebuild` writes for the
  same champion and seeds.

### 4.4 Acceptance gates

1. **Goldens byte-identical.** `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q` passes on the branch
   with `record_outcomes` on and off (the simulation section is always exact; `tests/test_golden.py` docstring).
   P2 must not touch the simulation; this is the proof.
2. **The full suite** green, `ruff format --check . && ruff check .` clean, every new source file with its page
   and `docs/README.md` row, the changelog line.
3. **The identity test** of 1.7 and the stored-numbers check: the batch64 seed-21 champion's 75-game solo
   tournament replayed on the branch reproduces `summary.json`'s stored `tournament` entry of
   `results/batch64_s21_20261107_122812` (win rate 0.16, mean survival 279.893, games 75) exactly, with recording
   on and off. This replay is about 75 games on six workers and runs only when 6B is not using the machine's
   workers, or on another machine; it is a gate, not a test in the suite.
4. **Overhead.** `experiments/profile_training.py --quick` at the 64-game shape on the branch, recording on and
   off, within the profiler's run-to-run noise (the lane records both numbers in the changelog). Deferred until 6B
   finishes, as every benchmark is.
5. **Independent review per lane**, by an agent that did not write it, applied before the lane is called done, and
   the review's findings and verdict appended to this document's Review section.
6. **No default changed**: `git diff main -- hunger_games/config.py` is empty; `ComparisonConfig`'s new fields
   default to today's behaviour (50000, recording on, no bank name).

### 4.5 Engineering hours

Judgement, not measurement, in hours of one lane plus its reviewer; the graph's day figures are the basis (P2 one
to two days, P8 hours, P3 three to four days):

| Lane | Build | Tests and pages | Review and fixes | Total |
| --- | --- | --- | --- | --- |
| B: P8 | 3 to 4 | 2 to 3 | 1 to 2 | 6 to 9 |
| A: P2 | 6 to 9 | 4 to 6 | 2 to 3 | 12 to 18 |
| C: P3 first pass (solo, team, items 1 and 5 of 3.4, manifest, provenance, resume) | 12 to 16 | 6 to 9 | 3 to 4 | 21 to 29 |
| C: P3 second pass (panel, pairwise, Bradley-Terry, cycles, alpha-rank), once the slice exists | 6 to 9 | 4 to 5 | 2 to 3 | 12 to 17 |
| D: P1's heterogeneous-slots slice, with its golden check (not in this build) | 6 to 9 | 3 to 4 | 2 | 11 to 15 |
| **This build (B, A, C first pass)** | | | | **39 to 56** |

### 4.6 What this specification leaves open

- Whether the owner pulls P1's slice forward for 7D's second pass or holds it to decision item 9; the first pass
  does not need it.
- Whether validation outcomes are ever recorded by default; off here, with the 6 MB a run figure.
- The `exclude_bank_seeds_from_training` option of 2.2, which changes training and waits for a stage boundary.
- The alpha-rank intensity grid, set when the first pairwise matrix exists, and swept rather than chosen.
- Recording the `death_ticks` and `placement` requirement of 3.5 in OPPONENT_POOL_ARCHITECTURE.md 2.2, which this
  review could not edit; the slice has one definition, that document's, and the requirement belongs beside it.

## Review

**2026-12-11, independent design review before any lane starts** (the charter's standard for a design that precedes
confirmatory execution). Three findings, all graded medium by the reviewer, verified against the named files at
f4d2d63 by the editor who applied them. **Verdict: accepted with fixes.** None of the findings changes a schema, a
default or an hour estimate; the lanes may start once the owner has seen this section.

Fixes applied:

1. **Section 3.6, the 7D unit cost and the four-hour authorisation.** The 10 games a second midpoint is EXP7_DESIGN.md
   section 5's own figure (line 554, "taken as 10"), now cited by line; EXP7's 7D row (line 560) is cited as 4 h
   (2 to 8 h), which implies about 5.5 games a second for the same 79,875 games, and the disagreement between the two
   figures inside EXP7 is stated. The sentence claiming the four hours cover both passes "at the planning rate" is
   replaced by the rate at which they do (above about 5.5 a second), the hours at the midpoint (2.2 h) and the low
   end (4.4 h, over the authorisation), and the rule that the second pass is re-estimated from the first pass's
   measured rate and waits for the owner if the remaining hours do not cover it.
2. **Section 3.5, the slice's job-tuple element.** The element is now named and typed as OPPONENT_POOL_ARCHITECTURE.md
   2.2 defines it, `opponents: dict[int, LearnerSpec] | None`, with a cross-reference; the earlier `slot_specs` name
   and EXP7 P1's `list[LearnerSpec | str]` (line 626) are recorded as superseded forms of the same element. The
   separate per-slot `greedy` is dropped, because the member record's `chaos` field (that document's line 72) and the
   `build_learner(spec, member_chaos, rng)` call (line 88) already carry it. The `death_ticks` and `placement`
   requirement is kept and now keyed to `opponents`; because it is not yet in OPPONENT_POOL_ARCHITECTURE.md 2.2 and
   this review wrote only to this file, it is listed in 4.6 as a hand-off to that document. Section 4.1's pointer to
   where the slice is designed is corrected to match.
3. **Section 1.2, the `first_attack` accessor.** The proposed accessor over `_attacked_at` would have read an empty
   dictionary: `on_game_end` (`telemetry.py` line 228) runs inside the last tick's hook (line 225), appends
   `first_attack` at line 250 and clears `_attacked_at` at line 254, all before `game.run()` returns to
   `play_rl_episode`. **Decision**: the accessor reads a per-game copy, `last_first_attack`, that `on_game_end` takes
   immediately before the reset, so the explicit per-id read the specification preferred for `placement` is kept and
   `summary()` does not change. The Lane A change list in 4.2 names this.

Declined, with the reason:

- The part of finding 1 that asked for the 10 games a second midpoint to be attributed to this specification
  rather than to EXP7 section 5. On inspection EXP7_DESIGN.md line 554 reads "Tournament and cross-play games at 5 to
  15 games a second ... taken as 10", so the attribution was correct; what was wrong was the sentence about the
  four hours, which is fixed as above.
