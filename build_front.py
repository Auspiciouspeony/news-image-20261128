#!/usr/bin/env python3
"""Render the front page for Saturday 28 November 2026 world news.

One 1024x1024 JPEG: masthead, numbers strip, 3 illustrated hero stories,
10 feature cards, a stylised world map with numbered pins, 20 one-line
briefs, and a DATE CHECK footer naming 27-November stories left out.
Every story was first reported on 28 November 2026 (BBC, Reuters, AP,
Guardian, Al Jazeera, NYT, SCMP, One Turn day file).
Deterministic: no clock, no randomness, no network. Run: python3 build_front.py
Writes entry.png next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (248, 244, 233)
INK = (22, 22, 22)
MUTED = (96, 92, 82)
RED = (178, 36, 28)
NAVY = (18, 36, 60)
BLUE = (30, 80, 140)
GOLD = (198, 158, 38)
TEAL = (16, 118, 110)
CREAM = (251, 248, 239)
RULE = (182, 174, 154)
CARD = (255, 253, 247)
MAPBG = (24, 44, 70)
LAND = (94, 128, 138)

F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def put_lines(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def cut(d, text, font, max_w):
    if d.textlength(text, font=font) <= max_w:
        return text
    while text and d.textlength(text + "\u2026", font=font) > max_w:
        text = text[:-1]
    return text + "\u2026"


def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- art
def art_blast(d, x, y, w, h):
    """Dusk sky, explosion burst, schoolhouse silhouette (Kunar)."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 48, 74))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 32, 50))
    cx, cy = x + w // 2, y + h // 2 - 6
    for r, col in ((46, (232, 148, 52)), (34, (244, 190, 80)), (22, (255, 226, 140))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for ang in (20, 65, 110, 155, 200, 245, 290, 335):
        import math as _m
        x1 = cx + int(46 * _m.cos(_m.radians(ang)))
        y1 = cy + int(46 * _m.sin(_m.radians(ang)))
        x2 = cx + int(60 * _m.cos(_m.radians(ang)))
        y2 = cy + int(60 * _m.sin(_m.radians(ang)))
        d.line([(x1, y1), (x2, y2)], fill=(244, 190, 80), width=3)
    for dx, dy in ((-52, -26), (52, -30), (-58, 18), (56, 14), (0, -44)):
        d.ellipse([cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5], fill=(244, 190, 80))
    # schoolhouse
    bx, by = x + 16, y + h - 26
    d.rectangle([bx, by - 22, bx + 52, by], fill=(24, 20, 34))
    d.polygon([(bx - 4, by - 22), (bx + 26, by - 38), (bx + 56, by - 22)], fill=(24, 20, 34))
    for wx in (bx + 8, bx + 30):
        d.rectangle([wx, by - 15, wx + 12, by - 5], fill=(244, 190, 80))
    d.rectangle([x + w - 78, by - 14, x + w - 26, by], fill=(24, 20, 34))
    d.polygon([(x + w - 82, by - 14), (x + w - 52, by - 28), (x + w - 22, by - 14)],
              fill=(24, 20, 34))


def art_ballot(d, x, y, w, h):
    """Ballot box under red-yellow stripes (Spain)."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 214))
    d.rectangle([x, y, x + w, y + 26], fill=(178, 36, 28))
    d.rectangle([x, y + 26, x + w, y + 52], fill=(244, 190, 60))
    d.rectangle([x, y + 52, x + w, y + 78], fill=(178, 36, 28))
    # ballot box
    bx, by = x + w // 2 - 46, y + h - 34
    d.rectangle([bx, by - 40, bx + 92, by], fill=(30, 80, 140))
    d.rectangle([bx - 6, by - 48, bx + 98, by - 40], fill=(22, 60, 108))
    d.rectangle([bx + 38, by - 46, bx + 54, by - 42], fill=(250, 240, 214))
    # ballot paper going in
    d.polygon([(bx + 40, by - 66), (bx + 62, by - 66), (bx + 56, by - 46), (bx + 44, by - 46)],
              fill=(255, 253, 247), outline=(22, 22, 22))
    d.line([(bx + 45, by - 59), (bx + 57, by - 59)], fill=(22, 22, 22), width=2)
    d.line([(bx + 45, by - 53), (bx + 57, by - 53)], fill=(22, 22, 22), width=2)


def art_drones(d, x, y, w, h):
    """Night sky, drone dots, interception arcs (Ukraine)."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 48))
    for sx, sy in ((30, 18), (90, 34), (150, 14), (210, 30), (260, 16), (60, 52), (190, 48)):
        d.ellipse([x + sx - 2, y + sy - 2, x + sx + 2, y + sy + 2], fill=(220, 220, 200))
    # drone silhouettes with red lights
    for dx, dy in ((70, 60), (150, 44), (230, 66), (110, 84), (190, 90)):
        d.line([(x + dx - 9, y + dy), (x + dx + 9, y + dy)], fill=(200, 200, 190), width=2)
        d.line([(x + dx, y + dy - 5), (x + dx, y + dy + 5)], fill=(200, 200, 190), width=2)
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(232, 60, 44))
    # interception arcs
    d.arc([x + 10, y + 66, x + 150, y + 128], 200, 340, fill=(244, 190, 80), width=3)
    d.arc([x + 160, y + 70, x + 305, y + 132], 200, 340, fill=(244, 190, 80), width=3)
    d.ellipse([x + 74, y + 66, x + 84, y + 76], fill=(244, 190, 80))
    d.ellipse([x + 226, y + 70, x + 236, y + 80], fill=(244, 190, 80))


def icon(d, kind, x, y, s):
    """Small glyph in a coloured square for a feature card."""
    cols = {"vote": (30, 80, 140), "blast": (178, 36, 28), "ship": (16, 118, 110),
            "court": (96, 62, 120), "money": (24, 110, 60), "health": (198, 60, 90),
            "war": (120, 60, 30), "globe": (30, 80, 140)}
    c = cols.get(kind, (30, 80, 140))
    d.rectangle([x, y, x + s, y + s], fill=c)
    cx, cy = x + s // 2, y + s // 2
    if kind == "vote":
        d.rectangle([cx - 8, cy - 2, cx + 8, cy + 9], outline=(255, 255, 255), width=2)
        d.line([(cx - 5, cy + 3), (cx - 1, cy + 7), (cx + 6, cy - 4)], fill=(255, 255, 255), width=2)
    elif kind == "blast":
        for r in (3, 6, 9):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 220, 120), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 220, 120))
    elif kind == "ship":
        d.polygon([(cx - 10, cy + 2), (cx + 10, cy + 2), (cx + 6, cy + 9), (cx - 6, cy + 9)],
                  fill=(255, 255, 255))
        d.line([(cx, cy - 9), (cx, cy + 2)], fill=(255, 255, 255), width=2)
        d.polygon([(cx, cy - 9), (cx + 7, cy - 2), (cx, cy - 2)], fill=(255, 255, 255))
    elif kind == "court":
        d.line([(cx, cy - 9), (cx, cy + 9)], fill=(255, 255, 255), width=2)
        d.line([(cx - 9, cy - 5), (cx + 9, cy - 5)], fill=(255, 255, 255), width=2)
        d.arc([cx - 9, cy - 8, cx - 1, cy + 1], 0, 180, fill=(255, 255, 255), width=2)
        d.arc([cx + 1, cy - 8, cx + 9, cy + 1], 0, 180, fill=(255, 255, 255), width=2)
    elif kind == "money":
        d.text((cx - 5, cy - 9), "$", font=fnt(F_SANS_B, 16), fill=(255, 255, 255))
    elif kind == "health":
        d.rectangle([cx - 2, cy - 9, cx + 2, cy + 9], fill=(255, 255, 255))
        d.rectangle([cx - 9, cy - 2, cx + 9, cy + 2], fill=(255, 255, 255))
    elif kind == "war":
        d.polygon([(cx, cy - 10), (cx + 9, cy + 8), (cx - 9, cy + 8)], outline=(255, 255, 255), width=2)
        d.text((cx - 2, cy - 2), "!", font=fnt(F_SANS_B, 12), fill=(255, 255, 255))
    else:  # globe
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=(255, 255, 255), width=2)
        d.line([(cx - 9, cy), (cx + 9, cy)], fill=(255, 255, 255), width=2)
        d.arc([cx - 4, cy - 9, cx + 4, cy + 9], 90, 270, fill=(255, 255, 255), width=2)


# ---------------------------------------------------------------- data
HEROES = [
    {"num": 1, "kicker": "AFGHANISTAN", "art": art_blast,
     "head": "Blast beside a school in Kunar kills 10 children",
     "deck": "A mining-explosives depot blew up beside a middle school in Asadabad; about 110 hurt, most of them children."},
    {"num": 2, "kicker": "SPAIN", "art": art_ballot,
     "head": "Spain votes in a snap election as the right leads",
     "deck": "S\u00e1nchez asks voters for a progressive majority after eight years; polls put the PP and Vox ahead."},
    {"num": 3, "kicker": "UKRAINE", "art": art_drones,
     "head": "Russia says it downed 1,246 Ukrainian drones",
     "deck": "Kyiv reports nine civilians killed and offers a Black Sea ceasefire to let food exports flow."},
]

FEATURES = [
    {"num": 4, "kicker": "TAIWAN", "kind": "vote",
     "head": "KMT holds Taipei as DPP gains seats",
     "deck": "Chiang keeps Taipei; China flew 33 warplanes nearby."},
    {"num": 5, "kicker": "AUSTRALIA", "kind": "vote",
     "head": "Labor loses Victoria after 12 years",
     "deck": "Jess Wilson to be first woman to win the premiership."},
    {"num": 6, "kicker": "MYANMAR", "kind": "blast",
     "head": "Airstrike on wedding kills about 20",
     "deck": "Children among the dead, witnesses say."},
    {"num": 7, "kicker": "GULF OF OMAN", "kind": "ship",
     "head": "US disables ship in Iran blockade",
     "deck": "Hit after warnings; Iran says it downed a drone."},
    {"num": 8, "kicker": "GAZA", "kind": "war",
     "head": "Strike kills two MSF guards in Gaza City",
     "deck": "Israel confirms it; WHO condemns it."},
    {"num": 9, "kicker": "YEMEN", "kind": "war",
     "head": "Houthis and Saudis trade attacks",
     "deck": "Riyadh missile downed; Sanaa strikes wound 15."},
    {"num": 10, "kicker": "KENYA", "kind": "court",
     "head": "Cult leader guilty over 123 more deaths",
     "deck": "He told followers to fast to death in Shakahola."},
    {"num": 11, "kicker": "GERMANY", "kind": "money",
     "head": "Record \u20ac556bn budget passes, 317\u2013260",
     "deck": "\u20ac210.4bn new borrowing, 2nd-highest since WWII."},
    {"num": 12, "kicker": "EUROPE", "kind": "globe",
     "head": "EU leaders fail to agree 2028\u201334 budget",
     "deck": "Talks resume in Dec.; Ukraine loans of $64bn at issue."},
    {"num": 13, "kicker": "UGANDA", "kind": "health",
     "head": "Africa's first mRNA Ebola vaccine trial",
     "deck": "Uganda tests a Bundibugyo vaccine with Moderna."},
]

NUMBERS = [
    ("1,246", "DRONES DOWNED BY RUSSIA"),
    ("10", "KILLED BESIDE A SCHOOL"),
    ("110", "HURT IN THE KUNAR BLAST"),
    ("123", "KENYA CULT DEATHS"),
    ("\u20ac556bn", "GERMANY'S 2027 BUDGET"),
    ("$91", "BRENT CRUDE A BARREL"),
]

BRIEFS = [
    ("PERU", "Army helicopter crashes in VRAEM valley; 8 killed, 1 survivor."),
    ("CANARY ISLANDS", "At least 8 bodies found on a migrant boat."),
    ("ISRAEL", "Netanyahu offers Eisenkot first turn in rotating premiership."),
    ("FALKLANDS", "Tribunal rejects Argentina bid to halt oil drilling, 18\u20133."),
    ("UKRAINE", "Zelensky calls Trump\u2013Putin friendship \u201cstrange\u201d."),
    ("BRITAIN", "Energy bills to rise 26% in January as gas prices surge."),
    ("NORSE ATLANTIC", "Budget airline files for bankruptcy; fuel costs soar."),
    ("WALL STREET", "S&P 500 up 1.6%; Black Friday online sales $13.1bn, +11%."),
    ("OIL", "Brent near $91 as Houthi attacks tighten supply."),
    ("IRAQ", "Baghdad moves to control Kurdish oil exports and borders."),
    ("HEALTH", "WHO: measles progress stalled; US, Mexico, Bolivia lose status."),
    ("HUNGER", "UN warns hunger will deepen in 16 countries."),
    ("ALBANIA", "Student protests turn violent in Tirana; Rama told to resign."),
    ("CANADA", "Top court largely upholds Quebec religious-symbols ban."),
    ("CHINA", "Denisovan remains and unknown archaic lineage found."),
    ("UNITED STATES", "Storms leave ~700,000 without power over Thanksgiving."),
    ("BRITAIN", "Pensions department confirms cyber-attack; services offline."),
    ("EL NI\u00d1O", "Floods hit Peru and Ecuador; 34 dead, 47,000 affected."),
    ("FOOTBALL", "USWNT beat El Salvador 8\u20130, qualify for 2027 World Cup."),
    ("HOCKEY", "India beat China 3\u20131 to win Women's Asian Champions Trophy."),
]

# (number, lon, lat, dx, dy) — pins for the 13 hero/feature places
PINS = [
    (1, 70.5, 34.9, 0, 0), (2, -3.7, 40.4, -16, 10), (3, 30.5, 50.4, 0, -10),
    (4, 121.5, 25.0, 0, 0), (5, 145.0, -37.8, 0, 0), (6, 96.0, 21.0, 0, 10),
    (7, 58.0, 24.0, 0, -10), (8, 34.5, 31.5, 8, -10), (9, 46.7, 24.7, 8, 14),
    (10, 39.7, -4.05, 0, 0), (11, 13.4, 52.5, 14, -8), (12, 4.35, 50.85, -4, -14),
    (13, 32.5, 0.05, -8, 16),
]

# rough continent blobs: (lon, lat) polygons, stylised
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-76, 58), (-65, 60), (-60, 52), (-55, 47), (-65, 44), (-70, 42), (-75, 35),
     (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 26), (-105, 23), (-110, 24),
     (-115, 29), (-125, 40), (-124, 48), (-130, 55), (-150, 60), (-165, 60)],
    [(-78, 9), (-72, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-38, -15), (-41, -23), (-48, -28), (-54, -34), (-58, -39), (-65, -41),
     (-68, -50), (-70, -54), (-73, -44), (-73, -30), (-70, -18), (-77, -12),
     (-81, -6), (-80, 1), (-78, 9)],
    [(-17, 15), (-15, 27), (-10, 31), (-6, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (43, 12), (48, 11), (51, 12),
     (44, 1), (41, -4), (40, -12), (36, -18), (33, -26), (28, -33), (20, -35),
     (17, -32), (15, -27), (12, -18), (13, -10), (9, -1), (9, 4), (-8, 4),
     (-13, 8), (-17, 15)],
    [(-10, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (2, 51),
     (5, 53), (8, 54), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58),
     (28, 59), (30, 60), (30, 62), (32, 70), (40, 68), (50, 69), (60, 69),
     (68, 73), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 70), (170, 67), (178, 66), (180, 66), (170, 60),
     (162, 60), (158, 53), (150, 59), (142, 55), (140, 45), (142, 40), (140, 35),
     (135, 34), (130, 33), (127, 35), (122, 38), (120, 32), (122, 28), (120, 23),
     (115, 22), (110, 20), (109, 13), (105, 9), (104, 2), (100, 6), (98, 10),
     (95, 16), (92, 21), (89, 22), (86, 20), (83, 18), (80, 15), (77, 8),
     (75, 12), (73, 17), (70, 20), (66, 25), (62, 25), (58, 26), (56, 26),
     (52, 26), (50, 29), (48, 30), (44, 29), (40, 30), (36, 36), (30, 36),
     (27, 37), (23, 36), (22, 37), (19, 40), (16, 38), (14, 42), (12, 44),
     (8, 44), (3, 42), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (114, -22)],
    [(167, -46), (170, -43), (174, -41), (178, -38), (175, -40), (172, -43),
     (168, -46), (166, -46)],
]


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    f_title = fnt(F_SERIF_B, 44)
    title = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(title, font=f_title)) / 2, 8), title, font=f_title, fill=INK)
    f_sub = fnt(F_SANS_B, 15)
    sub = "SATURDAY, 28 NOVEMBER 2026  \u00b7  33 STORIES  \u00b7  ONE IMAGE"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 60), sub, font=f_sub, fill=RED)
    d.line([(24, 86), (1000, 86)], fill=INK, width=2)
    d.line([(24, 90), (1000, 90)], fill=INK, width=1)

    # ---- numbers strip
    f_num = fnt(F_SANS_B, 25)
    f_lab = fnt(F_SANS, 10)
    y0, y1 = 96, 150
    cell_w = 976 / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 24 + i * cell_w
        d.text((x + 8, y0), num, font=f_num, fill=BLUE)
        put_lines(d, x + 8, y0 + 30, wrap(d, lab, f_lab, cell_w - 14), f_lab, MUTED, 12)
        if i:
            d.line([(x, y0 + 2), (x, y1 - 2)], fill=RULE, width=1)
    d.line([(24, y1), (1000, y1)], fill=RULE, width=1)

    # ---- heroes
    f_kick = fnt(F_SANS_B, 11)
    f_hhead = fnt(F_SERIF_B, 19)
    f_hdeck = fnt(F_SANS, 12)
    hy, hh = 158, 234
    hw = 318
    for i, st in enumerate(HEROES):
        x = 24 + i * (hw + 11)
        rrect(d, [x, hy, x + hw, hy + hh], 6, fill=CARD, outline=RULE, width=1)
        st["art"](d, x + 1, hy + 1, hw - 2, 104)
        d.text((x + 12, hy + 112), f"{st['num']} \u00b7 {st['kicker']}", font=f_kick, fill=RED)
        y = hy + 130
        y = put_lines(d, x + 12, y, wrap(d, st["head"], f_hhead, hw - 24), f_hhead, INK, 23)
        put_lines(d, x + 12, y + 4, wrap(d, st["deck"], f_hdeck, hw - 24)[:3], f_hdeck, MUTED, 15)

    # ---- features: 2 rows x 5
    f_fkick = fnt(F_SANS_B, 9)
    f_fhead = fnt(F_SANS_B, 13)
    f_fdeck = fnt(F_SANS, 11)
    fw, fh = 188, 112
    for i, st in enumerate(FEATURES):
        row, col = divmod(i, 5)
        x = 24 + col * (fw + 9)
        y = 400 + row * (fh + 12)
        rrect(d, [x, y, x + fw, y + fh], 5, fill=CARD, outline=RULE, width=1)
        icon(d, st["kind"], x + 10, y + 10, 28)
        d.text((x + 46, y + 11), f"{st['num']} \u00b7 {st['kicker']}", font=f_fkick, fill=RED)
        put_lines(d, x + 10, y + 44, wrap(d, st["head"], f_fhead, fw - 20)[:2], f_fhead, INK, 16)
        put_lines(d, x + 10, y + 78, wrap(d, st["deck"], f_fdeck, fw - 20)[:2], f_fdeck, MUTED, 13)

    # ---- map
    my, mh = 644, 148
    d.rectangle([24, my, 1000, my + mh], fill=MAPBG)
    f_mapt = fnt(F_SANS_B, 11)
    d.text((34, my + 8), "WHERE IT HAPPENED \u2014 13 PLACES, ONE DAY", font=f_mapt, fill=GOLD)
    mx0, mx1, my0, my1 = 34, 990, my + 30, my + mh - 8

    def project(lon, lat):
        px = mx0 + (lon + 170) / 360 * (mx1 - mx0)
        py = my0 + (85 - lat) / 145 * (my1 - my0)
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in poly], fill=LAND)
    f_pin = fnt(F_SANS_B, 10)
    for num, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat)
        px += dx
        py += dy
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=f_pin)
        d.text((px - tw / 2, py - 7), str(num), font=f_pin, fill=(255, 255, 255))

    # ---- briefs
    f_bt = fnt(F_SANS_B, 11)
    f_b = fnt(F_SANS, 11)
    f_bb = fnt(F_SANS_B, 11)
    by = 800
    d.text((24, by), "THE REST OF THE DAY \u2014 IN BRIEF", font=f_bt, fill=INK)
    d.line([(24, by + 16), (1000, by + 16)], fill=RULE, width=1)
    for i, (place, text) in enumerate(BRIEFS):
        col, row = divmod(i, 10)
        x = 24 + col * 500
        y = by + 24 + row * 15
        d.text((x, y), "\u2022", font=f_b, fill=RED)
        px = x + 12
        pw = d.textlength(place + " \u2014 ", font=f_bb)
        d.text((px, y), place + " \u2014 ", font=f_bb, fill=INK)
        line = cut(d, text, f_b, 476 - 12 - pw)
        d.text((px + pw, y), line, font=f_b, fill=INK)

    # ---- footer: date check + sources
    fy = 972
    d.line([(24, fy), (1000, fy)], fill=INK, width=1)
    f_ft = fnt(F_SANS_B, 10)
    f_f = fnt(F_SANS, 10)
    d.text((24, fy + 7), "DATE CHECK \u2014 NOT 28 NOVEMBER, LEFT OUT:", font=f_ft, fill=RED)
    left = ("UK migration lowest since 1997 \u00b7 SpaceX shares for US children \u00b7 "
            "Depardieu trial \u00b7 Ibiza tanker \u00b7 Trump GDP 4.3% \u00b7 Gukesh\u2013Sindarov draw (all 27 Nov).")
    d.text((24, fy + 21), left, font=f_f, fill=MUTED)
    src = "Sources: BBC \u00b7 Reuters \u00b7 AP \u00b7 The Guardian \u00b7 Al Jazeera \u00b7 NYT \u00b7 SCMP \u2014 every story first reported 28 Nov 2026."
    d.text((24, fy + 35), src, font=f_f, fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "JPEG", quality=88, optimize=True)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    build()
