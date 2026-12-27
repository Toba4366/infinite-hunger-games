"""training/ppo.py - Proximal Policy Optimisation, the method the zombie video uses.

PPO improves on REINFORCE in two ways. First, it reuses each batch of
experience for several gradient passes instead of one. Second, it clips
the probability ratio between the new and old policy so no single update
can move the policy too far, which is what makes the reuse safe. It also
uses generalised advantage estimation (GAE), which blends the one-step
value error with the full return to trade bias against variance.

Everything else (episode collection, the value network, validation,
events, the curriculum) is inherited from `ReinforceTrainer`.
"""

# Settings.
from dataclasses import dataclass

# numpy for the maths.
import numpy as np

# The softmax.
from hunger_games.brain.neural import MENU_SIZE, softmax

# The parent trainer and its settings.
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, explained_variance


@dataclass
class PPOConfig(RLConfig):
    """The RL settings plus PPO's own knobs."""

    # The ratio clip: new/old probability ratios are kept within 1 +/- this.
    clip_ratio: float = 0.2
    # Gradient passes over each batch of experience.
    update_epochs: int = 4
    # Samples per gradient step.
    minibatch_size: int = 256
    # GAE lambda: 1 is the full return, 0 the one-step error.
    gae_lambda: float = 0.95
    # Stop the passes early once the policy has moved this far from the one that collected the batch, measured as
    # the mean of (ratio - 1 - log ratio) over the whole batch after each pass: the "k3" estimator of Schulman's
    # note "Approximating KL Divergence" (2020), unbiased and never negative. None (the default) never stops early.
    target_kl: float | None = None


class PPOTrainer(ReinforceTrainer):
    """REINFORCE's machinery with PPO's clipped, multi-pass update."""

    # Label for run folders.
    method = "ppo"

    def _advantages(self, rewards: np.ndarray, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """GAE advantages and value targets for one trajectory."""
        # Discount and lambda.
        gamma = self.config.reward.discount
        lam = self.rl.gae_lambda
        # Output.
        advantages = np.zeros_like(rewards)
        # Running advantage from the end (the value after the last step is 0: the episode ended).
        running = 0.0
        for t in range(len(rewards) - 1, -1, -1):
            next_value = values[t + 1] if t + 1 < len(values) else 0.0
            delta = rewards[t] + gamma * next_value - values[t]
            running = delta + gamma * lam * running
            advantages[t] = running
        # Targets for the value network.
        return advantages, advantages + values

    def _update(self, episodes: list[dict]) -> tuple[float, float, float]:
        """Several clipped policy passes and value passes over the collected experience."""
        # The record of this update for learning.json: the last KL estimate, the passes completed, an early stop.
        self.update_extras = {"kl": float("nan"), "update_epochs": 0, "early_stopped": False}
        # Gather trajectories.
        xs, acts, advs, targets, masks = [], [], [], [], []
        # Diagnostics: the critic's predictions before the update, kept only when they are wanted.
        diagnosing = self.rl.instrument != "off"
        full = self.rl.instrument == "full"
        predictions = []
        for episode in episodes:
            for pid, vectors in episode["vectors"].items():
                if len(vectors) == 0:
                    continue
                values = self.value.forward(vectors)[:, 0]
                advantage, target = self._advantages(episode["rewards"][pid], values)
                xs.append(vectors)
                acts.append(episode["indices"][pid])
                advs.append(advantage)
                targets.append(target)
                if diagnosing:
                    predictions.append(values)
                # One allowed-vector per state, so masked logits stay masked in the update: the per-step masks when
                # the game recorded them (the legality mask varies by step), else the lesson's mask for every step.
                rows = episode.get("allowed", {}).get(pid)
                if rows is not None and len(rows) == len(vectors):
                    masks.append(np.asarray(rows, dtype=bool))
                else:
                    allowed = episode.get("action_allowed")
                    masks.append(
                        np.tile(np.ones(MENU_SIZE, dtype=bool) if allowed is None else allowed, (len(vectors), 1))
                    )
        # Nothing collected.
        if not xs:
            return 0.0, 0.0, 0.0
        # Stack.
        states = np.concatenate(xs)
        # A panel of recent states, kept for measuring how much a growth event changes the policy.
        self._last_states = states[:512]
        actions = np.concatenate(acts)
        advantages = np.concatenate(advs)
        value_targets = np.concatenate(targets)
        allowed_rows = np.concatenate(masks)
        count = len(states)
        # Normalise the advantages.
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        # The old policy's log-probabilities of the actions taken (fixed for all passes).
        old_logits = np.where(allowed_rows, self.policy.forward(states), -1e9)
        old_log_probs = np.log(softmax(old_logits)[np.arange(count), actions] + 1e-12)
        # Bookkeeping for the record.
        policy_losses, value_losses, entropies = [], [], []
        # Diagnostics: rows outside the clip range, the running k3 sum and the rows seen, over every minibatch.
        outside, kl_total, rows_seen = 0, 0.0, 0
        # Diagnostics (full): the whole-batch KL after each pass, and the policy's entropy before the first.
        kl_by_pass = []
        if full:
            self.diag_extras["diag_entropy_before"] = self._batch_entropy(old_logits)
        # Several passes.
        for _ in range(self.rl.update_epochs):
            # Shuffle.
            order = self.rng.permutation(count)
            # Minibatches.
            for start in range(0, count, self.rl.minibatch_size):
                batch = order[start : start + self.rl.minibatch_size]
                x, a, adv, old_lp, target = (
                    states[batch],
                    actions[batch],
                    advantages[batch],
                    old_log_probs[batch],
                    value_targets[batch],
                )
                n = len(batch)
                # Policy forward, with the lesson's forbidden menu items masked as in the episodes.
                logits, cache = self.policy.forward_cached(x)
                logits = np.where(allowed_rows[batch], logits, -1e9)
                probs = softmax(logits)
                log_probs = np.log(probs + 1e-12)
                chosen = log_probs[np.arange(n), a]
                # Ratio new/old.
                ratio = np.exp(chosen - old_lp)
                # The clipped objective: which samples are inside the clip region (gradient flows) and which are not.
                clipped = np.clip(ratio, 1.0 - self.rl.clip_ratio, 1.0 + self.rl.clip_ratio)
                surrogate = np.minimum(ratio * adv, clipped * adv)
                active = (ratio * adv <= clipped * adv).astype(float)
                # Entropy.
                entropy = -(probs * log_probs).sum(axis=1)
                # Diagnostics: how many rows the clip cut off, and how far the policy had drifted (k3 estimator).
                if diagnosing:
                    outside += int((np.abs(ratio - 1.0) > self.rl.clip_ratio).sum())
                    kl_total += float((ratio - 1.0 - (chosen - old_lp)).sum())
                    rows_seen += n
                # Gradient with respect to the logits of -surrogate: -adv * ratio * (onehot - p), only where active.
                one_hot = np.zeros_like(probs)
                one_hot[np.arange(n), a] = 1.0
                grad_logits = -(adv * ratio * active)[:, None] * (one_hot - probs)
                # Entropy bonus gradient.
                grad_logits += self.rl.entropy_bonus * probs * (log_probs + entropy[:, None])
                grad_logits /= n
                # Step.
                self.policy_optimizer.step(self._clip(self.policy.backward(cache, grad_logits), "policy"))
                # Value pass.
                v, value_cache = self.value.forward_cached(x)
                v = v[:, 0]
                self.value_optimizer.step(
                    self._clip(self.value.backward(value_cache, (2.0 * (v - target) / n)[:, None]), "value")
                )
                # Record.
                policy_losses.append(float(-surrogate.mean() - self.rl.entropy_bonus * entropy.mean()))
                value_losses.append(float(np.mean((v - target) ** 2)))
                entropies.append(float(entropy.mean()))
            # One more pass done.
            self.update_extras["update_epochs"] += 1
            # Target KL (off by default): how far the policy has drifted from the one that collected the batch,
            # over the whole batch; past the target, the remaining passes would only overfit it, so stop.
            pass_kl = (
                self._batch_kl(states, actions, allowed_rows, old_log_probs)
                if self.rl.target_kl is not None or full
                else None
            )
            if full:
                kl_by_pass.append(pass_kl)
            if self.rl.target_kl is not None:
                self.update_extras["kl"] = pass_kl
                if self.update_extras["kl"] > self.rl.target_kl:
                    self.update_extras["early_stopped"] = True
                    break
        # Diagnostics: the update's summary numbers, written once the passes are done.
        if diagnosing and rows_seen:
            self.diag_extras["diag_clip_fraction"] = outside / rows_seen
            self.diag_extras["diag_approx_kl"] = kl_total / rows_seen
            self.diag_extras["diag_explained_variance"] = explained_variance(np.concatenate(predictions), value_targets)
        if full:
            self.diag_extras["diag_kl_by_pass"] = kl_by_pass
            self.diag_extras["diag_entropy_after"] = self._batch_entropy(
                np.where(allowed_rows, self.policy.forward(states), -1e9)
            )
            self.diag_extras["diag_explained_variance_after"] = explained_variance(
                self.value.forward(states)[:, 0], value_targets
            )
        # Means over the passes.
        return float(np.mean(policy_losses)), float(np.mean(value_losses)), float(np.mean(entropies))

    @staticmethod
    def _batch_entropy(logits: np.ndarray) -> float:
        """Mean entropy of the softmax of already masked logits, one row per state."""
        # The probabilities and their logs, as the passes compute them.
        probs = softmax(logits)
        return float(np.mean(-(probs * np.log(probs + 1e-12)).sum(axis=1)))

    def _batch_kl(
        self, states: np.ndarray, actions: np.ndarray, allowed_rows: np.ndarray, old_log_probs: np.ndarray
    ) -> float:
        """KL(old || new) over the batch by the k3 estimator: mean of (ratio - 1 - log ratio), ratio = new / old."""
        # The current policy's log-probability of each action taken, masked exactly as the passes mask them.
        logits = np.where(allowed_rows, self.policy.forward(states), -1e9)
        new_log_probs = np.log(softmax(logits)[np.arange(len(states)), actions] + 1e-12)
        # log ratio, then the estimator; it is 0 when nothing moved and grows with the drift, never negative.
        log_ratio = new_log_probs - old_log_probs
        return float(np.mean(np.exp(log_ratio) - 1.0 - log_ratio))
