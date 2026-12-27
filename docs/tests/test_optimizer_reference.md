# `test_optimizer_reference.py`

**Source:** [tests/test_optimizer_reference.py](../../tests/test_optimizer_reference.py)
**Tests:** [../brain/mlp.md](../brain/mlp.md) (`Adam`), [../brain/grow.md](../brain/grow.md) (`widen_adam`), [../training/reinforce.md](../training/reinforce.md) (`_clip`, `scheduled_learning_rate`, `RLConfig`), [../training/imitation.md](../training/imitation.md) (warm start)

## Purpose

The learning results of the project rest on three small pieces of arithmetic: the Adam update, the gradient clipping, and the learning-rate schedules. A mistake in any of them would shift every result without raising an error. These tests check each piece against numbers worked out by hand and, when PyTorch is installed, against PyTorch's own implementation, which is widely used and so serves as a trusted reference. PyTorch is only imported inside the tests (through `pytest.importorskip`), so the suite still runs without it and the project does not depend on it.

## Concepts you need

**Adam** keeps two running averages per parameter: `m` (the average gradient) and `v` (the average squared gradient). Early on both are biased toward zero because they start at zero, so each is divided by `1 - beta^t` (bias correction, `t` is the step count). The step is `lr * m_hat / (sqrt(v_hat) + eps)`.

**Where epsilon goes.** The code adds `eps` after the square root, which is Algorithm 1 of the Adam paper and what `torch.optim.Adam` does. The alternative, `sqrt(v_hat + eps)`, gives different numbers when `eps` is large. A test pins the choice with `eps = 0.5`.

**Global-norm clipping** scales all gradients by one factor when their combined length exceeds a limit. One known and harmless difference from PyTorch: the project divides by `norm + 1e-12`, PyTorch by `norm + 1e-6`, so the results differ by about `1e-6 / norm` in relative terms (the torch comparison uses `rtol=1e-6`).

**Schedules** are the four of `RLConfig.lr_schedule`: constant, linear, cosine and lesson (`lr * exp(-decay * epochs_since_promotion)`).

## Walkthrough

- Hand arithmetic: first step equals `lr * g / (|g| + eps)`; moments after one step; a two-step single-parameter case worked out digit by digit; epsilon placement; three steps against a reference written from the paper.
- Zero gradients: from a cold start nothing moves but `t` still counts; after history, momentum keeps moving the parameter and `m`, `v` decay by `beta1`, `beta2`.
- Learning rate changed between steps: the next update scales exactly, the moments are untouched (this is how the trainers apply schedules).
- Against PyTorch: 1, 2 and 3 steps; fifty random steps (with exact zeros); a large epsilon.
- Clipping: the 3-4-5 case, under-limit gradients returned unchanged, global (not per-layer) scaling, comparison with `clip_grad_norm_`.
- Schedules: exact values at chosen epochs for each schedule, the default horizon, a misspelt name rejected, and cosine and linear against `CosineAnnealingLR` and `LinearLR` at every epoch.
- Optimiser state across copies (documented behaviour, not a defect): `set_genome` does not touch Adam's `m`, `v`, `t`; warm-started trainers build a fresh Adam (`t = 0`); `deepcopy` copies state and network together; `widen_adam` keeps `t`.

## How to extend

Add a case to `GRADS` or a new test that calls `reference_adam`. If a test shows a real deviation, mark it `xfail(strict=True)` with the reason and report it; do not change training code to make a reference test pass.

## Gotchas

- No test here is marked xfail: no deviation was found (see [../research/program/analyses/CORRECTNESS_AUDIT_2026-12.md](../research/program/analyses/CORRECTNESS_AUDIT_2026-12.md)).
- The torch tests skip, not fail, when PyTorch is missing.
- Float64 comparisons use `rtol=1e-10` for a few steps and `1e-9` for fifty; the difference is the order of floating point operations, not a different algorithm.
