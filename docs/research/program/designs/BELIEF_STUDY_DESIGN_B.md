# Belief study, Design B: pre-launch record

Recorded 2026-12-26, before any launch. Nothing described here is implemented and no game of this study has been run.
It amends RQ-120 and H-145; the registered versions are preserved inside those entries under
`registered_version_2026_12_26`. Sources: [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) (the "spec"),
[BRIEFING_B0_B4_BELIEFS.md](BRIEFING_B0_B4_BELIEFS.md) (the "briefing") and
[SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md).

A **belief** is what a tribute assumes about an opponent it cannot see right now. A **scripted** agent follows
hand-written rules. A **trained** (retrained) agent is a policy network learned from scratch in the arm's world.

## The approved design

- Trained arms N0, B0, B1, B4, each with the never-encountered prior N-full.
- 8 seeds per arm, 32 runs. A seed is one training run of the S64 working configuration.
- 33.9 h expected, 49.9 h conservative, cooldown included (estimates).
- Three seed-matched contrasts, two-sided 5 percent test, Bonferroni: B0 minus N0, B1 minus B0, B4 minus B1.
- B4 minus B0 is also reported, as a **secondary, unadjusted, not confirmatory** estimate. No superiority claim rests on
  it. The testing family a confirmatory claim would need is an option in section j, not adopted.
- Minimum detectable effect (the smallest true effect found 80 percent of the time) on log O3 (training interactions
  to the win criterion): log 0.57, ratio about 1.77; conservative log 0.65, ratio 1.92.
- Primary outcome: days survived per game. It has no measured between-run spread, so the figures above are not a power
  statement for it.

**Owner decision 2026-12-27.** 8 seeds per arm and the secondary B4-versus-B0 comparison are retained for now. The option of
a separately designed, fresh-seed confirmatory study after the initial investigation is preserved (distinct from section j,
which extends this study's runs before launch). Exploratory or secondary findings are never promoted retrospectively into
confirmatory evidence.

**Rationale.** Design A (30 runs, 5 seeds, 5 contrasts) detects only ratios near 2.8 or more. Design B detects much
smaller effects for 2 more runs. The retrained N-time arm carries no information the policy lacks. B2 and B3 can be
inverted to the last reading by a policy that sees the time since seen.

**Status of scripted results.** Scripted comparisons are screening tools. They are not substitutes for experiments with
trained policies.

## a. Traceability table

The identifiers B0 to B9 have not changed between the two committed versions of the spec or between the spec and the
briefing. The **names** differ, the briefing splits the never-encountered case out of B1, and some parameter values
differ (section g). Nothing in the spec is renamed.

| Original identifier and name (spec) | Current identifier and name (briefing) | Mechanism: perceives, remembers, updates, never-encountered | Research questions | Hypotheses | Experimental role | Status |
| --- | --- | --- | --- | --- | --- | --- |
| None | N0, null-block control (decisions page) | Perceives exact values as v1, remembers nothing, has no belief (new inputs are zero), and gets nothing for never-encountered opponents. | RQ-120 | None (control) | Trained arm | Approved |
| B0, v1 equivalent (4.3) | B0, No memory | Perceives noisy health of opponents in sight, remembers no opponent, holds no belief out of sight, and gets nothing for never-encountered opponents. | RQ-120 | H-145 | Trained arm | Approved |
| B1, Fixed conservative prior (4.3) | B1, Full-health reset (never-encountered part now N-full) | Perceives as B0, remembers where and when each opponent was seen, believes health 1.0 once out of sight (the reading is stored and ignored), and uses the separate prior for never-encountered opponents. | RQ-120 | H-145 | Trained arm | Approved |
| B2, Time-dependent pessimistic prior (4.3); arm "R" in design A | B2, Recovery toward full health | Perceives as B0, remembers the B1 fields and the reading `h`, moves the belief toward 1.0 as `h + (1 - h)(1 - exp(-dt / tau))`, and uses the separate prior. | RQ-121; RQ-120 (risk factorial) | H-146, H-147 | Scripted screen only | Deferred to scripted screening, retained |
| B3, Time-dependent optimistic prior (4.3); arm "D" | B3, Deterioration | Perceives as B0, remembers as B2, lowers a reading below 0.5 as `h exp(-dt / tau_b)` and keeps any other, and uses the separate prior. | RQ-121 | H-146 | Scripted screen only, as two arms: B3-48 (`tau_b` = 48) and B3-96 (`tau_b` = 96) | Deferred to scripted screening, retained |
| B4, Last-observation persistence (4.3); arm "P" | B4, Last observation kept | Perceives as B0, remembers as B2, keeps the belief at `h`, and uses the separate prior. | RQ-120, RQ-121 | H-145, H-146, H-147 | Trained arm; reference in the screen | Approved |
| B5, Recovery-aware updating (4.3) | B5 (deferred, named only) | Perceives noisy readings, remembers the record, updates by the environment's own health physics with growing variance, and needs a separate prior. | RQ-123 | None registered | Scripted screen only, after M3 | Retained, not built |
| B6, Temporally correlated noise model (4.3) | Not listed (only "B5 to B9 deferred") | Perceives autocorrelated noisy readings, remembers past readings, discounts repeated ones by the known correlation, and needs a separate prior. | RQ-123 | None registered | Scripted screen only, after M3 | Retained, not built |
| B7, Bayesian filter (4.3) | Not listed | Perceives noisy readings, remembers a probability over 20 health bins, updates it by the physics and the noise model, and needs a starting distribution for never-encountered opponents. | RQ-123 | None registered | Scripted screen only, after M3 | Retained, not built |
| B8, Learned transition model (4.3) | B8 (learned beliefs, deferred) | Perceives noisy readings, remembers last health, time and place, predicts next health with a network trained on logged games and then frozen, and needs a separate prior. | RQ-123 | None registered | Scripted screen only, after M13 | Retained, post June 14 candidate |
| B9, Recurrent or attention memory (4.3) | B9 (learned beliefs, deferred) | Perceives noisy readings, keeps its own memory inside the network, learns its own update, and has no hand-written treatment of never-encountered opponents. | RQ-093 | None registered | No experiment here: it is a policy architecture, gated by RQ-093 and M13 | Retained |
| None in 4.3; defined later in 15.5 | N-full | Holds no reading and no record, and believes mean health 1.0 with variance 1/12 for never-encountered (or forgotten) opponents, with no update over time. | RQ-122, RQ-120 | None registered | Fixed in every belief arm; not varied | Retained |
| None in 4.3; defined later in 15.5; arm "P+T" (with B4) | N-time (retrained arm dropped) | Holds no reading and no record, and believes mean `1 - c t / 576` with variance 1/12, falling with the game clock. | RQ-122 | None registered | No experiment: the scripted rule never targets an opponent with no location, and a trained policy already sees the day fraction | Retained, blocked on a rule that reads it |
| CB0 (15.4, chests) | Not in the briefing | Sees a chest only while it is visible, remembers nothing, holds no belief about it, and knows nothing of unseen chests. | RQ-105 | H-123 (partly) | No experiment here: chest study | Retained |
| CB1 (15.4) | Not in the briefing | Sees chests within 3 cells, remembers the last cell and state, reports them unchanged with their age, and has no record for unseen chests. | RQ-105 | H-123 (partly) | No experiment here: chest study | Retained |
| CB2 (15.4) | Not in the briefing | As CB1, and adds `confidence = exp(-age / tau_c)` without changing the remembered cell. | RQ-128 | None | No experiment registered | Retained |

### Reverse check

Every registry entry that mentions belief, perception, noise, memory, forgetting, encounters or risk (searched in both
files), with the rows that serve it.

| Entry | Sense | Rows that serve it |
| --- | --- | --- |
| RQ-120, H-145 | Health beliefs | N0, B0, B1, B4 |
| H-146 | Update rules | B2, B3, B4 |
| H-147 | Risk attitude | B2, B4 risk cells |
| RQ-121, RQ-122, RQ-123 | Omitted mechanisms | B2 and B3; N-full and N-time; B5 to B8 |
| RQ-093 | Observation history and memory in the policy | B9 |
| RQ-105, H-123 | Memory of chest locations and access methods | CB0 to CB2 (the registered knowledge ablation is perfect, decaying and no memory, which is not the same contrast as CB1 against CB2) |
| RQ-124, RQ-126, RQ-127 | Architecture questions | No row: served by the W49 screen |
| RQ-125 | World noise against agent memory | B1, B4 |
| RQ-128 | Decaying confidence in chest memory | CB2 |
| RQ-106 | Memory of allies before dissolution | No row: chest and alliance records, not an opponent-health model |
| RQ-111 | Smoke, concealment and what tributes perceive | No row: needs M2 perception, then M6 and M7 |
| RQ-060, RQ-094 | Risk or caution as a personality input | No row: learned risk preference (B-24, approach 5) |
| RQ-035 | Risk a reward makes worth accepting | No row: reward design, not `k_averse` |
| RQ-091 | Observation noise as a training regulariser | No row: not perception accuracy |
| RQ-004, 015, 016, 018, 023, 026, 027, 033, 036, 040, 041, 043, 048, 056, 063, 068, 073, 078, 083, 109, 119; H-028, H-058, H-060, H-106 | Same words in another sense (statistical noise, computer memory, forgetting a lesson, copies meeting) | None needed |

**Orphans.** CB2's orphan is closed by RQ-128. N-time has a question (RQ-122) but no experiment that can test it yet. RQ-106,
RQ-111, RQ-060, RQ-094 and RQ-035 touch memory, perception or risk and are served by no belief-model row, because they
ask about other mechanisms.

## b. Four distinguishable factors

| Factor | Switch |
| --- | --- |
| Perception accuracy | noise level `sigma_0` |
| Memory | records on or off; limit `base` in ticks |
| Belief updating | rule B1 to B4, and the never-encountered prior |
| Risk attitude | `k_averse`; positive is averse, 0 is the risk-neutral baseline |

| Arm or cell | Perception | Memory | Updating | Risk |
| --- | --- | --- | --- | --- |
| N0 (trained) | `sigma_0` = 0, exact | none | none | learned, not set |
| B0 (trained) | 0.10 | none | none | learned, not set |
| B1 (trained) | 0.10 | 192 | reset to 1.0; N-full | learned, not set |
| B4 (trained) | 0.10 | 192 | persistence; N-full | learned, not set |
| Screen B2, B3-48, B3-96, B4 (scripted) | 0.10 | 192 | **varies**; N-full | `k_averse` = 0 |
| Risk cells (scripted) | 0.10 | 192 | B4 or B2 | **varies**: -1, 0, +1 |

Intelligence is `z_I` = 0 for every tribute in all of these.

- **B0 minus N0** varies perception accuracy only. Threat is rebuilt from the reported health, which is part of that
  mechanism.
- **B1 minus B0** varies memory, and it necessarily also switches on an update rule (reset to 1.0) and the constant
  N-full input. The reset mean is the same at every tick, so it carries no information about the reading. The belief
  standard deviation does reflect the noise level of the last reading, which depends on distance.
- **B4 minus B1** confounds remembering the health reading with the persistence rule. A stored reading has no effect
  until a rule uses it. The scripted contrasts B2 against B4 and B3 against B4 hold the stored records fixed and vary
  only the rule.
- **Risk attitude** is set only for scripted agents. Trained policies may acquire different attitudes in different arms,
  so an arm difference can include one. The probe (hold the belief mean, vary the standard deviation, record the action
  probabilities) on the B1 and B4 policies measures it. It does not control it.
- **Memory capacity** is not varied anywhere in this study. It needs its own contrast on `base`.

## c. Never-encountered and previously encountered opponents

Three states are kept distinct in the record store: **never encountered** (`ever_encountered` false),
**remembered** (a record exists) and **forgotten** (`ever_encountered` true, record dropped by the memory limit).

| Model | Never encountered | Remembered, out of sight | Forgotten |
| --- | --- | --- | --- |
| N0, B0 | nothing | nothing | not applicable |
| B1 | no slot; one input holds the prior mean 1.0 | slot with mean 1.0 and variance `sigma_last^2 + q dt` | as never encountered |
| B2, B3, B4 | as B1 | slot with the rule's mean and the same variance | as never encountered |
| B5 to B8 | needs its own prior; not specified | the model's estimate | not specified |

In B1 the two groups have the same mean, 1.0. They stay distinct because a remembered opponent has a location, a time
since seen and a variance below the maximum of 1/12. As proposed, a forgotten opponent looks the same as a
never-encountered one in the observation, although the store keeps the difference.

## d. Neutral framing

A pessimistic (conservative) or optimistic assumption is a rule or parameter we set. It is not a level of intelligence.
No belief rule reads `z_I` (leakage test 6). No result of this study may be worded as one rule being more intelligent.

Audit of RQ-120, H-145, the briefing and the spec: no phrase was found that equates a conservative assumption with
intelligence or an optimistic one with a lack of it. Nothing in the two registry entries needed rewording for this. The
labels below invite the reading and are listed for the next revision of the spec (not edited here).

| Where | Phrase | Proposed wording |
| --- | --- | --- |
| Spec 4.3, B1 | "Fixed conservative prior"; "a pessimistic (about my safety) fixed assumption protect agents" | "Full-health reset"; "does assuming full health change survival and engagement" |
| Spec 4.3, B2 | "Time-dependent pessimistic prior" | "Recovery toward full health" |
| Spec 4.3, B3 | "Time-dependent optimistic prior" | "Deterioration" |
| Spec 10 | "optimistic bleed time constant tau_b" | "deterioration time constant tau_b" |
| Briefing 1, physics note | "B2 is optimistic about wounded opponents" | "B2 estimates wounded opponents as healthier than v1 physics allows" |

## e. Promotion criteria: when a scripted screen justifies a trained comparison

Registered now, before any screen game. The numbers are proposals for review and may change only before the first screen
game, with the change and its reason recorded.

**Setup.** Six focal tributes use `BeliefVotingBrain` with the rule under test; `k_averse` = 0. Four arms: B2 (tau 24),
B3-48, B3-96 and B4. Two opponent mixes for the other 18: all v1 voting; 9 v1 voting and 9 random. 2,000 game seeds per
mix, the same seeds for every arm, from a bank not used for any pilot or tuning (seeds 1000 to 1199 are used by section h).
The unit is the game. Comparisons: B2, B3-48 and B3-96, each minus B4 (later, B5 to B8 minus B4). B3-48 minus B3-96 is
reported as well and promotes nothing by itself.

**Outcomes.** (1) Days survived, mean of the focal tributes. (2) Pursuit share: among focal decisions about an opponent
last read below 0.5 health and now out of sight, the share that move toward it. Games with no such decision are left out
of outcome 2, and their number is reported.

**A comparison is promoted only if all six hold.** Criteria 1 to 3 are gates: if one fails, the screen result is not
read as evidence about that rule.

1. **Correctness.** Each rule is a pure function with unit tests on hand-computed values. For a reading of 0.3 after 48
   ticks: B1 1.0; B2 (tau 24) 0.9053; B3-48 0.1104; B3-96 0.1820; B4 0.3. Also tested: a reading of 0.6 and exactly 0.5 do
   not decay under B3; `dt` = 0 returns the reading; variance is capped at 1/12; a record is dropped when `dt` exceeds 192.
   A separate reference implementation replays the logged observations of at least 20 games, and the belief means and
   variances agree within 1e-12.
2. **Information leakage.** Leakage tests 1 to 8 pass for every screened arm, with noise on, and both negative controls
   (tests 5 and 7-NC, section f) fail where they should.
3. **Calibration.** Mean absolute error of believed against true health, at the moment of re-encounter (before the new
   reading is used), with `dt` of 192 or less, noise on, on the screen games. The rule's error minus B4's error, paired by
   game, must have a 97.5 percent upper bound of +0.02 or less, both over all re-encounters and over those last read
   below 0.5. Report B1's error beside it. The noiseless v1 values are in section i; on them B2 would fail this criterion.
4. **Behavioural relevance.** The paired-difference interval lies entirely beyond the practical threshold, above +T or
   below -T, in **both** opponent mixes with the same sign, on the same outcome. T is 0.25 days for outcome 1 and 0.05
   (5 percentage points) for outcome 2. With three comparisons and two outcomes, each interval is 99.17 percent (Bonferroni
   over six). An interval that only excludes zero is not enough.
5. **Computational cost.** Seconds per tick, paired by seed and measured in the manner of `experiments/benchmark_tick.py`
   (alternating order, at least 20 rounds, 210 s cooldown). The one-sided 95 percent upper bound of the ratio is at most
   1.15 for records and belief block on against off, and at most 1.02 for the rule against B4. All flags off keeps the
   existing 2 percent gate. The script today compares two checkouts and rejects differing tick counts, so it needs a small
   extension to compare two settings. The screen itself uses at most 4 machine hours (16,000 games at about 0.18 s each in
   section h, so about 0.8 h before the belief overhead; an estimate).
6. **Practical effect size.** A trained run must be able to see the effect. Design B detects a ratio of about 1.77 or more
   on log O3 (1.92 conservative) and has no figure at all for days survived. So before a promoted comparison is launched,
   the between-run SD of days survived (and of pursuit share) is measured from Design B's B4 runs and the 8-seed minimum
   detectable effect is computed for the planned family. The comparison goes ahead if the screen's point estimate is at
   least that effect; otherwise it needs a recorded owner decision. A scripted effect does not predict a trained one, so
   this is a budget filter and not a power statement.

**Usable in training.** In addition, Design B's usability check has passed: zeroing the belief inputs changes the action
distribution of at least one trained B1 or B4 policy.

**Ceiling.** Promotion adds at most two arms of 8 seeds: 16 runs, 17.0 h expected, 25.0 h conservative. If more
comparisons pass, they are ranked by how far the interval's nearer end lies beyond T, in units of T.

A promoted comparison needs its own registered design before launch. For B2 or B3 it must say how it handles
invertibility, since the policy can recover the last reading from the mean and the time since seen.

**A null or failed screen is not evidence of absence.** It does not show that a trained policy would not differ. The
scripted reader weighs believed health by only 0.2 inside threat, so it is a weak instrument for belief rules. The
objective stays open. The owner may order a trained comparison anyway, with the reason recorded before launch.

N-time cannot be screened until a rule reads it (RQ-122).

## f. Leakage tests and the risk-neutral baseline

Carried over from the briefing, unchanged. An observation may depend only on the tribute's own observations, own actions
and public announcements.

| Test | What it does | Pass condition |
| --- | --- | --- |
| 1. Shuffle | Permute the hidden state of every tribute out of the observer's sight; 200 observers over 20 games per rule | byte-identical observation |
| 2. Perturbation | Change one hidden value by a large amount | no feature changes |
| 3. Narrow builder | Rebuild from (own records, own state, public state) only, with sentinels that raise if an unseen player is read | byte-identical and no sentinel fires |
| 4. Boundary and record source | Assert the builder holds no `Player` or `Game`; assert every record write followed a perception or event | no violation |
| 5. Negative control | A deliberately leaky builder | it must fail tests 1 to 3 |
| 6. Intelligence independence | Two observers differing only in `z_I`, same records and clock | identical beliefs |
| 7. True-health leak | Beliefs on, every reported value held fixed; change the true health of all others, visible ones included | the whole observation, threat included, byte-identical |
| 7-NC. Negative control for test 7 (added) | Two deliberately leaky builders with `sigma_0` = 0.10: (a) writes the true health of the nearest visible tribute into the health input; (b) rebuilds its threat from true health | each must **fail** test 7; each is expected to pass tests 1 to 3, which shows why test 7 is needed |
| 8. Death timing | Kill an unseen tribute | the record slots are unchanged; public inputs may change at once |

**Risk-neutral baseline:** `k_averse` = 0 in every arm and screen; positive means risk-averse.

## g. Inconsistencies found, to settle before launch

1. `tau_b`, the B3 time constant: spec 10 gives 48 ticks (range 12 to 192); the briefing and decisions page give 96
   (24 to 384). Settled for the screen by the owner: both are arms (sections e and i). The value for any trained use is
   still open and is chosen by the rule in section i.
2. Spec 4.2 calls correlated noise "candidate belief-model item 5"; in the table of 4.3 it is B6.
3. Spec 4.3 gives B1 "uncertainty maximal"; the briefing uses the shared variance rule.
4. Spec 13 question 5 suggests B0, B1, B2, B4 for M2; spec 21 and the owner's decision put B0 to B4 in M2.
5. H-146 and the outcome "attack rate on opponents out of sight": the scripted brain attacks only visible targets.
6. H-145 as amended compares B1 or B4 with B0, but B4 against B0 is not one of the three contrasts. It is recorded as a
   secondary, unadjusted, not confirmatory estimate (the owner kept it as such; section j).
7. The briefing's note says tests 1 to 3 cannot see a true-health leak through a visible target. So the negative control
   of test 5 must leak unseen state to fail them. Test 7 had no negative control of its own; 7-NC in section f adds one.

## h. Measured v1 numbers (2026-12-26)

Script: [measure_belief_tau.py](../analyses/scripts/belief_tau/measure_belief_tau.py). 200 games, seeds 1000 to 1199,
default config (24 scripted voting tributes, chaos 0.5, vision radius 8), no training, **no sensor noise**. A sighting is
an entry in `Perception.nearby_players`, which is exactly what the brain is given (living tributes within 8 cells). A
re-encounter is a sighting after at least one decision out of sight. Intervals are 95 percent, from resampling games.
These are properties of the scripted population; trained tributes may meet differently.

| Quantity | Value | n |
| --- | --- | --- |
| Ticks between sightings of the same opponent (re-encounters): quartiles, median, 90th percentile | 2, **5**, 15, 50 | 6,631 re-encounters |
| The same, last read below 0.5 health | 2, **5**, 13, 38 | 273 |
| Share of re-encounters within 48 / 96 / 192 ticks | 89.8 (88.7 to 90.8) / 95.1 (94.3 to 95.9) / 98.2 percent | 6,631 |
| Last sighting to the target's death or game end: quartiles, median, 90th percentile | 0, **17**, 119, 242 ticks | 12,320 observer-target pairs |
| Of those, target died; observer died first | 93 percent; 49 percent | 12,320 |
| Health change per out-of-sight tick, living targets, mean | -0.0023 (89 percent unchanged, 6.0 bleed, 1.8 large drop, 3.0 rise) | 274,875 pair-ticks |
| The same, last read below 0.5 | -0.00004 (bleed on 67 percent of ticks, offset by medkits) | 11,502 |
| Medkit uses (+0.40) per living tribute-tick | 0.0014 | 954,916 tribute-ticks, 1,381 uses |
| Rests that restore (+0.02, health 0.5 to 1.0) per living tribute-tick | 0.021 | 19,912 rests |

Rules of v1 that set the rest: bleeding is 0.004 per tick below 0.5; thirst drains 1/72 and hunger 1/168 per tick and
neither changes health until it kills.

**Information persistence.** Share of living, unseen targets whose health is within 0.1 of the last reading:

| Ticks since seen | 6 | 12 | 24 | 48 | 96 | 192 |
| --- | --- | --- | --- | --- | --- | --- |
| All readings (percent) | 95 | 91 | 85 | 76 | 67 | 66 |
| n | 4,952 | 3,846 | 2,723 | 1,696 | 846 | 267 |
| Last read below 0.5 (percent) | 89 | 83 | 68 | 2 | 9 | too few |
| n | 334 | 227 | 133 | 64 | 22 | 4 |
| Share of unseen targets already dead, all readings (percent) | 48 | 54 | 61 | 69 | 78 | 86 |

95 percent intervals, wounded row: 48 ticks 0 to 8 percent (1 of 64); 96 ticks 1 to 29 percent (2 of 22); 2 and 9
percent are not separated.

A wounded reading stops being accurate at about 25 ticks, when untreated bleeding has moved health by 0.1.

## i. Time constants: 48 against 96, and B4's memory

**Re-encounters while the belief is still informative.** For B3 the reading's weight is `exp(-dt / tau_b)`; call it
informative while `dt` is at most `tau_b` (weight at least 0.37). That covers 89.8 percent of re-encounters at 48 and 95.1
percent at 96. At the median gap of 5 ticks the two rules believe 0.270 and 0.285 for a reading of 0.3, a difference of
0.003 in threat. B4 has no decay: only the 192-tick record limit, which covers 98.2 percent of re-encounters. So the
limit rarely binds, and most of the choice between 48 and 96 concerns a small tail.

**Against the measured decline.** Mean health among opponents last read below 0.5, still alive and still unseen:

| Ticks since seen (n) | True | B3-48 | B3-96 | B4 |
| --- | --- | --- | --- | --- |
| 6 (334) | 0.26 | 0.22 | 0.24 | 0.25 |
| 12 (227) | 0.27 | 0.20 | 0.23 | 0.26 |
| 24 (133) | 0.31 | 0.17 | 0.21 | 0.27 |
| 48 (64) | 0.46 | 0.11 | 0.19 | 0.31 |
| 96 (22) | 0.78 | 0.04 | 0.11 | 0.29 |

The true mean **rises** with time because the dead are removed: the survivors are mostly those who healed (an inference, not measured). An
untreated reading of 0.4 would really fall to 0.21 after 48 ticks (B3-48 believes 0.15, B3-96 0.24). So 48 declines
faster than v1 bleeding, 96 close to the measured bleeding at short gaps and slower at longer ones, and both are far from the survivors at long gaps.

**Error at re-encounter** (noiseless, `dt` up to 192):

| Rule | All re-encounters (n = 6,509) | Last read below 0.5 (n = 271), 95 percent interval |
| --- | --- | --- |
| B1 reset to 1.0 | 0.096 | 0.697 (0.669 to 0.726) |
| B2, tau 24 | 0.043 | 0.209 (0.187 to 0.234) |
| B3-48 | 0.034 | 0.099 (0.075 to 0.126) |
| B3-96 | 0.033 | 0.090 (0.067 to 0.115) |
| B4 | 0.034 | 0.096 (0.077 to 0.116) |

Paired on the wounded re-encounters, B3-48's error minus B3-96's is 0.009 (0.006 to 0.012). Neither is separated from B4:
B3-96 minus B4 is -0.006 (-0.013 to 0.002) and B3-48 minus B4 is 0.003 (-0.006 to 0.013).

**Recommendation.** The screen runs both B3-48 and B3-96, as the owner asked. 96 is the better-calibrated value on these
numbers, by a small margin, and stays the default. The choice for any later trained comparison is made on the screen:

1. If only one of the two passes all criteria in section e, take that one.
2. If both pass, take 48 only if its calibration error is lower than 96's with a paired 95 percent interval that excludes
   zero; otherwise take 96.
3. If neither passes, neither is trained, and the screen is not read as showing that the constant does not matter.

A large behavioural difference between 48 and 96 is unlikely, given the 0.015 difference in belief at the median gap.
B2 keeps tau 24; the owner's question was about 48 and 96.

## j. Option, not adopted: a confirmatory superiority claim for B4 over B0

As designed, B4 minus B0 is **secondary, unadjusted and not confirmatory**. To support a confirmatory claim, all of this
would have to be registered before launch:

- **Claim and outcome.** B4 reaches the win criterion with fewer training interactions than B0: log O3, B4 minus B0,
  below zero. Days survived cannot carry the claim, because it has no measured spread.
- **Family.** Holm over four contrasts at familywise alpha 0.05: B0 minus N0, B1 minus B0, B4 minus B1, B4 minus B0.
- **Direction.** Two-sided tests; superiority is claimed only if B4 minus B0 is rejected and negative.
- **Also needed.** A rule for runs that miss the criterion, fixed seed counts, and no adding of seeds after looking.

Power, seed-matched paired t-test, computed at the first Holm step (0.05/4), which is the cautious case. SD of a
difference 0.394 (from the single-run SD 0.278), conservative 0.45:

| | SD 0.394 | SD 0.45 |
| --- | --- | --- |
| Minimum detectable effect at 8 seeds, 80 percent power: log (ratio) | 0.60 (1.83) | 0.69 (1.99) |
| Power at ratio 1.5 with 8 seeds | 0.41 | 0.31 |
| Seeds per arm for 80 percent power at ratio 1.5 | 14 (6 extra) | 17 (9 extra) |
| Extra runs and hours, only B0 and B4 extended | 12 runs, 12.7 h | 18 runs, 28.1 h |
| Extra runs and hours, all four arms extended | 24 runs, 25.4 h | 36 runs, 56.2 h |

Hours use 1.06 h per run (expected) in the first column and 1.56 h (conservative) in the second. Extending only B0 and
B4 gives the other three contrasts their original 8 seeds, at a Holm level that is stricter than the three-contrast
Bonferroni of the approved design (their detectable ratio moves from 1.77 to about 1.83). That cost is part of the option.
A narrower alternative, a family holding B4 minus B0 alone, needs 10 seeds (12 conservative) but is only honest if it
replaces the claim structure above and is not chosen after seeing results.
