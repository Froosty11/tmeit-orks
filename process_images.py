#!/usr/bin/env python3
"""Download the ork art, cut out backgrounds, and write web-ready images to img/.

usage: python process_images.py [download-dir]
Needs Pillow. The images are served from GitHub Pages and linked from the CSS.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageSequence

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
    "Speed_Freeks_Icons.png": "4/41/Speed_Freeks_Icons.png",
    "Grot_battle.png": "a/af/Grot_battle.png",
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


def remove_left_head(frame):
    """warbike_2 has two orks' heads side by side; erase the left (goggled) one in each frame.
    The head bobs, so find its green face per frame and cut a rounded, head-shaped hole around it
    (an ellipse), then re-ink the new edge."""
    px = frame.load()
    face_bottom = 118
    for y in range(90, 140):
        if any(px[x, y][3] and px[x, y][1] > px[x, y][0] + 25 and px[x, y][1] > 90 for x in range(158, 202)):
            face_bottom = y
    cx, cy = 170, (44 + face_bottom) / 2
    rx, ry = 37, (face_bottom - 44) / 2 + 6
    cut = [(x, y) for x in range(130, 210) for y in range(38, face_bottom + 3)
           if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1]
    for x, y in cut:
        px[x, y] = (0, 0, 0, 0)
    ink = (26, 18, 20, 255)
    cs = set(cut)
    for x, y in cut:   # 1px outline where the remaining art meets the cut
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < frame.width and 0 <= ny < frame.height and px[nx, ny][3] and (nx, ny) not in cs:
                px[nx, ny] = ink
    return frame


# ---------------------------------------------------------------------------
# Desert window: SteelJoe's pixel art + 2026 kits pixelised to match
# ---------------------------------------------------------------------------
STORE = "https://www.warhammer.com/app/resources/catalog/product/threeSixty/"
# (store turntable frame, output name, sprite width, fraction of height to cut off the bottom for the base)
# SteelJoe (deviantart.com/steeljoe) pixel art
STEELJOE = {
    "Pixel_WAAAAAAAAAgon.gif": "https://www.deviantart.com/steeljoe/art/Pixel-WAAAAAAAAAgon-644482364",
    "Pixel_StompAAAAA.gif": "https://www.deviantart.com/steeljoe/art/Pixel-StompAAAAA-794620996",
}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def fetch(url, dest, referer):
    if not dest.exists():
        subprocess.run(["curl", "-sfL", "-o", str(dest), "-A", UA, "-e", referer, url], check=True)


def fetch_steeljoe(name, page):
    """Download the original file. The deviation page links the full GIF (the RSS feed only has a
    still PNG preview for some of them); fall back to the RSS media URL."""
    dest = SRC / name
    if dest.exists():
        return dest
    import html, re, urllib.request
    page_html = urllib.request.urlopen(urllib.request.Request(page, headers={"User-Agent": UA})).read().decode()
    original = re.search(r'https://[^"]*?\.gif\?token=[^"]*', page_html) if name.endswith(".gif") else None
    if original:
        fetch(original.group(0).replace("\\u0026", "&"), dest, "https://www.deviantart.com/")
        return dest
    feed = urllib.request.urlopen(urllib.request.Request(
        "https://backend.deviantart.com/rss.xml?type=deviation&q=" + urllib.request.quote(page), headers={"User-Agent": UA})).read().decode()
    url = html.unescape(re.search(r'<media:content url="([^"]+)"[^>]*medium="image"', feed).group(1))
    fetch(url, dest, "https://www.deviantart.com/")
    return dest


def pixelize(im, width, colors=16, chunk=2):
    """Photo cut-out -> chunky pixel sprite: shrink to width/chunk, punch up colour, 16-colour palette,
    hard alpha, 1px dark outline, then scale back up with nearest-neighbour so each pixel is chunk x chunk."""
    from PIL import ImageEnhance
    im = fit(im, width // chunk)
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.4)).enhance(1.2)
    alpha = im.getchannel("A").point(lambda a: 255 if a > 110 else 0)
    pal = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    sprite = Image.new("RGBA", im.size, (26, 18, 14, 0))
    sprite.putalpha(alpha.filter(ImageFilter.MaxFilter(3)))      # 1px outline ring
    body = pal.convert("RGBA")
    body.putalpha(alpha)
    sprite.alpha_composite(body)
    return sprite.resize((sprite.width * chunk, sprite.height * chunk), Image.NEAREST)


def save_png(im, name):
    path = OUT / f"{name}.png"
    im.save(path, optimize=True)
    print(f"{name:14} {im.width}x{im.height} {path.stat().st_size / 1024:.1f} KB")


def desert_backdrop(sun):
    """240x80 pixel-art desert, 4 frames side by side (road dashes rush toward the camera)."""
    W, H, HZ = 240, 80, 36
    sky = [(122, 42, 26), (156, 60, 34), (185, 78, 40), (208, 106, 51), (224, 138, 64), (237, 166, 83), (243, 192, 106), (246, 212, 135)]
    frames = []
    for k in range(4):
        im = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(im)
        band = HZ / len(sky)
        for y in range(HZ):
            i = min(int(y / band), len(sky) - 1)
            nxt = min(i + 1, len(sky) - 1)
            for x in range(W):   # checker-dither the last row of each band into the next
                last_row = int((y + 1) / band) != i
                d.point((x, y), sky[nxt] if last_row and (x + y) % 2 else sky[i])
        im.alpha_composite(sun, (112, 3))
        # far mesas + buttes
        d.polygon([(0, 30), (14, 30), (18, 22), (40, 21), (44, 30), (70, 31), (76, 26), (88, 26), (92, 31), (130, 32),
                   (136, 19), (160, 18), (166, 31), (196, 31), (200, 25), (214, 25), (218, 31), (240, 30), (240, HZ), (0, HZ)], fill=(110, 58, 46))
        d.line([(18, 22), (40, 21)], fill=(150, 84, 60)); d.line([(136, 19), (160, 18)], fill=(150, 84, 60))
        # scrap towers wiv glyph banners on the horizon
        for x, h, flag in ((40, 12, (193, 18, 31)), (96, 8, (232, 184, 0)), (150, 10, (193, 18, 31))):
            d.rectangle([x, HZ - h, x + 2, HZ], fill=(58, 34, 22))
            d.line([(x - 2, HZ - h + 3), (x + 4, HZ - h + 2)], fill=(58, 34, 22))
            d.rectangle([x + 3, HZ - h, x + 7, HZ - h + 3], fill=flag)
        # sand
        for y in range(HZ, H):
            t = (y - HZ) / (H - HZ)
            c = (int(196 + 20 * t), int(132 + 22 * t), int(72 + 14 * t))
            d.line([(0, y), (W, y)], fill=c)
        import random
        rnd = random.Random(7)
        for _ in range(260):   # pebbles and grit (same every frame)
            x, y = rnd.randrange(W), rnd.randrange(HZ + 1, H)
            d.point((x, y), rnd.choice([(168, 104, 54), (150, 92, 48), (226, 176, 110)]))
        for x0, y0, r in ((30, 42, 14), (150, 76, 16), (208, 70, 22), (232, 46, 8)):   # dunes
            d.ellipse([x0 - r, y0 - r // 3, x0 + r, y0 + r // 3], fill=(178, 112, 58))
        # road in perspective: vanishing point top right, sweeping down to the bottom-left corner
        VX, NL, NR, NC = 214, -230, 70, -80          # vanishing x, near left/right edge, near centre (shallow, like the battlewagon)
        d.polygon([(VX - 1, HZ), (VX + 1, HZ), (NR, H), (NL, H)], fill=(132, 86, 48))
        d.line([(VX - 1, HZ), (NL, H)], fill=(98, 60, 32)); d.line([(VX + 1, HZ), (NR, H)], fill=(98, 60, 32))
        # centre dashes: world depth s -> screen fraction f = (K / s) / (H - HZ); shifted per frame
        K = (H - HZ) * 2.0
        s = 2.0 - 0.75 * k
        while s < 60:
            a, b = s, s + 1.4
            if a > 0.5:
                f0, f1 = min(1.2, K / b / (H - HZ)), min(1.2, K / a / (H - HZ))
                pts = []
                for f, sgn in ((f0, -1), (f0, 1), (f1, 1), (f1, -1)):
                    x = VX + (NC - VX) * f
                    y = HZ + (H - HZ) * f
                    w = 0.5 + 2.6 * f
                    pts.append((x + sgn * w, y))
                d.polygon(pts, fill=(232, 196, 120))
            s += 3.0
        # roadside skull posts along both verges
        for f in (0.22, 0.5, 0.85):
            y = HZ + (H - HZ) * f
            h = max(3, int(12 * f))
            for x in (VX + (NL - VX) * f - 4 - 6 * f, VX + (NR - VX) * f + 4 + 6 * f):
                d.rectangle([x, y - h, x + max(1, h // 5), y], fill=(70, 42, 26))
                d.rectangle([x - 1, y - h - 2, x + max(2, h // 4), y - h], fill=(230, 222, 200))
        # wreck in the sand on the right
        d.polygon([(178, 62), (188, 56), (206, 56), (214, 62)], fill=(70, 46, 30)); d.ellipse([182, 60, 189, 66], fill=(40, 28, 20))
        frames.append(im)
    # frames side by side: only the centred frame is ever inside the window, so nothing flickers
    sheet = Image.new("RGBA", (W * 4, H))
    for k, f in enumerate(frames):
        sheet.paste(f, (W * k, 0))
    return sheet


def pixel_window():
    # SteelJoe's animated battlewagon -> animated WebP cropped to its moving parts
    gif = Image.open(fetch_steeljoe("Pixel_WAAAAAAAAAgon.gif", STEELJOE["Pixel_WAAAAAAAAAgon.gif"]))
    frames = [f.convert("RGBA") for f in ImageSequence.Iterator(gif)]
    box = frames[0].getbbox()
    for f in frames[1:]:
        b = f.getbbox()
        box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    frames = [f.crop(box) for f in frames]
    path = OUT / "px_battlewagon.webp"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=70, loop=0, lossless=True, method=6)
    print(f"px_battlewagon {frames[0].width}x{frames[0].height} x{len(frames)} frames {path.stat().st_size / 1024:.1f} KB")

    # SteelJoe's animated Stompa (100 frames, firing) -> animated WebP at 2x its on-screen size
    gif = Image.open(fetch_steeljoe("Pixel_StompAAAAA.gif", STEELJOE["Pixel_StompAAAAA.gif"]))
    frames = [f.convert("RGBA") for f in ImageSequence.Iterator(gif)]
    box = frames[0].getbbox()
    for f in frames[1:]:
        b = f.getbbox()
        box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    frames = [fit(f.crop(box), h=300) for f in frames]
    path = OUT / "px_stompa.webp"
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=70, loop=0, quality=82, method=6)
    print(f"px_stompa      {frames[0].width}x{frames[0].height} x{len(frames)} frames {path.stat().st_size / 1024:.1f} KB")

    # two animated warbikes supplied by Frosse (src/warbike_*.gif, already transparent)
    for n in (1, 2):
        gif = Image.open(ROOT / "src" / f"warbike_{n}.gif")
        frames = [f.convert("RGBA") for f in ImageSequence.Iterator(gif)]
        if n == 2:
            frames = [remove_left_head(f) for f in frames]
        dur = gif.info.get("duration", 160)
        box = frames[0].getbbox()
        for f in frames[1:]:
            b = f.getbbox()
            box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        frames = [f.crop(box) for f in frames]
        path = OUT / f"px_warbike{n}.webp"
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=dur, loop=0, lossless=True, method=6)
        print(f"px_warbike{n}    {frames[0].width}x{frames[0].height} x{len(frames)} {path.stat().st_size / 1024:.0f} KB")

    sun = fit(trim(cut_white(load("Evil_Sunz_Icon_updated.png"))), 22)
    sun = sun.quantize(colors=12, dither=Image.Dither.NONE).convert("RGBA")
    save_png(desert_backdrop(sun), "px_desert")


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

    sf = cut_white(load("Speed_Freeks_Icons.png"))
    third = sf.width // 3
    for i in range(3):
        save(fit(trim(sf.crop((i * third, 0, (i + 1) * third, sf.height))), 96), f"decal_{i + 1}")
    save(fit(load("Grot_battle.png").convert("RGB"), 300), "grot_painting")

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

    pixel_window()


if __name__ == "__main__":
    main()
