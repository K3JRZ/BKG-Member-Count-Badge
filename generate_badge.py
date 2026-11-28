#!/usr/bin/env python3
"""Fetch the Brass Knuckle Gang member count from bkg.club and write
bkg-badge.svg and bkg-count.json. Exits non-zero (leaving the old files
untouched) if no count can be found."""
import html
import json
import re
import sys
import urllib.request

SITE = "https://www.bkg.club/"

# ---- Badge appearance (edit these) -------------------------------------
LABEL = "Current # of BKG members:"
EMOJI_LEFT, EMOJI_RIGHT = "🤜", "🤛"
BG_COLOR = "#222222"
LABEL_COLOR = "#ffffff"
NUMBER_COLOR = "#ffd700"
SCALE = 2            # 1 = 300x30, 2 = 600x60, 3 = 900x90 ...
BASE_W, BASE_H = 300, 30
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


def build_svg(count):
    w, h = BASE_W, BASE_H
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * SCALE}" height="{h * SCALE}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Current number of BKG members: {count}">'
        f'<rect width="{w}" height="{h}" rx="6" fill="{BG_COLOR}"/>'
        f'<text x="{w / 2}" y="20" font-family="Arial,sans-serif" font-size="14" '
        f'fill="{LABEL_COLOR}" text-anchor="middle">'
        f'{html.escape(LABEL)} {EMOJI_LEFT} '
        f'<tspan fill="{NUMBER_COLOR}" font-weight="bold">{count}</tspan> {EMOJI_RIGHT}'
        f"</text></svg>\n"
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
