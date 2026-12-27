# W49 conditional screen: recurrence by observation noise

Date: 2026-12-26. Status: design proposal for review. Nothing is launched by this page.

It replaces the 24-run W49 grid with the owner-approved conditional 8-run screen after W26. The source of the variance
and price figures is [BRIEFING_W49_GRID.md](BRIEFING_W49_GRID.md).

Terms. A **screen** is a small exploratory study that looks for large effects and supports no confirmatory claim.
A **cell** is one architecture in one environment. **O3** is the training learner interactions needed to reach the win
criterion (fewer is better), censored as in 6F. An **interaction** here means that the effect of the architecture
differs between the two environments. **SD** is the standard deviation of log O3 across training runs.

## 1. Eligibility trigger (outcome-independent)

The owner removed the earlier prerequisite that W26 show an architecture advantage (RESEARCH_DECISIONS.md, 2026-12-26,
end of day, item 5). The screen is eligible when all of the following hold. None of them reads O3, a win rate, a count of
censored runs, or any comparison between architectures.

1. **W26 has completed its registered runs** for A0 and A1 on seeds 47 to 50. Each run ended under its registered
   stopping rule. Manifests and integrity checks are reviewed. The review of completeness does not depend on the direction
   or size of any result.
2. **The recurrent architecture passed its implementation gates** (correctness and determinism) **and its
   behaviour-neutrality gate** (with the new code switched off, stored outputs of the existing architecture are unchanged).
3. **Perception noise** (section 3) is implemented, reviewed, merged and validated (its leak, determinism and flag-off
   tests pass) by the May 15 design cutoff.
4. **Same backend and observation layout** as the reused cells. The noise-on runs use the autodiff backend, number
   precision, observation layout and legal actions of the W26 runs, and the other reuse conditions of section 4 hold.
   If condition 4 fails, the fresh-seed layout of section 5 is used instead, with all four cells on one backend and layout.
5. **A launch slot exists** by May 31 in the registered P1 order. This is a calendar condition, not a result.

The lead records each condition as met or not met before any noise-on result exists. If condition 1, 2, 3 or 5 fails, the
screen does not run. The record then says "not run", names the failed condition and sets a review date. That is not
evidence about the interaction.

Why no advantage condition: selecting on a large observed default-environment advantage inflates that advantage (the
winner's curse), and reusing those runs would then bias the interaction towards "the advantage shrinks under noise". It
would also skip the case in which recurrence helps only once observations are noisy.

## 2. Architecture selection, fixed now

- **A0:** the memoryless MLP, hidden (64, 32).
- **A1:** the GRU (gated recurrent unit, a network that carries a hidden state from tick to tick).
- Fallback, used only if W26 never built a GRU that passed its gates: the stacked-observation MLP (it sees the last k
  observations). The result is then labelled a test of short history, not of recurrence. The choice between the two
  depends on whether the GRU was built and passed its gates, never on its O3 or win rate.
- A0 and A1 receive the same observation vector and legal actions.
- W26's best-scoring architecture is not selected, and an entity-attention block is not substituted.

If someone later selects the architecture from W26 results, or conditions the screen on any W26 result, then:

- the runs used to select are not used in any estimate;
- both environments are run on fresh seeds (a holdout), which is 16 new runs and needs new owner approval;
- the write-up states that the selected architecture's earlier advantage is likely overstated.

## 3. Environmental variation

One factor: noise on the reported health of visible opponents (`perception_noise` in
[SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) section 4.2).

| Setting | E0 (noise off) | E1 (noise on) |
|---|---|---|
| `perception_noise` | off | on |
| sigma_0 | not used | 0.30 |
| Correlation between ticks, rho | not used | 0 |
| Intelligence term z_I | not used | 0 |
| `belief_update`, `entity_records` | off | off |

- **Why this factor.** It hides information that a memory can recover: with independent errors, averaging successive
  reports of a persistent quantity reduces the error. A memoryless network cannot do that.
- **Why 0.30.** It is the top of the specification's proposed range, chosen to give the screen the largest dose. It is
  not the 0.10 held fixed in the RQ-120 core, so the two results are not directly comparable. The sigma formula still
  grows with distance.
- **Why records and belief updating are off.** A hand-written record would give the MLP a memory.
- Noise applies in training, validation and final evaluation. It applies to the learner's observation only, so the
  scripted opponents behave as in E0. The specification does not yet say who receives noise; this needs an engineering
  decision before the flag is built.
- **Limit of the manipulation.** Only health, and the threat value computed from it, is noised. A small result may mean
  the manipulation is weak.

## 4. Matched controls

The same in all four cells: seeds 47 to 50; games per update (S64, 64); lesson schedule and curriculum; interaction and
iteration caps; win criterion; opponent pool; evaluation bank; autodiff backend and number precision; all other
settings. The only differences are the architecture and the noise flag.

Reuse of W26 default-environment runs is valid only if all of these hold:

- W26 ran both A0 and A1 on seeds 47 to 50 with the settings above;
- both came from the same backend. A W08 NumPy MLP run is not a control for a Torch GRU run;
- the noise-on runs use the same frozen commit. A later commit is acceptable only if, with the flag off, it reproduces
  one stored default run of each architecture exactly (2 extra runs, not in the 8).

Each noise-on run uses one frozen commit, recorded in its manifest.

## 5. Cells and seeds

**Planned layout (reuse valid): 8 new runs, 8 reused.**

| Cell | Seeds | Status |
|---|---|---|
| MLP, noise off | 47, 48, 49, 50 | reused from W26 (or W08 if it meets section 4) |
| GRU, noise off | 47, 48, 49, 50 | reused from W26 |
| MLP, noise on | 47, 48, 49, 50 | new |
| GRU, noise on | 47, 48, 49, 50 | new |

This requirement on seeds and backend must be written into the W26 design before W26 launches.

**Fallback (reuse not valid): 8 new runs, none reused.** 2 architectures by 2 environments by 2 seeds (55 and 56, to be
checked as unused at freeze time). It is much weaker (section 6). The fallback is chosen on validity, before any
noise-on result exists.

## 6. Interaction contrast and detectable effect

With G for GRU, M for MLP, N for noise on, D for default, and s a seed:

```
d_s = [log O3(G,N,s) - log O3(M,N,s)] - [log O3(G,D,s) - log O3(M,D,s)]
d_bar = mean of d_s over seeds
interaction ratio = exp(d_bar)
```

A ratio below 1 means the GRU needs relatively fewer interactions, against the MLP, under noise than without it.
A ratio above 1 means the opposite. The two simple effects (GRU against MLP within each environment) are reported
beside it.

Arithmetic, taking cells as independent (no gain from pairing seeds), a two-sided 5 percent test and 80 percent power.
The **MDE** (minimum detectable effect) is the smallest true effect detected with that power.

- SE(d_bar) = sqrt(4 x SD^2 / n) = 2 x SD / sqrt(n), with n seeds per cell.
- Degrees of freedom = 4 x (n - 1).
- MDE values are from simulation (400,000 draws) of the t test.

| Layout | SD | SE | df | 95% half-width (log) | MDE (log) | MDE (ratio) |
|---|---|---|---|---|---|---|
| n = 4 (planned) | 0.278 | 0.278 | 12 | 2.18 x 0.278 = 0.61 | 0.85 | 2.34 |
| n = 4 (planned) | 0.318 | 0.318 | 12 | 2.18 x 0.318 = 0.69 | 0.97 | 2.64 |
| n = 2 (fallback) | 0.278 | 0.393 | 4 | 2.78 x 0.393 = 1.09 | 1.48 | 4.40 |
| n = 2 (fallback) | 0.318 | 0.450 | 4 | 2.78 x 0.450 = 1.25 | 1.69 | 5.43 |

SD 0.278 is the 6F single-run value (difference SD 0.394). SD 0.318 is 0.45 divided by sqrt(2). Both were measured on
the MLP in the default environment. The SD for a GRU or under noise is unmeasured. For scale, the 6F O3 interaction
was 0.42 on the log scale, half of the planned MDE.

### 6.1 Dependence on W26

The screen is **not an independent replication** of W26, of its architecture comparison, or of anything else, and is never
described as one.

- **Shared data.** In the planned layout the noise-off cells are W26's own runs: the same seeds (47 to 50), the same cells
  and the same observations. They add no new information about the default environment.
- **Shared errors.** The noise-off difference `log O3(G,D,s) - log O3(M,D,s)` is both W26's main-effect estimate on these
  seeds and the term subtracted in `d_s`. A chance error in it enters the two estimates with opposite signs. If the
  noise-on and noise-off differences are independent with equal variance V, then Var(d) = 2V, the covariance of d with the
  noise-off difference is -V, and their correlation is -V / sqrt(2V x V) = -0.71. A GRU that looks unusually good in W26 by
  chance makes the screen look, by the same chance, as if its advantage shrinks under noise. If W26 uses more seeds than
  these four in its own estimate, the correlation is smaller.
- **Time confounding.** The noise-off runs are older than the noise-on runs, so any change in code or machine is mixed with
  the noise factor. The commit rule of section 4 limits this and does not remove it.
- **How the analysis accounts for it.** The contrast is paired by seed, as `d_s` above. The noise-off difference, the
  noise-on difference and `d_s` are reported together for every seed. The write-up states that the noise-off values are
  W26's. W26's main effect and this interaction are never counted as two independent pieces of evidence: they are not
  pooled, not combined in a meta-analysis, and neither is said to corroborate the other. A confirmatory study (section 8)
  uses fresh seeds in all four cells.

The fresh-seed fallback does not share observations with W26. It is still the same question on the same code, and it is
not described as a replication either.

## 7. Outcomes (all exploratory)

- **Primary:** the interaction ratio on O3, with 80 and 95 percent intervals and every per-seed value.
- **Censoring:** as in 6F, a run that does not reach the criterion takes the capped value and is marked censored. If any
  cell has 2 or more censored runs of 4, the ratio is reported as unreliable or as a bound, not as an estimate.
- **Secondary:** the two simple effects; the noise main effect; held-out win rate on the fresh bank at the end of
  training, and its interaction; runs reaching the criterion per cell; wall-clock time and parameter count.

No p value from this screen is used to claim an effect.

## 8. Escalation to a confirmatory study

Fixed now. A confirmatory study is proposed to the owner if both hold:

1. **Estimate:** |d_bar| >= log 1.5 = 0.405 (ratio at least 1.5, or at most 0.67).
2. **Interval:** the 80 percent interval for d_bar excludes 0.

Operating behaviour at n = 4 from simulation, SD 0.278 (0.318):

| True interaction ratio | Probability of escalating |
|---|---|
| 1 (none) | 0.13 (0.16) |
| 1.5 | 0.48 (0.45) |
| 2.0 | 0.83 (0.77) |

So a real ratio of 1.5 is missed about half the time.

The confirmatory study:

- uses fresh seeds in all four cells. The screen runs are a holdout and are not pooled with it;
- is powered for a ratio of 1.5, not for the screen's estimate (which is likely overstated after passing a threshold);
- takes SD as the larger of 0.278 and the screen's pooled SD;
- has one primary test, the interaction. For a 2 x 2 design that is 16 seeds per cell (64 runs) at SD 0.278 and 20
  (80 runs) at SD 0.318;
- if it returns to the 3 x 2 design, needs the briefing's 96 to 180 runs.

Other triggers for review without escalation: a cell with 2 or more censored runs, or an observed SD above 0.45.

## 9. Interpretation rule

If the escalation criteria are not met, the write-up must use this wording, with the numbers filled in:

> This screen was inconclusive. The estimated interaction ratio was X (95 percent interval L to U; n = 4 runs per cell).
> The design could detect a ratio of about 2.3 to 2.6 with 80 percent power. It does not show that architecture and
> environment do not interact, and smaller interactions remain untested.

The words "no interaction", "no effect" and "architecture does not matter" are not used. Equivalence is not claimed. A
result that meets the criteria is written as "a candidate interaction for confirmation".

## 10. Research questions preserved

| Concept | RQ ids | What this screen tests | Where the rest stays |
|---|---|---|---|
| Partial observability | RQ-120, RQ-093 | Partly: one noised quantity, visible opponents only | RQ-120 core (unseen opponents, belief rules); W26 information gate (MX-F27) |
| Memory | RQ-093, RQ-105 | Partly: a GRU against no memory | W26 (stacking, information gate); RQ-105 (location memory) |
| Recurrence | RQ-093 | Partly: GRU only | W26; W58 (RNN, LSTM) |
| Attention | RQ-093 (entity attention only) | Not at all | W26; W58 (temporal attention) |
| Observation noise | RQ-091 (noise as a regulariser), RQ-120 (perception accuracy, studied separately) | Partly: one level of world noise | W24; RQ-120 separate accuracy studies |
| Environmental generalization | RQ-118, RQ-065 (co-player fields), RQ-017 (lesson variants) | Not at all: training and evaluation share the environment | W04 and MX-S44 panels; RQ-118; RQ-065 |

Questions registered on 2026-12-26 for concepts that had none:

- RQ-124: the architecture-by-environment interaction itself (MX-S43);
- RQ-125: world noise against agent memory;
- RQ-126: temporal attention over past observations (matrix row MX-F19);
- RQ-127: environmental generalisation to held-out arenas and settings (MX-S44).

Observation noise as a property of the world is only partly covered, by RQ-124 and RQ-125.

## 11. Cost

| Basis, 8 new runs | Expected | Conservative |
|---|---|---|
| Flat S64 price (1.06 / 1.56 h per run) | 8.5 h | 12.5 h |
| 4 MLP runs at the flat price, 4 GRU runs at the W26 average (2.06 / 3.03 h) | 12.5 h | 18.4 h |
| All 8 at the W26 average | 16.5 h | 24.2 h |

Plan with the last row. The W26 average is not a measured GRU price, and the cost of noise is unmeasured. A commit gate
(section 4) adds 2 default runs, about 3.1 / 4.6 h at one MLP and one GRU price.

A 2 x 2 confirmatory study of 64 to 80 runs, half MLP and half GRU, is about 100 to 125 h expected and 147 to 184 h
conservative. That is not in the current plan.
