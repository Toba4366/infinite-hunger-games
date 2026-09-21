# Growth events in `growth_grow`

Rebuilt from each variant's `learning.json` (`extra_hidden_layers`, `extra_morph_kl`); the run's `events.txt` keeps only its last 500 lines, so the earlier growth events survive only here. `reason` is `promotion` when the lesson changed on the same iteration, else `plateau` (300 iterations without a validation improvement). `KL` is the divergence between the policy before and after the morph on 512 recent states. The next-five columns average the five iterations after the event.

| variant | iteration | lesson index | shape before | shape after | reason | KL | validation win rate, next five | survival ticks, next five |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 379 | 0 | ('(', '1', '6', ',', ')') | ('(', '2', '4', ',', ')') | plateau | 4.2e-07 | 0.00 | 330 |
| reinforce | 402 | 1 | ('(', '2', '4', ',', ')') | ('(', '3', '2', ',', ')') | promotion | 4.4e-07 | 1.00 | 126 |
| reinforce | 546 | 2 | ('(', '3', '2', ',', ')') | ('(', '4', '0', ',', ')') | promotion | 1.2e-07 | 0.00 | 180 |
| reinforce | 551 | 3 | ('(', '4', '0', ',', ')') | ('(', '4', '8', ',', ')') | promotion | 1.2e-07 | 0.00 | 147 |
| reinforce | 556 | 4 | ('(', '4', '8', ',', ')') | ('(', '5', '6', ',', ')') | promotion | 3.2e-07 | 0.00 | 175 |
| reinforce | 1033 | 4 | ('(', '5', '6', ',', ')') | ('(', '6', '4', ',', ')') | plateau | 1.0e-07 | 0.00 | 194 |
| reinforce | 1250 | 5 | ('(', '6', '4', ',', ')') | ('(', '7', '2', ',', ')') | promotion | 8.5e-07 | 0.10 | 182 |
| reinforce | 1645 | 5 | ('(', '7', '2', ',', ')') | ('(', '8', '0', ',', ')') | plateau | 4.2e-07 | 0.10 | 188 |
| reinforce | 1973 | 6 | ('(', '8', '0', ',', ')') | ('(', '8', '8', ',', ')') | promotion | 7.5e-08 | 0.00 | 229 |
| reinforce | 2842 | 7 | ('(', '8', '8', ',', ')') | ('(', '9', '6', ',', ')') | promotion | 1.5e-07 | 0.00 | 265 |
| reinforce | 3344 | 8 | ('(', '9', '6', ',', ')') | ('(', '1', '0', '4', ',', ')') | promotion | 3.4e-07 | 0.40 | 264 |
| reinforce | 3863 | 8 | ('(', '1', '0', '4', ',', ')') | ('(', '1', '1', '2', ',', ')') | plateau | 4.7e-07 | 0.00 | 289 |
| reinforce | 4282 | 8 | ('(', '1', '1', '2', ',', ')') | ('(', '1', '2', '0', ',', ')') | plateau | 2.0e-07 | 0.00 | 302 |
| reinforce | 4316 | 9 | ('(', '1', '2', '0', ',', ')') | ('(', '1', '2', '8', ',', ')') | promotion | 4.3e-07 | 0.30 | 278 |
| ppo | 25 | 1 | ('(', '1', '6', ',', ')') | ('(', '2', '4', ',', ')') | promotion | 8.1e-08 | 0.60 | 126 |
| ppo | 56 | 2 | ('(', '2', '4', ',', ')') | ('(', '3', '2', ',', ')') | promotion | 2.7e-07 | 0.10 | 247 |
| ppo | 222 | 3 | ('(', '3', '2', ',', ')') | ('(', '4', '0', ',', ')') | promotion | 1.8e-07 | 0.00 | 281 |
| ppo | 227 | 4 | ('(', '4', '0', ',', ')') | ('(', '4', '8', ',', ')') | promotion | 3.3e-07 | 0.40 | 246 |
| ppo | 242 | 5 | ('(', '4', '8', ',', ')') | ('(', '5', '6', ',', ')') | promotion | 1.9e-07 | 0.00 | 237 |
| ppo | 266 | 6 | ('(', '5', '6', ',', ')') | ('(', '6', '4', ',', ')') | promotion | 1.0e-07 | 0.10 | 234 |
| ppo | 379 | 7 | ('(', '6', '4', ',', ')') | ('(', '7', '2', ',', ')') | promotion | 2.6e-07 | 0.00 | 254 |
| ppo | 488 | 8 | ('(', '7', '2', ',', ')') | ('(', '8', '0', ',', ')') | promotion | 6.2e-07 | 0.10 | 268 |
| ppo | 782 | 9 | ('(', '8', '0', ',', ')') | ('(', '8', '8', ',', ')') | promotion | 1.4e-07 | 0.40 | 268 |
| ppo | 1085 | 9 | ('(', '8', '8', ',', ')') | ('(', '9', '6', ',', ')') | plateau | 1.2e-07 | 0.20 | 307 |
