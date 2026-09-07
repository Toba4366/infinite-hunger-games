#!/bin/bash
# The interface ablation: does hiding the inputs a lesson does not teach, and forbidding the actions it does not
# need, help the learner? The same variants twice, once on the plain lessons and once on the masked lessons.
# Block A, the gradient methods (cold, on the cold-start settings) and imitation for the warm starts.
# Block B, the evolutionary methods, which the first lesson run showed struggling most with the full 50 by 16 interface.
cd "$(dirname "$0")/.."
for kind in lessons lessons_masked; do
  python3 -u experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum $kind \
    --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
    --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
    --games 75 --workers 6 --seed 0 --name interface_gradient_$kind 2>&1
  python3 -u experiments/run_comparison.py --methods genetic,neat --curriculum $kind \
    --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
    --games 75 --workers 6 --seed 0 --name interface_evolution_$kind 2>&1
done
echo "INTERFACE DONE"
