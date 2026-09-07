#!/bin/bash
# The third experiment: rewards and search, for the methods the lesson curriculum showed struggling.
#
# Block 1a, a far-sighted sparse reward: discount 0.995 instead of 0.98 (so the end of the game reaches early
# decisions) and a win bonus of 10 instead of 5 (so winning always beats surviving to the cutoff), with the two
# hunting lessons (a passive, then an aggressive opponent, passed on kills) before beat 1.
# Block 1b, the same plus the dense "approach" shaping term: shaped against sparse, everything else equal.
# Block 2, evolution with a fitness that is the lesson's own metric and a smaller search space: the GA and NEAT
# on the lessons with survival-weighted fitness, 16 hidden nodes, and more rounds per generation.
# Cold variants keep the settings the sensitivity sweep found for cold starts. The extension is capped by iterations
# only (3,000), because the lesson run lost hours of its wall-clock caps to machine stalls.
cd "$(dirname "$0")/.."
python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --config reward.discount=0.995 --config reward.win=10 \
  --games 75 --workers 6 --seed 0 --name rewards_farsighted 2>&1
python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --config reward.discount=0.995 --config reward.win=10 --config reward.approach=0.5 \
  --games 75 --workers 6 --seed 0 --name rewards_shaped 2>&1
python3 -u experiments/run_comparison.py --methods genetic,neat --curriculum lessons \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
  --cold-set genetic.kills_weight=0 --cold-set genetic.days_weight=3 --cold-set rounds_per_generation=3 \
  --config "neural.hidden_layers=(16,)" \
  --games 75 --workers 6 --seed 0 --name rewards_evolution 2>&1
echo "REWARDS DONE"
