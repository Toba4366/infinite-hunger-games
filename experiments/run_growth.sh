#!/bin/bash
# Experiment 4: growth against size, the discount sweep, and the reward sweeps, back to back on the fixed combat
# lessons (hunt rate, 60 by 60 hunting arena), lesson patience 1,000, a total cap of 8,000 iterations for the growth
# blocks and 4,000 for the discount screen, the reward sweeps at the brief's 1,000-iteration screening budget, five
# retention games after every promotion, the cold-start settings from the sensitivity sweep, a 75-game tournament
# per run. Log: results/growth_log.txt, ends with GROWTH DONE. Start it with a sleep guard bound to this script:
#   nohup bash experiments/run_growth.sh > results/growth_log.txt 2>&1 &  caffeinate -s -i -w $! &
#
# Blocks, in order (each run writes its own results/<name>_<stamp> folder):
#   4a  growth_fixed, growth_grow, growth_masked          gradient methods: fixed (64, 32) against grown from (16,), masks on
#   4b  growth_evolution_plain (GA cold and warm, NEAT), growth_neat_interface, growth_neat_cascade
#   5   horizon_g<discount>_s<seed>, horizon_g<discount>_lam<lambda>_s<seed>    the discount sweep, SEEDS_HORIZON seeds
#   6+  the reward sweeps at the discount block 5 favoured (experiments/pick_discount.py): ablations, Pareto grid,
#       schedules, kill, damage and placement, through their own scripts with BUDGET=$SWEEP_BUDGET and GAMMA set.
cd "$(dirname "$0")/.."
SEED=${SEED:-0}
SEEDS_HORIZON=${SEEDS_HORIZON:-"0 1"}
WORKERS=${WORKERS:-6}
CAP=${CAP:-8000}
SCREEN=${SCREEN:-4000}
SWEEP_BUDGET=${SWEEP_BUDGET:-1000}
PATIENCE=${PATIENCE:-1000}
# What every block shares: the criterion, the patience, the tournament and the workers.
BASE="--iterations 150 --until-win 0.5 --window 5 --lesson-patience $PATIENCE --games 75 --workers $WORKERS"
# The cold-start settings from the sensitivity sweep, for runs with a policy-gradient method. run_comparison.py
# refuses a per-side setting that names a method the run does not include or that none of its methods has, so
# the REINFORCE learning rate is only passed to runs that include REINFORCE, and the evolution runs get none of
# the batch settings (the first launch of this experiment learned that the hard way: four blocks and the lambda
# crossings were refused in one second each and had to be rerun from run_growth_followup.sh).
GRADIENT="--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --warm-set retention_games=5"
REINFORCE_LR="--cold-set reinforce.learning_rate=3e-3"
COMMON="$BASE $GRADIENT $REINFORCE_LR"
PPO_ONLY="$BASE $GRADIENT"
EVOLUTION="$BASE --cold-set retention_games=5 --warm-set retention_games=5"

# ---- 4a: growth against size, gradient methods ------------------------------------------------------------------
# Fixed (64, 32): imitation, cold and warm REINFORCE and PPO at the default discount, to the full cap.
python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  $COMMON --seed $SEED --extend-iterations $CAP --name growth_fixed 2>&1
# Growing from (16,): 8 units per hidden layer at every promotion and after 300 iterations without improvement.
python3 -u experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_combat $COMMON --seed $SEED \
  --extend-iterations $CAP --cold-config 'neural.hidden_layers=(16,)' --cold-set grow_on_promotion=8 \
  --cold-set grow_patience=300 --name growth_grow 2>&1
# Masks on: cold PPO with the interface curriculum (masked and combat lessons).
python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $PPO_ONLY --seed $SEED \
  --extend-iterations $CAP --name growth_masked 2>&1

# ---- 4b: growth against size, evolution -------------------------------------------------------------------------
# The genetic algorithm cold and warm (imitation supplies the warm start) and plain NEAT on the combat lessons.
python3 -u experiments/run_comparison.py --methods imitation,genetic,neat --pairs --curriculum lessons_combat \
  $EVOLUTION --seed $SEED --extend-iterations $CAP --name growth_evolution_plain 2>&1
# Growing-interface NEAT on the masked lessons (100 starting connections against 816).
python3 -u experiments/run_comparison.py --methods neat --curriculum lessons_full $EVOLUTION --seed $SEED \
  --extend-iterations $CAP --cold-set growing_interface=True --name growth_neat_interface 2>&1
# Cascade-NEAT on the growing interface (a cascade node at every promotion, older structure frozen).
python3 -u experiments/run_comparison.py --methods neat --curriculum lessons_full $EVOLUTION --seed $SEED \
  --extend-iterations $CAP --cold-set growing_interface=True --cold-set cascade=True --name growth_neat_cascade 2>&1

# ---- 5: the discount sweep on the fixed cold learners, over SEEDS_HORIZON seeds --------------------------------
# Half-lives: 13 ticks at 0.95, 24 (one day) at 0.9715, 34 at 0.98, 69 at 0.99, 138 at 0.995, 277 at 0.9975,
# 330 at 0.9979 (a reward one day away keeps 95 percent of its value), 693 at 0.999. The default 0.98 runs here
# too, rather than borrowing growth_fixed's cold pair: that pair trains to CAP, not SCREEN, and pick_discount.py
# reads only horizon_* folders, so every discount gets the same seeds at the same budget.
for seed in $SEEDS_HORIZON; do
  for g in 0.95 0.9715 0.98 0.99 0.995 0.9975 0.9979 0.999; do
    python3 -u experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_combat $COMMON \
      --seed $seed --extend-iterations $SCREEN --config reward.discount=$g --name horizon_g${g}_s${seed} 2>&1
  done
  # PPO's GAE lambda crossed with the two long horizons (0.95 is the default and is covered above).
  for lam in 0.98 0.99; do
    for g in 0.995 0.999; do
      python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat $PPO_ONLY --seed $seed \
        --extend-iterations $SCREEN --config reward.discount=$g --cold-set ppo.gae_lambda=$lam \
        --name horizon_g${g}_lam${lam}_s${seed} 2>&1
    done
  done
done

# ---- 6 to 11: the reward sweeps at the discount block 5 favoured, at the screening budget --------------------
GAMMA=$(python3 experiments/pick_discount.py results --fallback 0.995)
echo "horizon sweep favoured discount $GAMMA; the reward sweeps run on it"
export GAMMA WORKERS PATIENCE
export BUDGET=$SWEEP_BUDGET
export SEEDS=$SEED
bash experiments/run_ablations.sh 2>&1
bash experiments/run_pareto.sh 2>&1
bash experiments/run_schedules.sh 2>&1
bash experiments/run_kill_sweep.sh 2>&1
bash experiments/run_damage_sweep.sh 2>&1
bash experiments/run_placement_sweep.sh 2>&1
echo "GROWTH DONE"
