#!/bin/bash
# The rest of the second experiment, after the first process was killed for memory (see CHANGELOG, Unreleased).
#
# The lesson run trained imitation, REINFORCE cold and warm, the GA cold and warm, and NEAT to the end, and saved
# their champions; the kernel killed the process before the two PPO extensions and the tournament. The tournament
# was rebuilt from the saved champions (experiments/tournament_from_champions.py). This script trains the missing
# pieces on the fixed code: block 1, imitation (the same seed, so the same teacher) and PPO cold and warm on the
# lessons with the same budgets and per-side settings as run_lessons.sh; block 2, the size comparison that was cut
# short. Comparisons no longer keep a showcase recording per iteration, so memory stays flat.
cd "$(dirname "$0")/.."
python3 -u experiments/run_comparison.py --methods imitation,ppo --pairs --curriculum lessons \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 16000 --extend-hours 14 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 \
  --games 75 --workers 6 --seed 0 --name lessons_ppo 2>&1
python3 -u experiments/run_comparison.py --methods imitation,reinforce --warm --curriculum lessons --sizes 16,64x32,128x64 \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 16000 --extend-hours 8 \
  --games 75 --workers 6 --seed 0 --name lessons_sizes 2>&1
echo "COMPLETION DONE"
