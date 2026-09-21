#!/bin/bash
# Experiment 4, the follow-up: the blocks run_growth.sh never ran. Its shared settings named a REINFORCE learning
# rate and two policy-gradient batch settings, and run_comparison.py refuses a run whose per-side settings name a
# method that is not in it, so growth_masked (PPO only), the three evolution blocks (no policy-gradient method) and
# the eight PPO-only lambda crossings of block 5 each stopped after one line. This script runs exactly those, with
# settings that fit each block's methods, at the same caps, seeds and patience. Log: results/growth_followup_log.txt,
# ends with FOLLOWUP DONE. Start it the same way as run_growth.sh, with the sleep guard bound to this script:
#   nohup bash experiments/run_growth_followup.sh > results/growth_followup_log.txt 2>&1 &  caffeinate -s -i -w $! &
cd "$(dirname "$0")/.."
SEED=${SEED:-0}
SEEDS_HORIZON=${SEEDS_HORIZON:-"0 1"}
WORKERS=${WORKERS:-6}
CAP=${CAP:-8000}
SCREEN=${SCREEN:-4000}
PATIENCE=${PATIENCE:-1000}
# What every block shares: the criterion, the patience, the tournament and the workers.
BASE="--iterations 150 --until-win 0.5 --window 5 --lesson-patience $PATIENCE --games 75 --workers $WORKERS"
# The cold-start settings from the sensitivity sweep, for runs that have a policy-gradient method (PPO shares the
# REINFORCE settings' names, so no reinforce.-prefixed setting is needed for a PPO-only run).
GRADIENT="--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --warm-set retention_games=5"
# The evolution blocks have no batch settings; retention after every promotion is the only shared one.
EVOLUTION="--cold-set retention_games=5 --warm-set retention_games=5"

# ---- 4a, the masked run: cold PPO with the interface curriculum (masked and combat lessons) ---------------------
python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $BASE $GRADIENT --seed $SEED \
  --extend-iterations $CAP --name growth_masked 2>&1

# ---- 4b: growth against size, evolution -------------------------------------------------------------------------
# The genetic algorithm cold and warm (imitation supplies the warm start) and plain NEAT on the combat lessons.
python3 -u experiments/run_comparison.py --methods imitation,genetic,neat --pairs --curriculum lessons_combat \
  $BASE $EVOLUTION --seed $SEED --extend-iterations $CAP --name growth_evolution_plain 2>&1
# Growing-interface NEAT on the masked lessons (100 starting connections against 816).
python3 -u experiments/run_comparison.py --methods neat --curriculum lessons_full $BASE $EVOLUTION --seed $SEED \
  --extend-iterations $CAP --cold-set growing_interface=True --name growth_neat_interface 2>&1
# Cascade-NEAT on the growing interface (a cascade node at every promotion, older structure frozen).
python3 -u experiments/run_comparison.py --methods neat --curriculum lessons_full $BASE $EVOLUTION --seed $SEED \
  --extend-iterations $CAP --cold-set growing_interface=True --cold-set cascade=True --name growth_neat_cascade 2>&1

# ---- 5, the lambda crossings: PPO's GAE lambda against the two long horizons, over SEEDS_HORIZON seeds ---------
for seed in $SEEDS_HORIZON; do
  for lam in 0.98 0.99; do
    for g in 0.995 0.999; do
      python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat $BASE $GRADIENT \
        --seed $seed --extend-iterations $SCREEN --config reward.discount=$g --cold-set ppo.gae_lambda=$lam \
        --name horizon_g${g}_lam${lam}_s${seed} 2>&1
    done
  done
done
echo "FOLLOWUP DONE"
