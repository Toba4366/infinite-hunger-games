# Open questions

The research questions of [RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml) whose audit category is not "answered",
grouped by category, each with what it would take to close it. The task named categories 2 to 8 and 10; the ten
categories were not numbered in the material that reached the synthesizer, so every non-answered category is listed
here, including "needs infrastructure". Forty questions from the audit, plus the nine exploratory questions the owner
registered on 2026-12-11 (RQ-068 to RQ-076), listed in their own section at the end. Priorities (1 highest to 4) and
statuses are the registry's.

(2026-12-27: the tables stop at RQ-076; the section at the end of this page lists RQ-061 to RQ-067 and RQ-077 to RQ-089 and corrects the preliminary count to 20.)

## Owner decisions of 2026-12-26 (research questions)

Recorded in RESEARCH_DECISIONS.md, entry "2026-12-26, night", item 1; full rationale in designs/OWNER_DECISION_PACKAGE_2026-12.md Part A. No question is retired and every question stays in the completion denominator. A deferred question keeps its evidence status unchanged and is never "answered" (one recorded exception: RQ-075 moves from proposed to inconclusive, recording 6D's registered verdict); deferral is sequencing, with a prerequisite, a review point, a proposed investigation, a cost and a route back into the roadmap (the `owner_decision_2026_12_26` field in RESEARCH_QUESTIONS.yaml).

- Closed within their explicitly demonstrated scopes: RQ-018, RQ-019 (same machine, same worker count), RQ-028, RQ-054 (the unit is the run; status analyzed, not supported). The undemonstrated parts are registered separately: RQ-097 (cross-worker-count and cross-machine reproducibility) and RQ-098 (seed-level variance components of the pooled tests). RQ-054's registry status changed from proposed to supported.
- Narrowed, original objective and conclusions preserved: RQ-021 (excluded objective registered as RQ-099); RQ-046 (extended to future promotion mechanisms).
- Active: RQ-035 and RQ-043 (the inexpensive reanalysis now; a larger study is not excluded).
- Priority raised: RQ-060 (from 4 to 2), split into RQ-094 (personalities) and RQ-095 (sponsorship institutions), with their interaction as RQ-096. RQ-064 is a major objective; its reduced opponent-pool study is RQ-100.
- RQ-075 status changed from proposed to inconclusive after reconciliation with the completed 6D; RQ-071 stays proposed (adaptive target-KL is prospective).
- Deferrals approved as sequencing: RQ-010, 030, 031, 033, 036, 038, 039, 041, 044, 049, 056 (review 2027-03-01), 063, 064, 067, 071, 075, 088, plus RQ-060 as above.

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
| RQ-057 | Target-KL screened (fails/inconclusive at five seeds, F-078); whole-budget schedules (F-079) and the lesson-reset schedule (F-080) inconclusive on the primary at five seeds, every schedule run meeting the criterion sooner than the shared controls (exploratory) | 1 | 6D's 2 x 2 on seeds 23 to 30 with a fresh control (S\* `decay_fast`, A\* `k_mild`), which also measures every arm's restricted-mean criterion time |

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
| RQ-050 | Cross-tournament of champions; are the 64-game champions a new kind | 2 | the script exists and 7D's first pass ran (F-081: C2 inconclusive); what remains is head-to-head games, P1's heterogeneous-slots slice (7D's second pass); see "Raised by 7D" below |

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

- The population tournament's chance line is 0.25 by the code, not the 0.207 every page documents. Decided
  2026-12-11: the erratum and the run-level regrades are approved and are being applied by an independent agent
  (RESEARCH_DECISIONS.md, item 4); chance benchmarks are to be derived from configuration (item 6). Source:
  designs/EXP7_DESIGN.md section 2.1; TECHNICAL_DEBT.yaml TD-071.
- Whether an adaptive or lesson-dependent target-KL threshold (rather than 6A's fixed one) improves on the fixed
  threshold is registered but not added to the frozen 6A manifest. Now RQ-071 (2026-12-11). Source:
  LITERATURE_REVIEW_ADDENDUM.md section 1.
- Whether release 0.12.2 lands, and when. Decided 2026-12-11: 6C finishes on 0.12.1; the candidate is verified
  independently and merged with nothing running; 6D and 6E run entirely on 0.12.2 (RESEARCH_DECISIONS.md, item 3).
  Source: designs/MAINT_0122_PLAN.md section 5.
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
  existed. Now RQ-071 (2026-12-11); retrospective investigation only, no cells scheduled. Source:
  analyses/EXP6A_RESULTS.md section 6.4 (and section 2.9 for the measurement);
  LITERATURE_REVIEW_ADDENDUM.md section 1 (no cross-task rule for the target's level in the published adaptive
  device); the pre-6A form of this question is above, "Raised by the 2026-12-07 reviews".
- Whether 6D's selection rule should be applied as written: on 6A's numbers the registered point-estimate rule
  (designs/EXP6_DE_PLAN.md section 1) names k_mild as A* (10.0 solo wins against the control's 8.2) even though
  6A's own verdict for k_mild is inconclusive and its restricted mean time to the criterion is worse than the
  control's by 239 iterations. The plan anticipates exactly this case; the choice between applying the rule as
  written and declaring 6A null is the owner's. Decided 2026-12-11: the pre-registered rule stands and k_mild is
  carried into the 2 x 2 provided the other registered conditions hold; selection for investigation is
  distinguished from evidence of efficacy; a statistics review precedes the freeze; the weak proviso is documented,
  not rewritten (RESEARCH_DECISIONS.md, item 1). Source: analyses/EXP6A_RESULTS.md section 6.3.

## Raised by 6B (2026-12-11), not yet in a status above

- Whether the ladder speedup is real: ten of ten schedule runs met the win criterion where the campaign's cold PPO
  controls meet it in two of five, about 840 iterations sooner on the restricted mean (log-rank p 0.02, carried by
  three censored controls; the design placed the within-stage criterion time among the exploratory outcomes). If it
  holds on 6D's fresh seeds it is a candidate confirmatory outcome: a pre-registered test of the time to the criterion
  with a fresh control, powered for the event rate seen here rather than the control's 50 percent. Nothing is
  scheduled; the place is the decision entry for 6D, which measures the restricted mean criterion time of every arm
  anyway. Source: analyses/EXP6B_RESULTS.md section 6.4; F-079.
- Whether the 1e-4 floor matters: no 6B run reached it (rates at the criterion 2.4e-4 to 5.5e-4, because the
  horizon was tied to the 3,150 cap and every run stopped early). A schedule whose floor the runs actually reach (a
  shorter horizon, or one tied to the expected criterion time) is a different lever and is untested. Source:
  analyses/EXP6B_RESULTS.md section 6.4.
- Whether a schedule and a target-KL stop add or over-damp: the schedule's late-training step was 2.4e-4 to 7e-4
  and 6A's stop skipped 35 to 59 percent of updates. This is 6D's question (H-101, RQ-075, the 2 x 2 factorial), not a
  separate experiment. Source: analyses/EXP6B_RESULTS.md section 6.4.
- 6C's lesson schedule falls to a tenth of the rate within 460 iterations of a promotion, visiting rates 6B never did;
  6B's finding that a third to a half of the top rate was not too low for beat 23 is the comparison point for its
  write-up. Source: analyses/EXP6B_RESULTS.md section 6.4.

## Raised by 6C (2026-12-12), not yet in a status above

- The hunt 1 passive stall. Thirteen of thirty treatment runs in 6A to 6C were forced through hunt 1 passive, twelve
  without one confirmation attempt, against none of the five controls (four of them 0.11.1 runs). The flat stalls also
  happened at undecayed rates (7e-4 to 1e-3 in `cosine_s16` and `cosine_s21`), so the decay cannot be shown to cause
  them. Whether it is the levers, the seeds, or a difference between the 0.11.1 and 0.12.1 runs on that lesson is open;
  6D's fresh control on 0.12.2 will show the control's own rate. Source: analyses/EXP6C_RESULTS.md sections 2.3 and
  6.4; F-080.
- A floor for the lesson schedule. `decay_fast` has no floor and reached 6.7e-6 at the end of a 1,000-iteration lesson;
  a floor (for example 1e-4) would remove the long-lesson tail without changing the short lessons. A different lever,
  not proposed for 6D. Source: analyses/EXP6C_RESULTS.md section 6.4.
- The ladder speedup as a confirmatory outcome, as 6B proposed: 20 of 20 schedule runs in 6B and 6C met the criterion
  against 2 of 5 controls, and `decay_fast`'s ladder climb (-744 iterations, Holm p 0.028) is the first of the three
  stages to pass Holm, but every contrast shares the same five controls (correlated about 0.50) and the near-constant
  `decay_slow` shared the pattern. 6D measures the restricted mean criterion time of every arm with a fresh control.
  The owner asked on 2026-12-12 that these consistent curriculum-efficiency results be registered as motivation for a
  future experiment with learning efficiency as a primary outcome (RESEARCH_DECISIONS.md 2026-12-12, evening); that
  registration is not made on this page. Source: analyses/EXP6C_RESULTS.md section 6.4; F-079, F-080.
- For 6D's write-up (analyses/EXP6C_RESULTS.md 6.3): the S\* rule picked `decay_fast` on a point estimate 0.6 wins
  above `linear` (paired by seed -2, -6, +2, +6, +3), far inside the noise; a `d_sched` run that stops on the
  criterion does reach low rates inside long lessons, so 6D's lever is the one 6C realised; per-lesson exits on hunt 1
  passive are worth reading by arm.
- H-084's pooled reading, as the design named it: Spearman of solo wins with `skill_at_exit` over the 35 distinct runs
  of 6A to 6C (controls counted once) is 0.28 on beat 1 (p 0.11) and 0.23 on beat 3 (p 0.19). The pooling rule was not
  fixed by the design; the lead confirms it when H-084 is updated (RQ-070). Source: analyses/EXP6C_RESULTS.md section 3
  and its review.

## Raised by 7D (2026-12-12), not yet in a status above

- **The second pass needs P1.** Every 7D game seats one champion (alone or as six copies) against a uniform field of
  default voters or block programs. Whether champion A beats champion B needs two policies in one game, which is P1's
  heterogeneous-slots slice, designed now and implemented after 6E (decision item 9). The pairwise subset is to be
  chosen by a rule on the legacy 50000 bank fixed before 7D's results were read (the retrospective's eight candidates
  and the legacy top 30), so the fresh bank stays confirmatory. Until then RQ-050's head-to-head half is open.
  Source: analyses/EXP7D_RESULTS.md section 5; designs/EXP7D_DESIGN.md section 3.3.
- **What 7D could not answer.** Head-to-head strength (above); non-transitivity and the empirical game (RQ-066,
  H-098: cycles need a pairwise matrix that does not exist yet); exploitability (needs trained best responses, 7F);
  causation by batch size or recipe (L1 is a behaviour cluster holding four 64-game champions and two 16-game
  warm-started ones, not a treatment); any claim about a setting or method (every 7D rate is one trained policy's,
  rule 7). Source: analyses/EXP7D_RESULTS.md section 5.
- **C2 was weaker than planned.** The fresh L1 sd over champions was 0.096 against the 0.059 planned, so the Welch
  half-width was 0.101 rather than 0.061, and the registered test was inconclusive (+0.072, -0.029 to +0.173). The
  six L1 members are fixed by the frozen labels; a sharper test of the ranking half needs more independently trained
  members of each kind (new seeds), not more games. Not proposed as compute. Source: analyses/EXP7D_RESULTS.md
  section 1; F-081a.
- **One team above the line, once.** `decay_slow_s22/ppo` is the only one of 173 teams statistically above 6/24
  (63 of 150); its legacy team rate was 20 of 75, and as the largest of 173 observed rates the 0.42 is likely too
  high. A replay on a further fresh bank would test it. Whether RQ-059 and H-082 move to a one-champion "supported" is
  the owner's choice (left `not_supported`). Source: analyses/EXP7D_RESULTS.md section 3 and its Review.
- **The owner's other choices from 7D.** Whether H-071 is split into a kind half (exploratory, E3) and a ranking half
  (not supported at C2); whether F-081b's "supported" for a per-policy statement stands; whether RQ-050's status
  moves from `proposed`. Source: analyses/EXP7D_RESULTS.md section 6; F-081.
- **Unexplained in the bank check.** The 6B arms gained about 10 solo wins of 150 over their legacy 75-game figures
  (fresh minus legacy +0.071, ten champions), more than any other experiment's (+0.000 to +0.035); the legacy figures
  were each run's own tournament at the end of training. Not known why. Source: analyses/EXP7D_RESULTS.md E1.
- **Tier 2 left incomplete.** The design's E7 asked for the pre-0.10 champions' fresh rates beside their six-copy
  legacy rates, by family; the legacy rates were not assembled, and the tier-2 appendix has not had an independent
  review. Whether the 50 observation inputs mean the same thing to a 0.9.0 network is unexamined. Source:
  analyses/EXP7D_RESULTS.md appendix.
- **RQ-013's second clause still waits on RQ-058.** 38 of 168 champions are above the pooled imitation controls by
  Fisher after Holm (E5, exploratory, game-level), but five controls at chance are a weak reference. Source:
  analyses/EXP7D_RESULTS.md E5.

## Raised by the statistical audit (2026-12-11)

The research-wide audit of F-001 to F-078 (analyses/STATS_AUDIT.md, decision item 5; applied to FINDINGS.md the same
day with the originals kept) leaves four choices to the owner and names four findings that no reanalysis can reach.
Each audit line in FINDINGS.md that carries a choice says "Owner's alternative". None of these is a research question
in the registry; they are grading decisions and data gaps.

**The owner's open choices (audit section 9).**

(Decided 2026-12-12; see "Decided 2026-12-12: the owner's grading decisions" below. The list is kept as written.)

- F-016 with F-038 (the discount horizon at two seeds, cold REINFORCE and cold PPO on the same `horizon/cells.csv`).
  Applied: both stay supported for the direction by the rubric's "two agreeing cells at different training seeds";
  the pooled p-values are labelled game-level (phi 3.9 and 9.1 on 1 df). Alternative (audit 8.2 item 1): require a
  run-level test at two seeds, in which case F-016 and F-038 fall to preliminary together, and section 6's F-016
  texts are applied.
- F-039's lambda-0.98 half (one run's 1 of 75 at seed 0 against paired differences -21, 0, +6, +6, Welch p 0.65).
  Applied: unsupported (stated without the evidence to bear it; the lambda-0.99 half is supported at the run level).
  Alternative (audit 8.3 item 8): preliminary, if the four pairs are read as mixed rather than null.
- F-056 (Xavier over He, one seed). Applied: unchanged, with the number correction recorded in the audit line (the
  right Fisher p for PPO He against PPO Xavier is 0.037, not the quoted 0.06, which compared the He PPO champion with
  the Xavier imitation champion); the design-fact half stays supported and the comparison half preliminary.
  Alternative (audit 8.2 item 4): requires replication, if every one-seed comparison is to carry that word; the
  corrected p then goes into the Numbers field with the original kept.
- F-071 with F-072 (evolution as configured). Applied: preliminary by the rubric's shared-seed clause (all eleven GA
  and NEAT runs at seed 0; 2 team wins of 825 games; each run p 4e-10 below the 0.25 line). Alternative (audit
  section 2): keep confirmed, reading eleven differently configured seed-0 runs across four experiments as
  replication; the synthesiser flagged the choice rather than made it.

**Applied after the audit, by the independent verifier (2026-12-11).** Three corrections the application left
pending are now in the registries, each with the replaced text kept beside the change: F-056's Numbers field carries the
right Fisher p for PPO He against PPO Xavier (4 against 13 of 75, p 0.037; the quoted 0.06 was 4 against the Xavier
imitation champion's 12), with the classification left to the owner as above; F-029's title and Numbers read "about one
win in eight" (36 of 300 pooled, 0.12, Wilson 0.088 to 0.162; run-level mean 9.0 of 75, interval 4.9 to 13.1) in place
of "one win in nine"; README.md's claims-table rows 1 ("fine-tuning then beats the teacher", marked unsupported per F-002
and F-008) and 3 ("warm beats cold for the GA", now "not significant" per F-007) are reworded with the original sentence
in the row and a line under the table pointing at analyses/STATS_AUDIT.md. Still pending, for the lead: the audit's
flagged claims 4 and 5 live on results pages, not in README.md (docs/results/sensitivity/README.md claim 4, "every PPO
variant survived longer", fails at lr 1e-2 on the sweep's own table, F-006; docs/results/full_methods/README.md claim 5,
"most stable score: PPO", unsupported, F-014); README.md's row "a criterion pass is worth one win in nine" still says
nine (F-029's correction was not extended to it, outside the verifier's brief); RESEARCH_ROADMAP.md's audit paragraph
says 42 entries carry an Original block where FINDINGS.md now has 44; F-056's section-6 Grade text waits on the
classification choice.

**Insufficient data: findings no reanalysis can reach.**

| Finding | What is missing | What would supply it |
| --- | --- | --- |
| F-035 (rotating validation seeds credited without an ablation) | no rotate-off arm exists; the window counts are sequential-test tallies not comparable across runs | a paired rotate-on against rotate-off arm at the same seeds (RQ-053; EXP6_DESIGN.md 1.2) |
| F-037 (a longer horizon with a bigger win bonus did not make a fighter) | one run per arm, confounded with the lesson change; 12 of 75 is below the 0.25 line (P 0.043) where the default-reward 22 is at it | the reward programme at seeds with its own control per stage (RQ-025 folded into RQ-032 and RQ-035) |
| F-070 (the 64-game champions play differently from the frontier's) | three champions at 30 replayed games each, decisions cluster within games, no cross-tournament; auditor E's narrative for this finding was not received | 7D's cross-tournament with the imitation control in every field, and cluster-robust intervals for decision shares (P2, P3) |
| F-073 (a warm GA lost the survive skill within a thousand generations) | one run; five-game panels in steps of 0.2; retention rows written before a crash | a rerun with retention on at two or more seeds, under RQ-023 and RQ-041 |

## Registered 2026-12-11: the owner's exploratory questions (RQ-068 to RQ-076)

Nine questions on optimisation (domain B) and the curriculum (domain C) from the owner's approvals of 2026-12-11
(RESEARCH_DECISIONS.md, item 2). All are status proposed, exploratory, to be investigated retrospectively over saved
runs where practical; none changes a frozen manifest, and none is a finding. The registry entries carry the evidence
pointers (analyses/EXP6A_RESULTS.md, screening grade). Only RQ-075 carries a new hypothesis (H-101), and that hypothesis is the
lead's proposal, not the owner's wording: the owner named a relation (complementarity) without a sign, and H-101
states a positive interaction term (the combined arm's gain exceeds the sum of the single-lever gains), opposing
EXP6_DESIGN.md section 2.4's registered H2 (additivity). The other eight are questions without a stated direction.

| Id | Question | Domain | What it would take |
| --- | --- | --- | --- |
| RQ-068 | Progression against final performance: does faster ladder progression predict a higher final solo rate, or can an arm progress more slowly and finish stronger (6A's mild arm did both) | C | a seed-blocked retrospective over the 6A to 6C runs, pre-stated before 6C is read |
| RQ-069 | Speed against stability: do the fastest-climbing settings show the lowest entropy or the noisiest window, by lesson (6A's fewer-pass arms ended with lower entropy, and stalling confounds it) | B | entropy and KL aligned at lesson entry over 6A to 6C, merit exits apart from patience exits |
| RQ-070 | Promotion criteria against final competence: how well do merit exits, forced exits and the window's value at exit predict solo wins, given the window over-reads the batch (H-083) | C | the registered pooled read of H-084 after 6C, extended to the exit record, Holm across predictors |
| RQ-071 | Lesson-dependent target-KL: does a per-lesson or adaptive threshold improve on 6A's fixed one, which skipped about half the work on survival lessons, a fifth to a quarter on beat 1 and beat 3, and half again on the large fields. Reconciled 2026-12-26 with the completed 6D: fixed target-KL 0.0145 had no average effect (F-082c, category 5 for the average over schedule levels only; alone -2.88, exploratory); no per-lesson or adaptive target has been tested, so adaptive target-KL stays a prospective question | B | the per-lesson natural KL scale from the controls' unstopped updates (W01); any cells need their own authorisation and a documented per-lesson option |
| RQ-072 | Between-seed variability: how much of the variation in wins, time to the criterion and lesson reached is the seed, and which early events carry it | B | variance components with seed as a random effect over 6A to 6C; feeds the 6D statistics review's seed blocking |
| RQ-073 | Update stability against retention: do KL, entropy and the early-stop share relate to the retention panel every run records | C | a per-lesson retention statistic from the saved matrices (RQ-040) against the runs' stability summaries; five games a lesson bound the resolution |
| RQ-074 | Curriculum-aware optimisation: should optimiser settings change at lesson boundaries (6C's lesson reset is the one registered instance) | C | read 6C as the first instance; the post-promotion KL record over 6A to 6C; new boundary rules belong to v0.15.x |
| RQ-075 | Schedule-against-KL complementarity: are the two levers complementary, redundant or antagonistic (H-101, the lead's proposal: a positive interaction term, against EXP6_DESIGN.md 2.4's H2 of additivity). 6D (complete, eight fresh seeds): interaction +2.88 wins (-0.36 to +6.11, Holm p 0.158, category 4a, inconclusive as registered, exploratory by registration); the paired per-seed check gives p 0.015 and is reported beside it; status inconclusive | B | a prospective fresh-seed 2 x 2 with the target-KL simple effect at a constant rate as a registered outcome (EXP6F_FACTORIAL_PROPOSAL.md section 8; candidate arm W33) |
| RQ-076 | Intermediate predictors: which training-time measurements predict the final solo rate, and how early | B | a pre-stated predictor list read after 6C with Holm; 6D's 32 runs as the out-of-sample check |

Applied by the lead 2026-12-11 evening: README.md row 221 (one in eight), RESEARCH_ROADMAP.md's count (44), docs/results/sensitivity/README.md claim 4 (F-006) and docs/results/full_methods/README.md claim 5 (F-014), each with the original wording kept in the sentence. Still pending the owner: F-056's grade text and the other owner's choices named above. (Decided 2026-12-12; see the section below.)

## Decided 2026-12-12: the owner's grading decisions

The four choices above were decided by the owner on 2026-12-12 (RESEARCH_DECISIONS.md, the owner's grading decisions,
items 1 to 5) and applied to FINDINGS.md the same day, with every superseded grade quoted in its entry and the old
rubric quoted in FINDINGS.md's "Evidence-grading rules":

- F-016 and F-038: preliminary; candidates for replication (TD-076).
- F-039: split. F-039a (lambda 0.99) preliminary under the revised rules (four pairs from two seeds; paired interval
  -24.7 to +0.2 wins of 75); F-039b (lambda 0.98) unsupported, worded as insufficient evidence, not as no effect.
- F-056: split. F-056a (all-zero weights never learn) supported as a design fact; F-056b (Xavier against He)
  requires replication, p 0.037 labelled game-level.
- F-071 and F-072: preliminary, scoped to the implementations and configurations tested; F-072 corrected (its
  survival-fitness lever was never read in voting mode, designs/EVOLUTION_INVESTIGATION.md 1.5 (i)). H-038 and
  RQ-027 rest on that lever; their statuses are left for the owner.
- Still owed: the independent statistical reviewer's consistency check of the whole registry against the revised
  rules (owner's item 5).

**Opportunity: GAE lambda 0.98 at the long discounts (from F-039b).** Not a registered question yet. What is known:
lambda 0.98 against lambda 0.95 for cold PPO at discounts 0.995 and 0.999 gave paired differences -21, 0, +6, +6
wins of 75 (Welch p 0.65), with the one large deficit from a single seed-0 run (1 of 75) that ran 37.3 hours under
CPU contention. What would close it, ranked on information gain: (1) at no compute, re-read that run's learning
record for signs that the contention, not lambda, produced the 1 of 75; (2) if the advantage horizon becomes a
priority in the v0.16.x reward programme, a lambda 0.95, 0.98, 0.99 series at the chosen discount on new seeds
(31 and above or the P8 bank), with an equivalence margin stated in advance if "no effect" is a possible
conclusion. Priority 3: the answer would refine, not redirect, the reward programme; F-039a's lambda-0.99 effect is
the larger open item and is in TD-076. Nothing here is authorised compute.

**Registered 2026-12-12: RQ-077, learning efficiency as a primary outcome.** The ladder-speedup item raised by 6C above is
now registered as RQ-077 (status proposed, domain B), at the owner's instruction of 2026-12-12 evening, with the
design motivation in designs/EFFICIENCY_EXPERIMENT_NOTE.md. It is motivation for a future design, not a finding.

**Registered 2026-12-25: the curriculum-aware optimisation questions.** On the owner's instruction of 2026-12-25
(RESEARCH_DECISIONS.md item 7), RQ-079 (forced promotions and mastery), RQ-080 (learning-rate floor) and RQ-081
(initial rate, decay and lesson-specific decay) are expanded, with their original text kept and the expansion in a new
`expansion` field, and six questions are registered, all status proposed, priority 3, exploratory origin, none
authorised: RQ-084 (can stagnation be detected online), RQ-085 (adaptive patience within an absolute cap), RQ-086
(recovery schedules after stagnation), RQ-087 (remediation after a forced promotion), RQ-088 (joint adaptation of rate,
batch, target-KL and patience, long term) and RQ-089 (optimiser-state reset at promotion). What would close them is
the staged plan in designs/CURRICULUM_OPT_ROADMAP.md; the first steps cost no compute (the retrospective scripts
rerun with the new stagnation definitions, per-run floor shares, a mastery check on forced exits). RQ-082 (cadence and
patience matched by samples) overlaps the batch half of stage 8 and is counted once. Hypotheses H-104 to H-115 are
registered with them. 6F stage 1 (F-083) bears on RQ-078 and RQ-082: the batch-size penalty on interactions is
established under the current curriculum rules, and the isolated batch effect is still open.

## Reconciled 2026-12-27 with RESEARCH_QUESTIONS.yaml (RQ-001 to RQ-089)

The tables above stop at RQ-076 and were written before the later questions were registered. This section brings the
list in line with the registry, which holds 89 questions. Statuses and priorities are the registry's; nothing here
decides one. The letter after "domain" in the registry (A to K) names a subject area; it is not the campaign letter
of the owner's mandate of 2026-12-26.

**Count correction.** The registry has 20 questions in the audit category "preliminary", not 18. The two missing
from the first table are RQ-029 (the corrected hunting lesson, status inconclusive) and RQ-048 (batch size per hour,
status supported). Their grades and the registry's wording are in RESEARCH_QUESTIONS.yaml.

### Experiment-7 questions (designed, not run beyond 7D)

| Id | Question | Priority | Registry status | Audit category |
| --- | --- | --- | --- | --- |
| RQ-061 | At an equal budget of learner episodes, does the number of current-policy copies per game (1, 3, 6) change the standardised solo win rate, the ladder ... | 1 | designed | proposed_untested |
| RQ-062 | At equal wall clock, which copy count buys the most competence for cold PPO? | 2 | designed | proposed_untested |
| RQ-063 | If six copies in one arena learn worse than one copy in six arenas at equal episodes, is the mechanism fratricide, resource competition, or ... | 2 | designed | proposed_untested |
| RQ-064 | Does one learner per arena trained against a field that includes frozen recent checkpoints, a historical league, or block-program archetypes reach a ... | 1 | designed | proposed_untested |
| RQ-065 | Do champions trained against an opponent pool generalise better than voter-trained champions to co-player fields they never met (cowards, brawlers, ... | 2 | designed | proposed_untested |
| RQ-066 | Is the empirical game among the saved champions transitive (one strength axis) or does it carry cycles, and where do the 64-game champions and the ... | 1 | designed | proposed_untested |
| RQ-067 | How much of a champion's solo win rate does a fresh learner trained against it remove (exploitability), and does pool training reduce the loss? | 3 | proposed | proposed_untested |

### Batch-size, schedule and curriculum questions (registered 2026-12-12 to 2026-12-25)

| Id | Question | Priority | Registry status | Audit category |
| --- | --- | --- | --- | --- |
| RQ-077 | Do learning-rate schedules make cold PPO learn the lesson ladder more efficiently (sooner to the win criterion, with fewer environment interactions ... | 2 | proposed | new_opportunity |
| RQ-078 | Does the effect of the batch size (games per update) on cold PPO's competence and learning efficiency depend on the learning-rate configuration ... | 2 | proposed | proposed_untested |
| RQ-079 | What do forced promotions do to curriculum mastery: does a run forced through a lesson by the patience rule carry an unmastered skill into later ... | 3 | proposed | proposed_untested |
| RQ-080 | Does a floor on the lesson learning-rate schedule (for example 1e-4) keep its efficiency gain while removing the long-lesson tail where the rate ... | 3 | proposed | proposed_untested |
| RQ-081 | Should the learning-rate decay differ by lesson (lesson-specific decay rates, or decay tied to the lesson's difficulty or length) rather than one ... | 3 | proposed | proposed_untested |
| RQ-082 | Does the effect of the games per update change when the curriculum's evaluation cadence and lesson patience are matched by training games or by ... | 3 | proposed | proposed_untested |
| RQ-083 | Why does the validation window that triggers a lesson confirmation read higher than the fresh confirmation batch: selection of favourable windows, ... | 2 | proposed | proposed_untested |
| RQ-084 | Can a lesson's stagnation be detected online, from the validation score alone, early enough and reliably enough to act on? | 3 | proposed | proposed_untested |
| RQ-085 | Does extending patience while the learner makes meaningful progress, and shortening it on stagnation, within an absolute per-lesson cap, beat a fixed ... | 3 | proposed | proposed_untested |
| RQ-086 | After stagnation, do rate recovery schedules (damped cyclical, warm restarts, event-triggered restarts with decreasing, constant or increasing ... | 3 | proposed | proposed_untested |
| RQ-087 | Does returning to an earlier lesson after a forced promotion with low mastery (a remediation step) improve final competence enough to repay its ... | 3 | proposed | proposed_untested |
| RQ-088 | After each lever is isolated, do rate, batch, target-KL and patience adapt jointly better than the best single-lever recipe, and is the interaction ... | 3 | proposed | proposed_untested |
| RQ-089 | Does zeroing Adam's moment estimates at promotion change early-lesson progress, separately from the rate reset? | 3 | proposed | proposed_untested |

Since 2026-12-26, 6F stage 2 (F-084a, F-084b) bears on RQ-078 and RQ-082; the next proposed step is
designs/EXP6G_MECHANISM_DESIGN.md, awaiting the owner. Statuses the audit judged stale (RQ-050, RQ-054, RQ-077,
RQ-024 and the supported questions that rest on preliminary findings) carry a dated note in the registry with the
audit's proposal marked "owner to confirm"; none was changed.

## Registered 2026-12-26 (late night): chest economics, access, victory rules, fire and smoke, curriculum branches (RQ-101 to RQ-120)

Registered on the owner's decisions of 2026-12-26 (RESEARCH_DECISIONS.md, "late night", items 1 to 7). All are status
proposed, none authorised, and each carries prerequisites (simulator milestones), candidate designs, evaluation measures
and a requirement that fixed-policy and retrained-policy evaluations are both reported. Hypotheses H-116 to H-147 are
exploratory; effect sizes are to be set at design time with a power analysis. Audience approval and entertainment
measures are simulated proxies. The design for the lessons is designs/CURRICULUM_BRANCHES_V2.md.

| Id | Question in brief | Priority | Needs |
| --- | --- | --- | --- |
| RQ-101 | Ownership institutions and access rules for chests | 2 | M5a, M5c, M10 |
| RQ-102 | Relocation costs and redeployment constraints | 2 | M5a, M5b |
| RQ-103 | Territoriality around chests | 3 | M5a |
| RQ-104 | Alliance dissolution and resource competition | 2 | M5a, M5c, M10 |
| RQ-105 | Four access-control configurations; endowment against learned decision | 2 | M5c, M5d, M2, M1 |
| RQ-106 | Securing resources before dissolution | 3 | M5a, M5d, M10 |
| RQ-107 | Dynamic victory rules: tribute responses, six configurations | 3 | M9b, M10; M14 |
| RQ-108 | Credibility, audience approval and influence under victory rules | 4 | M9b, M11; M14 |
| RQ-109 | Adaptive against fixed rules: diversity; dissolution types | 4 | M9b, M10, RQ-119 |
| RQ-110 | Fire for warmth and cooking; condition-dependent strategy | 3 | M6, M7a, M1 |
| RQ-111 | Smoke, concealment, decoys, signalling and deception | 3 | M7a, M7b |
| RQ-112 | Taught against discovered skills | 2 | branch milestones |
| RQ-113 | Retention of taught skills across later lessons | 3 | RQ-112 |
| RQ-114 | Scarcity and total supply | 3 | M5a |
| RQ-115 | Learned against imposed sharing | 3 | M4b, M10 |
| RQ-116 | Strategic commitment | 4 | M5a, M5d, M10 |
| RQ-117 | Comparative advantage and specialisation | 3 | M1, M6, M10 |
| RQ-118 | Environmental adaptation under changing incentives | 3 | M6, M7a, M9b |
| RQ-119 | Measuring emergent behavioural diversity | 2 | existing logs |
| RQ-120 | Health-belief rules B0 to B4 and never-encountered priors (30 runs) | 2 | M2, B-24 |

The owner's seven victory-rule questions map as follows: (a) alliance formation, stability and dissolution, (b)
adaptation to changing incentives and (c) anticipation of reversals to RQ-107; (d) credibility and cooperation, (e)
audience approval as a constraint and (f) learning to influence institutional decisions to RQ-108; (g) whether adaptive
rules give more diverse or complex behaviour to RQ-109 (with RQ-119). The six configurations are in RQ-107.

Existing questions linked from the new ones (their registry entries carry a `cross_references` note): RQ-022, RQ-031,
RQ-036, RQ-040, RQ-044, RQ-046, RQ-060, RQ-063, RQ-064, RQ-065, RQ-067, RQ-079, RQ-087, RQ-093, RQ-094, RQ-095,
RQ-096, RQ-100.

Owner approvals recorded (2026-12-26): the minimum viable chest (M4a, M5a, sponsor container), subject to the owner's
earlier constraints; risk attitude as a distinct dimension with a risk-neutral baseline (B-24); the usability audit.
None of these launches a run.

Now defined in SIMULATOR_V2_SPEC.md Part II (a proposal awaiting review): chest-location memory and forgetting (15.4),
the four lock configurations with cost and complexity (16), dissolution, ownership and death rules per access class
(15.3, 18), victory rules (19), fire and smoke (20), milestones (21).

**Update 2026-12-27** (supersedes the table below): B-25, B-26, B-28, B-29 and B-32 are approved and B-27 is confirmed. Still
open for the owner: B-31 (after the explanation in designs/SIMULATOR_V2_DECISIONS.md) and confirmation of the B-30
clarification (spec 19.7). Chest abundance and density are registered as future variables (RQ-129). Belief study: 8 seeds
and the secondary B4-versus-B0 comparison retained; a separately designed fresh-seed confirmatory study stays an option.

**Update 2026-12-27, later:** B-30 and B-31 are approved; none of B-25 to B-32 is open. Cost drivers of Gamemaker behaviour are
registered as a future question (RQ-130).

Open for the owner (B-27 is decided, below). *Superseded 2026-12-27: all of B-25 to B-32 are now decided; the table is kept as history.*

| Open decision | Affects |
| --- | --- |
| B-25 abandonment criterion (2026-12-26, revised recommendation: timeout off by default, only death releases; 48 ticks studied as an arm) | RQ-101, RQ-104 |
| B-26 permissions across ownership change | RQ-101, RQ-105 |
| B-28 deposit by knowledge alone | RQ-101, RQ-104, RQ-105 |
| B-29 chest count (2026-12-26, reworded: a registered, reported setting of every arm, with equal totals only where institutions are compared) | RQ-101, RQ-102, RQ-114 |
| B-30 dissolution under joint victory | RQ-107, RQ-109 |
| B-31 introduce and revoke costs | RQ-107, RQ-108 |
| B-32 joint-victory eligibility and reward | RQ-107, RQ-109 |

**Decided 2026-12-26 (RQ-120): belief design B, with amendments** (designs/BELIEF_STUDY_DESIGN_B.md): N0, B0, B1 and B4 at
8 seeds, 32 runs, 33.9 and 49.9 h, detectable ratio about 1.77 (1.92 conservative) on log O3, because days survived has no
measured spread. H-145 covers B1 and B4 only; B2 and B3 are screened with scripted games, with registered criteria for a
trained comparison. Design A (30 runs) will not run. The omitted update rules stay research objectives.

**Decided 2026-12-26 (simulator scope):** P is committed, Q is the preferred expanded target (later the same day: core Q approved and committed; the broader Q items kept as modular future extensions), R is a stretch with its
objectives kept; engineering runs in parallel lanes and experiments still run one at a time. **Decided 2026-12-26 (end of
day):** core Q (M5b and M5c on P) is approved and committed. Alliances, locks, changeable victory rules, fire and smoke are
modular future extensions with their own review triggers (designs/SIMULATOR_V2_DECISIONS.md); their questions stay open.

**Decided 2026-12-26 (B-27):** the death-drop flag is preserved and no other mechanic may bypass it silently. To confirm:
with the flag off, a dead holder's carried chest is retired. **Confirmed by the owner 2026-12-27**, with no alternative death-drop mechanism.

**Decided 2026-12-26 (RQ-120 details):** B4 against B0 is secondary, unadjusted evidence and supports no confirmatory
superiority claim unless a prospective testing family is registered. The scripted screen investigates both the 48- and the
96-tick time constants. Promotion criteria from scripted to trained comparisons are defined prospectively.

**Decided 2026-12-26 (W49):** the 24-run architecture-environment grid is replaced by a conditional exploratory 8-run screen
after W26 (designs/W49_SCREEN_SPEC.md). Its trigger does not depend on any W26 outcome (no architecture-advantage
prerequisite). It reuses W26's runs as the noise-off arm, so it is not independent of W26 and is not a replication. Still open as research: whether architecture and environment interact. An
inconclusive screen does not show that they do not; a 64 to 80 run confirmatory study is proposed only if the screen's
escalation rule is met.

Also open: the B0 to B4 definitions (RQ-120); whether an ally-only signal channel is wanted (RQ-111;
not specified); confirmation of the a to g lettering of the victory-rule questions, which the owner's entry did not
number. Victory modes 5 and 6 need M14.
