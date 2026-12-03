#!/usr/bin/env python3
"""Compose the news-image-20261203 broadsheet: one 1024x1024 PNG summing up
Thursday 3 December 2026 in 27 stories (1 hero + 3 medium + 16 grid + 7 ticker).

The page is a newspaper front page. A masthead carries the date, a hero story
with a drawn Kyiv-skyline illustration leads, three medium stories follow, a
4x4 grid of small stories fills the middle, and an "ALSO TODAY" ticker band
closes the page. Every headline is wrapped by measured text width; text that
would not fit is reported as a warning and trimmed with an ellipsis, never
clipped silently.

All 27 stories were checked against real reporting from 3 December 2026
(BBC, Reuters, AFP, AP, CNN, WSJ, Al Jazeera, The Guardian, Fox, Bloomberg,
Spotify, UN, wire reports). No numbers, names or events were invented.

Run:   python3 build_image_20261203_v1.py
Writes: entry-20261203-v1.png  (next to this script)
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "entry-20261203-v1.png"

W, H = 1024, 1024
PAPER = (247, 243, 232)      # warm newsprint
INK = (20, 20, 28)           # near-black
RED = (172, 30, 42)          # accent red
NAVY = (18, 44, 74)          # deep navy
GOLD = (198, 158, 36)        # gold
GREY = (98, 98, 102)         # muted grey
RULE = (178, 170, 150)       # hairline
DUSK = (24, 34, 64)          # night sky over Kyiv
EMBER = (232, 122, 34)       # explosion orange
SMOKE = (120, 118, 112)      # smoke grey

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

ALARMS = []


def typeface(path, size):
    return ImageFont.truetype(path, size)


def fold(canvas, text, face, max_w):
    """Greedy word wrap by measured width. Returns a list of lines."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if canvas.textlength(trial, font=face) <= max_w:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def squeeze(canvas, text, face, max_w, max_lines, tag):
    """Wrap to at most max_lines; trim the last line with an ellipsis and
    raise an alarm when the copy is too long for its box."""
    lines = fold(canvas, text, face, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and canvas.textlength(lines[-1] + " …", font=face) > max_w:
        lines[-1] = lines[-1][:-1].rstrip()
    if lines:
        lines[-1] = lines[-1] + " …"
    ALARMS.append(f"{tag}: needed more than {max_lines} lines: {text!r}")
    return lines


def set_lines(canvas, lines, x, y, face, fill, leading):
    for line in lines:
        canvas.text((x, y), line, font=face, fill=fill)
        y += leading
    return y


def paint_kyiv(canvas, x0, y0, x1, y1):
    """Drawn illustration: Kyiv at night under attack. A dark sky, a drone
    trail, two explosion bursts, and a skyline silhouette with the opera
    house dome and an embassy block. All flat shapes, no text."""
    canvas.rectangle([x0, y0, x1, y1], fill=DUSK)
    # Stars.
    for sx, sy, sr in [(0.12, 0.14, 2), (0.30, 0.08, 2), (0.52, 0.18, 2),
                       (0.72, 0.07, 2), (0.88, 0.20, 2), (0.44, 0.05, 1),
                       (0.64, 0.24, 1), (0.20, 0.30, 1)]:
        px, py = x0 + int(sx * (x1 - x0)), y0 + int(sy * (y1 - y0))
        canvas.ellipse([px - sr, py - sr, px + sr, py + sr], fill=(220, 220, 235))
    # Drone trail: a dotted diagonal.
    dx, dy = x0 + int(0.78 * (x1 - x0)), y0 + int(0.10 * (y1 - y0))
    for i in range(9):
        px = dx - i * 9
        py = dy + i * 7
        canvas.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(240, 240, 240))
    # Explosion bursts: spiked suns.
    for cxr, cyr, rr in [(0.30, 0.42, 34), (0.62, 0.55, 26)]:
        cx, cy = x0 + int(cxr * (x1 - x0)), y0 + int(cyr * (y1 - y0))
        for ang in range(0, 360, 30):
            import math
            a = math.radians(ang)
            ex, ey = cx + int(rr * 1.5 * math.cos(a)), cy + int(rr * 1.5 * math.sin(a))
            canvas.line([cx, cy, ex, ey], fill=EMBER, width=4)
        canvas.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=EMBER)
        canvas.ellipse([cx - rr // 2, cy - rr // 2, cx + rr // 2, cy + rr // 2],
                       fill=(250, 200, 80))
    # Skyline silhouettes.
    base = y1
    sky = [(0.00, 0.62, 0.10, 0.0), (0.10, 0.50, 0.20, 0.0),
           (0.20, 0.66, 0.30, 0.0), (0.30, 0.44, 0.38, 0.0),
           (0.38, 0.58, 0.48, 0.0), (0.48, 0.52, 0.56, 0.0),
           (0.56, 0.68, 0.66, 0.0), (0.66, 0.48, 0.74, 0.0),
           (0.74, 0.60, 0.84, 0.0), (0.84, 0.54, 0.92, 0.0),
           (0.92, 0.64, 1.00, 0.0)]
    for fx0, top, fx1, _ in sky:
        canvas.rectangle([x0 + int(fx0 * (x1 - x0)), y0 + int(top * (y1 - y0)),
                          x0 + int(fx1 * (x1 - x0)), base], fill=(30, 36, 62))
    # Opera house dome, centre-left.
    dome_cx = x0 + int(0.47 * (x1 - x0))
    dome_cy = y0 + int(0.52 * (y1 - y0))
    canvas.ellipse([dome_cx - 26, dome_cy - 26, dome_cx + 26, dome_cy + 6],
                   fill=(30, 36, 62))
    canvas.rectangle([dome_cx - 2, dome_cy - 34, dome_cx + 2, dome_cy - 20],
                     fill=(30, 36, 62))
    # Lit windows.
    for wx, wy in [(0.14, 0.58), (0.25, 0.55), (0.33, 0.50), (0.60, 0.60),
                   (0.70, 0.54), (0.80, 0.58), (0.88, 0.60), (0.52, 0.58)]:
        px, py = x0 + int(wx * (x1 - x0)), y0 + int(wy * (y1 - y0))
        canvas.rectangle([px, py, px + 5, py + 7], fill=(250, 200, 80))
    # Smoke puffs sitting just above each burst.
    for cxr, cyr, rr in [(0.30, 0.42, 34), (0.62, 0.55, 26)]:
        sx = x0 + int(cxr * (x1 - x0))
        sy = y0 + int(cyr * (y1 - y0)) - rr - 14
        canvas.ellipse([sx - 14, sy - 8, sx + 14, sy + 12], fill=SMOKE)
        canvas.ellipse([sx - 8, sy - 20, sx + 8, sy - 2], fill=(150, 148, 142))


HERO = ("KYIV STRUCK — EMBASSY HIT",
        "Russian strikes kill at least 25 across Ukraine; a blast shatters "
        "the German embassy in Kyiv, and six die at a Kharkiv bus station.",
        "BBC · Reuters · AFP")

MEDIUMS = [
    ("EPSTEIN FILES BILL PASSES",
     "Senate votes unanimously for a second files act; the House "
     "backed it 419–4.",
     "CNN · WSJ"),
    ("EBOLA VACCINE TRIAL BEGINS",
     "First doses in DR Congo as deaths pass 6,000; Oxford's jab "
     "targets the Bundibugyo strain.",
     "AFP · RFI"),
    ("PAPUA BURNS: 17 DEAD",
     "Mobs torch homes and shops in Jayapura and Paniai; six children are "
     "among the 17 dead.",
     "AP · Guardian"),
]

GRID = [
    ("Rubio: war could spread",
     "US secretary warns NATO; Poland urges action. (Reuters)"),
    ("Kim wraps China state visit",
     "First NK state visit to Beijing since 1982; Kim, Xi pledge ties. (Reuters)"),
    ("Pope condemns church attacks",
     "Leo XIV calls settler arson on West Bank churches “racist”. (Reuters)"),
    ("Huang grilled over China chips",
     "Nvidia chief: some chips were diverted to China. (Reuters)"),
    ("Court split on AR-15 bans",
     "Justices weigh bans in a dozen states; court split. (AP)"),
    ("California storm kills two",
     "Record rain — 10 in. in Ventura County — floods freeways. (AP)"),
    ("Houthi debris injures four",
     "Intercepted missile hits a Riyadh office tower; four hurt. (Al Jazeera)"),
    ("EU boards shadow-fleet tanker",
     "Spanish commandos board flagless Soufia 1 at sea. (AP)"),
    ("El Salvador tries 563 gang chiefs",
     "Barrio 18 leaders face ~14,500 charges at CECOT. (Fox)"),
    ("Tanker hit off Hormuz",
     "Projectile strikes an LNG carrier; US drops its Iran deal push. (IBC)"),
    ("Dollar climbs, yields up",
     "US 10-year 5.08%; S&P 7,401, FTSE 10,924, Brent $92.46. (One Turn)"),
    ("Bad Bunny tops Spotify again",
     "19.5bn streams in 2026 — a record fifth year at No. 1. (Spotify)"),
    ("New Mexico sues Musk's xAI",
     "State says Grok made sexual images of real children. (NM DOJ)"),
    ("No. 1 Houston rolls 77–38",
     "Mercy Miller scores 22 in the Cougars' rout. (Reuters)"),
    ("Eisenkot nears ousting Netanyahu",
     "Coalition deals sealed with Bennett; new govt looms. (IBC)"),
    ("UN backs end to occupation",
     "Assembly votes to support ending Israel's presence in Palestine. (UN)"),
]

TICKER = [
    ("Tributes pour in for Buffett, 96; Berkshire rises.", "WSJ · CNN"),
    ("Trump: Syria may receive US military aid.", "Wire reports"),
    ("Espinosa quits the race for UN secretary-general.", "Wire reports"),
    ("Putin signs a record $609bn defence budget.", "Wire reports"),
    ("Cyprus gets the green light to join Schengen.", "EU"),
    ("China curbs exports of humanoid robots.", "One Turn"),
    ("Jeffries: shutdown talks under way as deadline nears.", "Wire"),
]


def build():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    mx = 24  # outer margin

    # --- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 76], fill=INK)
    d.text((mx, 10), "THE WORLD IN ONE DAY", font=typeface(SERIF_B, 40),
           fill=(247, 243, 232))
    d.text((mx, 54), "THURSDAY 3 DECEMBER 2026", font=typeface(SANS_B, 17),
           fill=GOLD)
    right = "27 STORIES  ·  14 REGIONS  ·  ALL TIMES UTC"
    rw = d.textlength(right, font=typeface(SANS_B, 15))
    d.text((W - mx - rw, 56), right, font=typeface(SANS_B, 15),
           fill=(200, 196, 184))

    # --- Hero -----------------------------------------------------------
    hy0, hy1 = 88, 332
    art_x0, art_x1 = mx, 372
    paint_kyiv(d, art_x0, hy0, art_x1, hy1)
    d.rectangle([art_x0, hy0, art_x1, hy1], outline=INK, width=2)
    tx = 388
    d.text((tx, hy0 + 2), "UKRAINE · WAR", font=typeface(SANS_B, 16), fill=RED)
    head = squeeze(d, HERO[0], typeface(SERIF_B, 44), W - mx - tx, 2, "hero")
    y = set_lines(d, head, tx, hy0 + 26, typeface(SERIF_B, 44), INK, 50)
    deck = squeeze(d, HERO[1], typeface(SERIF, 22), W - mx - tx, 3, "hero deck")
    y = set_lines(d, deck, tx, y + 8, typeface(SERIF, 22), (48, 48, 56), 28)
    d.text((tx, y + 8), HERO[2], font=typeface(SANS_B, 14), fill=GREY)
    d.line([mx, hy1 + 10, W - mx, hy1 + 10], fill=RULE, width=2)

    # --- Mediums --------------------------------------------------------
    my0, my1 = 354, 492
    col_w = (W - 2 * mx - 2 * 16) // 3
    for i, (title, deck_t, src) in enumerate(MEDIUMS):
        x0 = mx + i * (col_w + 16)
        x1 = x0 + col_w
        d.line([x0, my0, x1, my0], fill=RED, width=3)
        t = squeeze(d, title, typeface(SERIF_B, 24), col_w, 2, f"medium {i}")
        y = set_lines(d, t, x0, my0 + 10, typeface(SERIF_B, 24), INK, 28)
        dl = squeeze(d, deck_t, typeface(SERIF, 16), col_w, 3, f"medium deck {i}")
        y = set_lines(d, dl, x0, y + 4, typeface(SERIF, 16), (48, 48, 56), 20)
        d.text((x0, y + 3), src, font=typeface(SANS_B, 13), fill=GREY)
    d.line([mx, my1 + 8, W - mx, my1 + 8], fill=RULE, width=2)

    # --- Grid -----------------------------------------------------------
    gy0, gy1 = 510, 868
    cell_w = (W - 2 * mx - 3 * 12) // 4
    cell_h = (gy1 - gy0 - 3 * 10) // 4
    for i, (title, deck_t) in enumerate(GRID):
        r, c = divmod(i, 4)
        x0 = mx + c * (cell_w + 12)
        y0 = gy0 + r * (cell_h + 10)
        d.rectangle([x0, y0, x0 + cell_w, y0 + cell_h],
                    fill=(255, 255, 255), outline=RULE, width=1)
        pad = 9
        t = squeeze(d, title, typeface(SANS_B, 16), cell_w - 2 * pad, 2,
                    f"grid {i} title")
        y = set_lines(d, t, x0 + pad, y0 + 7, typeface(SANS_B, 16), INK, 20)
        dl = squeeze(d, deck_t, typeface(SANS, 12), cell_w - 2 * pad, 2,
                     f"grid {i} deck")
        set_lines(d, dl, x0 + pad, y + 2, typeface(SANS, 12),
                  (58, 58, 66), 15)

    # --- Ticker ---------------------------------------------------------
    ty0, ty1 = 880, 994
    d.rectangle([0, ty0, W, ty1], fill=NAVY)
    d.text((mx, ty0 + 8), "ALSO TODAY", font=typeface(SANS_B, 16), fill=GOLD)
    col_w2 = (W - 2 * mx - 24) // 2
    for i, (text, src) in enumerate(TICKER):
        col, row = divmod(i, 4)
        x0 = mx + col * (col_w2 + 24)
        y0 = ty0 + 32 + row * 20
        line = f"• {text} ({src})"
        lines = squeeze(d, line, typeface(SANS, 13), col_w2, 1, f"ticker {i}")
        set_lines(d, lines, x0, y0, typeface(SANS, 13), (232, 230, 222), 16)

    # --- Footer ---------------------------------------------------------
    d.text((mx, 1002), "Sources: BBC · Reuters · AFP · AP · CNN · WSJ · Al Jazeera · "
           "The Guardian · Fox · Bloomberg · Spotify · UN · wire reports. "
           "Drawings made in code.",
           font=typeface(SANS, 12), fill=GREY)

    page.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    if ALARMS:
        print("ALARMS:", file=sys.stderr)
        for alarm in ALARMS:
            print(f"  - {alarm}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
