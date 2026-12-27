# belief_tau

Measures encounter intervals, out-of-sight health change, healing and how long a health reading stays accurate in
default v1 games (scripted voting brains, no training, no sensor noise). Used by
[../../../designs/BELIEF_STUDY_DESIGN_B.md](../../../designs/BELIEF_STUDY_DESIGN_B.md), section h.

```bash
# From the repository root. Seeds 1000 to 1199 are the defaults. Write outside the repository.
python docs/research/program/analyses/scripts/belief_tau/measure_belief_tau.py --out /tmp/belief_tau
```

Seeds 1000 to 1199 are used up for this measurement: do not reuse them as screen seeds.
