# Mastery validation in a promotion curriculum: outline

Status: **outline only, internal, 2026-12-25. Not for submission or publication without the owner's authorisation.**
No novelty claim; any novelty is to be assessed after a full literature review. Working title (provisional): "When has
a lesson been learned? Validating mastery and promotion rules in a curriculum for competitive multi-agent
reinforcement learning."

## 1. Question

A promotion curriculum moves a learner to the next lesson when a test says it has mastered the current one. The
project's test is a window of validation games followed by a fresh confirmation batch, with a patience rule that
forces promotion after 1,000 updates. Does passing the test mean the skill was learned, and does failing it mean it
was not?

## 2. What the project already has (sources, all internal)

- The promotion rule and its significance levels: docs/research/comparison.md (`alpha` 0.01, window, confirmation of
  60 games).
- Earlier finding that promotions were earned rather than lucky (8 lucky batches expected in 362 promotions): recorded
  in LITERATURE_REVIEW.md section 1.3, item 7 (cites an earlier internal paper, P5).
- Forced against earned promotions in 99 runs, and the rate before each: analyses/RETRO_CURRICULUM_OPT.md sections 3
  and 7 (retrospective association only).
- Open hypothesis that the window statistic misleads promotion timing (H-083); the confirmation batches are logged in
  `learning.json` (`extra_confirmation`) and were not analysed by the retrospective.
- The retention panel (about 9 rows per run, `extra_retention`), recorded and not yet analysed.
- Owner's item 8 of 2026-12-25: define progress, stagnation, mastery, recovery, forgetting and floor exposure, and
  redesign and retrospectively validate the stagnation metric before using it as a trigger.

## 3. Proposed structure

1. Introduction: promotion as a stopping rule on a noisy running statistic; why it matters for time to criterion.
2. Related work (to be assessed after a full literature review): curriculum learning and automatic curriculum
   learning (Bengio and others 2009; Narvekar and others 2020, arXiv:2003.04960; Portelas and others 2020,
   arXiv:2003.04664, all as recorded in LITERATURE_REVIEW.md), forgetting and plasticity (the review's domain C), and
   sequential testing. Gaps to fill: sequential-analysis literature on repeated looks; mastery learning outside RL.
3. Definitions (proposals, from designs/CURRICULUM_OPT_ROADMAP.md section 3): progress, stagnation, mastery,
   recovery, forgetting, floor exposure. Each with a measurable operational form and a stated failure mode.
4. Methods: the promotion rule; the confirmation batch and its alpha spending; the retention panel; the held-out
   check described in section 6 below.
5. Retrospective analysis on existing runs (exploratory): false-promotion rate, window-to-batch gap, how often a
   confirmed lesson is later lost, forced-promotion association with later difficulty (RQ-079).
6. A prospective validation: a held-out evaluation of each promoted policy on fresh seeds and on opponents not used in
   promotion, compared with the promotion statistic; sensitivity and specificity of the rule against that reference.
7. Intervention (only if sections 5 and 6 justify it): an adaptive patience or a stagnation trigger, with an absolute
   resource cap, registered before it runs.
8. Limits: one game, one opponent family, one learner type.

## 4. Evidence that does not exist yet

- A held-out reference for "mastered" that is independent of the promotion test.
- Analysis of the retention panel and confirmation batches.
- A validated stagnation metric (the retrospective found the existing one does not select; RETRO_CURRICULUM_OPT.md
  section 8).
- Any prospective test of adaptive patience. Owner's item 9 makes evaluation cadence and patience a separate
  follow-up experiment, not part of 6F stage 2.

## 5. Claims this paper could never make from current data

That promotion by test is better or worse than a fixed schedule, or that forced promotions harm later learning. Both
are open questions (RQ-079), supported only by weak association so far.

## 6. Provenance table (to fill when drafting)

| Item | Source or script | Status |
| --- | --- | --- |
| Forced against earned promotions by arm | analyses/scripts/retro_curriculum/ | exists, retrospective |
| Window-to-batch gap | analyses/scripts/retro_learning/ | exists, 0.10 and 0.11 runs |
| Retention matrix summaries | to be written | not started |
| Held-out validation of promoted policies | to be designed | not started |
