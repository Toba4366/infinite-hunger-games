# Individual competence against population competence: outline

Status: **outline only, internal, 2026-12-25. Not for submission or publication without the owner's authorisation.**
No novelty claim; any novelty is to be assessed after a full literature review. Working title (provisional): "Does a
champion's solo win rate predict how its copies fare as a population? Evaluating shared-policy learners in a
24-player competitive game."

## 1. Question

The project measures two things for a trained policy. The solo tournament puts one copy in a field of 23 voting-brain
opponents (chance 1 in 24, about 3.1 wins of 75). The population tournament puts six copies in a field of 24 (chance
0.25 for the copies as a group). Does one predict the other, and which one says more about the learner?

## 2. What the project already has (sources, all internal)

- Population rate columns in the experiment pages: for 6D, d_control 0.260, d_kl 0.167, d_sched 0.268, d_both 0.218
  (analyses/EXP6D_RESULTS.md section 1.1); for 6F stage 1, C64 0.180, C128 0.290, S64 0.215, S128 0.237
  (analyses/EXP6F_RESULTS.md section 2.3). These are one-sample references against 0.25, not tests of a lever.
- The observation that the six-copy design is shared-policy population training, not an individual's win rate:
  LITERATURE_REVIEW.md section 1.3, item 9 (cites an earlier internal paper, P5).
- Behaviour descriptors and solo-against-population plots: analyses/RETRO_BEHAVIOUR.md and
  analyses/figures/behaviour_solo_vs_population.png.
- The 7D team-capture result (F-081): team structure and capture rate for champions; the confirmatory comparison was
  inconclusive.
- The chance-benchmark designs: designs/CHANCE_BENCHMARKS.md and designs/ERRATUM_POPULATION_CHANCE.md (an erratum
  about the population chance level; read before quoting any population number).
- The champion payoff matrix (owner's item 10) and an independent fresh-panel evaluation of the six-copy champion
  (63 of 150), which must account for the winner's curse (a selected maximum overstates its true value).

## 3. Proposed structure

1. Introduction: two readings of "competence" in a multi-agent game; why the distinction matters for any claim about a
   training method.
2. Related work (to be assessed after a full literature review): self-play and population-based training, league
   training and rating systems (Bradley-Terry, Elo, TrueSkill, Nash averaging, as recorded in
   LITERATURE_REVIEW_ADDENDUM.md), shared-policy multi-agent learning, evaluation of agents against populations.
3. Definitions: solo win rate, population (team) rate, capture rate, with each chance level derived and checked
   against the erratum.
4. Methods: the tournaments; the clustering issue (games within a run are not independent units; the run is the unit);
   cluster-robust and design-effect adjustments for pooled tests (addendum, Kish and cluster-robust references).
5. Retrospective analysis (exploratory): correlation of solo and population rates across runs, within and between
   experiments; descriptors that predict each.
6. Prospective evaluation: a fresh-seed panel, champions fixed before it is drawn, a payoff matrix between champions,
   reporting the winner's-curse correction.
7. Limits: one game, six copies by design, voting-brain opponents.

## 4. Evidence that does not exist yet

- A fresh-panel evaluation of selected champions, with the selection fixed beforehand.
- The champion payoff matrix.
- A pre-registered test of the solo-to-population relationship. Current pages treat population rates only as
  descriptive references.

## 5. Claims this paper could never make from current data

That a training method improves population competence. In 6D and 6F stage 1 the population rates are four unadjusted
references per experiment and carry no verdict.

## 6. Provenance table (to fill when drafting)

| Item | Source or script | Status |
| --- | --- | --- |
| Solo and population rates by cell | results/exp6f_analysis/an_corrected/cells.csv; 6D summary | exists (results/ is git-ignored) |
| Behaviour descriptors | analyses/scripts/retro_behaviour/ | exists, exploratory |
| Champion payoff matrix | to be designed | not started |
| Fresh-panel evaluation | to be designed; needs authorisation | not started |
