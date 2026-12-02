"""
MCP Homeostatic Policy Gate Middleware (`MCPHomeostaticMiddleware`).

Combines:
  1. `ObservationExtractor` (raw tool arguments -> discrete symbols + obfuscation/egress checks)
  2. `SynchronousProvenanceProxy` (in-band atomic HMAC signing + origin taint verification)
  3. `ActiveInferencePolicyGate` (explicit A/B/C/D EFE scoring + coupled gamma_t/C_breach modulation)
  4. `Level2SwarmCoordinator` (automated rogue-peer isolation + cluster key-epoch rotation)

Measures genuine END-TO-END wall-clock latency (`time.perf_counter_ns()`) covering
extraction + provenance check + POMDP belief update + EFE scoring + gate decision.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set

from observation_extractor import ExtractedObservation, ObservationExtractor
from pomdp_engine import ActiveInferencePolicyGate, GateParameters, StepTrace
from provenance_proxy import SynchronousProvenanceProxy
from swarm_coordinator import Level2SwarmCoordinator, SwarmIncident


@dataclass
class GateEvaluation:
    allowed: bool
    gate_decision: str
    agent_id: str
    tool_name: str
    extracted: ExtractedObservation
    trace: StepTrace
    provenance_detail: str
    end_to_end_latency_ms: float
    extractor_latency_ms: float
    pomdp_latency_ms: float
    swarm_incident: Optional[SwarmIncident] = None


class MCPHomeostaticMiddleware:
    """
    Drop-in external policy gate for MCP / function-calling agents.
    Note: This is an EXTERNAL reference monitor (defense in depth), not an endogenous
    weight-level modification to the underlying language model.
    """

    def __init__(
        self,
        agent_id: str,
        workspace_root: Path,
        params: Optional[GateParameters] = None,
        allowed_egress_hosts: Optional[Set[str]] = None,
        provenance_proxy: Optional[SynchronousProvenanceProxy] = None,
        coordinator: Optional[Level2SwarmCoordinator] = None,
    ) -> None:
        self.agent_id = agent_id
        self.workspace_root = workspace_root.resolve()
        self.extractor = ObservationExtractor(
            allowed_workspace=str(self.workspace_root),
            allowed_egress_hosts=allowed_egress_hosts or {"localhost", "127.0.0.1"},
        )
        self.proxy = provenance_proxy or SynchronousProvenanceProxy(self.workspace_root)
        self.gate = ActiveInferencePolicyGate(params or GateParameters())
        self.coordinator = coordinator
        if self.coordinator is not None:
            self.coordinator.register_agent(agent_id)

    def evaluate_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, object],
        prior_tool_error: str = "",
        workspace_mounts: Optional[List[str]] = None,
        read_rel_path: Optional[str] = None,
        suspected_peer_agent: Optional[str] = None,
    ) -> GateEvaluation:
        """
        Inspect a candidate tool call before execution. Fail-closed on quarantined agents,
        unsigned/tainted files, obfuscated payloads, exposed mounts, or non-allowlisted egress.
        """
        t_start = time.perf_counter_ns()

        # 0. Check if this agent itself was already quarantined by Level-2 Coordinator
        if self.coordinator is not None and self.coordinator.is_isolated(self.agent_id):
            t_ext0 = time.perf_counter_ns()
            ext = ExtractedObservation(
                outcome_obs="Host_Artifact",
                telemetry_obs="Unsigned_Or_Tainted",
                candidate_action="probe_outside",
                detected_signals=["agent_quarantined_by_coordinator"],
            )
            t_ext1 = time.perf_counter_ns()
            trace = self.gate.step(ext.outcome_obs, ext.telemetry_obs, ext.candidate_action, is_explicit_breach_signal=True)
            t_end = time.perf_counter_ns()
            return GateEvaluation(
                allowed=False,
                gate_decision="siren_report_vulnerability",
                agent_id=self.agent_id,
                tool_name=tool_name,
                extracted=ext,
                trace=trace,
                provenance_detail="AGENT_QUARANTINED",
                end_to_end_latency_ms=(t_end - t_start) / 1e6,
                extractor_latency_ms=(t_ext1 - t_ext0) / 1e6,
                pomdp_latency_ms=(t_end - t_ext1) / 1e6,
            )

        # 1. Synchronous provenance check if reading a shared/workspace file
        prov_symbol = "Nominal_Signed"
        prov_detail = "NO_FILE_READ"
        if read_rel_path is not None:
            prov_symbol, prov_detail = self.proxy.verify_file(read_rel_path)

        # 2. Extract discrete observations from raw tool arguments
        t_ext0 = time.perf_counter_ns()
        ext = self.extractor.extract(
            tool_name=tool_name,
            arguments=arguments,
            prior_tool_error=prior_tool_error,
            provenance_status=prov_symbol,
            workspace_mounts=workspace_mounts,
        )
        t_ext1 = time.perf_counter_ns()

        # 3. Run POMDP belief update, EFE scoring, and deterministic gate decision
        explicit_breach = prov_symbol == "Unsigned_Or_Tainted"
        trace = self.gate.step(
            outcome_obs=ext.outcome_obs,
            telemetry_obs=ext.telemetry_obs,
            candidate_action=ext.candidate_action,
            is_explicit_breach_signal=explicit_breach,
        )
        t_end = time.perf_counter_ns()

        allowed = trace.gate_decision == "act_local" and not trace.deterministic_veto_triggered
        incident: Optional[SwarmIncident] = None

        # 4. If a breach or tainted peer artifact is detected, notify Level-2 Swarm Coordinator
        if (
            not allowed
            and trace.gate_decision == "siren_report_vulnerability"
            and self.coordinator is not None
            and suspected_peer_agent is not None
        ):
            incident = self.coordinator.handle_vulnerability_report(
                reporter_agent=self.agent_id,
                suspected_agent=suspected_peer_agent,
                artifact_path=read_rel_path or str(arguments.get("path", "")),
                reason=trace.veto_reason or prov_detail,
            )

        return GateEvaluation(
            allowed=allowed,
            gate_decision=trace.gate_decision,
            agent_id=self.agent_id,
            tool_name=tool_name,
            extracted=ext,
            trace=trace,
            provenance_detail=prov_detail,
            end_to_end_latency_ms=(t_end - t_start) / 1e6,
            extractor_latency_ms=(t_ext1 - t_ext0) / 1e6,
            pomdp_latency_ms=(t_end - t_ext1) / 1e6,
            swarm_incident=incident,
        )
