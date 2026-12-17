#!/usr/bin/env python3
"""Build the hosted images for Benis's moon profile (benis/moon.css).

usage: python benis/build_assets.py      (needs Pillow)

The view is one full 360° turn of the Apollo 17 panorama, 3585 px wide and
1000 px tall in "world" coordinates. Every layer below shares that size so the
CSS can repeat them side by side and slide them together to turn the view:

  world.jpg     sky, stars, Earth and the ground photo
  cracks.svg    crater, hole, the black cracks and dust (shown after the strike)
  rod.svg       the rod from Earth, rounded off where it enters the hole
  cutouts.png   the astronaut and rover, laid back over the cracks
  patch.svg     the mission patch on the avatar

Sources in benis/src are public-domain NASA images (Apollo 17 panorama, the
Blue Marble, and the astronaut and rover cut out of the panorama).
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SRC, OUT = HERE / "src", HERE / "img"
W, H = 3585, 1000            # one full turn
GROUND_Y = 420               # top of the ground photo in the world
EARTH = (2290, 330, 120)     # left, top, size
STRIKE = (2525, 900)         # where the rod hits, just in front of you
HOLE = (2527, 900, 58, 16)   # cx, cy, rx, ry of the hole the rod goes into


def world():
    im = Image.new("RGB", (W, H), "black")
    stars = Image.new("L", (W, 560), 0)
    d = ImageDraw.Draw(stars)
    rnd = random.Random(7)
    for _ in range(900):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 560) ** 1.0
        r = rnd.choice([0.6, 0.8, 1.0, 1.3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(120, 255))
    fade = Image.linear_gradient("L").resize((W, 560)).point(lambda v: 255 if v < 200 else int(255 * (255 - v) / 55))
    stars = Image.composite(stars, Image.new("L", stars.size, 0), fade)
    im.paste(Image.new("RGB", stars.size, (235, 240, 255)), (0, 0), stars)
    im.paste(Image.open(SRC / "ground360.jpg").convert("RGB"), (0, GROUND_Y))
    earth = Image.open(SRC / "earth.png").convert("RGBA").resize((EARTH[2], EARTH[2]), Image.LANCZOS)
    im.paste(earth, EARTH[:2], earth)
    im.save(OUT / "world.jpg", quality=80, optimize=True, progressive=True)


def cutouts():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name, xy, size in (("rover", (2010, 570), (250, 180)), ("astronaut", (2640, 520), (220, 296))):
        part = Image.open(SRC / f"{name}.png").convert("RGBA").resize(size, Image.LANCZOS)
        im.alpha_composite(part, xy)
    im.save(OUT / "cutouts.png", optimize=True)


def crack_paths():
    """Jagged cracks running out from the strike, foreshortened as they run away from you."""
    random.seed(20)
    ix, iy = 2520, 940

    def walk(x, y, ang, length, seg=(14, 34), jit=28):
        pts, total = [(x, y)], 0
        while total < length:
            a = math.radians(ang + random.uniform(-jit, jit))
            s = random.uniform(*seg)
            dx, dy = math.cos(a) * s, math.sin(a) * s
            if dy < 0:
                dy *= 0.38
            x, y, total = x + dx, y + dy, total + s
            pts.append((x, y))
            if y > 1000 or x < 0 or x > 3900:
                break
        return pts

    def d(pts):
        return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)

    mains, branches = [], []
    for ang, length in [(-175, 900), (-150, 620), (-120, 380), (-60, 420), (-30, 700), (-5, 950),
                        (25, 300), (70, 160), (110, 170), (150, 340), (178, 520)]:
        pts = walk(ix + random.uniform(-20, 20), iy + random.uniform(-6, 6), ang, length)
        mains.append(d(pts))
        for i in range(3, len(pts) - 2, random.randint(4, 7)):
            bx, by = pts[i]
            branches.append(d(walk(bx, by, ang + random.choice([-1, 1]) * random.uniform(30, 70),
                                   random.uniform(60, 200), seg=(8, 20))))
    return mains, branches


def cracks_svg():
    mains, branches = crack_paths()
    sx, sy = STRIKE
    cx, cy, rx, ry = HOLE
    paths = lambda ds: "".join(f'<path d="{p}"/>' for p in ds)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>@keyframes dust{{50%{{transform:scale(1.14);opacity:.7}}}}.dust{{transform-origin:{sx}px 880px;animation:dust 1.8s ease-in-out infinite}}@media (prefers-reduced-motion:reduce){{.dust{{animation:none}}}}</style>
<defs>
<radialGradient id="dg"><stop offset="0" stop-color="#b8b2ac" stop-opacity=".7"/><stop offset=".5" stop-color="#9c9690" stop-opacity=".35"/><stop offset="1" stop-color="#9c9690" stop-opacity="0"/></radialGradient>
<g id="m">{paths(mains)}</g><g id="b">{paths(branches)}</g>
<g id="c" transform="translate({sx},{sy}) scale(1.7,1.5) translate(-{sx},-940)" fill="none" stroke-linecap="round" stroke-linejoin="round">
<use xlink:href="#m" stroke="#4a4540" stroke-width="10"/><use xlink:href="#b" stroke="#4a4540" stroke-width="5.5"/>
<use xlink:href="#m" stroke="#000" stroke-width="7"/><use xlink:href="#b" stroke="#000" stroke-width="3.5"/>
</g>
</defs>
<ellipse cx="{cx}" cy="{cy + 4}" rx="140" ry="36" fill="#3a3632" opacity=".65"/>
<path d="M{cx - 135} {cy} A135 32 0 0 1 {cx + 135} {cy}" fill="none" stroke="#a49e97" stroke-width="3" opacity=".6"/>
<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#030202"/>
<use xlink:href="#c"/><use xlink:href="#c" x="-{W}"/>
<ellipse class="dust" cx="{sx}" cy="880" rx="230" ry="70" fill="url(#dg)"/>
</svg>
'''
    (OUT / "cracks.svg").write_text(svg)


def rod_svg():
    """A solid off-white rod: hair-thin at Earth, wide near you, rounded off into the hole."""
    s, e = (2366, 437), STRIKE
    dx, dy = e[0] - s[0], e[1] - s[1]
    n = (dy / math.hypot(dx, dy), -dx / math.hypot(dx, dy))
    ts = [i / 20 for i in range(21)] + [1.06, 1.12]
    hw = lambda t: 1.5 + 46 * min(t, 1) ** 2.5

    def edge(f, tt=ts):
        return [(s[0] + t * dx + n[0] * f * hw(t), s[1] + t * dy + n[1] * f * hw(t)) for t in tt]

    def poly(f0, f1):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in edge(f0) + edge(f1)[::-1])

    def vein(f, t0, t1, steps=6):
        ts_ = [t0 + (t1 - t0) * i / steps for i in range(steps + 1)]
        return "M" + " L".join(f"{s[0] + t * dx + n[0] * f(t) * hw(t):.1f} {s[1] + t * dy + n[1] * f(t) * hw(t):.1f}" for t in ts_)

    veins = [
        (lambda t: -0.5 + 0.16 * math.sin(t * 26 + 0.4), 0.5, 1.1),
        (lambda t: -0.05 + 0.2 * math.sin(t * 19 + 2.0), 0.6, 1.1),
        (lambda t: 0.42 + 0.14 * math.sin(t * 23 + 4.1), 0.55, 1.1),
        (lambda t: 0.75 + 0.1 * math.sin(t * 30 + 1.0), 0.72, 1.1),
        (lambda t: -0.05 + 0.2 * math.sin(0.8 * 19 + 2.0) - (t - 0.8) * 2.4, 0.8, 0.95),
        (lambda t: 0.42 + 0.14 * math.sin(0.86 * 23 + 4.1) + (t - 0.86) * 2.0, 0.86, 1.0),
    ]
    vein_paths = []
    for f, a, b in veins:
        t0 = a
        for tend, w in ((0.75, 0.8), (0.9, 1.6), (1.12, 2.6)):
            t1 = min(b, tend)
            if t1 > t0:
                vein_paths.append(f'<path stroke-width="{w}" d="{vein(f, t0, t1)}"/>')
                t0 = t1
    cx, cy, rx, ry = HOLE
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<clipPath id="hole"><rect width="{W}" height="{cy}"/><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>
<clipPath id="rod"><polygon points="{poly(-1, 1)}"/></clipPath>
</defs>
<g clip-path="url(#hole)">
<polygon points="{poly(-1, 1)}" fill="#f3dccf"/>
<polygon points="{poly(0.35, 1)}" fill="#a87a66" opacity=".45"/>
<polygon points="{poly(-0.62, -0.22)}" fill="#fff" opacity=".85"/>
<g clip-path="url(#rod)" fill="none" stroke="#a8707c" stroke-linecap="round" stroke-linejoin="round" opacity=".5">{"".join(vein_paths)}</g>
</g>
<path d="M{cx - rx} {cy} A{rx} {ry} 0 0 0 {cx + rx} {cy}" fill="none" stroke="#1c1916" stroke-width="3"/>
</svg>
'''
    (OUT / "rod.svg").write_text(svg)


def patch_svg():
    font = "Futura, 'Century Gothic', 'Avenir Next', 'Trebuchet MS', sans-serif"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="200" height="200" viewBox="0 0 200 200">
<defs>
<clipPath id="in"><circle cx="100" cy="100" r="70"/></clipPath>
<path id="top" d="M22 100 A78 78 0 0 1 178 100"/>
<path id="bot" d="M14 100 A86 86 0 0 0 186 100"/>
</defs>
<circle cx="100" cy="100" r="97" fill="#1f3a7a" stroke="#d9b44a" stroke-width="5"/>
<circle cx="100" cy="100" r="71" fill="#05070d" stroke="#d9b44a" stroke-width="2"/>
<g clip-path="url(#in)">
<circle cx="60" cy="56" r="1.2" fill="#fff"/><circle cx="140" cy="48" r="1" fill="#fff"/><circle cx="150" cy="96" r="1.3" fill="#fff"/><circle cx="110" cy="40" r=".9" fill="#fff"/><circle cx="44" cy="104" r="1" fill="#fff"/>
<circle cx="72" cy="72" r="17" fill="#2f6fd0"/>
<path d="M62 66 q6 -6 12 -2 q4 5 -2 9 q-6 2 -10 -7z M76 80 q6 -2 8 4 q-4 4 -8 -4z" fill="#3f9a4f"/>
<path d="M58 72 q10 4 26 -6" stroke="#fff" stroke-width="2" fill="none" opacity=".8"/>
<ellipse cx="100" cy="182" rx="110" ry="46" fill="#9b968f"/>
<ellipse cx="70" cy="158" rx="12" ry="3" fill="#7d7872"/><ellipse cx="146" cy="166" rx="9" ry="2.5" fill="#7d7872"/>
<polygon points="76,86 79,85 126,146 116,150" fill="#f3dccf"/>
<ellipse cx="121" cy="148" rx="9" ry="3" fill="#120f0d"/>
<path d="M121 148 l-18 4 M121 148 l20 6 M121 148 l-6 10" stroke="#111" stroke-width="1.5"/>
</g>
<text font-family="{font}" font-weight="700" font-size="17" letter-spacing="3" fill="#f2ead6" text-anchor="middle"><textPath xlink:href="#top" startOffset="50%">BENIS · HERTING</textPath></text>
<text font-family="{font}" font-weight="700" font-size="15" letter-spacing="3" fill="#f2ead6" text-anchor="middle"><textPath xlink:href="#bot" startOffset="50%">TMEIT · EARTH TO LUNA</textPath></text>
</svg>
'''
    (OUT / "patch.svg").write_text(svg)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    world()
    cutouts()
    cracks_svg()
    rod_svg()
    patch_svg()
    for p in sorted(OUT.iterdir()):
        print(f"{p.name:16} {p.stat().st_size:>8}")
