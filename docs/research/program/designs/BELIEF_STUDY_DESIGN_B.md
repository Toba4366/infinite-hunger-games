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
- Minimum detectable effect (the smallest true effect found 80 percent of the time) on log O3 (training interactions
  to the win criterion): log 0.57, ratio about 1.77; conservative log 0.65, ratio 1.92.
- Primary outcome: days survived per game. It has no measured between-run spread, so the figures above are not a power
  statement for it.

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
| B3, Time-dependent optimistic prior (4.3); arm "D" | B3, Deterioration | Perceives as B0, remembers as B2, lowers a reading below 0.5 as `h exp(-dt / tau_b)` and keeps any other, and uses the separate prior. | RQ-121 | H-146 | Scripted screen only | Deferred to scripted screening, retained |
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
| Screen B2, B3, B4 (scripted) | 0.10 | 192 | **varies**; N-full | `k_averse` = 0 |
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

**Setup.** Six focal tributes use `BeliefVotingBrain` with the rule under test; `k_averse` = 0. Two opponent mixes for
the other 18: all v1 voting; 9 v1 voting and 9 random. 2,000 game seeds per mix, the same seeds for every rule, from a
bank not used for any pilot or tuning. The unit is the game. Comparisons: B2 minus B4 and B3 minus B4 (later, B5 to B8
minus B4).

**Outcomes.** (1) Days survived, mean of the focal tributes. (2) Pursuit share: among focal decisions about an opponent
last read below 0.5 health and now out of sight, the share that move toward it. Games with no such decision are left out
of outcome 2, and their number is reported.

**A comparison is promoted only if all hold:**

1. **Size.** The paired-difference interval lies entirely beyond the practical threshold, above +T or below -T. T is
   0.25 days for outcome 1 and 0.05 (5 percentage points) for outcome 2. With two comparisons and two outcomes, each
   interval is 98.75 percent (Bonferroni over four). An interval that only excludes zero is not enough.
2. **Consistency.** The same outcome passes with the same sign in both opponent mixes.
3. **Usable in training.** Design B's usability check has passed: zeroing the belief inputs changes the action
   distribution of at least one trained B1 or B4 policy.
4. **Cost ceiling.** The screen uses at most 4 machine hours (estimate of need: about 2 h, not measured). Promotion adds
   at most two arms of 8 seeds: 16 runs, 17.0 h expected, 25.0 h conservative. If more comparisons pass, they are ranked
   by how far the interval's nearer end lies beyond T, in units of T.

A promoted comparison needs its own registered design before launch. For B2 or B3 it must say how it handles
invertibility, since the policy can recover the last reading from the mean and the time since seen.

**A null or failed screen is not evidence that a trained policy would not differ.** The objective stays open. The owner
may order a trained comparison anyway, with the reason recorded before launch.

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
| 8. Death timing | Kill an unseen tribute | the record slots are unchanged; public inputs may change at once |

**Risk-neutral baseline:** `k_averse` = 0 in every arm and screen; positive means risk-averse.

## g. Inconsistencies found, to settle before launch

1. `tau_b`, the B3 time constant: spec 10 gives 48 ticks (range 12 to 192); the briefing and decisions page give 96
   (24 to 384). This affects the B3 screen.
2. Spec 4.2 calls correlated noise "candidate belief-model item 5"; in the table of 4.3 it is B6.
3. Spec 4.3 gives B1 "uncertainty maximal"; the briefing uses the shared variance rule.
4. Spec 13 question 5 suggests B0, B1, B2, B4 for M2; spec 21 and the owner's decision put B0 to B4 in M2.
5. H-146 and the outcome "attack rate on opponents out of sight": the scripted brain attacks only visible targets.
6. H-145 as amended compares B1 or B4 with B0, but B4 against B0 is not one of the three contrasts. It is recorded as a
   secondary, unadjusted estimate.
7. The briefing's note says tests 1 to 3 cannot see a true-health leak through a visible target. So the negative control
   of test 5 must leak unseen state to fail them, and test 7 has no negative control of its own. Adding one is proposed.
