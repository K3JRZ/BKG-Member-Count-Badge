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
BRASS = "#d4a72c"        # text color (guess: swap in the site's --brass value)
BLOOD_RED = "#9b0d0d"    # drop shadow (guess: swap in the site's --blood-red value)
FONT_FILE = "Bangers-subset.woff2"   # embedded so the badge works inside <img>
FONT_FAMILY = "'Bangers', cursive"
FONT_SIZE = 24
SCALE = 2            # 1 = 360x44, 2 = 720x88 ...
BASE_W, BASE_H = 360, 44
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
    content = (f"{html.escape(LABEL)} {EMOJI_LEFT} {count} {EMOJI_RIGHT}")

    def layer(fill, dx=0, dy=0, extra=""):
        return (f'<text x="{cx + dx}" y="{cy + dy}" fill="{fill}" text-anchor="middle" '
                f'font-family="{FONT_FAMILY}" font-size="{FONT_SIZE}" letter-spacing="0.5"{extra}>'
                f"{content}</text>")

    # Mimics: text-shadow: 3px 3px 0 red, -2px -2px 0 #000, 0 0 20px brass
    # (drawn back to front: glow, black, red, then the text itself)
    layers = (
        layer(BRASS, extra=' filter="url(#glow)" opacity="0.7"')
        + layer("#000000", -1.5, -1.5)
        + layer(BLOOD_RED, 2.5, 2.5)
        + layer(BRASS)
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
