#!/bin/bash
# Shared flags: the combat lessons, the cold-start settings from the sensitivity sweep, a 75-game tournament, and an
# extension capped by iterations only (BUDGET, default 1000: a screening budget; rerun the frontier at 3000).
# SEEDS lists the training seeds to repeat every configuration on (the trained policy is the replication unit).
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 \
  --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
# G1, the discount sweep: does a longer credit horizon turn the hider into a strategic survivor without any change
# to the reward weights? Half-lives: 13 ticks at 0.95 (a short-horizon control), 24 (one day) at 0.9715, 34 at 0.98,
# 69 at 0.99, 138 at 0.995, 277 at 0.9975, 324 at 0.9979 (a reward one day away keeps 95 percent of its value),
# 693 at 0.999.
for seed in ${SEEDS:-0}; do
  for g in 0.95 0.9715 0.98 0.99 0.995 0.9975 0.9979 0.999; do
    python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$g \
      --name horizon_g${g}_s${seed} 2>&1
  done
  # PPO's GAE lambda crossed with the two long horizons (0.95 is the default and is covered above).
  for lam in 0.98 0.99; do
    for g in 0.995 0.999; do
      python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$g \
        --cold-set ppo.gae_lambda=$lam --warm-set ppo.gae_lambda=$lam --name horizon_g${g}_lam${lam}_s${seed} 2>&1
    done
  done
done
echo "HORIZON DONE"
