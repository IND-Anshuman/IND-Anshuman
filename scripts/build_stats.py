"""Write assets/stats-dark.svg and assets/stats-light.svg for the profile README.

Pulls live numbers from the GitHub GraphQL API and pypistats.org, so the card
never depends on a third-party stats server. A daily GitHub Action runs it.

Env: GITHUB_TOKEN (required), GH_USER (default IND-Anshuman).
Run: python scripts/build_stats.py   (stdlib only)
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = os.environ.get("GH_USER", "IND-Anshuman")
TOKEN = os.environ["GITHUB_TOKEN"]
PACKAGES = ["llm-parry", "llm-beacon"]
# Markup and notebooks inflate byte counts without saying much about the work.
SKIP_LANGS = {"HTML", "CSS", "MDX", "Jupyter Notebook", "Astro", "SCSS", "Dockerfile", "PLpgSQL", "Makefile", "Procfile", "Shell", "PowerShell", "Batchfile"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      totalCommitContributions
      totalPullRequestContributions
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
  upstream: search(query: "is:pr is:merged author:%s -user:%s", type: ISSUE, first: 1) { issueCount }
}
"""


def http_json(url: str, body: dict | None = None, headers: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-stats", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def github() -> dict:
    q = QUERY % (USER, USER)
    res = http_json(
        "https://api.github.com/graphql",
        {"query": q, "variables": {"login": USER}},
        {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    if "errors" in res:
        raise SystemExit(f"GraphQL error: {res['errors']}")
    return res["data"]


def downloads() -> int:
    total = 0
    for pkg in PACKAGES:
        for attempt in range(4):  # pypistats rate-limits bursts; back off and retry
            try:
                total += http_json(f"https://pypistats.org/api/packages/{pkg}/recent")["data"]["last_month"]
                break
            except Exception as e:
                if attempt == 3:
                    raise SystemExit(f"no downloads for {pkg}: {e}")  # keep yesterday's card, not a wrong one
                time.sleep(5 * (attempt + 1))
    return total


def collect() -> dict:
    d = github()
    u = d["user"]
    cc = u["contributionsCollection"]
    weeks = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in cc["contributionCalendar"]["weeks"]]
    langs: dict[str, list] = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name in SKIP_LANGS:
                continue
            langs.setdefault(name, [0, e["node"]["color"] or "#76858f"])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "upstream": d["upstream"]["issueCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "downloads": downloads(),
        "weeks": weeks[-52:],
        "days": [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]],
        "langs": [(n, size / total, color) for n, (size, color) in top],
    }


THEMES = {
    "dark": dict(bg="#07090c", border="#1f2b36", text="#e8eef2", muted="#9eaebb", subtle="#76858f",
                 cold="#5fbdbf", warm="#f0a94e", track="#111820"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#0f1720", muted="#4b5a66", subtle="#6b7882",
                  cold="#0f5e66", warm="#b86a12", track="#eef2f5"),
}


def fmt(n: int) -> str:
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def card(s: dict, t: dict, font_b64: str) -> str:
    W, H = 1200, 330
    mono = "ui-monospace,'SFMono-Regular','JetBrains Mono',Menlo,Consolas,monospace"
    sans = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
    tiles = [
        (fmt(s["contributions"]), "contributions, last 12 months"),
        (fmt(s["commits"]), "commits"),
        (fmt(s["downloads"]), "PyPI downloads, last 30 days"),
        (str(s["upstream"]), "PRs merged into other repos"),
        (str(s["repos"]), "public repositories"),
        (str(s["stars"]), "stars"),
    ]
    tile_svg = []
    for i, (value, label) in enumerate(tiles):
        col, row = i % 3, i // 3
        x, y = 48 + col * 210, 112 + row * 96
        tile_svg.append(
            f'<g class="in" style="animation-delay:{0.08 * i:.2f}s">'
            f'<text x="{x}" y="{y}" class="num">{escape(value)}</text>'
            f'<text x="{x}" y="{y + 26}" class="lbl">{escape(label)}</text></g>'
        )

    # Weekly contribution bars, last 52 weeks.
    peak = max(s["weeks"]) or 1
    bx, by, bw, bh = 48, 300, 590, 44
    step = bw / max(len(s["weeks"]), 1)
    bars = []
    for i, n in enumerate(s["weeks"]):
        h = max(2.0, n / peak * bh)
        fill = t["warm"] if i == len(s["weeks"]) - 1 else t["cold"]
        bars.append(
            f'<rect x="{bx + i * step:.1f}" y="{by - h:.1f}" width="{max(step - 3, 2):.1f}" height="{h:.1f}" rx="1.5" '
            f'fill="{fill}" fill-opacity="{0.35 + 0.65 * n / peak:.2f}" class="bar" style="animation-delay:{0.4 + i * 0.012:.3f}s"/>'
        )

    # Languages: stacked bar plus legend.
    lx, lw = 720, 432
    seg, legend, cur = [], [], lx
    for i, (name, share, color) in enumerate(s["langs"]):
        w = share * lw
        seg.append(f'<rect x="{cur:.1f}" y="104" width="{max(w - 2, 1):.1f}" height="12" fill="{color}"/>')
        cur += w
        col, row = i % 2, i // 2
        x, y = lx + col * 216, 160 + row * 40
        legend.append(
            f'<g class="in" style="animation-delay:{0.3 + 0.06 * i:.2f}s"><circle cx="{x + 6}" cy="{y - 5}" r="6" fill="{color}"/>'
            f'<text x="{x + 22}" y="{y}" class="lang">{escape(name)}</text>'
            f'<text x="{x + 208}" y="{y}" class="pct" text-anchor="end">{share * 100:.1f}%</text></g>'
        )

    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">GitHub and PyPI stats for {USER}: {s['contributions']} contributions in the last year, {s['downloads']} PyPI downloads in the last 30 days.</title>
<defs><clipPath id="lb"><rect x="{lx}" y="104" width="{lw}" height="12" rx="6"/></clipPath>
<style>
@font-face{{font-family:'Syne';font-weight:800;src:url(data:font/woff2;base64,{font_b64}) format('woff2')}}
.h{{font-family:{mono};font-size:15px;letter-spacing:2.5px;fill:{t['cold']}}}
.num{{font-family:'Syne','Arial Black',sans-serif;font-weight:800;font-size:38px;fill:{t['text']}}}
.lbl{{font-family:{sans};font-size:15px;fill:{t['muted']}}}
.lang{{font-family:{sans};font-size:16px;fill:{t['text']}}}
.pct{{font-family:{mono};font-size:14px;fill:{t['subtle']}}}
.foot{{font-family:{mono};font-size:13px;fill:{t['subtle']}}}
.in{{animation:in .7s cubic-bezier(.2,.7,.2,1) backwards}}
.bar{{transform-box:fill-box;transform-origin:bottom;animation:grow .6s ease-out backwards}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}}}
@keyframes grow{{from{{transform:scaleY(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style></defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.5"/>
<text x="48" y="58" class="h">BY THE NUMBERS</text>
<text x="{lx}" y="58" class="h">LANGUAGES, BY BYTES</text>
<line x1="672" y1="40" x2="672" y2="300" stroke="{t['border']}" stroke-width="1.5"/>
{''.join(tile_svg)}
<g>{''.join(bars)}</g>
<rect x="{lx}" y="104" width="{lw}" height="12" rx="6" fill="{t['track']}"/>
<g clip-path="url(#lb)">{''.join(seg)}</g>
{''.join(legend)}
<text x="{lx}" y="300" class="foot">weekly contributions, left · refreshed {stamp}</text>
</svg>
"""


if __name__ == "__main__":
    stats = collect()
    font = base64.b64encode((ROOT / "assets" / "syne-800.woff2").read_bytes()).decode("ascii")
    from skyline import skyline

    for name, theme in THEMES.items():
        out = ROOT / "assets" / f"stats-{name}.svg"
        out.write_text(card(stats, theme, font), encoding="utf-8")
        sky = ROOT / "assets" / f"skyline-{name}.svg"
        sky.write_text(skyline(stats["days"], theme, font), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} and {sky.relative_to(ROOT)}")
    print(json.dumps({k: v for k, v in stats.items() if k not in ("weeks", "langs", "days")}))
