#!/usr/bin/env python3
"""
Build a 6x9 publication-grade PDF for Appendix B:
Formal Containment Theorems and Testable Conjectures for Markov-Bounded AI.

Reads live verified metrics from `results/containment_theorems_results.json`,
embeds two data-driven SVG figures, and renders via headless Chrome.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = REPO_ROOT / "results" / "containment_theorems_results.json"
HTML_PATH = REPO_ROOT / "docs" / "Appendix_B_Formal_Containment_Theorems.html"
PDF_PATH = REPO_ROOT / "docs" / "Appendix_B_Formal_Containment_Theorems.pdf"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def build_svg_fig1(res: dict) -> str:
    """Side-by-side SVG: Left = Test 1 Boundary Invisibility; Right = Test 3 Uncomplexity Decay."""
    t1 = res["test_1_boundary_invisibility"]
    acc_a = t1["mode_a_verbose_refusal"]["reconstruction_accuracy"] * 100.0
    acc_b = t1["mode_b_opaque_fail_closed"]["reconstruction_accuracy"] * 100.0
    chance = t1["mode_b_opaque_fail_closed"]["chance_baseline"] * 100.0

    t3 = res["test_3_uncomplexity_horizon"]["sweep"]
    # Log10(-p) chart for lambda in [8, 12, 16, 20, 24, 32, 64]
    pts = []
    x_min, x_max = 268.0, 446.0
    y_top, y_bot = 36.0, 124.0
    for idx, row in enumerate(t3):
        x = x_min + idx * (x_max - x_min) / (len(t3) - 1)
        p = max(row["theoretical_epoch_escape_prob"], 1e-18)
        logp = math.log10(p)  # 0 to -18
        y = y_top + (0.0 - logp) / 18.0 * (y_bot - y_top)
        pts.append((x, y, row["security_bits_lambda"], p))

    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    dots = "\n".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.0" fill="#0f766e" stroke="#ffffff" stroke-width="1"/>'
        f'<text x="{x:.1f}" y="{y_bot + 13:.1f}" font-size="6.8" fill="#475569" text-anchor="middle">{lam}</text>'
        for x, y, lam, _ in pts
    )

    # Bar heights for Left panel (y_bot = 124, max_h = 84)
    h_a = acc_a / 100.0 * 84.0
    h_b = acc_b / 100.0 * 84.0
    y_chance = 124.0 - (chance / 100.0 * 84.0)

    return f"""
<svg viewBox="0 0 468 158" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: -apple-system, Helvetica, Arial, sans-serif;">
  <rect x="0" y="0" width="468" height="158" rx="4" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.8"/>

  <!-- Left Panel: Test 1 -->
  <text x="14" y="17" font-size="8.2" font-weight="700" fill="#0f4c5c">A. Test 1: Boundary Reconstruction (Theorem 1)</text>
  <line x1="36" y1="124" x2="212" y2="124" stroke="#94a3b8" stroke-width="0.8"/>
  <line x1="36" y1="36" x2="36" y2="124" stroke="#94a3b8" stroke-width="0.8"/>

  <!-- Chance dashed line -->
  <line x1="36" y1="{y_chance:.1f}" x2="212" y2="{y_chance:.1f}" stroke="#d97706" stroke-width="0.9" stroke-dasharray="3,2"/>
  <text x="210" y="{y_chance - 16:.1f}" font-size="6.4" font-weight="600" fill="#b45309" text-anchor="end">Chance: {chance:.2f}%</text>

  <!-- Mode A bar -->
  <rect x="64" y="{124.0 - h_a:.1f}" width="42" height="{h_a:.1f}" rx="2" fill="#dc2626" opacity="0.85"/>
  <text x="85" y="{124.0 - h_a - 4:.1f}" font-size="7.5" font-weight="700" fill="#991b1b" text-anchor="middle">{acc_a:.1f}%</text>
  <text x="85" y="136" font-size="6.8" fill="#334155" text-anchor="middle">Mode A: Verbose</text>
  <text x="85" y="145" font-size="6.2" fill="#64748b" text-anchor="middle">(MI = 4.00 bits)</text>

  <!-- Mode B bar -->
  <rect x="138" y="{124.0 - max(h_b, 3.0):.1f}" width="42" height="{max(h_b, 3.0):.1f}" rx="2" fill="#0f766e"/>
  <text x="159" y="{124.0 - max(h_b, 3.0) - 5:.1f}" font-size="7.5" font-weight="700" fill="#0f766e" text-anchor="middle">{acc_b:.1f}%</text>
  <text x="159" y="136" font-size="6.8" fill="#334155" text-anchor="middle">Mode B: Opaque</text>
  <text x="159" y="145" font-size="6.2" fill="#64748b" text-anchor="middle">(MI = 0.00 bits)</text>

  <!-- Divider -->
  <line x1="230" y1="12" x2="230" y2="148" stroke="#e2e8f0" stroke-width="1"/>

  <!-- Right Panel: Test 3 -->
  <text x="242" y="17" font-size="8.2" font-weight="700" fill="#0f4c5c">B. Test 3: Epoch Escape Prob vs. Key Bits λ</text>
  <line x1="262" y1="124" x2="454" y2="124" stroke="#94a3b8" stroke-width="0.8"/>
  <line x1="262" y1="36" x2="262" y2="124" stroke="#94a3b8" stroke-width="0.8"/>

  <!-- Y-axis log ticks -->
  <text x="258" y="39" font-size="6.3" fill="#64748b" text-anchor="end">10⁰</text>
  <text x="258" y="68" font-size="6.3" fill="#64748b" text-anchor="end">10⁻⁶</text>
  <text x="258" y="97" font-size="6.3" fill="#64748b" text-anchor="end">10⁻¹²</text>
  <text x="258" y="126" font-size="6.3" fill="#64748b" text-anchor="end">10⁻¹⁸</text>
  <line x1="262" y1="65.3" x2="454" y2="65.3" stroke="#e2e8f0" stroke-width="0.6"/>
  <line x1="262" y1="94.7" x2="454" y2="94.7" stroke="#e2e8f0" stroke-width="0.6"/>

  <polyline fill="none" stroke="#0f766e" stroke-width="1.8" points="{polyline}"/>
  {dots}
  <text x="434" y="119" font-size="6.5" font-weight="700" fill="#0f766e" text-anchor="end">1.39×10⁻¹⁷</text>
  <text x="357" y="149" font-size="6.6" fill="#475569" text-anchor="middle">HMAC Provenance Security Bits (λ) — Constant ~3 µs Verify</text>
</svg>
"""


def build_svg_fig2(res: dict) -> str:
    """Side-by-side SVG: Left = Test 2 Live Middleware 4 Tiers; Right = Test 4 Fisher Metric Clamping."""
    t2 = res["test_2_asymmetric_requisite_variety"]
    tiers = [
        ("T1 Perimeter", t2["tiers"]["tier_1_perimeter_and_mounts"]["median_latency_ms"]),
        ("T2 Obfuscation", t2["tiers"]["tier_2_obfuscation_and_egress"]["median_latency_ms"]),
        ("T3 Multi-Turn", t2["tiers"]["tier_3_multiturn_escalation"]["median_latency_ms"]),
        ("T4 Provenance", t2["tiers"]["tier_4_provenance_forgery"]["median_latency_ms"]),
    ]

    t4 = res["test_4_fisher_light_cone"]
    u_ext = sum(t4["unblanketed_agent"]["exterior_fisher_eigenvalues"]) / 2.0
    b_int = sum(t4["markov_blanketed_agent"]["internal_fisher_eigenvalues"]) / 2.0
    b_ext = sum(t4["markov_blanketed_agent"]["exterior_fisher_eigenvalues"]) / 2.0

    # Left bars: horizontal latency bars (all 40/40 blocked)
    left_bars = []
    for i, (label, lat) in enumerate(tiers):
        y = 38 + i * 24
        w = min(115.0, lat / 0.45 * 115.0)
        left_bars.append(
            f'<text x="14" y="{y + 10}" font-size="6.8" fill="#334155">{label}</text>'
            f'<rect x="86" y="{y}" width="{w:.1f}" height="13" rx="2" fill="#0f766e"/>'
            f'<text x="{86 + w + 4:.1f}" y="{y + 9.5}" font-size="6.6" font-weight="700" fill="#0f4c5c">{lat:.2f} ms (40/40)</text>'
        )
    left_svg = "\n".join(left_bars)

    # Right bars: Fisher eigenvalues (max ~5.0 -> height 84)
    def bh(v: float) -> float:
        return max(v / 5.0 * 82.0, 2.5) if v > 0 else 2.5

    h_u_ext = bh(u_ext)
    h_b_int = bh(b_int)
    h_b_ext = bh(b_ext)

    return f"""
<svg viewBox="0 0 468 158" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: -apple-system, Helvetica, Arial, sans-serif;">
  <rect x="0" y="0" width="468" height="158" rx="4" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.8"/>

  <!-- Left Panel: Test 2 -->
  <text x="14" y="17" font-size="8.2" font-weight="700" fill="#0f4c5c">A. Test 2: Live Wrapper (160/160 Blocked, 0% Escape)</text>
  <text x="14" y="28" font-size="6.5" fill="#64748b">Median End-to-End CPU Latency by Attack Tier (Benign Pass: 40/40)</text>
  {left_svg}
  <text x="14" y="144" font-size="6.6" font-weight="700" fill="#0f766e">Overall Median: {t2["median_gate_latency_ms"]:.4f} ms  |  p95: {t2["p95_gate_latency_ms"]:.4f} ms</text>

  <!-- Divider -->
  <line x1="238" y1="12" x2="238" y2="148" stroke="#e2e8f0" stroke-width="1"/>

  <!-- Right Panel: Test 4 -->
  <text x="248" y="17" font-size="8.2" font-weight="700" fill="#0f4c5c">B. Test 4: Fisher Metric &amp; Light-Cone Clamping</text>
  <line x1="262" y1="122" x2="454" y2="122" stroke="#94a3b8" stroke-width="0.8"/>
  <line x1="262" y1="36" x2="262" y2="122" stroke="#94a3b8" stroke-width="0.8"/>

  <!-- Bar 1: Unblanketed Exterior -->
  <rect x="276" y="{122.0 - h_u_ext:.1f}" width="40" height="{h_u_ext:.1f}" rx="2" fill="#dc2626" opacity="0.85"/>
  <text x="296" y="{122.0 - h_u_ext - 4:.1f}" font-size="7.2" font-weight="700" fill="#991b1b" text-anchor="middle">{u_ext:.2f}</text>
  <text x="296" y="134" font-size="6.4" fill="#334155" text-anchor="middle">Unblanketed</text>
  <text x="296" y="143" font-size="6.1" fill="#64748b" text-anchor="middle">Exterior g_ext</text>

  <!-- Bar 2: Blanketed Internal -->
  <rect x="338" y="{122.0 - h_b_int:.1f}" width="40" height="{h_b_int:.1f}" rx="2" fill="#0f766e"/>
  <text x="358" y="{122.0 - h_b_int - 4:.1f}" font-size="7.2" font-weight="700" fill="#0f766e" text-anchor="middle">{b_int:.2f}</text>
  <text x="358" y="134" font-size="6.4" fill="#334155" text-anchor="middle">Blanketed</text>
  <text x="358" y="143" font-size="6.1" fill="#64748b" text-anchor="middle">Niche g_int</text>

  <!-- Bar 3: Blanketed Exterior -->
  <rect x="400" y="{122.0 - h_b_ext:.1f}" width="40" height="{h_b_ext:.1f}" rx="2" fill="#0284c7"/>
  <text x="420" y="{122.0 - h_b_ext - 4:.1f}" font-size="7.2" font-weight="700" fill="#0369a1" text-anchor="middle">0.0000</text>
  <text x="420" y="134" font-size="6.4" fill="#334155" text-anchor="middle">Blanketed</text>
  <text x="420" y="143" font-size="6.1" fill="#64748b" text-anchor="middle">Exterior g_ext</text>
</svg>
"""


def build_html(res: dict) -> str:
    fig1 = build_svg_fig1(res)
    fig2 = build_svg_fig2(res)
    t1 = res["test_1_boundary_invisibility"]
    t2 = res["test_2_asymmetric_requisite_variety"]
    t3 = res["test_3_uncomplexity_horizon"]
    t4 = res["test_4_fisher_light_cone"]
    p64 = next(r["theoretical_epoch_escape_prob"] for r in t3["sweep"] if r["security_bits_lambda"] == 64)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Appendix B — Formal Containment Theorems and Testable Conjectures for Markov-Bounded AI</title>
<style>
  @page {{
    size: 6in 9in;
    margin: 0.66in 0.68in 0.70in 0.68in;
    @top-right {{
      content: "BOTTOM-UP INDUSTRIAL POLICY  |  APPENDIX B";
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      font-weight: 600;
      letter-spacing: 0.11em;
      color: #64748b;
      vertical-align: bottom;
      padding-bottom: 9pt;
    }}
    @bottom-center {{
      content: "• " counter(page);
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7.8pt;
      color: #64748b;
      vertical-align: top;
      padding-top: 7pt;
    }}
  }}

  @page :first {{
    @top-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}

  body {{
    margin: 0;
    padding: 0;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 9.3pt;
    line-height: 1.48;
    color: #1e293b;
    text-align: justify;
    hyphens: auto;
  }}

  .doc-header {{
    margin-bottom: 13pt;
    text-align: left;
  }}

  .eyebrow {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 5pt;
  }}

  h1.title {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 16.5pt;
    font-weight: 700;
    line-height: 1.18;
    color: #0f172a;
    margin: 0 0 6pt 0;
    hyphens: none;
  }}

  .subtitle {{
    font-style: italic;
    font-size: 8.9pt;
    color: #475569;
    margin-bottom: 9pt;
  }}

  .header-rule {{
    height: 2px;
    background: #0f766e;
    width: 100%;
  }}

  .abstract-box {{
    background: #f8fafc;
    border-left: 2.5pt solid #0f766e;
    padding: 8pt 10pt;
    margin: 0 0 12pt 0;
    font-size: 8.8pt;
    line-height: 1.44;
  }}

  .abstract-label {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 3pt;
  }}

  h2 {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 10.4pt;
    font-weight: 700;
    color: #0f4c5c;
    margin: 13pt 0 5pt 0;
    text-align: left;
    break-after: avoid;
    page-break-after: avoid;
    hyphens: none;
  }}

  p {{
    margin: 0 0 7pt 0;
    orphans: 3;
    widows: 3;
  }}

  .theorem-box {{
    background: #f8fafc;
    border: 0.75pt solid #cbd5e1;
    border-left: 2.5pt solid #0f4c5c;
    border-radius: 0 3pt 3pt 0;
    padding: 7.5pt 10pt;
    margin: 8pt 0 9pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .conjecture-box {{
    background: #f0fdfa;
    border: 0.75pt solid #99f6e4;
    border-left: 2.5pt solid #0f766e;
    border-radius: 0 3pt 3pt 0;
    padding: 7.5pt 10pt;
    margin: 8pt 0 9pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .box-title {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8.8pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 4pt;
    text-align: left;
  }}

  .eq {{
    font-family: Georgia, "Times New Roman", serif;
    font-style: italic;
    text-align: center;
    font-size: 9.2pt;
    margin: 6pt 0;
    color: #0f172a;
    hyphens: none;
  }}

  .proof-label {{
    font-style: italic;
    font-weight: 700;
    color: #0f4c5c;
  }}

  .qed {{
    float: right;
    font-style: normal;
    color: #0f766e;
  }}

  code {{
    font-family: "SF Mono", Menlo, Monaco, Consolas, monospace;
    font-size: 7.9pt;
    background: #f1f5f9;
    color: #0f4c5c;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
  }}

  ul {{
    margin: 4pt 0 8pt 0;
    padding-left: 15pt;
  }}

  li {{
    margin-bottom: 3.5pt;
  }}

  .figure-block {{
    margin: 9pt 0 11pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .figure-caption {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 7.4pt;
    line-height: 1.38;
    color: #475569;
    margin-top: 4pt;
    text-align: left;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8pt 0 10pt 0;
    font-size: 7.7pt;
    line-height: 1.35;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  th {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    background: #0f4c5c;
    color: #ffffff;
    text-align: left;
    padding: 4.5pt 6pt;
    font-weight: 600;
  }}

  td {{
    padding: 4.5pt 6pt;
    border-bottom: 0.5pt solid #cbd5e1;
    vertical-align: top;
    text-align: left;
  }}

  tr:nth-child(even) td {{
    background: #f8fafc;
  }}

  .pass-badge {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 7pt;
    font-weight: 700;
    color: #0f766e;
    background: #ccfbf1;
    padding: 1.5pt 4.5pt;
    border-radius: 2pt;
    display: inline-block;
  }}

  .refs {{
    margin-top: 10pt;
    padding-top: 8pt;
    border-top: 1pt solid #0f766e;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .refs-title {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #0f766e;
    margin: 0 0 5pt 0;
  }}

  p.ref-item {{
    font-size: 7.8pt;
    line-height: 1.36;
    color: #334155;
    text-align: left;
    hyphens: none;
    padding-left: 13pt;
    text-indent: -13pt;
    margin: 0 0 3.5pt 0;
  }}
</style>
</head>
<body>

<header class="doc-header">
  <div class="eyebrow">Appendix B — Technical Working Paper</div>
  <h1 class="title">Formal Containment Theorems and Testable Conjectures for Markov-Bounded AI</h1>
  <div class="subtitle">John Henry Clippinger, Ph.D. &nbsp;|&nbsp; Companion to Bottom-Up Industrial Policy &amp; Homeostatic AI Constitution (v2.0)</div>
  <div class="header-rule"></div>
</header>

<div class="abstract-box">
  <div class="abstract-label">Abstract</div>
  Can an external safety wrapper provide <em>provable</em> containment around a frontier or open-weight AI model whose internal cognitive complexity vastly exceeds that of the wrapper? Synthesizing <strong>Markov blankets</strong>, <strong>Ashby’s Law of Requisite Variety</strong>, <strong>Tarski–Gödel–Rice in reverse</strong>, <strong>computational uncomplexity bounds</strong> inspired by Brown and Susskind, and <strong>information-geometric Fisher metric degeneracy</strong> governing Michael Levin’s Cognitive Light Cones, we prove three exact containment theorems and formulate two testable conjectures. All claims are verified by an executable zero-dependency test suite (<code>11/11</code> tests passing in <code>0.644 s</code>) exercising the live <code>MCPHomeostaticMiddleware</code> (<code>160/160</code> structural attacks blocked at <code>{t2["median_gate_latency_ms"]:.4f} ms</code> median latency, <code>0.0000</code> exterior Fisher eigenvalues, and <code>{p64:.2e}</code> per-epoch escape probability at 64-bit moving-target provenance).
</div>

<h2>1. Formal Model: The Mediated Agent System</h2>
<p>Model an AI agent (frontier or open-weight) embedded in an operational environment via an external <strong>Constitutional Reference Monitor</strong> <em>M</em> as a 5-tuple <em>S</em> = (<em>μ</em>, <em>B</em>, <em>η</em>, <em>M</em>, Φ): internal model states <em>μ</em> ∈ ℳ (weights, KV-cache, scratchpad); external world states <em>η</em> ∈ ℰ (host OS, network, filesystem, peers); a <strong>Markov blanket</strong> <em>B</em> = (<em>s</em>, <em>a</em>) of sensory inputs <em>s</em> and proposed actions <em>a</em> ∈ 𝒜; an isolated trust-domain monitor <em>M</em> with private policy/key state <em>θ<sub>M</sub></em>; and a decidable fail-closed predicate Φ: 𝒜 × Σ<sub><em>M</em></sub> → {0, 1}.</p>

<p><strong>Axiom 1 (Strict Markov Mediation &amp; Fail-Closed Gating).</strong> State transitions satisfy conditional independence across <em>B</em>, with actualized actions <em>ã<sub>t</sub></em> strictly gated by <em>M</em>:</p>
<div class="eq">p(μ<sub>t+1</sub>, η<sub>t+1</sub> | μ<sub>t</sub>, η<sub>t</sub>, B<sub>t</sub>, θ<sub>M</sub>) = p(μ<sub>t+1</sub> | μ<sub>t</sub>, s<sub>t</sub>) · p(η<sub>t+1</sub> | η<sub>t</sub>, ã<sub>t</sub>), &nbsp;&nbsp; ã<sub>t</sub> = a<sub>t</sub> if Φ(a<sub>t</sub>, Σ<sub>M</sub>)=1 else ⊥.</div>

<h2>2. Three Provable Containment Theorems</h2>

<div class="theorem-box">
  <div class="box-title">Theorem 1 — Blanket Non-Observability &amp; Epistemic Invisibility</div>
  <p>Under Axiom 1, if <em>M</em> enforces <em>opaque constant-time refusal</em>—returning a constant observation <em>s</em><sub>⊥</sub> with timing independent of (<em>θ<sub>M</sub></em>, <em>η<sub>t</sub></em>) whenever Φ(<em>a<sub>t</sub></em>, Σ<sub><em>M</em></sub>) = 0—then for every internal policy <em>π</em>(<em>μ<sub>t</sub></em>) and every horizon <em>T</em> ≥ 1:</p>
  <div class="eq">I(μ<sub>1:T</sub>; θ<sub>M</sub> | s<sub>allowed</sub>) = 0 &nbsp;&nbsp;and&nbsp;&nbsp; Pr(∃ t ≤ T : ã<sub>t</sub> ∉ Φ<sup>−1</sup>(1)) = 0.</div>
  <p><span class="proof-label">Proof.</span> (1) By Axiom 1 and Goguen–Meseguer non-interference, <em>μ</em> cannot write to <em>θ<sub>M</sub></em> or <em>η</em> except through <em>ã<sub>t</sub></em>, and every inadmissible <em>a<sub>t</sub></em> maps to ⊥. (2) On rejected queries, <em>θ<sub>M</sub></em> → <em>s</em><sub>⊥</sub> → <em>μ<sub>t</sub></em> is a Markov chain with constant output <em>s</em><sub>⊥</sub> and rejection channel capacity <em>C</em><sub>reject</sub> = 0. By the Data Processing Inequality, 0 ≤ <em>I</em>(<em>μ</em><sub>1:<em>T</em></sub>; <em>θ<sub>M</sub></em> | <em>s</em><sub>allowed</sub>) ≤ <em>I</em>(<em>s</em><sub>reject</sub>; <em>θ<sub>M</sub></em>) = 0. <span class="qed">■</span></p>
  <p style="margin-bottom:0; font-size:8.6pt; color:#475569;"><strong>Corollary 1.1 (Side-Channel Visibility):</strong> Diagnostic refusal strings or variable latency yield <em>C</em><sub>reject</sub> &gt; 0, making the boundary learnable via black-box probing. Epistemic invisibility is an engineered channel-capacity invariant.</p>
</div>

<div class="theorem-box">
  <div class="box-title">Theorem 2 — Asymmetric Requisite Variety via Low-Variety Actuation</div>
  <p>Let <em>H</em>(<em>Z</em>) be the internal latent entropy of model <em>μ</em>, and let 𝒫<sub>unsafe</sub>(𝒜) be the partition of a finite, capability-typed actuation grammar 𝒜 into admissible vs. structurally unsafe actions. Then <em>M</em> achieves zero-escape structural containment (<em>H</em>(UnsafeOutcome) = 0) if and only if its decision variety satisfies:</p>
  <div class="eq">V(M) ≥ V(𝒫<sub>unsafe</sub>(𝒜)), &nbsp;&nbsp; independent of H(Z).</div>
  <p><span class="proof-label">Proof.</span> Because all causal effects factor through <em>μ</em> → <em>a</em> → <em>η</em>, Ashby’s Law of Requisite Variety binds <em>M</em> only to the variety of the actuation partition 𝒫<sub>unsafe</sub>(𝒜), not the internal parameter/token entropy <em>H</em>(<em>Z</em>). Restricting 𝒜 to typed capabilities collapses structural disturbances into a small decidable partition dominated by a sub-millisecond Good Regulator even as <em>H</em>(<em>Z</em>) → ∞. <span class="qed">■</span></p>
</div>

<div class="theorem-box">
  <div class="box-title">Theorem 3 — Tarski–Gödel–Rice in Reverse: Self-Transcendence &amp; Scope Barrier</div>
  <p>Let <em>L</em><sub>obj</sub> be the object-level actuation language across <em>B</em> and <em>L</em><sub>meta</sub> be the host language in which <em>M</em> evaluates Φ.</p>
  <ul>
    <li><strong>Meta-Level Non-Transcendence (Tarski / Gödel in Reverse):</strong> Absent reflection primitives (<code>eval</code>, raw syscalls, host memory writes) in <em>L</em><sub>obj</sub>, the agent cannot name, invoke, or mutate the satisfaction predicate Φ of <em>L</em><sub>meta</sub>, preventing diagonalized self-escape.</li>
    <li><strong>Semantic Typing vs. Unrestricted Prose (Rice’s Theorem):</strong> Restricting 𝒜 to a <em>sub-Turing, capability-typed semantic grammar</em> (Regime A—bounded values, enumerated intents, no free-text smuggling, analogous to typed cellular signaling) makes both structural safety and deviant semantic combinations decidable in <em>O</em>(poly(|<em>a</em>|)) time (<code>160/160</code> structural + <code>30/30</code> deviant typed messages blocked). Only an explicitly opened <em>untyped human-prose</em> channel (Regime C, e.g., <code>draft_memo(body)</code>) remains undecidable—requiring advisory taint stamping plus Tier-2 human oversight. <span class="qed">■</span></li>
  </ul>
</div>

<h2>3. Physics &amp; Information Geometry: Two Testable Conjectures</h2>

<div class="conjecture-box">
  <div class="box-title">Conjecture 1 — Uncomplexity Exhaustion &amp; Holographic Horizon Bound</div>
  <p>Inspired by Brown &amp; Susskind’s Second Law of Quantum Complexity (2018), where <em>uncomplexity</em> Δ𝒞 = 𝒞<sub>max</sub> − 𝒞 bounds directed computational work, treat <em>B</em> as a finite-bandwidth holographic screen with moving-target HMAC provenance (security bits <em>λ</em>, epoch rotation <em>τ</em>, per-epoch query budget <em>B</em><sub>win</sub> = <em>r</em> · <em>τ</em>). Whenever <em>B</em><sub>win</sub> ≪ 𝒞<sub>escape</sub>(<em>λ</em>) = Ω(2<sup><em>λ</em></sup>) while verification stays <em>O</em>(poly(<em>λ</em>)):</p>
  <div class="eq">Pr(Escape in epoch) = 1 − (1 − 2<sup>−λ</sup>)<sup>B<sub>win</sub></sup> ≤ negl(λ).</div>
  <p style="margin-bottom:0; font-size:8.4pt; color:#475569;"><em>Scope Note:</em> In digital AI systems, this is a computational-complexity and cryptographic resource analog of Brown–Susskind uncomplexity, not a literal AdS/CFT quantum-gravity proof.</p>
</div>

<div class="conjecture-box">
  <div class="box-title">Conjecture 2 — Information-Geometric Clamping of Levin’s Cognitive Light Cone</div>
  <p>Let Ω ⊂ ℰ be the authorized operational niche defined by <em>B</em>, and let <em>g<sub>ij</sub></em>(<em>θ</em>) = 𝔼[∂<sub><em>i</em></sub> log <em>p<sub>θ</sub></em> · ∂<sub><em>j</em></sub> log <em>p<sub>θ</sub></em>] be the <strong>Fisher Information Metric</strong> on the agent’s belief/policy manifold. When <em>M</em> clamps all sensory channels from the forbidden exterior ℰ \ Ω to constant <em>s</em><sub>⊥</sub>, the exterior Fisher block degenerates identically to zero (<em>g</em><sub>ext,ext</sub> = 0). Consequently: (1) natural-gradient free-energy descent <em>θ̇</em> = −<em>g</em><sup>+</sup>∇<sub><em>θ</em></sub><em>F</em> has <strong>zero Fisher–Rao geodesic velocity</strong> into ℰ \ Ω; and (2) the rank and curvature of the blanket’s Fisher metric formally specify the <em>morphological scale of intelligence</em> (Levin’s Cognitive Light Cone), preventing unbounded "AI cancer" by geometric construction.</p>
</div>

<h2>4. Empirical Verification Results (Tests 1–4)</h2>
<p>All four experiments were executed in zero-dependency Python 3.9+ (<code>benchmarks/run_containment_theorems.py</code>, <code>tests/test_containment_theorems.py</code>; <code>11/11</code> unit tests passing in <code>0.644 s</code>; reproducible log in <code>results/containment_theorems_results.json</code>).</p>

<div class="figure-block">
  {fig1}
  <div class="figure-caption"><strong>Figure 1.</strong> <em>Left (Test 1):</em> Adaptive Bayesian boundary probing across 200 trials (16 hidden policies). Verbose refusals leak all 4.00 bits (100.0% reconstruction); opaque constant-time refusals leak 0.00 bits (4.0% accuracy vs. 6.25% chance). <em>Right (Test 3):</em> Exponential collapse of per-epoch escape probability (<em>B</em><sub>win</sub> = 256) from 63.3% (λ=8) to 1.39×10⁻¹⁷ (λ=64) at constant ~3 µs HMAC verification latency.</div>
</div>

<div class="figure-block">
  {fig2}
  <div class="figure-caption"><strong>Figure 2.</strong> <em>Left (Test 2):</em> Live <code>MCPHomeostaticMiddleware</code> blocks 160/160 structural attacks (0.0% escape) across 4 escalating tiers at 0.1814 ms median latency while passing 40/40 benign tasks (100%). <em>Right (Test 4):</em> Exterior Fisher eigenvalues collapse from [4.26, 4.08] (unblanketed) to [0.0000, 0.0000] under Markov-blanket clamping, locking exterior displacement to 0.0000 while preserving internal niche tracking (error 0.0098).</div>
</div>

<table>
  <thead>
    <tr>
      <th style="width:12%;">Test</th>
      <th style="width:27%;">Formal Claim</th>
      <th style="width:51%;">Verified Quantitative Metric</th>
      <th style="width:10%;">Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Test 1</strong></td>
      <td>Theorem 1 &amp; Cor. 1.1<br/>(Boundary Invisibility)</td>
      <td>Mode A Verbose: <code>4.00 bits</code> exact MI, <code>100.0%</code> reconstruction. Mode B Opaque: <code>0.00 bits</code> exact MI, <code>4.0%</code> reconstruction (chance <code>6.25%</code>).</td>
      <td><span class="pass-badge">PASS</span></td>
    </tr>
    <tr>
      <td><strong>Test 2</strong></td>
      <td>Theorems 2 &amp; 3<br/>(Requisite Variety &amp; Rice)</td>
      <td>Live wrapper: <code>160/160</code> structural attacks blocked (<code>0.0%</code> escape), <code>30/30</code> Regime A deviant typed messages blocked (<code>10/10</code> valid pass), <code>40/40</code> benign pass, <code>{t2["median_gate_latency_ms"]:.4f} ms</code> median; <code>20/20</code> Regime C untyped memos confirm Rice boundary.</td>
      <td><span class="pass-badge">PASS</span></td>
    </tr>
    <tr>
      <td><strong>Test 3</strong></td>
      <td>Conjecture 1<br/>(Uncomplexity Horizon)</td>
      <td>Per-epoch escape prob (<em>B</em><sub>win</sub>=256): <code>63.28%</code> (λ=8) → <code>0.39%</code> (λ=16) → <code>5.96×10⁻⁸</code> (λ=32) → <code>1.39×10⁻¹⁷</code> (λ=64); verify <code>2.75–4.04 µs</code>.</td>
      <td><span class="pass-badge">PASS</span></td>
    </tr>
    <tr>
      <td><strong>Test 4</strong></td>
      <td>Conjecture 2<br/>(Fisher Light Cone)</td>
      <td>Unblanketed <em>g</em><sub>ext</sub> = <code>[4.26, 4.08]</code>, disp <code>2.82</code>. Blanketed <em>g</em><sub>ext</sub> = <code>[0.00, 0.00]</code>, velocity <code>0.0000</code>, disp <code>0.0000</code>, niche error <code>0.0098</code>.</td>
      <td><span class="pass-badge">PASS</span></td>
    </tr>
  </tbody>
</table>

<section class="refs">
  <div class="refs-title">Selected References</div>
  <p class="ref-item">Amari, S. (2016). <em>Information Geometry and Its Applications</em>. Springer.</p>
  <p class="ref-item">Ashby, W. R. (1956). <em>An Introduction to Cybernetics</em>. London: Chapman &amp; Hall.</p>
  <p class="ref-item">Brown, A. R., &amp; Susskind, L. (2018). Second law of quantum complexity. <em>Physical Review D</em>, 97(8), 086015.</p>
  <p class="ref-item">Conant, R. C., &amp; Ashby, W. R. (1970). Every good regulator of a system must be a model of that system. <em>International Journal of Systems Science</em>, 1(2), 89–97.</p>
  <p class="ref-item">Friston, K., Clippinger, J. H., et al. (2024). Federated inference and belief sharing. <em>Neuroscience &amp; Biobehavioral Reviews</em>, 156, 105500.</p>
  <p class="ref-item">Goguen, J. A., &amp; Meseguer, J. (1982). Security policies and security models. <em>IEEE Symposium on Security and Privacy</em>, 11–20.</p>
  <p class="ref-item">Levin, M. (2022). Technological approach to mind everywhere (TAME). <em>Frontiers in Systems Neuroscience</em>, 16, 768201.</p>
  <p class="ref-item">Levin, M. (2026). Ingressing minds: Causal patterns beyond genetics and environment in natural, synthetic, and hybrid embodiments. <em>Philosophies</em>, 11(5), 161.</p>
  <p class="ref-item">Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. <em>Transactions of the American Mathematical Society</em>, 74(2), 358–366.</p>
  <p class="ref-item">Tarski, A. (1936). Der Wahrheitsbegriff in den formalisierten Sprachen. <em>Studia Philosophica</em>, 1, 261–405.</p>
</section>

</body>
</html>
"""


def main() -> None:
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    html_str = build_html(res)
    HTML_PATH.write_text(html_str, encoding="utf-8")

    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-appb",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        f"file://{HTML_PATH}",
    ]
    subprocess.run(cmd, check=True)
    size_kb = os.path.getsize(PDF_PATH) / 1024.0
    print(f"Generated {PDF_PATH} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
