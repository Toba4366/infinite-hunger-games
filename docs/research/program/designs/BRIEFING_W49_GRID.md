# Briefing: W49, the architecture-by-environment grid

Date: 2026-12-26. For the project owner. W49 stays provisionally in the roadmap and is not launched until you decide.

## Summary

- W49 is now a 3 x 2 grid: 3 network architectures by 2 environment versions, 4 seeds per cell, 24 runs, 25.4 h expected and 37.4 h conservative.
- The sources do not fix which architectures or environments exactly. Section 1 gives a proposal.
- Its stated purpose is the architecture-by-environment interaction. At 4 seeds that interaction is badly underpowered: it needs a ratio of about 2.3 (2.85 with multiplicity adjustment) for 80 percent power. Here "ratio for an interaction" means a ratio of ratios: exp of the difference of differences in log O3, (architecture A against the MLP in environment 2) divided by (A against the MLP in environment 1), for one of the two architecture contrasts, not an omnibus 3 x 2 test.
- Lead's recommendation, for you to decide: do not keep W49 as specified. Replace it with a conditional 8-run extension of W26, and present it as a screen.

## 1. Parameter combinations

### What the sources define

- Completion matrix row MX-S43 ([matrix_F_to_I_and_sim.md](matrix/matrix_F_to_I_and_sim.md)): "architectures x versions x 4 seeds; a 3 x 3 grid = 36 cells = about 38 h expected, 55 h conservative". Here "36 cells" means 36 runs (9 combinations x 4 seeds). Priority in the row is P3, with a reduced 3 x 2 grid.
- The reduced grid in the matrix notes: MLP, stacked MLP, and GRU or attention ("whichever passes its gates"), by default and noise-on, 4 seeds, 24 runs.
- [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md) section 12: 24 runs, 25.4 h and 37.4 h, stated as an assumption.

The third environment of the 3 x 3 version is not named anywhere I searched.

### Proposed specification (a proposal, not a recorded decision)

| Item | Value |
|---|---|
| Architecture A1 | Current MLP, hidden (64, 32) |
| Architecture A2 | Stacked-observation MLP, with the stack length W26 adopts |
| Architecture A3 | GRU or one attention block, the one that passes the W26 gate. Choose by a rule written before W26 results are read |
| Environment E1 | Default simulator, the same build as the W08 reference arm |
| Environment E2 | Simulator v2 with observation noise on (`perception_noise`, [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md)), in training and in evaluation, at one sigma fixed in advance |
| Fixed settings | S64 (64 games per update), lesson schedule, all other defaults of the W08 arm |
| Seeds | 4 per cell, the same 4 in every cell (for example 47 to 50) |
| Runs | 6 cells x 4 = 24 |

"Noise-on" is ambiguous in the sources. Noise as a property of the world (proposed here) is different from noise added to training inputs as a regulariser (matrix row B06, package W24). The two cannot share runs.

## 2. Scientific objectives

- Completion-matrix concept: MX-S43, "which architecture helps in which environment version, for mechanism". Its current evidence is "none, untested".
- The roadmap's old W49 row also cites S27 (opponent pools) and reduced RQ-064. That work moved to W63.
- I found no research question in [RESEARCH_QUESTIONS.yaml](../RESEARCH_QUESTIONS.yaml) that asks the architecture-by-environment question. The entries that name W49 (RQ-049 route-back, RQ-064 route-back, RQ-100 compute) were all about opponent pools. RQ-049, RQ-064 and RQ-100 now route to W63.

What each analysis could support, if effects are large enough:

| Analysis | Could support | Cannot support |
|---|---|---|
| Architecture main effect | One architecture reaches the criterion in fewer interactions, averaged over the two environments | That it is better in any particular environment; anything about other environments, sizes or settings |
| Environment main effect | Noise makes learning slower or faster, averaged over the three architectures | Which part of the architecture is responsible; effects of other noise levels |
| Interaction | The advantage of an architecture differs between the two environments | Mechanism on its own. The matrix asks for diagnostics (probes, ablations, representation similarity) as well, and those are not in the W49 hours |

A null result at this size is inconclusive. It is not evidence of no effect.

## 3. Statistical power

### Assumptions

- Primary outcome: log O3 (training learner interactions to the win criterion). The sources name no outcome for W49, so this is an assumption.
- Single-run standard deviation (SD) 0.278, from 6F ([EXP6G_MECHANISM_DESIGN.md](EXP6G_MECHANISM_DESIGN.md)). Conservative value 0.318, which is the 0.45 conservative difference SD divided by the square root of 2.
- The same SD in every cell, no gain from pairing seeds, no censored runs. All three are optimistic or untested: the SD was measured on the MLP in the default environment, and runs that never reach the criterion would distort O3.
- Two-way layout, residual degrees of freedom 6 x (n - 1) = 18 at n = 4.
- Multiplicity: a family of 5 tests (2 architecture contrasts against the MLP, 1 environment effect, 2 interaction contrasts), Bonferroni. This family is my proposal. Holm would do slightly better.
- Simulation: 200,000 draws per point. "MDE" is the smallest true effect detected with power 0.8.

### 4 seeds per cell (24 runs), natural log scale

| Contrast | Adjustment | 95% half-width, SD 0.278 (0.318) | MDE, SD 0.278 (0.318) | MDE as a ratio |
|---|---|---|---|---|
| Environment main effect | none | 0.238 (0.273) | 0.335 (0.385) | 1.40 (1.47) |
| Environment main effect | 5 tests | 0.327 (0.374) | 0.428 (0.490) | 1.53 (1.63) |
| Architecture, one pairwise contrast | none | 0.292 (0.334) | 0.411 (0.471) | 1.51 (1.60) |
| Architecture, one pairwise contrast | 5 tests | 0.400 (0.458) | 0.524 (0.600) | 1.69 (1.82) |
| Interaction, one 2 x 2 contrast | none | 0.584 (0.668) | 0.823 (0.944) | 2.28 (2.57) |
| Interaction, one 2 x 2 contrast | 5 tests | 0.800 (0.915) | 1.048 (1.199) | 2.85 (3.32) |

### Seeds per cell needed for power 0.8 (total runs in brackets), SD 0.278 / SD 0.318

| Contrast | Ratio 1.25, unadjusted | Ratio 1.25, 5 tests | Ratio 1.5, unadjusted | Ratio 1.5, 5 tests |
|---|---|---|---|---|
| Environment | 9 (54) / 11 (66) | 13 (78) / 17 (102) | 3 (18) / 4 (24) | 5 (30) / 6 (36) |
| Architecture | 13 (78) / 17 (102) | 19 (114) / 25 (150) | 5 (30) / 6 (36) | 7 (42) / 8 (48) |
| Interaction | 50 (300) / 65 (390) | 73 (438) / 96 (576) | 16 (96) / 20 (120) | 23 (138) / 30 (180) |

**The interaction is underpowered.** For scale, the 6F interaction on O3 was 0.42 in size. This grid would need about twice that to detect it unadjusted. Even the main effects do not reach a ratio of 1.25 at 4 seeds.

## 4. Overlap with other campaigns

| Package | Overlap | Can cells be shared? |
|---|---|---|
| W63, opponent pools (40 runs, 42.4 / 62.4 h) | None in the question. It took the pool half of the old W49. It also reuses W08 as its control | Only the W08 control. No treatment arm is shared |
| W08, S64 reference (8 runs, seeds 47 to 54) | It is the A1 x E1 cell | Yes, if seeds and simulator build match. Saves 4 runs, 4.2 / 6.2 h |
| W26, architecture core (36 runs, 74 / 109 h) | It trains A2 and A3 candidates, presumably in the default environment (inferred; arm list not checked in a design file) | Likely yes for A2 x E1 and A3 x E1. The roadmap notes that a changed observation size makes the S64 comparison arm different, so check this first |
| W44 and W58, further architectures | Same family, different architectures | No cells needed by the grid |
| W21 (initialisers), W22 (width and depth) | Vary the MLP, not the environment | No |
| W24, regularisation (includes observation noise) | MLP with noise as a training regulariser | No, unless the grid's E2 is redefined to match, which would change the question |
| W50, recipe replication under v2 (37.4 h conservative) | Same v2 environment versions, MLP only as far as the sources say | Possibly the A1 x E2 cell, if the version, sigma and seeds are fixed together |

Where W08 and W26 cells can be reused, only the three noise-on cells are new: 12 runs. A reused cell with 8 seeds beside new cells with 4 makes the design unbalanced and adds little power, because the new cells limit it.

## 5. Keeping or dropping W49

### Cost

- Listed: 24 runs at 1.06 / 1.56 h each, 25.4 / 37.4 h.
- The flat price is doubtful. The matrix says equal cell cost is "not true for recurrent nets". W26 averages 2.06 / 3.03 h per run. If A2 and A3 cost that much, the grid is about 41 / 61 h. This is an estimate, not a measurement.

### Effect on capacity (conservative capacity 1,632 h)

| Reading | P1 hours, expected / conservative | P0 + P1 conservative | Over capacity by |
|---|---|---|---|
| Keep (additive base case) | 616.5 / 921.4 | 1,986.3 | 354.3 h |
| Drop | 591.1 / 884.0 | 1,948.9 | 316.9 h |

Dropping W49 does not close the overrun. In the roadmap's P1 ordering it sits inside the room that fits, so dropping it mainly frees 37.4 h for the next packages in line. Lane-days are assumed unchanged (the engineering is inside E08 and E12).

### What loses evidence

- MX-S43 stays untested, so no claim about which architecture helps in which environment. MX-S43 to S45 allow interaction claims only from a factorial layout, so W26 and W50 run separately cannot stand in for it.
- No registered research question loses evidence, as far as my search found. Opponent-pool questions are unaffected: they are in W63.

### Housekeeping if W49 changes or is dropped

- W61 lists W49 as a dependency. It should depend on W63.
- RQ-049, RQ-064 and RQ-100 now route to W63; no change is needed there.
- The roadmap's dependency figure and P1 ordering table still describe the old pool-and-grid W49 (62.0 h).

### Cheaper variants

| Variant | New runs | Hours, expected / conservative | Main effect MDE ratio, 3 tests, SD 0.278 | Interaction MDE ratio |
|---|---|---|---|---|
| 3 x 2 as listed | 24 | 25.4 / 37.4 (about 41 / 61 at W26 prices) | 1.53 to 1.69 (5 tests) | 2.85 (5 tests) |
| 3 x 2 reusing W08 and W26 default cells | 12 | about 21 / 31 (MLP cells at the flat 1.06 / 1.56 h, other architectures at the W26 price 2.06 / 3.03 h) | as above | as above |
| 2 x 2 (MLP and one other), 4 seeds, all new | 16 | about 25 / 37 (MLP at the flat price, the other architecture at the W26 price) | 1.67 | 2.78 |
| 2 x 2 reusing default cells | 8 | about 12 / 18 (MLP at the flat price, the other architecture at the W26 price; all 8 at W26 rates would be 16.5 / 24.2) | 1.67 | 2.78 |
| 2 x 2, 8 seeds, all new | 32 | about 50 / 73 at W26 prices | 1.40 | 1.96 |

No variant gives a sensitive interaction test within the hours of W49. The 2 x 2 preserves the main question (does the better architecture stay better when observations are noisy) only for large effects.

## Lead's recommendation (for the owner to decide)

1. Do not keep the 24-run W49 as a confirmatory package. It cannot answer the question it exists for.
2. Replace it with a conditional extension: after W26, run the MLP and the W26 winner with noise on, 4 seeds each (8 runs, about 12 / 18 h with the MLP at the flat price and the other architecture at the W26 price; 16.5 / 24.2 h if all 8 cost W26 rates), against reused default-environment runs.
3. Run it only if W26 shows an architecture advantage and the v2 noise environment is ready before the May 15 design cutoff.
4. Report it as an exploratory screen. A large loss of the advantage would be visible; a modest one would not.

If you want a firm interaction claim instead, budget about 96 runs for a ratio of 1.5 (unadjusted, 3 x 2, single-run SD 0.278); with adjustment over five tests 138, with SD 0.318 120, with both 180. That does not fit in the current plan.

## Not checked

- W26's arm list and seeds, so the reuse of its cells is unconfirmed.
- Whether W50 or W08 will run on a simulator build that matches the grid's E1 and E2.
- The standard deviation of O3 for recurrent or attention networks, or in a noisy environment. No measurement exists in the sources.

*Fact cross-checked 2026-12-26: power figures recomputed independently by simulation (200,000 draws) and confirmed within 0.01 on the ratio scale; four fixes applied (interaction-ratio definition, one sample size, pricing basis, assumptions of the 96-run figure).*
