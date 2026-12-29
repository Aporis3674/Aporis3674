import collections
import datetime as dt
import json
import os
from pathlib import Path
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

owner = "Aporis3674"
today = dt.datetime.now(dt.timezone.utc).date()
start = today - dt.timedelta(days=364 + (today.weekday() + 1) % 7)


def pages(path):
    url = "https://api.github.com/" + path
    headers = {"User-Agent": "profile-calendar"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    page = 1
    while True:
        request = urllib.request.Request(f"{url}&per_page=100&page={page}", headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                rows = json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 409 and "/commits?" in path and "empty" in error.read().decode().lower():
                return
            raise
        yield from rows
        if len(rows) < 100:
            return
        page += 1


data = {}
for repo in pages(f"users/{owner}/repos?type=owner"):
    if repo["fork"] or repo["private"]:
        continue
    for row in pages(f"repos/{repo['full_name']}/commits?author={owner}&since={start}T00:00:00Z"):
        if (row["author"] or {}).get("login", "").lower() == owner.lower():
            data[row["sha"]] = dt.date.fromisoformat(row["commit"]["author"]["date"][:10])

c = collections.Counter(day for day in data.values() if start <= day <= today)
print(today, len(c), sum(c.values()))
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 166" font-family="Segoe UI, sans-serif" font-size="11" fill="#adbaca"><rect width="760" height="166" rx="12" fill="#0d1117"/>']
colors=['#202833','#0e4429','#006d32','#26a641','#39d353']
for i in range((today-start).days+1):
    d=start+dt.timedelta(days=i)
    x=42+i//7*13.4
    y=29+i%7*13.4
    if d.day<=7 and d.weekday()==6 and x<735: svg.append(f'<text x="{x}" y="19">{d:%b}</text>')
    if i in (1,3,5): svg.append(f'<text x="10" y="{y+10}">{d:%a}</text>')
    color=colors[sum(c[d]>=t for t in (1,3,6,10))]
    svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="11" rx="2" fill="{color}"><title>{d} · {c[d]} commits</title></rect>')
svg.append(f'<text x="42" y="146">{sum(c.values())} public commits · {len(c)} active days</text><text x="747" text-anchor="end" y="146">Updated {today:%b %d, %Y}</text></svg>')
ET.fromstring("".join(svg))
Path("contributions.svg").write_text("".join(svg), encoding="utf-8")
