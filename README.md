# Infinite Hunger Games

A Hunger Games simulator built from chapter 4 of the "Infinite Hunger Games"
video (https://youtu.be/dS3tgfNN1HM?t=1013), written in beginner-friendly,
object-oriented Python with a comment on every line of code, plus a
game makers' dashboard and a research toolkit for training brains and
proving what they learned.

- **Start here:** [docs/tutorial/README.md](docs/tutorial/README.md) is the illustrated walkthrough; the dashboard's first tab is the same tutorial with buttons that perform each step.
- **Dashboard guide:** [docs/ui/README.md](docs/ui/README.md) explains every tab and control.
- **Research guide:** [docs/research/README.md](docs/research/README.md) maps every question to the chart that answers it.
- **Full documentation:** [docs/README.md](docs/README.md) has one in-depth page per source file, including the tests and scripts.
- **Changelog:** [CHANGELOG.md](CHANGELOG.md) records what changed, why, and what was measured.
- **Source:** [hunger_games/](hunger_games/), [experiments/](experiments/), [tests/](tests/).
- **Results:** [output/](output/) holds a 200-game dataset, one PNG per chart, snapshots and a sample GIF.

## Contents

1. [Install and check](#install-and-check)
2. [The dashboard](#the-dashboard)
3. [Command reference](#command-reference)
4. [Research scripts and run folders](#research-scripts-and-run-folders)
5. [Python API](#python-api)
6. [The chaos dial](#the-chaos-dial)
7. [Default settings and where they came from](#default-settings-and-where-they-came-from)
8. [How the video's ideas map to the code](#how-the-videos-ideas-map-to-the-code)
9. [Package map](#package-map)
10. [Brains, training and what tributes know](#brains-training-and-what-tributes-know)
11. [Reading the results](#reading-the-results)
12. [Keeping the project healthy](#keeping-the-project-healthy)

## Install and check

```bash
pip install -r requirements.txt      # numpy, matplotlib, pandas, pillow, dearpygui, psutil, pytest
python -m pytest tests               # 56 tests, about a minute
ruff format --check . && ruff check .   # the code is formatted and lint-clean (config in pyproject.toml)
```

Python 3.10 or newer is required.

## The dashboard

```bash
python -m hunger_games ui
```

A resizable three-panel window. Left: the control tabs. Centre: the arena
with a transport bar. Right: the inspector, the neural network visualiser and
live behaviour charts. Every control has a tooltip, and settings that change
the world regenerate the arena at once.

| Tab | What you can do |
| --- | --- |
| Setup | Arena shape, loot layout, size, seed, chaos, days, tributes, starting bars, senses, what tributes know (cannon and sky, endgame instinct), sponsors, the slow game maker circle, water podiums. Save and load configs. |
| Map | Paint water, sand, grass, rock or void with a brush shown as a ring on the arena. Stamps and presets: Perlin, flat field, flat round, the 75th games' island, a lake with an island. Save and load scenarios. |
| Loot | Click to place food, weapons or medkits with a quantity and quality. |
| Tributes | Podium presets (edge ring, around cornucopia, random, two sides) or drag tributes. Rename, change district, sex, scores, brain, grant a weapon, food, medkits or sponsor favour, set starting bars. |
| Brains | Default brain, and the neural network: the number of hidden layers, the nodes in each, activation, every initializer, with the 50 inputs and 16 outputs listed. |
| Blocks | A brain built from logic blocks, as the "7 devs simulate survival" video's bots: a node editor wiring the 50 perception inputs through compare, math and logic blocks to the 16 actions, three presets (survivor, coward, brawler), given to one tribute, to everyone or to every opponent, saved as JSON, with a live trace of the rules and the one that wins. |
| Play | Speed presets, back-to-back games, replays, GIF export. |
| Train | Four folding sections (method and feed, run, learning curves, statistics). One network trained against the voting brain, marked with a gold star on the arena. Five methods with one-line help: imitation, genetic, NEAT, REINFORCE, PPO. Warm starts, an opponent curriculum (1, 3, 7, 11, 23, promoted only by winning), and a dashboard modelled on the zombie video: latest-score bars, an event monitor, average score, entropy and game-length graphs, learning statistics with a rollout bar, CPU and memory, Start, Pause, Stop, Reset and Watch agent, plus a training feed that replays a real training game every iteration or lets the newest learner play live. |
| Research | Parameter sweeps over any setting, and one-PNG-per-chart exports of the behaviour of every game watched. |

The right panel's Network tab draws the selected neural tribute's network as
a node graph whose hidden activations change in real time as the game plays,
and plots how the champion genome changed over training.

## Command reference

`python -m hunger_games <command> [options]`. Every value flag's default is
read from `SimulationConfig`, so the command line and the code never drift.

| Command | What it does |
| --- | --- |
| `ui` | Open the dashboard. |
| `watch` | Animate one game in a matplotlib window. `--speed N`, `--save PATH` (GIF or MP4). |
| `simulate` | Play many games to CSV. `--games N` (100), `--workers N` (1), `--output DIR` (output). |
| `analyze` | Print the headline numbers, write `report.png` and one PNG per chart under `output/plots/`. `--output DIR`, `--show`. |

Shared options for `watch` and `simulate`:

| Option | Default | What it changes |
| --- | --- | --- |
| `--shape` | `open_field` | `open_field` (74th games) or `round` (75th games). |
| `--layout` | `ring` | `ring` (the video's redesign) or `cornucopia` (the original pile). |
| `--chaos X` | 0.5 | The randomness dial. |
| `--seed N` | random | Repeatable runs. |
| `--size N` | 120 | Arena width and height in cells. |
| `--players N` | 24 | Number of tributes. |
| `--brain NAME` | `voting` | `voting`, `random`, `neural` or `blocks` (the survivor block program; `SimulationConfig.block_program` picks another). |
| `--days N` | 24 | Strict cutoff; a draw if more than one tribute remains. |
| `--gamemaker` / `--no-gamemaker` | on | The slowly shrinking safe circle. |
| `--sponsors` / `--no-sponsors` | on | Parachute gifts. |

Headless: prefix commands with `MPLBACKEND=Agg`.

## Research scripts and run folders

```bash
python experiments/run_comparison.py --methods imitation,genetic,neat,reinforce,ppo --pairs --curriculum \
    --iterations 150 --until-win 0.5 --extend-iterations 1000 --extend-hours 2 \
    --games 75 --workers 6           # the full experiment: cold and warm, train until it wins, slow starters get more time
bash experiments/run_full.sh                                            # the same three runs (methods, sizes, initialisers) as one command
bash experiments/run_sensitivity.sh                                     # cold REINFORCE and PPO over learning rate, entropy bonus, batch size
bash experiments/run_lessons.sh                                         # every method on the lesson curriculum, trained until it graduates; cold variants on cold-tuned settings
python experiments/run_comparison.py --methods imitation,ppo --pairs --curriculum lessons --iterations 150 --extend-iterations 3000
python experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_fine --iterations 150 --extend-iterations 8000 \
    --lesson-patience 1000 --hunt-learners 2 --cold-set grow_on_promotion=8 --cold-set retention_games=5  # the finer lessons with a patience, two hunting copies, growth and retention
python experiments/analyze_comparison.py results/full_methods_<stamp>       # Wilson intervals, Fisher tests, trend slopes, smoothed charts
python experiments/render_champions.py results/full_methods_<stamp>         # one tournament-game GIF per champion
python experiments/tournament_from_champions.py results/<run> --workers 6  # results.csv and summary.json for a run that died before its tournament
python experiments/analyze_behaviour.py results/<run> --games 30 --workers 6  # how each champion behaves: attack share early and late, fight or flight when hurt, draws
bash experiments/run_rewards.sh                                            # experiment 3: far-sighted and shaped rewards, evolution with survival fitness
bash experiments/run_interface.sh                                          # the interface ablation: masked lessons against plain, gradient and evolution
bash experiments/run_growth.sh                                             # experiment 4: growth against size, NEAT growing interface and cascade, the discount sweep, then the reward sweeps
python experiments/pick_discount.py results                                # the discount the horizon sweep favoured (the launcher runs the reward sweeps on it)
python experiments/analyze_retention.py results/<run>                      # the retention matrix: how a champion still does on the lessons it passed, after every promotion
python experiments/analyze_promotions.py results/<run>                     # the promotion ledger: candidate windows, confirmations, expected lucky passes, skill at exit per lesson
python experiments/draw_blocks.py                                          # the three block-brain presets as diagrams (docs/results/block_presets/)
bash experiments/run_horizon.sh                                            # the discount sweep on its own (SEEDS, BUDGET, WORKERS variables)
bash experiments/run_ablations.sh                                          # one reward term at a time removed, at GAMMA; potential shaping in place of the heuristics
bash experiments/run_pareto.sh                                             # the survival tick crossed with the win bonus
bash experiments/run_schedules.sh                                          # survival decayed by the field, the endgame kill bonus, and the Gamemaker pressure factorial
bash experiments/run_baseline.sh                                           # the default reward cell once, the baseline the sweeps compare against
bash experiments/run_experiment5.sh                                        # experiment 5: the exp 3 rerun on the fixed lessons, batch size, the frontier cells, the legality mask, archetype opponents
bash experiments/run_experiment5b.sh                                       # experiment 5b: the beat-1 bar ablation, 64 games per update and the legality pair at four seeds, a fifth seed for two frontier cells, on the 0.11 rules
bash experiments/run_kill_sweep.sh                                         # kill reward 0 to 3 (the instrumental-violence test at 0)
bash experiments/run_damage_sweep.sh                                       # the injury penalty -0.5 to -3
bash experiments/run_placement_sweep.sh                                    # the placement bonus 0.5 to 2
python experiments/run_comparison.py --methods imitation,ppo --warm --curriculum --iterations 30
python experiments/run_comparison.py --methods ppo --sizes 16,64x32,128x64                # network sizes
python experiments/run_comparison.py --methods ppo --initializers xavier_uniform,he_uniform,zeros
python experiments/run_ga.py --brain neural --population 48 --generations 20 --workers 4
python experiments/run_rl.py --epochs 30 --episodes 4 --learners 6 --workers 4
python experiments/run_sweep.py --parameter chaos --values 0,0.25,0.5,0.75,1 --games 50 --workers 4
python experiments/profile_training.py --out results/profile         # the benchmark: seconds per PPO iteration by phase per cell of games x workers; --quick for a smoke run, --breakdown for a cProfile split
python experiments/benchmark_tick.py --tree-a ../main --tree-b . --out benchmark.json   # paired tick-cost benchmark of two checkouts for the simulator v2 2 percent gate (no --tree flags: A/A; waits 210 s first)
python experiments/capture_golden.py --check tests/golden/baseline.json --date YYYY-MM-DD  # replay the golden baseline and print every differing field; --out recaptures it
HG_GOLDEN_NETWORK_TOLERANT=1 python -m pytest tests/test_golden.py -q  # network-section floats within 1e-9; simulation stays exact
python experiments/orchestrate.py experiments/manifests/<name>.yaml --dry-run  # plan a manifest and its cost against the budget; drop --dry-run to run it, --status for progress
python experiments/check_runs.py --legacy results                     # classify every run folder under results/ as complete, incomplete or corrupt
python experiments/cleanup_workers.py                                 # terminate worker processes a dead launcher left behind, by recorded pid; never pkill by name
```

The comparison trains every variant until it meets the win criterion at the
final curriculum stage (or the iteration cap): its validation wins over five
iterations must be a count luck alone would reach less than one time in a
hundred (5 of 30 games for one learner among 23 opponents), and then 60
fresh games must pass the same test (8 of 60); every "beat N" lesson is
passed the same way (`significant_wins` in `training/common.py`), recording how many iterations and seconds that took, then
every champion plays the same 75 seeded games against voting opponents. A
game counts as won when a copy of the learner is the victor. `--pairs`
trains a cold and a warm-started variant of every method so the value of
imitation pretraining can be measured. `--extend-iterations` and
`--extend-hours` give any variant that misses the criterion a second, longer
budget after the quick ones have finished, so a slow cold start is measured
for how long it really needs rather than cut off, and its final network
still fights in the tournament. Its folder
holds `results.csv`, a LaTeX table, overlaid learning curves against
iterations and against wall-clock time, tournament charts, lines-of-code
and training-time charts, each variant's own run folder, and a generated
`report.md` that ranks the methods and states which is simplest and which
trained fastest. The [research guide](docs/research/README.md) explains how
to turn that into an answer.

Each writes `results/<name>_<timestamp>/` containing `config.json`,
`history.json` (or `results.csv` and `summary.json` for a sweep),
`champion.json`, and `plots/` with one PNG per chart plus a growing-curve
GIF. The dashboard's Train and Research tabs write the same folders.

## Versions and experiments

Release tags `vX.Y.Z` match the changelog headings; experiment tags `expN-<name>` mark the exact code an experiment ran on, so every results page can be regenerated from its tag. The table of tags is in [docs/results/README.md](docs/results/README.md).

## Claims and evidence

The claims above were tested on 2026-09-03 with `experiments/run_full.sh`, on 2026-09-03 to 07 with the lesson runs, on 2026-09-07 to 09 with `experiments/run_rewards.sh` (the third paper, [docs/results/rewards_farsighted/paper.md](docs/results/rewards_farsighted/paper.md)), from 2026-09-09 to 09-28 with `experiments/run_growth.sh` and its follow-up (experiment 4, the fourth paper, [docs/results/growth_fixed/paper.md](docs/results/growth_fixed/paper.md)), and from 2026-10-02 to 10-28 with `experiments/run_experiment5.sh` (experiment 5, the fifth paper, [docs/results/frontier/paper.md](docs/results/frontier/paper.md)): every
method, cold and warm, trained to the win criterion with the curriculum,
slow starters extended, then a 75-game tournament. The research paper, with
the statistics, the ladders each variant climbed, the charts and the
champions' games as GIFs, is
[docs/results/full_methods/paper.md](docs/results/full_methods/paper.md);
the run page with the raw tables is
[docs/results/full_methods/README.md](docs/results/full_methods/README.md).
In brief:

The rows from experiments 1 to 4 were measured under the earlier rules: six learner copies per game, point bars on a five-iteration window, no confirmation batch, and tournaments of six copies. The rows from experiment 5 on were measured under the 0.10 rules: one learner per game, promotions and the criterion tested against luck and confirmed on fresh games, and both the solo and the population tournament. Runs from 0.11.0 on add alpha spending across confirmation attempts and validation seeds that rotate every iteration, so their validation curves are not comparable point for point with earlier ones either. Counts across the groups are not comparable. 0.12.0 changed no outcome: `tests/golden/baseline.json`, 117 seeded games and three PPO runs captured on the 0.11.1 code, replays bit for bit on 0.12.0 (`tests/test_golden.py`), so runs from 0.12.0 on are comparable with the 0.11 runs game for game. 0.12.1 recaptured the file with every one of those entries byte-identical and widened it to 149 games and twelve trainer records (genetic, NEAT, imitation, PPO on six workers and over three epochs, a checkpoint round trip), split into a platform-exact simulation section and a network section. 0.12.3 only adds three recorded counts per iteration (`extra_game_ticks`, `extra_learner_decisions`, `extra_validation_game_ticks`: environment steps and learner interactions) and draws no random numbers, so it changes no outcome either; the golden file passes unchanged.

| Claim | Evidence |
| --- | --- |
| Imitation gives the instincts; policy-gradient fine-tuning is not shown to beat the teacher (marked unsupported 2026-12-11) | Warm REINFORCE met the criterion in 62 iterations (175 s) and won 13 of 75 against imitation's 12 (0.17 against 0.16, Fisher p 1.0; survival 216 against 174 ticks), one seed; in experiment 2 its 22 against 12 is p 0.078, and in experiment 5 no learner beat the imitation control at the run level (paired p 0.06 to 0.19 at four seeds), so "beats the teacher" is unsupported (statistical audit, F-002 and F-008). *Original:* Warm REINFORCE met the criterion in 62 iterations (175 s) and won the tournament (win rate 0.17, survival 216 ticks) against imitation's 0.16 and 174 ticks |
| Cold starts are slower by orders of magnitude | No cold variant met the criterion in 1,150 iterations; cold REINFORCE's entropy only fell from 2.69 to 2.41 (near uniform) |
| Warm beats cold for REINFORCE; for the GA the difference is not significant | REINFORCE 13 against 0 of 75 (0.17 against 0.00, Fisher p 0.0001); GA 2 against 0 (0.03 against 0.00, p 0.50, not significant), both GA teams below the 0.25 six-copy line; one seed (statistical audit, F-001 and F-007). *Original:* Warm beats cold for REINFORCE and the GA; 0.17 against 0.00 and 0.03 against 0.00 in the tournament |
| Warm PPO needs a gentler learning rate | Cold PPO beat warm PPO (0.07 against 0.03); warm PPO's entropy rose from 0.45 to 1.82, so its updates un-sharpened the imitation policy |
| Evolution is the slowest here | The GA and NEAT never left the first rung; the warm GA reached seven opponents at generation 34 and stalled for 900 more |
| Simplest to implement | Imitation, 525 lines; NEAT is the largest at 981 |
| Imitation needs width; PPO fine-tuning prefers a small network | 16 hidden nodes copied the teacher at 72 percent accuracy and never won as imitation, but warm PPO on it won 0.24 of tournament games, the best of any champion; 64x32 gave 0.17 and 128x64 gave 0.13 ([sizes](docs/results/sizes/README.md)) |
| Cold starts want a bigger batch and a smaller entropy bonus | 16 episodes per epoch took cold PPO to seven opponents by iteration 72 (the default needed 322); entropy 0.001 gave the best single-change score; learning rate 1e-2 sharpened both methods into poor policies ([sensitivity](docs/results/sensitivity/README.md)) |
| A cold start can graduate a lesson curriculum | Cold REINFORCE passed survive, the rules, beat 1, 3, 7, 11 and 23 from random weights (at iterations 121, 183, 858, 1,148, 3,461, 3,628 and 3,798) and won 7 of 75 tournament games, where the first experiment's cold starts never left the first rung ([lessons_methods](docs/results/lessons_methods/paper.md)) |
| A cold PPO start can graduate the curriculum and match the teacher | Cold PPO met the win criterion at iteration 1,761 (2.6 hours) and won 12 of 75, level with imitation's 12 (p = 1.0) and above warm PPO's 2 (p = 0.009), which ran to its 16,150-iteration cap without the criterion ([lessons_ppo](docs/results/lessons_ppo/README.md)) |
| 64x32 is the size for a warm REINFORCE start on the lessons | All six size variants met the criterion; warm REINFORCE at 64x32 graduated in 52 iterations and won 22 of 75, against 18 at 16 nodes (p = 0.58) and 11 at 128x64 (p = 0.048); the 16-node imitation copy met the criterion at epoch 842 ([lessons_sizes](docs/results/lessons_sizes/README.md)) |
| Evolution cannot learn to drink here | The GA's copies reached a survival share of 0.39 in 3,990 generations and NEAT's 0.20 in 4,375, against a bar of 0.6, while NEAT grew 105 hidden nodes ([lessons_methods](docs/results/lessons_methods/paper.md)) |
| Warm REINFORCE stays the strongest | Graduated every lesson in 45 iterations, met the criterion at 52, and won 22 of 75 (95 percent interval 0.20 to 0.40), against cold REINFORCE's 7 (Fisher p = 0.003) ([lessons_methods](docs/results/lessons_methods/paper.md)) |
| Xavier uniform is the right default; zeros never learn | Zeros stayed at 11 percent imitation accuracy (the symmetry problem) and won nothing; Xavier's PPO won 0.17 against He uniform's 0.05 ([initializers](docs/results/initializers/README.md)) |
| A dense shaping term teaches survival, not fighting | With the approach term on, every reinforcement learner's survival share on the hunting lesson rose by 18 to 41 points and deaths from thirst or hunger fell (cold REINFORCE 122 to 42 of 180); warm PPO won 15 of 75, the best of experiment 3, against 2 without the term (p = 0.001), while attacking in none of 40,680 replayed decisions ([rewards_shaped](docs/results/rewards_shaped/README.md)) |
| A longer horizon and a bigger win bonus did not make a fighter, as far as one learner can show | Warm REINFORCE at discount 0.995 and win 10 graduated at 709 and won 12 of 75 with 0.28 kills per copy, attacking in 1 percent of its combat decisions, against 22 wins on the default reward (p = 0.08); the cold starts never reached the field ([rewards_farsighted](docs/results/rewards_farsighted/README.md)) |
| The first combat lessons could not be passed by hunting | A bar of 0.5 kills per copy against one opponent with six copies (0.17 at most by hunting) was met only by copies killing each other; six of eight reinforcement learners spent 18,000 extension iterations on it. Fixed in 0.9.0 by a hunt rate on a 60 by 60 arena ([paper](docs/results/rewards_farsighted/paper.md)) |
| A survival fitness does not rescue evolution | The GA at 16 hidden nodes with days weighted 3 and three rounds per generation reached a survival share of 0.22 in 3,150 generations, NEAT 0.17 with 99 hidden nodes, both below the second paper's settings ([rewards_evolution](docs/results/rewards_evolution/README.md)) |
| With the hunting lessons judged on a hunt rate, every learner reaches the field | On the fixed combat lessons cold PPO earned all nine promotions and met the criterion at 1,429 iterations, cold REINFORCE at 2,680 with two promotions forced by the 1,000-iteration patience (hunt 1 passive, beat 7); in experiment 3 the same learners never left the first hunting lesson ([docs/results/growth_fixed/README.md](docs/results/growth_fixed/README.md)). |
| Passing the hunting lessons did not make fighters | Cold REINFORCE won 17 of 75 (0.227, interval 0.147 to 0.333) without attacking once in 47,869 replayed decisions, and cold PPO 8 with 0.03 kills per copy; the two hunters remain the imitation champion (0.67 kills per copy) and warm REINFORCE (0.59, 22 of 75). |
| Cold PPO wants a horizon of a few hundred ticks, and it makes a survivor, not a fighter | Over eight discounts and two seeds, cold PPO's tournament win rate rose from 0.093 at the default 0.98 to 0.247 at 0.995 and 0.267 at 0.9975 (40 against 14 of 150, p = 0.0001) and fell to 0.153 at 0.999; its survival rose from 267 to 324 ticks while kills per copy stayed under 0.08 ([docs/results/horizon/README.md](docs/results/horizon/README.md)). |
| PPO's hump needs the short advantage horizon | Crossing the two long discounts with GAE lambda 0.98 and 0.99 over two seeds cut cold PPO's wins from 37 of 150 to 16 and 2 at 0.995 (p = 0.002 and 3e-10) and from 23 to 9 at 0.999 with lambda 0.99 (p = 0.014); no lambda-0.99 cell met the criterion ([docs/results/horizon/README.md](docs/results/horizon/README.md)). |
| Cold REINFORCE cannot use a long horizon | Its best discount is the default (25 of 150 at 0.98); at 0.9979 and 0.999 it won 7 and 9 (p = 0.001 and 0.006) and never met the criterion on either seed at 0.99 or above but once, with the patience forcing it through beat 1 to beat 11. |
| An endgame kill bonus is the one reward change that made a cold learner fight | With `kill_endgame` 2 and survival decaying with the alive fraction, cold PPO's kills per copy rose from 0.04 to 0.36, it attacked in 2.4 percent of its late-game decisions, and it won 29 of 75 (0.387, interval 0.285 to 0.500), the best cold result in the project; pooled over the three decays 63 against 42 of 225, p = 0.026; one seed ([docs/results/rewards_schedules/README.md](docs/results/rewards_schedules/README.md)). |
| Violence does not emerge from the win objective alone, and a kill reward buys hunting without wins | At kill 0 cold PPO's kills per copy were 0.04, the same as at the default; at 2 and 3 they were 0.18 and 0.26 with survival down from 311 to 245 ticks and 29 against 28 wins of 150 (p = 1.0); one seed ([docs/results/rewards_kill/README.md](docs/results/rewards_kill/README.md)). |
| The placement bonus is what keeps a warm REINFORCE start winning | Without it the warm learner never met the criterion and won 5 of 75 against 21 (p = 0.001); cold PPO did not miss it (22 against 18) but drew in 19 percent of its copies against 13 with the bonus; one seed ([docs/results/rewards_ablations/README.md](docs/results/rewards_ablations/README.md), [docs/results/rewards_placement/README.md](docs/results/rewards_placement/README.md)). |
| A bigger win bonus helps cold PPO and hurts warm REINFORCE | Pooled over four survival ticks, cold PPO won 52 of 300 at win 5 and 75 at win 10 (p = 0.028); warm REINFORCE won 79 at win 5 and 32 at win 20 (p = 0.000001); one seed per cell ([docs/results/rewards_pareto/README.md](docs/results/rewards_pareto/README.md)). |
| Per-lesson interface masks did not change what cold PPO became | With 21 inputs and 12 actions on the survive lesson and everything from the first hunting lesson, cold PPO met the criterion at 938 iterations against 1,429 unmasked on the same seed, won the same 8 of 75, and killed 0.09 per copy against 0.03; one seed ([docs/results/growth_masked/README.md](docs/results/growth_masked/README.md)). |
| Evolution as configured cannot learn the combat lessons, and growth rules do not change that | Three NEAT runs (plain, growing interface, cascade) and two genetic runs (cold, warm) of 8,150 generations each: the NEAT runs earned one promotion between them and the warm GA only the two survival lessons its imitation start already knew; population survival peaked at 0.20 against a bar of 0.6; every champion won 0 of 75. The warm GA lost the imitation champion's survive skill (retention 0.78 to 0.17) within a thousand generations on the hunting lesson; NEAT's speciation collapsed to one species in every run ([docs/results/growth_neat/README.md](docs/results/growth_neat/README.md), [docs/results/growth_evolution/README.md](docs/results/growth_evolution/README.md)). |
| Net2Wider growth keeps what was learned | 24 widenings from 16 units, each with a policy KL below 1e-6 on 512 recent states; the survival replays rose across the widenings (0.15 to 0.71 and 0.20 to 0.79) rather than falling; grown PPO met the criterion at 1,354 and won 12 of 75 (fixed 64x32: 1,429 and 8, p = 0.47), grown REINFORCE at 4,385 and won 7 (fixed 17, p = 0.043), one seed ([docs/results/growth_grow/README.md](docs/results/growth_grow/README.md)). |
| Under bars that luck cannot pass, a criterion pass is worth about one win in eight, not a margin over the voting brain (statistical audit 2026-12-11, F-029: the four 0.10-rule passers pooled 36 of 300, run-level mean 9.0 of 75; *Original:* one win in nine) | Four of 118 curriculum learners met the 0.10 criterion (a window and a 60-game batch both significant at one percent) and won 6, 8, 10 and 12 of 75 against a chance rate of 3; the imitation control won 14 of 300 per seed set, the chance rate to the digit ([docs/results/frontier/paper.md](docs/results/frontier/paper.md)). |
| The promotions are earned | 88 frontier learners passed 9,502 windows and 362 confirmation batches with 8.0 lucky batches expected, 5.7 of them on beat 1; the survival and hunting lessons' 288 passed batches carry none; the patience fired on hunt 1 passive (32 of 44) and beat 1 (22) for the cold learner and on beat 3 (22) for the warm one ([docs/results/frontier/README.md](docs/results/frontier/README.md)). |
| The experiment-4 frontier mostly does not replicate at four seeds | Of 22 setting-and-learner pairs pooled over 300 games, three beat chance after correction (warm PPO without the placement bonus 28, warm PPO on the endgame bonus at 0.995 27, cold PPO without the injury penalty 25) and none beats the control (p 0.036 to 0.097); the one-seed standout, cold PPO on the endgame bonus at discount 0.9975 (29 of 75), won 0, 4, 1 and 0 at that discount and 10, 5, 2 and 4 at 0.995; health-potential shaping 0 of 600 and the survival lessons failed at every seed; at a fifth seed warm PPO without the placement bonus held (33 of 375, p 0.00006) and cold PPO without the injury penalty dropped out (26 of 375, p 0.009) ([docs/results/frontier/README.md](docs/results/frontier/README.md)). |
| At equal wall clock the bigger batch wins for cold PPO, monotonically | With three hours each, 4 games per update ended on beat 1, 8 and 16 on beat 3, 32 on beat 11, and 64 met the criterion in 812 updates and 1.47 hours; tournament 0, 2, 1, 6, 8 of 75; cold REINFORCE learned nothing at any size; one seed ([docs/results/batch_size/README.md](docs/results/batch_size/README.md)). |
| The legality mask took a cold start up the whole ladder, on one seed | Cold PPO on the full lessons with the mask reached the generalise stage and failed three runner batches by one to three wins, 11 of 75; without it, beat 3 and 2 of 75 (p 0.017) ([docs/results/legal_mask/README.md](docs/results/legal_mask/README.md)). |
| The field's temperament decides whether hunting can be learned | Against 23 coward block programs cold PPO met the criterion at 2,762 and won 12 of 75 with 0.35 kills a game; against 23 brawlers it never met the hunt-rate bar and won nothing; one seed ([docs/results/archetypes/README.md](docs/results/archetypes/README.md)). |
| Six copies of no champion beat the voting brain | Every learner's population win rate (six copies among 18 voters in the 24-tribute field) was under the 6-in-24 chance line of 0.25, the imitation control's included, with one exception that is not significant: warm REINFORCE under the far-sighted reward at 0.28 (21 of 75, p 0.31) ([docs/results/frontier/paper.md](docs/results/frontier/paper.md)). Across experiments 5 and 5b no team is statistically above the line; three of 188 (that one and the batch64 teams at seeds 16 and 21, each 21 of 75) are observed above it; the four batch64 teams pooled sit exactly on it, 75 of 300 ([docs/results/ERRATUM_2026-12.md](docs/results/ERRATUM_2026-12.md)). |
| Sixty-four games per update is the project's best cold setting, at four seeds | Cold PPO at 64 games per update on the 0.11 rules won 11, 9, 5 and 12 of 75 (37 of 300, interval 0.091 to 0.165; p 0.001 against the criterion's null of 0.072 and p 0.0011 against the imitation control's 14 of 300), met the criterion at two seeds, and its six-copy teams won 0.25 of the population games, exactly the chance line ([docs/results/batch64/README.md](docs/results/batch64/README.md)). |
| At beat 1 the patience is the gate, not the bar | With the beat-1 bar at 0.67, 0.73 and 0.80 cold PPO at seed 16 produced one identical run three times (the gate never opened; 3 of 75); at 0.55 and 0.60 it opened by luck (1.8 and 1.6 lucky passes expected) and the 0.55 champion won 7 of 75; one seed ([docs/results/bar_ablation/README.md](docs/results/bar_ablation/README.md)). |
| The legality mask's gap did not survive four seeds | Mask on 26 of 300 against mask off 16 (Fisher p 0.149), the direction holding at two seeds, tying at one and reversing at one; experiment 5's 11 against 2 on seed 16 was mostly seed noise ([docs/results/legal_mask/README.md](docs/results/legal_mask/README.md)). |

Two rows (the first and the third) were reworded on 2026-12-11 by the research-wide statistical audit, [docs/research/program/analyses/STATS_AUDIT.md](docs/research/program/analyses/STATS_AUDIT.md) (sections 3 and 6), with the original sentence kept in the row; the audit's other two flagged claims, "every PPO variant survived longer" ([docs/results/sensitivity/README.md](docs/results/sensitivity/README.md), claim 4) and "most stable score: PPO" ([docs/results/full_methods/README.md](docs/results/full_methods/README.md), claim 5), are on their results pages and are not changed here.

One seed, two validation games per iteration, and champions chosen by
validation score rather than by curriculum stage: the limitations section
of the write-up says what that does and does not prove.

## Python API

```python
from hunger_games import Game, Runner, SimulationConfig
from hunger_games.research import BehaviorTelemetry
from hunger_games.research.experiments import Sweep, SweepConfig
from hunger_games.training import GeneticTrainer, ReinforceTrainer, RLConfig, TrainingConfig, save_run

config = SimulationConfig(seed=7)

# One game with behaviour measurement.
game = Game(config)
telemetry = BehaviorTelemetry(game.arena.width, game.arena.height).attach(game)
result = game.run()
summary = telemetry.summary()            # actions against needs, heatmaps, deaths by cause

# Evolve neural brains, then write a run folder.
ga = GeneticTrainer(config, TrainingConfig(brain_name="neural", population_size=48, generations=20, workers=4))
ga.run(on_generation=lambda s: print(s.generation, s.best_fitness, s.val_fitness))
save_run(ga, "genetic", "ga")

# Policy gradient with a value baseline.
rl = ReinforceTrainer(config, RLConfig(epochs=30, episodes_per_epoch=4, learners_per_game=6, workers=4))
rl.run(on_epoch=lambda e: print(e.epoch, e.policy_loss, e.entropy, e.val_return))
save_run(rl, "reinforce", "rl")

# A sweep.
Sweep(config, SweepConfig(name="chaos", parameter="chaos", values=[0.0, 0.5, 1.0], games_per_value=50)).run()
```

Run scripts with more than one worker from a file with a `main()` guard, as
the `experiments/` scripts do; macOS starts workers by re-importing the
script.

## The chaos dial

`chaos` (0.0 to 1.0) scales hunting luck, fighting luck, terrain roughness
and how often a brain picks a lower-voted action (voting) or samples from
its softmax (neural). Starting bars have their own settings. At any chaos
level the same seed and settings replay the same game exactly.

## Default settings and where they came from

The "source" column says whether a value came from the video, the films and
books, a convention, or calibration against the video's chapter 3 data
(about 76% of eliminations player-versus-player, 15% game maker, 6% natural
causes, and about eleven deaths on day one of the 74th games).

Measured with the defaults over 20 seeded games:

| Setting | Player vs player | Natural | Game maker | Victor | Mean days |
| --- | --- | --- | --- | --- | --- |
| Default: ring, open field, slow circle | 72% | 23% | 4% | 19/20 | 18.9 |
| Round arena | 75% | 22% | 2% | 18/20 | 18.4 |
| Cornucopia layout | 89% | 11% | 0% | 19/20 | 12.6 |
| No circle, endgame instinct on | 79% | 21% | 0% | 18/20 | 17.4 |
| No circle, no instinct (strict cutoff only) | 81% | 19% | 0% | 0/20 | 24 (all draws) |

That last row is why the slow circle is on by default: a cutoff alone never
produces a victor. The endgame instinct is the intervention-free alternative
and is one toggle away.

### `SimulationConfig` ([config.py](hunger_games/config.py))

| Setting | Default | Source | Why |
| --- | --- | --- | --- |
| `width`, `height` | 120 | convention | Room for 24 tributes; one dot per cell on screen. |
| `shape`, `layout` | `OPEN_FIELD`, `RING` | the films, the video | The 74th games' forest; the redesign under test. |
| `allow_water_podiums` | `True` | the films | The 75th games' podiums stood in the sea. |
| `num_players` | 24 | the books | Two per district, one female and one male. |
| `brain_name` | `"voting"` | the video | Chapter 4's instinct-voting brain. `"blocks"` is the hand-wired block brain. |
| `block_program` | `None` | decision | The program every `blocks` tribute without its own runs: a preset name (`survivor`, `coward`, `brawler`) or a program from the dashboard's block editor; `None` is the survivor. |
| `start_thirst_min`, `start_hunger_min`, `start_health_min` | 1.0 | convention | Everyone starts full; lower a minimum for a random spread. |
| `career_districts` | (1, 2, 4) | the books | Districts that train and attract sponsors. |
| `chaos` | 0.5 | convention | Halfway. |
| `seed` | `None` | convention | Random unless asked. |
| `ticks_per_day` | 24 | convention | One tick per hour. |
| `max_days` | 24 | decision | A strict cutoff, raised from 18. |
| `vision_radius`, `landmark_radius` | 8, 30 | convention, tuned | People versus lakes and meadows. |
| `thirst_days`, `hunger_days` | 3, 7 | rule of threes, tuned | Water kills fastest. |
| `sponsors_enabled`, `sponsor_gift_chance` | `True`, 0.5 | the films | About six parachutes per game. |
| `gamemaker_enabled` | `True` | measured | See the table above; the circle is slow and rarely kills. |
| `quiet_days_before_intervention` | 1.0 | the films | A quiet day before the game makers act. |
| `intervention_days` | 6.0 | decision | The circle takes six days of shrinking to close, up from three. |
| `cannon_and_sky` | `True` | the books | Tributes know how many remain and, having trained together, how strong. |
| `endgame_instinct` | `False` | decision | Bold tributes head for the centre when few remain; off unless you want it. |
| `voting_genes` | `None` | decision | The eight genes of every voting opponent; `None` is the hand-tuned brain. The combat lessons set them (a passive, then an aggressive opponent). |
| `neural.input_mask`, `neural.action_mask` | `None`, `None` | decision | Which perception inputs the learner sees and which menu items it may choose; `None` is everything. The masked lessons set them per lesson. |
| `neural.legal_mask` | `False` | decision | Forbid menu items the world cannot carry out this tick (drink out of water, eat with no food, heal with no medkit, pick up with nothing here, attack or flee with nobody in sight), combined with the lesson's mask. Off, a wasted tick is the only penalty. |
| `noise`, `terrain` | see below | video, tuned | Perlin settings and the relative thresholds. |
| `neural` | (64, 32), tanh, xavier_uniform | measured | Two hidden layers; 50 inputs, 16 outputs, 5,872 weights. A single 16-neuron layer copies the voting brain 64% of the time after imitation; 64 by 32 reaches 80%. |
| `reward` | see below | convention | The reinforcement-learning reward function. |

### Noise and terrain

| Setting | Default | Source |
| --- | --- | --- |
| `noise.scale`, `octaves`, `persistence`, `lacunarity` | 40, 5, 0.5, 2.0 | tuned, standard fBm, Perlin's originals |
| `terrain.water_threshold`, `sand_size`, `grass_size` | 0.25, 0.10, 0.50 | the video (0.25), tuned |
| Hunt difficulty grass / water / sand / rock | 0.2 / 0.6 / 0.8 / 0.9 | the video (grass, water); ours (sand, rock) |
| Move success grass / water / sand / rock | 1.0 / 0.5 / 0.85 / 0.6 | tuned so chases end |

### Player body, sponsors, weapons

| Rule | Default | Source |
| --- | --- | --- |
| Drink, eat, heal, rest amounts | 0.5, 0.35, 0.4, 0.02 | tuned, convention |
| Serious wound below 0.5 health bleeds 0.004 per tick; rest does nothing to it | | the video ("even a cut") |
| Hunt: one ration per 0.1 of survival score above the difficulty | | the video |
| Fight damage 0.35 + 0.45 x weapon; strength 0.4 survival + 0.4 weapon + 0.2 health | | tuned |
| Weapon reach: fists/rock/knife 1, spear/sword 2, bow 3 | | tuned |
| Training score normal(6.5, 2.5) clamped 1..12; survival 0.6 x score/12 + 0.4 x random | | the films |
| Sponsor favour 0.5 x score/12 + 0.25 if career + min(0.25, 0.08 x kills) + bonus; gifts only when in need | | the films |
| Layout medkits: 5% of the Cornucopia pile, 3% of ring stacks | | decision |
| Weapon names fists 0, rock 0.2, knife 0.4, spear 0.6, sword 0.8, bow 0.9 | | convention |

### Voting brain genes ([brain/voting.py](hunger_games/brain/voting.py))

thirst 1.0, hunger 1.0, survival 1.0, danger 1.5, greed 0.6, aggression 0.5,
caution 0.5, urgency power 2.0; a need below 0.2 casts 20 extra votes
(chapter 4's "insist on drinking"); panic distance 4. All evolvable.

### Reward function ([config.py](hunger_games/config.py) `RewardConfig`)

| Term | Default | When |
| --- | --- | --- |
| `survive_tick` | 0.01 | Every tick alive. |
| `win` | 5.0 | Sole survivor. |
| `death` | -3.0 | On dying, once. |
| `kill` | 1.0 | Per elimination. |
| `damage_taken` | -2.0 | Per point of health lost. |
| `need_gain` | 0.5 | Per point of thirst or hunger restored while below half. |
| `approach` | 0.0 | Per cell moved closer to water while thirsty (or grass while hungry). A dense shaping reward, off by default: instincts come from imitation pretraining instead. |
| `survive_decay` | 0.0 | The survival tick is multiplied by the alive fraction to this power: 1 makes surviving in a final pair worth almost nothing, so stalling at the cutoff stops paying. 0 is the constant tick. |
| `kill_endgame` | 0.0 | Extra reward per kill times the dead fraction: kills matter more once someone has to finish the game. |
| `potential_thirst`, `potential_hunger`, `potential_health`, `potential_weapon` | 0.0 | Potential-based shaping, `discount * phi(after) - phi(before)` with phi the weighted sum of the four bars (0 for the dead). It telescopes, so it cannot change which policy is optimal. |
| `potential_hazard` | 0.0 | A potential subtracted while the tribute stands in the danger zone. |
| `potential_water_when_thirsty`, `potential_grass_when_hungry` | 0.0 | Contextual potentials that rise as water or grass gets nearer, counted only while thirst or hunger is below half and unmet. |
| `placement` | 2.0 | Scaled by placing at the end: full for first, nothing for last. |
| `discount` | 0.98 | How much a reward one tick later is worth now. |

### Training methods

| Method | What changes each iteration | Needs a teacher | Gradients | Evolves structure | Source |
| --- | --- | --- | --- | --- | --- |
| imitation | The network copies the voting brain's decisions (cross-entropy). | yes | yes | no | this project |
| genetic | A population's weights, by selection, crossover and mutation. | no | no | no | classic neuroevolution |
| neat | Weights and the network's shape, in species. | no | no | yes | the Monopoly video |
| reinforce | Weights, by policy gradient with a value baseline. | no | yes | no | Williams 1992 |
| ppo | Weights, by a clipped policy gradient with several passes per batch. | no | yes | no | the zombie video |

Every method trains one learner network against voting opponents and
reports the same per-iteration statistics, so they can be compared on one
chart. All five accept a warm start and the opponent curriculum.

### Trainer defaults

| Setting | Imitation (`ImitationConfig`) | Genetic (`TrainingConfig`) | REINFORCE (`RLConfig`) |
| --- | --- | --- | --- |
| Steps | 30 epochs over 12 teacher games (about 40,000 decisions), batch 256 | 20 generations, population 48, 2 games per genome | 30 epochs, 24 games each, 1 learner per game |
| Update | Adam 1e-3 on cross-entropy against the voting brain's choices (teacher at chaos 0) | elite 10%, tournament of 3, crossover 0.5, mutation rate 0.1, scale 0.1 (use about 0.02 after a warm start) | Adam, learning rate 1e-3 (value 3e-3), entropy bonus 0.01, gradient clip 5 |
| Validation | held-out 20% of decisions, plus 6 greedy games on seeds that rotate every epoch (`rotate_validation`, since 0.11.0) | champion versus the default brain on 6 rotating seeds | greedy policy on 6 rotating seeds |
| Logged per step | train and validation loss and accuracy, validation survival and win rate, seconds, telemetry | best, mean, worst and validation fitness, seconds, telemetry | policy and value loss, entropy, train and validation return, survival, win and kill rate, seconds, telemetry |
| Warm start | from a champion, optional | population seeded with the champion and close relatives | policy starts from the champion |

NEAT (`NeatTrainerConfig`): population 48, 30 generations, 1 learner per game, target 8 species, add-node 0.03, add-connection 0.08, stagnation 15. PPO (`PPOConfig`): REINFORCE's settings plus clip 0.2, 4 passes per batch, minibatch 256, GAE lambda 0.95. Curriculum (`CurriculumConfig`): opponents 1, 3, 7, 11, 23, promoted only when the learner has won at least half of its last 5 iterations' validation games; there is no timeout unless you set one.

Since 0.12.0 the REINFORCE family has more settings, all off by default, so a run with the defaults does the same arithmetic as 0.11.1 (three genome fingerprints in `tests/test_ppo_options.py` check it):

| Setting | Default | What it changes |
| --- | --- | --- |
| `RLConfig.lr_schedule` | `constant` | Policy step-size schedule: `constant`, `linear`, `cosine`, or `lesson` (restarts at each curriculum promotion); the value optimiser follows by the same factor. Logged per epoch as `extra_learning_rate`. |
| `RLConfig.lr_min` | `0.0` | Floor of the linear and cosine schedules. |
| `RLConfig.lr_horizon` | `None` | Horizon of linear and cosine in epochs; `None` means `epochs`. |
| `RLConfig.lr_lesson_decay` | `0.0` | Decay per epoch since the last promotion under the lesson schedule. |
| `RLConfig.instrument` | `off` | Training diagnostics: `off`, `basic` or `full`. Adds `extra_diag_*` columns (gradient lengths, update-to-weight ratios, Adam scale, rates, PPO clip fraction, KL, entropy, critic explained variance) to `learning.json`; reading only, so training is bit-identical at every level. |
| `PPOConfig.target_kl` | `None` | Stop the update passes once the k3 KL estimate over the batch exceeds this; logs `extra_kl`, `extra_update_epochs`, `extra_early_stopped`. |

### Criterion and validation defaults (0.11.0)

| Setting | Default | Source | Why |
| --- | --- | --- | --- |
| `ComparisonConfig.alpha`, `CurriculumConfig.alpha` | 0.01 | decision (0.10.1) | A window and a 60-game confirmation batch must both hold more wins than luck produces at this level. |
| `ComparisonConfig.spend_alpha`, `CurriculumConfig.spend_alpha` | `True` | the fifth paper | The k-th confirmation attempt on a lesson, or on the criterion, is judged at alpha / (k (k + 1)), so retries never add up to more than alpha; `--no-spend-alpha` restores 0.10.3. |
| `ComparisonConfig.margin`, `CurriculumConfig.margin` | 0.03 | decision, 2026-11-05 | The criterion and the top win lesson test wins against chance plus this margin: the null rate for one learner among 23 is 0.072, so a pass needs 7 of 30 window games then 10 of 60 fresh ones, and a learner whose true rate is 0.20 passes a 60-game batch with power 0.79. 0 restores the 0.10.3 rule (`--margin`). |
| `ComparisonConfig.target_rate` | `None` | the fifth paper | When set, the report states the batch size `games_for_power` needs to detect that rate at power 0.8 and a run warns when `--confirmation-games` is below it. |
| `ComparisonConfig.lesson_bars`, `CurriculumConfig.bars` | `{}` | the fifth paper | One lesson judged on a plain rate (`--lesson-bar "beat 1=0.6"`) for the beat-1 ablation; empty keeps every significance count. |
| `rotate_validation` (every trainer config) | `True` | experiment 5's baseline | Validation games play a fresh block of seeds each iteration (`validation_seed + 10,000,000 + iteration x games + i`), because a learner passed 53 windows on six fixed seeds while fresh-seed batches failed; `False` restores the fixed seeds. |
| `ImitationConfig.teacher_genes` | `None` | decision | The teacher's voting genes for demonstration games, `None` for the hand-tuned voter; the config's `voting_genes` belong to the opponents. |

Why imitation comes first: a fresh network chooses "drink" one time in
sixteen even while standing in water, so every untrained tribute dies of
thirst around day three and neither evolution nor reward learning gets a
signal to climb (measured: 10 of 12 learner deaths were dehydration after 8
generations or epochs). After imitation pretraining the student survives
twice as long and dehydration falls to 2 of 12.

## How the video's ideas map to the code

| Video idea | Where it lives |
| --- | --- |
| Terrain as heights from a noise function | [noise.py](hunger_games/noise.py) |
| Relative terrain thresholds | [config.py](hunger_games/config.py), [terrain.py](hunger_games/terrain.py) |
| Resources as quality, quantity and type per cell; Cornucopia versus ring | [resources.py](hunger_games/resources.py) |
| Podiums with high scorers spread apart (chapter 2) | [game.py](hunger_games/game.py) |
| Body versus brain; instincts vote | [player.py](hunger_games/player.py), [brain/voting.py](hunger_games/brain/voting.py) |
| Hunt: survival score against terrain difficulty | [player.py](hunger_games/player.py) |
| Interventions as a last resort (chapters 1 and 3) | [gamemaker.py](hunger_games/gamemaker.py), slow and toggleable |
| Even a cut is deadly; sponsors | [player.py](hunger_games/player.py), [sponsors.py](hunger_games/sponsors.py) |
| Every elimination logged; "every emergent action plotted" | [records.py](hunger_games/records.py), [research/](hunger_games/research/) |
| "A tool to fine-tune the very nature of the Hunger Games" | [ui/](hunger_games/ui/) |

## Package map

```
hunger_games/
  config.py, noise.py, terrain.py, districts.py, resources.py, arena.py
  actions.py, perception.py (50-value vector, VECTOR_NAMES)
  brain/  base.py, initializers.py, mlp.py (backprop, Adam), voting.py, random_brain.py, neural.py, neat.py
  player.py, sponsors.py, gamemaker.py, scenario.py, records.py
  game.py (decision and tick hooks), recorder.py, runner.py, renderer.py, analysis.py
  training/  common.py, imitation.py, genetic.py, neat.py, reinforce.py, ppo.py, runs.py
  research/  telemetry.py, plots.py, experiments.py, comparison.py
  ui/  painter.py, session.py, canvas.py, visualizer.py, app.py, screenshots.py
  __main__.py
experiments/  run_comparison.py, run_ga.py, run_rl.py, run_sweep.py
tests/        44 tests
docs/         one page per file, plus tutorial/, ui/README.md and research/README.md
output/       dataset, plots/, snapshots, GIF
results/      run folders written by trainers and sweeps
```

## Brains, training and what tributes know

Every brain implements `decide(perception, rng) -> Action`. The perception
is a 50-value vector (own bars and scores, terrain, directions to water,
grass and the centre, loot, the nearest threat, the game makers' circle, the
clock, and, from the cannon and the nightly sky, the size and strength of
the remaining field and the tribute's rank in it). The neural brain maps it
to 16 menu items through an `MLP` that supports both evolution (a flat
genome) and backpropagation (REINFORCE with a value baseline). The
`research/` package measures what any brain does against its needs, danger,
position and the field, and draws one PNG per chart.

## Reading the results

`output/` holds `eliminations.csv`, `players.csv`, `games.csv`, `gifts.csv`,
`report.png`, and `plots/` with one PNG per chart including a death heatmap.
Column-by-column descriptions are in [docs/output.md](docs/output.md).
Training and sweep run folders are described in
[docs/research/experiments.md](docs/research/experiments.md).

## Keeping the project healthy

After any change: `ruff format . && ruff check .`, `python -m pytest tests`,
update the matching page under `docs/` (read the whole source file first),
update this README if a command or default changed, and add a line to
`CHANGELOG.md` under Unreleased.

Since 0.12.0 these checks guard the simulation's outcomes and its speed; 0.12.1 widens the golden gate and adds a
dry-run cost check before an experiment manifest launches:

| Command | What it checks |
| --- | --- |
| `python -m pytest tests/test_golden.py -q` | Replays 40 seeded games, one PPO epoch on one and two workers, a genetic run, an imitation epoch and the checkpoint round trip against `tests/golden/baseline.json`; every fingerprint must match (about 40 s; part of the normal suite). |
| `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q` | The full golden gate: 149 games; PPO on one, four and six workers, two epochs and three epochs on four workers; the genetic trainer in both modes on one and two workers; NEAT; imitation; the checkpoint (about 2 minutes); run before a release. |
| `HG_GOLDEN_NETWORK_TOLERANT=1 python -m pytest tests/test_golden.py -q` | The same gate with the network section's clear floats compared within one part in 1e9, for a machine with a different BLAS; the simulation section and every hash stay exact. |
| `python experiments/capture_golden.py --out tests/golden/baseline.json --date YYYY-MM-DD` | Recapture the baseline, only when a change is meant to alter outcomes; name the moved fields in the changelog. |
| `python experiments/profile_training.py --out results/profile` | The benchmark: seconds per PPO iteration by phase, games and environment steps per second, peak RSS per cell of games x workers, cold and warm, medians with min-max; `--breakdown` for a cProfile split, `--quick` for a smoke run. |
| `python experiments/benchmark_tick.py --tree-a ../main --tree-b . --out benchmark.json` | The tick-cost benchmark: paired, interleaved rounds of two checkouts on the same seeds, the ratio of seconds per tick with its one-sided 95 percent upper bound, pass below 1.02. Without `--tree-a` and `--tree-b` it is an A/A run. |
| `python experiments/orchestrate.py experiments/manifests/<name>.yaml --dry-run` | Plans a manifest and estimates each cell's cost against `budget.max_hours` before anything runs; refuses when the total is over budget. A running manifest kills a cell silent for `budget.progress_timeout` seconds (default 900) or past `budget.max_hours_per_cell`. Between cells it sleeps `budget.cooldown_seconds` (default 210; the owner's policy allows 60 for engineering benchmarks under 10 minutes (2026-12-28, superseding 30; confirmation pending) and keeps 210 for scientific training runs; when the gate is on and the thermal state cannot be read, any shorter cooldown is stretched to 210), then holds while the macOS thermal state is not nominal (`thermal_gate`, default on); it holds `caffeinate -i -s -w <its pid>` for the whole queue (`prevent_sleep`, default on) and counts sleep time apart; `escalate_hours` sets an alert line under `max_hours` that stops nothing; a hold over `thermal_hold_limit_seconds` (1800) pauses the queue with exit code 4. `budget.thermal_critical_action` (default `flag`, which only reports a critical state during a cell) set to `suspend` makes the running cell write a checkpoint and exit (class `thermal_suspended`, kept apart from failures and stalls), to be resumed byte-identically by a rerun once the state is nominal; `thermal_suspend_grace_seconds` (300) bounds the wait. |

A killed comparison resumes with `python experiments/run_comparison.py <the same flags> --resume results/<run>`,
which trains only the variants that did not finish.

Speed claims are measured with `experiments/profile_training.py` run alone on the machine, three reps per cell, and reported as warm medians with their min-max range; [docs/experiments/profile_training.md](docs/experiments/profile_training.md) has the method and [CHANGELOG.md](CHANGELOG.md) the 0.12.0 table.
