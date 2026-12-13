# Learning efficiency as a primary outcome: design-motivation note

Status: **motivation note, 2026-12-12**. Not a design, not reviewed, nothing frozen. Evidence grade: design
motivation. Registered as RQ-077 in [RESEARCH_QUESTIONS.yaml](../RESEARCH_QUESTIONS.yaml) and as a roadmap line in
[RESEARCH_ROADMAP.md](../RESEARCH_ROADMAP.md). Authority: the owner's instruction of 2026-12-12 evening
([RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)): register the consistent curriculum-efficiency results of 6B
and 6C as motivation for a future experiment with learning efficiency as a primary outcome. Nothing here changes
6D's frozen design, and no compute is requested.

## 1. The question

Do learning-rate schedules make cold PPO climb the lesson ladder more efficiently (reach the win criterion sooner,
with fewer environment interactions and less wall clock, and more often) without costing final competence?

"Learning efficiency" here means the resources a run spends before it reaches a stated level of competence. The
"win criterion" is the 0.11 rules' end-of-ladder success condition that F-079 and F-080 count. A run that never meets it by
the cap is **censored**: we know only that its time to criterion is longer than the cap.

## 2. Why now

Experiment 6 was designed with competence (solo wins of 75) as the primary outcome, and that outcome was
inconclusive in 6A, 6B and 6C. The efficiency secondaries were consistent across 6B and 6C:

- Every schedule arm met the criterion at every seed: 20 of 20 schedule runs across the four arms, 15 of 15 in the
  three arms with a clearly earlier criterion time (linear, cosine, decay_fast), against 2 of 5 controls.
- Restricted mean iterations to the criterion at the 3,150-iteration cap: control 2,819; linear 1,972 (-847,
  bootstrap -1,340 to -266); cosine 1,984 (-835, -1,310 to -255); decay_fast 1,745 (-1,073, -1,444 to -540). The
  **restricted mean** is the average time to criterion with each censored run counted at the cap, the area under the
  Kaplan-Meier curve up to the cap.
- decay_fast entered beat 23, the last lesson, 744 iterations sooner (Welch p 0.014, Holm p 0.028), the first
  ladder contrast of the three stages to pass the Holm correction.

These are screening-grade, exploratory results (F-079, F-080). They motivate a design. They do not show that
schedules are more efficient.

## 3. Candidate outcomes and how each would be measured

| Outcome | Measurement | Note |
| --- | --- | --- |
| Time to criterion | iterations to the criterion, censored at the cap; restricted mean with a bootstrap interval, Kaplan-Meier curves, log-rank test | the natural primary; the run is the unit |
| Environment interactions | games played to the criterion now; environment steps once the runner records them (a 0.13 item, [EXP6D_STATS_REVIEW.md](EXP6D_STATS_REVIEW.md)) | games differ in length by lesson, so games are a proxy for steps |
| Wall clock | the `cumulative_seconds` column of each learning row at the criterion, labelled with the code version and machine | 0.12.0 to 0.12.2 changed speed; never compare wall clock across versions unlabelled |
| Graduation probability | the share of runs meeting the criterion by the cap, with a Wilson interval | coarse at five to eight runs an arm |
| Learning curves | lesson reached and validation share over iterations, per run, aligned at lesson entry | descriptive; dependence between iterations of one run must be respected |
| Final competence | solo wins of 75 on a held-out bank (P8), reported apart from efficiency | if "no cost in competence" is to be claimed, an equivalence margin is stated in advance |

Holm across whichever efficiency outcomes are pre-registered as primary; final competence tested on its own.

## 4. The confound with shared controls

Every efficiency contrast so far uses the same five controls: four archived 0.11.1 runs replayed through 0.12.1 for
the tournaments, and one 0.12.1 run. The contrasts are therefore correlated (about 0.50), three controls are
censored, and the log-rank tests are carried by those three. The near-constant decay_slow arm (restricted mean -303,
interval -762 to +270) also met the criterion 5 of 5, so part of the pattern may be something common to the 0.12.1
treatment runs rather than the schedule. A future experiment needs a fresh control on the same code version in every
stage, and its own seeds (31 and above or the P8 bank; S1 is spent and S2 is reserved for 6D and 6E).

## 5. What 6D's restricted-mean secondary will already show

6D's frozen analysis ([EXP6_DE_PLAN.md](EXP6_DE_PLAN.md) section 2.3) measures the restricted mean criterion time at
3,150 for every arm (`d_control`, `d_kl`, `d_sched`, `d_both`), with Kaplan-Meier curves and the ladder climb,
against a fresh control on 0.12.2 at seeds 23 to 30. That reading will show whether the decay_fast speedup survives a
fresh control at eight seeds, and whether target-KL changes it. It will not have environment steps, an efficiency
primary chosen in advance, or a held-out competence bank. This note should be revised after 6D is read: if the
speedup vanishes against the fresh control, RQ-077 is closed or deprioritised; if it holds, the design starts from
6D's effect size and variance.

## 6. Compute

Not estimated and not requested. The owner decides, after 6D, 6E and 7D are evaluated (the owner's instruction of
2026-12-12 evening to preserve the remaining compute).
