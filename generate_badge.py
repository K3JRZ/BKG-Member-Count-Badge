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
LETTER_SPACING = 0.5
SCALE = 1.5            # any number works: 1, 1.5, 2, 2.5, 3 ... (width adjusts to the text)
HEIGHT = 54          # total badge height (main line + credit line)
CREDIT = "Created by Jeff | K3JRZ | BKG #454 | Delaware OG"
CREDIT_FONT = "Arial, Helvetica, sans-serif"
CREDIT_SIZE = 10
CREDIT_Y = 46        # baseline of the credit line
PADDING = 22         # space between the badge edge and the emoji, in base units
EMOJI_GAP = 8        # space around the middle emoji
RIGHT_EMOJI_GAP = 12 # space between the number and the right-hand emoji
EMOJI_EM = 1.3       # estimated emoji width, in multiples of FONT_SIZE
# -------------------------------------------------------------------------

# Glyph advance widths of the embedded Bangers subset, used to lay out the
# badge without needing any extra libraries.
UPEM = 1000
ADV = {' ': 195, '!': 263, '"': 421, '#': 626, '$': 442, '%': 799, '&': 535, "'": 202, '(': 334, ')': 331, '*': 423, '+': 330, ',': 197, '-': 360, '.': 209, '/': 551, '0': 474, '1': 320, '2': 467, '3': 458, '4': 459, '5': 450, '6': 478, '7': 339, '8': 518, '9': 489, ':': 195, ';': 262, '<': 316, '=': 350, '>': 288, '?': 438, '@': 987, 'A': 433, 'B': 428, 'C': 414, 'D': 441, 'E': 341, 'F': 341, 'G': 499, 'H': 442, 'I': 200, 'J': 279, 'K': 462, 'L': 302, 'M': 619, 'N': 453, 'O': 493, 'P': 379, 'Q': 525, 'R': 444, 'S': 430, 'T': 362, 'U': 419, 'V': 379, 'W': 601, 'X': 411, 'Y': 384, 'Z': 431, '[': 319, '\\': 510, ']': 313, '^': 400, '_': 401, '`': 358, 'a': 433, 'b': 428, 'c': 414, 'd': 441, 'e': 341, 'f': 341, 'g': 499, 'h': 441, 'i': 202, 'j': 279, 'k': 462, 'l': 302, 'm': 619, 'n': 452, 'o': 493, 'p': 379, 'q': 525, 'r': 444, 's': 430, 't': 362, 'u': 419, 'v': 379, 'w': 601, 'x': 411, 'y': 384, 'z': 431, '{': 281, '|': 248, '}': 273, '~': 421}


def text_width(s):
    avg = sum(ADV.values()) / len(ADV)
    units = sum(ADV.get(ch, avg) for ch in s)
    return units * FONT_SIZE / UPEM + LETTER_SPACING * len(s)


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
    num = str(count)
    tw_label = text_width(LABEL)
    tw_num = text_width(num)
    ew = EMOJI_EM * FONT_SIZE

    # Layout, left to right:  LABEL  [emoji]  NUMBER  [emoji]
    total = tw_label + EMOJI_GAP + ew + EMOJI_GAP + tw_num + RIGHT_EMOJI_GAP + ew
    w = round(total + 2 * PADDING, 1)
    h = HEIGHT
    base_y = 30

    label_x = PADDING
    left_emoji_cx = label_x + tw_label + EMOJI_GAP + ew / 2   # centre of the emoji slot
    num_x = label_x + tw_label + EMOJI_GAP + ew + EMOJI_GAP
    right_emoji_x = num_x + tw_num + RIGHT_EMOJI_GAP

    def layer(txt, x, fill, dx=0.0, dy=0.0, extra=""):
        return (f'<text x="{x + dx:.1f}" y="{base_y + dy}" fill="{fill}" '
                f'font-family="{FONT_FAMILY}" font-size="{FONT_SIZE}" '
                f'letter-spacing="{LETTER_SPACING}"{extra}>{html.escape(txt)}</text>')

    def stack(txt, x):
        # Mimics: text-shadow: red offset, black offset, brass glow
        # (drawn back to front: glow, black, red, then the text itself)
        return (
            layer(txt, x, BRASS, extra=' filter="url(#glow)" opacity="0.7"')
            + layer(txt, x, "#000000", -1, -1)
            + layer(txt, x, BLOOD_RED, 1.5, 1.5)
            + layer(txt, x, BRASS)
        )

    def emoji(ch, x, anchor):
        # Emoji are drawn once, with no shadow or glow, so they never appear doubled.
        return (f'<text x="{x:.1f}" y="{base_y}" font-size="{FONT_SIZE}" '
                f'text-anchor="{anchor}">{ch}</text>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{round(w * SCALE)}" height="{round(h * SCALE)}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Current number of BKG members: {count}">'
        f"<defs><style>{font_face_css()}</style>"
        f'<filter id="glow" x="-10%" y="-60%" width="120%" height="220%">'
        f'<feGaussianBlur stdDeviation="3"/></filter></defs>'
        f'<rect width="{w}" height="{h}" rx="8" fill="{BG_COLOR}"/>'
        f"{stack(LABEL, label_x)}"
        f'{emoji(EMOJI_LEFT, left_emoji_cx, "middle")}'
        f"{stack(num, num_x)}"
        f'{emoji(EMOJI_RIGHT, right_emoji_x, "start")}'
        f'<text x="{w / 2:.1f}" y="{CREDIT_Y}" fill="{BRASS}" text-anchor="middle" '
        f'font-family="{CREDIT_FONT}" font-size="{CREDIT_SIZE}">{html.escape(CREDIT)}</text>'
        f"</svg>\n"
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
