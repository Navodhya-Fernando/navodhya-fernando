"""Generate a public-only GitHub project activity panel for the profile README."""

import datetime as dt
import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = "Navodhya-Fernando"
FEATURED = [
    ("One More Try", "one-more-try"),
    ("Guide Ayya", "island-trails-ai"),
    ("PitchLink Euro 2024", "PitchLink---Euro-2024"),
    ("F1 DataLens", "F1-DataLens"),
]


def load_repositories():
    url = f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page=1"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "navodhya-profile-readme"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        payload = json.load(response)
    if not isinstance(payload, list):
        raise RuntimeError("GitHub did not return a repository list.")
    return {repo["name"]: repo for repo in payload if not repo.get("private") and repo.get("owner", {}).get("login", "").lower() == USERNAME.lower()}


def node(text):
    return html.escape(str(text), quote=True)


def svg_text(x, y, text, *, size=13, color="#B6BCD3", weight=400):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" '
        f'font-size="{size}" font-weight="{weight}">{node(text)}</text>'
    )


def format_push(value):
    if not value:
        return "Push date unavailable"
    try:
        return "Last push " + dt.datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%d %b %Y")
    except ValueError:
        return "Push date unavailable"


def main():
    public = load_repositories()
    today = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y UTC")
    panels = []
    for i, (title, slug) in enumerate(FEATURED):
        item = public.get(slug)
        x = 31 + i * 264
        language = item.get("language") if item else None
        subtitle = language or ("Repository unavailable" if item is None else "Language unspecified")
        date = format_push(item.get("pushed_at")) if item else "Public metadata unavailable"
        panels.append(
            f'<rect x="{x}" y="65" width="247" height="98" rx="9" fill="#232B42" stroke="#414B68"/>'
            + svg_text(x + 14, 94, title, size=17, color="#F3F5FD", weight=700)
            + svg_text(x + 14, 118, subtitle, size=13)
            + svg_text(x + 14, 144, date, size=12, color="#B6A0FF")
        )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="190" viewBox="0 0 1100 190" '
        'role="img" aria-label="Activity summary of four selected public GitHub repositories">'
        '<defs><linearGradient id="a" x1="0" y1="0" x2="1" y2="1">'
        '<stop stop-color="#111726"/><stop offset="1" stop-color="#1D253B"/>'
        '</linearGradient></defs>'
        '<rect width="1100" height="190" rx="14" fill="url(#a)"/>'
        '<rect x="30" y="25" width="30" height="3" rx="1" fill="#B6A0FF"/>'
        + svg_text(71, 31, "SELECTED PUBLIC PROJECTS", size=17, color="#F3F5FD", weight=700)
        + f'<text x="1068" y="30" text-anchor="end" fill="#B6BCD3" '
        f'font-family="Arial, sans-serif" font-size="12">{node(today)}</text>'
        + '<line x1="31" y1="48" x2="1069" y2="48" stroke="#38405C"/>'
        + "".join(panels)
        + '</svg>\n'
    )
    Path("assets").mkdir(exist_ok=True)
    Path("assets/public-activity.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
