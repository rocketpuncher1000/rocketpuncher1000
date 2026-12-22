"""Draws the README body cards as SVG.

    python scripts/cards.py

Edit the content below, run this, and commit the files it writes to assets/.
"""

import textwrap
from pathlib import Path

from space import ACCENT, BG, MONO, MUTED, PALE, STYLE, TEXT, rect, text

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PANEL, LINE = "#0b1627", "#1f3a63"
BOLD = ' font-weight="700"'
ROUND = ' rx="14"'

ICONS = {
    "book": ["........", "###..###", "#..##..#", "#..##..#", "#..##..#", "#..##..#", "########", "...##..."],
    "wrench": [".....##.", "....##..", "....##.#", "....####", "...###..", "..###...", ".###....", "##......"],
    "chip": ["..#..#..", ".######.", "##....##", ".#.##.#.", ".#.##.#.", "##....##", ".######.", "..#..#.."],
}

FLOW = ["map", "specify", "build", "test"]

AREAS = [("book", "EdTech"), ("wrench", "Internal tools"), ("chip", "AI & automation")]

STACK = [
    ("languages", [("TypeScript", "#3178c6"), ("Python", "#4b8bbe"), ("PHP", "#8a8fd0")]),
    ("frontend", [("React", "#61dafb"), ("Next.js", "#eef4fc"), ("Vite", "#8b8cff"), ("Tailwind", "#22d3ee"), ("Expo", "#9fb0c7")]),
    ("backend + data", [("Node.js", "#5fa04e"), ("Express", "#9fb0c7"), ("Laravel", "#ff5a4e"), ("PostgreSQL", "#6b8ee8"), ("SQLite", "#4fa3d9"), ("Drizzle", "#c5f74f")]),
    ("testing + tools", [("Playwright", "#2ead33"), ("Postman", "#ff6c37"), ("pnpm", "#f6de24"), ("Git", "#f05032"), ("Jupyter", "#f37626"), ("Laragon", "#38bdf8")]),
    ("terminal", [("PowerShell", "#5391fe"), ("CMD", "#9fb0c7"), ("WSL", "#0078d4")]),
]

# file name, name, platform, description (two lines at most)
TOOLS = [
    ("wyzard", "Wyzard", "web · in progress", "Visual studio for e-books, comics and editorial layouts"),
    ("notibai", "NotiBai", "windows · pilot", "Widget that ranks your GitHub reviews and mentions"),
    ("captix", "Captix", "windows · early release", "Turns manual bug reports into docs and issues"),
    ("herdr", "herdr-always-open", "windows, linux · stable", "Restores your Herdr panes and agents after a reboot"),
    ("rocket-skill", "Rocket Skill", "agent skill", "Project docs as shared context for coding agents"),
    ("portfolio", "More in orbit", "portfolio", "Case studies, writing and art at rocketpuncher.vercel.app"),
]


def svg(width, height, label, body):
    label = label.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    dots = "".join(
        rect((i * 137) % (width - 20) + 10, (i * 89) % (height - 20) + 10, 2, 2, "#3d5a86",
             f' class="tw" style="animation-delay:-{i % 7 * 0.5}s"')
        for i in range(width * height // 9000)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{label}"><title>{label}</title>{STYLE}'
        f'{rect(0, 0, width, height, BG, ROUND)}{dots}{body}</svg>\n'
    )


def panel(x, y, w, h, stroke=LINE):
    return rect(x, y, w, h, PANEL, f' rx="10" stroke="{stroke}"')


def wrapped(x, y, value, columns, size=14, fill=MUTED, leading=20):
    return "".join(text(x, y + i * leading, line, size, fill) for i, line in enumerate(textwrap.wrap(value, columns)))


def icon(x, y, name, px=4):
    return "".join(
        rect(x + col * px, y + row * px, px, px, ACCENT)
        for row, line in enumerate(ICONS[name])
        for col, c in enumerate(line)
        if c == "#"
    )


def overview():
    body = [
        text(24, 38, "I map how people actually work, turn what I learn into product", 20, TEXT, extra=BOLD),
        text(24, 64, "requirements, and test what gets built.", 20, TEXT, extra=BOLD),
        text(24, 94, "System Analyst · Full Stack Developer at AdaptiveHub · Cagayan de Oro, PH", 15, ACCENT),
        '<line x1="70" y1="134" x2="380" y2="134" stroke="#1f3a63" stroke-width="3" stroke-dasharray="6 6"/>',
        '<style>.go{animation:go 6s linear infinite}@keyframes go{to{transform:translateX(310px)}}</style>',
        f'<g class="go">{rect(65, 129, 10, 10, PALE)}</g>',
    ]
    for i, step in enumerate(FLOW):
        x = 24 + i * 106
        body += [panel(x, 118, 92, 32, ACCENT), text(x + 46, 139, step, 15, TEXT, MONO, ' text-anchor="middle"')]
    for i, (name, title) in enumerate(AREAS):
        y = 16 + i * 48
        body += [panel(626, y, 190, 40), icon(640, y + 8, name, 3), text(676, y + 26, title, 15, TEXT, extra=BOLD)]
    label = "I map how people actually work, turn what I learn into product requirements, and test what gets built. System Analyst, Full Stack Developer at AdaptiveHub, Cagayan de Oro, Philippines. Focus: EdTech, internal tools, AI and automation."
    return svg(840, 166, label, "".join(body))


def stack():
    body = []
    for row, (group, items) in enumerate(STACK):
        y = 14 + row * 36
        body.append(text(24, y + 19, group, 13, ACCENT, MONO))
        x = 158
        for name, color in items:
            width = len(name) * 7.6 + 32
            body += [panel(x, y, width, 28), rect(x + 10, y + 10, 8, 8, color), text(x + 24, y + 19, name, 13, TEXT)]
            x += width + 8
    label = "Tech stack. " + " ".join(f"{g}: {', '.join(n for n, _ in items)}." for g, items in STACK)
    return svg(840, 200, label, "".join(body))


def tool(name, platform, description):
    body = "".join([
        panel(1, 1, 270, 108),
        rect(16, 0, 46, 3, ACCENT),
        text(16, 30, name, 18, TEXT, extra=BOLD),
        text(256, 28, "↗", 16, ACCENT, extra=' text-anchor="end"'),
        text(16, 50, platform, 12, ACCENT, MONO),
        wrapped(16, 74, description, 36, 14, leading=19),
    ])
    return svg(272, 110, f"{name}, {platform}. {description}", body)


def main():
    ASSETS.mkdir(exist_ok=True)
    files = {"overview": overview(), "stack": stack()}
    files.update({f"tool-{slug}": tool(*rest) for slug, *rest in TOOLS})
    for name, data in files.items():
        (ASSETS / f"{name}.svg").write_text(data, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
