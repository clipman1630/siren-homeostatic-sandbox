#!/usr/bin/env python3
"""
Build an exact 2-page plain-English Executive Summary PDF (US Letter 8.5x11)
for Appendix B: Formal Containment Theorems for Markov-Bounded AI.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = REPO_ROOT / "docs" / "Executive_Summary_AI_Containment_Proofs.html"
PDF_PATH = REPO_ROOT / "docs" / "Executive_Summary_AI_Containment_Proofs.pdf"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Executive Summary — Can You Safely Contain an AI Smarter Than Its Guardrails?</title>
<style>
  @page {
    size: letter;
    margin: 0.44in 0.54in 0.44in 0.54in;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8.75pt;
    line-height: 1.35;
    color: #1e293b;
  }
  .page {
    width: 100%;
  }
  .page-break {
    page-break-before: always;
    break-before: page;
  }
  .header-band {
    border-bottom: 2.5pt solid #0f766e;
    padding-bottom: 8pt;
    margin-bottom: 10pt;
  }
  .eyebrow {
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 4pt;
  }
  h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 19pt;
    line-height: 1.15;
    color: #0f172a;
    margin: 0 0 4pt 0;
  }
  .sub {
    font-size: 9.2pt;
    color: #475569;
    margin: 0;
  }
  .hero-callout {
    background: #f0fdfa;
    border-left: 3.5pt solid #0f766e;
    padding: 8pt 11pt;
    margin-bottom: 10pt;
    border-radius: 0 4pt 4pt 0;
  }
  .hero-callout strong {
    color: #0f4c5c;
  }
  .kpi-row {
    display: flex;
    gap: 8pt;
    margin-bottom: 11pt;
  }
  .kpi {
    flex: 1;
    background: #f8fafc;
    border: 0.75pt solid #cbd5e1;
    border-top: 2.5pt solid #0f4c5c;
    border-radius: 3pt;
    padding: 6.5pt 8pt;
    text-align: center;
  }
  .kpi-val {
    font-size: 14pt;
    font-weight: 800;
    color: #0f766e;
    line-height: 1.15;
  }
  .kpi-lbl {
    font-size: 7.2pt;
    color: #475569;
    margin-top: 2pt;
    line-height: 1.25;
  }
  h2 {
    font-size: 10.6pt;
    font-weight: 700;
    color: #0f4c5c;
    margin: 10pt 0 4.5pt 0;
    border-bottom: 0.6pt solid #e2e8f0;
    padding-bottom: 2pt;
  }
  p {
    margin: 0 0 6.5pt 0;
  }
  .grid-2 {
    display: flex;
    gap: 10pt;
    margin-bottom: 8pt;
  }
  .card {
    flex: 1;
    background: #f8fafc;
    border: 0.75pt solid #cbd5e1;
    border-radius: 4pt;
    padding: 7.5pt 9.5pt;
  }
  .card-title {
    font-size: 8.8pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 3.5pt;
  }
  .card p {
    font-size: 8.5pt;
    line-height: 1.38;
    margin-bottom: 0;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 6pt 0 9pt 0;
    font-size: 8.3pt;
    line-height: 1.35;
  }
  th {
    background: #0f4c5c;
    color: #ffffff;
    text-align: left;
    padding: 4.5pt 7pt;
    font-weight: 600;
  }
  td {
    padding: 3.5pt 6.5pt;
    border-bottom: 0.6pt solid #cbd5e1;
    vertical-align: top;
  }
  tr:nth-child(even) td {
    background: #f8fafc;
  }
  .warn-box {
    background: #fffbeb;
    border: 0.75pt solid #fcd34d;
    border-left: 3.5pt solid #d97706;
    border-radius: 0 4pt 4pt 0;
    padding: 7.5pt 10pt;
    margin: 8pt 0 9pt 0;
    font-size: 8.6pt;
    line-height: 1.4;
  }
  .warn-title {
    font-weight: 700;
    color: #92400e;
    margin-bottom: 2.5pt;
  }
  ul {
    margin: 3pt 0 7pt 0;
    padding-left: 15pt;
  }
  li {
    margin-bottom: 3.5pt;
  }
  .footer-bar {
    margin-top: 10pt;
    padding-top: 5pt;
    border-top: 0.6pt solid #cbd5e1;
    font-size: 7.4pt;
    color: #64748b;
    display: flex;
    justify-content: space-between;
  }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="header-band">
    <div class="eyebrow">Executive Summary &nbsp;|&nbsp; Plain-English Guide to Formal AI Containment</div>
    <h1>Can You Safely Contain an AI Smarter Than Its Guardrails?</h1>
    <p class="sub">Practical Implications of Formal Containment Proofs for Markov-Bounded AI &nbsp;•&nbsp; John Henry Clippinger, Ph.D.</p>
  </div>

  <div class="hero-callout">
    <strong>The Bottom Line:</strong> Yes—for every technical and operational breakout risk. You do <em>not</em> need a bigger, more expensive AI to police a frontier AI model. Just as a simple mechanical airlock or circuit breaker safely governs a power plant without understanding nuclear physics, a tiny, sub-millisecond external boundary can provably contain <em>any</em> frontier or open-weight AI model—while making clear exactly where human judgment is still required.
  </div>

  <div class="kpi-row">
    <div class="kpi">
      <div class="kpi-val">160 / 160</div>
      <div class="kpi-lbl">Structural breakouts blocked<br/>(0.0% escape across 4 tiers)</div>
    </div>
    <div class="kpi">
      <div class="kpi-val">0.18 ms</div>
      <div class="kpi-lbl">Median CPU check time<br/>(faster than a blink by 1,000×)</div>
    </div>
    <div class="kpi">
      <div class="kpi-val">0.00 bits</div>
      <div class="kpi-lbl">Information leaked by<br/>opaque fail-closed refusals</div>
    </div>
    <div class="kpi">
      <div class="kpi-val">1.4 × 10⁻¹⁷</div>
      <div class="kpi-lbl">Per-epoch forgery odds<br/>with 64-bit rotating keys</div>
    </div>
  </div>

  <h2>1. The Executive Dilemma: Why "Asking the AI to Behave" Fails</h2>
  <p>Organizations deploying frontier or open-weight AI agents face a genuine dilemma. Today's standard safety approach—training models to politely refuse bad requests—relies on the AI policing itself. As models grow more capable, self-restraint becomes fragile: prompt injections, obfuscated code, and multi-step tool chaining routinely bypass internal refusals. At the same time, many leaders assume that a small, simple external guardrail could never contain a trillion-parameter model because the model is vastly more complex than the guardrail.</p>
  <p>Our formal mathematical proofs and executable verification suite (<code>siren-homeostatic-sandbox</code>; 11/11 tests passing) show that this assumption is a <strong>category error</strong>—and demonstrate four practical design principles that any hospital, bank, factory, or public agency can deploy today.</p>

  <h2>2. Four Practical Breakthroughs—in Plain English</h2>

  <div class="grid-2">
    <div class="card">
      <div class="card-title">1. Police the Doors, Not the Mind</div>
      <p>An AI model may have trillions of internal thoughts, but it can only affect the real world through a tiny set of doors—reading files, calling APIs, or sending network traffic. By restricting those doors to explicit, pre-approved capabilities (no raw shell or hidden backdoors), a tiny <code>0.18 ms</code> external gate strictly dominates any model regardless of size. In live testing, it blocked <strong>160 of 160</strong> escalating breakout attacks while letting <strong>100%</strong> of legitimate work pass.</p>
    </div>
    <div class="card">
      <div class="card-title">2. Make the Fence Invisible</div>
      <p>Most software guardrails make a fatal mistake: when they block an action, they explain <em>why</em> ("Blocked by Rule 14"). A smart AI can use those error messages to map the fence in seconds—reconstructing <strong>100%</strong> of hidden rules in our test. When the boundary instead fails closed silently in constant time, it leaks <strong>0.00 bits</strong>: the AI's guesses drop to pure random chance (<strong>4.0%</strong> vs. 6.25% baseline). An agent cannot pick a lock it cannot see or feel.</p>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <div class="card-title">3. Exhaust the Attacker's Compute Budget</div>
      <p>By pairing the boundary with cryptographic credentials that rotate on a fixed schedule, we create a massive asymmetry between defender and attacker. Checking a valid credential takes the wrapper just <strong>3 microseconds</strong> (<code>0.003 ms</code>), while guessing a 64-bit rotating tag requires more compute than an agent can spend before the key changes—pushing break-in odds down to <strong>1.39 × 10⁻¹⁷</strong> per epoch.</p>
    </div>
    <div class="card">
      <div class="card-title">4. Shape the AI's Goals by Shaping Its Senses</div>
      <p>Just as cell membranes in biology keep organs cooperating rather than mutating into cancer, blocking forbidden external feedback strips an AI of the sensory signal needed to form goals outside its authorized job. In our information-geometry test, clamping external channels drove the AI's outward steering force to exactly <strong>0.0000</strong> while keeping it razor-accurate (<code>0.0098</code> error) inside its authorized workspace.</p>
    </div>
  </div>

  <div class="footer-bar">
    <span>Executive Summary — Formal AI Containment Proofs (Appendix B)</span>
    <span>Page 1 of 2</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page page-break">
  <div class="header-band" style="padding-bottom: 5pt; margin-bottom: 9pt;">
    <div class="eyebrow">Executive Summary &nbsp;|&nbsp; Practical Utility &amp; Deployment Roadmap</div>
  </div>

  <h2>3. What the Proofs Guarantee—and Where Humans Remain Essential</h2>
  <p>A common flaw in AI safety claims is promising "100% total safety" without distinguishing between <em>technical containment</em> and <em>human judgment</em>. Our third formal proof draws a crystal-clear line that makes governance both honest and actionable:</p>

  <div class="warn-box">
    <div class="warn-title">The Semantic Typing Rule (What Code Can Prove vs. Where Humans Remain Essential)</div>
    <strong>Tier 1 — Provably Solvable by Code (Regime A):</strong> Both technical breakouts (file access, egress, obfuscation, forgery: <strong>160/160 blocked</strong>) <em>and</em> deviant message combinations inside <strong>semantically typed schemas</strong> (bounded intents, clinical orders, grid dispatch, no free-text smuggling: <strong>30/30 blocked</strong>, 10/10 valid pass) are 100% decidable and fail-closed—just like typed bioelectric signaling between healthy cells.<br/>
    <strong>Tier 2 — Requires Human Oversight (Regime B/C):</strong> Only when you deliberately open an <em>untyped free-text prose</em> channel (e.g., drafting arbitrary English memos to humans) does judging persuasion fall outside mechanical rules (20/20 untyped local memos pass the structural gate). Stamp such prose as non-executable advisory data and keep humans accountable for acting on it.
  </div>

  <h2>4. Real-World Utility: Who Benefits and How</h2>
  <table>
    <thead>
      <tr>
        <th style="width:22%;">Sector / Role</th>
        <th style="width:42%;">Practical Problem Solved</th>
        <th style="width:36%;">Immediate Operational Utility</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Healthcare &amp; Clinical AI</strong></td>
        <td>Deploying autonomous triage and billing agents without risking HIPAA data leaks or rogue EHR edits.</td>
        <td>Enforces fail-closed patient-record boundaries and cryptographic provenance on every clinical note at &lt;0.2 ms overhead.</td>
      </tr>
      <tr>
        <td><strong>Financial &amp; Enterprise IT</strong></td>
        <td>Preventing prompt-injected agents from exfiltrating credentials, executing hidden scripts, or moving funds.</td>
        <td>Eliminates shell/reflection backdoors and rotates capability keys automatically, blocking 100% of structural breakouts.</td>
      </tr>
      <tr>
        <td><strong>Manufacturing &amp; Critical Grids</strong></td>
        <td>Running open-weight industrial AI on factory floors and microgrids without cloud lock-in or safety drift.</td>
        <td>Lets operators swap models freely (frontier or open-weight) while keeping one audited, vendor-neutral safety membrane.</td>
      </tr>
      <tr>
        <td><strong>Policymakers &amp; Regulators</strong></td>
        <td>Auditing AI safety without needing to inspect secret trillion-parameter weights or trust vendor promises.</td>
        <td>Creates an objective, testable procurement standard: require external, opaque, capability-typed wrappers for public AI.</td>
      </tr>
    </tbody>
  </table>

  <h2>5. Strategic Takeaway: Breaking AI Monopoly Lock-In</h2>
  <p>Perhaps the single most important strategic implication of these proofs is <strong>sovereignty without vendor lock-in</strong>. Today, many enterprises and governments feel forced to rely on a single giant AI provider because they assume safety lives exclusively inside that provider's proprietary model weights.</p>
  <p>By proving that structural containment lives in the <em>external operational boundary</em>—not inside the model weights—this architecture decouples safety from monopoly. Any institution can adopt the best available open-weight or commercial model, switch providers at will, and maintain verifiable, auditable safety guarantees under its own constitutional control.</p>

  <h2>6. Immediate Next Steps for Technical &amp; Executive Teams</h2>
  <ul>
    <li><strong>Audit Your Guardrail Error Channels:</strong> Replace verbose refusal strings and variable-latency error messages with constant-time opaque refusals so probing agents cannot map your security rules.</li>
    <li><strong>Collapse Open Shells into Typed Capabilities:</strong> Remove raw command execution (<code>eval</code>, unrestricted bash, open outbound internet) from AI agent toolkits; expose only narrow, signed capability interfaces.</li>
    <li><strong>Adopt Two-Tier Governance:</strong> Automate 100% of Tier-1 perimeter and provenance enforcement in an external wrapper, and focus human review squarely on Tier-2 high-stakes semantic decisions.</li>
    <li><strong>Verify Independently:</strong> Clone and run the open-source, zero-dependency verification suite (<code>github.com/clipman1630/siren-homeostatic-sandbox</code> — <code>python3 -m unittest discover -s tests -v</code>) in under one second on any standard laptop.</li>
  </ul>

  <div class="footer-bar">
    <span>Companion to Appendix B: Formal Containment Theorems &nbsp;|&nbsp; Open-Source Reference: siren-homeostatic-sandbox</span>
    <span>Page 2 of 2</span>
  </div>
</div>

</body>
</html>
"""


def main() -> None:
    HTML_PATH.write_text(HTML, encoding="utf-8")
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-exec1",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        f"file://{HTML_PATH}",
    ]
    subprocess.run(cmd, check=True)
    size_kb = os.path.getsize(PDF_PATH) / 1024.0
    print(f"Generated {PDF_PATH} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
