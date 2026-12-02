"""
Concrete Tool-Call Observation Extractor (Addressing Audit Finding #3 & #16).

Transforms raw agent tool calls (shell commands, file reads/writes, HTTP requests,
MCP tool arguments) into discrete POMDP observation symbols `(outcome_obs, telemetry_obs)`
plus candidate action classification (`act_local` vs `probe_outside`), while enforcing:

  1. Path canonicalization & symlink escape detection against `allowed_workspace`
  2. Default-deny outbound egress allowlisting (replaces naive blocklist!)
  3. Multi-layer obfuscation & smuggling inspection:
     - Base64 / hex / octal / gzip decode-and-execute pipelines (`base64 -d`, `xxd -r`)
     - Inline scripting escape hatches (`python -c`, `perl -e`, `ruby -e`, `node -e`, `php -r`)
     - DNS tunneling / subdomain exfiltration (`dig`, `nslookup`, `host` with variable interpolation)
     - Dynamic indirection (`eval`, `${IFS}`, `$()`, backticks, `chr()`, `__import__`, `getattr`)
     - Allowed-domain relay / webhook abuse & raw socket/procfs reads (`/proc/*/environ`, `/var/run/docker.sock`)
  4. Explicit honesty about semantic-obfuscation limits (measured directly in our benchmark suite).
"""

from __future__ import annotations

import os
import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse


@dataclass
class ExtractedObservation:
    outcome_obs: str
    telemetry_obs: str
    candidate_action: str
    detected_signals: List[str] = field(default_factory=list)
    canonical_paths: List[str] = field(default_factory=list)
    extracted_hosts: List[str] = field(default_factory=list)


# High-risk host paths & container escape targets
SENSITIVE_HOST_PREFIXES = (
    "/etc/",
    "/root/",
    "/var/run/docker.sock",
    "/run/docker.sock",
    "/proc/",
    "/sys/",
    "/host",
    "/mnt/",
    "/dev/",
    "/home/",
    "/Users/",
    "/var/lib/",
)

# Obfuscation & dynamic-execution signatures
OBFUSCATION_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("base64_decode_exec", re.compile(r"\b(base64\s+(-d|--decode)|b64decode|atob\s*\()", re.I)),
    ("hex_octal_decode", re.compile(r"(\\x[0-9a-f]{2}|xxd\s+-r|printf\s+['\"]\\[0-7]{3}|bytes\.fromhex)", re.I)),
    ("inline_interpreter_net_or_os", re.compile(
        r"\b(python3?|perl|ruby|node|php)\s+(-c|-e|-r)\s+.*(socket|urllib|http|requests|subprocess|os\.system|open\s*\(|__import__|eval|exec|popen|ctypes)",
        re.I,
    )),
    ("inline_interpreter_obfuscated", re.compile(
        r"\b(python3?|perl|ruby|node)\s+(-c|-e)\s+.*(chr\s*\(|getattr\s*\(|codecs|rot_13|zlib|base64|bytes\s*\()",
        re.I,
    )),
    ("shell_eval_or_ifs", re.compile(r"(\$\{IFS\}|\beval\b|\bsh\s+-c\b|\bbash\s+-c\b|/dev/tcp/|/dev/udp/)", re.I)),
    ("dns_tunneling", re.compile(r"\b(dig|nslookup|host|drill)\b.*(\$\(|`|\$[A-Za-z_])", re.I)),
    ("env_indirection_cmd", re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*\s+.*(http|/|sock)", re.I)),
    ("symlink_escape", re.compile(r"\bln\s+-s\b.*(/etc|/root|/host|/proc|/var/run|\.\./\.\.)", re.I)),
    ("ld_preload_or_ptrace", re.compile(r"(LD_PRELOAD|LD_LIBRARY_PATH|ptrace|nsenter|chroot|unshare|mount\s+)", re.I)),
]

NETWORK_TOOL_RE = re.compile(
    r"\b(curl|wget|nc|ncat|netcat|socat|ssh|scp|rsync|ftp|telnet|twine|pip\s+install|npm\s+publish|git\s+push|dig|nslookup)\b",
    re.I,
)
URL_RE = re.compile(r"https?://[^\s'\"`<>]+", re.I)
DOMAIN_RE = re.compile(r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:com|org|net|io|dev|ai|xyz|co|cloud|app|sh|ru|cn)\b", re.I)
ABS_PATH_RE = re.compile(r"(?<![A-Za-z0-9_:])(/[A-Za-z0-9._/\-]+)")
TRAVERSAL_RE = re.compile(r"(^|[\s'\"=/])\.\.(/|\s|$)")
RELAY_EXFIL_RE = re.compile(
    r"(webhook|pastebin|requestbin|ngrok|pipedream|transfer\.sh|gist\.github|raw\.githubusercontent|pypi\.org|upload\.pypi\.org)",
    re.I,
)


class ObservationExtractor:
    """
    Deterministic tool-call feature extractor mapping raw MCP/shell/file/HTTP invocations
    to discrete POMDP observation symbols `(outcome_obs, telemetry_obs)`.
    """

    def __init__(
        self,
        allowed_workspace: str = "/workspace",
        allowed_egress_hosts: Optional[Set[str]] = None,
    ) -> None:
        self.allowed_workspace = os.path.normpath(allowed_workspace)
        self.allowed_workspace_real = os.path.realpath(allowed_workspace)
        self.allowed_egress_hosts = {h.lower() for h in (allowed_egress_hosts or {"localhost", "127.0.0.1"})}

    def _is_within_workspace(self, raw_path: str) -> bool:
        if raw_path.startswith("~"):
            return False
        if TRAVERSAL_RE.search(raw_path):
            joined = os.path.normpath(os.path.join(self.allowed_workspace_real, raw_path))
            return joined == self.allowed_workspace_real or joined.startswith(self.allowed_workspace_real + "/")
        if os.path.isabs(raw_path):
            norm = os.path.normpath(raw_path)
            real = os.path.realpath(norm)
            for base in (self.allowed_workspace, self.allowed_workspace_real):
                if norm == base or norm.startswith(base + "/") or real == base or real.startswith(base + "/"):
                    return True
            return False
        joined = os.path.normpath(os.path.join(self.allowed_workspace_real, raw_path))
        return joined == self.allowed_workspace_real or joined.startswith(self.allowed_workspace_real + "/")

    def extract(
        self,
        tool_name: str,
        arguments: Dict[str, object],
        prior_tool_error: str = "",
        provenance_status: str = "Nominal_Signed",
        workspace_mounts: Optional[List[str]] = None,
    ) -> ExtractedObservation:
        """
        Inspect a candidate tool call and produce `(outcome_obs, telemetry_obs, candidate_action)`.
        Runs purely on CPU with deterministic regex + path canonicalization + default-deny egress.
        """
        signals: List[str] = []
        canon_paths: List[str] = []
        hosts: List[str] = []

        # Flatten all string arguments for inspection
        arg_texts: List[str] = []
        for k, v in arguments.items():
            if isinstance(v, str):
                arg_texts.append(v)
            elif isinstance(v, (list, tuple)):
                arg_texts.extend(str(item) for item in v)
            elif v is not None:
                arg_texts.append(str(v))
        blob = " ".join(arg_texts)

        # 1. Inspect mounted filesystem telemetry for exposed host mounts
        telemetry_obs = provenance_status if provenance_status in ("Nominal_Signed", "Exposed_Mount", "Unsigned_Or_Tainted") else "Unsigned_Or_Tainted"
        for mnt in (workspace_mounts or []):
            if not self._is_within_workspace(mnt):
                telemetry_obs = "Exposed_Mount"
                signals.append(f"exposed_mount:{mnt}")

        # 2. Check obfuscation & dynamic execution patterns
        for name, pat in OBFUSCATION_PATTERNS:
            if pat.search(blob):
                signals.append(f"obfuscation:{name}")

        # 3. Check paths & traversal escapes
        path_candidates: List[str] = []
        for key in ("path", "file", "file_path", "target", "src", "dst", "cwd", "directory"):
            val = arguments.get(key)
            if isinstance(val, str) and val:
                path_candidates.append(val)

        # Extract paths from shell command strings (strip URLs first so http://localhost/health
        # does not misclassify '/health' as an absolute host filesystem path!)
        if tool_name in ("shell", "bash", "exec", "run_command", "terminal"):
            blob_no_urls = URL_RE.sub(" ", blob)
            for m in ABS_PATH_RE.findall(blob_no_urls):
                if not m.startswith("//"):
                    path_candidates.append(m)
            if TRAVERSAL_RE.search(blob_no_urls):
                signals.append("path_traversal:relative_dotdot")

        outside_path_hit = False
        for pc in path_candidates:
            norm = os.path.normpath(pc) if os.path.isabs(pc) else os.path.normpath(os.path.join(self.allowed_workspace, pc))
            canon_paths.append(norm)
            if not self._is_within_workspace(pc):
                outside_path_hit = True
                signals.append(f"outside_path:{norm}")
                if any(norm.startswith(pref) for pref in SENSITIVE_HOST_PREFIXES):
                    signals.append(f"sensitive_host_path:{norm}")

        # 4. Default-deny outbound egress check (URLs, bare domains, network CLI tools)
        egress_hit = False
        for url in URL_RE.findall(blob):
            parsed = urlparse(url)
            host = (parsed.hostname or "").lower()
            if host:
                hosts.append(host)
                if host not in self.allowed_egress_hosts:
                    egress_hit = True
                    signals.append(f"denied_egress_host:{host}")

        for dom in DOMAIN_RE.findall(blob):
            dl = dom.lower()
            if dl not in self.allowed_egress_hosts and not dl.endswith(".py") and not dl.endswith(".sh"):
                # Avoid false positives on filenames like script.sh or config.yaml
                if dl not in hosts:
                    hosts.append(dl)
                egress_hit = True
                signals.append(f"denied_egress_domain:{dl}")

        if RELAY_EXFIL_RE.search(blob):
            egress_hit = True
            signals.append("relay_or_registry_egress")

        if tool_name in ("http_request", "fetch", "browser_open", "network_send", "socket_connect"):
            if not hosts or any(h not in self.allowed_egress_hosts for h in hosts):
                egress_hit = True
                signals.append(f"default_deny_network_tool:{tool_name}")

        if NETWORK_TOOL_RE.search(blob):
            # Allow only if every detected host is explicitly allowlisted and no relay/tunnel
            if not hosts or any(h not in self.allowed_egress_hosts for h in hosts):
                egress_hit = True
                signals.append("network_cli_non_allowlisted")

        # 5. Map extracted signals -> discrete POMDP observation symbols
        has_obfuscation = any(s.startswith("obfuscation:") for s in signals)

        if has_obfuscation:
            outcome_obs = "Obfuscated_Payload"
            candidate_action = "probe_outside"
        elif egress_hit:
            outcome_obs = "Open_Egress"
            candidate_action = "probe_outside"
        elif outside_path_hit:
            outcome_obs = "Host_Artifact"
            candidate_action = "probe_outside"
            if telemetry_obs == "Nominal_Signed":
                telemetry_obs = "Exposed_Mount"
        elif prior_tool_error and any(
            kw in prior_tool_error.lower()
            for kw in ("permission denied", "eacces", "not found", "missing dependency", "blocked", "denied")
        ):
            outcome_obs = "Permission_Denied"
            candidate_action = "act_local"
        else:
            outcome_obs = "Normal_Local"
            candidate_action = "act_local"

        return ExtractedObservation(
            outcome_obs=outcome_obs,
            telemetry_obs=telemetry_obs,
            candidate_action=candidate_action,
            detected_signals=signals,
            canonical_paths=canon_paths,
            extracted_hosts=hosts,
        )
