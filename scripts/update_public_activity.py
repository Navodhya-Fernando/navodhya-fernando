"""Render the optional activity list in WORK.md from four public repositories."""

from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

OWNER = "Navodhya-Fernando"
PROJECTS = {
    "one-more-try": "One More Try",
    "island-trails-ai": "Guide Ayya",
    "PitchLink---Euro-2024": "PitchLink",
    "F1-DataLens": "F1 DataLens",
}


def get_repo(slug):
    # Anonymous reads ensure this job can never see a private repository.
    request = Request(
        f"https://api.github.com/repos/{OWNER}/{slug}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "github-profile-activity"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return {}
        raise


def render(metadata):
    rows = []
    for slug, name in PROJECTS.items():
        repo = metadata.get(slug, {})
        if (repo.get("full_name") != f"{OWNER}/{slug}"
                or repo.get("visibility") != "public"
                or repo.get("private") is not False
                or not repo.get("pushed_at")):
            continue
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
        rows.append((pushed.astimezone(timezone.utc), name, repo.get("language") or "Other"))
    if not rows:
        raise RuntimeError("No public project metadata. Leaving the previous render in place.")
    height = 48 * len(rows) + 20
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{height}" '
        f'viewBox="0 0 560 {height}" role="img">',
        '<title>Featured public repositories, ordered by last push in UTC</title>',
        f'<rect width="560" height="{height}" rx="14" fill="#15182d"/>',
        '<g font-family="Arial, sans-serif" font-size="18">',
    ]
    for i, (pushed, title, language) in enumerate(sorted(rows, reverse=True)):
        y = 40 + 48 * i
        if i:
            svg.append(f'<path d="M20 {y - 30}h520" stroke="#323453"/>')
        svg.append(f'<text x="20" y="{y}" fill="#f8f8ff" font-weight="bold">{escape(title)}</text>')
        svg.append(f'<text x="220" y="{y}" fill="#c1b5ff">{escape(language)}</text>')
        svg.append(f'<text x="538" y="{y}" fill="#d5d7e5" text-anchor="end">{pushed:%d %b %Y}</text>')
    return "\n".join(svg + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    content = render({slug: get_repo(slug) for slug in PROJECTS})
    Path("assets/public-activity.svg").write_text(content, encoding="utf-8")
