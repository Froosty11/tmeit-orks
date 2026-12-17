#!/usr/bin/env python3
"""Download the ork art, cut out backgrounds, and write web-ready images to img/.

usage: python process_images.py [download-dir]
Needs Pillow. The images are served from GitHub Pages and linked from the CSS.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".downloads"
OUT = ROOT / "img"
SRC.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)
KEY = (255, 0, 255)
WIKI = "https://static.wikia.nocookie.net/warhammer40k/images/"

# source file -> path on the Warhammer 40k Fandom wiki image host
SOURCES = {
    "Evil_Sunz_Icon_updated.png": "e/ee/Evil_Sunz_Icon_updated.png",
    "ES_Banner.jpg": "d/dc/ES_Banner.jpg",
    "Evil_Sunz_Banner.jpg": "4/49/Evil_Sunz_Banner.jpg",
    "Waagh_Banner_Speed_Freaks.png": "2/26/Waagh_Banner_Speed_Freaks.png",
    "Evil_Sunz_Boy.png": "7/7c/Evil_Sunz_Boy.png",
    "OrksIcon.jpg": "d/db/OrksIcon.jpg",
    "Kult_of_Speed_Symbol.jpg": "f/fa/Kult_of_Speed_Symbol.jpg",
    "Speed_Freeks_Icons.png": "4/41/Speed_Freeks_Icons.png",
    "Grot_battle.png": "a/af/Grot_battle.png",
    "Evil_Sunz_Warbikes.png": "4/4e/Evil_Sunz_Warbikes.png",
    "Gretchin_-_Grot_Tekkies.jpg": "8/80/Gretchin_-_Grot_Tekkies.jpg",
    "Gretchin_-_Gun_Crew.jpg": "4/48/Gretchin_-_Gun_Crew.jpg",
    "Gretchin_-_Ammo_Runt_3.jpg": "9/97/Gretchin_-_Ammo_Runt_3.jpg",
}


def download():
    for name, path in SOURCES.items():
        if not (SRC / name).exists():
            # the image host rejects requests without a browser-like referer
            subprocess.run(["curl", "-sf", "-o", str(SRC / name), "-A", "Mozilla/5.0 (Macintosh) Chrome/131",
                            "-e", "https://tmeit.se/", f"{WIKI}{path}/revision/latest"], check=True)


def cut_white(im, thresh=48):
    """Flood-fill the white background from the edges and make it transparent."""
    im = im.convert("RGBA")
    flat = Image.new("RGB", im.size, (255, 255, 255))
    flat.paste(im, mask=im.getchannel("A"))
    w, h = flat.size
    seeds = [(x, y) for x in range(0, w, max(1, w // 24)) for y in (0, h - 1)]
    seeds += [(x, y) for y in range(0, h, max(1, h // 24)) for x in (0, w - 1)]
    for s in seeds:
        if min(flat.getpixel(s)) > 200:
            ImageDraw.floodfill(flat, s, KEY, thresh=thresh)
    mask = Image.new("L", im.size, 255)
    px, mp = flat.load(), mask.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == KEY:
                mp[x, y] = 0
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    im.putalpha(Image.composite(mask, Image.new("L", im.size, 0), im.getchannel("A")))
    return im


def trim(im, pad=2):
    box = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
    if box:
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    return im


def fit(im, w=None, h=None):
    if w and im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if h and im.height > h:
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    return im


def recolor(im, rgb):
    solid = Image.new("RGBA", im.size, rgb + (255,))
    solid.putalpha(im.getchannel("A"))
    return solid


def save(im, name, q=84):
    path = OUT / f"{name}.webp"
    im.save(path, "WEBP", quality=q, method=6)
    print(f"{name:14} {im.width}x{im.height} {path.stat().st_size / 1024:.1f} KB")


def cursor(glyph, rgb, name):
    """32x32 PNG cursor: coloured glyph with a thick dark outline."""
    g = recolor(glyph, rgb)
    g.thumbnail((26, 26), Image.LANCZOS)
    canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    canvas.paste(g, (3, 3), g)
    out = Image.new("RGBA", (32, 32), (14, 12, 10, 0))
    out.putalpha(canvas.getchannel("A").filter(ImageFilter.MaxFilter(5)))
    out.alpha_composite(canvas)
    out.save(OUT / f"{name}.png", optimize=True)
    print(f"{name:14} 32x32 png")


# "Gog" glyph hands, redrawn on a 32-unit grid (rects/polygons in grid units)
GOG_POINT = [  # index finger pointing up, other fingers curled
    ("rect", (13, 4, 17, 17)),                       # pointing finger
    ("rect", (17.8, 11, 20.4, 17)), ("rect", (21.2, 12, 23.8, 17)), ("rect", (24.6, 13.5, 26.6, 17)),  # knuckles
    ("poly", [(8, 13), (12, 15), (12.6, 19), (8.5, 17)]),  # thumb
    ("poly", [(11, 17.8), (26.6, 17.8), (26.6, 23), (23.5, 27), (14, 27), (11, 23.5)]),  # palm
]
GOG_POINT_LINES = []
GOG_GRAB = [  # fist with finger up and thumb jutting out (the second Gog tile)
    ("rect", (8, 4, 12, 13)),                        # finger up
    ("rect", (8, 13.8, 21, 17)), ("rect", (8, 17.8, 21, 21)), ("rect", (8, 21.8, 21, 25)),  # curled fingers
    ("poly", [(8, 25), (21, 25), (19, 28), (10, 28)]),
    ("poly", [(21, 14), (27, 15), (27, 19), (21, 19)]),  # thumb
]
GOG_GRAB_LINES = []


def gog_cursor(shapes, lines, name, tile, hand, rim):
    """Render a Gog glyph tile at 8x and downscale to a crisp 32x32 cursor."""
    s = 8
    im = Image.new("RGBA", (32 * s, 32 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # chipped glyph tile with a painted rim
    chip = [(1, 2), (4, 1), (30, 1), (31, 4), (31, 29), (29, 31), (3, 31), (1, 28)]
    d.polygon([(x * s, y * s) for x, y in chip], fill=rim)
    inner = [(3, 4), (5, 3), (28, 3), (29, 5), (29, 27), (27, 29), (5, 29), (3, 26)]
    d.polygon([(x * s, y * s) for x, y in inner], fill=tile)
    for kind, geo in shapes:
        if kind == "rect":
            d.rectangle([v * s for v in geo], fill=hand)
        else:
            d.polygon([(x * s, y * s) for x, y in geo], fill=hand)
    for a, b in lines:
        d.line([(a[0] * s, a[1] * s), (b[0] * s, b[1] * s)], fill=tile, width=int(1.2 * s))
    im.resize((32, 32), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
    print(f"{name:14} 32x32 png")


def load(name):
    return Image.open(SRC / name)


def main():
    download()
    # sizes are ~2x the displayed size so they stay sharp on high-DPI screens
    save(fit(trim(cut_white(load("Evil_Sunz_Icon_updated.png"))), 520), "evil_sun")
    save(fit(trim(cut_white(load("ES_Banner.jpg"))), 300), "es_glyph")
    save(fit(trim(cut_white(load("Evil_Sunz_Banner.jpg"))), h=640), "banner_es")
    save(fit(trim(cut_white(load("Waagh_Banner_Speed_Freaks.png"))), h=640), "banner_waagh")
    save(fit(trim(cut_white(load("Evil_Sunz_Boy.png"), thresh=36)), h=600), "boy")

    glyph = trim(cut_white(load("OrksIcon.jpg")))
    save(fit(recolor(glyph, (242, 194, 0)), 240), "glyph_yellow")
    save(fit(recolor(glyph, (212, 22, 28)), 240), "glyph_red")
    # cursors: the "Gog" hand glyphs, redrawn
    ink, yellow = (14, 12, 10, 255), (242, 194, 0, 255)
    gog_cursor(GOG_POINT, GOG_POINT_LINES, "cursor", tile=ink, hand=yellow, rim=yellow)
    gog_cursor(GOG_GRAB, GOG_GRAB_LINES, "cursor_hot", tile=yellow, hand=ink, rim=ink)

    save(fit(trim(cut_white(load("Kult_of_Speed_Symbol.jpg"))), 360), "kult_speed")
    sf = cut_white(load("Speed_Freeks_Icons.png"))
    third = sf.width // 3
    for i in range(3):
        save(fit(trim(sf.crop((i * third, 0, (i + 1) * third, sf.height))), 96), f"decal_{i + 1}")
    save(fit(load("Grot_battle.png").convert("RGB"), 300), "grot_painting")
    bikes = trim(cut_white(load("Evil_Sunz_Warbikes.png")))
    save(fit(trim(bikes.crop((0, 0, bikes.width // 2, bikes.height // 2))), 360), "bike")

    # Grots for the hatches: head-and-shoulders crops of five different miniatures
    grots = [
        ("Gretchin_-_Grot_Tekkies.jpg", (555, 190, 775, 410)),  # big-eared tekkie
        ("Gretchin_-_Grot_Tekkies.jpg", (190, 262, 400, 472)),  # tongue-out tekkie
        ("Gretchin_-_Ammo_Runt_3.jpg", (160, 488, 390, 718)),   # pirate captain
        ("Gretchin_-_Ammo_Runt_3.jpg", (525, 495, 745, 715)),   # sheriff
        ("Gretchin_-_Gun_Crew.jpg", (465, 35, 665, 235)),       # yelling gun-crew grot
    ]
    cut = {}
    for n, (src, box) in enumerate(grots, 1):
        if src not in cut:
            cut[src] = cut_white(load(src), thresh=40)
        save(fit(cut[src].crop(box), 200), f"grot_{n}")

if __name__ == "__main__":
    main()
