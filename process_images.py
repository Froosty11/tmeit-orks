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
    "Wazdakka_Gutsmek.jpg": "a/a5/Wazdakka_Gutsmek.jpg",
    "Speed_Freak_Warbike.jpg": "5/54/Speed_Freak_Warbike.jpg",
    "Evil_Sunz_Trukk.png": "2/28/Evil_Sunz_Trukk.png",
    "Evil_Sunz_Gun_Wagon.png": "2/2a/Evil_Sunz_Gun_Wagon.png",
    "Deffkopta00.jpg": "9/93/Deffkopta00.jpg",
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


SKIN, SHADE, CREASE, INK_RGB = (122, 166, 58), (84, 122, 36), (52, 80, 22), (14, 12, 10)


def ork_hand_cursor(name, pose, cuff, sparks=False):
    """32x32 cursor: green ork hand drawn at 8x, black outline, downscaled for crisp edges."""
    s = 8
    R = lambda x0, y0, x1, y1: [x0 * s, y0 * s, x1 * s, y1 * s]
    P = lambda pts: [(x * s, y * s) for x, y in pts]
    shape = Image.new("L", (32 * s, 32 * s), 0)   # silhouette, for the outline
    color = Image.new("RGBA", (32 * s, 32 * s), (0, 0, 0, 0))
    ds, dc = ImageDraw.Draw(shape), ImageDraw.Draw(color)

    def blob(kind, geo, fill, r=1.6):
        for d, f in ((ds, 255), (dc, fill)):
            if kind == "rect":
                d.rounded_rectangle(R(*geo), radius=r * s, fill=f)
            else:
                d.polygon(P(geo), fill=f)

    if pose == "point":
        blob("rect", (10.5, 1.5, 15.5, 16), SKIN, 2.4)                                   # pointing finger
        for x0, y0, x1 in ((15.2, 9.5, 19.4), (19, 10.5, 23.2), (22.8, 12, 26.6)):       # curled fingers
            blob("rect", (x0, y0, x1, 17), SKIN, 1.8)
        blob("poly", [(4.5, 13), (10.8, 15), (11, 20.5), (6, 18.5)], SKIN)               # thumb
        blob("poly", [(8.5, 16), (26.6, 16), (26.6, 22), (23, 26.5), (13, 26.5), (9, 22.5)], SKIN)  # back of hand
        dc.polygon(P([(18, 21), (26.6, 19), (26.6, 22), (23, 26.5), (16, 26.5)]), fill=SHADE)
        for x in (15.2, 19, 22.8):
            dc.line(P([(x, 12.5), (x, 17)]), fill=CREASE, width=int(1.1 * s))
        dc.line(P([(11.5, 13.5), (14, 13.5)]), fill=CREASE, width=int(0.9 * s))          # knuckle crease
        dc.line(P([(10.6, 4.5), (10.6, 11)]), fill=(170, 210, 100), width=int(0.9 * s))  # highlight
        cuff_box = (12, 25.6, 24.5, 30.5)
    else:  # fist
        for x0 in (7.5, 11.6, 15.7, 19.8):
            blob("rect", (x0, 7.5, x0 + 4.6, 15), SKIN, 2)
        blob("rect", (7, 11, 25, 25.5), SKIN, 3)
        blob("rect", (8.5, 15.5, 20.5, 20), (142, 186, 74), 2)                           # thumb across
        dc.polygon(P([(14, 21), (25, 18), (25, 25.5), (14, 25.5)]), fill=SHADE)
        for x in (11.8, 15.9, 20):
            dc.line(P([(x, 8.5), (x, 13.5)]), fill=CREASE, width=int(1.1 * s))
        cuff_box = (11, 24.8, 23.5, 30)

    blob("rect", cuff_box, cuff, 1)
    x0, y0, x1, y1 = cuff_box
    for bx in (x0 + 2, x1 - 2):
        dc.ellipse(R(bx - 0.9, (y0 + y1) / 2 - 0.9, bx + 0.9, (y0 + y1) / 2 + 0.9), fill=(216, 210, 196))
    if sparks:
        for a, b in [((9.2, 2.6), (5.2, 0.6)), ((9, 5.6), (4.4, 6.2)), ((16.6, 2.4), (20.4, 0.4))]:
            for d, f, w in ((ds, 255, 2.6), (dc, (255, 224, 102), 1.2)):
                d.line(P([a, b]), fill=f, width=int(w * s))

    outline = shape.filter(ImageFilter.MaxFilter(2 * s + 1))   # ~1px black outline at 32px
    out = Image.new("RGBA", shape.size, INK_RGB + (0,))
    out.putalpha(outline)
    out.alpha_composite(color)
    out.resize((32, 32), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
    out.resize((128, 128), Image.LANCZOS).save(ROOT / f".preview_{name}.png")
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
    # cursors: a green ork hand (point / point + sparks over links / fist while clicking)
    ork_hand_cursor("cursor", "point", cuff=(140, 136, 128))
    ork_hand_cursor("cursor_hot", "point", cuff=(193, 18, 31), sparks=True)
    ork_hand_cursor("cursor_grab", "fist", cuff=(193, 18, 31))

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

    # Vehicles for the desert window. crop_bottom trims miniature bases off.
    for src, name, width, crop_bottom in [
        ("Wazdakka_Gutsmek.jpg", "veh_wazdakka", 300, 0.18),
        ("Speed_Freak_Warbike.jpg", "veh_speedfreak", 360, 0),
        ("Evil_Sunz_Trukk.png", "veh_trukk", 360, 0),
        ("Evil_Sunz_Gun_Wagon.png", "veh_gunwagon", 360, 0),
        ("Deffkopta00.jpg", "veh_kopta", 300, 0.22),
    ]:
        raw = load(src)
        raw = raw.crop((4, 4, raw.width - 4, raw.height - 4))  # some photos have a thin grey border
        im = trim(cut_white(raw, thresh=36))
        if crop_bottom:
            im = trim(im.crop((0, 0, im.width, int(im.height * (1 - crop_bottom)))))
        save(fit(im, width), name)

if __name__ == "__main__":
    main()
