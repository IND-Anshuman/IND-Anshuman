"""Write assets/journey-{dark,light}.svg: how I got here, milestone by milestone.

Dates come from repository creation dates, merged pull requests and the
experience entries on anshumanbuilds.dev. The line draws left to right, each
milestone lands as the line reaches it, and "now" keeps pulsing.
Edit MILESTONES to change it. Run: python scripts/build_journey.py
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 440
AXIS = 222
X0, X1 = 122, 1078
DRAW = 3.2  # seconds for the line to cross

# (when, title, two short detail lines)
MILESTONES = [
    ("JUL 2025", "First merged PRs", ("BitByte Summer of Code,", "two frontends")),
    ("JUL 2025", "Hackathon RAG", ("query retrieval over", "insurance policies")),
    ("OCT 2025", "Indic speech", ("TTS in 22+ languages,", "code-mixed translation")),
    ("NOV 2025", "Writing agents", ("multi-agent system that", "researches and drafts blogs")),
    ("DEC 2025", "GraphRAG", ("1K+ node graph from", "100+ policy documents")),
    ("MAY 2026", "Intern, Kalp", ("shipped Gram features", "across app and web")),
    ("JUL 2026", "Agent memory", ("5 LangGraph agents with", "four-tier memory")),
    ("OCT 2026", "Rust under Python", ("two libraries on PyPI,", "hot paths in Rust")),
    ("NOV 2026", "Upstream", ("merged into pgmpy,", "causal reasoning toolkit")),
    ("NOW", "Next", ("looking for an AI/ML", "engineering internship")),
]

THEMES = {
    "dark": dict(bg="#07090c", border="#1f2b36", text="#e8eef2", muted="#9eaebb", subtle="#76858f",
                 cold="#5fbdbf", warm="#f0a94e", track="#16212a"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#0f1720", muted="#4b5a66", subtle="#6b7882",
                  cold="#0f5e66", warm="#b86a12", track="#e3e9ee"),
}


def build(t: dict, font_b64: str) -> str:
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    sans = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    n = len(MILESTONES)
    step = (X1 - X0) / (n - 1)
    marks = []
    for i, (when, title, (d1, d2)) in enumerate(MILESTONES):
        x = X0 + i * step
        arrive = 0.2 + DRAW * i / (n - 1)
        up = i % 2 == 0
        last = i == n - 1
        colour = t["warm"] if last else t["cold"]
        stem_y = AXIS - 26 if up else AXIS + 26
        ty = AXIS - 128 if up else AXIS + 58
        anchor, tx = "middle", x
        ring = (f'<circle class="ring" cx="{x:.0f}" cy="{AXIS}" r="9" fill="none" stroke="{colour}" stroke-width="2"/>'
                if last else "")
        marks.append(
            f'<g class="pop" style="animation-delay:{arrive:.2f}s">{ring}'
            f'<line x1="{x:.0f}" y1="{AXIS}" x2="{x:.0f}" y2="{stem_y}" stroke="{t["border"]}" stroke-width="1.5"/>'
            f'<circle cx="{x:.0f}" cy="{AXIS}" r="{7 if last else 6}" fill="{t["bg"]}" stroke="{colour}" stroke-width="3"/>'
            f'<text x="{tx:.0f}" y="{ty}" text-anchor="{anchor}" class="when" fill="{colour}">{escape(when)}</text>'
            f'<text x="{tx:.0f}" y="{ty + 24}" text-anchor="{anchor}" class="ti">{escape(title)}</text>'
            f'<text x="{tx:.0f}" y="{ty + 46}" text-anchor="{anchor}" class="de">{escape(d1)}</text>'
            f'<text x="{tx:.0f}" y="{ty + 64}" text-anchor="{anchor}" class="de">{escape(d2)}</text></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">How I got here</title>
<desc id="d">{escape("; ".join(f"{w.title()}: {ti}, {a} {b}" for w, ti, (a, b) in MILESTONES))}.</desc>
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t['cold']}"/><stop offset=".85" stop-color="{t['cold']}"/><stop offset="1" stop-color="{t['warm']}"/></linearGradient>
<style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font_b64}) format('woff2')}}
.ti{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:15.5px;fill:{t['text']}}}
.de{{font-family:{sans};font-size:13px;fill:{t['muted']}}}
.when{{font-family:{mono};font-size:12.5px;letter-spacing:1.5px}}
.h{{font-family:{mono};font-size:15px;letter-spacing:2.5px;fill:{t['cold']}}}
.line{{stroke-dashoffset:0;animation:draw {DRAW}s linear .2s backwards}}
.pop{{transform-box:fill-box;animation:pop .5s cubic-bezier(.2,.8,.2,1.2) backwards}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out {DRAW + 0.4:.1f}s infinite}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes pop{{from{{opacity:0;transform:translateY(6px)}}}}
@keyframes ring{{from{{opacity:.8;transform:scale(1)}}to{{opacity:0;transform:scale(2.6)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
<text x="40" y="44" class="h">HOW I GOT HERE</text>
<line x1="{X0}" y1="{AXIS}" x2="{X1}" y2="{AXIS}" stroke="{t['track']}" stroke-width="4" stroke-linecap="round"/>
<line class="line" x1="{X0}" y1="{AXIS}" x2="{X1}" y2="{AXIS}" stroke="url(#g)" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1"/>
{''.join(marks)}
</svg>
"""


if __name__ == "__main__":
    font = base64.b64encode((ROOT / "assets" / "syne-800.woff2").read_bytes()).decode("ascii")
    for name, theme in THEMES.items():
        out = ROOT / "assets" / f"journey-{name}.svg"
        out.write_text(build(theme, font), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")
