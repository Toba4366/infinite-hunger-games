# Experiment 6G stage 1: the frozen plan

Frozen 2026-12-28 by the lead under the owner's standing launch authority (decisions of 2026-12-26 to 2026-12-28 in
`docs/research/program/RESEARCH_DECISIONS.md`). The design is `designs/EXP6G_MECHANISM_DESIGN.md`. Nothing in the files
below may change once stage 1 launches. A change after launch is a deviation: it is logged with its reason, and it needs
an independent review before anything else runs.

## Hashes (SHA-256)

Tracked files, as committed with this plan:

| File | SHA-256 |
| --- | --- |
| `experiments/manifests/exp6g_stage1.yaml` | `025e75860683c2d217ff23c8de3a741b236c2b7fddef7598ed922458d0a423b4` |
| `docs/research/program/designs/EXP6G_MECHANISM_DESIGN.md` | `9ee01464793688e56ed878686c83022efca3e5bac674847c5be0da3b29d7818c` |
| `docs/research/program/analyses/scripts/exp6g/analysis.py` | `519b4a4328a7d77ea2d32f71e9ad27a4917455f81af3128ae0b41983a06346f3` |
| `tests/test_exp6g_analysis.py` | `af87b950e0b87ebe8c10aeba0cb37483b083e84b24d6a991290ae7a6100dce05` |
| `experiments/orchestrate.py` | `7b92130bb4c6397c27ca70a43a7eabe74dbdeb0e0944b1231f7b9223ccf62129` |

Trainer code hash (`hunger_games.training.checkpoint.trainer_code_hash()`, over `hunger_games/**/*.py`, computed in a
plain process at the freeze): `73de271dd38391ef6784ba59ae51f55684335d28f51831b16fd7525ccfc34aed`. Each run records its
own value, which also covers the script that launched it.

Environment at the freeze: Python 3.11.4, NumPy 1.26.4, macOS 14.7.6 on arm64. The manifest pins eight numerical-library
threads (`--require-blas-threads 8`).

Git-ignored inputs and provenance records (under `results/` in the main checkout; kept, never committed):

| File | SHA-256 | Role |
| --- | --- | --- |
| `results/exp6f_stage2_analysis/runs.csv` | `231bb16663e50c110ca330a16e08f35af370b9e5412d37b46406df143a6b2709` | the 24 stored controls; `STORED_RUNS_SHA256` in the analysis script |
| `results/gate4/runs.jsonl` | `728f53d691627d051287ed391e824e7643bbd0159c308325919fd266a92d07ee` | gate 4 raw records |
| `results/gate4/analyse.py` | `7d61450d46405149bc7e1ec60070f4a11c901fe1cfbdf7b4ae38aa36900634c9` | gate 4 analysis |
| `results/gate4/analysis.txt` | `df8f7570302159de32c8bb64845569209171891c0d9a8a8755b9c17781be599a` | gate 4 output |
| `results/gate4/driver.py` | `a0983dd9e7bfe78597b49c9d77d4418785f917a2acfe868aa188cd4af325651a` | gate 4 driver |
| `results/timing_off/runs.jsonl` | `47966fe7b95c4cb72be1c95beb2322fe5a7e9bbaa4df52754033857ef842df59` | timing benchmark raw records |
| `results/timing_off/analyse.py` | `69574b0769d57ba5a451b80350bf48499721c8b3110d5af6cab792a085245752` | timing benchmark analysis |
| `results/timing_off/analysis.txt` | `c773cf889519bbc3bff5909b181ff55ea0ebb08f9e4f8d4eaeef468ad7302fbc` | timing benchmark output (repeat probe used) |
| `results/timing_off/analysis_originals.txt` | `e5ab87873a113973ac38c96d771ea475828eda1b8a38c1cb1f079ed747555e0a` | the same with the original probe |
| `results/timing_off/probe.py` | `2e76ab8d4392c3b47ff4b040044f545ab6ec0a8047fcfa1749508b15811eb947` | timing probe |
| `results/timing_off/driver.py` | `a26486039e74e4ec6b4c1966f2544cc9fd4232174e0a1493c8a8889ebe8a04f9` | timing driver |

## What is run

Twenty cells (design sections 4 and 8): the twelve reference reruns (h_ref64, h_ref128, h_ref128g at seeds 43, 40, 45,
41), then the eight U2g cells (seeds 39 to 46), each group in its seeded order. Every cell runs at diagnostic level
`mechanism`, with the 95,000,000-interaction scientific cap, a 10 h per-run safety stop (a ceiling, not a target) and the
once-from-scratch retry policy. Only a thermal suspension resumes from a checkpoint.

## Budget

`max_hours` 50, enforced at new-cell launch boundaries; `escalate_hours` 45, an alert that stops nothing (owner,
2026-12-28). Dry run 33.16 h of estimates, about 34.3 h with cooldowns. The conservative attempt time is 46.5 h. The most
attempt time the admission rule allows is 50 - 1.03 + 10 = 58.97 h, before cooldowns, thermal holds and the pause for the
reference gate, and assuming no orchestrator crash. The extra 5 h above 45 is contingency for completing the registered
design, not authorisation to expand it. No run is admitted contrary to this policy.

## Machine conditions

Cooldown 210 s after every cell. Thermal gate on; a critical state during a cell suspends it at a checkpoint. The
orchestrator holds `caffeinate -i -s -w <its pid>` for the whole queue and checks it against `pmset` every 10 minutes
(standing requirement, owner 2026-12-28). Sleep, cooldown and hold time are recorded apart from attempt time. Heavy work
beside a running cell (a full test suite, profiling, another training run) is avoided. When it happens it is logged by
hand in `results/exp6g_heavy_work.csv` (header `cell,start,end`, ISO times), which the analysis reads with
`--heavy-work`; its sensitivity tables leave those cells out. The file starts with the header only.

## Launch

From the main checkout, which holds the stored 6F run folders and must stay committed and clean for the whole
campaign (an uncommitted file marks a cell dirty and `--require-ledger` then refuses; parallel work happens in
worktrees): the procedure in the design's "Launch procedure"
paragraph (section 9). That is the twelve references with `--only h_ref64 h_ref128 h_ref128g`; then the determinism gate
on them; then, only if it prints `GATE PASS`, `--only h_u2g`. A gate failure is a stop rule (design section 8).

## Analysis

Run once, after all twenty cells are complete or classified, with the frozen script and this registered command,
from the main checkout:

```
python3 -I docs/research/program/analyses/scripts/exp6f_stage2/sleep_adjust_stage2.py --results results \
    --ledger results/exp6g_stage1.ledger.json --out results/exp6g_sleep.csv
python3 -I docs/research/program/analyses/scripts/exp6g/analysis.py --results results --stored-results results \
    --stored-runs results/exp6f_stage2_analysis/runs.csv --ref-seeds 43 40 45 41 \
    --corrections results/exp6g_sleep.csv --heavy-work results/exp6g_heavy_work.csv \
    --out results/exp6g_stage1_analysis --require-ledger
```

If the sleep table flags a cell and its power-log check passes, that cell is named after `--verified`; nothing else
in the command may change. Results are reported under the owner's decisions of 2026-12-28: O4 as potentially distorted by
measurement overhead, the five efficiency quantities kept apart, and no claim of equality or difference that the
intervals do not support.
