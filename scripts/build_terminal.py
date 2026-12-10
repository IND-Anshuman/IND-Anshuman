"""Write assets/terminal.svg: a looping, two-scene terminal session about me.

Scene 1: who I am and what pulls me in. Scene 2: track record and what's next.
Every line restates what anshumanbuilds.dev and the résumé already say.
Commands type out with SMIL, output appears at once, scenes swap, then loop.
Run: python scripts/build_terminal.py   (stdlib only)
"""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "terminal.svg"

W = 1200
CHAR = 9.03      # advance width of a 15px monospace glyph
LINE = 25
TOP = 92
TYPE_SPEED = 0.032
HOLD = 3.2       # seconds a finished scene stays on screen

C = dict(bg="#07090c", bar="#0d1218", border="#1f2b36", text="#e8eef2", muted="#9eaebb",
         subtle="#76858f", cold="#5fbdbf", warm="#f0a94e", ok="#7fd49b", err="#ff7b72")

# (prompt, text, kind, pause before the line)
SCENES = [
    ("anshuman@iiitdmj: ~", [
        ("$ ", "whoami", "cmd", 0.6),
        ("", "Anshuman Singh · AI/ML engineer · B.Tech ECE, IIITDM Jabalpur (2024–2028)", "hi", 0.4),
        ("$ ", "cat ~/what-pulls-me-in.md", "cmd", 0.7),
        ("", "# the engineering around the model", "head", 0.4),
        ("", "- agents that plan, check and correct their own steps", "out", 0.25),
        ("", "- memory: agents that remember what they learned earlier", "out", 0.25),
        ("", "- tool use done safely, through the Model Context Protocol", "out", 0.25),
        ("", "- verifying an answer before it is returned", "out", 0.25),
        ("", "- the plumbing: crawling sites that keep changing, APIs with clear contracts", "out", 0.25),
        ("$ ", "echo $STACK", "cmd", 0.6),
        ("", "Python · Rust · LangGraph · Neo4j · FastAPI · Qdrant · TypeScript", "ok", 0.3),
    ]),
    ("anshuman@iiitdmj: ~/track-record", [
        ("$ ", "ls ~/track-record", "cmd", 0.6),
        ("", "kalp-intelligence/   software development intern, May–Jul 2026: shipped Gram features, app and web", "out", 0.4),
        ("", "cyhi-hackathon/      winner: AI team-recommendation engine used by 50+ participants", "out", 0.25),
        ("", "pgmpy/               merged upstream into the causal-reasoning toolkit", "out", 0.25),
        ("", "pypi/                two LLM-infrastructure libraries with Rust cores, published on PyPI", "out", 0.25),
        ("$ ", "cat ~/certs", "cmd", 0.7),
        ("", "MCP: Rich-Context AI Apps (Anthropic × DeepLearning.AI) · A2A protocol · Master RAG", "out", 0.3),
        ("$ ", "echo $NEXT", "cmd", 0.7),
        ("", "Looking for an AI/ML engineering internship → anshumanbuilds.dev", "hi", 0.4),
    ]),
]


def colour(kind: str) -> str:
    return {"cmd": C["text"], "ok": C["ok"], "out": C["muted"], "note": C["subtle"], "err": C["err"],
            "head": C["cold"], "hi": C["warm"]}[kind]


def timeline() -> tuple[list[list[tuple[float, float]]], list[tuple[float, float]], float]:
    """Start/end time of each line, and the window each scene is on screen."""
    t, lines, windows = 0.0, [], []
    for _, script in SCENES:
        start, rows = t, []
        for _, text, kind, pause in script:
            t += pause
            end = t + (len(text) * TYPE_SPEED if kind == "cmd" else 0.01)
            rows.append((t, end))
            t = end
        t += HOLD
        lines.append(rows)
        windows.append((start, t))
    return lines, windows, t


def build() -> str:
    times, windows, cycle = timeline()
    k = lambda s: f"{max(0.0, min(1.0, s / cycle)):.4f}"
    defs, scenes = [], []
    rows_max = max(len(s) for _, s in SCENES)
    for si, ((title, script), rows, (ws, we)) in enumerate(zip(SCENES, times, windows)):
        parts = []
        for li, ((prompt, text, kind, _), (start, end)) in enumerate(zip(script, rows)):
            y = TOP + li * LINE
            px = 40 + len(prompt) * CHAR
            width = len(text) * CHAR + 4
            cid = f"c{si}_{li}"
            defs.append(
                f'<clipPath id="{cid}"><rect x="{px - 1:.1f}" y="{y - 18}" width="0" height="{LINE}">'
                f'<animate attributeName="width" values="0;0;{width:.0f};{width:.0f};0;0" '
                f'keyTimes="0;{k(start)};{k(end)};{k(we - 0.02)};{k(we - 0.01)};1" dur="{cycle:.2f}s" repeatCount="indefinite"/>'
                f'</rect></clipPath>'
            )
            if prompt:
                pc = C["cold"] if prompt == "$ " else C["warm"]
                parts.append(
                    f'<text x="40" y="{y}" fill="{pc}" opacity="0">{escape(prompt)}'
                    f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
                    f'keyTimes="0;{k(start - 0.05)};{k(start - 0.04)};{k(we - 0.02)};{k(we - 0.01)};1" '
                    f'dur="{cycle:.2f}s" repeatCount="indefinite"/></text>'
                )
            italic = 'font-style="italic" ' if kind == "note" else ""
            parts.append(
                f'<text x="{px:.1f}" y="{y}" fill="{colour(kind)}" clip-path="url(#{cid})" '
                f'{italic}xml:space="preserve">{escape(text)}</text>'
            )
        vis = (f'values="0;0;1;1;0" keyTimes="0;{k(ws)};{k(ws + 0.01)};{k(we - 0.02)};1"'
               if ws > 0 else f'values="1;1;0;0" keyTimes="0;{k(we - 0.01)};{k(we)};1"')
        scenes.append(
            f'<g opacity="{1 if si == 0 else 0}"><animate attributeName="opacity" {vis} dur="{cycle:.2f}s" repeatCount="indefinite"/>'
            f'<text x="{W / 2}" y="28" text-anchor="middle" fill="{C["subtle"]}" font-size="13">{escape(title)}</text>'
            f'{"".join(parts)}</g>'
        )
    H = TOP + rows_max * LINE + 10
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">A terminal session about Anshuman Singh</title>
<desc id="d">whoami: Anshuman Singh, AI/ML engineer, B.Tech ECE at IIITDM Jabalpur. Interests: agents that check their own steps, agent memory, safe tool use through MCP, verified answers, crawling and API plumbing. Stack: Python, Rust, LangGraph, Neo4j, FastAPI, Qdrant, TypeScript. Track record: intern at Kalp Intelligence, CYHI Hackathon winner, merged into pgmpy, two Rust-core libraries on PyPI. Next: looking for an AI/ML engineering internship.</desc>
<defs>{''.join(defs)}<style>text{{font-family:{mono};font-size:15px}}</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="14" fill="{C['bg']}" stroke="{C['border']}" stroke-width="1.5"/>
<path d="M.75 46V14.75A14 14 0 0 1 14.75 .75h{W - 29.5}a14 14 0 0 1 14 14V46z" fill="{C['bar']}"/>
<line x1="0" y1="46" x2="{W}" y2="46" stroke="{C['border']}" stroke-width="1.5"/>
<circle cx="28" cy="23" r="6.5" fill="#ff5f57"/><circle cx="50" cy="23" r="6.5" fill="#febc2e"/><circle cx="72" cy="23" r="6.5" fill="#28c840"/>
{''.join(scenes)}
</svg>
"""


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    _, _, cycle = timeline()
    print(f"wrote {OUT.relative_to(ROOT)} (loop {cycle:.1f}s)")
