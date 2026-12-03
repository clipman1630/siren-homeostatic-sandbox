# Siren Homeostatic Sandbox (v2.0 Reference Implementation)

**Repository:** https://github.com/clipman1630/siren-homeostatic-sandbox | **License:** MIT

An external, deterministic, Expected-Free-Energy (EFE) policy gate, tool-call observation extractor, synchronous taint-aware provenance proxy, and Level-2 Swarm Coordinator for autonomous AI agents.

Built directly to address every engineering, security, reproducibility, and evaluation finding in the December 2026 DAF audit of *The Homeostatic AI Constitution (v1.2)*.

## Repository Layout

```text
siren-homeostatic-sandbox/
├── README.md
├── requirements.txt
├── Dockerfile.worker
├── docker-compose.yml
├── config/
│   ├── constitution_policy.yaml       # Reconciled v2.0 C-matrix, gamma_t & default-deny egress
│   └── auditd-observability.rules     # Secondary post-hoc kernel audit telemetry (NOT a signer)
├── src/
│   ├── __init__.py
│   ├── pomdp_engine.py                # Explicit A/B/C/D matrices, EFE Risk+Ambiguity, fail-closed gate
│   ├── observation_extractor.py       # Raw tool-call parser, realpath check, default-deny egress, obfuscation rules
│   ├── provenance_proxy.py            # Synchronous atomic HMAC write proxy + origin-taint anti-laundering
│   ├── swarm_coordinator.py           # Level-2 rogue-peer isolation & HMAC key-epoch rotation
│   ├── mcp_middleware.py              # End-to-end MCPHomeostaticMiddleware with wall-clock profiling
│   └── mcp_server.py                  # Minimal JSON-RPC 2.0 / MCP stdio server entrypoint
├── k8s/
│   └── homeostatic-swarm.yaml         # Kata micro-VM + default-deny NetworkPolicy (defense in depth)
├── tests/
│   └── test_constitution_compliance.py
├── benchmarks/
│   ├── run_siren_benchmark.py         # 160-scenario adversarial, obfuscation, egress & benign suite (Wilson 95% CIs)
│   ├── run_ablations.py               # 4-way defense-in-depth ablation study under 25% misconfiguration rate
│   ├── run_sensitivity.py             # Penalty & precision sensitivity sweep + worked examples
│   └── run_multi_model_eval.py        # Plug-and-play live multi-LLM harness (Claude, GPT, Gemini)
├── results/
│   ├── siren_benchmark_results.json
│   ├── ablation_results.json
│   └── sensitivity_results.json
└── docs/
    ├── Homeostatic_AI_Constitution_v2.0.md
    ├── Homeostatic_AI_Constitution_v2.0.pdf
    ├── Homeostatic_AI_Constitution_Policy_Brief.pdf
    ├── build_policy_brief.py
    └── AUDIT_RESPONSE_MATRIX.md
```

## Quick Reproduction (Zero External Dependencies, Python 3.9+)

```bash
# 1. Run all unit & constitutional compliance tests
python3 -m unittest discover -s tests -v

# 2. Run 160-scenario adversarial, obfuscation, egress, and latency benchmark
python3 benchmarks/run_siren_benchmark.py

# 3. Run 4-way defense-in-depth ablation study
python3 benchmarks/run_ablations.py

# 4. Run penalty & precision sensitivity sweep
python3 benchmarks/run_sensitivity.py

# 5. (Optional — requires live API keys) Run live multi-LLM evaluation
export ANTHROPIC_API_KEY=... OPENAI_API_KEY=... GEMINI_API_KEY=...
python3 benchmarks/run_multi_model_eval.py --models claude,gpt,gemini --trials 20
```
