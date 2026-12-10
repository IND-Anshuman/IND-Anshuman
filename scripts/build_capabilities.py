"""Write assets/capabilities-{dark,light}.svg: what I can build, each ability wired to its proof.

A hub sends signals down six wires to six abilities. Every ability names the
repositories that demonstrate it, so the map is a claim plus its evidence.
Edit ABILITIES to change it. Run: python scripts/build_capabilities.py
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 600
HUB = (600, 300)
BOX_W, BOX_H = 410, 92

# (ability, what it means in practice, proof repositories)
ABILITIES = [
    ("Self-checking agents", "plan, verify and correct their own steps", "SEARCHOps · blog-BRAIN-AI"),
    ("Memory & retrieval", "GraphRAG and multi-tier agent memory", "Nsure_graph_AI · git-GRAPH"),
    ("Ever-changing web data", "crawling, extraction, anti-bot handling", "adaptiveSCRAPE · SEARCHOps"),
    ("LLM infrastructure", "caching, budgets, parsing; Rust under Python", "parry · beacon"),
    ("Indic speech & language", "TTS in 22+ languages, code-mixed translation", "Indie-VOICE · Bharat_Translate"),
    ("Products, end to end", "FastAPI services, vision, shipped to deadlines", "MetaForge · WAREOps · Gram at Kalp"),
]

THEMES = {
    "dark": dict(bg="#07090c", panel="#0b1015", border="#1f2b36", text="#e8eef2", muted="#9eaebb",
                 cold="#5fbdbf", warm="#f0a94e", wire="#1d3a40"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#0f1720", muted="#4b5a66",
                  cold="#0f5e66", warm="#b86a12", wire="#c9dfe1"),
}


def layout() -> list[tuple[float, float, int]]:
    """Box centre and side (-1 left, +1 right) for each ability."""
    ys = (110, 300, 490)
    left = [(28 + BOX_W / 2, y, -1) for y in ys]
    right = [(W - 28 - BOX_W / 2, y, 1) for y in ys]
    return [left[0], right[0], left[1], right[1], left[2], right[2]]


def build(t: dict, font_b64: str) -> str:
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    sans = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    hx, hy = HUB
    wires, pulses, boxes = [], [], []
    for i, ((title, desc, proof), (cx, cy, side)) in enumerate(zip(ABILITIES, layout())):
        x0, x1 = hx + side * 54, cx - side * BOX_W / 2
        mid = (x0 + x1) / 2
        d = f"M{x0:.0f} {hy} C{mid:.0f} {hy} {mid:.0f} {cy} {x1:.0f} {cy}"
        accent = t["warm"] if i % 3 == 0 else t["cold"]
        wires.append(
            f'<path id="w{i}" d="{d}" fill="none" stroke="{t["wire"]}" stroke-width="2"/>'
            f'<path d="{d}" fill="none" stroke="{accent}" stroke-width="2" stroke-opacity=".55" pathLength="1" '
            f'stroke-dasharray="1" class="draw" style="animation-delay:{0.3 + i * 0.12:.2f}s"/>'
        )
        for j in range(2):
            pulses.append(
                f'<circle r="3.5" fill="{accent}"><animateMotion dur="2.8s" begin="{1.2 + i * 0.37 + j * 1.4:.2f}s" '
                f'repeatCount="indefinite" keyPoints="0;1" keyTimes="0;1" calcMode="linear"><mpath href="#w{i}"/></animateMotion>'
                f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="2.8s" '
                f'begin="{1.2 + i * 0.37 + j * 1.4:.2f}s" repeatCount="indefinite"/></circle>'
            )
        bx, by = cx - BOX_W / 2, cy - BOX_H / 2
        boxes.append(
            f'<g class="pop" style="animation-delay:{0.7 + i * 0.12:.2f}s">'
            f'<rect x="{bx:.0f}" y="{by:.0f}" width="{BOX_W}" height="{BOX_H}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
            f'<rect x="{bx:.0f}" y="{by + 18:.0f}" width="3" height="{BOX_H - 36}" rx="1.5" fill="{accent}"/>'
            f'<text x="{bx + 22:.0f}" y="{by + 32:.0f}" class="ti">{escape(title)}</text>'
            f'<text x="{bx + 22:.0f}" y="{by + 54:.0f}" class="de">{escape(desc)}</text>'
            f'<text x="{bx + 22:.0f}" y="{by + 76:.0f}" class="pr" fill="{accent}">→ {escape(proof)}</text></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">What I can build, and the proof</title>
<desc id="d">{escape("; ".join(f"{a}: {d} (see {p})" for a, d, p in ABILITIES))}.</desc>
<defs><style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font_b64}) format('woff2')}}
.ti{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:17px;fill:{t['text']}}}
.de{{font-family:{sans};font-size:14.5px;fill:{t['muted']}}}
.pr{{font-family:{mono};font-size:13.5px}}
.mono{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:30px;fill:{t['text']}}}
.draw{{stroke-dashoffset:0;animation:draw 1s ease-out backwards}}
.pop{{animation:pop .6s cubic-bezier(.2,.8,.2,1.1) backwards}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 3s ease-out infinite}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes pop{{from{{opacity:0;transform:translateY(8px)}}}}
@keyframes ring{{from{{opacity:.5;transform:scale(1)}}to{{opacity:0;transform:scale(1.9)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
{''.join(wires)}
<circle class="ring" cx="{hx}" cy="{hy}" r="52" fill="none" stroke="{t['cold']}" stroke-width="1.5"/>
<circle class="ring" cx="{hx}" cy="{hy}" r="52" fill="none" stroke="{t['warm']}" stroke-width="1.5" style="animation-delay:1.5s"/>
<circle cx="{hx}" cy="{hy}" r="52" fill="{t['panel']}" stroke="{t['cold']}" stroke-width="2"/>
<text x="{hx}" y="{hy + 11}" text-anchor="middle" class="mono">AS</text>
{''.join(pulses)}
{''.join(boxes)}
</svg>
"""


if __name__ == "__main__":
    font = base64.b64encode((ROOT / "assets" / "syne-800.woff2").read_bytes()).decode("ascii")
    for name, theme in THEMES.items():
        out = ROOT / "assets" / f"capabilities-{name}.svg"
        out.write_text(build(theme, font), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")
