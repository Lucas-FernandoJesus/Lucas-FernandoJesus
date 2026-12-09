"""Rewrite the "Currently working on" table in the profile README.

Usage: python3 update_recent.py repos.json README.md
repos.json is the output of GET /users/{owner}/repos?sort=pushed.
"""
import json
import re
import sys

LIMIT = 3
# Used when a repository has no "About" description on GitHub.
FALLBACK = {
    "diario-treino-app": "Free offline Android app to log gym workouts",
}
START, END = "<!-- RECENT:START -->", "<!-- RECENT:END -->"

repos_path, readme_path = sys.argv[1], sys.argv[2]
with open(repos_path, encoding="utf-8") as f:
    repos = json.load(f)

repos = [
    r for r in repos
    if not r["fork"] and not r["archived"] and not r["private"]
    and r["name"].lower() != r["owner"]["login"].lower()
]
repos.sort(key=lambda r: r["pushed_at"], reverse=True)

rows = ["| Project | What it is | Last update |", "|---|---|---|"]
for r in repos[:LIMIT]:
    desc = (r["description"] or FALLBACK.get(r["name"], "")).replace("|", "·").strip()
    desc = desc.split(" · ")[0] if desc else "—"
    rows.append(f"| [{r['name']}]({r['html_url']}) | {desc} | {r['pushed_at'][:10]} |")

with open(readme_path, encoding="utf-8") as f:
    readme = f.read()

block = START + "\n" + "\n".join(rows) + "\n" + END
new = re.sub(re.escape(START) + r".*?" + re.escape(END), block, readme, flags=re.S)

with open(readme_path, "w", encoding="utf-8") as f:
    f.write(new)
