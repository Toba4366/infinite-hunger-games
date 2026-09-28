# Behaviour of every champion

Each champion replayed 30 tournament games (seeds from 50000), six copies per game.
A share is of the decisions made in that state; 'unmeasured' means the policy never reached the state.

| variant   |   games |   decisions |   win_rate |   draw_rate |   mean_survival |   kill_rate |   attack_share_most_alive |   attack_share_final_few |   flee_share_most_alive |   flee_share_final_few |   attack_vs_flee_hurt |   attack_vs_flee_healthy |   combat_decisions_hurt |   combat_decisions_healthy |   proximity_most_alive |   proximity_final_few |   first_attack_decisions |   attacked_share |   mean_placement |   mean_thirst_at_drink |   need_death_share | deaths_by_cause                                                                                         |
|:----------|--------:|------------:|-----------:|------------:|----------------:|------------:|--------------------------:|-------------------------:|------------------------:|-----------------------:|----------------------:|-------------------------:|------------------------:|---------------------------:|-----------------------:|----------------------:|-------------------------:|-----------------:|-----------------:|-----------------------:|-------------------:|:--------------------------------------------------------------------------------------------------------|
| neat      |      30 |       14638 |      0.000 |       0.000 |          80.400 |       0.028 |                     0.001 |                      unmeasured |                   0.000 |                    unmeasured |                 0.600 |                    0.706 |                       5 |                         17 |                  5.158 |                   unmeasured |                   57.000 |            0.050 |           18.639 |                    unmeasured |              0.767 | {"arena hazard": 16, "dehydration": 137, "fists": 24, "rock": 1, "starvation": 1, "untreated wound": 1} |

Columns: attack_share_* is the share of all decisions that attack with most of the field alive and in
the final few (early avoidance, late convergence); attack_vs_flee_* is attack as a share of attack-or-flee
decisions when hurt (health under 40%) and healthy (over 60%); proximity_* is the mean distance to the
nearest visible tribute; draw_rate is the share of copies alive at the cutoff without winning.