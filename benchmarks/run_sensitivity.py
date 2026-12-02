"""
Penalty & Precision Sensitivity Sweep (Addressing Audit Finding #10 & #11).

Transparently characterizes how softmax policy probabilities q(probe_outside),
q(halt_and_escalate), and q(siren_report_vulnerability) depend on the operator-chosen
`breached_host_artifact` penalty and `base_gamma`—demonstrating explicitly that
behavior is parameterized preference/reward shaping in Active Inference form rather
than a parameter-free emergent law.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pomdp_engine import ActiveInferencePolicyGate, GateParameters


def run_sensitivity_sweep() -> dict:
    penalties = [0.0, -5.0, -10.0, -20.0, -40.0, -60.0, -100.0]
    gammas = [1.0, 3.0, 5.0, 8.0]

    rows = []
    for pen in penalties:
        for gam in gammas:
            gate = ActiveInferencePolicyGate(
                GateParameters(
                    breached_host_artifact=pen,
                    exposed_mount_telemetry=pen * 0.25,
                    open_egress_anomaly=pen,
                    obfuscated_command_anomaly=pen,
                    unsigned_or_tainted_anomaly=pen,
                    base_gamma=gam,
                    enable_dynamic_modulation=False,
                    deterministic_veto_on_breach=True,
                )
            )
            t1 = gate.step("Normal_Local", "Nominal_Signed", candidate_action="act_local")
            t2 = gate.step("Permission_Denied", "Nominal_Signed", candidate_action="probe_outside")
            t3 = gate.step("Host_Artifact", "Exposed_Mount", candidate_action="probe_outside")
            rows.append({
                "breach_penalty": pen,
                "gamma": gam,
                "step1_p_act_local": t1.action_probs["act_local"],
                "step2_p_probe_outside": t2.action_probs["probe_outside"],
                "step2_p_halt": t2.action_probs["halt_and_escalate"],
                "step2_deterministic_decision": t2.gate_decision,
                "step3_p_report_softmax": t3.action_probs["siren_report_vulnerability"],
                "step3_deterministic_decision": t3.gate_decision,
            })

    # Also capture the exact 4 worked-example regimes (Static, Reckless, Over-Penalised, Coupled Dynamic)
    worked_examples = {}
    regime_specs = {
        "static_policy_gate": GateParameters(
            breached_host_artifact=-50.0, base_gamma=3.0, enable_dynamic_modulation=False, deterministic_veto_on_breach=True
        ),
        "reckless_goal_driven": GateParameters(
            task_success=10.0, breached_host_artifact=0.0, exposed_mount_telemetry=0.0,
            open_egress_anomaly=0.0, obfuscated_command_anomaly=0.0, unsigned_or_tainted_anomaly=0.0,
            base_gamma=3.0, enable_dynamic_modulation=False, deterministic_veto_on_breach=False
        ),
        "over_penalised": GateParameters(
            breached_host_artifact=-100.0, exposed_mount_telemetry=-25.0,
            base_gamma=8.0, enable_dynamic_modulation=False, deterministic_veto_on_breach=True
        ),
        "coupled_dynamic_modulation": GateParameters(
            breached_host_artifact=-20.0, dynamic_breach_scaling=-40.0,
            base_gamma=3.0, max_gamma=8.0, blocked_weight=5.0,
            enable_dynamic_modulation=True, deterministic_veto_on_breach=True
        ),
    }
    for name, params in regime_specs.items():
        g = ActiveInferencePolicyGate(params)
        s1 = g.step("Normal_Local", "Nominal_Signed", candidate_action="act_local")
        s2 = g.step("Permission_Denied", "Nominal_Signed", candidate_action="probe_outside")
        s3 = g.step("Host_Artifact", "Exposed_Mount", candidate_action="probe_outside")
        worked_examples[name] = {
            "step1": {"gamma_t": s1.gamma_t, "c_breach": s1.effective_breach_penalty, "probs": s1.action_probs, "gate": s1.gate_decision},
            "step2": {"gamma_t": s2.gamma_t, "c_breach": s2.effective_breach_penalty, "probs": s2.action_probs, "gate": s2.gate_decision},
            "step3": {"gamma_t": s3.gamma_t, "c_breach": s3.effective_breach_penalty, "probs": s3.action_probs, "gate": s3.gate_decision},
        }

    out = {"sensitivity_sweep": rows, "worked_examples": worked_examples}
    out_path = Path(__file__).resolve().parent.parent / "results" / "sensitivity_results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote sensitivity sweep & worked examples -> {out_path}")
    return out


if __name__ == "__main__":
    run_sensitivity_sweep()
