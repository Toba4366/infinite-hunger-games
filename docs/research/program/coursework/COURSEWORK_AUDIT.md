# Coursework audit, phase 1: repository verification

Status: phase 1 of 2 (phase 2 was attempted on 2026-12-26 and blocked: the course PDFs are in a directory the Read tool is denied, so no materials check was made and every row stays "pending"), written 2026-12-26 against the worktree on branch `exp6f-log`. Phase 1 checks the consolidated
assessment ([COURSEWORK_ASSESSMENT.md](COURSEWORK_ASSESSMENT.md)) against the code, the completion matrix, the registries
and the June 14, 2027 roadmap. It does not check the assessment against the course materials: that is phase 2
(section 9), and every row of the table carries "materials check: pending" until it is done. Nothing here was run: no
training, no test suite, no experiment. Every code location below was read in the files named, at the commit in the
worktree (main after the instrumentation merge `d691004`, the thermal gate `77898c4`, the orthogonal fix `07ac5d8` and
the planning documents).

The assessment is background and a proposal inventory. This audit does not authorise any experiment, code change or
default change (planning gate, `.claude/rules/planning-gate.md`). Where it proposes registry entries it says so, and
they are proposals in the same sense as the roadmap's.

## 1. Summary

- **Concepts audited: 144** (the assessment names them in its sections 2, 3, 4 and 5; sections 4 and 5 supply
  the methodology concepts CW-138 to CW-144). The table is section 3.
- **Implementation status** (one status per concept, kept apart from evidence): missing 82, partial 22, implemented 3, validated 18, integrated 19.
- **Evidence status** (a concept with two terms is counted under both): untested 113, exploratory 6, preliminary 14, inconclusive 5, requires replication 2, confirmed within scope 6, unsupported 0, independently replicated 0. Nothing is independently replicated
  and nothing is unsupported by the assessment's own terms; two concepts are graded "requires replication"
  (CW-035 and CW-037) and six carry a "confirmed within scope" term (CW-011, 032, 033, 068, 078 and the design-fact
  rows); section 8 lists them.
- **In the completion matrix:** 128 concepts map fully to a matrix row, 20 are not or only partly covered (16 have no
  row: CW-057, CW-059, CW-061, CW-063, CW-103, CW-129, CW-130, CW-131, CW-132, CW-133, CW-137, CW-138, CW-139, CW-141, CW-142, CW-143; four are partly covered: CW-058, CW-070, CW-078, CW-136). Sixteen new matrix rows are proposed (section 5).
- **Dispositions:** 76 concepts are planned in at least one P0 package, 26 only in P1, 7 only in P2, 12 are documented
  limitations with a reason and a use case (CW-085, CW-086, CW-087, CW-089, CW-095, CW-096, CW-098, CW-101, CW-102, CW-125, CW-126, CW-127), and the rest are complete or are foundations that need no
  package. No concept is unscheduled without a reason.
- **Corrections to the assessment: 29**, applied in place and marked "(corrected 2026-12-26 by audit: ...)". The
  largest: the gradient-diagnostic statuses predate `d691004`; the "rank bound by batch size" does not bind at the
  default minibatch of 256; the "1/24 and 6/24" chance lines hold for tournaments, not for lessons; `Jacobian` and
  `weight SVD` are missing, not partial; k-means has already been run once (exploratory).
- **Confirmed as accurate:** the imitation split leaks (section 4.1 of the assessment), the 6F stopped-run curves are
  carried forward and truncated (4.5), PPO optimiser steps are not recorded (4.3).
- **New registry entries:** four research questions (RQ-090 to RQ-093) for P0 packages that had none, and four
  technical-debt entries (TD-085 to TD-088). Section 10 lists each and why it was needed.
- **Roadmap delta:** two new packages (E17 diagnostics engineering, W62 analysis read-outs), about +17 lane-days
  (P0 +7, P1 +10) and +1.4 h expected, +2.5 h conservative of machine time. P0 rises from 647.1/955.0 to 648.2/957.0 h. The +1.1/+2.0 h is the D26 grouped-split
  rerun (0.5/1.0), the A21 closed-form baseline (0.1/0.2) and the E32 reference-panel games (0.5/0.8). No existing package grows; four dependencies change (section 7).

## 2. Method and limits

1. Read every assessment claim about the implementation, then read the cited file in `hunger_games/` and `tests/` and
   searched for absent features with `grep -rIi` over `hunger_games/`, `experiments/`, `tests/` and the analysis
   scripts. "none (grep clean)" in the table means that search returned nothing for the technique's name and its common
   variants.
2. Took matrix statuses (`designs/matrix/`) where my own read agreed and overrode them where it did not (the override
   is in the "Matrix row" cell). The matrix and this audit use the same vocabulary: implementation is one of missing,
   partial, implemented, validated, integrated; evidence is one of untested, exploratory, preliminary, confirmed within
   scope, independently replicated, inconclusive, unsupported, requires replication. The assessment's own words
   (Tested, Implemented, Partial, Missing, Proposed) are not the same scale: "Tested" there means "used in an
   experiment" and carries no evidence grade.
3. Compute is on the roadmap basis: one cold PPO run at 64 games per update costs 1.06 h expected and 1.56 h
   conservative including the 210 s cooldown. Where the roadmap charges a package once for several concepts the
   concepts share the package cost in equal parts; this is a bookkeeping device so that the column sums to the package
   total, not a measurement. W06 (the imitation screening harness) is spread over every concept it screens, so a
   concept that only needs a screen carries a small figure.
4. Engineering effort is in lane-days from the matrix bands (S 1, M 3, L 7.5, XL 15), charged once per matrix row.
   The sum of the column (about 530) is an upper bound; the roadmap's de-duplicated package estimates are lower
   (section 5 of `designs/ROADMAP_JUNE_2027.md`).
5. Not done: no test was run (so "validated" rests on the existence and content of a test that I read, not on a green
   run); no original course material was opened; the numba prototype on branch `proto-numba` was confirmed to exist by
   `git show` but its speedup figures are taken from the matrix.

## 3. (a) Concept-by-concept table

Columns. Sec is the assessment section the concept appears in ("2" is the course map, "3.x" the inventory, "4" and "5"
the methodology and graph standards). Implementation status is bold; the text after it is the code location I verified
(`file:line` relative to `hunger_games/` unless a path says otherwise). Linked ids are those carried by the matrix row
plus the ones I added. Package names the roadmap packages that charge for the concept; "E-new" is a proposed engineering
item (section 7). Disposition is one of: planned in a package; grouped campaign (the K code, section 3.1); isolated
prototype; research extension; documented limitation with its reason. Engineering and compute are explained in
section 2. The last column is "pending" for every row.

| CW | Concept | Sec | Implementation status and code location (verified) | Evidence status | Linked ids | Matrix row | Roadmap package | Disposition and use case | Eng. lane-days | Compute h (exp/cons) | Materials check |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CW-001 | Gradient descent (plain step) | 3.1 | **partial**; brain/mlp.py:171 (apply_gradients); zero callers in hunger_games, experiments or tests | untested | none | A01 | W06 (P0), W23 (P0) | Planned in W06, W23; campaign K1 | 1 (E03) | 8.1/12.0 | pending |
| CW-002 | Minibatch SGD (standalone, equal tuning) | 3.1 | **partial**; minibatching exists, Adam only: training/ppo.py:126-131; training/imitation.py:373-390 | untested | none | A01 | W06 (P0), W23 (P0) | Planned in W06, W23; campaign K1 | 0 (E03) | 8.1/12.0 | pending |
| CW-003 | SGD with momentum | 3.1 | **missing**; none (momentum exists only inside Adam, brain/mlp.py:190-196) | untested | none | A02 | W06 (P0), W23 (P0) | Planned in W06, W23; campaign K1 | 1 (E03) | 8.1/12.0 | pending |
| CW-004 | Adam (moments, bias correction, separate actor and critic) | 3.1 | **implemented**; brain/mlp.py:179-226 (beta 0.9, 0.999, epsilon 1e-8, :182); optimisers training/reinforce.py:569-571; only test: tests/test_research.py:41 (loss falls) | untested | F-013, EXP-1.4, EXP-6 | A03 | W06 (P0) | Planned in W06; campaign K1 | 1 (E01) | 0.9/1.4 | pending |
| CW-005 | Adam moment retention or reset at curriculum promotion | 3.1 | **partial**; moments retained: optimisers built once, training/reinforce.py:569-571; promotion handler :715-720 resets only the rate clock; no reset path | untested | TD-082, RQ-089 | A12, E06 | W09 (P0) | Planned in W09; campaign K2 | 2 (E04) | 17.0/25.0 | pending |
| CW-006 | Adam beta and epsilon sensitivity | 3.1 | **partial**; constructor arguments only, brain/mlp.py:182; no config field reaches them | untested | none | A11 | W40 (P1) | Planned in W40; campaign K1 | 1 (E03 (P1/P2 part)) | 13.5/20.1 | pending |
| CW-007 | AdamW (decoupled weight decay) | 3.1 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | A04 | W06 (P0), W23 (P0) | Planned in W06, W23; campaign K1 | 1 (E03) | 8.1/12.0 | pending |
| CW-008 | SignSGD | 3.1 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | A05 | W06 (P0), W40 (P1) | Planned in W06, W40; campaign K1 | 1 (E03 (P1/P2 part)) | 14.4/21.5 | pending |
| CW-009 | Muon (momentum plus orthogonalised update) with Newton-Schulz and exact-SVD comparison | 3.1 | **missing**; none; np.linalg.qr is used for initialisation only, brain/initializers.py:108 | untested | none | A06, A08, A09 | W06 (P0), W40 (P1) | Planned in W06, W40; campaign K1 | 5 (E03 (P1/P2 part)) | 14.4/21.5 | pending |
| CW-010 | Shampoo and matrix preconditioning | 3.1 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | A07 | W06 (P0), W54 (P2) | Planned in W06, W54; campaign K1 | 3 (E03 (P1/P2 part)) | 27.9/41.4 | pending |
| CW-011 | Learning-rate schedules (constant, linear, cosine, lesson) | 3.1 | **integrated**; training/reinforce.py:85,143-149,166-185,1054-1058; tests/test_ppo_options.py, tests/test_lr_decay_clock.py | confirmed within scope (time to criterion); inconclusive (solo wins) | F-079, F-080, F-082a, F-083, F-084, EXP-6A, F-082b, EXP-6B, F-013 ... | E01, E03, E04 | W10 (P0) + W36 | Planned in W10; campaign K2 (also W36) | 4 (E04) | 14.1/20.8 | pending |
| CW-012 | Learning-rate floors and realised-rate tracking | 3.1 | **partial**; lr_min applies to linear and cosine only (reinforce.py:145,182-185); the lesson branch (:176-177) has no floor; applied rate logged under instrument (:995) | exploratory | TD-081, RQ-080, H-108, RETRO_CURRICULUM_OPT | E02 | W12 (P0) | Planned in W12; campaign K2 | 1 (E04) | 25.4/37.4 | pending |
| CW-013 | Gradient clipping (global norm) and clip-level sensitivity | 3.1 | **implemented**; training/reinforce.py:123 (max_grad_norm 5.0), :938-956 (_clip); pre-clip logging :931-947,967-975 when instrument is on | untested | none | A10 | W40 (P1) | Planned in W40; campaign K1 | 3 (E03 (P1/P2 part)) | 13.5/20.1 | pending |
| CW-014 | Target-KL stopping | 3.1 | **integrated**; training/ppo.py:42 (default None), :176-190 (stop after a whole pass), :217 (_batch_kl); tests/test_ppo_options.py | inconclusive | F-078, RQ-057, RQ-071, H-102, H-103 | B19 | none + W33 | Complete as a stopping rule; further arms in W33; campaign K2 | 0 (E05) | 0 (done); conditional arm in W33 17.5/25.8 | pending |
| CW-015 | Gradient scaling and normalisation (advantage, clip, per-layer scale) | 3.1 | **implemented**; advantage standardisation ppo.py:113, reinforce.py:886; per-layer pre-clip norms and step ratios reinforce.py:967-990 (instrument) | untested | none | A10, A14 | W40 (P1), W30 (P0) | Planned in W40, W30; campaign K1 | 1 (E03 (P1/P2 part), E01) | 14.0/21.0 | pending |
| CW-016 | L2 (ridge) penalty | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B02 | W06 (P0), W24 (P0) | Planned in W06, W24; campaign K3 | 1 (E05) | 11.5/17.0 | pending |
| CW-017 | L1 (lasso) penalty | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B01 | W06 (P0), W41 (P1) | Planned in W06, W41; campaign K3 | 1 (E05) | 19.5/28.7 | pending |
| CW-018 | Decoupled weight decay | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B03, A04 | W06 (P0), W23 (P0) | Planned in W06, W23; campaign K3 | 1 (E05, E03) | 8.1/12.0 | pending |
| CW-019 | Generalised Tikhonov (penalty toward a reference) | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | F-011, F-015, RQ-011 | B04, B05 | W06 (P0), W55 (P2), W15 (P0) | Planned in W06, W55, W15; campaign K3 | 6 (E05) | 8.9/13.8 | pending |
| CW-020 | Additive Gaussian observation noise | 3.2 | **missing**; none; the place is brain/neural.py:195 (seen vector); config chaos is action randomisation, not observation noise | untested | none | B06, B21, B22 | W06 (P0), W24 (P0) | Planned in W06, W24; campaign K3 | 7 (E05) | 11.5/17.0 | pending |
| CW-021 | Dropout | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B09, B21 | W06 (P0), W24 (P0) | Planned in W06, W24; campaign K3 | 3 (E05) | 11.5/17.0 | pending |
| CW-022 | Multiplicative Gaussian and activation noise | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B08, B07 | W06 (P0), W41 (P1) | Planned in W06, W41; campaign K3 | 6 (E05 (P1 part)) | 19.5/28.7 | pending |
| CW-023 | Symmetry-aware augmentation | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B10 | W06 (P0), W55 (P2) | Planned in W06, W55; campaign K3 Use case: Isolated prototype: reflect the 50-number vector and the 16-action labels on imitation data only, after a rule-by-rule proof that each input and action has a mirror. | 7.5 (E05) | 6.6/9.8 | pending |
| CW-024 | Early stopping and checkpoint selection | 3.2 | **partial**; imitation best-validation-loss genome training/imitation.py:392-394; RL champion training/common.py:142 (champion_key); criterion stop in run_confirmation | exploratory | F-035, RETRO_LEARNING_DYNAMICS | B11 | W01 (P0) | Planned in W01; campaign K3 | 1 (E05) | 1.0/1.7 | pending |
| CW-025 | Implicit regularisation (batch, rate, initialisation effects on norms and sensitivity) | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | F-083, F-084a | B12 | W05 (P0) | Planned in W05; campaign K3 | 3 (E05) | 1.0/1.5 | pending |
| CW-026 | Neural-policy ensembling | 3.2 | **missing**; none; brain/voting.py:114 (VotingBrain) is a hand-written ballot among rules, not an ensemble of learned policies | untested | F-063, F-081 | B13 | W05 (P0) | Planned in W05; campaign K3 | 3 (E05) | 1.0/1.5 | pending |
| CW-027 | Bayesian and MAP interpretation, parameter uncertainty | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | H-115 | B14 | W55 (P2) | Planned in W55; campaign K3 | 7.5 (E05) | 5.7/8.3 | pending |
| CW-028 | Entropy bonus (fixed, conditional, adaptive) | 3.2 | **integrated**; bonus 0.01 fixed: training/reinforce.py:111, ppo.py:164,175, reinforce.py:902; normalised entropy recorded with the lesson menu size, reinforce.py:1033-1042 (lesson-level, not per-state legal count) | preliminary | F-011, F-012, F-013, EXP-1.4, EXP-5, RQ-081 | B15, B16, D11 | W10 (P0), W41 (P1) | Planned in W10, W41; campaign K3 | 9 (E05, E05 (P1 part)) | 32.7/48.1 | pending |
| CW-029 | Explicit KL penalty (rollout-relative or teacher-relative) | 3.2 | **missing**; k3 estimator exists as a stopping test only: training/ppo.py:217 | untested | F-011, F-015, F-078, RQ-011 | B17, B18 | W41 (P1), W15 (P0) | Planned in W41, W15; campaign K3 | 6 (E05 (P1 part), E05) | 20.8/31.3 | pending |
| CW-030 | Label smoothing | 3.2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D04 | W06 (P0) | Planned in W06; campaign K3 | 1 (E05) | 0.9/1.4 | pending |
| CW-031 | Knowledge distillation with soft targets | 3.2 | **missing**; hard labels only: training/imitation.py:200-204 records the chosen action; the teacher ballot (brain/voting.py:45) is not kept | untested | F-008 | D03 | W06 (P0) | Planned in W06; campaign K3 | 3 (E05) | 0.9/1.4 | pending |
| CW-032 | Zero initialisation | 3.3 | **validated**; brain/initializers.py:21; tests/test_initializers.py | confirmed within scope | F-056a, EXP-1.3 | C01 | none | Complete, no package; campaign K4 | 0 (E06) | 0 (complete) | pending |
| CW-033 | Ones and constant initialisation | 3.3 | **validated**; brain/initializers.py:27,33 | confirmed within scope | F-056a, EXP-1.3 | C01 | none | Complete, no package; campaign K4 | 0 (E06) | 0 (complete) | pending |
| CW-034 | Random uniform and normal initialisation | 3.3 | **validated**; brain/initializers.py:42,48; NeuralConfig.init_scale 0.05 (config.py:77) | untested | none | C02 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-035 | Xavier uniform (current default) | 3.3 | **integrated**; brain/initializers.py:57; default config.py:75; critic hard-coded to it, training/reinforce.py:567 | requires replication | F-056b, EXP-1.3, TD-088 | C03 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-036 | Xavier normal | 3.3 | **validated**; brain/initializers.py:65 | untested | none | C04 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-037 | He uniform | 3.3 | **validated**; brain/initializers.py:73 | requires replication | F-056b, EXP-1.3 | C05 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-038 | He normal | 3.3 | **validated**; brain/initializers.py:81 | untested | none | C06 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-039 | LeCun uniform and normal | 3.3 | **validated**; brain/initializers.py:89,97 | untested | none | C07, C08 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 2 (E06) | 4.0/5.6 | pending |
| CW-040 | Orthogonal initialisation | 3.3 | **validated**; brain/initializers.py:108-127 (wide layers fixed in 07ac5d8); tests/test_initializers.py:38,48 | untested | TD-084 | C09 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-041 | Identity initialisation | 3.3 | **partial**; brain/initializers.py:130; test covers square 4x4 only | untested | none | C10 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-042 | Sparse initialisation | 3.3 | **validated**; brain/initializers.py:136; NeuralConfig.sparsity 0.1 (config.py:79) | untested | none | C11 | W06 (P0), W21 (P0) | Planned in W06, W21; campaign K4 | 1 (E06) | 4.0/5.6 | pending |
| CW-043 | Tanh (current default) | 3.3 | **integrated**; brain/initializers.py:226-233 (np.tanh); config.py:73 | untested | none | C13 | none | Complete, no package; campaign K4 | 0 (E06) | 0 (complete) | pending |
| CW-044 | Sigmoid | 3.3 | **validated**; brain/initializers.py:211; derivative :256; finite-difference check tests/test_research.py:20 | untested | none | C14 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-045 | ReLU | 3.3 | **validated**; brain/initializers.py:199; deepening exact only under ReLU, brain/grow.py:83, tests/test_grow.py | untested | none | C15 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-046 | Leaky ReLU | 3.3 | **validated**; brain/initializers.py:205 | untested | none | C16 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-047 | SELU | 3.3 | **validated**; brain/initializers.py:217 | untested | none | C17 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-048 | GELU | 3.3 | **missing**; none (ACTIVATIONS has five entries, brain/initializers.py:226) | untested | none | C18 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-049 | SiLU or Swish | 3.3 | **missing**; none | untested | none | C19 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 1 (E06) | 5.2/7.7 | pending |
| CW-050 | Observation scaling (hand-scaled inputs) | 3.4 | **partial**; perception.py:145 (to_vector) scales distances to [0, 1]; no running standardisation | untested | none | C30 | W06 (P0) | Planned in W06; campaign K4 | 1 (E06) | 0.9/1.4 | pending |
| CW-051 | BatchNorm | 3.4 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | C21 | W06 (P0) | Planned in W06; campaign K4 | 3 (E06 (P1 part)) | 0.9/1.4 | pending |
| CW-052 | LayerNorm | 3.4 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | C22 | W06 (P0), W42 (P1) | Planned in W06, W42; campaign K4 | 3 (E06 (P1 part)) | 5.2/7.7 | pending |
| CW-053 | RMSNorm | 3.4 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | C23 | W06 (P0) | Planned in W06; campaign K4 | 1 (E06 (P1 part)) | 0.9/1.4 | pending |
| CW-054 | Residual connections and pre-norm blocks | 3.4 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | C24, MX-F20 | W06 (P0), W42 (P1), W26 (P0) | Planned in W06, W42, W26; campaign K4 | 6 (E06 (P1 part), E08) | 23.7/34.9 | pending |
| CW-055 | muP (maximal update parameterisation), including unit-scale muP | 3.4 and 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | F-054, F-055, RQ-004 | C12 | W56 (P2) | Planned in W56; campaign K4 | 7.5 (E06) | 60.0/80.0 | pending |
| CW-056 | Width, depth and shape of the MLP (historical size comparisons) | 3.3 and 3.4 | **partial**; NeuralConfig.hidden_layers config.py:71; brain/mlp.py:17 | preliminary | F-054, F-055, F-033, H-088, RQ-004, EXP-1.2, EXP-4.1, EXP-2.4 | C25 | W22 (P0) | Planned in W22; campaign K4 | 7.5 (E06) | 29.7/43.7 | pending |
| CW-057 | Manual forward and backward pass with gradient checks | 3.5 | **validated**; brain/mlp.py:100-170 (forward, forward_cached, backward); tests/test_research.py:20 (finite differences for every activation) | untested | none | NOT IN MATRIX (foundation; C20 covers only "no normalisation") [proposed row C32] | none | Complete, no package; campaign K5 | 0 | 0 (none planned) | pending |
| CW-058 | Jacobian and feature sensitivity on fixed probe states | 3.5 | **missing**; none; the backward pass (brain/mlp.py:139) could return input gradients but no routine does | untested | none | MX-G07 (G07 covers attribution, not Jacobians or parameter-linearised features (partial cover; new row A19)) | W45 (P1) | Planned in W45; campaign K5 | 3 (E11) | 2.3/3.6 | pending |
| CW-059 | Hessian and curvature (leading eigenvalue, fixed-batch slices) and the learning-rate stability bound | 3.5 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (new row A20) | E-new (E01 extension) | Planned in E-new (E01 extension); campaign K5 Use case: Isolated prototype: power iteration on a fixed minibatch of saved states with frozen old log-probabilities; compare the largest eigenvalue with 2 / lr for a run that diverged. | 3 (E-new) | 0.2/0.3 (games-free, saved states) | pending |
| CW-060 | Vanishing and exploding gradients, saturation, dead units | 3.5 | **validated**; per-layer pre-clip gradient norms reinforce.py:967-975 (instrument); no saturation or dead-unit count | untested | H-112 | A14, A16 | W30 (P0) | Planned in W30; campaign K5 | 1 (E01) | 0.5/0.9 | pending |
| CW-061 | Activation RMS per layer on a fixed probe bank | 3.5 | **missing**; none (brain/mlp.py:130 hidden_activations returns activations but nothing aggregates them) | untested | none | NOT IN MATRIX (new row A17) | E-new (E01 extension) | Planned in E-new (E01 extension); campaign K5 | 1.5 (E-new) | 0 (reads W08 instrumented runs) | pending |
| CW-062 | Relative update magnitude //dW/////W// per layer, actor and critic | 3.5 | **validated**; training/reinforce.py:979-990 (diag_step_ratio_*_layer*, whole-update, instrument != off); tests/test_instrumentation.py:241 | untested | none | A14 | W30 (P0) | Planned in W30; campaign K5 | 0 (E01) | 0.5/0.9 | pending |
| CW-063 | Feature-update RMS (probe-state activations before and after an update) | 3.5 | **missing**; none | untested | none | NOT IN MATRIX (new row A17) | E-new (E01 extension) | Planned in E-new (E01 extension); campaign K5 | 1.5 (E-new) | 0 (with CW-061) | pending |
| CW-064 | Gradient noise (variance, signal to noise) | 3.5 | **partial**; inputs only: per-minibatch gradient lengths logged, reinforce.py:967-975; no noise-scale estimator | untested | F-083, F-084a | A15 | W30 (P0) | Planned in W30; campaign K5 | 3 (E01) | 0.5/0.9 | pending |
| CW-065 | Gradient direction similarity (batch and lesson cosine) | 3.5 | **partial**; none (estimator not implemented) | untested | F-083, F-084a | E28, A15 | W13 (P0), W30 (P0) | Planned in W13, W30; campaign K5 | 3 (E01) | 23.2/34.1 | pending |
| CW-066 | Weight and gradient SVD | 3.5 | **missing**; none for weights or gradients; PCA only on behaviour descriptors, analyses/scripts/retro_behaviour/retro_behaviour.py | untested | none | MX-G02 | W05 (P0) | Planned in W05; campaign K5 | 1 (E11) | 1.0/1.5 | pending |
| CW-067 | Effective rank and rank bound of gradient and update matrices | 3.5 | **missing**; none | untested | H-112 | A16, MX-G02 | W30 (P0), W05 (P0) | Planned in W30, W05; campaign K5 | 0 (E01, E11) | 1.5/2.4 | pending |
| CW-068 | Rollout batch scaling (games per update) | 3.5 | **integrated**; RLConfig.episodes_per_epoch; interactions counted training/reinforce.py:477,1152 | confirmed within scope | F-012, F-017, F-018, F-083a, F-084, EXP-5b.1, EXP-6E, EXP-6F | E08 | none + W14, W35, W36 (O-22), W37 (O-13) | Complete as a stopping rule; further arms in W14, W35, W36 (O-22), W37 (O-13); campaign K2 | 0 (E04) | 0 (done for 64 and 128); replication in W35/W36, ladder in W37 | pending |
| CW-069 | Optimiser minibatch size and passes (actual optimiser steps) | 3.5 | **integrated**; PPOConfig.minibatch_size 256, update_epochs 4 (training/ppo.py:34-36); steps per update not recorded (Adam.t exists, brain/mlp.py:200) | untested | F-077, TD-086, F-083, F-084a | E09, E25, E24 | W34 (P1), W13 (P0) | Planned in W34, W13; campaign K2 | 7 (E02) | 27.2/39.9 | pending |
| CW-070 | Learning-rate versus batch-size response curves and optimum-rate fit | 3.5 | **partial**; sweeps exist as scripts only; no response-curve analysis | preliminary | F-013, F-083, EXP-1.4, F-012, F-017, F-018, F-083a, EXP-5b.1 | E03, E08, E09 (no joint row (new row E30)) | W10 (P0), W34 (P1) | Planned in W10, W34; campaign K2 | 0 (E04, E02) | 18.6/27.5 | pending |
| CW-071 | Loss landscapes, local sensitivity and implicit bias on frozen batches | 3.5 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | B12 | W05 (P0) | Planned in W05; campaign K5 | 0 (E05) | 1.0/1.5 | pending |
| CW-072 | Behavioural cloning (supervised multiclass) | 3.6 | **integrated**; training/imitation.py:153-218 (collection), :350-395 (step_epoch); tests/test_imitation.py | preliminary | F-005, F-054, F-056b, TD-083, TD-085, EXP-1.1, EXP-1.3, EXP-2 | D01 | none + W07, W16 | Complete as a stopping rule; further arms in W07, W16; campaign K6 | 0 | 0 (complete) | pending |
| CW-073 | Maximum likelihood (cross-entropy as negative log-likelihood) | 3.6 | **validated**; training/imitation.py:373-390 (gradient (p - onehot)/batch) | untested | none | D02 | none | Complete, no package; campaign K6 | 0 | 0 (complete) | pending |
| CW-074 | REINFORCE with a learned baseline | 3.6 | **integrated**; training/reinforce.py:842-935 (_update); tests/test_methods.py | preliminary | F-006, F-010, F-016, F-025, EXP-1.1, EXP-3, EXP-5 | D05 | W43 (P1) + W16, W17 (O-12) | Planned in W43; campaign K6 (also W16, W17 (O-12)) | 3 | 13.4/19.7 | pending |
| CW-075 | Value approximation (mean squared error critic) | 3.6 | **integrated**; critic training/reinforce.py:567,571,918; value_hidden (32,) :113; value_learning_rate 3e-3 :109 | untested | none | D06 | W43 (P1) | Planned in W43; campaign K6 | 3 | 13.4/19.7 | pending |
| CW-076 | PPO clipped surrogate, GAE and PPO diagnostics | 3.6 | **integrated**; training/ppo.py:32,38,51-66,149; clip fraction, approximate KL, explained variance ppo.py:196-204 (instrument) | preliminary | F-004, F-006, F-014, F-039a, F-039b, EXP-4.8, EXP-5, EXP-6, F-046 ... | D09, D08, D07 | W43 (P1), W18 (P0) | Planned in W43, W18; campaign K6 | 5 | 19.8/29.0 | pending |
| CW-077 | Discounted returns and effective horizon (half-life) | 3.6 | **integrated**; training/reinforce.py:829-840; RewardConfig.discount 0.98, half-life stated config.py:119 | preliminary | F-016, F-032, F-038, F-050, RQ-032, F-037, EXP-4.3, EXP-4.8 | D10 | W18 (P0) | Planned in W18; campaign K6 | 0 | 6.3/9.3 | pending |
| CW-078 | Curriculum learning (lessons, masks, promotion, retention) | 3.6 | **integrated**; training/common.py:414-451 (CurriculumConfig), :697 (Curriculum); training/retention.py:26; masks brain/neural.py:172 | inconclusive (lessons against no lessons, RQ-007); confirmed within scope (promotion-bar design facts) | F-019, F-027, F-028, F-029, F-030, F-031, F-032, RQ-007, RQ-040 ... | E12, E13, E15, E17 (parameters have rows E12 to E17; the core claim (lessons against straight-to-field) has no row (new row E31)) | W11 (P0), W03 (P0) + W19 (O-16) | Planned in W11, W03; campaign K2 (also W19 (O-16)) | 5 (E04) | 23.4/34.6 (W11, W03 shares) plus W19 10.0/15.0 | pending |
| CW-079 | Transfer learning (warm starts, fine-tuning variants) | 3.6 | **partial**; warm start imitation to PPO: training/reinforce.py (warm genome); no partial-freeze option | preliminary | F-002, F-008, F-011, F-015, RQ-002, RQ-008, F-054, F-056b, F-005 ... | MX-H02, D01 | W46 (P1) + W15, W16 | Planned in W46; campaign K6 (also W15, W16) | 3 (E07) | 3.0/4.6 | pending |
| CW-080 | Neuroevolution (GA, NEAT, hybrid) | 3.6 | **integrated**; training/genetic.py; training/neat.py; brain/neat.py:564; tests/test_evolution_fixes.py, tests/test_neat_growth.py | preliminary | F-007, F-061, F-071, F-072, F-073, RQ-009, RQ-023, RQ-024, RQ-027 ... | D21, D22, D23 | W25 (P0), W57 (P2) + W02 (audit) | Planned in W25, W57; campaign K6 (also W02 (audit)) | 22.5 | 13.5/20.8 | pending |
| CW-081 | Q-learning and DQN | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D12 | W43 (P1) | Planned in W43; campaign K6 | 7.5 (E13) | 13.4/19.7 | pending |
| CW-082 | Experience replay and off-policy methods | 3.6 | **missing**; PPO reuses data only through update_epochs inside one iteration, training/ppo.py:126 | untested | none | D13 | W57 (P2) | Planned in W57; campaign K6 | 7.5 (E13) | 11.0/16.2 | pending |
| CW-083 | Self-supervised learning (future, masked or dynamics prediction) | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D14, MX-G17 | W43 (P1), W45 (P1) | Planned in W43, W45; campaign K6 | 15 (E13, E11) | 15.7/23.3 | pending |
| CW-084 | Multi-task learning (mixed lessons against sequential) | 3.6 | **partial**; sequential curriculum only, training/common.py:697 | exploratory | F-031, F-032, RQ-040, EXP-4.1, EXP-5.3 | D15 | W57 (P2) | Planned in W57; campaign K2 | 3 | 11.0/16.2 | pending |
| CW-085 | Meta-learning | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D16 | none | Documented limitation (post-June 14): no recurrent state in the policy (feed-forward only), and the benefit needs a distribution of tasks wider than the current ladder; campaign K6 Use case: Research extension: first-order MAML or Reptile over a family of arena and opponent tasks with a feed-forward policy, after the generalisation panel (W04) fixes a task distribution. | 15 | post-June: not estimated; post-June | pending |
| CW-086 | Reward modelling | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D17 | none | Documented limitation (post-June 14): needs the owner's decision on a synthetic preference oracle; no human preference data may be fabricated, item 13; campaign K6 Use case: Isolated prototype on a synthetic preference oracle (preferences from a scripted rule, labelled synthetic) to test the pipeline end to end; no human preference data may be invented. | 7.5 | post-June: not estimated; prototype about 5 h | pending |
| CW-087 | DPO and implicit reward models | 3.6 and 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D18 | none | Documented limitation (post-June 14): post-June 14, same reason as D17; campaign K6 Use case: Isolated prototype: DPO loss on synthetic trajectory pairs with the imitation champion as reference; unit test that the implicit reward recovers a known scripted reward. | 7.5 | post-June: not estimated; prototype about 5 h | pending |
| CW-088 | Contrastive representation learning | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D19, MX-G12 | W57 (P2), W45 (P1) | Planned in W57, W45; campaign K6 | 10.5 (E11) | 13.3/19.8 | pending |
| CW-089 | Reparameterisation gradient estimator | 3.6 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | D20 | none | Documented limitation (post-June 14): the discrete menu leaves the reparameterisation trick nothing to differentiate through; a continuous-action simulator extension is needed; campaign K6 Use case: Research extension: needs a continuous-action simulator variant (movement vector instead of the 16-item menu); a two-line check of the estimator on a toy Gaussian policy can be a unit test now. | 15 | post-June: not estimated; post-June | pending |
| CW-090 | Fixed dense MLP baseline (50 inputs, 64 x 32, 16 actions) | 3.7 | **validated**; perception.py:221 (VECTOR_SIZE 50); brain/neural.py:31 (MENU_SIZE 16); config.py:71; 5,872 parameters (MLP([50,64,32,16])) | preliminary | F-054, F-058 | MX-F01 | W01 (P0) | Planned in W01; campaign K7 | 1 (E08) | 1.0/1.7 | pending |
| CW-091 | NEAT, topology search and function-preserving growth | 3.7 | **integrated**; brain/neat.py, training/neat.py; brain/grow.py:22 (widen), :83 (deepen, ReLU only), :61,107 (Adam state); training/reinforce.py:755-775 | preliminary | F-057, F-058, F-061, RQ-030, F-071, EXP-4.7, EXP-1, EXP-4.2 | D22, C26, C28 | W25 (P0), W51 (P1) | Planned in W25, W51; campaign K7 | 6 (E06) | 11.0/17.0 | pending |
| CW-092 | CNN | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F04, MX-F23 | W44 (P1) | Planned in W44; campaign K7 | 10.5 (E08) | 16.0/23.7 | pending |
| CW-093 | Receptive fields, pooling, stride, padding, translation equivariance | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F05, MX-F06, MX-F07 | W44 (P1) | Planned in W44; campaign K7 | 5 (E08) | 16.0/23.7 | pending |
| CW-094 | Depthwise separable and dilated convolutions | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F08 | W44 (P1) | Planned in W44; campaign K7; build only; the matrix defers the experiment (patch too small) Use case: Isolated prototype built only after CW-092; the matrix defers the experiment because a 17 by 17 patch is too small for the saving to show. | 3 (E08) | 16.0/23.7 | pending |
| CW-095 | GNN and message passing | 3.7 | **missing**; none; Perception.nearby_players supplies the node list | untested | none | MX-F09, MX-F10 | none | Documented limitation (post-June 14): needs F24 entity interface and F16 as the stronger baseline; the number of visible entities is not measured, so the benefit over attention is unknown; campaign K7 Use case: Isolated prototype on the entity interface (F24) once an entity-attention baseline exists. | 10.5 (E08) | post-June: about 20 h (assumes 8 cells) | pending |
| CW-096 | Graph pooling and DiffPool | 3.7 and 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F11 | none | Documented limitation (post-June 14): a graph of at most 23 other tributes does not need coarsening; implement only as a teaching module; campaign K7 Use case: Teaching module only: a graph of at most 23 other tributes does not need coarsening; test on a synthetic clustering task. | 3 (E08) | post-June: with F09 | pending |
| CW-097 | RNN, GRU, LSTM (persistent hidden state) | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F12, MX-F13, MX-F14, MX-F25 | W58 (P2), W26 (P0) | Planned in W58, W26; campaign K7 | 19 (E08) | 40.8/59.9 | pending |
| CW-098 | State-space models (S4, Mamba) | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F15 | none | Documented limitation (post-June 14): needs the recurrent trainer first; episodes are at most 576 ticks, so the long-range advantage is not obviously needed; campaign K7 Use case: Research extension after the recurrent trainer path (E08) exists; episodes are at most 576 ticks, so the long-range advantage is unproven. | 7.5 (E08) | post-June: about 20 h (assumed) | pending |
| CW-099 | Entity attention and entity-set interface | 3.7 | **missing**; Perception.nearby_players exists (perception.py); to_vector keeps one tribute | untested | none | MX-F16, MX-F24 | W26 (P0) | Planned in W26; campaign K7 | 10.5 (E08) | 18.5/27.2 | pending |
| CW-100 | Multihead and temporal attention, transformer blocks, positional encoding | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F17, MX-F18, MX-F19, MX-F20 | W26 (P0), W58 (P2) | Planned in W26, W58; campaign K7 | 7 (E08) | 40.8/59.9 | pending |
| CW-101 | Kernelized and linear attention | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F21 | none | Documented limitation (post-June 14): windows and entity sets are too short for quadratic cost to bind; build as a unit-tested teaching module if time remains; campaign K7 Use case: Isolated prototype as a drop-in for CW-099 that compares output error and cost for entity-set sizes 4 to 24. | 3 (E08) | post-June: 4 cells = 7 h expected, 10 h conservative | pending |
| CW-102 | Mixture of experts | 3.7 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-F22 | none | Documented limitation (post-June 14): no evidence capacity is limiting, and 16-unit nets match 64x32 for warm learners in RETRO Question 5; test F01 capacity sweep first; campaign K7 Use case: Isolated prototype: top-k gate over small experts on the imitation task, measuring specialisation and utilisation. | 3 (E08) | post-June: 8 cells = 12 h expected, 17 h conservative (assumed) | pending |
| CW-103 | Live activation visualisation and behaviour telemetry | 3.8 | **integrated**; ui/session.py:698 (hidden_activations); research/telemetry.py:55 (BehaviorTelemetry) | untested | none | NOT IN MATRIX (foundation; new row G19) | none | Complete, no package; campaign K8 | 0 | 0 (none planned) | pending |
| CW-104 | PCA and SVD of features or behaviour | 3.8 | **partial**; analyses/scripts/retro_behaviour/retro_behaviour.py (2 components on 18 descriptors, 247 champions); no activation or weight use | exploratory | RETRO_BEHAVIOUR | MX-G01 | W05 (P0) | Planned in W05; campaign K8 | 1 (E11) | 1.0/1.5 | pending |
| CW-105 | K-means and spectral clustering of champions | 3.8 | **partial**; k-means k=7 with silhouette 0.40 and a Ward cross-check in retro_behaviour.py; spectral clustering none | exploratory | none | MX-G03, MX-G04 (G03 partial; assessment says "missing systematic analysis") | W05 (P0), W45 (P1) | Planned in W05, W45; campaign K8 | 2 (E11) | 3.3/5.1 | pending |
| CW-106 | Linear probing | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G06 | W45 (P1) | Planned in W45; campaign K8 | 3 (E11) | 2.3/3.6 | pending |
| CW-107 | Autoencoder and denoising autoencoder | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G13, MX-G14, MX-I01 | W45 (P1) | Planned in W45; campaign K8 | 7 (E11) | 2.3/3.6 | pending |
| CW-108 | VAE | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G15, MX-I02 | W45 (P1) | Planned in W45; campaign K8 | 6 (E11) | 2.3/3.6 | pending |
| CW-109 | Variational information bottleneck | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G16 | W45 (P1) | Planned in W45; campaign K8 | 3 (E11) | 2.3/3.6 | pending |
| CW-110 | Counterfactual feature attribution and input ablation | 3.8 | **missing**; input_mask hides inputs per lesson (brain/neural.py:172); no post-hoc ablation script | untested | none | MX-G07, MX-G09 | W45 (P1), W05 (P0) | Planned in W45, W05; campaign K8 | 1 (E11) | 3.3/5.1 | pending |
| CW-111 | Post-training hidden-unit ablation | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G08 | W45 (P1) | Planned in W45; campaign K8 | 1 (E11) | 2.3/3.6 | pending |
| CW-112 | Representation similarity (CKA, RSA) and metric learning | 3.8 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G11, MX-G12 | W05 (P0), W45 (P1) | Planned in W05, W45; campaign K8 | 3 (E11) | 3.3/5.1 | pending |
| CW-113 | Mechanistic interpretability | 3.8 | **missing**; live visualisation only (CW-103) | untested | none | MX-G10 | W45 (P1) | Planned in W45; campaign K8 | 7.5 (E11) | 2.3/3.6 | pending |
| CW-114 | Persistent parallel rollout workers | 3.9 | **integrated**; training/common.py:1058-1140 (process pool); tests/test_worker_pool.py | preliminary | F-009 | MX-H14 | W30 (P0) | Planned in W30; campaign K9 | 1 (E07) | 0.5/0.9 | pending |
| CW-115 | Vectorised computation and batched inference | 3.9 | **missing**; NumPy forward pass; numba perception prototype on branch proto-numba only (perception_numba.py, not merged) | untested | F-009 | MX-H12, MX-H13, MX-H18 | W46 (P1), W59 (P2) | Planned in W46, W59; campaign K9 | 19 (E07) | 9.5/14.6 | pending |
| CW-116 | Distributed gradients and ring all-reduce | 3.9 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-H16, MX-H17 | W46 (P1) | Planned in W46; campaign K9 | 6 (E07) | 3.0/4.6 | pending |
| CW-117 | Accelerator-native training (GPU, Apple MPS) | 3.9 | **missing**; none in requirements.txt; PyTorch present only in the experiment interpreter | untested | none | MX-H15 | W46 (P1) | Planned in W46; campaign K9 Use case: Backend decision lives in the PyTorch plan lane; this audit records the dependency only. | 7.5 (E07) | 3.0/4.6 | pending |
| CW-118 | Tensor rematerialisation (gradient checkpointing) | 3.9 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-H08 | W59 (P2) | Planned in W59; campaign K9 Use case: Teaching module: recompute activations of a 5,872-parameter MLP and show memory is irrelevant at this size; unit test only. | 3 (E07) | 6.5/10.0 | pending |
| CW-119 | Mixed precision | 3.9 | **missing**; arrays are float64 by default; no reduced-precision path | untested | none | MX-H07 | W46 (P1) | Planned in W46; campaign K9 Use case: Numerics check: float32 and float16 forward passes against float64 on saved champions (action agreement rate). | 3 (E07) | 3.0/4.6 | pending |
| CW-120 | Post-training quantisation and quantisation-aware training | 3.9 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-H05, MX-H06 | W05 (P0), W59 (P2) | Planned in W05, W59; campaign K9 | 4 (E07) | 7.5/11.5 | pending |
| CW-121 | Magnitude and structured pruning | 3.9 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-H03, MX-H04, C27 | W05 (P0), W51 (P1) | Planned in W05, W51; campaign K9 | 7 (E07, E06) | 9.5/14.0 | pending |
| CW-122 | LoRA and parameter-efficient fine-tuning | 3.9 | **missing**; full fine-tuning only (warm start); no freeze option | untested | F-008, F-011, F-015 | MX-H01, MX-H02 | W46 (P1) | Planned in W46; campaign K9 | 3 (E07) | 3.0/4.6 | pending |
| CW-123 | Early-exit models | 3.9 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-H09 | W46 (P1) | Planned in W46; campaign K9 | 3 (E07) | 3.0/4.6 | pending |
| CW-124 | Model, data and compute scaling laws | 3.9 | **partial**; none (grep of hunger_games/, experiments/, tests/ clean) | exploratory | none | MX-H10, MX-H11 | W59 (P2) | Planned in W59; campaign K9 | 10.5 (E07) | 6.5/10.0 | pending |
| CW-125 | GANs | 3.10 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-I03 | none | Documented limitation (post-June 14): unstable training, and VAE or diffusion covers the use; toy-scale implementation in P4 if the critical path has slack; campaign K10 Use case: Isolated toy-scale prototype on 32 by 32 arenas as a negative-control generator; the matrix defers it for unstable training. | 3 (E11) | post-June: under 2 h on toy data and 32 by 32 arenas (assumed) | pending |
| CW-126 | Normalizing flows | 3.10 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-I04 | none | Documented limitation (post-June 14): exact density is useful for behaviour distributions but needs I10 first; campaign K10 Use case: Isolated prototype: exact-likelihood model of the 18 behaviour descriptors (CW-104 data) to score archive coverage. | 3 (E11) | post-June: under 1 h on toy and descriptor data | pending |
| CW-127 | DDPM and DDIM diffusion | 3.10 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-I05, MX-I06 | none | Documented limitation (post-June 14): cost and need not shown; P4 toy-scale if time; campaign K10 Use case: Isolated toy-scale prototype on 32 by 32 arenas, judged by legality and diversity against the procedural generator. | 8.5 (E11) | post-June: 2 to 6 h CPU for 32 by 32 arenas (assumed; slow in numpy) | pending |
| CW-128 | Conditional generation and learned arena generation | 3.10 | **missing**; procedural generator noise.py, terrain.py, resources.py; no learned generator | untested | F-020, F-028, F-067 | MX-I07, MX-I08, MX-I11, MX-I12 | W45 (P1) | Planned in W45; campaign K10 | 16.5 (E11) | 2.3/3.6 | pending |
| CW-129 | Least squares and closed-form ridge as a linear baseline | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (new row A21) | W07 (stronger imitation baselines), extended | Planned in W07 (stronger imitation baselines), extended; campaign K6 Use case: Isolated prototype: closed-form ridge on the demonstration set predicting teacher action (one-vs-rest), a linear lower bound for CW-072 and for the stronger-imitation-baseline objective. | 1 | 0.1/0.2 (minutes of CPU on saved demonstrations) | pending |
| CW-130 | Norm-based optimisation (steepest descent in a chosen norm; unifying SGD, signSGD, Adam, Muon) | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (new row A22; related A06) | W40 | Planned in W40; campaign K1 Use case: Documentation plus a small experiment: apply each optimiser to one fixed batch and report the update under each norm; shares CW-009 and CW-008 arms. | 1 | 0 (shares W40 arms) | pending |
| CW-131 | Local linearisation of the policy around a checkpoint | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (new row A19) | E-new (E01 extension) | Planned in E-new (E01 extension); campaign K5 Use case: Isolated prototype: compare the policy change predicted by the Jacobian with the true change after one update (extends CW-058). | 2 (E-new) | 0 (with CW-058) | pending |
| CW-132 | Bad objectives and reward misspecification | 2 | **integrated**; reward terms RewardConfig config.py:115-131; potential-based shaping reinforce.py:415-426 | preliminary | F-040, F-046, F-051, F-052, RQ-016, RQ-026, RQ-034, RQ-037, RQ-042 | NOT IN MATRIX (as a row; planned as objective O-17 (W20) [proposed row D27] | W20 | Planned in W20; campaign K6 | 0 | 19.1/28.1 (W20) | pending |
| CW-133 | Ridge attention and attention decoding (key-value caching) | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (new row F28) | W26 (extension) | Planned in W26 (extension); campaign K7 Use case: Isolated prototype inside CW-100 once an attention block exists: ridge-regression attention variant and an incremental decoder with a cache, tested for exact agreement with the full computation. | 2 | 0 (with W26) | pending |
| CW-134 | Attention-map visualisation and interpretation | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G07 (G07 covers attribution generally; attention maps need F16) | W45 (P1) | Planned in W45; campaign K7 Use case: Prototype after CW-099: plot entity-attention weights over a game and test them by ablating the attended entity. | 0 (E11) | 2.3/3.6 | pending |
| CW-135 | Parameter and feature redundancy (final exam, wording pending) | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | MX-G11, MX-H03 | W05 (P0) | Planned in W05; campaign K8 Use case: Measure redundancy as duplicated hidden units (cosine of weights, CKA) in saved champions; meaning to be confirmed against the exam in phase 2. | 0 (E11, E07) | 1.0/1.5 | pending |
| CW-136 | Sequence-architecture compute accounting (final exam Q10) | 2 | **missing**; compute multiples assumed, not measured: designs/ROADMAP_JUNE_2027.md section 4.1 | untested | none | MX-F15, MX-F19 (matrix assumes 2x to 3x costs; no row for the accounting itself (new row F29)) | W58 (P2) | Planned in W58; campaign K7 | 0 (E08) | 22.3/32.7 | pending |
| CW-137 | Learning-rate convergence on a quadratic (HW 1) and its link to the Hessian | 2 | **missing**; none (grep of hunger_games/, experiments/, tests/ clean) | untested | none | NOT IN MATRIX (with new row A20) | E-new (E01 extension) | Planned in E-new (E01 extension); campaign K5 Use case: Unit-test-level check on a quadratic that the stability bound 2/lambda_max holds for the implemented step rule; ties to CW-059. | 0.5 (E-new) | 0 | pending |
| CW-138 | Game-grouped validation split for imitation (split before concatenation) | 4.1 | **missing**; training/imitation.py:329-340 concatenates all games, permutes decisions, then splits; best-validation-loss genome chosen on that split :392-394 | untested | TD-085 | NOT IN MATRIX (new row D26) | W06 (prerequisite) and W07 | Planned in W06 (prerequisite) and W07; campaign K11 | 1 | 0.5/1.0 (re-collect demonstrations and refit; new) | pending |
| CW-139 | Evaluation-bank discipline (validation versus final banks) | 4.2 | **integrated**; rotating validation seeds and fresh confirmation batches: training/imitation.py:96,466-474; training/reinforce.py (_confirmation_seed); tests/test_validation_seeds.py | preliminary | F-081, RQ-053 | NOT IN MATRIX (process, covered by STATISTICAL_REPORTING_STANDARD and O-06) [proposed row E33] | W03 | Planned in W03; campaign K11 | 0 | 0 (shared, W03) | pending |
| CW-140 | Optimiser-step and exposure accounting | 4.3 | **partial**; games, decisions, ticks recorded since 0.12.3 (reinforce.py:477,1152); optimiser steps not recorded | inconclusive | TD-086, F-083, F-084a, F-017, F-075 | E24, E28, D24 [proposed row A18] | W13 (P0), W34 (P1), W01 (P0) | Planned in W13, W34, W01; campaign K2 | 3 (E02, E01) | 28.2/41.6 | pending |
| CW-141 | Common reference-task probes across curriculum lessons | 4.4 | **partial**; retention panel only: training/retention.py:26 (earlier lessons, fixed bars) | inconclusive | F-031, F-032, RQ-040 | NOT IN MATRIX (new row E32; related E17) | W03 | Planned in W03; campaign K2 | 3 | 0.5/0.8 (games only; new) | pending |
| CW-142 | Display of stopped and censored trajectories in learning curves | 4.5 | **partial**; analyses/scripts/exp6f/analysis.py:544-552 (np.interp holds the last value flat; curve cut where under half of a cell is training; frozen) | untested | F-084, TD-087 | NOT IN MATRIX (reporting) [no row proposed: reporting or governance, TD-087 or the standard] | E16 (E-new TD-087) | Planned in E16 (E-new TD-087); campaign K11 | 1.5 (E-new) | 0 | pending |
| CW-143 | Pre-registered run-level statistics, practical margins, censoring rules | 4.6 | **partial**; designs/STATISTICAL_REPORTING_STANDARD.md (proposed standard); 6F analysis scripts apply it | untested | none | NOT IN MATRIX (governance; implemented as a standard) [no row proposed: reporting or governance, TD-087 or the standard] | E14 | Planned in E14; campaign K11 | 0 | 0 | pending |
| CW-144 | Reproducibility practice (re-execution, standardised challenges, shared data) | 7 | **partial**; goldens tests/golden, tests/test_golden.py; manifests research/manifest.py; frozen benchmark hg-env-1.0 | confirmed within scope | F-066, F-019 | MX-S01 | W30 (P0) | Planned in W30; campaign K11 | 3 (E12) | 0.5/0.9 | pending |


### 3.1 The campaigns the concepts group into

No concept is a standalone item. Each belongs to one campaign that shares arms, code and an analysis.

| Campaign | Name | Concepts | Which concepts | Packages that carry it |
|---|---|---|---|---|
| K1 | Optimiser comparison under one tuning protocol | 12 | CW-001, CW-002, CW-003, CW-004, CW-006, CW-007, CW-008, CW-009, CW-010, CW-013, CW-015, CW-130 | W23, W40, W54 (arms share the W08 Adam reference; W06 screens) |
| K2 | Curriculum-aware optimisation and the batch mechanism | 11 | CW-005, CW-011, CW-012, CW-014, CW-068, CW-069, CW-070, CW-078, CW-084, CW-140, CW-141 | W09, W10, W11, W12, W13, W14, W33, W34, W35, W36, W37, W19, W03 |
| K3 | Regularisation and generalisation | 16 | CW-016, CW-017, CW-018, CW-019, CW-020, CW-021, CW-022, CW-023, CW-024, CW-025, CW-026, CW-027, CW-028, CW-029, CW-030, CW-031 | W24, W41, W55 (screens in W06; anchors in W15) |
| K4 | Initialisation, activation, normalisation and parameterisation | 25 | CW-032, CW-033, CW-034, CW-035, CW-036, CW-037, CW-038, CW-039, CW-040, CW-041, CW-042, CW-043, CW-044, CW-045, CW-046, CW-047, CW-048, CW-049, CW-050, CW-051, CW-052, CW-053, CW-054, CW-055, CW-056 | W21, W22, W42, W56 (screens in W06) |
| K5 | Update-geometry and curvature diagnostics | 14 | CW-057, CW-058, CW-059, CW-060, CW-061, CW-062, CW-063, CW-064, CW-065, CW-066, CW-067, CW-071, CW-131, CW-137 | E01 estimators, new E17, new W62; read-outs on W08, W13, W14 instrumented runs |
| K6 | Objectives and algorithm variants | 18 | CW-072, CW-073, CW-074, CW-075, CW-076, CW-077, CW-079, CW-080, CW-081, CW-082, CW-083, CW-085, CW-086, CW-087, CW-088, CW-089, CW-129, CW-132 | W15, W16, W17, W18, W20, W25, W43, W57 |
| K7 | Architecture: memory, spatial and relational | 16 | CW-090, CW-091, CW-092, CW-093, CW-094, CW-095, CW-096, CW-097, CW-098, CW-099, CW-100, CW-101, CW-102, CW-133, CW-134, CW-136 | W26, W44, W58 (W05 and E11 gate; E07 and E08 substrate) |
| K8 | Representation and interpretability | 12 | CW-103, CW-104, CW-105, CW-106, CW-107, CW-108, CW-109, CW-110, CW-111, CW-112, CW-113, CW-135 | W05, W45 |
| K9 | Efficiency and adaptation | 11 | CW-114, CW-115, CW-116, CW-117, CW-118, CW-119, CW-120, CW-121, CW-122, CW-123, CW-124 | W46, W51, W59, W30 |
| K10 | Generative and scenario models | 4 | CW-125, CW-126, CW-127, CW-128 | W45 (descriptor models); toy prototypes outside the packages |
| K11 | Evaluation, reporting and reproducibility | 5 | CW-138, CW-139, CW-142, CW-143, CW-144 | W01, W03, W30, E14, E16; new W62 for the grouped-split rerun |

## 4. (b) Assessment claims checked against the code

### 4.1 Merged changes the assessment predates

| Commit | What it changed | Assessment statements it touches |
|---|---|---|
| `d691004` per-update diagnostics, `RLConfig.instrument` (off, basic, full) | Records clip fraction, approximate KL, explained variance, pre-clip gradient norm (global mean and max, per layer), clipped share, whole-update step norm and step-to-weight ratio (global and per layer), Adam's second-moment root and the applied rate, for actor and critic; `full` adds entropy before and after and KL per pass. Off by default; behaviour-neutrality tests in `tests/test_instrumentation.py`. | 3.1 gradient clipping and gradient scaling; 3.5 vanishing gradients, relative update magnitude, gradient noise inputs; 3.6 PPO diagnostics; section 6 package P1. |
| `77898c4` 210 s cooldown and thermal gate | The orchestrator waits 210 s between runs and holds launches on a critical thermal reading. Adds 0.058 h to every run on the roadmap basis. | Section 5.3 (wall time as a survival-analysis axis); any compute estimate. |
| `07ac5d8` orthogonal initialiser | Wide layers (fan_in below fan_out, 50 into 64) no longer zero-pad 14 columns; tests at `tests/test_initializers.py:48`. Registered as TD-084, resolved. | 3.3 orthogonal initialisation. |

### 4.2 Claim by claim

Verdicts: accurate; accurate with a qualification; outdated (true of an earlier commit); inaccurate. A "correction" is
applied in the assessment file.

| # | Assessment claim (section) | Verdict | Evidence in the code |
|---|---|---|---|
| 1 | `MLP.apply_gradients()` implements a direct gradient step (3.1) | Accurate, qualified | `brain/mlp.py:171`. Nothing calls it: no caller in `hunger_games/`, `experiments/` or `tests/`. It is dead and untested, so "implemented" overstates it. Correction. |
| 2 | Minibatches are used, mainly with Adam (3.1) | Accurate | `training/ppo.py:126-131`, `training/imitation.py:373-390`; every update goes through `Adam`. |
| 3 | No standalone momentum optimiser (3.1) | Accurate | Momentum exists only as Adam's first moment, `brain/mlp.py:190-196`. |
| 4 | Adam defaults beta1 0.9, beta2 0.999, epsilon 1e-8; separate policy and value optimisers (3.1) | Accurate | `brain/mlp.py:182`; `training/reinforce.py:569-571`. The critic is built with `"xavier_uniform"` hard-coded (`reinforce.py:567`), so an initialiser sweep changes the actor only. TD-088 and a correction. |
| 5 | AdamW, SignSGD, Muon, Shampoo, L1, L2, Tikhonov, dropout, noise, label smoothing, GELU, SiLU, BatchNorm, LayerNorm, RMSNorm, residuals, muP, GNN, attention and recurrent networks are missing (3.1 to 3.7) | Accurate | `grep -rIi` of the technique names over `hunger_games/`, `experiments/`, `tests/` returned nothing. The two near-misses: `chaos` is action randomisation in the game, not observation noise; `VotingBrain` is a hand-written ballot, not an ensemble. |
| 6 | Learning-rate schedules constant, linear, cosine and lesson-based exponential were tested in experiment 6 (3.1) | Accurate, qualified | `training/reinforce.py:85,143-149,166-185`. The lesson branch has no floor (`lr_min` is read only by linear and cosine; TD-081). Evidence is graded per outcome: time to criterion confirmed within scope (F-082a), solo-win benefit inconclusive (F-079, F-080). Correction. |
| 7 | Gradient clipping is a global-norm clip; monitor pre and post clip norms and clipping frequency (3.1) | Accurate, outdated on monitoring | Clip at `reinforce.py:938-956`, `max_grad_norm` 5.0 (`:123`). Since `d691004`, pre-clip norms (mean, max, per layer) and clipped share are logged when `instrument` is not off (`:967-975`). A post-clip norm is not stored separately; for the global norm it is `min(norm, 5.0)`. Correction. |
| 8 | Target-KL stops further PPO passes once policy movement passes a threshold (3.1) | Accurate | `training/ppo.py:42` (default None), `:176-190`: the check follows each whole pass, `:217` computes the k3 estimator. |
| 9 | Gradient scaling is partial; per-layer gradient scale and update diagnostics are missing or incomplete (3.1) | Outdated | Per-layer pre-clip norms and step ratios exist since `d691004` (`reinforce.py:967-990`). Still missing: gradient RMS (norms are stored, not RMS), activation statistics, optimiser-step counts. Correction. |
| 10 | Early stopping is partial (criterion stopping, stall rules, champions, target-KL) (3.2) | Accurate | Imitation keeps the best validation-loss genome (`imitation.py:392-394`); RL champions use `training/common.py:142`. The imitation validation loss is leaky (claim 33). |
| 11 | The entropy bonus is tested; consider normalising by log of the available actions (3.2) | Partly implemented | The bonus is fixed at 0.01 (`reinforce.py:111`) and enters at `ppo.py:164,175` and `reinforce.py:902`. A normalised entropy is already recorded, dividing by log of the lesson's menu size with a guard (`reinforce.py:1033-1042`); it counts the lesson mask, not the per-state legal actions. The objective itself is neither normalised nor adaptive. Correction. |
| 12 | Initialisation: zero tested (single seed), ones and constant implemented, uniform, normal, Xavier, He, LeCun, orthogonal, identity, sparse implemented (3.3) | Accurate | `brain/initializers.py:21-136`; `tests/test_initializers.py`. |
| 13 | Historical imitation validation accuracy was about 84 percent Xavier uniform, 80 He uniform, 11 all-zero (3.3) | Accurate | `docs/results/initializers/README.md` table (0.84, 0.80, 0.11); He met the criterion at epoch 28 against 70 for Xavier. The 11 percent is the share of the most common teacher action. |
| 14 | Orthogonal initialisation is implemented; inspect singular spectra (3.3) | Outdated | Before `07ac5d8` wide layers were zero-padded (TD-084, resolved). Now validated for wide and tall layers by `tests/test_initializers.py:48`. No recorded run used it. Correction. |
| 15 | Sigmoid, ReLU, leaky ReLU and SELU are implemented; GELU and SiLU are missing (3.3) | Accurate | `ACTIVATIONS` has five entries (`initializers.py:226`); derivatives checked by finite differences for every activation (`tests/test_research.py:20`). All recorded experiments used tanh. |
| 16 | Observation scaling is hand-scaled (3.4) | Accurate | `perception.py:145`; no running standardisation. |
| 17 | Jacobian and feature sensitivity are partial (3.5) | Inaccurate | No routine returns an input-to-logit Jacobian or parameter-linearised features. Only the backward pass (`mlp.py:139`) could be extended to give one. Missing. Correction. |
| 18 | Weight and gradient SVD is partial (3.5) | Inaccurate for weights and gradients | The only SVD or PCA in the repository is on 18 behaviour descriptors of 247 champions (`analyses/scripts/retro_behaviour/retro_behaviour.py`). Missing for weights, gradients and updates. Correction. |
| 19 | Relative update magnitude is missing as a systematic analysis (3.5) | Outdated | Whole-update ratio per layer, actor and critic, `reinforce.py:979-990`, tested at `tests/test_instrumentation.py:241`. It is per update, not per optimiser step, and no experiment has used it. Correction. |
| 20 | Activation RMS, feature-update RMS, gradient cosine, effective rank, Hessian are missing (3.5) | Accurate | No code. `_last_states = states[:512]` (`ppo.py:106`, `reinforce.py:872`) is the first 512 rows of the current batch, so it changes every update and is not a fixed probe bank. New matrix rows A17, A19, A20. |
| 21 | For a dense layer the raw gradient has rank at most min(batch, input dim, output dim); this links exam Q8 to the implementation (3.5) | Correct mathematics, not binding here | `MLP.backward` returns `layer_input.T @ grad` (`mlp.py:162`), shape (in, out). The PPO minibatch is 256 (`ppo.py:36`), above every layer dimension (50, 64, 32, 16), so the bound is the layer width, not the batch. The batch bound binds only for minibatches below 64. Correction. |
| 22 | Rollout batch scaling was tested in 6F (3.5) | Accurate | EXP-6F; 64 against 128 games per update confirmed within scope (F-083a); the mechanism is unidentified (F-084a, 6G design). |
| 23 | Optimiser minibatch scaling is missing as a systematic comparison (3.5) | Accurate | `minibatch_size` 256 has never been varied; steps per update are 260 at 64 games and 519 at 128 (`designs/EXP6G_MECHANISM_DESIGN.md`). |
| 24 | Behavioural cloning uses cross-entropy on teacher action labels (3.6) | Accurate | `imitation.py:200-204,373-390`. Only the chosen action is stored, so soft targets are impossible without a change (D03). The softmax is not masked to legal actions (TD-083). |
| 25 | REINFORCE with a value baseline, separate critic with mean squared error (3.6) | Accurate | `reinforce.py:842-935`; `value_hidden` (32,) `:113`, `value_learning_rate` 3e-3 `:109`. |
| 26 | PPO clipped surrogate and GAE; diagnose clip fraction, KL, actor and critic losses, advantage distribution (3.6) | Partly outdated | Clip 0.2 (`ppo.py:32`), lambda 0.95 (`:38`). Clip fraction, approximate KL, explained variance recorded under `instrument` (`ppo.py:196-204`). The advantage distribution is not recorded. Correction. |
| 27 | Plot the discount's half-life when interpreting discount sweeps (3.6) | Already partly done | `config.py:119` states the half-life formula and gives 34, 138 and 693 ticks for 0.98, 0.995, 0.999. No plot uses it. |
| 28 | Neuroevolution is tested (3.6) | Accurate, qualified | `training/genetic.py`, `training/neat.py`, `brain/neat.py:564`. F-072 was corrected (its survival fitness was never read in voting mode) and F-071 and F-061 carry implementation faults; the audit D1 to D5 (O-01, W02) is not done. Correction. |
| 29 | The fixed MLP baseline is 50 inputs, 64 x 32 hidden, 16 actions (3.7) | Accurate | `perception.py:221`, `brain/neural.py:31`, `config.py:71`; 5,872 parameters. |
| 30 | NEAT and Net2Net growth are tested (3.7) | Accurate, qualified | `brain/grow.py:22` widens exactly; `:83` deepens exactly only under ReLU and refuses under tanh. Evidence preliminary (F-057 is a design fact, F-058 one seed). |
| 31 | K-means and spectral clustering are missing as systematic analysis (3.8) | Partly inaccurate | k-means (k 7, silhouette 0.40, Ward cross-check ARI 0.71) has been run on 247 champions, exploratory (`retro_behaviour.py`). Not validated on independent games; spectral clustering has not been run. Correction. |
| 32 | Live activation visualisation and behaviour telemetry are implemented (3.8) | Accurate | `ui/session.py:698`, `research/telemetry.py:55`. Not a matrix row (new row G19). |
| 33 | The imitation trainer splits individual decisions after concatenating games (4.1) | **Accurate, a real defect** | `training/imitation.py:329-340`: all games are concatenated, permuted, then split 80/20 by decision. Decisions from one game sit in both sets, and the best-validation-loss genome is chosen on that split (`:392-394`). The held-out play validation (`validation_games`, rotating seeds, `:96,466-474`) is independent and unaffected. TD-085. |
| 34 | A repeatedly used tournament bank becomes a validation bank (4.2) | Accurate, already handled in part | Rotating validation seeds and fresh confirmation batches exist (`tests/test_validation_seeds.py`); the winner's-curse case is O-06 (F-081b). |
| 35 | A 64/128 rollout comparison with fixed minibatch and passes is not a fixed number of optimiser steps; record optimiser steps (4.3) | **Accurate** | Steps per update are `update_epochs x ceil(rows / minibatch_size)`; `Adam.t` exists (`mlp.py:200`) but no run record stores it. Games, learner decisions and ticks are recorded since 0.12.3 (`reinforce.py:477,1152`). TD-086. |
| 36 | Curriculum win rate is not comparable across lessons; add common reference probes (4.4) | Accurate | The retention panel (`training/retention.py:26`) replays earlier lessons against fixed bars only; no common reference probe exists. New row E32. |
| 37 | The 6F aggregate curves carry stopped runs forward and cut where under half are active (4.5) | **Accurate** | `analyses/scripts/exp6f/analysis.py:544-552`: `np.interp` holds the last value flat; curves are drawn only where at least half the cell's runs are training; the caption states the cut. The carried segments are not drawn differently and active counts are not shown. Frozen script, not edited. TD-087. |
| 38 | Maintain run-level unit, seed blocking, multiplicity control, intervals, margins, censoring rules (4.6) | Accurate | These are the rules of `designs/STATISTICAL_REPORTING_STANDARD.md`, which is still a proposal for the owner's approval. |
| 39 | Chance for 24 exchangeable slots is 1/24 for one slot and 6/24 for six (5.1) | Accurate for tournaments only | Tournament roster is 24, six copies win 6/24 by luck. A lesson seats the copies on top of the stage's opponents, so six copies play 29 tributes and luck gives 6/29 = 0.207 (`designs/CHANCE_BENCHMARKS.md`; `training/common.py:238`, `luck_chance`). Correction. |
| 40 | Kaplan-Meier in updates, games, interactions and wall time (5.3) | Accurate, adapt | The standard's primary scale is the restricted value at a common horizon in learner interactions (section 6.3); Kaplan-Meier and log-rank are descriptive. Wall time is distorted by thermal holds, the 210 s cooldown and system sleep (TD-077), so it is descriptive only. Correction. |
| 41 | LoRA arithmetic: a 64 x 32 matrix has 2,048 weights; a rank-4 delta has 384 trainable parameters (3.9) | Accurate | 64 x 32 = 2,048; 4 x (64 + 32) = 384. The policy's other layers are 50 x 64 and 32 x 16. |
| 42 | Rollout and validation overhead dominated end-to-end time (3.9) | Consistent, not re-measured | `COMPUTE_BUDGET.md` section on profiling: opponents' voting brains and perception dominate a tick. I did not rerun the profiler. |
| 43 | Accelerator-native training is missing in the core NumPy implementation (3.9) | Accurate, qualified | NumPy only in `requirements.txt`. A numba perception prototype exists on branch `proto-numba` (not merged). PyTorch is present in the experiment interpreter only; the owner approved it as an optional backend (`designs/PYTORCH_BACKEND_PLAN.md`). Correction. |

### 4.3 Corrections applied to the assessment

Twenty-nine edits, each marked "(corrected 2026-12-26 by audit: ...)" in `COURSEWORK_ASSESSMENT.md`: sections 1 (merged
changes and the status scale), 3.1 (gradient descent, Adam, clipping, gradient scaling, learning-rate schedules), 3.2
(entropy), 3.3 (Xavier critic, orthogonal), 3.5 (Jacobian, SVD, relative update, vanishing gradients, gradient noise,
rank paragraph, batch scaling), 3.6 (PPO diagnostics, discount half-life, neuroevolution), 3.8 (k-means), 3.9
(accelerator-native), 4.1, 4.3, 4.5, 5.1 (chance), 5.3 (wall time), 6 (package mapping) and 8. No claim was deleted.

## 5. (c) Concepts the completion matrix omits, with proposed rows

Sixteen concepts have no row (CW-057, CW-059, CW-061, CW-063, CW-103, CW-129, CW-130, CW-131, CW-132, CW-133, CW-137, CW-138, CW-139, CW-141, CW-142, CW-143) and four are only partly covered (CW-058, CW-070, CW-078, CW-136). Proposed new rows, in the
matrix's format and ids (the matrix files are not edited by this audit; the lead merges them into
`COMPLETION_MATRIX.md`):

| Proposed row | Concept | Impl. | Evidence | Effort | Compute (exp/cons) | Phase | Why it matters |
|---|---|---|---|---|---|---|---|
| A17 | Activation RMS and feature-update RMS on a fixed probe bank | missing | untested | S-M, 1.5 days | 0 (reads W08, W13 instrumented runs) | P0 hook, P1 analysis | The hook must exist before W08 launches; the current `_last_states` is not a fixed bank. |
| A18 | Optimiser-step accounting per update and run (actor and critic) | missing | untested | S, 0.5 day | 0 | P0 | Needed by E24, E25 and the W13 contrasts (260 against 519 steps). TD-086. |
| A19 | Input-to-logit Jacobian and local linearisation on probe states | missing | untested | M, 2 days | 0.1/0.2 | P1 | Extends G07 (attribution); tests whether the linear prediction of an update holds. |
| A20 | Leading Hessian eigenvalue on a fixed batch, the stability bound 2 over lambda, and the HW 1 learning-rate convergence check | missing | untested | M, 3.5 days | 0.2/0.3 | P1 | Gives the schedule and floor questions (RQ-080, RQ-081) a curvature reference. |
| A21 | Closed-form least squares and ridge as a linear imitation baseline | missing | untested | S, 1 day | 0.1/0.2 | P0 (in W07) | A linear lower bound for the stronger-imitation-baseline objective O-09. |
| A22 | Norm-based view of optimisers (SGD, signSGD, Adam, Muon as steepest descent under a norm) | missing | untested | S, 1 day | 0 (shares W40 arms) | P1 | Unifies A02, A05, A06 for the write-up. |
| C32 | Hand-written backprop with finite-difference checks | validated | untested | none | 0 | done | `tests/test_research.py:20` exists; no row records it. |
| D26 | Game-grouped validation split for imitation | missing | untested | S, 1 day | 0.5/1.0 | P0 | Precondition for W06, W07 and W21 imitation numbers. TD-085. |
| D27 | Reward shaping and objective misspecification | integrated | preliminary | none | in W20 | P0 | Reward terms are the project's central design choice (RQ-016, 026, 034, 037, 042) and have no concept row. |
| E30 | Learning-rate against batch response curves and optimum-rate fit | partial | preliminary | S, 1 day | 0 (W10, W37 data) | P1 | HW 11 analysis; combines E03, E08, E09. |
| E31 | Curriculum against straight-to-field at equal samples | integrated | inconclusive | none | in W19 | P0 | The central curriculum claim (RQ-007) has no control; O-16 exists, the row does not. |
| E32 | Common reference-task probe panel across lessons | partial | inconclusive | M, 3 days | 0.5/0.8 | P0 | Makes curriculum win rate comparable across lessons; extends E17. |
| E33 | Evaluation-bank discipline (validation, selection and final banks) | integrated | preliminary | none | in W03 | P0 | Governance already practised; no row. |
| F28 | Ridge attention and key-value-cache decoding | missing | untested | S, 2 days | 0 (unit tests) | P1 with W26 | HW 8 and 9 concepts; correctness tests only. |
| F29 | Sequence-architecture compute accounting | missing | untested | S, 0.5 day | 0 | P1 | Replaces the assumed 2x to 3x multiples of W26 and W58 with a count (trigger T2 of the roadmap). |
| G19 | Live activation visualisation and behaviour telemetry (existing foundation) | integrated | untested | none | 0 | done | `ui/session.py:698`, `research/telemetry.py:55`. |

Totals: +17 lane-days, of which 7 are P0 and 10 are P1; +1.4 h expected and +2.5 h conservative of machine time.

## 6. (d) Review of the assessment's sections 4 and 5

`designs/STATISTICAL_REPORTING_STANDARD.md` (a proposal, 481 lines) governs inference: fourteen required fields, a five-term
evidence vocabulary, Holm for registered families, BH and BY only for exploratory screens, seed-blocked tests,
restricted values for censored outcomes, a restricted geometric-mean wording rule. It has no section on figures. The
assessment's section 5 therefore fills a gap, and its section 4 mostly restates rules the standard already holds.

| Recommendation (section) | Decision | Reason |
|---|---|---|
| 4.1 game-grouped imitation split | Adopt | Verified defect (claim 33). TD-085, concept CW-138. |
| 4.2 treat a reused bank as a validation bank; reserve final seeds | Adopt | Matches the standard's prospective rule and O-06; already the practice for confirmation batches. |
| 4.3 record optimiser steps with interactions and wall time | Adopt | Needed for 6G; TD-086, concept CW-140. |
| 4.4 common reference-task probes, earned and forced transitions, retention | Adopt | Row E32; earned and forced transitions are already in `Curriculum.observe`. |
| 4.5 label carried-forward values, show active counts, avoid active-only means | Adopt for new scripts | Frozen scripts keep their captions. Fixed-budget checkpoint evaluation: adapt, for new designs only, by evaluating saved checkpoints at registered interaction budgets rather than continuing runs past the criterion, which would cost extra hours. TD-087. |
| 4.6 run-level unit, seed blocks, correction, intervals, margins, censoring, independent review | Adopt (already held) | Identical to the standard; nothing to add. |
| 5.1 each figure answers a question and names outcome, unit, seeds | Adopt | The standard's fields 7 and 8 already require these for tables. |
| 5.1 comparable axes, colourblind-safe colours, fixed ordering | Adopt | `research/plots.py` has no palette convention today. |
| 5.1 vector export | Adapt | Keep PNG (`plots.py:54`, dpi 140) for committed docs; vector only for manuscripts. |
| 5.1 show individual runs beside aggregates; label SD, SE, CI, PI; no game-level bars as run-level | Adopt | Standard section 6.2 rule 1 and FINDINGS rule 7. |
| 5.1 declare smoothing, decimation, interpolation | Adopt | `plots.py:71` (`thin`) decimates to 2,000 points and keeps the last point; label it. |
| 5.1 chance reference lines | Adapt | Derive them from configuration, never type them (`designs/CHANCE_BENCHMARKS.md`); tournament chance and lesson chance differ (claim 39). |
| 5.1 annotate promotions, resets, growth, stopping, code changes | Adopt | The promotion record is part of E01. |
| 5.1 separate training, validation, held-out; surrogate loss is not competence | Adopt | Already the finding grades' rule. |
| 5.1 matched resource budgets | Adopt | D24; the primary axis is learner interactions. |
| 5.1 figures reproducible from versioned scripts | Adopt | S19-11; 6F scripts are hashed. |
| 5.2 log axes for rates, batch sizes, capacity, update magnitudes | Adopt | No log axis exists in `plots.py` today. |
| 5.2 discount as half-life | Adopt | `config.py:119` already states it. |
| 5.2 win rate linear with a chance reference; curriculum as a step plot | Adopt | |
| 5.2 time to criterion by Kaplan-Meier with restricted mean | Adapt | Descriptive; the confirmatory scale is the restricted geometric mean at a common horizon (standard 6.3, 6.4). |
| 5.2 seeds as paired dots; effects as forest plots | Adopt | Forest-plot intervals must carry the standard's "unadjusted" or "adjusted" label (section 5 of the standard). |
| 5.2 relative cost as ratio or log ratio | Adopt | Use the required restricted-geometric-mean wording. |
| 5.3 Kaplan-Meier on wall time | Reject as a confirmatory axis | Thermal holds, cooldown and sleep distort it (TD-077, `77898c4`); allow it as a descriptive panel. |
| 5.3 singular-value spectra, gradient covariance, effective-rank panels | Adapt | Only after A16 and the E28 estimators exist; plan the panel with the estimator, not before. |
| 5.3 behaviour PCA and cluster validation with independent policies as points | Adopt | Clusters stay exploratory and use BH or BY (standard 6.1). |
| 5.3 contrast plus interval plus Holm-adjusted test and margin | Adopt | Same as the standard's fields 1 to 6. |

Proposal, not an edit: a short "Figure standard" section for the statistical standard, listing the adopted and adapted
items above. TD-087 records it. I did not edit the standard because it awaits the owner's approval.

## 7. (e) Reconciliation with the roadmap

### 7.1 Which packages absorb which concepts

The roadmap's finite catalogue (243 matrix rows, 89 questions, 27 objectives) already holds 124 of the 144 concepts through
matrix rows. The audit adds no concept to a package that did not already carry it; it adds the 20 uncovered or partly
covered ones.

| Campaign | Absorbed by | Notes |
|---|---|---|
| K1 optimisers | W23 (SGD with momentum, AdamW; pilot 9 plus final 8 runs each, 36.0/53.0 h), W40 (signSGD, Muon, clip, betas; 67.4/100.4 h), W54 (Shampoo; 27.0/40.0 h) | All compare against the W08 Adam arm (8.5/12.5 h charged once). W23's rate pilot serves W40. Engineering E03. |
| K2 curriculum optimisation | W09, W10, W11, W12, W13, W14, W33 to W37, W19; E02, E04 | Concepts CW-005, 011, 012, 014, 068 to 070, 078, 140, 141. |
| K3 regularisation | W24 (L2, dropout, observation noise; 31.8/46.8 h), W41, W55; W15 for anchors; E05 | W41 arms reuse W24's pilot. |
| K4 init, activation, normalisation, parameterisation | W06 January screen, W21, W22, W42, W56; E06 | W21 de-duplicates C02 to C08 into one set of arms. TD-088 affects W21. |
| K5 diagnostics | E01 estimators; new E17; new W62 | No new training: all read W08 and W13 instrumented runs. |
| K6 objectives and algorithms | W15 to W20, W25, W43, W57; E13 | W02 audit gates W25. |
| K7 architecture | W26 (74.0/109.0 h), W44, W58; E07, E08, E11 | PyTorch is the approved optional backend, which settles OD-1 for these. |
| K8 representation | W05, W45 | Mostly games and analysis on archived champions. |
| K9 efficiency | W46, W51, W59, W30 | |
| K10 generative | W45 (descriptor models); toy prototypes outside the packages | Seven concepts are deferred with reasons. |
| K11 evaluation and reporting | W01, W03, W30, E14, E16; new W62 | |

### 7.2 New packages

- **E17, probe-bank diagnostics (engineering, 10 lane-days, needed by 2027-01-14).** A fixed probe-state bank saved at
  the start of a run; activation RMS and feature-update RMS (A17); Jacobian and local linearisation (A19); fixed-batch
  curvature (A20); the common reference-task probe panel (E32). The probe-bank hook is P0; the estimators are P1.
- **W62, analysis read-outs (games and analysis, 1.4 h expected, 2.5 h conservative).** Reruns the imitation
  validation under the grouped split (D26, 0.5/1.0 h), the closed-form ridge baseline (A21, 0.1/0.2 h), the reference
  panel games (E32, 0.5/0.8 h) and the Jacobian and curvature read-outs (A19, A20, 0.3/0.5 h). P0 part 1.1/2.0 h, P1 part
  0.3/0.5 h.
- Small additions to existing packages: E01 (+1.5: optimiser-step counters A18 0.5, grouped split D26 1), E03 (+1:
  A22), W07 (+1: A21), E16 (+1: E30), E08 (+2.5: F28 and F29).

### 7.3 Dependency changes

1. D26 (grouped split) must land before the W06 imitation screens, W07 and the W21 imitation screen, otherwise their
   validation accuracies inherit the leakage. Date: before 2027-01-20.
2. A18 (optimiser-step counters) must land before W08, because the 6G contrasts (260 against 519 steps per update)
   cannot be read from runs that did not record steps.
3. The A17 probe-bank hook must land before W08 launches, or W08 is rerun (8.5 h expected, 12.5 h conservative):
   probe states cannot be reconstructed after the fact because only final checkpoints are saved.
4. TD-088 (critic initialiser hard-coded) must be decided before W21: either the initialiser arms are documented as
   actor-only, or a config field with default `xavier_uniform` is added, which leaves every default unchanged.
5. OD-1 (autodiff route) is answered by `designs/PYTORCH_BACKEND_PLAN.md`; the architecture and generative concepts
   inherit that decision and no new dependency arises.

### 7.4 Shared arms

W08's Adam arm is the reference for K1 to K3. W23's rate pilot serves W40; W24's serves W41; W21's initialiser screens
serve W42 and W56; W13's U2g and E2 arms carry the diagnostics (A15, E28, A17, A19). W26's stacking arm is the baseline
for W58's recurrent arms. W03's panel carries E17 and E32 games.

### 7.5 Effort and compute delta

| Quantity | Roadmap | With the audit | Change |
|---|---|---|---|
| P0 compute, expected / conservative | 647.1 / 955.0 h | 648.2 / 957.0 h | +1.1 / +2.0 h |
| P1 compute | 622.3 / 930.2 h | 622.6 / 930.7 h | +0.3 / +0.5 h |
| All tiers compute | 1,676.3 / 2,477.7 h | 1,677.7 / 2,480.2 h | +1.4 / +2.5 h |
| P0 engineering | 185 to 278 lane-days | 192 to 285 | +7 |
| P0 plus P1 engineering | 294 to 445 | 311 to 462 | +17 |
| All tiers engineering | 359 to 542 | 376 to 559 | +17 |

The compute figure does not change any feasibility statement of the roadmap. The engineering figure does move the
conservative P0 plus P1 total further past two lanes (242 lane-days) and closer to the three-lane ceiling of 363 at the
upper bound; the roadmap already says P1 fits only if three lanes are sustained.

## 8. (f) The owner's categories

Implementation and evidence are listed apart. Counts come from the table.

1. **Missing** (CW-003, CW-007, CW-008, CW-009, CW-010, CW-016, CW-017, CW-018, CW-019, CW-020, CW-021, CW-022, CW-023, CW-025, CW-026, CW-027, CW-029, CW-030, CW-031, CW-048, CW-049, CW-051, CW-052, CW-053, CW-054, CW-055, CW-058, CW-059, CW-061, CW-063, CW-066, CW-067, CW-071, CW-081, CW-082, CW-083, CW-085, CW-086, CW-087, CW-088, CW-089, CW-092, CW-093, CW-094, CW-095, CW-096, CW-097, CW-098, CW-099, CW-100, CW-101, CW-102, CW-106, CW-107, CW-108, CW-109, CW-110, CW-111, CW-112, CW-113, CW-115, CW-116, CW-117, CW-118, CW-119, CW-120, CW-121, CW-122, CW-123, CW-125, CW-126, CW-127, CW-128, CW-129, CW-130, CW-131, CW-133, CW-134, CW-135, CW-136, CW-137, CW-138).
2. **Partially implemented** (CW-001, CW-002, CW-005, CW-006, CW-012, CW-024, CW-041, CW-050, CW-056, CW-064, CW-065, CW-070, CW-079, CW-084, CW-104, CW-105, CW-124, CW-140, CW-141, CW-142, CW-143, CW-144).
3. **Implemented but untested** (code exists, no evidence: CW-004, CW-013, CW-015, CW-034, CW-036, CW-038, CW-039, CW-040, CW-042, CW-043, CW-044, CW-045, CW-046, CW-047, CW-057, CW-060, CW-062, CW-069, CW-073, CW-075, CW-103). "Untested" here is the evidence term: for
   example Adam (CW-004) is the optimiser of every run yet has never been a studied lever.
4. **Tested with insufficient evidence** (preliminary, exploratory, inconclusive or requires replication:
   CW-012, CW-014, CW-024, CW-028, CW-035, CW-037, CW-056, CW-070, CW-072, CW-074, CW-076, CW-077, CW-078, CW-079, CW-080, CW-084, CW-090, CW-091, CW-104, CW-105, CW-114, CW-124, CW-132, CW-139, CW-140, CW-141). Within these, CW-035 (Xavier uniform) and CW-037 (He uniform) are graded "requires replication"
   (F-056b: one policy per arm, game-level p 0.037, He stopped early by the criterion).
5. **Confounded or inconclusive historical findings** (read from the matrix and `designs/matrix/rq_evidence_audit.md`):
   - F-054 (imitation needs 64 x 32): contradicted by a later 16-node run; an 80-epoch budget confound.
   - F-055 and F-058 (size and growth): one seed, different methods.
   - F-010, F-006, F-001 (PPO against REINFORCE): confounded with batch; REINFORCE stopped at 16 games, PPO went to 64.
   - F-016, F-038, F-039a, F-039b, F-050 (horizon, GAE, discount): batch 16 or smaller, older rules, two to four seeds;
     F-050 is a pooled-count result at run level.
   - F-046 (reward): confounded. F-036 to F-053: about twenty findings on one run per cell or pooled games.
   - F-015: possibly a champion-selection artefact. F-061, F-071, F-072: implementation faults (speciation, unread
     weights, an unread fitness lever); F-072 is corrected; audit O-01 pending.
   - F-079, F-080, F-082c: screening nulls, inconclusive, not equivalence. F-083, F-084a: the 64 against 128 gap has no
     identified mechanism and is confounded with a per-game decay clock and with doubled minibatch steps.
   - F-031, F-032 (retention): the panel lacks resolution. F-081b: winner's curse (63 of 150 against a legacy 20 of 75).
6. **Findings requiring independent replication** (top of `rq_evidence_audit.md` section 2.2): the evolution audit
   (O-01), the fresh-bank replay of the 63-of-150 champion (O-06), stronger imitation baselines (O-09), gentler and
   teacher-anchored fine-tuning (O-10), horizon and GAE at S64 (O-14), lessons against no lessons (O-16), team-tournament
   recipe replication (O-27), the lesson schedule and S128g against S128 (O-22, W35, W36), cold REINFORCE at 64 and 128
   (O-12), Xavier against He and width by depth (O-18). Coursework concepts attached to them: CW-035, 037, 056, 072 to
   074, 077, 078, 080. Nothing in the record is independently replicated.

## 9. (g) Phase 2: verification against the course materials

Not done in phase 1. The materials were not available. Phase 2 must check the following, citing sources by short name
only (HW n, Lecture Notes, Final, Prince, Shewchuk, Thomas, Donoho) and never reproducing solutions or figures.

1. **Every definition in the assessment** against the lecture notes and the textbook chapters it cites, in particular
   the ones the audit could only test for internal consistency: inverted dropout scaling and the PPO ratio requirement
   (CW-021), the ridge equivalence of additive noise for linear least squares (CW-020), decoupled weight decay against
   coupled L2 for Adam (CW-018), the muP width rules and what "unit-scale muP" means (CW-055), the Newton-Schulz
   iteration and which matrix parameters Muon should act on (CW-009), the Final's Q8 rank statement (CW-067), Q3, Q4,
   Q9, Q10 and Q11 as the assessment summarises them.
2. **The assessment's page references** (local linearisation p. 57, NanoGPT p. 81, muP p. 97, RMS scaling pp. 101-105,
   spatial inductive bias p. 121, normalisation p. 137, RNN and SSM pp. 169 and 181, meta-learning p. 253, reference-policy
   KL p. 277) against the notes. These are PDF pages, not lecture numbers.
3. **Items whose meaning the assessment leaves open**, each marked "wording pending" in the table: "redundancy" in the
   Final (CW-135), "bad objectives" in HW 2 (CW-132), "ridge attention" and "transformer decoding" (CW-133),
   "norm-based optimization" (CW-130), "implicit reward models" (CW-087), the HW 11 compute-scaling exercises (CW-124).
4. **Homework coverage.** Walk HW 0 to HW 13 question by question and list every named concept; the assessment's
   section 2 names topics per homework but only some become inventory rows. For each homework question record whether it
   maps to an existing CW row or is new.
5. **Final exam coverage.** Same, for all eleven questions; the assessment cites Q3, Q4, Q8, Q9, Q10, Q11 and lists
   others only by topic (CNNs, DiffPool, implicit reward models, redundancy, generative models).
6. **Textbook coverage.** Prince chapters 3 to 19, Shewchuk lectures 1, 12, 13, 16 to 23 and the bonus lecture, Thomas
   sections 3.12 to 3.15 and 4.2 to 4.6, Donoho sections 3 to 5, for concepts the assessment does not inventory.

How the concept set might grow. Candidates the assessment omits and phase 2 should confirm or discard, from the
standard coursework scope rather than from this repository: learning-rate warmup (and the Adam variance-warmup
argument); gradient accumulation; weight tying; data-parallel batch-norm statistics; second-order and quasi-Newton
methods (L-BFGS); natural gradient and Fisher information (closely tied to the target-KL stop); the bias-variance and
double-descent material of Shewchuk and Prince chapter 8; cross-validation and k-fold splits beyond a single
split; polynomial and kernel features; PCA whitening and ICA; hyperparameter search methods (random and Bayesian);
label noise robustness; adversarial examples and robustness; calibration; uncertainty by deep ensembles and MC dropout
(links CW-021 and CW-026); sparse autoencoders and dictionary learning for interpretability; model merging and weight
averaging; teacher-student self-distillation; curriculum and data-ordering results from the notes; and test-time
adaptation. Each gets a CW row, a matrix row or a documented-limitation entry with a use case; none is excluded because
it does not suit the current PPO. Phase 2 also re-checks the 20 concepts that the matrix does not hold and any new
ones it finds against the roadmap's `P0` budget, using section 7 of this audit as the template.

## 10. Registry entries made in this audit

Added only where a P0 package or a verified defect had no entry.

| Id | Entry | Why it was needed |
|---|---|---|
| RQ-090 | Does Adam's per-parameter scaling matter for cold PPO when each optimiser is tuned for its own rate (W23)? | W23 (36.0/53.0 h, P0) had no registered question. |
| RQ-091 | Does L2, dropout or observation noise change held-out competence of a cold PPO champion (W24)? | W24 (31.8/46.8 h, P0) had none. |
| RQ-092 | How does the best learning rate shift with hidden width, and do activation or normalisation choices change it (W22, W42, W56)? | W22 is P0 and registers only the size question RQ-004; the rate-by-width question is the muP use case. |
| RQ-093 | Does history, a recurrent state or an entity set beat the stateless MLP when the information gate says the vector is insufficient (W26)? | W26 (74.0/109.0 h, P0) had none; narrows the unregistered RQ-NEW-F. |
| TD-085 | Imitation validation split leaks decisions across games | Verified defect, claim 33. |
| TD-086 | Optimiser steps per update are not recorded | Verified gap, claim 35. |
| TD-087 | No figure standard; learning curves carry stopped runs forward without marking them | Claim 37 and section 6. |
| TD-088 | The critic's initialiser is hard-coded to Xavier uniform | Affects W21; verified at `reinforce.py:567`. |

Registry counts that other pages quote (89 questions in `rq_evidence_audit.md` section 1.1 and the roadmap; 84 debt
entries in `TECHNICAL_DEBT.md`) are now 93 and 88. I updated the `TECHNICAL_DEBT.md` index; the two other pages are not
mine to edit and need the lead's reconciliation.

## 11. What this audit did not do

- It did not run the test suite, the formatter, any experiment or any profiler.
- It did not open the course materials (phase 2).
- It did not edit the matrix files, the roadmap, the 6G design, the frozen 6F files or the statistical standard.
- Evidence statuses are the matrix's, adjusted only where I read the code or a registry entry that disagreed. They
  grade the project's evidence, not the course technique's merit.
