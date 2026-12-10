"""Write assets/banner.svg: the animated header for the GitHub profile README.

The name is set in Syne ExtraBold (SIL OFL), embedded as a base64 woff2 so it
renders the same everywhere GitHub shows the image. The right side is a small
knowledge graph in the portfolio's palette: edges draw in, then the warm nodes
pulse. Base styles are the final frame, so with reduced motion (or a renderer
that ignores CSS animation) the banner is still complete.

Run: python scripts/build_banner.py   (stdlib only)
"""

from __future__ import annotations

import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "syne-800.woff2"
OUT = ROOT / "assets" / "banner.svg"

W, H = 1200, 360
C = {
    "bg": "#07090c",
    "border": "#1f2b36",
    "text": "#e8eef2",
    "muted": "#9eaebb",
    "subtle": "#76858f",
    "cold": "#5fbdbf",
    "warm": "#f0a94e",
    "dim": "#2d4450",
}

# Hand-placed graph: (x, y, radius, tone). Index 0 is the hub.
NODES = [
    (930, 182, 9, "warm"),
    (845, 108, 5, "cold"),
    (1012, 96, 6, "warm"),
    (1090, 168, 5, "cold"),
    (1060, 262, 6, "warm"),
    (960, 292, 4, "cold"),
    (842, 262, 5, "cold"),
    (790, 178, 4, "dim"),
    (1138, 82, 3, "dim"),
    (1150, 250, 3, "dim"),
    (905, 44, 3, "dim"),
    (760, 300, 3, "dim"),
    (1000, 196, 3, "cold"),
    (880, 222, 3, "cold"),
]
EDGES = [
    (0, 1, "cold"), (0, 2, "warm"), (0, 3, "cold"), (0, 4, "warm"), (0, 5, "cold"),
    (0, 6, "cold"), (0, 12, "cold"), (0, 13, "cold"), (1, 7, "dim"), (1, 10, "dim"),
    (2, 8, "dim"), (2, 3, "cold"), (3, 9, "dim"), (4, 9, "dim"), (4, 5, "cold"),
    (6, 11, "dim"), (6, 7, "dim"), (12, 3, "dim"), (13, 6, "dim"), (2, 10, "dim"),
]
TONE = {"warm": C["warm"], "cold": C["cold"], "dim": C["dim"]}


def edge_svg(i: int, a: int, b: int, tone: str) -> str:
    x1, y1 = NODES[a][:2]
    x2, y2 = NODES[b][:2]
    length = math.hypot(x2 - x1, y2 - y1)
    opacity = 0.75 if tone == "cold" else 0.6 if tone == "warm" else 0.9
    delay = 0.35 + i * 0.06
    return (
        f'<line class="edge" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{TONE[tone]}" '
        f'stroke-opacity="{opacity}" stroke-width="1.6" stroke-dasharray="{length:.1f}" '
        f'style="--len:{length:.1f};animation-delay:{delay:.2f}s"/>'
    )


def node_svg(i: int, x: int, y: int, r: int, tone: str) -> str:
    delay = 0.25 + i * 0.05
    halo = ""
    if tone == "warm":
        halo = (
            f'<circle class="halo" cx="{x}" cy="{y}" r="{r * 2.4:.1f}" fill="{C["warm"]}" '
            f'style="animation-delay:{1.6 + i * 0.35:.2f}s"/>'
        )
    return (
        f'{halo}<circle class="node" cx="{x}" cy="{y}" r="{r}" fill="{TONE[tone]}" '
        f'style="transform-origin:{x}px {y}px;animation-delay:{delay:.2f}s"/>'
    )


def build() -> str:
    font = base64.b64encode(FONT.read_bytes()).decode("ascii")
    edges = "".join(edge_svg(i, a, b, t) for i, (a, b, t) in enumerate(EDGES))
    nodes = "".join(node_svg(i, *n) for i, n in enumerate(NODES))
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    sans = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Anshuman Singh</title>
<desc id="d">AI/ML engineer. LLM infrastructure, retrieval and agents, in Python and Rust.</desc>
<defs>
<radialGradient id="glow" cx="78%" cy="50%" r="46%">
<stop offset="0" stop-color="{C['cold']}" stop-opacity=".18"/>
<stop offset="1" stop-color="{C['bg']}" stop-opacity="0"/>
</radialGradient>
<style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font}) format('woff2')}}
.name{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:66px;letter-spacing:.5px;fill:{C['text']}}}
.eyebrow{{font-family:{mono};font-size:17px;letter-spacing:3px;fill:{C['cold']}}}
.role{{font-family:{sans};font-size:21px;fill:{C['muted']}}}
.host{{font-family:{mono};font-size:16px;fill:{C['subtle']}}}
.rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) backwards}}
.edge{{stroke-dashoffset:0;animation:draw 1.1s ease-out backwards}}
.node{{animation:pop .5s cubic-bezier(.3,1.6,.5,1) backwards}}
.halo{{opacity:.16;animation:pulse 3.2s ease-in-out infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(18px)}}}}
@keyframes draw{{from{{stroke-dashoffset:var(--len)}}}}
@keyframes pop{{from{{opacity:0;transform:scale(.2)}}}}
@keyframes pulse{{0%,100%{{opacity:.16}}50%{{opacity:.34}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="{C['bg']}"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#glow)"/>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="17.5" fill="none" stroke="{C['border']}" stroke-width="1.5"/>
<g>{edges}{nodes}</g>
<circle class="rise" cx="70" cy="78" r="6" fill="{C['cold']}"/>
<text class="eyebrow rise" x="88" y="84">AI/ML ENGINEER · INDIA</text>
<text class="name rise" x="62" y="164" style="animation-delay:.12s">ANSHUMAN</text>
<text class="name rise" x="62" y="232" style="animation-delay:.24s">SINGH</text>
<text class="role rise" x="64" y="280" style="animation-delay:.4s">LLM infrastructure, retrieval and agents, in Python and Rust.</text>
<circle class="rise" cx="68" cy="318" r="4" fill="{C['warm']}" style="animation-delay:.5s"/>
<text class="host rise" x="82" y="323" style="animation-delay:.5s">anshumanbuilds.dev</text>
</svg>
"""


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
