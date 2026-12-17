#!/usr/bin/env python3
"""Trace official kit photos into pixel-art sprites for the desert window.

cut-out -> CLAHE + colour grade -> mean-shift flat regions -> k-means colours ->
pixel-scale downsample -> despeckle -> 1px outline.
Settings were picked from ~450 variants (see README). Needs Python 3.12 with
opencv-python-headless, numpy and pillow:  python3.12 -m venv .cv && .cv/bin/pip install opencv-python-headless numpy pillow
usage: .cv/bin/python trace_kits.py [download-dir]
"""
import itertools
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence

HERE = Path(__file__).parent


def _unused_sj_palette():
    cols = set()
    for f in ImageSequence.Iterator(Image.open(BW)):
        a = np.array(f.convert("RGBA")).reshape(-1, 4)
        cols.update(map(tuple, a[a[:, 3] > 200][:, :3]))
    cols = np.array(sorted(cols), dtype=np.uint8)
    lum = cols @ np.array([0.299, 0.587, 0.114])
    return cols[lum < 200]          # drop near-whites (studio highlights land there)


PAL = None
INK = np.array([35, 19, 38], np.uint8)


def to_lab(rgb):
    return cv2.cvtColor(rgb.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)


def cutout(path, box=None, erase=(), base_from=0.6):
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if bgr is None:
        bgr = cv2.cvtColor(np.array(Image.open(path).convert("RGB")), cv2.COLOR_RGB2BGR)
    for x0, y0, x1, y1 in erase:
        bgr[y0:y1, x0:x1] = 255
    if box:
        x0, y0, x1, y1 = box
        bgr = bgr[y0:y1, x0:x1].copy()
    h, w = bgr.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    flood = bgr.copy()
    for x in range(0, w, max(1, w // 40)):
        for y in (0, h - 1):
            if bgr[y, x].min() > 200:
                cv2.floodFill(flood, mask, (x, y), (255, 0, 255), (22,) * 3, (22,) * 3, cv2.FLOODFILL_FIXED_RANGE)
    for y in range(0, h, max(1, h // 40)):
        for x in (0, w - 1):
            if bgr[y, x].min() > 200:
                cv2.floodFill(flood, mask, (x, y), (255, 0, 255), (22,) * 3, (22,) * 3, cv2.FLOODFILL_FIXED_RANGE)
    alpha = (mask[1:-1, 1:-1] == 0).astype(np.uint8) * 255
    ys, xs = np.nonzero(alpha)
    top, bot = ys.min(), ys.max()
    cut = int(top + (bot - top) * base_from)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    sandy = (H > 6) & (H < 30) & (S > 30) & (S < 190) & (V > 92)
    pale = (S < 30) & (V > 158)
    lower = np.zeros_like(alpha, bool)
    lower[cut:] = True
    alpha[lower & (sandy | pale)] = 0
    alpha = cv2.erode(alpha, np.ones((5, 5), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats((alpha > 0).astype(np.uint8))
    if n > 1:
        big = stats[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] < big * 0.04:
                alpha[lab == i] = 0
    ys, xs = np.nonzero(alpha)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return cv2.cvtColor(bgr[y0:y1, x0:x1], cv2.COLOR_BGR2RGB), alpha[y0:y1, x0:x1]


def grade(rgb, clip=2.0, gboost=1.0):
    """Local contrast (CLAHE) to pull detail out of dark metal, then saturation and ork-green boost."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(6, 6)).apply(lab[..., 0])
    rgb = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    v[:] = 255 * (v / 255) ** 0.92
    s[:] = np.clip(s * 1.45 + 10, 0, 255)
    green = (h > 30) & (h < 85) & (s > 40) & (v > 40)
    h[green] = 50 + (h[green] - 50) * 0.4
    s[green] = np.clip(s[green] * (1 + 0.5 * gboost) + 40 * gboost, 0, 200 + 40 * gboost)
    v[green] = np.clip(v[green] * (1 + 0.35 * gboost) + 15 * gboost, 0, 210 + 30 * gboost)
    red = ((h < 8) | (h > 170)) & (s > 60)
    s[red] = np.clip(s[red] * 1.2, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def trace(rgb, alpha, width, clip, k, ink, pal_mode, sp=10, sr=28, gboost=1.0):
    work_w = width * 3
    scale = work_w / rgb.shape[1]
    size = (work_w, max(1, round(rgb.shape[0] * scale)))
    big = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA)
    a_big = cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)
    big = grade(big, clip, gboost)
    flat = cv2.pyrMeanShiftFiltering(cv2.cvtColor(big, cv2.COLOR_RGB2BGR), sp, sr)
    flat = cv2.cvtColor(flat, cv2.COLOR_BGR2RGB)
    # downsample to pixel scale
    out_size = (width, max(1, round(size[1] / 3)))
    small = cv2.resize(flat, out_size, interpolation=cv2.INTER_AREA)
    a = (cv2.resize(a_big, out_size, interpolation=cv2.INTER_AREA) > 150)
    px = small.reshape(-1, 3)[a.reshape(-1)]
    # k-means colours, then (optionally) snap to SteelJoe's palette in Lab
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, labels, centers = cv2.kmeans(to_lab(px), k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    if pal_mode == "sj":
        pl = to_lab(PAL)
        idx = np.argmin(((centers[:, None, :] - pl[None, :, :]) ** 2).sum(-1), axis=1)
        cols = PAL[idx]
    else:
        cols = cv2.cvtColor(centers.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_LAB2RGB).reshape(-1, 3)
    img = np.zeros((*a.shape, 3), np.uint8)
    img[a] = cols[labels.ravel()]
    # despeckle: majority vote of label in 3x3 (keeps clusters chunky)
    lab_img = np.full(a.shape, -1, int)
    lab_img[a] = labels.ravel()
    padded = np.pad(lab_img, 1, constant_values=-1)
    votes = np.stack([padded[dy:dy + a.shape[0], dx:dx + a.shape[1]] for dy in range(3) for dx in range(3)], -1)
    for yy, xx in zip(*np.nonzero(a)):
        v = votes[yy, xx]
        v = v[v >= 0]
        vals, cnt = np.unique(v, return_counts=True)
        if cnt.max() >= 5 and vals[cnt.argmax()] != lab_img[yy, xx]:
            img[yy, xx] = cols[vals[cnt.argmax()]]
    # ink: trace boundaries between regions whose lightness differs a lot (cel-style lines)
    if ink:
        thr = {"medium": 28, "strong": 45}[ink]
        L = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)[..., 0].astype(int)
        Lp = np.pad(L, 1, mode="edge")
        darker_than_neighbour = np.zeros_like(a)
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0)):
            nb = Lp[1 + dy:1 + dy + L.shape[0], 1 + dx:1 + dx + L.shape[1]]
            darker_than_neighbour |= (nb - L) > thr
        img[darker_than_neighbour & a] = INK
    rgba = np.dstack([img, (a * 255).astype(np.uint8)])
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)) & ~a
    rgba[ring.astype(bool)] = (*INK, 255)
    return Image.fromarray(rgba, "RGBA")



ROOT = Path(__file__).parent
OUT = ROOT / "img"
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".downloads"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
STORE = "https://www.warhammer.com/app/resources/catalog/product/threeSixty/"
WIKI = "https://static.wikia.nocookie.net/warhammer40k/images/"

# name: (source url, referer, sprite width, where the base starts as a fraction of height)
KITS = {
    "pxt_trukk": (STORE + "99120103139_WH40kOrksTrukk2026OTT2360/01-02.jpg?fm=jpg&w=1400", "https://www.warhammer.com/", 253, 0.7),
    "pxt_wazdakka": (STORE + "99120103128_WH40kOrksWazdakkaGutsmekOTT1360/01-01.jpg?fm=jpg&w=1400", "https://www.warhammer.com/", 187, 0.6),
    "pxt_warbiker": (STORE + "99120103138_WH40kOrksWarbikers2026OTT3360/01-04.jpg?fm=jpg&w=1400", "https://www.warhammer.com/", 176, 0.62),
    "pxt_redbike": (WIKI + "b/b9/Evil_Sunz_Speed_Freek_choppa.jpg/revision/latest", "https://tmeit.se/", 176, 1.0),
}


def tame_highlights(im):
    """Studio specular highlights come out as white blobs; pull pale greys down to light metal."""
    a = np.array(im)
    rgb = a[..., :3].astype(int)
    mx, mn = rgb.max(-1), rgb.min(-1)
    pale = (mx > 205) & (mx - mn < 40) & (a[..., 3] > 0)
    a[pale, :3] = (166, 155, 137)
    return Image.fromarray(a, "RGBA")


if __name__ == "__main__":
    import subprocess
    SRC.mkdir(parents=True, exist_ok=True)
    for name, (url, referer, width, base_from) in KITS.items():
        src = SRC / f"{name}.img"
        if not src.exists():
            agent = "Mozilla/5.0 (Macintosh) Chrome/131" if url.startswith(WIKI) else UA   # the wiki CDN rejects long UAs
            subprocess.run(["curl", "-sfL", "-o", str(src), "-A", agent, "-e", referer, url], check=True)
        if url.startswith(WIKI):   # the wiki serves WebP; give OpenCV a PNG
            Image.open(src).convert("RGB").save(src.with_suffix(".png"))
            src = src.with_suffix(".png")
        rgb, alpha = cutout(src, None, (), base_from)
        sprite = tame_highlights(trace(rgb, alpha, width, clip=2.0, k=24, ink=None, pal_mode="own", gboost=0.5))
        sprite.save(OUT / f"{name}.png", optimize=True)
        print(f"{name:14} {sprite.width}x{sprite.height}")
