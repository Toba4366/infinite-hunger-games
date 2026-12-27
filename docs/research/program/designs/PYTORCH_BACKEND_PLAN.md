# PyTorch as an optional backend: staged plan

Status: PROPOSAL, written 2026-12-26. Nothing here is implemented, benchmarked or launched. It carries out the owner's
decision of 2026-12-26 and refines package E07 and decision OD-1 of [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md). The
checkpoint work it touches is specified in CHECKPOINT_RESUME_DESIGN.md, which is not yet present (in progress, written
by another lane in this folder); `hunger_games/training/checkpoint_io.py` is likewise not yet present (in progress).
This plan refers to the design by name and does not restate it, and stage 7 depends on both landing first.

Revision 2 (2026-12-26): reorganised into three objectives and a fourth section, after the owner favoured staged
validation and did not approve the 263 h study of revision 1. Objective A (engineering correctness), objective B
(performance benchmarking) and objective C (scientific comparability, the cross-backend study) are kept apart, because
they have different costs, different evidence and different approvals. Section D covers advanced architecture support.
Objective C is now an owner decision package (section 14) with two designs side by side, and NOTHING IN C LAUNCHES
WITHOUT THE OWNER'S APPROVAL. Objectives A and B and section D are engineering work inside the roadmap's E07 and
related packages and need only the usual planning-gate approval.

Revision 1 note (2026-12-26): amended after the independent review (verdict approve with required changes). The changes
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

## 0a. The three objectives and the fourth section

| Part | Question | Evidence | Stages and sections | Approval |
| --- | --- | --- | --- | --- |
| A. Engineering correctness | Does the Torch code compute the same mathematics as the NumPy reference? | Cheap deterministic and numerical tests: forward pass, gradients, finite differences, optimiser updates, losses and regularisation, action masks, initialisation, checkpoint and resume, numerical stability | Stages 1 to 9 | Planning gate only |
| B. Performance benchmarking | Is Torch faster, slower or the same, on which workloads and devices, and where does the time go? | Measured wall time, throughput, memory and thermal behaviour; no assumption that Torch is faster for small networks | Stage 10 | Planning gate; about 9 machine hours |
| C. Scientific comparability | Do whole training runs on the two backends give statistically equivalent research outcomes? | A registered cross-backend study at the run level | Section 14 (decision package) | The owner, explicitly, before any launch |
| D. Advanced architecture support | Can the program train architectures and mechanisms that are impractical to differentiate by hand? | Module tests (stage 3 template), docs, provenance | Stage 11 and section 12a | Planning gate |

Parts A and B can finish without C. A passing A shows the implementations agree on identical inputs; it does not show
that long training runs agree, because rounding differences are amplified by chaotic game dynamics. Only C addresses
that, and until C is approved and complete every Torch result is labelled as a Torch result and is never pooled with,
or presented as a replication of, a NumPy result.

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

## Objective A: engineering correctness (stages 1 to 9)

Only cheap, deterministic or numerical checks belong here; none needs a training campaign. The complete list the stages
below must cover: forward-pass parity (stage 2, including every initialiser, so initialisation parity is by shared
genome and by checking the drawn weights' statistics for each initialiser), gradient and finite-difference checks
(stage 3), optimiser-update parity (stage 4), action masking and the policy distribution including temperature
(stage 5), the PPO loss and value loss and the regularisation terms (stage 6: L2, dropout and observation noise, each
compared with the NumPy implementation when E05 lands, using identical injected masks), checkpoint and resume
(stage 7), random-number handling (stage 8), device placement (stage 9), and numerical stability (added to stage 5:
logits of magnitude 1e4, the `-1e9` mask, a row with a single legal action, probabilities near 0, NaN and infinity
guards, and float32 overflow cases, each with an expected outcome stated before the test is written).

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

Effort 2 lane-days (including the numerical-stability cases). Compute under 0.1 h. Risks. Changing the NumPy path to share the helper would alter results of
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

Effort 4 lane-days (including the regularisation-term comparisons). Compute under 0.7 h. Risks. Float32 divergence over many updates is real and is not a bug; this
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

## Objective B: performance benchmarking (stage 10)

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

Additional measurements for objective B (no result is assumed; each is reported whichever way it falls):
- Inference throughput: forwards per second for the default policy at batch sizes 1, 8, 64 and 512 (the rollout batch
  sizes the code can use: one state per tick per worker today, larger if rollouts are ever batched across players),
  for NumPy float64, Torch CPU float64 and float32, Torch MPS float32 including transfer time. At batch 1 on a
  network of about 7 000 parameters the call overhead of Torch is expected to dominate and NumPy may win; the
  benchmark exists to measure that, not to confirm it.
- Training throughput: learner updates per second and rows per second for the default and the larger MLP and for W-C.
- Network size sweep: hidden width 16, 64, 256, 1024, to locate any crossover between NumPy, Torch CPU and Torch MPS.
- Memory: peak resident set size per arm and per worker, and the MPS allocator figure where Torch reports it.
- CPU use: process CPU time against wall time, thread count, and the effect of one thread per worker against more.
- Total run time and thermal behaviour: wall time of a full 3-iteration run per arm, with the macOS thermal state
  logged before and after; a run that throttles is reported as throttled, not corrected.
- Apple Silicon MPS: reported only for the operations MPS supports; fallbacks counted.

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
confirmatory run, it is covered by objective C if the owner approves it.

Files. `experiments/benchmark_backends.py`, results under `docs/results/` per the repository's convention,
`docs/experiments/benchmark_backends.md`.

Effort 3.5 lane-days. Compute: expected 9 machine hours (7 blocks, 5 to 6 arms, 3 workloads, with cooldowns and the
discarded repeats, plus the inference and size sweeps, which are short), conservative 13. Risks. Thermal throttling; background processes; Torch first-call overheads
mistaken for steady state; W-C has no NumPy partner. Mitigation as above.

## 12a. Section D: advanced architecture support

Purpose. PyTorch is in the project to make architectures and mechanisms practical that are hard to differentiate by
hand: recurrent and state-space layers (backpropagation through time), attention and mixture-of-experts (softmax
Jacobians and routing), convolution and graph networks, normalisation layers, auxiliary and generative objectives,
parameter-efficient fine-tuning, and multi-agent algorithms with several interacting losses. It is not there to replace
the NumPy implementation, and no existing result is re-run on it. The NumPy MLP stays the historical reference, the
golden path, the teaching code and the baseline against which Torch is validated.

Configurability. The backend is a configuration field (`NeuralConfig.backend`, default `"numpy"`), with the device and
precision fields of stage 9. A run's configuration file therefore says which backend produced it, and an old
configuration without the field means NumPy.

Provenance. Every run record carries `backend`, `device`, `dtype`, `torch_version` (or `none`), `numpy_version`,
`thread_count`, `deterministic` (with how it was established), `rollout_precision`, the seeds of each generator, and
whether any optimiser state was resumed across backends. The registry and FINDINGS labels of section 15 are filled from
this record, not from memory.

Reproducibility documentation. The README and a docs page (the reproducibility page named in the roadmap's synthesis
package E16) gain a section stating the three levels of reproducibility of stage 8, the pinned versions, the rule that
backends are never pooled, and how to rerun a Torch result (interpreter, extra, thread count, device). A Torch result
whose reproducibility level is "same device, bitwise" is distinguished from one that is "statistical only".

## 12. Stage 11: extensibility (the engineering of section D)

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

Effort 2 lane-days (registry, template, one worked example docs page, the reproducibility documentation of section D). Compute under 0.2 h. Risks. Registry sprawl; the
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

## Objective C: scientific comparability

## 14. Cross-backend study: owner decision package

NOTHING IN THIS SECTION LAUNCHES WITHOUT THE OWNER'S APPROVAL. It is a decision package: two designs, their costs,
their power calculations, their margins, their decision rules and their effect on the roadmap, so the owner can
choose one, choose neither, or ask for a change. Margins are justified scientifically and never by cost.

### 14.1 Purpose and the estimand

Stages 2 to 6 show the implementations compute the same functions on the same inputs. They do not show that whole
training runs, which amplify rounding differences through chaotic game dynamics and different random streams, produce
the same distribution of outcomes. The question is empirical.

The unit of analysis is the run. One run gives one value of the endpoint; the seeds are the replicates. Games within a
run are not replicates. The endpoint is O3, the natural log of iterations to the win criterion (the 6F convention, with
censored runs handled as the 6F analysis handled them and the handling frozen in the plan). The estimand is the mean
paired difference in log O3, Torch minus NumPy, for the same recipe, the same seed block and the same starting genome.
A run of the same recipe is therefore compared with a run of the same recipe on the other backend; a ratio of exp(d) in
iterations to criterion is reported alongside d.

### 14.2 Variance inputs

Source: [EXP6G_MECHANISM_DESIGN.md](EXP6G_MECHANISM_DESIGN.md), where the pooled single-arm SD of log O3 is 0.278 and
the SD of a two-arm difference is sqrt(2) times that, about 0.39 central and 0.45 conservative (the observed value for
S128g against S128 was 0.446). An earlier revision of this plan mistook 0.394 for a single-run SD and multiplied by
sqrt(2) a second time; that was an error and is corrected here.

- Single-run SD of log O3: sigma = 0.278.
- SD of a paired difference between a NumPy run and a Torch run of the same recipe: sd_d = 0.394 central, 0.45
  conservative. This is already the difference SD, so it is not multiplied by sqrt(2) again. Pairing by shared game seed
  and starting genome does not make the two backends follow one trajectory (the learner's floating point differs and
  chaos amplifies the difference), so the two outcomes of a pair behave as nearly independent draws and the
  two-independent-arms value is the planning value. Any gain from pairing is found by the internal pilot of the staged
  design, not counted in advance.

### 14.3 Margin, and its scientific justification

Equivalence needs a margin delta, the largest difference in log O3 that would leave every research conclusion
unchanged. Two anchors, neither of them cost:

1. Effect sizes the program has acted on: the batch effect of 0.283 log units (F-083; about 33 percent more
   interactions to criterion) and the 6F schedule effect of +0.560 (descriptive, unadjusted). A backend difference
   comparable to either would change a conclusion, so the margin must sit well below the smaller one, so that an offset
   hidden inside it could not manufacture or erase a finding of that size.
2. Run-to-run variability. An offset small against the seed-to-seed spread cannot be told from which seeds were drawn.

Proposed margin: delta = 0.197 log units (a ratio of 1.22 in iterations to criterion). Stated against the corrected
variances: it is 0.5 times the difference SD (0.394), which is 0.71 times the single-run SD (0.278). Against the effects:
0.70 of the batch effect (0.197 / 0.283) and 0.35 of the schedule effect (0.197 / 0.560). A tighter margin
(0.25 times the difference SD, 0.099) would need about four times as many pairs and is offered only if the owner judges
that conclusions in the 0.1 to 0.2 log range will be drawn from Torch results. A wider margin (1 times the difference
SD, 0.394, a ratio of 1.48) is scientifically defensible only for a use in which every decision threshold is at least
about 0.56 log (screening, with confirmation on NumPy); it is not justified for confirmatory use and is not the default
for any arm. At that wider margin the primary arm would need about 11 pairs (the cross-check's simulation).

### 14.4 Power calculation (formula and inputs)

For TOST on a paired difference, level alpha, n pairs, true difference d, margin delta, difference SD sd_d, the 1 - 2
alpha interval falls inside (-delta, +delta) with probability at least 1 - beta when approximately

n >= ( (z(1 - alpha) + z(1 - beta / 2)) * sd_d / (delta - |d|) )^2, evaluated with t quantiles.

The sample sizes below are the smallest n reaching the stated power in a 200,000-draw simulation of the paired TOST
with t quantiles (recomputed 2026-12-26 after the cross-check; the formula above, with its z(1 - beta / 2) term,
over-sizes the cases with d not 0 and is kept only as the approximation it is). The primary arm reaches power 0.805
at 36 pairs; 37 is kept as a one-pair conservative margin. Inputs:
sd_d = 0.394 (0.45 conservative), delta = 0.197, d = 0 unless stated; z(0.95) = 1.645, z(0.975) = 1.960,
z(0.9833) = 2.128 for alpha 0.0167; power 0.8 uses 1.282 and power 0.9 uses 1.645.

| Case | alpha | Power | True d | sd_d | Pairs n |
| --- | --- | --- | --- | --- | --- |
| Primary arm | 0.05 | 0.8 | 0 | 0.394 | 37 |
| Primary arm, small real difference | 0.05 | 0.8 | 0.039 | 0.394 | 42 |
| Primary arm, conservative SD | 0.05 | 0.8 | 0 | 0.45 | 47 |
| Full design, three arms, Bonferroni | 0.0167 | 0.9 | 0 | 0.394 | 60 per arm |
| Full design, three arms, Bonferroni, small real difference | 0.0167 | 0.9 | 0.039 | 0.394 | 75 per arm |
| Full design, three arms, each claimed separately (no adjustment) | 0.05 | 0.8 | 0 | 0.394 | 37 per arm |
| Secondary arms, Holm | 0.025 | 0.8 | 0 | 0.394 | 45 per arm |

On multiplicity. Bonferroni is needed only if the three arms are tested as one family with one claim that "all
backends are equivalent". If each arm's equivalence is claimed separately, the claim for an arm is the intersection of
its own two one-sided tests, each at alpha 0.05, and no adjustment across arms is needed (intersection-union logic: a
claim is made only when its own two tests both reject). The cost is that a joint statement about all three arms then
has lower power (about 0.8 cubed, near 0.51, if the arms were independent at 0.8 power each), so the plan shows both
rows and the owner chooses which claim the program needs. Holm is used for the two secondary arms of the staged design
because they are claimed as one gated pair.

On the pilot. A 12-pair pilot cannot by itself certify equivalence at this margin: its 90 percent half-width is
t(0.95, 11) * sd_d / sqrt(12) = 1.796 * 0.394 / 3.464 = 0.204, above 0.197 (with the earlier, wrong value 0.557 it was
0.289, not the 0.27 first stated; with 0.45 it is 0.233). The pilot's job is to estimate the variance, not to decide.

Each pair is two runs. Cost per run uses the roadmap basis for an S64 run including the 210 s cooldown: 1.06 h expected
and 1.56 h conservative. The 1.4 h of the previous revision was the S128 median and is withdrawn. Whether a Torch run
costs more than a NumPy run is unknown until stage 10; costs below assume equal run time, and a clearly labelled
sensitivity row assumes Torch runs take 1.25 times as long (an assumption, not a measurement; the figure of 1.25 is
arbitrary and chosen only to show the size of the effect).

### 14.5 Decision rules (the same in both designs)

For each registered comparison the 90 percent confidence interval of the mean paired difference (the TOST interval) is
computed once, at the registered sample size, with no peeking at the difference during the study except the
variance-only internal pilot of the staged design.

- Equivalent: the whole interval lies inside (-delta, +delta). Equivalence is concluded only on this ground.
- Not equivalent: the whole interval lies outside the margin on one side (lower bound above +delta, or upper bound
  below -delta). A backend difference larger than delta is demonstrated.
- Inconclusive: anything else, including an interval that straddles a margin boundary or is too wide. Inconclusive
  does not mean the backends are the same, and does not mean they differ.

A non-significant test of "difference equal to zero" is never treated as equivalence. A difference that is statistically
detectable but inside the margin is reported as equivalent with the offset and its interval stated. Reporting uses the
interval, the margin, the number of pairs and the verdict.

If the verdict is not equivalent or inconclusive, the plan is to investigate the cause before any further Torch
campaign claim: re-run the stage 2 to 6 checks on the exact recipe, test float64 against float32, test thread count and
the temperature path, and compare per-update trajectories (reward, entropy, KL, gradient norm) between backends to find
where they separate. Whatever the cause, until it is removed the backend is treated as an experimental factor: every
Torch result is a result about the Torch backend, labelled so, and compared with NumPy only as a backend contrast.

### 14.6 Design 1: the full study

Three Torch arms (CPU float64, CPU float32, MPS float32) against the NumPy reference, launched together at
delta = 0.197. Two variants of the claim:
- Joint family (Bonferroni alpha 0.0167, power 0.9 per arm): 60 pairs per arm, 240 runs (60 NumPy plus 180 Torch). At
  d = 0.039: 75 pairs per arm, 300 runs.
- Each arm claimed separately (alpha 0.05, power 0.8): 37 pairs per arm, 148 runs (37 NumPy plus 111 Torch).
- Cost at 1.06 h expected and 1.56 h conservative per run: joint 254 h expected, 374 h conservative (d = 0.039:
  318 h, 468 h); separate 157 h, 231 h.
- Sensitivity, if Torch runs take 1.25 times as long (assumption): joint 302 h expected, 445 h conservative; separate
  186 h, 274 h.
- Strength: one registered campaign, one verdict per arm. Weakness: the float32 and MPS arms run in full even if the
  primary Torch CPU float64 arm fails, in which case they would be wasted or descriptive only.
- Reuse of NumPy runs: existing S64 runs (for example the shared reference arm W08, 8 seeds) can serve as reference
  pairs only if recipe, code version and seeds match exactly, and the registry owner agrees; the plan does not assume it.
  If 8 match, the saving is 8 runs, about 8.5 h expected.

### 14.7 Design 2: the staged study

Registration order. The primary configuration, its margin, endpoint, decision rules and sample-size rule are registered
first, before any run. Secondary configurations are registered only after the registered outcome of the primary study
is known.

Stage C0, internal pilot. 12 pairs (24 runs: 25 h expected, 37 h conservative) of NumPy against Torch CPU float64,
registered as the first 12 pairs of C1. It is used only to estimate sd_d, from which the primary sample size is
recomputed once with the same formula (a re-estimation that uses the variance and not the difference, preserving the
error rate; n is never reduced below 30 pairs). If the observed sd_d is above the planning value, n rises and the owner
is told the new cost before the primary continues.

Stage C1, primary study. Torch CPU float64 against NumPy, delta = 0.197, alpha 0.05, power 0.8: 37 pairs (42 for
d = 0.039; 47 at sd_d = 0.45). Runs 74 (84; 94). Cost 78 h expected, 115 h conservative (89 h, 131 h at
d = 0.039; 100 h, 147 h at sd_d = 0.45). It includes the C0 runs. Sensitivity at Torch 1.25 times slower: 88 h, 130 h.

Stages C2 and C3, secondary configurations, proceed only on the registered outcome of C1 and only if C1 concludes
equivalent. If C1 is not equivalent or inconclusive they are not run, and the investigation of section 14.5 starts.
- C2: Torch CPU float32 against the NumPy reference. C3: Torch MPS float32 against the NumPy reference.
- Margin: the same 0.197. A wider margin only if the owner approves a scientific reason, for example that these arms are
  used only for screening comparisons whose decision threshold is at least 0.56 log; the reason is written into the
  registration before the arm runs. Cost is never the reason.
- Sample size (Holm alpha 0.025, power 0.8): 45 pairs each. The 37 NumPy runs of C1 are reused (same recipe, code and
  seeds, because C1 registered them for this purpose), so each arm needs 45 Torch runs and 8 further NumPy runs are
  shared between them: 98 new runs, 104 h expected, 153 h conservative.
- If every stage runs: 172 runs, 182 h expected, 268 h conservative (sensitivity at Torch 1.25 times slower: 216 h,
  318 h).
- Strength: spends compute where the answer matters, and a failure of the primary saves the secondaries. Weakness:
  sequential, so the full answer arrives later.

If meaningful differences emerge at any stage, the plan is to investigate their causes (section 14.5) and to treat the
backend as an experimental factor, not to widen the margin until the result passes.

### 14.8 Side by side

| Item | Design 1: full study | Design 2: staged study |
| --- | --- | --- |
| Arms | 3 Torch arms together | C1 primary first; C2 and C3 only after C1 concludes equivalent |
| Margin | 0.197 log (ratio 1.22) for all arms | 0.197 log; a wider secondary margin only on registered scientific grounds |
| Pairs (d = 0) | 60 per arm joint (75 at d = 0.039), or 37 per arm if claimed separately | 37 primary (42 at d = 0.039; 47 at sd_d 0.45); 45 per secondary |
| Runs | 240 joint (300), or 148 separate | 74 for C1; 98 more for C2 and C3; 172 in all |
| Hours, expected | 254 joint (318 at d = 0.039), 157 separate | 78 for C1 alone; 182 if all run |
| Hours, conservative | 374 joint (468), 231 separate | 115 for C1 alone; 268 if all run |
| If Torch runs take 1.25 times as long (assumption) | 302 / 445 joint; 186 / 274 separate | 88 / 130 for C1; 216 / 318 all (expected / conservative) |
| Multiplicity | Bonferroni, or none with separate claims | Primary unadjusted; Holm over the two secondaries; fixed-sequence gating |
| Lane-days | 2.5 | 3.5 (adds the pilot, the re-estimation rule and the two gated analyses) |
| Earliest answer on the primary question | After all runs | After C1 |

### 14.9 Roadmap implications

Packages. A new package beside the roadmap's W-list, "W59: cross-backend study". Design 2's C0 and C1 would be tier P1;
C2, C3 and Design 1 would be P2, because the roadmap's P1 already exceeds its conservative capacity. Engineering
prerequisites: stages 1 to 6 and 8 of this plan, and stage 9 for the MPS arm only.

Months and room. The roadmap's spare machine room is none in February and March, 142 h in April and 298 h in May
(440 h in all); capacity is counted at 12 h a day on the conservative basis (16 h a day expected). Fit, expected and
conservative hours:
- Design 2, C0 and C1 (78 h, 115 h): fits April (142 h), with 27 h of April room left on the conservative basis.
- Design 2, C2 and C3 (104 h, 153 h): fits May (298 h), and only after C1 has concluded equivalent.
- Design 2 in all (182 h, 268 h): fits April and May together (440 h), using 41 percent to 61 percent of the room.
- Design 1, joint (254 h, 374 h): fits the two months in total (440 h) but leaves 186 h expected and 66 h conservative of
  the room, and the 318 h and 468 h of the d = 0.039 variant do not fit conservatively. It also needs both months, in
  parallel with any other use of the room, because April alone (142 h) cannot hold it.
- Design 1, separate claims (157 h, 231 h): needs part of April and May both, since April alone is 142 h.
In days, 78 h is about 6.5 machine days at 12 h a day; 182 h is about 15 days; 254 h about 21 days. All of these use
room that other P1 packages also want; if the room is taken, one of them must give way, a choice for the owner.

Critical path. Objective C is not on the critical path of campaign F or of any other architecture campaign. Torch
architecture runs (W26, W44, W58) can proceed on Torch CPU float64 after stages 1, 2, 3, 5, 6 and 8, labelled as Torch
results. Objective C is on the path only for claims that a Torch result confirms, replicates or extends a NumPy-validated
recipe (W31, W50, W49 if run on Torch). Without C those claims are not made.

### 14.10 What the owner is asked to decide

1. Whether to approve objective C at all, and which design (1, 2, or neither for now).
2. The margin (0.197 proposed; 0.099 or 0.394 as alternatives with their cost and the scientific condition above).
3. Whether power should be against d = 0 or a small real difference (0.039).
4. Whether the three-arm claim is joint (Bonferroni) or each arm is claimed separately.
5. Whether existing S64 NumPy runs may be reused as the reference arm (only on an exact match of recipe, code and seeds).
6. Which P1 package gives way if the room is needed.

Until the owner decides, objective C is not scheduled, not registered and not launched.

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
| 6 | PPO loss and value parity (incl. the order injection, the a priori bound, regularisation terms) | 4.0 | 0.7 / 1.0 |
| 7 | Checkpoint compatibility and versioning | 2.0 | 0.2 / 0.3 |
| 8 | Random-number management | 1.5 | 0.3 / 0.5 |
| 9 | CPU and MPS execution (incl. worker setup, pickling test, float32 rule) | 3.0 | 1.0 / 1.5 |
| 10 | Benchmarking (objective B) | 3.5 | 9.0 / 13.0 |
| 11 | Extensibility and section D documentation | 2.0 | 0.2 / 0.3 |
| Subtotal, objectives A and B and section D (stages 1 to 11) | | 26.5 | about 12 / 18 |
| C, Design 1 (full study, NOT APPROVED), joint claim | Section 14.6 | 2.5 | 254 / 374 |
| C, Design 2 (staged study, NOT APPROVED), C0 and C1 only | Section 14.7 | 2.5 | 78 / 115 |
| C, Design 2 if C2 and C3 also run | Section 14.7 | 3.5 | 182 / 268 |

Totals. A, B and D alone: 26.5 lane-days and about 12 machine hours expected (18 conservative). With Design 1 (joint):
29.0 lane-days, about 266 h expected, 392 h conservative. With Design 2 through C1: 29.0 lane-days, about 90 h expected,
133 h conservative; with all of Design 2, 30.0 lane-days, about 194 h expected, 286 h conservative. The C rows are
options for the owner to choose among, not commitments; the plan without C is the first row. Per-run hours are the
roadmap's 1.06 h and 1.56 h, equal for both backends; section 14.8 shows the sensitivity if Torch runs are slower.

Reading the table. Objectives A and B and section D are 26.5 lane-days and about 12 machine hours, of which 9 are the
stage-10 benchmark. Objective C is the one large compute item and is not approved: its cost ranges from 78 h (staged,
primary only) to 254 h (full study, joint claim), expected, and the owner decides. Against the roadmap: E07 is budgeted at 5 to 8
lane-days for the P0 "autodiff substrate"; the P0 slice of this plan (stages 1, 2, 3, 5, 8 and a minimal 7 and 9) is
about 13 to 15 lane-days, which is above E07's budget by 5 to 10 lane-days. The roadmap should therefore either raise
E07 to 13 to 15 or treat stages 4, 6, 10 and 11 as P1 additions, with objective C a separate owner decision. This is flagged for the owner. These figures are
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
| C (section 14), only if approved | Any claim that a Torch result confirms or extends a NumPy-validated recipe: W31 and W50 if run on Torch, W49 |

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
14. Cross-backend study cost. The honest power calculation makes the confirmatory study 78 h (staged, primary arm) to
    254 h (full, joint claim) on the roadmap's per-run hours; the owner chooses among the designs of section 14 before
    anything is launched, and nothing in objective C launches without that approval.
