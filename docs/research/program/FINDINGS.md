# Findings

Every meaningful claim the program has made, as F-ids grouped by research domain (RESEARCH_CHARTER.md). Each entry
gives the statement; its type (measurement, inference, explanation, speculation, proposal); its evidence grade
(defined under "Evidence-grading rules" below, revised 2026-12-12; the rubric used before that date is quoted
there); the experiment, run folders, analysis files and tag; the
numbers with intervals where the source gives them; scope; limitations; and the questions (RESEARCH_QUESTIONS.yaml)
and hypotheses (HYPOTHESES.yaml) it bears on. Negative findings are kept. Where a later experiment changed what an
earlier number means, the earlier entry says so under "Reinterpretation". Paths are relative to the repository root;
run folders under `results/` are git-ignored and read-only.

**The two rule regimes.** Experiments 1 to 4 ran six learner copies per game with point bars on a five-iteration
window of two games, no confirmation batch, and a six-copy tournament; experiments 5 and 5b ran one learner per game
with significance-tested windows, a 60-game confirmation batch and a solo tournament (README.md line 183;
CHANGELOG.md lines 426-530). Counts across the regimes are not comparable. The fifth paper's reinterpretation
(docs/results/frontier/paper.md section 4.1): 219 variants produced 100 criterion passes under the old rules, 118
learners produced four under the new.

**The statistical audit (2026-12-11).** Every entry below ends with an indented "Audit" line from the research-wide
statistical audit (`analyses/STATS_AUDIT.md`, mandated by RESEARCH_DECISIONS.md 2026-12-11 item 5; its section 8 is
the critic's review, whose corrections the body carries): the classification, the main issue in one clause, and the
run-level reanalysis with its n. Tally over the 78 findings: unchanged 30, strengthened 5, weakened 15, regraded 8,
requires replication 16, insufficient data 4; retracted 0. Where the audit's section 6 proposed new Grade, Title,
Numbers or Limitations text for a weakened, regraded, requires-replication, insufficient-data or strengthened finding,
that text is applied to the entry and the entry as it stood is kept verbatim below it under "Original (as registered
2026-12-07; replaced 2026-12-11 per the statistical audit)"; 44 entries carry such a block (42 from the application,
F-029 and F-056 from the independent verification the same day). Unchanged findings keep their fields and carry the
audit's figures in the Audit line only, except F-029 and F-056, where a title or a Numbers field carried a number the
audit found wrong ("one win in nine" for 36 of 300; p 0.06 for a Fisher test whose value is 0.037) and the audit's
figure was put in the field with the original kept. The grades that moved from supported or confirmed
to preliminary are F-021, F-050, F-051, F-071 and F-072 (F-071 and F-072 at the owner's call); F-039 is split
(supported for lambda 0.99, unsupported for lambda 0.98) and F-024, F-034 and F-046 are split or rescoped without
losing a grade. The owner's open choices (F-016 with F-038, F-039's lambda-0.98 half, F-056, F-071 with F-072) are
named in the Audit lines as "Owner's alternative" and listed in OPEN_QUESTIONS.md. F-018, F-047, F-060 and F-063 were
regraded earlier the same day by the chance-line erratum and the run-level package and were not re-audited.
(Note 2026-12-27: the tally above was taken over the 78 findings audited on 2026-12-11; FINDINGS.md now holds 84 finding ids, F-079 to F-084 having been added since, and the tally has not been recomputed.)


## Evidence-grading rules (revised 2026-12-12, prospective)

Authority: RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, items 1 and 5. The rules apply to every
grade given or changed from 2026-12-12 on. Grades given before that date stand until an entry is re-graded, and the
entries the owner's decisions named (F-016, F-038, F-039, F-056, F-071, F-072) were re-graded the same day. An
independent statistical reviewer is to check the registry for consistency with these rules (owner's item 5); that
review has not yet been done. (Superseded 2026-12-12: the review was done the same day; see "Consistency review
(2026-12-12)" at the end of the preamble.)

**What a grade weighs.** Five things together, none alone: replication across independently trained runs (different
training seeds, trained separately); the effect size, in the outcome's own units; its uncertainty (an interval, at
the level of the training run); the design (controls, confounds, whether the test was fixed before the data); and
statistical validity (the run as the unit, dependence, multiple comparisons, dispersion). Two training seeds alone
never make "supported", however consistent or significant. No minimum seed count and no significance-only rule
replaces this judgement: a grade says which of the five carry it and which fall short.

**The grades.**

- **confirmed**: replicated across independently trained runs in more than one experiment or block, same direction,
  with run-level intervals that support the claim; or a design fact that follows from the code by construction and
  is shown by measurement. Exploratory evidence is never graded confirmed (RESEARCH_CHARTER.md, Standards).
- **supported**: one experiment or block with an adequate design and enough independently trained runs that the
  run-level interval supports the direction with the precision the claim needs. A screening null may be supported
  as a bound (the upper limit of the effect stated), never as "no effect".
- **preliminary**: the direction is seen but the evidence falls short of supported on replication, precision or
  design.
- **requires replication**: a comparison that rests on one trained policy per arm. It ranks with preliminary and
  names what is missing; the entry says where the replication is tracked (TD-076).
- **unsupported**: the evidence is insufficient for the claim as stated. This is never evidence of no effect, of
  equivalence or of harm.
- **contradicted**: a later experiment reversed the direction at the run level. A same-direction result that is not
  significant leaves the earlier entry where it was, not contradicted.

**How each situation is treated.**

1. Single-seed comparisons: "requires replication". Within-run p-values are reported and labelled game-level.
2. Few training runs (two to four a side): the run-level test is reported with its floor (for example, the
   Mann-Whitney floor of 0.029 at four against four), and the grade is preliminary unless replication, effect size,
   precision and design together justify more. Two seeds alone never do.
3. Direction without precision: preliminary. The entry says "direction" and gives the interval, including when it
   crosses zero.
4. Mixed findings (runs or pairs that point both ways): the per-run or per-pair differences are shown, the grade is
   at most preliminary, and a mixed result is not reported as a null.
5. Unsupported claims: worded as insufficient evidence for the original claim, not as evidence of absence.
6. Negligible effects: "no effect", "equivalent" or "negligible" is written only with an equivalence test (for
   example two one-sided tests) against a margin stated before the data were read. Without one, the entry says "not
   detected" and gives the upper bound.
7. Game-level against run-level inference: a p-value over the games of one trained policy is evidence about that
   policy, not about the training method or setting. It is labelled "game-level". Only run-level evidence bears on a
   claim about an algorithm or a setting.
8. Configurations sharing a training seed (or an identical training trunk): they count as one replication, not
   several, however many configurations there are.
9. Shared controls: contrasts against one shared control arm are correlated and are not independent replications of
   each other.
10. Exploratory against confirmatory evidence: post hoc, secondary, screening and unregistered results are labelled
    exploratory; a confirmatory claim is limited to the pre-registered test as run.
11. Multi-claim findings are split (F-039a, F-039b) and each claim is graded on its own; the entry as it stood is
    kept verbatim under the split.
12. Originals and historical grades stay beside every revision, quoted, with the date and the authority for the
    change.

**Additions of 2026-12-25 (prospective).** Authority: RESEARCH_DECISIONS.md 2026-12-25, the owner's approvals, item
5, which approved the reporting standard in designs/STATISTICAL_REPORTING_STANDARD.md for incorporation, prospectively.
Rules 1 to 12 above stay in force. Rules 13 to 17 are added and apply to designs registered, and to grades given or
changed, from 2026-12-25 on. Historical findings keep their classifications: no entry is re-graded by this addition,
and an audit of entries whose "supported" rests on non-zero evidence alone for a practical-size claim is a separate,
unscheduled task.

13. **Five evidence terms** (added 2026-12-25). Each claim states which of five terms its comparison earned: non-zero
    effect established, effect beyond the practical threshold established, equivalence within margin, inconclusive,
    unsupported. The terms, their decision rules and their mapping onto the registered categories 1 to 5 are in
    designs/STATISTICAL_REPORTING_STANDARD.md section 4. A grade of "supported" or "confirmed" for a claim of practical
    size needs "beyond the practical threshold established" (or "equivalence within margin" for a negligible-effect
    claim), not "non-zero established" alone. This refines rules 3 and 6 prospectively; their text stands.
14. **Interval labels** (added 2026-12-25). Every interval in an entry is labelled "unadjusted" or "multiplicity-adjusted,
    by method". The label is mandatory. An unadjusted interval beside a Holm p is not a multiplicity-adjusted decision.
15. **Multiplicity families** (added 2026-12-25). Registered confirmatory families use Holm and control the family-wise
    error rate. Large exploratory families, defined in advance, may use Benjamini-Hochberg (Benjamini-Yekutieli under
    dependence), which controls the false discovery rate and is labelled "FDR-adjusted, exploratory"; it never supports
    a grade of supported or confirmed. The procedure is registered before the data and never chosen after results.
    This refines rule 10 prospectively; its text stands.
16. **Restricted values** (added 2026-12-25). An efficiency claim analysed on log restricted values is worded as a ratio
    of restricted geometric means at a stated horizon, with the share of runs at the horizon, and never as a ratio of
    times to criterion.
17. **Assumptions, sensitivity, scope** (added 2026-12-25). Each confirmatory entry names the statistical assumptions
    of its method and whether they were checked; reports a sensitivity analysis where one is appropriate (a second
    method, an outlier or censoring check, an alternative restriction horizon), labelled as sensitivity and never
    replacing the registered result; and states its scope and limitations (what population of runs, settings and
    outcomes the estimate covers, and what it does not).

Extension to the "unsupported" grade (2026-12-25, prospective): it is also the evidence term for a comparison that is
not estimable or has no registered test.

**The rubric used before 2026-12-12** (as it stood in this preamble from 2026-12-11; replaced 2026-12-12 by the
owner's decision, items 1 and 5):

> its evidence grade (confirmed: replicated across runs or experiments or a design fact; supported: one experiment
> with adequate statistics at two or more training seeds, or two agreeing cells at different training seeds;
> preliminary: one training run per cell, or several cells that share one training seed, however small the
> p-value, because the charter's unit is the run; contradicted: a later experiment reversed the direction; a
> same-direction result that is not significant leaves the earlier entry preliminary, not contradicted;
> unsupported: stated without the evidence to bear it)

**The owner's grading decisions (2026-12-12), as applied.** The four open choices of the statistical audit are
decided. F-016 and F-038 are preliminary (two agreeing seeds are directional evidence). F-039 is split: F-039a
(lambda 0.99) is preliminary, because under these rules its four pairs from two seeds do not meet the standard the
owner set for keeping "supported"; F-039b (lambda 0.98) is unsupported, worded as insufficient evidence. F-056 is
split: F-056a (all-zero weights never learn, a design fact) is supported; F-056b (Xavier against He) requires
replication, and its p 0.037 is game-level evidence about two trained policies. F-071 and F-072 are preliminary and
scoped to the implementations and configurations tested; F-072 is also corrected, because its survival-fitness
lever was never read in voting mode (designs/EVOLUTION_INVESTIGATION.md 1.5 (i)). The superseded grades are quoted
in each entry; F-016, F-038, F-039a, F-056b and the evolution replication proposal are listed in TD-076.

**Consistency review (2026-12-12).** An independent statistical reviewer checked the registry against the rules
above (owner's item 5). What holds: every entry changed today keeps its previous text verbatim (checked line by line
against the committed file); the old rubric is quoted in full; the F-039 and F-056 splits are complete, each half
graded on its own and pointing back to the parent; F-072's correction matches `hunger_games/training/genetic.py` at
`54a9856` (lines 382, 521, 567, 584), `1819a90` (541, 591, 608) and today (581; `fitness_of` at 443 and 676), and
the run's `config.json` sets `kills_weight` 0, `days_weight` 3 and `opponents` "voting"; F-039a's interval (-24.7
to +0.2, p 0.052 on 3 df) recomputes from the registered counts. Fixed in this review, each with the replaced text
kept: F-016's Numbers and Limitations now carry the audit's section 6 texts that waited on the owner's choice, so its
pooled p-values are labelled game-level (rule 7); F-039a notes that its four-pair interval counts two discounts at
one seed as two units, against rule 8; F-078 labels its ladder-stall secondary exploratory, as F-079 and F-080 do
for theirs (rule 10); F-078, F-079 and F-080 state that "did not improve" means not detected, with no equivalence
test (rule 6); F-080 gains the paired differences by seed its Audit line said it showed. Left for the owner, because
the rules grandfather grades given before today and the choices are the owner's: (a) sixteen entries the audit
classed "requires replication" still read "preliminary" in their grade lines (F-001, F-004, F-013, F-015, F-017,
F-026, F-030, F-033, F-041, F-042, F-043, F-044, F-045, F-055, F-058, F-064), as do the single-seed F-010, F-059 and
F-067, while F-056b was moved to "requires replication" as "like the other one-seed findings" (rule 1); F-072 is
also a one-seed lever comparison graded preliminary by the owner's decision; (b) "supported" resting on two training
seeds: F-006 (seeds 0 and 16) and F-024's first half (16 cells at seeds 0 and 1, eight discounts sharing each seed,
rule 8); (c) "confirmed" from one block or with shared seeds counted as units: F-046 (eight policies at four seeds in
one experiment, with need_gain confounded) and F-011 (56 runs at six seeds, sign test over 56); (d) design facts
graded "supported" (F-056a by the owner's decision, F-065, F-069) where the rubric's grade for a design fact shown by
measurement is "confirmed"; (e) no-effect wording without an equivalence test in titles graded before today (F-010,
F-021, F-026, F-042, F-044); (f) pre-2026-12-12 entries whose Numbers give single-policy p-values without the
game-level label (rule 7), among them F-007, F-026, F-036, F-037, F-041, F-042, F-055 and F-058; (g) a tension in the
rubric itself: a "screening null" may be supported as a bound, yet rule 4 caps mixed findings at preliminary, and
F-078 to F-080 have paired differences pointing both ways; (h) HYPOTHESES.yaml still cites F-039 and F-056 rather
than their halves (H-009, H-010, H-046), and H-010's evidence still quotes p 0.06; this review may edit only this
file.

## A. Comparative learning algorithms

### F-001 Warm REINFORCE beats cold REINFORCE in the 75-game tournament
- Type: measurement. Grade: preliminary (two cells, one training seed, one warm start; no run-level inference possible).
- Experiment 1 (`results/full_methods_20260903_025758`, tag exp1-methods) and experiment 2
  (`results/lessons_methods_20260903_201917`, tag exp2-lessons); `docs/results/full_methods/analysis/pair_tests.csv`,
  `docs/results/lessons_methods/analysis/pair_tests.csv`.
- Numbers: six-copy team captures of 75 games on seeds 50000 to 50074, chance line 0.25: 13 (Wilson 0.10 to 0.27)
  against 0 (0 to 0.05), Fisher p 0.0001; 22 (0.20 to 0.40) against 7 (0.05 to 0.18), p 0.003; both p-values are
  game-level figures for one trained policy a side; under between-run dispersion at phi 1.74 to 2.84 the first cell
  stays under 0.05 (0.004 to 0.025) and the second does not at phi 2.84 (0.066); neither warm team is above the 0.25
  line (p 0.14 and 0.42).
- Scope: seed 0, six copies, the 0.7 and 0.8 rules, the opponent ladder then the lessons.
- Limitations: two cells at the same training seed and the same 75 tournament seeds, not a replication of training-run
  variance; the two sides ran on different trainer settings in experiment 2 (`docs/results/lessons_methods/paper.md`
  2.3). Regraded preliminary on the critic's review: the rubric now requires different training seeds for 'supported'.
  The second cell's settings confound is conservative (cold REINFORCE had the tuned cold settings and still lost);
  per-game outcomes were not saved, so a seed-paired game-level test cannot be run; replication at two or more training
  seeds is required before 'supported'.
- Bears on: RQ-002, H-003.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-001 Warm REINFORCE beats cold REINFORCE in the 75-game tournament
    > - Type: measurement. Grade: preliminary (two cells, one training seed).
    > - Experiment 1 (`results/full_methods_20260903_025758`, tag exp1-methods) and experiment 2
    >   (`results/lessons_methods_20260903_201917`, tag exp2-lessons); `docs/results/full_methods/analysis/pair_tests.csv`,
    >   `docs/results/lessons_methods/analysis/pair_tests.csv`.
    > - Numbers: 13 against 0 of 75 (Fisher p = 0.0001); 22 against 7 (p = 0.003).
    > - Scope: seed 0, six copies, the 0.7 and 0.8 rules, the opponent ladder then the lessons.
    > - Limitations: two cells at the same training seed and the same 75 tournament seeds, not a replication of training-run
    >   variance; the two sides ran on different trainer settings in experiment 2 (`docs/results/lessons_methods/paper.md` 2.3).
    >   Regraded preliminary on the critic's review: the rubric now requires different training seeds for 'supported'.
    > - Bears on: RQ-002, H-003.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; Fisher tests on 75 games of one trained policy a
    side, and both warm teams under the 0.25 six-copy line (p 0.14, 0.42); p 0.0001 and 0.003 reproduced, quasi-binomial
    at borrowed phi 1.74 to 2.84 gives 0.004 to 0.025 and 0.019 to 0.066, n = 1 run per arm per experiment, so no
    run-level test is possible; grade preliminary unchanged, text qualified; replication cost unmeasured (the question
    is re-asked under the 0.11 rules by experiments 6 and 7).

### F-002 Warm REINFORCE is the strongest champion of experiments 1 and 2 but is not shown to beat its imitation teacher
- Type: measurement. Grade: preliminary.
- Experiments 1 and 2; `docs/results/full_methods/analysis/stats.md`, `docs/results/lessons_methods/analysis/stats.md`.
- Numbers: 13 against imitation's 12 (p = 1.00); 22 against 12 (p = 0.078); 22 of 75 is 0.293 (Wilson 0.202 to 0.404),
  an interval that contains the 0.25 equal-strength line.
- Scope: as F-001.
- Limitations: one seed; the README claims row 1 ("fine-tuning then beats the teacher") overstates it.
- Bears on: RQ-012, RQ-013, H-021.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; "strongest" is the maximum of 16 single-run champions
    (winner's curse); P(best of 16 reaches 22 of 75) is 0.04 if all play at 0.16 and 0.43 at 0.20, 22 of 75 against 0.25
    p 0.42, 22 against 13 (same seeds) p 0.12, the p 0.078 uncorrected, n = 16 single runs; grade preliminary.

### F-003 No cold start met the win criterion on the opponent ladder within 1,150 iterations; cold REINFORCE stayed near uniform
- Type: measurement. Grade: preliminary (one training seed).
- Experiment 1; `docs/results/full_methods/results.csv` (reached_criterion False for genetic_cold, reinforce_cold, ppo_cold,
  neat), `docs/results/sensitivity/results.csv`, `docs/results/full_methods/analysis/trends.csv`.
- Numbers: entropy 2.69 to 2.41; cold PPO alone reached 7 opponents (iterations 304, 322); the 14-variant sweep produced no
  criterion pass in 150 iterations.
- Scope: seed 0, default settings (lr 1e-3, entropy 0.01, 4 episodes) for the main run.
- Limitations: one seed per variant; paper 1 section 4.3 attributes part of the failure to settings tuned for warm starts.
- Bears on: RQ-001, RQ-006, H-001.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; one run per variant (the sweep's 14 variants are 10 distinct
    runs) and the trends.csv slope p-values are OLS fits on autocorrelated series, evidence only for the sign of the
    trend in that run; entropy 2.69 to 2.41 reproduced from the learning rows (last-100 mean 2.44 against ln 16 = 2.77),
    n = 1 per variant; grade preliminary.

### F-004 Cold PPO on the tuned cold settings ended stronger than warm PPO on the defaults, at seed 0 under the 0.7 and 0.8 rules
- Type: measurement. Grade: preliminary (three seed-0 cells, +3, +10, -1 wins; the one significant cell is confounded
  with settings; one run a side, so no run-level inference is possible; replication at two or more training seeds is
  required before 'supported').
- Experiment 1 and the completion run (`results/lessons_ppo_20260906_100937`, tag exp2-lessons-completion);
  `docs/results/full_methods/analysis/pair_tests.csv`, `docs/results/lessons_ppo/analysis/stats.md`.
- Numbers: 5 against 2 of 75 (p = 0.44); 12 against 2 (p = 0.009, game-level, n = 1 run a side); 1 against 2 in the
  killed run's first budget (p = 1.0); both teams at or below the 0.25 six-copy line (12 of 75, p 0.08); cold PPO met
  the criterion at 1,761, warm PPO ran 16,150 iterations without it.
- Scope: seed 0; lessons_ppo ran cold settings (16 episodes, entropy 0.001) against default warm settings.
- Limitations: the significant cell is confounded with settings; the champion rule changed between experiments. Under
  the 0.10 rules at four seeds warm PPO out-won cold PPO in 7 of 11 frontier settings pooled
  (`docs/results/frontier/pooled_tests.csv`), recorded as cross-regime context only (counts across the two rule regimes
  are not comparable, see the preamble), so the direction is not shown to carry beyond these settings and rules.
- Bears on: RQ-002, RQ-011, H-005.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-004 Cold PPO ends stronger than warm PPO
    > - Type: measurement. Grade: preliminary (two cells, one training seed).
    > - Experiment 1 and the completion run (`results/lessons_ppo_20260906_100937`, tag exp2-lessons-completion);
    >   `docs/results/full_methods/analysis/pair_tests.csv`, `docs/results/lessons_ppo/analysis/stats.md`.
    > - Numbers: 5 against 2 of 75 (p = 0.44); 12 against 2 (p = 0.009); cold PPO met the criterion at 1,761, warm PPO ran 16,150
    >   iterations without it.
    > - Scope: seed 0; lessons_ppo ran cold settings (16 episodes, entropy 0.001) against default warm settings.
    > - Limitations: the significant cell is confounded with settings; the champion rule changed between experiments.
    > - Bears on: RQ-002, RQ-011, H-005.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication (the critic's correction of "weakened",
    STATS_AUDIT.md 8.3 item 10); one run a side so no run-level test exists, the significant cell is confounded with
    settings, and the 0.10-rule frontier count (warm PPO out-won cold PPO in 7 of 11 settings pooled at four seeds) is
    cross-regime context, not grounds for weakening; Fisher 0.44, 0.009, 1.0 reproduced over three seed-0 cells (+3,
    +10, -1 wins), cold PPO 12 of 75 under 0.25 (p 0.08), n = 1 run a side; grade preliminary unchanged, retitled and
    scoped; replication cost unmeasured.

### F-005 Imitation is the smallest implementation by lines of code
- Type: measurement. Grade: supported.
- Experiment 1; `docs/results/full_methods/results.csv` lines_of_code (verified).
- Numbers: imitation 525, REINFORCE 753, GA 759, PPO 894, NEAT 981; on the completion code 774, 783, 915, 1,003
  (`docs/results/lessons_methods/results.csv`, verified), while paper 2 section 3.6 says the counts are unchanged.
- Scope: the 0.7 and 0.8 code.
- Limitations: a measurement, not a controlled comparison.
- Bears on: RQ-003, H-006.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; none (a deterministic count); counts reproduced from both
    results.csv and the ordering holds at both code versions, no sampled quantity; grade supported (confirmed as a
    design fact would also fit); section 6 adds that paper 2 section 3.6's "unchanged" is a documentation error to
    correct.

### F-006 From a cold start PPO climbs the ladder faster than REINFORCE at the default and the helpful cold settings, at two seeds; not at every learning rate
- Type: measurement. Grade: supported for the direction (seed 0 in the sweep and experiment 2, seed 16 in the batch
  block, two rule regimes); the magnitude is single-run.
- Sensitivity sweep, experiment 2, batch block of experiment 5; `docs/results/sensitivity/analysis/trends.csv`,
  `docs/results/lessons_ppo/README.md`, `docs/results/batch_size/README.md`.
- Numbers: survival slope per 100 iterations PPO 42.9, 50.2, 49.7 against REINFORCE 26.3, 28.2, 37.8 at the default,
  entropy 0.001 and 16 episodes; REINFORCE ahead at lr 3e-3 (37.7 against 35.9) and lr 1e-2 (19.7 against 16.4); paired
  over the five settings slopes p 0.25, survival levels p 0.125 (exact sign-flip, floor 0.0625, same seed); cold PPO
  reached the full field at 912 against cold REINFORCE's 3,798 iterations, one run each; batch block PPO ahead on
  lessons in 5 of 5 cells and on wins in 4 (floor p 0.125); cold REINFORCE 0 of 75 at every batch size (verified table).
- Scope: cold starts, seed 0 (seed 16 in experiment 5).
- Limitations: slope p-values are fits to autocorrelated iteration series and are not evidence; the sweep's five runs
  per method share seed 0; settings differ between the two cold learners in experiment 2 (REINFORCE lr 3e-3).
- Bears on: RQ-001, H-002.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-006 From a cold start PPO learns faster than REINFORCE at every setting tried
    > - Type: measurement. Grade: supported.
    > - Sensitivity sweep, experiment 2, batch block of experiment 5; `docs/results/sensitivity/analysis/trends.csv`,
    >   `docs/results/lessons_ppo/README.md`, `docs/results/batch_size/README.md`.
    > - Numbers: PPO survival slopes 16.4 to 50.2 ticks per 100 iterations (16.4 at lr 1e-2, 35.9 at lr 3e-3; 42.9 to 50.2 at the
    >   default and the two helpful settings) against REINFORCE's 19.7 to 37.8; cold PPO reached the
    >   full field at 912 against cold REINFORCE's 3,798; cold REINFORCE 0 of 75 at every batch size (verified table).
    > - Scope: cold starts, seed 0 (seed 16 in experiment 5).
    > - Limitations: settings differ between the two cold learners in experiment 2 (REINFORCE lr 3e-3); one seed per cell.
    > - Bears on: RQ-001, H-002.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; "at every setting" is false on the finding's own numbers
    (REINFORCE's slope exceeds PPO's at lr 3e-3 and 1e-2) and the five sweep runs share seed 0; paired PPO minus
    REINFORCE survival-slope differences +22.0, +11.9, +16.6, -1.9, -3.3 (exact sign-flip p 0.25), survival levels p
    0.125, batch block PPO ahead on lessons in 5 of 5 cells and on wins in 4 of 5 (floor 0.125), n = 5 settings at seed
    0 and 5 cells at seed 16; grade supported for the direction, retitled; the magnitude is single-run.

### F-007 Warm beats cold for the genetic algorithm
- Type: measurement. Grade: unsupported.
- Experiments 1 and 2; `docs/results/full_methods/analysis/pair_tests.csv`, `docs/results/lessons_methods/analysis/pair_tests.csv`.
- Numbers: 2 against 0 of 75 (p = 0.50); 0 against 0 (p = 1.0). README claims row 3 cites 0.03 against 0.00 without the p-value.
- Scope: GA, seed 0.
- Limitations: not significant in either experiment.
- Bears on: RQ-002, H-004.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; n = 1 per arm and both GA teams far below the 0.25 line; p
    0.50 and 1.0 reproduced, 0 and 2 of 75 against 0.25 p < 1e-4 (Wilson 0 to 0.05 and 0.01 to 0.09); grade unsupported;
    README claims row 3 should drop "warm beats cold for the GA" or add "not significant".

### F-008 Policy-gradient fine-tuning beats the imitation teacher
- Type: inference. Grade: unsupported.
- README claims table row 1; `docs/results/full_methods/analysis/stats.md`; `docs/results/frontier/paper.md` section 4.
- Numbers: 13 against 12 (p = 1.00); 22 against 12 (p = 0.078); in experiment 5 no learner beat the imitation control after
  correction (p_vs_imitation 0.036 to 0.097, `docs/results/frontier/pooled_tests.csv`, verified).
- Scope: all experiments.
- Limitations: the imitation copy is itself below the teacher (0.16 against the 0.25 line).
- Bears on: RQ-012, H-021.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; the experiment-5 comparisons cited are pooled and the
    teacher deficit rests on one seed; the four experiment-5 imitation teams 10, 16, 13, 15 of 75 against 18.75 give t
    -3.97 on 3 df (p 0.029), learners against the control at the run level paired p 0.06 to 0.19 (n = 4 seeds), the
    seed-0 copy 12 of 75 against 0.25 p 0.082; grade unsupported; README row 1 to be withdrawn or marked unsupported.

### F-009 Release 0.12.0 changes no simulation or PPO outcome and speeds a 16-game, 6-worker iteration 3.13x
- Type: measurement. Grade: confirmed.
- `tests/golden/baseline.json`, `tests/test_golden.py`, `experiments/profile_training.py`; CHANGELOG.md 0.12.0 Measured
  (line 201: 5.16 [4.89-5.73] to 1.65 [1.45-2.01] s); the release report in the session scratchpad (sections 06 to 08).
- Numbers: 117 games and 3 PPO records replayed with 0 differing fields, two independent captures agree; 64-game 6-worker
  iteration 2.10x.
- Scope: exactness on the covered trainers; speed on one Apple M1 under background load.
- Limitations: goldens omit genetic, NEAT, imitation, self-play, five combat lessons, the fine curriculum and six-worker
  pools; one unexplained stall in `numpy` `Generator.choice` (one of eleven invocations; CHANGELOG.md lines 222-226 report ten later
  invocations clean, and the 0.12.0 release report in the session scratchpad adds twelve more under traceback dumps, 22 in all).
- Bears on: RQ-056, RQ-019, H-079.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; the speed ratio is two medians of three repetitions without
    an interval; 5.16 / 1.65 = 3.13 with min-max bounds 2.4 to 4.0, the exactness half a deterministic replay (n = 3
    repetitions per cell); confirmed for exactness, supported for the speed figure (one machine, background load).

### F-010 Cold REINFORCE learned nothing at any batch size
- Type: measurement. Grade: preliminary.
- Experiment 5 batch block (five `results/batch_e*` folders, tag exp5-honest-bars-resume); `docs/results/batch_size/README.md`
  Results table (verified).
- Numbers: forced through both survival lessons at every size and hunt 1 passive at 4, 8, 16; 0 of 75 in every cell.
- Scope: seed 16, three hours per variant, 0.10.3 rules.
- Limitations: one seed; no REINFORCE learning-rate sweep accompanied it.
- Bears on: RQ-048, H-069.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; one seed, and the five cells differ in batch, not seed; 0 of
    375 pooled against 1 in 24 is p 1e-7 if games are independent but all at seed 16, against cold PPO in the same cells
    (0, 2, 1, 6, 8) the paired exact test sits at its floor 0.125, n = 5 cells; grade preliminary; replication at other
    seeds is required before "supported".

## B. Reinforcement-learning optimisation

### F-011 PPO's default update un-sharpens a warm-started policy: entropy rises throughout fine-tuning
- Type: measurement. Grade: confirmed (replicated across 56 independently trained warm PPO runs, six training seeds,
  both rule regimes).
- Every warm PPO run of experiments 1 to 4; `docs/results/full_methods/analysis/stats.md`, `docs/results/sizes/analysis/stats.md`,
  `docs/results/initializers/analysis/stats.md`, `docs/results/lessons_ppo/analysis/stats.md`, `docs/results/growth_fixed/README.md`,
  `entropy_by_method.png` in each folder.
- Numbers: entropy rose from the first iteration to the final 200-iteration window in 56 of 56 warm PPO runs (sign test
  p 3e-17): the eight seed-0 runs of experiments 1 to 4 (0.44 to 0.97 at the start, 1.17 to 1.85 at the end) and the 48
  experiment-5 and 5b runs at seeds 16, 19, 20, 21, 22 (0.31 to 0.47 at the start, 0.99 to 1.76 at the end;
  `results/frontier_*/summary.json` and `results/*_s22_*/summary.json`); by folder 0.45 to 1.82 (full_methods), 0.45 to
  about 1.2 (sizes), 0.45 to 1.17 and 0.68 to 1.44 (initializers), 0.48 to 1.85 by iteration 9,457 (lessons_ppo), 0.48
  to 1.73 (experiment 3), 0.48 to 1.99 (growth_fixed); the criterion met once in 43 experiment-4 sweep cells (kill 2,
  iteration 775, then 1 of 75). The published 'slope +0.06 per 100, p = 2e-288' is removed: an OLS fit with residual
  lag-1 autocorrelation 0.90.
- Scope: warm PPO at lr 1e-3, entropy bonus 0.01, four update epochs, clip 0.2, warm-started from an imitation copy of
  the voting brain.
- Limitations: every warm start is an imitation copy of the voting brain (different copies at different seeds); the
  mechanism (several passes per batch at a cold-start learning rate) is inference; no warm-PPO settings sweep tested the
  remedy; the rise is not monotone within a run.
- Bears on: RQ-011, H-018, H-019.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-011 PPO's default update un-sharpens a warm-started policy: entropy rises throughout fine-tuning
    > - Type: measurement. Grade: confirmed.
    > - Every warm PPO run of experiments 1 to 4; `docs/results/full_methods/analysis/stats.md`, `docs/results/sizes/analysis/stats.md`,
    >   `docs/results/initializers/analysis/stats.md`, `docs/results/lessons_ppo/analysis/stats.md`, `docs/results/growth_fixed/README.md`,
    >   `entropy_by_method.png` in each folder.
    > - Numbers: 0.45 to 1.82 (slope +0.06 per 100, p = 2e-288); 0.45 to about 1.2 (sizes); 0.45 to 1.17 and 0.68 to 1.44
    >   (initializers); 0.48 to 1.85 by iteration 9,457 (lessons_ppo); 0.48 to 1.73 (experiment 3); 0.48 to 1.99 (growth_fixed); the
    >   criterion met once in 43 experiment-4 sweep cells (kill 2, iteration 775, then 1 of 75).
    > - Scope: warm PPO from the imitation champion on default settings (lr 1e-3, entropy 0.01, 4 update epochs, clip 0.2).
    > - Limitations: all cells seed 0 and the same warm start; the mechanism (several passes per batch at a cold-start learning
    >   rate) is inference; no warm-PPO settings sweep tested the remedy.
    > - Bears on: RQ-011, H-018, H-019.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): strengthened; the published "slope +0.06 per 100, p 2e-288" is an OLS
    fit with lag-1 residual autocorrelation 0.90 (effective n about 63 of 1,150) and the Limitation "all cells seed 0"
    was out of date; entropy rose from the first iteration to the final 200-iteration window in 56 of 56 warm PPO runs
    (eight seed-0 runs in docs/results plus 48 experiment-5 and 5b runs at seeds 16, 19, 20, 21, 22 under results/),
    sign test p 3e-17, n = 56 runs over six seeds; grade confirmed.

### F-012 A bigger batch (episodes per epoch) is the strongest lever for a cold start
- Type: measurement. Grade: supported (the direction replicated across regimes; the magnitude, and 'strongest' against
  entropy and learning rate, rest on single-seed comparisons).
- Sensitivity sweep (`results/sensitivity_20260903_153031`, tag exp1-sweep), batch block and batch64 of experiments 5 and 5b;
  `docs/results/sensitivity/README.md`, `docs/results/batch_size/README.md`, `docs/results/batch64/README.md`.
- Numbers: 16 episodes took cold PPO to 7 opponents by iteration 72 (default 322) and 4 of 75; at equal wall clock the ladder
  is monotone in batch (0, 2, 1, 6, 8 of 75); batch64 at four seeds 37 of 300.
- Scope: cold PPO; the direction, not the numbers, replicates across rule regimes.
- Limitations: the only direct batch comparisons are single-seed (seed 0 at equal iterations; seed 16 at equal wall clock);
  batch64 at four seeds has no 16-game comparator at the same seeds and rules (TECHNICAL_DEBT.yaml TD-039); wall clock and
  samples are entangled in experiment 5; entropy differs between the batch block (0.02) and batch64 (0.001).
- Bears on: RQ-006, RQ-048, H-011, H-068.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; a dose-response over five one-seed cells, and the sweep's
    tournament evidence is nil; Spearman rho of wins on batch 0.90, p 0.037 (n = 5 cells at seed 16; exact minimum
    0.017), lessons strictly monotone, sweep 4 against 0 Fisher p 0.12, batch64 against the 44 frontier cold runs Welch
    p 0.026 and Mann-Whitney p 0.005 (RETRO section 1, crosses the rule change); grade supported for the direction,
    preliminary for the magnitude and for "strongest"; no run-level test of batch at a fixed seed set exists until 6E.

### F-013 A smaller entropy bonus (0.001) helps cold PPO sharpen; lr 1e-2 sharpens both methods into poor policies; lr 3e-3 helps cold REINFORCE
- Type: measurement. Grade: preliminary (one run per setting; seed 0 for the sweep, seed 16 for the one post-0.10 cell).
- Sensitivity sweep; `docs/results/sensitivity/README.md` table, `docs/results/sensitivity/analysis/trends.csv`.
- Numbers: PPO entropy 1.63 at 150 against 2.09 default, score 0.23; lr 1e-2 entropy 1.45 (REINFORCE) and 1.86 (PPO)
  with survival 129 and 144 ticks against 132 and 202 at the defaults, so the 'poor policy' reading holds for PPO and is
  not shown for REINFORCE; REINFORCE lr 3e-3 survival 156 against 132, training wins 0.31 against 0.12.
- Scope: seed 0, 150 iterations, one setting changed at a time.
- Numbers, the only post-0.10 test of the entropy lever: in the batch block's accidental six-variant cell at 4 games
  (`docs/results/batch_size/README.md` 'The six-variant first cell') cold PPO with entropy 0.001 reached beat 7 and won
  4 of 75 against 0 at 0.02; the retention panel bought nothing (one seed, 16, under six-variant shared load). The 4
  against 0 is Fisher p 0.12.
- Limitations: no tournament wins for the sweep variants; the combination was adopted for experiment 2 untested; three
  default duplicates in the sweep; no between-run variance exists for any contrast; replication at two or more seeds is
  required.
- Bears on: RQ-006, H-012, H-013.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-013 A smaller entropy bonus (0.001) helps cold PPO sharpen; lr 1e-2 sharpens both methods into poor policies; lr 3e-3 helps cold REINFORCE
    > - Type: measurement. Grade: preliminary.
    > - Sensitivity sweep; `docs/results/sensitivity/README.md` table, `docs/results/sensitivity/analysis/trends.csv`.
    > - Numbers: PPO entropy 1.63 at 150 against 2.09 default, score 0.23; lr 1e-2 entropy 1.45 and 1.86, survival 129 and 144
    >   ticks; REINFORCE lr 3e-3 survival 156 against 132, training wins 0.31 against 0.12.
    > - Scope: seed 0, 150 iterations, one setting changed at a time.
    > - Numbers, the only post-0.10 test of the entropy lever: in the batch block's accidental six-variant cell at 4 games
    >   (`docs/results/batch_size/README.md` 'The six-variant first cell') cold PPO with entropy 0.001 reached beat 7 and won 4 of 75
    >   against 0 at 0.02; the retention panel bought nothing (one seed, 16, under six-variant shared load).
    > - Limitations: no tournament wins for the sweep variants; the combination was adopted for experiment 2 untested; three default
    >   duplicates in the sweep.
    > - Bears on: RQ-006, H-012, H-013.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; one run per setting at seed 0 (the sweep) and
    seed 16 (the six-variant cell); Fisher 4 against 0 p 0.12, endpoint contrasts reproduced (PPO entropy 1.63 against
    2.09; survival 197 against 184), the lr 1e-2 "poor policy" reading holds for PPO and is not shown for REINFORCE
    (survival 129 against 132), n = 1 per setting; grade preliminary; replication cost (section 4) 10 cells, about 20 h,
    with F-012 at 64 games against the existing S1 controls.

### F-014 PPO has the most stable score of the reward methods
- Type: inference. Grade: unsupported.
- `docs/results/full_methods/README.md` claim 5, by reference to `entropy_by_method.png` and `score_by_time.png`.
- Numbers: sd of the training score over the final 200 iterations of experiment 1 (one run per method, seed 0): cold PPO
  0.44, warm PPO 0.54, cold REINFORCE 0.45, GA and NEAT 0.06; it does not show PPO as the most stable. The folder itself
  holds no dispersion statistic.
- Reading: the audit recommends withdrawing claim 5 of `docs/results/full_methods/README.md` or restating it as 'PPO
  reached the highest training score' (1.08 and 0.60 against -0.08).
- Bears on: RQ-011, H-020.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-014 PPO has the most stable score of the reward methods
    > - Type: inference. Grade: unsupported.
    > - `docs/results/full_methods/README.md` claim 5, by reference to `entropy_by_method.png` and `score_by_time.png`.
    > - Numbers: none; no dispersion statistic exists in the folder.
    > - Bears on: RQ-011, H-020.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; no dispersion statistic was ever computed and the available
    one does not favour PPO; sd of the training score over the final 200 iterations of experiment 1: cold PPO 0.44, warm
    PPO 0.54, cold REINFORCE 0.45, GA and NEAT 0.06, n = 1 run per method; grade unsupported; the audit recommends
    withdrawing claim 5 of docs/results/full_methods/README.md or restating it as "PPO reached the highest training
    score".

### F-015 Longer warm PPO fine-tuning may make the champion worse
- Type: speculation. Grade: preliminary.
- `docs/results/sizes/results.csv`, `docs/results/initializers/results.csv` (ppo_64x32 and ppo_xavier_uniform, the same
  trajectory stopped at 80 iterations: 13 of 75) against `docs/results/full_methods/results.csv` (ppo_warm at 1,150: 2 of 75).
- Numbers: 13 of 75 at 80 iterations against 2 of 75 at 1,150 (Fisher p 0.005, game-level, one trajectory, two
  champions; both below the 0.25 six-copy line).
- Limitations: neither paper draws the comparison; confounded by the champion rule (validation score regardless of
  stage); settled only by re-ranking champions by stage from the saved histories; the champion rule (best validation
  score over all checkpoints, six games each) gives the longer history more opportunities to select on validation noise;
  resolve by re-ranking the saved histories by stage and, for a run-level answer, by stopping warm PPO at several
  lengths across seeds.
- Bears on: RQ-011.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-015 Longer warm PPO fine-tuning may make the champion worse
    > - Type: speculation. Grade: preliminary.
    > - `docs/results/sizes/results.csv`, `docs/results/initializers/results.csv` (ppo_64x32 and ppo_xavier_uniform, the same
    >   trajectory stopped at 80 iterations: 13 of 75) against `docs/results/full_methods/results.csv` (ppo_warm at 1,150: 2 of 75).
    > - Limitations: neither paper draws the comparison; confounded by the champion rule (validation score regardless of stage);
    >   settled only by re-ranking champions by stage from the saved histories.
    > - Bears on: RQ-011.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; checkpoint selection (the best of 1,150
    validation scores against the best of 80) is confounded with fine-tuning length; Fisher 13 against 2 p 0.0049, both
    below the 0.25 line, n = 1 trajectory read at two lengths; grade preliminary, type speculation; replication needs no
    training (section 4's second cheaper item: re-rank the saved checkpoint histories by stage; hours unmeasured).

### F-016 Cold REINFORCE cannot use a long discount horizon
- Type: measurement. Grade: preliminary (two training seeds, same direction at every long discount; regraded
  2026-12-12, RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 1). Candidate for replication: TD-076 (cold REINFORCE discount 0.98 against 0.999 at
  four new seeds, 8 cells, hours unmeasured).
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement. Grade: supported.
  - Reason (2026-12-12): two agreeing seeds are directional evidence, and a run-level inference across two runs a
    side cannot support a claim about the algorithm.
- Experiment 4 horizon sweep (sixteen `results/horizon_g*_s*`, tag exp4-growth); `docs/results/horizon/pooled.csv` (verified),
  `docs/results/horizon/cells.csv`.
- Numbers (applied 2026-12-12 by the consistency review: analyses/STATS_AUDIT.md section 6's Numbers text for F-016,
  which waited on the owner's choice, decided 2026-12-12 item 1): wins of 75 by seed 0 and 1: 17 and 8 at 0.98, 4 and
  3 at 0.9979, 7 and 2 at 0.999; pooled 25, 7 and 9 of 150 (Fisher p 0.001 and 0.006, game-level, phi 3.9 at 0.98 on
  1 df: the two runs differ by more than binomial sampling allows); run-level Welch p 0.29 for both contrasts
  (permutation floor 0.33, which no data can pass; not evidence against the direction); what holds at the run level:
  criterion met in 4 of 6 runs at 0.98 and below against 1 of 10 above (Fisher p 0.036, cut post hoc, exploratory);
  need-death share rises with the discount (Spearman rho 0.62 over 16 runs, p 0.010); both seeds at 0.9979 and 0.999
  forced through beat 1 or beat 3.
  - Original Numbers (as registered; replaced 2026-12-12 by the consistency review, rule 7):
    > - Numbers: 25 of 150 at 0.98 (interval 0.116 to 0.234); 7 at 0.9979 (p = 0.001); 9 at 0.999 (p = 0.006); criterion met in one
    >   of ten cells at 0.99 and above; need deaths up to 0.80.
- Scope: cold REINFORCE, lr 3e-3, 16 episodes, seeds 0 and 1.
- Limitations: 0.98 and 0.995 indistinguishable (p = 0.88, game-level); no correction over eight discounts (28
  uncorrected pairwise contrasts); `pooled.csv` rounds 0.9975 and 0.9979 to the same key; confirming the direction
  needs 0.98 against a long horizon at four or more seeds (TD-076). Added 2026-12-12 by the consistency review from
  analyses/STATS_AUDIT.md section 6; the original line:
    > - Limitations: 0.98 and 0.995 indistinguishable (p = 0.88); no correction over eight discounts; `pooled.csv` rounds 0.9975
    >   and 0.9979 to the same key.
- Bears on: RQ-033, H-048.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (text qualified; the critic's correction of "regraded",
    STATS_AUDIT.md 8.3 item 10); the pooled 150-game Fisher rests on 2 runs a side with phi 3.9 at 0.98 on 1 df (the two
    runs differ by more than binomial sampling allows), so the pooled p-values are game-level, and 28 uncorrected
    contrasts carry a post-hoc cut; both seeds agree in direction at every long discount (17 against 4 and 7 at seed 0;
    8 against 3 and 2 at seed 1), the rubric's route to "supported" at two seeds and the reading auditor C applied to
    F-038 on the same file; the run-level trend over 16 runs (Spearman rho -0.34, p 0.19) and the 2+2 Welch p 0.29 at a
    floor of 0.33 that no data can pass are not evidence against; at the run level the criterion was met in 4 of 6 runs
    at 0.98 and below against 1 of 10 above (Fisher p 0.036, post hoc) and the need-death share rises with the discount
    (rho 0.62, p 0.010), n = 16 runs; grade supported for the direction. Owner's alternative (8.2 item 1): require a
    run-level test at two seeds, in which case F-016 and F-038 fall to preliminary together; section 6's Grade, Numbers
    and Limitations texts for F-016 wait on that choice.

### F-017 At equal wall clock the ladder of cold PPO is monotone in the batch size, and 64 games per update met the criterion in 812 updates and 1.47 hours
- Type: measurement. Grade: preliminary (one run per cell, seed 16).
- Experiment 5 batch block; `docs/results/batch_size/README.md` (verified table).
- Numbers: 4, 8, 16, 32, 64 games reached beat 1, beat 3, beat 3, beat 11, the criterion; Spearman rho 0.97, exact
  permutation p 0.033 for the ladder and rho 0.90, p 0.083 for the tournament (0, 2, 1, 6, 8 of 75, not itself
  monotone); 8 of 75 is p 0.013 against 1 in 24 (Wilson 0.055 to 0.197).
- Scope: seed 16, three hours per variant, entropy 0.02, retention panel off, 0.10.3 rules.
- Limitations: one seed; batch_e4 ran under six-variant load (a lower bound); the 64 cell's pass was one in three runner
  batches; the 812-update pass is one stopping time at a bar that certifies only 'above 1 in 24' (0.010 lucky passes
  expected over three runner batches) and did not recur at the same seed under 0.11.1 (batch64_s16, 3,150 iterations, no
  criterion); among the five 64-game cold PPO runs the criterion was met in 3 of 5 (812, 1,808, 2,836) and 812 is the
  fastest.
- Bears on: RQ-048, RQ-006, H-068.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-017 At equal wall clock the ladder of cold PPO is monotone in the batch size, and 64 games per update met the criterion in 812 updates and 1.47 hours
    > - Type: measurement. Grade: preliminary.
    > - Experiment 5 batch block; `docs/results/batch_size/README.md` (verified table).
    > - Numbers: 4, 8, 16, 32, 64 games reached beat 1, beat 3, beat 3, beat 11, the criterion; tournament 0, 2, 1, 6, 8 of 75.
    > - Scope: seed 16, three hours per variant, entropy 0.02, retention panel off, 0.10.3 rules.
    > - Limitations: one seed; batch_e4 ran under six-variant load (a lower bound); the 64 cell's pass was one in three runner batches.
    > - Bears on: RQ-048, RQ-006, H-068.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; one run per cell at seed 16, and the 812-update
    pass did not recur at the same seed under 0.11.1; Spearman of ladder rank on log2 batch rho 0.97 (exact p 0.033), of
    wins rho 0.90 (p 0.083), n = 5 cells; the criterion was met in 3 of the 5 64-game cold PPO runs the program holds
    (812, 1,808, 2,836), two censored; grade preliminary; replication cost unmeasured (6E supplies the run-level test,
    section 5).

### F-018 Cold PPO at 64 games per update is the best cold setting of experiments 5 and 5b at four seeds
- Type: measurement. Grade: supported, for "best cold setting at four seeds" (run level: Mann-Whitney p 0.005 and Welch p 0.026
  against the frontier's 44 cold runs; against the imitation control paired t p 0.019, Welch 0.026, Mann-Whitney 0.057, 4+4).
  Regraded 2026-12-11 (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 5; RESEARCH_DECISIONS.md 2026-12-11 item 4).
- Experiment 5b (`results/batch64_s16_20261106_143422`, `batch64_s19_20261107_032040`, `batch64_s20_20261107_092533`,
  `batch64_s21_20261107_122812`, tag exp5b-margin); `docs/results/batch64/cells_batch64.csv` (verified), `docs/results/batch64/README.md`.
- Numbers: 11, 9, 5, 12 of 75; 37 of 300 (0.123, interval 0.091 to 0.165); p 5e-9 against chance; p 0.001 against the 0.072
  null; p 0.0011 by Fisher against the imitation control's 14 of 300 (the three pooled p-values are game-level figures, see
  Limitations; run level: against chance t p 0.029, against the 0.072 null t p 0.089, against the control paired t p 0.019);
  criterion at seeds 20 (1,808) and 21 (2,836).
- Scope: 0.11.1 rules, combat lessons, discount 0.995, entropy 0.001.
- Limitations: p 0.0011 sits at, not under, the experiment-wide line of 0.00104; the control was measured under 0.10 rules; no
  16-game cell at the same seeds under 0.11; the pooled p 0.0011 against the control and p 0.001 against the 0.072 null are
  game-level figures; with the run as the unit they are 0.02 to 0.06 and 0.09 (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 1), and no
  run-level test at four runs can reach the experiment-wide line.
- Bears on: RQ-048, RQ-013, RQ-006, H-068, H-022.
  - Original (the 2026-11 claims as registered 2026-12-07, replaced 2026-12-11; kept so nothing is silently removed):
    > ### F-018 Cold PPO at 64 games per update is the best cold setting of experiments 5 and 5b at four seeds
    > - Type: measurement. Grade: supported.
    > - Experiment 5b (`results/batch64_s16_20261106_143422`, `batch64_s19_20261107_032040`, `batch64_s20_20261107_092533`,
    >   `batch64_s21_20261107_122812`, tag exp5b-margin); `docs/results/batch64/cells_batch64.csv` (verified), `docs/results/batch64/README.md`.
    > - Numbers: 11, 9, 5, 12 of 75; 37 of 300 (0.123, interval 0.091 to 0.165); p 5e-9 against chance; p 0.001 against the 0.072
    >   null; p 0.0011 by Fisher against the imitation control's 14 of 300; criterion at seeds 20 (1,808) and 21 (2,836).
    > - Scope: 0.11.1 rules, combat lessons, discount 0.995, entropy 0.001.
    > - Limitations: p 0.0011 sits at, not under, the experiment-wide line of 0.00104; the control was measured under 0.10 rules; no
    >   16-game cell at the same seeds under 0.11; games pooled as independent.
    > - Bears on: RQ-048, RQ-013, RQ-006, H-068, H-022.
    >   - Annotation (2026-12-08, exploratory run-level reanalysis, proposal pending the owner): a run-level reanalysis (analyses/RETRO_RUN_LEVEL_TESTS.md, TD-036) keeps "best cold setting" (9.25 against 3.25 mean wins over the frontier's 44 cold runs, Mann-Whitney p 0.005) but the published p 0.0011 against the control "at the experiment-wide line" is a game-level figure: at the run level the paired t gives p 0.019 and the exact sign-flip cannot go below 0.125 with four pairs; against the 0.072 null the run-level t gives p 0.089. Proposed regrade text in that page's section 5; the grade stays preliminary.
  - Annotation (2026-12-08, exploratory run-level reanalysis; regrade applied 2026-12-11): a run-level reanalysis (analyses/RETRO_RUN_LEVEL_TESTS.md, TD-036) keeps "best cold setting" (9.25 against 3.25 mean wins over the frontier's 44 cold runs, Mann-Whitney p 0.005) but the published p 0.0011 against the control "at the experiment-wide line" is a game-level figure: at the run level the paired t gives p 0.019 and the exact sign-flip cannot go below 0.125 with four pairs; against the 0.072 null the run-level t gives p 0.089. The regrade text of that page's section 5 is applied above.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; already regraded 2026-12-11 (erratum;
    RETRO_RUN_LEVEL_TESTS.md sections 1 and 5, not re-audited); "p 0.0011 against the control" and "p 0.001 against
    0.072" are game-level; run level against the control paired t p 0.019, Welch 0.026, Mann-Whitney 0.057 (4+4),
    against 0.072 t p 0.089, against the 44 frontier cold runs Mann-Whitney p 0.005, n = 4 per arm; grade supported for
    "best cold setting at four seeds".

### F-019 Alpha spending blocked certification by retrying
- Type: measurement. Grade: supported.
- Experiment 5b batch64; `docs/results/batch64/README.md` 'What the alpha spending did at the top'; `tests/test_criterion.py`.
- Numbers: seeds 16 and 19 made 17 and 20 beat-23 attempts against a bar rising from 11 to 15 of 60; 16 of 37 batches would
  have passed a fixed 8 of 60 and none passed the rising bar.
- Limitations: descriptive bookkeeping; whether those learners were above 0.072 is unknown (tournaments 11 and 9 of 75).
- Bears on: RQ-052, H-074.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; two nulls (1 in 24 at the fixed 8 of 60; 0.072 at the rising
    bars) are mixed in one sentence, and the per-batch counts are not in committed ledgers; ledgers verified (17 and 20
    attempts, 0 confirmed, exit 0.200 and 0.133 against bar 0.233), bars 11, 12, 13 of 60 at null 0.072 reproduced,
    tournaments 11 and 9 of 75 against 0.072 one-sided p 0.018 and 0.089, n = 2 learners; grade supported.

### F-078 Target-KL early stopping at the pilot's 25th and 75th percentiles did not improve the 64-game cold PPO learner at five seeds; the strong level stalled the ladder
- Type: measurement. Grade: supported as a screening null (one experiment, five training seeds per arm, pre-registered
  analysis; it bounds the effect above by about +3 to +6 wins and does not show the effect is zero).
  - Consistency review (2026-12-12; the entry above is unchanged): the primary is the pre-registered confirmatory
    analysis of a screening stage (analyses/EXP6A_RESULTS.md section 1), and its verdicts as run are k_strong
    "fails", k_mild "inconclusive". The ladder-stall half of the title is exploratory: the pre-registered ladder test
    (iterations to enter beat 23, Welch with Holm) gave Holm p 0.57; the Fisher p 0.048 and log-rank 0.043 for
    entering beat 23 (1 of 5 against 5 of 5) are the audit's post hoc tests. This labels the secondaries as F-079 and
    F-080 already do. 'Did not improve' in the title means no improvement was detected, with the upper bound stated; no equivalence test against a pre-stated margin was run (rule 6). The Reading's "is not leaving a sample-efficiency gain on the table" is read as
    "no gain was detected at five seeds" (rule 5), not as evidence that none exists.
- Experiment 6A (`experiments/manifests/exp6a_target_kl.yaml`, commit 02d787b, release 0.12.1; ledger
  `results/exp6a_target_kl.ledger.json`); folders `results/k_strong_s{16,19,20,21,22}_*`, `results/k_mild_s{16,19,20,21,22}_*`,
  `results/control_s22_20261207_233152` and the archived `results/batch64_s{16,19,20,21}_*`; analysis
  `docs/research/program/analyses/scripts/exp6a/stage_analysis.py` (a66e7b3) and `analyses/EXP6A_RESULTS.md`.
- Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); k_strong (target 0.011) 8, 10, 2, 0, 7
  (5.4), difference -2.8, 95 percent interval -8.5 to +2.9, Holm-adjusted Welch p 0.58, verdict "fails"; k_mild
  (0.0145) 5, 12, 11, 11, 11 (10.0), +1.8, -2.9 to +6.5, Holm p 0.58, "inconclusive". Paired differences by seed
  (16, 19, 20, 21, 22; arm minus control): k_strong -3, +1, -3, -12, +3; k_mild -6, +3, +6, -1, +7. Criterion met: 2
  of 5 controls, 1 of 5 in each arm; restricted mean iterations to the criterion at 3,150: 2,819 control, 2,940
  strong (+122, bootstrap -419 to +721), 3,058 mild (+239, -184 to +776). Iterations to enter beat 23: +543 (strong,
  four of five never) and +238 (mild), Holm p 0.57. Population rate: 0.243 control, 0.189 strong, 0.211 mild. The
  strong arm was forced through hunt 1 passive and beat 1 in four of five runs (controls 0 and 1 of 5), skipped a
  pass in 59 percent of updates (mild 35 percent) and ended at entropy 0.40 to 0.45 in those four runs against the
  control's 0.81 to 0.87. Machine-hours: 22.33 h for the eleven new cells (mean 2.03 h a cell, range 1.62 to 2.65).
- Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules, seeds 16 to 22, 3,150 iterations.
- Limitations: five seeds detect about 7 wins, so a gain of a few wins is neither shown nor excluded; the control arm
  is shared with 6B and 6C; four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the
  KL percentiles that set the levels came from the first three lessons, and a fixed target stops a different share of
  updates on each lesson (0.20 to 0.68 on the lessons every run reached; 0.82 in the one strong run on beat 23).
- Reading: the clipped objective with four passes is not leaving a sample-efficiency gain on the table that a fixed
  KL stop recovers; a stop that bites on most updates costs ladder progress. The lesson dependence of the stop share is
  the finding the design said to record, and it motivates the registered follow-up on adaptive or lesson-dependent
  targets, which is not scheduled.
- Bears on: RQ-057, RQ-048, RQ-007; H-080 (target-KL half), H-083 (consistent, exploratory).
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (reconstruction); none that changes the verdict, with the
    sensitivity that the strong arm's deficit is carried by seed 21; k_strong 8, 10, 2, 0, 7 against control 11, 9, 5,
    12, 4: difference -2.8, Welch p 0.291, 95 percent interval -8.52 to +2.92, Holm 0.581, sign-flip 0.50 (floor
    0.0625), Mann-Whitney 0.31, Hedges g -0.65, arm phi 3.55 (4 df), leave-one-seed-out difference -0.5 (p 0.84) without
    seed 21; k_mild 5, 12, 11, 11, 11: +1.8, interval -2.93 to +6.53, Holm 0.581, sign-flip 0.56, phi 0.92 (4 df);
    control phi 1.74 (4 df); detectable at 80 percent power 7.2 wins; ladder: strong entered beat 23 in 1 of 5 against 5
    of 5 (Fisher p 0.048, log-rank 0.043), forced hunt 1 passive 4 of 5 against 0 (p 0.048); n = 5 runs per arm; grade
    supported as a screening null; the fail-rule reading (interval entirely below +5) reproduces for k_strong and not
    for k_mild; section 6 proposes the seed-21 sensitivity sentence for Limitations (decision item 10).

### F-079 Whole-budget learning-rate decay (linear or cosine to 1e-4 over 3,150 iterations) did not improve the 64-game cold PPO champion at five seeds; every schedule run met the win criterion, about 840 iterations sooner than the controls' restricted mean
- Type: measurement. Grade: supported as a screening null on the primary (one experiment, five training seeds per
  arm, pre-registered analysis; it bounds the competence effect above by about +6 to +7 wins and does not show it is
  zero); the ladder-climb secondary favours both schedules and is exploratory (the restricted-mean interval excludes
  zero, but the log-rank is carried by three censored controls and the design placed the within-stage criterion time
  among the exploratory outcomes).
  - Consistency review (2026-12-12; the entry above is unchanged): the primary is the pre-registered confirmatory
    analysis of a screening stage, verdicts "inconclusive" for both arms. 'Did not improve' in the title means no improvement was detected, with the upper bound stated; no equivalence test against a pre-stated margin was run (rule 6).
- Experiment 6B (`experiments/manifests/exp6b_lr_schedule.yaml`, hash fa365e70..., release 0.12.1; ledger
  `results/exp6b_lr_schedule.ledger.json`); folders `results/linear_s{16,19,20,21,22}_*`,
  `results/cosine_s{16,19,20,21,22}_*`, `results/control_s22_20261207_233152` and the archived
  `results/batch64_s{16,19,20,21}_*`; analysis `docs/research/program/analyses/scripts/exp6a/stage_analysis.py`
  (a66e7b3, `--arms linear,cosine`) and `analyses/EXP6B_RESULTS.md`.
- Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); linear 10, 13, 11, 10, 10 (10.8), difference
  +2.6, 95 percent interval -1.75 to +6.95, Holm-adjusted Welch p 0.37, verdict "inconclusive"; cosine 13, 12, 6, 10, 5
  (9.2), +1.0, -4.2 to +6.2, Holm p 0.67, "inconclusive". Paired differences by seed (16, 19, 20, 21, 22; arm minus
  control): linear -1, +4, +6, -2, +6; cosine +2, +3, +1, -2, +1. Criterion met: 2 of 5 controls, 5 of 5 in each arm,
  at 1,570 to 2,405 (linear) and 1,568 to 2,336 (cosine) iterations; restricted mean iterations to the criterion at
  3,150: 2,819 control, 1,972 linear (-847, bootstrap -1,340 to -266), 1,984 cosine (-835, -1,310 to -255); log-rank
  p 0.0197 each. Iterations to enter beat 23: -577 (linear, Welch p 0.037) and -523 (cosine, 0.063), Holm 0.073.
  Merit exits 8.8 and 8.2 against 7.2. Population rate 0.219 and 0.245 against 0.243. No run reached the 1e-4 floor:
  rates at the criterion 3.1e-4 to 5.5e-4 (linear) and 2.4e-4 to 5.5e-4 (cosine); beat 7 and beat 23 were passed by
  merit in 10 of 10 schedule runs, entered at 3.6e-4 to 7.2e-4 and passed at 2.9e-4 to 7.1e-4, against the
  controls' 2 of 5 and 1 of 5 at 1e-3; forced promotions 1 (linear) and 4 (cosine), all on hunt 1 passive and
  beat 1 at entry rates of 8.6e-4 to 9.9e-4, against the controls' 6; entropy within 0.1 nats of the control at
  every lesson and at matched iterations 500 to 1,500 (cosine 0.15 nats above at iteration 250, p 0.31). Machine-hours:
  12.43 h for the ten schedule cells (`control_s22`'s 2.40 h is in 6A's ledger).
- Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules, seeds 16 to 22, 3,150 iterations,
  `lr_horizon` tied to the cap. The realised schedules decayed to a third or a half of the top rate, not a tenth.
- Limitations: five seeds detect about 7 wins (planning figure at sd 3.56; the linear arm's observed sds put its
  own decision boundary near 5.3); the control arm is shared with 6A and 6C (contrasts correlated 0.5);
  four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the efficiency result rests on
  10 events against 2 with three controls censored; `cosine_s16`'s wall clock includes 3.5 h of sleep and is excluded.
- Reading: lowering the step over the budget did not produce a detectably stronger champion, and it did not starve
  the late lessons; what it did, in every run, was pass beat 7 and beat 23 by merit where three of five constant-rate
  controls were forced or stalled. Whether that is the rate or the earlier arrival cannot be separated here. The
  speedup is the campaign's first efficiency lead and is a candidate confirmatory outcome for a later design, not a
  confirmed lever.
- Bears on: RQ-057, RQ-048; H-100 (whole-budget half), H-083 (consistent, exploratory), H-101 (6D's premise).
  - Audit (2026-12-11): not yet audited; written after the statistical audit under its unit rules (run as the unit,
    paired differences by seed shown beside the Welch test, which is the pre-registered one; analyses/EXP6B_RESULTS.md
    section 1.2).

### F-080 A learning rate that restarts at each promotion and decays within the lesson (decay 0.005 or 0.001) did not improve the 64-game cold PPO champion at five seeds; every run met the win criterion, and at decay 0.005 about 1,070 iterations sooner than the controls' restricted mean
- Type: measurement. Grade: supported as a screening null on the primary (one experiment, five training seeds per
  arm, pre-registered analysis; it bounds the competence effect above by about +7 to +9 wins and does not show it is
  zero); the criterion-time and ladder-climb secondaries favour decay 0.005 and are exploratory (the restricted-mean
  interval excludes zero and the ladder passes Holm, but both rest on the same five controls as 6A and 6B, three of
  them censored, and the design placed the within-stage criterion time among the exploratory outcomes).
  - Consistency review (2026-12-12; the entry above is unchanged): the primary is the pre-registered confirmatory
    analysis of a screening stage, verdicts "inconclusive" for both arms. 'Did not improve' in the title means no improvement was detected, with the upper bound stated; no equivalence test against a pre-stated margin was run (rule 6). The paired
    differences by seed, which the Audit line says are shown and which F-078 and F-079 show, were missing; from
    analyses/EXP6C_RESULTS.md section 1 (seeds 16, 19, 20, 21, 22; arm minus control): decay 0.005 -3, -2, +8, +4, +9
    (paired t p 0.27, sign-flip 0.31); decay 0.001 -3, -2, +3, -3, +12 (paired t p 0.65, sign-flip 0.88), a display,
    not a test.
- Experiment 6C (`experiments/manifests/exp6c_lesson_reset.yaml`, sha256 ae177790..., release 0.12.1; ledger
  `results/exp6c_lesson_reset.ledger.json`); folders `results/decay_fast_s{16,19,20,21,22}_*`,
  `results/decay_slow_s{16,19,20,21,22}_*`, `results/control_s22_20261207_233152` and the archived
  `results/batch64_s{16,19,20,21}_*`; analysis `docs/research/program/analyses/scripts/exp6a/stage_analysis.py`
  (a66e7b3, `--arms decay_fast,decay_slow`) and `analyses/EXP6C_RESULTS.md`.
- Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); decay 0.005 8, 7, 13, 16, 13 (11.4),
  difference +3.2, 95 percent interval -2.16 to +8.56, Holm-adjusted Welch p 0.41, verdict "inconclusive"; decay 0.001
  8, 7, 8, 9, 16 (9.6), +1.4, -3.86 to +6.66, Holm p 0.56, "inconclusive". Criterion met: 2 of 5 controls, 5 of 5 in
  each arm, at 1,555 to 1,904 (0.005) and 2,030 to 2,850 (0.001) iterations; restricted mean iterations to the criterion
  at 3,150: 2,819 control, 1,745 (-1,073, bootstrap -1,444 to -540; log-rank p 0.013) and 2,516 (-303, -762 to +270;
  p 0.074). Iterations to enter beat 23: -744 (Welch p 0.014, Holm 0.028) and -456 (0.15). Merit exits 8.4 and 8.6
  against 7.2. Population rate 0.240 and 0.256 against 0.243. The rate restarted at 1e-3 at every promotion; decay
  0.005 ended long lessons at 8.1e-5 to 1.2e-4 (beat 1, beat 3) and passed two by merit below 1e-4; its three runs
  forced through hunt 1 passive ended it at 6.7e-6. No run was forced through a beat lesson (controls: 6); five were
  forced through hunt 1 passive (controls: 0), as were 6B's and 6A's arms at undecayed rates. Machine-hours: 14.51 h
  for the ten treatment cells (`control_s22`'s 2.40 h is in 6A's ledger).
- Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules with a 1,000-iteration patience,
  seeds 16 to 22, 3,150 iterations.
- Limitations: five seeds detect about 7 wins (planning figure at sd 3.56); the control arm is shared with 6A and 6B
  (contrasts correlated 0.50); four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the
  efficiency result rests on 10 events against 2 with three controls censored; decay 0.001 stayed near the constant
  rate for most of its run, so the two levels are not a dose series.
- Reading: restarting and decaying the step within each lesson did not produce a detectably stronger champion. The
  faster decay gave the earliest criterion times of the campaign's screening arms, and every schedule of 6B and 6C met
  the criterion at every seed; because all of them are measured against the same five controls, and a near-constant
  arm shared the pattern, the speedup is a candidate for 6D's fresh control, not a confirmed lever.
- Bears on: RQ-057, RQ-048; H-100 (lesson-reset half), H-101 (6D), H-083 (consistent, exploratory), H-084 (pooled
  reading).
  - Audit (2026-12-12): not yet audited; written under the audit's unit rules (run as the unit, paired differences by
    seed shown beside the Welch test, which is the pre-registered one; analyses/EXP6C_RESULTS.md section 1.2).

## C. Curriculum learning and scaffolding

### F-020 A curriculum of lessons let a cold policy-gradient learner graduate from random weights under the 0.7 and 0.8 rules
- Type: measurement. Grade: preliminary.
- Experiment 2 (`results/lessons_methods_20260903_201917`, `results/lessons_ppo_20260906_100937`);
  `docs/results/lessons_methods/paper.md` 3.2 and 3.10, `docs/results/lessons_ppo/results.csv` (verified, cold PPO 0.16).
- Numbers: cold REINFORCE promotions at 121, 183, 858, 1,148, 3,461, 3,628, 3,798 and 7 of 75 (against experiment 1's 0,
  p = 0.014); cold PPO promotions at 17, 50, 146, 213, 450, 499, 912, criterion at 1,761 (2.6 hours), 12 of 75 (against
  imitation's 12, p = 1.0; against warm PPO's 2, p = 0.009). The tournament seated six copies in the 24-tribute field,
  so a team of random tributes wins 0.25 (18.75 of 75); cold REINFORCE's 7 (p 0.0005 below) and cold PPO's 12 (p 0.043
  below) are below it, experiment 1's 0 far below (p 4e-10); the p-values are Fisher tests between two single champions'
  tournaments and say nothing about the methods across training runs.
- Scope: seed 0, six copies, cold settings from the sweep, a 5-of-10 window criterion with no confirmation.
- Limitations: one run per learner; audit 1 computed P(at least 5 of 10) = 0.038 per window at a 0.207 rate (its own
  calculation), checked about 850 times on generalise.
- Reinterpretation: under the 0.10 rules the same default cell at seed 16 met nothing and every learner was at chance
  (`docs/results/baseline_lessons/README.md`); "graduate" is a criterion-dependent claim. Graduation under the point-bar
  criterion produced champions whose six-copy teams were below a random team's rate; cold REINFORCE's generalise win
  rate was under about 0.12 against the lesson's 0.207 line (zero passes in about 700 windows).
- Bears on: RQ-007, H-014.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-020 A curriculum of lessons let a cold policy-gradient learner graduate from random weights under the 0.7 and 0.8 rules
    > - Type: measurement. Grade: preliminary.
    > - Experiment 2 (`results/lessons_methods_20260903_201917`, `results/lessons_ppo_20260906_100937`);
    >   `docs/results/lessons_methods/paper.md` 3.2 and 3.10, `docs/results/lessons_ppo/results.csv` (verified, cold PPO 0.16).
    > - Numbers: cold REINFORCE promotions at 121, 183, 858, 1,148, 3,461, 3,628, 3,798 and 7 of 75 (against experiment 1's 0,
    >   p = 0.014); cold PPO promotions at 17, 50, 146, 213, 450, 499, 912, criterion at 1,761 (2.6 hours), 12 of 75 (against
    >   imitation's 12, p = 1.0; against warm PPO's 2, p = 0.009).
    > - Scope: seed 0, six copies, cold settings from the sweep, a 5-of-10 window criterion with no confirmation.
    > - Limitations: one run per learner; audit 1 computed P(at least 5 of 10) = 0.038 per window at a 0.207 rate (its own
    >   calculation), checked about 850 times on generalise.
    > - Reinterpretation: under the 0.10 rules the same default cell at seed 16 met nothing and every learner was at chance
    >   (`docs/results/baseline_lessons/README.md`); "graduate" is a criterion-dependent claim.
    > - Bears on: RQ-007, H-014.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; the 0.25 six-copy line is absent, and every "graduate" team
    is under it; 7 of 75 P(X <= 7 | 0.25) 0.0005, 12 of 75 0.043, experiment 1's 0 of 75 4e-10, Fisher 7 against 0 p
    0.0135 and 12 against 2 p 0.0092 reproduced, cold REINFORCE's generalise win rate under about 0.12 against the
    lesson's 0.207 (zero passes in about 700 windows), n = 1 per learner; grade preliminary.

### F-021 The lesson curriculum does not shorten the warm start's path, and the last lesson plus the criterion is the bottleneck for cold learners
- Type: measurement. Grade: preliminary (one run per learner, all at seed 0; the warm REINFORCE path repeats in
  direction across experiments 1, 2 and 4, but at the same seed).
- Experiment 2; `docs/results/lessons_methods/paper.md` 3.2 and 4.2; `docs/results/lessons_ppo/README.md`.
- Numbers: warm REINFORCE graduated at 45 (lessons) against 32 (ladder, criterion 62); cold REINFORCE spent 3,497 of 7,296
  iterations on generalise with validation 0 in five iterations of six; warm PPO spent 9,406 on beat 23 and 6,693 on generalise.
- Limitations: descriptive; the three causes (rule variants, coarse validation, hiding reward) are not apportioned; the
  45-against-32 difference is between two single runs with no variance estimate; whether the curriculum shortens or
  lengthens the warm path is untested across seeds.
- Bears on: RQ-008, RQ-017, H-015, H-027.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-021 The lesson curriculum does not shorten the warm start's path, and the last lesson plus the criterion is the bottleneck for cold learners
    > - Type: measurement. Grade: supported.
    > - Experiment 2; `docs/results/lessons_methods/paper.md` 3.2 and 4.2; `docs/results/lessons_ppo/README.md`.
    > - Numbers: warm REINFORCE graduated at 45 (lessons) against 32 (ladder, criterion 62); cold REINFORCE spent 3,497 of 7,296
    >   iterations on generalise with validation 0 in five iterations of six; warm PPO spent 9,406 on beat 23 and 6,693 on generalise.
    > - Limitations: descriptive; the three causes (rule variants, coarse validation, hiding reward) are not apportioned.
    > - Bears on: RQ-008, RQ-017, H-015, H-027.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded, supported to preliminary; every cell is seed 0 and the
    rubric's "several cells that share one training seed" is preliminary; descriptive figures confirmed (criterion 52
    and 1,761; generalise at 45 and 912), the 45-against-32 iterations are two single runs with no variance estimate
    (PPO's time to criterion spans 381 to 2,704 across horizon cells), n = 1 per learner.

### F-022 The point-bar criterion of releases 0.7 to 0.9 can be met by luck
- Type: inference, later measurement. Grade: confirmed.
- `docs/results/full_methods/paper.md` 4.5 item 2 (imitation_he_uniform met it at epoch 28 then won 1 of 75);
  `docs/results/lessons_ppo/README.md` (cold PPO's pass window 0, 0.5, 0, 1, 1); `docs/results/growth_fixed/paper.md` 4.3
  ("a policy near a 0.35 win chance meets it by luck within a few thousand iterations"; warm PPO kill 2 passed at 775 then won
  1 of 75); CHANGELOG.md line 717 (a chance learner meets the 0.10.0 criterion on 13 percent of windows).
- Numbers: the criterion is at least 5 wins of 10 validation games; a learner at the lesson's chance rate passes a
  window with probability 0.038 (0.207) to 0.078 (0.25), one at 0.35 with 0.249 and one at 0.5 with 0.623, so an
  extension of thousands of iterations passes by luck with near certainty (expected windows to the first pass 27, 13,
  4).
- Reinterpretation: every "criterion met at N" of experiments 1 to 4 is a stopping time under a luck-passable rule.
- Bears on: RQ-014, H-023.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-022 The point-bar criterion of releases 0.7 to 0.9 can be met by luck
    > - Type: inference, later measurement. Grade: confirmed.
    > - `docs/results/full_methods/paper.md` 4.5 item 2 (imitation_he_uniform met it at epoch 28 then won 1 of 75);
    >   `docs/results/lessons_ppo/README.md` (cold PPO's pass window 0, 0.5, 0, 1, 1); `docs/results/growth_fixed/paper.md` 4.3
    >   ("a policy near a 0.35 win chance meets it by luck within a few thousand iterations"; warm PPO kill 2 passed at 775 then won
    >   1 of 75); CHANGELOG.md line 491 (a chance learner meets the 0.10.0 criterion on 13 percent of windows).
    > - Reinterpretation: every "criterion met at N" of experiments 1 to 4 is a stopping time under a luck-passable rule.
    > - Bears on: RQ-014, H-023.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): strengthened; the arithmetic that makes it a design fact was absent,
    and the CHANGELOG citation had drifted (line 717, not 491); per-window pass probability at 5 of 10: 0.038 at 0.207,
    0.078 at 0.25, 0.249 at 0.35, 0.623 at 0.5, expected windows to the first pass 27, 13, 4 (no sampled quantity);
    grade confirmed (design fact with the arithmetic).

### F-023 The 0.8.0 hunting lessons could not be passed by hunting
- Type: explanation (arithmetic) plus measurement. Grade: confirmed.
- Experiment 3 (`results/rewards_farsighted_20260907_055546`, `results/rewards_shaped_20260907_213943`, tag exp3-rewards);
  `docs/results/rewards_farsighted/paper.md` 3.2; CHANGELOG.md lines 790-794.
- Numbers: six copies sharing one victim score at most 0.17 kills per copy against a bar of 0.5; six of eight reinforcement
  learners spent 18,000 of 24,000 extension iterations on hunt 1 passive; the two warm starts passed in 5 and 25 iterations
  by copies killing each other; cold REINFORCE's best five-iteration mean 0.49.
- Bears on: RQ-028, H-039.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; none of substance (the 0.49 is read from the run's learning
    rows, not a committed CSV); 1/6 = 0.167 against a bar of 0.5 verified and the ladder table consistent with
    results.csv, no sampled quantity; grade confirmed.

### F-024 Cold PPO earned both hunt-rate lessons in 16 of 16 horizon cells and all nine growth_fixed promotions; every reinforcement learner reached the field, cold REINFORCE by the patience; the patience bounds a lesson's cost to 1,000 iterations
- Type: measurement. Grade: split: supported within the six-copy regime for 'cold PPO earned both hunt-rate lessons in
  16 of 16 horizon cells (eight discounts, seeds 0 and 1) and all nine promotions in growth_fixed'; preliminary for
  'every learner reached the field, cold REINFORCE by the patience in 3 of 16 horizon cells and in growth_fixed';
  confirmed (a design fact) for 'the patience bounds a lesson's cost to 1,000 iterations'.
- Experiment 4 (`results/growth_fixed_20260909_161006`, tag exp4-growth); `docs/results/growth_fixed/README.md`,
  `docs/results/growth_fixed/paper.md` 3.2, `docs/results/horizon/cells.csv`.
- Numbers: cold PPO all nine promotions earned, criterion 1,429; cold REINFORCE 2,680 with two forced; 91 patience firings
  over 219 variants; maximum lesson budget 1,000 against 3,104 before; cold PPO passed both hunting lessons in all 16 horizon cells.
- Scope: six copies.
- Reinterpretation: under one learner per game cold PPO was forced through hunt 1 passive in 32 of 44 frontier cells
  (`docs/results/frontier/README.md`), so "every learner reaches the field" is a six-copy statement.
- Bears on: RQ-029, H-040, H-041.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-024 With the hunting lessons judged on a hunt rate on a 60x60 arena, every reinforcement learner reaches the field, and the patience bounds a lesson's cost to 1,000 iterations
    > - Type: measurement. Grade: preliminary (one training seed, six copies).
    > - Experiment 4 (`results/growth_fixed_20260909_161006`, tag exp4-growth); `docs/results/growth_fixed/README.md`,
    >   `docs/results/growth_fixed/paper.md` 3.2, `docs/results/horizon/cells.csv`.
    > - Numbers: cold PPO all nine promotions earned, criterion 1,429; cold REINFORCE 2,680 with two forced; 91 patience firings
    >   over 219 variants; maximum lesson budget 1,000 against 3,104 before; cold PPO passed both hunting lessons in all 16 horizon cells.
    > - Scope: six copies.
    > - Reinterpretation: under one learner per game cold PPO was forced through hunt 1 passive in 32 of 44 frontier cells
    >   (`docs/results/frontier/README.md`), so "every learner reaches the field" is a six-copy statement.
    > - Bears on: RQ-029, H-040, H-041.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded (split); "every reinforcement learner reaches the field" is
    true only by counting forced promotions; docs/results/horizon/cells.csv: cold PPO forced on neither hunting lesson
    in 16 of 16 cells (seeds 0 and 1), cold REINFORCE forced on hunt 1 passive in 3 of 16 (all seed 0) and in
    growth_fixed, and as a side observation the 16 cold PPO teams average 12.6 of 75 under the 0.25 line (t p 0.0006,
    two seeds); split into supported (cold PPO earned both hunt lessons, two seeds, six-copy regime), preliminary (every
    learner, by patience) and confirmed (the patience bound, a design fact).

### F-025 Cold REINFORCE won 17 of 75 on the corrected lessons without attacking once in 47,869 replayed decisions
- Type: measurement. Grade: preliminary.
- Experiment 4 growth_fixed; `docs/results/growth_fixed/README.md` tournament and behaviour tables.
- Numbers: 17 of 75 (0.227, Wilson 0.147 to 0.333), at the six-copy chance line of 0.25 (binomial p 0.38 below, 0.72
  above); the experiment-2 champion's 7 was below that line (p 0.0005); the Fisher p 0.043 against it is one of eight
  uncorrected game-level tests on the page and compares two single trained policies.
- Limitations: one seed; two forced promotions; a six-copy capture rate; under 0.10 rules cold REINFORCE never left beat 1.
- Bears on: RQ-016, RQ-029.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-025 Cold REINFORCE won 17 of 75 on the corrected lessons without attacking once in 47,869 replayed decisions
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 growth_fixed; `docs/results/growth_fixed/README.md` tournament and behaviour tables.
    > - Numbers: 17 of 75 (0.227, interval 0.147 to 0.333); against its experiment-2 champion's 7, p = 0.043.
    > - Limitations: one seed; two forced promotions; a six-copy capture rate; under 0.10 rules cold REINFORCE never left beat 1.
    > - Bears on: RQ-016, RQ-029.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; 17 of 75 is at the 0.25 line, not a gain above it, and the
    Fisher p is one of eight uncorrected tests on the page; Fisher 17 against 7 p 0.043 reproduced (x 8 = 0.34), 17 of
    75 against 0.25 P(<=) 0.38 and P(>=) 0.72, the 7 of 75 below the line (0.0005), n = 1; grade preliminary; the
    behaviour count (0 attacks in 47,869 decisions) kept.

### F-026 Per-lesson interface masks did not change what cold PPO became
- Type: measurement. Grade: preliminary.
- Experiment 4 (`results/growth_masked_20260921_181812`); `docs/results/growth_masked/README.md`.
- Numbers: criterion 938 against 1,429 unmasked on the same seed; same 8 of 75; kills 0.09 against 0.03; the saving came
  on unmasked lessons (481 iterations on beat 23 against 42); both champions' six-copy teams are under the 0.25 line (8
  of 75, p 0.002).
- Limitations: one pair; PPO's time to criterion varies 381 to 2,704 across seeds; no between-run inference is possible;
  the 491-iteration saving is within the 381 to 2,704 spread of PPO's time to criterion across horizon cells.
- Bears on: RQ-031, H-044.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-026 Per-lesson interface masks did not change what cold PPO became
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 (`results/growth_masked_20260921_181812`); `docs/results/growth_masked/README.md`.
    > - Numbers: criterion 938 against 1,429 unmasked on the same seed; same 8 of 75; kills 0.09 against 0.03; the saving came on
    >   unmasked lessons (481 iterations on beat 23 against 42).
    > - Limitations: one pair; PPO's time to criterion varies 381 to 2,704 across seeds.
    > - Bears on: RQ-031, H-044.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; one pair at seed 0, and both teams 8 of 75 under
    the 0.25 line; P(X <= 8 | 0.25) 0.0016 for both, the 491-iteration saving is within PPO's 381 to 2,704 spread of
    time to criterion, n = 1 per arm; grade preliminary; replication cost unmeasured.

### F-027 Luck accounts for 8.0 of the 362 confirmation batches passed in experiment 5 (2.2 per hundred), above the paper's pre-stated threshold of one per hundred
- Type: measurement. Grade: supported.
- Experiment 5 frontier (44 `results/frontier_*` folders); `docs/results/frontier/README.md` line 112 (verified);
  `cells/*/promotions/promotions.csv`; `experiments/analyze_promotions.py`.
- Numbers: 9,502 passed windows, 362 passed batches, 8.0 lucky batches expected, 5.7 of them on beat 1; 288 survival and
  hunting batches with 0 expected; experiment-wide 459 batches, 9.5 expected.
- Limitations: expected-lucky sums batch tails assuming independent attempts and does not count the window stage. The paper's
  hypothesis H2 asked for under one lucky pass per hundred (`docs/results/frontier/paper.md` 3.3) and the measurement is 2.2,
  so H2 as stated is not supported; the paper calls it supported, which TD-047 flags. Luck is small, concentrated on beat 1,
  and zero on the survival and hunting lessons, which is the finding; 'earned, not lucky' as a blanket statement is not.
- Bears on: RQ-046, H-066.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; an expectation (8.0) reported without the range of the
    realised count; recomputed exactly from 88 ledgers: 9,502 windows, 362 batches, 8.01 expected (beat 1 5.74, beat 3
    1.29, beat 7 0.69, beat 11 0.24, beat 23 0.05; survival and hunting 0.000), realised count 95 percent range 3 to 14
    (0.8 to 3.9 per hundred), P(under one per hundred) 0.04, n = 88 learners; grade supported.

### F-028 The cold learner is forced most often on hunt 1 passive (32 of 44, 6 to 10 of 11 at every seed) and then on beat 1 (22 of 44); the warm learner is forced most often on beat 3 (22 of 44), which exceeds the cold learner's beat-3 count at every seed (+5, +5, +5, +2 of 11; paired t p 0.011, sign-flip floor 0.125)
- Type: measurement. Grade: supported for the warm beat-3 wall and the cold hunt-1-passive count; preliminary for the
  cold-beat-1 contrast against warm (reversed at seed 20, paired t p 0.15).
- Experiment 5 frontier; `docs/results/frontier/README.md` ladder table.
- Numbers: cold PPO forced on hunt 1 passive 32 of 44 and beat 1 22 of 44 (mean judged value at exit 0.62 against bar 0.73);
  warm PPO forced on beat 3 22 of 44 (0.26 against 0.47). Thirteen cold learners were forced through the very first survival
  lesson, ten of them at seeds 20 and 21 (`docs/results/frontier/README.md` line 114; `docs/results/frontier/paper.md` 3.3): a
  seed effect on the earliest lesson under the voting-brain bars, which bears on experiment 6's sample size (RQ-054).
- Limitations: descriptive; no mechanism analysed; the 44 cells share four seeds and six settings share early
  trajectories, so the seed is the replication unit; warm minus cold forced at beat 3 is +5, +5, +5, +2 of 11 per seed
  (paired t p 0.011, sign-flip floor 0.125) and cold minus warm at beat 1 is +4, +2, -1, +4 (p 0.15).
- Bears on: RQ-046, RQ-055, RQ-054, H-078.
  - Annotation (2026-12-07, exploratory, pending review of the owner where stated): a retrospective found that six of
    the eleven frontier reward settings share one byte-identical trajectory per seed through the survival lessons,
    so this finding's count of thirteen cold learners forced through the first survival lesson is eight distinct
    trajectories of 24, not thirteen of 44, and the seed effect it reports on the earliest lesson is mostly
    duplication of those shared trajectories; see analyses/RETRO_LEARNING_DYNAMICS.md section 3.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-028 The ladder's wall is beat 1 for the cold learner and beat 3 for the warm one
    > - Type: measurement. Grade: supported.
    > - Experiment 5 frontier; `docs/results/frontier/README.md` ladder table.
    > - Numbers: cold PPO forced on hunt 1 passive 32 of 44 and beat 1 22 of 44 (mean judged value at exit 0.62 against bar 0.73);
    >   warm PPO forced on beat 3 22 of 44 (0.26 against 0.47). Thirteen cold learners were forced through the very first survival
    >   lesson, ten of them at seeds 20 and 21 (`docs/results/frontier/README.md` line 114; `docs/results/frontier/paper.md` 3.3): a
    >   seed effect on the earliest lesson under the voting-brain bars, which bears on experiment 6's sample size (RQ-054).
    > - Limitations: descriptive; no mechanism analysed.
    > - Bears on: RQ-046, RQ-055, RQ-054, H-078.
    >   - Annotation (2026-12-07, exploratory, pending review of the owner where stated): a retrospective found that six of
    >     the eleven frontier reward settings share one byte-identical trajectory per seed through the survival lessons,
    >     so this finding's count of thirteen cold learners forced through the first survival lesson is eight distinct
    >     trajectories of 24, not thirteen of 44, and the seed effect it reports on the earliest lesson is mostly
    >     duplication of those shared trajectories; see analyses/RETRO_LEARNING_DYNAMICS.md section 3.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; by count the cold learner's most-forced lesson is hunt 1
    passive (32 of 44), not beat 1 (22 of 44), and the seed is the replication unit; warm minus cold forced at beat 3
    +5, +5, +5, +2 of 11 per seed (paired t p 0.011, floor 0.125), cold minus warm at beat 1 +4, +2, -1, +4 (p 0.15,
    reversed at seed 20), all counts reproduced from cells_frontier.csv, n = 4 seeds; grade supported (the warm beat-3
    wall; the cold hunt-1-passive count), preliminary (cold beat 1 against warm); retitled.

### F-029 A criterion pass under the 0.10 rules certifies beating luck, worth about one win in eight
- Type: measurement. Grade: supported.
- Experiment 5; `docs/results/frontier/paper.md` 3.4; `docs/results/rewards2/README.md`, `docs/results/batch_size/README.md`,
  `docs/results/frontier/cells/frontier_kill_k2_s21/promotions/promotions.md`, `docs/results/archetypes/README.md`.
- Numbers: under the 0.10 rules (null one in 24, 8 of 60 to confirm) four of 118 learners passed (at 2,022, 812, 2,578, 2,762)
  and won 6, 8, 10, 12 of 75; under the 0.11 rules (null 0.072 plus the 0.03 margin, 7 of 30 then 10 of 60) the two batch64
  passes won 5 and 12. The two sets of passes were judged against different nulls and are listed, not pooled. About one
  win in eight: the four 0.10-rule passers pooled 36 of 300 (0.12, Wilson 0.088 to 0.162); run level mean 9.0 of 75, 95
  percent interval 4.9 to 13.1, t p 0.020 against 1 in 24; the 6-of-75 passer is not individually above chance (p 0.093).
- Limitations: four passes; the coward-field pass is against a different field.
- Bears on: RQ-047, H-067.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-029 A criterion pass under the 0.10 rules certifies beating luck, worth about one win in nine
    > - Type: measurement. Grade: supported.
    > - Experiment 5; `docs/results/frontier/paper.md` 3.4; `docs/results/rewards2/README.md`, `docs/results/batch_size/README.md`,
    >   `docs/results/frontier/cells/frontier_kill_k2_s21/promotions/promotions.md`, `docs/results/archetypes/README.md`.
    > - Numbers: under the 0.10 rules (null one in 24, 8 of 60 to confirm) four of 118 learners passed (at 2,022, 812, 2,578, 2,762)
    >   and won 6, 8, 10, 12 of 75; under the 0.11 rules (null 0.072 plus the 0.03 margin, 7 of 30 then 10 of 60) the two batch64
    >   passes won 5 and 12. The two sets of passes were judged against different nulls and are listed, not pooled.
    > - Limitations: four passes; the coward-field pass is against a different field.
    > - Bears on: RQ-047, H-067.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; a selected, heterogeneous sample of four passers, and "one
    in nine" is 0.111 where 36 of 300 is 0.12; run level mean 9.0 of 75, sd 2.58, t against 3.125 p 0.020 (3 df), 95
    percent interval 4.9 to 13.1, pooled Wilson 0.088 to 0.162, phi 0.84 (3 df), the 6-of-75 passer alone p 0.093, n = 4
    passers (seeds per the run folders: three of the four cells CSVs carry no seed column, so "three seeds" is
    unverified from committed data, 8.3 item 9); grade supported. Section 6's "about one win in eight" was applied to
    the title and Numbers 2026-12-11 by the independent verifier, original kept ("one in nine" was 0.111 where 36 of 300
    is 0.12); its Limitations proposal (a selected, heterogeneous sample; nothing compares passers with matched
    non-passers) stays in this line.

### F-030 At beat 1 the patience is the gate, not the bar
- Type: measurement. Grade: preliminary.
- Experiment 5b bar ablation (five `results/bar_beat1_*`, tag exp5b-margin); `docs/results/bar_ablation/cells_bar_ablation.csv`
  (verified: identical rows for 0.67, 0.73, 0.80).
- Numbers: bars 0.67, 0.73, 0.80 produced one byte-identical run three times (best batch 32 of 60; patience at 2,560; 3
  of 75); 0.55 passed on the 7th batch (1.8 lucky expected), 7 of 75, 0.55 kills; 0.60 on the 20th (1.6 lucky), 3 of 75;
  7 against the control's 3 of 75, Fisher p 0.33; the 0.55 pass is a luck leak by construction (1.8 expected lucky
  passes over seven attempts; the passing batch is p 0.12 against one half).
- Limitations: one run per bar and no between-run estimate; the direction needs the same bars at two or more seeds
  before it is a result; the 0.55 result is p 0.037 uncorrected; low bars admit luck by construction.
- Bears on: RQ-051, H-072.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-030 At beat 1 the patience is the gate, not the bar
    > - Type: measurement. Grade: preliminary.
    > - Experiment 5b bar ablation (five `results/bar_beat1_*`, tag exp5b-margin); `docs/results/bar_ablation/cells_bar_ablation.csv`
    >   (verified: identical rows for 0.67, 0.73, 0.80).
    > - Numbers: bars 0.67, 0.73, 0.80 produced one byte-identical run three times (best batch 32 of 60; patience at 2,560; 3 of 75);
    >   0.55 passed on the 7th batch (1.8 lucky expected), 7 of 75, 0.55 kills; 0.60 on the 20th (1.6 lucky), 3 of 75.
    > - Limitations: one seed; the 0.55 result is p 0.037 uncorrected; low bars admit luck by construction.
    > - Bears on: RQ-051, H-072.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; one seed, three distinct runs, and the 0.55 pass
    is a luck leak by construction; 7 against the control's 3 of 75 Fisher p 0.33, 7 of 75 one-sided p 0.037 against 1
    in 24, gate arithmetic verified (1.8 expected lucky passes over seven attempts; the passing batch p 0.12 against one
    half), n = 3 distinct runs at one seed; grade preliminary; replication cost unmeasured.

### F-031 Most promotion checkpoints have a passed lesson below its bar, half of them one game short; learners stayed at the level of the first bars rather than forgetting
- Type: measurement, with the reading as inference. Grade: supported.
- Experiment 5 frontier; `docs/results/frontier/paper.md` 3.12; `docs/results/frontier/cells/*/retention/*_forgotten.csv`
  (audit 3 recomputed 343 of 498 checkpoints and 898 of 1,735 cells and matched the page).
- Numbers: 343 of 498 (0.69, same for cold and warm); survival lessons 0.57, hunt 1 passive 0.66, beat 1 0.22; 498 of
  898 slips one game short; 345 of 629 recovered. With the learner as the unit the share is 0.68 (88 learners, sd 0.12,
  interval 0.65 to 0.70; cluster bootstrap 0.67 to 0.71), the same at every seed (0.67 to 0.70); a learner exactly at a
  beat lesson's panel bar slips on half of five-game panels; the observed slip shares imply true rates near 0.66 on beat
  1 (bar 0.733), 0.41 on hunt 1 passive (0.44) and 0.53 on beat 3 (0.467).
- Limitations: five-game panels resolve in steps of 0.2; 269 slips at the final promotion have no recovery check; the baseline
  run's panel was off.
- Also recorded: in the rewards2 block the four cold learners recovered 0 of 17 slipped lessons while the two warm REINFORCE
  learners recovered 20 of 34 (`docs/results/rewards2/README.md` Gotchas); recovery is not the same for cold and warm starts.
- Bears on: RQ-040, H-058.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-031 Most promotion checkpoints have a passed lesson below its bar, half of them one game short; learners stayed at the level of the first bars rather than forgetting
    > - Type: measurement, with the reading as inference. Grade: supported.
    > - Experiment 5 frontier; `docs/results/frontier/paper.md` 3.12; `docs/results/frontier/cells/*/retention/*_forgotten.csv`
    >   (audit 3 recomputed 343 of 498 checkpoints and 898 of 1,735 cells and matched the page).
    > - Numbers: 343 of 498 (0.69, same for cold and warm); survival lessons 0.57, hunt 1 passive 0.66, beat 1 0.22; 498 of 898 slips one
    >   game short; 345 of 629 recovered.
    > - Limitations: five-game panels resolve in steps of 0.2; 269 slips at the final promotion have no recovery check; the baseline
    >   run's panel was off.
    > - Also recorded: in the rewards2 block the four cold learners recovered 0 of 17 slipped lessons while the two warm REINFORCE
    >   learners recovered 20 of 34 (`docs/results/rewards2/README.md` Gotchas); recovery is not the same for cold and warm starts.
    > - Bears on: RQ-040, H-058.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): strengthened; 498 checkpoints nest in 88 learners with no cluster
    interval, and the "at the level of the bars" reading had no arithmetic; learner-level slip share mean 0.676, sd
    0.118, t interval 0.651 to 0.701, cluster bootstrap on the pooled share 0.666 to 0.711 (design effect about 1.0), by
    seed 0.667 to 0.703, implied true rates near 0.66 (beat 1, bar 0.733), 0.41 (hunt 1 passive, bar 0.44) and 0.53
    (beat 3, bar 0.467), n = 88 learners; grade supported.

### F-032 The 0.9.0 retention panel measured trends, not pass or fail
- Type: measurement. Grade: supported.
- Experiment 4; `docs/results/growth_fixed/README.md` Retention; `docs/results/growth_fixed/paper.md` 4.2; CHANGELOG.md lines 543-546.
- Numbers: five greedy games read below the bar at the very promotion that passed a lesson (cold PPO survive 0.24
  against 0.6 at iteration 16); it did catch warm PPO losing every lesson at once and the warm GA's 0.78 to 0.17. A
  learner exactly at a 0.6 bar reads below it on 32 percent of five-game panels, at a 0.5 bar on 50 percent; the
  collapses caught are single runs at seed 0.
- Bears on: RQ-040, H-059.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-032 The 0.9.0 retention panel measured trends, not pass or fail
    > - Type: measurement. Grade: supported.
    > - Experiment 4; `docs/results/growth_fixed/README.md` Retention; `docs/results/growth_fixed/paper.md` 4.2; CHANGELOG.md lines 543-546.
    > - Numbers: five greedy games read below the bar at the very promotion that passed a lesson (cold PPO survive 0.24 against 0.6 at
    >   iteration 16); it did catch warm PPO losing every lesson at once and the warm GA's 0.78 to 0.17.
    > - Bears on: RQ-040, H-059.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): strengthened; the panel's resolution argument lacked its arithmetic; a
    learner exactly at a 0.6 bar reads below it on 32 percent of five-game panels and at a 0.5 bar on 50 percent (exact
    binomial, no sample), while the collapses caught are single runs at seed 0; grade supported (a design fact
    illustrated by one run).

### F-033 64x32 graduated fastest and won most for a warm REINFORCE start on the lessons
- Type: measurement. Grade: preliminary.
- Experiment 2 (`results/lessons_sizes_20260907_033126`); `docs/results/lessons_sizes/results.csv` (verified: 0.24, 0.293, 0.147),
  `docs/results/lessons_sizes/analysis/stats.md`.
- Numbers: 22, 18 and 11 of 75 six-copy games at 64x32, 16 nodes and 128x64 (Wilson 0.20 to 0.40, 0.16 to 0.35, 0.08 to
  0.24); the 22-against-11 Fisher p 0.048 compares two single policies and is 0.14 after Holm over the three size pairs;
  22 against 18 p 0.58; 22 and 18 are at the 0.25 line and 11 below it (P 0.022); criterion at 52, 301 and 102
  iterations, one observation each.
- Limitations: one seed; p = 0.048 among three uncorrected tests; the fine-tune size is confounded with the size of the
  imitation copy it starts from.
- Bears on: RQ-004, H-008.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-033 64x32 graduated fastest and won most for a warm REINFORCE start on the lessons
    > - Type: measurement. Grade: preliminary.
    > - Experiment 2 (`results/lessons_sizes_20260907_033126`); `docs/results/lessons_sizes/results.csv` (verified: 0.24, 0.293, 0.147),
    >   `docs/results/lessons_sizes/analysis/stats.md`.
    > - Numbers: 22 against 11 at 128x64 (p = 0.048); against 18 at 16 nodes (p = 0.58); criterion at 52, 301 and 102 iterations.
    > - Limitations: one seed; p = 0.048 among three uncorrected tests.
    > - Bears on: RQ-004, H-008.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; one run per size, the fine-tune size confounded
    with the imitation copy's size, and three uncorrected size pairs; Fisher 22 against 11 p 0.048 (Holm 0.14), 22
    against 18 p 0.58, 22 and 18 of 75 at the 0.25 line and 11 below it (P 0.022), n = 1 per size; grade preliminary;
    replication cost (section 4) 12 short cells with F-054 and F-055, hours unmeasured.

### F-034 Under the pre-0.10 rules 219 variants produced 100 criterion passes; under the 0.10 rules 118 learners produced four, so the earlier passes measured luck and six-copy crowding
- Type: measurement (the two counts) and inference (the attribution). Grade: split: supported for the 0.10 side (118
  learners, four passes, reproduced); preliminary for the pre-0.10 side (219/100 not reproducible, TD-049; the default
  cell counted seven times, so at least 12 of the 100 passes are one run's two passes repeated); the inference
  preliminary (the regimes differ in budget, bars, confirmation batch and learner composition, so the counts alone
  cannot apportion the drop).
- `docs/results/frontier/paper.md` 4.1 (line 139, verified); README.md line 183.
- Limitations: the 219 is paper 4 section 3.2 (`docs/results/growth_fixed/paper.md` line 84: 219 REINFORCE and PPO variants,
  119 ran to their cap without the criterion, so 100 met it); no script reproduces the count (TD-049); budgets also differ.
- Bears on: RQ-014, RQ-007, H-023, H-025.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-034 Under the pre-0.10 rules 219 variants produced 100 criterion passes; under the 0.10 rules 118 learners produced four, so the earlier passes measured luck and six-copy crowding
    > - Type: inference. Grade: supported.
    > - `docs/results/frontier/paper.md` 4.1 (line 139, verified); README.md line 183.
    > - Limitations: the 219 is paper 4 section 3.2 (`docs/results/growth_fixed/paper.md` line 84: 219 REINFORCE and PPO variants,
    >   119 ran to their cap without the criterion, so 100 met it); no script reproduces the count (TD-049); budgets also differ.
    > - Bears on: RQ-014, RQ-007, H-023, H-025.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened (split); the 219/100 count is untraceable (TD-049) and counts
    the default cell seven times (12 duplicate passes), and the two regimes differ in bars, batch, copies, budget and
    learner mix; 118 learners and 4 passes reproduced from the 0.10.3 cells CSVs, the experiment-4 cells CSVs hold 172
    RL rows with 71 passes, and no inferential test is appropriate across regimes; split into supported (the 0.10 side)
    and preliminary (the pre-0.10 count and the inference).

### F-035 Rotating validation seeds was credited without an ablation
- Type: proposal (a default justified by a count). Grade: unsupported.
- CHANGELOG.md lines 322-323 ("the baseline learner passed 53 windows on the six fixed seeds");
  `docs/results/baseline_lessons/README.md` (95, 84, 15 and 14 windows for its learners).
- Limitations: the 53 is untraceable; no rotate-on against rotate-off pair exists; the window-at-the-bar pattern
  persists under rotation in the legal_mask ledgers; the window counts are sequential-test tallies over a ladder and are
  not comparable across runs without a paired rotate-off arm at the same seeds (EXP6_DESIGN.md 1.2).
- Bears on: RQ-053, H-076.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-035 Rotating validation seeds was credited without an ablation
    > - Type: proposal (a default justified by a count). Grade: unsupported.
    > - CHANGELOG.md lines 322-323 ("the baseline learner passed 53 windows on the six fixed seeds");
    >   `docs/results/baseline_lessons/README.md` (95, 84, 15 and 14 windows for its learners).
    > - Limitations: the 53 is untraceable; no rotate-on against rotate-off pair exists; the window-at-the-bar pattern persists under
    >   rotation in the legal_mask ledgers.
    > - Bears on: RQ-053, H-076.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): insufficient data; no rotate-off arm exists; no reanalysis is possible
    (n = 0 paired arms); grade unsupported (unchanged).

### F-076 A cold PPO that never left the first hunting lesson could not be distinguished from the graduated cold PPO in the tournament
- Type: measurement. Grade: preliminary.
- Experiment 3 far-sighted block (`results/rewards_farsighted_20260907_055546`, tag exp3-rewards);
  `docs/results/rewards_farsighted/paper.md` 3.2 (table: rules 18, hunt passive 47, then 3,104 iterations there), 3.4
  (tournament table), 3.5 (pair tests), 4.1.
- Numbers: 10 of 75 (0.133, interval 0.074 to 0.228) against the graduated cold PPO of paper 2 at 12 of 75 (Fisher p
  0.82; difference -0.027, Newcombe -0.142 to +0.089, that is -10.7 to +6.7 wins; power 0.27 to detect a 7.5-win
  increase from 12 of 75, to 19.5, and 0.42 to detect a 7.5-win decrease, to 4.5, 4,000 draws each); both teams under
  the 0.25 line (P 0.010 and 0.043); 0.05 kills per copy, 237 ticks.
- Scope: seed 0, six copies, the 0.8 rules and point bars, the far-sighted reward (0.995, win 10).
- Limitations: one learner; the paper says its tournament games "were their first sight of the full field" and that the
  comparison says nothing about the reward; the tournament's inability to separate it from a graduate is the finding.
- Reading: a learner that never trained against more than one passive opponent was indistinguishable at 75 games from one that
  climbed the whole ladder, so what the ladder adds to tournament strength is not shown by experiments 2 and 3; this bears on
  the reading that a criterion pass is worth 6 to 12 of 75 (F-029).
- Bears on: RQ-047, RQ-020, RQ-014, RQ-007, H-067.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-076 A cold PPO that never left the first hunting lesson matched the graduated cold PPO in the tournament
    > - Type: measurement. Grade: preliminary.
    > - Experiment 3 far-sighted block (`results/rewards_farsighted_20260907_055546`, tag exp3-rewards);
    >   `docs/results/rewards_farsighted/paper.md` 3.2 (table: rules 18, hunt passive 47, then 3,104 iterations there), 3.4
    >   (tournament table), 3.5 (pair tests), 4.1.
    > - Numbers: 10 of 75 (0.133, interval 0.074 to 0.228) against the graduated cold PPO of paper 2 at 12 of 75 (p = 0.82); 0.05
    >   kills per copy, 237 ticks.
    > - Scope: seed 0, six copies, the 0.8 rules and point bars, the far-sighted reward (0.995, win 10).
    > - Limitations: one learner; the paper says its tournament games "were their first sight of the full field" and that the
    >   comparison says nothing about the reward; the tournament's inability to separate it from a graduate is the finding.
    > - Reading: a learner that never trained against more than one passive opponent was indistinguishable at 75 games from one that
    >   climbed the whole ladder, so what the ladder adds to tournament strength is not shown by experiments 2 and 3; this bears on
    >   the reading that a criterion pass is worth 6 to 12 of 75 (F-029).
    > - Bears on: RQ-047, RQ-020, RQ-014, RQ-007, H-067.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened (reconstruction); "matched" is absence of evidence at power
    0.27 to 0.42 by direction, and both teams are under the 0.25 line; Fisher 10 against 12 of 75 p 0.818, Newcombe
    difference -0.027 (-0.142 to +0.089; -10.7 to +6.7 wins), 10 of 75 against 0.25 P(<=) 0.010 and 12 of 75 0.043,
    power 0.27 to detect a 7.5-win increase from 12 of 75 (to 19.5) and 0.42 to detect a 7.5-win decrease (to 4.5),
    4,000 draws each (8.3 item 4), n = 1 per champion; grade preliminary; "matched" reworded as "could not be
    distinguished from".

## D. Reward shaping and credit assignment

### F-036 The dense approach term teaches survival, not fighting
- Type: measurement. Grade: preliminary.
- Experiment 3 (`results/rewards_shaped_20260907_213943`); `docs/results/rewards_shaped/README.md`,
  `docs/results/rewards_farsighted/paper.md` 3.3 to 3.6.
- Numbers: on the shaped block each learner's survival share on the hunting lesson rose during training by 18 to 41
  points; against the far-sighted block's end state the shaped end state is +22, -3, +17, +33 for cold REINFORCE, cold
  PPO, warm REINFORCE, warm PPO (three of four); need deaths down (cold REINFORCE 122 to 42 of 180); warm PPO 15 of 75
  against 2 (p = 0.001, two single policies), below the 0.25 line (P(>=) 0.87) and not above imitation (12, p 0.67),
  attacking in none of 40,680 decisions.
- Scope: discount 0.995, win 10, approach 0.5, six copies, 0.8.0 lessons, seed 0.
- Reinterpretation: the rerun on corrected lessons at seed 16 under 0.10 rules gave warm PPO 0 of 75 under the term
  (`docs/results/rewards2/README.md`, verified); the page declines to call it a replication failure because copy count
  and bars changed too. At seed 16 under the 0.10 rules warm PPO won 0 of 75 under the term; copies, bars and rules
  changed with the seed, so this is a non-repeat, not a controlled replication failure.
- Bears on: RQ-026, H-037.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-036 The dense approach term teaches survival, not fighting
    > - Type: measurement. Grade: preliminary.
    > - Experiment 3 (`results/rewards_shaped_20260907_213943`); `docs/results/rewards_shaped/README.md`,
    >   `docs/results/rewards_farsighted/paper.md` 3.3 to 3.6.
    > - Numbers: survival on the hunting lesson up 18 to 41 points for every learner; need deaths down (cold REINFORCE 122 to 42 of
    >   180); warm PPO 15 of 75 against 2 (p = 0.001) attacking in none of 40,680 decisions.
    > - Scope: discount 0.995, win 10, approach 0.5, six copies, 0.8.0 lessons, seed 0.
    > - Reinterpretation: the rerun on corrected lessons at seed 16 under 0.10 rules gave warm PPO 0 of 75 under the term
    >   (`docs/results/rewards2/README.md`, verified); the page declines to call it a replication failure because copy count and bars
    >   changed too.
    > - Bears on: RQ-026, H-037.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; "18 to 41 points for every learner" is the within-run rise,
    not the shaped-against-sparse difference, and cold PPO reached 0.78 without the term; shaped minus far-sighted
    end-of-lesson survival +22, -3, +17, +33 (rewards_farsighted paper 3.3), Fisher 15 against 2 p 0.0013, 15 of 75
    below the 0.25 line (P(>=) 0.87) and not above imitation (p 0.67), the seed-16 rerun under 0.10 rules 0 of 75, n = 1
    per block; grade preliminary.

### F-037 A longer horizon with a bigger win bonus (0.995, win 10) did not make a fighter, as far as one learner can show
- Type: measurement. Grade: unsupported (as a reward effect).
- Experiment 3; `docs/results/rewards_farsighted/paper.md` 3.4 to 3.6, 4.1; README claims row.
- Numbers: warm REINFORCE 12 of 75, 0.28 kills, attacking in 1 percent of 9,057 combat decisions, against 22 on the
  default reward (p = 0.08); 12 of 75 is below the 0.25 line (P 0.043) where the default-reward 22 is at it; the p 0.08
  compares two single policies trained on different curricula.
- Limitations: cold starts untestable; confounded with the changed curriculum.
- Bears on: RQ-025, H-036.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-037 A longer horizon with a bigger win bonus (0.995, win 10) did not make a fighter, as far as one learner can show
    > - Type: measurement. Grade: unsupported (as a reward effect).
    > - Experiment 3; `docs/results/rewards_farsighted/paper.md` 3.4 to 3.6, 4.1; README claims row.
    > - Numbers: warm REINFORCE 12 of 75, 0.28 kills, attacking in 1 percent of 9,057 combat decisions, against 22 on the default
    >   reward (p = 0.08).
    > - Limitations: cold starts untestable; confounded with the changed curriculum.
    > - Bears on: RQ-025, H-036.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): insufficient data; one run per arm, confounded with the lesson change;
    Fisher 12 against 22 p 0.078, 12 of 75 below the 0.25 line (P 0.043) where 22 is at it, n = 1 per arm; grade
    unsupported (unchanged).

### F-038 Cold PPO wants a horizon of a few hundred ticks: a hump in wins over the discount, by surviving longer, not by fighting
- Type: measurement. Grade: preliminary (two training seeds, same direction; the run-level p 0.004 to 0.01 for the
  long-against-short grouping is over 16 runs from two seeds), scoped: the horizon brings cold PPO up to six-voter
  parity, not above it; regraded together with F-016 on 2026-12-12 (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 1). Candidate for replication:
  TD-076 (cold PPO discount 0.98, 0.995 and 0.9975 at 64 games, four new seeds, 12 cells, about 24 h, shared with
  F-050).
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement. Grade: supported (two seeds, same direction; run-level p 0.004 to 0.01 for the long-against-short
    >   grouping), scoped: the horizon brings cold PPO up to six-voter parity, not above it; falls to preliminary with F-016
    >   only if the owner requires a run-level test at two seeds (analyses/STATS_AUDIT.md 8.2 item 1).
  - Reason (2026-12-12): two agreeing seeds are directional evidence, and a run-level inference across two runs a
    side cannot support a claim about the algorithm.
- Experiment 4 horizon; `docs/results/horizon/pooled.csv` (verified), `docs/results/horizon/README.md`.
- Numbers: per seed (0, 1) 8, 6 of 75 at 0.98; 22, 15 at 0.995; 18, 22 at 0.9975; 11, 12 at 0.999 (pooled 14, 37, 40, 23
  of 150); runs at 0.995 and 0.9975 (mean 19.25) against 0.95 to 0.98 (mean 7.5): Welch t 6.56, p 0.004, Mann-Whitney p
  0.0095 (the floor); wins depend on the discount (model F p 0.025) but the curvature that makes it a hump is not itself
  significant at 16 runs (p 0.11); fitted peak 0.9968; the pooled 40-against-14 p 0.0001 is game-level; the long-horizon
  rates sit at the 0.25 line, the default far below it; survival 267 to 324 ticks; kills under 0.08.
- Scope: cold PPO, lambda 0.95, six copies, 4,000-iteration cap, win bonus 5, seeds 0 and 1.
- Limitations: no correction over eight discounts; peak location unresolved at two seeds; eight discounts with the peak
  chosen post hoc and carried into every later sweep; 0.995 against 0.9975 unresolved at two seeds (paired +4, -7); seed
  0 at 0.99 won 20 against seed 1's 6 (phi 9.1 on 1 df: the two runs differ by more than binomial sampling allows).
- Reinterpretation: at four seeds under the endgame schedule 0.995 beats 0.9975 (F-050).
- Bears on: RQ-032, H-045, H-047.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-038 Cold PPO wants a horizon of a few hundred ticks: a hump in wins over the discount, by surviving longer, not by fighting
    > - Type: measurement. Grade: supported.
    > - Experiment 4 horizon; `docs/results/horizon/pooled.csv` (verified), `docs/results/horizon/README.md`.
    > - Numbers: 14 of 150 at 0.98 (0.093), 37 at 0.995 (0.247, interval 0.185 to 0.321), 40 at 0.9975 (0.267, 0.202 to 0.343), 23 at
    >   0.999 (0.153); 40 against 14, p = 0.0001; survival 267 to 324 ticks; kills under 0.08.
    > - Scope: cold PPO, lambda 0.95, six copies, 4,000-iteration cap, win bonus 5, seeds 0 and 1.
    > - Limitations: no correction over eight discounts; peak location unresolved at two seeds.
    > - Reinterpretation: at four seeds under the endgame schedule 0.995 beats 0.9975 (F-050).
    > - Bears on: RQ-032, H-045, H-047.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; the pooled 300-game Fisher is over 2 runs a side, and the
    peak among eight discounts was chosen post hoc and carried into every later sweep; per-seed cold PPO wins from
    cells.csv: long (0.995, 0.9975: 22, 15, 18, 22) against short (0.95 to 0.98: 9, 9, 7, 6, 8, 6) Welch t 6.56, p
    0.004, Mann-Whitney p 0.0095 (the floor); wins depend on the discount (model F(2, 13) 4.97, p 0.025) but the
    curvature that makes it a hump is not itself significant at 16 runs (square term p 0.11), fitted peak 0.9968 (8.3
    item 3); long-horizon rates at the 0.25 line, the default far below (P 1e-6); phi 9.1 at 0.99 on 1 df (the two runs
    differ by more than binomial sampling allows); n = 16 runs, two seeds; grade supported (two seeds, same direction),
    scoped to six-voter parity. Owner's alternative (8.2 item 1): require a run-level test at two seeds, in which case
    F-038 falls to preliminary together with F-016.

### F-039 Split 2026-12-12 into F-039a (lambda 0.99) and F-039b (lambda 0.98)
The owner's decision (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 2) splits this two-claim finding and grades each claim on its own under the
revised evidence-grading rules (preamble). The entry as it stood before the split is kept verbatim:
  - Original entry (as it stood 2026-12-11 to 2026-12-12; split 2026-12-12 by the owner's decision):
    > ### F-039 GAE lambda 0.99 breaks cold PPO at both long discounts; lambda 0.98 has no run-level effect
    > - Type: measurement. Grade: supported for lambda 0.99 (0, 2, 8, 1 below every paired 22, 15, 11, 12; Welch p 0.009,
    >   Mann-Whitney p 0.029 at the floor); unsupported for lambda 0.98 (stated without the evidence to bear it: paired
    >   differences -21, 0, +6, +6; Welch p 0.65; the pooled p 0.002 at 0.995 is one run's 1 of 75, phi 13.7 on 1 df;
    >   preliminary if the owner reads the four pairs as mixed rather than null).
    > - Experiment 4 lambda crossings (eight `results/horizon_g*_lam*_s*`); `docs/results/horizon/lambda_cells.csv`.
    > - Numbers: lambda 0.98 and 0.99 at 0.995 cut wins from 37 to 16 (p = 0.002) and 2 (p = 3e-10); at 0.999 lambda 0.99 cut 23 to 9
    >   (p = 0.014); no lambda-0.99 cell met the criterion; one reversed cell (0.999, lambda 0.98: 35 against 23, p = 0.11).
    > - Limitations: two seeds; one cell ran 37.3 hours under CPU contention.
    > - Bears on: RQ-032, H-046.
    >   - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    >     > ### F-039 PPO's hump depends on the short advantage horizon
    >     > - Type: measurement. Grade: supported.
    >     > - Experiment 4 lambda crossings (eight `results/horizon_g*_lam*_s*`); `docs/results/horizon/lambda_cells.csv`.
    >     > - Numbers: lambda 0.98 and 0.99 at 0.995 cut wins from 37 to 16 (p = 0.002) and 2 (p = 3e-10); at 0.999 lambda 0.99 cut 23 to 9
    >     >   (p = 0.014); no lambda-0.99 cell met the criterion; one reversed cell (0.999, lambda 0.98: 35 against 23, p = 0.11).
    >     > - Limitations: two seeds; one cell ran 37.3 hours under CPU contention.
    >     > - Bears on: RQ-032, H-046.
    >   - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded; the lambda-0.98 effect is one run (1 of 75 at seed 0; phi
    >     13.7 on 1 df; the 37.3-hour cell under CPU contention) while lambda 0.99 holds at the run level; lambda 0.99 (0, 2,
    >     8, 1) below every paired lambda-0.95 run (22, 15, 11, 12): Welch p 0.009, Mann-Whitney p 0.029 (the floor at 4
    >     against 4), sign-flip 0.125 (floor); lambda 0.98 paired differences -21, 0, +6, +6, Welch p 0.65; n = 4 pairs per
    >     lambda; grade supported for lambda 0.99, unsupported for lambda 0.98; retitled. Owner's alternative (8.3 item 8):
    >     preliminary for the lambda-0.98 half if the four pairs are read as mixed rather than null.

### F-039a GAE lambda 0.99 lowered cold PPO's wins at both long discounts, at two training seeds
- Type: measurement. Grade: preliminary (two training seeds; every lambda-0.99 run below its paired lambda-0.95
  run). Split from F-039 on 2026-12-12 (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 2). Candidate for replication: TD-076.
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement. Grade: supported for lambda 0.99 (0, 2, 8, 1 below every paired 22, 15, 11, 12; Welch p 0.009,
    >   Mann-Whitney p 0.029 at the floor); [...]
  - Why the grade was not kept (2026-12-12): the owner kept 'supported' for this half only if it met the revised
    standard, and it does not. The effect is large and consistent: the four paired differences (lambda 0.99 minus
    lambda 0.95, at discount 0.995 seeds 0 and 1, then 0.999 seeds 0 and 1) are -22, -13, -3, -11 wins of 75, mean
    -12.25, and the seed means are -12.5 (seed 0) and -12.0 (seed 1). But the four pairs come from two training
    seeds, and the two discounts at one seed count as one replication under the shared-seed rule, so this is the
    same two-seed structure that took F-016 and F-038 to preliminary. The paired t-interval over the four pairs is
    -24.7 to +0.2 (t on 3 df, p 0.052; computed 2026-12-12 from the counts above), so the precision does not exclude
    zero; the Welch p 0.009 treats the four runs a side as independent and the Mann-Whitney p 0.029 is at its floor.
    Direction: strong. Precision: insufficient. Replication: two seeds.
  - Consistency review (2026-12-12): the four-pair t-interval above treats the two discounts at one seed as
    independent, which rule 8 says they are not; it is a sensitivity figure, not a run-level interval. With the seed
    as the unit there are two seed means (-12.5, -12.0), too few for an interval (the exact sign-flip floor at two
    units is 0.5). Both readings leave the grade at preliminary.
- Experiment 4 lambda crossings (`results/horizon_g*_lam*_s*`); `docs/results/horizon/lambda_cells.csv`, with the
  lambda-0.95 cells from `docs/results/horizon/cells.csv`.
- Numbers: six-copy team wins of 75, lambda 0.99 against lambda 0.95 at the same discount and seed: 0 against 22
  (0.995, seed 0), 2 against 15 (0.995, seed 1), 8 against 11 (0.999, seed 0), 1 against 12 (0.999, seed 1); no
  lambda-0.99 cell met the criterion; the pooled game-level p-values (37 to 2 at 0.995, p 3e-10; 23 to 9 at 0.999,
  p 0.014) are game-level figures for one trained policy a cell.
- Scope: cold PPO, six copies, win bonus 5, the 0.8 rules, discounts 0.995 and 0.999, seeds 0 and 1.
- Limitations: two training seeds; one lambda value; no correction across the lambda crossings; one cell of the
  block ran 37.3 hours under CPU contention.
- Bears on: RQ-032, H-046.

### F-039b GAE lambda 0.98 at the long discounts: insufficient evidence for the original claim that it cuts wins
- Type: measurement. Grade: unsupported: the data are insufficient evidence for the original claim (that the hump
  depends on the short advantage horizon at lambda 0.98). This is not evidence of no effect, not evidence of
  equivalence and not evidence of harm: no equivalence test with a stated margin was run, and the four pairs point
  both ways. Split from F-039 on 2026-12-12 (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 2).
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement. Grade: [...] unsupported for lambda 0.98 (stated without the evidence to bear it: paired
    >   differences -21, 0, +6, +6; Welch p 0.65; the pooled p 0.002 at 0.995 is one run's 1 of 75, phi 13.7 on 1 df;
    >   preliminary if the owner reads the four pairs as mixed rather than null).
  - Reason (2026-12-12): the paired differences (lambda 0.98 minus lambda 0.95) are mixed, -21, 0, +6, +6 wins of
    75 (Welch p 0.65); the original claim rested on one run's 1 of 75 at seed 0 (phi 13.7 on 1 df), so the grade
    stays unsupported, worded as insufficient evidence rather than as a null.
- Experiment 4 lambda crossings; `docs/results/horizon/lambda_cells.csv`.
- Numbers: at 0.995 the pooled 37 against 16 of 150 (p 0.002) is carried by one run's 1 of 75; at 0.999 the pooled
  cell reversed (35 against 23, p 0.11); paired differences -21, 0, +6, +6; Welch p 0.65; n = 4 pairs from two seeds.
- Limitations: two seeds; the 1-of-75 cell is the one that ran 37.3 hours under CPU contention.
- Further investigation: registered as an opportunity in OPEN_QUESTIONS.md (the owner's grading decisions,
  2026-12-12), prioritised on information gain.
- Bears on: RQ-032, H-046.

### F-040 An endgame kill bonus with survival decaying by the alive fraction made a cold learner fight and win 29 of 75
- Type: measurement. Grade: contradicted.
- Experiment 4 (`results/schedule_decay2_kill2_s0_20260918_230731` and siblings); `docs/results/rewards_schedules/README.md`;
  `docs/results/frontier/README.md`.
- Numbers: cold PPO kills 0.04 to 0.12, 0.28, 0.36 at decays 0, 1, 2; late attack share 2.4 percent; 29 of 75 at decay 2 (p = 0.078
  alone; pooled 63 against 42 of 225, p = 0.026). At four seeds under 0.10 rules: 0, 4, 1, 0 of 75 at 0.9975 and 10, 5, 2, 4 at 0.995.
- Limitations: the direction (more kills) is consistent with experiment 5's champions fighting late; the win claim did not survive.
- Bears on: RQ-034, H-049.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; the pooled 63 against 42 pools three configurations of one
    seed (phi 4.2 on 2 df) and 29 of 75 is the maximum of 61 single-seed cells; run level 3 against 3 Welch p 0.27,
    Mann-Whitney 0.20; 29 of 75 against 0.25 p 0.006 uncorrected, Sidak over 61 cells 0.32; frontier population rates
    0.093, 0.133, 0.080, 0.027 (mean 0.083, t against 0.25 p 0.005, n = 4) against the original 0.387; grade
    contradicted (on the like-for-like population measure; cross-regime).

### F-041 Violence does not emerge from the win objective alone; a kill reward buys hunting at the cost of survival and no more wins
- Type: measurement. Grade: preliminary.
- Experiment 4 (six `results/kill_k*_s0`); `docs/results/rewards_kill/README.md`; `docs/results/frontier/README.md` (kill 2 at four seeds).
- Numbers: kill 0: 0.04 kills, never attacked in 30 replays; kill 2 and 3: 0.18 and 0.26 kills, survival 252 and 245
  against 311, wins 14 and 15 against 18; the pooled 29 against 28 of 150 (p = 1.0) is a one-run-per-arm null with about
  0.5 power for a 15-point effect and cannot support 'no more wins'; all six cells at or under the 0.25 line; warm
  REINFORCE collapsed at 0.25 and 3 (4 wins each); kill 2 at four seeds 4, 7, 1, 10 of 75; at seeds 16 to 21 the kill-2
  and kill-3 cold champions kill 0.37 and 0.27 a game against 0.19 for the other 36 frontier cold runs (Mann-Whitney p
  0.04, exploratory).
- Limitations: one seed in experiment 4; copy-on-copy kills included.
- Bears on: RQ-037, H-054, H-055.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-041 Violence does not emerge from the win objective alone; a kill reward buys hunting at the cost of survival and no more wins
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 (six `results/kill_k*_s0`); `docs/results/rewards_kill/README.md`; `docs/results/frontier/README.md` (kill 2 at four seeds).
    > - Numbers: kill 0: 0.04 kills, never attacked in 30 replays; kill 2 and 3: 0.18 and 0.26 kills, survival 252 and 245 against 311,
    >   wins 14 and 15 against 18 (pooled 29 against 28 of 150, p = 1.0); warm REINFORCE collapsed at 0.25 and 3 (4 wins each); kill 2 at
    >   four seeds 4, 7, 1, 10 of 75.
    > - Limitations: one seed in experiment 4; copy-on-copy kills included.
    > - Bears on: RQ-037, H-054, H-055.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; a one-run-per-arm null read as "no more wins";
    pooled 29 against 28 p 1.0 with power 0.51 for a 15-point effect and 0.13 for six wins, all six cells at or under
    the 0.25 line, frontier kill_k2 and kill_k3 cold kills 0.37 and 0.27 against 0.19 for the other 36 cold runs
    (Mann-Whitney 8 against 36 p 0.041, exploratory), n = 1 per arm in experiment 4; grade preliminary; replication cost
    unmeasured.

### F-042 Without the placement bonus the warm REINFORCE team fell below six-voter parity; cold PPO was unchanged
- Type: measurement. Grade: preliminary.
- Experiment 4 (`results/ablation_no_placement_s0_20260915_124332`, three `results/placement_p*_s0`);
  `docs/results/rewards_ablations/README.md`, `docs/results/rewards_placement/README.md`.
- Numbers: 5 of 75 without against 21 with (p = 0.001); 5 of 75 is below the 0.25 line at P 4e-5; cold PPO 22 against 18
  (p 0.58); draw share of copies 19, 20, 17, 13 percent at bonuses 0, 0.5, 1, 2 (180 copies in 30 games, copies
  dependent; 34 against 24 is p 0.20 even if independent), a direction in four single cells, not a finding.
- Limitations: one seed; experiment 5 found warm PPO without placement above chance at four seeds (28 of 300), a different learner.
- Bears on: RQ-034, RQ-039, H-050, H-057.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-042 The placement bonus keeps a warm REINFORCE start winning; cold PPO did not miss it but drew more
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 (`results/ablation_no_placement_s0_20260915_124332`, three `results/placement_p*_s0`);
    >   `docs/results/rewards_ablations/README.md`, `docs/results/rewards_placement/README.md`.
    > - Numbers: 5 of 75 without against 21 (p = 0.001); cold PPO 22 against 18, draws 19 against 13 percent of copies; draw rate 19,
    >   20, 17, 13 percent at bonuses 0, 0.5, 1, 2.
    > - Limitations: one seed; experiment 5 found warm PPO without placement above chance at four seeds (28 of 300), a different learner.
    > - Bears on: RQ-034, RQ-039, H-050, H-057.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; draw shares are over 180 dependent copies, and
    "drew more" and "did not miss it" are nulls without power; Fisher 5 against 21 p 0.0009, 5 of 75 against 0.25 P
    4e-5, cold 22 against 18 p 0.58, draws 34 against 24 of 180 p 0.20 even if independent, n = 1 per bonus; grade
    preliminary; retitled; replication cost unmeasured.

### F-043 The survival tick and the need-gain heuristic are what cold PPO learns from first
- Type: measurement. Grade: preliminary.
- Experiment 4 ablations; `docs/results/rewards_ablations/README.md`.
- Numbers: 7 and 8 of 75 against the baseline run's 18, without the tick and without need gain (Fisher p 0.027 and 0.051
  on single policies; 0.19 after Holm over the seven ablations; three quarters of copies dead of need without need
  gain); both below the 0.25 line where the baseline is at it.
- Limitations: seven ablations tested against one shared baseline run; the no-need-gain champion was forced through the
  ladder.
- Bears on: RQ-034, H-051.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-043 The survival tick and the need-gain heuristic are what cold PPO learns from first
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 ablations; `docs/results/rewards_ablations/README.md`.
    > - Numbers: 7 wins without the tick (p = 0.027); 8 without need gain (p = 0.051, three quarters of copies dead of need).
    > - Bears on: RQ-034, H-051.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; seven ablation tests against one shared baseline
    run, with 7 and 8 of 75 under the 0.25 line; Holm over the seven gives a smallest p of 0.19, Bonferroni over 21
    0.57, P(X <= 7) 0.0005 and P(X <= 8) 0.0016 against 0.25, n = 1 per ablation; grade preliminary; replication cost
    unmeasured.

### F-044 The injury penalty moved nothing between -0.5 and -3; the step from 0 to -0.5 is the one that matters
- Type: measurement. Grade: preliminary.
- Experiment 4 (four `results/damage_d*_s0`, `results/ablation_no_damage_s0_20260915_172401`); `docs/results/rewards_damage/README.md`.
- Numbers: cold PPO kills 0.04, 0.05, 0.04, 0.04; 0 to -0.5 took cold PPO from 0.14 to 0.04 and hurt warm REINFORCE's
  attack share from 10.8 to 1.4 to 2.5 percent. Both halves rest on one run per cell: the flat stretch is a null with no
  power and the 0-to-0.5 step is one cell against one cell; at four seeds the no-injury-penalty cold champions kill
  0.27, 0.44, 0.41, 0.13 against 0.19 (exploratory, same direction).
- Limitations: cold PPO made 2 to 14 hurt combat decisions in 30 games.
- Also recorded: removing the death penalty had the same effect as removing the damage penalty, cold PPO at 0.13 kills per
  copy against 0.04 with 20 wins against 18 and survival 260 against 311 ticks (`docs/results/rewards_ablations/README.md`
  table and bullets); the two penalties are what a cold learner reads as 'stay away'.
- Bears on: RQ-038, H-056.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-044 The injury penalty moved nothing between -0.5 and -3; the step from 0 to -0.5 is the one that matters
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 (four `results/damage_d*_s0`, `results/ablation_no_damage_s0_20260915_172401`); `docs/results/rewards_damage/README.md`.
    > - Numbers: cold PPO kills 0.04, 0.05, 0.04, 0.04; 0 to -0.5 took cold PPO from 0.14 to 0.04 and hurt warm REINFORCE's attack
    >   share from 10.8 to 1.4 to 2.5 percent.
    > - Limitations: cold PPO made 2 to 14 hurt combat decisions in 30 games.
    > - Also recorded: removing the death penalty had the same effect as removing the damage penalty, cold PPO at 0.13 kills per
    >   copy against 0.04 with 20 wins against 18 and survival 260 against 311 ticks (`docs/results/rewards_ablations/README.md`
    >   table and bullets); the two penalties are what a cold learner reads as 'stay away'.
    > - Bears on: RQ-038, H-056.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; a null over four single cells and a step from one
    cell to one cell rest on the same evidence quality; warm REINFORCE's ten pairwise Fisher p 0.022 to 1.0 (two under
    0.05, as chance expects), cold PPO kills 0.14 against 0.04 (about 25 against 7 of 180 copy-games, Poisson p 0.001 if
    independent), frontier no_damage cold kills 0.27, 0.44, 0.41, 0.13 against 0.19 (exploratory), n = 1 per cell; grade
    preliminary; replication cost unmeasured.

### F-045 Across four survival ticks at one seed the warm REINFORCE team won fewer games at the larger win bonus in every tick, and cold PPO showed no consistent direction; nowhere on the grid does evasion become aggression
- Type: measurement. Grade: preliminary.
- Experiment 4 (twelve `results/pareto_s*_w*_s0`); `docs/results/rewards_pareto/README.md`.
- Numbers: the pooled 300-game figures (cold PPO 52, 75, 71 of 300 at win 5, 10, 20; warm REINFORCE 79, 53, 32) are
  game-level and overdispersed (four configurations of one seed, phi 2.3 to 6.9 on 3 df), so their published p-values
  (0.028 and 0.068; 0.014 and 0.000001) are anti-conservative; by tick, descriptively (one seed, so no run-level test
  exists): warm REINFORCE win 20 against win 5 -19, -7, -15, -6, fewer at the larger bonus in every tick; cold PPO win
  10 against win 5 +15, +4, +8, -4, no consistent direction; cold pooled rates run from below the 0.25 line to it, warm
  from the line to below it; survival tick pooled 52, 46, 57, 43 of 225; best fighting cell 0.14 kills per copy.
- Limitations: twelve cells of one seed (four survival ticks by three win bonuses), pooled across cells; a tick is a
  configuration, not a replicate, so no between-run test exists and none is proposed; replication at training seeds is
  required before 'supported'.
- Bears on: RQ-035, H-052.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-045 A bigger win bonus helps cold PPO and hurts warm REINFORCE; nowhere on the grid does evasion become aggression
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 (twelve `results/pareto_s*_w*_s0`); `docs/results/rewards_pareto/README.md`.
    > - Numbers: cold PPO 52, 75 (p = 0.028), 71 (p = 0.068) of 300 at win 5, 10, 20; warm REINFORCE 79, 53 (p = 0.014), 32 (p = 0.000001);
    >   survival tick pooled 52, 46, 57, 43 of 225; best fighting cell 0.14 kills per copy.
    > - Limitations: pooled across cells of one seed.
    > - Bears on: RQ-035, H-052.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication (the critic's correction of "weakened",
    STATS_AUDIT.md 8.3 item 10); each pooled 300 is four survival-tick configurations of one seed, not replicates (phi
    2.3 to 6.9 on 3 df over configurations), so the published pooled p-values are anti-conservative, and a block
    analysis over ticks is descriptive, not inferential; by tick, descriptively, warm REINFORCE win 20 minus win 5 -19,
    -7, -15, -6 (fewer wins at the larger bonus in every tick) and cold PPO win 10 minus win 5 +15, +4, +8, -4 (no
    consistent direction), cold rates 0.173, 0.250, 0.237 from below 0.25 to it and warm 0.263, 0.177, 0.107 from it to
    below, n = 12 cells at one seed; grade preliminary unchanged; retitled; replication cost unmeasured.

### F-046 Health-potential shaping in place of the need-gain term is robustly bad for PPO under the 0.10 rules
- Type: measurement. Grade: confirmed for PPO (eight independently trained policies, each 0 of 75; 8e-12 under a per-run
  chance null; asymptotic Mann-Whitney with the tie correction against the other 80 frontier PPO runs p 1.5e-5, exact
  permutation p 4.7e-8 one-sided, 9.3e-8 two-sided, the eight potential runs being eight of the fourteen zeros among the
  88 frontier PPO runs; every run below its paired control).
- Experiment 5 frontier (`results/frontier_potential_s*`); `docs/results/frontier/README.md`; experiment 4 `docs/results/rewards_ablations/README.md`.
- Numbers: 0 of 600 solo games; survive and survive the rules forced at every seed; 29 hazard and 32 starvation deaths in 30 games
  at seed 16. In experiment 4 warm REINFORCE won 26 of 75 under it (p = 0.48 against 21) and cold PPO was forced on.
- Scope: PPO learners with need_gain 0.
- Limitations: the frontier cell also sets need_gain 0 (`experiments/run_experiment5.sh` block 3); the single warm
  REINFORCE run under the term won 26 of 75 against 21 (p 0.48), so the finding does not extend to warm REINFORCE; the
  no-need-gain ablation alone gave cold PPO 8 of 75, so the potential term and the missing need-gain term are not
  separated.
- Bears on: RQ-042, RQ-045, H-061.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-046 Health-potential shaping is robustly bad under the 0.10 rules
    > - Type: measurement. Grade: supported.
    > - Experiment 5 frontier (`results/frontier_potential_s*`); `docs/results/frontier/README.md`; experiment 4 `docs/results/rewards_ablations/README.md`.
    > - Numbers: 0 of 600 solo games; survive and survive the rules forced at every seed; 29 hazard and 32 starvation deaths in 30 games
    >   at seed 16. In experiment 4 warm REINFORCE won 26 of 75 under it (p = 0.48 against 21) and cold PPO was forced on.
    > - Limitations: the frontier cell also sets need_gain 0 (`experiments/run_experiment5.sh` block 3).
    > - Bears on: RQ-042, RQ-045, H-061.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): strengthened; the pooled 0 of 600 understates the run-level support,
    the title overgeneralises past PPO, and need_gain 0 is a confound; eight PPO runs each 0 of 75 (8.1e-12 under a
    per-run chance null), asymptotic Mann-Whitney with the tie correction against the other 80 frontier PPO runs p
    1.5e-5, exact permutation p 4.7e-8 one-sided and 9.3e-8 two-sided (8.3 item 1), 8 of 8 below the paired control, the
    experiment-4 warm REINFORCE run under the term 26 against 21 (p 0.48, opposite direction, one run), n = 8 runs;
    grade confirmed for PPO with need_gain 0; retitled and scoped.

### F-047 Three of 22 pairs beat chance by the pooled binomial after Bonferroni; at the run level none clears the correction (t p x 22 0.23, 0.82, 1.0 over four runs) and none beats the imitation control (paired p 0.06 to 0.19)
- Type: measurement. Grade: supported for the direction (all twelve champions above chance; run-level t p 0.010, 0.037, 0.067
  uncorrected) and for "none beats the control" (paired p 0.06 to 0.19); the "after Bonferroni" clause holds only at the game
  level. Regraded 2026-12-11 (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 5; RESEARCH_DECISIONS.md 2026-12-11 item 4).
- Experiment 5 frontier; `docs/results/frontier/pooled_tests.csv` rows 1-3 (verified).
- Numbers: warm PPO no placement 28 of 300 (p_chance 7e-5), warm PPO endgame bonus at 0.995 27 (1.7e-4), cold PPO no injury
  penalty 25 (9.1e-4); Bonferroni line 0.0023; p_vs_imitation 0.036, 0.051, 0.097; the control 14 of 300 in every setting.
  Run level (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 3): wins by seed 4, 8, 9, 7; 5, 8, 7, 7; 7, 9, 5, 4; against the control's 4, 2, 3, 5
  paired t p 0.10, 0.061, 0.19; the exact sign-flip floor with four pairs is 0.125.
- Scope: seeds 16, 19, 20, 21; 0.10.3 rules; solo tournament.
- Limitations: within-cell dispersion at or under binomial (phi 0.26 to 0.86, 3 df), so the pooled p is not refuted but rests on
  four champions; settings chosen on seed 0; within-setting spread as large as between.
- Bears on: RQ-045, RQ-013, RQ-034, H-064, H-065.
  - Original (the 2026-11 claims as registered 2026-12-07, replaced 2026-12-11; kept so nothing is silently removed):
    > ### F-047 Three of 22 setting-and-learner pairs beat chance after Bonferroni correction and none beats the imitation control
    > - Type: measurement. Grade: supported.
    > - Experiment 5 frontier; `docs/results/frontier/pooled_tests.csv` rows 1-3 (verified).
    > - Numbers: warm PPO no placement 28 of 300 (p_chance 7e-5), warm PPO endgame bonus at 0.995 27 (1.7e-4), cold PPO no injury
    >   penalty 25 (9.1e-4); Bonferroni line 0.0023; p_vs_imitation 0.036, 0.051, 0.097; the control 14 of 300 in every setting.
    > - Scope: seeds 16, 19, 20, 21; 0.10.3 rules; solo tournament.
    > - Limitations: games pooled across seeds as independent; settings chosen on seed 0; within-setting spread as large as between.
    > - Bears on: RQ-045, RQ-013, RQ-034, H-064, H-065.
    >   - Annotation (2026-12-08, exploratory run-level reanalysis, proposal pending the owner): at the run level the "after Bonferroni" clause does not hold (run-level t p times 22 = 0.23, 0.82 and 1.0; the permutation floor is 0.125), the direction stands (all twelve champions above chance; uncorrected p 0.010, 0.037, 0.067) and "none beats the imitation control" stands and is stronger (analyses/RETRO_RUN_LEVEL_TESTS.md, proposal).
  - Annotation (2026-12-08, exploratory run-level reanalysis; regrade applied 2026-12-11): at the run level the "after Bonferroni" clause does not hold (run-level t p times 22 = 0.23, 0.82 and 1.0; the permutation floor is 0.125), the direction stands (all twelve champions above chance; uncorrected p 0.010, 0.037, 0.067) and "none beats the imitation control" stands and is stronger (analyses/RETRO_RUN_LEVEL_TESTS.md). Applied above.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; already regraded 2026-12-11 (erratum;
    RETRO_RUN_LEVEL_TESTS.md section 3, confirmed independently by auditor C); Bonferroni was applied at the game level
    while the direction stands; run-level t against 3.125 two-sided p 0.037, 0.010, 0.067 (x 22 = 0.82, 0.23, 1.0),
    paired against the control p 0.102, 0.061, 0.195, phi 0.74, 0.26, 0.86 on 3 df, n = 4 per cell; grade supported for
    the direction and for "none beats the control".

### F-048 The fourth paper's standout does not replicate at four seeds
- Type: measurement. Grade: supported.
- Experiment 5 frontier (`frontier_decay2_kill2_g0.9975_s*`, `frontier_decay2_kill2_g0.995_s*`); `docs/results/frontier/README.md`.
- Numbers: 0, 4, 1, 0 of 75 at 0.9975; 10, 5, 2, 4 at 0.995; pooled cold at 0.9975 5 of 300.
- Limitations: budget (3,000 against 1,000) and rules changed with the seeds.
- Bears on: RQ-045, RQ-034, H-049, H-064.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; compares solo counts with the original six-copy count where
    the population column is the like-for-like measure; population 0.093, 0.133, 0.080, 0.027 (mean 0.083, every team
    under 0.25, t p 0.005) against 0.387, solo 0, 4, 1, 0 (pooled 5 of 300, P 0.013 below 1 in 24), paired 0.9975 minus
    0.995 -10, -1, -1, -4 (floor 0.125), n = 4; grade supported (a cross-regime non-replication, stated as such).

### F-049 At a fifth seed warm PPO without the placement bonus stays above chance by run-level tests and cold PPO without the injury penalty does not; neither clears a 22-way correction at the run level
- Type: measurement. Grade: supported for the direction of warm PPO without placement (5 of 5 above 3.125; t p 0.020,
  mean 6.6, 95 percent 4.0 to 9.2; against the control paired t p 0.056, Welch 0.022, Mann-Whitney 0.032 exact,
  sign-flip floor 0.0625); preliminary for cold PPO without the injury penalty (t p 0.20, phi 1.90 on 4 df).
- Experiment 5b (`results/frontier_no_placement_s22`, `results/frontier_no_damage_s22_20261109_062314`);
  `docs/results/frontier/cells_frontier_s22.csv`, `docs/results/frontier/paper.md` section 6 (verified).
- Numbers: warm PPO without placement 4, 8, 9, 7, 5 of 75, 33 of 375 (game-level p 6e-5, a pooled evaluation figure over
  five champions; run-level t p 0.020; the permutation floor 0.0625 x 22 exceeds 1); cold PPO without the injury penalty
  7, 9, 5, 4, 1, 26 of 375 (game-level p 0.009; quasi-binomial 0.052 two-sided, 0.026 one-sided, at phi 1.90 on 4 df;
  run-level t p 0.20).
- Limitations: pools tournament counts across the 0.10 and 0.11 rule sets (seed 22 ran under 0.11, seeds 16 to 21 under
  0.10); the imitation control at seed 22 is 3 of 75 (five-seed control 4, 2, 3, 5, 3), so a control comparison at five
  seeds does exist; the two settings were given a fifth seed because they were the Bonferroni survivors, and both
  regressed at seed 22 (5 and 1 against four-seed means 7.0 and 6.25).
- Bears on: RQ-045, RQ-034, RQ-038.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-049 One frontier survivor held at a fifth seed and one dropped out
    > - Type: measurement. Grade: supported.
    > - Experiment 5b (`results/frontier_no_placement_s22`, `results/frontier_no_damage_s22_20261109_062314`);
    >   `docs/results/frontier/cells_frontier_s22.csv`, `docs/results/frontier/paper.md` section 6 (verified).
    > - Numbers: warm PPO without placement 33 of 375 (p 6e-5, under the correction); cold PPO without the injury penalty 26 of 375 (p 0.009).
    > - Limitations: pools tournament counts across the 0.10 and 0.11 rule sets; no control comparison at five seeds.
    > - Bears on: RQ-045, RQ-034, RQ-038.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; a pool of 375 games from five champions, selection for the
    fifth seed (both settings regressed at seed 22: 5 and 1 against four-seed means 7.0 and 6.25), and the limitation
    "no control at five seeds" is wrong (the seed-22 control is 3 of 75); no_placement 4, 8, 9, 7, 5: t against 3.125 p
    0.020, mean 6.6 (4.0 to 9.2), sign-flip 0.0625 (floor), against the control 4, 2, 3, 5, 3 paired t 0.056, Welch
    0.022, Mann-Whitney 0.032 exact; no_damage 7, 9, 5, 4, 1: t p 0.20, phi 1.90 on 4 df (p 0.107), quasi-binomial 0.052
    two-sided (8.3 items 5 and 6); n = 5 runs per arm; grade supported for the direction of warm PPO without placement,
    preliminary for cold PPO without the injury penalty; neither clears a 22-way correction at the run level.

### F-050 For cold PPO the discount hump at 0.995 is a pooled-count result that does not hold at the run level; for warm PPO 0.995 beats both neighbours at the run level (exploratory)
- Type: measurement. Grade: preliminary (four seeds, one seed carries the gap; overdispersed arms).
- Experiment 5 frontier; `docs/results/frontier/README.md` pooled section.
- Numbers: cold 0.995 10, 5, 2, 4 against 0.9975 0, 4, 1, 0: pooled 21 against 5 of 300, Fisher p 0.002 (game level; phi
  2.4 and 2.9 on 3 df); run level paired t p 0.16, sign-flip 0.125 (floor), Welch 0.10, Mann-Whitney 0.114 exact (0.08
  asymptotic); against 0.98 (2, 3, 6, 2) Fisher 0.22, paired t 0.47; warm 0.995 (5, 8, 7, 7) against 0.9975 (3, 4, 4, 4)
  paired t p 0.005, against 0.98 (1, 3, 2, 2) p 0.0005 (exploratory, floor 0.125); 0.98 at chance for both learners.
- Limitations: three discounts, one reward schedule (endgame bonus).
- Bears on: RQ-032, RQ-045, H-047.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-050 For cold PPO the discount hump is at 0.995, not 0.9975
    > - Type: measurement. Grade: supported.
    > - Experiment 5 frontier; `docs/results/frontier/README.md` pooled section.
    > - Numbers: 21 against 5 of 300, Fisher p 0.002; 0.98 at chance for both learners.
    > - Limitations: three discounts, one reward schedule (endgame bonus).
    > - Bears on: RQ-032, RQ-045, H-047.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded, supported to preliminary; a pooled Fisher with both arms
    overdispersed (phi 2.37, 2.92 on 3 df), seed 16 carries the gap, and the discount with the most wins was chosen
    after seeing three; cold 0.995 (10, 5, 2, 4) against 0.9975 (0, 4, 1, 0): paired t p 0.16, sign-flip 0.125 (floor),
    Welch 0.099, Mann-Whitney 0.114 exact (0.080 asymptotic); against 0.98 (2, 3, 6, 2) Fisher 0.22, paired t 0.47; warm
    PPO 0.995 (5, 8, 7, 7) against 0.9975 (3, 4, 4, 4) paired t p 0.005 and against 0.98 (1, 3, 2, 2) p 0.0005
    (exploratory, floor 0.125); n = 4 per discount; retitled.

### F-051 Cold learners that graduate under the default reward are hiders; the imitation copy and warm REINFORCE fight like the teacher
- Type: measurement. Grade: preliminary for the generalisation across training runs (every six-copy cell shares seed 0;
  the imitation champion is one network measured repeatedly); the within-run contrast (0.03 and 0.06 against 0.64 kills
  per copy) is large and has no interval because per-game outcomes were not recorded.
- Experiments 2 to 4; `docs/results/lessons_methods/results.csv`, `docs/results/lessons_ppo/results.csv`,
  `docs/results/growth_fixed/README.md`, `gifs/index.md` in each folder.
- Numbers: cold REINFORCE 0.03 kills per copy (256 ticks), cold PPO 0.06 (293 ticks), imitation 0.64 (174), warm
  REINFORCE 0.64 (251); experiments 3 and 4 at seed 0 measured cold PPO at 0.03 to 0.06 kills per copy; experiment 5's
  44 solo cold PPO champions kill 0.01 to 0.53 a game (`docs/results/frontier/cells_frontier.csv`, 36 of 44 above 0.08),
  so the hider description is specific to the six-copy regime.
- Scope: default reward, six copies.
- Reinterpretation: under one learner per game the frontier's cold PPO champions attack when hurt (F-052).
- Bears on: RQ-016, H-026.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-051 Cold learners that graduate under the default reward are hiders; the imitation copy and warm REINFORCE fight like the teacher
    > - Type: measurement. Grade: confirmed.
    > - Experiments 2 to 4; `docs/results/lessons_methods/results.csv`, `docs/results/lessons_ppo/results.csv`,
    >   `docs/results/growth_fixed/README.md`, `gifs/index.md` in each folder.
    > - Numbers: cold REINFORCE 0.03 kills per copy (256 ticks), cold PPO 0.06 (293 ticks), imitation 0.64 (174), warm REINFORCE 0.64
    >   (251); experiments 3 to 5 measured cold PPO at 0.03 to 0.08 repeatedly.
    > - Scope: default reward, six copies.
    > - Reinterpretation: under one learner per game the frontier's cold PPO champions attack when hurt (F-052).
    > - Bears on: RQ-016, H-026.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded, confirmed to preliminary; every six-copy cell shares seed 0,
    the imitation champion is one network measured repeatedly, and "0.03 to 0.08 repeatedly" in experiments 3 to 5 is
    not borne out by cells_frontier.csv (44 cold PPO champions kill 0.01 to 0.53 a game, 36 of 44 above 0.08); kill
    rates reproduced (0.029 and 0.056 cold; 0.64 and 0.642 imitation and warm REINFORCE; kills per copy, six copies,
    seed 0), no interval possible without per-game data, n = 1 per cell; "supported" at most if differently configured
    seed-0 cells are read as replication.

### F-052 Seven of the eight sampled 0.10-rule cold PPO champions attack when hurt (86 to 100 percent of 32 to 67 hurt decisions) and kill 0.24 to 0.63 a game; the eighth made no combat decision, and a ninth cold champion with a behaviour vector (no_damage, seed 22, 0.11 rules, 1 of 75) is a hider
- Type: measurement. Grade: preliminary.
- Experiment 5; `docs/results/frontier/README.md` 'How the champions play'; `behaviour/behaviour.md` under 15 cells.
- Numbers: attack in 86 to 100 percent of hurt decisions in the eight sampled champions; the fourth paper's hider does
  not appear among them, but a hider does appear in the unsampled no_damage seed-22 cell (0 hurt decisions, 0.011
  kills).
- Limitations: post hoc selection of 8 of 44 frontier cells weighted toward winners (four 0.995 cells, the criterion
  passer, a 9-win and a 5-win champion), so the sample cannot show whether weaker cold champions are hiders; 32 to 67
  hurt decisions per champion, with Wilson intervals computed as if decisions were independent (they cluster within
  replayed games). `docs/results/frontier/README.md` 'How the champions play' gives 32 to 65 over the four 0.995
  endgame-bonus champions and `docs/results/frontier/paper.md` 3.9 gives 32 to 67 over all eight sampled champions; the
  ranges cover different sets, not a disagreement in the counts.
- Bears on: RQ-016, RQ-055.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-052 The cold PPO champions among voters under the 0.10 rules are one kind: attack when hurt, kill 0.24 to 0.63 a game
    > - Type: measurement. Grade: preliminary.
    > - Experiment 5; `docs/results/frontier/README.md` 'How the champions play'; `behaviour/behaviour.md` under 15 cells.
    > - Numbers: attack in 86 to 100 percent of hurt decisions; the fourth paper's hider does not appear.
    > - Limitations: post hoc selection of 8 of 44 frontier cells; 32 to 67 hurt decisions per champion. `docs/results/frontier/README.md`
    >   'How the champions play' gives 32 to 65 over the four 0.995 endgame-bonus champions and `docs/results/frontier/paper.md` 3.9
    >   gives 32 to 67 over all eight sampled champions; the ranges cover different sets, not a disagreement in the counts.
    > - Bears on: RQ-016, RQ-055.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; the eight sampled cells are weighted to winners, and the same
    page's cells hold a hider (no_damage s22: 0 hurt decisions, 0.011 kills); ten behaviour vectors: eight of the
    attack-when-hurt kind (shares 0.86 to 1.00 of 32 to 67 hurt decisions; Wilson 0.76 to 0.93 and 0.89 to 1.00,
    unclustered), potential s16 no combat decision, no_damage s22 a hider, n = 10 champions at 30 replayed games each;
    grade preliminary (unchanged); retitled; "the fourth paper's hider does not appear" qualified.

### F-053 Under the far-sighted reward on corrected lessons warm REINFORCE's six copies won 0.28 of population games, at the 0.25 chance line; the shaped-reward winner of experiment 3 did not repeat
- Type: measurement. Grade: preliminary.
- Experiment 5 rewards2; `docs/results/rewards2/README.md` Results table (verified).
- Numbers: warm REINFORCE far-sighted 7 of 75 solo (p 0.037 unadjusted among ten cells; Fisher p 0.53 against the
  control's 4), six copies 21 of 75 population games, 0.280 (interval 0.19 to 0.39), one-sided p 0.31 against the line
  the code plays (0.25; the published p 0.08 was against the documented 0.207); shaped warm REINFORCE criterion at
  2,022, 6 of 75; warm PPO shaped 0 of 75; cold learners never reached the field; imitation 4 of 75.
- Limitations: one seed; the comparison crosses the lesson fix, the copy count and the bars.
- Bears on: RQ-025, RQ-026, H-036, H-037.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-053 Under the far-sighted reward on corrected lessons warm REINFORCE's six copies won 0.28 of population games; the shaped-reward winner of experiment 3 did not repeat
    > - Type: measurement. Grade: preliminary.
    > - Experiment 5 rewards2; `docs/results/rewards2/README.md` Results table (verified).
    > - Numbers: warm REINFORCE far-sighted 7 of 75 solo, 0.280 population (p 0.08); shaped warm REINFORCE criterion at 2,022, 6 of 75;
    >   warm PPO shaped 0 of 75; cold learners never reached the field; imitation 4 of 75.
    > - Limitations: one seed; the comparison crosses the lesson fix, the copy count and the bars.
    > - Bears on: RQ-025, RQ-026, H-036, H-037.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; the published p 0.08 is against the documented 0.207 where
    the code plays 0.25, against which 21 of 75 is p 0.31; one-sided binomial 21 of 75: 0.081 at 0.207 (reproduces the
    page), 0.314 at 0.25, Wilson 0.19 to 0.39; solo 7 of 75 p 0.037 unadjusted among ten cells, Fisher against
    imitation's 4 p 0.53; n = 1 per cell; grade preliminary (unchanged); "0.28 of population games" is at the line, not
    above it.

## E. Neural architecture and complexity

### F-054 Imitation needs a network of at least 64x32 to copy the teacher
- Type: measurement. Grade: contradicted.
- Experiment 1 sizes and experiment 2 lessons_sizes; `docs/results/sizes/results.csv`, `docs/results/lessons_sizes/results.csv`.
- Numbers: at 80 epochs imitation_16 reached 0.72 accuracy and 0 of 75 (64x32: 0.84 and 12, p = 0.0003); given 842 epochs the
  16-node copy met the criterion and won 8 of 75 (against 12, p = 0.47).
- Limitations: the statement holds only at an 80-epoch budget; the README row 'Imitation needs width' is unqualified.
- Bears on: RQ-004, H-007.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; which fact carries "contradicted" is not said; Fisher 12
    against 0 p 0.0003 and 12 against 8 p 0.47 reproduced, 8 of 75 against 1 in 24 p 0.013, imitation_16 met the
    criterion at 842 epochs (validation win 1.0), and the 64x32 champion is the same network in both experiments, n = 1
    per cell; grade contradicted on the within-run criterion fact (the tournament half is same-direction,
    non-significant).

### F-055 On one seed the PPO fine-tuning champion's tournament wins fell with network size (18, 13, 10 of 75), not significantly, and the ordering reversed for warm REINFORCE on the lessons
- Type: measurement. Grade: preliminary.
- Experiment 1 sizes; `docs/results/sizes/analysis/stats.md`.
- Numbers: ppo_16 18, ppo_64x32 13, ppo_128x64 10 of 75 (18 against 13, p = 0.42); reversed in ordering under warm REINFORCE on
  the lessons (18, 22, 11).
- Limitations: not significant; the README row's 'best of any champion' (0.24) was superseded by 0.293; the ppo_16
  champion was warm-started from a 16-node imitation copy that won 0 of 75, so size and teacher quality are confounded.
- Bears on: RQ-004, H-008.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-055 PPO fine-tuning does best on the smallest network
    > - Type: measurement. Grade: preliminary.
    > - Experiment 1 sizes; `docs/results/sizes/analysis/stats.md`.
    > - Numbers: ppo_16 18, ppo_64x32 13, ppo_128x64 10 of 75 (18 against 13, p = 0.42); reversed in ordering under warm REINFORCE on
    >   the lessons (18, 22, 11).
    > - Limitations: not significant; the README row's 'best of any champion' (0.24) was superseded by 0.293.
    > - Bears on: RQ-004, H-008.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; three single policies, and ppo_16 was
    warm-started from a 0-of-75 imitation copy; 18 against 13 p 0.42, 18 against 10 p 0.14, 3x2 chi-square p 0.23,
    linear trend p 0.09, Wilson intervals overlap throughout, n = 1 per size; grade preliminary; retitled as a
    non-significant one-seed ordering; replication cost (section 4) 12 short cells with F-033 and F-054, hours
    unmeasured.

### F-056 Split 2026-12-12 into F-056a (the design fact) and F-056b (the Xavier-against-He comparison)
The owner's decision (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 3) grades the design fact and the empirical comparison separately. The
entry as it stood before the split is kept verbatim, including the wrong p 0.06, its correction to 0.037 and the
explanation:
  - Original entry (as it stood 2026-12-11 to 2026-12-12; split 2026-12-12 by the owner's decision):
    > ### F-056 All-zero initial weights never learn; Xavier uniform is the default over He uniform
    > - Type: measurement (zeros, deterministic) and preliminary comparison. Grade: supported.
    > - Experiment 1 initializers (`results/initializers_20260903_143756`); `docs/results/initializers/results.csv`, `analysis/stats.md`.
    > - Numbers: zeros accuracy 0.11, entropy 2.77 to 2.52, 0 of 75 for imitation and PPO; He uniform imitation 1 against Xavier's 12
    >   (p = 0.002), PPO He 4 against PPO Xavier 13 (Fisher p 0.037; the previously quoted p 0.06 is the He PPO champion against
    >   the Xavier imitation champion, 4 against 12; both read from `docs/results/initializers/results.csv`).
    > - Limitations: the Xavier-against-He half is one seed and confounded by He's early stop at epoch 28.
    > - Bears on: RQ-005, H-009, H-010.
    >   - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    >     > ### F-056 All-zero initial weights never learn; Xavier uniform is the default over He uniform
    >     > - Type: measurement (zeros, deterministic) and preliminary comparison. Grade: supported.
    >     > - Experiment 1 initializers (`results/initializers_20260903_143756`); `docs/results/initializers/results.csv`, `analysis/stats.md`.
    >     > - Numbers: zeros accuracy 0.11, entropy 2.77 to 2.52, 0 of 75 for imitation and PPO; He uniform imitation 1 against Xavier's 12
    >     >   (p = 0.002), PPO 4 against 13 (p = 0.06).
    >     > - Limitations: the Xavier-against-He half is one seed and confounded by He's early stop at epoch 28.
    >     > - Bears on: RQ-005, H-009, H-010.
    >   - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (numbers corrected; the critic's correction of "weakened",
    >     STATS_AUDIT.md 8.3 item 10); the quoted "PPO 4 against 13 (p 0.06)" is the He PPO champion against the Xavier
    >     imitation champion (4 against 12), and the right Fisher p for PPO He against PPO Xavier is 0.037, smaller than the
    >     one quoted, so the correction does not weaken the finding; PPO He 4 against PPO Xavier 13 p 0.037, imitation He 1
    >     against Xavier 12 p 0.0023, the zeros deterministic (0 of 75 both, entropy 2.77 to 2.52), n = 1 per comparison;
    >     grade supported for "all-zero weights never learn" (design fact), preliminary for "Xavier over He" (one seed).
    >     Owner's alternative (8.2 item 4): requires replication, if every one-seed comparison is to carry that word. The
    >     Numbers correction (p 0.037 in the field, original kept) was applied 2026-12-11 by the independent verifier; section
    >     6's Grade text (supported for the design fact, preliminary for Xavier over He) waits on that choice.

### F-056a All-zero initial weights never learn
- Type: measurement (deterministic; a design fact). Grade: supported, graded separately from the comparison
  (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 3). With every weight zero, every hidden unit computes the same value and receives the same
  gradient, so the units can never become different; the measurement agrees.
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement (zeros, deterministic) and preliminary comparison. Grade: supported.
- Experiment 1 initializers (`results/initializers_20260903_143756`); `docs/results/initializers/results.csv`.
- Numbers: zeros accuracy 0.11, entropy 2.77 to 2.52, 0 of 75 for imitation and PPO.
- Bears on: RQ-005, H-009.

### F-056b Xavier uniform against He uniform at one seed: requires replication
- Type: measurement (comparison). Grade: requires replication (one trained policy per arm; ranks with preliminary)
  (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 3). It joins a controlled multi-seed study of architecture and initialisation when those become
  priorities (v0.17.x, RESEARCH_ROADMAP.md); listed in TD-076.
  - Original grade (as registered; changed 2026-12-12 by the owner's decision):
    > - Type: measurement (zeros, deterministic) and preliminary comparison. Grade: supported.
- Experiment 1 initializers; `docs/results/initializers/results.csv`, `analysis/stats.md`.
- Numbers: imitation He 1 against Xavier 12 of 75 (Fisher p 0.002); PPO He 4 against PPO Xavier 13 of 75 (Fisher
  p 0.037). Both p-values are game-level evidence about two trained policies, not evidence across training runs.
  History of the PPO figure: the entry first quoted "PPO 4 against 13 (p = 0.06)"; p 0.06 is the Fisher test of the
  He PPO champion (4) against the Xavier imitation champion (12), not against the Xavier PPO champion (13); the
  right test, 4 against 13, gives p 0.037 (corrected 2026-12-11 by the independent verifier; both read from
  `docs/results/initializers/results.csv`).
- Limitations: one seed per arm; confounded by He's early stop at epoch 28.
- Bears on: RQ-005, H-010.

### F-057 Net2Wider growth preserves the policy
- Type: measurement. Grade: supported.
- Experiment 4 (`results/growth_grow_20260910_051600`, `topology/growth_events.md`, `retention/retention.md`); `docs/results/growth_grow/README.md`.
- Numbers: 24 widenings (14 REINFORCE, 10 PPO) with policy KL between 7.5e-08 and 8.5e-07 on 512 recent states; survive replays
  rose across widenings (0.15 to 0.71, 0.20 to 0.79).
- Limitations: a mechanical property measured 24 times; "no lesson lost" rests on one seed of five-game replays; deepening never exercised.
- Bears on: RQ-030, H-042.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; 24 within-run KL checks of a property that holds by
    construction; KL 7.5e-08 to 8.5e-07 over 24 widenings (14 REINFORCE, 10 PPO) reproduced from growth_events.md, the
    retention trend one run per method on five-game panels in steps of 0.2 with no counterfactual; grade supported
    (design fact), the retention half preliminary.

### F-058 Growing from 16 units did not beat starting at (64, 32)
- Type: measurement. Grade: preliminary.
- Experiment 4 growth_grow against growth_fixed; `docs/results/growth_grow/README.md`.
- Numbers: grown PPO 12 of 75 against fixed 8 (p = 0.47); grown REINFORCE 7 against fixed 17 (p = 0.043, Holm over the
  two comparisons 0.087); the REINFORCE pair also differs in training length (4,385 against 2,680 iterations).
- Limitations: one seed each side; the page says a second seed could reverse either.
- Bears on: RQ-030, H-043.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-058 Growing from 16 units did not beat starting at (64, 32)
    > - Type: measurement. Grade: preliminary.
    > - Experiment 4 growth_grow against growth_fixed; `docs/results/growth_grow/README.md`.
    > - Numbers: grown PPO 12 of 75 against fixed 8 (p = 0.47); grown REINFORCE 7 against 17 (p = 0.043).
    > - Limitations: one seed each side; the page says a second seed could reverse either.
    > - Bears on: RQ-030, H-043.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; two uncorrected tests, and grown REINFORCE
    trained 4,385 iterations against 2,680; Fisher 12 against 8 p 0.47, 7 against 17 p 0.043 (Holm 0.087), Wilson
    intervals overlap, n = 1 per side; grade preliminary; replication cost unmeasured.

### F-059 The legality mask took cold PPO up the whole ladder on one seed
- Type: measurement. Grade: preliminary, not replicated at four seeds.
- Experiment 5 (`results/legal_on_*`, `legal_off_*`); `docs/results/legal_mask/README.md`; README claims row.
- Numbers: 11 against 2 of 75 (p 0.017); mask-on reached generalise and failed three runner batches 5, 7, 6 of 60.
- Limitations: the four-seed repeat (F-060) kept the direction (26 against 16 of 300) without significance (p 0.149), which by
  this file's rubric is absence of evidence, not a reversal (audit 3 graded it contradicted and itself noted that "qualified"
  has a case; the critic's review settled it); the ladder claim was not reproduced at seed 16 under 0.11 either.
- Bears on: RQ-043, H-062.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; one run per arm at seed 16; Fisher 11 against 2 p 0.017 (one
    trained policy against another on the same 75 seeds), 11 of 75 against 1 in 24 one-sided p 0.00027 for that
    champion, n = 1 per arm; grade preliminary; cross-reference RETRO_RUN_LEVEL_TESTS.md section 4.

### F-060 The legality mask's one-seed gap was not confirmed at four seeds (same direction, not significant)
- Type: measurement. Grade: supported (unchanged; Numbers regraded 2026-12-11, `analyses/RETRO_RUN_LEVEL_TESTS.md` section 5;
  RESEARCH_DECISIONS.md 2026-12-11 item 4).
- Experiment 5b (eight `results/legal_on_s*`, `legal_off_s*`); `docs/results/legal_mask/cells_legal_mask_seeds.csv` (verified).
- Numbers: on 10, 12, 2, 2; off 0, 5, 9, 2; 26 against 16 of 300, Fisher p 0.149; mask-on 26 of 300 is p 0.29 by t over four runs
  and 0.035 to 0.13 with the observed dispersion (phi 4.7, p 0.003); mask-off p 0.19 pooled (run-level t p 0.69); on against
  off paired t p 0.56, exact sign-flip p 0.75 (diffs +10, +7, -7, 0).
- Limitations: non-significance on 300 games per arm is not evidence of no effect; ledgers show more windows at the bar with the
  mask (124 to 160 against 54 to 97) and no more batches; the legality blocks are the one place in experiments 5 and 5b with
  real between-run overdispersion (phi 4.66 and 4.05), so their pooled p-values are the ones most inflated.
- Bears on: RQ-043, H-062.
  - Original (the 2026-11 claims as registered 2026-12-07, replaced 2026-12-11; kept so nothing is silently removed):
    > ### F-060 The legality mask's one-seed gap was not confirmed at four seeds (same direction, not significant)
    > - Type: measurement. Grade: supported.
    > - Experiment 5b (eight `results/legal_on_s*`, `legal_off_s*`); `docs/results/legal_mask/cells_legal_mask_seeds.csv` (verified).
    > - Numbers: on 10, 12, 2, 2; off 0, 5, 9, 2; 26 against 16 of 300, Fisher p 0.149; mask-on p 0.0004 against chance, mask-off p 0.19.
    > - Limitations: non-significance on 300 games per arm is not evidence of no effect; ledgers show more windows at the bar with the
    >   mask (124 to 160 against 54 to 97) and no more batches.
    > - Bears on: RQ-043, H-062.
    >   - Annotation (2026-12-08, exploratory run-level reanalysis, proposal pending the owner): the legality blocks are the one place with real between-run overdispersion (phi 4.66 and 4.05); on against off at the run level: paired t p 0.56, sign-flip 0.75; the clause "mask-on p 0.0004 against chance" becomes p 0.035 to 0.13 once the overdispersion is allowed for (analyses/RETRO_RUN_LEVEL_TESTS.md, proposal). The finding's wording "not confirmed" stands.
  - Annotation (2026-12-08, exploratory run-level reanalysis; regrade applied 2026-12-11): the legality blocks are the one place with real between-run overdispersion (phi 4.66 and 4.05); on against off at the run level: paired t p 0.56, sign-flip 0.75; the clause "mask-on p 0.0004 against chance" becomes p 0.035 to 0.13 once the overdispersion is allowed for (analyses/RETRO_RUN_LEVEL_TESTS.md). The finding's wording "not confirmed" stands. Applied above.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): weakened; already regraded 2026-12-11 (erratum;
    RETRO_RUN_LEVEL_TESTS.md section 4, not re-audited); "mask-on p 0.0004 against chance" sits at phi 4.66 on 3 df
    (mask-off 4.05 on 3 df); paired t p 0.56, sign-flip 0.75 (differences +10, +7, -7, 0), mask-on against chance
    corrected p 0.035 to 0.29, n = 4 per arm; grade supported for "not confirmed".

### F-061 Evolution as configured cannot learn the combat lessons, and NEAT's growth rules do not change that; speciation collapsed to one species in every NEAT run
- Type: measurement. Grade: preliminary (four runs, one training seed).
- Experiment 4 (`results/growth_neat_plain_20260928_050759`, `growth_neat_interface_20260923_211155`, `growth_neat_cascade_20260924_130459`,
  `growth_evolution_plain_20260921_201156`); `docs/results/growth_neat/README.md`, `docs/results/growth_evolution/README.md`.
- Numbers: one earned promotion in 24,450 NEAT generations; population survival peaked at 0.17, 0.17, 0.20 against 0.6; 0 of 75
  everywhere; compatibility threshold at its floor 0.5 above every genome distance.
- Limitations: the three NEAT runs share a defect fixed in 0.10.0 (CHANGELOG.md lines 569-574) and were not rerun; the paper says
  the question is not testable from these runs.
- Bears on: RQ-024, RQ-009, H-034.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; two claims of different kinds are fused (speciation collapse
    is a configuration fact; the learning failure is under a known defect); nothing testable at n = 1 per configuration,
    Wilson 0 to 0.049 for each 0 of 75, and the survival peaks (0.17, 0.17, 0.20) are maxima over thousands of
    generations, not rates; grade preliminary (learning failure), supported if the speciation collapse is split out as a
    design fact.

## F. Multi-agent learning and populations

### F-062 No champion of experiments 1 and 2 is shown to be stronger per copy than an equal voting tribute
- Type: inference from intervals. Grade: supported.
- `docs/results/full_methods/paper.md` 4.2; `docs/results/full_methods/analysis/tournament_ci.csv`, `docs/results/lessons_methods/analysis/tournament_ci.csv`.
- Numbers: six copies among 24 equal tributes would win 0.25; experiment 1's best 0.24 (ppo_16) and the main run's 0.173
  (Wilson 0.104 to 0.274); experiment 2's best 0.293 (0.202 to 0.404).
- Limitations: a reading against a theoretical line, not a reported test.
- Bears on: RQ-013, H-022.
  - Erratum (applied 2026-12-11): the population tournament's chance line is 6/24 = 0.25, confirmed in
    `hunger_games/research/comparison.py` (`_play_tournament`, `learner_ids(config.num_players, learners)`,
    `num_players` 24 in every run's `config.json`). This entry's 0.25 was already the right line; the published
    pages that said 0.207 are corrected (`designs/ERRATUM_POPULATION_CHANCE.md`, `docs/results/ERRATUM_2026-12.md`).
    Grade unchanged. The annotation of 2026-12-07 that this replaces read: "the population tournament's chance line is 0.25
    (six copies seated in the 24-tribute field, 18 voters) by `_play_tournament`/`learner_ids`, not the 0.207 documented
    ('six among 29'); an erratum is pending the owner's decision. See TD-071 and designs/EXP7_DESIGN.md section 2.1."
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; already reads against the 0.25 line, and 75 games detect
    only a team rate of 0.35 or more; one-sided binomial against 0.25: 22 of 75 p 0.23, 18 of 75 p 0.62, 13 of 75 p
    0.96, n = 1 champion each; the per-copy reading treats six copies of one network as exchangeable with voters; grade
    supported.

### F-063 Six copies of no solo champion beat the voting brain; the batch64 teams are the first at the line
- Type: measurement. Grade: supported (188 champion rows of experiments 5 and 5b; four seeds for the batch64 statement).
  Rewritten 2026-12-11 (`designs/ERRATUM_POPULATION_CHANCE.md` 5.2; `analyses/RETRO_RUN_LEVEL_TESTS.md` section 5; RESEARCH_DECISIONS.md
  2026-12-11 item 4).
- Experiment 5 and 5b; `docs/results/frontier/paper.md` 3.10; `docs/results/frontier/cells_frontier.csv`,
  `docs/results/batch64/cells_batch64.csv` (pop_win 0.28, 0.20, 0.24, 0.28); `designs/ERRATUM_POPULATION_CHANCE.md`
  section 4; `docs/results/ERRATUM_2026-12.md`.
- Numbers: the chance line for six copies among 18 voters in the 24-tribute field is 6/24 = 0.25. 185 of 188
  champion rows are under it; the three at 0.28 (21 of 75: batch64 seeds 16 and 21, warm REINFORCE under the
  far-sighted reward) each have p 0.31. Every frontier setting pooled over four seeds is under the line (the
  highest, warm PPO without the injury penalty, 56 of 300, p 0.006; the imitation control 54 of 300, 0.18, p 0.002).
  The batch64 teams pooled are 75 of 300, 0.25 (interval 0.202 to 0.303): exactly the line, neither above nor below.
  Three statements are kept apart: no team is statistically above the line; three of 188 are observed above it; the
  aggregate of the four independently trained batch64 policies sits exactly on it. Run level (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 2):
  the four batch64 teams against 0.25 give t p 1.0 (mean exactly 18.75 of 75); against the imitation teams of the same
  seeds (10, 16, 13, 15) paired t p 0.12, Welch p 0.036; the teams are 12.4 of 75 above the frontier's 44 cold teams
  (Welch p 0.001, Mann-Whitney p 0.001; exploratory, the comparison crosses the 0.10/0.11 rule change, TD-039).
- Limitations: the population rate is a team capture rate (F-065); six copies share one network and one field, so
  the 75 games of a cell are not 75 independent trials of one copy; the crowding explanation is speculation
  (THEORY_NOTES.md 1.13).
- History: first published against a 0.207 line ("six copies among 29"), which was the six-copy lesson's line
  (23 opponents plus 6 copies) carried onto the tournament by hand; corrected 2026-12-11. Under 0.207 the batch64 teams
  read as "the first at or above the line, p 0.04" and two experiment-5 teams as exceptions; neither reading
  survives the correct line.
- Bears on: RQ-059, RQ-015, H-082.
  - Original (the 2026-11 claims as registered 2026-12-07, replaced 2026-12-11; kept so nothing is silently removed):
    > ### F-063 Six copies of no solo champion beat the voting brain, with the batch64 teams at the line
    > - Type: measurement. Grade: preliminary (for the batch64 exception).
    > - Experiment 5 and 5b; `docs/results/frontier/paper.md` 3.10; `docs/results/batch64/cells_batch64.csv` (pop_win 0.28, 0.20, 0.24, 0.28).
    > - Numbers: every experiment-5 team under the 6-in-29 line (0.207) except warm REINFORCE far-sighted 0.28 (p 0.08) and cold PPO
    >   32 games 0.213; batch64 teams 75 of 300, 0.25, p 0.04 uncorrected.
    > - Limitations: one uncorrected p; the crowding explanation is speculation.
    > - Bears on: RQ-059, RQ-015, H-082.
  - Annotation (2026-12-07, exploratory; erratum applied 2026-12-11): the chance line the code plays is 0.25, not the documented
    0.207, so the batch64 teams' 0.25 is exactly chance rather than "at or above the line". See TD-071 and
    designs/EXP7_DESIGN.md section 2.1. Applied above.
  - Annotation (2026-12-08, exploratory run-level reanalysis; regrade applied 2026-12-11): the chance line the code plays is 0.25, not 0.207 (designs/ERRATUM_POPULATION_CHANCE.md, TD-071): the batch64 teams sit exactly at the line (75 of 300), the published p 0.04 goes, and at the run level the teams against the imitation teams give paired t p 0.12 and Welch p 0.036; the 64-game teams are 12.4 of 75 above the frontier's 44 cold teams (Welch p 0.001, exploratory). Grade set to supported by the erratum's rewrite, applied above.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded; already regraded 2026-12-11 (erratum;
    ERRATUM_POPULATION_CHANCE.md sections 4 and 5.2, RETRO_RUN_LEVEL_TESTS.md section 2, not re-audited); the 0.207
    line, with the batch64 teams exactly at 0.25; 75 of 300, interval 0.202 to 0.303, t against 0.25 p 1.0, 185 of 188
    champion rows under 0.25, the teams 12.4 of 75 above the 44 frontier cold teams (Welch p 0.001, exploratory, crosses
    the rule change), n = 4 batch64 teams; grade supported for "185 of 188 rows under the line".

### F-064 On one seed cold PPO met the criterion against a coward field and never met a hunting bar against a brawler field
- Type: measurement. Grade: preliminary.
- Experiment 5 (`results/archetype_brawler_*`, `results/archetype_coward_20261028_193555`); `docs/results/archetypes/README.md`.
- Numbers: vs cowards criterion at 2,762, 12 of 75 (Wilson 0.09 to 0.26; no control policy was tournamented among
  cowards, so no chance line is established for that field), 0.35 kills; vs brawlers hunt value 0.00 against bar 0.47, 0
  of 75, 155 ticks.
- Limitations: one seed; tournaments against the archetype field only; the two tournaments are against different fields
  and do not compare; at seed 16 the frontier's cold learners spanned 0 to 10 of 75, so the field effect cannot be
  separated from seed noise without replication and a common control (7D).
- Bears on: RQ-049, H-070.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-064 A field of cowards let cold PPO meet the criterion; a field of brawlers never let it hunt
    > - Type: measurement. Grade: preliminary.
    > - Experiment 5 (`results/archetype_brawler_*`, `results/archetype_coward_20261028_193555`); `docs/results/archetypes/README.md`.
    > - Numbers: vs cowards criterion at 2,762, 12 of 75, 0.35 kills; vs brawlers hunt value 0.00 against bar 0.47, 0 of 75, 155 ticks.
    > - Limitations: one seed; tournaments against the archetype field only.
    > - Bears on: RQ-049, H-070.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): requires replication; two tournaments against different fields, and no
    control policy among the archetypes, so the 1-in-24 line has no anchor there; 12 of 75 among cowards (Wilson 0.09 to
    0.26), 0 of 75 among brawlers, the frontier's cold learners at seed 16 spanning 0 to 10, no valid between-field or
    between-run test, n = 1 per field; grade preliminary; retitled without the causal "let"; replication cost (section
    4) no new cells, within 7D's 4 h.

### F-065 A six-copy win rate is a population capture rate and six-copy kills include copies killing copies
- Type: explanation. Grade: supported (a design fact).
- `docs/results/growth_fixed/paper.md` 4.5; `docs/results/growth_fixed/README.md` Gotchas; CHANGELOG.md 0.10.0 lines 531-545, 583-585.
- Reinterpretation: every tournament number of experiments 1 to 4 is a six-copy figure; no experiment-4 table was recomputed with
  opponent-only kills.
- Bears on: RQ-015, H-025.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; the entry does not state the line a six-copy capture rate
    should be read against; against 0.25 the seed-0 imitation champion's 12 of 75 is one-sided p 0.043 at or below and
    the far-sighted cold PPO's 10 of 75 p 0.010, the lesson line 6/29 confirmed from common.py line 394 (a design fact,
    no sample); grade supported; section 6 proposes extending the Reinterpretation with the 0.25 reading.

### F-083 On eight fresh seeds, 128 games per update used about 33 percent more learner interactions to the win criterion than 64 (restricted geometric mean); harm established but not shown beyond 25 percent; no competence, update or time effect was established
- Type: intervention effect (experiment 6F stage 1, confirmatory: eight registered comparisons, Holm over eight).
  Split (rule 11) into F-083a (interactions to the criterion), F-083b (the other main effects) and F-083c (the
  batch-by-schedule interaction); descriptive and exploratory results follow and carry no grade. Registered verdicts are
  recorded here exactly as analyses/EXP6F_RESULTS.md gives them; nothing is re-graded.
- **F-083a** Grade: **supported** (one pre-registered experiment, adequate design: eight fresh seeds S4, a blocked
  2 x 2 with randomised order, one code version 0.12.3, run-level interval; "confirmed" would need replication).
  Under 64-game against 128-game cold PPO on the lesson curriculum, with the curriculum's rules counted in iterations,
  averaged over the constant and the lesson learning-rate schedule, the 128-game runs used about 32.7 percent more
  learner interactions to the win criterion on the restricted geometric mean (ratio 1.327, unadjusted 95 percent
  interval 1.157 to 1.523; raw p 0.00033, Holm p 0.0027; category 3, harm; 32 runs, 8 seeds). Harm is established on
  the registered blocked model; the exact check sits near the Holm line (permutation p 0.00586 x 8 = 0.047). A harm
  beyond the 25 percent threshold is not established: the interval's lower end, 1.157, is below 1.25. For this outcome
  the horizon caps 14 of the 16 constant-side runs, so the ratio is a restricted comparison, not a ratio of times or
  means. It is a total effect under the current curriculum rules, not an isolated batch-size effect (RQ-082). The 1.327
  averages over an interaction and is compressed toward 1 on the constant side by the cap, so it is not a ratio of real
  interaction needs. Unadjusted secondary simple effects: S128/S64 1.640 (1.240 to 2.169), C128/C64 1.074 (0.946 to
  1.221).
- **F-083b** Grade: **unsupported** for each claim as stated (never evidence of no effect). Solo wins +2.625 of 75 for
  128 over 64 (interval +0.61 to +4.64, Holm p 0.080, category 4a): inconclusive after Holm; a gain of 5 wins or more
  is excluded at the unadjusted level and a smaller gain is not established. Iterations to the criterion (O2): 156
  fewer (-114 to +426, Holm p 0.73, 4a), not established. Hours to the criterion (O4), sleep-corrected (primary):
  restricted geometric-mean ratio 1.246 (1.052 to 1.476), Holm p 0.080, 4a; frozen uncorrected (sensitivity): 1.217
  (1.008 to 1.469), Holm p 0.21, 4a. No update-efficiency gain and no time increase is established.
- **F-083c** Grade: **preliminary** (proposed by the results page; the reviewer may prefer supported or unsupported).
  Interactions: the 128-game penalty is larger on the schedule side, restricted geometric-mean ratio of ratios 1.526
  (1.159 to 2.010), Holm p 0.031, category 3 on interactions; the size is not resolved (half-width 1.23 times the
  margin) and the result is partly mechanical, because the constant side is censored at the horizon. O1 interaction
  -1.0 wins (-5.04 to +3.04, 4c) and O2 interaction -122 iterations (4a): not resolved. O4 interaction,
  sleep-corrected (primary): ratio 1.463 (1.042 to 2.053), Holm p 0.119, 4a; uncorrected (sensitivity): 1.395 (0.957
  to 2.034), Holm p 0.32, 4c. Both readings are unresolved. "Not resolved" is never read as "the factors act
  independently".
- Sleep correction and which classifications differ: the O4 sleep correction (f_s64_s45, 2,230.5 s of system sleep) is
  the primary O4 analysis and the frozen uncorrected output is the sensitivity analysis. The classifications that differ
  between them are the O4 interaction (4a corrected, 4c uncorrected) and the stage-2 stop-a O4 S128 minus S64 contrast
  (category 3 corrected, 4c uncorrected); the stage-2 aggregate is identical in both. No O1, O2 or O3 result changes.
- Descriptive (no grade): criterion attainment S64 8 of 8, S128 8 of 8, C128 4 of 8, C64 3 of 8; forced promotions per
  run 0, 0.25, 0.375, 0.875 (S64, S128, C128, C64); two C128 runs stopped by the final-lesson patience rule, a
  registered censoring rule and not a failure (the analysis output labels them "stall"; the label clashes with the
  orchestrator's operational "stalled", TECHNICAL_DEBT.yaml TD-079); no operational
  failure in 32 runs.
- Exploratory (no grade): schedule main effect on iterations 1,189 fewer, on the restricted geometric mean of
  interactions 0.571; S128 minus S64 on interactions 1.640 (1.240 to 2.169, unadjusted).
- Verification: the sleep correction touches O4 only; the descriptive timing columns still include 2,230.5 s of sleep
  in f_s64_s45; a thermal emergency was logged during that run and is a possible, unmeasured confound for its timing,
  not for O1 to O3 (analyses/EXP6F_RESULTS.md sections 6 and 7).
- Consequence: the design's adoption rule (designs/EXP6F_DESIGN.md section 6) does not adopt 128 games per update; 64
  games stays the default and S64 the preferred configuration for later optimisation, with no claim that 64 is
  optimal or that larger batches are ineffective (the owner's reading, RESEARCH_DECISIONS.md 2026-12-25).
- Sources: analyses/EXP6F_RESULTS.md, analyses/EXP6F_LOG.md, analyses/EXP6D_6F_COMPARISON.md, the frozen script
  analyses/scripts/exp6f/analysis.py (sha256 cb516d2e...c78d5), the sleep wrapper
  analyses/scripts/exp6f/analysis_o4_sleep.py (sha256 f5c94daf...49b24), results/exp6f_analysis/an_corrected and
  an_frozen, results/f_{c64,c128,s64,s128}_s39..s46.
- Bears on: RQ-078, RQ-082, RQ-048, RQ-057, RQ-006, H-100, H-011, H-068, F-082.

### F-084 Doubling the lesson decay at 128 games per update (matching 64's decay per training game) changed nothing detectable against 128 games at the standard decay; it did not close the gap to 64 games
- Type: intervention effect (experiment 6F stage 2, confirmatory: two Holm families of four, O3 the named primary
  outcome; analyses/EXP6F_STAGE2_RESULTS.md). Split (rule 11) into F-084a (the primary family) and F-084b (the
  secondary family). Accepted by the owner on 2026-12-26 (RESEARCH_DECISIONS.md). Registered verdicts recorded exactly.
- **F-084a** Grade: **unsupported** for any effect claim on O2 to O4 (inconclusive is not equivalence); the O1
  equivalence **preliminary** at most. On the stage 1 seed set S4 (39 to 46; S128g new, the S128 arm from stage 1),
  S128g against S128: interactions to the criterion, ratio of restricted geometric means at tau_3 = 4.75e7, 1.04
  (unadjusted 95 percent interval 0.72 to 1.52, Holm p 1.00, category 4a); hours 1.02 (0.67 to 1.57, 4a); iterations
  59 more (642 fewer to 760 more, 4a). Mean solo wins -0.75 of 75 (unadjusted -4.32 to 2.82, category 5 equivalence
  on the unadjusted interval only; the Bonferroni interval -5.78 to 4.28 crosses the -5 margin; seed differences -9
  to +4). The interval still allows a saving of up to 28 percent, so a partial decay-clock contribution is not
  excluded; the decay clock alone does not explain the S128-to-S64 gap. Eight runs an arm, the seed as the unit,
  paired t; 3 of 16 runs at the O3 horizon.
- **F-084b** Grade: **preliminary** (secondary family; the arms differ in several confounded ways: update frequency,
  evaluation cadence, curriculum patience in iterations, policy lag; the S64 runs are from stage 1, not concurrent).
  S128g against S64: interactions 1.71 times (restricted geometric means at tau_3; unadjusted 1.38 to 2.12, Holm p
  0.002, harm beyond the 25 percent threshold established, 8 of 8 seeds); hours 1.54 times (at tau_4 = 1.72 h;
  unadjusted 1.22 to 1.95, Holm p 0.010, harm detected, not established beyond the threshold). The secondary O3
  bootstrap-t interval includes zero (consistent with a known small-sample weakness; the exact sign-flip p 0.0078
  agrees with the paired t). Attribution to any single mechanism is unsupported.
- Scope for both: lesson schedule, voting opponents, version 0.12.3, one machine; the four S128 reference reruns
  reproduced stage 1 exactly (determinism 4 of 4, drift ratio 0.987). A fresh-seed confirmation of S128g against S128
  is deferred and registered as a possible replication (owner, 2026-12-26).
- Bears on: RQ-078, RQ-082 (linked in RESEARCH_QUESTIONS.yaml 2026-12-27), H-100.

### F-082 The lesson learning-rate schedule reached the win criterion about 1,450 iterations sooner on eight fresh seeds; target-KL alone did not help
- Type: intervention effect (experiment 6D, confirmatory for the two main effects; the interaction exploratory by
  registration). Split (rule 11) into F-082a (schedule, efficiency), F-082b (schedule, competence) and F-082c
  (target-KL); exploratory analyses follow and carry no grade.
- **F-082a** Grade: **supported** (one pre-registered experiment with an adequate design: eight fresh seeds S2, a
  blocked 2 x 2, one code version 0.12.2, run-level interval). Under 64-game cold PPO with the lesson curriculum, a
  learning rate that restarts at 1e-3 at each promotion and decays by exp(-0.005 x iterations in the lesson) reached
  the win criterion 1,455 iterations sooner on the restricted mean at 3,150, averaged over target-KL on and off
  (95 percent interval 1,188 to 1,723; Holm p < 0.001; category 1, meaningful at the lower bound against the
  250-iteration margin); 16 of 16 runs met the criterion against 3 of 16. Consistent in direction with 6C's
  exploratory lead at S1 (F-080); "confirmed" would need a further experiment.
- **F-082b** Grade: **supported in direction only**. The same schedule raised solo wins of 75 by 4.81 on the main
  effect (+3.19 to +6.43, Holm p < 0.001), category 4b: improvement shown, size against the 5-win margin
  inconclusive. Exploratory simple effects: +3.38 against the plain control, +6.25 with target-KL on; the main effect
  is lifted by the arm the schedule rescues.
- **F-082c** Grade: **unsupported** as a lever. Target-KL 0.0145 had no average effect on wins (-1.44, -3.06 to
  +0.18, category 5 for the average over the schedule levels only; 90 percent TOST -2.78 to -0.10); not an
  equivalence claim for KL without the schedule, where the simple effect is -2.88 (-5.17 to -0.58, exploratory).
- Interaction (exploratory, RQ-075, H-101): +2.88 wins as a difference of differences (-0.36 to +6.11, Holm p
  0.158, category 4a); the paired check gives p 0.015, reported beside it. Not a finding.
- Exploratory (no grade): KL alone stopped 45 percent of updates early (3.19 of 4 passes) and 5 of 8 d_kl runs never
  reached beat 23; under the schedule the monitor fired on 10 percent; d_kl's population rate (0.167) was statistically below the 0.25 line
  (one-sample reference, Holm over four arms 0.004); d_both's (0.218) was observed below it, not statistically (0.111
  after adjustment); corrected 2026-12-21.
- Note (2026-12-25, added after 6F stage 1; the text above is unchanged): analyses/EXP6D_6F_COMPARISON.md section 3.5
  adds a caveat that F-082b does not carry. Schedule runs stop at the win criterion and controls run to the cap, so the
  competence comparison (solo wins) is not at equal training: the schedule runs had about half the training of the
  censored constant-rate runs. The direction of any bias is unknown, because it depends on whether more training raises
  or lowers a policy's tournament wins (H-104). The 6F design states this confound (designs/EXP6F_DESIGN.md); the 6D
  results page and this entry did not. F-082b's grade is unchanged. Two further points from the same page: 6D's headline
  +4.81 includes about 1.43 wins that come arithmetically from the target-KL arm, which 6F could not reproduce; and 6F's
  S64 minus C64 simple effect (+0.75, blocked) does not reproduce 6D's +3.38 at that size (the difference, 2.62, has an
  interval of about -0.2 to +5.5: not shown to differ, not shown to agree). Pointer: F-083.
- Consequence: no arm is confirmed by EXP6_DE_PLAN.md rule 3.4 (win difference at least 5); 6E's base by that rule is
  the plain control, pending the owner (analyses/EXP6D_RESULTS.md 5.3).
- Sources: analyses/EXP6D_RESULTS.md (independent statistical review and fact cross-check, 2026-12-14), the frozen
  script analyses/scripts/exp6d/analysis.py (sha256 7bf02887...), results/d_*_s23..s30.

### F-081 On 150 fresh seeds the 64-game kind's teams were not shown to capture more than the frontier kind's; 35 champions are statistically above 1/24 solo and one team above 6/24
- Type: measurement. Split (rule 11) into F-081a (the confirmatory test) and F-081b (the per-champion family); the
  exploratory analyses are listed after them and carry no grade.
- **F-081a** (C2, H-071's ranking half, team structure, as tested). Grade: **unsupported** (the single
  pre-registered confirmatory test, verdict inconclusive, category 4a). On `confirmatory_T2_60000` version 1, the six
  L1 champions' mean team capture rate was 0.198 (sd 0.096) and the 34 L0 champions' 0.126 (sd 0.047): difference
  +0.072, Welch 95 percent interval -0.029 to +0.173, p 0.13, df 5.4, category 4a (EXP6D_STATS_REVIEW.md section 7,
  margin 0.05). The legacy difference was +0.085. The test's false-positive rate is about 0.059 if the champions are
  independent (pre-run check); the verdict is a non-rejection, so the excess does not bear on it. The four
  pre-specified sensitivity analyses (one champion per run folder; one unit per initial-weight lineage; seed-paired;
  seed means) give +0.070 to +0.086 with every interval containing zero. The solo difference (C1, a pre-registered
  secondary with no verdict) was +0.029 (-0.014 to +0.072). Insufficient evidence for "ranks differently" in the team
  structure; not evidence that the two kinds' teams capture alike (the interval admits more than three times the
  margin). The confirmatory claim is limited to this test as run (rule 10): it says nothing about the "distinct kind"
  half of H-071 or about head-to-head strength.
- **F-081b** (C3, per champion, game-level). Grade: **supported** as a statement about the named policies against
  the default voting field (pre-registered, fresh bank, exact one-sided binomial test, Holm over 346); it bears on no
  setting or method (rule 7). Solo: 35 of 173 distinct champions are statistically above 1/24 (18 to 38 wins of
  150), 115 observed above (75 expected at chance), aggregate 1,931 of 25,950 = 0.074. Grouped by run folder and
  family (each of the 35 in its own run folder): 6B learning-rate schedules 10 of 10, 6C lesson-reset schedules 10 of
  10, 6A target-KL 3 of 10, 5b batch64 2 of 4, 5b legal_on 1 of 4, experiment-5 batch-size cells 2 of 14, frontier 6 of
  91 distinct, archetype 1 of 2; 23 of the 35 are 0.12.x 64-game cold PPO champions of experiments 6A to 6C, which by
  rule 8 are replications over five training seeds (16, 19, 20, 21, 22), not 23. Team: one champion,
  `decay_slow_s22/ppo`, is statistically above 6/24 (63 of 150, 0.42, interval 0.34 to 0.50, Holm p 0.0013); 0.42 is
  the largest of 173 observed team rates, so as an estimate of that team's true rate it is likely too high, and the
  interval is not adjusted for the selection; what Holm confirms is a rate above 0.25. Its legacy team rate on the
  50000 bank was 20 of 75 (0.267). 20 teams observed above (85 expected at chance); aggregate 3,441 of 25,950 = 0.133.
  No imitation control is above either line.
- Exploratory (labelled; no grade, rule 10): E1 the fresh rates track the legacy ones (Spearman solo 0.81, team 0.85,
  173 champions) and rose rather than fell (+0.013 each); the batch64 four as teams 162 of 600 = 0.270, run-level p
  0.38 against 0.25. E3 the kinds re-emerge on fresh-game descriptors (adjusted Rand 0.55 team, 0.67 solo over 54
  champions). E5 38 of 168 champions above the pooled imitation controls (26 of 750) by Fisher after Holm, none below.
  E6 the archetype-field anchor: the imitation controls win about 0.07 in either block field; the coward champion 24 of
  150 in its own field, the brawler champion 1 of 150 in its own. E7 tier 2 (241 distinct pre-0.10 champions, trained
  under the six-copy rules, 75 games, conditional by rule A, Holm over its own 482 tests): 9 statistically above 1/24
  solo (12 to 17 of 75, in 9 run folders, eight of them experiment-4 cold PPO at training seeds 0 and 1), none above
  6/24 as teams (highest 30 of 75), aggregates 0.038 solo and 0.119 team.
- Experiment 7D first pass: tier 1 `results/exp7d_20261212_185235` (manifest sha256 850b93ca...), the anchor block
  `results/exp7d_20261212_185235_anchor` (a3b71000...), tier 2 `results/exp7d_20261212_185235_tier2` (ca2076e0...);
  commit 557eae6; analysis `analyses/EXP7D_RESULTS.md` (tier 1 and anchor independently reviewed; the tier-2 appendix
  not reviewed).
- Limitations: one opponent field (default voters), no head-to-head games; the L0 and L1 labels are legacy-bank
  behaviour clusters, not treatments (L1 holds four 64-game champions and two 16-game warm-started ones); champions
  share run folders and seeds (pre-run check section 2); C2's power fell from the planned 0.80 because the fresh L1 sd
  (0.096) was wider than planned (0.059); the team rate is a capture rate of six copies sharing one network (F-065).
- Reading: the 64-game kind's teams pointed the predicted way on fresh seeds, but the registered test could not
  separate the difference from zero. On fresh seeds 35 one-learner policies beat one equal voting tribute after
  correction, mostly experiment-6 cold PPO at five seeds, and one six-copy team beat the population line; a replay of
  `decay_slow_s22/ppo` on a further fresh bank is the way to test whether its team rate is as high as observed.
- Bears on: RQ-050, RQ-059, RQ-013, H-071 (ranking half), H-082, H-086 (E2, exploratory), F-063, F-064, F-070.
  - Audit: written under the revised grading rules (2026-12-12); F-081a's grade follows rule 5 and rule 10, F-081b's
    rules 7 and 8; the F-081b grade and the RQ-059 reading are the results page's proposals, adopted here, and the
    owner may revise them (analyses/EXP7D_RESULTS.md, Review, "Not changed, for the owner").

## G. Generalisation, robustness and reproducibility

### F-066 Seeded training is reproducible across runs and code versions
- Type: measurement. Grade: confirmed.
- Every experiment; `docs/results/*/results.csv` (imitation 0.16 in six runs, verified), `docs/results/growth_fixed/paper.md` 3.1
  (seven default cells reproduced 21, 18 and 12 wins to the game; `horizon_g0.98_s0` reproduced growth_fixed to the digit),
  `docs/results/bar_ablation/cells_bar_ablation.csv` (three byte-identical cells).
- Limitations: not tested across machines or worker counts; reproducibility of a seed says nothing about variance between seeds.
- Bears on: RQ-019, H-029.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (synthesiser's reconstruction from auditor E's script); none,
    and the limitation about between-seed variance stays prominent; seven experiment-4 cells with imitation 12, cold PPO
    18, warm REINFORCE 21 found in seven cells CSVs, three byte-identical bar_ablation rows, the pilot control's 300
    rows equal to batch64_s16's first 300 on 12 keys across 0.11.1 and 0.12.1 (deterministic checks); grade confirmed.

### F-067 A faster Gamemaker kills every tribute including the imitation control
- Type: measurement. Grade: preliminary (one training seed).
- Experiment 4 (four `results/gamemaker_q*_d*_s0`); `docs/results/rewards_schedules/README.md` block 2.
- Numbers: quiet 0.5 with 3 days: imitation 0 of 75 against 12 (p = 0.0003); survival 135 against 174 ticks; a three-day circle
  made survive-the-rules unpassable within patience for both warm learners.
- Limitations: tournaments under changed rules compare only within the block; learner effects one seed.
- Bears on: RQ-036, H-053.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (reconstruction); one seed for the learner effects, and the
    imitation comparison is one fixed network under two rule sets (evaluation-level, no training variance); Fisher 0
    against 12 of 75 p 0.0003, 0 of 75 against 0.25 p 4.3e-10, team wins summed over the five learners by cell 5, 49,
    42, 63 of 375 (q0.5_d3, q0.5_d6, q1.0_d3, q1.0_d6; chance 93.75), n = 1 per cell; grade preliminary.

### F-068 Under the 0.10 rules nothing in the default cell met the criterion and every learner was at chance
- Type: measurement. Grade: preliminary.
- Experiment 5 baseline (`results/baseline_s16_20261002_211230`); `docs/results/baseline_lessons/README.md`.
- Numbers: 0 to 5 of 75; imitation's 35 runner batches all failed (best 5 of 60); cold REINFORCE forced through every lesson it entered.
- Limitations: one seed; the retention panel was off (config retention_games 0) despite the stated command.
- Bears on: RQ-007, H-014.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (reconstruction); one seed, and the population column was not
    read against its line; solo 4, 0, 2, 4, 5 of 75 two-sided binomial against 1 in 24 p 0.556, 0.078, 0.772, 0.556,
    0.244 (all at chance), population 10, 0, 10, 6, 4 of 75 all below the 0.25 line (P(<=) 0.0103 or smaller),
    imitation's best batch of 35 at 5 of 60 is what chance gives (P(best >= 5) 0.979; 0.117 lucky passes expected at 8
    of 60), n = 1 per learner; grade preliminary.

### F-069 The pooled frontier tests treat 300 games from four champions as independent trials
- Type: explanation (a methods fact). Grade: supported.
- `docs/results/frontier/pooled_tests.csv`, `docs/results/frontier/README.md` (within-setting spread 4, 7, 1, 10); RESEARCH_CHARTER.md Standards.
- Limitations: no seed-level or random-effects analysis exists in scope.
- Bears on: RQ-054, H-077.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (reconstruction); none (a methods fact), but RETRO's "phi
    0.26 to 1.18" covered only blocks 1 to 3; 22 distinct (setting, variant) groups of four seeds plus the one imitation
    control group (4, 2, 3, 5; phi 0.50; the same four champions under all eleven settings), two groups (potential, cold
    and warm, all 0 of 75) with no phi, and over the 21 distinct groups with a phi 10 are above 1 and 11 at or below,
    median 1.00, maximum 3.51 (no_placement cold 0, 1, 5, 7), then 2.94, 2.92, 2.86, 2.37, 2.04, each on 3 df, the five
    largest all cold PPO (8.3 item 2); the 44 cold PPO runs phi 2.52 on 43 df; grade supported; section 6 proposes
    replacing the Limitations with this by-setting table.

## H. Emergent behaviour

### F-070 The 64-game champions play differently from the frontier's
- Type: measurement. Grade: preliminary.
- Experiment 5b batch64; `docs/results/batch64/README.md` 'How they play'.
- Numbers: seeds 16 and 21 flee when hurt (attack 36 and 19 percent of 58 and 57 hurt decisions) and make 1,844 and 2,983 healthy
  combat decisions against 147 to 683 for seven frontier champions; seed 20 is the frontier's kind.
- Limitations: 30 replayed games each; no cross-tournament.
- Bears on: RQ-050, H-071.
  - Annotation (2026-12-07, exploratory, pending review of the owner where stated): a retrospective clustering of
    247 champions places batch64 seeds 19 and 21 in the kind of experiment 4's six-copy PPO champions (K4) and seed
    20 in the frontier's one-learner kind (K6), refining rather than contradicting this finding. See
    analyses/RETRO_BEHAVIOUR.md question 1.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): insufficient data (reconstruction); three champions at 30 replayed
    games each, decisions cluster within games, and no cross-tournament exists; not reanalysed by the synthesiser,
    auditor E's narrative not received (n = 3 champions); grade preliminary (unchanged).

## J. Evolutionary dynamics

### F-071 The evolutionary methods, as implemented and configured in experiments 1 to 4, did not reach the survive bar or the 0.25 line within any budget tried (seed 0)
- Type: measurement. Grade: preliminary, scoped to the implementations and configurations tested (all eleven GA and
  NEAT runs at seed 0; 2 team wins of 825 games, each run p 4e-10 below the 0.25 line) (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 4). Poor
  tournament results do not show that the agents learned nothing (the GA's survival trend was real, +3.5 ticks per
  100 generations), nor that evolutionary methods fail in this environment generally. Several runs share their first
  1,000 generations exactly (designs/EVOLUTION_INVESTIGATION.md 1.5 (ii)), so they are one replication up to their
  branching point, not several. Candidate for replication: TD-076 (the replication proposal of
  [designs/EVOLUTION_INVESTIGATION.md](designs/EVOLUTION_INVESTIGATION.md) section 3.1, after its diagnostics).
  - Original title and grade (as registered; changed 2026-12-12 by the owner's decision):
    > ### F-071 The evolutionary methods as configured do not learn to survive or win within any budget tried
    > - Type: measurement. Grade: preliminary by the rubric's shared-seed clause (all eleven GA and NEAT runs are at seed 0; 2
    >   team wins of 825 games, each run p 4e-10 below the 0.25 line); the owner may keep 'confirmed' if differently
    >   configured seed-0 runs across four experiments count as replication (analyses/STATS_AUDIT.md section 2; the choice is
    >   flagged, not made).
  - Reason (2026-12-12): eleven runs at one training seed, some of them sharing a trunk, are one replication of a
    configuration family, not replication across independently trained runs.
- Experiments 1 to 4; `docs/results/full_methods/results.csv`, `docs/results/lessons_methods/results.csv` and `analysis/trends.csv`,
  `docs/results/rewards_evolution/README.md`, `docs/results/growth_neat/README.md`, `docs/results/growth_evolution/README.md`.
- Numbers: never left one opponent in experiment 1 (warm GA stalled at 7 opponents from generation 34; 0, 0, 2 of 75); survival
  share 0.39 (GA, 3,990 generations) and 0.20 (NEAT, 4,375) against 0.6 in experiment 2; 0.22 and 0.17 in experiment 3; one
  promotion in 24,450 NEAT generations and cold GA 0.13 to 0.18 in 8,150 in experiment 4; 0 of 75 each.
- Scope: population 48, six-copy episode-return fitness, seed 0.
- Limitations: a negative result about this configuration; NEAT's speciation defect means part may be a defect; the GA's trend
  (+3.5 ticks per 100 generations) was real but too slow.
- Bears on: RQ-001, RQ-009, RQ-027, H-001, H-016.
  - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    > ### F-071 The evolutionary methods as configured do not learn to survive or win within any budget tried
    > - Type: measurement. Grade: confirmed.
    > - Experiments 1 to 4; `docs/results/full_methods/results.csv`, `docs/results/lessons_methods/results.csv` and `analysis/trends.csv`,
    >   `docs/results/rewards_evolution/README.md`, `docs/results/growth_neat/README.md`, `docs/results/growth_evolution/README.md`.
    > - Numbers: never left one opponent in experiment 1 (warm GA stalled at 7 opponents from generation 34; 0, 0, 2 of 75); survival
    >   share 0.39 (GA, 3,990 generations) and 0.20 (NEAT, 4,375) against 0.6 in experiment 2; 0.22 and 0.17 in experiment 3; one
    >   promotion in 24,450 NEAT generations and cold GA 0.13 to 0.18 in 8,150 in experiment 4; 0 of 75 each.
    > - Scope: population 48, six-copy episode-return fitness, seed 0.
    > - Limitations: a negative result about this configuration; NEAT's speciation defect means part may be a defect; the GA's trend
    >   (+3.5 ticks per 100 generations) was real but too slow.
    > - Bears on: RQ-001, RQ-009, RQ-027, H-001, H-016.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded, confirmed to preliminary by the rubric's shared-seed clause;
    all eleven evolution runs are at seed 0; eleven GA and NEAT champions across four experiments: 2 team wins of 825
    games, P(0 of 75 | 0.25) 4.3e-10 per run, the survival peaks maxima over thousands of generations, n = 11 runs at
    one seed. Owner's alternative (STATS_AUDIT.md section 2): read eleven differently configured seed-0 runs, each p
    4e-10 below the line, as replication across experiments and keep "confirmed"; the synthesiser flagged the choice
    rather than made it.

### F-072 A 16-node network and three rounds per generation did not rescue the genetic algorithm as configured; the survival fitness named in the original title was never applied
- Type: measurement. Grade: preliminary, scoped to the implementation and configuration tested (one block, seed 0)
  (RESEARCH_DECISIONS.md 2026-12-12, the owner's grading decisions, item 4). Poor tournament results do not show that the agents learned nothing, nor that evolutionary
  methods fail in this environment generally. Candidate for replication: TD-076 (designs/EVOLUTION_INVESTIGATION.md
  section 3.1 defers tier A2, experiment 3, because its named lever was unread).
- Correction (2026-12-12, from the reviewed [designs/EVOLUTION_INVESTIGATION.md](designs/EVOLUTION_INVESTIGATION.md)
  section 1.5 (i) and its Review): the "survival fitness" lever was never read. Experiment 3 set `kills_weight` 0
  and `days_weight` 3 for the GA with `opponents` "voting" (`results/rewards_evolution_20260908_164246/config.json`).
  At the run's commit `54a9856`, `hunger_games/training/genetic.py` reads those two weights only through
  `fitness_of`, which is called by the self-play `evaluate` (line 382) and the self-play branch of validation (line
  584). In voting mode `evaluate_against_voting` scores each genome by the episode return, `o["return"]` (line
  521), and the voting validation branch does the same (line 567). The same holds at `1819a90` (lines 541, 591, 608)
  and in today's code (line 581 for the return; `fitness_of` is called only on the self-play paths, lines 443 and
  676). NEAT has no such weights. So the GA is scored by episode return in voting mode, `days_weight` and
  `kills_weight` are read only on the self-play paths, and experiment 3's configured changes were the hidden size
  (16) and the rounds per generation (3). The original claim that evolution "did not respond to a survival fitness"
  was never tested: the evidence for it is absent, not negative. H-038 (HYPOTHESES.yaml, status not_supported) and
  RQ-027 rest on this lever; their statuses are not changed here and are listed for the owner.
- Experiment 3 (`results/rewards_evolution_20260908_164246`); `docs/results/rewards_evolution/README.md`.
- Numbers: GA survival share 0.13 to 0.22, NEAT 0.14 to 0.17 with 99 hidden nodes and one species, in 3,150
  generations; 82 of 180 deaths each from dehydration.
- Limitations: one seed; not controlled against experiment 2 (twelve package files changed between the
  `exp2-lessons` tag and `54a9856`, and the tree was dirty, `exp3-rewards-1-g54a9856-dirty`).
- Bears on: RQ-027, H-038.
  - Original entry (as it stood 2026-12-11 to 2026-12-12; corrected and rescoped 2026-12-12 by the owner's decision
    and the evolution investigation):
    > ### F-072 A survival fitness, a 16-node network and three rounds per generation do not rescue evolution
    > - Type: measurement. Grade: preliminary (as part of F-071, by the rubric's shared-seed clause; the owner may keep
    >   'confirmed' together with F-071).
    > - Experiment 3 (`results/rewards_evolution_20260908_164246`); `docs/results/rewards_evolution/README.md`.
    > - Numbers: GA survival share 0.13 to 0.22, NEAT 0.14 to 0.17 with 99 hidden nodes and one species, in 3,150 generations; 82 of 180
    >   deaths each from dehydration.
    > - Limitations: the lever comparison is one seed and not controlled against experiment 2.
    > - Bears on: RQ-027, H-038.
    >   - Original (as registered 2026-12-07; replaced 2026-12-11 per the statistical audit):
    >     > ### F-072 A survival fitness, a 16-node network and three rounds per generation do not rescue evolution
    >     > - Type: measurement. Grade: confirmed (as part of F-071).
    >     > - Experiment 3 (`results/rewards_evolution_20260908_164246`); `docs/results/rewards_evolution/README.md`.
    >     > - Numbers: GA survival share 0.13 to 0.22, NEAT 0.14 to 0.17 with 99 hidden nodes and one species, in 3,150 generations; 82 of 180
    >     >   deaths each from dehydration.
    >     > - Limitations: the lever comparison is one seed and not controlled against experiment 2.
    >     > - Bears on: RQ-027, H-038.
    >   - Audit (2026-12-11, analyses/STATS_AUDIT.md): regraded, confirmed to preliminary (as part of F-071); follows F-071
    >     (one seed, one block); nothing beyond F-071 to reanalyse, n = 2 runs at seed 0. Owner's alternative: as F-071, keep
    >     "confirmed" if seed-0 runs across experiments count as replication.

### F-073 A warm-started genetic algorithm lost the imitation champion's survive skill within a thousand generations
- Type: measurement. Grade: preliminary.
- Experiment 4 (`results/growth_evolution_plain_20260921_201156/retention/`); `docs/results/growth_evolution/README.md`.
- Numbers: survival 0.76 to 0.81 at the start; retention of the survive skill 0.78 at generation 4, 0.67 at 9, 0.17 at 1,009; 0 of 75.
- Limitations: one run; retention rows written before the crash; the attribution (43 of 48 genomes take a large step) is argued.
- Bears on: RQ-023, RQ-041, H-033.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): insufficient data (reconstruction); one run, five-game panels in steps
    of 0.2, and rows written before a crash; no reanalysis is possible (n = 1); grade preliminary (unchanged).

## K. Infrastructure findings kept for the record

### F-074 The lesson run's failure was a harness defect (a showcase recording kept per iteration), and the fix holds
- Type: measurement. Grade: confirmed.
- `results/lessons_log.txt` line 18360; `docs/results/lessons_methods/paper.md` 2.8, 4.3; `docs/results/lessons_ppo/README.md` Cost;
  CHANGELOG.md 0.8.0 Fixed; `tests/test_comparison.py`.
- Numbers: 7.8 MB per recording, 7 MB per iteration of growth, 18,000 iterations, kernel kill at 08:42 on 2026-09-06; after the fix
  the 17.3-hour completion run stayed between 0.15 and 1.6 GB and lessons_sizes under 1 GB.
- Bears on: RQ-018, H-028.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; none (infrastructure, deterministic); no reanalysis applies;
    grade confirmed.

### F-075 Time-based measures of extended variants are unreliable in experiments 1 and 2
- Type: measurement. Grade: supported.
- `docs/results/full_methods/README.md` Limitations; `docs/results/lessons_methods/paper.md` 3.6 and 4.3; `docs/results/horizon/README.md` Cost.
- Numbers: experiment 1's cumulative_seconds included the wait for other variants; experiment 2 ran 3 to 5 s per iteration healthy
  against 12 to 23 s thrashing, once 449 s; the paper estimates a factor of two to three unmeasured; one lambda cell ran 37.3 hours at 33 s per iteration.
- Bears on: RQ-021, RQ-018, H-031.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged; none (descriptive timing); no reanalysis applies; grade
    supported.

### F-077 The experiment-6 pilot: every 0.12.0 PPO lever runs end to end, 0.12.1 reproduces the archived control row for row, and the KL scale is about 0.01
- Type: measurement. Grade: supported (an instrument check, not an outcome comparison; one seed by design).
- `experiments/manifests/exp6_pilot.yaml` run through `experiments/orchestrate.py` on commit 78b57dd (0.12.1), 2026-12-07
  21:07 to 21:46; folders `results/exp6_pilot/control_s16_20261207_210722`, `klmonitor_s16_20261207_211609`, `cosine_s16_20261207_212528`,
  `lesson_s16_20261207_213412`; ledger `results/exp6_pilot.ledger.json`; the five checks of `designs/EXP6_DESIGN.md` section 5.
- Numbers: four cells completed at the first attempt in 0.15, 0.16, 0.15 and 0.19 hours (0.64 machine-hours of the 2.0 authorised;
  the estimate was 0.40 an arm because the early lessons field 2 to 8 tributes, not 24). Check 1: every learning row carries
  `extra_learning_rate`; the KL monitor's 300 rows carry a finite `extra_kl` and `extra_update_epochs` 4 throughout, the other arms
  NaN and 4; no row has `extra_early_stopped` true. Check 2: the control's 300 rows equal the archived `batch64_s16` run's first 300
  (first-budget and extension folders) on every key but timing and the new extras, NaN compared with NaN. Check 3: the KL monitor's
  rows equal the control's except the KL column; over 300 updates the k3 estimate has 25th percentile 0.0108, median 0.0125, 75th
  0.0144, maximum 0.053; by lesson, survive 0.0107 to 0.0148 (114 updates), survive the rules 0.0151 to 0.0201 (10), hunt 1 passive
  0.0109 to 0.0138 (176). Check 4: the cosine rate is continuous across the extension boundary (0.000559 at 149, 0.000555 at 150,
  0.000550 at 151) and reaches 1e-4 at 300; the lesson rate restarts at 1e-3 at both promotions (rows 128 and 202, from 0.00053 and
  0.00069). Check 5: the watchdog never fired; peak parent memory 412 to 442 MB; 8.7 to 8.9 MB of disk per run. All four arms were
  on hunt 1 passive at 300 iterations with nothing forced; the 30-game tournaments are not compared.
- Scope: seed 16, 64 games per update, the combat lessons' first three rungs, 0.11.1 rules on 0.12.1 code.
- Limitations: one seed and 300 iterations; the KL percentiles describe the early ladder, where a lesson's policy barely moves
  between updates; later lessons may move more (survive the rules already does).
- Reading: the instrument is ready; the four archived 5b `batch64` cells can serve as four of the five S1 control seeds of
  experiment 6 (section 1.1 of the design), which removes about 16 hours from plan A; 6A's levels are set from the percentiles,
  k_strong 0.011 and k_mild 0.0145, with 10.0 as the monitor.
- Bears on: RQ-048, RQ-007, RQ-026, RQ-032; H-011.
  - Annotation (2026-12-07, exploratory, pending review of the owner where stated): an independent validation
    approved the four archived 0.11.1 `batch64` cells as experiment 6's control seeds 16, 19, 20 and 21, with
    conditions (no wall-clock comparison against them; a tournament replay through the 0.12.1 path before the
    first stage analysis). See designs/EXP6_CONTROL_REUSE.md and TD-068.
  - Annotation (2026-12-08): the pilot's two percentile levels were tested at five seeds in experiment 6A; neither
    improved on the control (k_strong 0.011 fails, k_mild 0.0145 inconclusive). See F-078 and analyses/EXP6A_RESULTS.md.
  - Audit (2026-12-11, analyses/STATS_AUDIT.md): unchanged (reconstruction); none; check 2 reproduced (300 rows equal on
    mean_score, best_score, entropy, mean_length, win_rate, val_score, val_win_rate, stage, opponents, lesson, kills,
    judged), the KL percentiles 0.0108, 0.0125, 0.0144, maximum 0.053 and the by-lesson table reproduced, 0 early stops,
    n = 1 seed by design; grade supported (an instrument check).
