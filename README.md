# tmeit-orks

Evil Sunz ork theme for my marshal profile on [tmeit.se](https://tmeit.se/profile/20). WAAAGH!

The profile CSS (`orky-profile.css`) is pasted into **Edit CSS** on the profile. The images it uses are served from this repo by GitHub Pages at `https://froosty11.github.io/tmeit-orks/img/`.

Ork art is Warhammer 40,000 artwork by Games Workshop, taken from the [Warhammer 40k Fandom wiki](https://warhammer40k.fandom.com/) and the official [Warhammer store](https://www.warhammer.com/) product photos (2026 Wazdakka Gutsmek and Warbikers, pixelised by `process_images.py`), for non-commercial fan use.

The animated battlewagon and the Stompa in the desert window are pixel art by **[SteelJoe](https://www.deviantart.com/steeljoe)**: [Pixel WAAAAAAAAAgon](https://www.deviantart.com/steeljoe/art/Pixel-WAAAAAAAAAgon-644482364) and [Pixel StompAAAAA](https://www.deviantart.com/steeljoe/art/Pixel-StompAAAAA-794620996). The metal frame, hazard stripes, flames, rust and hatches are drawn in `art.py`.

## Rebuilding

```sh
pip install pillow
python3 process_images.py   # downloads the wiki art, cuts out backgrounds, writes img/*.webp
python3 build.py            # writes img/*.svg and orky-profile.css with versioned image links
```

Push, wait a minute for Pages, then paste `orky-profile.css` into Edit CSS. The site allows up to 100,000 characters.

| File | What it is |
| --- | --- |
| `profile.css` | The styles, with `{{image}}` placeholders |
| `art.py` | SVG artwork: bolted frame, hazard strip, flames, rust, hatch ring and door |
| `process_images.py` | Downloads and prepares the wiki images |
| `build.py` | Fills in image links and writes `orky-profile.css` |
