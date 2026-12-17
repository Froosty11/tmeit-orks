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
    "Gretchin2.jpg": "9/90/Gretchin2.jpg",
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
    cursor(glyph, (242, 194, 0), "cursor")
    cursor(glyph, (230, 30, 30), "cursor_hot")

    save(fit(trim(cut_white(load("Kult_of_Speed_Symbol.jpg"))), 360), "kult_speed")
    sf = cut_white(load("Speed_Freeks_Icons.png"))
    third = sf.width // 3
    for i in range(3):
        save(fit(trim(sf.crop((i * third, 0, (i + 1) * third, sf.height))), 96), f"decal_{i + 1}")
    save(fit(load("Grot_battle.png").convert("RGB"), 300), "grot_painting")
    bikes = trim(cut_white(load("Evil_Sunz_Warbikes.png")))
    save(fit(trim(bikes.crop((0, 0, bikes.width // 2, bikes.height // 2))), 360), "bike")

    # Grot for the hatches: head and shoulders, cut out
    grot = trim(cut_white(load("Gretchin2.jpg"), thresh=40))
    save(fit(grot, 320), "grot_full")
    head = grot.crop((0, 0, grot.width, int(grot.height * 0.55)))
    save(fit(trim(head), 240), "grot_head")
    # square crop centred on his ugly mug, for peeking out of hatches
    w, h = grot.size
    save(fit(grot.crop((int(w * .38), 0, int(w * .98), int(w * .60))), 200), "grot_peek")


if __name__ == "__main__":
    main()
