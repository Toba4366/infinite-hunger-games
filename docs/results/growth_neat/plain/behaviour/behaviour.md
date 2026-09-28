# Behaviour of every champion

Each champion replayed 30 tournament games (seeds from 50000), six copies per game.
A share is of the decisions made in that state; 'unmeasured' means the policy never reached the state.

| variant   |   games |   decisions |   win_rate |   draw_rate |   mean_survival |   kill_rate |   attack_share_most_alive |   attack_share_final_few |   flee_share_most_alive |   flee_share_final_few |   attack_vs_flee_hurt |   attack_vs_flee_healthy |   combat_decisions_hurt |   combat_decisions_healthy |   proximity_most_alive |   proximity_final_few |   first_attack_decisions |   attacked_share |   mean_placement |   mean_thirst_at_drink |   need_death_share | deaths_by_cause                                                        |
|:----------|--------:|------------:|-----------:|------------:|----------------:|------------:|--------------------------:|-------------------------:|------------------------:|-----------------------:|----------------------:|-------------------------:|------------------------:|---------------------------:|-----------------------:|----------------------:|-------------------------:|-----------------:|-----------------:|-----------------------:|-------------------:|:-----------------------------------------------------------------------|
| neat      |      30 |       15356 |      0.000 |       0.000 |          84.378 |       0.000 |                     0.000 |                      unmeasured |                   0.012 |                    unmeasured |                 0.000 |                    0.000 |                       1 |                        165 |                  4.439 |                   unmeasured |                      unmeasured |            0.000 |           18.394 |                  0.719 |              0.722 | {"arena hazard": 27, "dehydration": 122, "fists": 23, "starvation": 8} |

Columns: attack_share_* is the share of all decisions that attack with most of the field alive and in
the final few (early avoidance, late convergence); attack_vs_flee_* is attack as a share of attack-or-flee
decisions when hurt (health under 40%) and healthy (over 60%); proximity_* is the mean distance to the
nearest visible tribute; draw_rate is the share of copies alive at the cutoff without winning.