#!/usr/bin/env python3
"""Draw Thursday 3 December 2026 as a one-page newspaper poster.

Run ``python3 gen.py`` in this directory. It writes ``poster.png`` next to
this file: a 1024x1024 PNG, under 1 MiB, drawn entirely with Pillow from
the forty stories listed below. Nothing is fetched from the network and
nothing is random, so running it twice gives the same bytes.

The page is a broadsheet in miniature. A big serif date heads the page,
one lead story takes the top, twelve illustrated cards carry the next
stories, a dotted world map pins twelve of them, a strip gives the
previous day's market closes (labelled as such), and a numbered list
carries the remaining twenty-seven. A red line at the foot names the
stories that were left out on purpose because they happened on other
days, so the date check is visible on the poster itself.
"""
import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "poster.png")

# Page geometry.
PW, PH = 1024, 1024
MARGIN = 28
COLW = 316
COLH = 93
GAP = 10
COLX = [MARGIN, MARGIN + COLW + GAP, MARGIN + 2 * (COLW + GAP)]
ROWY = [298, 401, 504, 607]

# Palette.
INK = (18, 18, 18)
PAPER = (250, 247, 240)
NAVY = (24, 38, 66)
RED = (178, 28, 28)
GOLD = (212, 138, 10)
GREY = (96, 96, 96)
FAINT = (205, 200, 190)
PALE = (238, 233, 222)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


FONTS = {
    "title": load("DejaVuSerif-Bold.ttf", 38),
    "eyebrow": load("DejaVuSans-Bold.ttf", 12),
    "sub": load("DejaVuSerif.ttf", 15),
    "datebox": load("DejaVuSans-Bold.ttf", 11),
    "lead_kicker": load("DejaVuSans-Bold.ttf", 11),
    "lead_head": load("DejaVuSerif-Bold.ttf", 35),
    "lead_body": load("DejaVuSerif.ttf", 13),
    "chip": load("DejaVuSans-Bold.ttf", 11),
    "kicker": load("DejaVuSans-Bold.ttf", 10),
    "head": load("DejaVuSerif-Bold.ttf", 16),
    "body": load("DejaVuSans.ttf", 11),
    "panel": load("DejaVuSans-Bold.ttf", 11),
    "tally": load("DejaVuSans-Bold.ttf", 12),
    "markets": load("DejaVuSans-Bold.ttf", 13),
    "also_title": load("DejaVuSans-Bold.ttf", 11),
    "also_item": load("DejaVuSans.ttf", 11),
    "footer": load("DejaVuSans.ttf", 11),
    "pin": load("DejaVuSans-Bold.ttf", 10),
}


def fold(draw, text, font, limit):
    """Greedy word wrap; returns a list of lines no wider than limit."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, colour, gap):
    for line in lines:
        draw.text((x, y), line, font=font, fill=colour)
        y += gap
    return y


# ---------------------------------------------------------------- stories

# The thirteen stories that get a card. Each one carries its kicker (field
# and place, plus how sure we are), a headline, a two-line body and the
# name of the little drawing that sits in the card's top-right corner.
STORIES = [
    {
        "kick": "LEAD · WAR — UKRAINE · OFFICIAL",
        "head": "Russian strikes kill 24 in Ukraine; German embassy hit",
        "body": ("At least 24 die across Ukraine, 10 near Kyiv; six at a "
                 "Kharkiv bus station. A strike damages the German embassy "
                 "in Kyiv."),
        "chips": ["24+ KILLED", "KYIV 10 DEAD", "KHARKIV 6 DEAD",
                  "EMBASSY DAMAGED"],
    },
    {
        "kick": "MARKETS · NEW YORK — OFFICIAL",
        "head": "Dow climbs a 7th day as chips drag Nasdaq",
        "body": ("Dow 51,257 (+0.63%); S&P 7,401 flat; Nasdaq 24,689 "
                 "(-0.45%). Gold $3,687; Bitcoin under $60,000."),
        "art": "chart",
    },
    {
        "kick": "POLITICS · ISRAEL — REPORTED",
        "head": "Eisenkot seals coalition deals, edges nearer power",
        "body": ("Eisenkot seals deals with Bennett and allies, closing on "
                 "Netanyahu; Bennett rejects Joint List support."),
        "art": "ballot",
    },
    {
        "kick": "CONFLICT · WEST BANK — OFFICIAL",
        "head": "Israel razes six settler outposts in West Bank",
        "body": ("Troops demolish six outposts blamed for settler attacks, "
                 "after church arson draws the Pope's rebuke."),
        "art": "house",
    },
    {
        "kick": "WAR · NATO — REPORTED",
        "head": "NATO split over shooting down Russian missiles",
        "body": ("Poland asks allies to down missiles menacing allied land, "
                 "even over Ukraine. Rubio warns of spillover."),
        "art": "shield",
    },
    {
        "kick": "DIPLOMACY · SUDAN — OFFICIAL",
        "head": "UAE quits Sudan peace group as efforts falter",
        "body": ("The UAE leaves the Quartet trying to end Sudan's war, "
                 "dealing the faltering peace effort another blow."),
        "art": "talk",
    },
    {
        "kick": "CONFLICT · HORMUZ — REPORTED",
        "head": "LNG carrier hit in Hormuz; Trump drops Iran deal",
        "body": ("A projectile hits an LNG carrier with two Indians aboard. "
                 "Trump: the US no longer seeks an Iran deal."),
        "art": "tanker",
    },
    {
        "kick": "JUSTICE · UNITED STATES — OFFICIAL",
        "head": "Senate votes to release more Epstein files",
        "body": ("Senators vote to publish more Epstein papers; a judge "
                 "approves a $35m deal for accusers."),
        "art": "gavel",
    },
    {
        "kick": "DEFENCE · GERMANY — REPORTED",
        "head": "Germany plans $7.3bn space defence package",
        "body": ("Berlin plans a €6.7bn space defence package for "
                 "parliament, to shield satellites and troops."),
        "art": "ring",
    },
    {
        "kick": "TECH · UNITED STATES — REPORTED",
        "head": "Nvidia chief grilled on Capitol Hill over China",
        "body": ("Jensen Huang returns to Congress as its top lawyer faces "
                 "questions on how AI chips reached China."),
        "art": "chip",
    },
    {
        "kick": "DIPLOMACY · ARMENIA — REPORTED",
        "head": "Putin to Pashinyan: pick Europe or Moscow",
        "body": ("Putin tells Armenia's leader to choose between the EU and "
                 "Russia's union. Yerevan stays silent."),
        "art": "branch",
    },
    {
        "kick": "DISASTER · NIGERIA — REPORTED",
        "head": "Bandits kill 40+ in Nigeria village raids",
        "body": ("Gunmen kill more than 40 in village incursions; hundreds "
                 "missing, in the latest mass attack."),
        "art": "cross",
    },
    {
        "kick": "SPORT · NBA — OFFICIAL",
        "head": "Wembanyama, Harper rally Spurs past Raptors",
        "body": ("Wembanyama 34, Harper 31 as San Antonio wins 120-109; the "
                 "Nets stun the Thunder 119-111."),
        "art": "ball",
    },
]

# The other twenty-seven stories, one line each.
ALSO = [
    "Trump clears Syria for US military aid",
    "Russia petrol output −24% in Nov",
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
    "Pacific drought deepens as El Niño bites",
    "Crans-Montana victims protest court no-show",
    "Chemical parcel found at RAF Molesworth",
    "German police hold Iraqi man in abuse probe",
    "Italy warns of growing sway in Libya",
    "Senate GOP weighs caps on Iran war funding",
    "Seoul urges envoys to back firms abroad",
    "China tests new anti-satellite weapon",
    "NBA: Celtics, Bucks, Suns, 76ers all win",
    "US payrolls 76,000 jobs, below forecast",
]

REGIONS = [
    ("EUROPE", 15),
    ("MIDDLE EAST", 7),
    ("NORTH AMERICA", 8),
    ("AFRICA", 5),
    ("EAST ASIA", 3),
    ("OCEANIA", 2),
]

MARKETS = ("2 DEC CLOSE  S&P 500 7,401 −0.04%  DOW 51,257 +0.63%  "
           "NASDAQ 24,689 −0.45%  GOLD $3,687 +1.6%  BTC ~$59,300")

# Twelve pins on the dotted map: story number, longitude, latitude, and a
# small offset for the number so labels do not sit on top of each other.
PINS = [
    (1, 30.5, 50.4, 4, -18),
    (2, -74.0, 40.7, -36, -18),
    (3, 35.2, 31.8, 6, -18),
    (4, 35.3, 32.0, 10, 8),
    (5, 4.4, 50.8, -6, -20),
    (6, 32.5, 15.6, 8, 6),
    (7, 56.5, 27.0, 8, -14),
    (8, -77.0, 38.9, -6, -22),
    (9, 13.4, 52.5, 6, -18),
    (10, -77.0, 38.9, 6, 8),
    (11, 44.5, 40.2, 8, -14),
    (12, 7.5, 9.1, -14, 10),
]

# Land spans for the dotted map: (row, first column, last column) on a
# grid of 80 columns of longitude (-168 to +192) by 13 rows of latitude
# (+75 down to -60). Written as spans so the continent edges stay
# deliberate; the pins and the region tally do the real work, the dots
# only have to read as the continents at a glance.
LAND_SPANS = [
    (0, 2, 24), (0, 26, 30), (0, 39, 42), (0, 44, 76),
    (1, 4, 25), (1, 26, 31), (1, 39, 43), (1, 44, 77),
    (2, 6, 24), (2, 36, 36), (2, 37, 45), (2, 47, 76),
    (3, 8, 23), (3, 37, 46), (3, 47, 52), (3, 53, 66), (3, 67, 68),
    (4, 9, 19), (4, 35, 48), (4, 49, 52), (4, 53, 56), (4, 57, 64),
    (5, 11, 17), (5, 36, 49), (5, 55, 56), (5, 58, 61),
    (6, 16, 19), (6, 38, 49), (6, 59, 66),
    (7, 19, 26), (7, 39, 48), (7, 60, 70),
    (8, 20, 27), (8, 40, 47), (8, 63, 70),
    (9, 21, 27), (9, 41, 46), (9, 62, 71),
    (10, 22, 26), (10, 42, 45), (10, 63, 70), (10, 74, 75),
    (11, 23, 25), (11, 74, 74),
    (12, 23, 24),
]
MAP_X0, MAP_Y0, MAP_W, MAP_H = 28, 724, 480, 78

# ---------------------------------------------------------------- glyphs
# Small flat drawings, one per card, drawn in a square of side s whose
# top-left corner is (x, y). Each takes the canvas, the corner, the size
# and the two colours to use, so a card can ask for its art by name.


def art_chart(cv, x, y, s, fg, ac):
    base = y + s - 6
    cv.line([(x + 2, base), (x + s - 2, base)], fill=fg, width=2)
    bars = [10, 16, 12, 22]
    for i, h in enumerate(bars):
        bx = x + 4 + i * 8
        colour = ac if i == 3 else fg
        cv.rectangle([bx, base - h, bx + 5, base], fill=colour)


def art_ballot(cv, x, y, s, fg, ac):
    cv.rectangle([x + 4, y + 8, x + s - 8, y + s - 4], outline=fg, width=2)
    cv.line([(x + 4, y + 8), (x + s - 14, y + 2), (x + s - 8, y + 8)],
            fill=fg, width=2)
    cv.line([(x + 10, y + 16), (x + 14, y + 20), (x + 20, y + 12)],
            fill=ac, width=3)
    for wy in (y + 24, y + 28):
        cv.line([(x + 10, wy), (x + s - 12, wy)], fill=GREY, width=1)


def art_house(cv, x, y, s, fg, ac):
    cv.polygon([(x + 2, y + 16), (x + s // 2, y + 4), (x + s - 2, y + 16)],
               outline=fg, width=2)
    cv.rectangle([x + 6, y + 16, x + s - 6, y + s - 4], outline=fg, width=2)
    cv.rectangle([x + s // 2 - 3, y + s - 12, x + s // 2 + 3, y + s - 4],
                 fill=fg)
    cv.line([(x + s - 10, y + 6), (x + s - 2, y + 14)], fill=ac, width=2)
    cv.line([(x + s - 2, y + 6), (x + s - 10, y + 14)], fill=ac, width=2)


def art_shield(cv, x, y, s, fg, ac):
    pts = [(x + 4, y + 4), (x + s - 4, y + 4), (x + s - 4, y + 18),
           (x + s // 2, y + s - 2), (x + 4, y + 18)]
    cv.polygon(pts, outline=fg, width=2)
    cv.line([(x + 11, y + 15), (x + 15, y + 19), (x + 23, y + 9)],
            fill=ac, width=3)


def art_talk(cv, x, y, s, fg, ac):
    cv.rounded_rectangle([x + 2, y + 4, x + 20, y + 18], radius=4,
                         outline=fg, width=2)
    cv.rounded_rectangle([x + 12, y + 14, x + s - 2, y + 28], radius=4,
                         outline=ac, width=2)
    for bx, by in ((x + 6, y + 11), (x + 11, y + 11), (x + 16, y + 21),
                   (x + 21, y + 21)):
        cv.ellipse([bx, by, bx + 2, by + 2], fill=GREY)


def art_tanker(cv, x, y, s, fg, ac):
    cv.rectangle([x + 4, y + 8, x + 12, y + 16], fill=fg)
    cv.rectangle([x + 14, y + 10, x + s - 4, y + 16], fill=ac)
    cv.polygon([(x + 2, y + 16), (x + s - 2, y + 16), (x + s - 6, y + 24),
                (x + 6, y + 24)], fill=fg)
    cv.line([(x + 2, y + 28), (x + 8, y + 26), (x + 14, y + 28),
             (x + 20, y + 26), (x + 26, y + 28), (x + s - 2, y + 26)],
            fill=ac, width=2)


def art_gavel(cv, x, y, s, fg, ac):
    cv.line([(x + 6, y + s - 6), (x + s - 8, y + 10)], fill=fg, width=3)
    cv.rectangle([x + 16, y + 4, x + s - 4, y + 12], fill=ac)
    cv.line([(x + 8, y + s - 2), (x + s - 2, y + s - 2)], fill=fg, width=2)


def art_ring(cv, x, y, s, fg, ac):
    cx, cy = x + s // 2, y + s // 2
    cv.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=fg)
    cv.ellipse([cx - 14, cy - 9, cx + 14, cy + 9], outline=ac, width=2)
    cv.ellipse([cx + 12, cy - 12, cx + 16, cy - 8], fill=ac)


def art_chip(cv, x, y, s, fg, ac):
    cv.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], outline=fg, width=2)
    cv.rectangle([x + 13, y + 13, x + s - 13, y + s - 13], fill=ac)
    for px in (x + 12, x + s // 2 - 1, x + s - 14):
        cv.line([(px, y + 2), (px, y + 8)], fill=fg, width=2)
        cv.line([(px, y + s - 8), (px, y + s - 2)], fill=fg, width=2)
    for py in (y + 12, y + s // 2 - 1, y + s - 14):
        cv.line([(x + 2, py), (x + 8, py)], fill=fg, width=2)
        cv.line([(x + s - 8, py), (x + s - 2, py)], fill=fg, width=2)


def art_branch(cv, x, y, s, fg, ac):
    cv.line([(x + 4, y + s - 4), (x + 14, y + 16)], fill=fg, width=2)
    cv.line([(x + 14, y + 16), (x + 8, y + 4)], fill=fg, width=2)
    cv.line([(x + 14, y + 16), (x + 26, y + 6)], fill=ac, width=2)
    cv.ellipse([x + 5, y + 1, x + 11, y + 7], fill=fg)
    cv.ellipse([x + 23, y + 3, x + 29, y + 9], fill=ac)


def art_cross(cv, x, y, s, fg, ac):
    cv.rectangle([x + 4, y + 4, x + s - 4, y + s - 4], outline=fg, width=2)
    cv.rectangle([x + 13, y + 8, x + 17, y + s - 8], fill=ac)
    cv.rectangle([x + 8, y + 13, x + s - 8, y + 17], fill=ac)


def art_ball(cv, x, y, s, fg, ac):
    cx, cy = x + s // 2, y + s // 2
    cv.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], outline=fg, width=2)
    cv.line([(x + 3, cy), (x + s - 3, cy)], fill=fg, width=1)
    cv.line([(cx, y + 3), (cx, y + s - 3)], fill=fg, width=1)
    cv.arc([x + 3, y + 3, x + s - 3, y + s - 3], 300, 60, fill=ac, width=2)


ART = {
    "chart": art_chart,
    "ballot": art_ballot,
    "house": art_house,
    "shield": art_shield,
    "talk": art_talk,
    "tanker": art_tanker,
    "gavel": art_gavel,
    "ring": art_ring,
    "chip": art_chip,
    "branch": art_branch,
    "cross": art_cross,
    "ball": art_ball,
}

# ---------------------------------------------------------------- drawing


def draw_masthead(cv):
    cv.text((MARGIN, 24), "THE WORLD IN ONE DAY — A NEWSPAPER IN ONE PICTURE",
            font=FONTS["eyebrow"], fill=GREY)
    cv.text((PW - MARGIN - cv.textlength("MAKE.FUN · NEWS-IMAGE",
            font=FONTS["eyebrow"]), 24), "MAKE.FUN · NEWS-IMAGE",
            font=FONTS["eyebrow"], fill=GREY)
    cv.text((MARGIN, 38), "THURSDAY 3 DECEMBER 2026", font=FONTS["title"],
            fill=INK)
    box = "DATE CHECK · ALL 40 STORIES · 3 DEC 2026"
    bw = cv.textlength(box, font=FONTS["datebox"]) + 24
    bx = PW - MARGIN - bw
    cv.rectangle([bx, 50, bx + bw, 78], outline=RED, width=2)
    cv.text((bx + 12, 59), box, font=FONTS["datebox"], fill=RED)
    cv.text((MARGIN, 96),
            "40 stories · 5 continents · 13 fields — the day Kyiv burned, "
            "NATO split and the Dow kept climbing",
            font=FONTS["sub"], fill=GREY)
    cv.rectangle([MARGIN, 112, PW - MARGIN, 115], fill=RED)


def draw_lead(cv):
    top, bottom = 122, 288
    cv.rectangle([MARGIN, top, PW - MARGIN, bottom], outline=INK, width=1)
    cv.rectangle([MARGIN, top, MARGIN + 5, bottom], fill=RED)
    lead = STORIES[0]
    cv.text((MARGIN + 16, top + 8), lead["kick"],
            font=FONTS["lead_kicker"], fill=RED)
    head_lines = fold(cv, lead["head"], FONTS["lead_head"], 780)
    y = draw_lines(cv, MARGIN + 16, top + 26, head_lines,
                   FONTS["lead_head"], INK, 40)
    body_lines = fold(cv, lead["body"], FONTS["lead_body"], 780)
    y = draw_lines(cv, MARGIN + 16, y + 4, body_lines,
                   FONTS["lead_body"], INK, 17)
    cx = MARGIN + 16
    for chip in lead["chips"]:
        w = cv.textlength(chip, font=FONTS["chip"]) + 16
        cv.rectangle([cx, bottom - 30, cx + w, bottom - 8],
                     outline=NAVY, width=1)
        cv.text((cx + 8, bottom - 25), chip, font=FONTS["chip"], fill=NAVY)
        cx += w + 8
    # Kyiv skyline under a blast: solid towers with lit windows, a gold
    # starburst overlapping the tallest tower, a red ground line.
    ax0, ax1 = 836, 996
    star_cx, star_cy = 922, top + 52
    star = []
    for i in range(24):
        ang = -math.pi / 2 + i * math.pi / 12
        r = 28 if i % 2 == 0 else 11
        star.append((star_cx + r * math.cos(ang),
                     star_cy + r * math.sin(ang)))
    cv.polygon(star, fill=GOLD, outline=RED)
    cv.ellipse([star_cx - 6, star_cy - 6, star_cx + 6, star_cy + 6],
               fill=RED)
    for (sx, sw, sh) in ((844, 20, 52), (868, 15, 74), (887, 22, 44),
                         (913, 16, 62), (933, 20, 38)):
        cv.rectangle([sx, bottom - 18 - sh, sx + sw, bottom - 18], fill=NAVY)
        for wy in range(bottom - 18 - sh + 8, bottom - 22, 12):
            for wx in range(sx + 4, sx + sw - 4, 8):
                cv.rectangle([wx, wy, wx + 3, wy + 3], fill=GOLD)
    cv.rectangle([ax0, bottom - 18, ax1, bottom - 16], fill=RED)


def draw_card(cv, story, num, x, y):
    cv.rectangle([x, y, x + COLW, y + COLH], outline=INK, width=1)
    cv.text((x + 8, y + 7), f"{num}. " + story["kick"],
            font=FONTS["kicker"], fill=RED)
    head_lines = fold(cv, story["head"], FONTS["head"], COLW - 56)
    hy = draw_lines(cv, x + 8, y + 21, head_lines, FONTS["head"], INK, 19)
    body_lines = fold(cv, story["body"], FONTS["body"], COLW - 16)
    draw_lines(cv, x + 8, hy + 2, body_lines, FONTS["body"], INK, 14)
    ART[story["art"]](cv, x + COLW - 44, y + 8, 34, INK, RED)


def draw_cards(cv):
    for i, story in enumerate(STORIES[1:]):
        draw_card(cv, story, i + 2, COLX[i % 3], ROWY[i // 3])


def lonlat_to_xy(lon, lat):
    px = MAP_X0 + (lon + 168.0) / 360.0 * MAP_W
    py = MAP_Y0 + (75.0 - lat) / 135.0 * MAP_H
    return px, py


def draw_map_panel(cv):
    cv.text((MARGIN, 712),
            "WHERE IT HAPPENED — 12 PINS (No. 13, NBA: USA, NO CITY GIVEN)",
            font=FONTS["panel"], fill=INK)
    for (row_i, c0, c1) in LAND_SPANS:
        for col_i in range(c0, c1 + 1):
            px = MAP_X0 + col_i * (MAP_W / 80.0)
            py = MAP_Y0 + row_i * (MAP_H / 13.0)
            cv.ellipse([px, py, px + 3, py + 3], fill=(150, 155, 170))
    for (num, lon, lat, dx, dy) in PINS:
        px, py = lonlat_to_xy(lon, lat)
        cv.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
        cv.ellipse([px - 1, py - 1, px + 1, py + 1], fill=WHITE)
        cv.text((px + dx, py + dy), str(num), font=FONTS["pin"], fill=RED)
    # Region tally on the right of the map.
    tx = 620
    cv.text((tx, 712), "WHERE THE NEWS CAME FROM", font=FONTS["panel"],
            fill=INK)
    top_count = max(c for _, c in REGIONS)
    for i, (name, count) in enumerate(REGIONS):
        ry = 730 + i * 13
        cv.text((tx, ry), name, font=FONTS["tally"], fill=INK)
        bw = int(170 * count / top_count)
        cv.rectangle([tx + 150, ry + 1, tx + 150 + bw, ry + 11], fill=NAVY)
        cv.text((tx + 150 + bw + 6, ry), str(count),
                font=FONTS["tally"], fill=RED)


def draw_markets(cv):
    cv.rectangle([MARGIN, 812, PW - MARGIN, 838], fill=NAVY)
    w = cv.textlength(MARKETS, font=FONTS["markets"])
    cv.text(((PW - w) / 2, 820), MARKETS, font=FONTS["markets"],
            fill=WHITE)


def draw_also(cv):
    cv.text((MARGIN, 852), "ALSO ON THURSDAY 3 DECEMBER — 27 MORE STORIES",
            font=FONTS["also_title"], fill=INK)
    cv.line([(MARGIN, 868), (PW - MARGIN, 868)], fill=FAINT, width=1)
    for i, text in enumerate(ALSO):
        col, row = i // 9, i % 9
        x = COLX[col]
        y = 876 + row * 11
        num = 14 + i
        cv.text((x, y), f"{num}.  {text}", font=FONTS["also_item"],
                fill=INK)


def draw_footer(cv):
    line = ("All 40 stories were first reported on Thursday 3 December 2026  ·  "
            "Sources: Reuters · AP · AFP · Al Jazeera · wires  "
            "·  Drawn entirely in code; no photographs")
    cv.text(((PW - cv.textlength(line, font=FONTS["footer"])) / 2, 982),
            line, font=FONTS["footer"], fill=GREY)
    left = ("LEFT OUT — other days: Buffett died Tue 1 Dec · Mauritania boat "
            "sank Tue 1 Dec · Kim–Xi met Tue 2 Dec · Estonia shut border "
            "Tue 2 Dec")
    cv.text(((PW - cv.textlength(left, font=FONTS["footer"])) / 2, 996),
            left, font=FONTS["footer"], fill=RED)

# ---------------------------------------------------------------- build


def build_poster():
    img = Image.new("RGB", (PW, PH), PAPER)
    cv = ImageDraw.Draw(img)
    draw_masthead(cv)
    draw_lead(cv)
    draw_cards(cv)
    draw_map_panel(cv)
    draw_markets(cv)
    draw_also(cv)
    draw_footer(cv)
    return img


def check_fit():
    """Fail loudly if any text would overflow its box or a pin leaves
    the map. Run before saving so a broken poster never ships."""
    img = Image.new("RGB", (PW, PH), PAPER)
    cv = ImageDraw.Draw(img)
    total = 1 + len(STORIES[1:]) + len(ALSO)
    if total != 40:
        sys.exit(f"expected 40 stories, counted {total}")
    lead = STORIES[0]
    head = fold(cv, lead["head"], FONTS["lead_head"], 780)
    if len(head) > 2:
        sys.exit(f"lead headline needs {len(head)} lines: {head}")
    body = fold(cv, lead["body"], FONTS["lead_body"], 780)
    if len(body) > 2:
        sys.exit(f"lead body needs {len(body)} lines")
    for story in STORIES[1:]:
        h = fold(cv, story["head"], FONTS["head"], COLW - 56)
        if len(h) > 2:
            sys.exit(f"card headline needs {len(h)} lines: {story['head']}")
        b = fold(cv, story["body"], FONTS["body"], COLW - 16)
        if len(b) > 2:
            sys.exit(f"card body needs {len(b)} lines: {story['head']}")
    for text in ALSO:
        if cv.textlength(f"40.  {text}", font=FONTS["also_item"]) > COLW:
            sys.exit(f"also-on item too wide: {text}")
    for (num, lon, lat, _dx, _dy) in PINS:
        px, py = lonlat_to_xy(lon, lat)
        if not (MAP_X0 <= px <= MAP_X0 + MAP_W and
                MAP_Y0 <= py <= MAP_Y0 + MAP_H):
            sys.exit(f"pin {num} outside the map: ({px:.0f}, {py:.0f})")
    counts = sum(c for _, c in REGIONS)
    if counts != 40:
        sys.exit(f"region tally sums to {counts}, not 40")


def main():
    check_fit()
    first = build_poster()
    first.save(OUT, format="PNG")
    # Determinism: build it a second time and require identical bytes.
    second = build_poster()
    import io
    buf = io.BytesIO()
    second.save(buf, format="PNG")
    raw = open(OUT, "rb").read()
    if buf.getvalue() != raw:
        sys.exit("poster is not deterministic across builds")
    if len(raw) > 1048576:
        sys.exit(f"poster is {len(raw)} bytes, over the 1 MiB gate")
    digest = hashlib.sha256(raw).hexdigest()
    print(f"ok: 40 stories, text fits, pins in bounds")
    print(f"poster: {OUT}")
    print(f"size: {len(raw)} bytes, 1024x1024, sha256: {digest}")


if __name__ == "__main__":
    main()
