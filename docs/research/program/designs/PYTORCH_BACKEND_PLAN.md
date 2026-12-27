# PyTorch as an optional backend: staged plan

Status: PROPOSAL, written 2026-12-26. Nothing here is implemented, benchmarked or launched. It carries out the owner's
decision of 2026-12-26 and refines package E07 and decision OD-1 of [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md). The
checkpoint work it touches is specified in CHECKPOINT_RESUME_DESIGN.md, which is not yet present (in progress, written
by another lane in this folder); `hunger_games/training/checkpoint_io.py` is likewise not yet present (in progress).
This plan refers to the design by name and does not restate it, and stage 7 depends on both landing first.

Revision note (2026-12-26): amended after the independent review (verdict approve with required changes). The changes
are: numba stated as not implemented and its benchmark arm made conditional; the checkpoint files marked as not yet
present; worker environment set in `_worker_setup`; an explicit minibatch-order hook; relative tolerances; an a priori
bound for the PPO parity test; a real power calculation for the equivalence study; three added risks; and the optional
points on entropy conventions, marker registration, cooldown between blocks and Adam flags.

## 0. The decision and what it does not mean

PyTorch is approved as an optional computational backend for advanced architectures and algorithms: regularisation,
alternative optimisers, residual and normalisation layers, convolutional, graph, recurrent, state-space and attention
networks, mixture-of-experts, auxiliary objectives, representation learning, generative and latent-variable models,
parameter-efficient fine-tuning and multi-agent algorithms.

The hand-written NumPy implementation stays a supported reference backend, for five reasons: historical
reproducibility of every run already in the registry, mathematical transparency (the codebase is a teaching codebase
read line by line), education, controlled optimiser comparisons, and numerical validation of the other backend. It is
also the baseline every Torch result is compared with.

Three rules follow, and every stage below serves them.

1. No wholesale migration. Existing configs, run folders, champions and goldens keep working with no Torch installed.
2. Within-backend deterministic reproducibility and cross-backend equivalence are different properties. The first means
   the same seed on the same backend and device gives the same bytes. The second means two backends agree numerically
   (stages 2 to 6, to a stated tolerance) or statistically (section 14, to a stated margin). A Torch run is never
   treated as a replicate of a NumPy run, and results from different backends are never pooled.
3. Speed is measured, not assumed. MPS (Apple's GPU backend) may be slower than CPU for networks this small. Stage 10
   decides device defaults from data.

## 1. What the code does today (the facts the design rests on)

- `hunger_games/brain/mlp.py`: `MLP` holds `weights` and `biases` as lists of float64 arrays, has `forward`,
  `forward_cached`, a hand-written `backward` (returns one `(grad_w, grad_b)` per layer, summed over the batch),
  `genome()` and `set_genome()` (flat vector, layer by layer, weight then bias), and a separate `Adam` class with
  `m`, `v`, `t`, `beta1`, `beta2`, `epsilon`.
- `hunger_games/brain/neural.py`: `NeuralBrain(Brain)` wraps an `MLP`. `decide_index` builds the raw 50-number
  perception vector, applies the input mask, runs `forward`, applies the lesson mask and the optional legal-action mask
  by `np.where(allowed, logits, -1e9)`, takes a `softmax`, and returns `argmax` when `chaos <= 0` or
  `rng.choice(p=...)` otherwise. It stores `last_allowed` for the learners.
- `hunger_games/brain/base.py`: the `Brain` contract (`decide`, `genome`, `set_genome`, `set_masks`, `observe`,
  `on_game_end`, `clone`). Opponents are ordinary `Brain` objects called once per tick per player inside the game.
- `hunger_games/training/ppo.py`: `PPOTrainer` extends `ReinforceTrainer`. `_advantages` is GAE; `_update` normalises
  advantages, computes old log-probabilities with a `1e-12` guard, runs `update_epochs` passes of shuffled minibatches
  with a hand-derived logit gradient (clipped surrogate, entropy bonus), clips the global gradient norm in `_clip`,
  steps a policy `Adam` and a value `Adam`, and computes optional diagnostics (clip fraction, k3 KL, explained
  variance, early stop on `target_kl`).
- Persistence: `save_policy` writes JSON containing `brain_name`, the `neural` config (`asdict(NeuralConfig)`), the flat
  `genome` list, the `value_genome` and `value_hidden`. Only flat float vectors are saved; there is no framework state.
- Config: `NeuralConfig` in `hunger_games/config.py` has `hidden_layers` (64, 32 by default), `activation`,
  `initializer`, `init_scale`, `sparsity`, `input_mask`, `action_mask`, `legal_mask`. It has no backend field.
- Perception and simulation are NumPy. A numba perception backend is NOT implemented anywhere in main: only the
  feasibility study [NUMBA_FEASIBILITY.md](NUMBA_FEASIBILITY.md) exists, describing an uncommitted prototype. Every
  numba statement below is conditional on that backend existing at benchmark time.
- Rollouts use `softmax(logits, temperature=chaos)` (`neural.py` `softmax` and `probabilities`), and a one-hot on the
  argmax when chaos is 0; temperature is therefore part of the policy distribution and is tested in stage 5.
  Rollouts run in worker processes and call each brain one state at a time, so the dominant inference shape is a batch
  of one on the CPU. This matters for every performance claim in stage 10.
- `torch` 2.5.1 with MPS is present in the experiment interpreter and absent from `requirements.txt`.

Two consequences shape the design. First, the genome is the existing interchange format, so cross-backend weight
exchange can reuse it. Second, per-tick single-state inference inside workers is where a GPU helps least, so the
default placement of Torch work must be justified by stage 10 and not assumed.

## 2. Stage 1: shared model and policy interfaces

Goal. Let the NumPy and Torch implementations sit behind one small contract, chosen by `NeuralConfig.backend`
(`"numpy"` default, `"torch"` opt in), without changing any existing call site's behaviour.

Design. Add a `PolicyModel` protocol (a `typing.Protocol`, no inheritance required) with:
`forward(x) -> logits`, `parameter_count`, `genome() -> float64 ndarray`, `set_genome(vec)`, `layer_sizes`,
`describe()`, and `state_schema() -> dict`. The existing `MLP` already satisfies most of this and gains only
`state_schema()`. Add a second protocol, `Learner`, for what the trainers need: `loss_and_grads(batch) -> grads`,
`step(grads)`, `zero_state()`. For NumPy this wraps the existing hand-written `backward` and `Adam`; for Torch it wraps
autograd and a `torch.optim` optimiser. `NeuralBrain` obtains its model from a small factory
`make_model(config, rng)` keyed on `config.backend`. The decision path in a game (`decide_index`) always converts the
perception to a NumPy float64 vector, calls the model, and receives NumPy logits back, so opponents and the game never
see a tensor. Torch is imported inside the Torch module only, behind a guard (section 12).

The legal-action mask, input mask and action mask are applied in one shared function operating on NumPy logits when the
model is called per tick, and on tensors inside the Torch learner; stage 5 tests that the two paths agree.

Files. New `hunger_games/brain/backend.py` (protocols, factory, availability check), `hunger_games/brain/torch_mlp.py`
(Torch MLP, imported lazily), edits to `hunger_games/brain/mlp.py` (add `state_schema`), `hunger_games/brain/neural.py`
(build via factory), `hunger_games/config.py` (the new field, default `"numpy"`; this adds a field and changes no
existing default, but it is a `config.py` edit, so the planning gate applies), `tests/test_backend_interface.py`, and
docs pages for each (`docs/brain/backend.md`, `docs/brain/torch_mlp.md`, `docs/tests/test_backend_interface.md`).

Acceptance tests. (a) With `backend="numpy"`, every existing golden and test passes unchanged and a saved config from
before this change loads (the missing field takes the default). (b) A protocol conformance test runs the same
assertions on both implementations. (c) Importing `hunger_games` with Torch absent succeeds; asking for
`backend="torch"` raises a clear error naming the extra to install.

Effort 3 lane-days. Compute: under 0.2 machine hours (unit tests). Risks. The protocol grows to fit Torch's needs and
makes the NumPy path harder to read; mitigation is to keep the protocol to the eight members above and review it before
stage 2. Adding the field must not change the run-folder shape (the planning gate lists that as a decision).

## 3. Stage 2: forward-pass parity

Goal. Show the Torch MLP computes the same function as the NumPy MLP.

Design. A Torch module whose parameters are float64 by default and whose layout matches the genome order (weight
matrix of shape `(fan_in, fan_out)` as in NumPy, so a matrix multiply `x @ W + b`, not `torch.nn.Linear`'s transposed
convention; a conversion function handles any use of `nn.Linear`). Activations (`tanh`, `relu`, `leaky_relu`,
`sigmoid`, `selu`) are mapped by name and tested one by one, including the constants in `selu` and the `leaky_relu`
slope, which are the usual silent mismatches.

Files. `hunger_games/brain/torch_mlp.py`, `tests/test_torch_forward_parity.py`, docs pages.

Acceptance tests (skipped without Torch). Load one genome into both models, on 1 000 random inputs plus edge inputs
(zeros, large magnitude, the perception mask neutral value). In float64 on CPU the difference of logits must satisfy
`|a - b| <= 1e-12 * max(1, |a|, |b|)` elementwise, a relative tolerance scaled by logit magnitude with an absolute floor
of 1e-12 (both sides use IEEE double arithmetic and differ only in summation order, whose error is a few units of
1e-16 times the magnitude of the sums involved, so an absolute bound would fail spuriously for large inputs, where a
logit of 1e4 legitimately carries rounding of order 1e-12). In float32 the tolerance is 1e-5 relative to the logit scale
(float32 has 24 bits of mantissa, about 6e-8 relative error per operation, and a 50-64-32-16 chain accumulates well
under 1e-5). Every activation, every initialiser, batch sizes 1, 7 and 512, and hidden shapes (64, 32), (16,), (256, 256).

Effort 1.5 lane-days. Compute under 0.1 h. Risks. Weight layout transposition; sparse and orthogonal initialisers
produce the weights in NumPy, and the Torch side must receive them by `set_genome` and not re-draw its own (the
orthogonal initialiser was fixed recently in commit 07ac5d8 and this test covers it). Initialisation parity is by
shared genome, not by shared random stream (section 9).

## 4. Stage 3: gradient verification

Goal. Establish that Torch autograd gradients are correct for this loss, and that the NumPy hand-written backward
agrees with them.

Design. Two independent checks. (a) Finite differences: for a small network (50-8-4) in float64, central differences
with step 1e-6 on a random subset of 200 parameters against the autograd gradient of a scalar loss, relative error
below 1e-6 (central difference truncation error is of order step squared times the third derivative, roughly 1e-12,
and rounding error of order machine epsilon over step, about 1e-10; 1e-6 leaves a wide margin). (b) Autograd against
the NumPy `backward` on the real shapes (50-64-32-16) in float64: relative difference of the flat gradient vector below
1e-10 in the max-norm sense, per layer. In float32 the Torch gradient is compared with a float64 reference, tolerance
1e-4 relative to the gradient norm per layer. The same two checks are the standing template: any future module (GRU,
attention) must pass a finite-difference test before it is used in a run, which is the "determinism check on every
module" of OD-1.

Files. `tests/test_torch_gradients.py`, a helper `tests/gradcheck_utils.py`, docs pages. `torch.autograd.gradcheck` may
be used as a second opinion in float64.

Effort 2 lane-days. Compute under 0.2 h. Risks. Non-differentiable points (relu at 0, the clipped ratio in PPO) make
finite differences disagree at kinks; tests draw inputs away from kinks and check kink behaviour (subgradient
convention) separately. `selu` and `leaky_relu` derivative conventions at zero are documented in the test.

## 5. Stage 4: optimiser-update parity

Goal. Make a Torch optimiser step equal to the NumPy `Adam` step, and define what is equal when it cannot be.

Design. Compare `torch.optim.Adam` against the project's `Adam` over 200 steps from identical parameters and a fixed
gradient sequence. Points that differ in the literature and must be pinned: bias correction (the project applies
`1 - beta^t`), where epsilon sits (added to the square root of the corrected second moment, in the standard form; the
test reads the project code to confirm), epsilon value 1e-8, no weight decay by default, and the order of clipping
before the step. Global-norm clipping uses `torch.nn.utils.clip_grad_norm_` and is compared with `_clip`, including
the case where the norm is below the threshold (no scaling) and the `1e-6`-type guards. Schedules: the existing
learning-rate decay per game and the curriculum resets (Adam-state reset, `lr_floor`, E04) are tested as sequences of
`(step, rate)` and of state resets. AdamW, SGD with momentum and the E03 optimiser interface are tested the same way
against their NumPy counterparts as they land; signSGD, Muon and Shampoo (A05 to A07) are NumPy-implemented and only
cross-checked, since they need not exist in Torch.

Acceptance tests. In float64: parameter difference after 200 steps below 1e-12 absolute (each step's error is
epsilon-level and does not grow for a contraction like Adam's normalised step; the bound is tested, not assumed). In
float32: below 1e-5 relative. Reset behaviour: after a state reset the next step equals a fresh optimiser's first step
exactly.

Files. `hunger_games/training/torch_optim.py` (a thin adapter implementing the `Learner.step` contract; the E03
interface is the shape it follows), `tests/test_torch_optimizer_parity.py`, docs pages.

Effort 2 lane-days. Compute under 0.2 h. Risks. `torch.optim.Adam` implementations (foreach, fused, capturable) differ
in rounding; tests pin the single-tensor path with `foreach=False`, `amsgrad=False` and `maximize=False` (the defaults, pinned so a
library change cannot alter them silently), `weight_decay=0`, and the benchmark (stage 10) measures any faster
path separately and re-runs the parity test with it before use.

## 6. Stage 5: action masking and policy-distribution parity

Goal. Same log-probabilities, entropy and sampled actions for the same masked logits and the same uniform draws.

Design. The NumPy path uses `-1e9` for forbidden actions, `softmax` with max subtraction, a `+1e-12` guard inside the
log, and `rng.choice(p=...)` for sampling. Torch has `log_softmax` and `torch.distributions.Categorical`, which use
`-inf`-safe arithmetic and differ from the guard. The plan fixes one definition for the Torch learner:
`log_softmax` of masked logits with the mask value `-1e9` (same value, so ratios match). Entropy conventions differ and
are pinned: NumPy computes the update entropy as `-(p * log(p + 1e-12))` (`ppo.py` `_update`, where `log_probs` is
`log(probs + 1e-12)`), while the diagnostic `_batch_entropy` uses the same guard; the Torch learner reproduces the
guarded form in the parity path (so the numbers agree to 1e-10) and offers the exact `-(p * log p)` with
`0 log 0 = 0` only as a labelled option, whose difference from the guarded form is measured and recorded. Temperature:
rollouts use `softmax(logits / chaos)` and a one-hot at chaos 0, so the parity tests cover chaos in {0, 0.1, 0.5, 1,
2}, including the one-hot case, where log-probabilities are not defined for unchosen actions and the test compares the
chosen action only. The differences from the NumPy `1e-12` guard (about 1e-12 in
log-probability for ordinary probabilities, large only for probabilities below 1e-12, which the mask value forces to
exactly 0 or about 1e-434) are quantified in a test and recorded. Sampling parity uses shared uniforms: draw `u` from the
project's NumPy generator and select the action by inverse cumulative distribution on both sides, so the same `u` and
the same probabilities select the same action. The existing `rng.choice` is not reproduced by Torch's sampler, and the
plan does not try to: the per-tick game path stays NumPy and keeps `rng.choice`. Shared-uniform inverse-CDF is used only
in tests and in the learner's own sampling if one is ever needed.

Acceptance tests. Over 10 000 random logit rows with random lesson masks and legal masks (including the all-but-one
action case and a row where only one action is allowed): log-probability of the chosen action differs by under 1e-10
in float64 (1e-5 in float32); entropy under 1e-10 (1e-5); chosen action identical in 100 percent of draws except draws
within 1e-12 of a cumulative boundary, which are counted and must number zero in float64 at this sample size.
Masked actions have probability exactly 0 and are never sampled.

Files. `hunger_games/brain/policy_dist.py` (shared masking and distribution helpers for both backends),
`tests/test_policy_distribution_parity.py`, docs pages.

Effort 2 lane-days. Compute under 0.1 h. Risks. Changing the NumPy path to share the helper would alter results of
the reference backend; the helper must be introduced for Torch and tests only, with the NumPy code left as is, unless a
separate byte-for-byte golden shows no change.

## 7. Stage 6: PPO loss and value-function parity

Goal. The Torch PPO update equals the hand-derived NumPy update for one minibatch, one epoch and one full update.

Design. Implement the loss in autograd: clipped surrogate `min(r A, clip(r, 1-c, 1+c) A)` with advantage
normalisation `(A - mean) / (std + 1e-8)`, entropy bonus, value loss `mean((v - target)^2)` as in the NumPy code, the
GAE recursion (reuse the NumPy `_advantages` on NumPy arrays; do not rewrite it in Torch, since it is a sequential
scan over rewards and shares no cost with the learner), the diagnostic KL (k3), clip fraction, explained variance and
`target_kl` early stop. Gradient flow through the clip: the NumPy code multiplies by an `active` indicator
`(ratio * adv <= clipped * adv)`; autograd's `min` and `clamp` give the same gradient except exactly at the tie, where
the NumPy rule picks the unclipped branch. The test uses a tie-break rule written to match, and counts tie rows.

Acceptance tests. For identical network weights, minibatch, advantages and old log-probabilities, in float64: scalar
policy loss, value loss and entropy agree to 1e-12, per-layer gradients to 1e-10 relative, and after one optimiser
step parameters agree to 1e-10. After a full update of 4 epochs on a recorded 64-game batch with a fixed minibatch order,
the policy genome difference is bounded by a figure derived before any Torch run: run the existing NumPy
`PPOTrainer._update` twice on the recorded batch in float64, once as is and once with a different but valid summation
order (for example the matrix products evaluated in a different association or with the batch rows summed in reverse
order), take the maximum absolute genome difference, and freeze 10 times that as the bound. That figure measures how much
rounding alone moves a NumPy update, so it is the honest scale for Torch against NumPy; it is not measured on the first
Torch run and then adopted, which would fit the test to the implementation. The derived figure and the date it was
computed are written into the test. Injection point for the fixed order: `PPOTrainer._update` draws `self.rng.permutation(count)` inline. The plan's default
is a test-only subclass of `PPOTrainer` that replaces `self.rng` with a stub whose `permutation` returns the recorded
order, so the NumPy `_update` stays untouched (consistent with the stage 1 rule); the Torch trainer takes the order
through an explicit constructor argument. The stub depends on the call remaining `self.rng.permutation`, and a test
asserts that, so a later edit that changes the call fails loudly. The alternative, if a stub is judged too fragile, is
a one-line behaviour-preserving hook `_minibatch_order(count)` in the NumPy trainer, proven by the goldens; that edits
the NumPy file and is adopted only on the owner's decision.

Files. `hunger_games/training/torch_ppo.py` (a `PPOTrainer` variant or a learner strategy that `PPOTrainer._update`
delegates to; the choice is made in the stage-1 review; the NumPy `_update` stays untouched under the default injection above),
`tests/test_torch_ppo_parity.py`, a recorded fixture in `tests/fixtures/`, docs pages.

Effort 3.5 lane-days. Compute under 0.6 h. Risks. Float32 divergence over many updates is real and is not a bug; this
stage separates implementation error (float64 mismatch) from numerical drift (float32). Chaotic amplification means
long-run trajectories will still differ; that is what section 14 handles statistically.

## 8. Stage 7: checkpoint compatibility and versioning

Goal. Weights and optimiser state move between backends where that is meaningful, and every file says what wrote it.

Design. The flat float64 genome is the cross-backend weight format, because it is already what `save_policy` writes and
what the GA, NEAT and imitation code read. Rules:

- Export: a Torch MLP writes the same JSON as today plus new keys `backend` ("torch"), `schema_version`, `dtype`,
  `torch_version`, `device_at_save`, and `layer_sizes`. Old files lack these keys and are read as
  `backend="numpy"`, `schema_version=1`.
- Import: a NumPy champion loads into a Torch model through `set_genome` (always allowed, exact in float64, rounded in
  float32 with the rounding recorded). A Torch champion exports its genome in float64 to NumPy.
- Architectures with no flat-MLP form (recurrent, attention, GNN) save a `state_dict` as a separate `.pt` file plus a
  JSON header with the same keys, and are loadable only on Torch; the header says so, and loading them with
  `backend="numpy"` raises a clear error.
- Optimiser state and curriculum state: a NumPy `Adam` (`m`, `v`, `t`) maps to the Torch optimiser state for the plain
  MLP (conversion tested in stage 4). Cross-backend resume of optimiser state is supported only for that case and is
  flagged `resumed_across_backends: true` in the record, because the resumed run is a different experiment from an
  uninterrupted one. Other architectures resume on their own backend only.
- Resume within a backend must restore the generator states (section 10) so that resumed and uninterrupted runs agree
  on the same backend and device; that mechanism, the checkpoint cadence, atomic writes and the run-folder layout are
  specified in CHECKPOINT_RESUME_DESIGN.md. This plan adds only the backend fields above to whatever schema that
  design defines, and a schema version bump rule: a new key that old readers can ignore is a minor bump; a changed
  meaning is a major bump and old files are read through an explicit migration function with a test per version.

Acceptance tests. Round trip NumPy to Torch to NumPy returns the identical genome in float64 (bitwise). A file from
the current main (a recorded champion) loads on both backends and gives logits within the stage-2 tolerance. A file
with an unknown major schema version is refused with a message. A Torch-only checkpoint refuses a NumPy load. The
resume test for a Torch run (same backend, CPU, float64) reproduces the uninterrupted run's genome bitwise after
5 updates.

Files. `hunger_games/training/checkpoint_io.py` (not yet present; in progress in the checkpoint lane, which owns that
module; stage 7 cannot start until it and CHECKPOINT_RESUME_DESIGN.md exist; this plan adds fields and conversion functions and does not add a second I/O path), `tests/test_checkpoint_backend.py`,
docs pages.

Effort 2 lane-days (excluding the checkpoint design itself). Compute under 0.2 h. Risks. The two lanes edit the same
file; sequencing is: the checkpoint design lands first, then stage 7 rebases onto it. Silent dtype change on import is
the main hazard, so dtype is always written and checked.

## 9. Stage 8: random-number management and reproducibility

Goal. Know exactly what is reproducible, state it per backend and device, and never let an unseeded draw into a run.

Design. Three levels of claim, tested separately.

1. Within-backend, same device, same library versions: bitwise reproducible. NumPy: the existing `default_rng` streams.
   Torch CPU float64: set `torch.manual_seed`, use explicit `torch.Generator` objects per component (initialiser,
   minibatch order, dropout masks, noise) and never the global generator, call
   `torch.use_deterministic_algorithms(True)`, set `torch.set_num_threads` to a recorded value (CPU reduction order
   depends on thread count), and for CUDA-style settings the environment variable `CUBLAS_WORKSPACE_CONFIG` is noted
   as not applicable on this machine.
2. Torch MPS: not guaranteed deterministic. Some Metal kernels use atomics and some operations fall back to CPU or are
   unimplemented. Policy: MPS runs are labelled `device=mps`, `deterministic=false` unless a test on that exact
   workload shows bitwise repeatability over 3 repeats, which is then recorded as measured and not as a promise.
   `PYTORCH_ENABLE_MPS_FALLBACK=1` is set explicitly, and the number of fallback operations is logged.
3. Cross-backend: no bitwise claim. Seeds do not map between NumPy `PCG64` and Torch's generators. Two arms that must
   start from the same weights get them by the shared genome (stage 1), and two arms that must see the same game
   randomness share the game seed (the simulation is NumPy on both). Minibatch order is generated by the NumPy
   generator on both backends and passed to Torch as indices, so batch composition is identical across backends in
   the equivalence study. Dropout and noise masks are generated by NumPy and uploaded in the parity tests and drawn by
   Torch generators in production runs, the latter labelled as Torch-stream runs.

Every run folder records: backend, device, dtype, torch version, numpy version, thread count, deterministic flag, and
the seeds of each generator. Worker processes get their own seeds as today; Torch in worker processes uses one thread
per worker to avoid oversubscription, which is both a determinism and a speed requirement.

Acceptance tests. Two identical Torch CPU runs of 3 PPO updates produce identical genomes (bitwise). The same with
2 threads against 1 thread is run and its result recorded (expected to differ in the last bits for float32; this
determines whether the thread count must be fixed). An MPS repeat test of the same kind is reported, pass or fail,
without being required to pass. A test that no code path calls the global Torch generator (an audit by grep plus a
runtime check that the global state is unchanged across an update).

Files. `hunger_games/brain/torch_rng.py`, edits to the run-record writer, `tests/test_torch_reproducibility.py`, docs.

Effort 1.5 lane-days. Compute under 0.3 h. Risks. Library upgrades change bits; the torch version is part of the record
and the interpreter is pinned for a campaign. MPS nondeterminism may make some Torch results unrepeatable; the plan
accepts that for exploratory arms and requires CPU for any confirmatory claim unless MPS repeatability was shown.

## 10. Stage 9: CPU and MPS execution

Goal. Decide where each piece of Torch work runs, and make it fail soft.

Design. Separate three jobs. (a) Rollout inference inside game workers: one state per call, many workers. Default to
the NumPy forward pass on a copied float64 genome even for Torch-trained models (the genome export is cheap), or to
Torch on CPU with one thread; a tiny network on MPS pays a launch and transfer cost per tick that is larger than the
compute. The default is `rollout_device="cpu"`, and MPS rollouts need a benchmark showing a gain. Architectures that
cannot be exported to NumPy (recurrent, attention) run Torch on CPU in the worker. (b) Learner update: a few thousand
rows per update, minibatches of the configured size. This is where MPS might help for large networks; the learner
device is a separate setting, `learner_device`, default `"cpu"`. (c) Data movement: batch tensors are built once per
update, moved once per update (not per minibatch), and parameters are copied back to the host only when needed for
rollouts (once per iteration). Config keys: `NeuralConfig.backend`, `NeuralConfig.torch_device` (`"cpu"`, `"mps"`,
`"auto"`), `NeuralConfig.torch_dtype` (`"float64"`, `"float32"`). MPS does not support float64 tensors, so MPS implies
float32; requesting `mps` with `float64` is an error, not a silent cast. Any unsupported-op error falls back to CPU
for that op if the fallback variable is set, and the run is labelled with the fallback count. If MPS is unavailable
the run stops with a message unless `auto` was chosen, in which case it uses CPU and records that it did.

Acceptance tests. Device selection logic is unit tested with mocked availability. On this machine: a 3-update run on
CPU and on MPS completes, device and dtype are recorded, a fallback count is reported, host and device parameters agree
to float32 tolerance after the run. A forced error path (MPS requested, unavailable) raises the documented message.

Files. `hunger_games/brain/device.py`, edits to the learner and to worker setup, `tests/test_torch_device.py`, docs.

Effort 3 lane-days. Compute under 1 h. Risks. Thermal throttling on a laptop-class machine confounds MPS timing
(the stage-10 gate handles it). The project's worker pool (`hunger_games/training/common.py`, around line 1143) starts
workers with spawn, the macOS default, not fork, so nothing set in the parent process before the pool is created is
inherited by a worker's Torch. The environment is therefore set inside the pool initialiser `_worker_setup`, which runs
first in every worker: it sets `OMP_NUM_THREADS=1` and `PYTORCH_ENABLE_MPS_FALLBACK=1` in `os.environ` before Torch is
imported, then calls `torch.set_num_threads(1)` once Torch is imported. A test spawns a pool with a Torch policy, reads
the thread count and the environment back from inside a worker, and fails if they are not 1 and 1.

Float32 to float64 rule for NumPy per-tick inference. A float32-trained model that is exported for NumPy rollouts is
converted once per update by `float64(weights_float32)`, an exact widening (every float32 value is representable in
float64), and the NumPy forward then runs in float64. The logits therefore differ from the Torch float32 forward by the
float32 rounding of the Torch side, bounded by the stage-2 float32 tolerance, and the action chosen can differ from what
Torch float32 would choose only when two probabilities are within that tolerance. The rule is recorded in the run
record (`rollout_precision: float64_from_float32`), and a test measures the fraction of ticks where the argmax differs
between the two paths on a recorded batch; it is reported, with a bound of 1 in 10 000 ticks for the default recipe.

Never pickle Torch objects into workers. Tasks sent to workers carry the flat float64 genome and the configuration (plain
data), and the worker rebuilds the model inside the process. Modules, tensors, optimisers and generators are never
sent: pickling tensors under spawn is slow and can silently carry device state (an MPS tensor cannot be unpickled in a
process without the same device). A test asserts that no task payload contains an object whose class module starts with
`torch`, by walking the payload before submission.

## 11. Stage 10: precision and performance benchmarking

Goal. Measure, on representative IHG workloads, whether Torch (CPU or MPS, float64 or float32) is faster or slower than
the NumPy reference, and where the time goes. No claim of speed is made before this stage reports.

Protocol. Pre-registered here so the result cannot be fitted afterwards.

Workloads (each is one PPO iteration on the standard arena at the default 24 max_days, 64 games, default reward and
lesson settings, a fixed seed, a fixed warmed-up starting genome so the game states are comparable):
- W-A: the default MLP, hidden (64, 32), PPO.
- W-B: a larger MLP, hidden (256, 256, 128), PPO.
- W-C: one architecture only Torch makes practical, the entity-attention block of the F-campaign (E08), at the size the
  campaign would use. The NumPy side for W-C is a hand-written forward pass only if it exists; otherwise W-C reports
  Torch alone, plus its cost relative to W-A, and no cross-backend speedup is claimed for it.

Arms: NumPy float64; Torch CPU float64; Torch CPU float32; Torch MPS float32 (learner only; rollouts on CPU, as in
stage 9); Torch MPS float32 including MPS rollouts as a separate diagnostic arm. That is five arms. If and only if the
numba perception backend has been integrated by then (today it has not: see the facts section), NumPy with numba is
added as a sixth arm for W-A and W-B, because numba changes the shares of the iteration and the question "does Torch
speed up the whole iteration" has the answer "of what?". Without it the benchmark runs five arms and says that the
speed-up is relative to the unaccelerated simulation.

Metrics: wall-clock per iteration, broken down by phase timers (the phase timers of E01 are a prerequisite; where they
do not exist yet, this stage adds them): simulation, perception, opponent decisions, learner-policy inference during
rollouts, learner forward, learner backward, optimiser step, data movement (host to device, device to host,
tensor construction), and everything else. The sum of phases must equal total time within 3 percent or the breakdown is
rejected. Also peak resident memory, and for MPS the fallback count.

Design: interleaved repetitions in blocks (arm order permuted within each block, which holds every arm, so 5 arms or 6 if
numba exists), at least 7 blocks per
workload (about 3.5 hours of iteration time in all for W-A and W-B, small because one iteration at 64 games is minutes;
the first iteration of each arm is discarded as warm-up, since it includes Torch kernel and, if present, numba compilation). The 210 s
cooldown applies between every pair of consecutive arm runs inside a block as well as between blocks (the thermal state
a run leaves behind is the thing being controlled, and blocks are only a grouping for the permutation), and the macOS
thermal gate of the orchestrator applies before each; a repetition that starts hot is
discarded and logged, not averaged. The machine is otherwise idle (the orchestrator's single-job rule).

Analysis: per-phase median with a bootstrap 95 percent interval over blocks, the ratio of whole-iteration time to the
NumPy float64 arm with its interval, and an Amdahl-style statement of the largest speedup achievable by accelerating
the learner alone given the measured learner share. The decision rules are stated in advance: Torch CPU is adopted as
the default Torch device unless MPS is faster than CPU on the whole iteration with the interval excluding 1 for the
workload in question; a speed difference below 10 percent on the whole iteration is called no difference. Float32
against float64 additionally reports the quality check (stage 6 tolerances) and, if float32 is to be used in a
confirmatory run, it is covered by the equivalence study.

Files. `experiments/benchmark_backends.py`, results under `docs/results/` per the repository's convention,
`docs/experiments/benchmark_backends.md`.

Effort 3 lane-days. Compute: expected 8 machine hours (7 blocks, 5 to 6 arms, 3 workloads, with cooldowns and the
discarded repeats), conservative 12. Risks. Thermal throttling; background processes; Torch first-call overheads
mistaken for steady state; W-C has no NumPy partner. Mitigation as above.

## 12. Stage 11: extensibility

Goal. Make adding a new architecture a recipe, not a design decision each time.

A new architecture module (for example a GRU, an attention block, a GNN) is added by: writing one `torch.nn.Module`
whose `forward` takes the observation interface of E08 (vector, history stack or entity set) and returns logits and a
value; registering it in a model registry keyed by name; passing the three standing tests (stage-3 finite-difference
check, a forward determinism check, a save and load round trip); providing a parameter count and a `describe()`; and a
docs page and a test page. No change is needed in the game, the perception code or the trainers, because they speak
only the `PolicyModel` and `Learner` contracts. Optimiser, regulariser and auxiliary-loss variants are `Learner`
options on the Torch side first, and enter NumPy only if they are small enough to read line by line and are wanted as a
teaching or validation reference (for example AdamW, already planned in NumPy as E03).

What stays NumPy-only. The game, perception, world and every genetic and NEAT component; the reference MLP, its
hand-written backward and Adam; the goldens; the statistical and reporting code; the teaching pages. What is Torch-only:
architectures that have no flat-vector form, autodiff-dependent objectives (generative, contrastive and latent-variable
models), and large-model experiments. The `numpy` backend must refuse a Torch-only architecture rather than emulate it.

Effort 1.5 lane-days (registry, template, one worked example docs page). Compute under 0.2 h. Risks. Registry sprawl; the
rule is that an architecture enters only with a matrix row that needs it.

## 13. Dependency policy

- PyTorch is an optional extra. In `pyproject.toml` it appears as an extra named `torch` (and is listed in a
  `requirements-torch.txt`), never in `requirements.txt`. The default install, the quickstart and the CI path need no
  Torch.
- All imports of `torch` are inside `hunger_games/brain/torch_*.py` and `hunger_games/training/torch_*.py`, and a
  single `torch_available()` function in `backend.py` wraps `importlib.util.find_spec`. Importing the package never
  imports Torch.
- Tests that need Torch are marked with a `requires_torch` marker, registered in the `markers` list of `pyproject.toml`
  (and `--strict-markers` kept on, so a misspelled marker fails instead of silently selecting nothing), and skipped with a stated reason when it is
  missing (`pytest.importorskip` at module top). The CI and the pre-commit gate run the full suite both with and
  without Torch (the without-Torch run proves the optional contract and that the skip list is the expected size).
- The Torch version is pinned for each campaign in the run record; the tested range is stated in the docs (currently
  2.5.1). A version bump re-runs stages 2 to 6.
- Lint: Ruff configuration is unchanged; `torch` is a known third-party module, no `noqa` is added.
- The README states that results are labelled by backend and that the NumPy backend is the default.

## 14. Cross-backend equivalence study

Purpose. Stages 2 to 6 show the implementations compute the same functions on the same inputs. They do not show that
whole training runs, which amplify rounding differences through chaotic game dynamics and different random streams,
produce the same distribution of outcomes. Whether they do is an empirical question and the only way to justify using a
Torch result as evidence about a NumPy-validated recipe.

Design. Arms: NumPy float64 (the registry's reference recipe, for example the S64 recipe) against Torch CPU float64,
and separately against Torch float32 (CPU) and, if used, Torch MPS float32. Each arm uses the same fresh seed block
(game seeds shared across arms, as in paired designs, so the arms see matching initial worlds; weights start from the
same genome per seed; minibatch order from the shared NumPy stream). The run is the unit of analysis: one run gives one
outcome (the final tournament win rate or the registry's primary endpoint), and the seeds are the replicates. Games
within a run are not independent replicates and are not used as the sample size.

Statistical equivalence here means the two backends' run-level mean outcomes differ by less than a pre-set margin delta,
established by two one-sided tests (TOST) at alpha 0.05, equivalently the 90 percent confidence interval of the mean
paired difference lying inside (-delta, +delta). The result is reported as the interval, the margin, the number of pairs
and the verdict (equivalent, not shown equivalent, different), never as "no significant difference". "Not shown
equivalent" does not mean the backends differ; it means the study could not tell.

Basis for the variance. The run-level standard deviation is not taken from the NumPy arm of this study alone. The prior
basis is the 6F run-level standard deviation of the O3 endpoint (log iterations to criterion), sigma = 0.394 in natural
log units (see [CURRICULUM_OPT_ROADMAP.md](CURRICULUM_OPT_ROADMAP.md) and the 6F stage 2 results it cites); the
frozen plan restates it and the first block of runs may revise it, with the revised value and the reason recorded
before the remaining runs launch. Pairing by shared game seed and shared starting genome does not make a NumPy run and a
Torch run follow the same trajectory: the random streams differ after the first sampled action (sampling is the NumPy
`rng` in both, but the learner's floating point differs and chaotic dynamics amplify it), so the two outcomes of a pair
behave as nearly independent draws. The planning value of the paired-difference standard deviation is therefore
sd_d = sqrt(2) * sigma = 0.557 (the independent-streams value), not sigma; it is replaced by the observed value only
for the final interval, not for the sample-size choice. Any gain from shared initial worlds is treated as a bonus and
not counted.

Margin. delta is the larger of (a) the smallest difference the program already treats as meaningful for the endpoint
(STATISTICAL_REPORTING_STANDARD.md) and (b) 0.5 sigma = 0.197 log units (a ratio of 1.22 in iterations to criterion).
It is fixed before any Torch run.

Power calculation. For a TOST on a paired difference with true difference d, level alpha and n pairs, the interval falls
inside (-delta, +delta) with probability at least 1 - beta when

n >= ((z(1 - alpha) + z(1 - beta / 2)) * sd_d / (delta - |d|))^2, plus about 2 for the t distribution.

Worked values, sd_d = 0.557, delta = 0.197 (0.5 sigma), true d = 0:
- alpha 0.05, power 0.8: n = ((1.645 + 1.282) * 0.557 / 0.197)^2 = 68.5, so about 71 pairs.
- True d = 0.1 sigma = 0.039 (a small real backend difference the study should still accept): delta - |d| = 0.158, n =
  ((2.927) * 0.557 / 0.158)^2 = 106.5, so about 108 pairs.
- Three Torch arms with Bonferroni alpha 0.05 / 3 = 0.0167 (z = 2.128) and power 0.9 per arm (z(0.95) = 1.645, so that
  all three succeed with probability near 0.73 if independent), d = 0: n = ((2.128 + 1.645) * 0.557 / 0.197)^2 = 113.8,
  so about 116 pairs per arm.
- A wider margin of 1 sigma = 0.394 (a ratio of 1.48), alpha 0.05, power 0.8, d = 0: n = ((2.927) * 0.557 / 0.394)^2 =
  17.1, so about 19 pairs.
The earlier draft's 12 pairs at a 0.5 sigma margin was wrong: the 90 percent half-width at 12 pairs is
1.7 * 0.557 / sqrt(12) = 0.27 log units, which is 0.7 sigma, wider than the 0.5 sigma margin; it could not have certified
equivalence at that margin even for a true difference of zero.

Multiplicity. The arms are tested under a fixed order. The primary test is Torch CPU float64 against the NumPy reference
at alpha 0.05 (one test, no adjustment, because it is the only confirmatory equivalence claim). The two secondary arms,
Torch CPU float32 and Torch MPS float32, are tested only if the primary passes (fixed-sequence gatekeeping, which
preserves the family-wise error rate without a penalty on the first test), and, because they are secondary, at the
wider margin of 1 sigma with Holm adjustment over the two (alpha 0.025 for the smaller p-value first). If the primary
fails, the secondaries are descriptive only.

Study size, stated plainly. A confirmatory equivalence study at the 0.5 sigma margin is large: one arm needs about 71
pairs, which is 142 runs, and the three-arm Bonferroni version needs about 116 pairs per arm, which is 464 runs. At the
registry's S64 median of 1.33 h per run plus the 210 s cooldown (about 1.4 h per run), 464 runs is about 650 h, which is
roughly a third of the roadmap's entire plannable capacity (2,176 h expected). The options are:
1. Full design: three arms, 0.5 sigma margin, Bonferroni, 116 pairs per arm: about 464 runs, 650 h expected, 975 h
   conservative. Not recommended; it exceeds what the program can afford for a validation of a backend.
2. Wider margin with justification: 1 sigma (ratio 1.48), which is about the size of the effects the program already
   calls "no practical difference" in its efficiency endpoints and well below the effects it calls large (the 6F
   schedule effect was +0.56 log). Three arms, Bonferroni, power 0.9: n = ((2.128 + 1.645) * 0.557 / 0.394)^2 = 28.4, so
   about 31 pairs per arm, 124 runs, about 174 h expected, 260 h conservative.
3. Fewer arms (recommended default): primary arm Torch CPU float64 only at the 0.5 sigma margin, alpha 0.05, power 0.8:
   71 pairs, 142 runs of which the NumPy reference arm is 71 and the Torch arm 71; about 199 h expected, 300 h
   conservative. The two secondary arms are then run at the 1 sigma margin with Holm at alpha 0.025: n =
   ((1.960 + 1.282) * 0.557 / 0.394)^2 = 21, so about 23 pairs each, reusing the first 23 reference runs, so 23 new runs
   each, 32 h each. Total 142 + 46 = 188 runs, about 263 h expected, 395 h conservative.
4. Reuse of the shared S64 reference arm W08: W08 has 8 fresh seeds (47 to 54). If the recipe, code and seed block of
   W08 match the equivalence study exactly, those 8 runs serve as the first 8 reference pairs, which saves 8 runs, about
   11 h. It cannot cover the 71 reference runs the primary arm needs, so the saving is small and the study must still run
   about 63 new reference runs. Reuse is a decision for the registry owner; the plan does not assume it.
The plan adopts option 3 for the budget below, with option 2 as the fallback if the owner judges 263 h too much, and
asks the owner to choose between them before anything is launched. A placebo arm (NumPy against NumPy on a different
seed block) is dropped for cost; the calibration it would give is replaced by the existing between-seed spread and the
a priori summation-order bound of stage 6. A secondary, cheap check compares trajectories (per-update reward, entropy and
KL curves) by between-seed spread overlays.

Where equivalence is established it licenses reading a Torch result on the same recipe as evidence about that recipe
within the tested margin, with the label retained. It does not license pooling the runs in one estimate.

Compute: option 3 above, 188 runs at about 1.4 h each: about 263 h expected, 395 h conservative (1.5 times). With W08
reuse of 8 runs, about 252 h and 380 h. Sequential gating means the secondary arms (46 runs, 64 h) are launched only if
the primary passes.

Effort 2.5 lane-days (power calculation script, analysis script, frozen plan, results page); the compute and review are separate.

## 15. Labelling of findings

Every registry row and every FINDINGS entry produced from a run carries `backend`, `device`, `dtype`,
`torch_version` (or `none`), `deterministic` and `equivalence_status`. The finding identifier suffix convention is
`-np` and `-pt` where both exist for the same question. A finding backed by Torch runs has its claim text start with
the backend (for example "On the PyTorch backend, ..."); a finding backed by both states how they were compared
(the section 14 verdict) or says they were not compared. The reproducibility package lists the interpreter and Torch
version per campaign. A comparison across backends in a results page is flagged as a backend contrast and is never
presented as a replication of an earlier NumPy result unless section 14 shows equivalence for that recipe and endpoint.
Goldens stay NumPy; a Torch golden is a separate file labelled with its backend and device.

## 16. Effort and compute summary

| Stage | Content | Lane-days | Machine hours (expected / conservative) |
| --- | --- | --- | --- |
| 1 | Shared model and policy interfaces | 3.0 | 0.2 / 0.3 |
| 2 | Forward-pass parity | 1.5 | 0.1 / 0.2 |
| 3 | Gradient verification | 2.0 | 0.2 / 0.3 |
| 4 | Optimiser-update parity | 2.0 | 0.2 / 0.3 |
| 5 | Action masking and distribution parity (incl. temperature, entropy conventions) | 2.0 | 0.1 / 0.2 |
| 6 | PPO loss and value parity (incl. the order hook and the a priori bound) | 3.5 | 0.6 / 0.9 |
| 7 | Checkpoint compatibility and versioning | 2.0 | 0.2 / 0.3 |
| 8 | Random-number management | 1.5 | 0.3 / 0.5 |
| 9 | CPU and MPS execution (incl. worker setup, pickling test, float32 rule) | 3.0 | 1.0 / 1.5 |
| 10 | Benchmarking | 3.0 | 8.0 / 12.0 |
| 11 | Extensibility | 1.5 | 0.2 / 0.3 |
| 12 | Cross-backend equivalence study (section 14, option 3) | 2.5 | 263 / 395 |
| Total | | 27.5 | about 274 / 412 |

Reading the table. The engineering stages 1 to 11 are 25.0 lane-days and about 11 machine hours (17 conservative), almost all of it the
stage-10 benchmark. The equivalence study is the one large compute item: about 263 h expected, 395 h conservative under
option 3 of section 14, which is more than twenty times the rest of the plan together, and the owner should decide
between its options before launch. Against the roadmap: E07 is budgeted at 5 to 8
lane-days for the P0 "autodiff substrate"; the P0 slice of this plan (stages 1, 2, 3, 5, 8 and a minimal 7 and 9) is
about 13 to 15 lane-days, which is above E07's budget by 5 to 10 lane-days. The roadmap should therefore either raise
E07 to 13 to 15 or treat stages 4, 6, 10, 11 and 12 as P1 additions. This is flagged for the owner. These figures are
estimates from code reading, not measurements, and carry the same low-to-high uncertainty as the roadmap's engineering
estimates (plus or minus about 30 percent).

## 17. Dependencies on this plan

Roadmap packages ([ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md)) and matrix rows
([matrix_F_to_I_and_sim.md](matrix/matrix_F_to_I_and_sim.md), [matrix_A_to_E.md](matrix/matrix_A_to_E.md)):

| Stage | Needed by |
| --- | --- |
| 1 | E07, E08, every Torch row; the model registry of stage 11 |
| 2, 3 | E07 (the "determinism check on every module" of OD-1); W26 architecture core (F02, F13, F16-F18, F20, F24, F25) |
| 4 | W23, W40, W54 only if run on Torch (the NumPy optimisers need no stage 4); required for any Torch run that claims to reproduce a NumPy recipe |
| 5, 6 | Any Torch PPO arm: W26, W44, W49, W58; the equivalence study |
| 7 | W26 and every long Torch run (resume), the flagship harness E15 if it uses Torch models, champion import for W05 interpretability on Torch models |
| 8 | Every Torch run recorded in the registry; the equivalence study |
| 9 | W46 (GPU and distributed spikes H15 to H17), benchmark, any MPS use |
| 10 | The device default for every campaign F run; W46 |
| 11 | W44, W45 (probes, generative set), W46 (LoRA, PEFT), W58 |
| 12 | Any claim that a Torch result confirms or extends a NumPy-validated recipe: W31 and W50 if run on Torch, W49 |

Rows that are NumPy-only and independent of this plan: A01 to A13 optimiser arms under E03 (they are NumPy and compared
across optimisers within one backend, which is the "controlled optimiser comparison" the reference backend exists for),
B-campaign regularisers in E05, the C initialiser and activation screens, and all of G (non-learning interpretability on
existing champions).

## 18. Critical path

For campaign F architectures (W26: stacking, GRU, one attention block; W44; W58) the prerequisites are, in order:
stage 1 (interfaces), stage 2 (forward parity, which also validates the Torch MLP baseline the new architectures are
compared with), stage 3 (the gradient test template, applied to each new module), stage 5 (masking and distribution
parity, because every F architecture uses the same masked softmax and a wrong mask is silent), stage 8 (reproducibility
labels in run records), and a minimal stage 7 (a `.pt` save and load with the header). Stage 6 is on the path for any
architecture trained by PPO, but it can overlap with the architecture module work once stage 1 has landed. Stages 4, 9
(MPS part), 10, 11 and 12 are not blockers for the first F runs on Torch CPU float64, which can begin after stages 1, 2,
3, 5, 6 and 8, about 12 lane-days of work; they are blockers only for claims about speed, for MPS use, and for the
statement that Torch results extend NumPy-validated recipes. E08's own work (observation interfaces, the recurrent
trainer path, one attention block; 22 to 30 lane-days) runs in parallel with stages 2 to 6 and joins at stage 3.

The first stage to implement is stage 1 (interfaces and the `backend` field), preceded by a planning-gate plan because it
edits `config.py` and touches more than three files. Stage 2 can start the same day from the Torch MLP skeleton.

## 19. Principal risks

1. Hidden coupling to the NumPy numerics: some code reads `MLP.weights` and `biases` directly (visualisation,
   pruning, growth in `brain/grow.py`, NEAT); these must keep working on NumPy models and be explicitly unsupported on
   Torch models, with a clear error, until ported.
2. Float32 and MPS drift: tolerances in stages 2 to 6 separate bugs from drift, but long runs will diverge; the
   equivalence study is the only defense, and may come back "not shown equivalent".
3. MPS nondeterminism and fallbacks make some runs unrepeatable; confirmatory claims use CPU unless MPS repeatability
   was measured.
4. Speed disappointment: single-state inference in workers and a small network may make Torch slower than NumPy; the
   plan is arranged so that this is a finding, not a failure, because Torch's role is the architectures NumPy cannot
   practically train.
5. Two code paths double the maintenance and test surface; the protocol is kept small and the NumPy path is not
   refactored to share code with Torch except where goldens prove no change.
6. Collision with the checkpoint lane over the same I/O module; sequencing in stage 7.
7. Threading and fork problems in worker pools; one thread per worker and the project's existing start method.
8. Scope creep through the architecture registry; each architecture needs a matrix row that requires it.
9. Version drift: a Torch upgrade changes kernels; the pinned version is in every record and a bump re-runs stages 2 to 6.
10. The teaching purpose: Torch code is shorter and less explicit than the line-by-line NumPy, and the reader is learning
    Python; Torch modules are documented with the same page layout and each cites the NumPy reference they mirror.
11. Torch objects pickled into workers. Under spawn, tensors, modules and optimisers sent as task arguments are slow,
    can carry device state, and an MPS tensor cannot be rebuilt in a process without the device. Rule: workers receive
    the flat genome and plain configuration and rebuild the model inside the worker; a test walks every task payload and
    fails on any `torch` object (stage 9).
12. Float32 to float64 rounding in NumPy per-tick inference of a float32-trained model. Rule: exact widening of the
    weights once per update, NumPy forward in float64, the rule written into the run record, and a measured argmax
    disagreement rate against the Torch float32 forward with a stated bound (stage 9).
13. Temperature. Rollouts use `softmax(logits / chaos)` with a one-hot at chaos 0, not a plain softmax; a parity suite
    that tests only temperature 1 would miss a wrong scaling. Stage 5 tests chaos in {0, 0.1, 0.5, 1, 2} on both
    backends.
14. Equivalence study cost. The honest power calculation makes the confirmatory study about 263 h, not the roughly 67 h
    of the first draft; the owner chooses among the options of section 14 before anything is launched.
