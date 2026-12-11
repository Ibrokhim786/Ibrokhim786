"""Rewrite the "Latest work" block in README.md with recently updated public repositories."""
import json
import os
import re
import urllib.request

USER = os.environ.get("GH_USER", "Ibrokhim786")
SKIP = {USER.lower()}

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=20&type=owner",
    headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
)
repos = json.load(urllib.request.urlopen(req))

lines = []
for r in repos:
    if r["fork"] or r["archived"] or r["private"] or r["name"].lower() in SKIP:
        continue
    desc = (r["description"] or "").strip()
    link = r["homepage"] or r["html_url"]
    date = r["pushed_at"][:10]
    lines.append(f"- [**{r['name']}**]({link}) — {desc} <sub>({date})</sub>" if desc else f"- [**{r['name']}**]({link}) <sub>({date})</sub>")
    if len(lines) == 5:
        break
block = "\n".join(lines) or "- New projects coming soon"

readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- latest:start -->).*?(<!-- latest:end -->)", lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", readme, flags=re.S)
open("README.md", "w", encoding="utf-8").write(new)
print(block)
