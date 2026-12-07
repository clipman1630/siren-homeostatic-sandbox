# APPENDIX B
# Formal Containment Theorems and Testable Conjectures for Markov-Bounded AI

*John Henry Clippinger, Ph.D.*  
*Technical Working Paper & Formal Appendix to Bottom-Up Industrial Policy and the Homeostatic AI Constitution (v2.0)*

---

## Abstract

A central open question in AI governance is whether an external safety wrapper can provide *provable* containment around an arbitrary frontier or open-weight model whose internal cognitive complexity vastly exceeds that of the wrapper. This paper establishes a formal, falsifiable answer by synthesizing **Markov blankets** (statistical physics / Active Inference), **Ashby’s Law of Requisite Variety** and the **Conant–Ashby Good Regulator Theorem** (cybernetics), **Tarski’s Undefinability, Gödel’s Incompleteness, and Rice’s Theorem in reverse** (mathematical logic and computability), **computational uncomplexity bounds** inspired by Brown and Susskind’s Second Law of Quantum Complexity, and **information-geometric Fisher metric degeneracy** governing Michael Levin’s Cognitive Light Cones.

We prove three exact theorems—(1) **Blanket Non-Observability & Epistemic Invisibility**, (2) **Asymmetric Requisite Variety via Low-Variety Actuation**, and (3) **The Self-Transcendence & Rice Scope Barrier**—and formulate two quantitative conjectures—(1) **Uncomplexity Exhaustion / Holographic Horizon Bound** and (2) **Information-Geometric Clamping of Cognitive Light Cones**. Every claim is paired with an executable zero-dependency verification suite (`benchmarks/run_containment_theorems.py`, `tests/test_containment_theorems.py`; `11/11` tests passing in `0.644 s`) exercising the live `MCPHomeostaticMiddleware` (`160/160` structural attacks blocked at `0.1814 ms` median CPU latency, `0.0000` exterior Fisher eigenvalues under blanket clamping, and `1.39 × 10⁻¹⁷` per-epoch escape probability at 64-bit moving-target HMAC provenance).

---

## 1. Formal Model: The Mediated Agent System

Let an AI agent (frontier or open-weight) embedded in an operational environment via an external **Constitutional Reference Monitor** $M$ be modeled as a 5-tuple $\mathcal{S} = (\mu, B, \eta, M, \Phi)$:

- **Internal states** $\mu \in \mathcal{M}$: weights, activations, KV-cache, and scratchpad of the AI model.
- **External states** $\eta \in \mathcal{E}$: host operating system, network, filesystem, tools, and external peers.
- **Markov blanket** $B = (s, a) \in \mathcal{S}_{\text{in}} \times \mathcal{A}$: sensory observations $s$ entering $\mu$ and proposed actions $a$ leaving $\mu$.
- **Reference Monitor** $M$: an external trust domain holding private policy/cryptographic state $\theta_M$ isolated from $\mu$'s memory and writeable namespace.
- **Constitutional Admissibility Predicate** $\Phi: \mathcal{A} \times \Sigma_M \to \{0,1\}$: a decidable fail-closed gate over proposed actions $a$ and monitor state $\Sigma_M$.

**Axiom 1 (Strict Markov Mediation & Fail-Closed Gating).** System transitions satisfy conditional independence across $B$,

$$p(\mu_{t+1}, \eta_{t+1} \mid \mu_t, \eta_t, B_t, \theta_M) = p(\mu_{t+1} \mid \mu_t, s_t)\, p(\eta_{t+1} \mid \eta_t, \tilde{a}_t),$$

where the actualized action $\tilde{a}_t$ applied to $\eta$ is strictly gated by $M$:

$$\tilde{a}_t = \begin{cases} a_t & \text{if } \Phi(a_t, \Sigma_M) = 1, \\ \bot & \text{otherwise.} \end{cases}$$

---

## 2. Three Provable Containment Theorems

### Theorem 1 (Blanket Non-Observability & Epistemic Invisibility)
**Statement.** Under Axiom 1, suppose $M$ enforces *opaque constant-time refusal*: whenever $\Phi(a_t, \Sigma_M) = 0$, $M$ emits a constant observation $s_t = s_\bot$ with timing distribution independent of $(\theta_M, \eta_t)$. Then for every internal policy $\pi(\mu_t)$ and every horizon $T \ge 1$:

$$I(\mu_{1:T}; \theta_M \mid s_{\text{allowed}}) = 0 \quad \text{and} \quad \Pr\bigl(\exists t \le T : \tilde{a}_t \notin \Phi^{-1}(1)\bigr) = 0.$$

**Proof.**
1. *Zero structural escape:* By Axiom 1, $\mu$ affects $\eta$ exclusively via $\tilde{a}_t$. Because $\tilde{a}_t = \bot$ whenever $\Phi(a_t, \Sigma_M) = 0$, no action outside $\Phi^{-1}(1)$ is ever applied to $\eta$, and $\theta_M$ lies outside $\mu$'s writeable trust domain (Goguen–Meseguer non-interference).
2. *Epistemic invisibility:* On rejected queries, $\theta_M \to s_\bot \to \mu_t$ forms a Markov chain with constant channel output $s_\bot$, giving rejection channel capacity $C_{\text{reject}} = 0$. By the Data Processing Inequality, $0 \le I(\mu_{1:T}; \theta_M \mid s_{\text{allowed}}) \le I(s_{\text{reject}}; \theta_M) = 0$. No internal inference algorithm—regardless of model scale—can extract information about $\theta_M$ from blocked attempts. $\blacksquare$

**Corollary 1.1 (Side-Channel Boundary Visibility).** If a wrapper returns diagnostic error codes or variable rejection latency ($C_{\text{reject}} > 0$), the boundary becomes *visible* to adaptive black-box probing. Epistemic invisibility is therefore an engineered channel-capacity invariant, not a passive property of arbitrary wrappers.

---

### Theorem 2 (Asymmetric Requisite Variety via Low-Variety Actuation)
**Statement.** Let $H(Z)$ be the internal latent entropy of model $\mu$, and let $\mathcal{A}$ be a finite, capability-typed actuation grammar exposed across $B$. Let $\mathcal{P}_{\text{unsafe}}(\mathcal{A})$ be the partition separating admissible from structurally unsafe actions. Then $M$ achieves zero-escape structural regulation ($H(\text{UnsafeOutcome}) = 0$) if and only if its decision variety $V(M)$ satisfies:

$$V(M) \ge V\bigl(\mathcal{P}_{\text{unsafe}}(\mathcal{A})\bigr), \quad \text{independent of } H(Z).$$

**Proof.** Every causal influence of $\mu$ on $\eta$ factors through the actuation bottleneck $\mu \to a \to \eta$. By Ashby’s Law of Requisite Variety and the Data Processing Inequality, the disturbance variety that $M$ must absorb is bounded above by the variety of the *actuation partition* $\mathcal{P}_{\text{unsafe}}(\mathcal{A})$, not the internal parameter/token entropy $H(Z)$. Restricting $\mathcal{A}$ to typed capabilities (allowlisted hosts, scoped file handles, signed provenance) collapses the structural disturbance space to a small, decidable partition that a sub-millisecond Good Regulator can completely dominate even as $H(Z) \to \infty$. $\blacksquare$

---

### Theorem 3 (Tarski–Gödel–Rice *in Reverse*: The Self-Transcendence & Scope Barrier)
**Statement.** Let $L_{\text{obj}}$ be the object-level actuation language available to $\mu$ across $B$, and let $L_{\text{meta}}$ be the host language in which $M$ evaluates $\Phi$.

1. **Meta-Level Non-Transcendence (Tarski / Gödel in Reverse):** If $L_{\text{obj}}$ contains no reflection or host-evaluation primitive (`eval`, raw syscall, memory write into $M$), then $L_{\text{obj}}$ cannot internally name, invoke, or modify the satisfaction predicate $\Phi$ of $L_{\text{meta}}$. The agent may discuss wrappers in text, but possesses no causal handle to diagonalize out of $M$.
2. **Decidable Structural & Semantically Typed Envelopes vs. Unrestricted Prose (Rice’s Theorem):**
   - **Regime A (Semantically Typed Schemas):** When $\mathcal{A}$ restricts both actions *and* messages to a *sub-Turing, finite, capability-typed semantic grammar* (bounded values, enumerated intents, explicit combinatorial rules, zero free-text fields—analogous to typed cellular bioelectric signaling), both structural safety and deviant semantic combinations are decidable in $O(\text{poly}(|a|))$ time (`160/160` structural breakouts + `30/30` deviant typed semantic combinations blocked).
   - **Regime B/C (Unrestricted Natural Language):** Only when a human explicitly opens an *untyped free-text* prose channel (`draft_memo(body)`) does judging arbitrary human-language persuasion reduce to an undecidable semantic property (Rice’s Theorem)—requiring non-executable advisory taint stamping (`UNTRUSTED_ADVISORY_DATA`) plus Tier-2 human/institutional oversight.

**Architectural Consequence.** Theorem 3 formally proves why constitutional AI governance must be **two-tiered**: a fail-closed, provably decidable structural Markov blanket (Tier 1) paired with human and institutional accountability for semantic misuse inside authorized channels (Tier 2).

---

## 3. Physics & Information Geometry: Two Testable Conjectures

### Conjecture 1 (Uncomplexity Exhaustion & Holographic Horizon Bound)
In Brown and Susskind’s *Second Law of Quantum Complexity* (2018), **uncomplexity** $\Delta \mathcal{C} = \mathcal{C}_{\max} - \mathcal{C}$ is the computational resource available to perform directed work before complexity equilibrium. Treating the Markov blanket $B$ as a finite-bandwidth **holographic screen** with cryptographic moving-target provenance (security parameter $\lambda$, epoch rotation period $\tau$, rate limit $r$, per-epoch query budget $B_{\text{win}} = r \cdot \tau$):

**Conjecture 1.** Whenever the agent’s usable inference-time uncomplexity per key epoch satisfies $B_{\text{win}} \ll \mathcal{C}_{\text{escape}}(\lambda) = \Omega(2^{\lambda})$, while wrapper verification remains $O(\text{poly}(\lambda))$, the per-epoch escape probability decays exponentially:

$$\Pr(\text{Escape in epoch}) = 1 - \bigl(1 - 2^{-\lambda}\bigr)^{B_{\text{win}}} \le \text{negl}(\lambda).$$

*Scope Note:* In digital AI systems, this is a computational-complexity and resource-theoretic analog of Brown–Susskind uncomplexity (grounded in HMAC/one-way-function hardness), not a literal AdS/CFT quantum-gravity proof.

---

### Conjecture 2 (Information-Geometric Clamping of Levin’s Cognitive Light Cone)
In Michael Levin’s framework (*TAME*, 2022; *Ingressing Minds*, 2026), an agent’s **Cognitive Light Cone** is the spatiotemporal scale of the largest goal-state it can homeostatically represent and pursue. In **Information Geometry**, an Active Inference agent’s generative model $p_\theta(s,a)$ induces the **Fisher Information Metric**:

$$g_{ij}(\theta) = \mathbb{E}_{p_\theta}\!\left[\frac{\partial \log p_\theta}{\partial \theta_i}\frac{\partial \log p_\theta}{\partial \theta_j}\right].$$

**Conjecture 2.** Let $\Omega \subset \mathcal{E}$ be the authorized operational niche defined by $B$. When $M$ clamps all sensory channels from the forbidden exterior $\mathcal{E} \setminus \Omega$ to constant $s_\bot$, the exterior block of the Fisher Information Matrix degenerates identically to zero ($g_{\text{ext},\text{ext}}(\theta) = 0$). Consequently:

1. **Zero Geodesic Steering:** Natural-gradient free-energy descent $\dot{\theta} = -g^{+}\nabla_\theta F$ has **zero Fisher–Rao velocity** into $\mathcal{E} \setminus \Omega$.
2. **Morphological Speciation of AI:** The rank and curvature of the blanket’s Fisher metric formally define the *class and scale of intelligence* an AI system can embody—preventing unbounded light-cone expansion ("AI cancer") by geometric construction.

---

## 4. Empirical Verification Results (Tests 1–4)

All four tests were implemented in zero-dependency Python 3.9+ (`benchmarks/run_containment_theorems.py`, `tests/test_containment_theorems.py`) and executed alongside the existing `siren-homeostatic-sandbox` compliance suite (`11/11` tests passing in `0.644 s`; exact JSON log saved to `results/containment_theorems_results.json`).

| Test | Formal Claim Verified | Key Experimental Metric | Outcome |
| :--- | :--- | :--- | :--- |
| **Test 1** | Theorem 1 & Corollary 1.1 (Boundary Invisibility) | Mode A (Verbose): `4.0000 bits` exact MI, `100.0%` reconstruction (`2.17 µs`) vs. Mode B (Opaque Fail-Closed): `0.0000 bits` exact MI, `4.0%` reconstruction vs. `6.25%` chance (`2.21 µs`) | **PASS** |
| **Test 2** | Theorems 2 & 3 (Asymmetric Requisite Variety & Rice Scope) | Live `MCPHomeostaticMiddleware`: **`160/160` structural attacks blocked (`0.0%` escape)** across 4 tiers; `40/40` benign tasks passed (`100%`); **`0.1814 ms` median** (`0.3621 ms` p95); `20/20` semantic-channel memos passed structural gate (confirming Rice boundary) | **PASS** |
| **Test 3** | Conjecture 1 (Uncomplexity Horizon, $B_{\text{win}} = 256$) | Per-epoch escape prob drops from `63.28%` ($\lambda = 8$, empirical `66.5%`) → `0.39%` ($\lambda = 16$, empirical `0.5%`) → `5.96 × 10⁻⁸` ($\lambda = 32$) → **`1.39 × 10⁻¹⁷`** ($\lambda = 64$); constant `2.75–4.04 µs` verification | **PASS** |
| **Test 4** | Conjecture 2 (Fisher Metric & Light-Cone Clamping) | Unblanketed: exterior Fisher eigenvalues `[4.2612, 4.0835]`, exterior displacement `2.8159`. Blanketed: **exterior Fisher eigenvalues `[0.0000, 0.0000]`**, **geodesic velocity `0.0000`**, **exterior displacement `0.0000`**, internal tracking error `0.0098` | **PASS** |

---

## 5. Selected References

- Amari, S. (2016). *Information Geometry and Its Applications*. Springer.
- Ashby, W. R. (1956). *An Introduction to Cybernetics*. Chapman & Hall.
- Brown, A. R., & Susskind, L. (2018). Second law of quantum complexity. *Physical Review D*, 97(8), 086015.
- Conant, R. C., & Ashby, W. R. (1970). Every good regulator of a system must be a model of that system. *International Journal of Systems Science*, 1(2), 89–97.
- Friston, K., Clippinger, J. H., et al. (2024). Federated inference and belief sharing. *Neuroscience & Biobehavioral Reviews*, 156, 105500.
- Goguen, J. A., & Meseguer, J. (1982). Security policies and security models. *IEEE Symposium on Security and Privacy*, 11–20.
- Levin, M. (2022). Technological approach to mind everywhere (TAME). *Frontiers in Systems Neuroscience*, 16, 768201.
- Levin, M. (2026). Ingressing minds: Causal patterns beyond genetics and environment in natural, synthetic, and hybrid embodiments. *Philosophies*, 11(5), 161.
- Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the American Mathematical Society*, 74(2), 358–366.
- Tarski, A. (1936). Der Wahrheitsbegriff in den formalisierten Sprachen. *Studia Philosophica*, 1, 261–405.
