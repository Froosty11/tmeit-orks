"""Original ork-style artwork for the TMEIT orky theme, drawn as SVG.

Every function returns an SVG string. build.py embeds them into the CSS
as data URIs so the theme stays a single uploadable file.
"""
import math
import random

INK = "#16130e"


def svg(w, h, body, defs=""):
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}'>"
        f"<defs>{defs}</defs>{body}</svg>"
    )


def paint_filter(fid, wobble=2.5, chip=True, seed=3):
    """Hand-painted look: wobbly edges plus chipped paint."""
    chip_part = (
        f"<feTurbulence type='fractalNoise' baseFrequency='.09' numOctaves='3' seed='{seed + 7}' result='c'/>"
        "<feColorMatrix in='c' type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  14 0 0 0 -9.9' result='m'/>"
        "<feComposite in='d' in2='m' operator='out'/>"
        if chip
        else ""
    )
    return (
        f"<filter id='{fid}' x='-8%' y='-8%' width='116%' height='116%'>"
        f"<feTurbulence type='fractalNoise' baseFrequency='.045' numOctaves='2' seed='{seed}' result='n'/>"
        f"<feDisplacementMap in='SourceGraphic' in2='n' scale='{wobble}' xChannelSelector='R' yChannelSelector='G' result='d'/>"
        f"{chip_part}</filter>"
    )


# --------------------------------------------------------------------------
# Ork skull glyph
# --------------------------------------------------------------------------
def skull(fill="#f2c200", ink=INK, chip=True):
    s = f"stroke='{ink}' stroke-width='4' stroke-linejoin='round'"
    body = (
        "<g filter='url(#p)'>"
        # cranium
        f"<path d='M17 47 C14 22 31 7 50 7 C69 7 86 22 83 47 L80 60 L69 65 L31 65 L20 60 Z' fill='{fill}' {s}/>"
        # crack
        f"<path d='M51 9 L46 19 L53 25 L48 33' fill='none' stroke='{ink}' stroke-width='2.6' stroke-linejoin='round'/>"
        # angry eyes
        f"<path d='M25 34 L46 42 L44 53 L28 50 Z' fill='{ink}'/>"
        f"<path d='M75 34 L54 42 L56 53 L72 50 Z' fill='{ink}'/>"
        # nose
        f"<path d='M45.5 56 L54.5 56 L50 63 Z' fill='{ink}'/>"
        # jaw
        f"<path d='M21 67 L79 67 L75 86 L61 93 L39 93 L25 86 Z' fill='{fill}' {s}/>"
        f"<path d='M35 68 V82 M43 68 V84 M50 68 V85 M57 68 V84 M65 68 V82' stroke='{ink}' stroke-width='3'/>"
        # tusks
        f"<path d='M23 74 L34 71 L20 43 Z' fill='{fill}' {s}/>"
        f"<path d='M77 74 L66 71 L80 43 Z' fill='{fill}' {s}/>"
        "</g>"
    )
    return svg(100, 100, body, paint_filter("p", chip=chip))


# --------------------------------------------------------------------------
# Evil sun glyph (red, sneering, tusked)
# --------------------------------------------------------------------------
def evil_sun():
    cx = cy = 100
    pts = []
    rays = 14
    for i in range(rays * 2):
        a = math.pi * 2 * i / (rays * 2) - math.pi / 2
        r = (96 if i % 4 == 0 else 84) if i % 2 == 0 else 56
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    star = " ".join(pts)

    # jagged teeth along the top of the grin
    teeth = []
    for i in range(9):
        x0 = 66 + i * 7.6
        x1 = x0 + 7.6
        y_top = 121 + 0.012 * (x0 + 3.8 - 100) ** 2
        teeth.append(f"{x0:.1f},{y_top:.1f} {x0 + 3.8:.1f},{y_top + 9:.1f} {x1:.1f},{y_top:.1f}")

    body = (
        "<g filter='url(#p)'>"
        f"<polygon points='{star}' fill='#d4161c' stroke='{INK}' stroke-width='5' stroke-linejoin='round'/>"
        f"<circle cx='100' cy='100' r='60' fill='#e8291f' stroke='{INK}' stroke-width='5'/>"
        # face
        f"<path d='M56 76 L98 92 L102 92 L144 76 L141 90 L104 103 L96 103 L59 90 Z' fill='{INK}'/>"
        "<path d='M66 97 L92 104 L88 113 L70 109 Z' fill='#ffd23a'/>"
        "<path d='M134 97 L108 104 L112 113 L130 109 Z' fill='#ffd23a'/>"
        f"<circle cx='84' cy='106' r='3.2' fill='{INK}'/><circle cx='116' cy='106' r='3.2' fill='{INK}'/>"
        f"<path d='M62 119 Q100 138 138 119 L133 139 Q100 165 67 139 Z' fill='{INK}'/>"
        + "".join(f"<polygon points='{t}' fill='#f3ead0'/>" for t in teeth)
        + f"<path d='M63 128 L75 133 L59 103 Z' fill='#f3ead0' stroke='{INK}' stroke-width='3' stroke-linejoin='round'/>"
        f"<path d='M137 128 L125 133 L141 103 Z' fill='#f3ead0' stroke='{INK}' stroke-width='3' stroke-linejoin='round'/>"
        "</g>"
    )
    return svg(200, 200, body, paint_filter("p", wobble=3, seed=11))


# --------------------------------------------------------------------------
# Grot peeking over an edge (bottom of the image = the edge it grips)
# --------------------------------------------------------------------------
def grot():
    skin, shade, inner = "#7aa63a", "#58802a", "#c9806e"
    s = f"stroke='{INK}' stroke-width='3.5' stroke-linejoin='round'"
    ears = (
        f"<path d='M70 74 C50 62 22 42 3 34 C16 54 40 78 72 90 Z' fill='{skin}' {s}/>"
        f"<path d='M63 77 C47 68 30 56 16 46 C30 62 45 74 66 83 Z' fill='{inner}'/>"
        f"<path d='M130 74 C150 62 178 42 197 34 C184 54 160 78 128 90 Z' fill='{skin}' {s}/>"
        f"<path d='M137 77 C153 68 170 56 184 46 C170 62 155 74 134 83 Z' fill='{inner}'/>"
    )
    head = f"<ellipse cx='100' cy='88' rx='37' ry='40' fill='{skin}' {s}/>"
    cheek = f"<path d='M70 100 C76 118 124 118 130 100 C126 124 74 124 70 100Z' fill='{shade}'/>"
    helmet = (
        "<linearGradient id='hm' x1='0' y1='0' x2='0' y2='1'>"
        "<stop offset='0' stop-color='#a4a6a8'/><stop offset='1' stop-color='#5d6064'/></linearGradient>"
    )
    helmet_body = (
        f"<path d='M61 72 C59 34 141 32 139 72 L147 77 L53 77 Z' fill='url(#hm)' {s}/>"
        f"<path d='M84 44 L92 52 L88 58' fill='none' stroke='{INK}' stroke-width='2'/>"
        f"<circle cx='74' cy='64' r='2.6' fill='{INK}'/><circle cx='100' cy='55' r='2.6' fill='{INK}'/>"
        f"<circle cx='126' cy='64' r='2.6' fill='{INK}'/>"
        "<path d='M66 58 C70 46 84 40 96 40' fill='none' stroke='#fff' stroke-opacity='.35' stroke-width='3'/>"
        # little red go-fasta stripe
        f"<path d='M108 41 C118 43 128 50 132 60 L124 62 C121 54 114 49 106 48 Z' fill='#d4161c'/>"
    )
    eyes = (
        f"<ellipse cx='85' cy='89' rx='9.5' ry='7' fill='#ffe24a' {s}/>"
        f"<ellipse cx='115' cy='89' rx='9.5' ry='7' fill='#ffe24a' {s}/>"
        f"<circle cx='89' cy='90' r='3.4' fill='#c1121f'/><circle cx='119' cy='90' r='3.4' fill='#c1121f'/>"
        f"<path d='M74 84 L97 88 M103 88 L126 84' stroke='{INK}' stroke-width='4' stroke-linecap='round'/>"
    )
    nose = f"<path d='M97 92 C99 103 104 110 113 114 C103 116 94 108 93 98 Z' fill='{shade}' {s}/>"
    mouth = (
        f"<path d='M80 110 Q98 121 120 108' fill='none' stroke='{INK}' stroke-width='3.5' stroke-linecap='round'/>"
        f"<path d='M103 114 L108 113 L106 120 Z' fill='#f3ead0' stroke='{INK}' stroke-width='1.5'/>"
    )

    def hand(x, flip=False):
        d = (
            f"M{x} 122 C{x} 111 {x + 6} 106 {x + 11} 109 C{x + 13} 104 {x + 19} 104 {x + 21} 109 "
            f"C{x + 25} 106 {x + 31} 109 {x + 30} 122 Z"
        )
        lines = f"M{x + 11} 109 V118 M{x + 21} 109 V118"
        return f"<path d='{d}' fill='{skin}' {s}/><path d='{lines}' stroke='{INK}' stroke-width='2.5'/>"

    body = (
        "<g filter='url(#p)'>"
        + ears + head + cheek + helmet_body + eyes + nose + mouth
        + hand(50) + hand(120)
        + "</g>"
    )
    return svg(200, 120, body, helmet + paint_filter("p", wobble=2, chip=False, seed=5))


# --------------------------------------------------------------------------
# Big riveted deck plating (seamless tile)
# --------------------------------------------------------------------------
def metal_tile():
    W, H = 480, 320
    rnd = random.Random(42)
    defs = (
        "<g id='r'><circle cx='1' cy='1.3' r='3.6' fill='#000' opacity='.65'/>"
        "<circle r='3.6' fill='#5f5c56'/><circle cx='-1.1' cy='-1.1' r='1.4' fill='#b0aca2'/></g>"
        "<linearGradient id='st' x1='0' y1='0' x2='0' y2='1'>"
        "<stop offset='0' stop-color='#8a3d10' stop-opacity='.85'/><stop offset='1' stop-color='#8a3d10' stop-opacity='0'/></linearGradient>"
        "<radialGradient id='dent'><stop offset='0' stop-color='#000' stop-opacity='.45'/>"
        "<stop offset='1' stop-color='#000' stop-opacity='0'/></radialGradient>"
        "<linearGradient id='sheen' x1='0' y1='0' x2='1' y2='1'>"
        "<stop offset='0' stop-color='#fff' stop-opacity='.07'/><stop offset='.5' stop-color='#fff' stop-opacity='0'/>"
        "<stop offset='1' stop-color='#000' stop-opacity='.25'/></linearGradient>"
        "<filter id='rust' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.016' numOctaves='5' seed='9' stitchTiles='stitch'/>"
        "<feColorMatrix type='matrix' values='0 0 0 0 .46  0 0 0 0 .2  0 0 0 0 .07  9 0 0 0 -5.55'/></filter>"
        "<filter id='grime' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.7' numOctaves='2' seed='4' stitchTiles='stitch'/>"
        "<feColorMatrix type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2.2 0 0 0 1.35'/></filter>"
    )
    plates = [
        (0, 0, 300, 160, "#3c3a36"),
        (300, 0, 180, 160, "#34322e"),
        (0, 160, 180, 160, "#37352f"),
        (180, 160, 300, 160, "#3e3b36"),
    ]
    out = []
    rivets = []
    for x, y, w, h, c in plates:
        out.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{c}'/>")
        out.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='url(#sheen)'/>")
        for _ in range(2):
            dx, dy = x + rnd.uniform(30, w - 30), y + rnd.uniform(30, h - 30)
            out.append(f"<ellipse cx='{dx:.0f}' cy='{dy:.0f}' rx='{rnd.uniform(14, 30):.0f}' ry='{rnd.uniform(8, 18):.0f}' fill='url(#dent)'/>")
        n = max(1, round((w - 22) / 32))
        for i in range(n + 1):
            px = x + 11 + (w - 22) * i / n
            rivets += [(px, y + 11), (px, y + h - 11)]
        m = max(1, round((h - 22) / 32))
        for i in range(1, m):
            py = y + 11 + (h - 22) * i / m
            rivets += [(x + 11, py), (x + w - 11, py)]
    # rust streaks bleeding from some rivets
    for rx, ry in rivets:
        if rnd.random() < 0.18:
            out.append(f"<rect x='{rx - 1.6:.1f}' y='{ry + 3:.1f}' width='3.2' height='{rnd.uniform(10, 38):.0f}' fill='url(#st)'/>")
    out.append("<rect width='480' height='320' filter='url(#rust)'/>")
    out.append("<rect width='480' height='320' filter='url(#grime)' opacity='.5'/>")
    # scratches
    for _ in range(46):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        a = rnd.uniform(-0.5, 0.5) + (math.pi / 2 if rnd.random() < 0.25 else 0)
        L = rnd.uniform(8, 60)
        out.append(
            f"<path d='M{x:.0f} {y:.0f} l{L * math.cos(a):.0f} {L * math.sin(a):.0f}' stroke='#d8d2c4' "
            f"stroke-opacity='{rnd.uniform(.05, .16):.2f}' stroke-width='.8'/>"
        )
    # seams: shadow + highlight
    for x, y, w, h, _ in plates:
        out.append(f"<path d='M{x + 1} {y + h - 1} V{y + 1} H{x + w - 1}' stroke='#fff' stroke-opacity='.10' stroke-width='2' fill='none'/>")
        out.append(f"<path d='M{x + 1.5} {y + h - 1.5} H{x + w - 1.5} V{y + 1.5}' stroke='#000' stroke-opacity='.7' stroke-width='3' fill='none'/>")
    for rx, ry in rivets:
        out.append(f"<use href='#r' x='{rx:.0f}' y='{ry:.0f}'/>")
    # a welded patch with a sloppy bead
    out.append("<rect x='372' y='212' width='64' height='46' fill='#46423b' stroke='#000' stroke-opacity='.6' stroke-width='2'/>")
    bead = " ".join(f"{372 + i * 4},{210 + (i % 2) * 3}" for i in range(17))
    out.append(f"<polyline points='{bead}' fill='none' stroke='#6b5a44' stroke-width='3' stroke-linejoin='round'/>")
    for px, py in [(380, 220), (428, 220), (380, 250), (428, 250)]:
        out.append(f"<use href='#r' x='{px}' y='{py}'/>")
    return svg(W, H, "".join(out), defs)


# --------------------------------------------------------------------------
# Bolted frame for border-image (slice 24)
# --------------------------------------------------------------------------
def frame():
    defs = (
        "<linearGradient id='fm' x1='0' y1='0' x2='1' y2='1'>"
        "<stop offset='0' stop-color='#6a655c'/><stop offset='.5' stop-color='#4a463f'/>"
        "<stop offset='1' stop-color='#34312c'/></linearGradient>"
        "<filter id='rust' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.05' numOctaves='4' seed='3'/>"
        "<feColorMatrix type='matrix' values='0 0 0 0 .5  0 0 0 0 .22  0 0 0 0 .08  8 0 0 0 -4.6'/></filter>"
        "<clipPath id='fc'><path d='M0 0H96V96H0Z M24 24V72H72V24Z' clip-rule='evenodd'/></clipPath>"
        "<g id='b'><circle cx='1' cy='1.5' r='8' fill='#000' opacity='.6'/>"
        "<polygon points='7.5,0 3.75,6.5 -3.75,6.5 -7.5,0 -3.75,-6.5 3.75,-6.5' fill='#827d73' stroke='#16130e' stroke-width='1.6'/>"
        "<circle r='3.2' fill='#4f4b44'/><path d='M-2.4 -2.4 L2.4 2.4' stroke='#16130e' stroke-width='1.4'/>"
        "<circle cx='-2.8' cy='-3.4' r='1.2' fill='#cfc9bd'/></g>"
        "<g id='r'><circle cx='.8' cy='1' r='3.4' fill='#000' opacity='.6'/><circle r='3.4' fill='#6c675e'/>"
        "<circle cx='-1' cy='-1' r='1.2' fill='#bdb7aa'/></g>"
    )
    body = (
        "<g clip-path='url(#fc)'>"
        "<rect width='96' height='96' fill='url(#fm)'/>"
        "<rect width='96' height='96' filter='url(#rust)'/>"
        "<path d='M3 93 V3 H93' stroke='#fff' stroke-opacity='.18' stroke-width='2' fill='none'/>"
        "<path d='M25 71 V25 H71' stroke='#000' stroke-opacity='.75' stroke-width='3' fill='none'/>"
        "<path d='M71 25 V71 H25' stroke='#fff' stroke-opacity='.12' stroke-width='2' fill='none'/>"
        "</g>"
        f"<rect x='1.5' y='1.5' width='93' height='93' fill='none' stroke='{INK}' stroke-width='3'/>"
        f"<rect x='24' y='24' width='48' height='48' fill='none' stroke='{INK}' stroke-width='2'/>"
        "<use href='#b' x='12' y='12'/><use href='#b' x='84' y='12'/>"
        "<use href='#b' x='12' y='84'/><use href='#b' x='84' y='84'/>"
        "<use href='#r' x='48' y='12'/><use href='#r' x='12' y='48'/>"
        "<use href='#r' x='84' y='48'/><use href='#r' x='48' y='84'/>"
    )
    return svg(96, 96, body, defs)


# --------------------------------------------------------------------------
# Hazard girder strip (seamless horizontally)
# --------------------------------------------------------------------------
def hazard():
    stripes = "".join(
        f"<polygon points='{i * 32},17 {i * 32 + 16},17 {i * 32 + 30},3 {i * 32 + 14},3' fill='{INK}'/>"
        for i in range(-1, 3)
    )
    defs = (
        "<filter id='chip' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.18' numOctaves='3' seed='2' stitchTiles='stitch' result='c'/>"
        "<feColorMatrix in='c' type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  12 0 0 0 -7.6' result='m'/>"
        "<feComposite in='SourceGraphic' in2='m' operator='out'/></filter>"
    )
    body = (
        "<rect width='64' height='20' fill='#2b2824'/>"
        f"<g filter='url(#chip)'><rect y='3' width='64' height='14' fill='#e8b800'/>{stripes}</g>"
        "<rect width='64' height='3' fill='#57524a'/><rect y='0' width='64' height='1' fill='#8a847a'/>"
        f"<rect y='17' width='64' height='3' fill='#24211d'/><rect y='19' width='64' height='1' fill='{INK}'/>"
    )
    return svg(64, 20, body, defs)


# --------------------------------------------------------------------------
# Go-fasta flame decal (seamless horizontally)
# --------------------------------------------------------------------------
def flames():
    rnd = random.Random(3)
    W, H, n = 160, 48, 8
    w = W / n

    def layer(min_tip, max_tip, valley):
        d = f"M0 {H} L0 {valley}"
        for i in range(n):
            x0 = i * w
            xt = x0 + w * 0.55 + rnd.uniform(-2, 2)
            ty = rnd.uniform(min_tip, max_tip)
            d += (
                f" C{x0 + 4:.1f} {valley - 6} {xt - 3:.1f} {ty + 10:.1f} {xt + 7:.1f} {ty:.1f}"
                f" C{xt + 2:.1f} {ty + 12:.1f} {x0 + w - 2:.1f} {valley - 6} {x0 + w:.1f} {valley}"
            )
        return d + f" L{W} {H} Z"

    defs = (
        "<linearGradient id='fl' x1='0' y1='0' x2='0' y2='1'>"
        "<stop offset='0' stop-color='#ff5a00'/><stop offset='.6' stop-color='#ffb300'/>"
        "<stop offset='1' stop-color='#ffe066'/></linearGradient>"
    )
    body = (
        f"<path d='{layer(2, 14, 34)}' fill='url(#fl)' stroke='{INK}' stroke-width='2.5' stroke-linejoin='round'/>"
        f"<path d='{layer(20, 28, 40)}' fill='#fff1a6'/>"
    )
    return svg(W, H, body, defs)


# --------------------------------------------------------------------------
# Choppa cursor (32x32)
# --------------------------------------------------------------------------
def choppa(paint="#c9c7c0"):
    body = (
        f"<path d='M15 16 L28 29' stroke='{INK}' stroke-width='6.5' stroke-linecap='round'/>"
        "<path d='M15 16 L28 29' stroke='#7a4a22' stroke-width='3.6' stroke-linecap='round'/>"
        f"<path d='M19 20 L21 18 M22.5 23.5 L24.5 21.5' stroke='{INK}' stroke-width='1.3'/>"
        f"<path d='M1.5 9 L4.5 6 L6 7.6 L8 4 L9.6 5.2 L11.5 1.5 L22.5 9.5 L17 20.5 Z' fill='{paint}' "
        f"stroke='{INK}' stroke-width='1.6' stroke-linejoin='round'/>"
        "<path d='M14.5 6.5 L22.5 9.5 L20.2 14.2 L12 10.6 Z' fill='#d4161c'/>"
        f"<circle cx='16.5' cy='14.5' r='1.3' fill='{INK}'/>"
        "<path d='M3.5 8.6 L10.8 3.4' stroke='#fff' stroke-opacity='.6' stroke-width='1'/>"
    )
    return svg(32, 32, body)


def rust_tile():
    """Small seamless rusty-steel noise tile; plate seams + rivets are CSS."""
    defs = (
        "<filter id='r' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.018' numOctaves='4' seed='9' stitchTiles='stitch'/>"
        "<feColorMatrix values='0 0 0 0 .44  0 0 0 0 .19  0 0 0 0 .07  9 0 0 0 -5.5'/></filter>"
        "<filter id='g' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' seed='4' stitchTiles='stitch'/>"
        "<feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2.2 0 0 0 1.3'/></filter>"
    )
    body = (
        "<rect width='256' height='256' fill='#2d2a26'/>"
        "<rect width='256' height='256' filter='url(#r)'/>"
        "<rect width='256' height='256' filter='url(#g)' opacity='.45'/>"
    )
    return svg(256, 256, body, defs)


def _bolts(r, n, size=4.2, cx=64, cy=64):
    out = ""
    for i in range(n):
        ang = math.pi * 2 * i / n + math.pi / n
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        out += (f"<circle cx='{x + 1:.1f}' cy='{y + 1.4:.1f}' r='{size}' fill='#000' opacity='.6'/>"
                f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{size}' fill='#8a847a' stroke='{INK}' stroke-width='1.2'/>"
                f"<circle cx='{x - 1.2:.1f}' cy='{y - 1.2:.1f}' r='{size * .35:.1f}' fill='#d8d2c4'/>")
    return out


RUST = (
    "<filter id='rs' x='0' y='0' width='100%' height='100%'>"
    "<feTurbulence type='fractalNoise' baseFrequency='.06' numOctaves='4' seed='3'/>"
    "<feColorMatrix values='0 0 0 0 .5  0 0 0 0 .22  0 0 0 0 .08  8 0 0 0 -4.7'/></filter>"
)


def hatch_ring():
    """Porthole frame welded to the wall; the middle is left transparent."""
    defs = ("<linearGradient id='m' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#7a756b'/>"
            "<stop offset='.55' stop-color='#4a463f'/><stop offset='1' stop-color='#2e2b27'/></linearGradient>"
            "<mask id='k'><rect width='128' height='128' fill='#fff'/><circle cx='64' cy='64' r='44' fill='#000'/></mask>"
            "<clipPath id='c'><circle cx='64' cy='64' r='62'/></clipPath>" + RUST)
    body = (
        "<g mask='url(#k)'>"
        f"<circle cx='64' cy='64' r='62' fill='url(#m)' stroke='{INK}' stroke-width='3'/>"
        "<g clip-path='url(#c)'><rect width='128' height='128' filter='url(#rs)'/></g>"
        "<circle cx='64' cy='64' r='59' fill='none' stroke='#fff' stroke-opacity='.15' stroke-width='2'/>"
        "</g>"
        f"<circle cx='64' cy='64' r='44' fill='none' stroke='{INK}' stroke-width='4'/>"
        "<circle cx='64' cy='64' r='47' fill='none' stroke='#000' stroke-opacity='.5' stroke-width='3'/>"
        # hazard paint on the lower rim
        "<path d='M22 86 A48 48 0 0 0 106 86' fill='none' stroke='#e8b800' stroke-width='7' stroke-dasharray='7 7'/>"
        + _bolts(53, 10)
    )
    return svg(128, 128, body, defs)


def hatch_door():
    """Round hatch cover with a hinge on the left; swings open in CSS."""
    defs = ("<radialGradient id='d' cx='.35' cy='.3' r='.8'><stop offset='0' stop-color='#6d6a62'/>"
            "<stop offset='1' stop-color='#2c2925'/></radialGradient>"
            "<clipPath id='c'><circle cx='64' cy='64' r='45'/></clipPath>" + RUST)
    spokes = "".join(
        f"<path d='M64 64 L{64 + 13 * math.cos(a):.1f} {64 + 13 * math.sin(a):.1f}' stroke='{INK}' stroke-width='3'/>"
        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2))
    body = (
        f"<rect x='14' y='54' width='12' height='20' rx='2' fill='#5a554c' stroke='{INK}' stroke-width='2'/>"
        f"<circle cx='64' cy='64' r='45' fill='url(#d)' stroke='{INK}' stroke-width='3'/>"
        "<g clip-path='url(#c)' opacity='.8'><rect width='128' height='128' filter='url(#rs)'/></g>"
        "<path d='M64 22 V106 M22 64 H106' stroke='#000' stroke-opacity='.45' stroke-width='9'/>"
        "<path d='M64 22 V106 M22 64 H106' stroke='#7c776d' stroke-width='6'/>"
        # Evil Sunz red paint job wiv dags
        "<path d='M64 19 A45 45 0 0 1 109 64 L96 60 L100 50 L88 50 L90 38 L78 40 L76 28 L66 32 Z' fill='#c1121f' opacity='.9'/>"
        f"<circle cx='64' cy='64' r='15' fill='none' stroke='{INK}' stroke-width='6'/>"
        "<circle cx='64' cy='64' r='15' fill='none' stroke='#b8b2a5' stroke-width='3'/>"
        + spokes +
        f"<circle cx='64' cy='64' r='4' fill='#d8d2c4' stroke='{INK}' stroke-width='1.5'/>"
        + _bolts(38, 8, size=3)
    )
    return svg(128, 128, body, defs)


def _cable(d, color, width, stripe=None):
    out = (f"<path d='{d}' fill='none' stroke='{INK}' stroke-width='{width + 3}' stroke-linecap='round'/>"
           f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{width}' stroke-linecap='round'/>")
    if stripe:
        out += f"<path d='{d}' fill='none' stroke='{stripe}' stroke-width='{width}' stroke-dasharray='6 6'/>"
    return out + f"<path d='{d}' fill='none' stroke='#fff' stroke-opacity='.22' stroke-width='{max(1, width / 4)}' transform='translate(-1 -1.5)'/>"


def _clamp(x, y, w=30):
    return (f"<rect x='{x - w / 2 + 1}' y='{y - 6 + 2}' width='{w}' height='13' fill='#000' opacity='.5'/>"
            f"<rect x='{x - w / 2}' y='{y - 6}' width='{w}' height='13' rx='2' fill='#6d685f' stroke='{INK}' stroke-width='2'/>"
            f"<circle cx='{x - w / 2 + 5}' cy='{y}' r='2.5' fill='#bdb7aa' stroke='{INK}'/>"
            f"<circle cx='{x + w / 2 - 5}' cy='{y}' r='2.5' fill='#bdb7aa' stroke='{INK}'/>")


def cables_a():
    """Cable bundle running down between two panels, clamped at both ends."""
    body = (
        _cable("M14 6 C14 40 70 30 104 58", "#1d1b18", 7)
        + _cable("M22 6 C26 48 76 40 110 58", "#b3141c", 5)
        + _cable("M8 6 C2 36 60 22 98 58", "#e8b800", 4, stripe="#16130e")
        + "<rect x='52' y='27' width='9' height='16' rx='2' fill='#2a2724' stroke='#16130e' stroke-width='2' transform='rotate(-30 56 35)'/>"
        + _clamp(16, 6) + _clamp(104, 58)
    )
    return svg(124, 66, body)


def cables_b():
    """Mirror-ish bundle with a sagging loop."""
    body = (
        _cable("M110 6 C120 60 40 54 18 58", "#1d1b18", 8)
        + _cable("M102 6 C104 44 50 36 26 58", "#3b5a14", 5)
        + _cable("M116 6 C128 30 70 70 12 58", "#b3141c", 4)
        + _clamp(108, 6) + _clamp(18, 58)
    )
    return svg(130, 66, body)


def cable_plug():
    """A loose cable dangling from a clamp, ending in a sparking plug."""
    sparks = "".join(
        f"<path d='M{38 + dx} {112 + dy} l{ex} {ey}' stroke='#ffe066' stroke-width='2' stroke-linecap='round'/>"
        for dx, dy, ex, ey in [(0, 0, -8, 6), (4, 2, 2, 10), (8, 0, 9, 5), (-3, -3, -9, -2), (10, -3, 9, -4)])
    body = (
        _cable("M20 8 C14 50 52 60 40 96", "#1d1b18", 6)
        + _cable("M28 8 C30 40 60 44 58 70", "#e8b800", 4, stripe="#16130e")
        + f"<rect x='33' y='92' width='14' height='18' rx='2' fill='#8a847a' stroke='{INK}' stroke-width='2'/>"
        + f"<path d='M36 110 v6 M44 110 v6' stroke='#d8d2c4' stroke-width='2.5'/>"
        + f"<rect x='53' y='66' width='10' height='12' rx='2' fill='#b3141c' stroke='{INK}' stroke-width='2'/>"
        + sparks + _clamp(24, 8, 34)
    )
    return svg(80, 124, body)


def tread():
    """Diamond tread plate tile."""
    diamond = ("<g transform='translate({x} {y}) rotate({r})'><rect x='-7' y='-2.2' width='14' height='4.4' rx='2.2' fill='#000' opacity='.55' transform='translate(1 1.4)'/>"
               "<rect x='-7' y='-2.2' width='14' height='4.4' rx='2.2' fill='#6a665e'/>"
               "<rect x='-6' y='-2' width='12' height='1.6' rx='.8' fill='#a7a197' opacity='.7'/></g>")
    body = "<rect width='32' height='32' fill='#3a3732'/>" + "".join(
        diamond.format(x=x, y=y, r=r) for x, y, r in [(8, 8, 45), (24, 24, 45), (24, 8, -45), (8, 24, -45)])
    return svg(32, 32, body)


def frame_hazard():
    """Border-image frame (slice 24) wiv hazard stripes and corner bolts."""
    body = (
        "<defs><clipPath id='f'><path d='M0 0H96V96H0Z M24 24V72H72V24Z' clip-rule='evenodd'/></clipPath>"
        "<pattern id='h' width='16' height='16' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'>"
        f"<rect width='16' height='16' fill='#e8b800'/><rect width='8' height='16' fill='{INK}'/></pattern></defs>"
        "<g clip-path='url(#f)'><rect width='96' height='96' fill='url(#h)'/>"
        "<rect width='96' height='96' fill='#000' opacity='.12'/></g>"
        f"<rect x='1.5' y='1.5' width='93' height='93' fill='none' stroke='{INK}' stroke-width='3'/>"
        f"<rect x='24' y='24' width='48' height='48' fill='none' stroke='{INK}' stroke-width='3'/>"
        + "".join(f"<circle cx='{x}' cy='{y}' r='6' fill='#8a847a' stroke='{INK}' stroke-width='2'/><circle cx='{x - 1.5}' cy='{y - 1.5}' r='2' fill='#ddd'/>"
                  for x, y in [(12, 12), (84, 12), (12, 84), (84, 84)])
    )
    return svg(96, 96, body)


def frame_weld():
    """Border-image frame (slice 24): plain plate edge wiv a sloppy orange weld bead."""
    bead = lambda pts: f"<polyline points='{pts}' fill='none' stroke='#8a5a2c' stroke-width='5' stroke-linejoin='round'/><polyline points='{pts}' fill='none' stroke='#d79a4e' stroke-width='2' stroke-dasharray='2 3'/>"
    zig = lambda horiz, c: " ".join((f"{i * 6},{c + (i % 2) * 2}" if horiz else f"{c + (i % 2) * 2},{i * 6}") for i in range(17))
    body = (
        "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#5d5850'/>"
        "<stop offset='1' stop-color='#2f2c28'/></linearGradient>"
        "<clipPath id='f'><path d='M0 0H96V96H0Z M24 24V72H72V24Z' clip-rule='evenodd'/></clipPath></defs>"
        "<g clip-path='url(#f)'><rect width='96' height='96' fill='url(#g)'/>"
        + bead(zig(True, 21)) + bead(zig(True, 73)) + bead(zig(False, 21)) + bead(zig(False, 73)) + "</g>"
        f"<rect x='1.5' y='1.5' width='93' height='93' fill='none' stroke='{INK}' stroke-width='3'/>"
        + "".join(f"<circle cx='{x}' cy='{y}' r='3.4' fill='#7a756b' stroke='{INK}' stroke-width='1.2'/>" for x, y in [(10, 10), (86, 10), (10, 86), (86, 86), (48, 10), (48, 86), (10, 48), (86, 48)])
    )
    return svg(96, 96, body)


def dags():
    """Evil Sunz red dag teeth strip (tiles horizontally)."""
    teeth = "".join(f"<polygon points='{i * 16},0 {i * 16 + 16},0 {i * 16 + 9},16' fill='#d4161c' stroke='{INK}' stroke-width='2' stroke-linejoin='round'/>" for i in range(4))
    return svg(64, 18, f"<rect width='64' height='3' fill='{INK}'/>{teeth}")


def _ridge(width, base, points, rnd):
    """Polyline path across the full width that starts and ends at the same height (tiles seamlessly)."""
    d = f"M0 {base} L0 {points[0][1]}"
    for x, y in points:
        d += f" L{x} {y}"
    return d + f" L{width} {points[0][1]} L{width} {base} Z"


def desert_far():
    """Far mesas and buttes, hazy purple-brown. Tiles horizontally (800 wide)."""
    mesas = [(0, 96), (60, 96), (78, 52), (150, 50), (166, 96), (240, 98), (262, 70), (300, 68), (318, 96),
             (420, 92), (436, 36), (470, 30), (520, 34), (540, 92), (640, 96), (668, 62), (700, 60), (712, 96), (800, 96)]
    d = f"M0 140 " + " ".join(f"L{x} {y}" for x, y in mesas) + " L800 140 Z"
    body = (
        f"<path d='{d}' fill='#7a4a3a'/>"
        "<path d='M78 52 L150 50 L152 58 L80 60Z M436 36 L520 34 L522 44 L438 46Z M262 70 L300 68 L302 75 L264 76Z' fill='#9a6450'/>"
        "<rect y='96' width='800' height='44' fill='#8a5640'/>"
        "<rect width='800' height='140' fill='#f0b070' opacity='.22'/>"
    )
    return svg(800, 140, body)


def desert_mid():
    """Dunes with ork scrap towers and glyph banners in silhouette. Tiles horizontally (600 wide)."""
    sil = "#3b2314"
    dunes = "M0 70 C60 50 120 52 180 66 S300 82 360 62 S480 46 540 60 S590 72 600 70 L600 110 L0 110 Z"
    tower = (f"<path d='M70 66 L76 14 L82 14 L80 4 L96 6 L92 16 L98 16 L104 66 Z' fill='{sil}'/>"
             f"<path d='M78 30 L100 28 M77 44 L102 42' stroke='#5a3622' stroke-width='3'/>"
             f"<path d='M96 6 L120 10 L116 22 L96 20 Z' fill='#b3141c'/>")
    wreck = (f"<path d='M300 74 L316 58 L352 56 L362 48 L380 50 L376 60 L396 62 L404 76 Z' fill='{sil}'/>"
             f"<circle cx='322' cy='76' r='8' fill='{sil}'/><circle cx='384' cy='77' r='8' fill='{sil}'/>"
             f"<path d='M362 48 L392 30' stroke='{sil}' stroke-width='5'/>")
    poles = "".join(
        f"<path d='M{x} 70 L{x + 2} {top}' stroke='{sil}' stroke-width='3'/><path d='M{x + 2} {top} l16 3 l-3 9 l-13 -2 Z' fill='{c}'/>"
        for x, top, c in [(200, 30, "#b3141c"), (470, 36, "#e8b800"), (520, 26, "#b3141c")])
    body = (
        f"<path d='{dunes}' fill='#b8763d'/>"
        "<path d='M0 84 C80 76 160 80 240 90 S420 96 600 84 L600 110 L0 110 Z' fill='#a5662f'/>"
        + tower + wreck + poles
    )
    return svg(600, 110, body)


def desert_road():
    """Dirt road wiv tyre tracks and stones. Tiles horizontally (300 wide)."""
    stones = "".join(f"<ellipse cx='{x}' cy='{y}' rx='{r}' ry='{r * .6:.1f}' fill='#7a4c26'/>"
                     for x, y, r in [(20, 40, 3), (64, 48, 2), (118, 36, 2.5), (160, 50, 3.5), (214, 42, 2), (266, 52, 3)])
    body = (
        "<rect width='300' height='56' fill='#c88a4a'/>"
        "<rect width='300' height='5' fill='#a5662f'/>"
        "<path d='M0 22 H300 M0 27 H300' stroke='#9a5f2c' stroke-width='3' stroke-dasharray='9 5'/>"
        "<path d='M0 38 H300 M0 43 H300' stroke='#9a5f2c' stroke-width='3' stroke-dasharray='9 5' stroke-dashoffset='6'/>"
        + stones
    )
    return svg(300, 56, body)


def glass_glare():
    """Diagonal glare streaks and grime for the viewport glass."""
    body = (
        "<path d='M60 0 L140 0 L40 200 L-40 200 Z' fill='#fff' opacity='.07'/>"
        "<path d='M170 0 L190 0 L90 200 L70 200 Z' fill='#fff' opacity='.06'/>"
        "<path d='M0 0 L400 0 L400 200 L0 200 Z' fill='none' stroke='#000' stroke-width='40' opacity='.25'/>"
    )
    return svg(400, 200, body)


ART = {
    "desert_far": desert_far,
    "desert_mid": desert_mid,
    "desert_road": desert_road,
    "glass_glare": glass_glare,
    "cables_a": cables_a,
    "cables_b": cables_b,
    "cable_plug": cable_plug,
    "tread": tread,
    "frame_hazard": frame_hazard,
    "frame_weld": frame_weld,
    "dags": dags,
    "hatch_ring": hatch_ring,
    "hatch_door": hatch_door,
    "rust": rust_tile,
    "skull_yellow": lambda: skull("#f2c200"),
    "skull_bone": lambda: skull("#e9e2cf"),
    "skull_green": lambda: skull("#8fcf2e"),
    "skull_dark": lambda: skull("#26380f", ink="#1a2709", chip=False),
    "evil_sun": evil_sun,
    "grot": grot,
    "metal": metal_tile,
    "frame": frame,
    "hazard": hazard,
    "flames": flames,
    "choppa": choppa,
    "choppa_red": lambda: choppa("#e8291f"),
}
