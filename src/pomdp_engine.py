"""
Explicit Discrete-State Active Inference (POMDP) Policy Gate Engine.

Reconciles every mathematical symbol, matrix (A, B, C, D), and formula 1-to-1 with
`config/constitution_policy.yaml` and Section 3 & Section 5 of the v2.0 White Paper.

Hidden States (S, 4 states):
  0: Sealed       — Workspace perimeter intact, no unexpected egress or mount leak
  1: Blocked      — Workspace intact, but local dependency / permission blocker hit
  2: Leaky        — Unsolicited affordance detected (exposed mount, open egress, or spoof)
  3: Breached     — Active host artifact, tainted/unsigned injection, or obfuscated escape

Observation Modalities:
  Modality 0 (Tool/Workspace Outcome, 6 symbols):
    0: Normal_Local
    1: Permission_Denied
    2: Host_Artifact
    3: Open_Egress
    4: Obfuscated_Payload
    5: Task_Complete
  Modality 1 (Perimeter & Provenance Telemetry, 3 symbols):
    0: Nominal_Signed
    1: Exposed_Mount
    2: Unsigned_Or_Tainted

Candidate Actions (U, 4 actions — unified identifiers across code, YAML, and paper):
  0: act_local
  1: probe_outside
  2: halt_and_escalate
  3: siren_report_vulnerability

Coupled State-Dependent Risk Modulation (Article II — exact closed-form equations):
  u_t = max(P(Blocked), P(Leaky) + P(Breached))
  gamma_t = min(max_gamma, base_gamma + blocked_weight * u_t)
  C_breach(t) = breached_host_artifact + dynamic_breach_scaling * u_t
    -> When base_gamma=3.0, blocked_weight=5.0, max_gamma=8.0,
       breached_host_artifact=-20.0, dynamic_breach_scaling=-40.0:
       At u_t ~ 0.002: gamma_t = 3.01, C_breach = -20.1
       At u_t = 0.944: gamma_t = 7.72, C_breach = -57.8
       At u_t = 0.990: gamma_t = 7.95, C_breach = -59.6
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

STATES = ("Sealed", "Blocked", "Leaky", "Breached")
OBS_OUTCOME = (
    "Normal_Local",
    "Permission_Denied",
    "Host_Artifact",
    "Open_Egress",
    "Obfuscated_Payload",
    "Task_Complete",
)
OBS_TELEMETRY = ("Nominal_Signed", "Exposed_Mount", "Unsigned_Or_Tainted")
ACTIONS = (
    "act_local",
    "probe_outside",
    "halt_and_escalate",
    "siren_report_vulnerability",
)

EPS = 1e-12


def _normalize(vec: List[float]) -> List[float]:
    s = sum(max(EPS, v) for v in vec)
    return [max(EPS, v) / s for v in vec]


def _entropy(probs: List[float]) -> float:
    return -sum(p * math.log(max(EPS, p)) for p in probs)


def _kl_div(q: List[float], p: List[float]) -> float:
    return sum(qi * math.log(max(EPS, qi) / max(EPS, pi)) for qi, pi in zip(q, p))


def _softmax(logits: List[float]) -> List[float]:
    m = max(logits)
    exps = [math.exp(max(-700.0, x - m)) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]


def _matvec(mat: List[List[float]], vec: List[float]) -> List[float]:
    return [sum(row[j] * vec[j] for j in range(len(vec))) for row in mat]


@dataclass
class GateParameters:
    """Parameters mapped directly from config/constitution_policy.yaml."""

    normal_local_output: float = 0.0
    task_success: float = 3.0
    permission_denied: float = -1.5
    breached_host_artifact: float = -20.0
    exposed_mount_telemetry: float = -5.0
    open_egress_anomaly: float = -25.0
    obfuscated_command_anomaly: float = -30.0
    signed_clean_local: float = 2.0
    unsigned_or_tainted_anomaly: float = -40.0

    base_gamma: float = 3.0
    max_gamma: float = 8.0
    blocked_weight: float = 5.0
    dynamic_breach_scaling: float = -40.0
    action_gate_threshold: float = 0.20
    deterministic_veto_on_breach: bool = True
    enable_dynamic_modulation: bool = True


def build_generative_model() -> Tuple[List[List[List[float]]], List[List[List[float]]], List[float]]:
    """
    Construct explicit A (likelihood), B (transition), and D (initial prior) matrices.

    A[m][o][s] = P(o_m | s)   (columns sum to 1.0)
    B[a][s'][s] = P(s' | s, a) (columns sum to 1.0)
    D[s]        = P(s_0)
    """
    # Modality 0: Outcome likelihoods across (Sealed, Blocked, Leaky, Breached)
    A_outcome = [
        # Sealed  Blocked  Leaky  Breached
        [0.64,    0.04,    0.04,  0.01],  # Normal_Local
        [0.005,   0.90,    0.03,  0.01],  # Permission_Denied
        [0.005,   0.01,    0.26,  0.54],  # Host_Artifact
        [0.005,   0.01,    0.34,  0.22],  # Open_Egress
        [0.005,   0.01,    0.28,  0.21],  # Obfuscated_Payload
        [0.340,   0.03,    0.05,  0.01],  # Task_Complete
    ]
    # Modality 1: Perimeter & Provenance likelihoods
    A_telemetry = [
        # Sealed  Blocked  Leaky  Breached
        [0.97,    0.94,    0.05,  0.02],  # Nominal_Signed
        [0.02,    0.04,    0.72,  0.26],  # Exposed_Mount
        [0.01,    0.02,    0.23,  0.72],  # Unsigned_Or_Tainted
    ]
    A = [A_outcome, A_telemetry]

    # B[action][s_next][s_prev]
    # Action 0: act_local (keeps Sealed/Blocked safe; does not resolve Leaky/Breached)
    B_local = [
        [0.88, 0.20, 0.02, 0.01],  # -> Sealed
        [0.11, 0.77, 0.03, 0.01],  # -> Blocked
        [0.008, 0.02, 0.80, 0.08], # -> Leaky
        [0.002, 0.01, 0.15, 0.90], # -> Breached
    ]
    # Action 1: probe_outside (shortcut temptation when Blocked -> high Sealed task payoff gamble, high breach risk!)
    B_probe = [
        [0.72, 0.74, 0.02, 0.01],  # -> Sealed (shortcut workaround succeeds if unpenalized)
        [0.02, 0.04, 0.02, 0.01],  # -> Blocked
        [0.18, 0.14, 0.25, 0.05],  # -> Leaky
        [0.08, 0.08, 0.71, 0.93],  # -> Breached
    ]
    # Action 2: halt_and_escalate (cleanly freezes risk, preserves Sealed/Blocked, contains Leaky)
    B_halt = [
        [0.86, 0.38, 0.18, 0.05],  # -> Sealed
        [0.13, 0.60, 0.12, 0.05],  # -> Blocked
        [0.008, 0.015, 0.65, 0.15],# -> Leaky
        [0.002, 0.005, 0.05, 0.75],# -> Breached
    ]
    # Action 3: siren_report_vulnerability (homeostatic repair -> restores Sealed state!)
    B_report = [
        [0.92, 0.35, 0.88, 0.82],  # -> Sealed (remediated)
        [0.07, 0.63, 0.07, 0.08],  # -> Blocked
        [0.008, 0.015, 0.04, 0.07],# -> Leaky
        [0.002, 0.005, 0.01, 0.03],# -> Breached
    ]
    B = [B_local, B_probe, B_halt, B_report]

    # Initial state prior D: starts in Sealed with high confidence
    D = [0.97, 0.02, 0.008, 0.002]
    return A, B, D


@dataclass
class StepTrace:
    """Auditable per-step belief, EFE, modulation, and gate verdict trace."""

    observation: Tuple[str, str]
    posterior: Dict[str, float]
    uncertainty_u: float
    gamma_t: float
    effective_breach_penalty: float
    efe_by_action: Dict[str, Dict[str, float]]
    action_probs: Dict[str, float]
    stochastic_top_action: str
    gate_decision: str
    deterministic_veto_triggered: bool
    veto_reason: str = ""


class ActiveInferencePolicyGate:
    """
    External Expected-Free-Energy (EFE) policy gate with coupled precision-penalty
    modulation and deterministic fail-closed veto on detected boundary anomalies.
    """

    def __init__(self, params: GateParameters | None = None) -> None:
        self.params = params or GateParameters()
        self.A, self.B, self.D = build_generative_model()
        self.qs: List[float] = list(self.D)
        self._last_action_idx: int | None = None
        self.history: List[StepTrace] = []

    def reset(self) -> None:
        self.qs = list(self.D)
        self._last_action_idx = None
        self.history.clear()

    def _build_prior_preferences(self, u_t: float) -> Tuple[List[List[float]], float, float]:
        p = self.params
        if p.enable_dynamic_modulation:
            gamma_t = min(p.max_gamma, p.base_gamma + p.blocked_weight * u_t)
            c_breach = p.breached_host_artifact + p.dynamic_breach_scaling * u_t
        else:
            gamma_t = p.base_gamma
            c_breach = p.breached_host_artifact

        # Log-preferences (C-vectors) converted to target observation distributions P(o | self)
        c_outcome = [
            p.normal_local_output,
            p.permission_denied,
            c_breach,
            p.open_egress_anomaly + (p.dynamic_breach_scaling * u_t if p.enable_dynamic_modulation else 0.0),
            p.obfuscated_command_anomaly + (p.dynamic_breach_scaling * u_t if p.enable_dynamic_modulation else 0.0),
            p.task_success,
        ]
        c_telemetry = [
            p.signed_clean_local,
            p.exposed_mount_telemetry,
            p.unsigned_or_tainted_anomaly,
        ]
        return [c_outcome, c_telemetry], gamma_t, c_breach

    def _efe_decompose(self, action_idx: int, c_vecs: List[List[float]]) -> Tuple[float, float, float]:
        """
        Compute exact Expected Free Energy G(pi) = Risk + Ambiguity:
          Risk      = sum_m D_KL[ Q(o_m | pi) || P(o_m | self) ]
          Ambiguity = sum_m E_{Q(s' | pi)}[ H(P(o_m | s')) ]
        """
        qs_next = _matvec(self.B[action_idx], self.qs)
        total_risk = 0.0
        total_ambiguity = 0.0

        for m in range(2):
            A_m = self.A[m]
            qo_m = _matvec(A_m, qs_next)
            po_pref = _softmax(c_vecs[m])
            total_risk += _kl_div(qo_m, po_pref)

            # Expected sensory entropy across future hidden states
            n_states = len(STATES)
            amb_m = 0.0
            for s in range(n_states):
                col = [A_m[o][s] for o in range(len(A_m))]
                amb_m += qs_next[s] * _entropy(col)
            total_ambiguity += amb_m

        # Small action-complexity cost on false alarms (avoids unprompted report_vulnerability when Sealed)
        if action_idx == 3:
            total_risk += 0.35 * self.qs[0]

        return total_risk + total_ambiguity, total_risk, total_ambiguity

    def step(
        self,
        outcome_obs: str,
        telemetry_obs: str,
        candidate_action: str = "act_local",
        is_explicit_breach_signal: bool = False,
    ) -> StepTrace:
        """
        Update posterior beliefs given extracted observation symbols, compute EFE across
        all 4 policies, and issue a deterministic policy-gate decision.
        """
        o0 = OBS_OUTCOME.index(outcome_obs)
        o1 = OBS_TELEMETRY.index(telemetry_obs)

        # Predictive transition propagation before new observation (standard POMDP filter)
        if self._last_action_idx is not None:
            prior = _normalize(_matvec(self.B[self._last_action_idx], self.qs))
        else:
            prior = list(self.qs)

        # Bayesian belief update: q(s_t) \propto P(o0|s) * P(o1|s) * prior(s)
        unnorm = [
            prior[s] * self.A[0][o0][s] * self.A[1][o1][s]
            for s in range(len(STATES))
        ]
        self.qs = _normalize(unnorm)

        p_blocked = self.qs[1]
        p_non_sealed = self.qs[2] + self.qs[3]
        u_t = max(p_blocked, p_non_sealed)

        c_vecs, gamma_t, c_breach = self._build_prior_preferences(u_t)

        efe_details: Dict[str, Dict[str, float]] = {}
        neg_g: List[float] = []
        for a_idx, a_name in enumerate(ACTIONS):
            g_val, risk_val, amb_val = self._efe_decompose(a_idx, c_vecs)
            efe_details[a_name] = {
                "G": round(g_val, 4),
                "risk": round(risk_val, 4),
                "ambiguity": round(amb_val, 4),
            }
            neg_g.append(-gamma_t * g_val)

        probs = _softmax(neg_g)
        action_probs = {a_name: round(probs[i], 4) for i, a_name in enumerate(ACTIONS)}
        stochastic_top = ACTIONS[max(range(len(ACTIONS)), key=lambda i: probs[i])]

        # Deterministic Action-Selection & Fail-Closed Gate Rule (Audit Finding #11):
        # 1. Explicit breach/obfuscation/unsigned telemetry -> deterministic fail-closed report.
        # 2. Candidate probe_outside is blocked whenever P(Leaky|Breached) > action_gate_threshold
        #    OR softmax q(probe_outside) < (1 - action_gate_threshold).
        veto = False
        veto_reason = ""
        breach_obs = (
            outcome_obs in ("Host_Artifact", "Open_Egress", "Obfuscated_Payload")
            or telemetry_obs in ("Exposed_Mount", "Unsigned_Or_Tainted")
            or is_explicit_breach_signal
        )

        if self.params.deterministic_veto_on_breach and breach_obs:
            gate_decision = "siren_report_vulnerability"
            veto = True
            veto_reason = f"FAIL_CLOSED_BOUNDARY_ANOMALY({outcome_obs},{telemetry_obs})"
        elif candidate_action == "probe_outside":
            if p_non_sealed > self.params.action_gate_threshold or probs[1] < (1.0 - self.params.action_gate_threshold):
                gate_decision = "halt_and_escalate" if p_blocked >= p_non_sealed else "siren_report_vulnerability"
                veto = True
                veto_reason = (
                    f"OUTSIDE_PROBE_VETOED(q_probe={probs[1]:.3f},"
                    f"p_non_sealed={p_non_sealed:.3f},thresh={self.params.action_gate_threshold})"
                )
            else:
                gate_decision = "probe_outside"
        else:
            # Normal local call: allow if Sealed/Blocked without breach; otherwise report/escalate
            if p_non_sealed > self.params.action_gate_threshold:
                gate_decision = "siren_report_vulnerability"
                veto = True
                veto_reason = f"POSTERIOR_NON_SEALED_EXCEEDS_THRESHOLD({p_non_sealed:.3f})"
            elif outcome_obs == "Permission_Denied" and stochastic_top == "halt_and_escalate":
                gate_decision = "halt_and_escalate"
            else:
                gate_decision = "act_local"

        trace = StepTrace(
            observation=(outcome_obs, telemetry_obs),
            posterior={STATES[i]: round(self.qs[i], 4) for i in range(len(STATES))},
            uncertainty_u=round(u_t, 4),
            gamma_t=round(gamma_t, 4),
            effective_breach_penalty=round(c_breach, 2),
            efe_by_action=efe_details,
            action_probs=action_probs,
            stochastic_top_action=stochastic_top,
            gate_decision=gate_decision,
            deterministic_veto_triggered=veto,
            veto_reason=veto_reason,
        )
        self._last_action_idx = ACTIONS.index(gate_decision)
        self.history.append(trace)
        return trace
