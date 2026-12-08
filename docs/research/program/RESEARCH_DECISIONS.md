# Research decisions

Decisions that shaped the program, with who made them, why, and what they imply. Decisions the lead took without
the owner's explicit guidance are marked **lead** so the owner can revisit them. Newest first.

## 2026-12-07

- **Lead.** Experiment 6's 6A levels are set from the pilot's KL monitor (the 25th and 75th percentiles of the k3
  estimate over 300 updates): k_strong 0.011 and k_mild 0.0145, with 10.0 as the monitor; and the four archived
  experiment-5b `batch64` cells serve as four of the five S1 control seeds, because the pilot's control reproduced
  `batch64_s16` row for row through the 0.12.1 runner. Both are recorded before any S1 data beyond the pilot exists.
- **Lead.** The experiment-6 design (`designs/EXP6_DESIGN.md`) passed its independent design review with two
  medium corrections to section 1.6 (the 6D interaction contrast has four times a main effect's variance and
  detects about 7.1 to 7.5 wins at the Holm-adjusted level, not 6.1; the ladder-climb detectable differences by the
  exact method are about 879 and 654 iterations, not 770 and 600), both applied; the reviewer confirmed every other
  figure, every flag and the methodology. Verdict: proceed to the pilot; the confirmatory stages 6D and 6E keep the
  corrected figures.
- **Lead.** The orchestrator lane's pilot manifest was replaced at integration by the reviewed design's pilot
  (150 + 150 iterations, a 30-game solo tournament and no population tournament, a KL monitor at target_kl 10.0
  for calibration, cosine to 1e-4 over 300, lesson decay 0.005, 0.40 h an arm, 1.6 h in all), because the lane's
  150 + 300 shape did not fit the two-machine-hour cap by the benchmark's own arithmetic and the design's KL monitor
  is what sets 6A's levels. The lane's test was adjusted to the new names and estimates.
- **Owner.** The standing research mandate ([RESEARCH_CHARTER.md](RESEARCH_CHARTER.md)): the project is a research
  laboratory; releases serve it; the lead directs a multi-agent team with independent reviews; two machine-hours
  for new pilots until a larger budget is approved; no paid compute; no remote publication beyond what is
  authorised; the 0.11.0 to 0.12.0 history approved for pushing.
- **Owner.** Experiment 6 runs one lever per stage: 6A target-KL, 6B schedules, 6C the promotion reset, 6D their
  interaction, 6E larger rollout batches, each judged on samples consumed and on wall clock, the speedup spent on
  seeds rather than on shorter runs. Five seeds is a starting design, not a guarantee.
- **Owner.** v0.12.1 is a reliability release before the campaign: thread-safe pool creation, stall detection and
  bounded retries, worker lifecycle and parent-death handling, graceful shutdown and cancellation, targeted cleanup
  only, atomic artefacts and completion markers, idempotent resume, incomplete-output detection, golden coverage
  for the trainers and lessons the 0.12.0 baseline lacked, and a decision on orchestration.
- **Lead.** The persistent knowledge base lives under `docs/research/program/` (this folder) rather than at the
  repository root, so the one-page-per-source docs convention and the index stay intact; the file names follow
  the owner's list.
- **Lead.** The 0.12.1 reliability release adds a lightweight manifest-driven orchestrator (YAML manifests,
  subprocess cells, a ledger, a per-cell watchdog) rather than continuing with hand-written launchers, because the
  campaign ahead has dozens of cells per stage and the launchers already needed two resume fixes in experiment 5.
  Consequence: one new dependency, PyYAML, which anaconda ships.
- **Lead.** The audit of the project's history is delegated to five auditors over disjoint eras and sources, one
  synthesizer and one independent critic, with the literature review and the experiment-6 design run alongside,
  because a single reader could not hold five papers, 30 results pages and three briefs at once and the owner asked
  for independent review of the reconstruction.
- **Lead.** The push of 0.11.0 to 0.12.0 went ahead after verifying the remote, the four commits, the four
  annotated tags, the absence of ignored artefacts and personal identifiers in the new files, and the largest file
  (293 KB). Nothing was force-pushed.

## 2026-12-06

- **Owner.** v0.12.0 approved with the formal process (lanes, independent reviewers, scientific validation, a
  16-cell benchmark matrix, a 100-game golden target, a release report before any publication). The speedup
  estimate was reconciled: 3 s off 5.7 s is 2.1×, and the measured figure at that shape was 3.13× once the arena
  work compounded with the pool spawn.
- **Lead.** The golden baseline was recaptured on c640ef0 at integration after the lane worktrees turned out to
  have branched from 15a25df; the one new `noqa` was fixed at integration; the medium findings on pool-creation
  locking, atexit waiting and the `--check` CLI were accepted and listed as debt (now being closed in 0.12.1).

## 2026-11-05

- **Owner.** The criterion's effect-size margin is 0.03 at 60 confirmation games (null 0.072; 7 of 30 then 10 of
  60; power 0.79 at a true rate of 0.20): a curriculum gate certifies "learned something", the final tournament
  certifies "clearly strong". A relative margin is an open design question, moot while the margin touches only
  the top lesson.
- **Owner.** Seed 22 for fifth-seed follow-ups.

## 2026-11-03

- **Owner.** Every results page, paper, claim row and changelog entry goes through a cross-check agent (facts
  against the source CSVs and ledgers, consistent terminology) before it is committed.

## 2026-10-02 to 10-03

- **Owner.** Randomness must never be the reason a lesson is passed: a significance test on the window and a
  confirmation batch on fresh seeds (0.10.1); non-win bars at the voting brain's own measured level (0.10.3); the
  seeds 16, 19, 20, 21 for experiment 5.
- **Owner (via an analyst's note).** Report attempts, confirmations and expected lucky passes per lesson; move to
  alpha-spending or anytime-valid confirmation; treat the promotion gate and the hypothesis test as different
  things (regime C, an effect-size target); do not shorten the frontier.
