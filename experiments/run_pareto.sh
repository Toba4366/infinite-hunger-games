#!/bin/bash
# Shared flags: the combat lessons, the cold-start settings from the sensitivity sweep, a 75-game tournament, and an
# extension capped by iterations only (BUDGET, default 1000: a screening budget; rerun the frontier at 3000).
# SEEDS lists the training seeds to repeat every configuration on (the trained policy is the replication unit).
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 \
  --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
# G3, the survival-against-victory frontier: the survival tick crossed with the win bonus, at GAMMA. Every policy
# is then plotted by tournament win rate, survival and kills; the interesting result is where evasion turns into
# selective aggression and where selective aggression turns reckless.
GAMMA=${GAMMA:-0.995}
# The default cell is skipped unless RUN_BASELINE=1: experiment 4 ran it seven times, once per sweep script;
# experiments/run_baseline.sh runs it once for all of them.
for seed in ${SEEDS:-0}; do
  for s in 0 0.001 0.003 0.01; do
    for w in 5 10 20; do
      if [ "$s" = "0.01" ] && [ "$w" = "5" ] && [ "${RUN_BASELINE:-0}" != "1" ]; then continue; fi
      python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
        --config reward.survive_tick=$s --config reward.win=$w --name pareto_s${s}_w${w}_s${seed} 2>&1
    done
  done
done
echo "PARETO DONE"
