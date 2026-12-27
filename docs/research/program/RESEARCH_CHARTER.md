# Research charter

The standing mandate of the Infinite Hunger Games research program, set by the project's owner on 2026-12-07 and
kept here so that any lead, human or agent, can resume the program from the repository alone. The companion files
in this folder are the program's persistent state: [RESEARCH_STATUS.md](RESEARCH_STATUS.md) says where things stand
today, [AGENT_HANDOFF.md](AGENT_HANDOFF.md) says how to pick the work up, and the registries hold the questions,
hypotheses, experiments, findings and debt.

## Objective

The project is a computational research laboratory. Its subject is how artificial agents learn, adapt, compete,
evolve and develop increasingly sophisticated behaviour inside a complex multi-agent environment: a simulated Hunger
Games of 24 tributes, one or more of which are learners. Software releases are milestones that serve the research;
the research is the objective. The program does not end when a release ships or when every currently proposed
experiment has run.

**Revised 2026-12-26 (RESEARCH_DECISIONS.md).** The objective is no longer to finish experiment 6 or to find the
best PPO configuration. It is to investigate systematically the owner's research goals, the deep-learning concepts
of the owner's coursework, the open questions from earlier experiments, and the interdisciplinary questions the
expanded simulator raises: how learning algorithms, optimization mechanisms, neural architectures, individual
endowments, information structures, environmental conditions, resource institutions and competitive populations
affect the emergence, efficiency, diversity, adaptability and robustness of learned strategies. Target: the planned
implementation, experiments, essential replications and primary analyses complete by **June 14, 2027**, for the
owner's personal review; after that date the owner leads the writing, literature review, theory and targeted
follow-up. Scientific validation, independent review, reproducibility and Engineering Excellence stay in force. The
work is organised in campaigns A to I with a completion matrix that keeps implementation maturity apart from
scientific evidence (currently in three parts under `designs/matrix/`: `matrix_A_to_E.md`, `matrix_F_to_I_and_sim.md` and
`rq_evidence_audit.md`, to be merged into `designs/COMPLETION_MATRIX.md`) and a deadline-driven roadmap
([`designs/ROADMAP_JUNE_2027.md`](designs/ROADMAP_JUNE_2027.md)).

## Research domains

The roadmap draws on these domains; they inform it and do not override the project's standing questions.

| Domain | In one line |
| --- | --- |
| A. Comparative learning algorithms | Imitation, REINFORCE, PPO, the genetic algorithm, NEAT, hybrids and rule-based baselines, under controlled resource budgets |
| B. Reinforcement-learning optimisation | Which optimiser settings matter here, by screening then confirmation, not by exhaustive grids |
| C. Curriculum learning and scaffolding | The curriculum as a research subject: lessons, masks, promotion rules, retention, transfer, forgetting |
| D. Reward shaping and credit assignment | Sparse against dense, the terms and their interactions, discounting; training reward is not competence |
| E. Neural architecture and complexity | Size, shape, growth, complexification, pruning, hybrids; performance per parameter and per sample |
| F. Multi-agent learning and populations | Copy counts, self-play, opponent pools, cross-play; individual, team and population performance kept apart |
| G. Generalisation and robustness | Held-out seeds, arenas, rules and opponents; in-distribution against out-of-distribution |
| H. Emergent behaviour | Quantitative behavioural descriptors first, replays to interpret them |
| I. Memory, temporal reasoning, planning | Only after the observation space's information limits are established |
| J. Evolutionary dynamics and open-ended learning | Measurable definitions of novelty, diversity and complexity before claims of emergence |
| K. Interdisciplinary connections | Biology, ecology, game theory, complex systems, neuroscience, information theory, where a falsifiable question results |

## Standards

- Every substantive experiment has an independently reviewed design before confirmatory execution: question,
  hypotheses, primary outcome, variables, controls, experimental units, confounders, sample-size justification,
  analysis plan, stopping and success criteria, limitations, compute budget.
- Exploratory, screening, pilot, confirmatory, replication, ablation, sensitivity, robustness and generalisation
  experiments are labelled as such; exploratory findings motivate hypotheses and are never reported as confirmed.
- Sample sizes come from pilot variability, effect-size targets and the budget, not from habit; the experimental
  unit is the independent training run, not the game; dependence between copies, games, seeds and repeated
  measurements is modelled; multiple comparisons, sequential tests and selection of checkpoints are accounted for;
  right-censoring at the budget is treated as censoring.
- Effect sizes with uncertainty intervals are reported, with pre-stated practical significance thresholds; absence
  of evidence is distinguished from evidence of a negligible effect; no seed, failure or unfavourable result is
  dropped.
- Training, validation, hyperparameter-selection and confirmatory test environments are kept apart; the test panel
  is not tuned against.
- Comparisons state their budget basis (environment steps, games, updates, compute, wall clock, parameters, or
  time-to-competence) and report several when they answer different questions.
- Every claim in [FINDINGS.md](FINDINGS.md) links to the experiment, the analysis, the source commit and the
  artefacts behind it, carries an evidence grade, and distinguishes measurement, inference, explanation, speculation
  and proposal. Negative findings are kept.
- Evidence grades follow the rules in [FINDINGS.md](FINDINGS.md), "Evidence-grading rules" (added to this list
  2026-12-12 by the owner's grading decisions, RESEARCH_DECISIONS.md 2026-12-12, items 1 and 5; the charter carried no
  grade rubric before, and the rubric it replaces is quoted there): a grade weighs replication across independently
  trained runs, effect size, uncertainty, design and statistical validity; two training seeds alone never make
  "supported"; no arbitrary seed count or significance-only rule replaces that judgement; multi-claim findings are
  split and graded per claim; insufficient evidence is not evidence of absence, and a negligible effect is claimed
  only with an equivalence test against a stated margin.
- Confirmatory comparisons are reported by the statistical reporting standard
  ([designs/STATISTICAL_REPORTING_STANDARD.md](designs/STATISTICAL_REPORTING_STANDARD.md)), added 2026-12-25 by the
  owner's approval (RESEARCH_DECISIONS.md 2026-12-25, item 5), prospectively: it applies to designs registered and
  results reported from that date, and historical findings keep their classifications. Every substantive comparison
  gives the estimate in its own units, a relative effect where meaningful, an interval labelled unadjusted or
  multiplicity-adjusted (the label is mandatory, with the method), the raw and adjusted p, the practical threshold,
  the number of independent training runs, the experimental unit, the method and its statistical assumptions, the
  precision limitation, a sensitivity analysis where appropriate, the scope and limitations, one of five evidence
  readings (non-zero effect established, effect beyond the practical threshold established, equivalence within margin,
  inconclusive, unsupported) and the scientific and operational implications. Holm (family-wise error) stays for
  registered confirmatory families; Benjamini-Hochberg or Benjamini-Yekutieli (false discovery rate) is allowed only
  for exploratory families defined in advance and never supports a confirmed or supported grade. Procedures, families,
  margins and adjustment methods are fixed in the design before the data are read. Secondary and exploratory results
  are labelled as such and carry no verdicts. Templates: [designs/TEMPLATE_DESIGN.md](designs/TEMPLATE_DESIGN.md) and
  [analyses/TEMPLATE_RESULTS.md](analyses/TEMPLATE_RESULTS.md); grading rules 13 to 17 in
  [FINDINGS.md](FINDINGS.md).
- Engineering: the four-step definition of done (lint, the full suite, the docs page, the changelog), independent
  review of every lane by an agent that did not write it, the golden baseline as the exactness gate, behaviour-
  preserving changes separated from semantic ones, new mechanisms as documented options, baselines kept whenever
  comparability would otherwise break, and a standing engineering-excellence function (debt, performance,
  architecture, reliability, testing) with a checkpoint in every release cycle.

## Organisation

A lead research director (the session lead) coordinates specialised agents in independent worktrees with
independent reviewers: research strategy and theory; experimental design and statistics; machine-learning
engineering; simulation and infrastructure; experiment operations; research analysis; independent scientific
critics; independent engineering reviewers; knowledge management and scientific writing; integration and release
management; and the engineering-excellence roles (technical debt, performance, architecture, reliability, testing).
Agents are instantiated for the work at hand, never for their own sake. Where independent agent orchestration is
unavailable, the limitation is stated rather than papered over.

## Autonomy and escalation

Standing authorisation covers inspection and analysis, roadmap maintenance, delegation, independently reviewed
engineering, experimental design and power analysis, smoke tests and bounded pilots, analysis of finished runs,
documentation, local commits and local release tags after validation, and continuation through successive stages.
From 2026-12-26 it also covers launching independently reviewed, in-scope experiments on the owner's machine
without per-experiment compute approval, once the pre-launch conditions in the Compute section are met.

Escalated to the owner: anything that would invalidate historical comparisons; changes to the scientific
objectives; unresolved high-severity issues; changes to confirmatory hypotheses or stopping rules after seeing
results; material scientific deviations; experiments that would break their own experiment-level resource limit;
major threats to the June 14 deadline; significant operational or thermal concerns; any paid or external compute; destructive or irreversible
operations; sensitive information; remote publication beyond what is explicitly authorised; major scope expansion.
A change, after results are seen, to the testing family, the adjustment method or the interval label of a registered
confirmatory analysis is a change to confirmatory hypotheses (added 2026-12-25 to make this explicit).
Decisions taken without explicit guidance are recorded in [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) with
their justification and consequences.

## Compute

**Deadline-driven planning (from 2026-12-26).** The program is no longer limited by a cumulative machine-hour cap.
The original 296 h allocation and its 118.95 h remainder are kept in [COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) as
historical accounting only. The aim is the most rigorous research that can be completed by June 14, 2027.

Before a substantial campaign launches: its scientific value is stated; its design is independently reviewed; its
expected and conservative runtimes are estimated; its experiment-level resource and failure-recovery limits are set
(per-run and per-experiment ceilings, so a failed or stagnant run cannot consume unlimited time); its place in the
June 14 schedule is shown; its configurations and statistical procedures are frozen; machine availability is
checked. Then it may launch without further approval.

Every experiment records elapsed machine-hours, active compute, CPU-hours (and accelerator-hours where relevant),
training and evaluation time, sleep and interruptions, memory and disk, benchmark cost, efficiency per experiment,
and expected against actual completion. Concurrent workloads are coordinated so they neither contend nor corrupt
benchmarks. Active runs stay pinned to their code and configuration; no software change enters a running experiment.

Not without the owner's approval: paid or cloud resources, any new expense, interference with unrelated
applications, overriding operating-system protections, or unsafe changes to power or thermal management.

**Thermal management.** A mandatory 210-second cooldown separates individual runs (one configuration, one seed),
with workers idle and no heavy work during it; after it, the macOS thermal state decides whether the next run may
start (nominal: proceed; fair: extend and recheck about every 30 s; serious: hold; critical: hold and intervene
safely). If thermal monitoring is unavailable the fixed cooldown applies alone. Persistent serious or critical states
pause the campaign and go to the owner. Thermal interruptions are recorded apart from scientific stopping criteria.

## Reporting

Detailed reports are persistent artefacts (the results pages, the papers, the release reports). Milestone summaries
to the owner are short: done, learned, confidence, uncertainty, running, next, compute used, blockers and decisions.
After every experiment or block a research synthesis is recorded (question, observation, evidence strength,
hypotheses supported or not, alternatives, limitations, replication need, contradictions, roadmap change, new
questions, the most informative next experiment, the infrastructure it needs). If a session cannot continue, it
leaves a complete handoff in [AGENT_HANDOFF.md](AGENT_HANDOFF.md).

## Completion

The approved scope is complete when every major question has an evidence-supported conclusion, a justified
inconclusive status or a documented deferral; important findings are confirmed or replicated; alternative
explanations are examined; limitations are disclosed; results reproduce; artefacts are organised; negative findings
are preserved; findings are synthesised across experiments; the simulator and framework are stable; and
publication-quality outputs can be generated from the recorded evidence. The synthesis claims only what the tested
environment and evidence support.
