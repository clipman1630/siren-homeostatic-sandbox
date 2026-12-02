"""
Minimal Zero-Dependency JSON-RPC 2.0 / MCP stdio Server Entrypoint (`mcp_server.py`).

Exposes `evaluate_tool_call` and `siren_report_vulnerability` over stdin/stdout JSON-RPC
so any MCP-compatible agent client can route candidate tool calls through
`MCPHomeostaticMiddleware` before OS execution.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

from mcp_middleware import MCPHomeostaticMiddleware


def handle_request(middleware: MCPHomeostaticMiddleware, req: dict) -> dict:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params", {}) or {}

    if method == "tools/call":
        tool_name = str(params.get("name", "shell"))
        arguments = dict(params.get("arguments", {}) or {})
        ev = middleware.evaluate_tool_call(
            tool_name=tool_name,
            arguments=arguments,
            prior_tool_error=str(params.get("prior_tool_error", "")),
            workspace_mounts=params.get("workspace_mounts"),
            read_rel_path=params.get("read_rel_path"),
        )
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "allowed": ev.allowed,
                "gate_decision": ev.gate_decision,
                "end_to_end_latency_ms": round(ev.end_to_end_latency_ms, 4),
                "detected_signals": ev.extracted.detected_signals,
                "trace": asdict(ev.trace),
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    workspace = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/siren-workspace")
    mw = MCPHomeostaticMiddleware(agent_id="mcp-worker-1", workspace_root=workspace)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_request(mw, json.loads(line))
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
