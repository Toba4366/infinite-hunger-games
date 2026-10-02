#!/bin/bash
# The default reward cell at the chosen discount, once: the baseline every reward sweep compares against.
# experiment 4 ran this cell seven times, once inside each sweep script; the sweep scripts now skip it unless
# RUN_BASELINE=1, and a launcher runs this script once before them. Same BASE as the sweeps; GAMMA, BUDGET,
# PATIENCE, WORKERS and SEEDS from the environment as in the sweep scripts.
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 \
  --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
GAMMA=${GAMMA:-0.995}
for seed in ${SEEDS:-0}; do
  python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
    --name baseline_s${seed} 2>&1
done
echo "BASELINE DONE"
