#!/usr/bin/env python3
"""Generate the news-image-20261203 v2 poster: Thursday 3 December 2026.

Sixty stories, every one first reported on Thursday 3 December 2026
(or a Dec 3 roundup of Wednesday-night sport, flagged as such in the
DATE CHECK). Pure Pillow drawing: no photographs, no downloaded art.

Layout (1024x1024, computed top to bottom, asserted to fit):
  header -> lead band -> 14 featured cards (2 cols x 7) ->
  dotted world map with 12 pins -> region tally -> markets strip ->
  numbered also-on list (45 items, 2 cols) -> DATE CHECK footer.

Determinism: build_poster() is a pure function of the data below.
main.py builds it twice and refuses to save unless both PNGs are
byte-identical.
"""

import io
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 26
PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
RED = (178, 38, 30)
BLUE = (31, 78, 121)
CARD_BG = (255, 255, 255)
CARD_LINE = (210, 204, 190)
MAP_DOT = (120, 130, 145)
PIN = (178, 38, 30)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def _load_font(path, size):
    if not os.path.exists(path):
        raise FileNotFoundError(
            "required font missing: %s (install DejaVu Sans)" % path
        )
    return ImageFont.truetype(path, size)


def fonts():
    return {
        "kicker": _load_font(FONT_BOLD, 11),
        "title": _load_font(FONT_BOLD, 30),
        "subtitle": _load_font(FONT_REG, 13),
        "lead": _load_font(FONT_BOLD, 21),
        "lead_sub": _load_font(FONT_REG, 12),
        "card": _load_font(FONT_BOLD, 12),
        "map_label": _load_font(FONT_BOLD, 11),
        "tally": _load_font(FONT_BOLD, 12),
        "markets": _load_font(FONT_REG, 12),
        "also_head": _load_font(FONT_BOLD, 13),
        "also": _load_font(FONT_REG, 10),
        "also_num": _load_font(FONT_BOLD, 10),
        "check": _load_font(FONT_BOLD, 10),
    }


# ---------------------------------------------------------------- data ---

LEAD = "Russian strikes kill 25 in Ukraine; Kyiv mall hit, German embassy damaged"
LEAD_SUB = ("Third straight day of daytime strikes on the capital: a shopping "
            "centre roof hit in Obolon, six killed and 53 hurt around Kyiv.")

# (glyph, headline) -- featured cards 2..15
FEATURED = [
    ("chart",  "Dow's seven-day run ends as Nasdaq climbs"),
    ("shield", "NSA warns AI endangers encryption; cyber stocks jump"),
    ("scale",  "Supreme Court weighs AR-15 bans; justices skeptical"),
    ("people", "Eisenkot seals coalition deals, edges nearer power"),
    ("flag",   "Israel razes six settler outposts in West Bank"),
    ("rocket", "NATO split over shooting down Russian missiles"),
    ("globe",  "UAE quits Sudan peace group as efforts falter"),
    ("ship",   "LNG carrier hit in Hormuz; Trump drops Iran deal"),
    ("doc",    "Senate votes to release more Epstein files"),
    ("orbit",  "Germany plans $7.3bn space defence package"),
    ("chip",   "Nvidia chief grilled on Capitol Hill over China"),
    ("globe",  "Putin to Pashinyan: pick Europe or Moscow"),
    ("flame",  "Bandits kill 40+ in Nigeria village raids"),
    ("ball",   "Wembanyama, Harper rally Spurs past Raptors"),
]

# also-on stories 16..60 (v1's 27 kept, then 18 late-day additions)
ALSO_ON = [
    "Trump clears Syria for US military aid",
    "Russia petrol output -24% in Nov",
    "Latvia keeps Russia border open, tightens checks",
    "Estonia probes second attack on drone maker",
    "Saudi defences down Houthi drones near Riyadh",
    "Senegal asks TikTok to drop migrant-boat clips",
    "Nobel Peace Prize body chief loses new term",
    "Hezbollah backers protest in Beirut 2nd night",
    "Russia summons envoys over Benghazi ship claim",
    "New Mexico sues Musk/xAI over Grok content",
    "Papua riots toll rises to 10",
    "France searches Sarkozy office in Cup probe",
    "Swiss court jails ex-Belarus officer",
    "EU clears Cyprus to join Schengen",
    "China rejects UK criticism in embassy row",
    "Rain wrecks 20,000 Gaza shelters",
    "An-26 crashes in eastern Libya",
    "Pacific drought deepens as El Nino bites",
    "Crans-Montana victims protest court no-show",
    "Chemical parcel found at RAF Molesworth",
    "German police hold Iraqi man in abuse probe",
    "Italy warns of growing sway in Libya",
    "Senate GOP weighs caps on Iran war funding",
    "Seoul urges envoys to back firms abroad",
    "China tests new anti-satellite weapon",
    "NBA: Doncic triple-double lifts Lakers; Celtics, Bucks, Suns, 76ers win",
    "US payrolls 76,000 jobs, below forecast",
    "Houthi strike kills Syria navy chief in Saudi",
    "Gaza force: 500 troops in 60 days from Rafah",
    "China unveils light single-engine stealth fighter",
    "Nepal declares 3,915 flood missing dead",
    "India expands parliament, redraws map",
    "November heat record: +2.05C above preindustrial",
    "UK plans ransom-payment ban for hospitals, schools",
    "NASA's Europa Clipper slingshots past Earth",
    "Perplexity catches autonomous AI hacker",
    "Denmark, France sign nuclear deterrence pact",
    "Ethiopia votes to switch to presidential system",
    "Indonesia finds rare earths worth over $200bn",
    "Trump calls Schumer to congratulate him",
    "Gonzalez returns from exile after two years",
    "DeepSeek sets limits on open-source models",
    "Billionaires pass 3,000; wealth nears $20tn",
    "UCL: Liverpool and Barca win; Roma hold PSG 2-2",
    "Lamine Yamal ruled out for rest of year",
]

# (region, count) -- must sum to 60
REGIONS = [
    ("EUROPE", 19), ("NORTH AMERICA", 13), ("MIDDLE EAST", 9),
    ("AFRICA", 6), ("EAST ASIA", 5), ("SOUTH & SE ASIA", 3),
    ("OCEANIA", 2), ("LATIN AMERICA", 1), ("GLOBAL", 2),
]

MARKETS = ("MARKETS (Thu close):  S&P 7,405.98 +0.06%   |   Dow 51,156.87 -0.20%   |   "
           "Nasdaq 24,773.02 +0.34%   |   Russell 2,778.70 -0.09%   |   "
           "Bitcoin lowest since mid-2024")

# (lat, lon) pins on the map
PINS = [
    (50.45, 30.52),    # Kyiv
    (38.90, -77.04),   # Washington
    (51.50, -0.13),    # London
    (48.85, 2.35),     # Paris
    (24.71, 46.68),    # Riyadh
    (31.30, 34.25),    # Rafah / Gaza
    (39.90, 116.40),   # Beijing
    (28.60, 77.20),    # New Delhi
    (27.70, 85.30),    # Kathmandu
    (-6.20, 106.85),   # Jakarta
    (9.00, 38.75),     # Addis Ababa
    (10.50, -66.90),   # Caracas
]

DATE_CHECK = ("DATE CHECK - LEFT OUT (not 3 Dec news): Buffett died Tue 1 Dec  |  "
              "Mauritania boat sank Tue 1 Dec  |  Kim-Xi met Tue 2 Dec  |  "
              "Estonia shut its border Tue 2 Dec  |  UCL & NBA lines are the "
              "Dec 3 roundups of Wed-night games.")

# Coarse land mask: (lat_min, lat_max, lon_min, lon_max) boxes.
LAND = [
    (25, 72, -168, -55),    # North America
    (12, 25, -105, -80),    # Central America
    (60, 84, -58, -20),     # Greenland
    (-56, 12, -80, -35),    # South America
    (36, 70, -11, 40),      # Europe
    (-35, 37, -18, 52),     # Africa
    (35, 77, 40, 180),      # North & Central Asia
    (8, 35, 60, 100),       # South Asia
    (-5, 28, 95, 128),      # SE Asia
    (-11, 7, 95, 141),      # Indonesia / New Guinea
    (-39, -11, 113, 154),   # Australia
    (-47, -34, 166, 178),   # New Zealand
    (31, 46, 129, 146),     # Japan
]


def on_land(lat, lon):
    for la0, la1, lo0, lo1 in LAND:
        if la0 <= lat <= la1 and lo0 <= lon <= lo1:
            return True
    return False


# -------------------------------------------------------------- helpers ---

def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, path, size, max_w, floor=8):
    """Largest font size (down to floor) that fits text on one line."""
    size = int(size)
    while size > floor:
        font = _load_font(path, size)
        if draw.textlength(text, font=font) <= max_w:
            return font
        size -= 1
    return _load_font(path, floor)


def draw_glyph(draw, kind, x, y, s, color):
    """Small geometric pictogram inside a s x s box at (x, y)."""
    cx, cy = x + s // 2, y + s // 2
    if kind == "chart":
        for bx, bh in ((0, 14), (9, 9), (18, 4)):
            draw.rectangle([x + bx, y + s - 6 - bh, x + bx + 6, y + s - 6],
                           fill=color)
    elif kind == "shield":
        draw.polygon([(cx, y + 2), (x + s - 3, y + 7), (x + s - 3, y + 16),
                      (cx, y + s - 2), (x + 3, y + 16), (x + 3, y + 7)],
                     outline=color, width=2)
        draw.line([(cx - 5, cy), (cx + 5, cy)], fill=color, width=2)
    elif kind == "scale":
        draw.line([(cx, y + 3), (cx, y + s - 4)], fill=color, width=2)
        draw.line([(x + 4, y + 8), (x + s - 4, y + 8)], fill=color, width=2)
        draw.polygon([(x + 1, y + 8), (x + 7, y + 8), (x + 4, y + 15)],
                     outline=color)
        draw.polygon([(x + s - 7, y + 8), (x + s - 1, y + 8),
                      (x + s - 4, y + 15)], outline=color)
    elif kind == "people":
        draw.ellipse([x + 4, y + 4, x + 12, y + 12], outline=color, width=2)
        draw.ellipse([x + 17, y + 4, x + 25, y + 12], outline=color, width=2)
        draw.arc([x + 2, y + 13, x + 14, y + s - 2], 180, 360, fill=color,
                 width=2)
        draw.arc([x + 15, y + 13, x + 27, y + s - 2], 180, 360, fill=color,
                 width=2)
    elif kind == "flag":
        draw.line([(x + 5, y + 2), (x + 5, y + s - 2)], fill=color, width=2)
        draw.polygon([(x + 5, y + 3), (x + s - 3, y + 8), (x + 5, y + 13)],
                     fill=color)
    elif kind == "rocket":
        draw.polygon([(cx, y + 2), (x + s - 6, y + 16), (cx, y + 13),
                      (x + 6, y + 16)], fill=color)
        draw.polygon([(x + 6, y + 16), (x + 2, y + s - 3), (x + 10, y + 20)],
                     fill=color)
        draw.polygon([(x + s - 6, y + 16), (x + s - 2, y + s - 3),
                      (x + s - 10, y + 20)], fill=color)
    elif kind == "globe":
        draw.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], outline=color,
                     width=2)
        draw.ellipse([cx - 5, y + 3, cx + 5, y + s - 3], outline=color)
        draw.line([(x + 3, cy), (x + s - 3, cy)], fill=color)
    elif kind == "ship":
        draw.polygon([(x + 3, y + 18), (x + s - 3, y + 18),
                      (x + s - 7, y + s - 4), (x + 7, y + s - 4)],
                     fill=color)
        draw.line([(cx, y + 3), (cx, y + 18)], fill=color, width=2)
        draw.polygon([(cx, y + 4), (cx + 9, y + 12), (cx, y + 12)],
                     fill=color)
    elif kind == "doc":
        draw.rectangle([x + 6, y + 3, x + s - 6, y + s - 3], outline=color,
                       width=2)
        for ly in (9, 14, 19):
            draw.line([(x + 10, y + ly), (x + s - 10, y + ly)], fill=color,
                      width=2)
    elif kind == "orbit":
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=color)
        draw.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=color,
                     width=2)
        draw.ellipse([x + s - 9, y + 2, x + s - 3, y + 8], fill=color)
    elif kind == "chip":
        draw.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], outline=color,
                       width=2)
        for px in (11, 15, 19):
            draw.line([(x + px, y + 2), (x + px, y + 8)], fill=color, width=2)
            draw.line([(x + px, y + s - 8), (x + px, y + s - 2)], fill=color,
                      width=2)
            draw.line([(x + 2, y + px), (x + 8, y + px)], fill=color, width=2)
            draw.line([(x + s - 8, y + px), (x + s - 2, y + px)], fill=color,
                      width=2)
    elif kind == "flame":
        draw.polygon([(cx, y + 2), (x + s - 4, y + 14), (x + s - 6, y + s - 3),
                      (x + 6, y + s - 3), (x + 4, y + 14)], fill=color)
    elif kind == "ball":
        draw.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], outline=color,
                     width=2)
        draw.line([(x + 3, cy), (x + s - 3, cy)], fill=color)
        draw.arc([x + 3, y + 3, x + s - 3, y + s - 3], 300, 60, fill=color,
                 width=2)
    else:
        draw.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], fill=color)


# -------------------------------------------------------------- poster ---

def build_poster():
    if not (len(FEATURED) == 14 and len(ALSO_ON) == 45):
        raise ValueError("story lists must hold 14 featured + 45 also-on")
    if sum(c for _, c in REGIONS) != 60:
        raise ValueError("region tally must sum to 60")
    f = fonts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    y = 20

    # ---- header
    d.text((x0, y), "MAKE.FUN  ·  NEWS-IMAGE  ·  $100 IN USDC  ·  FREE ENTRY",
           font=f["kicker"], fill=RED)
    y += 18
    d.text((x0, y), "THURSDAY 3 DECEMBER 2026", font=f["title"], fill=INK)
    y += 40
    d.text((x0, y), "The world in one picture \u2014 60 stories, every one first "
           "reported today.", font=f["subtitle"], fill=MUTED)
    y += 22
    d.line([(x0, y), (x1, y)], fill=INK, width=2)
    y += 10

    # ---- lead band
    d.rectangle([x0, y, x0 + 6, y + 62], fill=RED)
    lead_lines = wrap(d, LEAD, f["lead"], x1 - x0 - 18)
    if len(lead_lines) > 2:
        raise ValueError("lead headline overflows two lines")
    ly = y + 2
    for line in lead_lines:
        d.text((x0 + 16, ly), line, font=f["lead"], fill=INK)
        ly += 24
    d.text((x0 + 16, ly + 1), LEAD_SUB, font=f["lead_sub"], fill=MUTED)
    y += 72
    d.line([(x0, y), (x1, y)], fill=CARD_LINE, width=1)
    y += 8

    # ---- featured grid: 2 cols x 7 rows
    col_w = (x1 - x0 - 14) // 2
    card_h, card_gap = 39, 5
    for i, (glyph, title) in enumerate(FEATURED):
        row, col = divmod(i, 2)
        cx = x0 + col * (col_w + 14)
        cy = y + row * (card_h + card_gap)
        d.rectangle([cx, cy, cx + col_w, cy + card_h], fill=CARD_BG,
                    outline=CARD_LINE, width=1)
        d.rectangle([cx, cy, cx + 4, cy + card_h], fill=BLUE)
        draw_glyph(d, glyph, cx + 12, cy + 5, 28, BLUE)
        num = "%d." % (i + 2)
        d.text((cx + 46, cy + 4), num, font=f["also_num"], fill=RED)
        num_w = d.textlength(num + " ", font=f["also_num"])
        text_w = col_w - 46 - int(num_w) - 10
        lines = wrap(d, title, f["card"], text_w)
        if len(lines) > 2:
            raise ValueError("featured card overflows: %r" % title)
        ty = cy + 4
        for line in lines:
            d.text((cx + 46 + int(num_w), ty), line, font=f["card"],
                   fill=INK)
            ty += 15
    y += 7 * card_h + 6 * card_gap + 8

    # ---- dotted world map with pins
    map_x0, map_y0 = x0, y
    map_w, map_h = x1 - x0, 114
    d.text((map_x0, map_y0), "WHERE THE NEWS CAME FROM \u2014 12 PINS",
           font=f["map_label"], fill=INK)
    map_y0 += 16
    map_h -= 16
    lat_top, lat_bot = 85.0, -60.0

    def project(lat, lon):
        px = map_x0 + (lon + 180.0) / 360.0 * map_w
        py = map_y0 + (lat_top - lat) / (lat_top - lat_bot) * map_h
        return px, py

    step = 7
    gy = map_y0
    while gy < map_y0 + map_h:
        lat = lat_top - (gy - map_y0) / map_h * (lat_top - lat_bot)
        gx = map_x0
        while gx < map_x0 + map_w:
            lon = (gx - map_x0) / map_w * 360.0 - 180.0
            if on_land(lat, lon):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=MAP_DOT)
            gx += step
        gy += step
    for lat, lon in PINS:
        px, py = project(lat, lon)
        if not (map_x0 <= px <= map_x0 + map_w
                and map_y0 <= py <= map_y0 + map_h):
            raise ValueError("pin (%s, %s) falls outside the map" % (lat, lon))
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=PIN)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
    y = map_y0 + map_h + 8

    # ---- region tally
    tally = "   ".join("%s %d" % (name, n) for name, n in REGIONS)
    tally_font = fit_font(d, tally, FONT_BOLD, 12, x1 - x0)
    d.text((x0, y), tally, font=tally_font, fill=BLUE)
    y += 20

    # ---- markets strip
    d.rectangle([x0, y, x1, y + 24], fill=(235, 230, 218))
    markets_font = fit_font(d, MARKETS, FONT_REG, 12, x1 - x0 - 16)
    d.text((x0 + 8, y + 5), MARKETS, font=markets_font, fill=INK)
    y += 32

    # ---- also-on list, 2 columns
    d.text((x0, y), "ALSO ON THURSDAY \u2014 45 MORE STORIES",
           font=f["also_head"], fill=INK)
    y += 20
    per_col = 23
    col_w = (x1 - x0 - 20) // 2
    row_h = 12
    for idx, story in enumerate(ALSO_ON):
        col = 0 if idx < per_col else 1
        row = idx if col == 0 else idx - per_col
        ax = x0 + col * (col_w + 20)
        ay = y + row * row_h
        label = "%d." % (idx + 16)
        d.text((ax, ay), label, font=f["also_num"], fill=RED)
        lw = d.textlength(label + " ", font=f["also_num"])
        item_font = fit_font(d, story, FONT_REG, 10, col_w - int(lw) - 2)
        d.text((ax + int(lw), ay), story, font=item_font, fill=INK)
    y += per_col * row_h + 6

    # ---- date check footer
    d.line([(x0, y), (x1, y)], fill=RED, width=2)
    y += 6
    check_lines = wrap(d, DATE_CHECK, f["check"], x1 - x0)
    if len(check_lines) > 2:
        raise ValueError("date check overflows two lines")
    for line in check_lines:
        d.text((x0, y), line, font=f["check"], fill=RED)
        y += 13
    if y > H - 14:
        raise ValueError("poster overflows the canvas: bottom y=%d" % y)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def main():
    first = build_poster()
    second = build_poster()
    if first != second:
        raise RuntimeError("non-deterministic build: two runs differ")
    with open("poster.png", "wb") as fh:
        fh.write(first)
    digest = hashlib.sha256(first).hexdigest()
    print("poster.png %d bytes sha256=%s" % (len(first), digest))
    print("stories: 1 lead + 14 featured + 45 also-on = 60")


if __name__ == "__main__":
    main()
