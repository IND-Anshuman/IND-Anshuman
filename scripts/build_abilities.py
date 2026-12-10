"""Write assets/ability-{agents,graphrag,crawler}-{dark,light}.svg: three abilities, shown working.

Each diagram loops a short story built from the project's own README or case
study, so the motion explains how the system thinks rather than decorating it:

  agents    SEARCHOps: planner -> search -> fetch -> verifier -> critic -> report,
            with a reflection loop and shared memory. Verdicts and citations are
            decided in code, and refuted claims are dropped.
  graphrag  Nsure Graph AI: vector search finds the exclusion, the graph walk
            reaches the carve-back that restores cover, then a two-stage rerank.
  crawler   adaptiveSCRAPE: cheap HTTP first, escalate when blocked; when a site
            changes, rank selector candidates, canary-test, promote a new version.

Run: python scripts/build_abilities.py   (stdlib only)
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 450
MONO = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

THEMES = {
    "dark": dict(bg="#07090c", panel="#0b1015", border="#1f2b36", text="#e8eef2", muted="#9eaebb",
                 subtle="#76858f", cold="#5fbdbf", warm="#f0a94e", wire="#1d3a40", ok="#7fd49b",
                 err="#ff7b72", glow="#5fbdbf22"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#0f1720", muted="#4b5a66",
                  subtle="#6b7882", cold="#0f5e66", warm="#b86a12", wire="#c9dfe1", ok="#1a7f37",
                  err="#cf222e", glow="#0f5e6618"),
}


class Story:
    """Collects timed CSS keyframes and SMIL packets for one looping diagram."""

    def __init__(self, period: float):
        self.T = period
        self.css: list[str] = []
        self.n = 0

    def _p(self, s: float) -> str:
        return f"{max(0.0, min(100.0, s / self.T * 100)):.2f}%"

    def _name(self) -> str:
        self.n += 1
        return f"k{self.n}"

    def show(self, a: float, b: float | None = None, base: float = 0.0, fade: float = 0.3) -> str:
        """style= value: invisible (or `base`) until a, fully visible a..b, then back."""
        b = self.T - 0.35 if b is None else min(b, self.T - 0.35)
        k = self._name()
        self.css.append(
            f"@keyframes {k}{{0%,{self._p(a)}{{opacity:{base}}}{self._p(a + fade)},{self._p(b)}{{opacity:1}}"
            f"{self._p(b + fade)},100%{{opacity:{base}}}}}"
        )
        return f"opacity:{base};animation:{k} {self.T}s linear infinite"

    def draw(self, a: float, dur: float, until: float | None = None) -> str:
        """style= value for a path with pathLength=1 and dasharray=1: draws in from a, holds, resets."""
        until = self.T - 0.35 if until is None else until
        k = self._name()
        self.css.append(
            f"@keyframes {k}{{0%,{self._p(a)}{{stroke-dashoffset:1}}{self._p(a + dur)},{self._p(until)}"
            f"{{stroke-dashoffset:0}}{self._p(until + 0.2)},100%{{stroke-dashoffset:1}}}}"
        )
        return f"stroke-dashoffset:1;animation:{k} {self.T}s linear infinite"

    def grow(self, a: float, dur: float, frm: float = 0.0) -> str:
        """style= value for an element scaled horizontally from its left edge."""
        k = self._name()
        until = self.T - 0.35
        self.css.append(
            f"@keyframes {k}{{0%,{self._p(a)}{{transform:scaleX({frm})}}{self._p(a + dur)},{self._p(until)}"
            f"{{transform:scaleX(1)}}{self._p(until + 0.2)},100%{{transform:scaleX({frm})}}}}"
        )
        return f"transform-box:fill-box;transform-origin:left center;transform:scaleX({frm});animation:{k} {self.T}s linear infinite"

    def packet(self, path_id: str, a: float, b: float, colour: str, r: float = 4.5) -> str:
        """A dot that travels along path_id between a and b seconds, hidden otherwise."""
        ka, kb = a / self.T, b / self.T
        times = f"0;{ka:.4f};{kb:.4f};1"
        vis = f"0;{ka:.4f};{ka + 0.0005:.4f};{kb:.4f};{kb + 0.0005:.4f};1"
        return (
            f'<circle r="{r}" fill="{colour}" opacity="0">'
            f'<animateMotion dur="{self.T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="{times}" calcMode="linear">'
            f'<mpath href="#{path_id}"/></animateMotion>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{vis}" dur="{self.T}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    def style(self) -> str:
        return "".join(self.css)


def frame(t: dict, font: str, story: Story, title: str, caption: str, body: str, desc: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title>
<desc id="d">{escape(desc)}</desc>
<defs>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{t['subtle']}"/></marker>
<style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font}) format('woff2')}}
.h{{font-family:{MONO};font-size:14px;letter-spacing:2.4px;fill:{t['cold']}}}
.nm{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:15px;fill:{t['text']}}}
.big{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:18px;fill:{t['text']}}}
.de{{font-family:{SANS};font-size:13px;fill:{t['muted']}}}
.cap{{font-family:{SANS};font-size:14px;fill:{t['muted']}}}
.tag{{font-family:{MONO};font-size:12.5px}}
.lbl{{font-family:{MONO};font-size:12px;fill:{t['subtle']}}}
{story.style()}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important;stroke-dashoffset:0!important;transform:none!important}}}}
</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
<text x="40" y="44" class="h">{escape(title.upper())}</text>
{body}
<text x="40" y="{H - 28}" class="cap">{escape(caption)}</text>
</svg>
"""


# ---------------------------------------------------------------- agents --

def agents(t: dict, font: str) -> str:
    s = Story(12.0)
    y = 150
    nodes = [
        ("Planner", "splits the question", 120),
        ("Search", "runs the queries", 310),
        ("Fetch", "Firecrawl, passages", 500),
        ("Verifier", "checks other sources", 690),
        ("Critic", "finds the gaps", 880),
        ("Report", "cites every claim", 1070),
    ]
    active = {  # node index -> list of (start, end) when it is working
        0: [(0.3, 1.6)], 1: [(1.6, 2.6), (8.3, 9.0)], 2: [(3.0, 4.0)],
        3: [(4.4, 6.4)], 4: [(6.8, 7.6)], 5: [(9.8, 11.5)],
    }
    hops = [(0, 1, 1.0, 1.6), (1, 2, 2.4, 3.0), (2, 3, 3.8, 4.4), (3, 4, 6.2, 6.8), (4, 5, 9.0, 9.8)]
    out = []
    # memory row
    out.append(f'<rect x="60" y="305" width="1080" height="64" rx="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    out.append(f'<text x="82" y="333" class="lbl">SHARED</text><text x="82" y="350" class="lbl">MEMORY</text>')
    for i, (name, role) in enumerate([("Redis", "execution state"), ("PostgreSQL", "workflow"),
                                      ("Qdrant", "vectors"), ("Neo4j", "knowledge graph")]):
        cx = 280 + i * 240
        out.append(f'<text x="{cx}" y="333" text-anchor="middle" class="nm">{name}</text>'
                   f'<text x="{cx}" y="352" text-anchor="middle" class="de">{role}</text>')
    # wires down to memory, and edges between agents
    for i, (_, _, x) in enumerate(nodes):
        out.append(f'<path id="m{i}" d="M{x} {y + 28} V305" stroke="{t["wire"]}" stroke-width="1.5" stroke-dasharray="3 5" fill="none"/>')
    for a, b, *_ in hops:
        xa, xb = nodes[a][2] + 75, nodes[b][2] - 75
        out.append(f'<path id="e{a}" d="M{xa} {y} H{xb - 2}" stroke="{t["subtle"]}" stroke-width="1.5" fill="none" marker-end="url(#ar)"/>')
    # reflection loop: critic -> search
    out.append(f'<path id="loop" d="M{nodes[4][2]} {y - 28} C{nodes[4][2]} 66 {nodes[1][2]} 66 {nodes[1][2]} {y - 30}" '
               f'stroke="{t["subtle"]}" stroke-width="1.5" fill="none" stroke-dasharray="5 5" marker-end="url(#ar)"/>')
    out.append(f'<path d="M{nodes[4][2]} {y - 28} C{nodes[4][2]} 66 {nodes[1][2]} 66 {nodes[1][2]} {y - 30}" stroke="{t["warm"]}" '
               f'stroke-width="2.5" fill="none" pathLength="1" stroke-dasharray="1" style="{s.draw(7.5, 0.9, 8.9)}"/>')
    out.append(f'<text x="595" y="108" text-anchor="middle" class="tag" fill="{t["warm"]}" style="{s.show(7.5, 9.2, base=0.45)}">'
               f'reflection: gaps become new queries, unread URLs only</text>')
    # nodes with activity highlight
    for i, (name, role, x) in enumerate(nodes):
        out.append(f'<rect x="{x - 75}" y="{y - 28}" width="150" height="56" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
        for a, b in active[i]:
            out.append(f'<rect x="{x - 75}" y="{y - 28}" width="150" height="56" rx="10" fill="{t["glow"]}" stroke="{t["cold"]}" '
                       f'stroke-width="2.5" style="{s.show(a, b, fade=0.2)}"/>')
            out.append(s.packet(f"m{i}", a + 0.2, a + 0.9, t["cold"], 3.5))
        out.append(f'<text x="{x}" y="{y - 3}" text-anchor="middle" class="nm">{name}</text>'
                   f'<text x="{x}" y="{y + 16}" text-anchor="middle" class="de">{role}</text>')
    for a, b, ta, tb in hops:
        out.append(s.packet(f"e{a}", ta, tb, t["warm"]))
    out.append(s.packet("loop", 7.5, 8.4, t["warm"]))
    # verdicts at the verifier
    vx = nodes[3][2] + 12
    verdicts = [("✓ supported", t["ok"], 4.8, None), ("? contested → hedged", t["warm"], 5.2, None),
                ("✗ refuted → dropped", t["err"], 5.6, 6.9)]
    for j, (txt, col, a, b) in enumerate(verdicts):
        out.append(f'<text x="{vx}" y="{208 + j * 26}" class="tag" fill="{col}" style="{s.show(a, b)}">{escape(txt)}</text>')
    out.append(f'<line x1="{vx}" y1="256" x2="{vx + 148}" y2="256" stroke="{t["err"]}" stroke-width="1.5" style="{s.show(6.2, 6.9)}"/>')
    return frame(
        t, font, s, "Self-checking agents · SEARCHOps",
        "Citations are set in code, never by the model. Verdicts are computed in code from the model's labels.",
        "".join(out),
        "Six agents in a loop: planner, search, fetch, verifier, critic and report writer, sharing Redis, PostgreSQL, "
        "Qdrant and Neo4j memory. The verifier labels each claim supported, contested or refuted using other sources; "
        "refuted claims are dropped. The critic turns gaps into new queries before the report is written.",
    )


# -------------------------------------------------------------- graphrag --

def graphrag(t: dict, font: str) -> str:
    s = Story(12.0)
    out = []
    # question
    out.append(f'<rect x="40" y="110" width="240" height="104" rx="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
    out.append(f'<text x="60" y="140" class="tag" fill="{t["cold"]}">QUESTION</text>'
               f'<text x="60" y="166" class="nm">Is flood damage to</text>'
               f'<text x="60" y="188" class="nm">my basement covered?</text>')
    # graph
    pos = {
        "A": (430, 175), "B": (575, 110), "C": (720, 235), "D": (565, 315),
        "n1": (480, 270), "n2": (650, 165), "n3": (770, 120), "n4": (400, 320), "n5": (700, 330), "n6": (545, 245),
    }
    edges = [("A", "B"), ("B", "C"), ("A", "n6"), ("n6", "n1"), ("n1", "D"), ("D", "n5"), ("n5", "C"),
             ("B", "n2"), ("n2", "C"), ("n2", "n3"), ("A", "n4"), ("n4", "D"), ("n6", "n2")]
    for a, b in edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["wire"]}" stroke-width="1.5"/>')
    for k, (x, y) in pos.items():
        if k.startswith("n"):
            out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{t["panel"]}" stroke="{t["subtle"]}" stroke-width="1.5"/>')
    # vector hit
    out.append(f'<path id="q2a" d="M280 162 C340 162 360 175 {pos["A"][0] - 12} {pos["A"][1]}" fill="none" stroke="{t["subtle"]}" stroke-width="1.5" stroke-dasharray="4 5"/>')
    out.append(s.packet("q2a", 0.6, 1.3, t["cold"]))
    walk = [("A", "B", 2.4), ("B", "C", 3.4)]
    for a, b, at in walk:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        out.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{t["warm"]}" stroke-width="3.5" pathLength="1" stroke-dasharray="1" style="{s.draw(at, 0.7)}"/>')
    labelled = [
        ("A", "§4.2 exclusion: flood", t["cold"], 1.3, "vector search finds this, and stops", 32, "start", 14),
        ("B", "Article 32 definition", t["warm"], 2.9, "graph walk: §4.2 mentions Article 32", -40, "middle", 0),
        ("C", "§19 carve-back, p. 212", t["warm"], 3.9, "restores cover, looks nothing like the question", 34, "middle", 0),
        ("D", "Article 13(2)(b)", t["cold"], 4.6, "citation booster: matched by pattern", 34, "middle", 0),
    ]
    for k, name, col, at, note, dy, anchor, dx in labelled:
        x, y = pos[k]
        out.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{t["panel"]}" stroke="{t["subtle"]}" stroke-width="2"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{col}" style="{s.show(at)}"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="18" fill="none" stroke="{col}" stroke-width="1.5" style="{s.show(at, at + 1.2)}"/>')
        ty = y + dy
        out.append(f'<g style="{s.show(at)}"><text x="{x + dx}" y="{ty}" text-anchor="{anchor}" class="tag" fill="{col}">{escape(name)}</text>'
                   f'<text x="{x + dx}" y="{ty + 17}" text-anchor="{anchor}" class="de">{escape(note)}</text></g>')
    # funnel
    fx = 870
    out.append(f'<text x="{fx}" y="100" class="lbl">RERANK IN TWO STAGES</text>')
    stages = [("100+ candidates", "embeddings + graph walk + citations", 290, t["subtle"], 5.4),
              ("40–60 kept", "local cross-encoder, no API spend", 210, t["cold"], 6.4),
              ("12–15 kept", "Gemini applies a legal rubric", 130, t["warm"], 7.4)]
    for i, (big, small, w, col, at) in enumerate(stages):
        y = 114 + i * 72
        out.append(f'<rect x="{fx}" y="{y}" width="{w}" height="18" rx="5" fill="{col}" fill-opacity=".85" style="{s.grow(at, 0.6)}"/>')
        out.append(f'<g style="{s.show(at + 0.3)}"><text x="{fx}" y="{y + 38}" class="nm">{big}</text>'
                   f'<text x="{fx}" y="{y + 55}" class="de">{escape(small)}</text></g>')
    out.append(f'<path id="g2f" d="M{pos["C"][0] + 12} {pos["C"][1]} C820 235 830 123 {fx - 4} 123" fill="none" stroke="{t["subtle"]}" stroke-width="1.5" stroke-dasharray="4 5"/>')
    out.append(s.packet("g2f", 4.9, 5.4, t["warm"]))
    out.append(f'<g style="{s.show(8.4)}"><rect x="{fx}" y="336" width="290" height="50" rx="10" fill="{t["glow"]}" stroke="{t["warm"]}" stroke-width="2"/>'
               f'<text x="{fx + 16}" y="359" class="tag" fill="{t["warm"]}">ANSWER, BOTTOM LINE FIRST</text>'
               f'<text x="{fx + 16}" y="376" class="de">cites §19 and who carries the burden of proof</text></g>')
    return frame(
        t, font, s, "Multi-hop retrieval · Nsure Graph AI",
        "Illustrative question; the mechanics are Nsure's. If the Gemini stage fails, it falls back to the cross-encoder.",
        "".join(out),
        "A question about flood cover. Vector search finds the flood exclusion in section 4.2 and stops. The graph walk "
        "follows section 4.2 to the Article 32 definition and on to the section 19 carve-back on page 212 that restores "
        "cover; a citation booster pulls in Article 13(2)(b). Over 100 candidates are reranked by a local cross-encoder "
        "to 40 to 60, then by Gemini to 12 to 15, and the answer leads with the bottom line and cites section 19.",
    )


# --------------------------------------------------------------- crawler --

def crawler(t: dict, font: str) -> str:
    s = Story(13.0)
    out = []
    # left: escalation ladder
    out.append(f'<text x="40" y="92" class="lbl">ACQUIRE CHEAPLY, ESCALATE ON FAILURE</text>')
    rungs = [("httpx", "plain HTTP, cheapest", 320), ("Bright Data", "web unlocker", 228), ("Playwright", "real browser, last resort", 136)]
    for name, role, y in rungs:
        out.append(f'<rect x="60" y="{y - 26}" width="250" height="52" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
                   f'<text x="80" y="{y - 3}" class="nm">{name}</text><text x="80" y="{y + 15}" class="de">{role}</text>')
    out.append(f'<path id="up" d="M330 320 C370 320 370 228 330 228" fill="none" stroke="{t["subtle"]}" stroke-width="1.5" marker-end="url(#ar)"/>')
    out.append(f'<rect x="60" y="294" width="250" height="52" rx="10" fill="none" stroke="{t["cold"]}" stroke-width="2.5" style="{s.show(0.4, 2.0, fade=0.2)}"/>')
    out.append(f'<text x="200" y="316" class="tag" fill="{t["err"]}" style="{s.show(1.4, 3.0)}">403 / CAPTCHA</text>')
    out.append(s.packet("up", 2.0, 2.8, t["warm"]))
    out.append(f'<rect x="60" y="202" width="250" height="52" rx="10" fill="{t["glow"]}" stroke="{t["ok"]}" stroke-width="2.5" style="{s.show(2.8, 5.6, fade=0.2)}"/>')
    out.append(f'<text x="210" y="224" class="tag" fill="{t["ok"]}" style="{s.show(3.2, 5.6)}">✓ HTML</text>')
    out.append(f'<text x="80" y="388" class="de" style="{s.show(3.6, 5.8)}">saved with a SHA-256 provenance record; the browser was not needed</text>')
    out.append(f'<line x1="440" y1="80" x2="440" y2="390" stroke="{t["border"]}" stroke-width="1.5"/>')
    # right: self-healing
    rx = 480
    out.append(f'<text x="{rx}" y="92" class="lbl">WHEN THE SITE CHANGES, HEAL THE EXTRACTOR</text>')
    out.append(f'<text x="{rx}" y="128" class="de">extraction confidence</text>')
    out.append(f'<rect x="{rx}" y="138" width="300" height="14" rx="7" fill="{t["panel"]}" stroke="{t["border"]}"/>')
    out.append(f'<rect x="{rx}" y="138" width="300" height="14" rx="7" fill="{t["ok"]}" style="{s.show(0.3, 6.2, fade=0.2)}"/>')
    out.append(f'<rect x="{rx}" y="138" width="126" height="14" rx="7" fill="{t["err"]}" style="{s.show(6.2)}"/>')
    out.append(f'<line x1="{rx + 210}" y1="132" x2="{rx + 210}" y2="158" stroke="{t["text"]}" stroke-width="2"/>'
               f'<text x="{rx + 210}" y="174" text-anchor="middle" class="lbl">0.70</text>')
    out.append(f'<text x="{rx + 316}" y="150" class="tag" fill="{t["err"]}" style="{s.show(6.4)}">0.42 · DOM_DRIFT, HTML captured</text>')
    out.append(f'<text x="{rx}" y="206" class="de" style="{s.show(7.0)}">rank selector candidates by how stable they are</text>')
    cands = [("data-testid", 1.0), ("ARIA", 0.85), ("semantic tag", 0.70), ("structural path", 0.40)]
    for i, (name, score) in enumerate(cands):
        y = 222 + i * 26
        col = t["warm"] if i == 0 else t["cold"]
        out.append(f'<g style="{s.show(7.2 + i * 0.25)}"><text x="{rx}" y="{y + 12}" class="tag" fill="{t["text"]}">{name}</text>'
                   f'<text x="{rx + 380}" y="{y + 12}" class="tag" fill="{t["subtle"]}">{score:.2f}</text></g>')
        out.append(f'<rect x="{rx + 140}" y="{y + 2}" width="{230 * score:.0f}" height="12" rx="4" fill="{col}" fill-opacity=".85" style="{s.grow(7.2 + i * 0.25, 0.5)}"/>')
    out.append(f'<g style="{s.show(9.0)}"><text x="{rx + 440}" y="236" class="tag" fill="{t["ok"]}">canary batch</text>'
               f'<text x="{rx + 440}" y="256" class="tag" fill="{t["ok"]}">100% schema-valid ✓</text></g>')
    out.append(f'<g style="{s.show(9.9)}"><rect x="{rx + 425}" y="282" width="275" height="56" rx="10" fill="{t["glow"]}" stroke="{t["warm"]}" stroke-width="2"/>'
               f'<text x="{rx + 448}" y="306" class="big">extractor v1 → v2</text>'
               f'<text x="{rx + 448}" y="326" class="de">promoted, one-call rollback</text></g>')
    out.append(f'<rect x="{rx}" y="138" width="300" height="14" rx="7" fill="{t["ok"]}" style="{s.show(10.6)}"/>')
    return frame(
        t, font, s, "Web data that keeps changing · adaptiveSCRAPE",
        "Illustrative run; the escalation order, 0.70 threshold and ranking weights are adaptiveSCRAPE's.",
        "".join(out),
        "Left: a fetch starts with plain HTTP, is blocked with a 403, escalates to the Bright Data unlocker and succeeds "
        "without needing a browser, saving the HTML with a SHA-256 provenance record. Right: extraction confidence drops "
        "below 0.70 after a redesign; selector candidates are ranked by stability (data-testid 1.0, ARIA 0.85, semantic "
        "0.70, structural 0.40); the best passes a canary batch at 100% schema validity and is promoted from v1 to v2 "
        "with rollback available.",
    )


if __name__ == "__main__":
    font = base64.b64encode((ROOT / "assets" / "syne-800.woff2").read_bytes()).decode("ascii")
    for key, fn in (("agents", agents), ("graphrag", graphrag), ("crawler", crawler)):
        for name, theme in THEMES.items():
            out = ROOT / "assets" / f"ability-{key}-{name}.svg"
            out.write_text(fn(theme, font), encoding="utf-8")
            print(f"wrote {out.relative_to(ROOT)}")
