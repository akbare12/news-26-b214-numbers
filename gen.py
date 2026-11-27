#!/usr/bin/env python3
"""Render the news-image-20261126 front page for b214 (Trio A, genre: newspaper).
Fresh build from the coordinator brief + KANON-20261126. 1024x1024, < 1 MiB.
Deterministic: no randomness, no network, no time. Run: python3 gen.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"

NAVY = (16, 32, 64)
RED = (178, 34, 34)
GOLD = (176, 132, 40)
CREAM = (250, 246, 236)
PAPER = (255, 252, 245)
INK = (24, 24, 24)
GREY = (90, 90, 90)
LINE = (120, 110, 95)
TAN = (216, 192, 143)
TAN_D = (190, 160, 105)
SEA = (222, 232, 238)

_cache = {}


def F(path, size):
    k = (path, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(path, size)
    return _cache[k]


def text_w(s, font):
    return font.getlength(s)


def wrap(s, font, width):
    """Greedy wrap; returns list of lines, each fits width."""
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, font, fill, lh, align="left", width=None):
    for ln in lines:
        xx = x
        if align == "center" and width is not None:
            xx = x + (width - text_w(ln, font)) / 2
        d.text((xx, y), ln, font=font, fill=fill)
        y += lh
    return y


def fit_text(s, font, width):
    """Shorten with ellipsis until it fits; assert no silent truncation of facts."""
    if text_w(s, font) <= width:
        return s
    while len(s) > 4 and text_w(s[:-1] + "...", font) > width:
        s = s[:-1]
    return s[:-1] + "..."


def pip(x, y, poly):
    """Point-in-polygon (ray casting)."""
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


# ---------------- LAND POLYGONS (lon, lat) — simplified but recognisable ----------------
N_AMERICA = [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 68), (-100, 69),
             (-90, 68), (-82, 66), (-78, 71), (-70, 62), (-60, 55), (-55, 52), (-60, 47),
             (-65, 44), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 21),
             (-94, 19), (-97, 16), (-92, 15), (-87, 13), (-83, 9), (-79, 9), (-83, 11),
             (-90, 14), (-97, 16), (-104, 20), (-110, 23), (-114, 29), (-120, 34),
             (-124, 42), (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-162, 60)]
GREENLAND = [(-45, 60), (-32, 68), (-22, 70), (-28, 76), (-45, 77), (-58, 74), (-55, 68), (-52, 64)]
S_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23),
             (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-66, -55), (-68, -50),
             (-62, -41), (-57, -38), (-52, -33), (-48, -28), (-41, -23), (-35, -8),
             (-35, -5), (-43, -3), (-50, 0), (-55, 5), (-60, 8), (-70, 11), (-77, 7)]
AFRICA = [(-17, 15), (-17, 21), (-10, 29), (-5, 35), (0, 36), (10, 37), (20, 32),
          (30, 31), (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11),
          (51, 12), (44, 5), (40, -2), (40, -8), (36, -18), (32, -26), (28, -33),
          (20, -35), (16, -28), (12, -18), (13, -10), (9, -1), (9, 4), (4, 6),
          (-8, 5), (-13, 8)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 50)]
EUROPE = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 51), (7, 54),
          (8, 57), (10, 59), (6, 60), (5, 62), (10, 64), (13, 66), (18, 69), (24, 71),
          (30, 70), (32, 68), (35, 66), (40, 66), (44, 64), (47, 60), (44, 56),
          (40, 53), (36, 50), (33, 47), (30, 46), (28, 45), (24, 42), (22, 40),
          (23, 37), (26, 38), (23, 36), (19, 40), (15, 38), (12, 44), (8, 44),
          (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37)]
ASIA = [(30, 36), (36, 36), (34, 33), (33, 29), (35, 28), (39, 21), (43, 12), (45, 12),
        (48, 14), (52, 15), (55, 17), (58, 20), (59, 22), (57, 24), (55, 26), (52, 26),
        (50, 29), (48, 30), (52, 30), (54, 28), (56, 27), (58, 25), (61, 25), (62, 25),
        (66, 25), (67, 24), (70, 23), (72, 20), (75, 18), (77, 15), (77, 8), (80, 7),
        (80, 13), (85, 19), (88, 22), (91, 22), (93, 18), (94, 16), (97, 15), (98, 10),
        (100, 8), (101, 6), (103, 2), (104, 1), (105, 8), (107, 11), (109, 13),
        (108, 18), (106, 20), (105, 23), (108, 21), (110, 20), (112, 22), (114, 22),
        (116, 23), (118, 25), (120, 28), (121, 32), (120, 36), (122, 38), (124, 40),
        (127, 40), (129, 42), (130, 44), (132, 43), (135, 44), (137, 46), (140, 48),
        (141, 50), (142, 53), (140, 57), (142, 59), (142, 62), (140, 66), (137, 70),
        (132, 71), (128, 71), (122, 73), (116, 73), (110, 74), (104, 77), (100, 76),
        (95, 76), (90, 75), (85, 74), (80, 73), (75, 72), (70, 72), (66, 70),
        (62, 69), (58, 69), (54, 68), (50, 68), (46, 68), (42, 67), (38, 66),
        (35, 65), (32, 64), (30, 62), (28, 58), (30, 55), (32, 50), (34, 46),
        (36, 42), (38, 40), (36, 38)]
MUSANDAM = [(55, 26.5), (57, 26.5), (57, 25.5), (55.5, 25.8)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -5), (100, -1), (97, 3)]
JAVA = [(105, -5.5), (108, -6.5), (111, -6.5), (114, -7.5), (114, -8.8), (110, -7.8),
        (106, -6.8)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -2), (114, -3), (110, -2)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
              (142, -8), (137, -6), (132, -3)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
             (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
             (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
             (137, -12), (135, -15), (132, -11), (130, -13), (126, -14), (122, -17),
             (118, -20)]
LAND = [N_AMERICA, GREENLAND, S_AMERICA, AFRICA, UK, EUROPE, ASIA, MUSANDAM,
        SUMATRA, JAVA, BORNEO, NEW_GUINEA, AUSTRALIA]


def on_land(lon, lat):
    return any(pip(lon, lat, p) for p in LAND)

# ---------------- CONTENT — all 26 Nov 2026, sources are real outlets ----------------
STRIP = [("$83.32", "WTI"), ("113", "DRONES"), ("77,000", "UK MIGRATION"),
         ("60 mph", "WINDS"), ("$149.30", "NVIDIA"), ("9", "GAZA DEAD")]

REGIONS = [("EUROPE", 12, (44, 78, 120)), ("AMERICAS", 7, (178, 90, 60)),
           ("MIDDLE EAST", 6, (178, 34, 34)), ("ASIA", 4, (90, 140, 90)),
           ("GLOBAL", 5, (120, 90, 160)), ("OCEANIA", 3, (40, 140, 170)),
           ("AFRICA", 1, (200, 150, 40))]

UTC_ITEMS = [("07:45", "Bangkok depot blast"), ("07:50", "Norse suspends flights"),
             ("09:30", "UK migration release"), ("15:00", "NYC wind warning"),
             ("16:00", "Spain vote explainer")]

HEROES = [
    dict(num=1, tag="NEW YORK", badge="[C]", kind="balloon",
         head="MACY'S 100TH PARADE GROUNDED BY STORM",
         deck="Thanksgiving parade postponed for the first time ever over weather; "
              "rescheduled for Saturday 28 Nov, 08:30 ET.",
         why="America's most iconic Thanksgiving parade moves to Saturday; "
             "balloon rules face a rethink.",
         stat="100TH EDITION  ·  GUSTS 60 MPH", src="Reuters"),
    dict(num=2, tag="STRAIT OF HORMUZ", badge="[CL]", kind="tanker",
         head="IRGC CLAIMS TWO TANKERS HIT MINES IN HORMUZ",
         deck="IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel "
              "supertanker among them. Claim unverified.",
         why="An unverified claim at the world's oil chokepoint; "
             "Brent rose to $93.8 a barrel.",
         stat="2M BARRELS  ·  BRENT $93.8", src="Reuters"),
    dict(num=3, tag="MARKETS", badge="[C]", kind="chart",
         head="MARKETS REBOUND AS TARIFF SALVO LOOKS TAMER",
         deck="Stocks in Europe and Asia rose as new US tariffs will not stack on "
              "July duties; Wall Street shut for Thanksgiving.",
         why="The feared global trade shock eases; hearings set for 25 Jan, "
             "rollout likely Feb/Mar.",
         stat="STOXX +1.6%  ·  14 PARTNERS", src="Reuters"),
]

# num 4..15, one incident per card
CARDS = [
    dict(num=4, tag="GAZA", badge="[C]", kind="blast",
         head="ISRAEL STRIKE KILLS HAMAS EDUCATION DEPUTY",
         deck="Khaled Abu Nada and his wife killed in Deir al-Balah; 9 dead "
              "overnight.", src="Reuters"),
    dict(num=5, tag="KYIV", badge="[C]", kind="missile",
         head="BALLISTIC STRIKE HITS KYIV MALL; 7 HURT",
         deck="Ballistic missiles and 113 drones hit Kyiv overnight; mall in "
              "Desnianskyi hit.", src="Reuters"),
    dict(num=6, tag="BOGOR", badge="[C]", kind="mine",
         head="FLOODED GOLD MINE: 13 DEAD, 13 MISSING",
         deck="Illegal gold mine floods after heavy rain; miners trapped "
              "100 metres underground.", src="Reuters"),
    dict(num=7, tag="N. KOREA", badge="[C]", kind="nuclear",
         head="KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
         deck="Kim Jong Un visits a nuclear-material plant, urges wider "
              "tactical nuclear use.", src="AP"),
    dict(num=8, tag="RUSSIA", badge="[C]", kind="budget",
         head="RUSSIA APPROVES RECORD POST-SOVIET MILITARY BUDGET",
         deck="Record military spending approved as the war in Ukraine grinds on.",
         src="Reuters"),
    dict(num=9, tag="BANGKOK", badge="[C]", kind="depot",
         head="BANGKOK OIL DEPOT BLAST HURTS 7",
         deck="Explosion at a Bangkok oil depot injures 7; fire controlled in "
              "about 30 minutes.", src="Civitas Times"),
    dict(num=10, tag="COLOGNE", badge="[C]", kind="synagogue",
         head="2 HELD OVER GERMAN SYNAGOGUE PLOT",
         deck="Two Iraqi suspects arrested in Cologne and Heidelberg over a "
              "planned March attack.", src="Reuters"),
    dict(num=11, tag="NORSE", badge="[C]", kind="plane",
         head="NORSE AIRLINE GROUNDS ALL FLIGHTS",
         deck="Norse Atlantic suspends all flights and warns of bankruptcy "
              "without urgent funding.", src="Reuters"),
    dict(num=12, tag="TASMANIA", badge="[C]", kind="blast",
         head="FLINDERS ISLAND WILDFIRE DESTROYS HOMES",
         deck="Wildfire burns 14,000 hectares; at least six homes damaged or "
              "destroyed.",
         src="AAP"),
    dict(num=13, tag="UKRAINE", badge="[C]", kind="missile",
         head="ZELENSKIY WARNS OF NEW RUSSIAN MASS STRIKE",
         deck="Zelenskiy says Russia is preparing a new mass strike in the "
              "coming days.",
         src="Reuters"),
    dict(num=14, tag="NAIROBI", badge="[C]", kind="clinic",
         head="KENYA COURT HALTS US-BACKED EBOLA FACILITY",
         deck="Court stops the facility over a lack of public consultation.",
         src="Reuters"),
    dict(num=15, tag="RIYADH", badge="[C]", kind="jets",
         head="SAUDI COALITION HITS 50 HOUTHI TARGETS",
         deck="Coalition destroys 50 Houthi targets in Sanaa, Hodeidah and Saada.",
         src="Reuters"),
]

# num 16..38 — each a distinct story; 25 Nov items carry [CL] + "25 Nov"
ALSO = [
    (16, "Iraq PM cracks down on armed factions", "[C]", "Reuters"),
    (17, "Australia-Fiji treaties in force", "[C]", "Fiji MFA"),
    (18, "US, Qatar help Venezuela clear arrears", "[C]", "Reuters"),
    (19, "Schaeffler sells India unit stake, $330m", "[C]", "Reuters"),
    (20, "QBE premiums rise 9% over nine months", "[C]", "Reuters"),
    (21, "Trump demands probe into GDP data", "[C]", "Reuters"),
    (22, "Merz: Russia aims go beyond Ukraine \u00b7 25 Nov", "[C]", "Reuters"),
    (23, "Copernicus: longest run above 2C warming", "[C]", "Reuters"),
    (24, "Nvidia halts AI server sales to 4 states", "[R]", "Reuters"),
    (25, "US Bitcoin funds hit a record $4.94bn \u00b7 25 Nov", "[C]", "Reuters"),
    (26, "Kushner calls Putin a significant figure", "[C]", "Reuters"),
    (27, "UKMTO: blast off Dubai, crew safe \u00b7 25 Nov", "[C]", "UKMTO"),
    (28, "Ukraine drones hit Savasleyka base \u00b7 25 Nov", "[C]", "Reuters"),
    (29, "Couple killed in Kharkiv apartment strike", "[C]", "Reuters"),
    (30, "18 wounded in Kryvyi Rih strike", "[C]", "Reuters"),
    (31, "Cargo ship near Odesa reportedly hit", "[R]", "Reuters"),
    (32, "Pump station burns in Bashkortostan", "[C]", "Reuters"),
    (33, "Philadelphia parade also cancelled", "[C]", "AP"),
    (34, "NBC to air 2025 parade rerun on Thursday", "[C]", "NBC"),
    (35, "NYC bars balloons over 23 mph wind", "[C]", "NYC rules"),
    (36, "Spain heads to snap election on Sunday", "[C]", "Reuters"),
    (37, "Case 4000 charge to be dropped - 25 Nov",
     "[CL]", "Al Jazeera"),
    (38, "FCC clears 1m SpaceX satellites - 25 Nov",
     "[CL]", "NPR"),
]

DATE_CHECK = [
    "COP31 fails with no deal - 22 Nov",
    "Shenzhou-24 launches - 25 Nov",
    "Cairo tanker blast kills 31 - 25 Nov",
    "Australia-Solomon pact - 25 Nov",
    "UK energy bills rise 26% - 25 Nov",
    "Huawei found guilty - 24 Nov",
    "Nvidia shares -3.91% - Wed close, 25 Nov",
]

# (story num, lon, lat, label) — drawn pin position must be on land.
# Pin 15 (Riyadh) is drawn nearby at (42,19) with a leader line to the true
# spot, because Hormuz and Riyadh are too close to pin both at true spots.
PINS = [(1, -74.0, 40.7, "NEW YORK"), (2, 56.2, 26.2, "HORMUZ"),
        (4, 34.5, 31.5, "GAZA"), (5, 30.5, 50.4, "KYIV"),
        (6, 106.8, -6.6, "BOGOR"), (9, 100.5, 13.75, "BANGKOK"),
        (10, 6.96, 50.94, "COLOGNE"), (14, 36.8, -1.3, "NAIROBI"),
        (15, 42.0, 19.0, "RIYADH")]
PIN_TRUE = {15: (46.7, 24.7)}

TOTAL_STORIES = 3 + len(CARDS) + len(ALSO)
assert TOTAL_STORIES == 38, TOTAL_STORIES

# ---------------- SCENES — every art drawn on its own layer, pasted = clamped ----------------
def sky(d, box, top, bot):
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, y1 - y0 - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def badge_num(d, box, num, r=11):
    x0, y0 = box[0], box[1]
    d.ellipse([x0 + 4, y0 + 4, x0 + 4 + 2 * r, y0 + 4 + 2 * r], fill=NAVY,
              outline=(255, 255, 255), width=2)
    f = F(SANS_B, 12)
    t = str(num)
    d.text((x0 + 4 + r - text_w(t, f) / 2, y0 + 4 + r - 7), t, font=f, fill=(255, 255, 255))


def scene(kind, box, num):
    """Return an RGB layer exactly box-sized with the scene + number badge."""
    w, h = int(box[2] - box[0]), int(box[3] - box[1])
    lay = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(lay)
    B = (0, 0, w, h)
    if kind == "balloon":
        sky(d, B, (135, 170, 205), (225, 225, 225))
        d.rectangle([0, h - 16, w, h], fill=(90, 90, 90))
        for bx, by, c in [(w * 0.22, h * 0.42, (178, 34, 34)),
                          (w * 0.55, h * 0.34, (40, 90, 160)),
                          (w * 0.82, h * 0.48, (220, 160, 40))]:
            d.ellipse([bx - 16, by - 20, bx + 16, by + 20], fill=c, outline=(255, 255, 255))
            d.line([(bx, by + 20), (bx, by + 30)], fill=(60, 60, 60), width=2)
    elif kind == "tanker":
        sky(d, B, (70, 70, 80), (150, 110, 80))
        d.rectangle([0, h * 0.62, w, h], fill=(30, 60, 90))
        d.rectangle([w * 0.12, h * 0.42, w * 0.88, h * 0.62], fill=(120, 30, 30))
        d.rectangle([w * 0.68, h * 0.22, w * 0.78, h * 0.42], fill=(200, 200, 200))
        for fx in (w * 0.25, w * 0.5, w * 0.75):
            d.polygon([(fx - 10, h * 0.45), (fx, h * 0.14), (fx + 10, h * 0.45)],
                      fill=(240, 140, 30))
            d.polygon([(fx - 5, h * 0.45), (fx, h * 0.28), (fx + 5, h * 0.45)],
                      fill=(250, 210, 60))
        d.ellipse([w * 0.82, h * 0.08, w * 0.82 + 12, h * 0.08 + 12], fill=(40, 40, 40))
    elif kind == "chart":
        d.rectangle(B, fill=(235, 240, 235))
        for i in range(1, 4):
            d.line([(0, h * i / 4), (w, h * i / 4)], fill=(210, 215, 210))
        pts = [(0, h * 0.72), (w * 0.2, h * 0.66), (w * 0.35, h * 0.74),
               (w * 0.5, h * 0.55), (w * 0.65, h * 0.58), (w * 0.8, h * 0.34),
               (w, h * 0.22)]
        d.line(pts, fill=(30, 120, 60), width=4, joint="curve")
        for gx, gh in [(w * 0.15, 0.25), (w * 0.45, 0.35), (w * 0.75, 0.5)]:
            d.rectangle([gx, h - gh * h, gx + 14, h], fill=(44, 78, 120))
        d.polygon([(w - 26, h * 0.22), (w - 8, h * 0.22), (w - 17, h * 0.08)],
                  fill=(30, 120, 60))
    elif kind == "blast":
        sky(d, B, (60, 55, 60), (140, 120, 100))
        for bx, bw, bh in [(w * 0.15, 26, 46), (w * 0.4, 32, 60), (w * 0.68, 24, 40),
                           (w * 0.88, 20, 52)]:
            d.rectangle([bx, h - bh, bx + bw, h], fill=(70, 66, 60))
            d.rectangle([bx + 4, h - bh + 8, bx + 10, h - bh + 14], fill=(220, 190, 90))
        d.ellipse([w * 0.42, h * 0.08, w * 0.62, h * 0.38], fill=(240, 140, 30))
        d.ellipse([w * 0.47, h * 0.16, w * 0.57, h * 0.32], fill=(250, 210, 60))
    elif kind == "missile":
        sky(d, B, (40, 45, 70), (120, 120, 140))
        for bx, bw, bh in [(w * 0.1, 30, 40), (w * 0.38, 36, 58), (w * 0.66, 28, 46)]:
            d.rectangle([bx, h - bh, bx + bw, h], fill=(60, 60, 70))
        d.polygon([(w * 0.55, h * 0.5), (w * 0.72, h * 0.12), (w * 0.78, h * 0.5)],
                  fill=(220, 220, 220))
        d.polygon([(w * 0.72, h * 0.12), (w * 0.68, h * 0.3), (w * 0.76, h * 0.3)],
                  fill=(178, 34, 34))
    elif kind == "mine":
        sky(d, B, (90, 120, 90), (190, 200, 170))
        d.rectangle([0, h * 0.55, w, h], fill=(60, 70, 55))
        d.polygon([(w * 0.1, h * 0.55), (w * 0.5, h * 0.3), (w * 0.9, h * 0.55)],
                  fill=(110, 95, 70))
        d.rectangle([w * 0.42, h * 0.42, w * 0.58, h * 0.55], fill=(40, 40, 40))
        d.line([(w * 0.2, h * 0.6), (w * 0.35, h * 0.75), (w * 0.55, h * 0.68),
                (w * 0.75, h * 0.8)], fill=(200, 200, 200), width=2)
    elif kind == "nuclear":
        sky(d, B, (150, 160, 170), (215, 215, 210))
        d.rectangle([0, h * 0.7, w, h], fill=(100, 100, 95))
        for cx in (w * 0.3, w * 0.7):
            d.polygon([(cx - 22, h * 0.7), (cx - 14, h * 0.25), (cx + 14, h * 0.25),
                       (cx + 22, h * 0.7)], fill=(200, 200, 195))
            d.ellipse([cx - 14, h * 0.25 - 6, cx + 14, h * 0.25 + 6], fill=(220, 220, 215))
        d.ellipse([w * 0.82, h * 0.1, w * 0.82 + 14, h * 0.1 + 14], fill=(240, 210, 60))
    elif kind == "budget":
        d.rectangle(B, fill=(235, 235, 240))
        for i, bh in enumerate([0.3, 0.45, 0.38, 0.62, 0.85]):
            x = w * (0.1 + i * 0.18)
            d.rectangle([x, h - bh * h, x + 16, h], fill=(178, 34, 34) if i == 4
                        else (44, 78, 120))
        d.line([(0, h * 0.15), (w, h * 0.15)], fill=(178, 34, 34), width=2)
    elif kind == "depot":
        sky(d, B, (80, 80, 85), (170, 140, 110))
        for cx in (w * 0.3, w * 0.7):
            d.rectangle([cx - 26, h * 0.5, cx + 26, h * 0.85], fill=(180, 180, 175))
            d.ellipse([cx - 26, h * 0.5 - 8, cx + 26, h * 0.5 + 8], fill=(200, 200, 195))
        d.polygon([(w * 0.5 - 12, h * 0.5), (w * 0.5, h * 0.14), (w * 0.5 + 12, h * 0.5)],
                  fill=(240, 140, 30))
        d.polygon([(w * 0.5 - 6, h * 0.5), (w * 0.5, h * 0.3), (w * 0.5 + 6, h * 0.5)],
                  fill=(250, 210, 60))
    elif kind == "synagogue":
        sky(d, B, (140, 165, 200), (225, 225, 225))
        d.rectangle([w * 0.2, h * 0.45, w * 0.8, h * 0.9], fill=(215, 205, 180))
        d.polygon([(w * 0.2, h * 0.45), (w * 0.5, h * 0.18), (w * 0.8, h * 0.45)],
                  fill=(178, 34, 34))
        d.rectangle([w * 0.45, h * 0.62, w * 0.55, h * 0.9], fill=(90, 70, 50))
        d.rectangle([w * 0.3, h * 0.55, w * 0.38, h * 0.75], fill=(120, 160, 200))
        d.rectangle([w * 0.62, h * 0.55, w * 0.7, h * 0.75], fill=(120, 160, 200))
    elif kind == "plane":
        sky(d, B, (120, 160, 200), (220, 230, 240))
        d.ellipse([w * 0.8, h * 0.12, w * 0.8 + 16, h * 0.12 + 16], fill=(250, 220, 120))
        d.polygon([(w * 0.15, h * 0.5), (w * 0.75, h * 0.42), (w * 0.85, h * 0.48),
                   (w * 0.78, h * 0.55), (w * 0.3, h * 0.6)], fill=(230, 230, 230))
        d.polygon([(w * 0.42, h * 0.42), (w * 0.5, h * 0.28), (w * 0.55, h * 0.44)],
                  fill=(200, 200, 200))
        d.rectangle([0, h * 0.82, w, h], fill=(120, 140, 120))
    elif kind == "shop":
        d.rectangle(B, fill=(240, 225, 200))
        d.rectangle([w * 0.15, h * 0.3, w * 0.85, h * 0.85], fill=(200, 60, 60))
        d.polygon([(w * 0.1, h * 0.3), (w * 0.9, h * 0.3), (w * 0.85, h * 0.12),
                   (w * 0.15, h * 0.12)], fill=(255, 255, 255))
        d.rectangle([w * 0.3, h * 0.5, w * 0.7, h * 0.85], fill=(255, 255, 255))
        d.line([(w * 0.5, h * 0.5), (w * 0.5, h * 0.85)], fill=(150, 150, 150), width=2)
    elif kind == "court":
        d.rectangle(B, fill=(225, 225, 230))
        d.rectangle([w * 0.2, h * 0.25, w * 0.8, h * 0.35], fill=(120, 100, 70))
        for cx in (w * 0.28, w * 0.5, w * 0.72):
            d.rectangle([cx - 5, h * 0.35, cx + 5, h * 0.85], fill=(230, 230, 225))
        d.rectangle([w * 0.15, h * 0.85, w * 0.85, h * 0.92], fill=(120, 100, 70))
    elif kind == "clinic":
        d.rectangle(B, fill=(230, 240, 235))
        d.rectangle([w * 0.25, h * 0.3, w * 0.75, h * 0.85], fill=(255, 255, 255),
                    outline=(120, 160, 140), width=2)
        d.rectangle([w * 0.46, h * 0.42, w * 0.54, h * 0.68], fill=(178, 34, 34))
        d.rectangle([w * 0.37, h * 0.51, w * 0.63, h * 0.59], fill=(178, 34, 34))
    elif kind == "jets":
        sky(d, B, (90, 120, 160), (210, 215, 225))
        for jy in (h * 0.3, h * 0.5, h * 0.68):
            d.polygon([(w * 0.2, jy), (w * 0.7, jy - 6), (w * 0.82, jy),
                       (w * 0.7, jy + 6)], fill=(70, 70, 80))
            d.polygon([(w * 0.45, jy - 6), (w * 0.52, jy - 18), (w * 0.56, jy - 4)],
                      fill=(70, 70, 80))
        d.ellipse([w * 0.1, h * 0.12, w * 0.1 + 14, h * 0.12 + 14], fill=(250, 220, 120))
    else:
        sky(d, B, (150, 170, 200), (225, 225, 225))
    badge_num(d, B, num)
    return lay

# ---------------- RENDER ----------------
MX = 14
CW = W - 2 * MX


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    max_font = [0]

    def font(path, size):
        max_font[0] = max(max_font[0], size)
        return F(path, size)

    # --- kicker + giant date title ---
    d.text((MX + (CW - text_w("T H E   W O R L D   I N   O N E   D A Y", font(SANS_B, 13))) / 2,
            8), "T H E   W O R L D   I N   O N E   D A Y", font=font(SANS_B, 13), fill=NAVY)
    f_title = font(SERIF_B, 54)
    for txt, col, yy in (("Thursday", NAVY, 24), ("26 November 2026", RED, 80)):
        d.text((MX + (CW - text_w(txt, f_title)) / 2, yy), txt, font=f_title, fill=col)
    d.line([(MX, 142), (MX + CW, 142)], fill=NAVY, width=2)
    d.line([(MX, 145), (MX + CW, 145)], fill=RED, width=1)

    # --- strip of 6 big numbers ---
    cell = CW / 6
    for i, (num, lab) in enumerate(STRIP):
        cx = MX + i * cell
        f_n = font(SANS_B, 27)
        d.text((cx + (cell - text_w(num, f_n)) / 2, 150), num, font=f_n, fill=NAVY)
        f_l = font(SANS_B, 10)
        d.text((cx + (cell - text_w(lab, f_l)) / 2, 180), lab, font=f_l, fill=RED)
        if i:
            d.line([(cx, 152), (cx, 192)], fill=LINE, width=1)

    # --- region bar (widths proportional to story counts, total 38) ---
    y0, y1 = 198, 216
    x = MX
    for name, cnt, col in REGIONS:
        wseg = CW * cnt / TOTAL_STORIES
        d.rectangle([x, y0, x + wseg, y1], fill=col)
        lab = "%s %d" % (name, cnt)
        f_r = font(SANS_B, 10)
        if text_w(lab, f_r) + 8 <= wseg:
            d.text((x + (wseg - text_w(lab, f_r)) / 2, y0 + 4), lab, font=f_r,
                   fill=(255, 255, 255))
        else:
            f_s = font(SANS_B, 9)
            d.text((x + wseg / 2 - text_w(lab, f_s) / 2, y1 + 2), lab, font=f_s, fill=col)
        x += wseg

    # --- THE DAY IN UTC strip ---
    y0 = 232
    d.rectangle([MX, y0, MX + CW, y0 + 16], fill=NAVY)
    f_u = font(SANS_B, 10)
    d.text((MX + 6, y0 + 3), "THE DAY IN UTC", font=f_u, fill=(255, 210, 90))
    xx = MX + 130
    for tm, what in UTC_ITEMS:
        s = "%s  %s" % (tm, what)
        assert text_w(s, f_u) <= 175, s
        d.text((xx, y0 + 3), s, font=f_u, fill=(255, 255, 255))
        xx += 176

    # --- heroes: 3 parallel columns, art on top ---
    hy, hh = 254, 232
    hw = (CW - 12) / 3
    for i, hro in enumerate(HEROES):
        x0 = MX + i * (hw + 6)
        x1 = x0 + hw
        d.rectangle([x0, hy, x1, hy + hh], outline=LINE, width=1)
        art = (x0 + 1, hy + 1, x1 - 1, hy + 105)
        img.paste(scene(hro["kind"], art, hro["num"]), (int(art[0]), int(art[1])))
        tx = x0 + 8
        tw = hw - 16
        f_k = font(SANS_B, 9)
        d.text((tx, hy + 108), "%s  %s" % (hro["tag"], hro["badge"]), font=f_k, fill=RED)
        f_h = font(SANS_B, 15)
        hl = wrap(hro["head"], f_h, tw)
        assert len(hl) <= 2, hro["head"]
        draw_lines(d, hl, tx, hy + 120, f_h, NAVY, 17)
        f_d = font(SANS, 11)
        dl = wrap(hro["deck"], f_d, tw)
        assert len(dl) <= 3, hro["deck"]
        draw_lines(d, dl, tx, hy + 156, f_d, INK, 13)
        f_w = font(SERIF, 10)
        wl = wrap("WHY IT MATTERS: " + hro["why"], f_w, tw)
        assert len(wl) <= 2, hro["why"]
        draw_lines(d, wl, tx, hy + 197, f_w, (90, 60, 20), 12)
        f_s = font(SANS_B, 11)
        stat = hro["stat"] + "  -  " + hro["src"]
        assert text_w(stat, f_s) <= tw, stat
        d.text((tx, hy + 219), stat, font=f_s, fill=NAVY)

    # --- cards: 4 cols x 3 rows, art ~43% of card height ---
    cy0, ch, cw = 492, 116, (CW - 18) / 4
    for i, c in enumerate(CARDS):
        r, col = divmod(i, 4)
        x0 = MX + col * (cw + 6)
        y0 = cy0 + r * (ch + 6)
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0, y0, x1, y1], outline=LINE, width=1)
        art = (x0 + 1, y0 + 1, x1 - 1, y0 + 51)
        assert (art[3] - art[1]) / ch >= 0.40
        img.paste(scene(c["kind"], art, c["num"]), (int(art[0]), int(art[1])))
        tx = x0 + 6
        tw = cw - 12
        f_k = font(SANS_B, 9)
        kick = "%d  %s  %s" % (c["num"], c["tag"], c["badge"])
        assert text_w(kick, f_k) <= tw, kick
        d.text((tx, y0 + 53), kick, font=f_k, fill=RED)
        f_h = font(SANS_B, 11)
        hl = wrap(c["head"], f_h, tw)
        assert len(hl) <= 2, c["head"]
        draw_lines(d, hl, tx, y0 + 64, f_h, NAVY, 12)
        f_d = font(SANS, 9)
        dl = wrap(c["deck"], f_d, tw)
        assert len(dl) <= 2, (c["head"], dl)
        draw_lines(d, dl, tx, y0 + 89, f_d, INK, 10)
        f_s = font(SANS, 8)
        assert text_w(c["src"], f_s) <= tw
        d.text((tx, y0 + 108), c["src"], font=f_s, fill=GREY)

    # --- HOW SURE box ---
    y0 = 858
    d.rectangle([MX, y0, MX + CW, y0 + 16], outline=NAVY, width=1)
    f_hs = font(SANS_B, 9)
    hs = ("HOW SURE:  [C] CONFIRMED = officials or 2+ outlets   [R] REPORTED = one outlet   "
          "[CL] CLAIM = one side, unverified   25 Nov = happened 25 Nov, noted here only")
    assert text_w(hs, f_hs) <= CW - 12, text_w(hs, f_hs)
    d.text((MX + 6, y0 + 3), hs, font=f_hs, fill=NAVY)

    # --- bottom row: map | ALSO | DATE CHECK ---
    by0, bh = 880, 132
    # map panel (dotted tan, realistic continents)
    mx0, mw = MX, 300
    d.rectangle([mx0, by0, mx0 + mw, by0 + bh], outline=LINE, width=1)
    d.rectangle([mx0 + 1, by0 + 1, mx0 + mw - 1, by0 + bh - 1], fill=SEA)
    lon0, lon1, lat0, lat1 = -170.0, 190.0, -58.0, 84.0

    def proj(lon, lat):
        return (mx0 + 1 + (lon - lon0) / (lon1 - lon0) * (mw - 2),
                by0 + 1 + (lat1 - lat) / (lat1 - lat0) * (bh - 2))

    for poly in LAND:
        d.polygon([proj(lo, la) for lo, la in poly], fill=TAN, outline=TAN_D)
    # dotted texture: dots only where the centre is on land
    gx, gy = mx0 + 4, by0 + 4
    while gy < by0 + bh - 3:
        gx = mx0 + 4
        while gx < mx0 + mw - 3:
            lon = lon0 + (gx - mx0 - 1) / (mw - 2) * (lon1 - lon0)
            lat = lat1 - (gy - by0 - 1) / (bh - 2) * (lat1 - lat0)
            if on_land(lon, lat):
                d.ellipse([gx, gy, gx + 1, gy + 1], fill=TAN_D)
            gx += 6
        gy += 6
    # pins (numbered = story number); leader line for the offset Riyadh pin
    pin_xy = {}
    for num, lon, lat, lab in PINS:
        assert on_land(lon, lat), ("pin off land", num, lab, lon, lat)
        pin_xy[num] = proj(lon, lat)
    for num, lon, lat, lab in PINS:
        if num in PIN_TRUE:
            tx, ty = proj(*PIN_TRUE[num])
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
            d.line([pin_xy[num], (tx, ty)], fill=RED, width=1)
    nums = list(pin_xy)
    for a in range(len(nums)):
        for b in range(a + 1, len(nums)):
            xa, ya = pin_xy[nums[a]]
            xb, yb = pin_xy[nums[b]]
            assert ((xa - xb) ** 2 + (ya - yb) ** 2) ** 0.5 >= 13, (nums[a], nums[b])
    f_p = font(SANS_B, 9)
    for num, lon, lat, lab in PINS:
        px, py = pin_xy[num]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255),
                  width=1)
        t = str(num)
        d.text((px - text_w(t, f_p) / 2, py - 5), t, font=f_p, fill=(255, 255, 255))
    f_m = font(SANS_B, 8)
    d.text((mx0 + 4, by0 + bh - 11), "PIN 15 DRAWN NEARBY - SEE LEADER LINE",
           font=f_m, fill=NAVY)

    # ALSO (2 columns, one line per item)
    ax0, aw = MX + 310, 452
    d.rectangle([ax0, by0, ax0 + aw, by0 + bh], outline=LINE, width=1)
    f_a = font(SANS_B, 9)
    d.text((ax0 + 6, by0 + 3), "ALSO IN THE NEWS", font=f_a, fill=NAVY)
    f_ai = font(SANS, 8)
    colw = (aw - 12) / 2
    for j, (num, txt, badge, _src) in enumerate(ALSO):
        col, row = divmod(j, 12)
        s = "%d. %s %s" % (num, txt, badge)
        assert text_w(s, f_ai) <= colw, s
        d.text((ax0 + 6 + col * colw, by0 + 17 + row * 9.5), s, font=f_ai, fill=INK)

    # DATE CHECK — red-bordered box
    dx0, dw = MX + 772, 224
    d.rectangle([dx0, by0, dx0 + dw, by0 + bh], outline=RED, width=2)
    f_dc = font(SANS_B, 9)
    d.text((dx0 + 6, by0 + 3), "DATE CHECK - LEFT OUT", font=f_dc, fill=RED)
    f_dci = font(SANS, 8)
    d.text((dx0 + 6, by0 + 14), "These happened on other days, not 26 Nov.",
           font=f_dci, fill=GREY)
    for k, item in enumerate(DATE_CHECK):
        s = "- " + item
        assert text_w(s, f_dci) <= dw - 12, s
        d.text((dx0 + 6, by0 + 27 + k * 13), s, font=f_dci, fill=INK)
    d.text((dx0 + 6, by0 + 27 + 7 * 13), "7 items checked against the date.",
           font=f_dci, fill=GREY)

    # --- footer ---
    f_f = font(SANS, 8)
    foot = ("Sources: Reuters - AP - AAP - NBC - Al Jazeera - UKMTO - KCNA - Fiji MFA - "
            "Civitas Times - ONS  |  Thursday 26 November 2026  |  All times UTC")
    assert text_w(foot, f_f) <= CW
    d.text((MX + (CW - text_w(foot, f_f)) / 2, 1015), foot, font=f_f, fill=GREY)

    # title must be the largest text on the page
    assert max_font[0] == 54, max_font[0]
    img.save(OUT, optimize=True)
    return img


def all_text():
    parts = [t for _, t in UTC_ITEMS]
    parts += [h["head"] + h["deck"] + h["why"] + h["stat"] + h["tag"] for h in HEROES]
    parts += [c["head"] + c["deck"] + c["tag"] for c in CARDS]
    parts += ["%d %s %s" % (n, t, b) for n, t, b, _ in ALSO]
    parts += DATE_CHECK
    parts += [n for n, _ in STRIP]
    return " ".join(parts)


if __name__ == "__main__":
    render()
    txt = all_text()
    banned = ["Bangchak", "Bangladesh", "AWACS", "WhatsApp", "Telegram", "Estonia",
              "Canary", "Belarus offers", "Starmind", "Eisenkot", "NATO", "Brazil",
              "fashion", "186", "161", "720", "Russia curbs", "Norway blames",
              "UK air bases", "down 8% in a month"]
    for b in banned:
        assert b not in txt, ("banned phrase present", b)
    assert txt.count("Case 4000") == 1, txt.count("Case 4000")
    assert txt.count("SpaceX") == 1, txt.count("SpaceX")
    assert "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel " \
           "supertanker among them. Claim unverified." in txt
    assert "down 0.2% on Thursday" not in txt  # gold line not used at all
    size = os.path.getsize(OUT)
    im = Image.open(OUT)
    assert im.size == (1024, 1024), im.size
    assert size <= 1048576, size
    print("OK entry.png %d bytes %s stories=%d" % (size, im.size, TOTAL_STORIES))
