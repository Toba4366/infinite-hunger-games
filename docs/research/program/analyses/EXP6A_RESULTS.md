# Experiment 6A results: target-KL early stopping for cold PPO

Stage grade: **screening** (five seeds, S1). Section 1 is the pre-registered analysis of a screening stage, run by the
frozen script exactly as planned; it is the stage's confirmatory statement and nothing in it is reported as a
confirmed lever. Sections 2 and 3 are **exploratory** and are labelled so paragraph by paragraph. Written 2026-12-08
after the eleventh cell finished at 21:51.

Inputs: the frozen script [scripts/exp6a/stage_analysis.py](scripts/exp6a/stage_analysis.py) (commit a66e7b3, written
before the treatment outcomes were analysed; its [README](scripts/exp6a/README.md) explains every column) run on the
complete stage at 21:52, outputs `cells.csv`, `by_lesson.csv`, `contrasts.csv`, `summary.md`; the plan
[../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md) sections 1.2 to 1.7 and 2.1; the additions of
[../designs/EXP6_STATS_REVIEW.md](../designs/EXP6_STATS_REVIEW.md) section 5 (recorded as proposals in
[../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md), 2026-12-08); the control reuse
[../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md); the operations log [EXP6A_LOG.md](EXP6A_LOG.md);
the raw `learning.json`, `promotions/promotions.csv` and `retention/` of the fifteen run folders under `results/`. The
exploratory tables of section 2 come from a scratch script (`kl_analysis.py`, kept with the stage's scratch files,
read-only over `results/`); every number in section 1 is the frozen script's.

**In one paragraph.** Neither level of target-KL improved on the control at five seeds. `k_strong` (target 0.011)
won 2.8 fewer solo games of 75 than the control (95 percent interval -8.5 to +2.9; Holm-adjusted Welch p 0.58) and
reached the win criterion later on the restricted mean (+122 iterations); by the pre-registered rule it **fails**.
`k_mild` (0.0145) won 1.8 more (-2.9 to +6.5; Holm p 0.58), reached the criterion later (+239 iterations), and is
**inconclusive**. One run of five met the criterion in each treatment arm against two of five controls. At five seeds
the stage detects a difference of about 7 wins (7.2 at alpha 0.05 and 8.3 at the Holm level, at the observed sd
3.56), so it cannot distinguish a small effect from none; it can say that neither level produced an effect the size of
the batch-size lever. The strong arm's mechanism is visible in the ladders: it cut 59 percent of updates short, held
entropy at about half the control's, and was forced through hunt 1 passive in four of five runs and through beat 1 in
four of five, where the controls were forced through neither in four of five runs.

## 1. The pre-registered result (confirmatory analysis of a screening stage)

### 1.1 The cells

Fifteen runs: five controls (four archived 0.11.1 `batch64` cells at seeds 16, 19, 20 and 21, plus `control_s22` on
0.12.1; section 4) and ten treatment cells on 0.12.1. Every run is 150 + 3,000 iterations of cold PPO at 64 games per
update on the combat lessons, capped at 3,150, then a 75-game solo tournament against 23 voting brains and a 75-game
six-copy population tournament on the common panel (game seeds 50000 to 50074 for every run).

| Arm | Seed | Iterations | Criterion met (iteration) | Forced lessons | Final lesson | Entered beat 23 | Merit exits | Solo wins of 75 | Population rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 16 | 3,150 | no | beat 7 | beat 23 | 2,362 | 7 | 11 | 0.280 |
| control | 19 | 3,150 | no | beat 1, beat 7 | beat 23 | 2,566 | 6 | 9 | 0.200 |
| control | 20 | 1,808 | yes (1,808) | beat 3 | generalise | 1,710 | 8 | 5 | 0.240 |
| control | 21 | 2,836 | yes (2,836) | beat 23 | generalise | 1,745 | 8 | 12 | 0.280 |
| control | 22 | 3,150 | no | beat 7 | beat 23 | 2,566 | 7 | 4 | 0.213 |
| k_strong | 16 | 3,150 | no | hunt 1 passive, beat 1, beat 3 | beat 7 | never | 3 | 8 | 0.240 |
| k_strong | 19 | 3,150 | no | hunt 1 passive, beat 1 | beat 3 | never | 3 | 10 | 0.160 |
| k_strong | 20 | 3,150 | no | hunt 1 passive, beat 1 | beat 3 | never | 3 | 2 | 0.200 |
| k_strong | 21 | 3,150 | no | hunt 1 passive, beat 1 | beat 3 | never | 3 | 0 | 0.120 |
| k_strong | 22 | 2,102 | yes (2,102) | beat 23 | generalise | 1,063 | 8 | 7 | 0.227 |
| k_mild | 16 | 3,150 | no | beat 3 | generalise | 1,862 | 8 | 5 | 0.173 |
| k_mild | 19 | 2,691 | yes (2,691) | none | generalise | 2,365 | 9 | 12 | 0.307 |
| k_mild | 20 | 3,150 | no | hunt 1 passive, beat 1 | beat 23 | 2,414 | 6 | 11 | 0.213 |
| k_mild | 21 | 3,150 | no | none | generalise | 2,348 | 9 | 11 | 0.200 |
| k_mild | 22 | 3,150 | no | hunt 1 passive | beat 3 | never | 4 | 11 | 0.160 |

Arm means of solo wins: control 8.2 (sd 3.56), k_strong 5.4 (sd 4.22), k_mild 10.0 (sd 2.83); n = 5 each.
"Forced" means the 1,000-iteration patience promoted the learner without a passed confirmation batch; "merit exits"
counts lessons left by a passed batch (a run has ten lessons at most).

![solo wins by seed](figures/exp6a_wins_by_seed.png)

### 1.2 Primary outcome, competence: solo wins of 75

The pre-registered test is Welch's t per arm against the control, Holm over the two arms. The paired-by-seed
display (paired t, exact sign-flip, bootstrap over the five pairs) is shown beside it and is not a test
(STATS_REVIEW row 3); with five pairs the sign-flip p cannot go below 2/32 = 0.0625.

| | k_strong (0.011) | k_mild (0.0145) |
| --- | --- | --- |
| Control wins by seed 16, 19, 20, 21, 22 | 11, 9, 5, 12, 4 | 11, 9, 5, 12, 4 |
| Arm wins by seed | 8, 10, 2, 0, 7 | 5, 12, 11, 11, 11 |
| Paired differences by seed | -3, +1, -3, -12, +3 | -6, +3, +6, -1, +7 |
| Mean difference, arm minus control (n 5 v 5) | **-2.8** | **+1.8** |
| 95 percent t-interval of the difference | -8.52 to +2.92 | -2.93 to +6.53 |
| Hedges' g | -0.65 | +0.51 |
| Welch's t, two-sided p | 0.291 | 0.403 |
| Welch p, Holm over the two arms | **0.581** | **0.581** |
| Mann-Whitney exact p (check) | 0.310 | 0.548 |
| Paired t p / sign-flip p | 0.338 / 0.500 | 0.494 / 0.562 |
| Paired bootstrap 95 percent interval (10,000 over the five pairs) | -7.6 to +1.4 | -2.4 to +5.8 |
| Pooled 375-game rate, arm (Wilson 95 percent) | 0.072 (0.050 to 0.103) | 0.133 (0.103 to 0.171) |
| Pooled rate, control | 0.109 | 0.109 |
| Fisher's exact on the pooled counts (descriptive) | 0.098 | 0.371 |

Both intervals cover zero; the strong arm's interval also covers -5 and the mild arm's covers +5, so under the
design's item 5 the strong arm is "evidence of a negligible effect" (the design's wording for an interval that
excludes +5; this interval also reaches -8.5, so negligible or negative in plain words) and the mild arm is "no
evidence" either way. The pooled rates are a panel-level description ("on these 75 games"), not a second
test; the run is the unit (design 1.5, overdispersion).

### 1.3 Primary outcome, efficiency: samples to the win criterion

Censoring is heavy by design: 11 of 15 runs reached the 3,150 cap without the criterion, so the restricted mean at
3,150 (Kaplan-Meier) is descriptive; the power of the log-rank at a hazard ratio of 2 is 0.13 (STATS_REVIEW row 7).

| | k_strong | k_mild |
| --- | --- | --- |
| Runs meeting the criterion, arm / control | 1 of 5 / 2 of 5 | 1 of 5 / 2 of 5 |
| Iterations at the criterion | 2,102 (seed 22) | 2,691 (seed 19) |
| Restricted mean iterations to the criterion at 3,150, arm / control | 2,940 / 2,819 | 3,058 / 2,819 |
| Difference (positive is later), bootstrap 95 percent over runs | **+122** (-419 to +721) | **+239** (-184 to +776) |
| Log-rank p | 0.52 | 0.52 |
| Fisher one-sided p (arm meets it more often) | 0.917 | 0.917 |
| In training games (x 64) and steps (x about 4,700 a game) | +7,800 games, about 3.7 x 10^7 steps | +15,300 games, about 7.2 x 10^7 steps |

Neither arm reached the criterion sooner on the point estimate; both intervals cover zero.

Powered efficiency proxy, the ladder climb (iterations to enter beat 23; a run that never entered is set at 3,150 and
flagged; Welch's t, Holm over the arms) and the proposed merit-exit count (Mann-Whitney; STATS_REVIEW row 8, not
pre-registered):

| | k_strong | k_mild |
| --- | --- | --- |
| Entered beat 23, runs | 1 of 5 (four never) | 4 of 5 (one never) |
| Mean iterations to enter beat 23, arm minus control | **+543** | **+238** |
| Welch p / Holm | 0.285 / 0.570 | 0.424 / 0.570 |
| Merit exits per run, arm minus control (means 4.0, 7.2, 7.2) | **-3.2**, Mann-Whitney p 0.095 | 0.0, p 0.841 |

### 1.4 Secondary outcomes: population rate and wall clock

| | k_strong | k_mild |
| --- | --- | --- |
| Population rate, arm mean minus control mean (0.189, 0.211 against 0.243) | -0.053, Mann-Whitney p 0.151 | -0.032, p 0.310 |
| Hours, seed-22 pair only (arm cell minus `control_s22` 2.38 h) | -0.49 h (1.89 h) | -0.78 h (1.60 h) |
| Hours, arm mean over five cells (descriptive; no control mean exists, condition 1) | 1.78 h | 2.17 h |
| Hours to the criterion, the one run that met it | 1.89 h | 1.78 h |

Wall clock is compared against `control_s22` only (section 4); the archived controls' hours are blanked. The figures
are perturbed: `control_s22` shared the CPU with parallel agents until 01:00 and `k_strong_s16` with the 0.12.2 lane
tests (niced) from 02:10 to 03:40 ([EXP6A_LOG.md](EXP6A_LOG.md)). Because every arm plays 64 games an update and the
update is 0.3 percent of an iteration, hours track iterations and the lesson reached (later lessons field more
tributes and cost more a game), not the lever (design 1.3).

### 1.5 The verdict rule applied

Design 1.7, with the reading recorded in RESEARCH_DECISIONS.md 2026-12-08: an arm **beats the control** when the
Holm-adjusted Welch p is below 0.05, the win difference is at least +5 and the restricted mean criterion time is not
worse; it **fails** when the 95 percent interval of the win difference lies wholly below +5; anything else is
**inconclusive**.

| Arm | Win difference | Interval | Holm p | Restricted mean difference | Verdict |
| --- | --- | --- | --- | --- | --- |
| k_strong (0.011) | -2.8 | -8.52 to +2.92 (upper bound below +5) | 0.581 | +122 | **fails** |
| k_mild (0.0145) | +1.8 | -2.93 to +6.53 (upper bound above +5) | 0.581 | +239 | **inconclusive** |

Plainly: neither level of target-KL improved on the four unconditional passes at five seeds, on competence or on
samples to the criterion. The stage was sized to rank levers, not to confirm one: at the observed control sd of 3.56
it detects about 7 wins (7.2 at alpha 0.05, 8.3 at the Holm level; STATS_REVIEW 1.2), and an observed difference of
0 to 6 wins is inconclusive by construction (row 5). The mild arm's +1.8 is such a difference: the data are
consistent with a small gain, with nothing, and with a small loss.

Variance re-estimate (design rule 4): control solo-win sd 3.56 over five runs; pooled within-arm residual sd 3.58
over fifteen runs (12 df). Both are under the 4.0 that would escalate 6D's seed count.

Dependence (STATS_REVIEW 2.1, row 15): the control arm of 6A, 6B and 6C is one set of five runs, so the three stages'
primary contrasts are correlated about 0.5 through it. A low control draw raises all six treatment contrasts together.
The control's five values are shown beside each arm's five above so the reader can see which way this stage's draw
went (the control's 8.2 is a touch below the design's planning mean of 9.25 over the four archived cells, because
`control_s22` scored 4).

## 2. The KL mechanism (exploratory)

Every statement in this section is descriptive, made after the outcomes were seen, over ten treatment runs and five
controls. The KL diagnostic is treatment-only by construction: the control writes NaN to `extra_kl`
(CONTROL_REUSE condition 5), so no KL number below involves a control run. Where a control comparison is drawn it is
over entropy, the validation window, the ledgers or the retention matrices, which every run records.

### 2.1 What the diagnostics measure

`extra_kl` is the k3 estimate of the KL between the policy that collected the batch and the policy after the **last
pass taken**, over the whole batch (`hunger_games/training/ppo.py`, `_batch_kl`). The check runs after each of the
four passes; when the estimate exceeds the target, `extra_early_stopped` is set and the remaining passes are skipped.
Two consequences for reading the numbers:

- The frozen script's "early-stop share" (`extra_early_stopped` mean; 0.62 to 0.87 of updates in the strong arm, 0.40
  to 0.58 in the mild) counts an update as stopped when the estimate crossed the target after **any** pass, including
  the fourth, where nothing was skipped. The share of updates that actually lost a pass (`extra_update_epochs` under 4)
  is lower: **0.59** pooled over the strong arm's 14,702 updates and **0.35** over the mild arm's 15,291. Passes
  completed per update: strong 1, 2, 3, 4 in shares 0.31, 0.15, 0.14, 0.41; mild 0.19, 0.08, 0.08, 0.65. The mild arm
  took one pass in 19 percent of updates, that is, it behaved as "REINFORCE with GAE and a clip" (design 2.1,
  alternative b) one update in five; the strong arm did so one update in three.
- Because the KL is read after the stop, the treatment arms' KL medians sit at the target by construction (strong
  0.0115 to 0.0131 by lesson against a target of 0.011; mild 0.0126 to 0.0152 against 0.0145). The informative
  quantity is therefore not the KL level but **how often the target bit, by lesson**, and the right tail (p90), which
  the stop cannot cap because a single pass can overshoot.

### 2.2 KL by lesson, both arms

Pooled update rows per arm and lesson; `n` is updates, `runs` is how many of the five runs reached the lesson.
(`kl_by_lesson.csv` in the scratch folder.)

| Lesson | k_strong n (runs) | median | p90 | skip share | passes | k_mild n (runs) | median | p90 | skip share | passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| survive | 1,187 (5) | 0.0131 | 0.0314 | 0.68 | 2.33 | 1,648 (5) | 0.0152 | 0.0343 | 0.49 | 2.75 |
| survive the rules | 1,736 (5) | 0.0124 | 0.0421 | 0.57 | 2.55 | 528 (5) | 0.0146 | 0.0618 | 0.45 | 2.79 |
| hunt 1 passive | 4,279 (5) | 0.0118 | 0.0168 | 0.56 | 2.70 | 3,201 (5) | 0.0144 | 0.0198 | 0.41 | 3.02 |
| hunt 1 aggressive | 25 (5) | 0.0089 | 0.0152 | 0.28 | 3.36 | 25 (5) | 0.0094 | 0.0136 | 0.04 | 3.96 |
| beat 1 | 4,397 (5) | 0.0115 | 0.0144 | 0.52 | 2.90 | 3,159 (5) | 0.0126 | 0.0165 | 0.20 | 3.54 |
| beat 3 | 1,931 (5) | 0.0119 | 0.0152 | 0.67 | 2.49 | 2,130 (5) | 0.0139 | 0.0168 | 0.27 | 3.44 |
| beat 7 | 61 (2) | 0.0118 | 0.0132 | 0.64 | 2.62 | 1,305 (4) | 0.0145 | 0.0167 | 0.30 | 3.39 |
| beat 11 | 47 (1) | 0.0127 | 0.0161 | 0.77 | 2.49 | 143 (4) | 0.0150 | 0.0172 | 0.45 | 3.08 |
| beat 23 | 1,000 (1) | 0.0121 | 0.0151 | 0.82 | 2.19 | 1,842 (4) | 0.0149 | 0.0175 | 0.45 | 3.00 |
| generalise | 39 (1) | 0.0121 | 0.0137 | 0.74 | 2.51 | 1,310 (3) | 0.0147 | 0.0169 | 0.36 | 3.25 |

![KL by lesson](figures/exp6a_kl_by_lesson.png)

Reading: the right tail is a property of the first two lessons. On survive and survive the rules one update in ten
moved the policy by 0.03 to 0.06 in one pass (p90), two to four times the target; from hunt 1 passive onward p90 is
within 1.1 to 1.5 times the target in both arms. The mild arm's p90 on survive the rules (0.062) is the largest in the
stage. The two "hunt 1 aggressive" rows are five updates a run (the lesson is passed at once by every run in every
arm) and carry no weight.

### 2.3 The ten updates after a promotion against later

The question was whether a promotion, which changes the field and the reward, produces a burst of large updates that
the target would catch. It does not, in these runs. Pooling update rows: strong arm first ten updates of a lesson
median KL 0.0117 (320 rows), later 0.0118 (14,382); mild 0.0137 (395) against 0.0142 (14,896). Paired within each
run and lesson (first-ten median minus later median), the differences are small and slightly negative: strong median
-0.0002 over 27 run-lessons (Wilcoxon p 0.12); mild -0.0002 over 33 (p 0.005). The stop fired a little **less**
often in the first ten updates (the `extra_early_stopped` flag of 2.1: strong 0.68 against 0.71, mild 0.39 against
0.47; on the stricter lost-a-pass count, strong 0.58 against 0.59 and mild 0.25 against 0.35). The frozen
`by_lesson.csv` shows
the one exception: on entering hunt 1 passive the strong arm's first-ten KL was 0.0056 to 0.0070 at seeds 19, 20 and
21, half the target, so the policy barely moved at entry, and those three runs then sat on that lesson for the full
1,000-iteration patience.

### 2.4 How often the target bit, by lesson and arm

The table in 2.2 and the figure below give the skip share and the passes completed. Summary: the strong arm skipped a
pass in 0.52 to 0.68 of updates on the lessons every run reached (survive through beat 3, leaving aside the five-update hunt 1 aggressive rung), rising to 0.74 to 0.82 on
beat 11 to generalise in the one run that got there; the mild arm skipped 0.41 to 0.49 on the first three lessons,
fell to **0.20 on beat 1 and 0.27 on beat 3**, and rose again to 0.45 on beat 11 and beat 23. Passes completed per
update by lesson, hunt 1 aggressive aside: strong 2.19 to 2.90 (per run 2.46 to 2.89), mild 2.75 to 3.54 (per run 2.77 to 3.47), against the
control's 4 everywhere.

![early stop by lesson](figures/exp6a_early_stop_by_lesson.png)

### 2.5 Relation to progression

Forced promotions (patience exits) per lesson, summed over the five ledgers of each arm, with the number of runs that
entered the lesson in brackets (`promotions/promotions.csv` of each folder):

| Arm | hunt 1 passive | beat 1 | beat 3 | beat 7 | beat 23 | Total forced | Merit exits, mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| control | 0 (5) | 1 (5) | 1 (5) | 3 (5) | 1 (5) | 6 | 7.2 |
| k_strong | **4** (5) | **4** (5) | 1 (5) | 0 (2) | 1 (1) | 10 | 4.0 |
| k_mild | 2 (5) | 1 (5) | 1 (5) | 0 (4) | 0 (4) | 4 | 7.2 |

The strong arm was forced through hunt 1 passive in **four of five** runs (seeds 16, 19, 20, 21; seed 22 passed it by
merit at 279 iterations) and through beat 1 in the same four, against the controls' zero and one. The brief for this
page said five of five; the ledgers say four. Those four runs spent 2,000 iterations on two lessons the controls
cleared in a median of 421 and 499, entered beat 3 at 2,094 to 3,140 (controls: 552 to 1,430) and never reached beat
7 except seed 16, at 3,094. The fifth strong run (seed 22) climbed faster than any control: beat 23 at 1,063 against
the controls' 1,710 to 2,566, criterion at 2,102. The mild arm's ledgers look like the controls' (two forced on hunt
1 passive, one on beat 1, none on beat 7 or beat 23; two runs forced nowhere), with a later median entry to beat 1
(1,292 against 601) that comes from two slow starts (seeds 19 and 22 spent 326 and 764 iterations on survive).

![ladder](figures/exp6a_ladder.png)

The design's H2 expected fewer forced promotions on beat 7 and beat 23 in the treatment arms. On those two lessons the
counts are control 4, strong 1, mild 0, but the strong arm reached beat 7 in two runs and beat 23 in one, so the
comparison is between five controls and one to four treatment runs and says nothing about the lever; the mild arm's
zero of four on beat 23 against the control's one of five is one event.

### 2.6 Relation to stability

Entropy (nats, mean over the updates of a lesson, median over the runs that spent at least 20 updates there) and the
within-lesson standard deviation of the six-game validation win rate (`val_win_rate`, median over runs), each arm
against the control by Mann-Whitney over runs where both sides have at least three:

| Lesson | Entropy: control / k_strong / k_mild | MW p (strong, mild) | Validation sd: control / k_strong / k_mild | MW p (strong, mild) |
| --- | --- | --- | --- | --- |
| survive | 1.83 / 1.39 / 0.95 | 0.056, 0.016 | 0.362 / 0.323 / 0.307 | 0.095, 0.008 |
| hunt 1 passive | 1.07 / 0.43 / 0.72 | 0.016, 0.151 | 0.248 / 0.228 / 0.248 | 0.151, 1.00 |
| beat 1 | 0.67 / 0.42 / 0.54 | 0.056, 0.095 | 0.211 / 0.209 / 0.209 | 0.69, 0.55 |
| beat 3 | 0.73 / 0.47 / 0.63 | 0.29, 0.095 | 0.189 / 0.188 / 0.198 | 0.90, 0.69 |
| beat 7 | 0.81 / 0.45 (1 run) / 0.70 | -, 0.39 | 0.168 / 0.150 / 0.172 | -, 0.79 |
| beat 23 | 0.85 / 0.75 (1 run) / 0.72 | -, 0.036 | 0.132 / 0.135 / 0.145 | -, 0.036 |

Final entropy at the last update: control 0.81 to 0.87 at every seed; strong 0.40 to 0.45 at the four stalled seeds
and 0.78 at seed 22; mild 0.73 to 0.79 at four seeds and 0.49 at the stalled seed 22. The direction is the opposite
of H2's "lower entropy collapse": the arms that took fewer passes ended with **lower** entropy, not higher, and the
runs that stalled on hunt 1 passive and beat 1 are the ones whose entropy fell to about 0.4 to 0.5. Whether the stop
caused the collapse or the stalled lessons did (a learner that sits 1,000 updates on a lesson it cannot pass keeps
sharpening whatever it does) cannot be told apart here; the stalled runs are in the strong arm in four cases and the
mild arm in one. The validation-window variance within a lesson is the same across arms from hunt 1 passive onward
(differences under 0.02 at p above 0.15, except beat 23 at three mild runs against five controls); it is the lesson's
field size that sets it, not the lever.

![entropy](figures/exp6a_entropy.png)

### 2.7 Relation to samples consumed

Every arm consumes the same games per update, so samples differ only through the lesson reached per iteration
(section 2.5, the ladder figure) and the criterion time (section 1.3). Gradient passes per sample is where the arms
differ: summed `extra_update_epochs` over a run, the strong arm took 5,224 to 9,095 passes (2.46 to 2.89 an update;
seed 22's 5,224 over 2,102 updates) and the mild arm 8,615 to 10,945 (2.77 to 3.47), against the control's 12,600 at
the cap (4 an update) or 7,232 and 11,344 at seeds 20 and 21. Per training game the strong arm did 34 percent less
gradient work than the control and the mild arm 20 percent less, and neither climbed faster for it. Median iterations
to enter each lesson over the runs that entered it: beat 1 at 601 (control), 1,544 (strong), 1,292 (mild); beat 3 at
1,274, 2,544, 1,632; beat 23 at 2,362 (5 runs), 1,063 (1 run), 2,357 (4 runs).

### 2.8 Relation to final performance

Over the ten treatment runs, Spearman's correlation of the run's early-stop share with solo wins is -0.51 (p 0.13),
with the population rate -0.04 (p 0.91), with the iteration of entering beat 23 +0.32 (p 0.37) and with merit exits
-0.66 (p 0.04). The share is partly the arm (strong runs stop more), so this is the arm contrast restated at n 10, not
an independent dose-response; the one strong run that stopped most (seed 22, share 0.86) is also the one that climbed
fastest, which is why the correlation with the ladder is weak. Solo and population rates agree in direction (strong
below the control on both, mild above on solo and below on population), and no run of any arm has a population rate
above the control's best 0.28 except `k_mild_s19` at 0.307.

### 2.9 Does a fixed threshold act differently by lesson?

Yes, descriptively, and in the way the design's limitation paragraph predicted. The pilot's percentiles (0.0108,
0.0125, 0.0144 at the 25th, 50th and 75th; F-077) came from 300 updates on survive, survive the rules and hunt 1
passive. On those lessons the mild target, meant to stop one update in four, skipped a pass in 0.41 to 0.49 of
updates, and the strong target, meant to stop three in four, skipped in 0.56 to 0.68. On beat 1 and beat 3 the same
mild target skipped in only 0.20 and 0.27, so the policy's natural four-pass movement is smaller there (the mild arm's
beat 1 median 0.0126 is mostly unstopped updates and is the best estimate of that lesson's natural scale), and on beat
11 to beat 23 it rose back to 0.45, where the field has 11 to 23 opponents and the batch's states are more varied. A
single number therefore stops a different fraction of the work on each rung: about half on the survival lessons, a
fifth to a quarter on the first combat lessons, half again on the large fields. The two targets were 32 percent apart
and produced skip shares 0.24 apart on average; the lessons move the share by as much as the level does.

## 3. The window against the batch, H-083 (exploratory secondary, registered during 6A)

STATS_REVIEW row 12: at every confirmation-batch row, the validation window's judged value minus the batch's share
(the batch's `wins` is already a share on survive and survive the rules and is divided by `games` elsewhere); median
per run and lesson, from the frozen `by_lesson.csv`; Mann-Whitney over runs per lesson, each arm against the control.

| Lesson | Gap, control (runs) | k_strong (runs), MW p | k_mild (runs), MW p |
| --- | --- | --- | --- |
| survive | 0.128 (5) | 0.249 (5), 0.056 | 0.512 (5), 0.008 |
| survive the rules | 0.041 (5) | 0.169 (5), 0.55 | 0.016 (5), 0.69 |
| hunt 1 passive | 0.151 (5) | 0.120 (1), - | 0.150 (3), 1.00 |
| hunt 1 aggressive | -0.033 (5) | -0.029 (5), 0.55 | 0.071 (5), 0.55 |
| beat 1 | 0.200 (5) | 0.333 (5), 0.075 | 0.217 (5), 0.53 |
| beat 3 | 0.283 (5) | 0.283 (4), 0.90 | 0.217 (5), 0.22 |
| beat 7 | 0.225 (5) | 0.025 (2), - | 0.225 (4), 0.90 |
| beat 11 | 0.167 (5) | 0.300 (1), - | 0.042 (4), 0.41 |
| beat 23 | 0.225 (5) | 0.217 (1), - | 0.158 (4), 0.18 |
| all lessons pooled, median | 0.153 (45 run-lessons) | 0.217 (29) | 0.183 (40) |

![window against batch](figures/exp6a_window_batch_gap.png)

The gap the retrospective found (the window over-reads the fresh batch on every lesson but hunt 1 aggressive) is
present in all three arms and is not removed by taking fewer passes. The one lesson where the arms differ is survive:
the treatment runs that spent long on it (mild seeds 19, 20, 22 at 272 to 764 iterations; strong 19, 21 at 349 and
453) accumulated many low-share batches against a window that stayed above 0.95, which is the running-maximum
mechanism H-083 names, seen in runs that trigger more batches. It is a comparison of 5 against 5 at one lesson among
nine, after the fact; it motivates H-083's replay test and decides nothing.

Row 13 (H-084, proposed): over the fifteen runs, Spearman of solo wins with `skill_at_exit` on beat 1 is 0.52
(p 0.05) and on beat 3 0.39 (p 0.15). The batch-share twin as row 13 words it, the **best** confirmation-batch share
on the lesson (the maximum of `extra_confirmation.wins / games` over the run's batches there): beat 1, 0.32 (p 0.25,
15 runs); beat 3, 0.21 (p 0.48, 14 runs; `k_strong_s21` entered beat 3 at 3,140 and triggered no batch). The frozen
`by_lesson.csv`'s median batch share gives 0.17 (p 0.55) on beat 1 and, with the missing run counted as 0, 0.43
(p 0.11) on beat 3 (0.30, p 0.30 over the 14 runs that have one). The design says these are pooled with 6B and 6C
before anything is read from them.

## 4. The control reuse, the replay, and the versions

Condition 3 of [../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md), stated as required: the control
arm is four 0.11.1 runs plus one 0.12.1 run; the reproduction evidence is one seed, 300 of 3,150 iterations, learning
rows and confirmation batches on the first three lessons, equal on 25 keys (F-077); the tournament replay of
condition 2; the control's outcomes were known when the arms were frozen.

- **Condition 1, wall clock.** No hours figure on this page compares an arm with the archived cells. Hours are given
  against `control_s22` only (section 1.4), the archived controls' hours are blank in `cells.csv`, and the CPU sharing
  during the first two cells is stated.
- **Condition 2, replay.** Discharged 2026-12-08 22:05, after the last cell. The four archived champions' solo and
  population tournaments were replayed through the 0.12.1 path (`experiments/tournament_from_champions.py`) on
  scratch copies of the folders, never on `results/`. All four match the archived values exactly: solo 0.1467, 0.12,
  0.0667, 0.16; population 0.28, 0.20, 0.24, 0.28; criterion iterations NaN, NaN, 1,808, 2,836 (scratch
  `exp6a/replay/replay_comparison.csv`, four of four `True` on every column).
- **Condition 5.** The archived rows carry no `extra_kl`, `extra_update_epochs` or `extra_early_stopped`; no
  control-arm statistic reads them.
- **Version.** Every new cell ran on release 0.12.1 (`git describe` v0.12.1-3 to v0.12.1-13). The eleven
  `complete.json` files record nine distinct HEAD commits at finish (5989356 through da17470; `control_s22` and
  `k_strong_s16` share 5989356, `k_strong_s19` and `k_strong_s20` share c6a70a3), and the eleven `config.json`
  `code.commit` fields ten distinct commits at launch (02d787b through 216d433), because program documents were
  committed while the stage ran. `git diff --stat 02d787b..da17470 -- hunger_games experiments` is empty: every one
  of the ten commits in that range touches `docs/` only, so the committed code was the same for all eleven. Two
  launches, `k_strong_s19` and `k_strong_s21`, carry a `-dirty` suffix in `config.json` (`dirty: True` in the
  ledger): the working tree had uncommitted changes to tracked files when they started. The diff cannot say what
  those were; that every commit before and after them is docs-only is consistent with the program documents being
  edited, not proof. The manifest was frozen by its hash on commit 02d787b.

## 5. Limitations

1. **Five seeds.** The detectable difference is about 7 wins of 75 (STATS_REVIEW 1.2). "Fails" for the strong arm
   means its interval lies below the +5 threshold, not that it is proven harmful; the arm's -2.8 has an interval from
   -8.5 to +2.9. The mild arm's "inconclusive" is the design's honest label for +1.8 at this n.
2. **Shared controls.** The same five control runs serve 6B and 6C; the stages are not independent replications and
   no family-wise claim is made across them (section 1.5, dependence).
3. **Treatment outcome visible when the script was finalised.** `k_strong_s16`'s raw outcome (8 of 75) had been logged
   when the frozen script was written and reviewed; the one interpretive choice, the reading of the fail rule, is
   recorded in the script README and RESEARCH_DECISIONS.md and is the owner's to confirm. No rule was changed after
   the remaining nine treatment outcomes were seen; the script was not edited after commit a66e7b3.
4. **CPU sharing.** `control_s22` and `k_strong_s16` shared the machine with other work; wall clock is a secondary
   outcome and iterations and tournament results are unaffected by it (the runs are deterministic in their seeds).
5. **The KL diagnostic is censored by the device it measures** (section 2.1): the arms' KL levels say little, and the
   control has no KL at all, so the natural per-lesson KL scale of an unstopped four-pass update is known only from the
   pilot's 300 updates on the first three lessons and, indirectly, from the mild arm's beat 1 rows.
6. **Exploratory sections** (2 and 3) were written after the outcomes were seen, test many lessons and arms, and carry
   no correction; a p below 0.05 there is a lead for a pre-registered test, not a result.
7. **Four control cells are 0.11.1 runs**, under the conditions above; the wall-clock and KL columns of those runs do
   not exist.

## 6. What changes, and what is proposed (nothing below is applied by this page)

### 6.1 Registered hypotheses touched by 6A

The frozen manifest's `questions` are RQ-048 and RQ-007; the registry entry adds RQ-057 and RQ-054. The hypotheses
registered under those questions in [../HYPOTHESES.yaml](../HYPOTHESES.yaml) that 6A bears on:

| Id | Statement (short) | Current status | Proposed status after 6A |
| --- | --- | --- | --- |
| H-080 (RQ-057) | Target-KL early stopping and learning-rate schedules improve sample efficiency or stability for cold PPO | untested | **the target-KL half: not supported at screening grade** (neither level improved samples to the criterion, solo wins or the ladder at five seeds; the strong level stalled four of five runs); the schedules half stays untested until 6B. Propose splitting the entry so each lever carries its own status |
| H-068, H-069 (RQ-048) | the batch-size hypotheses | supported, not_supported | unchanged; 6A adds five 64-game cold PPO controls' worth of data, nothing on the batch |
| H-083 (RQ-053) | the window-to-batch gap is a running-maximum effect and persists under rotation | proposed | unchanged; section 3 adds fifteen runs in which the gap persists in every arm and is largest where runs trigger many batches on survive (exploratory, consistent, not a test) |
| H-084 (RQ-047) | `skill_at_exit` predicts wins better than the exit type | proposed | unchanged; pooled with 6B and 6C per the design (section 3, row 13 numbers) |
| H-085 (RQ-050) | behavioural kind is set by learner trajectories per update | proposed | unchanged; 6A's ten new 64-game champions are available for the vectors it needs |

The design's own H1 (a target that stops a minority of updates reduces samples to the criterion without lowering
solo wins) and H2 (lower entropy collapse and fewer forced promotions on beat 7 and beat 23) are stated in
EXP6_DESIGN.md 2.1 and were not entered in HYPOTHESES.yaml as separate ids. Proposed, if they are entered: H1 not
supported at screening grade (the "minority" arm, k_mild, stopped 35 percent of updates and reached the criterion
later, +239 iterations, with +1.8 wins inside an interval covering zero); H2 not supported and in part reversed (the
treatment arms ended with lower entropy, not higher; the forced-promotion comparison on beat 7 and beat 23 is not
available because the strong arm rarely reached them). Of the design's alternatives, (b), "a target that fires often
reduces the update toward one pass and learns slower per game", matches the strong arm's ladders; (a), "the target
rarely fires", is ruled out (it fired in 35 to 59 percent of updates); (c), "ladder but not tournament", did not occur.

### 6.2 Proposed FINDINGS entry

To be added by the lead after the cross-check, under domain B, as the next id:

> ### F-078 Target-KL early stopping at the pilot's 25th and 75th percentiles did not improve the 64-game cold PPO learner at five seeds; the strong level stalled the ladder
> - Type: measurement. Grade: supported as a screening null (one experiment, five training seeds per arm, pre-registered
>   analysis; it bounds the effect above by about +3 to +6 wins and does not show the effect is zero).
> - Experiment 6A (`experiments/manifests/exp6a_target_kl.yaml`, commit 02d787b, release 0.12.1; ledger
>   `results/exp6a_target_kl.ledger.json`); folders `results/k_strong_s{16,19,20,21,22}_*`, `results/k_mild_s{16,19,20,21,22}_*`,
>   `results/control_s22_20261207_233152` and the archived `results/batch64_s{16,19,20,21}_*`; analysis
>   `docs/research/program/analyses/scripts/exp6a/stage_analysis.py` (a66e7b3) and `analyses/EXP6A_RESULTS.md`.
> - Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); k_strong (target 0.011) 8, 10, 2, 0, 7
>   (5.4), difference -2.8, 95 percent interval -8.5 to +2.9, Holm-adjusted Welch p 0.58, verdict "fails"; k_mild
>   (0.0145) 5, 12, 11, 11, 11 (10.0), +1.8, -2.9 to +6.5, Holm p 0.58, "inconclusive". Criterion met: 2 of 5 controls,
>   1 of 5 in each arm; restricted mean iterations to the criterion at 3,150: 2,819 control, 2,940 strong (+122,
>   bootstrap -419 to +721), 3,058 mild (+239, -184 to +776). Iterations to enter beat 23: +543 (strong, four of five
>   never) and +238 (mild), Holm p 0.57. Population rate: 0.243 control, 0.189 strong, 0.211 mild. The strong arm was
>   forced through hunt 1 passive and beat 1 in four of five runs (controls 0 and 1 of 5), skipped a pass in 59 percent of
>   updates (mild 35 percent) and ended at entropy 0.40 to 0.45 in those four runs against the control's 0.81 to 0.87.
> - Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules, seeds 16 to 22, 3,150 iterations.
> - Limitations: five seeds detect about 7 wins, so a gain of a few wins is neither shown nor excluded; the control arm
>   is shared with 6B and 6C; four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the
>   KL percentiles that set the levels came from the first three lessons, and a fixed target stops a different share of
>   updates on each lesson (0.20 to 0.68 on the lessons every run reached; 0.82 in the one strong run on beat 23).
> - Reading: the clipped objective with four passes is not leaving a sample-efficiency gain on the table that a fixed
>   KL stop recovers; a stop that bites on most updates costs ladder progress. The lesson dependence of the stop share is
>   the finding the design said to record, and it motivates the registered follow-up on adaptive or lesson-dependent
>   targets, which is not scheduled.
> - Bears on: RQ-057, RQ-048, RQ-007; H-080 (target-KL half), H-083 (consistent, exploratory).

### 6.3 Consequence for 6D's selection rule

[../designs/EXP6_DE_PLAN.md](../designs/EXP6_DE_PLAN.md) section 1 picks A\* on the point estimate: the level with the
higher mean solo wins over S1, provided it is strictly above the control's 8.2; a stage where neither level exceeds
8.2 is null and 6D has no target-KL factor. The inputs from this stage are k_strong 5.4 and k_mild 10.0. Read
literally, the rule names **k_mild as A\*** (10.0 is above 8.2) even though its verdict is inconclusive and its
restricted mean criterion time is worse than the control's by 239 iterations; the plan anticipates exactly that case
("a level that ranks above the control on wins and below it on the criterion time is still chosen; the decision entry
says so when it happens") and the statistics review warns that under the null some arm of a two-arm stage passes the
8.2 proviso with probability 0.67 (row 14). The brief for this page framed 6A as a null stage giving A\* = control;
that is not what the registered rule yields on these numbers. The decision is made once, after 6C, by the lead, and
written to RESEARCH_DECISIONS.md before any S2 cell; the options on the table are (i) apply the rule as written and
carry k_mild into 6D's 2 x 2, where eight seeds a cell and sixteen runs a main effect detect about 3.6 wins at
alpha 0.05 and 4.3 at the Holm level (EXP6_DE_PLAN.md section 0 at sd 3.56; the design's 3.2 was at sd 3.1), or (ii)
treat the rule's proviso as too weak after a "fails" and an "inconclusive" and declare 6A null, which is a change to a
registered rule after the data were seen and therefore the owner's call. This page recommends neither; it records
that the choice exists and what each costs (EXP6_DE_PLAN.md's table: 32 cells and 128 h cap with both factors, 16
cells and 64 h with one).

### 6.4 Registered follow-ups, listed and not added anywhere

- Whether an adaptive or lesson-dependent target-KL threshold improves on the fixed one
  ([../OPEN_QUESTIONS.md](../OPEN_QUESTIONS.md), "Raised by the 2026-12-07 reviews"; source
  [../LITERATURE_REVIEW_ADDENDUM.md](../LITERATURE_REVIEW_ADDENDUM.md) section 1, which finds the published adaptive
  device moves a penalty coefficient against a fixed target and no cross-task rule for the target's level).
- EXP6_DESIGN.md 2.1, Limitations: "one fixed target behaves differently along the ladder. That is a finding to
  record, not a reason to vary the target by lesson within this stage." Section 2.9 records it.
- The design's section 2.1 alternative (b) names the one-pass regime; H-080's schedule half (6B) and the lesson-reset
  schedule (6C) are the registered next levers and are not affected by this result.
- The roadmap's v0.15.x curriculum line ("adaptive promotion, stage-specific margins") is the place such a lever
  would be scheduled; nothing is scheduled by this page.

## 7. Machine-hours

Eleven new cells, **22.33 h** in all by the ledger's `hours_used` (mean 2.03 h a cell; range 1.62 to 2.65 whole-cell;
`cells.csv` carries training hours only, 1.60 to 2.64), 2026-12-07 23:31 to 2026-12-08 21:51
with no failure, stall or retry. The manifest estimated 49.5 h (eleven cells at 4.5 h, the archived 64-game cells'
own hours before the 0.12.0 speedup); the stage used 45 percent of it. Plan A ([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md)
3.1) carried 6A at 40 h cap and 35 h expected plus 4.0 h for the seed-22 control, 44 h cap in all; the stage used
51 percent of that cap. Against the 296 h authorisation, pilot plus 6A stand at 22.97 h. The four archived controls
cost nothing here. The replay of condition 2 (4 x 150 games) and the analysis scripts ran in minutes and are not
counted.

## Files

Frozen outputs (scratch `exp6a/final/`): `cells.csv`, `by_lesson.csv`, `contrasts.csv`, `summary.md`,
`wins_by_seed.png` (copied to `figures/exp6a_wins_by_seed.png`). Exploratory tables (scratch `exp6a/writeup/`):
`kl_by_lesson.csv`, `epochs_distribution.csv`, `kl_first10_vs_later.csv`, `kl_first10_paired.csv`,
`stop_first10_vs_later.csv`, `lesson_entry.csv`, `forced_by_lesson.csv`, `reached_by_lesson.csv`,
`stability_by_lesson.csv`, `stability_mw.csv`, `entropy_final.csv`, `gradient_passes.csv`,
`stop_share_vs_outcomes.csv`, `gap_by_lesson.csv`, `gap_mw.csv`, `gap_overall.csv`, produced by `kl_analysis.py`.
Figures: `figures/exp6a_kl_by_lesson.png`, `exp6a_early_stop_by_lesson.png`, `exp6a_ladder.png`,
`exp6a_entropy.png`, `exp6a_window_batch_gap.png`, `exp6a_wins_by_seed.png`.

## Review

2026-12-08, independent reviewer (fact cross-check; no training, no benchmark, `results/` read-only, git state
untouched). **Verdict: the page stands. Section 1 is confirmed exactly; one high and three medium fixes were
applied to sections 1.2, 3, 4 and 6.3, none of which changes a verdict, a number in section 1, or the reading of
the selection rule.**

What was recomputed and found to match:

- The frozen script. The committed `scripts/exp6a/stage_analysis.py` is byte-identical to a66e7b3 (`git log` shows
  no later commit touching it); re-run read-only over `results/` into a scratch folder, it reproduced `cells.csv`,
  `contrasts.csv` and `by_lesson.csv` byte for byte. The scratch folder's loose `stage_analysis.py` (2026-12-07
  23:39) is an earlier draft and is not what produced `final/`.
- Section 1 against those outputs: every cell row of 1.1, the means 8.2, 5.4, 10.0 and sds 3.56, 4.22, 2.83, the
  pooled residual sd 3.58 (12 df), every entry of the 1.2, 1.3 and 1.4 tables, the verdicts `fails` and
  `inconclusive` as `contrasts.csv` states them, the rule as EXP6_DESIGN.md 1.7 fixes it and as RESEARCH_DECISIONS.md
  2026-12-08 reads the fail clause (`win_ci_hi < 5`), the 7.2 and 8.3 detectable differences (STATS_REVIEW 1.2 at
  sd 3.56), the planning mean 9.25, and 11 of 15 censored.
- The fifteen run folders: solo wins (`tournament_win_rate` x 75), population rates, iterations, criterion, forced
  lessons (`exit == patience`), merit exits and beat 23 entries from `results.csv` and `promotions/promotions.csv`
  all match 1.1 and 2.5; the control medians 421 and 499 iterations on hunt 1 passive and beat 1 match.
- Section 2 from the learning rows: 14,702 and 15,291 updates; lost-a-pass shares 0.591 and 0.348; pass shares
  0.305/0.151/0.135/0.409 and 0.187/0.078/0.083/0.652; the whole of table 2.2; first-ten against later medians
  (0.0117 against 0.0118 over 320 and 14,382 rows; 0.0137 against 0.0142 over 395 and 14,896), Wilcoxon p 0.117
  over 27 and 0.005 over 33 run-lessons; the 2.6 entropy and validation-sd tables and their Mann-Whitney p values;
  final entropies; passes per run 5,224 to 9,095 and 8,615 to 10,945; 33.8 and 20.0 percent fewer passes per
  update; Spearman -0.51 (p 0.13), -0.04, +0.32, -0.66 (p 0.04); the 2.7 entry medians.
- Section 3 from `by_lesson.csv`: pooled gap medians 0.153, 0.217, 0.183 over 45, 29, 40 run-lessons; every
  per-lesson row; survive mild 0.512 against 0.128, Mann-Whitney p 0.008; `skill_at_exit` Spearman 0.52 (p 0.048)
  and 0.39 (p 0.15).
- Section 4: `replay_comparison.csv` is four of four `True` on every column with the stated values; CONTROL_REUSE
  conditions 1 to 3 are each discharged on the page as written.
- Section 6: H-080 `untested`, H-083 to H-085 `proposed`, H-068 `supported`, H-069 `not_supported` in
  HYPOTHESES.yaml; the registry entry `serves` RQ-057, RQ-048, RQ-054 and the manifest RQ-048, RQ-007; the DE_PLAN
  quotation ("still chosen; the decision entry says so when it happens") and STATS_REVIEW row 14's 0.67 are verbatim.
- Section 7: the ledger's `hours_used` is 22.327; the eleven cells' whole-cell hours sum to the same; 0.64 + 22.33
  = 22.97; COMPUTE_BUDGET.md 3.1 gives 40 h cap and 35 h expected for 6A plus 4.0 h cap for the seed-22 control,
  and 6.1 records the same 22.33 h and 45 percent.

Fixes applied:

- **High, section 4 "Version".** The page said the eleven `complete.json` files record eleven different HEAD
  commits. They record nine distinct commits at finish; the `config.json` `code.commit` fields record ten distinct
  commits at launch (02d787b through 216d433), and two of them (`k_strong_s19`, `k_strong_s21`) carry `-dirty`,
  with `dirty: True` in the ledger. The code-diff claim was widened to the whole range (`02d787b..da17470`, empty
  under `hunger_games/` and `experiments/`; all ten commits touch `docs/` only) and the dirty launches are stated as
  a caveat the diff cannot close.
- **Medium, section 3 row 13.** The figures labelled "best batch share" (0.17, 0.43) were the median batch share of
  `by_lesson.csv`, the beat 3 one with a run that triggered no batch counted as 0. The best-batch-share Spearman as
  row 13 words it is 0.32 (p 0.25, 15 runs) on beat 1 and 0.21 (p 0.48, 14 runs) on beat 3; both versions are now
  given with their n.
- **Medium, section 6.3.** "about 3.2 wins" for a 6D main effect was the design's figure at sd 3.1;
  EXP6_DE_PLAN.md section 0 re-estimates 3.6 at alpha 0.05 and 4.3 at the Holm level at sd 3.56. Replaced, with
  both sources named.
- **Medium, section 1.2.** The phrase quoted as the design's, "evidence of a negligible-or-negative effect", is
  not in EXP6_DESIGN.md 1.7 item 5, which says "evidence of a negligible effect" when the interval excludes +5.
  The quotation now matches the design and the plain-words gloss is outside the quotation marks.
- Low, section 2.2: p90 from hunt 1 passive onward is 1.1 to 1.5 times the target (the mild arm's beat 1 p90
  0.0165 is 1.14 x 0.0145), not 1.2 to 1.5.
- Low, section 2.3: "the stop fired" (0.68 against 0.71; 0.39 against 0.47) is the `extra_early_stopped` flag,
  which 2.1 says also counts a fourth-pass crossing; named as such, with the lost-a-pass shares (0.58 against 0.59;
  0.25 against 0.35) beside it.
- Low, section 7: the range 1.60 to 2.64 was `cells.csv`'s training hours while the 22.33 h total is the ledger's
  whole-cell hours (range 1.62 to 2.65); both are now labelled. Header: the script ran at 21:52, not 22:00 (the
  `final/` timestamps).
- Low, F-078 limitations: the skip-share range 0.20 to 0.68 holds on the lessons every run reached; the one strong
  run on beat 23 skipped in 0.82. Stated.

Declined or left to the lead:

- F-078's grade "supported as a screening null". FINDINGS.md's rubric has five grades (confirmed, supported,
  preliminary, contradicted, unsupported) and defines supported as "one experiment with adequate statistics at two
  or more training seeds"; the entry fits that grade, the qualifier is in F-077's style, and the design's "never
  reported as confirmed" is respected. Not changed; the lead chooses the wording when the entry is added.
- Section 6.3's reading of the selection rule is correct and was not changed. EXP6_DESIGN.md 2.4: "A* is the 6A
  level with the better ranking statistic (section 1.7) **provided** its point estimate beats the control; ... If no
  6A level beats the control's point estimate, 6D collapses to {control, S*}". EXP6_DE_PLAN.md section 1: "the level
  with the higher ranking statistic, provided that statistic is strictly greater than 8.2. If neither exceeds 8.2,
  6A is **null**", and "It picks on the point estimate of competence, as the design wrote it, not on a significance
  test". Neither document asks an arm to beat the control at any significance level or to pass the 1.7 success rule;
  on 10.0 against 8.2 the registered rule names k_mild as A*, and DE_PLAN 4.3 adds that a level above the control on
  wins and below it on criterion time is still chosen with the owner told before launch. Declaring 6A null would be
  the change to a registered rule after the data were seen that the page says it is.
- Not checked: the "update is 0.3 percent of an iteration" figure (1.4, from design 1.3), the 02:10 to 03:40 CPU
  sharing window (from EXP6A_LOG.md), and the about 4,700 steps a game conversion (design 1.4, +/- 200).
