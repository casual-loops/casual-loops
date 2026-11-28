"""Publish only approved aggregate metrics from the private Tapestree repository."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from xml.sax.saxutils import escape

API = "https://api.github.com"
REPO = "tapestreehq/tapestree"
OUTPUT = Path("assets/tapestree-telemetry.svg")


def api(path, params=None):
    url = API + path + ("?" + urlencode(params) if params else "")
    req = Request(url, headers={
        "Authorization": "Bearer " + os.environ["TAPESTREE_READ_TOKEN"],
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-telemetry",
    })
    with urlopen(req, timeout=30) as response:
        return json.load(response), response.headers.get("Link", "")


def count_pages(path, params, predicate=lambda item: True):
    total = 0
    page = 1
    while True:
        items, links = api(path, dict(params, per_page=100, page=page))
        if not isinstance(items, list):
            raise ValueError("Unexpected API response")
        total += sum(1 for item in items if predicate(item))
        if 'rel="next"' not in links:
            return total
        page += 1


def render(values):
    labels = ["LAST SIGNAL", "30D SIGNALS", "OPEN ISSUES"]
    colors = ["#2f81f7", "#6e40c9", "#58a6ff"]
    widths = [85, 84, 84]
    parts = []
    x = 0
    for label, value, color, lw in zip(labels, values, colors, widths):
        vw = max(35, len(value) * 7 + 12)
        parts.append(f'<rect x="{x}" width="{lw}" height="20" fill="#555"/>')
        parts.append(f'<rect x="{x+lw}" width="{vw}" height="20" fill="{color}"/>')
        for txt, center in [(label, x+lw/2), (value, x+lw+vw/2)]:
            parts.append(f'<text x="{center}" y="14" text-anchor="middle" fill="#fff" font-family="Verdana,Arial,sans-serif" font-size="10">{escape(txt)}</text>')
        x += lw + vw + 4
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{x-4}" height="20" role="img" aria-label="{escape(", ".join(values))}">' + "".join(parts) + "</svg>\n"


def main():
    now = datetime.now(timezone.utc)
    meta, _ = api("/repos/" + REPO)
    path = "/repos/" + REPO + "/commits"
    latest, _ = api(path, {"sha": meta["default_branch"], "per_page": 1})
    last = datetime.fromisoformat(latest[0]["commit"]["committer"]["date"].replace("Z", "+00:00"))
    days = max(0, (now.date() - last.date()).days)
    age = "today" if days == 0 else f"{days}d ago"
    commits = count_pages(path, {"sha": meta["default_branch"], "since": (now-timedelta(days=30)).isoformat()})
    issues = count_pages("/repos/" + REPO + "/issues", {"state": "open"}, lambda item: "pull_request" not in item)
    OUTPUT.write_text(render([age, f"{commits}/month", f"{issues} open"]), encoding="utf-8")


if __name__ == "__main__":
    main()
