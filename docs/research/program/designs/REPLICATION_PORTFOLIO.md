# Replication portfolio and allocation plan

Status: **design; the budget framing below is superseded.** Evidence grade: design. Written
2026-12-25 for item 11 of the owner's approvals (RESEARCH_DECISIONS.md). The 40 h reserve and the "awaiting the owner" framing predate the 2026-12-26 mandate, which has no compute cap. The current budget is ROADMAP_JUNE_2027.md section 4, and the launch rule is: each experiment needs its own numbered plan and an independent review, then launches without per-experiment approval. Section 4's hour lines are kept as sizing, not as a reserve.

Sources read: FINDINGS.md, EXPERIMENT_REGISTRY.yaml, RESEARCH_HISTORY.md, RESEARCH_ROADMAP.md,
[EVOLUTION_INVESTIGATION.md](EVOLUTION_INVESTIGATION.md), [EXP7D_DESIGN.md](EXP7D_DESIGN.md), COMPUTE_BUDGET.md, and the 6F
stage 1 analysis (results/exp6f_analysis/an_corrected/runs.csv). The champion confirmation design is
designs/EXP7D_CHAMPION_CONFIRMATION.md; section 2.8 treats it by reference and defers to it where they differ.

## 1. How to read this

- **Reproduce-original** means the same code tag, settings and rules as the first run, only the seed changed. It
  tests whether the old finding holds beyond its seed. It is never a test of a better configuration.
- **Test-improved** means a changed configuration on current code. It is exploratory. Its results are leads and are
  never pooled with a reproduce-original block.
- **Hours** are machine-hours from comparable past runs. They are training clocks plus a rough 15 percent for
  tournaments and overhead, not measured on the planned runs. The official budget is elapsed hours (item 3), and
  sleep time adds to elapsed time.
- **Score.** Three marks from 1 to 5. R: how much a result would change a decision or a claim. U: how uncertain the
  current evidence is (5 means a single seed or a known confound). G: how ready the design is (5 means it can start
  once approved, 1 means code or an audit comes first). Score is R + U + G, out of 15. Rank by score, then by
  score per hour. The marks are the lead's judgment, not a measurement.
- Chance lines follow the erratum: one copy among 23 voters wins 1 in 24 (0.0417); six copies win 6 in 24 (0.25).

Reference cost points from finished runs (hours to the win criterion, one cell):

| Cell kind | Mean | Range | Source |
| --- | --- | --- | --- |
| 64 games per update, constant rate (c64), 8 seeds | 1.95 | 1.36 to 2.57 | 6F stage 1, O4 column |
| 64 games, lesson schedule (s64), 8 seeds | 0.85 | 0.48 to 1.18 | 6F stage 1 |
| 128 games, schedule (s128), 8 seeds | 1.40 | 0.57 to 2.53 | 6F stage 1 |
| 6D, 32 cells | 1.30 | 0.46 to 2.33 | 41.46 h ledger over 32 cells |
| Cold REINFORCE, lessons, to 14 h cap | 14.5 | one run | F-025 and the experiment 2 registry row |

## 2. The candidates

### 2.1 Teacher-anchored or gentler PPO fine-tuning of imitation policies

- **Findings and grades.** F-011 warm PPO raises entropy in 56 of 56 runs: confirmed. F-008 fine-tuning beats the
  teacher: unsupported. F-015 longer fine-tuning may be worse: preliminary (one trajectory, 13 of 75 against 2 of 75).
  F-002 warm REINFORCE does not beat its teacher. F-063 no six-copy solo champion beats the voting brain.
- **Why it matters.** The original project question (can learning beat the imitated teacher) is still open. F-011
  gives a mechanism candidate (several passes per batch at a cold-start rate) and F-011's own limitations say no
  warm-PPO settings sweep tested the remedy.
- **Uncertainty.** High. The mechanism is inference. The champion rule (best validation score over all checkpoints,
  six games each) may select noise (F-015).
- **Audit before compute.**
  1. Re-rank the saved warm histories by stage (zero compute) to see whether F-015 is a selection artefact.
  2. Confirm that the 0.12 target-KL option and learning-rate schedule can be applied to a warm start without
     changing the cold path.
  3. The imitation control is below the teacher (0.16 against 0.25, F-008), so any "beats imitation" claim needs the
     stronger baseline of 2.6 first.
  4. A teacher-anchor penalty (KL to the frozen imitation policy) is new code. It touches the PPO trainer, its docs
     page and tests, so it needs a numbered plan under the planning gate. The gentler arms below are configuration
     only.
- **Reproduce-original.** Not proposed. F-011 is already confirmed across 56 runs, so reproducing it adds nothing.
- **Test-improved (exploratory).** Arms from the same warm start: default PPO (control), lr 1e-4, two epochs,
  entropy bonus 0, target-KL at the registered low level. A fifth arm, the anchor penalty, waits for code.
- **Minimal design.** Four configuration arms, two seeds from a new range, 75-game solo tournament, the imitation
  control played on the same bank. Primary: solo wins against the imitation control. Secondary: entropy trajectory.
- **Hours.** About 0.5 h a cell (warm cells in experiments 1 to 4 ran 0.5 to 2.3 h; the 80-iteration variants were at
  the cheap end). Eight cells, about 4 h. Unmeasured on 0.12.x.
- **Information gain.** Medium to high: a gentler setting that holds entropy down is the first real test of the
  mechanism. A null is informative only if the arms measurably changed entropy.
- **Score.** R 4, U 5, G 3 = 12. Per hour 3.0.

### 2.2 Reward horizon by batch size by GAE lambda

- **Findings and grades.** F-038 (a hump in wins over the discount, peak near 0.995): preliminary, two seeds. F-050
  (the 0.995 hump is a pooled-count result at the run level for cold PPO): preliminary, exploratory. F-016 (cold
  REINFORCE cannot use a long horizon): preliminary. F-039a (lambda 0.99 lowered wins, two seeds): preliminary.
  F-039b (lambda 0.98): insufficient evidence. F-012 and F-017 (batch is the strongest cold lever; 64 games
  met the criterion in 1.47 h): supported and preliminary. F-083 (batch 128 costs about 33 percent more
  interactions under the schedule): supported.
- **Why it matters.** Every horizon and lambda result was measured at small batches under older rules. The
  strongest later lever (64 games) was never crossed with them, so the old horizon and lambda findings may not
  describe the working configuration (S64).
- **Uncertainty.** High, and the factors interact by construction: batch changes gradient noise, and lambda and
  gamma set the bias and variance of the advantage.
- **Audit before compute.**
  1. Confirm from config.json that F-038's cells used the batch and rules the finding names.
  2. Check that the criterion and the tournament are not themselves horizon-dependent: a long horizon can raise
     survival without fighting (F-038), so the outcome must include solo wins and the criterion hours, not wins
     alone.
  3. Check that gamma, lambda and the win bonus are read in the 0.12 trainer and logged in config.json.
- **Reproduce-original.** TD-076, already specified in F-038: cold PPO at discounts 0.98, 0.995, 0.9975, 64 games,
  four new seeds, 12 cells, about 24 h at the older constant-rate cost. It answers whether the hump exists at the
  working batch.
- **Test-improved (exploratory).** The factorial: gamma {0.99, 0.995} by batch {64, 128} by lambda {0.95, 0.99}
  on the lesson schedule, so eight cells per seed. Do not combine with TD-076.
- **Minimal design.** Reproduce-original at two seeds first (six cells, about 8 to 12 h). The factorial waits for
  its gate.
- **Hours.** 24 h for the full TD-076; 8 to 12 h for the two-seed half; factorial 8 cells x 4 seeds x about 1.2 h
  = about 38 h, not affordable from the reserve.
- **Information gain.** High for the claim, but the cost is the largest of any candidate.
- **Score.** R 4, U 5, G 2 = 11. Per hour 1.0. Deferred from the reserve (section 4).

### 2.3 Cold REINFORCE and larger rollout batches

- **Findings and grades.** F-010 cold REINFORCE learned nothing at any batch size (0 of 75 in every cell, batch 1 to
  16, seed 16): preliminary. F-003 no cold start met the criterion within 1,150 iterations. F-001 warm beats cold. F-016
  REINFORCE cannot use a long horizon. F-025 cold REINFORCE won 17 of 75 on the corrected lessons without attacking.
  F-006 PPO climbs faster at default and helpful settings.
- **Why it matters.** The comparison of algorithms needs REINFORCE to have had the same batch advantage PPO had. PPO
  was run at 64 games per update; REINFORCE was never run past 16 games per update. As it stands, "PPO beats
  REINFORCE" is confounded with batch.
- **Uncertainty.** High: one seed and a batch range that stops where PPO's gain began.
- **Audit before compute.**
  1. Confirm that REINFORCE shares the 0.12 episode runner and the learning-rate schedule code (it should, since F-009
     covers both).
  2. Check REINFORCE's step size: F-013 found lr 3e-3 helped cold REINFORCE and the F-010 cells had no learning-rate
     sweep.
  3. Check the baseline or value term, if any, since a REINFORCE without a baseline at 64 games may still be
     variance-limited.
- **Reproduce-original.** F-010 at three new seeds, batch 1 to 16. Low value: the null is already deep (0 of 375).
- **Test-improved (exploratory).** Cold REINFORCE at 64 and 128 games per update, lr {1e-3, 3e-3}, survive lessons
  only, 300 iterations, with cold PPO at 64 as the in-experiment control.
- **Minimal design.** Two learning rates by two batches by two seeds on the first two lessons; primary is the
  survival share and the lesson reached, not tournament wins.
- **Hours.** About 0.4 h a cell on survive lessons (a 64-game PPO cell reaches the first lessons within a fraction
  of its 0.85 to 1.95 h), eight cells plus a PPO control: about 3 h.
- **Information gain.** Medium to high: removes the batch confound from the algorithm comparison.
- **Score.** R 3, U 4, G 4 = 11. Per hour 3.7.

### 2.4 Reward shaping and emergent behaviour

- **Findings and grades.** F-036 the dense approach term teaches survival, not fighting. F-040 the endgame kill bonus
  made a cold learner win 29 of 75: **contradicted** (a maximum over 61 single-seed cells). F-041 a kill reward
  buys hunting at the cost of survival: preliminary. F-046 health-potential shaping is bad for PPO: confirmed for
  PPO. F-044 the injury penalty step from 0 to -0.5 matters: preliminary. F-051 cold learners that graduate are
  hiders: preliminary. F-052 seven of eight sampled cold champions attack when hurt. F-070 the 64-game champions
  play differently from the frontier's. F-081 (exploratory E3) the behavioural kinds re-emerge on fresh games.
- **Why it matters.** The owner's central question is whether fighting emerges, and the evidence is a stack of
  seed-0 or four-seed null and contradicted results under older rules. F-051 and F-052 disagree on a surface reading
  (hiders against attackers) and need one measurement that separates them.
- **Uncertainty.** High and partly confounded: kills include copies killing copies in six-copy games (F-065); the
  run-level tests mostly fail the correction.
- **Audit before compute.**
  1. Restrict every behavioural claim to the one-learner rules, where copy-on-copy kills cannot occur.
  2. Settle what counts as attacking (the F-052 definition, attack when hurt, against attack at any time) before
     choosing an outcome.
  3. Check that the kill term and the survival tick are read in the 0.12 reward and logged in config.json.
- **Reproduce-original.** The F-041 kill-2 and kill-3 cells on the 0.12 code at new seeds under the one-learner
  rules. This is a reproduction of the direction (more kills, no more wins), not of the 29 of 75.
- **Test-improved (exploratory).** Kill bonus with the placement bonus held, on the S64 schedule recipe, plus a
  behavioural descriptor panel (attack rate, kills a game, hurt-decision attack share).
- **Minimal design.** Kill 0, 2, 3 by three seeds on S64 with the schedule: nine cells. Primary: kills per game
  and solo wins. Secondary: descriptors.
- **Hours.** About 0.9 h a cell at S64 plus the reward term (assumes the reward does not slow the run), 9 cells =
  about 8 h; a three-seed, two-arm version (kill 0 against 2) is about 5 h.
- **Information gain.** Medium: a null is the likeliest result and is already partly known; the descriptors add
  something new.
- **Score.** R 3, U 4, G 3 = 10. Per hour 2.0.

### 2.5 Genetic algorithm and NEAT, after an implementation and configuration audit

- **Findings and grades.** F-071 (eleven runs, two team wins in 825 games, never reached the survive bar or the 0.25
  line): preliminary, scoped to the implementation and configuration tested, seed 0. F-072 (a 16-node network and
  three rounds did not rescue the GA; the survival fitness named in the title was never applied): preliminary. F-073
  (a warm GA lost the imitation champion's survive skill): preliminary, n = 1. F-061 (evolution cannot learn the
  combat lessons; NEAT speciation collapsed to one species): preliminary. F-007 warm beats cold for the GA.
- **Why it matters.** Evolution is an original domain. As written, the evidence cannot say whether evolution fails
  or the implementation did.
- **Uncertainty.** Very high, and mostly about the code. EVOLUTION_INVESTIGATION.md section 1.5 records four facts.
  Fitness weights (`days_weight`, `kills_weight`) are never read in voting mode, so the "survival fitness" lever of
  F-072 was inactive. Three pairs of runs log identical first 1,000 generations, so the runs are less independent
  than their count. The GA kept 4 elites, not 5. Experiments 1 and 2 stopped on wall-clock budgets, not generation
  counts.
- **Audit before compute (all zero or near-zero compute, from EVOLUTION_INVESTIGATION.md).**
  1. D1, a unit test that changes `days_weight` in voting mode and checks that fitness changes. It is expected to
     fail on today's code. Minutes to write.
  2. D2, the A0 reproduction check: 25 generations of experiment 2's cold GA and NEAT at tag `exp2-lessons`, seed 0,
     compared with the original learning.json. About 0.07 h. It also confirms the inferred commits for experiments 1
     and 2.
  3. D3, replay the saved warm and cold GA champions through today's tournament path. Under 0.02 h.
  4. D5, the teacher's rank in a population of one teacher plus 47 random genomes, and the fitness reliability
     (intraclass correlation) across rounds. About 0.1 h.
  5. NEAT's speciation threshold could never reach the distances it was meant to separate (2.6 of that document);
     the fixed speciation rule is in today's code, so original-tag runs inherit the defect.
  6. The text corrections to F-071 to F-073 are an independent agent's job under the audit process, not this plan's.
- **Reproduce-original.** A0, then the truncated A1 (experiment 2's cold GA and NEAT at 1,000 generations, tagged
  code, seeds 1 to 4). It tests only whether the original configuration, with the unread weights and the speciation
  defect, again fails. If D1 confirms the unread weights, the expected answer is yes, and the value of the
  replication falls: it replicates a defective configuration. Run it small, and report it as such.
- **Test-improved (exploratory, separate).** The 3.2 screening arms of that document: E0 base, E1 larger
  population, E2 fitness equal to the lesson's metric (needs code), E3 and E4 bundles. Seeds 41 to 45, 300
  generations, survive lesson. About 4 h at historical rates, never pooled with the reproduce-original block.
  This belongs to the exploratory pool, not the reserve, unless the owner decides otherwise.
- **Minimal design (reserve share).** A0 plus A1-short for the cold GA and cold NEAT at two seeds (1 and 2). Gate: D1
  to D5 reported and reviewed first.
- **Hours.** A0 0.07 h; audits D2 to D8 and D10 about 0.65 h; A1-short, tiered: 19.5 h for four seeds of experiment
  2's three runs, so about 1.6 h a run and about 5 h for two seeds of the two cold runs plus the warm GA run.
  A3 (experiment 1 at four seeds) is 26.4 h and A4 is 349 h: deferred.
- **Information gain.** The audits are high value for almost no compute. The replication is medium, because its
  answer is predictable once D1 is confirmed.
- **Score.** Audits: R 5, U 5, G 5 = 15 (0.7 h). Replication share: R 3, U 4, G 2 = 9, per hour 1.8.

### 2.6 Stronger imitation baselines

- **Findings and grades.** F-005 imitation is the smallest implementation: measurement. F-054 imitation needs at
  least 64x32: **contradicted** on the within-run criterion. F-008: no learner beats the imitation control
  after correction. F-081 E5: 38 of 168 champions exceed the pooled imitation controls (26 of 750) by Fisher, exploratory.
  F-051 the imitation copy fights like the teacher. F-047 and the roadmap summary: no learner beats the control at
  the run level.
- **Why it matters.** Every "does learning beat the teacher" claim in the programme is measured against an imitation
  control that sits below its own teacher (0.16 against 0.25). A weak control makes the learners look better than
  they are, or the reverse, depending on direction. This is the cheapest check in the portfolio.
- **Uncertainty.** Medium. The control's rate rests on four to five seeds.
- **Audit before compute.**
  1. How many teacher decisions and how many epochs the control was trained on, and whether the gap to the teacher
     is under-fitting or a real distribution shift (the copy plays its own states, not the teacher's).
  2. The teacher itself: the voting brain's own six-copy rate of 0.25 is by construction a chance line; confirm the
     control is compared on the same bank and structure.
- **Reproduce-original.** The control at ten new seeds on the held-out bank, with its solo and six-copy rates, to
  tighten the interval of the number every comparison uses. About 0.3 h of tournaments.
- **Test-improved (exploratory).** More teacher data, more epochs, a larger network (64x32 and above), data
  aggregation (DAgger: the learner plays, the teacher relabels the states the learner reaches). Pick by solo wins
  on the held-out bank.
- **Minimal design.** Five imitation variants by five seeds by 150 solo games.
- **Hours.** Training is minutes a variant; 25 variant-seeds x 150 games at 5 to 15 games a second is about 0.3 to
  0.8 h. With the reproduce-original block, about 1.5 h.
- **Information gain.** High for its cost: it sets the bar every other candidate is judged against.
- **Score.** R 5, U 3, G 4 = 12. Per hour 8.
- **Caveat.** Any code for DAgger touches the imitation trainer, its page and tests; the other variants need none.

### 2.7 Confirmation of the curriculum-aware findings

- **Findings and grades.** F-082 the lesson schedule reached the criterion about 1,450 iterations sooner on eight fresh
  seeds: a (supported), b (solo wins +4.81, supported in direction only). F-083 batch 128 costs about 33 percent more
  interactions: a supported, competence inconclusive. F-079 whole-budget decay: did not improve the champion at five
  seeds. F-080 reset schedules: did not improve the champion at five seeds (all runs met the criterion, sooner
  at decay 0.005). F-078 target-KL alone did not help. F-028 and F-030 forced promotions concentrate on hunt 1 passive
  and beat 1.
- **Why it matters.** It is the strongest evidence-supported direction (item 4). The same schedule effect already
  appears in 6D and 6F stage 1 on two different fresh seed sets (32 of 32 schedule runs met the criterion against
  10 of 32 without; descriptive, not pooled).
- **Uncertainty.** Medium on direction, higher on competence: the solo-win gain is not established after Holm. Open
  items: mastery of forced exits, the batch-by-schedule interaction, and decay per game against per interaction (item
  1 caveat).
- **Audit before compute.** Stage 2 (S128g) is running or about to; do not add contention. Confirm that the
  confirmation criteria for a fresh-seed run are registered before stage 2 results are seen (item 1 requires this).
  Check that the retrospective floor and stagnation work (RETRO_CURRICULUM_OPT.md) is complete before any
  stagnation-dependent arm.
- **Reproduce-original.** The schedule against constant rate at S64 on a third fresh seed block. Marginal value
  is lower than elsewhere, since two independent blocks agree. Not proposed now.
- **Test-improved.** The roadmap's stages 3 to 9, in the exploratory pool; stage 10 (independent confirmation of an
  adopted recipe, 12 seeds a side, 20.6 to 28.6 h) is reserved but only after stage 9, and is too large for this
  reserve.
- **Minimal design for the reserve.** The fresh-seed confirmation of whatever stage 2 supports (S128g against S128,
  eight new seeds, prospective criteria registered first): S128g or S128 cells at about 1.0 to 1.4 h, eight cells for
  the arm that needs new data (the S128 reference can be reused only if the criteria allow it), about 7 to 11 h.
  Conditional on stage 2's verdict.
- **Information gain.** High if stage 2 is positive (it converts an exploratory-leaning result to a confirmed one),
  nil if stage 2 is a clear null.
- **Score.** R 4, U 3, G 3 = 10 (conditional). Per hour 1.2 at 8 h.

### 2.8 Confirmation of individual and population tournament results

- **Findings and grades.** F-081a H-071's ranking half (the 64-game kind's teams against the frontier kind's):
  unsupported, 150 fresh seeds. F-081b 35 of 173 champions above 1/24 solo, and one team above 6/24:
  `decay_slow_s22/ppo`, 63 of 150 = 0.42, Holm p 0.0013, supported as a statement about the named policy. F-063 no
  solo champion's six copies beat the voting brain until the batch64 teams reach the line: supported. F-065 a
  six-copy rate is a capture rate and includes copies killing copies. F-069 the pooled frontier tests treat 300 games from
  four champions as independent trials: supported (a methods fact). F-053 the shaped-reward winner did not repeat.
- **Why it matters.** The 63 of 150 team is the largest of 173 observed team rates and its legacy rate on the
  50000 bank was 20 of 75 (0.267). It is the headline individual result of the project and is probably inflated
  by selection (the winner's curse). Item 10 asks for an independent evaluation on a fresh panel.
- **Uncertainty.** The 0.42 is a maximum over 173 teams; its interval is not adjusted for selection. The true rate
  is likely between the legacy 0.267 and the observed 0.42.
- **Audit before compute.**
  1. Determine whether 0.42 and 0.267 differ by more than binomial noise (63 of 150 against 20 of 75: a two-sample
     test, zero compute, from the 7D files).
  2. Confirm that the fresh bank used (`confirmatory_T2_60000`, seeds 60000 to 60149) is not reused for the
     confirmation: a new, unused bank is needed (P8), or the confirmation is not out-of-sample.
  3. Fix the structure before looking: six copies among 18 voters, K = 6, the 6/24 line; and state that the
     result is a capture rate (F-065).
  4. Reconcile this plan with designs/EXP7D_CHAMPION_CONFIRMATION.md and defer to its design where they differ.
- **Reproduce-original.** (i) Replay the same saved champion on a new unused bank of 600 to 1,000 team games. This
  tests the winner's curse directly. The champion is fixed; no selection remains. (ii) Retrain the recipe
  (`decay_slow`, the 6B schedule) at fresh seeds, eight of them, and play each at 150 team games. This asks
  whether the recipe, not the lucky seed, produces teams above 6/24.
- **Test-improved.** Not proposed. Population-play training (training the six copies together) is new code and sits
  with experiment 7 proper.
- **Minimal design.** Step (i) is under an hour of games at 4 to 15 games a second: 1,000 games take 0.02 to 0.07 h,
  so even 4,000 are under 0.2 h. Step (ii): eight recipe cells at about 0.93 h each (6B decay_slow: 9.34 h over ten
  cells) = about 7.5 h, plus 8 x 150 team games, about 0.1 h. Total about 8 h. Step (ii) runs only if step (i)'s
  interval excludes 0.25 and the owner agrees.
- **Hours.** Step (i) about 0.3 h with the audits, step (ii) about 8 h; total about 8.5 h.
- **Information gain.** High. It converts the single champion claim into either a bounded estimate or a retraction
  and, through step (ii), tests the recipe.
- **Score.** R 5, U 5, G 4 = 14. Per hour 1.6 (step (i) alone is far higher).
- **Also in this family, individual results.** The 35 solo champions above 1/24 are 23 replications of one recipe
  across five seeds (F-081b, rule 8), so they already count as replicated across seeds; a fresh-bank replay of a
  sample of them (the top five and five random) costs under 0.1 h and tests selection inflation at no real cost.
  It is added to step (i).

## 3. Ranking

| Rank | Candidate | R | U | G | Score | Hours | Score per hour |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.5 audits for evolution (D1 to D5, no training) | 5 | 5 | 5 | 15 | 0.7 | 21 |
| 2 | 2.8 tournament confirmation, step (i) fresh-bank replay | 5 | 5 | 5 | 15 | 0.4 | 37 |
| 3 | 2.6 stronger imitation baselines | 5 | 3 | 4 | 12 | 1.5 | 8 |
| 4 | 2.1 gentler PPO fine-tuning (configuration arms) | 4 | 5 | 3 | 12 | 4 | 3.0 |
| 5 | 2.8 step (ii), the recipe at eight fresh seeds | 5 | 4 | 3 | 12 | 8 | 1.5 |
| 6 | 2.3 cold REINFORCE with larger batches | 3 | 4 | 4 | 11 | 3 | 3.7 |
| 7 | 2.2 horizon x batch x lambda (TD-076 half) | 4 | 5 | 2 | 11 | 8 to 12 | 1.0 |
| 8 | 2.7 curriculum-aware fresh-seed confirmation (conditional) | 4 | 3 | 3 | 10 | 7 to 11 | 1.2 |
| 9 | 2.4 reward shaping, kill arms | 3 | 4 | 3 | 10 | 5 to 8 | 2.0 |
| 10 | 2.5 evolution replication, A1-short at two seeds | 3 | 4 | 2 | 9 | 5 | 1.8 |

## 4. Allocation of the 40 h (sizing only; superseded by ROADMAP_JUNE_2027.md section 4)

Hours are elapsed and do not include the 210 s cooldown after every run. Each line launches after its plan's independent review, under the launch rule in the status line.

| Line | What | Hours | Gate to start | Decision after |
| --- | --- | --- | --- | --- |
| 1 | Zero-training audits: D1 to D5 for evolution, F-015 re-ranking, the 63-against-20 test, F-038 config check | 0.7 | Owner release; independent review of the D1 test | Report; D1 sets whether line 8 runs |
| 2 | Fresh-bank replay of the 63 of 150 champion and ten more champions | 0.4 | New unused bank declared (P8); design reconciled with EXP7D_CHAMPION_CONFIRMATION.md | If interval excludes 0.25, line 6 is open; if not, report the retraction of the team claim's strength |
| 3 | Stronger imitation baselines | 1.5 | Plan; DAgger code reviewed if used | Sets the control every later comparison uses |
| 4 | Gentler PPO fine-tuning, eight configuration cells | 4.0 | F-015 re-ranking done; arms registered | Advance to the anchor penalty only if an arm held entropy down and did not lose to the control |
| 5 | Cold REINFORCE at 64 and 128 games, eight cells | 3.0 | REINFORCE code path audit | Full tournament runs only if the survival share rose above the batch-16 level |
| 6 | Recipe replication at eight fresh seeds, team tournaments | 8.0 | Line 2 result; owner confirms | Confirms or bounds the recipe's team rate |
| 7 | Curriculum-aware fresh-seed confirmation of stage 2's supported arm | 7.0 (up to 11) | Stage 2's verdict and registered criteria; nothing else running | Skip entirely if stage 2 is a clear null |
| 8 | Evolution A0 plus A1-short, two seeds | 5.0 | D1 to D5 reported; the owner accepts replicating an audited configuration | Stop after A0 if D2 does not match the original rows |
| 9 | Reward shaping, kill 0 against 2, three seeds, descriptors | 4.0 | Behaviour definitions fixed before launch | Extend only if descriptors separate |
| | Held contingency | 6.4 | | Returns to the unallocated budget if unused |
| | **Total** | **40.0** | | |

The lines sum to 33.6 h plus 6.4 h held, about 16 percent contingency. If line 7 runs at 11 h, it takes the
contingency's first 4 h; any spend past 40 h is decided by the roadmap's budget, not by this table.

Order: lines 1 to 3 first, because they cost under 3 h and several later gates read their output. Lines 4 and 5 can
run in either order. Line 6 follows line 2. Line 7 follows stage 2. Line 8 follows line 1. Line 9 is last.

Nothing in this plan runs during stage 2, which needs the machine for its timing (O4). Lines 1 (analysis only) and
the zero-compute parts of 2 may be done meanwhile.

## 5. What is deferred, and why

- **Horizon x batch x lambda in full** (about 24 h for TD-076, about 38 h for the factorial): too large for the
  reserve; the largest single item for the exploratory pool if the owner wants it. A two-seed half (8 to 12 h) is
  the cheapest honest start.
- **Evolution A1 at four seeds, A3, A2, A4** (71, 26.4, 54.8, 349 h): their value depends on D1. The improved
  configurations of section 3.2 (about 4 h) belong in the exploratory pool.
- **The teacher-anchor penalty and any new trainer** (ES, hybrid evolution): new code, plan first.
- **Roadmap stage 10 (12 seeds a side, 20.6 to 28.6 h)**: after stage 9, and not from this reserve.
- **A third fresh-seed block for the schedule against constant rate**: low marginal information.
- **Cold REINFORCE reproduce-original at new seeds**: the null is already deep; the improved arm is better value.
- **Second pass of 7D** (head-to-head games, the champion payoff matrix): waits for P1's heterogeneous-slots work.

## 6. Risks and what this plan cannot say

- The hour figures come from different code versions (0.11.1 for most cold-PPO history, 0.12.x for 6A to 6F) and
  from runs that sometimes shared the CPU or included sleeps. Treat them as plus or minus 50 percent. None was measured on the
  planned runs.
- The R, U and G marks are judgments. A different owner weighting changes the order below rank 2, not the audits.
- Gated lines may not run at all, and the plan is built to stop early.
- A null in any exploratory line is inconclusive, not zero, unless the arm measurably changed what it was meant to
  change.
- Evolution replication on the original tags replicates known defects; it is labelled that way wherever reported.

## Proposed registry changes (for the owner and a registry agent; none applied)

- RESEARCH_DECISIONS.md: record this plan as proposed under item 11, with the allocation table, (a 2026-12-25 proposal; the status line explains what replaced it).
- COMPUTE_BUDGET.md: split the 40 h reserve into lines 1 to 9 above as planned, unspent, with the 6.4 h held.
- EXPERIMENT_REGISTRY.yaml: nine planned entries, status `proposed`, none launched, each citing its section here.
- FINDINGS.md: no grade changes. Candidates for a later independent audit are F-008 and F-054 (the imitation
  control), and F-071 to F-073 (the unread-weights fact, already in EVOLUTION_INVESTIGATION.md 1.5).
- RESEARCH_ROADMAP.md: add a pointer from the replication line to this file.
