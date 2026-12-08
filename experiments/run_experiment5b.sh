#!/bin/bash
# run_experiment5b.sh - experiment 5b: the cells the fifth paper asked for next, on the 0.11.0 rules.
#
# The fifth paper (docs/results/frontier/paper.md, section 5) named four follow-ups before experiment 6, and release
# 0.11.0 built the rules they run under: alpha spending across confirmation attempts, validation seeds that rotate
# every iteration, and an effect-size margin of 0.03 on the win criterion (one learner among 23 needs 7 of 30 window
# games, then 10 of 60 fresh ones; the user's decision of 2026-11-05: a learner whose true rate is 0.20 passes a
# 60-game batch with power 0.79, one near chance almost never). Nineteen cells, about three days on six workers:
#   0  bar_beat1_<rate>            the beat-1 bar ablation: cold PPO at SEED with the beat-1 window and batch judged
#                                  on a plain rate of 0.55, 0.60, 0.67, 0.73 or 0.80 (the significance count is 22
#                                  of 30, 0.73, so that cell is the control), to see whether the height of the gate
#                                  that forced 22 of 44 cold learners in experiment 5 changes what the champion is
#   1  batch64_s<seed>             cold PPO at 64 games per update at FRONTIER_SEEDS: experiment 5's batch block met
#                                  the criterion in 812 updates at seed 16 with this setting, one seed
#   2  legal_on_s<seed>, legal_off_s<seed>  the legality pair on the full lessons at FRONTIER_SEEDS (11 against 2
#                                  of 75 on seed 16 in experiment 5)
#   3  frontier_no_placement_s<FIFTH_SEED>, frontier_no_damage_s<FIFTH_SEED>  a fifth seed for the two frontier
#                                  settings that beat chance pooled over four seeds, with the imitation control
# Every run plays the solo tournament (one champion among 23 voters) and the population tournament (six copies).
# Start it with the sleep guard bound to it:
#   nohup bash experiments/run_experiment5b.sh > results/experiment5b_log.txt 2>&1 &  caffeinate -s -i -w $! &
# To resume after a stop, run it again appending to the log: every cell whose results.csv is already under results/
# is skipped (saved, below). SKIP_BLOCKS narrows a rerun by hand; MIN_FREE_GB is the runner's disk margin.
cd "$(dirname "$0")/.."
SEED=${SEED:-16}
FRONTIER_SEEDS=${FRONTIER_SEEDS:-"16 19 20 21"}
FIFTH_SEED=${FIFTH_SEED:-22}
WORKERS=${WORKERS:-6}
CAP=${CAP:-3000}
PATIENCE=${PATIENCE:-1000}
GAMMA=${GAMMA:-0.995}
BAR_RATES=${BAR_RATES:-"0.55 0.60 0.67 0.73 0.80"}
# Blocks to skip when rerunning by hand, e.g. SKIP_BLOCKS="0 1".
SKIP_BLOCKS=${SKIP_BLOCKS:-""}
# True when a block number is in SKIP_BLOCKS.
skip() { case " $SKIP_BLOCKS " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
# True when a cell of that name has finished: its complete.json (since 0.12.1) or, for an older run, its results.csv.
saved() { ls results/"$1"_*/complete.json >/dev/null 2>&1 || ls results/"$1"_*/results.csv >/dev/null 2>&1; }
# The runner refuses to start below this many free gigabytes on the results disk (a run saves about 50 MB).
MIN_FREE_GB=${MIN_FREE_GB:-5}
# What every block shares: the 0.11.0 criterion through the runner's defaults (alpha 0.01, margin 0.03, alpha
# spending, 60 confirmation games), the patience, the tournament, the workers and the disk margin.
BASE="--iterations 150 --until-win 0.5 --window 5 --lesson-patience $PATIENCE --games 75 --workers $WORKERS --min-free-gb $MIN_FREE_GB"
# The cold settings experiment 5 used, with the retention panel after every promotion.
PPO_ONLY="--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --warm-set retention_games=5"
# The same with 64 games per update, the batch size experiment 5's batch block found best at equal wall clock.
PPO_64="--cold-set episodes_per_epoch=64 --cold-set entropy_bonus=0.001 --cold-set retention_games=5"

# ---- 0: the beat-1 bar ablation ----------------------------------------------------------------------------------
skip 0 || for rate in $BAR_RATES; do
  saved bar_beat1_${rate} || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat $BASE $PPO_ONLY \
    --seed $SEED --extend-iterations $CAP --config reward.discount=$GAMMA \
    --lesson-bar "beat 1=$rate" --name bar_beat1_${rate} 2>&1
done

# ---- 1: 64 games per update at four seeds ------------------------------------------------------------------------
skip 1 || for seed in $FRONTIER_SEEDS; do
  saved batch64_s${seed} || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_combat $BASE $PPO_64 \
    --seed $seed --extend-iterations $CAP --config reward.discount=$GAMMA --name batch64_s${seed} 2>&1
done

# ---- 2: the legality pair at four seeds --------------------------------------------------------------------------
skip 2 || for seed in $FRONTIER_SEEDS; do
  saved legal_on_s${seed} || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $BASE $PPO_ONLY \
    --seed $seed --extend-iterations $CAP --config reward.discount=$GAMMA --config neural.legal_mask=True \
    --name legal_on_s${seed} 2>&1
  saved legal_off_s${seed} || python3 -u experiments/run_comparison.py --methods ppo --curriculum lessons_full $BASE $PPO_ONLY \
    --seed $seed --extend-iterations $CAP --config reward.discount=$GAMMA --name legal_off_s${seed} 2>&1
done

# ---- 3: a fifth seed for the two pooled frontier survivors -----------------------------------------------------
FRONTIER="--methods imitation,ppo --pairs --curriculum lessons_combat $BASE $PPO_ONLY --extend-iterations $CAP"
skip 3 || saved frontier_no_placement_s${FIFTH_SEED} || python3 -u experiments/run_comparison.py $FRONTIER --seed $FIFTH_SEED \
  --config reward.discount=$GAMMA --config reward.placement=0 --name frontier_no_placement_s${FIFTH_SEED} 2>&1
skip 3 || saved frontier_no_damage_s${FIFTH_SEED} || python3 -u experiments/run_comparison.py $FRONTIER --seed $FIFTH_SEED \
  --config reward.discount=$GAMMA --config reward.damage_taken=0 --name frontier_no_damage_s${FIFTH_SEED} 2>&1
echo "EXPERIMENT5B DONE"
