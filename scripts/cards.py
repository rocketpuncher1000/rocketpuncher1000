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

PROFILE = [
    ("ROLE", "System Analyst", "now Full Stack Developer at AdaptiveHub"),
    ("BASED IN", "Cagayan de Oro", "Philippines"),
    ("BACKGROUND", "Product design and QA", "plus full-stack development"),
    ("OFF THE CLOCK", "Art, anime, reading", "science, horror lore, pop culture"),
]

FLOW = [("map", "how people work"), ("specify", "product requirements"), ("build", "with agentic AI"), ("test", "what gets built")]

AREAS = [
    ("book", "EdTech", "Learning products and the workflows around them"),
    ("wrench", "Internal tools", "Company and workforce tooling with automation built in"),
    ("chip", "AI & automation", "Agentic development, RAG, and model evaluation"),
]

EXPERIENCE = [
    ("Nov 2026 – now", "Full Stack Developer", "AdaptiveHub", "EdTech solutions and internal tools through agentic development"),
    ("Jul – Nov 2026", "Product Systems Analyst", "AdaptiveHub", "AI automation blueprints, technical specs, quality validation"),
    ("May – Jul 2026", "Creatives & Product Support", "AdaptiveHub", "Digital product design and support, then end-to-end QA"),
    ("Feb – Apr 2026", "Layout Artist & QA Intern", "CK Children’s Publishing", "DepEd MATATAG resources, manual QA, defect tracking"),
    ("Mar 2025 – Jan 2026", "Team Lead & QA Lead", "USTP · QuickEase 2.0", "AI literacy platform, 77.95 System Usability Scale"),
]

# file name, name, platform, status, description
TOOLS = [
    ("wyzard", "Wyzard", "web · browser extension", "in progress", "Local-first visual studio for e-books, comics and editorial publications. Exports to Web, EPUB 3, PDF and CBZ."),
    ("notibai", "NotiBai", "windows", "pilot", "Always-on-top widget that ranks your GitHub reviews, mentions and assignments by what you have checked out."),
    ("captix", "Captix", "windows · chromium", "early release", "Local-first QA companion that turns manual bug reports into Markdown, GitHub Issues and Playwright drafts."),
    ("herdr", "herdr-always-open", "windows · linux", "stable", "After a reboot, every Herdr pane comes back running what it was, including agent conversations."),
    ("rocket-skill", "Rocket Skill", "agent-agnostic", "skill", "Turns a project's technical documentation into shared context for coding agents."),
    ("portfolio", "More in orbit", "rocketpuncher.vercel.app", "portfolio", "Case studies, writing and an art gallery live on my portfolio."),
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


def profile():
    body = [
        text(28, 46, "I map how people actually work, turn what I learn into", 22, TEXT, extra=BOLD),
        text(28, 76, "product requirements, and test what gets built.", 22, TEXT, extra=BOLD),
    ]
    for i, (key, value, note) in enumerate(PROFILE):
        x, y = 24 + (i % 2) * 400, 100 + (i // 2) * 100
        body += [
            panel(x, y, 392, 90),
            rect(x, y + 18, 3, 54, ACCENT),
            text(x + 20, y + 27, key, 12, ACCENT, MONO, ' letter-spacing="2"'),
            text(x + 20, y + 53, value, 19, TEXT, extra=BOLD),
            text(x + 20, y + 74, note, 13, MUTED),
        ]
    label = "Profile. " + " ".join(f"{k}: {v}, {n}." for k, v, n in PROFILE)
    return svg(840, 312, label, "".join(body))


def work():
    body = ['<line x1="120" y1="52" x2="720" y2="52" stroke="#1f3a63" stroke-width="3" stroke-dasharray="6 6"/>']
    body.append('<style>.go{animation:go 6s linear infinite}@keyframes go{to{transform:translateX(600px)}}</style>')
    body.append(f'<g class="go">{rect(114, 46, 12, 12, PALE)}</g>')
    for i, (step, note) in enumerate(FLOW):
        x = 120 + i * 200
        body += [
            f'<circle cx="{x}" cy="52" r="24" fill="{PANEL}" stroke="{ACCENT}" stroke-width="2"/>',
            text(x, 58, str(i + 1), 17, TEXT, MONO, ' text-anchor="middle"'),
            text(x, 101, step, 18, TEXT, extra=BOLD + ' text-anchor="middle"'),
            text(x, 122, note, 13, MUTED, extra=' text-anchor="middle"'),
        ]
    for i, (name, title, note) in enumerate(AREAS):
        x = 24 + i * 268
        body += [panel(x, 148, 256, 142), icon(x + 20, 166, name), text(x + 20, 226, title, 18, TEXT, extra=BOLD),
                 wrapped(x + 20, 250, note, 31, 13, leading=18)]
    label = "What I work on. " + " ".join(f"{s} {n}." for s, n in FLOW) + " " + " ".join(f"{t}: {n}." for _, t, n in AREAS)
    return svg(840, 312, label, "".join(body))


def experience():
    body = ['<line x1="190" y1="50" x2="190" y2="426" stroke="#1f3a63" stroke-width="3"/>']
    for i, (when, role, place, focus) in enumerate(EXPERIENCE):
        y = 20 + i * 94
        body += [
            text(166, y + 35, when, 12, PALE if i == 0 else MUTED, MONO, ' text-anchor="end"'),
            panel(214, y, 602, 80, ACCENT if i == 0 else LINE),
            text(234, y + 29, role, 18, TEXT, extra=BOLD),
            text(798, y + 29, place, 13, ACCENT, extra=' text-anchor="end"'),
            text(234, y + 58, focus, 14, MUTED),
            rect(183, y + 23, 14, 14, ACCENT if i == 0 else "#3f6db3", ' class="tw"' if i == 0 else ""),
        ]
    label = "Experience. " + " ".join(f"{w}: {r}, {p}. {f}." for w, r, p, f in EXPERIENCE)
    return svg(840, 490, label, "".join(body))


def tool(name, platform, status, description):
    pill = len(status) * 7.4 + 20
    body = "".join([
        panel(1, 1, 410, 178),
        rect(22, 0, 70, 3, ACCENT),
        text(22, 42, name, 22, TEXT, extra=BOLD),
        text(390, 40, "↗", 20, ACCENT, extra=' text-anchor="end"'),
        text(22, 65, platform, 12, ACCENT, MONO),
        wrapped(22, 94, description, 53),
        rect(22, 145, pill, 22, "#10213f", ' rx="11"'),
        text(22 + pill / 2, 160, status, 12, PALE, MONO, ' text-anchor="middle"'),
    ])
    return svg(412, 180, f"{name}, {platform}, {status}. {description}", body)


def main():
    ASSETS.mkdir(exist_ok=True)
    files = {"profile": profile(), "work": work(), "experience": experience()}
    files.update({f"tool-{slug}": tool(*rest) for slug, *rest in TOOLS})
    for name, content in files.items():
        (ASSETS / f"{name}.svg").write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
