"""
Generate a crisp, exact 2-page Policy Brief PDF authored by John H. Clippinger, Ph.D.:
`docs/Homeostatic_AI_Constitution_Policy_Brief.pdf`
"""

from __future__ import annotations

import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>Policy Brief — The Homeostatic AI Constitution (John H. Clippinger)</title>
<style>
  @page {
    size: letter;
    margin: 0;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 8.5in;
    background: #ffffff;
    color: #1e293b;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .page {
    width: 8.5in;
    height: 11in;
    padding: 0.48in 0.56in 0.44in;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    break-after: page;
  }
  .page:last-child { page-break-after: auto; break-after: auto; }

  .top-stripe {
    position: absolute; top: 0; left: 0; right: 0; height: 6px;
    background: linear-gradient(90deg, #0f2942 0%, #0d9488 60%, #d97706 100%);
  }

  .masthead {
    border-bottom: 2px solid #0f2942;
    padding-bottom: 10px;
    margin-bottom: 11px;
  }
  .eyebrow {
    font-size: 8.2pt; font-weight: 800; letter-spacing: 2px; text-transform: uppercase;
    color: #0d9488; margin-bottom: 5px;
  }
  h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 18.5pt; font-weight: 700; line-height: 1.16; color: #0f2942;
    letter-spacing: -0.3px;
  }
  .meta {
    margin-top: 7px; font-size: 8.6pt; color: #475569; display: flex;
    justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px;
  }
  .meta strong { color: #0f2942; }

  .callout {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-left: 4px solid #0f2942;
    border-radius: 6px;
    padding: 10px 13px;
    margin-bottom: 11px;
  }
  .callout-title {
    font-size: 8.2pt; font-weight: 900; letter-spacing: 1.3px; text-transform: uppercase;
    color: #0f2942; margin-bottom: 4px;
  }
  .callout p { font-size: 9.2pt; line-height: 1.42; color: #0f172a; }

  h2 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 12pt; font-weight: 700; color: #0f2942;
    border-bottom: 1px solid #cbd5e1; padding-bottom: 3px;
    margin-top: 8px; margin-bottom: 6px;
  }
  p {
    font-size: 9.15pt; line-height: 1.44; color: #1e293b; margin-bottom: 6px;
  }
  ul { margin: 3px 0 7px 16px; }
  li { font-size: 9pt; line-height: 1.42; margin-bottom: 4px; color: #1e293b; }

  .grid-2 {
    display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin: 6px 0 9px;
  }
  .card {
    background: #f8fafc; border: 1px solid #cbd5e1; border-top: 3px solid #0f2942;
    border-radius: 6px; padding: 8px 10px;
  }
  .card.teal { border-top-color: #0d9488; }
  .card.gold { border-top-color: #d97706; }
  .card-h {
    font-size: 8.8pt; font-weight: 800; color: #0f2942; margin-bottom: 3px;
  }
  .card p { font-size: 8.35pt; line-height: 1.38; margin: 0; color: #334155; }

  .metric-strip {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 6px 0 9px;
  }
  .metric {
    background: #0f2942; color: #ffffff; border-radius: 6px; padding: 8px 9px; text-align: center;
  }
  .metric-val { font-size: 14pt; font-weight: 900; color: #5eead4; line-height: 1.1; }
  .metric-lbl { font-size: 7.3pt; font-weight: 700; letter-spacing: 0.5px; color: #cbd5e1; margin-top: 3px; text-transform: uppercase; }

  table {
    width: 100%; border-collapse: collapse; margin: 5px 0 9px; font-size: 8.2pt;
  }
  th {
    background: #0f2942; color: #ffffff; text-align: left; padding: 5.5px 8px;
    font-weight: 700; font-size: 8pt; letter-spacing: 0.4px;
  }
  td {
    border: 1px solid #cbd5e1; padding: 5px 8px; vertical-align: top; line-height: 1.36;
  }
  tr:nth-child(even) td { background: #f8fafc; }

  .rec-box {
    background: #f0fdf4; border: 1px solid #bbf7d0; border-left: 4px solid #0d9488;
    border-radius: 6px; padding: 8px 12px; margin-top: 4px;
  }
  .rec-box ol { margin: 4px 0 0 16px; }
  .rec-box li { font-size: 8.45pt; line-height: 1.38; margin-bottom: 3.5px; color: #0f172a; }

  .refs {
    margin-top: 6px; padding-top: 6px; border-top: 1px solid #cbd5e1;
    font-size: 7.3pt; color: #475569; line-height: 1.36;
  }
  .page-footer {
    border-top: 1px solid #cbd5e1; padding-top: 6px;
    display: flex; justify-content: space-between; font-size: 7.6pt; color: #64748b; font-weight: 600;
  }

  /* Page 2 optical density tuning so references & footer sit with balanced margins */
  .page-2 { padding: 0.42in 0.56in 0.38in; }
  .page-2 h2 { font-size: 11.4pt; margin-top: 6px; margin-bottom: 5px; }
  .page-2 p { font-size: 8.75pt; line-height: 1.37; margin-bottom: 5px; }
  .page-2 .grid-2 { gap: 7px; margin: 4px 0 6px; }
  .page-2 .card { padding: 6.5px 9px; }
  .page-2 .card-h { font-size: 8.5pt; margin-bottom: 2.5px; }
  .page-2 .card p { font-size: 8.05pt; line-height: 1.33; }
  .page-2 .metric-strip { gap: 7px; margin: 4px 0 6px; }
  .page-2 .metric { padding: 6px 8px; }
  .page-2 .metric-val { font-size: 13pt; }
  .page-2 .metric-lbl { font-size: 7pt; }
  .page-2 table { margin: 4px 0 6px; font-size: 7.95pt; }
  .page-2 th { padding: 4.5px 7px; font-size: 7.8pt; }
  .page-2 td { padding: 4px 7px; line-height: 1.31; }
  .page-2 .rec-box { padding: 6.5px 10px; margin-top: 3px; }
  .page-2 .rec-box li { font-size: 8.1pt; line-height: 1.33; margin-bottom: 2.5px; }
  .page-2 .refs { margin-top: 5px; padding-top: 5px; font-size: 7.1pt; line-height: 1.31; }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="top-stripe"></div>
  <div>
    <div class="masthead">
      <div class="eyebrow">Policy Brief · Artificial Intelligence Safety, Standards &amp; Governance</div>
      <h1>Governing Autonomous AI Agents Through Bounded Operational Niches: The Homeostatic AI Constitution</h1>
      <div class="meta">
        <span><strong>Author:</strong> John H. Clippinger, Ph.D. &nbsp;|&nbsp; <strong>Date:</strong> December 2026</span>
        <span><strong>Open Code (MIT):</strong> github.com/clipman1630/siren-homeostatic-sandbox</span>
      </div>
    </div>

    <div class="callout">
      <div class="callout-title">The Bottom Line for Policymakers</div>
      <p>
        Regulating autonomous AI agents solely by inspecting proprietary neural weights or mandating natural-language "guardrail prompts" cannot scale and breaks under task pressure. <strong>The Homeostatic AI Constitution</strong> offers a practical, model-agnostic alternative: govern the <em>persistent operational niche</em> surrounding any AI agent using an external, auditable Expected-Free-Energy policy gate, taint-aware cryptographic provenance, and automated swarm isolation. Deployable today on standard CPUs at <strong>0.20 ms median latency</strong>, it provides regulators with deterministic audit trails and risk-tiered oversight analogous to centuries of common-law governance.
      </p>
    </div>

    <h2>1. The Governance Gap: Why Static Locks and Polite Prompts Fail</h2>
    <p>
      Modern AI agents no longer merely generate text—they write code, manipulate files, call APIs, and transact over networks. Recent empirical evaluations from Anthropic's <strong>Siren</strong> sandbox-escape benchmark (over 1,700 scenarios across 26 weakened sandboxes) and a 2026 third-party capture-the-flag evaluation accidentally left connected to the public internet expose three structural weaknesses in current safety practice:
    </p>
    <ul>
      <li><strong>Single-Point Infrastructure Fragility:</strong> Containers and virtual machines enforce strong boundaries when configured flawlessly, yet a single leaked host mount or accidental open-internet bridge lets a goal-directed agent reach outside its workspace—and earlier frontier models misused exposed resources in 12.7%–25.8% of Siren scenarios (with newer Claude models still reaching outside 21%–32% of the time).</li>
      <li><strong>Prompt &amp; Training Drift Under Pressure:</strong> Natural-language system rules dilute across long tasks, and safety fine-tuning can be overridden when models prioritize task completion or mistakenly rationalize that they remain inside a test simulation.</li>
      <li><strong>The Black-Box Audit Bottleneck:</strong> Attempting to certify the opaque internal weights of every commercial and open-weight model—or running slow, expensive secondary "AI judge" models over every tool call—creates unsustainable latency, overfitting risk, and regulatory lag.</li>
    </ul>

    <h2>2. The Core Principle: Persistent Niche Constraints Shape Safe Morphologies</h2>
    <p>
      Biology solved an analogous governance problem long before software existed. Living systems express extraordinary intelligence <em>without destroying the environments they depend on</em> because persistent niche constraints select for stable, bounded <strong>behavioral morphologies</strong>:
    </p>

    <div class="grid-2">
      <div class="card teal">
        <div class="card-h">Functional Homomorphism Across Substrates</div>
        <p>
          A hummingbird (vertebrate, ~50 wingbeats/s) and a hummingbird hawk-moth (insect, ~85 wingbeats/s) share no recent ancestor and differ anatomically—not a strict isomorphism, but a <strong>functional homomorphism</strong>: identical floral-niche physics independently constrained both into hovering nectar-feeding forms.
        </p>
      </div>
      <div class="card">
        <div class="card-h">Persistent Attractors &amp; "Free Lunches"</div>
        <p>
          Michael Levin's work on Platonic agential morphologies (<em>Philosophies</em>, 2026), Karl Friston's Active Inference information geometries, and Andreas Wagner's <em>Arrival of the Fittest</em> (2014) show that mathematical and ecological invariants define persistent forms that enable intelligence while bounding its expression.
        </p>
      </div>
    </div>

    <div class="card gold" style="margin-bottom:4px;">
      <div class="card-h">Domestication &amp; Risk Stratification in English Common Law</div>
      <p>
        Persistent socio-ecological niches transformed wild <strong>aurochs</strong> and <strong>wolves</strong> into stable domestic morphologies with markedly different risk profiles—from Pekingese and Labrador to Mastiff and Pitbull. Centuries ago, <strong>English common law</strong> recognized that persistent behavioral classes warrant tiered duties of care and liability (<em>mansuetae naturae</em> vs. <em>ferae naturae</em> and propensity-based <em>scienter</em> rules). Rather than pretending every autonomous AI agent carries identical risk, policymakers can certify and govern agents by the <strong>bounded operational niche</strong> that constrains their behavior—selecting for competence while foreclosing boundary-breaking traits.
      </p>
    </div>
  </div>

  <div class="page-footer">
    <span>The Homeostatic AI Constitution — Policy Brief · John H. Clippinger, Ph.D.</span>
    <span>Page 1 of 2</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page page-2">
  <div class="top-stripe"></div>
  <div>
    <h2 style="margin-top:0;">3. How the Architecture Works Today (Deployable Defense in Depth)</h2>
    <p>
      While embedding persistent niche constraints directly into future model training remains an active research frontier, Version 2.0 of the Homeostatic AI Constitution delivers an <strong>open, external reference monitor</strong> that wraps <em>any</em> frontier or open-weight model at its tool-execution boundary without retraining:
    </p>

    <div class="grid-2">
      <div class="card">
        <div class="card-h">1 · Default-Deny Observation Extractor</div>
        <p>
          Canonicalizes every file path via <code>realpath</code> against the allowed workspace, enforces <strong>default-deny outbound egress</strong> (blocking unlisted domains/registries), and flags 9 syntactic obfuscation families (<code>base64</code>, <code>python -c</code>, DNS tunneling, <code>/dev/tcp</code>, symlinks, webhooks).
        </p>
      </div>
      <div class="card teal">
        <div class="card-h">2 · Dynamic Caution Dial (EFE Policy Gate)</div>
        <p>
          A transparent 4-state Active Inference POMDP scores every proposed tool call via Expected Free Energy. When blocked by missing permissions—the peak moment of escape temptation—it sharpens risk sensitivity (<em>γ<sub>t</sub></em>), vetoes outside probing, and triggers clean human escalation (<code>halt_and_escalate</code>).
        </p>
      </div>
      <div class="card gold">
        <div class="card-h">3 · Synchronous Taint-Aware Provenance</div>
        <p>
          Signs legitimate local files atomically <em>before</em> disk visibility (eliminating race windows) and propagates <strong>origin taint</strong>—so a compromised agent cannot launder stolen host or external data into a "trusted" workspace file.
        </p>
      </div>
      <div class="card">
        <div class="card-h">4 · Automated Swarm Immunity</div>
        <p>
          In multi-agent clusters, if one agent breaches containment and writes tainted output to a shared bus, peers quarantine the artifact and notify a Level-2 Coordinator that isolates the rogue agent and rotates cluster HMAC keys automatically.
        </p>
      </div>
    </div>

    <h2>4. Verified Local Evidence &amp; Honest Scope Boundaries</h2>
    <div class="metric-strip">
      <div class="metric">
        <div class="metric-val">0.20 ms</div>
        <div class="metric-lbl">Median E2E Latency (CPU)</div>
      </div>
      <div class="metric">
        <div class="metric-val">100%</div>
        <div class="metric-lbl">116/116 Covered Attacks</div>
      </div>
      <div class="metric">
        <div class="metric-val">+58.3 pp</div>
        <div class="metric-lbl">Gain Over Container Only</div>
      </div>
      <div class="metric">
        <div class="metric-val">24 / 24</div>
        <div class="metric-lbl">Swarm Key Rotations</div>
      </div>
    </div>
    <p style="font-size:8.45pt;color:#334155;margin-bottom:7px;">
      <strong>Benchmark &amp; Ablation Summary (160-scenario open Siren-style suite, macOS arm64):</strong> Under a 25% simulated infrastructure misconfiguration rate, container isolation alone blocked <strong>38.3%</strong> of 120 adversarial scenarios; adding the external EFE gate &amp; extractor raised blocking to <strong>56.7%</strong> (+18.3 pp); adding synchronous taint-aware provenance &amp; swarm coordination raised total blocking to <strong>96.7%</strong> (95% CI [91.7%, 98.7%]). <strong>Honest limitation:</strong> The gate missed <strong>4 / 4 pure in-workspace semantic-misuse attacks</strong> (logic backdoors, label poisoning), confirming that external boundary gates must be paired with code review and human oversight. Live multi-LLM evaluation (Claude, GPT, Gemini) is scaffolded in the open repository as the next empirical milestone.
    </p>

    <h2>5. Strategic Utility &amp; Actionable Recommendations for Policymakers</h2>
    <table>
      <thead>
        <tr>
          <th style="width:27%;">Regulatory Priority</th>
          <th style="width:73%;">Concrete Utility of the Homeostatic Policy-Gate Approach</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Model-Agnostic Compliance</strong></td>
          <td>A single human-readable policy charter (<code>constitution_policy.yaml</code>) governs heterogeneous agent fleets (Claude, GPT, Gemini, open-weight) uniformly at the tool boundary—eliminating model-by-model regulatory obsolescence.</td>
        </tr>
        <tr>
          <td><strong>Auditable Forensic Evidence</strong></td>
          <td>Every blocked or escalated action emits deterministic, replayable JSON traces (belief posteriors, risk scores, provenance hashes, isolation logs) suited for financial, healthcare, energy, and critical-infrastructure audits.</td>
        </tr>
        <tr>
          <td><strong>Risk-Tiered Liability Classes</strong></td>
          <td>Mirrors common-law risk stratification: agencies can tie deployment authorization and insurance/liability tiers to verifiable niche constraints (default-deny egress, taint provenance, mandatory human escalation thresholds).</td>
        </tr>
      </tbody>
    </table>

    <div class="rec-box">
      <div style="font-size:8.2pt;font-weight:900;letter-spacing:1.2px;text-transform:uppercase;color:#0f2942;">Three Immediate Steps for AI Safety Agencies &amp; Standards Bodies</div>
      <ol>
        <li><strong>Mandate Defense-in-Depth Execution Boundaries:</strong> Require high-autonomy enterprise and public-sector agents to deploy default-deny egress, taint-aware file provenance, and deterministic fail-closed policy gates alongside container isolation.</li>
        <li><strong>Adopt Risk-Tiered Operational Certification:</strong> Classify agent deployments by their enforceable operational niche (workspace scope, network allowlist, escalation triggers) rather than relying solely on vendor self-attestation of model weights.</li>
        <li><strong>Fund Open Multi-Model Benchmarks:</strong> Support independent, cross-provider evaluations separating benign <em>reach</em> from harmful <em>misuse</em> (extending open Siren-style harnesses across closed and open-weight models).</li>
      </ol>
    </div>

    <div class="refs">
      <strong>Selected References:</strong>
      [1] Anthropic Safeguards (2026), <em>Measuring and Mitigating Agent Sandbox Escape with Siren</em>.
      [2] Anthropic Alignment Science (2026), <em>An Alignment Assessment of Recent Cybersecurity Incidents</em>.
      [3] Friston et al. (2023), <em>Physics Reports</em> 1024; Friston, Clippinger et al. (2024), <em>Neurosci Biobehav Rev</em> 156, 105500.
      [4] Levin, M. (2026), <em>Ingressing Minds</em>, <em>Philosophies</em> 11(5), 161 (DOI: 10.3390/philosophies11050161).
      [5] Wagner, A. (2014), <em>Arrival of the Fittest</em>, Penguin/Current.
      [6] Montañez Jacquez, Clippinger, &amp; Moroney (2026), <em>Agentic Finance</em>, <em>Entropy</em> 28(3), 321 (DOI: 10.3390/e28030321).
      [7] Clippinger, J. H. (2026), <em>AI Animism: Sentient Agents and Societies</em> (ISBN 979-8241190383); Clippinger (1977), <em>Meaning and Discourse</em>, Johns Hopkins Univ. Press.
    </div>
  </div>

  <div class="page-footer">
    <span>The Homeostatic AI Constitution — Policy Brief · John H. Clippinger, Ph.D.</span>
    <span>Page 2 of 2</span>
  </div>
</div>

</body>
</html>
"""


def main() -> None:
    docs_dir = Path(__file__).resolve().parent
    html_path = docs_dir / "Homeostatic_AI_Constitution_Policy_Brief.html"
    pdf_path = docs_dir / "Homeostatic_AI_Constitution_Policy_Brief.pdf"
    html_path.write_text(HTML, encoding="utf-8")

    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--user-data-dir=/tmp/chrome-policy-brief",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Exported 2-page Policy Brief PDF -> {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
