"""Isometric 3D skyline of the last year of contributions, one tower per day.

Called by build_stats.py with the daily counts from the GitHub GraphQL API.
Towers rise week by week on load; the busiest day is lit warm.
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from html import escape

W, H = 1200, 470
UX, UY = 13.0, -3.0   # one week along the street: right and slightly up
VX, VY = 5.0, 5.6     # one weekday towards the viewer
OX, OY = 60, 372      # where week 0, Sunday sits
MAX_H = 112


def _shade(hex_color: str, k: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * k))) for c in (r, g, b))


def _streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, (_, n) in enumerate(reversed(days)):
        if n:
            current += 1
        elif i == 0:  # today may simply not have a commit yet
            continue
        else:
            break
    return longest, current


def skyline(days: list[tuple[str, int]], t: dict, font_b64: str) -> str:
    days = days[-371:]
    peak = max((n for _, n in days), default=0) or 1
    first = date.fromisoformat(days[0][0])
    start = first - timedelta(days=(first.weekday() + 1) % 7)  # Sunday of first week

    cells = []
    for d, n in days:
        idx = (date.fromisoformat(d) - start).days
        cells.append((idx // 7, idx % 7, n, d))
    cells.sort(key=lambda c: (c[1], -c[0]))  # back to front

    busiest = max(days, key=lambda x: x[1])
    towers = []
    def poly(*pts: tuple[float, float]) -> str:
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"

    for w, dow, n, d in cells:
        x, y = OX + w * UX + dow * VX, OY + w * UY + dow * VY
        a, b, c, e = (x, y), (x + UX, y + UY), (x + UX + VX, y + UY + VY), (x + VX, y + VY)
        if n == 0:
            towers.append(f'<path d="{poly(a, b, c, e)}" fill="{t["track"]}"/>')
            continue
        h = 4 + math.sqrt(n / peak) * (MAX_H - 4)
        up = lambda pt: (pt[0], pt[1] - h)
        base = t["warm"] if d == busiest[0] else t["cold"]
        top, front, side = _shade(base, 1.12), _shade(base, 0.74), _shade(base, 0.5)
        delay = 0.2 + w * 0.025
        towers.append(
            f'<g class="t" style="animation-delay:{delay:.2f}s"><title>{escape(d)}: {n}</title>'
            f'<path d="{poly(up(e), up(c), c, e)}" fill="{front}"/>'
            f'<path d="{poly(up(b), up(c), c, b)}" fill="{side}"/>'
            f'<path d="{poly(up(a), up(b), up(c), up(e))}" fill="{top}"/></g>'
        )

    total = sum(n for _, n in days)
    active = sum(1 for _, n in days if n)
    longest, current = _streaks(days)
    bdate = date.fromisoformat(busiest[0]).strftime("%d %b %Y")
    facts = [
        (f"{total:,}", "contributions"),
        (f"{busiest[1]}", f"on the busiest day, {bdate}"),
        (f"{longest}", "day longest streak"),
        (f"{current}", "day current streak"),
        (f"{active}", f"active days of {len(days)}"),
    ]
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    sans = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    fx = 900
    rows = "".join(
        f'<g class="in" style="animation-delay:{0.5 + i * 0.12:.2f}s">'
        f'<text x="{fx}" y="{150 + i * 62}" class="num">{escape(v)}</text>'
        f'<text x="{fx}" y="{150 + i * 62 + 22}" class="lbl">{escape(l)}</text></g>'
        for i, (v, l) in enumerate(facts)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Contribution skyline: {total} contributions in the last year, longest streak {longest} days.</title>
<defs><style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font_b64}) format('woff2')}}
.h{{font-family:{mono};font-size:15px;letter-spacing:2.5px;fill:{t['cold']}}}
.num{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:34px;fill:{t['text']}}}
.lbl{{font-family:{sans};font-size:15px;fill:{t['muted']}}}
.t{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .7s cubic-bezier(.2,.8,.2,1.15) backwards}}
.in{{animation:in .7s cubic-bezier(.2,.7,.2,1) backwards}}
@keyframes rise{{from{{transform:scaleY(0)}}}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
<text x="48" y="58" class="h">THE LAST 12 MONTHS, ONE TOWER PER DAY</text>
<text x="{fx}" y="58" class="h">HIGHLIGHTS</text>
<g>{''.join(towers)}</g>
{rows}
</svg>
"""
