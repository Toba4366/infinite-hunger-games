# Open questions

The research questions of [RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml) whose audit category is not "answered",
grouped by category, each with what it would take to close it. The task named categories 2 to 8 and 10; the ten
categories were not numbered in the material that reached the synthesizer, so every non-answered category is listed
here, including "needs infrastructure". Forty questions. Priorities (1 highest to 4) and statuses are the registry's.

## Preliminary answer needing confirmation (18)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-002 | Warm against cold start, per method | 2 | paired cells on identical settings at five seeds under the 0.11 rules; a warm-PPO settings sweep first (RQ-011) |
| RQ-004 | Network size for the copy and the fine-tune | 3 | three sizes by five seeds, imitation budget fixed, one method |
| RQ-005 | Xavier against He | 4 | five seeds with the imitation budget fixed, not stopped at the criterion |
| RQ-007 | Does a lesson curriculum let a cold start learn (status inconclusive after the 0.10 baseline) | 1 | cold PPO at 64 games on the full lessons at five seeds against a no-curriculum control at the same sample budget |
| RQ-008 | Does the curriculum narrow the warm-cold gap | 3 | as RQ-002 |
| RQ-023 | Does the warm GA keep the teacher's skill | 3 | smaller mutation step and one genome per game, three seeds, retention on |
| RQ-026 | Approach shaping | 3 | approach 0 against 0.5 at five seeds for cold PPO at 64 games (roadmap v0.16.x) |
| RQ-030 | Net2Wider growth against fixed size | 3 | grown against fixed at five seeds; tanh deepening if depth is in scope |
| RQ-034 | Which reward terms teach which skills | 2 | term interactions at seeds on the fixed lessons; the endgame bonus is already contradicted at four seeds |
| RQ-035 | Win bonus against survival tick | 3 | win 5 against 20 at five seeds |
| RQ-036 | Reward against an impatient Gamemaker | 4 | a design that keeps the tournament arena fixed |
| RQ-037 | Instrumental violence and the kill reward | 3 | kill 0 against 2 at five seeds with opponent-only kills |
| RQ-038 | Injury penalty | 4 | more hurt combat decisions per champion than 30 games give; otherwise close as flat |
| RQ-039 | Placement bonus and stand-offs | 4 | seeds, or close as a trend |
| RQ-042 | Potential shaping (status not supported) | 4 | a two-seed check with need_gain kept, to remove the confound; otherwise closed negative |
| RQ-049 | Field temperament | 3 | archetype fields at seeds with the champion also tested among voters (needs RQ-050's tooling) |
| RQ-051 | Beat-1 gate height and patience | 2 | patience 250, 500, 1,000 at beat 1, three seeds (a per-lesson patience option) |
| RQ-057 | Target-KL screened (fails/inconclusive at five seeds, F-078); learning-rate schedules still untested | 1 | 6B (cosine) and 6C (lesson reset) at five seeds on the frozen manifests |

## Investigated inconclusively (5)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-010 | Lessons-trained against ladder-trained champion | 4 | the cross-tournament of RQ-050 |
| RQ-013 | Does any learner beat the voting brain or the imitation control by a corrected margin | 1 | a stronger control (RQ-058), an effect-size criterion with games_for_power, and seed-level statistics (RQ-054) |
| RQ-025 | Longer horizon with a bigger win bonus | 3 | fold into RQ-032 and RQ-035 |
| RQ-031 | Interface masks | 4 | masked against unmasked at five seeds |
| RQ-043 | Legality mask | 3 | keep as the paired control in experiment 6; the four-seed non-significance is absence of evidence |

## Proposed but not tested (4)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-011 | Why warm PPO dissolves; would a gentler step fix it | 2 | lr 1e-4 to 1e-3 crossed with entropy 0.001 and 0.01 and target_kl, three seeds, 150-iteration runs; re-rank experiment-1 champions by stage |
| RQ-041 | Frozen structure or smaller mutation for the warm GA | 4 | a frozen-weight mask for the GA; as RQ-023 |
| RQ-044 | The loot-and-recovery lesson | 4 | golden coverage first, then a pilot under the two-hour budget |
| RQ-050 | Cross-tournament of champions; are the 64-game champions a new kind | 2 | a cross-tournament script on common seeds (roadmap experiment 7) |

## Claim made without sufficient evidence (2)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-012 | Does fine-tuning beat the teacher | 2 | the control and statistics of RQ-013; meanwhile correct README row 1 (TD-004) |
| RQ-053 | Does rotating validation seeds remove window overfitting | 3 | trace or correct the '53 windows'; a rotate-on against rotate-off pair at one seed |

## Implicit but never articulated (2)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-015 | Six copies: objective, correlation, individual skill (status deferred) | 2 | effective sample count from per-trajectory gradients on a saved champion; the same champion solo and six-copy on common seeds |
| RQ-054 | The experimental unit and the pooled tests | 1 | reanalyse the frontier and batch64 cells with the seed as unit; adopt the method for experiment 6 |

## New opportunity suggested by findings (1)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-016 | Why cold learners hide; is hiding the reward's optimum (status analyzed) | 3 | closed as a behavioural description; the causal part lives in RQ-034 and RQ-055 |

## Experiment exists but inadequately analysed (5)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-017 | Which generalise variant defeats learners | 3 | per-variant success rates from the saved 0.7-era learning rows (a reader for summary.json.gz) |
| RQ-021 | Hardware noise in time measures | 4 | median healthy iteration time per variant from the saved series; a contended flag in cost tables |
| RQ-024 | NEAT complexification, growth rules, the speciation defect (status blocked) | 3 | plain NEAT with working speciation on the survive lesson, two seeds, 2,000 generations |
| RQ-040 | Forgetting and the retention panel's resolution | 2 | a larger panel judged by the promotion's significance test; a per-lesson retention statistic from the 88 saved matrices |
| RQ-055 | Why the cold learner fails hunt 1 passive and beat 1 | 2 | a hunting-arena descriptor (distance to prey, closing speed) in analyze_behaviour.py, run on saved champions |

## Requires new infrastructure (2)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-020 | Ranking cold variants that never reach the field | 2 | survival analysis of time-to-rung over promotions.csv, censored at the cap |
| RQ-058 | A stronger control than the imitation champion | 2 | measure the voting brain's own solo rate with tuned genes and the best saved champion as controls |

## Interesting but out of scope (1)

| Id | Question | Priority | What it would take |
| --- | --- | --- | --- |
| RQ-022 | Simulator parameter sweeps (status deferred) | 4 | open the two results/chaos_* folders; a page if they hold a result; otherwise roadmap v0.19.x |

## Raised by the 2026-12-07 reviews, not yet in a status above

- The population tournament's chance line is 0.25 by the code, not the 0.207 every page documents; an erratum is
  pending the owner's decision. Source: designs/EXP7_DESIGN.md section 2.1; TECHNICAL_DEBT.yaml TD-071.
- Whether an adaptive or lesson-dependent target-KL threshold (rather than 6A's fixed one) improves on the fixed
  threshold is registered but not added to the frozen 6A manifest. Source: LITERATURE_REVIEW_ADDENDUM.md section 1.
- Whether release 0.12.2 lands, and whether it enters before experiment 6B, is undecided. Source:
  designs/MAINT_0122_PLAN.md section 5.
- What mechanism explains the window over-reading the fresh-seed confirmation batch (a running maximum of six-game
  means, or panel overfitting, or both) is open; H-083 proposes a test. Source:
  analyses/RETRO_LEARNING_DYNAMICS.md section 6.
- Whether the K1 and K4 behavioural kinds (the frontier's cold-REINFORCE-like hiders and the many-copy, rarely-strike
  kind that batch64 seeds 19 and 21 share with experiment 4's six-copy PPO) are set by the rule set, the code
  version or the number of learner trajectories per update is open; H-085 proposes a test. Source:
  analyses/RETRO_BEHAVIOUR.md question 1.

## Raised by 6A (2026-12-08), not yet in a status above

- Whether a lesson-dependent or adaptive target-KL threshold improves on the fixed one 6A used: 6A found a fixed
  threshold skips a different share of updates by lesson (about half on the survival lessons, a fifth to a quarter
  on the first combat lessons, half again on the large fields), the mechanism this question named before any data
  existed. Not scheduled. Source: analyses/EXP6A_RESULTS.md section 6.4 (and section 2.9 for the measurement);
  LITERATURE_REVIEW_ADDENDUM.md section 1 (no cross-task rule for the target's level in the published adaptive
  device); the pre-6A form of this question is above, "Raised by the 2026-12-07 reviews".
- Whether 6D's selection rule should be applied as written: on 6A's numbers the registered point-estimate rule
  (designs/EXP6_DE_PLAN.md section 1) names k_mild as A* (10.0 solo wins against the control's 8.2) even though
  6A's own verdict for k_mild is inconclusive and its restricted mean time to the criterion is worse than the
  control's by 239 iterations. The plan anticipates exactly this case; the choice between applying the rule as
  written and declaring 6A null is the owner's, to be made once after 6C and recorded in RESEARCH_DECISIONS.md.
  Source: analyses/EXP6A_RESULTS.md section 6.3.
