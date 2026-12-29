# Research decisions

Decisions that shaped the program, with who made them, why, and what they imply. Decisions the lead took without
the owner's explicit guidance are marked **lead** so the owner can revisit them. Newest first.

## 2026-12-28, later (6G stage 1 budget 50 h; standing requirement: continuous machine use)

Recorded in the owner's terms.

1. **6G stage 1 budget raised to 50 elapsed machine-hours.** 45 h is kept as an escalation and forecasting threshold.
   The additional five hours are contingency capacity for completing the registered design, not authorisation to expand
   its scope. Active training, evaluation, cooldowns, thermal holds and retries continue to be recorded separately. The
   10 h per-run safety limit and the 95,000,000-interaction scientific cap are unchanged. The aggregate budget is
   enforced at new-cell launch boundaries. Gates 5 and 6 are completed, then stage 1 launches under the standing
   authority. Nothing is pushed.
2. **Standing operational requirement: continuous machine utilisation.** Every experimental queue automatically launches
   `caffeinate -i -s -w <orchestrator pid>`; sleep prevention is verified to be active and to remain active through
   training, cooldowns and transitions between runs. The next eligible run launches automatically once the required
   cooldown and safety checks pass. Minimum cooldowns: 60 s for short engineering benchmarks and 210 s for scientific
   training runs. Cooldowns are extended only when thermal conditions, safety checks or a registered design require it.
   With thermal monitoring unavailable, the conservative cooldown applies. All thermal protections and
   checkpoint-and-resume safeguards are preserved. Downtime is tracked separately by cause: cooldowns, sleep, thermal
   holds, technical failures and approval delays. Upcoming campaigns are prepared in parallel so that the machine waits
   as little as possible for engineering, analysis or documentation. The objective is to maximise productive
   machine-hours through June 14 without sacrificing experimental validity or hardware safety.

Note (lead): the owner's cooldown policy of 2026-12-27 set a minimum of 30 s for engineering benchmarks under 10 minutes;
this entry says 60 s. The lead applies the later and more conservative 60 s and asked the owner to confirm on
2026-12-28 (pending).

Lead implementation: `budget.escalate_hours` (an alert line that stops nothing) and `budget.prevent_sleep` (default on:
the orchestrator holds and watches caffeinate, restarts it if it dies, and counts sleep time apart from cooldowns and
holds) in `experiments/orchestrate.py`. Technical-failure downtime comes from the attempt history; approval delays are
recorded by hand in COMPUTE_BUDGET.md. The 6G manifest sets `max_hours: 50` and `escalate_hours: 45`.

**Stage 1 freeze (2026-12-28).** `designs/EXP6G_STAGE1_FROZEN_PLAN.md` sha256 `dd9ca4d505312d95f9407b8f6e6a6f4c5ecf7c454dcec6a2d37e1e64a15ba2b2` holds every other hash
(manifest `025e75860683`, design, analysis script and tests, orchestrator, trainer code, gate 4 and timing records) and
the registered launch and analysis commands. Gates 5 and 6 passed after independent review; to be launched under the
standing authority.

## 2026-12-28 (6G safety stop 10 h; O4 quantities; diagnostic performance debt; crash cooldown gap; roadmap)

Recorded in the owner's terms, after the gate 4 result (diagnostics cost 21 to 25 percent per early-lesson iteration).

1. **6G safety stop raised from 8 h to 10 h, uniformly across all arms (option A).** Differential missingness is the
   greater concern. The registered interaction cap, curriculum stopping conditions, progress watchdog, thermal
   protections and checkpoint-and-resume requirements are retained. The 10 h stop is a maximum safety ceiling, not a
   target duration. A run reaching it is recorded under the prospectively registered missingness and interruption
   rules; no arm is selectively excluded, restarted or extended after its results are seen. The 45 h campaign planning
   budget is distinct from the larger maximum elapsed time possible under the run-admission policy (about 54 h); the
   owner accepts the reported estimates provided no run is admitted contrary to the approved policy.
2. **O4: the lead's cautious reading of the overhead rule is approved.** Full mechanism diagnostics are kept; O4 is
   reported as potentially distorted by measurement overhead; the separate diagnostics-off timing benchmark proceeds.
   Five quantities are kept distinct: observed instrumented training time to criterion; uninstrumented iteration
   throughput; estimated uninstrumented computational efficiency; optimizer-update efficiency; sample efficiency. A
   short timing benchmark measures throughput and does not by itself establish uninstrumented time to criterion over a
   whole trajectory. The uncertainty about between-arm overhead differences is preserved: no claim of demonstrated
   equality or difference that the data cannot establish.
3. **Diagnostic performance debt registered.** A separate engineering lane profiles the diagnostics and looks for
   cheaper implementations that keep the scientific information and do not change learning (reuse of optimizer
   intermediates, fewer forward passes and array operations, vectorisation, buffered logging, sampling frequency,
   overhead by lesson and training stage). It proceeds independently of 6G: 6G is not delayed for it, and no
   unvalidated change enters 6G or differs between its arms. Adoption requires numerical validation, independent review
   and before-and-after performance measurements.
4. **Cooldown changes approved.** The orchestrator-crash cooldown gap is registered as technical debt; persisting the
   last known completion or interruption time across restarts is investigated. When the thermal state is unavailable
   and the previous workload history cannot be established, a conservative cooldown is preferred to an immediate launch.
   Until the gap is resolved, automated crash recovery must not bypass the intended thermal protection.
5. **Roadmap reconciliation.** W13, W14 and the 6G stage 2 and stage 3 projections are recalculated with the measured
   overhead, and the June 14 roadmap is updated: expected and conservative machine occupancy, diagnostic overhead, setup,
   cooldowns and thermal holds, reruns and interruptions, engineering and independent-review capacity. June 14 stays the
   research deadline; no arbitrary lifetime compute limit.
6. **6G proceeds:** diagnostics-off timing benchmark; recalculated estimates; design amendments and freeze; frozen design,
   manifest, analysis and software hashes recorded; independent final review; stage 1 launched under the standing
   authority, with no further approval if every gate passes and no new substantive discrepancy appears. While 6G runs,
   the authorised parallel engineering workstreams continue on independent branches, avoiding computationally intensive
   work that could distort its timing. Raw benchmark records, their provenance and reproducible analyses are preserved.
   Reviewed changes are committed locally; nothing is pushed without separate authorisation.

Lead implementation: four lanes in separate worktrees (6G amendments and timing benchmark; crash cooldown gap; roadmap;
diagnostic performance investigation), with a shared CPU lock intended to keep heavy tests and profiling away from
timing measurements. It was breached once: one lane ran three test files without the lock during the first timing-benchmark
probe; the overlap was disclosed in the 6G design and that probe was repeated.

## 2026-12-27, evening (cooldown policy)

Recorded in the owner's terms. Asked whether the 210 s pause could be shortened for short runs during the 6G gate 4
overhead measurement.

1. **The gate 4 measurement finishes with the original 210 s cooldown**, so every run in it shares the same conditions.
2. **Cooldown policy for future runs.**
   - Engineering benchmarks expected to take under 10 minutes: a minimum cooldown of 30 s.
   - Scientific training runs: the mandatory 210 s cooldown stays.
   - Benchmarks that investigate runtime or performance differences may prescribe longer cooldowns in their frozen designs.
   - The thermal state is still checked before every launch, and the cooldown is extended when necessary.
   - If thermal-state monitoring is unavailable, the conservative 210 s cooldown applies.
3. **Cooldown and thermal-hold durations are recorded separately from active compute time.** The orchestrator's ledger
   already does this per attempt (`thermal.cooldown_seconds`, `thermal.hold_seconds`) and in its run totals.
4. **30 s is a provisional engineering default**, not an empirically established cooling period. It is revisited if later
   measurements show temperature-related performance drift.
5. The current measurement and the remaining 6G gates continue without interruption.

Implementation (lead): `experiments/orchestrate.py` now stretches any shorter cooldown to 210 s
(`CONSERVATIVE_COOLDOWN_SECONDS`) since the previous cell's end whenever the thermal reading is "unavailable", with two
tests in `tests/test_thermal.py`. A manifest with `thermal_gate: false` never reads the state; only the test suite's tiny
manifests use it, and a real manifest with a short cooldown must keep the gate on. `experiments/benchmark_tick.py` keeps
its 210 s default (it measures runtime differences, the third case) and now also tops a shorter `--cooldown` up to 210 s
when the state cannot be read.

## 2026-12-27, later (B-30 and B-31 approved; simulator scope held)

Recorded in the owner's terms. This supersedes the B-30 and B-31 lines of the earlier entry of the same day, kept below.

1. **B-31 approved.** `r` = 1 is the baseline, with 0.5, 2 and 4 as experimental arms. The credibility cost multiplier
   (1 + gamma x (1 - `proxy_credibility`), gamma 1) and the quick-reversal credibility penalty (a revoke within 48 ticks
   multiplies `proxy_credibility` by 1 - lambda, lambda 0.3) are retained. Varying `r` changes **both** the intervention
   budget cost (`c_revoke` = `r` x `c_enable`) and the audience approval penalty (`a_revoke` = `r` x `a_enable`). These are
   coupled mechanisms that may be investigated separately in future experiments (RQ-130).
2. **B-30 approved**, all three rules, with the clarification that an alliance with only one surviving member still
   dissolves (rule set in designs/SIMULATOR_V2_SPEC.md section 19.7). The suspension protects alliances with at least two
   and at most `k_joint` living members, including before they reach the joint-victory eligibility threshold. Voluntary
   departure is always possible. When joint victory is revoked, the original automatic rule resumes on the next tick.
3. **Standing rule: scope (owner, 2026-12-27).** These decisions are sufficient for now, and the simulator's scope is not to be
   expanded further until implementation catches up with the design. The lead applies it this way (lead's implementation,
   not the owner's words): no new simulator mechanics or decision items until then; proposals go to a parking list without being designed.
4. The existing approved workstreams continue. 6G proceeds once all pre-launch gates have passed. Nothing is pushed without
   separate authorisation.

## 2026-12-27 (checkpoint validation accepted; B-25 to B-32; 6G safety stop; capacity; belief study; no push)

Recorded in the owner's terms. The owner found the briefing satisfactory.

0. **Checkpoint-and-resume.** The completed checkpoint-and-resume validation is approved for the methods it covers (the
   REINFORCE and PPO comparison variants; merged as 6e85972). The GA, NEAT and imitation-learning recovery limitations
   (they still retrain in place on resume) stay registered separately (TD-090).
1. **Simulator v2** (designs/SIMULATOR_V2_DECISIONS.md, designs/SIMULATOR_V2_SPEC.md).
   - B-25 approved: abandonment timeout off by default, with 48 ticks as an experimental arm.
   - B-26 approved with a clarification: ownership transfer may clear ownership-based permissions, but must not erase
     previously acquired knowledge of chest locations or access mechanisms. Knowledge, permission and physical access
     remain distinct.
   - B-27 confirmed: when the death-drop flag is off, the carried chest is retired, with no alternative death-drop mechanism.
   - B-28 approved: unauthorised deposits into restricted chests are distinguished from deposits into public or unclaimed
     chests.
   - B-29 approved as a provisional baseline (6 natural, 3 central, plus sponsor containers). Chest abundance and chest
     density are registered as future experimental variables (RQ-129).
   - B-30 approved in principle as an extension. The owner asked to clarify when dissolution becomes suspended, so that
     joint-victory eligibility does not prematurely prevent voluntary dissolution. The **lead's** clarification (spec
     section 19.7) is a proposal awaiting the owner's confirmation.
   - B-31 is not finalised: the owner asked what `r` = 1 represents, its units and which actions incur the cost. It awaits
     the owner after the explanation in designs/SIMULATOR_V2_DECISIONS.md.
   - B-32 approved as an extension: the solo-victory baseline is retained, and full individual rewards are compared against
     split rewards.
2. **Experiment 6G.** The owner approves extending the operational safety stop to 8 hours, uniformly across all arms,
   provided the revised dry-run estimates support it. The scientific cap stays at 95 million learner interactions. The
   longer limit must not override thermal protections, checkpoint validation or interruption-handling rules. W13 and W14
   costs are recalculated after the manifest is finalised. Gates 3 to 6 are completed, and 6G launches under the existing
   standing authority once all gates pass.
3. **Capacity.** Neither option A nor option B is chosen; both are preserved as contingency plans. Actual machine
   utilisation, engineering throughput and remaining projected costs are reassessed monthly, with a formal decision
   checkpoint on April 30, or earlier if the critical path becomes threatened. Priority order: the flagship agent,
   confirmation, replication and manuscript evidence. Cheaper substitutes are evaluated by the evidence they actually
   provide, and are never treated as equivalent to full experiments.
4. **Belief study.** 8 seeds per arm and the secondary B4-versus-B0 comparison are retained for now. The option of a
   separately designed, fresh-seed confirmatory study after the initial investigation is preserved. Exploratory or secondary
   findings are never promoted retrospectively into confirmatory evidence.
5. **Remote.** Nothing is authorised to be pushed.

## 2026-12-26, end of day (6G scientific cap; checkpoint requirements; option Q core; B-27; belief-study details; W49 trigger; capacity)

Recorded in the owner's terms.

1. **Experiment 6G.** Wall-clock censoring is replaced by a prospectively defined scientific cap, subject to independent
   statistical review. U2g, S128g and S64 relate judged iterations, PPO updates, games and learner interactions differently,
   so the cap is justified against the research objectives rather than inherited from 6F's iteration cap. The six-hour wall
   clock stays as an operational safety stop. Operational interruptions, implementation failures, thermal interruptions,
   algorithmic stopping events and scientific censoring are distinguished. How interrupted runs and missing outcomes affect
   the analysis and the conclusions is defined in advance; interrupted runs are never silently excluded or treated as
   ordinary right-censored observations without justification. The reproducibility, review and freeze gates are completed
   before launch.
2. **Checkpoint-and-resume.** No merge until the silent-restart and validation-bypass issues are resolved and independently
   reviewed. Missing or corrupted checkpoints during a requested recovery fail explicitly. A fresh restart requires an explicit
   decision and a separately identifiable run. Uninterrupted and resumed training are validated against each other: weights,
   optimizer state, RNG state, curriculum state, learning-rate state, counters and final evaluation results. (Lead note: the
   change merged as c337a6c shortly before this message arrived, after both issues were fixed and an independent re-review
   reproduced the original failure and found it refused at every step. The three requirements first stated here, a separately
   identifiable fresh restart, explicit detection of uncommitted trainer edits, and final evaluation results compared across a
   resume, are being verified now; any gap is fixed through review, and the owner is told plainly.)
3. **Simulator v2.** Core option Q is approved (M5b and M5c on top of option P). The broader option Q objectives (alliances,
   locks, changeable victory rules, fire and smoke) stay in the research roadmap as modular future extensions. B-27: the
   death-drop flag is preserved and no other mechanic may bypass it silently. The full B-25 to B-32 table comes to the owner
   before the remaining decisions are finalised.
4. **Belief study.** The B4-versus-B0 comparison is kept as secondary, unadjusted evidence, clearly distinguished from
   confirmatory evidence; if a confirmatory superiority claim is wanted, the lead proposes a prospective testing family. Both
   48- and 96-tick time constants are investigated in the scripted screen, related to empirical encounter intervals, health
   changes, healing and information persistence. Prospective promotion criteria from scripted to trained comparisons cover
   correctness, information leakage, calibration, behavioural relevance, computational cost and practical effect sizes.
5. **W49.** The W26-advantage prerequisite is removed. An outcome-independent eligibility trigger is defined, and the
   dependence introduced by reusing W26 observations is acknowledged. W49 is never described as an independent replication.
6. **Capacity and roadmap.** The forecast reflects the 391-hour conservative overrun and identifies critical-path
   requirements, inexpensive retrospective or scripted alternatives, conditional expansion opportunities and potential
   deferrals. Priority stays with experimental integrity, independent replication, the flagship agent and the manuscripts;
   statistical rigour is not silently reduced to meet the deadline.
7. **Coursework.** The owner handles the local permission separately. Personal exams and graded answers stay excluded.
8. **Follow-up the same evening.** c337a6c is not reverted, since the original checkpoint requirements were independently verified. The three additional checkpoint validation requirements are completed before recovery is relied on during scientific experiments. Code-integrity checks distinguish experiment-relevant changes from unrelated documentation edits. The revised 6G analysis is tested on synthetic cases representing every stopping category, including incomplete runs and differential interruption rates between arms. The four lanes continue in parallel; once their deliverables are reviewed, the owner receives the remaining decisions, the updated capacity forecast and the 6G pre-launch readiness assessment. 6G proceeds under the standing launch authority once every required gate has passed. Nothing is pushed without separate authorisation.

## 2026-12-26, decisions on the three briefings (design B amended; option P minimum, Q preferred; W49 replaced by a screen; checkpoint, numerical environment, 6G gates; parallel engineering)

Recorded in the owner's terms. The owner reviewed the checkpoint-and-resume update, the 6G diagnostics review, the three
briefings and the simulator infrastructure update.

1. **Belief study: design B, with amendments.** The 32-run design (N0, B0, B1, B4 at 8 seeds) is approved. The prospective
   amendments to H-145 and RQ-120 are approved on condition that the original registered versions stay preserved and the
   rationale is recorded before launch. Scripted belief-model comparisons are screening tools, not substitutes for experiments
   with trained policies. The omitted belief-updating mechanisms stay research objectives. Prospective criteria decide whether
   scripted results justify trained comparisons. Beliefs about never-encountered and previously encountered opponents stay
   distinct. Perception accuracy, memory, belief updating and risk attitude stay experimentally distinguishable. Conservative
   assumptions are not to be equated with intelligence, nor optimistic ones with its absence. A traceability table maps every
   original and current belief-model identifier to its mechanism, research questions and experimental role, so that no
   objective is lost through renaming. (Record: `designs/BELIEF_STUDY_DESIGN_B.md`.)
2. **Simulator scope: option P is the committed minimum; option Q is the preferred expanded target.** Alliances, locks,
   changeable victory rules, fire and smoke are no longer excluded on the assumption of one engineering lane. The one-lane limit
   is to be examined, not assumed. Engineering capacity is separate from experimental compute capacity: features may be
   developed in parallel while experiments still run one at a time under the thermal and machine-occupancy rules. Scope is not
   to be overcommitted, and scientific standards are not weakened to expand it. Option R stays a stretch scenario, and its
   objectives and dependencies stay in the roadmap. (Record: `designs/PARALLEL_ENGINEERING_PLAN.md`.)
3. **Parallel branch-based development as a standing strategy to June 14.** Independent worktrees and feature branches let
   several engineers develop distinct feature families at the same time. Shared interfaces, configuration schemas, state
   representations and scientific contracts are defined and independently reviewed before parallel work starts. Integration
   branches and independent review gates come before any merge to main. Each running experiment stays isolated on its frozen
   code version; development and merges never modify the code or configuration of an active registered experiment. Expensive
   tests and benchmarks are scheduled so they do not disturb experiment timing, thermal management or comparability. Continuing
   responsibilities: feature development, architecture, statistical methodology, scientific validation, performance, technical
   debt, QA, security, integration and documentation. A dependency graph is maintained, and independent reviewers guard against
   conflicting implementations.
4. **W49 replaced by a conditional exploratory 8-run screen after W26.** Before launch the specification states: how architectures
   are selected, the environmental variation, the matched controls, the interaction contrasts, the seed allocation, the primary
   exploratory outcomes, and the criteria for a larger confirmatory study. Selection bias is handled if architectures are chosen
   from earlier results. An inconclusive screen is not evidence that interactions are absent. The underlying questions (partial
   observability, memory, recurrence, attention, observation noise, environmental generalisation) are preserved. (Record:
   `designs/W49_SCREEN_SPEC.md`.)
5. **Checkpoint-and-resume: operating-system file lock approved.** Before merging:
   - the exclusive lock is taken before any run data is modified;
   - concurrent writers to one folder are refused;
   - the lock releases when its process dies;
   - two processes can never hold different locks for one run folder;
   - an orchestrator crash cannot create duplicate runners;
   - resuming duplicates no iterations, validation records or analysis rows.

   Verified: atomic writes, integrity checks, retention of the previous valid checkpoint, and complete restoration of model,
   optimizer, RNG, scheduler, curriculum and configuration compatibility. A damaged latest checkpoint never silently falls back
   to an older one or a fresh start; any recovery is explicit, logged and consistent with the registered protocol. Tested where
   practical: real crashes, repeated suspend and resume, interrupted writes, multi-update iterations and concurrent launches.
   TD-080 closes only after the final independent review and merge.
6. **Numerical-library environments.** Every run records library versions, build information, and the requested and effective
   thread settings. A mismatch warning is acceptable in development; registered experiments refuse incompatible automatic
   resumption unless an explicitly reviewed compatibility rule allows it. The 6G manifest pins actual reproducible behaviour,
   not an unstated reading of library defaults. The 6F reference reruns must reproduce the registered historical outputs
   before treatment runs begin. If they do not, the launch stops, the discrepancy is diagnosed, and an independently reviewed
   resolution is presented. The environment is never adjusted until a favourable match appears. If needed, the lead proposes
   contemporaneous controls as a prospective amendment.
7. **6G diagnostics: the three review corrections approved** (the `mechanism` level, end-of-update ratio summaries, recorded and
   pinned thread settings). Within-update and end-of-update summaries are both kept. Each cosine and ratio is documented
   precisely, and exploratory diagnostics stay distinct from confirmatory outcomes. Overhead is re-measured on a quiet machine
   and compared across arms; if it biases efficiency comparisons, a separate timing benchmark is designed or the limitation is
   reported. The gates before launch, in order:
   1. merge the reviewed diagnostics and checkpoint changes;
   2. complete the analysis script;
   3. verify the reference configurations;
   4. confirm reproducibility and diagnostic non-interference;
   5. freeze the design, manifest and script with their hashes;
   6. complete the final pre-launch review.

   Once these pass, 6G proceeds under the standing launch authority.
8. **Simulator infrastructure: continuation approved**, subject to independent verification:
   - every earlier golden case is present and unchanged;
   - the 20 new games add coverage and replace none;
   - the new values come from the historical reference code;
   - every new flag defaults to historical behaviour;
   - the `environment` field breaks no loader, script, manifest or checkpoint reader;
   - with all flags off, outcomes, RNG states and training behaviour match within the exactness rules;
   - "no regression" is backed by repeated comparable benchmarks.

   Historical expected outputs are never regenerated from changed code to make tests pass. The correctness audit continues,
   and changes affecting scientific baselines keep independent review.
9. **B-25 to B-32:** to be presented together in one table (default, alternatives, cost, scientific consequences,
   recommendation), reconciled with the owner's earlier instructions on chests, relocation, unclaimed storage, persistent
   knowledge, intelligence-dependent locking, resource economics and property, fire and environment, curriculum, dynamic victory
   eligibility, and Gamemaker costs, credibility and simulated audience approval. Older recommendations are not assumed valid.
   (Record: the decision table at the top of `designs/SIMULATOR_V2_DECISIONS.md`.)
10. **Coursework phase 2:** read-only access is authorised to a dedicated local coursework folder in the owner's home directory,
    once the owner has copied the materials there. If a permission rule is needed, the lead supplies the exact rule. The Google
    Drive restriction is not circumvented, and no unrelated folder is read. PDFs, textbooks, graded work and extracted text stay
    outside the public repository. The audit keeps every relevant concept in the completion matrix: implemented, partial,
    missing, insufficiently investigated, insufficiently replicated. (Lead note: the folder does not exist yet. The project's
    local deny rule on PDF reads takes precedence over any allow rule, so the owner must narrow it; the lead does not edit
    permission settings.)
11. **Roadmap:** reconciled with these decisions and the latest estimates. The conservative shortfall informs scheduling and
    priority; it does not remove broad objectives. Kept:
    - required, desired and stretch tiers;
    - projected versus actual machine occupancy;
    - engineering and review capacity;
    - confirmation and replication requirements;
    - the flagship agent at P0;
    - explicit review triggers for deferred work;
    - the distinction between implementation, exploratory testing, confirmation, replication and generalisation.

    The 210 s cooldown stays. Technical debt, performance, correctness audits, reviews and documentation continue between
    releases. Unrelated authorised work does not pause while simulator decisions or coursework permission are pending. Reviewed
    changes are committed locally; nothing is pushed without explicit authorisation.

## 2026-12-26, approvals after the late-night revisions (minimum viable chest, risk attitude, usability audit, coursework phase 2; three briefings requested)

Recorded in the owner's terms.
1. **Minimum viable chest approved**, subject to the owner's earlier constraints. Former allies keep previously acquired
   knowledge of chest locations and access methods; alliance dissolution never automatically erases knowledge or revokes
   physical access. Moving a chest or intentionally changing its access mechanism may provide alternatives, subject to
   observation, intelligence and implementation rules.
2. **Risk attitude approved as a distinct research dimension** (B-24), with a risk-neutral baseline and controlled comparisons
   of alternative risk preferences.
3. **Simulator usability audit approved.**
4. **Coursework phase 2 authorised** to read the dedicated course-materials folder, excluding personal graded exams and
   assignments unless separately approved. (Lead note: the dedicated folder outside the repository does not exist yet; phase 2
   starts once the owner places the materials there. The in-repository copy stays unread; its read permission is not worked
   around.)
5. **Before the remaining simulator decisions**, the owner asked for three briefings: the exact definitions of B0 to B4
   (implementation requirements, information available to agents, computational costs, recommended comparisons); the complete
   scope of option P (delivered, deferred, research questions made testable); and the W49 grid (parameter combinations,
   objectives, power, overlap with other campaigns, consequences of keeping or dropping it).
6. **W49 provisionally retained** in the roadmap (the additive base case); it is not launched until the owner reviews the
   briefing.
7. Continue the authorised engineering and research preparation; nothing pushed without separate approval.

## 2026-12-26, late night (the owner revises B-09, B-12, B-21, B-22 and B-23; chest economics, access and knowledge; dynamic victory rules; fire and smoke; curriculum branches)

Recorded in the owner's terms. These supersede the "night" entry's B-09, B-12, B-21, B-22 and B-23 where they differ, and
revise the fixed constraint that chests are consumable deployment resources. Unchanged: no generalised crafting, no
independent swimming characteristic, no starting-inventory chests, every balancing value an experimental parameter, fixed-rule
environments kept as controlled baselines, and no historical experiment affected.

**1. Chests as finite, transferable economic resources (revises B-09, B-21, B-22 and the consumable constraint).** Rules:
empty unclaimed chests can be claimed and collected; stocked unclaimed chests must be emptied before collection; stocked owned
chests must be emptied before relocation; empty owned chests can be recovered and redeployed; deployment moves a chest from
carried inventory into the environment and never destroys the chest resource; claiming a stocked chest never bypasses
empty-before-moving; a dead tribute's deployed chests become unclaimed and keep their contents; abandoned chests may become
unclaimed; chests can be looted or damaged, releasing their contents on destruction; alliance membership and access permissions
stay distinct from ownership. No redeployment limit initially: investigate whether carrying weight, action costs, deployment
time, vulnerability and possibly durability constrain it enough. Resource-conservation and ownership-invariant tests are kept so
that no chest can be duplicated, owned by two tributes at once, or exploited through inconsistent state transitions.

**2. Alliance dissolution and resource competition.** After an alliance ends agents may revoke access, withdraw resources,
recover and relocate empty owned chests, protect or abandon storage, loot abandoned or unclaimed chests, attempt to access or
destroy another agent's storage, and decide whether pursuit is worthwhile given their condition. Private ownership,
alliance-granted access, explicitly granted permissions and public access are distinguished; what happens to each on
dissolution, ownership change and the owner's death is to be resolved and documented.

**3. Access, knowledge and memory (further revision).** Distinguished: ownership; formal access permissions; knowledge of a
chest's location; knowledge of its opening or locking mechanism; memory persistence and accuracy; physical ability to reach its
contents. Dissolution does not erase what former allies learned; their knowledge decays only through the memory and forgetting
mechanisms. Initially the owner protects resources by emptying, recovering and relocating a chest: relocation invalidates a
former ally's knowledge of the current location, never its memory of the last known location or of how the chest opens; a
former ally that rediscovers the chest can open it if the mechanism is unchanged. An explicit revocation mechanism, changing the
lock, is preserved as an alternative. Four experimentally distinguishable configurations: (1) relocation-based protection
without revocation; (2) changeable locks available to all tributes; (3) intelligence-dependent locking or access-control
capability; (4) intelligence-dependent cost, effectiveness or complexity of changing a lock. Restricting a useful action to
intelligent tributes does not demonstrate superior learned intelligence: endowed capability and learned decision-making are
kept apart. Relevant: intelligence, memory, opponent-health beliefs, trust, planning, awareness of former allies. Whether
tributes learn to secure resources before an alliance ends, not only after, is to be investigated.

**4. Victory conditions as a Gamemaker institution (revises B-12 and B-23).** The standard game begins with single-survivor
victory; the Gamemaker may enable joint victory when it serves its objectives and revoke it if justified, subject to budget,
audience approval, entertainment objectives, perceived fairness, institutional credibility and other independently reviewed
constraints. Whether introducing and reversing a rule carry different costs (audience dissatisfaction, lost credibility) is to
be considered. The current victory condition and eligibility are observable to tributes; future changes are not known in
advance. Six configurations preserved: (1) fixed single-survivor; (2) fixed joint victory; (3) predetermined mid-game rule
changes; (4) rule-based adaptive Gamemaker interventions; (5) learned Gamemaker interventions; (6) Gamemakers and tribute
populations learning simultaneously. Questions: effects on alliance formation, stability and dissolution; adaptation to
changing incentives; anticipation of reversals; credibility and cooperation; audience approval as a constraint; whether agents
learn to influence institutional decisions; whether adaptive rules produce more diverse or complex behaviour than fixed rules.
Voluntary dissolution, emergent betrayal, forced dissolution and behaviour induced by changed victory eligibility are
distinguished. Audience approval and entertainment stay labelled simulated proxies unless validated against human preferences.
Part of the institutional economics, mechanism design, dynamic game theory and multi-agent learning campaigns.

**5. Fire, smoke and environmental tactics.** Fire and smoke become mechanics, not visual effects: temperature management,
warming and survival, cooking, visibility and concealment, environmental information, hunting and evasion, signalling,
distraction and decoys, condition-dependent strategy. Behaviours are never hard-coded as definitions of intelligence or
strength: the mechanics and learning opportunities are provided and emergence is investigated; what is taught through lessons
is distinguished from what agents discover.

**6. Curriculum branches.** Register lessons, grouped into coherent branches rather than one campaign each: claiming and using
chests; inventory and stored-resource management; establishing and protecting caches; recovering and relocating chests; sharing
with allies; protecting resources after dissolution; looting or breaking former allies' or opponents' chests; recognising
abandoned resources; evaluating acquisition risk; warmth and exposure; fire for warmth and cooking; responding to smoke and
other signals; concealment, distraction and decoys; adapting hunting, evasion and environmental strategy to attributes and
relative strength; remembering resource locations; protecting previously shared resources; finding relocated storage; changing
locks where enabled; anticipating dissolution; choosing among defence, concealment, relocation and abandonment. Investigate
retention across later lessons and whether explicit teaching beats emergence through ordinary training.

**7. Research objectives.** Integrate with resource economics and scarcity, property rights and territoriality, cooperation and
sharing, alliance stability and dissolution, strategic commitment, asymmetric information, signalling and deception,
comparative advantage and specialisation, environmental adaptation, emergent behavioural diversity and learning under changing
incentives, with hypotheses, measures, candidate designs and curriculum prerequisites where relevant. Controlled comparisons
across ownership institutions, access rules, relocation costs, environmental conditions and alliance structures. Both
fixed-policy and retrained-policy evaluations are preserved, to separate immediate behavioural adaptation from changes in what
agents learn. These are extensions of the scientific program, prioritised by dependencies, feasibility and scientific value.
Update the simulator specification, decision package, curriculum roadmap, registries and June 14 roadmap; continue authorised
work with independent design, engineering, statistical and performance reviews.

## 2026-12-26, night (the owner's decisions on the decision package: research questions, simulator v2, PyTorch, coursework, twelve research tracks)

Recorded in the owner's terms. Full rationale is in designs/OWNER_DECISION_PACKAGE_2026-12.md and
designs/SIMULATOR_V2_DECISIONS.md; the owner reviewed those, the simulator spec, the roadmap and the 6D and 6F stage 2
analyses.

**1. Research questions.** No question is retired. RQ-035 and RQ-043 stay active. RQ-021 and RQ-046 are narrowed
with their original historical objectives and conclusions preserved. RQ-018, RQ-019, RQ-028 and RQ-054 are closed
within their explicitly demonstrated scopes (lead note: the package's later revision found RQ-019's equality checks
unregistered and single-machine and RQ-054's distortion estimate without intervals; under the owner's rule for
narrowed questions, the undemonstrated parts, a cross-worker-count confirmation and a seed-level variance-components
analysis, are registered separately rather than lost). All questions stay in the completion denominator;
independent replication stays a distinct evidence milestone. Deferrals are sequencing decisions, never automatic
post-June 14 exclusions: each has a named prerequisite, review date or decision point, proposed investigation,
estimated cost and route back into the roadmap. Adjustments:
- RQ-030: a fixed-network size effect is not a prerequisite; growth may help sample or compute efficiency or retention
  without improving final competence; compare small fixed, large fixed and growing networks.
- RQ-031: integrated with the architecture and curriculum campaigns and v2 observation-block and action-space changes.
- RQ-041: kept in the hybrid-learning and neuroevolution program after the genetic correctness audit.
- RQ-043: the inexpensive reanalysis now; a larger study is not excluded if v2, new architectures or larger action
  spaces justify it.
- RQ-044: coordinated with inventory and chests; the broader curriculum question stays.
- RQ-046: extended to future promotion mechanisms (stagnation-dependent patience, prolonged floor exposure,
  reheating, oscillatory schedules, remediation); genuine mastery distinguished from forced progression.
- RQ-049: part of the heterogeneous-opponent and opponent-pool campaigns.
- RQ-056: review date 2027-03-01 and a recurrence-triggered stall investigation approved; golden-coverage extension
  is an engineering prerequisite completed before merging any change that relies on it; performance and reliability
  work continues every release.
- RQ-060: priority raised; personalities and sponsorship institutions separated into distinguishable questions, with
  their interaction kept as a further objective.
- RQ-063: sequenced after 7A, with behaviour, resource and experience-correlation instrumentation built beforehand
  where feasible; an inconclusive 7A does not rule the mechanisms out.
- RQ-064: elevated to a major objective; a reduced opponent-pool study fitted before June 14; adaptive opponents,
  historical checkpoint populations and self-play are central, not incidental.
- RQ-067: part of the flagship's robustness and multi-agent evaluation; exploitability testing distinct from
  held-out opponent evaluation.
- RQ-071 and RQ-075: reconciled with the completed 6D results (the package carried outdated statements); all
  registered verdicts and conflicting robustness evidence preserved; adaptive target-KL stays a prospective question.
- RQ-088: a culminating optimisation investigation after the individual mechanisms, connected to learning-rate
  floors, reheating, adaptive patience, evaluation cadence, batch size, optimiser state and update frequency.
The remaining deferral sequencing is approved with explicit review triggers.

**2. Simulator v2.** B-01: M0, M1, M2, M8 and M12 are the minimum required scope; other milestones are not
automatically postponed: advanced beliefs, inventory, storage, environmental specialisation, game maker institutions
and alliances stay in the prioritised roadmap, inventory and chests first among them. B-02: strength, intelligence and
body size first; endurance with the relevant environmental mechanics, a general characteristic, never a swimming
attribute. B-03: perception and memory first; reasoning, learned beliefs and planning later; no optimiser-speed
multiplier for intelligence. B-04: strength-body size correlation 0.4 as a provisional configuration with the
mandatory independent-attributes control, not an empirical value; correlation and endowment studies kept. B-05: B0 to
B4 in the first belief milestone, the B4 inconsistency corrected; beliefs about never-encountered opponents
(full-health and time-dependent assumptions) distinct from previously observed ones (recovery toward full health,
persistence at last observed, deterioration); perception accuracy, memory capacity, belief updating and risk attitude
experimentally distinguishable; pessimism is not intelligence and optimism is not low intelligence; B5 to B9 kept in
the roadmap. B-06: movement-success penalty for heavy loads in water first; health consequences as reviewed
extensions. B-07: death drops behind an independent flag, with their incentive effects investigated. B-08: six
natural and three central-supply chests as calibration values; total resource supply controlled when studying storage.
B-09: the empty-before-moving rule extends to owned chests. B-10: automatic sharing, explicit communication and
no-sharing controls; imposed versus learned cooperation distinct. B-11: no public reputation in the first alliance
implementation; reputation, private trust and information institutions registered as future research. B-12:
single survivor is the baseline; a team-victory configuration kept. B-13: entertainment, fairness, uncertainty and
cost proxies are operational measurements, not validated human preferences, reported as components without an
arbitrary aggregate. B-14: human studies deferred; any future one follows institutional ethics requirements. B-15:
the 2 percent all-flags-off threshold as the initial target with reliable repeated benchmarks; compiled or
accelerated backends where justified, with exactness or established comparability before adoption. B-16: the
versioning scheme, including configuration, code, observation and action schemas, dependency versions and
provenance. B-17: flagship advantages provisional, each with a matched baseline; policy learning is never credited
for endowment, sponsorship, a found chest or placement; the unassisted flagship stays central, with ablations,
independent training replications, held-out evaluations and generalisation tests. B-18: retraining charged to the
owning campaign, flagship costs to its packages; the June 14 capacity model, no lifetime cap. B-19: no sleep. B-20:
empty carried chests and empty sponsor containers first; stocked sponsor deliveries as a separate treatment. B-21: no
recovery or redeployment of deployed chest items by default, distinct from collecting naturally placed or central
chests after emptying, which stays possible; tests for ownership, provenance, conservation and consumption on
deployment. B-22: stocked unclaimed chests in and around the central supply, emptied before collection. B-23:
automatic dissolution as the baseline; persistent alliances under single-survivor rules and collective victory kept
as configurations; forced dissolution or unavoidable endgame competition is never classified as spontaneous betrayal.
Constraints unchanged: no generalised crafting, no independent swimming characteristic, **no starting-inventory
chests**. All balancing values are experimental parameters until reviewed and validated. (The owner's earlier
request for a revised package covering the minimum viable chest, minimal persistent health beliefs, a separate risk
attitude decision and a usability audit stands; it is being applied on top of these decisions.)

**3. PyTorch.** The staged approach is approved in principle; the comprehensive study is not authorised. Engineering
correctness, numerical, gradient, optimiser and reproducibility checks and performance benchmarking come first; then
the primary comparability study is proposed with margins, power, independent seeds, outcomes, decision rules and
costs. Secondary margins may differ only with scientific justification, never to obtain a favourable verdict or
reduce compute; inconclusive is never equivalence. NumPy stays the historical reference.

**4. Coursework.** Phase 2 follows once the owner grants access to the dedicated local folder. Every relevant
concept is traceable through the matrix across the six categories (missing, partial, implemented but not
investigated, investigated without rigour, supported but not replicated, investigated under defective or confounded
implementations). Concepts are grouped into factorials, shared controls, shared evaluation panels and ablations; none
disappears without an explicit, justified decision.

**5. Twelve research tracks through June 14:** optimisation mechanisms and adaptive learning; curriculum mastery,
stagnation and retention; comparative learning algorithms; reward shaping and behavioural emergence; architectures,
regularisation and constructive learning; evolutionary and hybrid learning; opponent pools, self-play and empirical
game theory; heterogeneous agents, beliefs and uncertainty; resource economics and institutions; cooperation,
competition and population dynamics; robustness and generalisation; the integrated flagship agent. Implementation,
validation, exploratory, confirmatory, replication and generalisation milestones tracked separately. June 14 is the
target for primary experiments, essential replications and initial analyses, not for forcing positive findings.

**6. Execution.** Continue as a multi-release team with independent engineering, statistical, design, correctness,
QA, security, documentation, technical-debt and performance workstreams; the 210 s cooldown with separate accounting of
active compute, evaluation, cooldown, thermal holds, interruptions and total occupancy; proceed with 6G and all
authorised work; begin simulator infrastructure independent of unresolved parameter choices. Commit reviewed work
locally; nothing pushed without separate authorisation.

## 2026-12-26, evening (the owner's follow-ups: course materials, research-question table, simulator analysis, staged PyTorch validation, U2g-stale trigger)

Recorded in the owner's terms.

1. **Capacity model accepted.** The reserve is applied once; deadline-driven capacity continues.
2. **Course materials** go in a dedicated local folder outside the repository, with read access
   to that folder only; never committed, extracted or published, no personal grading information. The audit's
   second phase examines the original materials independently, with source filenames and page references, and
   gives every concept what the course teaches, implementation correctness and completeness, evidence level,
   historical defects or confounds, contribution, RQ/hypothesis/campaign links, needed work, dependencies, cost and
   priority. Implemented but untested concepts get research plans; weakly tested ones get replication plans; related
   concepts are grouped into campaigns, factorials and ablations with full traceability; genuinely inappropriate
   concepts are explained, not implemented. Results are reconciled with the charter, matrix, registries, roadmap,
   simulator spec and flagship deliverable (flagship stays P0).
3. **Research questions.** No retirements. Before approving dispositions the owner wants all 26 in one table
   (question, objective, evidence, disposition, justification, uncertainty, proposed work, reopening trigger, costs),
   closures checked against current statistical standards, deferrals classified (engineering prerequisite, another
   experiment, stronger statistics, capacity, simulator v2), deferred questions never counted as answered, narrowed
   questions keeping their original scope with excluded objectives registered separately. Aim: investigate as many
   as rigorously as possible before June 14.
4. **Simulator v2.** All 23 decisions together, each with effects on learning, diversity, strategic interaction,
   resource competition, individual versus population performance, partial observability, generalisation,
   evolutionary and multi-agent research, historical comparability and computational performance. Constraints
   unchanged. Decision-independent infrastructure proceeds if it does not alter existing behaviour or pre-empt
   options.
5. **PyTorch.** Staged validation preferred; the 263 h study is not approved. Engineering correctness (cheap
   numerical tests), performance benchmarking (no assumed speedup) and scientific comparability (prospective
   practical margins, justified sample sizes, reviewed analysis; secondary configurations on the primary's
   registered outcome; wider margins only on scientific grounds; non-significance never equivalence; differences
   investigated and the backend treated as a factor) are kept separate. Costs, power, margins, decision rules and
   roadmap implications of full and staged designs come to the owner before any scientific comparison launches.
6. **Roadmap milestones** are kept separately for implementation, engineering correctness, exploratory work,
   confirmatory testing, independent replication, mechanism, generalisation and flagship integration.
7. **U2g-stale** stays conditional. An objective trigger (contrast, effect-size threshold, uncertainty requirement,
   decision rule) is recorded before stage 1 begins. Instrumentation is examined for explanatory diagnostics
   (importance ratios, clip fraction, KL, effective sample size, gradient magnitude and alignment, explained
   variance, entropy), separating available from to-be-implemented ones; mechanism analyses stay exploratory unless
   prospectively registered. If it runs, its write-up states that it cannot fully separate policy freshness from
   PPO's treatment of older-policy experience, and an inconclusive result at eight seeds is not evidence that
   freshness is irrelevant.
8. **Handoff.** AGENT_HANDOFF.md kept current at milestones, distinguishing completed, reviewed, committed, approved
   and blocked work.

## 2026-12-26, later (the owner's approvals: 6G, PyTorch backend, rebase, section 22.4 completed, flagship P0)

The owner reviewed the milestone, the June 14 roadmap and the open decisions. Recorded in the owner's terms.

1. **Experiment 6G approved.** Add `RLConfig.updates_per_iteration` and `--lesson-window`, defaults preserving
   existing behaviour. Launch under standing authority once implementation checks, independent reviews,
   reproducibility gates, statistical review and the freeze have passed; no further approval needed. As far as the
   design permits, distinguish optimiser-update frequency, policy freshness, optimisation intensity, optimiser steps
   and epochs, rollout batch size, evaluation cadence, curriculum patience, promotion-window effects and
   learning-rate exposure. U2g changes both update frequency and when experience is collected under the updated
   policy: do not describe it as isolating update frequency unless justified. Collect optimisation and curriculum
   diagnostics; keep registered confirmatory outcomes distinct from exploratory mechanism analyses.
2. **Coursework assessment.** The owner's consolidated assessment joins the repository
   (`coursework/COURSEWORK_ASSESSMENT.md`, the "prepared for" line generalised) after review. The original course
   materials (lecture notes, homework, final exam, textbooks) are primary references and stay local: never
   committed, published or duplicated, and no personal filesystem path in public documents. A coursework and research
   audit agent cross-references every concept against the implementation and the materials, corrects descriptions,
   maps concepts to RQs, hypotheses, findings, experiments and technical debt, finds concepts missing from the
   matrix, registers questions and tasks, reviews graphing, methodology and statistics recommendations, reconciles
   with the 61-package roadmap, and estimates effort and compute. Implementation and evidence status stay distinct;
   every concept gets an explicit disposition; no concept is excluded merely for not suiting the current PPO; related
   techniques are grouped into coherent campaigns.
3. **PyTorch approved as an optional backend** for advanced architectures and algorithms; the hand-written NumPy
   implementation stays a supported reference backend; no wholesale migration. A staged integration plan covers
   shared interfaces, forward, gradient, optimiser, masking and distribution, PPO loss and value parity, checkpoint
   versioning, random-number management, CPU and MPS, precision and performance benchmarking, and extensibility.
   Within-backend determinism is distinct from cross-backend numerical and statistical equivalence; results from
   different backends are not interchangeable; MPS speed is benchmarked on representative workloads, not assumed.
4. **Rebase of `dev-0.13.0` onto main approved**, with clean trees, a backup reference, recorded commit ids, a check
   of experiment dependencies, independent review of conflict resolutions, comparison with the original, the full
   suite, golden and compatibility checks, and provenance and handoff updates. No remote history rewrite, no force
   push, nothing pushed without separate authorisation.
5. **Section 22.4 completed.** Monitor the thermal state throughout active runs where reliable monitoring exists.
   Nominal: run. Fair: monitor and record without interrupting a valid run. Serious: block new workloads and assess.
   Critical: protect the hardware through a validated checkpoint-and-suspend or graceful termination; do not continue
   intensive training under sustained critical pressure to preserve a run. Prioritise checkpoint-and-resume that
   preserves parameters, optimiser state, scheduler state, curriculum state, promotion history, counters, random
   states, configuration, and relevant rollout and evaluation state; where deterministic resumption is not possible,
   document it and build a recovery protocol. Thermal interruptions are recorded separately from scientific stopping
   criteria, stagnation, failure to reach a criterion, watchdog stalls, algorithmic instability and infrastructure
   failures. Require recovery before launching or resuming intensive work. Never disable, override or bypass macOS
   thermal protections. Maintained by Engineering Excellence with independent testing and review.
6. **Instrumentation and correctness.** Diagnostics stay off by default, enabled for mechanism experiments. Investigate
   the imitation legal-action-mask discrepancy (TD-083) and whether it affects historical imitation and warm-start
   results; add reference tests for Adam arithmetic, moments, bias correction, epsilon, clipping, schedules and
   optimiser-state preservation against trusted references; verify the orthogonal correction and the absence of
   affected runs from actual run configurations. These are scientific validity requirements.
7. **Research-question retirement.** RQ-021 and RQ-046 are not retired; RQ-056 is not permanently deferred without
   justification. Each proposed retirement or deferral goes to the owner separately with the question, motivation,
   evidence, reason, supersession, coverage elsewhere, consequences and a recommendation. No question is retired to
   improve completion percentages. The simulator v2 open questions go to the owner as one decision package with
   options, recommendation, implementation considerations and consequences, preserving the owner's design decisions
   (no crafting, no swimming characteristic, consumable chests from discovery, sponsorship or natural placement,
   stocked central-supply chests emptied before moving, intelligence-dependent perception and persistent health
   beliefs, perception accuracy, belief updating and risk attitude kept distinct). Simulator infrastructure that does
   not depend on those questions continues.
8. **Flagship agent stays P0.** Item 16 is a required deliverable in addition to section 19's fourteen. An integrated
   evaluation of the program: frozen reference baseline, prospective selection rules, evidence-based components,
   ablations, fresh seeds, held-out environments, unseen opponents, robustness, generalisation, competence and
   efficiency comparisons, full provenance; not the highest development win rate; policy quality distinguished from
   attribute, environment or sponsorship advantages; success criteria fixed before the final evaluation.
9. **Roadmap accounting.** Verify the 20 percent reserve is not double counted. Account separately for training,
   evaluation, calibration, cooldowns, thermal holds, reruns and recovery, engineering benchmarks, total machine
   occupancy, engineering effort and review effort. Identify the critical path and concurrent work. Reconcile with
   the coursework materials before the roadmap is final. Capacity reviews monthly or more often. Under constraint,
   bring prioritisation recommendations; never silently remove objectives, reduce rigour or declare questions
   complete. Reserve time for flagship evaluation, replication, analysis, documentation and synthesis.
10. **Continue execution** of everything else; only the simulator v2 decision package and proposed retirements or
    permanent deferrals await the owner. Complete AGENT_HANDOFF.md; reconcile the milestone's "eight commits" with the
    seven listed (the correct count is seven: d691004, 77898c4, 07ac5d8, 77dc8f1, 678f4c7, 6913a56, 78e897d). Nothing
    pushed without separate authorisation.

## 2026-12-26 (the owner's expanded mandate: stage 2 accepted, deadline-driven planning, campaigns A to I, simulator expansion, thermal management)

The owner reviewed the stage 2 results and revised the standing mandate. Recorded in the owner's terms; the work that
answers each item is tracked in RESEARCH_STATUS.md and the June 14 roadmap.

1. **6F stage 2 accepted.** Results package and F-084a, F-084b approved. S64 retained as the preferred working
   configuration. Matching decay per training game did not resolve S128's disadvantage, but the decay clock is not
   shown to have no effect. Preserve every registered verdict, the primary/secondary distinction, statistical vs
   practical significance, unadjusted vs adjusted intervals, the conflicting bootstrap evidence, the equivalence
   scope, and the full record. A fresh-seed S128g vs S128 confirmation is deferred and registered as a possible
   replication. Next mechanisms, each isolated, never one combined treatment: optimizer-update frequency; minibatch
   size and optimizer epochs; evaluation and confirmation cadence; curriculum patience in iterations vs samples;
   gradient variance and update geometry; their interactions. The approved instrumentation proceeds with its
   behaviour-neutral validation.
2. **Fixed budget replaced by deadline-driven planning.** The 118.95 h remaining is kept as historical accounting and
   is no longer a cap. Measurements continue (elapsed, active, CPU and accelerator hours, training, evaluation,
   sleep, memory, disk, benchmark cost, efficiency, expected vs actual). Standing authorisation to run independently
   reviewed, in-scope experiments on this machine without per-experiment compute approval, after: scientific value,
   design and independent review, expected and conservative runtimes, resource and failure limits, fit to the June 14
   schedule, frozen configurations and statistics, machine availability. Experiment-level limits stay. No paid
   resources, no interference with unrelated applications, no overriding OS protections, no unsafe power or thermal
   changes without approval. Coordinate concurrency. Escalate if the roadmap is unlikely to meet the deadline.
3. **Completion matrix** of concepts and questions, implementation status (missing, partial, implemented, validated,
   integrated) separate from evidence status (untested, exploratory, preliminary, confirmed within scope,
   independently replicated, inconclusive, unsupported, requires replication), with the fields the owner listed.
   Every coursework concept gets an explicit disposition; every missing technique an implementation plan.
4. **Campaigns A to I** (optimizers and update geometry; explicit and stochastic regularization; initialization,
   activation, normalization and scaling; learning algorithms and objectives; curriculum-aware optimization;
   spatial, relational and temporal architectures; representation learning and interpretability; adaptation and
   efficiency; generative and latent-variable modelling), grouped by shared infrastructure without dropping any
   technique. The 1e-4 floor stays the leading candidate. Stagnation or floor exposure may trigger recovery
   (oscillation, reheating, remediation) before forced promotion, under a common resource horizon.
5. **Validation across campaigns:** audit prior evidence first; revisit weak, confounded, mis-unit, imprecise or
   narrow results; screening, factorial, ablation, sensitivity and confirmation designs; negative, inconclusive and
   equivalence results are valuable; an underpowered study does not resolve its question.
6. **Mechanism diagnostics** (gradients, Jacobians, curvature, spectra, activations, update ratios, entropy, KL,
   explained variance, clip fractions, visitation, diversity, landscape slices, representation similarity), used to
   test mechanisms, with interventions where feasible.
7. **Simulator expansion approved** as versioned, configurable extensions; the current environment frozen as a
   benchmark; fixed-policy and retrained-policy evaluations for substantial mechanics.
8. **Attributes:** strength, intelligence, body size first; others where they pose questions. **No swimming
   attribute.** Heterogeneous, correlated endowments; inherent vs acquired; no universally superior attribute;
   balancing values are reviewed experimental parameters.
9. **Intelligence-dependent perception and beliefs:** candidate belief models (priors, persistence,
   recovery-aware, filtering, learned), persistent entity records, no hidden-state leakage.
10. **Storage and chests:** inventory, carrying capacity, ownership, theft, sharing approved. **No crafting system.**
    Chests are limited consumable deployment resources (found, sponsored, or placed at the central supply);
    naturally placed chests start unclaimed and must be emptied before being moved; a full lifecycle rule set is to
    be proposed.
11. **Biomes and climate** from multiple spatial fields; no crafting needed for fires; specialization must be learned.
12. **Experiment 7 and populations; alliances** (sharing, assistance, loyalty, reputation, betrayal); enforced vs
    learned cooperation kept apart.
13. **Sponsors and Gamemakers:** rule-based institutional baselines before a learned designer; entertainment,
    fairness, uncertainty and cost as separate configurable quantities; no fabricated human-preference data.
14. **Architecture-environment interactions** studied for mechanism, not only averages.
15. **Generalization and replication** throughout the programme; the 40 h reserve becomes a dynamic part of the plan.
16. **Flagship agent** with benchmark tiers that separate learned quality from mechanical advantages; original assets;
    success is not a 100 percent win rate.
17. **The organisation** continues, with independent review lanes and Engineering Excellence between releases.
18. **June 14, 2027 roadmap** with estimates, dependencies, critical path and an honest feasibility assessment; no
    silent scope removal; a finite catalogue of questions to resolve, with new extensions marked post-June 14.
19. **June 14 completion criteria:** the fourteen deliverables the owner listed.
    (Full text of section 19 added 2026-12-26 from the owner's message.) By June 14, the owner wants the following available for personal review:
    1. A complete research question registry with the disposition of every planned question.
    2. A concept-by-concept implementation and scientific evidence matrix.
    3. Independently reviewed implementations of the planned capabilities.
    4. Reproducible experimental results and documented analysis procedures.
    5. Confirmation or replication of the most consequential findings.
    6. Transparent documentation of negative and inconclusive findings.
    7. Mechanistic analyses where the evidence supports them.
    8. A stable, versioned simulator and research infrastructure.
    9. Longitudinal computational performance measurements.
    10. Organized data, checkpoints, and experimental provenance.
    11. Reproducible visualizations and tables.
    12. A consolidated scientific synthesis of the research program.
    13. An explicit record of remaining limitations, unresolved questions, and genuinely deferred investigations.
    14. A prioritized list of candidate manuscripts and their supporting evidence.
20. **After June 14:** the owner's review, writing and targeted follow-up; literature continues before then without
    displacing the research.
21. **Immediate execution** in the owner's order, then continued execution without routine approvals. Escalate
    material scientific deviations, irreversible changes, publication, remote pushes, paid resources, operational
    concerns, and threats to the deadline.
22. **Thermal management** becomes a permanent orchestration responsibility: a mandatory 210 s cooldown between
    individual runs (one configuration, one seed); during it workers idle and no heavy work starts. Thermal state
    from a supported interface (ProcessInfo.thermalState preferred), optional temperature diagnostics, no reliance on
    undocumented sensors. After the cooldown: nominal proceed; fair extend and recheck about every 30 s; serious
    hold new runs; critical hold and checkpoint-based intervention where supported; fall back to the fixed cooldown
    if monitoring is unavailable; pause and notify the owner on persistent serious or critical states. Thermal
    interruptions recorded separately from scientific stopping criteria. (The owner's text for this item was cut off
    mid-sentence in section 22.4; the remainder is to be confirmed with the owner.)

## 2026-12-25 (the owner's approvals: 6F stage 2 launch, budget, reporting standard, instrumentation, programme)

The owner approved all five outstanding decisions, with requirements. Recorded in the owner's terms.

1. **6F stage 2 approved for execution.** S128g (128 games per update, lesson schedule, decay 0.010) at the eight
   registered seeds; S128g against S128 primary, against S64 secondary; the four contemporaneous S128 reference runs
   kept for timing calibration and drift, their selection and order registered before launch, never counted as
   independent replications. Objective: whether a larger decay at a fixed batch size mitigates the sample-efficiency
   penalty of larger batches under the schedule. State that it matches decay per training game, not per
   interaction, and does not isolate evaluation cadence, patience or update frequency. Inconclusive is not
   equivalence. Register prospective criteria for a fresh-seed confirmation.
2. **Statistical family before freezing:** primary and secondary contrasts and outcomes, the number of confirmatory
   hypotheses, which tests share a correction family, whether secondary comparisons are confirmatory, thresholds,
   interval method, seed-blocked procedures, benefit, harm, equivalence and inconclusive criteria; an independent
   statistical reviewer approves the final design and analysis implementation. Stage 1 results and verdicts stay
   frozen.
3. **Budget.** 135.92 elapsed machine-hours is the official remaining budget. Record elapsed, active, sleep and
   interruptions, training, evaluation and confirmation, calibration and benchmark, recovery and rerun time
   separately; elapsed for authorisation, active for efficiency comparisons. Stage 2 ceiling 33 h (about 17
   expected plus up to 16 contingency): a ceiling, not a target; pause and escalate before exceeding it. 40 h
   reserved for confirmation and high-value replication; the remaining 62.92 h (if stage 2 uses its full ceiling)
   for prioritised exploratory research; unused contingency returns to the unallocated budget. Neither reserve
   authorises a campaign.
4. **Interpretation of experiment 6.** S64 stays the working configuration; curriculum-aware scheduling is the
   strongest evidence-supported direction; the 32 of 32 against 10 of 32 totals are descriptive, not pooled;
   efficiency evidence is stronger than competence evidence; keep apart the average batch effect, the conditional
   effects, the interaction, detected harm and harm beyond threshold; larger batches are not universally harmful.
5. **Reporting standard approved:** incorporate it into the charter, design templates, analysis procedures and the
   grading framework, prospectively; the historical record is kept.
6. **Instrumentation approved in principle, after stage 2,** through the reviewed engineering process; optional
   diagnostics off by default; behavioural equivalence, checkpoint compatibility and overhead measured; only
   measurements that serve registered questions.
7. **Curriculum-aware optimisation track:** floor 1e-4 the primary candidate, 3e-5 and 1e-5 deferred; schedule and
   reset ablations against global decay; Adam optimiser-state resets registered as a separate intervention;
   lesson-specific optimisation only after showing a shared-schedule shortfall.
8. **Adaptive patience and stagnation:** hunt 1 passive prioritised, an exploration bottleneck treated as a
   hypothesis among alternatives (reward, observations, curriculum difficulty, rate exposure, value estimation,
   optimisation); redesign and retrospectively validate the stagnation metric before using it as a trigger; define
   progress, stagnation, mastery, recovery, forgetting and floor exposure; separate rate recovery from adaptive
   patience before combining; absolute resource cap.
9. **Evaluation cadence and patience** as a dedicated follow-up experiment, not added to stage 2.
10. **Experiment 7 and multi-agent research** a next major priority; the champion payoff matrix as a central
    artefact; review 7D; an independent fresh-panel evaluation of the six-copy champion with 63 of 150, accounting
    for the winner's curse, prepared for authorisation from the replication reserve.
11. **Replication portfolio,** prioritised (teacher-anchored PPO fine-tuning, reward horizon by batch by GAE lambda,
    cold REINFORCE batch size, reward shaping, GA and NEAT after an implementation audit, stronger imitation
    baselines, curriculum-aware confirmation, tournament confirmation); the 40 h reserve allocated by a reviewed plan.
12. **Generalisation and behaviour:** held-out environments and opponents; individual against population
    competence; behavioural descriptors.
13. **Roadmap:** preserve and advance every original domain, with a dependency graph; not a PPO-tuning project.
14. **Manuscript:** a provisional manuscript on curriculum-aware optimisation (working title given by the owner),
    plus outlines on mastery validation and individual against population competence; no novelty claim before an
    adequate literature review; no submission without authorisation.
15. **Engineering Excellence** continues; review numba against the real workload; nothing behaviour-changing in an
    active confirmatory experiment; no contention during stage 2.
16. **Parallel workstreams** continue through the agent organisation.
17. **Launch authorisation:** after the final pre-launch review (integration, the family and rules, seeds and
    calibration selection, the 0.010 implementation, the allocation, freeze with hashes and provenance, tests and
    reviews, a local commit), launch stage 2 within 33 h without further approval if nothing blocks. **Not
    authorised:** later substantial experiments, exceeding the allocation, financial cost, pushing.
18. **Next milestone report** with the items the owner listed.

**Stage 2 freeze (2026-12-26).** `designs/EXP6F_STAGE2_FROZEN_PLAN.md` sha256
f919e432af6c0044527b74eb7391c8c61a1865850977f026ca8890fe9420863c; the manifest, analysis script, sleep tool and
test hashes are listed in the plan. Code unchanged from a06797a (0.12.3). Full suite 305 passed, 1 skipped; ruff
clean. The statistical family above was approved by the independent statistical reviewer before the freeze and is
not to be redefined after results are seen.

## 2026-12-25 (the owner's review of 6F stage 1; the curriculum-aware optimisation mandate)

The owner reviewed the stage 1 results (32 of 32 runs, analyses/EXP6F_LOG.md) and supports moving toward stage 2,
subject to these requirements. Recorded in the owner's terms; the work that answers each is listed after.

1. **6F conclusions.** Keep every registered confirmatory verdict. The owner's reading: batch 128 against 64 carries
   a statistically established sample-efficiency penalty (O3, about 32.7% more interactions on the restricted
   geometric mean) under the tested conditions; the +2.625 solo-win estimate is inconclusive after Holm; neither an
   update-efficiency gain (O2) nor a time increase (O4) is established; the batch-by-schedule interaction warrants
   investigation. Inconclusive is not zero. S64 stays the preferred configuration for later optimisation research;
   no claim that 64 games is optimal or that larger batches are ineffective.
2. **6D against 6F.** Document where they agree and differ. All 32 schedule runs across both met the criterion
   against 10 of 32 without the schedule: descriptive, not pooled without an independently reviewed justification.
   The schedule is described primarily as an efficiency improvement with a possibly configuration-dependent
   competence effect. Investigate why 6D's competence gain was not reproduced at that size in 6F (batch size,
   target-KL, seeds, curriculum progression, checkpoint selection and stopping, learning-rate exposure, experience
   before the criterion).
3. **Stage 2 design review.** The owner supports the sample-matched learning-rate condition. Verify the decay value
   from the implementation (equation; decay per update, per game and per interaction; trajectories; tests) before
   freezing. The design already carries d = 0.010 (designs/LR_DECAY_PER_GAME.md); this is to be re-verified.
4. **Batch size against curriculum timing.** State which mechanisms stage 2 isolates and which stay confounded
   (interactions between evaluations, chances to show mastery, exposure before forced promotion, decay per
   interaction, update frequency). Propose a later experiment on sample-matched evaluation cadence and patience,
   independent of decay. One factor at a time.
5. **Reporting standard.** Every substantive confirmatory comparison reports estimate in units, relative effect,
   interval (labelled adjusted or not), raw and adjusted p, reference and practical threshold, number of runs,
   experimental unit, method, power or precision limits, evidence class, implications. Holm stays for registered
   families; Benjamini-Hochberg for large exploratory families is to be investigated and fixed in advance, never
   chosen after results. Distinguish non-zero, beyond-threshold, equivalence, inconclusive and unsupported. The O3
   result establishes harm, not harm beyond the 25% threshold. Update the methodology documentation and templates.
6. **Verification before the stage 1 report.** Clarify the two early stops labelled stall; check whether the sleep
   correction reaches the descriptive timing metrics or those use sleep-free timers; keep the frozen analysis and
   correct only through wrappers or errata; describe time and interaction ratios as restricted geometric-mean
   comparisons; obtain independent scientific review. No silent change to registered verdicts or history.
7. **Curriculum-aware optimisation programme** (with the owner's two earlier mandate texts, given again on this
   date because they had not been recorded): learning-rate floors (none, 1e-5, 3e-5, 1e-4; check how often they
   would bind), promotion resets against global decay, initial rates and lesson-specific decay (half-lives), forced
   promotions and adaptive patience within an absolute cap, stagnation detection, recovery schedules (damped
   cyclical rates, cosine with warm restarts, event-triggered restarts, partial resets), curriculum remediation,
   H-083 promotion measurement, and in the long run joint adaptation of rate, batch, target-KL and patience after
   each mechanism is isolated. RQ-079, RQ-080 and RQ-081 are expanded accordingly.
8. **Instrumentation.** Record effective rate, floor activation, recovery interventions, time since promotion and
   since improvement, transitions, KL, entropy, gradient norms, clip fraction, epochs completed, evaluation and
   confirmation opportunities, promotions, retention, sample and compute spend; reproducible, configurable, cheap.
9. **Budget.** About 139.35 machine-hours of the 296 h remain; verify against the ledger. Prepare a corrected stage
   2 design, power and precision, expected and conservative cost, a decision on contemporaneous reference runs, a
   prioritised roadmap, which questions existing data can answer, and an allocation between follow-ups and
   replication. **Not authorised:** launching stage 2 or any substantial campaign before its design and allocation
   are approved.
10. **Programme.** The standing mandates continue; independent agents for methodology, design, historical
    analysis, experiment 7, curriculum-aware optimisation, technical debt, performance, reliability, review,
    literature and documentation; registries, roadmap and ledger updated.

## 2026-12-22 (the owner's ruling: experiment 6F, deviation 1, system sleep and outcome O4)

Approved post-launch protocol deviation. During the first cell, f_s64_s45, macOS put the machine to sleep 15
times (analyses/EXP6F_LOG.md, deviation 1). Training is unaffected; the runner's wall clock counted the time
asleep. The owner's ruling, recorded as given:

1. O4 uses sleep-adjusted training time. The recorded wall-clock value is kept and reported as a sensitivity
   analysis.
2. Before correcting, verify that the logged sleep overlaps the training window, and reconcile the corrected
   time with the orchestrator's monotonic clock. Done for f_s64_s45 (EXP6F_LOG.md, 2026-12-22): all 15 sleeps
   lie inside the training window; suspended time 2,230.5 s by the clocks against 2,264 s in the power log, the
   33.5 s gap explained by the power log stamping sleep entry about 2 s before suspension; corrected O4 4,239.2 s
   (1.178 h) against 6,469.7 s recorded.
3. One rule with the same boundaries for all 32 runs, whatever the condition: suspended = the cell's wall-clock
   span minus its monotonic span, both from the ledger; when that exceeds 60 s and the power log places every
   sleep inside the training window, O4 is reduced by it; otherwise O4 is unchanged. The training window is the
   span the runner times, from the first iteration to the stop, less the first-budget save. For a run that met
   the criterion O4 is `seconds_to_criterion`; for a censored run (cap or stall) it is `train_seconds` to the
   stop; both are timed over that same window, so the rule covers censored runs unchanged. The suspended time is
   computed and flagged by analyses/scripts/exp6f/sleep_adjust.py; the power-log check of a flagged cell is done
   by hand and recorded in EXP6F_LOG.md. A detected sleep between 2 s (the rounding of the ledger's whole-second
   stamps) and 60 s is listed as sub-threshold and documented in the run log, without a correction. Any later
   sleep incident is handled by the same rule once independently verified.
4. Original data, the four frozen files and their hashes are preserved. analysis.py is not edited. The
   correction is applied by analyses/scripts/exp6f/analysis_o4_sleep.py, which imports the frozen script, wraps
   its row builder `read_run`, replaces the O4 field of the verified cells and refuses any other change, then
   runs the frozen `main()`. Every other outcome and field (O1 to O3, the per-step time rates, the curves) stays
   identical to the frozen analysis. The frozen script is also run unchanged on the recorded times as the
   sensitivity analysis. The cell is not rerun, since its corrected time is established to within 34 s.
5. Budget accounting reports active compute time (the orchestrator's monotonic clock) and elapsed wall-clock
   time including interruptions, separately (COMPUTE_BUDGET.md 6.7).
6. Stage 1 continues as planned.

Second ruling, same day, recorded as given: approved; the clock-based correction is justified and no rerun is
necessary. The wrapper modifies only O4 inputs, all other outcomes identical to the frozen analysis (point 4).
The results report states whether the corrected and uncorrected analyses give different statistical
classifications or practical recommendations. Any detected sleep under the 60 s threshold is documented (point
3). The timing definitions cover censored runs (point 3). The thermal emergency is documented as a potential
performance confound (EXP6F_LOG.md). tau_4 is checked against the frozen definition: `horizons` sets tau_4 to
the smallest O4 among censored runs, reading the O4 column the wrapper has already corrected, so the corrected
tau_4 follows the frozen definition with corrected inputs; f_s64_s45 met the criterion, so it is not censored and its
O4 does not enter tau_4; it enters the analysis as min(corrected O4, tau_4). tau_4 itself changes only if a
censored run is corrected. What the correction changes in the frozen mechanics, on the data so far: tau_4 is
currently f_c64_s45's 6,193.8 s (1.7205 h). The recorded O4 of f_s64_s45 (1.797 h) lies above it, so the
uncorrected analysis caps it at tau_4 with its event flag False, counting the run as censored on O4; the corrected
1.178 h lies below it, so the corrected analysis counts it as an event at its own value. The correction therefore
changes the run's event status and capped value, not only its raw O4, and the results report names this. If a
later censored cell has a smaller O4, tau_4 moves and this is re-stated. The deviation record, the two
scripts and the budget updates may be committed after the independent cross-check passes, with the security
review, at the next block boundary.

Lead's notes: the wall-clock training curves (`cumulative_seconds`) of f_s64_s45 still include the sleep and are
marked so in any figure. Correction to the run log: `caffeinate` started at 15:13:22, not 15:05.

## 2026-12-21 (the freeze: experiment 6F, stage 1)

- **Lead.** Frozen before any stage-1 cell, in the owner's order: the S128g decay resolved (d = 0.010, not in stage 1);
  the seeds S4 = 39 to 46 registered; 0.12.3 committed (ff5d273, tag v0.12.3 local); the calibration rerun done; the
  design, manifest and analysis script finalised; two independent reviews of the package ("freeze after fixes", then
  five small fixes, all applied) and a fact cross-check (eleven fixes, all applied); the budget verified. sha256:
  - `designs/EXP6F_DESIGN.md` 843afe912e9f9720400e6bd73aa15ed2b8a7953820742fa459455cddfeb6f12a
  - `experiments/manifests/exp6f_stage1.yaml` 51ed0dd10bf2483260b909131ea74654c0928871917e2390d1f5a13b38517ddf
  - `analyses/scripts/exp6f/analysis.py` cb516d2ede2ad75221bec5adb37b5e51d72fcbf1bd64116d6f2517b8891c78d5
  - `analyses/EXP6F_CALIBRATION.md` b827684b3a7ac48a5a50bab4e2e865cbea58ff8bbcb84343349291099db06a14
  The stage launches from the commit that carries this entry, on a clean tree; the analysis runs with
  `--require-ledger`.
- **Lead.** Calibration result (analyses/EXP6F_CALIBRATION.md): all 27 shared learning columns and the tournament
  results of `d_sched_s28` reproduced exactly on 0.12.3, so the release is behaviour-neutral and the machine computes
  what it computed in 6D. Wall clock: 11.9 percent longer over the whole run, with competing load recorded (the lead's
  own review agents early on, macOS services throughout); a separate 30-iteration run on a quiet machine, under a
  profiler, was within about 3 percent of 6D on its early iterations. Lesson kept: nothing of the lead's runs beside a
  stage-1 cell, and the tree stays clean.
- **Lead.** Budget after the calibration: 0.52 h of wall clock for the rerun plus about 1 minute for the profile, so
  91.91 h of 296 h spent and about 204.1 h remaining at the launch of stage 1.

## 2026-12-21 (the owner's approval: experiment 6F, option F, stage 1)

- **Owner.** Approved option F, stage 1: the fresh 2 x 2 of games per update (64, 128) and the learning-rate schedule
  (constant, lesson 0.005). It has 32 runs on eight newly registered seeds, each seed in all four conditions. The
  calibration rerun of one 6D seed is also approved. The standalone amended 6E and options R and E are **not**
  launched. 6E's objectives move into the factorial (EXP-6E superseded by EXP-6F in the registry).
- **Owner.** Seeds: S3 (31 to 38) stays reserved for experiment 7. A new set is registered prospectively, and no seed
  is selected or replaced on outcomes. Execution order is randomised or counterbalanced. The design, manifest,
  analysis script, seed assignments, decision rules, outcome definitions and censoring horizons are frozen before
  execution.
- **Owner.** Compute: stage 1 runs within the existing 296 h; the 57 to 61 h (the proposal's figure; the design's is about 58 h) is an expectation, not an allowance. The
  stage cap is verified independently and is not allowed to exceed what remains. Contingency is kept, and the lead
  escalates if the projected cost exceeds the allocation or would crowd out other planned work.
- **Owner.** S128g: the decay value was to be verified against the code before anything about it was frozen. Stage 2
  is not automatic; its questions and criteria are registered before stage 1, and they do not rest on the stage-1
  interaction's significance alone.
- **Owner.** The analysis must separate optimizer-update, sample and computational efficiency and final competence,
  at common prospectively defined horizons, with no extrapolation beyond a run's training. Curves are drawn against
  updates, training games, environment steps, learner interactions and wall clock. Patience and cadence stay in
  iterations as part of the configuration, so the stage estimates the total effect under the existing curriculum.
  The interaction is read three ways: established, negligible, or unresolved.
- **Owner.** Watchdog kills are operational failures, under frozen bounded retries. Failed-run artifacts are kept.
  Unfavourable outcomes are never rerun selectively.
- **Owner.** Approved the 6D corrections and the registrations of RQ-079 to RQ-081, H-102 and H-103. H-083 stays an
  unresolved mechanism; a prospective design to separate its candidate explanations is owed (RQ-083). Pushing the
  nine reviewed commits was authorised, and they were pushed (`main` at b96a5c3 on origin; the `v0.12.2` tag was not
  pushed).
- **Lead, done.** The decay check: the owner was right. The code decays per iteration, η(k) = η₀ exp(-d (k - k_p)),
  confirmed against all 858 recorded rates of `d_sched_s28`. Matching 6D's decay per game at 128 games needs
  d = 0.010, and the proposal's 0.0025 (a quarter of the decay per game) is withdrawn, with the original sentence kept
  under a dated correction (designs/LR_DECAY_PER_GAME.md, independently reviewed; two tests).
- **Lead.** The seed set S4 = 39 to 46: the next eight integers after S3, unused by any run folder or manifest
  (checked; the only seed above 30 in any `config.json` is the simulation seed 1000 of two early chaos runs).
- **Lead.** The order is randomised complete blocks: each seed's four cells consecutive in random order, the blocks in
  random order, from numpy's default_rng(20261221).
- **Lead.** 0.12.3 records environment steps and learner decisions per iteration, because environment steps were not
  recorded at all. The change is behaviour-neutral (genome hashes and the full golden file unchanged), and all 32
  cells run on it. The calibration rerun on 0.12.3 also tests that every pre-existing learning column reproduces 6D.
- **Lead.** Budget:
  - manifest `max_hours` 95 h, the upper planning figure 91.2 h with a margin. The orchestrator checks it only against
    the estimates before launch;
  - an escalation line of 75 h, enforced by the lead: no new cell starts past it without the owner;
  - `max_hours_per_cell` 12 h.
  About 109 h remain after a stage at the cap.
- **Lead.** RQ-082 registered (cadence and patience matched by games or interactions); RQ-083 registered (the sources
  of the window-to-batch discrepancy).

## 2026-12-21 (the owner's second instruction: launch hold, a factorial proposal, the 6D corrections)

- **Owner.** The amended 6E is **not launched** until its design, estimated cost and decision rules are reviewed
  and approved. Before that, a reviewed proposal for a factorial crossing batch size (64 against 128 games per
  update) with learning-rate scheduling (constant against the lesson schedule): power calculations, projected
  machine-hours, reuse of 6D cells against fresh seeds; it must keep optimizer-update efficiency, sample efficiency
  and computational efficiency apart, and address the halved schedule decay per environment interaction at 128
  games, the curriculum patience and the evaluation cadence. Written as designs/EXP6F_FACTORIAL_PROPOSAL.md.
- **Owner.** The registered 6D conclusions stand. The lesson schedule is the preferred configuration for future
  optimisation; its competence effect is not reclassified.
- **Owner.** Registered as future research directions: forced promotions and curriculum mastery (RQ-079),
  learning-rate floors (RQ-080), lesson-specific decay (RQ-081), the target-KL interaction (H-102, H-103 under
  RQ-075, follow-up recorded).
- **Lead, done the same day on the owner's instruction.** The H-083 window-to-batch analysis completed and added (analyses/EXP6D_RESULTS.md
  2.4); the permutation and bootstrap procedures reviewed independently, no verdict changed (2.5); the population
  wording corrected to separate observed from statistically supported and to adjust over four arms (1.4, F-082);
  the first run's dirty-tree provenance verified (section 3: the two dirty flags explained, a 40-iteration
  reproduction exact on 27 columns).
- **Lead.** The 6E design review's eight fixes applied to the draft (code-identity pathspec without manifests,
  winner's curse and machine drift stated with a proposed calibration cell, the raw-scale O2 planning row, the
  promotion-judging and patience confounds, the secondaries' provenance, tau for O3 and O4, watchdog kills as
  reruns, the Wilcoxon and interval notes). The calibration cell is not in the manifest; it is the owner's call.
- **Lead.** The factorial's recommended option is fresh seeds with the decay-matched fifth cell; the seed set S3
  (31 to 38) stays reserved for experiment 7, so option F would register a new set. Nothing chosen; the owner
  decides between the options, and between the factorial and the amended 6E.

## 2026-12-21 (the owner's decision on 6E's base: a prospective amendment)

- **Owner.** 6E runs on the lesson-schedule configuration without target-KL (6D's `d_sched`), recorded as an
  explicit prospective amendment to 6E's design informed by the completed 6D results (designs/EXP6E_AMENDMENT.md).
  The original selection rule (EXP6_DE_PLAN.md 3.4) is preserved unedited, with its outcome for 6D ("no arm
  confirmed; base: plain control") on record; the original 6D verdicts are preserved; the schedule's competence
  effect is **not** retrospectively classified as confirmed against the five-win margin (it stays category 4b,
  inconclusive on size). The 4.81 wins are a main effect averaged over target-KL on and off; for the configuration
  6E uses (KL off) the exploratory simple effect is +3.38 (+1.08 to +5.67). The owner's reasons: the schedule showed a statistically significant improvement in
  competence and a practically meaningful improvement in training efficiency, which makes it a promising
  configuration for further optimisation, although the size of its competence gain is inconclusive under the
  registered threshold. The owner noted that the recommendation rests on the reported results, not on an
  independent review of the analysis script or the raw run-level data (the 6D page itself had an independent
  statistical review and a fact cross-check, 2026-12-14).
- **Owner.** 6E evaluates the batch size on four outcomes: final competence, iterations to the criterion, total
  environment interactions to the criterion, and machine-hours to the criterion, because fewer iterations do not
  imply greater computational or sample efficiency when batch sizes differ (designs/EXP6E_AMENDMENT.md 2.1).
- **Owner.** The apparent interaction between target-KL and the lesson-dependent decay, and the proposed mechanism
  (premature termination of PPO updates), are registered as hypotheses requiring further investigation, not as
  findings: H-102 and H-103. A future experiment crossing the batch size with both learning-rate configurations is
  preserved as RQ-078 (not authorised, not scheduled).
- **Owner.** The amended design and analysis plan are reviewed and frozen before 6E launches.
- **Lead (operationalising "environment interactions").** The runner records no step counter; the interactions
  outcome is the sum over iterations to the criterion of games per update x `mean_length`, the learner's mean
  survival ticks in that iteration's training games (one learner per game, one decision per tick;
  `hunger_games/training/reinforce.py`: `_outcome_means` returns the training survival, which `_record_iteration`
  stores as `mean_length`). Validation and confirmation games are reported apart
  because they do not scale with the batch. Machine-hours are `seconds_to_criterion`, the trainer's wall clock on the
  whole machine (six workers). The ratio margin of 25 percent either way for interactions and hours is the lead's
  proposal, reviewed before the freeze.

## 2026-12-14 (6D analysis script frozen before the last cell)

- **Lead.** The 6D stage-analysis script `analyses/scripts/exp6d/analysis.py` was written from
  designs/EXP6D_STATS_REVIEW.md sections 1, 6, 7 and 10 only, and frozen at 14:23 on 2026-12-14, sha256
  7bf0288795a48f6129b1a2c01801141ca88ee9b4aa22b50e06bb8ce3611fdbb2, while d_both_s30 (the 32nd cell) was still
  running. The script refuses to run on fewer than 32 cells. Before freezing it was checked on synthetic data
  only: the three blocked-ANOVA contrasts matched an ordinary least-squares fit with seed dummies (estimates,
  standard errors and p on 21 df), and the log-rank matched scipy.stats.logrank unstratified. statsmodels could not
  be used (its installed version fails to import against scipy 1.16). The progress log was read for monitoring
  during the stage (descriptive arm means appear in the session reports); no test was run on them. The H-083
  window-to-batch gap (review 6.4) is not in this script and is reported as not computed.
- **Lead (logging helper fault, no effect on the experiment).** The scratchpad helper that fills EXP6D_LOG.md
  skipped d_kl_s27 because its placeholder carried the previous cell's finish minute; the stamp was corrected by
  hand to the orchestrator's 17:52 and the helper changed to match placeholders by cell name. Editing the helper
  while a copy was running crashed that copy (bash reads scripts incrementally); the orchestrator, pid 49225, was
  not touched and ran on.

## 2026-12-12 (night: 0.12.2 merged; 6D frozen; regrades applied)

- **Lead (7D rule A applied as frozen).** Tier 1 finished 20:39 (51 min) and the anchor block 21:00, 1.2 h of
  7D's 4 h; the measured rate (about 17 to 21 games a second, against the 5 planned) projects tier 2's 36,150 games
  at about 0.6 h, a total near 1.8 h, under rule A's 3.5 h; tier 2 launched 21:01 with a 1.5 h cap so 7D cannot pass
  4 h. Tier 2 is exploratory and conditional by design.

- **Lead.** 0.12.2 merged into main (01d3695, tag v0.12.2 local, not pushed) after the independent verification
  passed all seven items of the owner's evidence list. 6D's manifest `experiments/manifests/exp6d_interaction.yaml`
  is frozen before any seed-23-to-30 run, sha256 f22724c386eb4d119abcaf452fe7bf91043da4db32e78750f441da6d4ec5ff9d: the four arms recorded above at seeds 23 to 30, 32 cells,
  fresh control, 0.12.2, progress_timeout 900, check_runs --legacy, questions RQ-057, RQ-048, RQ-075; reviewed. It
  launches after 7D and the numba end-to-end benchmark, on the idle machine.
- **Lead (applying the owner's grading decisions).** The regrades are applied with every original quoted beside its
  revision and an independent consistency review across the registry. One consequence beyond the four named
  findings: F-039's lambda-0.99 half (F-039a) also falls to preliminary under the revised rule, because its four
  paired comparisons come from two training seeds (mean -12.25 wins, interval -24.7 to +0.2, p 0.052 on 3 df,
  counting the two discounts at a seed as separate units, which overstates the units). F-072 is corrected: its
  survival-fitness lever was never read in voting mode (designs/EVOLUTION_INVESTIGATION.md). The learning-efficiency
  experiment is registered as a proposal (designs/EFFICIENCY_EXPERIMENT_NOTE.md).
- **Note.** Commit 25d422b, labelled as the 7D pre-run check, also carried the reviewed 6C results page
  (analyses/EXP6C_RESULTS.md), its registry entries (F-080, EXP-6C) and the reviewed evolution design; each had
  passed its review before that commit.

## 2026-12-12 (evening, owner's instructions before 7D and 6D)

- **Lead (7D pre-run check: LAUNCH).** `designs/EXP7D_PRERUN_CHECK.md` (sha256 b1183525e0460b72f7436b40363b79fad87ca144422bbb4ccdfed62c245cbe05), written before any 7D
  game: the frozen counts are 219 tier-1 files, 173 distinct, L0 34 and L1 6 over distinct files, 11 anchors, C3 346
  tests at 18 of 150 solo and 59 of 150 team; the 400 figure was the two-tier inventory and entered no test. C2 keeps
  power 0.80 at alpha 0.05 (Welch, 6 against 34; half-width 0.062); simulated over the real lineage structure it stays
  0.81 to 0.83 with a false-positive rate of 0.044 to 0.048 (0.059 if fully independent, from Welch at 6 against 34,
  to be stated beside the verdict). L1 and L0 share run folders and seeds; the shared part spans both groups and makes
  Welch conservative, not invalid. Sensitivity analyses S1 (one champion per run folder), S2 (one unit per
  starting-weights lineage), S3a and S3b (seed-paired and seed means) are pre-specified here and never decide the
  verdict. The confirmatory claim is limited to H-071's ranking half as tested by C2 (the team rank order of the two
  frozen kinds on one fresh bank against one voting field at K 6); everything else in 7D is exploratory.

- **Owner.** Proceed with the 0.12.2 verification and merge, then 7D, then the frozen 6D design. Before 7D: verify
  that the power analysis reflects the final 173 distinct tier-1 champions and 11 anchors (not the earlier inventory
  of 400 distinct files across both tiers), document dependence between champions from shared training lineages, and
  keep the confirmatory interpretation limited to the registered hypothesis. Register the consistent
  curriculum-efficiency results of 6B and 6C as motivation for a future experiment with learning efficiency as a
  primary outcome (time to criterion, environment interactions, wall clock, graduation probability, learning curves,
  final competence). The numba study is an isolated feasibility study on its own branch, starting with the most
  expensive suitable numerical kernel, with end-to-end benchmarks and behavioural and numerical equivalence before
  any proposal to integrate; it must not interfere with active experiments or change their frozen versions. Keep
  tracking replication debt and performance opportunities. Preserve the remaining compute until 6D, 6E and 7D are
  evaluated. Keep exploratory findings separate from confirmatory conclusions.
- **Lead.** The 7D pre-run check is written as a separate document (`designs/EXP7D_PRERUN_CHECK.md`), not an edit of
  the frozen design; if it finds that the registered confirmatory test or its power statement no longer holds, 7D
  does not launch and the finding goes to the owner. The numba end-to-end benchmark runs only in a gap with no
  experiment cell or 7D game on the machine (the gap between 7D and 6D, about ten minutes), never beside a stage.

## 2026-12-12 (the owner's grading decisions)

- **Owner.** The four open grading choices of the statistical audit are decided as the lead recommended (the owner's
  note of 2026-12-12): (1) F-016 and F-038 fall to preliminary together; two agreeing seeds are directional evidence,
  not a supported finding about the algorithm; the grading rules change prospectively so that two seeds alone never
  suffice, without replacing that with an arbitrary seed count or a significance-only rule (grades weigh
  replication, effect size, uncertainty, design and statistical validity); both stay candidates for replication.
  (2) F-039's lambda-0.98 half stays unsupported, worded as insufficient evidence for the original claim, not as
  evidence of no effect, equivalence or harm; the lambda-0.99 half stays supported if it meets the revised standard;
  further work is registered as an opportunity, prioritised on information gain. (3) F-056's empirical comparison is
  "requires replication", like the other one-seed findings; the design fact is graded separately; the wrong p 0.06,
  the corrected 0.037 and the explanation stay in the history; 0.037 is labelled game-level evidence about two
  trained policies, not evidence across training runs; the comparison joins a controlled multi-seed study when
  architecture and initialisation become priorities. (4) F-071 and F-072 stay preliminary, scoped to the
  implementations and configurations tested (poor tournament results do not show the agents learned nothing, nor
  that evolutionary methods fail in this environment); before any replication, investigate implementation faults,
  fitness design, population size, mutation and crossover, selection pressure, speciation, initialisation,
  generations, curriculum fit, budget and premature convergence; prepare the additional-seed replication, separating
  replication of the original configurations from improved configurations; no new campaign outside the
  authorisation; constructive learning, complexification, neuroevolution and hybrid methods stay on the roadmap.
  (5) The permanent evidence-grading framework is refined to treat consistently single-seed comparisons, few
  training runs, direction without precision, mixed findings, unsupported claims, negligible effects, game-level
  against run-level inference, configurations sharing a seed, exploratory against confirmatory evidence and
  findings needing replication; multi-claim findings are split; originals and historical grades stay beside the
  revisions; an independent statistical reviewer verifies consistency across the registry. (6) A numba-compiled
  perception kernel is approved for investigation and prototyping only, in an isolated worktree, with an independent
  reviewer; it integrates only if exact equivalence meets the release standard; otherwise at most an optional backend
  with the validated implementation as the default; reproducibility requirements are not weakened; backends are not
  mixed in confirmatory experiments without independent justification. (7) The programme continues.
- **Lead.** numba 0.62.1 is already installed in the shared anaconda environment beside numpy 1.26.4 (it is not a
  declared project dependency), so the prototype needs no installation and nothing in that environment changes; it is
  built in its own worktree off the 0.13.0 branch (`proto-numba`), and no package is installed or upgraded.

## 2026-12-12 (6C complete; 6D arms named before any S2 run)

- **Lead (applying the registered rule, EXP6_DESIGN.md 2.4 and EXP6_DE_PLAN.md section 1).** Stage 6C finished
  2026-12-12 13:55 (eleven cells; the ten treatment cells at 14.51 ledger hours). The frozen script's verdicts:
  decay_fast (lesson decay 0.005) inconclusive, +3.2 wins of 75, Holm Welch p 0.41, restricted mean criterion time
  about 1,070 iterations sooner, log-rank p 0.013, 5 of 5 met the criterion; decay_slow (0.001) inconclusive, +1.4,
  Holm 0.56, about 300 sooner, log-rank 0.074, 5 of 5. Mean solo wins over S1: control 8.2; linear 10.8, cosine 9.2
  (6B); decay_fast 11.4, decay_slow 9.6 (6C). S*, the better of 6B's best and 6C's best by the ranking statistic, is
  **decay_fast** (11.4 against linear's 10.8; both above 8.2, so no tie-break is needed). A* is **k_mild** (target_kl
  0.0145), as the owner confirmed on 2026-12-11. The 6D arms, fixed here before any S2 run: `d_control` (the 64-game
  control), `d_kl` (target_kl 0.0145), `d_sched` (lr_schedule lesson, lr_lesson_decay 0.005), `d_both` (both levers),
  each at seeds 23 to 30, 32 cells, on 0.12.2. As the owner required, this is selection for investigation, not
  evidence of efficacy: every screening arm of 6A to 6C was inconclusive on the primary, and the three schedule arms'
  ladder speedup is an exploratory lead that 6D's restricted-mean secondary will test on fresh seeds.

- **Lead (7D frozen, owner's item 8).** Experiment 7D's design and first-pass manifests are frozen before any 7D
  game is played: `designs/EXP7D_DESIGN.md` sha256 69eb4cd6d0b29c65a2674f3f4514eed1e4d62b07db3c509af32db46d881abe8c; tier-1 manifest (219 champions, 173 distinct, solo K 1 and
  team K 6, 150 games each on `confirmatory_T2_60000` version 1, dedupe on) sha256 850b93ca7b9ad960d488bab43f42aa47ed20a9a1bca5cde775002885bcc4e7ae; anchor manifest (11
  members, coward and brawler fields) sha256 a3b710007017d89b69fafa0ad4e182a1174350ff88e2c0eddb04d491300cb68c; tier-2 manifest (333 champions, conditional on rule A) sha256
  ca2076e0bc1f8d5ef24ff1f898761d5ad9fefe8a06ffd4996e64bae514125eb8; members table sha256 56b2473c160bc05f44c784def2d430c06ca9c68af14fcc19212db8094d903a07. The manifests are committed to `experiments/cross_manifests/` on the 0.13.0 branch,
  whose `experiments/cross_tournament.py` plays them from the main checkout's root. Planned cost: tier 1 51,900
  games and the anchor block 3,300 games, about 3.1 h at the measured lower bound of 5 games a second, inside the
  4 h authorisation; tier 2 runs only if the measured rate projects completion under 3.5 h (rule A). 7D runs after
  the 0.12.2 merge's verification and before 6D, on the idle machine.

## 2026-12-11 (night, 6B complete)

- **Lead.** Stage 6B is complete (eleven cells, ten schedule cells at 12.43 ledger hours) and written up in
  `analyses/EXP6B_RESULTS.md` after an independent review (five high and four medium fixes applied, verdicts
  unchanged): linear and cosine both inconclusive on the pre-registered primary (+2.6 and +1.0 wins, Holm p 0.37 and
  0.67); every schedule run met the win criterion (10 of 10 against 2 of 5 controls), about 840 iterations sooner on
  the restricted mean (log-rank p 0.02), an exploratory lead in sample efficiency. F-079 registered. By the registered
  6D rule, linear (mean 10.8 solo wins against the control's 8.2) is 6B's nominee for S*, to be compared with 6C's
  best after 6C; the S* decision is written here before any S2 run.
- **Lead.** 6C launches now on 0.12.1 under its frozen manifest `exp6c_lesson_reset.yaml`, as approved (item 3).
  The 0.13.0 branch's heavy gates passed in the gap (suite 305 passed, goldens byte-identical, the pilot control
  reproduced exactly with recording on, no measurable overhead); the 7D freeze follows 6C.

- **Lead (7D design, before freeze; owner's item 8).** `designs/EXP7D_DESIGN.md` passed its independent design and
  statistics review with four high and three medium corrections applied (C2's power is 0.81 at alpha 0.05 and 0.67
  under Holm at the legacy difference, not 0.92; the champion inventory is 538 published files, 400 distinct by
  SHA-256, tier 1 159 distinct; the tournament rate is bounded below at 3.8 to 4.8 games a second from the 6A and 6B
  ledgers, so planning uses 5 a second until measured). Decisions on the reviewer's open items, all taken before any
  7D data exist: (1) C2 (the team rank order of the 64-game kind against the frontier kind) is the single
  confirmatory test of H-071's ranking half; C1 (the solo order) becomes a pre-registered secondary reported with its
  interval and no verdict, which restores C2's power to about 0.81; (2) tier 2 (the pre-0.10 six-copy champions)
  stays conditional on rule A and is expected to be skipped at the measured rate; (3) the per-game copies tables stay
  under results/ with their hashes in the provenance file, the games tables and the payoff and ranking files are
  published; (4) the second pass's pairwise subset is chosen by a rule on the legacy 50000 bank fixed before 7D's
  results are read, so the fresh bank T2 stays confirmatory; (5) the P3 manifest schema gains per-champion sha256,
  tier, group and flag fields, hash deduplication, an experiment-6 lock check and disk and wall-clock stops (schema
  version 2) as a follow-up to the P3 lane before the freeze, otherwise the four-manifest fallback the review
  describes. The freeze (design and manifest sha256 recorded here, EXP-7D in the registry) happens after P2, P8 and
  P3 pass the heavy gates in the gap after 6B.

- **Owner.** The four decisions of 2026-12-08 are approved with additional requirements (the owner's note of
  2026-12-11, "Decisions Approved"): (1) the pre-registered 6D selection rule stands: k_mild (target_kl 0.0145) is
  carried into the full 2 x 2 on seeds 23 to 30 provided the other registered conditions hold; selection for
  investigation is distinguished from evidence of efficacy; a statistics review of 6D (main effects, interaction,
  seed blocking, interaction power, minimum meaningful effects, interval precision, corrections, outcomes, the
  superiority-against-no-benefit distinction) precedes the freeze; the weak proviso is documented, not rewritten,
  and stronger screening rules are developed prospectively for experiment 7. (2) Nine exploratory research questions
  on optimisation and curriculum (progression against final performance, speed against stability, promotion
  criteria against final competence, lesson-dependent target-KL, between-seed variability, update stability against
  retention, curriculum-aware optimisation, schedule-against-KL complementarity, intermediate predictors) are
  registered and investigated retrospectively where practical; no frozen manifest changes. (3) 0.12.2: finish 6C on
  0.12.1; then, with nothing running, verify the candidate independently and merge; 6D and 6E run entirely on 0.12.2
  with their fresh controls; cross-version comparisons report observed wall clock, iterations, environment steps,
  games, source versions and a labelled standardised estimate; the performance registry records the 1.25x at its
  workload; the compute projections are revised; savings are not authorisation for new campaigns. (4) The
  chance-line erratum and the run-level regrades are approved: applied by an independent agent, reviewed separately,
  committed, and the reviewed package may be pushed to origin after the usual checks; the history stays transparent
  (dated erratum, source of the error, affected documents, original and corrected claims, methodology, consequences,
  commits, reproduction commands); the 24-tribute tournament against the 29-tribute beat-23 lesson is spelled out;
  observed-above-chance, statistically-supported-above-chance and aggregate performance are distinguished.
  (5) TD-036 becomes a research-wide statistical audit by an independent methodology agent, classifying every
  finding (unchanged, strengthened, weakened, regraded, retracted, needs data, needs replication). (6) Chance
  benchmarks are to be derived from configuration and propagated programmatically, with regression tests for other
  field sizes and copy counts; no silent change to promotion rules. (7) P2 (per-game and per-copy outcome data), P8
  (held-out seed bank) and P3 (cross-tournament with provenance) are built now on an isolated branch toward 0.13.0,
  with the owner's field lists and requirements. (8) Experiment 7D (cross-tournament of existing champions) is
  authorised at up to four additional machine-hours, tracked separately, to run between 6C and 6D once P2, P3 and P8
  are independently validated and the design is frozen and reviewed. (9) P1's implementation waits for 6E, but its
  architecture is designed now. (10) The 6A fail-rule reading (an arm fails when its entire interval lies below +5
  wins) is accepted and must be documented with its timing and a sensitivity analysis. (11) Engineering excellence
  continues (reprofile on 0.12.2, next bottlenecks, the overhead of P2 and P3). (12) The parallel workstreams
  continue; no new campaigns beyond the existing authorisation. (13) Concise milestone reports.

## 2026-12-09

- **Escalation (blocker).** 6B is suspended at 04:48 after six of ten cells: the results disk fell to 3 GB free (a
  staged macOS update of 12.7 GB, a 6.3 GB browser cache and Docker Desktop's growing 9.4 GB VM disk used by another
  project's session, none of it this project's) and the frozen manifest's
  5 GB guard refused the next cell. The lead freed what was its own (scratch files, the pip cache) and did not touch
  the owner's caches or the update. The stage resumes with the same orchestrator command once the owner frees space;
  the suspension is operational, not a scientific outcome (analyses/EXP6B_LOG.md).

## 2026-12-08 (evening, 6A complete)

- **Lead (operational, reversible).** At 6B's launch the orchestrator skipped its cell `cosine_s16` as complete
  because the pilot's 300-iteration run `results/cosine_s16_20261207_212528` matched the cell's folder pattern
  (`find_folder` matches `<cell>_<stamp>` under results/ and takes a completion marker as done, whatever manifest
  produced it). The four pilot run folders were moved, unchanged, into `results/exp6_pilot/` (no content touched,
  nothing deleted; the pilot's ledger still names the old paths and this note records the move), so a rerun of the
  frozen 6B manifest after its queue finishes runs `cosine_s16` properly. The nine other 6B cells are unaffected.
  Registered as TD-075 (a stage cell and a pilot cell must not share a name; the orchestrator should check the
  manifest recorded in `complete.json` before treating a folder as this manifest's cell). No frozen file changed.

- **Lead.** Stage 6A is complete (eleven cells, 22.33 h) and written up in `analyses/EXP6A_RESULTS.md` after an
  independent review; the frozen script's verdicts stand: k_strong fails, k_mild inconclusive; neither target-KL
  level improved on the control at five seeds (F-078, supported as a screening null).
- **Lead (default, pending the owner's version decision).** Stage 6B launches on 0.12.1 under its frozen manifest
  `exp6b_lr_schedule.yaml`, the path plan A approved, although the 0.12.2 candidate has passed every gate of the
  version-mixing rule (goldens byte-identical, full suite, the 300-iteration reproduction exact, the profiler 1.25x at
  64 games). Reason: the owner listed the version mix as their decision and has not answered; running the approved
  path forecloses nothing (6C, 6D and 6E can still move to 0.12.2), while launching an unapproved version into a
  confirmatory stage would. The machine-hour cost of the default is about 4 to 5 h on 6B's expected 20 h.
- **Owner decision needed (frozen rule, post-hoc).** By the registered 6D selection rule (EXP6_DESIGN.md 2.4: the
  level with the better ranking statistic provided its point estimate beats the control's), k_mild is A* (mean
  solo wins 10.0 against the control's 8.2) although its verdict is inconclusive and its restricted mean criterion
  time is 239 iterations worse. Declaring 6A null would change a frozen rule after seeing the results, which the
  charter reserves to the owner. The lead recommends neither option here; 6D is not reached before 6B and 6C finish
  (about two days), so the decision is not urgent.
- **Lead (attestation).** Two 6A cells (k_strong_s19, k_strong_s21) were launched while the main working tree had
  uncommitted changes, which the runner recorded as `-dirty`. Those changes were the program folder's documents
  (round-2 pages and the operations log, committed later as 751d600 and b34cd32); no file under `hunger_games/` or
  `experiments/` was edited on main during 6A, and `git diff 02d787b..da17470 -- hunger_games experiments` is
  empty. A 300-iteration replay of k_strong_s19 from the clean tree is recorded in `analyses/EXP6A_LOG.md`.
- **Lead.** The 0.12.2 candidate (branch `release-0.12.2`, a6afdb1) is release-ready except for the version bump,
  the changelog heading and the tag, which wait for the owner's decision on where it is used; it is not merged
  into main while 6B runs from main.

## 2026-12-08

- **Lead (reading of a pre-registered rule, flagged for the owner).** The 6A stage-analysis script
  (`analyses/scripts/exp6a/stage_analysis.py`, frozen by commit before the treatment outcomes are analysed) reads
  EXP6_DESIGN.md 1.7 item 5's fail rule as "the arm's run-level interval for the win difference lies entirely below
  +5" (`win_ci_hi < 5`), not as "the interval excludes +5" taken literally, which would label an arm whose whole
  interval lies above +5 as failed; the independent reviewer proposed the reading and the lead adopted it. The
  success rule is unchanged (Holm-adjusted Welch p below 0.05, difference at least 5, restricted mean criterion
  time not worse). Holm covers the pre-registered Welch tests only; the paired sign-flip and paired t are displayed
  beside them, as the statistics review proposed. At the time of writing one treatment cell's raw outcome
  (k_strong_s16) had been logged; no rule was set after looking at it.

- **Lead (proposal recorded during 6A, after the control arm's five outcomes were known and before any treatment
  cell was analysed).** The statistics re-evaluation (`designs/EXP6_STATS_REVIEW.md`) proposes additions to the
  stage analysis of EXP6_DESIGN.md 1.7, none of them pre-registered and none changing a frozen element: report the
  five-control solo-win sd (3.56; 11, 9, 5, 12, 4 of 75) beside the design's 3.1 and the detectable differences it
  implies (7.2 wins at alpha 0.05 and 8.3 at the Holm level for five paired seeds); state the stages' primary
  contrasts as correlated 0.50 through the shared controls and make no campaign-wide family-wise claim across 6A
  to 6C; use the restricted mean and the exact test on the censored ladder-climb outcome (three of five controls
  censored); add the confirmation batch's share as a secondary progression measure beside the validation window
  (H-083). The pre-registered primary outcome and its test are unchanged.
- **Lead.** The 6D and 6E stage plan (`designs/EXP6_DE_PLAN.md`) is a proposal: the arms `d_control`, `d_kl`,
  `d_sched`, `d_both` on seeds 23 to 30 and 6E's `b128` against the 64-game control at equal updates and at equal
  games are named now, before any S2 run; the forced-promotion tie-breaker in its selection rule is new and needs
  approval; the manifests are drafts inside the document, not files, until the version for 6B onward is decided.
- **Lead.** The erratum package (`designs/ERRATUM_POPULATION_CHANCE.md`) is prepared and not applied: the 0.207 line
  came from the six-copy beat-23 lesson (six copies against 23 opponents, where it is correct and F-020 stands) and
  was carried by hand onto the tournament pages; against the code's 0.25 line only three of 188 champion teams sit at
  or above it (0.28, each one-sided p 0.31) and the batch64 pooled teams are exactly at it (75 of 300). The owner
  decides whether the published pages are corrected.

- **Lead.** The 0.12.2 maintenance release is built now, during 6A, in three isolated worktrees (the progress
  watchdog; the exact voting-brain and field_knowledge speedups; timestamps, tournament columns and lint cleanup),
  each with an independent reviewer loop and a QA gate, because the engineering-excellence mandate runs concurrently
  and the plan's return (about 1.2 to 1.8 machine-hours per engineering hour, plus a bounded stall cost) is highest
  if the release is ready before 6B. Nothing enters the main tree while 6A runs: the lanes' patches are integrated on
  a release branch and merged after 6A's last cell, and the owner decides whether 6B runs on 0.12.2 (after the
  goldens and a 300-iteration reproduction of batch64_s16). The lanes' targeted tests run niced on the shared CPU;
  the perturbation to 6A's wall clock is recorded in COMPUTE_BUDGET.md 6.1, and wall clock is a secondary outcome
  reported against control_s22 only.
- **Lead.** Experiment 7's prerequisite tools (the per-game outcome file, the cross-tournament script, the opponent
  pool) are not started until the owner answers the milestone summary's third question; the design and the
  prerequisite graph are complete and reviewed.
- **Lead.** The manifest's 4.5 h per cell stands as 6A's upper bound in the ledger; the measured 2.40 h of
  control_s22 revises the projection to 24 to 30 h for the stage (COMPUTE_BUDGET.md 6.1). No stage budget or
  sample size changes; the saving is banked, not spent, until the owner says otherwise.

## 2026-12-07 (late, during 6A)

- **Owner decision needed (erratum).** The experiment-7 design review found, and the lead confirmed in
  `hunger_games/research/comparison.py` (`_play_tournament`: `learner_ids(config.num_players, learners)` with
  `num_players` 24), that the population tournament seats six copies in a 24-tribute field with 18 voters, not six
  copies against 23 voters in a 29-tribute field. The chance line for a copy's team is therefore 6/24 = 0.25, not
  6/29 = 0.207. Every published page that states 0.207 or "six copies among 29" (frontier README and paper, batch64,
  batch_size, bar_ablation, legal_mask, rewards2, baseline_lessons, archetypes, README.md claims row, F-062, F-063)
  carries the wrong chance line. Consequences: the finding "every six-copy team at or under the population chance
  line" strengthens (0.25 is higher); the batch64 page's "first teams at or above the line" (75 of 300 = 0.25 against
  0.207, p 0.04) becomes exactly at chance; no solo result changes; no promotion or criterion is affected (they use
  one learner). The lead has NOT edited the published pages: an erratum to published results is the owner's call. The
  proposed erratum is a dated correction note on each page, a corrected claims row, F-062 and F-063 regraded, and a
  changelog line; the program documents meanwhile label 0.207 as "documented" and 0.25 as the code's line.
- **Lead.** `designs/EXP6_DESIGN.md` section 4 receives a dated erratum note rather than a silent rewrite: the
  tournament's game seeds are 50000 to 50074 for every run (the run seed does not reach them), so the by-seed pairing
  of tournament wins pairs training seeds on a common test panel, a stronger design than the text described. The
  frozen manifests are unaffected.
- **Lead.** The historical control reuse is approved with conditions by the independent validation
  (`designs/EXP6_CONTROL_REUSE.md`): no hours-based outcome of 6A to 6C is compared against the four archived 0.11.1
  cells (the 0.12.0 speedup and a 12.8-h shared-machine run would be attributed to the lever); wall clock is reported
  against `control_s22` alone or as iterations at the launch-week per-iteration cost; the archived tournaments are
  replayed through the 0.12.1 path (`tournament_from_champions.py` on scratch copies) before the first stage analysis
  is reported; every stage page and registry entry states the reuse and the scope of the reproduction evidence. The
  replay is deferred until 6A's last cell finishes so it does not share the CPU with a running cell; the recommended
  belt-and-braces rerun of `batch64_s20` is not scheduled (identity is expected by determinism; condition 2 covers
  the competence outcome).
- **Lead.** The 6A to 6C manifests are not edited to fix their `TD-0122-watchdog` note or the `check_runs.py` hook's
  missing `--legacy` flag: a confirmatory manifest is frozen by hash and 6A is running under it. Both are recorded as
  debt (the watchdog item becomes TD-067) and fixed in the 6D and 6E manifests, which are not yet written.
- **Lead.** No software change enters the campaign while 6A runs. The 0.12.2 maintenance plan
  (`designs/MAINT_0122_PLAN.md`) is built on a branch and may serve only unstarted cells of a later stage after the
  goldens pass unchanged and a 300-iteration reproduction of `batch64_s16` through the new runner; the owner decides
  the version mix before 6B starts.
- **Lead.** The retrospective analyses are exploratory and change no registered finding by themselves; their proposed
  hypotheses are registered as proposals (H-083 to H-088; the experiment-7 design's follow at H-089 to H-099) and their corrections to F-028 and to the design's seed
  variance go to the registries only after the independent review confirms them. If confirmed, the duplicated
  trajectories in the frontier (six reward settings identical through the survival lessons) lower the design's
  solo-win standard deviation rather than raise it, so no frozen 6A to 6C sample size changes.

## 2026-12-07

- **Lead.** Experiment 6's 6A levels are set from the pilot's KL monitor (the 25th and 75th percentiles of the k3
  estimate over 300 updates): k_strong 0.011 and k_mild 0.0145, with 10.0 as the monitor; and the four archived
  experiment-5b `batch64` cells serve as four of the five S1 control seeds, because the pilot's control reproduced
  `batch64_s16` row for row through the 0.12.1 runner. Both are recorded before any S1 data beyond the pilot exists.
- **Lead.** The experiment-6 design (`designs/EXP6_DESIGN.md`) passed its independent design review with two
  medium corrections to section 1.6 (the 6D interaction contrast has four times a main effect's variance and
  detects about 7.1 to 7.5 wins at the Holm-adjusted level, not 6.1; the ladder-climb detectable differences by the
  exact method are about 879 and 654 iterations, not 770 and 600), both applied; the reviewer confirmed every other
  figure, every flag and the methodology. Verdict: proceed to the pilot; the confirmatory stages 6D and 6E keep the
  corrected figures.
- **Lead.** The orchestrator lane's pilot manifest was replaced at integration by the reviewed design's pilot
  (150 + 150 iterations, a 30-game solo tournament and no population tournament, a KL monitor at target_kl 10.0
  for calibration, cosine to 1e-4 over 300, lesson decay 0.005, 0.40 h an arm, 1.6 h in all), because the lane's
  150 + 300 shape did not fit the two-machine-hour cap by the benchmark's own arithmetic and the design's KL monitor
  is what sets 6A's levels. The lane's test was adjusted to the new names and estimates.
- **Owner.** The standing research mandate ([RESEARCH_CHARTER.md](RESEARCH_CHARTER.md)): the project is a research
  laboratory; releases serve it; the lead directs a multi-agent team with independent reviews; two machine-hours
  for new pilots until a larger budget is approved; no paid compute; no remote publication beyond what is
  authorised; the 0.11.0 to 0.12.0 history approved for pushing.
- **Owner.** Experiment 6 runs one lever per stage: 6A target-KL, 6B schedules, 6C the promotion reset, 6D their
  interaction, 6E larger rollout batches, each judged on samples consumed and on wall clock, the speedup spent on
  seeds rather than on shorter runs. Five seeds is a starting design, not a guarantee.
- **Owner.** v0.12.1 is a reliability release before the campaign: thread-safe pool creation, stall detection and
  bounded retries, worker lifecycle and parent-death handling, graceful shutdown and cancellation, targeted cleanup
  only, atomic artefacts and completion markers, idempotent resume, incomplete-output detection, golden coverage
  for the trainers and lessons the 0.12.0 baseline lacked, and a decision on orchestration.
- **Lead.** The persistent knowledge base lives under `docs/research/program/` (this folder) rather than at the
  repository root, so the one-page-per-source docs convention and the index stay intact; the file names follow
  the owner's list.
- **Lead.** The 0.12.1 reliability release adds a lightweight manifest-driven orchestrator (YAML manifests,
  subprocess cells, a ledger, a per-cell watchdog) rather than continuing with hand-written launchers, because the
  campaign ahead has dozens of cells per stage and the launchers already needed two resume fixes in experiment 5.
  Consequence: one new dependency, PyYAML, which anaconda ships.
- **Lead.** The audit of the project's history is delegated to five auditors over disjoint eras and sources, one
  synthesizer and one independent critic, with the literature review and the experiment-6 design run alongside,
  because a single reader could not hold five papers, 30 results pages and three briefs at once and the owner asked
  for independent review of the reconstruction.
- **Lead.** The push of 0.11.0 to 0.12.0 went ahead after verifying the remote, the four commits, the four
  annotated tags, the absence of ignored artefacts and personal identifiers in the new files, and the largest file
  (293 KB). Nothing was force-pushed.

## 2026-12-06

- **Owner.** v0.12.0 approved with the formal process (lanes, independent reviewers, scientific validation, a
  16-cell benchmark matrix, a 100-game golden target, a release report before any publication). The speedup
  estimate was reconciled: 3 s off 5.7 s is 2.1×, and the measured figure at that shape was 3.13× once the arena
  work compounded with the pool spawn.
- **Lead.** The golden baseline was recaptured on c640ef0 at integration after the lane worktrees turned out to
  have branched from 15a25df; the one new `noqa` was fixed at integration; the medium findings on pool-creation
  locking, atexit waiting and the `--check` CLI were accepted and listed as debt (now being closed in 0.12.1).

## 2026-11-05

- **Owner.** The criterion's effect-size margin is 0.03 at 60 confirmation games (null 0.072; 7 of 30 then 10 of
  60; power 0.79 at a true rate of 0.20): a curriculum gate certifies "learned something", the final tournament
  certifies "clearly strong". A relative margin is an open design question, moot while the margin touches only
  the top lesson.
- **Owner.** Seed 22 for fifth-seed follow-ups.

## 2026-11-03

- **Owner.** Every results page, paper, claim row and changelog entry goes through a cross-check agent (facts
  against the source CSVs and ledgers, consistent terminology) before it is committed.

## 2026-10-02 to 10-03

- **Owner.** Randomness must never be the reason a lesson is passed: a significance test on the window and a
  confirmation batch on fresh seeds (0.10.1); non-win bars at the voting brain's own measured level (0.10.3); the
  seeds 16, 19, 20, 21 for experiment 5.
- **Owner (via an analyst's note).** Report attempts, confirmations and expected lucky passes per lesson; move to
  alpha-spending or anytime-valid confirmation; treat the promotion gate and the hypothesis test as different
  things (regime C, an effect-size target); do not shorten the frontier.
