"""Write assets/terminal.svg: a looping two-scene terminal that shows what parry and beacon do.

Scene 1, parry: one added line puts caching, budgets, rate limits and retries
in front of an OpenAI call. Scene 2, beacon: JSON pulled out of a chatty model
reply, then malformed output and schema violations fail loudly with positions.
Every command and message is taken from the two projects' READMEs.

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
    ("~/demo: parry, one line in front of every LLM call", [
        ("$ ", "pip install llm-parry", "cmd", 0.6),
        ("", "Successfully installed llm-parry-1.0.0", "ok", 0.7),
        ("$ ", "python", "cmd", 0.4),
        (">>> ", "import parry, openai", "cmd", 0.3),
        (">>> ", "parry.install()  # the only line you add", "cmd", 0.3),
        (">>> ", "client = openai.OpenAI()", "cmd", 0.3),
        (">>> ", 'r = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": "Hello"}])', "cmd", 0.3),
        ("", "# cached, rate-limited, cost-tracked, retried on transient failure", "note", 0.5),
        (">>> ", "parry.stats()", "cmd", 0.5),
        ("", "ParryStats(cache_hits=0, cache_misses=1, tokens_cached=0, total_cost_usd=0.000043, ...)", "out", 0.6),
    ]),
    ("~/demo: beacon, deterministic parsing around a nondeterministic model", [
        ("$ ", "pip install llm-beacon", "cmd", 0.6),
        ("", "Successfully installed llm-beacon-2.0.0", "ok", 0.7),
        ("$ ", "python", "cmd", 0.4),
        (">>> ", "from beacon import extract_json, validate_schema", "cmd", 0.3),
        (">>> ", "extract_json('Sure! ```json\\n{\"intent\": \"cancel\", \"confidence\": 0.93}\\n```')", "cmd", 0.4),
        ("", "{'intent': 'cancel', 'confidence': 0.93}", "out", 0.5),
        (">>> ", "extract_json('The user wants to {\"intent\": cancel')", "cmd", 0.5),
        ("", "MalformedOutputError: expected a JSON value, found 'c' (line 1, column 30)", "err", 0.5),
        (">>> ", 'validate_schema({"intent": "explode", "confidence": 1.5}, schema)', "cmd", 0.5),
        ("", "SchemaValidationError: 2 schema violations:", "err", 0.5),
        ("", '  - /intent: "explode" is not one of ["cancel", "refund", "question"]', "err", 0.05),
        ("", "  - /confidence: 1.5 is greater than the maximum of 1", "err", 0.05),
    ]),
]


def colour(kind: str) -> str:
    return {"cmd": C["text"], "ok": C["ok"], "out": C["muted"], "note": C["subtle"], "err": C["err"]}[kind]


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
<title id="t">parry and beacon in a terminal</title>
<desc id="d">Scene one: pip install llm-parry, parry.install() before an OpenAI call, parry.stats() reports cache and cost. Scene two: beacon extracts JSON from a chatty model reply, and reports malformed output and schema violations with exact positions.</desc>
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
