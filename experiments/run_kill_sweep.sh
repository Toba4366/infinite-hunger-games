#!/bin/bash
# Shared flags: the combat lessons, the cold-start settings from the sensitivity sweep, a 75-game tournament, and an
# extension capped by iterations only (BUDGET, default 1000: a screening budget; rerun the frontier at 3000).
# SEEDS lists the training seeds to repeat every configuration on (the trained policy is the replication unit).
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 \
  --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
GAMMA=${GAMMA:-0.995}
# The kill reward from 0 to 3 at the discount GAMMA. kill = 0 asks whether violence emerges instrumentally from
# the win objective alone; 3 approximates a Career phenotype (the brief: label it as such, not as the corrected
# objective). Judge by held-out win rate and the behaviour vector, never by training return.
# The default cell is skipped unless RUN_BASELINE=1: experiment 4 ran it seven times, once per sweep script;
# experiments/run_baseline.sh runs it once for all of them.
for seed in ${SEEDS:-0}; do
  for k in 0 0.25 0.5 1 2 3; do
    if [ "$k" = "1" ] && [ "${RUN_BASELINE:-0}" != "1" ]; then continue; fi
    python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
      --config reward.kill=$k --name kill_k${k}_s${seed} 2>&1
  done
done
echo "KILL SWEEP DONE"
