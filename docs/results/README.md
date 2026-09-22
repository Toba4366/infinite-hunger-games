# Results kept in the repo

`results/` (the run folders every script and the dashboard write) is ignored by git because a single comparison run is hundreds of megabytes of replays, histories and charts. The pages in this folder keep the parts of the important runs that the README's claims rest on: the generated report, the numbers (`results.csv`, `summary.json`, `config.json`) and the charts that are referred to in the text.

| Page | Run | What it settles |
| --- | --- | --- |
| [full_methods/paper.md](full_methods/paper.md) | all three runs of 2026-09-03 | The research paper: abstract, background, methods, results with statistics, discussion, limitations, references, and the champions' games as GIFs |
| [full_methods/README.md](full_methods/README.md) | `results/full_methods_20260903_025758` | Every method, cold and warm, trained to the win criterion with the curriculum and the extension phase, then the 75-game tournament: which method makes sense, which is simplest, how long each needs, and whether warm starts end better |
| [sizes/README.md](sizes/README.md) | `results/sizes_20260903_135744` | Three hidden-layer shapes (16, 64x32, 128x64) through imitation and warm PPO: how wide the network needs to be to copy the teacher, and which shape fine-tunes best |
| [initializers/README.md](initializers/README.md) | `results/initializers_20260903_143756` | Xavier uniform, He uniform and all-zero starting weights through imitation and warm PPO: why zeros never learn, and which initialiser fine-tunes best |
| [lessons_methods/paper.md](lessons_methods/paper.md) | `results/lessons_methods_20260903_201917` | The second paper: every method through the lesson curriculum, trained to graduation, with the cold start that graduated seven lessons, the evolutionary methods that never learned to drink, and the memory failure that ended the run |
| [lessons_methods/README.md](lessons_methods/README.md) | `results/lessons_methods_20260903_201917` | The run page: the lesson each variant reached and when, the rebuilt 75-game tournament, the learning curves and the cost |
| [lessons_ppo/README.md](lessons_ppo/README.md) | `results/lessons_ppo_20260906_100937` | The completion run's PPO pair on the lessons: the first cold start to graduate the whole curriculum and hold the criterion (1,761 iterations, 12 of 75), and the warm start that ran to its cap without |
| [lessons_sizes/README.md](lessons_sizes/README.md) | `results/lessons_sizes_20260907_033126` | Imitation and warm REINFORCE at 16, 64x32 and 128x64 hidden nodes on the lessons: every size graduated; 64x32 graduated fastest and won most (22 of 75), 128x64 copied the teacher best and won least (11) |
| [sensitivity/README.md](sensitivity/README.md) | `results/sensitivity_20260903_153031` | Cold REINFORCE and PPO over learning rate, entropy bonus and episodes per epoch: which settings a cold start needs, and why the defaults suit warm starts |
| [rewards_farsighted/paper.md](rewards_farsighted/paper.md) | the three `rewards_*` runs of 2026-09-07 to 09 | The third paper: the reward brief's first two levers (discount 0.995 and win 10, then dense shaping), the combat lessons that turned out unpassable by hunting, a behaviour vector for every champion, and evolution with a survival fitness |
| [rewards_farsighted/README.md](rewards_farsighted/README.md) | `results/rewards_farsighted_20260907_055546` | REINFORCE and PPO, cold and warm, on the combat lessons with a far-sighted sparse reward: warm REINFORCE graduated (709 iterations, 12 of 75), the cold starts sat on the hunting lesson for 3,000 iterations |
| [rewards_shaped/README.md](rewards_shaped/README.md) | `results/rewards_shaped_20260907_213943` | The same with the dense approach term: survival up for every learner, no learner past the hunting lesson, warm PPO the experiment's tournament winner (15 of 75) without ever attacking |
| [rewards_evolution/README.md](rewards_evolution/README.md) | `results/rewards_evolution_20260908_164246` | The GA and NEAT with a survival fitness, 16 hidden nodes and three rounds per generation: neither left the survive lesson in 3,150 generations (survival share 0.22 and 0.17) |
| [growth_fixed/README.md](growth_fixed/README.md) | `results/growth_fixed_20260909_161006` | The first run on the fixed combat lessons (hunt rate, patience 1,000, retention): every learner reached the field; cold PPO earned every lesson and met the criterion at 1,429, cold REINFORCE met it at 2,680 with two patience-forced promotions and won 17 of 75, warm REINFORCE 22, warm PPO dissolved on beat 23 (entropy 0.48 to 1.99). |
| [horizon/README.md](horizon/README.md) | sixteen `results/horizon_g*_s*` folders | The discount sweep, eight discounts by two seeds on the cold learners: cold PPO's win rate climbs from 0.09 at the default 0.98 to 0.27 at 0.9975 (p = 0.0001 over 150 games) and falls back at 0.999, by surviving longer rather than fighting (kills under 0.08 per copy everywhere); cold REINFORCE is best at 0.98 and graduates in one of ten cells at 0.99 and above. |
| [growth_grow/README.md](growth_grow/README.md) | `results/growth_grow_20260910_051600` | The same cold learners started at 16 hidden units and widened by 8 at every promotion or plateau (Net2Wider): 24 widenings with a policy KL below 1e-6 each, survival replays rising across them, every promotion earned; grown PPO 12 of 75 at 1,354 (fixed 8, p = 0.47), grown REINFORCE 7 at 4,385 (fixed 17, p = 0.043). |

## Versions and tags

Two kinds of git tags keep the write-ups reproducible:

- **Release tags** `vX.Y.Z` mark the commits the changelog headings describe (`v0.7.0` is the first paper's code).
- **Experiment tags** `expN-<name>` mark the exact code an experiment ran on, so a page's numbers can be regenerated from the tagged tree with the command it quotes. `git checkout exp1-methods` gives the code of the first experiment; `git diff exp1-methods exp2-lessons -- hunger_games` shows what changed between two experiments.

| Tag | Commit | What ran on it |
| --- | --- | --- |
| `exp1-methods` | `b28469f` | `full_methods`, `sizes`, `initializers` (2026-09-03) |
| `exp1-sweep` | `281dda6` | `sensitivity` (2026-09-03) |
| `v0.7.0` | `f7fa886` | The first paper and the tooling it used |
| `exp2-lessons` | `ba0a958` | `lessons_methods` and `lessons_sizes` (started 2026-09-03 20:19) |
| `exp2-lessons-completion` | `5599ee1` | The memory fix and `tournament_from_champions.py`; `lessons_ppo` and `lessons_sizes` via `run_lessons_completion.sh` (started 2026-09-06 09:48) |
| `v0.8.0` | `8ec28c5` | Lessons, masks, combat lessons, per-side overrides, the memory fix, the second paper and its three results pages |
| `exp3-rewards` | `8ec28c5` | `rewards_farsighted`, `rewards_shaped`, `rewards_evolution` via `run_rewards.sh` (started 2026-09-07 05:55, REWARDS DONE 2026-09-09 06:33; the second and third blocks ran on `54a9856`, one commit later, which added only `analyze_behaviour.py`) |
| `exp4-growth` | `1819a90` | `growth_fixed`, `growth_grow`, the sixteen `horizon_*` cells and the reward sweeps via `run_growth.sh` (started 2026-09-09 16:10; in progress). The launcher's shared settings made the runner refuse `growth_masked`, the three evolution blocks and the eight lambda crossings; those run from `run_growth_followup.sh` after it, on the same commit. |

Every results page names its tag. When a new experiment starts, tag the commit it runs on before the write-up; when a changelog block ships, tag the release.

Each run page states the exact command, the machine, the tables, the claims the run supports, and its limitations; each has an `analysis/` subfolder written by `experiments/analyze_comparison.py` (Wilson intervals, Fisher tests, trend slopes, smoothed curves) and, for the main run, a `gifs/` subfolder written by `experiments/render_champions.py`. The paper draws on all of them. To reproduce a run, use the command on its page; the run folder it writes has the same file names as the page's copies. See [../research/README.md](../research/README.md) for how the experiments are designed and [../output.md](../output.md) for what every file in a run folder means.
