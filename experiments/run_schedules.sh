#!/bin/bash
# Shared flags: the combat lessons, the cold-start settings from the sensitivity sweep, a 75-game tournament, and an
# extension capped by iterations only (BUDGET, default 1000: a screening budget; rerun the frontier at 3000).
# SEEDS lists the training seeds to repeat every configuration on (the trained policy is the replication unit).
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 \
  --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
# G4, game-phase schedules against arena pressure. Block 1: survival that decays with the alive fraction (0, 1, 2)
# crossed with an endgame kill bonus (0, 2). Block 2: the same tribute reward under a more impatient gamemaker
# (a shorter quiet period, a faster circle), to ask whether boring play is better cured by changing what the
# tribute wants or by changing the world it wants it in.
GAMMA=${GAMMA:-0.995}
# The default cell is skipped unless RUN_BASELINE=1: experiment 4 ran it seven times, once per sweep script;
# experiments/run_baseline.sh runs it once for all of them.
for seed in ${SEEDS:-0}; do
  for d in 0 1 2; do
    for k in 0 2; do
      if [ "$d" = "0" ] && [ "$k" = "0" ] && [ "${RUN_BASELINE:-0}" != "1" ]; then continue; fi
      python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
        --config reward.survive_decay=$d --config reward.kill_endgame=$k --name schedule_decay${d}_kill${k}_s${seed} 2>&1
    done
  done
  for q in 1.0 0.5; do
    for days in 6.0 3.0; do
      if [ "$q" = "1.0" ] && [ "$days" = "6.0" ] && [ "${RUN_BASELINE:-0}" != "1" ]; then continue; fi
      python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
        --config quiet_days_before_intervention=$q --config intervention_days=$days \
        --name gamemaker_q${q}_d${days}_s${seed} 2>&1
    done
  done
done
echo "SCHEDULES DONE"
