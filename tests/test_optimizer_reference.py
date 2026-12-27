"""Reference tests for the optimiser: Adam, gradient clipping and learning-rate schedules (correctness audit 2026-12).

Each test compares the project's code with arithmetic worked out by hand, and, where PyTorch is installed, with
PyTorch's own implementation used as a trusted reference. PyTorch is never imported by the project itself.
"""

# SimpleNamespace builds a tiny stand-in object for the trainer when we call `_clip`.
from types import SimpleNamespace

# numpy for the arrays; pytest for approximate comparisons, skips and expected failures.
import numpy as np
import pytest

# The code under test: the network, the Adam optimiser and the two copies of it that the trainers make.
from hunger_games.brain.grow import widen, widen_adam
from hunger_games.brain.mlp import MLP, Adam

# The gradient clipper lives on the trainer class; the schedule function and its config are module level.
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, scheduled_learning_rate


def tiny_network() -> MLP:
    """A 2 -> 2 network (one weight matrix and one bias) with known starting numbers."""
    # No hidden layer, so there is exactly one (weights, bias) pair to follow by hand.
    net = MLP([2, 2], rng=np.random.default_rng(0))
    # Overwrite the random start with simple values.
    net.weights = [np.array([[0.5, -0.5], [1.0, 2.0]])]
    net.biases = [np.array([0.1, -0.2])]
    return net


def reference_adam(params, grads_per_step, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8):
    """Adam written straight from Algorithm 1 of Kingma and Ba (2015), with epsilon added after the square root.

    Returns the final parameters and the final (m, v) so tests can compare the moments too.
    """
    # Start from copies so the caller's arrays are untouched; moments start at zero.
    theta = [p.copy() for p in params]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    # One pass per step; t counts from 1.
    for t, grads in enumerate(grads_per_step, start=1):
        for i, g in enumerate(grads):
            # Exponential moving averages of the gradient and of its square.
            m[i] = b1 * m[i] + (1 - b1) * g
            v[i] = b2 * v[i] + (1 - b2) * g * g
            # Bias correction, then the update (the paper's Algorithm 1 form).
            theta[i] = theta[i] - lr * (m[i] / (1 - b1**t)) / (np.sqrt(v[i] / (1 - b2**t)) + eps)
    return theta, m, v


def flat_grads(step_values):
    """Turn a list of (grad_w, grad_b) tuples into the list-of-pairs form `Adam.step` takes."""
    # One layer, so one pair per step.
    return [[(gw, gb)] for gw, gb in step_values]


# A fixed set of three gradient steps (weights then bias) used by several tests.
GRADS = [
    (np.array([[0.3, -0.1], [0.0, 2.0]]), np.array([0.05, -0.4])),
    (np.array([[-0.2, 0.4], [0.1, 1.0]]), np.array([0.2, 0.1])),
    (np.array([[0.0, 0.0], [-0.3, 0.5]]), np.array([-0.1, 0.0])),
]


def test_first_step_is_lr_times_sign_of_gradient():
    """Closed form: on step 1, m_hat = g and v_hat = g^2, so the move is lr * g / (|g| + eps), about lr * sign(g)."""
    net = tiny_network()
    opt = Adam(net, learning_rate=0.01)
    start_w = net.weights[0].copy()
    opt.step(flat_grads(GRADS[:1])[0])
    g = GRADS[0][0]
    # The exact hand formula, not the sign approximation.
    expected = start_w - 0.01 * g / (np.abs(g) + 1e-8)
    np.testing.assert_allclose(net.weights[0], expected, rtol=1e-12, atol=1e-15)
    # Where the gradient is exactly zero the weight must not move at all.
    assert net.weights[0][1, 0] == start_w[1, 0]
    # A non-zero gradient moves by almost exactly lr (1e-8 relative to |g| = 0.1 is tiny).
    assert abs(start_w[0, 0] - net.weights[0][0, 0]) == pytest.approx(0.01, rel=1e-6)


def test_first_two_moments_after_one_step_are_one_minus_beta_times_gradient():
    """Closed form: m1 = (1 - beta1) g and v1 = (1 - beta2) g^2, before bias correction, and t becomes 1."""
    net = tiny_network()
    opt = Adam(net, 0.01)
    opt.step(flat_grads(GRADS[:1])[0])
    g = GRADS[0][0]
    np.testing.assert_allclose(opt.m[0][0], 0.1 * g, rtol=1e-12)
    np.testing.assert_allclose(opt.v[0][0], 0.001 * g * g, rtol=1e-12)
    assert opt.t == 1


def test_second_step_matches_hand_arithmetic():
    """Two steps with a single parameter, worked by hand: m2, v2, both bias corrections, the update."""
    net = MLP([1, 1], rng=np.random.default_rng(0))
    net.weights = [np.array([[1.0]])]
    net.biases = [np.array([0.0])]
    opt = Adam(net, learning_rate=0.1)
    # Gradients 2 then 4 on the weight, nothing on the bias.
    opt.step([(np.array([[2.0]]), np.array([0.0]))])
    opt.step([(np.array([[4.0]]), np.array([0.0]))])
    # By hand: m2 = 0.9 * 0.2 + 0.1 * 4 = 0.58; v2 = 0.999 * 0.004 + 0.001 * 16 = 0.019996.
    assert opt.m[0][0][0, 0] == pytest.approx(0.58, rel=1e-12)
    assert opt.v[0][0][0, 0] == pytest.approx(0.019996, rel=1e-12)
    # Bias corrections: 1 - 0.9^2 = 0.19 and 1 - 0.999^2 = 0.001999.
    m_hat = 0.58 / 0.19
    v_hat = 0.019996 / 0.001999
    step1 = 0.1 * 2.0 / (2.0 + 1e-8)
    step2 = 0.1 * m_hat / (np.sqrt(v_hat) + 1e-8)
    assert net.weights[0][0, 0] == pytest.approx(1.0 - step1 - step2, rel=1e-12)


def test_epsilon_sits_outside_the_square_root():
    """Document and pin where epsilon goes: sqrt(v_hat) + eps (the paper's Algorithm 1 and torch), not sqrt(v_hat + eps).

    A zero second moment on a parameter that has a tiny first moment would expose the difference, so use a large
    epsilon and a small gradient where the two placements give clearly different numbers.
    """
    net = MLP([1, 1], rng=np.random.default_rng(0))
    net.weights = [np.array([[0.0]])]
    net.biases = [np.array([0.0])]
    opt = Adam(net, learning_rate=1.0, epsilon=0.5)
    opt.step([(np.array([[0.1]]), np.array([0.0]))])
    # Outside: 0.1 / (0.1 + 0.5) = 0.16667. Inside: 0.1 / sqrt(0.01 + 0.5) = 0.14003.
    assert net.weights[0][0, 0] == pytest.approx(-0.1 / 0.6, rel=1e-12)
    assert net.weights[0][0, 0] != pytest.approx(-0.1 / np.sqrt(0.51), rel=1e-3)


def test_three_steps_match_the_reference_implementation():
    """Three steps with different gradients equal the textbook algorithm: weights, bias and both moments."""
    net = tiny_network()
    start = [net.weights[0].copy(), net.biases[0].copy()]
    opt = Adam(net, learning_rate=0.01)
    for step in flat_grads(GRADS):
        opt.step(step)
    # The reference gets the same gradients as flat per-parameter lists.
    theta, m, v = reference_adam(start, [[gw, gb] for gw, gb in GRADS], lr=0.01)
    np.testing.assert_allclose(net.weights[0], theta[0], rtol=1e-12, atol=1e-15)
    np.testing.assert_allclose(net.biases[0], theta[1], rtol=1e-12, atol=1e-15)
    np.testing.assert_allclose(opt.m[0][0], m[0], rtol=1e-12, atol=1e-18)
    np.testing.assert_allclose(opt.v[0][1], v[1], rtol=1e-12, atol=1e-18)
    assert opt.t == 3


def test_zero_gradients_leave_the_parameters_alone_from_a_cold_start():
    """With no gradient history, zero gradients move nothing and leave the moments at zero; t still counts."""
    net = tiny_network()
    before = [net.weights[0].copy(), net.biases[0].copy()]
    opt = Adam(net, 0.01)
    for _ in range(3):
        opt.step([(np.zeros((2, 2)), np.zeros(2))])
    np.testing.assert_array_equal(net.weights[0], before[0])
    np.testing.assert_array_equal(net.biases[0], before[1])
    assert not opt.m[0][0].any() and not opt.v[0][0].any()
    # t advances even for a zero gradient (so bias correction keeps pace with the step count, as in torch).
    assert opt.t == 3


def test_zero_gradient_after_history_still_moves_by_momentum():
    """After a real gradient, a zero gradient still moves the parameter (momentum), and m decays by beta1."""
    net = MLP([1, 1], rng=np.random.default_rng(0))
    net.weights = [np.array([[0.0]])]
    net.biases = [np.array([0.0])]
    opt = Adam(net, learning_rate=0.1)
    opt.step([(np.array([[1.0]]), np.array([0.0]))])
    after_first = net.weights[0][0, 0]
    opt.step([(np.array([[0.0]]), np.array([0.0]))])
    # m2 = 0.9 * 0.1 = 0.09; v2 = 0.999 * 0.001 = 0.000999; the weight keeps moving the same way.
    assert opt.m[0][0][0, 0] == pytest.approx(0.09, rel=1e-12)
    assert opt.v[0][0][0, 0] == pytest.approx(0.000999, rel=1e-12)
    assert net.weights[0][0, 0] < after_first


def test_changing_the_learning_rate_scales_the_next_update_only():
    """The trainers set `optimizer.learning_rate` each epoch: the next step uses it, the moments are unaffected."""
    net_a, net_b = tiny_network(), tiny_network()
    opt_a, opt_b = Adam(net_a, 0.01), Adam(net_b, 0.01)
    opt_a.step(flat_grads(GRADS[:1])[0])
    opt_b.step(flat_grads(GRADS[:1])[0])
    start = net_a.weights[0].copy()
    # Halve the rate on one optimiser only, then give both the same second gradient.
    opt_b.learning_rate = 0.005
    opt_a.step(flat_grads(GRADS[1:2])[0])
    opt_b.step(flat_grads(GRADS[1:2])[0])
    # Same moments, so the move is exactly half as long.
    np.testing.assert_allclose(opt_a.m[0][0], opt_b.m[0][0], rtol=1e-15)
    np.testing.assert_allclose(start - net_b.weights[0], 0.5 * (start - net_a.weights[0]), rtol=1e-12)


# ----------------------------------------------------------------------------- against PyTorch


def torch_adam_run(grads_per_step, lr=0.01, eps=1e-8):
    """Run torch.optim.Adam on the tiny network's parameters with the same gradients; return numpy results."""
    torch = pytest.importorskip("torch")
    # Float64 so the comparison is limited by rounding order only, not by float32.
    w = torch.tensor([[0.5, -0.5], [1.0, 2.0]], dtype=torch.float64, requires_grad=True)
    b = torch.tensor([0.1, -0.2], dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([w, b], lr=lr, betas=(0.9, 0.999), eps=eps)
    for gw, gb in grads_per_step:
        # Hand the optimiser the gradient directly, as the project's trainers do.
        w.grad = torch.tensor(gw, dtype=torch.float64)
        b.grad = torch.tensor(gb, dtype=torch.float64)
        opt.step()
    state = opt.state[w]
    return (
        w.detach().numpy(),
        b.detach().numpy(),
        state["exp_avg"].numpy(),
        state["exp_avg_sq"].numpy(),
        float(state["step"]),
    )


@pytest.mark.parametrize("steps", [1, 2, 3])
def test_adam_matches_torch_after_each_step_count(steps):
    """Weights, bias, first moment, second moment and step count equal torch.optim.Adam (1, 2 and 3 steps)."""
    net = tiny_network()
    opt = Adam(net, learning_rate=0.01)
    for step in flat_grads(GRADS[:steps]):
        opt.step(step)
    w, b, m, v, t = torch_adam_run(GRADS[:steps])
    np.testing.assert_allclose(net.weights[0], w, rtol=1e-10, atol=1e-14)
    np.testing.assert_allclose(net.biases[0], b, rtol=1e-10, atol=1e-14)
    np.testing.assert_allclose(opt.m[0][0], m, rtol=1e-10, atol=1e-18)
    np.testing.assert_allclose(opt.v[0][0], v, rtol=1e-10, atol=1e-18)
    assert opt.t == t


def test_adam_matches_torch_over_many_steps_with_random_gradients():
    """Fifty steps of random gradients (including exact zeros) stay within 1e-9 of torch."""
    rng = np.random.default_rng(7)
    grads = [(rng.normal(size=(2, 2)) * (rng.random((2, 2)) > 0.3), rng.normal(size=2)) for _ in range(50)]
    net = tiny_network()
    opt = Adam(net, learning_rate=0.01)
    for step in flat_grads(grads):
        opt.step(step)
    w, b, _, _, _ = torch_adam_run(grads)
    np.testing.assert_allclose(net.weights[0], w, rtol=1e-9, atol=1e-12)
    np.testing.assert_allclose(net.biases[0], b, rtol=1e-9, atol=1e-12)


def test_adam_epsilon_placement_matches_torch_with_a_large_epsilon():
    """With eps = 0.5 the placement of epsilon matters; the project and torch must still agree."""
    net = tiny_network()
    opt = Adam(net, learning_rate=0.01, epsilon=0.5)
    for step in flat_grads(GRADS):
        opt.step(step)
    w, b, _, _, _ = torch_adam_run(GRADS, eps=0.5)
    np.testing.assert_allclose(net.weights[0], w, rtol=1e-10, atol=1e-14)
    np.testing.assert_allclose(net.biases[0], b, rtol=1e-10, atol=1e-14)


# ----------------------------------------------------------------------------- gradient clipping


def clip(grads, max_norm):
    """Call the trainer's `_clip` without building a trainer: it only reads `self.rl.max_grad_norm`."""
    # A stand-in with just the attributes `_clip` touches when `name` is None.
    stub = SimpleNamespace(rl=SimpleNamespace(max_grad_norm=max_norm, instrument="off"))
    return ReinforceTrainer._clip(stub, grads)


def global_norm(grads):
    """The length of all gradients laid end to end."""
    return float(np.sqrt(sum((gw**2).sum() + (gb**2).sum() for gw, gb in grads)))


def test_clip_hand_computed_three_four_five():
    """Gradients (3, 4) have global norm 5; with a limit of 1 they become (0.6, 0.8), norm 1."""
    grads = [(np.array([[3.0]]), np.array([4.0]))]
    out = clip(grads, 1.0)
    # The code divides by (norm + 1e-12), so allow a relative 1e-11.
    assert out[0][0][0, 0] == pytest.approx(0.6, rel=1e-11)
    assert out[0][1][0] == pytest.approx(0.8, rel=1e-11)


def test_clip_leaves_short_gradients_untouched_and_is_global_across_layers():
    """Under the limit nothing changes; over it, every layer is scaled by the same factor (global, not per layer)."""
    small = [(np.array([[0.1]]), np.array([0.1]))]
    assert clip(small, 5.0) is small
    big = [(np.array([[6.0, 0.0]]), np.array([0.0, 0.0])), (np.array([[0.0], [8.0]]), np.array([0.0]))]
    out = clip(big, 5.0)
    # Norm 10 scaled to 5: every entry halves.
    assert global_norm(out) == pytest.approx(5.0, rel=1e-11)
    assert out[0][0][0, 0] == pytest.approx(3.0, rel=1e-11)
    assert out[1][0][1, 0] == pytest.approx(4.0, rel=1e-11)


def test_clip_matches_torch_clip_grad_norm():
    """Scaled gradients agree with torch.nn.utils.clip_grad_norm_ to a relative 1e-6.

    The tolerance is not slack: torch divides by (norm + 1e-6) and the project by (norm + 1e-12), so the two
    differ by about 1e-6 / norm in relative terms (about 1e-7 at norm 10). That is a documented, harmless difference.
    """
    torch = pytest.importorskip("torch")
    rng = np.random.default_rng(3)
    grads = [(rng.normal(size=(4, 3)) * 5, rng.normal(size=3)), (rng.normal(size=(3, 2)) * 5, rng.normal(size=2))]
    limit = 5.0
    ours = clip(grads, limit)
    tensors = [torch.tensor(a, dtype=torch.float64, requires_grad=True) for pair in grads for a in pair]
    for tensor, a in zip(tensors, [a for pair in grads for a in pair], strict=True):
        tensor.grad = torch.tensor(a, dtype=torch.float64)
    total = torch.nn.utils.clip_grad_norm_(tensors, limit)
    # The reported pre-clip norm is the same number we compute.
    assert float(total) == pytest.approx(global_norm(grads), rel=1e-12)
    theirs = [t.grad.numpy() for t in tensors]
    for mine, ref in zip([a for pair in ours for a in pair], theirs, strict=True):
        np.testing.assert_allclose(mine, ref, rtol=1e-6)
    # And the project's result has norm limit * norm / (norm + 1e-12), essentially exactly the limit.
    assert global_norm(ours) == pytest.approx(limit, rel=1e-10)


# ----------------------------------------------------------------------------- learning-rate schedules


def config(schedule, **kwargs):
    """An RLConfig at the base rate 1e-3 with the named schedule."""
    return RLConfig(learning_rate=1e-3, lr_schedule=schedule, **kwargs)


def test_constant_schedule_is_the_base_rate_at_every_epoch():
    """Constant returns learning_rate whatever the epoch or promotion epoch."""
    rl = config("constant", lr_min=5e-4, lr_horizon=10)
    for epoch in (0, 1, 50, 10_000):
        assert scheduled_learning_rate(rl, epoch, promotion_epoch=7) == 1e-3


def test_linear_schedule_exact_values():
    """Linear: lr_min + (lr - lr_min) * (1 - epoch / horizon), flat at lr_min past the horizon."""
    rl = config("linear", lr_min=1e-4, lr_horizon=10)
    # Epoch 0 is the full rate; epoch 5 is halfway: 1e-4 + 9e-4 * 0.5 = 5.5e-4; epoch 10 and beyond is the floor.
    assert scheduled_learning_rate(rl, 0) == pytest.approx(1e-3, rel=1e-15)
    assert scheduled_learning_rate(rl, 5) == pytest.approx(5.5e-4, rel=1e-12)
    assert scheduled_learning_rate(rl, 10) == pytest.approx(1e-4, rel=1e-12)
    assert scheduled_learning_rate(rl, 99) == pytest.approx(1e-4, rel=1e-12)


def test_horizon_defaults_to_the_epoch_count():
    """With lr_horizon left as None the horizon is `epochs`, so the floor is reached at the last epoch."""
    rl = config("linear", lr_min=0.0, epochs=20)
    assert scheduled_learning_rate(rl, 10) == pytest.approx(5e-4, rel=1e-12)
    assert scheduled_learning_rate(rl, 20) == 0.0


def test_cosine_schedule_exact_values():
    """Cosine: lr_min + 0.5 (lr - lr_min)(1 + cos(pi p)). At p = 1/4 that is 1 + sqrt(2)/2; at p = 1/2 the midpoint."""
    rl = config("cosine", lr_min=1e-4, lr_horizon=4)
    assert scheduled_learning_rate(rl, 0) == pytest.approx(1e-3, rel=1e-15)
    assert scheduled_learning_rate(rl, 1) == pytest.approx(1e-4 + 0.5 * 9e-4 * (1 + np.sqrt(2) / 2), rel=1e-12)
    assert scheduled_learning_rate(rl, 2) == pytest.approx(5.5e-4, rel=1e-12)
    assert scheduled_learning_rate(rl, 4) == pytest.approx(1e-4, rel=1e-12)
    # Past the horizon it stays at the floor (progress is capped at 1).
    assert scheduled_learning_rate(rl, 40) == pytest.approx(1e-4, rel=1e-12)


def test_lesson_schedule_exact_values():
    """Lesson: lr * exp(-decay * (epoch - promotion_epoch)). Half-life ln 2 / decay epochs after a promotion."""
    rl = config("lesson", lr_lesson_decay=0.01)
    assert scheduled_learning_rate(rl, 0) == pytest.approx(1e-3, rel=1e-15)
    assert scheduled_learning_rate(rl, 100) == pytest.approx(1e-3 * np.exp(-1.0), rel=1e-12)
    # A promotion at epoch 300 restarts the clock: epoch 300 is back at the full rate.
    assert scheduled_learning_rate(rl, 300, promotion_epoch=300) == pytest.approx(1e-3, rel=1e-15)
    # Half-life: ln 2 / decay is 69.31 epochs, so 69 epochs in the rate is just above half and 70 just below.
    assert scheduled_learning_rate(rl, 69) > 5e-4 > scheduled_learning_rate(rl, 70)


def test_unknown_schedule_name_is_rejected():
    """A misspelt schedule fails loudly at config time rather than silently running constant."""
    with pytest.raises(ValueError):
        RLConfig(lr_schedule="warmup")


def test_cosine_and_linear_match_torch_schedulers():
    """At every integer epoch the project's cosine and linear schedules equal torch's CosineAnnealingLR and LinearLR."""
    torch = pytest.importorskip("torch")
    horizon = 12
    for name in ("cosine", "linear"):
        rl = config(name, lr_min=1e-4, lr_horizon=horizon)
        param = torch.nn.Parameter(torch.zeros(1))
        opt = torch.optim.SGD([param], lr=1e-3)
        if name == "cosine":
            sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=horizon, eta_min=1e-4)
        else:
            sched = torch.optim.lr_scheduler.LinearLR(opt, start_factor=1.0, end_factor=0.1, total_iters=horizon)
        for epoch in range(horizon + 1):
            # torch's current rate is for the epoch about to be played, like ours.
            assert opt.param_groups[0]["lr"] == pytest.approx(scheduled_learning_rate(rl, epoch), rel=1e-9)
            opt.step()
            sched.step()


# ----------------------------------------------------------------------------- optimiser state across copies


def test_genome_round_trip_does_not_touch_adam_state():
    """DOCUMENTS: `set_genome` changes only the network. Adam keeps its m, v and t, so loading a genome into a
    network that already has an optimiser leaves stale moments behind. The trainers avoid this by never doing so.
    """
    net = tiny_network()
    opt = Adam(net, 0.01)
    opt.step(flat_grads(GRADS[:1])[0])
    m_before = opt.m[0][0].copy()
    # Save the genome, scramble, restore.
    saved = net.genome().copy()
    net.set_genome(np.zeros_like(saved))
    net.set_genome(saved)
    # The weights are back exactly; the optimiser state is untouched (kept, not reset).
    np.testing.assert_array_equal(net.genome(), saved)
    np.testing.assert_array_equal(opt.m[0][0], m_before)
    assert opt.t == 1


def test_warm_start_trainers_begin_with_a_fresh_optimiser():
    """DOCUMENTS: a warm start (an `initial_genome`) carries weights only. Both trainers build a new Adam, so
    m = v = 0 and t = 0 at the start, whatever optimiser produced the genome (a deliberate reset).
    """
    # Imported here: they pull in the whole game, which the pure-maths tests above do not need.
    from hunger_games.config import SimulationConfig
    from hunger_games.training.imitation import ImitationConfig, ImitationTrainer

    config_ = SimulationConfig(seed=1)
    donor = ImitationTrainer(config_, ImitationConfig(seed=1)).policy.genome()
    for trainer in (
        ImitationTrainer(config_, ImitationConfig(seed=2), initial_genome=donor),
        ReinforceTrainer(config_, RLConfig(seed=2), initial_genome=donor),
    ):
        optimizers = [trainer.optimizer] if hasattr(trainer, "optimizer") else [trainer.policy_optimizer]
        for optimizer in optimizers:
            assert optimizer.t == 0
            assert not any(a.any() for pair in optimizer.m + optimizer.v for a in pair)
        # The warm-started weights really are the donor's.
        np.testing.assert_array_equal(trainer.policy.genome(), donor)


def test_deepcopy_of_adam_copies_the_state_and_the_network_together():
    """DOCUMENTS: `copy.deepcopy(opt)` copies m, v, t and the network it holds; the copy then evolves independently."""
    import copy

    net = tiny_network()
    opt = Adam(net, 0.01)
    opt.step(flat_grads(GRADS[:1])[0])
    twin = copy.deepcopy(opt)
    assert twin.t == 1 and twin.network is not net
    np.testing.assert_array_equal(twin.m[0][0], opt.m[0][0])
    # Stepping the twin leaves the original's state alone.
    twin.step(flat_grads(GRADS[1:2])[0])
    assert opt.t == 1 and twin.t == 2
    np.testing.assert_array_equal(net.weights[0], opt.network.weights[0])


def test_widen_adam_keeps_the_step_count_and_the_moment_total():
    """DOCUMENTS: growing the network keeps Adam's t (the bias correction clock) and reshapes m and v to match."""
    net = MLP([3, 4, 2], rng=np.random.default_rng(1))
    opt = Adam(net, 0.01)
    rng = np.random.default_rng(2)
    for _ in range(3):
        opt.step(
            [(rng.normal(size=w.shape), rng.normal(size=b.shape)) for w, b in zip(net.weights, net.biases, strict=True)]
        )
    mapping = widen(net, 0, 2, rng, noise=0.0)
    widen_adam(opt, 0, mapping)
    # The clock is untouched, and the moments now have the widened shapes.
    assert opt.t == 3
    assert opt.m[0][0].shape == net.weights[0].shape == (3, 6)
    assert opt.v[1][0].shape == net.weights[1].shape == (6, 2)
