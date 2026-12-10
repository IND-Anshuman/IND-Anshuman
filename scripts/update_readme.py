"""Rewrite the LATEST block of README.md with live releases and activity.

Three columns, all from public APIs: the newest PyPI releases of my packages,
pull requests merged into other people's repositories, and the repositories I
pushed to most recently. A daily GitHub Action runs it.

Env: GITHUB_TOKEN (required), GH_USER (default IND-Anshuman).
Run: python scripts/update_readme.py   (stdlib only)
"""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
USER = os.environ.get("GH_USER", "IND-Anshuman")
TOKEN = os.environ["GITHUB_TOKEN"]
PACKAGES = {"llm-parry": "parry", "llm-beacon": "beacon"}
START, END = "<!-- LATEST:START -->", "<!-- LATEST:END -->"


def get(url: str, auth: bool = False) -> dict | list:
    headers = {"User-Agent": "profile-readme", "Accept": "application/vnd.github+json"}
    if auth:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def day(iso: str) -> str:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")[:19]).strftime("%d %b %Y")


def releases(n: int = 4) -> list[str]:
    out = []
    for pkg, repo in PACKAGES.items():
        data = get(f"https://pypi.org/pypi/{pkg}/json")
        for version, files in data["releases"].items():
            if files and not any(f.get("yanked") for f in files):
                out.append((files[0]["upload_time"], pkg, repo, version))
    out.sort(reverse=True)
    return [
        f'<a href="https://pypi.org/project/{pkg}/{v}/"><b>{repo}</b> {v}</a> · {day(ts)}'
        for ts, pkg, repo, v in out[:n]
    ]


def upstream(n: int = 4) -> list[str]:
    q = urllib.parse.quote(f"is:pr is:merged author:{USER} -user:{USER}")
    items = get(f"https://api.github.com/search/issues?q={q}&sort=updated&order=desc&per_page={n}", auth=True)["items"]
    rows = []
    for it in items:
        repo = it["repository_url"].split("/repos/")[1]
        title = it["title"] if len(it["title"]) <= 52 else it["title"][:51].rstrip() + "…"
        rows.append(f'<a href="{it["html_url"]}">{title}</a><br/><sub>{repo} · {day(it["closed_at"])}</sub>')
    return rows


def pushed(n: int = 4) -> list[str]:
    repos = get(f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30", auth=True)
    rows = []
    for r in repos:
        if r["fork"] or r["name"].lower() == USER.lower():
            continue
        rows.append(f'<a href="{r["html_url"]}"><b>{r["name"]}</b></a><br/><sub>{r["language"] or "—"} · {day(r["pushed_at"])}</sub>')
        if len(rows) == n:
            break
    return rows


def block() -> str:
    cols = [("Latest releases", releases()), ("Merged upstream", upstream()), ("Recently pushed", pushed())]
    cells = "".join(
        f'<td width="33%" valign="top"><b>{title}</b><br/><br/>' + "<br/><br/>".join(rows or ["—"]) + "</td>"
        for title, rows in cols
    )
    return f"{START}\n<table><tr>{cells}</tr></table>\n{END}"


if __name__ == "__main__":
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        raise SystemExit("README has no LATEST markers")
    README.write_text(pattern.sub(lambda _: block(), text), encoding="utf-8")
    print("updated LATEST block")
