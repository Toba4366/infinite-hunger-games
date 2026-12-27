# Hunt 1 passive: why the lesson produces forced promotions across arms

**Status: retrospective association, exploratory, uncorrected.** Every number re-reads finished runs (99 runs, 99
entries of the lesson). Nothing was trained. No p value here is adjusted for the number of comparisons or is a registered
test, and arms were not randomised inside the lesson, so none of it shows what causes a forced promotion. Written
2026-12-25 for item 8 of the owner's approvals in [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md). It builds on
[RETRO_CURRICULUM_OPT.md](RETRO_CURRICULUM_OPT.md), whose per-update tables it reuses. The scripts are in
[scripts/hunt1_stagnation/](scripts/hunt1_stagnation/) (`h1_common.py`, `hunt1_passive.py`); outputs are not committed. To reproduce, run `scripts/retro_curriculum/build_tables.py` first, because these scripts reuse its per-update tables.

## 1. Result in brief

- **25 of the 99 hunt 1 passive lessons ended by patience** (forced after 1,000 updates); 74 were earned, after 139 to
  846 updates (median 314.5). Of the 71 forced lessons in the 99 runs, 25 are this lesson; the rest are mostly beat 1 and beat 3 in constant-rate runs (RETRO_CURRICULUM_OPT.md section 3.2).
- **Most forced lessons never reached a kill-rate window near the bar.** Every one of the 25 had at least one kill (never_killed is 0 of 25; the median first kill came at update 54). In 19 of 25 the best 5-update window reached under 10% of the bar, and
  the median forced lesson had a kill in 6% of its first 100 updates against 72.5% for earned lessons. Only 1 of 25
  ever reached the bar on a window (decay_fast seed 21, 81 confirmation attempts, none confirmed). Lowering the bar
  would have promoted at most 3 of the 25 on a window alone (best window at or above 0.3 in 3 lessons), so the bar is not the main story.
- **The learners that did not find a kill were not failing in the lesson's own reward.** In the last 100 updates the
  forced lessons won 61% of training games (earned: 75%), earned a median return of 9.70 (earned 8.04) and survived 333
  ticks (earned 208). Waiting is paid at least as well as hunting under the default reward. This is an association
  from the recorded return, not a measured counterfactual.
- **The strongest design association is the target-KL monitor, not the learning-rate schedule.** With a KL stop, 15
  of 26 lessons were forced; without, 10 of 73 (Fisher exact p 2.9e-5, unadjusted). Within constant-rate runs the
  contrast is 11 of 18 against 1 of 29 (p 1.8e-5); within lesson-schedule runs it is 4 of 8 against 7 of 34 (p 0.17).
- **The exploration bottleneck is consistent with the data, and so is a competing-optimum story** (a safe policy that
  already wins by outlasting the passive opponent). The existing data cannot tell them apart; section 5 proposes five
  arms that can.

## 2. What the lesson is (read from the code)

All of this is read from [../../../../hunger_games/training/common.py](../../../../hunger_games/training/common.py) (`CurriculumConfig.lessons`,
`Curriculum.observe`, `needed`) and [../../../../hunger_games/config.py](../../../../hunger_games/config.py) (`RewardConfig`).

| Part | What the code says |
| --- | --- |
| Opponent | One voting-brain tribute with genes `(1, 1, 1, 1.5, 0.6, 0.0, 1.0, 2.0)`: aggression 0 and caution 1, so it never attacks and flees. |
| Arena | 60 by 60 cells (`hunt_arena`) with the circle (gamemaker) and sponsor parachutes on. One learner copy per game (`learners_per_game` 1 in every run here). A game is up to 576 ticks. |
| Observation | The 8-cell vision radius (`vision_radius` 8, config.py) applies. The opponent enters the network only through five "threat" inputs and `players in sight`, and those are zero or 1.0 (no one in sight) when it is farther than 8 cells. The 60 by 60 arena has 3,600 cells; a vision disc covers about 200 of them. No input says where the opponent is when it is out of sight. |
| Reward | The default `RewardConfig` (confirmed in every run's `config.json`): survive 0.01 a tick (up to 5.76 a game), win +5, placement up to +2, death -3, kill +1, damage -2, discount 0.995. Killing the only opponent also wins the game, so a hunt that ends in a kill earns about 8 plus the ticks survived; a learner that outlasts the opponent also wins and earns the survive ticks. |
| Judged statistic | `hunt_rate`: the share of the 64 (or 128) training games of an update in which any learner copy killed anyone. The promotion window is the last 5 updates' mean. |
| Bar | 14 of 30 games, 0.4667 as a rate (`VOTING_BASELINE` 0.44, the voting brain's own rate, raised to a whole count of the 30-game window), and the count must also beat a luck rate of 0.03 at alpha 0.01. A random brain killed the passive opponent in 0 of 100 games. |
| After the window passes | A 60-game confirmation batch on fresh seeds, judged at the alpha-spending level `alpha / (k (k + 1))` for the k-th attempt. A failed batch spends the window. |
| Patience | 1,000 updates in the lesson, then a forced promotion (`lesson_patience`). All 25 forced lessons have exactly 1,000 updates. |

A quirk worth knowing: `games_per_iteration` for the bar is the 6 validation games, but `judged` is the rate over the
64 training games. The count is converted back to a rate, so the bar the window mean is compared with is 0.4667 in
either case; it is not a defect, only a place where the 30 in "14 of 30" does not match the 320 games of a window.

## 3. What the 99 lessons show

### 3.1 Where the forced lessons are

| Experiment | Lessons | Forced | By arm (forced of lessons) |
| --- | --- | --- | --- |
| 6A | 10 | 6 | k_strong 4 of 5, k_mild 2 of 5 (both with target-KL) |
| 6B | 10 | 2 | cosine 2 of 5, linear 0 of 5 |
| 6C | 15 | 5 | control 0 of 5, decay_fast 3 of 5, decay_slow 2 of 5 |
| 6D | 32 | 11 | d_control 1 of 8, d_kl 5 of 8, d_sched 1 of 8, d_both 4 of 8 |
| 6F | 32 | 1 | f_c64 0, f_c128 0, f_s64 0, f_s128 1 (seed 44), of 8 each |

The shares differ by experiment, and the experiments differ in code version (0.11.x to 0.12.3), seeds and arms, so the
column is descriptive. Seeds 23 to 30 were run in all four 6D arms. Matched by seed: d_control forced seed 30; d_kl
forced seeds 24, 25, 26, 28, 30; d_sched forced seed 29; d_both forced seeds 23, 24, 29, 30. Seed 30 is forced in three
of the four. Matched-seed counts are 1 of 8 against 5 of 8 for the KL stop at a constant rate, and 1 of 8 against 4 of 8 with the lesson schedule.

By design factor (`hunt1_forced_by_factor.csv`): KL monitor 15 of 26 against 10 of 73; constant rate 12 of 47; lesson
schedule 11 of 42; 64 games per update 24 of 83; 128 games 1 of 16. Among the 63 lessons with no KL stop, the lesson
schedule was forced 7 of 34 (decay 0.005 and 0.001) against 1 of 29 for the constant rate (Fisher p 0.06, unadjusted;
cosine 2 of 5 and linear 0 of 5 are in neither group), the same direction as RETRO_CURRICULUM_OPT.md section 3.2. In 6F alone, schedule and
constant arms are 1 of 16 against 0 of 16.

### 3.2 Forced against earned: what the learner did (n 25 against 74; medians over lessons)

| Quantity | Forced | Earned | Unadjusted Mann-Whitney p |
| --- | --- | --- | --- |
| Updates to the first update with any kill | 54 | 16 | 1.5e-8 |
| Share of the first 100 updates with a kill | 0.06 | 0.725 | 3.9e-11 |
| Best 5-update window, as a share of the bar | 0.027 | 1.114 | 2.1e-12 |
| Normalised entropy at entry (first 10 updates) | 0.478 | 0.550 | 6.4e-5 |
| Normalised entropy, updates 100 to 199 | 0.301 | 0.380 | 2.0e-9 |
| Normalised entropy, last 50 updates | 0.203 | 0.342 | 2.9e-9 |
| Value loss, first 50 updates | 0.797 | 0.848 | 0.001 |
| Value loss, last 50 updates | 0.294 | 0.639 | 5.6e-12 |
| Mean absolute policy loss | 0.0037 | 0.0070 | 1.1e-12 |
| Training win rate, last 100 updates | 0.61 | 0.75 | 5.9e-9 |
| Mean return, last 100 updates | 9.70 | 8.04 | 1.1e-12 |
| Episode length, last 100 updates (ticks) | 333 | 208 | 1.3e-12 |
| Mean policy rate, first 100 updates | 9.9e-4 | 9.8e-4 | 0.88 |
| Rate at the first kill | 9.9e-4 | 9.9e-4 | 0.50 |

The last 100 updates of an earned lesson are the updates just before it was earned, so the learner there is hunting
and ending games early; the comparison of return and length is partly that. The p values separate groups that differ by
construction on the first rows (a lesson with no kills cannot reach the bar).

Hazard (`hunt1_hazard.csv`): of 20 lessons still without a kill after 50 updates, 15 were forced and 5 earned; of 79
with a kill before update 50, 10 were forced and 69 earned. With no kill by update 100: 5 of 6 forced; by 200: 3 of 4.
Waiting 50 updates without a kill identifies most of the forced lessons, and identifies them 950 updates before their forced exit.

The forced lessons split by how far they got (`hunt1_forced_peak_class.csv`, best window over the bar):

| Best window / bar | Lessons | Which |
| --- | --- | --- |
| Under 0.1 | 19 | 14 with target-KL (11 constant rate, 3 lesson schedule) and 5 without (1 constant, 1 cosine, 3 lesson schedule) |
| 0.1 to 0.5 | 3 | cosine seed 21, d_both seed 23, f_s128 seed 44 |
| 0.5 to 1 | 2 | d_sched seed 29 (0.86), decay_slow seed 19 (0.92) |
| At least 1 | 1 | decay_fast seed 21 (1.14; 81 confirmation attempts, none passed) |

Of the 15 forced lessons in KL arms, 14 are in the first row (11 constant-rate, 3 schedule) and 1 in the second. The
six lessons above 0.1 of the bar are the only ones where a learner found hunting and then lost it; they are the
only ones where the learning rate falling during the lesson could matter (section 4, rate exposure).

Medians by band, forced against earned (`hunt1_trajectory_bands.csv`): kill rate 0.001 forced at updates 0 to 99 and 0.0003
at 300 to 599, against 0.09 and 0.44 earned; normalised entropy 0.39, 0.29, 0.23, 0.21 forced across the four bands against
0.48, 0.37, 0.33, 0.31 earned. Entropy fell in both groups and fell further without a kill.

### 3.3 The target-KL arms

In the 26 KL-monitored lessons the learner entered with a lower entropy (median 0.439 against 0.550 without a KL
stop), found the first kill later (median 51.5 against 18 updates), and had the KL stop fire on a median 29% of updates
in the lesson (48% in forced lessons, 23% in earned ones, n 15 and 11). Entry entropy in KL lessons: 0.28 forced, 0.45
earned. Because the entropy at entry is set by the earlier lessons, which were also run under the KL stop, the KL stop and the entry entropy
are not separable in these data.

## 4. The hypotheses, what would favour each, and what the data show

Hypotheses are not exclusive. "Favours" is what an observation would look like if the hypothesis explained most forced
lessons; the last column says what the recorded data show.

| Hypothesis | Evidence that would favour it | Evidence that would disfavour it | What the data show |
| --- | --- | --- | --- |
| **Exploration bottleneck**: the learner rarely reaches the opponent, so the kill reward is almost never seen | Kill rate pinned at zero; late first kill; entropy falling without a kill; forced lessons concentrated where encounters are rarest | A kill rate that rises and then stalls; entropy staying high while the rate stays low | 19 of 25 forced lessons never reached a kill-rate window above 10% of the bar (all 25 had a kill; none were never_killed) and the first kill came late (54 against 16 updates). Entropy fell to 0.20 with no kill, so the policy narrowed before it found the reward. Consistent. Hard to separate from the next two because no record says whether the opponent was ever in sight. |
| **Reward design (competing optimum)**: waiting is paid as well as hunting | Forced lessons score return as high as earned ones and win often with no kills; shorter-than-full games only when hunting | Forced lessons with low return or low win rate | Forced lessons won 61% of training games and returned 9.70 against 8.04, over 333 ticks against 208. Consistent. The return of earned lessons is measured after the learner learned to end games early, so it is also what hunting pays; hunting paid less in these runs. |
| **Observation**: the opponent is invisible beyond 8 cells, and no input says where it is | Kill rate that depends on how often the opponent comes into sight; learners that never roam | A kill rate unrelated to arena size or vision | Not testable from the recorded data (no sighting record). The geometry (about 200 of 3,600 cells in view, a fleeing opponent) is the reason to test it, and the arena size and vision radius are the knobs. |
| **Curriculum difficulty (bar too high)** | Many forced lessons with windows close to the bar | Most forced lessons far from the bar | 3 of 25 forced lessons had a window above 0.3, 1 reached the bar. 22 were far below it. Disfavoured as the main cause; it fits the 3 lessons that reached 0.86 to 1.14 of the bar and were not confirmed (H-083 territory, not this lesson's lack of exploration). |
| **Rate exposure** (the schedule lowers the rate in a long lesson) | Kill rate that rises early and decays as the rate falls; schedule arms forced more than constant ones at the same seeds | Kill rate zero from the start; constant-rate arms forced as often | First-100-update rate is the same for forced and earned (9.9e-4 against 9.8e-4). 19 forced lessons had no kill at rates near 1e-3. Without a KL stop the schedule was forced 7 of 34 and the constant rate 1 of 29 (p 0.06), but 6F shows 1 of 16 against 0 of 16. The rate can only matter in the 6 lessons that got a start; at most a minority account. |
| **Value estimation** | Value loss high and rising while the policy stalls; large gap between value and returns | Value loss low and falling | Value loss in forced lessons fell to 0.29 and in earned ones to 0.64. A low loss in a lesson with no variation in outcome is what no learning signal looks like; it is not evidence about value estimation. Explained variance was not recorded. Not decided. |
| **Optimisation dynamics** (KL stop, step size) | Forced share depends on the optimiser setting at matched seeds; high stop share in forced lessons | No difference by setting | KL arms 15 of 26 forced against 10 of 73 (constant rate 11 of 18 against 1 of 29); matched seeds 23 to 30: 5 of 8 against 1 of 8. The stop fired on 48% of updates in forced KL lessons, 23% in earned. KL arms also entered with lower entropy. Association is strong; the mechanism is not isolated from the entry entropy. |

## 5. Discriminating experiments (proposed, not run, not registered)

The testbed is the constant-rate, target-KL, 64-game configuration of 6D `d_kl`, seeds 23 to 30, because the forced
share is high there (5 of 8 at those seeds, 11 of 18 for the whole constant-KL set), so eight runs per arm can show a
rescue. Each run stops when hunt 1 passive ends (earned, or forced at 1,000 updates), so it needs about 115 updates of
earlier lessons and up to 1,000 in the lesson. In 6F stage 1 hunt 1 passive took a median 1.0 second per update (range 0.92 to
1.37 over 16 runs, six workers, 64 games), so a run is at most about 19 minutes and a mostly forced arm of 8 runs about 1.6 to 2.5 elapsed
hours. Five new arms cost about 8 to 12 hours, in the 62.92-hour exploratory pool, and nothing beyond a design is
authorised by this page.

| Arm | Change (only one) | Hypothesis it separates | Predicted forced share if that hypothesis is the main cause |
| --- | --- | --- | --- |
| H0 baseline | none, instrumentation on | reproduces the 5 of 8 and records sightings | about 5 of 8 |
| H1 kill reward | `kill` 1 to 3 | reward design against exploration | falls under reward; unchanged under exploration |
| H2 survive tick | `survive_tick` 0.01 to 0.002 | competing optimum | falls under competing optimum |
| H3 smaller arena | `hunt_arena` 60 to 40 | exploration (more encounters, same reward) | falls under exploration or observation |
| H4 vision | `vision_radius` 8 to 16 (hunt lesson only if the runner allows it) | observation | falls under observation |
| H5 KL off | none: reuse d_control seeds 23 to 30 | optimisation | 1 of 8 is already recorded |

H5 is free (the data exist). A loosened stop (target-KL 0.03) would separate "the stop" from "the entry entropy". Value
estimation and rate exposure get a lower priority: the first needs explained variance logged before any arm is worth
running, the second concerns only the 6 lessons that got a start, and its floor-and-restart tests are in the optimisation track
(RETRO_CURRICULUM_OPT.md section 8). Changes to reward or arena are experimental arms; they are not changes to any
`config.py` default, which stay the owner's decision.

**Instrumentation these arms need** (all optional, off by default, per the owner's item 6):
1. Per update: the share of games in which the opponent was ever inside the vision radius, and the mean tick of first
   sight. It separates exploration from observation.
2. Per update: counts of `attack` and `hunt` actions taken while the opponent was in sight. It separates "never met" from "met and did not attack".
3. Per update: value-function explained variance and return standard deviation.
4. Gradient norm, clip fraction and approximate KL in every run, as RETRO_CURRICULUM_OPT.md section 4 already asks.
5. A checkpoint at the entry of each lesson, so arms can branch from the same learner (saves the 115 updates only, so
   it is a convenience here and a necessity for lessons further down the ladder).

## 6. Limitations

- Association over 99 lessons from five experiments and three code generations. The KL arms were only run in 6A and 6D.
- Seeds repeat across experiments, so lessons are not independent samples of one population; one run is one learner.
- `first_kill` is the first update with any kill among 64 games; a policy that kills in 1 of 64 games counts as having found a kill.
- Return and length compare the last 100 updates before each exit, a different moment for forced and earned lessons.
- No quantity here says whether the opponent was in sight. The observation hypothesis has no direct data.
- Nothing here was corrected for multiplicity; at least 40 tests are in `hunt1_forced_vs_earned.csv`.

## Proposed registry changes (not applied)

- **RQ (new, under RQ-079):** "Why does hunt 1 passive produce forced promotions?" Source: this page. Status exploratory.
  Add: 25 of 99 lessons forced; 19 never got above 10% of the bar; KL-monitored 15 of 26 against 10 of 73; forced
  lessons returned more than earned ones; none of the hypotheses is isolated.
- **Hypotheses (proposed):** H-NEW-7 competing optimum (forced share falls under a lower `survive_tick`); H-NEW-8
  encounter rate (forced share falls under a smaller arena or larger vision radius); H-NEW-9 target-KL stop at matched
  seeds (already 5 of 8 against 1 of 8; descriptive). Each with arms H1 to H4 above.
- **Instrumentation item:** items 1 to 5 of section 5, to the owner's item 6 list.
