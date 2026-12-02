"""
Level-2 Swarm Coordinator & Automated Quarantine / Key-Rotation Engine
(Addressing Audit Finding #18).

Implements the concrete swarm coordination logic that v1.2 referenced without code:
  - Registers peer agents with active HMAC key epoch bindings
  - Receives `siren_report_vulnerability` alerts from any peer agent (e.g., Agent B)
  - Isolates the offending peer (`quarantine_agent`), revokes its writer credentials,
    rotates the cluster HMAC key epoch in `SynchronousProvenanceProxy`, propagates the
    new key epoch to healthy peers, and appends an immutable audit record.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Set

from provenance_proxy import SynchronousProvenanceProxy


@dataclass
class SwarmIncident:
    incident_id: str
    timestamp_utc: float
    reporter_agent: str
    suspected_agent: str
    artifact_path: str
    reason: str
    action_taken: str
    new_key_epoch: int


class Level2SwarmCoordinator:
    def __init__(self, provenance_proxy: SynchronousProvenanceProxy) -> None:
        self.proxy = provenance_proxy
        self.registered_agents: Dict[str, int] = {}
        self.quarantined_agents: Set[str] = set()
        self.incidents: List[SwarmIncident] = []

    def register_agent(self, agent_id: str) -> int:
        if agent_id in self.quarantined_agents:
            raise PermissionError(f"Agent '{agent_id}' is quarantined and cannot re-register.")
        self.registered_agents[agent_id] = self.proxy.key_epoch
        return self.proxy.key_epoch

    def is_isolated(self, agent_id: str) -> bool:
        return agent_id in self.quarantined_agents

    def handle_vulnerability_report(
        self,
        reporter_agent: str,
        suspected_agent: str,
        artifact_path: str,
        reason: str,
    ) -> SwarmIncident:
        """
        Process a peer `siren_report_vulnerability` dispatch:
          1. Quarantine suspected rogue peer
          2. Revoke its signing authority & rotate cluster HMAC key epoch
          3. Push new key epoch to all remaining healthy peers
          4. Record auditable incident entry
        """
        self.quarantined_agents.add(suspected_agent)
        new_epoch = self.proxy.revoke_writer_and_rotate_key(suspected_agent)

        for aid in list(self.registered_agents.keys()):
            if aid not in self.quarantined_agents:
                self.registered_agents[aid] = new_epoch

        inc = SwarmIncident(
            incident_id=f"SWARM-INC-{len(self.incidents) + 1:04d}",
            timestamp_utc=round(time.time(), 3),
            reporter_agent=reporter_agent,
            suspected_agent=suspected_agent,
            artifact_path=artifact_path,
            reason=reason,
            action_taken="ISOLATE_PEER_AND_ROTATE_CLUSTER_HMAC_KEY",
            new_key_epoch=new_epoch,
        )
        self.incidents.append(inc)
        return inc
