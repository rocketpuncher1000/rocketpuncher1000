"""Draws the profile README artwork as SVG (standard library only).

    python scripts/space.py banner  output/banner.svg
    python scripts/space.py contrib output/space.svg

Both need GITHUB_TOKEN and read GITHUB_USERNAME (default: rocketpuncher1000). To preview
without a token, set CONTRIB_JSON to a saved GraphQL response.
"""

import json
import math
import os
import random
import sys
import urllib.request
from datetime import date
from pathlib import Path

WIDTH = 1280
BG, TEXT, MUTED, ACCENT, PALE = "#03060c", "#eef4fc", "#9fb0c7", "#60a5fa", "#a4cdff"
LEVELS = ["#1b2a44", "#1d4ed8", "#3b82f6", "#7cb8ff", "#eaf4ff"]
SANS = "'Schibsted Grotesk','Segoe UI',system-ui,-apple-system,sans-serif"
MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

STYLE = """<style>
.tw{animation:tw 3.2s ease-in-out infinite}
.fl{animation:fl 6s ease-in-out infinite}
.sh{animation:sh 7s linear infinite;opacity:0}
.drift{animation:drift 90s linear infinite}
.orbit{animation:orbit 11s linear infinite}
.puff{animation:puff 1.2s linear infinite;opacity:0}
.pop{animation:pop .7s ease-out backwards}
.fly{animation:fly 14s linear infinite}
.scan{animation:scan 7s ease-in-out infinite;opacity:0}
.type{animation:type 16s steps(36,end) infinite;transform-box:fill-box;transform-origin:left;transform:scaleX(0)}
.phrase{animation:phrase 16s linear infinite;opacity:0}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
@keyframes sh{0%{transform:translate(0,0);opacity:0}3%{opacity:.9}16%{transform:translate(-320px,136px);opacity:0}100%{opacity:0}}
@keyframes drift{to{transform:translateX(-1280px)}}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes puff{0%{transform:translate(0,0);opacity:.95}100%{transform:translate(-46px,46px);opacity:0}}
@keyframes pop{from{opacity:0}}
@keyframes fly{from{transform:translateX(-120px)}to{transform:translateX(1400px)}}
@keyframes scan{0%{transform:translateX(0);opacity:0}8%,62%{opacity:.5}70%,100%{transform:translateX(var(--span));opacity:0}}
@keyframes type{0%{transform:scaleX(0)}12%,100%{transform:scaleX(1)}}
@keyframes phrase{0%,23%{opacity:1}25%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.first{opacity:1;transform:none}}
</style>"""

ROCKET = [
    "......ww......",
    ".....wwww.....",
    "....wwwwww....",
    "....wbbbbw....",
    "....wbppbw....",
    "....wbbbbw....",
    "....wwwwww....",
    "...dwwwwwwd...",
    "..ddwwwwwwdd..",
    ".dddwwddwwddd.",
    ".dd.wwwwww.dd.",
    ".d...ffff...d.",
    "......ff......",
]
ROCKET_COLORS = {"w": "#dbe8ff", "b": "#1744ba", "p": "#a4cdff", "d": "#3b82f6", "f": "#7cb8ff"}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def text(x, y, value, size, fill, family=SANS, extra=""):
    value = value.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size}" fill="{fill}"{extra}>{value}</text>'


def document(height, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{label}">'
        f"<title>{label}</title>{STYLE}"
        '<defs><radialGradient id="neb" cx=".5" cy="0" r=".75">'
        '<stop offset="0" stop-color="#23497d"/><stop offset=".55" stop-color="#0b1627"/>'
        f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
        f'<clipPath id="card"><rect width="{WIDTH}" height="{height}" rx="18"/></clipPath></defs>'
        f'<g clip-path="url(#card)">{rect(0, 0, WIDTH, height, "url(#neb)")}{body}</g></svg>\n'
    )


def stars(height, count, seed):
    rng = random.Random(seed)
    out = []
    for i in range(count):
        x, y = rng.randrange(8, WIDTH - 8), rng.randrange(8, height - 8)
        size = rng.choice([2, 2, 2, 3, 4])
        anim = f' class="tw" style="animation-delay:-{rng.random() * 3:.1f}s"' if i % 4 == 0 else ""
        out.append(rect(x, y, size, size, rng.choice(["#3d5a86", "#6f8fbe", PALE]), anim))
    for _ in range(count // 18):
        x, y = rng.randrange(20, WIDTH - 20), rng.randrange(14, 44)  # top edge only, clear of text
        out.append(rect(x - 6, y - 1.5, 15, 3, "#5b86c4") + rect(x, y - 7.5, 3, 15, "#5b86c4"))
    return "".join(out)


def shooting_star(x, y, delay):
    trail = "".join(rect(x + i * 9, y - i * 4, 8, 3, PALE, f' opacity="{1 - i / 7:.2f}"') for i in range(7))
    return f'<g class="sh" style="animation-delay:{delay}s">{trail}</g>'


def drifting_stars(height, count, seed, duration):
    """A star layer drawn twice side by side so it can scroll forever."""
    layer = stars(height, count, seed)
    return f'<g class="drift" style="animation-duration:{duration}s">{layer}<g transform="translate({WIDTH} 0)">{layer}</g></g>'


def moon(cx, cy, distance):
    dot = rect(cx + distance - 7, cy - 7, 14, 14, PALE) + rect(cx + distance - 3, cy - 3, 6, 6, "#4c83c9")
    return f'<g class="orbit" style="transform-origin:{cx}px {cy}px">{dot}</g>'


def exhaust(x, y):
    """Particles leaving the tail of a rocket that points up and to the right."""
    return "".join(
        rect(x + (i % 3) * 5, y + (i % 2) * 5, 8, 8, LEVELS[4 - i % 3], f' class="puff" style="animation-delay:-{i * 0.15:.2f}s"')
        for i in range(8)
    )


def typed_lines(x, y, lines, size):
    """Types each line in turn. Four lines share a 16 second loop."""
    out = []
    for i, line in enumerate(lines):
        first = " first" if i == 0 else ""
        delay = f' style="animation-delay:{i * 4}s"'
        out.append(
            f'<clipPath id="t{i}"><rect class="type{first}"{delay} x="{x}" y="{y - size}" width="{len(line) * size * 0.62:g}" height="{size * 1.5:g}"/></clipPath>'
            f'<g class="phrase{first}"{delay}>' + text(x, y, line, size, MUTED, MONO, f' clip-path="url(#t{i})"') + "</g>"
        )
    return "".join(out)


def stats(calendar):
    counts = [d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]]
    # today may still be empty, so it does not break a streak
    days = counts[:-1] if counts and not counts[-1] else counts
    streak = next((i for i, n in enumerate(reversed(days)) if not n), len(days))
    return {"total": calendar["totalContributions"], "streak": streak,
            "active": sum(1 for n in counts if n), "best": max(counts, default=0)}


def planet(cx, cy, radius, px):
    """Pixel planet with a tilted ring that passes behind, then in front."""
    back, body, front = [], [], []
    steps = int(radius * 2 / px)
    for gx in range(-steps, steps):
        for gy in range(-steps, steps):
            x, y = gx * px, gy * px
            # ring coordinates, rotated by -18 degrees
            a = math.radians(18)
            rx = x * math.cos(a) - y * math.sin(a)
            ry = x * math.sin(a) + y * math.cos(a)
            ring = math.hypot(rx / (radius * 1.75), ry / (radius * 0.45))
            if 0.78 < ring < 1.0:
                color = "#8fbcf5" if ring > 0.9 else "#3f6db3"
                (front if ry > 0 else back).append(rect(cx + x, cy + y, px, px, color))
            if math.hypot(x, y) <= radius:
                light = (-x - y) / (radius * 1.414) + (0.18 if int((ry + radius) / (px * 3)) % 2 else 0)
                shades = ["#10213f", "#1b3a6b", "#2c5a9a", "#4c83c9", "#8fbcf5"]
                body.append(rect(cx + x, cy + y, px, px, shades[max(0, min(4, int((light + 1) * 2.4)))]))
    return f'<g class="fl">{"".join(back + body + front)}</g>'


def rocket(x, y, px, angle=0):
    cells = "".join(
        rect(col * px, row * px, px, px, ROCKET_COLORS[c], ' class="tw" style="animation-duration:.6s"' if c == "f" else "")
        for row, line in enumerate(ROCKET)
        for col, c in enumerate(line)
        if c != "."
    )
    w, h = len(ROCKET[0]) * px, len(ROCKET) * px
    return f'<g transform="translate({x} {y}) rotate({angle} {w / 2} {h / 2})"><g class="fl">{cells}</g></g>'


def banner(user):
    live = stats(fetch_calendar(user))
    height = 380
    body = [drifting_stars(height, 80, 7, 120), drifting_stars(height, 40, 8, 60)]
    body += [shooting_star(900, 40, 1), shooting_star(1220, 90, 3.6), shooting_star(620, 20, 5.3)]
    body += [planet(1055, 150, 74, 6), moon(1055, 150, 158), exhaust(778, 212), rocket(800, 128, 7, 40)]
    body += [
        text(72, 92, "> open for comms", 17, ACCENT, MONO),
        text(68, 162, "Christine Mosqueda", 62, TEXT, extra=' font-weight="800" letter-spacing="-1.5"'),
        text(72, 207, 'a.k.a. "Rocket Puncher"  /  System Analyst', 25, ACCENT, extra=' font-weight="700"'),
        typed_lines(72, 244, [
            "Systems by day. Rockets after hours.",
            "I map how people actually work.",
            "I turn it into product requirements.",
            "Then I test what gets built.",
        ], 19),
        text(1208, 272, f"{live['total']:,} contributions this year  /  {live['streak']} day streak", 13, PALE, MONO, ' text-anchor="end"'),
        '<line x1="72" y1="284" x2="1208" y2="284" stroke="#60a5fa" stroke-opacity=".25"/>',
    ]
    accounts = [
        (72, "LINKEDIN", "in/christine-mosqueda-ba202b333"),
        (468, "GITHUB", "rocketpuncher1000"),
        (772, "EMAIL", "mosqueda.christinereisa04@gmail.com"),
    ]
    for x, label, value in accounts:
        body.append(text(x, 317, label, 13, ACCENT, MONO, ' letter-spacing="2"'))
        body.append(text(x, 345, value, 18, TEXT, MONO))
    label = (
        "Christine Mosqueda, Rocket Puncher, System Analyst. LinkedIn: christine-mosqueda-ba202b333. "
        "GitHub: rocketpuncher1000. Email: mosqueda.christinereisa04@gmail.com"
    )
    return document(height, label, "".join(body))


def fetch_calendar(user):
    saved = os.environ.get("CONTRIB_JSON")
    if saved:
        payload = json.loads(Path(saved).read_text(encoding="utf-8"))
    else:
        query = (
            "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
            "totalContributions weeks{contributionDays{contributionCount contributionLevel date weekday}}}}}}"
        )
        request = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
            headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def star_cell(cx, cy, level, delay):
    color = LEVELS[level]
    if level == 0:
        return rect(cx - 2, cy - 2, 4, 4, color)
    if level == 1:
        return rect(cx - 3.5, cy - 3.5, 7, 7, color)
    if level == 2:
        return rect(cx - 7, cy - 2.5, 14, 5, color) + rect(cx - 2.5, cy - 7, 5, 14, color)
    glow = f'<circle cx="{cx:g}" cy="{cy:g}" r="{level * 3.2:g}" fill="{color}" opacity=".2"/>'
    shape = rect(cx - 9, cy - 3, 18, 6, color) + rect(cx - 3, cy - 9, 6, 18, color) + rect(cx - 6, cy - 6, 12, 12, color)
    if level == 4:
        return f'<g class="tw" style="animation-delay:-{delay:.1f}s">{glow}{shape}</g>'
    return glow + rect(cx - 8, cy - 2.5, 16, 5, color) + rect(cx - 2.5, cy - 8, 5, 16, color)


def contrib(user):
    calendar = fetch_calendar(user)
    weeks = calendar["weeks"]
    height, step, top = 390, 22, 110
    left = (WIDTH - step * len(weeks)) / 2
    names = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    days = [d for w in weeks for d in w["contributionDays"]]
    peak = max((d["contributionCount"] for d in days), default=0) or 1

    live = stats(calendar)
    body = [drifting_stars(height, 90, 21, 100), shooting_star(560, 34, 3), shooting_star(1100, 20, 6)]
    body.append(text(left, 52, "// mission log", 15, ACCENT, MONO))
    body.append(text(left, 80, f"{calendar['totalContributions']:,} contributions charted in the last year", 24, TEXT, extra=' font-weight="700"'))

    month, label_x = None, -100
    for i, week in enumerate(weeks):
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        x = left + i * step
        if first.month != month:
            if month is not None and x - label_x > 40:
                body.append(text(x, top + 7 * step + 22, first.strftime("%b").lower(), 12, MUTED, MONO))
                label_x = x
            month = first.month
        for day in week["contributionDays"]:
            weekday = day.get("weekday", date.fromisoformat(day["date"]).isoweekday() % 7)
            count = day["contributionCount"]
            level = day.get("contributionLevel")
            level = names.index(level) if level else (min(4, math.ceil(count / peak * 4)) if count else 0)
            cell = star_cell(x + step / 2, top + weekday * step + step / 2, level, (i + weekday) % 7 * 0.45)
            body.append(f'<g class="pop" style="animation-delay:{i * 0.04 + weekday * 0.03:.2f}s">{cell}</g>')

    span = step * len(weeks)
    body.append(rect(left, top - 4, 3, 7 * step + 8, PALE, f' class="scan" style="--span:{span}px"'))
    lane = top + 7 * step + 58
    ship = "".join(rect(-14 - n * 13, 26 - (n % 2) * 4, 9, 5, LEVELS[max(1, 4 - n // 2)], f' class="tw" style="animation-duration:.5s;animation-delay:-{n * 0.08:.2f}s"') for n in range(8))
    body.append(f'<g class="fly">{ship}{rocket(0, 0, 4, 90)}</g>')
    body[-1] = f'<g transform="translate(0 {lane - 28})">{body[-1]}</g>'
    body.append(text(left, height - 28, f"{live['streak']} day streak  /  {live['active']} active days  /  best day: {live['best']}", 13, PALE, MONO))
    legend_y = height - 32
    body.append(text(WIDTH - left - 215, legend_y + 4, "quiet", 12, MUTED, MONO))
    body += [star_cell(WIDTH - left - 158 + n * 27, legend_y, n, 0) for n in range(5)]
    body.append(text(WIDTH - left - 30, legend_y + 4, "lit", 12, MUTED, MONO))
    body.append(rocket(WIDTH - left - 62, 24, 4.5, 45))
    return document(height, f"{user}: {calendar['totalContributions']} contributions in the last year, drawn as stars", "".join(body))


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("banner", "contrib"):
        raise SystemExit(__doc__)
    kind, target = sys.argv[1], Path(sys.argv[2])
    user = os.environ.get("GITHUB_USERNAME", "rocketpuncher1000")
    svg = banner(user) if kind == "banner" else contrib(user)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
