# Coursework-to-IHG Research Assessment

**Prepared for:** the project owner and the Infinite Hunger Games (IHG) research team  
**Course:** UC Berkeley EECS 182 (Deep Neural Networks), Fall 2025  
**Assessment date:** December 2026  
**Proposed repository location:** `docs/research/program/COURSEWORK_ASSESSMENT.md` (confirm against the current repository structure).  
**Status:** Research background and proposal inventory; not a mandate, experiment registration, implementation plan, or evidence that an untested technique improves IHG.

## 1. Purpose and provenance

This assessment consolidates the two earlier coursework-to-IHG assessments into a repository-readable document. It maps individual techniques from the course handouts, lecture notes, final exam, and supporting readings to IHG's existing implementations, experiments, open research questions, and plausible future experiments. It also records graphing and research-reporting practices.

The initial assessment used the accessible GitHub repository at `Toba4366/infinite-hunger-games`, including the December 21, 2026 research-status snapshot, core NumPy training code, the research roadmap and historical/confirmatory experiment documentation. Later local work may supersede that snapshot. The agent should reconcile each claim against the current checked-out branch, registries and experiment artifacts before adopting it. Do not treat a technique as absent merely because it is marked missing here; verify whether it has since been implemented, registered, planned, tested or retired. (corrected 2026-12-26 by audit: phase 1 of the audit did this against the current worktree; merged changes the snapshot predates are the per-update diagnostics `d691004`, the 210 s cooldown and thermal gate `77898c4`, and the orthogonal-initialiser fix `07ac5d8`. Results are in COURSEWORK_AUDIT.md.)

The course sources are identified by title and question or chapter below. This document paraphrases concepts and does not reproduce assignment or exam solutions, lecture figures, or protected source PDFs. Private coursework PDFs should not be committed to a public repository without authorization.

### Status definitions

- **Tested:** Implemented and investigated in at least one project experiment; this is not a claim of replication, confirmation or superiority.
- **Implemented:** Code support exists, but systematic experimental evaluation was not established in the reviewed snapshot.
- **Partial:** Related infrastructure or mathematics exists, but it is not equivalent to the specific course technique.
- **Missing:** No implementation or sufficient evaluation of the specified technique was established in the reviewed core code and research materials. This is an assessment, not an exhaustive proof of absence.
- **Proposed:** A new research idea, subject to independent design review, resource justification and owner approval.

(corrected 2026-12-26 by audit: the five status words above measure use, not evidence. The project's vocabulary keeps implementation (missing, partial, implemented, validated, integrated) apart from evidence (untested, exploratory, preliminary, confirmed within scope, independently replicated, inconclusive, unsupported, requires replication). "Tested" here means used in an experiment and carries no evidence grade; COURSEWORK_AUDIT.md gives both statuses per concept.)

Research claims, hypotheses, open questions, technical debt, validation requirements, and experimental findings should remain distinct. Proposed experiments must not be treated as authorized compute campaigns.

## 2. Course map

| Assignment or topic | Concepts | IHG connection and gaps |
|---|---|---|
| HW 0 | Vector calculus, least squares, SVD, ridge, ReLU, NumPy MLP | MLP and backprop implemented; ridge/L1, local features, SVD diagnostics not systematically integrated |
| HW 1 | Learning-rate convergence, SGD, momentum, Adam, L2 and weight decay, noise, Tikhonov, MAP | Adam and LR experiments central; standalone optimizer alternatives, explicit weight penalties, and Gaussian noise open |
| HW 2 | Norm-based optimization, initialization and optimizer dynamics, local linearization, distributed training, bad objectives | Initialization and rollout profiling present; matrix/Jacobian diagnostics, optimizer comparisons and distributed gradient methods open |
| HW 3 | Maximal update parameterization (muP), policy gradients, reparameterization, tensor rematerialization | REINFORCE/PPO present; muP, feature RMS diagnostics, and memory tradeoffs open |
| HW 4 | Newton-Schulz, unit-scale muP, convolution, inductive bias and CNN dimensions | No corresponding matrix-aware optimizer or CNN policy established |
| HW 5 | CNNs, depthwise convolution, BatchNorm, dropout, multiplicative noise | Core MLP lacks these regularization/normalization and architecture techniques |
| HW 6 | GPU memory, graph neural networks, tooling, Muon and exact-SVD comparison | Parallel simulation present; GNNs and Muon open |
| HW 7 | RNNs, autoencoders, efficient training, graph clustering | Efficiency work strong; learned memory, autoencoders and systematic behavior clustering open |
| HW 8 | State-space models, self-supervised learning, ridge attention | Potential research on memory and learned state representations |
| HW 9 | Scaled dot-product and multihead attention, transformer decoding, attention visualization | Attention-based policies and associated interpretability open |
| HW 10 | Kernelized attention, early exit, metric learning | Possible efficiency/representation studies; not immediate dependencies |
| HW 11 | LoRA, interpretability, batch-size scaling, compute scaling, quantization/pruning | Experiment 6F closely related; minibatch/LR scaling, LoRA, quantization and pruning open |
| HW 12 | KL, variational information bottleneck, VAEs, meta-learning, fine-tuning | KL stopping and transfer present; latent representation and adaptation methods open |
| HW 13 | Reward modeling, DPO, diffusion | Hand-designed reward engineering is central; learned rewards, preference learning and diffusion open |
| Final exam | CNNs, DiffPool, Muon, quantization, implicit reward models, redundancy, generative models, update rank, muP, sequence compute, pre-normalized residuals | Particularly relevant to optimization geometry, representation learning and future architecture comparisons |

## 3. Individual technique inventory

### 3.1 Optimization methods

| Concept | Status at reviewed snapshot | Definition and proposed IHG connection |
|---|---|---|
| Gradient descent | Implemented | `MLP.apply_gradients()` implements a direct gradient step. Compare full-batch/ordinary minibatch SGD in controlled trainers if useful. (corrected 2026-12-26 by audit: `apply_gradients` (`brain/mlp.py:171`) has no caller anywhere in `hunger_games/`, `experiments/` or `tests/`; it is unused and untested, so treat it as partial.) |
| Minibatch SGD | Partial | Minibatched data is used, mainly with Adam. A standalone SGD optimizer comparison would isolate adaptive scaling. Tune LR separately for each optimizer. |
| SGD with momentum | Partial | Adam uses a first-moment estimate, but no standalone momentum optimizer was identified. Compare momentum-only updates; examine moment carryover at task changes. |
| Adam | Tested | First and second moments, bias correction, separate policy/value optimizers. Defaults in reviewed implementation: beta1=0.9, beta2=0.999, epsilon=1e-8. Investigate optimizer moment reset or retention at curriculum promotions; beta and epsilon sensitivity only with justification. (corrected 2026-12-26 by audit: moments are retained at promotion and no reset path exists (`training/reinforce.py:569-571,715-720`; TD-082, RQ-089, planned as the W09 arms). The only test checks that a loss falls (`tests/test_research.py:41`). The critic is built with a hard-coded Xavier-uniform initialiser (`reinforce.py:567`; TD-088).) |
| AdamW | Missing | Adam with decoupled weight decay; compare with Adam plus coupled L2 and Adam alone. Distinguish optimizer choice from regularization. |
| SignSGD | Missing | Update using sign of gradient. A simplified comparison clarifying magnitude versus direction; connected to width-dependent scaling. |
| Muon | Missing | Momentum plus approximate matrix-update orthogonalization, typically implemented using Newton-Schulz. Compare appropriate matrix parameters with Adam/AdamW and exact SVD-based orthogonalization; log spectra and wall time. Do not assume it improves a small RL network. |
| Shampoo / matrix preconditioning | Missing | Matrix-structured adaptive preconditioning. Compare against coordinate-wise Adam when evidence justifies cost. |
| Learning-rate schedules | Tested | Constant, linear, cosine, lesson-based exponential schedules in Experiment 6. Explore realized LR, LR floors and optimizer step cadence under controlled designs; separate exploratory from confirmatory outcomes. (corrected 2026-12-26 by audit: the lesson schedule has no floor, because `lr_min` is read only by the linear and cosine branches (`reinforce.py:166-185`; TD-081); the realised rate is logged under `RLConfig.instrument`. Evidence is graded per outcome: time to criterion confirmed within scope (F-082a), solo-win benefit inconclusive (F-079, F-080).) |
| Gradient clipping | Implemented | Global norm clip; monitor pre/post clip norms and clipping frequency; test different thresholds only when justified. (corrected 2026-12-26 by audit: since `d691004`, pre-clip norms (global mean and max, per layer) and the clipped share are logged when `instrument` is not off (`reinforce.py:967-975`); a separate post-clip norm is not stored (the global value is min(norm, `max_grad_norm` 5.0)). Off by default.) |
| Target-KL stopping | Tested | Stops additional PPO passes if policy movement exceeds threshold. Not equivalent to an explicit KL penalty or guaranteed trust region. |
| Gradient scaling/normalization | Partial | Adam scaling, advantage normalization and clipping exist. Actual per-layer gradient scale and update diagnostics are missing or incomplete. (corrected 2026-12-26 by audit: per-layer pre-clip gradient norms, per-layer step-to-weight ratios and Adam's second-moment root exist since `d691004` (`reinforce.py:967-990`). Still missing: gradient RMS, activation statistics and optimiser-step counts (TD-086).) |

Related source paths: `hunger_games/brain/mlp.py`, `hunger_games/training/reinforce.py`, `hunger_games/training/ppo.py`.

### 3.2 Regularization (highest-priority missing fundamentals)

An optimizer determines parameter updates. A regularizer changes the objective, learning distribution, model constraints or training procedure; normalization and gradient clipping principally affect conditioning/stability, although they may also influence generalization.

| Concept | Status | Definition and IHG application |
|---|---|---|
| L2 (ridge) | Missing | Add lambda/2 times squared weight norm to loss, yielding lambda W in the gradient. Compare policy and value penalties separately, with held-out arena competence and weight norms. |
| L1 (Lasso) | Missing | Penalize absolute weights; can encourage sparsity. Study feature selection, complexity, pruning or group sparsity on incoming feature weights. Sparse initialization and NEAT are not L1 regularization. |
| Decoupled weight decay | Missing | Shrink weights directly during updates. Equivalent to L2 for plain SGD under matching conventions, not generally for Adam. Compare Adam, Adam+L2, AdamW; record weight decay per actual optimizer step. |
| Generalized Tikhonov | Missing | Penalize a weighted departure from a reference, e.g. lambda ||Gamma(theta-c)||^2. Use c=teacher parameters to investigate preserving warm-started skills; compare reference KL. |
| Additive Gaussian instance noise | Missing | Perturb continuous observations or activations by independent noise. Test clean/noisy observations; respect feature bounds, categories, masks and semantics. In linear least squares the expected objective has a ridge-like penalty, but that exact equivalence is not general for nonlinear PPO. |
| Dropout | Missing | Random activation masks, typically inverted scaling by retention probability. Test in imitation first; PPO must consistently account for stochastic masks when comparing old/new policy probabilities. Curriculum and action masks are not dropout. |
| Multiplicative Gaussian regularization | Missing | Multiply activations/features by Gaussian samples with mean one and controlled variance. Cross-check against additive noise and dropout. |
| Symmetry-aware augmentation | Partial | Procedural arena/seed diversity exists, but explicit rotation/reflection of perception and action labels is not established. Prove transformations preserve task rules and action semantics before use. |
| Early stopping | Partial | Criterion stopping, stall rules, saved champions, validation and target-KL stopping exist. Study regularization-oriented checkpoint selection using validation, then one held-out evaluation; distinguish early stopping for generalization from task success. |
| Implicit regularization | Partial | Batch sizes, learning rates and initialization have been varied. Study how these alter learned norms, input sensitivity, gradient variance and local loss geometry, without assuming a causal mechanism. |
| Neural-policy ensembling | Missing | Average action distributions or otherwise combine different policies in one decision mechanism. Distinguish from placing many copies of a policy in one game, or evolving a population. Evaluate independent component policies and the ensemble on the same held-out tasks. |
| Bayesian / MAP interpretation | Partial theoretical connection | Gaussian priors yield L2-like MAP objectives in suitable models. No full uncertainty-aware policy inference established; ensembles provide a simpler starting point. |
| Entropy bonus | Tested | Existing PPO/REINFORCE objective encourages diverse action probabilities. Explore conditional entropy schedules, adaptive coefficients, and normalization by log(number of available actions), avoiding division by zero when only one action is legal. (corrected 2026-12-26 by audit: the coefficient is fixed at 0.01 (`reinforce.py:111`). A normalised entropy is already recorded, dividing by log of the lesson's menu size with a guard (`reinforce.py:1033-1042`); it uses the lesson mask, not the per-state legal-action count, and the objective itself is neither normalised nor adaptive.) |
| Explicit reference KL penalty | Missing | Add beta KL(pi_current || pi_reference) to loss. Compare rollout-relative KL penalty, teacher-relative KL penalty and current target-KL stopping. Account for action mask support and distinguish parameter-space penalties from policy-space penalties. |
| Label smoothing | Missing | Softened target labels in imitation; evaluate robustness and whether smoothing damages important action distinctions. |
| Knowledge distillation | Partial | Existing behavioral cloning uses teacher actions. If teacher scores have interpretable calibration, distill a meaningful soft action distribution and compare with hard targets. |

Course anchor: HW 0 ridge perspectives; HW 1 questions 4–7; HW 5 questions 4–5 and 8; Prince Chapter 9; HW 13 reference-policy KL/reward optimization. Do not infer generalization gains simply from adding a penalty.

### 3.3 Weight initialization and nonlinearities

| Concept | Status | IHG implications |
|---|---|---|
| Zero initialization | Tested | Negative control for hidden-unit symmetry; historical single-seed result. |
| Ones / constant | Implemented | Symmetry/saturation controls. |
| Random uniform and normal | Implemented | Test weight-scale sensitivity. |
| Xavier uniform | Tested | Default tanh policy; fan-in/fan-out scaling. (corrected 2026-12-26 by audit: the critic always uses Xavier uniform whatever `NeuralConfig.initializer` says (`reinforce.py:567`; TD-088), so an initialiser sweep changes the actor only.) |
| Xavier normal | Implemented | Compare distribution shape at similar variance. |
| He uniform | Tested | Appropriate for ReLU-family networks; early comparisons on tanh do not establish its performance with ReLU. |
| He normal | Implemented | Compare matched activation/variance. |
| LeCun uniform and normal | Implemented | Fan-in variance scaling; examine alongside SELU. |
| Orthogonal initialization | Implemented | Signal propagation across depth; inspect singular spectra. (corrected 2026-12-26 by audit: before `07ac5d8` wide layers (50 inputs into 64 units) were zero-padded in 14 columns (TD-084, resolved); wide and tall layers are now tested (`tests/test_initializers.py:48`). No recorded run used it.) |
| Identity initialization | Implemented | Appropriate square-layer controls, network deepening. |
| Sparse initialization | Implemented | Investigate connectivity versus effective complexity; not pruning or sparsity regularization. |
| Tanh | Tested | Current default; investigate saturation during training. |
| Sigmoid | Implemented | Investigate saturation and vanishing gradients. |
| ReLU | Implemented | Positive-side non-saturation; inspect inactive neurons. |
| Leaky ReLU | Implemented | Compare negative-region gradient flow. |
| SELU | Implemented | Self-normalization under appropriate assumptions; do not assume it follows automatically. |
| GELU | Missing | Smooth activation; relevant when testing deeper architectures. |
| SiLU / Swish | Missing | Smooth gated activation; compare with matched initialization. |

Historical Experiment 1 initializer and size experiments were single-seed, under legacy evaluation rules. For example, imitation validation accuracy was approximately 84% Xavier uniform, 80% He uniform and 11% all-zero; stopping times differed. Treat as descriptive, not a confirmed initializer ranking. Historical architecture comparisons similarly do not establish that larger networks are inherently inferior. The relevant experiment comparisons must use current protocol, matched initialization and appropriately tuned learning rates.

### 3.4 Normalization, depth and parameterization

| Concept | Status | Definition and connection |
|---|---|---|
| Observation scaling | Implemented | Hand-scaled perception features. Revisit feature semantics and distribution shifts; this is not activation normalization. |
| BatchNorm | Missing | Normalize activation dimensions across minibatch examples, with running statistics for inference. RL trajectories and lesson drift make batch dependence and rollout/inference consistency important. |
| LayerNorm | Missing | Normalize across features within each individual observation. Candidate for online/deep policy architectures. |
| RMSNorm | Missing | Divide by per-example RMS, optionally learned scale; compare with LayerNorm in deeper policies. |
| Residual connections / pre-norm blocks | Missing | Identity skip paths aid deep optimization; compare shallow and residual networks at suitable widths/compute. Function-preserving Net2Net growth is not a residual architecture. |
| muP (maximal update parameterization) | Missing | Coordinate initialization, layer LR and scaling to preserve meaningful features/updates across model width. Compare a width-scaled family under standard and muP conventions; plot LR response curves at each width. Validate chosen muP variant for the optimizer and architecture rather than applying a universal 1/fan-in rule. |

Course anchor: HW 2–6 and final exam questions on muP, rank, RMSNorm and residual connections.

### 3.5 Optimization diagnostics and linear algebra

These measurements are high value because they can make existing experiments explanatory without introducing a new training algorithm.

| Concept | Status | Proposed measurement |
|---|---|---|
| Manual forward/backpropagation | Implemented | Continue numerical gradient checks for new modules. |
| Jacobian / feature sensitivity | Partial | Measure input-to-logit Jacobians and parameter-linearized features on fixed probe states. (corrected 2026-12-26 by audit: missing, not partial: no routine returns a Jacobian; only the backward pass (`brain/mlp.py:139`) could be extended. The existing `_last_states` (`ppo.py:106`) is the first 512 rows of the current batch, not a fixed probe bank. Proposed matrix row A19.) |
| Hessian / curvature | Missing systematic analysis | Estimate leading curvature or examine fixed-batch objective slices; avoid interpreting changing rollout objectives as a static loss landscape. |
| Vanishing/exploding gradients | Partial | Record layer-wise pre/post clip gradient RMS and norms, saturation, dead units and clipping fraction. (corrected 2026-12-26 by audit: layer-wise pre-clip norms and the clipped share exist since `d691004`; saturation, dead units and RMS do not.) |
| Activation RMS | Missing systematic analysis | Track RMS per layer and its distribution over fixed probe observations. |
| Relative update magnitude | Missing systematic analysis | ||delta W||/(||W||+epsilon), per layer, actor and critic separately. (corrected 2026-12-26 by audit: implemented since `d691004` as the whole-update step-to-weight ratio per layer for actor and critic (`reinforce.py:979-990`, `tests/test_instrumentation.py:241`); it is per update, not per optimiser step, and no experiment has used it yet.) |
| Feature-update RMS | Missing systematic analysis | Compare activations of the same probe states immediately before/after updates. |
| Gradient noise | Partial | Estimate variance and signal-to-noise ratio across independent rollout subsets; account for trajectory correlation. (corrected 2026-12-26 by audit: the inputs (per-minibatch gradient lengths) are logged under `instrument`; no noise-scale estimator exists.) |
| Gradient direction similarity | Missing systematic analysis | Cosine similarity between batches/lessons; distinguish gradient conflict from sampling noise. |
| Weight/gradient SVD | Partial | Examine singular values of weights, raw gradient matrices, actual Adam/Muon updates and activation data. (corrected 2026-12-26 by audit: missing for weights, gradients and updates; the only SVD or PCA in the repository is on 18 behaviour descriptors of 247 champions (`analyses/scripts/retro_behaviour/retro_behaviour.py`).) |
| Effective rank | Missing systematic analysis | Quantify concentration of singular values; do not assume algebraic rank equals effective rank. |
| Rollout batch scaling | Tested | Experiment 6F; distinguish games, learner decisions, environment steps, wall time and true Adam steps. (corrected 2026-12-26 by audit: 64 against 128 games per update is confirmed within scope (F-083a); the mechanism is unidentified and is the subject of the 6G design. Optimiser steps are not recorded in any run (TD-086).) |
| Optimizer minibatch scaling | Missing systematic comparison | PPO minibatch size is separate from rollout games, and more interactions can produce more actual gradient steps per iteration. |
| LR versus batch scaling | Partial | HW 11 asks for response curves and optimum LR versus batch size. Estimate any local power-law relationship empirically, not by assuming a linear or square-root rule. |
| Loss landscapes / implicit bias | Missing systematic analysis | Use frozen states, targets, masks and old log probabilities; investigate local sensitivity, update geometry and transfer. |

For a dense layer with column-major inputs X and upstream gradients G, a mean raw gradient is G X^T/B. Its rank is bounded by min(B, input dimension, output dimension). Adaptive optimizer updates are not necessarily subject to the same bound. IHG uses the equivalent row-major operation. This directly links final exam Question 8 to the implementation. (corrected 2026-12-26 by audit: the mathematics holds (`MLP.backward` forms `layer_input.T @ grad`, `brain/mlp.py:162`), but the batch term does not bind at the default PPO minibatch of 256 (`ppo.py:36`), which exceeds every layer dimension (50, 64, 32, 16); the bound is then the layer width. It binds only for minibatches below 64.)

### 3.6 Learning objectives and algorithms

| Concept | Status | IHG application |
|---|---|---|
| Behavioral cloning / supervised multiclass learning | Tested | Cross-entropy and teacher action labels. Improve grouped validation and examine class-conditional performance. |
| Maximum likelihood | Implemented implicitly | Cross-entropy as categorical negative log likelihood. |
| REINFORCE | Tested | Policy-gradient identity from HW 3; value baseline reduces variance. |
| Value approximation / MSE | Tested | Separate critic trained on return-derived targets. |
| PPO clipped surrogate and GAE | Tested | Existing algorithm and experiments; diagnose actual clip fraction, KL, actor/critic losses and advantage distribution. (corrected 2026-12-26 by audit: clip fraction, approximate KL and explained variance are recorded since `d691004` under `instrument` (`ppo.py:196-204`); the advantage distribution is not.) |
| Discounted returns | Tested | Study credit horizon; plot half-life log(0.5)/log(gamma) when interpreting discount sweeps. (corrected 2026-12-26 by audit: the half-life formula is already stated in `config.py:119` (34 ticks at 0.98, 138 at 0.995, 693 at 0.999); no plot uses it.) |
| Curriculum learning | Tested | Lesson progression, masks, promotion and retention. Examine task-specific transfer and compare against no-curriculum controls. |
| Transfer learning | Tested | Imitation warm starts and subsequent reinforcement learning. |
| Neuroevolution | Tested | Genetic algorithms and NEAT; separate from gradient-based regularization. (corrected 2026-12-26 by audit: F-072 was corrected (its survival fitness was never read in voting mode) and F-061 and F-071 carry implementation faults; the audit O-01 has not been done, so treat the evidence as preliminary and scoped.) |
| Q-learning / DQN | Missing | Value-based comparison suitable for discrete action menus; design off-policy evaluation and replay appropriately. |
| Experience replay | Missing as general off-policy trainer | PPO passes reuse the current rollout but are not conventional replay across old policies. |
| Self-supervised learning | Missing | Predict future observations, masked features or environment dynamics from simulator trajectories. |
| Multi-task learning | Partial | Sequential curriculum is not simultaneous multi-task optimization; compare mixed lesson training with sequential exposure. |
| Meta-learning | Missing | Learn an initialization that adapts rapidly to held-out arenas or opponent types; measure adaptation and retain old skills. |
| Reward modeling | Missing | Learn reward from preferences/traces rather than solely manually specifying shaping terms. |
| DPO | Missing | Preference training relative to a reference policy; requires principled preference data and careful state/trajectory formulation. |
| Contrastive representation learning | Missing | Learn embeddings that distinguish related states or behaviors; define meaningful positives/negatives. |
| Reparameterization gradient estimator | Not required by current categorical policy | Useful in VAE or continuous-action extension. Different from score-function estimator used in categorical policy gradients. |

### 3.7 Architecture and inductive bias

| Concept | Status | IHG application |
|---|---|---|
| Fixed dense MLP | Tested | Baseline 50-input, 64x32-hidden, 16-action policy in reviewed version. Preserve for fair comparisons. |
| NEAT / network growth | Tested | Evolved topologies and Net2Net growth; study competence per parameter and compare against fixed capacity. |
| CNN | Missing | Learn spatial patterns from local terrain/resource/entity grids; compare against matched hand-engineered perception. |
| Receptive fields / pooling / stride / padding | Missing as learned network blocks | Explore spatial scale and efficient perception if CNN policies become justified. |
| Depthwise separable/dilated convolutions | Missing | Candidate spatial efficiency methods, conditional on profiling and architecture utility. |
| GNN / message passing | Missing | Represent observed entities and relations as graph nodes/edges; support variable entity sets. Existing BFS/pathfinding is not a GNN. |
| Graph pooling / DiffPool | Missing | Learn hierarchical graph representations if group structure is a research question. |
| RNN / GRU / LSTM | Missing | Persistent hidden state to address partial observability; compare with observation stacking first. Correctly manage episode boundaries and sequence training. |
| State-space models | Missing | Structured temporal memory; compare relevant sequence-length and compute regimes. |
| Entity attention | Missing | Learn relevance among currently visible entities. |
| Multihead and temporal attention / transformers | Missing | Explore variable entity sets and history, with consistent masks and position handling. |
| Kernelized / linear attention | Missing | Only consider if sequence length is large enough to justify complexity. |
| Mixture of experts | Missing | Learn specialist subnetworks and routing; measure specialization, utilization and transfer. |

Do not add architectural complexity until a measured limitation of current observation, memory, representation or parameterization is identified. Held-out information access must remain consistent unless the increased observation itself is the registered treatment.

### 3.8 Representation learning and interpretability

| Concept | Status | IHG use |
|---|---|---|
| Live activation visualization and behavior telemetry | Implemented | Existing foundation, but activation magnitude alone does not establish function or causal contribution. |
| PCA / SVD | Partial | Apply to hidden features or standardized behavior vectors, using a fixed probe bank. |
| K-means and spectral clustering | Missing systematic analysis | Explore archived champions; validate any discovered archetype on independent evaluation games. Avoid declaring visually apparent clusters to be confirmed. (corrected 2026-12-26 by audit: k-means (k 7, silhouette 0.40, Ward cross-check) has been run once on 247 champions, exploratory, in `analyses/scripts/retro_behaviour/retro_behaviour.py`; it was not validated on independent games, and spectral clustering has not been run.) |
| Linear probing | Missing | Train simple frozen-feature probes to predict state/lesson/outcome descriptors with proper held-out groups. |
| Autoencoder | Missing | Learn compact perception or trajectory representations, measuring information loss and downstream performance. |
| Denoising autoencoder | Missing | Reconstruct clean observations from perturbed inputs. |
| VAE | Missing | Probabilistic latent space for observations, trajectories or scenarios. |
| Variational information bottleneck | Missing | Trade task-relevant prediction against latent information/complexity. |
| Counterfactual feature attribution | Partial | Use controlled, feasible observation perturbations and local Jacobians; distinguish correlation from intervention. |
| Post-training feature/neuron ablation | Partial | Curriculum masking is related but not equivalent. Assess individual and grouped input/hidden-unit contributions after training. |
| Representation similarity / metric learning | Missing | Compare independently trained features, accounting for arbitrary neuron permutations and learned embedding geometry. |
| Mechanistic interpretability | Partial | Extend behavioral descriptions and visualization with interventions on internal features and connections. |

Many representation analyses can begin with archived champions and new controlled evaluation/probe runs rather than retraining the whole research program.

### 3.9 Computational efficiency and model adaptation

| Concept | Status | IHG use |
|---|---|---|
| Persistent parallel rollout workers | Tested | Release 0.12.0 profiling and performance study. |
| Vectorized computation | Implemented | NumPy math and simulation optimizations. |
| Distributed gradient training / ring all-reduce | Missing | Parallel rollouts are not gradient-reduction across GPUs; investigate only if measured bottleneck warrants it. |
| Accelerator-native training and simulation batching | Missing in reviewed core NumPy implementation | Consider where profiling shows an end-to-end benefit. (corrected 2026-12-26 by audit: a numba perception prototype exists on branch `proto-numba` (not merged); PyTorch is present in the experiment interpreter only, and the owner approved it as an optional backend, see designs/PYTORCH_BACKEND_PLAN.md.) |
| Tensor rematerialization | Missing | Trade activation memory for recomputation; small MLPs may not benefit. |
| Mixed precision | Missing systematic study | Compare precision, numerical stability and reproducibility. |
| Post-training and quantization-aware training | Missing | Evaluate inference cost and policy quality; potentially relevant for larger agent populations. |
| Magnitude or structured pruning | Missing systematic study | Compress trained dense networks and measure retained competence. |
| LoRA | Missing | Freeze base W and train low-rank BA updates; compare to full fine-tuning on unfamiliar settings and retention. Account for small-network overhead. |
| Early-exit models | Missing | Dynamic inference depth; only useful when inference dominates or scales to large populations. |
| Model/data/compute scaling laws | Partial | Jointly study parameter count, experience and compute under matched budgets; do not assume language-model scaling exponents hold for IHG. |

A 64-by-32 matrix has 2,048 weights. A rank-4 LoRA delta uses 384 trainable matrix parameters (rank times sum of dimensions); the original weights remain stored. Reduced parameter count is not automatically reduced machine-hours. Historical profiling indicated rollout and validation overhead dominated the end-to-end workload in reviewed configurations.

### 3.10 Generative models (lower priority without a demonstrated need)

| Concept | Status | Potential use |
|---|---|---|
| Autoencoders / VAEs | Missing | Representation and scenario modeling. |
| GANs | Missing | Generate structured scenarios when a procedural baseline is insufficient. |
| Normalizing flows | Missing | Model behavior or environment distributions. |
| DDPM and DDIM diffusion | Missing | Conditional generation of scenarios, with explicit validity and diversity testing against existing procedural generator. |
| Conditional generation | Missing as learned architecture | Sample arenas conditioned on constraints or difficulty, only if a research question requires it. |

## 4. Immediate methodology findings

1. **Imitation demonstration split:** In the reviewed `ImitationTrainer.collect()`, games were concatenated before shuffling and dividing individual decisions into train/validation. Correlated decisions from the same game may appear in both sets. Propose splitting by game seed before concatenation, maintaining a held-out game test bank. This does not invalidate an independent gameplay tournament; it qualifies within-game demonstration validation accuracy. (corrected 2026-12-26 by audit: verified at `training/imitation.py:329-340`; the best-validation-loss genome is chosen on that split (`:392-394`). The play-based validation (`validation_games`, rotating seeds) is independent and unaffected. Registered as TD-085.)
2. **Repeated evaluation:** A tournament bank used repeatedly for configuration selection becomes a validation bank. Keep final evaluation seeds/tasks reserved for a frozen decision. Distinguish training-seed variation from game-level evaluation uncertainty.
3. **PPO accounting:** A 64/128 rollout comparison with fixed minibatch size and passes is not a fixed number of actual optimizer updates. Record actor and critic optimizer-step counts as well as update iterations, games, learner interactions, environment steps and wall time. (corrected 2026-12-26 by audit: verified: games, learner decisions and ticks are recorded since 0.12.3, but optimiser steps are not (`Adam.t` exists, `brain/mlp.py:200`, and is not stored). Registered as TD-086.) When schedules use iterations, doubling games also changes exposure cadence and curriculum decision frequency.
4. **Curriculum interpretation:** Reward and win rate are not necessarily comparable across tasks because lesson difficulty, action masks and sometimes rewards change. Include common reference-task probes, earned/forced transitions, changes in LR, and retention.
5. **Stopped trajectories:** In reviewed 6F aggregate learning curves, interpolation carried stopped runs' final observations forward; the curve was truncated when fewer than half of cell runs remained active. Explicitly label carried-forward versus observed values, show active run counts and avoid treating extrapolated points as observed learning. Active-only means can also be selection-biased. Consider fixed-budget checkpoint evaluation prospectively. (corrected 2026-12-26 by audit: verified at `analyses/scripts/exp6f/analysis.py:544-552`: `np.interp` holds the last value flat and the curve is cut where under half of a cell's runs are training. The carried segments are not drawn differently and active counts are not shown; the script is frozen. For new designs, evaluate saved checkpoints at registered interaction budgets instead of continuing runs past the criterion. Registered as TD-087.)
6. **Preregistered statistics:** Maintain the existing run-level experimental unit, seed blocking, multiple-comparison correction, confidence intervals, practical margins, censoring rules and independent review. Do not retroactively make an exploratory finding confirmatory or reuse final tournament outcomes to choose treatment levels without a fresh confirmation bank.

## 5. Graph and reporting standard

The course's learning/validation curves, muP width/LR plots, HW 11 batch-size response curves, gradient-norm exercises, SVD plots, and computation comparisons motivate the following standards. These are project-specific recommendations informed by the course, not a claim that every rule was explicitly mandated by the faculty.

### 5.1 Every research figure

- Answer a specific question; identify outcome, treatment, experimental unit, seed count, units, and relevant protocol.
- Use comparable panel axes, scales, colors, line styles, legends and fixed condition ordering. Use readable labels, colorblind-safe choices, and vector PDF/SVG export where useful.
- Show individual run observations or traces alongside aggregate means/intervals where practical. Distinguish SD, SE, confidence intervals and prediction intervals. Do not report game-level error bars as independent-training-run uncertainty.
- Preserve raw data and declare smoothing windows, decimation, interpolation, missing-data handling and censoring. Do not treat time-correlated observations as independent.
- Plot relevant baselines: chance under the exact game protocol, control condition, no-effect line, and practical significance margins. For 24 exchangeable slots, one slot's chance reference is 1/24 and six slots' is 6/24; verify regime and assumptions. (corrected 2026-12-26 by audit: these figures hold for tournaments, which seat copies inside the 24-tribute field. A lesson seats the copies on top of the stage's opponents, so six copies play 29 tributes and luck gives 6/29 = 0.207 (`training/common.py:238`, `designs/CHANCE_BENCHMARKS.md`). Derive chance lines from the configuration; do not type them.)
- Annotate earned/forced promotions, LR resets, network growth, stopping and code/environment changes.
- Distinguish training, validation/selection and genuinely held-out test performance. Do not interpret reduced PPO surrogate loss as direct evidence of rising competence.
- Use identical evaluations at matched resource or checkpoint budgets when asking about learning speed or generalization.
- Keep figures reproducible from versioned analysis scripts and data, with captions explaining limitations.

### 5.2 Scale selection

| Quantity | Recommended plot |
|---|---|
| Positive LR, entropy/regularization strength across orders of magnitude | Log axis (show zero separately) |
| Broad batch-size powers of two | Log2 horizontal axis |
| Model capacity / parameter count across orders of magnitude | Log axis |
| Discount factor | Consider effective reward half-life log(0.5)/log(gamma) rather than raw gamma |
| Gradient/weight/update magnitudes | Often log axis with explicit handling of zeros |
| Win rate | Linear with bounded probability representation and chance reference |
| Curriculum | Step plot with named ordinal stages; no interpolation of lesson identities |
| Time to criterion | Kaplan-Meier, at-risk/event/censor indicators; restricted mean reporting under registered horizon (corrected 2026-12-26 by audit: Kaplan-Meier is descriptive; the confirmatory scale is the restricted value at a common horizon in learner interactions (STATISTICAL_REPORTING_STANDARD.md sections 6.3 and 6.4). Wall time is distorted by thermal holds, the 210 s cooldown (`77898c4`) and system sleep (TD-077) and should not be a confirmatory axis.) |
| Seeds | Paired dots or small multiples; seed IDs are categorical, not a continuous predictor |
| Effect estimates | Forest plots with uncertainty, no-effect and practical margins |
| Relative costs | Plot ratios or differences with clear units/sign and denominator; log ratios where analysis uses them |

### 5.3 Figure types for planned experiments

| Research question | Plot |
|---|---|
| Does supervised learning generalize? | Train and validation cross-entropy/accuracy, game-grouped held-out evaluation |
| Does policy competence improve? | Fixed-task evaluation win rate against resource budget; separate training reward |
| What is the optimal LR at different batch sizes? | Held-out outcome vs log LR, one curve per batch; estimated optimum LR vs log batch size |
| Do wider networks require other LRs? | Side-by-side width-by-LR response and activation/update RMS |
| How does architecture scale with compute? | Competence vs parameter count, interactions and machine-hours; matched budgets or Pareto frontier |
| Are gradients stable? | Per-layer pre/post clipping RMS, clip fraction, gradient covariance/similarity, actor and critic panels |
| Do weight updates have low effective rank? | Singular-value spectra, cumulative spectral energy and effective rank over training |
| Does regularization improve generalization? | Validation/test outcome vs penalty/noise/dropout; train/validation gap and weight magnitude |
| Do agents retain prior skills? | Retention matrix by lesson and checkpoint; earned/forced promotions visible (corrected 2026-12-26 by audit: the retention panel (`training/retention.py:26`) replays earlier lessons against fixed bars only; a common reference-task probe (proposed row E32) does not exist.) |
| Do agents exhibit distinct behaviors? | Standardized feature PCA, cluster validation, behavior-vs-competence scatter with independent policies as points |
| How quickly/reliably do agents meet criterion? | Kaplan-Meier in updates, games, interactions, wall time; report censoring and restricted means |
| Is a treatment practically meaningful? | Contrast estimate + interval, Holm-adjusted test when registered, practical margin and exact test family |

## 6. Proposed integration with the research program

These are candidate research packages, not automatic new experiments. (corrected 2026-12-26 by audit: the mapping from these packages P1 to P10 to roadmap packages W01 to W61 and E01 to E16, with new packages E17 and W62, is in COURSEWORK_AUDIT.md section 7.) Reconcile them with the current roadmap, findings, hypotheses, open questions and engineering constraints. The existing roadmap already contains architecture/regularization, constructive learning, generalization, emergent behavior and memory phases; prefer extending relevant existing entries rather than duplicating identifiers.

| Priority / proposed package | Candidate techniques | Research question and gating |
|---|---|---|
| P1. Measurement infrastructure | Layer norms, updates, spectra, gradient noise, true optimizer-step counts; grouped validation and figure standard | Explain existing training before changing it. Small overhead, opt-in logging, golden compatibility and independent review. Preserve frozen running experiments. |
| P2. Learning-rate/batch scaling | Rollout size, minibatch size, matched exposure/promotion cadence, LR response | Finish/reconcile Experiment 6 and existing follow-ups; consider independent diagnostic pilot before prospective experiments. Match the resource relevant to the question. |
| P3. Regularization baseline | Adam vs Adam+L2 vs AdamW, reference L2/KL, dropout/noise | Test competence and generalization; separately tune strengths; start dropout on imitation before stochastic PPO. |
| P4. Optimizer geometry and moments | SGD, momentum, Adam, AdamW, Muon, optional SignSGD/Shampoo | Compare properly tuned optimizers, measured update geometry and wall-clock cost; distinguish policy and critic. |
| P5. Activation, normalization and scaling | Tanh/ReLU/SELU/GELU, matched initializers, LayerNorm/RMSNorm, residuals, muP | Test width/depth by optimization interaction, not only network capacity. |
| P6. Representation analysis | PCA, SVD, probes, sensitivity, ablations, clustering | Use archived champions and fresh evaluation/probe data; avoid new training when retrospective analysis suffices. |
| P7. Transfer and robustness | LoRA, fine-tuning, teacher-relative L2/KL, augmentation, noise | Adapt to varied held-out environments while retaining previously measured skills. |
| P8. Spatial/temporal architectures | CNN, GNN, observation stacking, GRU, SSM, entity attention | Identify representation or memory limitation first; compare appropriate inductive biases without silently increasing information access. |
| P9. Alternative objectives | Distillation, self-supervision, meta-learning, learned reward, preference optimization; value-based baselines | Only after baseline and evaluation designs are stable; data, objective and independent evaluation must be defined. |
| P10. Compression/generative studies | Pruning, quantization, diffusion or other generative models | Conditional on measured inference or scenario-diversity limitation; lower immediate priority. |

A factorial design can connect these techniques to existing econometric methodology: e.g., cross regularization strength with width while blocking by seed; report treatment main effects, interaction, effect uncertainty and predefined practical thresholds. The same design is not automatically suitable for every question. Predefine power/sample-size justification, budget, evaluation protocol and analysis; avoid large unprincipled grids.

## 7. Source references and repository anchors

### Coursework materials (local/private references)

(Cited by short name; filenames removed 2026-12-26 under the owner's rule that the materials stay local and are cited by short name.)

1. UC Berkeley EECS 182, Fall 2025: homework sets HW 0–13.
2. The lecture notes, lectures 1–27 (handwritten lecture collection; selected review includes local linearization around PDF p. 57, NanoGPT speedrun p. 81, muP width-vs-LR figure p. 97, RMS feature/update scaling pp. 101–105, spatial inductive bias p. 121, normalization p. 137, RNN/SSM notes pp. 169/181, meta-learning p. 253 and reference-policy KL p. 277). Page references are PDF page numbers, not lecture numbers.
3. The final exam solution: especially Q3 (Muon and other optimizers), Q4 (quantization), Q8 (rank of updates), Q9 (muP), Q10 (sequence architecture compute), Q11 (residual/pre-norm).
4. Simon J. D. Prince, *Understanding Deep Learning*, May 29, 2025 version, Chapters 3–9 (fundamentals, optimization, performance and regularization), 10–13 (CNNs, residuals, attention, graphs), 14–18 (generative models), 19 (reinforcement learning).
5. Jonathan R. Shewchuk, *Concise Machine Learning*, May 5, 2025, Lectures 1 (train/validate/test), 12–13 (bias/variance and shrinkage), 16–23 (neural networks and dimensionality reduction), bonus spectral clustering.
6. Garrett Thomas, *Mathematics for Machine Learning*, January 11, 2018, §§3.12–3.15 (SVD, matrix norms, low-rank approximation), §§4.2–4.6 (derivatives, Jacobians, Hessians, Taylor expansion).
7. David Donoho, *Data Science at the Singularity*, Harvard Data Science Review, 6(1), 2024, Sections 3–5: shared data, code/re-execution, standardized challenges and frictionless reproducibility; DOI: 10.1162/99608f92.b91339ef.
8. A student reflection on using an AI assistant for HW 12: illustrates the need to independently verify complexity and graph interpretation when using AI assistance.

### IHG source anchors (verify current paths after repo changes)

- [MLP, backprop and Adam](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/brain/mlp.py)
- [Initializers and activations](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/brain/initializers.py)
- [Neural policy and masks](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/brain/neural.py)
- [REINFORCE](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/training/reinforce.py)
- [PPO](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/training/ppo.py)
- [Imitation and demonstration split](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/training/imitation.py)
- [Plotting code](https://github.com/Toba4366/infinite-hunger-games/blob/main/hunger_games/research/plots.py)
- [Historical initializer experiments](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/results/initializers/README.md)
- [Historical size experiments](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/results/sizes/README.md)
- [Research charter](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/RESEARCH_CHARTER.md)
- [Research status](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/RESEARCH_STATUS.md)
- [Research roadmap](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/RESEARCH_ROADMAP.md)
- [Experiment 6D results](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/analyses/EXP6D_RESULTS.md)
- [Experiment 6F design](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/designs/EXP6F_DESIGN.md)
- [Experiment 6F analysis](https://github.com/Toba4366/infinite-hunger-games/blob/main/docs/research/program/analyses/scripts/exp6f/analysis.py)

## 8. Recommended next action for the coding/research agent

1. Add this document as background/coursework assessment in the local repository, preserving its provenance and assessment-only status.
2. Cross-check all statuses and paths against current code, research registries, and recent experiments. Correct stale statements with precise evidence; distinguish implemented, planned, tested, supported and confirmed.
3. Produce a mapping from individual coursework concepts to existing research question, hypothesis, experiment, finding, or technical-debt IDs where they exist; mark unmatched concepts as candidate questions. Do not invent or duplicate IDs.
4. Propose changes to roadmap and research documentation, with rationale, dependencies and compute/engineering estimates. Distinguish instrumentation, retrospective analysis and prospective experiments. Integrate with current project governance, not as an independent parallel roadmap.
5. Present an owner-reviewable priority list; no new implementation, experiment runs, changes to frozen scripts, or pushes are implied by this assessment. Cite the coursework by question or section rather than committing its private PDFs.

**Bottom line:** IHG already applies the foundations of neural networks, policy gradients, coursework-linked optimization and rigorous computational experimentation. The principal gaps are SGD/Adam alternatives and explicit regularization; update geometry and feature diagnostics; width-aware parameterization and normalization; representation/interpretability; and structured spatial and temporal learning. The aim is to use these concepts to explain and test the mechanisms of learning, not to turn every course topic into a feature.
