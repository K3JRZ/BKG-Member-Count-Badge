#!/usr/bin/env python3
"""Fetch the Brass Knuckle Gang member count from bkg.club and write
bkg-badge.svg and bkg-count.json. Exits non-zero (leaving the old files
untouched) if no count can be found."""
import base64
import html
import json
import re
import sys
import urllib.request

SITE = "https://www.bkg.club/"

# ---- Badge appearance (edit these) -------------------------------------
LABEL = "Current # of BKG members:"
EMOJI_LEFT, EMOJI_RIGHT = "🤜", "🤛"
BG_COLOR = "#111111"
BRASS = "#cfb143"        # text color
BLOOD_RED = "#87150d"    # drop shadow
FONT_FILE = "Bangers-subset.woff2"   # embedded so the badge works inside <img>
FONT_FAMILY = "'Bangers', cursive"
FONT_SIZE = 24
SCALE = 2            # 1 = 400x44, 2 = 800x88 ...
BASE_W, BASE_H = 400, 44
# -------------------------------------------------------------------------


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "bkg-badge (GitHub Action)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_count(page):
    """Return the member count as an int, or None."""
    text = re.sub(r"<[^>]*>", " ", page)
    m = re.search(r"MEMBERS:\s*([\d,]+)", text, re.I)
    if m:
        return int(m.group(1).replace(",", ""))
    # Fallback: highest "BKG #nnnn" number on the page
    nums = [int(n) for n in re.findall(r"BKG\s*#\s*(\d{1,5})", text, re.I)]
    return max(nums) if nums else None


def font_face_css():
    """Return an @font-face rule with the font embedded as a data URI."""
    try:
        with open(FONT_FILE, "rb") as f:
            data = base64.b64encode(f.read()).decode("ascii")
    except OSError:
        return ""   # falls back to the generic family in FONT_FAMILY
    return ("@font-face{font-family:'Bangers';"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")


def build_svg(count):
    w, h = BASE_W, BASE_H
    cx, cy = w / 2, 30
    def content(hide_emoji):
        # Emoji are full-color and ignore "fill", so in the shadow/glow layers
        # they are kept (to preserve spacing) but hidden.
        vis = ' visibility="hidden"' if hide_emoji else ""
        return (f"{html.escape(LABEL)} <tspan{vis}>{EMOJI_LEFT}</tspan> "
                f"{count} <tspan{vis}>{EMOJI_RIGHT}</tspan>")

    def layer(fill, dx=0, dy=0, extra="", shadow=True):
        return (f'<text x="{cx + dx}" y="{cy + dy}" fill="{fill}" text-anchor="middle" '
                f'font-family="{FONT_FAMILY}" font-size="{FONT_SIZE}" letter-spacing="0.5"{extra}>'
                f"{content(shadow)}</text>")

    # Mimics: text-shadow: red offset, black offset, brass glow
    # (drawn back to front: glow, black, red, then the text itself)
    layers = (
        layer(BRASS, extra=' filter="url(#glow)" opacity="0.7"')
        + layer("#000000", -1, -1)
        + layer(BLOOD_RED, 1.0, 1.0)
        + layer(BRASS, shadow=False)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * SCALE}" height="{h * SCALE}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Current number of BKG members: {count}">'
        f"<defs><style>{font_face_css()}</style>"
        f'<filter id="glow" x="-10%" y="-60%" width="120%" height="220%">'
        f'<feGaussianBlur stdDeviation="3"/></filter></defs>'
        f'<rect width="{w}" height="{h}" rx="8" fill="{BG_COLOR}"/>'
        f"{layers}</svg>\n"
    )


def main():
    count = parse_count(fetch(SITE))
    if count is None:
        print("Could not find a member count on the page.", file=sys.stderr)
        return 1
    with open("bkg-badge.svg", "w", encoding="utf-8") as f:
        f.write(build_svg(count))
    with open("bkg-count.json", "w", encoding="utf-8") as f:
        json.dump({"members": count, "source": SITE}, f)
        f.write("\n")
    print(f"Members: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
