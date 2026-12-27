"""Writes the numbers in assets/stats-*.svg.

Asks GitHub for the contribution total and the public repository count, then
fills the templates in scripts/templates. Standard library only.
"""
import json
import os
import urllib.request
from pathlib import Path

LOGIN = "Navodhya-Fernando"
ROOT = Path(__file__).resolve().parent.parent
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions } }
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
  }
}
"""


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "User-Agent": LOGIN,
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    user = body["data"]["user"]
    return (
        user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        user["repositories"]["totalCount"],
    )


def write(contributions, repositories):
    for template in sorted((ROOT / "scripts" / "templates").glob("stats-*.svg")):
        svg = template.read_text(encoding="utf-8")
        svg = svg.replace("{{CONTRIBUTIONS}}", f"{contributions:,}")
        svg = svg.replace("{{REPOSITORIES}}", f"{repositories:,}")
        (ROOT / "assets" / template.name).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    write(*fetch())
