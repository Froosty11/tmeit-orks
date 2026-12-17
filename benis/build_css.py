#!/usr/bin/env python3
"""Build benis/moon.css: css/view.css + the 36 hover strips + css/style.css.

usage: python3 benis/build_css.py

The strips are the ::after of existing profile elements, laid side by side over
the view. Some are nested (a section, its header, its title), so a hovered
title also hovers its section: the rules are written outermost first, so the
innermost hovered strip wins.
"""
from pathlib import Path

HERE = Path(__file__).parent
TURN, AWAY, EARTH = 3585, 648, 2440   # world width, starting view centre, strike
R = '[data-profile="root"]'


def p(name):
    return f'[data-profile="{name}"]'


def sec(n, *inner):
    return " ".join([f'{p("section")}:nth-child({n})', *inner])


# (selector, depth) in strip order, left to right across the view
ZONES = [
    (p("name"), 1), (p("badges"), 1), (p("actions"), 1), (p("membership"), 2), (p("roles"), 2),
    (sec(2), 1), (sec(2, p("section-header")), 2), (sec(2, p("section-title")), 3),
    (sec(3), 1), (sec(3, p("section-header")), 2), (sec(3, p("section-title")), 3), (p("details"), 2),
]
for k in range(1, 6):
    ZONES += [(f'{p("detail-label")}:nth-of-type({k})', 3), (f'{p("detail-value")}:nth-of-type({k})', 3)]
ZONES += [
    (sec(4), 1), (sec(4, p("section-header")), 2), (sec(4, p("section-title")), 3),
    (p("history"), 2),
    (f'{p("history-item")}:nth-child(1)', 3), (f'{p("history-item")}:nth-child(1) {p("history-value")}', 4),
    (f'{p("history-item")}:nth-child(1) {p("history-dates")}', 4),
    (f'{p("history-item")}:nth-child(2)', 3), (f'{p("history-item")}:nth-child(2) {p("history-dates")}', 4),
    (sec(5), 1), (sec(5, p("section-header")), 2), (sec(5, p("section-title")), 3),
    (p("footer"), 1), (p("webring"), 2),
]
N = len(ZONES)
assert N == 36, N


def centre(j):
    """World x at the middle of the view while strip j is hovered."""
    return AWAY + ((j + 0.5) / N - 0.5) * TURN


def faces_earth(j):
    d = (centre(j) - EARTH) % TURN
    return min(d, TURN - d) < 260


def build():
    out = []
    # the strips themselves
    out.append(":is(\n  " + ",\n  ".join(s for s, _ in ZONES) + ")::after {\n"
               "  content: \"\"; position: absolute; top: 0; height: 660px; width: calc(100% / 36); z-index: 6;\n"
               "  pointer-events: auto; cursor: crosshair; background: none; border: 0; margin: 0; padding: 0;\n}")
    for j, (s, _) in enumerate(ZONES):
        out.append(f"{s}::after {{ left: calc(100% * {j} / {N}); }}")
    # turning: outermost first so the innermost hovered strip wins
    out.append(f"{R}:has(:is({', '.join(s for s, _ in ZONES)}):hover) {{ transition: --c 0s, --fired 0s 999999s; }}")
    order = sorted(range(N), key=lambda j: ZONES[j][1])
    for j in order:
        s = ZONES[j][0]
        c = centre(j)
        hdg = round((c % TURN) / TURN * 360) % 360
        out.append(f"{R}:has({s}:hover) {{ --c: {c:.0f}px; }}")
        out.append(f'{R}:has({s}:hover) {p("badges")}::before {{ content: "HDG {hdg:03d}° · O₂ 94% · SUIT 3.8 PSI"; }}')
    # facing Earth wakes Benis up (but not the badge's inner strips, which look past it)
    fire = [ZONES[j][0] for j in range(N) if faces_earth(j)]
    inner = [ZONES[j][0] for j in range(N) if not faces_earth(j) and ZONES[j][1] > 1]
    blockers = [s for s in inner if any(s.startswith(f) for f in fire) or s in (p("membership"), p("roles"))]
    rule = f"{R}:has(:is({', '.join(fire)}):hover)"
    if blockers:
        rule += f":not(:has(:is({', '.join(blockers)}):hover))"
    out.append(f"{rule} {{ --fired: 1; transition: --c 0s, --fired 0s; }}")
    return "\n".join(out) + "\n", fire, blockers


if __name__ == "__main__":
    zones, fire, blockers = build()
    view = (HERE / "css/view.css").read_text()
    style = (HERE / "css/style.css").read_text()
    css = view + zones + "\n" + style
    (HERE / "moon.css").write_text(css)
    print(f"moon.css: {len(css)} characters (limit 100000)")
    print("fires on:", fire)
    print("blocked by:", blockers)
