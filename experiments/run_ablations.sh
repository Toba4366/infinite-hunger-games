#!/bin/bash
# Shared flags: the combat lessons, the cold-start settings from the sensitivity sweep, a 75-game tournament, and an
# extension capped by iterations only (BUDGET, default 1000: a screening budget; rerun the frontier at 3000).
# SEEDS lists the training seeds to repeat every configuration on (the trained policy is the replication unit).
cd "$(dirname "$0")/.."
BASE="--methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 \
  --lesson-patience ${PATIENCE:-1000} --extend-iterations ${BUDGET:-1000} --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 \
  --cold-set reinforce.learning_rate=3e-3 --games 75 --workers ${WORKERS:-6}"
# G2, one reward term at a time removed, at the discount G1 chose (GAMMA), plus potential shaping in place of the
# need-gain heuristic. The question for each: does the learner still learn the skill that term was meant to teach?
GAMMA=${GAMMA:-0.995}
# The default cell is skipped unless RUN_BASELINE=1: experiment 4 ran it seven times, once per sweep script;
# experiments/run_baseline.sh runs it once for all of them.
for seed in ${SEEDS:-0}; do
  for spec in "baseline:" "no_survive:reward.survive_tick=0" "no_kill:reward.kill=0" "no_placement:reward.placement=0" \
              "no_damage:reward.damage_taken=0" "no_death:reward.death=0" "no_need_gain:reward.need_gain=0"; do
    name=${spec%%:*}
    override=${spec#*:}
    if [ "$name" = "baseline" ] && [ "${RUN_BASELINE:-0}" != "1" ]; then continue; fi
    extra=""
    if [ -n "$override" ]; then extra="--config $override"; fi
    python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA $extra \
      --name ablation_${name}_s${seed} 2>&1
  done
  # Potential-based shaping on the bars instead of the need-gain heuristic (policy-invariant dense feedback).
  python3 -u experiments/run_comparison.py $BASE --seed $seed --config reward.discount=$GAMMA \
    --config reward.need_gain=0 --config reward.potential_thirst=0.5 --config reward.potential_hunger=0.5 \
    --config reward.potential_health=1.0 --name ablation_potential_s${seed} 2>&1
done
echo "ABLATIONS DONE"
