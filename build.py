#!/usr/bin/env python3
"""Build orky-profile.css for the tmeit.se profile CSS box.

Images are served from GitHub Pages (this repo), so the CSS only links them:
  {{name}}      -> SVG drawn by art.py, written to img/<name>.svg
  {{img:name}}  -> img/<name>.webp or .png, made by process_images.py
Each link gets ?v=<content hash> so browsers pick up changes right after a push.
The site rejects profile CSS over 100,000 characters, so this checks that.
"""
import hashlib
import pathlib
import re

import art

ROOT = pathlib.Path(__file__).parent
IMG = ROOT / "img"
OUT = ROOT / "orky-profile.css"
BASE = "https://froosty11.github.io/tmeit-orks/img/"
LIMIT = 100_000


def link(path):
    version = hashlib.sha1(path.read_bytes()).hexdigest()[:8]
    return f'url("{BASE}{path.name}?v={version}")'


def resolve(match):
    key = match.group(1)
    if key.startswith("img:"):
        name = key[4:]
        path = next((IMG / f"{name}{ext}" for ext in (".webp", ".png", ".svg") if (IMG / f"{name}{ext}").exists()), None)
        if not path:
            raise SystemExit(f"missing image img/{name}.*; run process_images.py")
        return link(path)
    path = IMG / f"{key}.svg"
    path.write_text(art.ART[key]())
    return link(path)


def main():
    css = re.sub(r"\{\{([\w:]+)\}\}", resolve, (ROOT / "profile.css").read_text())
    OUT.write_text(css)
    print(f"wrote {OUT}: {len(css):,} / {LIMIT:,} characters")
    if len(css) > LIMIT:
        raise SystemExit("too big for tmeit.se")


if __name__ == "__main__":
    main()
