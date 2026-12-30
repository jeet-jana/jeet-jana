#!/usr/bin/env python3
"""Build the stats, language and activity cards from the GitHub GraphQL API.

Standard library only. Usage:
  GITHUB_TOKEN=... python scripts/generate_stats.py
  python scripts/generate_stats.py --placeholder   # empty cards, no network
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "jeet-jana")
OUT = Path(__file__).resolve().parent.parent / "assets" / "generated"
# Notebook output inflates byte counts, so it is left out of the language mix.
SKIP_LANGUAGES = {"Jupyter Notebook"}
COLOURS = ["#a855f7", "#c084fc", "#7c3aed", "#e9d5ff", "#6d28d9"]


def graphql(query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


def fetch():
    repos, cursor = [], None
    while True:
        user = graphql("""
          query($login:String!, $cursor:String) { user(login:$login) {
            followers { totalCount } following { totalCount }
            contributionsCollection { contributionYears }
            repositories(first:100, after:$cursor, ownerAffiliations:OWNER, privacy:PUBLIC) {
              totalCount pageInfo { hasNextPage endCursor }
              nodes { stargazerCount isFork
                languages(first:20) { edges { size node { name } } } } } } }
        """, login=USER, cursor=cursor)
        page = user["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    today = dt.datetime.now(dt.timezone.utc).date()
    days = {}
    for year in user["contributionsCollection"]["contributionYears"]:
        calendar = graphql("""
          query($login:String!, $from:DateTime!, $to:DateTime!) { user(login:$login) {
            contributionsCollection(from:$from, to:$to) { contributionCalendar {
              weeks { contributionDays { date contributionCount } } } } } }
        """, login=USER, **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        for week in calendar["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                date = dt.date.fromisoformat(day["date"])
                if date <= today:
                    days[date] = day["contributionCount"]

    languages = {}
    for repo in repos:
        if repo["isFork"]:
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in SKIP_LANGUAGES:
                languages[name] = languages.get(name, 0) + edge["size"]

    return {
        "repos": page["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
        "days": days,
        "languages": languages,
        "today": today,
    }


def streaks(days, today):
    """Return (current, longest). A day with no activity yet today does not break a streak."""
    longest = run = 0
    previous = None
    for date in sorted(days):
        if days[date] and previous == date - dt.timedelta(1):
            run += 1
        else:
            run = 1 if days[date] else 0
        previous = date
        longest = max(longest, run)
    cursor = today if days.get(today) else today - dt.timedelta(1)
    current = 0
    while days.get(cursor):
        current += 1
        cursor -= dt.timedelta(1)
    return current, longest


def text(x, y, value, size=18, fill="#a1a1aa", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def card(height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" '
            f'viewBox="0 0 840 {height}" role="img" aria-label="{escape(title)}" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
            f'<rect x="1" y="1" width="838" height="{height - 2}" rx="16" fill="#111114" stroke="#2e2a3b"/>'
            '<rect x="32" y="30" width="5" height="22" rx="2" fill="#a855f7"/>'
            + text(50, 48, title, 21, "#f4f4f5", 600) + body + "</svg>\n")


def pending(height, title):
    return card(height, title, text(420, height / 2 + 26, "Waiting for the first workflow run", anchor="middle"))


def stats_card(data):
    current, longest = streaks(data["days"], data["today"])
    cells = [("Public repositories", data["repos"]), ("Total stars", data["stars"]),
             ("Followers", data["followers"]), ("Following", data["following"]),
             ("All-time contributions", sum(data["days"].values())),
             ("Current streak (days)", current), ("Longest streak (days)", longest),
             ("Updated (UTC)", data["today"].strftime("%d %b %Y"))]
    body = ""
    for i, (label, value) in enumerate(cells):
        x, y = 32 + (i % 4) * 198, 112 + (i // 4) * 88
        body += text(x, y, value, 30, "#c084fc", 700) + text(x, y + 27, label, 16)
    return card(248, "GitHub overview", body)


def languages_card(data):
    total = sum(data["languages"].values())
    if not total:
        return card(180, "Most-used languages", text(32, 110, "No language data yet"))
    top = sorted(data["languages"].items(), key=lambda item: -item[1])[:5]
    shown = sum(size for _, size in top)
    body, x = "", 32.0
    for i, (name, size) in enumerate(top):
        width = 776 * size / shown
        body += f'<rect x="{x:.1f}" y="76" width="{width:.1f}" height="14" fill="{COLOURS[i]}"/>'
        x += width
        lx, ly = 32 + (i % 3) * 265, 128 + (i // 3) * 34
        body += f'<circle cx="{lx + 6}" cy="{ly - 6}" r="6" fill="{COLOURS[i]}"/>'
        body += text(lx + 20, ly, f"{name}  {100 * size / total:.1f}%", 17, "#e4e4e7")
    return card(190, "Most-used languages", body)


def activity_card(data):
    today = data["today"]
    weeks = [sum(data["days"].get(today - dt.timedelta(7 * w + d), 0) for d in range(7))
             for w in range(51, -1, -1)]
    peak = max(weeks) or 1
    points = [(32 + i * 776 / 51, 210 - 120 * n / peak) for i, n in enumerate(weeks)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    body = (f'<polygon points="32,210 {line} 808,210" fill="#a855f7" opacity="0.16"/>'
            f'<polyline points="{line}" fill="none" stroke="#c084fc" stroke-width="2.5" stroke-linejoin="round"/>'
            + text(32, 238, "52 weeks ago", 15) + text(808, 238, "This week", 15, anchor="end")
            + text(808, 48, f"{sum(weeks)} contributions, peak {max(weeks)} per week", 16, anchor="end"))
    return card(260, "Contribution activity", body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = [("stats", 248, "GitHub overview", stats_card),
             ("languages", 190, "Most-used languages", languages_card),
             ("activity", 260, "Contribution activity", activity_card)]
    data = None if "--placeholder" in sys.argv else fetch()
    for name, height, title, build in cards:
        svg = pending(height, title) if data is None else build(data)
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    main()
