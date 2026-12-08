#!/bin/bash
# Experiment 5, on 0.10.1: one learner per game, win bars that must beat luck (significant in the window, then in a
# confirmation batch of fresh games), the solo and the population tournament.
#
# Blocks, in order (log: results/experiment5_log.txt, ends with EXPERIMENT5 DONE):
#   0  baseline_s0                       the default reward cell once, through run_baseline.sh (the sweeps' reference)
#   1  rewards2_farsighted, rewards2_shaped   experiment 3's two RL blocks rerun on the fixed lessons: the same
#                                        methods, pairs, cold settings, seed and budget, plus the lesson patience
#                                        and retention panel every 0.10.0 run has (user decision of 2026-09-10)
#   2  batch_e<N>                         the batch-size tradeoff: cold REINFORCE and PPO at 4, 8, 16, 32 and 64
#                                        games per update, equal wall clock per variant (BATCH_HOURS each), so the
#                                        record shows time and games to each lesson and to the criterion per hour
#   3  frontier_*                         experiment 4's standout reward cells rerun at FRONTIER_SEEDS (16 19 20 21) and a
#                                        3,000 budget with cold PPO and its warm start only (cold REINFORCE out of
#                                        the sweeps): the endgame kill bonus (decay 2 kill 2) at three discounts,
#                                        decay 1 kill 2, kill 2 and 3, no placement, no damage, potential shaping,
#                                        and the pareto cells survive 0 with win 10 and 20
#   4  legal_on, legal_off                the legality mask, never run in experiment 4, on the full lessons
#   5  archetype_brawler, archetype_coward  cold PPO against a field of block-program opponents instead of voters
# Seeds: 16 for the single-seed blocks and 16, 19, 20 and 21 for the frontier (the user's choice, 2026-10-02).
# Budgets are experiment 3's and 4's (150 + 3,000), kept for comparability even though the 0.10.1 bars are
# stricter and each confirmation batch costs 60 games: a pilot cell (CAP=500) is the way to size them before
# paying for compute.
# Every run plays the solo tournament (one champion among 23 voters) and the population tournament (six copies),
# which is the deployment benchmark the copy-count brief asks for. Start it with the sleep guard bound to it:
#   nohup bash experiments/run_experiment5.sh > results/experiment5_log.txt 2>&1 &  caffeinate -s -i -w $! &
# To resume after a stop, run it again appending to the log: every cell whose results.csv is already under results/
# is skipped (saved, below), so only the cells left run. SKIP_BLOCKS and BATCH_SIZES still narrow a rerun by hand.
#   nohup bash experiments/run_experiment5.sh >> results/experiment5_log.txt 2>&1 &
# MIN_FREE_GB is the runner's disk margin (its default 30). The first run refused its last nine cells on 2026-10-21
# with 28.7 GB free although a frontier run saves 44 MB; MIN_FREE_GB=5 finished them.
cd "$(dirname "$0")/.."
SEED=${SEED:-16}
FRONTIER_SEEDS=${FRONTIER_SEEDS:-"16 19 20 21"}
WORKERS=${WORKERS:-6}
CAP=${CAP:-3000}
PATIENCE=${PATIENCE:-1000}
BATCH_HOURS=${BATCH_HOURS:-3}
BATCH_SIZES=${BATCH_SIZES:-"4 8 16 32 64"}
GAMMA=${GAMMA:-0.995}
# Blocks to skip when resuming a stopped run (their folders are already saved), e.g. SKIP_BLOCKS="0 1".
SKIP_BLOCKS=${SKIP_BLOCKS:-""}
# True when a block number is in SKIP_BLOCKS.
skip() { case " $SKIP_BLOCKS " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# True when a cell of that name has finished: its complete.json (since 0.12.1) or, for an older run, its results.csv.
saved() { ls results/"$1"_*/complete.json >/dev/null 2>&1 || ls results/"$1"_*/results.csv >/dev/null 2>&1; }
# The runner refuses to start below this many free gigabytes on the results disk.
MIN_FREE_GB=${MIN_FREE_GB:-30}
# What every block shares: the criterion (significant wins at one percent, 5 of 30 window games then 8 of 60 fresh
# ones for one learner among 23, through the runner's defaults), the patience, the tournament and the workers.
BASE="--iterations 150 --until-win 0.5 --window 5 --lesson-patience $PATIENCE --games 75 --workers $WORKERS --min-free-gb $MIN_FREE_GB"
# The cold-start settings experiment 3 used, with the retention panel after every promotion.
GRADIENT="--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 --cold-set retention_games=5 --warm-set retention_games=5"
# The same for runs without REINFORCE (PPO shares the names, so no reinforce.-prefixed setting may appear).
PPO_ONLY="--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --warm-set retention_games=5"

# ---- 0: the default reward cell, once -----------------------------------------------------------------------------
# Through env, not a leading VAR=... assignment: the launcher lint test reads a line that starts with NAME= as a
# variable definition, and a value naming itself would never settle.
skip 0 || saved baseline_s$SEED || env GAMMA=$GAMMA BUDGET=$CAP PATIENCE=$PATIENCE WORKERS=$WORKERS SEEDS=$SEED bash experiments/run_baseline.sh 2>&1

# ---- 1: experiment 3's RL blocks on the fixed lessons --------------------------------------------------------------
skip 1 || saved rewards2_farsighted || python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  $BASE $GRADIENT --seed $SEED --extend-iterations $CAP \
  --config reward.discount=0.995 --config reward.win=10 --name rewards2_farsighted 2>&1
skip 1 || saved rewards2_shaped || python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  $BASE $GRADIENT --seed $SEED --extend-iterations $CAP \
  --config reward.discount=0.995 --config reward.win=10 --config reward.approach=0.5 --name rewards2_shaped 2>&1

# ---- 2: the batch-size tradeoff at equal wall clock ------------------------------------------------------------
# One --set only: --set sweeps each named setting as its own variant, so the first launch of batch_e4 (2026-10-04)
# ran six variants per cell, the two batch ones plus four identical extras; the cells compare batch sizes at the
# methods' defaults otherwise (the entropy bonus 0.02, the retention panel off), which batch_e4's two batch
# variants already are.
skip 2 || for n in $BATCH_SIZES; do
  saved batch_e${n} || python3 -u experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_combat \
    --iterations 10 --until-win 0.5 --window 5 --lesson-patience $PATIENCE --games 75 --workers $WORKERS \
    --min-free-gb $MIN_FREE_GB \
    --seed $SEED --extend-iterations 100000 --extend-hours $BATCH_HOURS \
    --set episodes_per_epoch=$n --config reward.discount=$GAMMA --name batch_e${n} 2>&1
done

# ---- 3: the frontier cells, cold PPO and its warm start, over FRONTIER_SEEDS ---------------------------------------
FRONTIER="--methods imitation,ppo --pairs --curriculum lessons_combat $BASE $PPO_ONLY --extend-iterations $CAP"
skip 3 || for seed in $FRONTIER_SEEDS; do
  for g in 0.98 0.995 0.9975; do
    saved frontier_decay2_kill2_g${g}_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$g \
      --config reward.survive_decay=2 --config reward.kill_endgame=2 --name frontier_decay2_kill2_g${g}_s${seed} 2>&1
  done
  saved frontier_decay1_kill2_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
    --config reward.survive_decay=1 --config reward.kill_endgame=2 --name frontier_decay1_kill2_s${seed} 2>&1
  for k in 2 3; do
    saved frontier_kill_k${k}_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
      --config reward.kill=$k --name frontier_kill_k${k}_s${seed} 2>&1
  done
  saved frontier_no_placement_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
    --config reward.placement=0 --name frontier_no_placement_s${seed} 2>&1
  saved frontier_no_damage_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
    --config reward.damage_taken=0 --name frontier_no_damage_s${seed} 2>&1
  saved frontier_potential_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
    --config reward.need_gain=0 --config reward.potential_thirst=0.5 --config reward.potential_hunger=0.5 \
    --config reward.potential_health=1.0 --name frontier_potential_s${seed} 2>&1
  for w in 10 20; do
    saved frontier_pareto_s0_w${w}_s${seed} || python3 -u experiments/run_comparison.py $FRONTIER --seed $seed --config reward.discount=$GAMMA \
      --config reward.survive_tick=0 --config reward.win=$w --name frontier_pareto_s0_w${w}_s${seed} 2>&1
  done
done

# ---- 4: the legality mask on the full lessons ------------------------------------------------------------------
skip 4 || saved legal_on || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $BASE $PPO_ONLY --seed $SEED \
  --extend-iterations $CAP --config reward.discount=$GAMMA --config neural.legal_mask=True --name legal_on 2>&1
skip 4 || saved legal_off || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $BASE $PPO_ONLY --seed $SEED \
  --extend-iterations $CAP --config reward.discount=$GAMMA --name legal_off 2>&1

# ---- 5: archetype opponents, the block presets as the field ----------------------------------------------------
skip 5 || for archetype in brawler coward; do
  saved archetype_${archetype} || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat $BASE $PPO_ONLY --seed $SEED \
    --extend-iterations $CAP --config reward.discount=$GAMMA --config brain_name=blocks \
    --config block_program=$archetype --name archetype_${archetype} 2>&1
done
echo "EXPERIMENT5 DONE"
