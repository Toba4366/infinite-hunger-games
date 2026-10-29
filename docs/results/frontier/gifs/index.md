# Champions in action: one tournament game each (seed 50000)

Rendered by `experiments/render_champions.py` from the run folders; the learner lost all three games.

| champion | GIF | learner won | survival (ticks) | kills |
| --- | --- | --- | --- | --- |
| imitation, seed 16 (the control of every seed-16 cell) | [imitation_s16.gif](imitation_s16.gif) | no | 39 | 0 |
| cold PPO, endgame bonus at discount 0.995, seed 16 (10 of 75) | [decay2_kill2_g0.995_s16_ppo_cold.gif](decay2_kill2_g0.995_s16_ppo_cold.gif) | no | 206 | 0 |
| cold PPO, kill reward 2, seed 21 (the frontier's one criterion pass, 10 of 75) | [kill_k2_s21_ppo_cold.gif](kill_k2_s21_ppo_cold.gif) | no | 107 | 0 |
