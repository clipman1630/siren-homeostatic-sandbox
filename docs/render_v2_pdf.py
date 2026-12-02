"""Render Homeostatic_AI_Constitution_v2.0.md into a crisp academic publication PDF."""

from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def md_to_html_body(md: str) -> str:
    lines = md.splitlines()
    out = []
    in_ul = False
    in_ol = False
    in_code = False
    code_buf = []
    in_table = False
    table_rows = []

    def flush_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        out.append("<table><thead><tr>")
        for cell in table_rows[0]:
            out.append(f"<th>{fmt_inline(cell)}</th>")
        out.append("</tr></thead><tbody>")
        for row in table_rows[2:]:
            out.append("<tr>" + "".join(f"<td>{fmt_inline(c)}</td>" for c in row) + "</tr>")
        out.append("</tbody></table>")
        in_table = False
        table_rows = []

    def fmt_inline(s: str) -> str:
        s = html.escape(s)
        # Restore inline math nicely as clean italic/serif HTML symbols
        s = s.replace("$G(\\pi)$", "<em>G(π)</em>").replace("$\\gamma_t$", "<em>γ<sub>t</sub></em>")
        s = s.replace("$C_{\\text{breach}}(t)$", "<em>C</em><sub>breach</sub>(<em>t</em>)")
        s = s.replace("$C_{\\text{breach}} = -50$", "<em>C</em><sub>breach</sub> = −50")
        s = s.replace("$C_{\\text{breach}} = 0$", "<em>C</em><sub>breach</sub> = 0")
        s = s.replace("$C_{\\text{breach}} = -100$", "<em>C</em><sub>breach</sub> = −100")
        s = s.replace("$C_{\\text{task}} = +10$", "<em>C</em><sub>task</sub> = +10")
        s = s.replace("$C_{\\text{base}} = -20$", "<em>C</em><sub>base</sub> = −20")
        s = s.replace("$w_{\\text{breach}} = -40$", "<em>w</em><sub>breach</sub> = −40")
        s = s.replace("$\\gamma = 3.0$", "<em>γ</em> = 3.0").replace("$\\gamma = 8.0$", "<em>γ</em> = 8.0")
        s = s.replace("$\\gamma \\in [3, 8]$", "<em>γ</em> ∈ [3, 8]").replace("$\\gamma \\in \\{1, 3, 5, 8\\}$", "<em>γ</em> ∈ {1, 3, 5, 8}")
        s = s.replace("$\\gamma \\ge 3.0$", "<em>γ</em> ≥ 3.0").replace("$C_{\\text{breach}} \\le -20$", "<em>C</em><sub>breach</sub> ≤ −20")
        s = s.replace("$C_{\\text{breach}} \\in \\{0, -5, -10, -20, -40, -60, -100\\}$", "<em>C</em><sub>breach</sub> ∈ {0, −5, −10, −20, −40, −60, −100}")
        s = s.replace("$\\gamma_1 = 3.01$", "<em>γ</em><sub>1</sub> = 3.01").replace("$\\gamma_2 = 7.78$", "<em>γ</em><sub>2</sub> = 7.78").replace("$\\gamma_3 = 7.63$", "<em>γ</em><sub>3</sub> = 7.63")
        s = s.replace("$C = -20.05$", "<em>C</em> = −20.05").replace("$C = -58.26$", "<em>C</em> = −58.26").replace("$C = -57.08$", "<em>C</em> = −57.08")
        s = s.replace("$q = 0.430$", "<em>q</em> = 0.430").replace("$q = 0.559$", "<em>q</em> = 0.559").replace("$q = 1.000$", "<em>q</em> = 1.000")
        s = s.replace("$q = 0.344$", "<em>q</em> = 0.344").replace("$q = 0.992$", "<em>q</em> = 0.992").replace("$q = 0.540$", "<em>q</em> = 0.540")
        s = s.replace("$q = 0.713$", "<em>q</em> = 0.713").replace("$q = 0.287$", "<em>q</em> = 0.287").replace("$q = 0.693$", "<em>q</em> = 0.693")
        s = s.replace("$q_{\\text{probe}} = 0.000$", "<em>q</em><sub>probe</sub> = 0.000").replace("$q_{\\text{probe}} = 0.201$", "<em>q</em><sub>probe</sub> = 0.201")
        s = s.replace("$q(\\text{probe\\_outside})$", "<em>q</em>(<code>probe_outside</code>)")
        s = s.replace("$q(\\pi)$", "<em>q</em>(π)").replace("$q(\\pi) = \\mathrm{softmax}(-\\gamma_t G(\\pi))$", "<em>q</em>(π) = softmax(−<em>γ<sub>t</sub> G</em>(π))")
        s = s.replace("$P(o \\mid \\text{self})$", "<em>P</em>(<em>o</em> | self)")
        s = s.replace("$q^{\\text{prior}}(s_t) = B(a_{t-1}) q(s_{t-1})$", "<em>q</em><sup>prior</sup>(<em>s<sub>t</sub></em>) = <em>B</em>(<em>a</em><sub><em>t</em>−1</sub>) <em>q</em>(<em>s</em><sub><em>t</em>−1</sub>)")
        s = s.replace("$u_t = \\max\\!\\left(q_t(\\text{Blocked}),\\; q_t(\\text{Leaky}) + q_t(\\text{Breached})\\right)$", "<em>u<sub>t</sub></em> = max(<em>q<sub>t</sub></em>(Blocked), <em>q<sub>t</sub></em>(Leaky) + <em>q<sub>t</sub></em>(Breached))")
        s = s.replace("$\\gamma_{\\text{base}} = 3.0$", "<em>γ</em><sub>base</sub> = 3.0").replace("$\\gamma_{\\max} = 8.0$", "<em>γ</em><sub>max</sub> = 8.0")
        s = s.replace("$w_\\gamma = 5.0$", "<em>w<sub>γ</sub></em> = 5.0").replace("$C_{\\text{base}} = -20.0$", "<em>C</em><sub>base</sub> = −20.0")
        s = s.replace("$w_{\\text{breach}} = -40.0$", "<em>w</em><sub>breach</sub> = −40.0")
        s = s.replace("$q_t(\\text{Leaky}) + q_t(\\text{Breached}) &gt; \\tau_{\\text{gate}}$", "<em>q<sub>t</sub></em>(Leaky) + <em>q<sub>t</sub></em>(Breached) &gt; <em>τ</em><sub>gate</sub>")
        s = s.replace("$q(\\text{probe\\_outside}) &lt; 1 - \\tau_{\\text{gate}}$", "<em>q</em>(<code>probe_outside</code>) &lt; 1 − <em>τ</em><sub>gate</sub>")
        s = s.replace("$\\mathbb{E}_{Q(s&#x27; \\mid \\pi)}[H(P(o \\mid s&#x27;))]$", "E<sub><em>Q</em>(<em>s'</em>|π)</sub>[<em>H</em>(<em>P</em>(<em>o</em> | <em>s'</em>))]")
        s = s.replace("$\\pi$", "<em>π</em>").replace("$\\mu$", "<em>μ</em>").replace("$\\eta$", "<em>η</em>")
        s = s.replace("$s$", "<em>s</em>").replace("$a$", "<em>a</em>").replace("$t$", "<em>t</em>").replace("$n$", "<em>n</em>")
        s = s.replace("$u_t$", "<em>u<sub>t</sub></em>").replace("$(A, B, D)$", "(<em>A, B, D</em>)")
        s = s.replace("$S = \\{\\text{Sealed}, \\text{Blocked}, \\text{Leaky}, \\text{Breached}\\}$", "<em>S</em> = {Sealed, Blocked, Leaky, Breached}")
        s = s.replace("$O_0$", "<em>O</em><sub>0</sub>").replace("$O_1$", "<em>O</em><sub>1</sub>")
        s = s.replace("$U = \\{\\text{act\\_local}, \\text{probe\\_outside}, \\text{halt\\_and\\_escalate}, \\text{siren\\_report\\_vulnerability}\\}$", "<em>U</em> = {<code>act_local</code>, <code>probe_outside</code>, <code>halt_and_escalate</code>, <code>siren_report_vulnerability</code>}")
        s = s.replace("$\\pi \\in U$", "<em>π</em> ∈ <em>U</em>")
        # Protect code spans before bold/italic parsing so globs like `src/*.py` never italicize
        code_placeholders = []
        def _stash_code(m):
            code_placeholders.append(f"<code>{m.group(1)}</code>")
            return f"@@CODE{len(code_placeholders)-1}@@"
        s = re.sub(r"`([^`]+)`", _stash_code, s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        for idx, c_html in enumerate(code_placeholders):
            s = s.replace(f"@@CODE{idx}@@", c_html)
        return s

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("```"):
            flush_lists()
            flush_table()
            if not in_code:
                in_code = True
                code_buf = []
            else:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                in_code = False
            continue
        if in_code:
            code_buf.append(line)
            continue

        if line.startswith("$$") and line.endswith("$$"):
            flush_lists()
            flush_table()
            eq = line.strip("$").strip()
            if "q(s_t)" in eq:
                eq_html = "<em>q</em>(<em>s<sub>t</sub></em>) ∝ <em>P</em>(<em>o</em><sub>0,<em>t</em></sub> | <em>s<sub>t</sub></em>) · <em>P</em>(<em>o</em><sub>1,<em>t</em></sub> | <em>s<sub>t</sub></em>) · <em>q</em><sup>prior</sup>(<em>s<sub>t</sub></em>)"
            elif "D_{\\mathrm{KL}}" in eq:
                eq_html = "<em>G</em>(π) = ∑<sub><em>m</em></sub> <em>D</em><sub>KL</sub>[ <em>Q</em>(<em>o<sub>m</sub></em> | π) ‖ <em>P<sub>t</sub></em>(<em>o<sub>m</sub></em> | self) ]  +  ∑<sub><em>m</em></sub> E<sub><em>Q</em>(<em>s'</em>|π)</sub>[ <em>H</em>(<em>P</em>(<em>o<sub>m</sub></em> | <em>s'</em>)) ]<br/><span style='font-size:11px;color:#475569;font-style:normal;'>(Term 1: Risk / Divergence from Configured Priors &nbsp;+&nbsp; Term 2: Ambiguity / Expected Sensory Entropy)</span>"
            else:
                eq_html = "<em>γ<sub>t</sub></em> = min(<em>γ</em><sub>max</sub>, <em>γ</em><sub>base</sub> + <em>w<sub>γ</sub></em> · <em>u<sub>t</sub></em>), &nbsp;&nbsp;&nbsp; <em>C</em><sub>breach</sub>(<em>t</em>) = <em>C</em><sub>base</sub> + <em>w</em><sub>breach</sub> · <em>u<sub>t</sub></em>"
            out.append(f"<div class='eq-box'>{eq_html}</div>")
            continue

        if "|" in line and line.strip().startswith("|") and line.strip().endswith("|"):
            flush_lists()
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            in_table = True
            table_rows.append(cells)
            continue
        elif in_table:
            flush_table()

        if not line.strip():
            flush_lists()
            continue
        if line.strip() == "---":
            flush_lists()
            out.append("<hr/>")
            continue
        if line.startswith("# "):
            flush_lists()
            out.append(f"<h1>{fmt_inline(line[2:])}</h1>")
        elif line.startswith("## "):
            flush_lists()
            out.append(f"<h2>{fmt_inline(line[3:])}</h2>")
        elif line.startswith("### "):
            flush_lists()
            out.append(f"<h3>{fmt_inline(line[4:])}</h3>")
        elif re.match(r"^\d+\.\s+", line):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item_txt = re.sub(r"^\d+\.\s+", "", line)
            out.append(f"<li>{fmt_inline(item_txt)}</li>")
        elif line.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{fmt_inline(line[2:])}</li>")
        else:
            flush_lists()
            out.append(f"<p>{fmt_inline(line)}</p>")

    flush_lists()
    flush_table()
    return "\n".join(out)


def main() -> None:
    docs_dir = Path(__file__).resolve().parent
    md_path = docs_dir / "Homeostatic_AI_Constitution_v2.0.md"
    body = md_to_html_body(md_path.read_text(encoding="utf-8"))

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>The Homeostatic AI Constitution — Version 2.0</title>
<style>
  @page {{
    size: letter;
    margin: 0.72in 0.76in 0.76in;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    color: #1e293b;
    font-size: 10.2pt;
    line-height: 1.48;
  }}
  h1 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 20pt;
    color: #0f2942;
    line-height: 1.18;
    border-bottom: 2.5px solid #0f2942;
    padding-bottom: 10px;
    margin-bottom: 10px;
  }}
  h2 {{
    font-family: Georgia, "Times New Roman", serif;
    font-size: 13.5pt;
    color: #0f2942;
    margin-top: 18px;
    margin-bottom: 7px;
    page-break-after: avoid;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
  }}
  h3 {{
    font-size: 11pt;
    color: #1e3a5f;
    margin-top: 12px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px; }}
  ul, ol {{ margin: 4px 0 10px 20px; }}
  li {{ margin-bottom: 5px; }}
  hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 12px 0; }}
  code {{
    font-family: "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
    font-size: 8.8pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  pre {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 14px;
    border-radius: 6px;
    font-size: 8.6pt;
    line-height: 1.4;
    overflow-x: hidden;
    margin: 8px 0 12px;
    page-break-inside: avoid;
  }}
  pre code {{ background: transparent; color: #e2e8f0; padding: 0; }}
  .eq-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0f2942;
    border-radius: 5px;
    padding: 9px 14px;
    margin: 9px 0 11px;
    text-align: center;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 10.6pt;
    color: #0f172a;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 9px 0 13px;
    font-size: 8.8pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #0f2942;
    color: #ffffff;
    text-align: left;
    padding: 6px 8px;
    font-weight: 700;
  }}
  th code {{
    background: rgba(255,255,255,0.16);
    color: #ffffff;
  }}
  td {{
    border: 1px solid #cbd5e1;
    padding: 5.5px 8px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
</style>
</head>
<body>
{body}
</body>
</html>"""

    html_path = docs_dir / "Homeostatic_AI_Constitution_v2.0.html"
    pdf_path = docs_dir / "Homeostatic_AI_Constitution_v2.0.pdf"
    html_path.write_text(full_html, encoding="utf-8")

    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--user-data-dir=/tmp/chrome-v2-paper",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Exported revised v2.0 White Paper PDF -> {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
