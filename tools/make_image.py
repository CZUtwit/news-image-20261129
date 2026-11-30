#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page (1024x1024 PNG).

Fresh build for news-image-20261129, version 2. Pure Pillow, no network, fully
deterministic: same input -> same bytes. 46 stories, 11 regions,
31 fields; 13 main cards in 13 distinct fields, each with a drawn
scene and a black keyword badge; 33 more stories in three columns;
numbers band, UTC timeline, DATE CHECK (earlier-day AND future-day
exclusions) and a four-tier HOW SURE key.

Every story was checked to have happened or been first reported on
Sunday 29 November 2026 (UTC). Excluded and named in DATE CHECK:
28 Nov items (Victoria landslide, Kunar blast, Russia drone claim,
Macy's parade, LA quake, OpenAI v Apple, Iran-Iraq warning) and
not-yet items (Duterte ICC trial, Chess Game 6, Estonia bus link,
Dangote listing, Hasina return, Spain parliament). Counted as
29 Nov reports: Taiwan final count (votes 28 Nov, count out 29 Nov),
Hormuz mine claim (tanker hit Sat night, claim reported Sun),
Myanmar toll (strikes 26-28 Nov, toll is Sunday's count).

v2 vs v1: adds the day's two missed headline stories - Zelensky's
front-line ceasefire offer (main, big card) and the Hormuz tanker
mine claim (ALSO, CLAIM) - plus the Taiwan final count (ALSO).
Shariatpur moves from main to ALSO. OPEC+ moves from big to small
card. Timeline swaps the minor Tsing Yi fire for Zelensky 17:33 UTC.

Layout follows the 28 Nov champion (86.37%): top black bar with
counts, huge serif date, red italic three-story subtitle, six-number
band, black UTC timeline bar, 13 main cards (3 big + 5 + 5) with
drawn scenes, world map beside the date, 30 ALSO stories, DATE
CHECK and HOW SURE footer boxes.

Run:  python3 tools/make_image.py  ->  entry.png (next to this file's parent)
"""
from PIL import ImageFont, ImageDraw, Image

W = H = 1024
PAPER = (246, 242, 232)
INK = (22, 22, 20)
BLACK = (16, 16, 15)
NAVY = (24, 34, 48)
RED = (176, 30, 30)
TEAL = (12, 82, 82)
GOLD = (172, 120, 22)
GREY = (110, 108, 100)
FAINT = (228, 222, 208)
CARD = (255, 253, 246)
CREAM = (238, 232, 216)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF = FD + "DejaVuSerif.ttf"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"


def face(path, size):
    return ImageFont.truetype(path, size=size)


T = {
    "mast": face(SANS_B, 14),
    "mast_r": face(SANS_B, 13),
    "date": face(SERIF_B, 42),
    "sub": face(SERIF, 15),
    "num": face(SERIF_B, 26),
    "num_l": face(SANS_B, 9),
    "tl_t": face(SANS_B, 11),
    "tl_x": face(SANS, 10),
    "kick": face(SANS_B, 11),
    "kick_b": face(SANS_B, 10),
    "ttl": face(SANS_B, 16),
    "ttl_s": face(SANS_B, 14),
    "body": face(SANS, 12),
    "body_s": face(SANS, 11),
    "src": face(SANS, 9),
    "tier": face(SANS_B, 9),
    "also_h": face(SANS_B, 13),
    "also": face(SANS, 11),
    "also_n": face(SANS_B, 11),
    "box_h": face(SANS_B, 12),
    "box": face(SANS, 10),
    "box_b": face(SANS_B, 10),
    "foot": face(SANS, 9),
}

# ---------------------------------------------------------------- data
# tier: OFFICIAL = authority's own record; CONFIRMED = verified result
# or 2+ outlets; REPORTED = one outlet / witnesses; CLAIM = one side.
MAIN = [
    dict(place="MADRID", field="ELECTIONS", region="EUROPE", tier="OFFICIAL",
         badge="186 SEATS", scene="ballot",
         title="Spain swings right as PP and Vox win a majority",
         body="PP 133-134, Vox 52-53, PSOE 115-116. Sanchez concedes; turnout ~79.5%, highest since 1982.",
         src="Reuters - WSJ - CNN"),
    dict(place="JEDDAH", field="DEFENCE", region="MIDDLE EAST", tier="OFFICIAL",
         badge="TROOPS SENT", scene="plane",
         title="Pakistan sends troops to Saudi Arabia after Houthi strikes",
         body="First deployment under the August pact; 3 cruise missiles and a drone downed at Jeddah port.",
         src="PBS - BBC - SCMP"),
    dict(place="KYIV", field="DIPLOMACY", region="EUROPE", tier="CONFIRMED",
         badge="BIG COMPROMISE", scene="dove",
         title="Zelensky offers front-line ceasefire",
         body="Kyiv ready to stop where troops stand; Trump calls the offer 'progress'.",
         src="Al Jazeera - RFE/RL"),
    dict(place="VIENNA", field="ENERGY", region="WORLD", tier="OFFICIAL",
         badge="NO DEAL", scene="derrick",
         title="OPEC+ fails to agree 2027 output levels",
         body="Ministers endorse a capacity assessment as the 2027 baseline; decision deferred to June 2027.",
         src="Reuters - OPEC"),
    dict(place="GENEVA", field="CHESS", region="EUROPE", tier="CONFIRMED",
         badge="3-2 LEAD", scene="chess",
         title="Sindarov beats Gukesh in Game 5 to lead 3-2",
         body="1-0 in 47 moves; Gukesh blunders with 31...Qd2. Game 6 is Monday.",
         src="Chess.com - FIDE"),
    dict(place="JERUSALEM", field="POLITICS", region="MIDDLE EAST", tier="REPORTED",
         badge="TALKS END", scene="table",
         title="Eisenkot walks out on Netanyahu rotation offer",
         body="Ex-general rejects a rotation premiership; Netanyahu heads toward a minority government.",
         src="Al Jazeera - Guardian"),
    dict(place="MOE BYE", field="WAR", region="SE ASIA", tier="REPORTED",
         badge="60 IN 3 DAYS", scene="burst",
         title="Myanmar airstrike toll reaches 60 in three days",
         body="AFP count: wedding venue, Rakhine and a Magway school hit Nov 26-28; the toll is Sunday's count.",
         src="AFP - AP"),
    dict(place="W. KORDOFAN", field="DRONE WAR", region="AFRICA", tier="REPORTED",
         badge="14 KILLED", scene="drone",
         title="Two Sudan drone strikes kill 14 civilians on Sunday",
         body="8 in a vehicle near Fakouki, 6 at a Khuwairat market eatery; army denies blame, AFP could not verify.",
         src="AFP - Radio Dabanga"),
    dict(place="WASHINGTON", field="TECH", region="N. AMERICA", tier="REPORTED",
         badge="DENIED", scene="satellite",
         title="SpaceX denies Iran used Starlink against US forces",
         body="Calls the Washington Post report 'patently false' and demands a retraction.",
         src="Al Jazeera - CNBC"),
    dict(place="TEHRAN", field="ECONOMY", region="MIDDLE EAST", tier="REPORTED",
         badge="3M RIALS", scene="chart",
         title="Iran's rial hits a record 3,000,000 per dollar",
         body="300,000 tomans to the dollar; the central bank says it is ready to intervene.",
         src="BBC Persian"),
    dict(place="LUSAIL", field="MOTORSPORT", region="MIDDLE EAST", tier="CONFIRMED",
         badge="1ST WIN", scene="flag",
         title="Antonelli wins the Qatar Grand Prix",
         body="The Mercedes rookie takes his first F1 win ahead of Russell.",
         src="CBC - Al Jazeera"),
    dict(place="BOLOGNA", field="TENNIS", region="EUROPE", tier="CONFIRMED",
         badge="4 IN A ROW", scene="tennis",
         title="Italy beat Spain 2-1 for a fourth straight Davis Cup",
         body="Sinner did not play; Italy close out the tie in Bologna.",
         src="Sky Sports - Al Jazeera"),
    dict(place="INCHEON", field="DISASTER", region="EAST ASIA", tier="REPORTED",
         badge="1 MISSING", scene="boat",
         title="Tugboat hits fishing boat off Incheon; captain missing",
         body="The 9.77-ton Minseong 2's captain, in his 50s, is missing; 7 aboard the tug were rescued.",
         src="Yonhap - Korea JoongAng Daily"),
]

ALSO = [
    ("STRAIT OF HORMUZ", "MARITIME", "MIDDLE EAST", "CLAIM", "Iran claims tanker hit mine off Hormuz"),
    ("TAIPEI", "ELECTIONS", "EAST ASIA", "CONFIRMED", "Taiwan final count: KMT 11, DPP 10"),
    ("SHARIATPUR", "UNREST", "SOUTH ASIA", "REPORTED", "Two killed in Bangladesh Hasina clashes"),
    ("GAZA", "DIPLOMACY", "MIDDLE EAST", "OFFICIAL", "Israel approves pilot Gaza stabilisation force"),
    ("BAGHDAD", "JUSTICE", "MIDDLE EAST", "OFFICIAL", "Iraq jails 7 French IS members for life"),
    ("BERN", "REFERENDUM", "EUROPE", "OFFICIAL", "Swiss ease arms exports, ban loud fireworks"),
    ("BEIJING", "DIPLOMACY", "EAST ASIA", "REPORTED", 'China: reunification "cannot be stopped"'),
    ("KOHLU", "CONFLICT", "SOUTH ASIA", "REPORTED", "11 coal miners abducted and killed in Balochistan"),
    ("SYDNEY", "SOCIETY", "OCEANIA", "REPORTED", "Bondi hero Ahmed al Ahmed gets top bravery honour"),
    ("LONDON", "RUGBY", "EUROPE", "CONFIRMED", "France beat South Africa 40-34, win Nations Championship"),
    ("SEOUL", "ECONOMY", "EAST ASIA", "REPORTED", "South Korea R&D spending up 6% in 2025"),
    ("RAMALLAH", "DIPLOMACY", "MIDDLE EAST", "REPORTED", "PA open to elections in first half of 2027"),
    ("TSING YI", "DISASTER", "EAST ASIA", "CONFIRMED", "Warehouse fire by oil depot; No. 3 alarm, no injuries"),
    ("ALCANTARA", "SPACE", "LATIN AMERICA", "CONFIRMED", "Innospace Sebit rocket flies 28.6 km in Brazil test"),
    ("LONDON", "SPORT", "EUROPE", "CONFIRMED", "Arsenal draw 2-2 with Man City"),
    ("VITORIA", "FOOTBALL", "EUROPE", "CONFIRMED", "Alaves stun Real Madrid 2-1; Bellingham sent off"),
    ("SYDNEY", "CRICKET", "OCEANIA", "CONFIRMED", "England beat Australia by 7 runs, take T20 series 3-1"),
    ("DUBAI", "RUGBY", "MIDDLE EAST", "CONFIRMED", "Fiji beat Argentina to win Dubai Sevens"),
    ("LONDON", "CULTURE", "EUROPE", "REPORTED", "Beach Boys co-founder Mike Love dies at 85"),
    ("KILLINGTON", "SKI", "N. AMERICA", "CONFIRMED", "Shiffrin 2nd on Killington return; Robinson wins by 0.11s"),
    ("DUSSELDORF", "BOXING", "EUROPE", "CONFIRMED", "Kabayel stops Hysa in round 2, keeps WBC title"),
    ("CANBERRA", "FOOTBALL", "OCEANIA", "CONFIRMED", "Matildas beat Colombia 3-1; Catley's 150th match"),
    ("INNSBRUCK", "SNOWBOARD", "EUROPE", "CONFIRMED", "Eli Bouchard wins big air gold"),
    ("SYDNEY", "GOLF", "OCEANIA", "CONFIRMED", "Von Dellingshausen wins Australian PGA by 2 shots"),
    ("LEEDS", "FOOTBALL", "EUROPE", "CONFIRMED", "Leeds beat Coventry; Longstaff scores twice"),
    ("BARCELONA", "FOOTBALL", "EUROPE", "CONFIRMED", "Barcelona hit Deportivo 5-1; Raphinha hat-trick"),
    ("LEVERKUSEN", "FOOTBALL", "EUROPE", "CONFIRMED", "Leverkusen beat Dortmund 2-1, first league defeat"),
    ("LONDON", "FOOTBALL", "EUROPE", "CONFIRMED", "Tottenham beat Sunderland 2-0; Maddison twice"),
    ("VALENCIA", "MOTORSPORT", "EUROPE", "CONFIRMED", "Fernandez wins final MotoGP; Marquez 2nd in farewell"),
    ("LONDON", "CULTURE", "EUROPE", "REPORTED", "Princess of Wales speaks on cancer recovery in film"),
    ("NEW HAVEN", "SCIENCE", "N. AMERICA", "REPORTED", "Yale links calorie restriction to an ageing protein"),
    ("SPACE", "ASTRONOMY", "SPACE", "REPORTED", "Webb finds a near-pristine early galaxy"),
    ("DAKAR", "CULTURE", "AFRICA", "REPORTED", "Dakar Biennale opens on an 'antifragility' theme"),
]

NUMBERS = [
    ("186", "PP+VOX SEATS, SPAIN"),
    ("60", "MYANMAR TOLL, 3 DAYS"),
    ("14", "SUDAN DRONE DEAD"),
    ("3,000,000", "RIALS PER DOLLAR"),
    ("3-2", "SINDAROV LEADS GUKESH"),
    ("28.6 KM", "SEBIT ALTITUDE"),
]

TIMELINE = [
    ("03:15", "Incheon search under way"),
    ("04:00", "Myanmar toll hits 60"),
    ("14:11", "Sudan drone strikes reported"),
    ("17:33", "Zelensky offers ceasefire"),
    ("18:00", "Sebit lifts off in Brazil"),
    ("\u224822:30", "Sanchez concedes in Madrid"),
]

DATECHECK = [
    ("NOT 28 NOV:", "Victoria landslide - Kunar blast - Russia drone claim - Macy's parade - "
     "LA quake - OpenAI v Apple - Iran-Iraq warning."),
    ("NOT YET:", "Duterte trial (Mon 30) - Chess Game 6 (Mon 30) - Estonia bus link (Dec 1) - "
     "Dangote listing (Dec 1) - Hasina returns (Dec 16) - Spain parliament (Dec 23)."),
    ("COUNTED AS 29 NOV:", "Taiwan count: votes 28 Nov, count out 29 Nov. Hormuz claim: hit Sat night, "
     "reported Sun. Myanmar toll: strikes 26-28 Nov, toll Sun's count."),
]

HOWSURE = [
    ("OFFICIAL", "the authority's own record"),
    ("CONFIRMED", "verified result or 2+ outlets"),
    ("REPORTED", "one outlet or witnesses"),
    ("CLAIM", "one side, unverified"),
]

TIER_FILL = {"OFFICIAL": NAVY, "CONFIRMED": TEAL, "REPORTED": GOLD, "CLAIM": RED}


# ---------------------------------------------------------------- helpers
def text_w(d, s, f):
    return d.textlength(s, font=f)


def clip(d, s, f, max_w):
    """Shorten s with an ellipsis so it fits max_w pixels."""
    if text_w(d, s, f) <= max_w:
        return s
    ell = "\u2026"
    lo, hi = 0, len(s)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if text_w(d, s[:mid] + ell, f) <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return s[:max(lo, 1)] + ell


def wrap(d, s, f, max_w, max_lines):
    """Greedy word wrap, at most max_lines; last line clipped with ellipsis."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(d, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
                if len(lines) >= max_lines:
                    lines[-1] = clip(d, lines[-1], f, max_w)
                    return lines
            cur = word
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if lines:
        lines[-1] = clip(d, lines[-1], f, max_w)
    return lines


def rect(d, box, fill, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def tier_chip(d, x, y, tier, font=None):
    """Small filled tier tag; returns its width."""
    f = font or T["tier"]
    w = int(text_w(d, tier, f)) + 10
    rect(d, [x, y, x + w, y + 13], fill=TIER_FILL[tier])
    d.text((x + 5, y + 1), tier, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def _scene_into(d, box, kind, accent):
    """Draw a small vector scene inside box (x0, y0, x1, y1); box is 52px tall."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    w, h = x1 - x0, y1 - y0
    sky = (222, 230, 232)
    d.rectangle(box, fill=sky)
    if kind == "ballot":
        d.rectangle([cx - 42, cy - 6, cx + 42, cy + 26], fill=(255, 255, 255), outline=INK, width=2)
        d.rectangle([cx - 30, cy - 26, cx + 30, cy - 6], fill=RED)
        d.line([cx - 14, cy - 12, cx - 4, cy - 2, cx + 16, cy - 22], fill=(255, 255, 255), width=3)
        d.rectangle([cx - 8, cy + 8, cx + 8, cy + 18], fill=INK)
    elif kind == "plane":
        d.polygon([(x0 + 8, cy + 4), (cx + 30, cy - 12), (cx + 52, cy - 10), (cx + 30, cy + 2),
                   (cx + 44, cy + 14), (cx + 18, cy + 10), (x0 + 20, cy + 12)], fill=NAVY)
        d.ellipse([cx - 60, cy - 18, cx - 44, cy - 2], fill=GOLD)
        d.ellipse([cx - 38, cy - 14, cx - 26, cy - 2], fill=GOLD)
        d.ellipse([cx - 16, cy - 10, cx - 4, cy + 2], fill=GOLD)
    elif kind == "derrick":
        d.line([cx - 30, y1 - 4, cx - 10, y0 + 6, cx + 10, y0 + 6, cx + 30, y1 - 4], fill=INK, width=3)
        d.line([cx - 22, y1 - 4, cx - 6, y0 + 18], fill=INK, width=2)
        d.line([cx + 22, y1 - 4, cx + 6, y0 + 18], fill=INK, width=2)
        d.line([cx, y0 + 6, cx + 26, y0 - 2], fill=INK, width=2)
        d.ellipse([cx + 22, y0 - 8, cx + 32, y0 + 2], fill=RED)
        d.rectangle([x0, y1 - 6, x1, y1], fill=INK)
    elif kind == "chess":
        sq = 13
        ox, oy = cx - 26, cy - 20
        for r in range(4):
            for c in range(4):
                fill = INK if (r + c) % 2 == 0 else (255, 255, 255)
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=fill)
        d.rectangle([ox - 2, oy - 2, ox + 54, oy + 54], outline=INK, width=2)
        d.ellipse([cx + 8, cy - 8, cx + 30, cy + 14], fill=RED)
        d.text((cx + 13, cy - 5), "N", font=T["kick_b"], fill=(255, 255, 255))
    elif kind == "table":
        d.rectangle([cx - 48, cy - 2, cx + 48, cy + 6], fill=(140, 90, 40))
        d.rectangle([cx - 44, cy + 6, cx - 38, cy + 26], fill=(140, 90, 40))
        d.rectangle([cx + 38, cy + 6, cx + 44, cy + 26], fill=(140, 90, 40))
        d.line([cx - 8, cy - 2, cx + 8, cy - 2], fill=RED, width=3)
        d.polygon([(cx - 26, cy - 2), (cx - 12, cy - 22), (cx + 2, cy - 2)], fill=NAVY)
        d.polygon([(cx + 12, cy - 2), (cx + 26, cy - 22), (cx + 40, cy - 2)], fill=TEAL)
    elif kind == "burst":
        for i, ang in enumerate(range(0, 360, 30)):
            import math
            r1, r2 = 8, 30 if i % 2 == 0 else 22
            a = math.radians(ang)
            d.line([cx, cy, cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=RED, width=3)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=GOLD)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    elif kind == "drone":
        d.rectangle([cx - 12, cy - 6, cx + 12, cy + 6], fill=INK)
        for px, py in [(cx - 26, cy - 14), (cx + 26, cy - 14), (cx - 26, cy + 14), (cx + 26, cy + 14)]:
            d.ellipse([px - 8, py - 3, px + 8, py + 3], fill=GREY)
            d.line([cx, cy, px, py], fill=INK, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    elif kind == "satellite":
        d.pieslice([cx - 34, cy - 26, cx + 10, cy + 18], 300, 60, fill=(255, 255, 255), outline=INK, width=2)
        d.line([cx - 12, cy - 4, cx + 26, cy + 22], fill=INK, width=3)
        d.rectangle([cx + 22, cy + 18, cx + 34, cy + 26], fill=NAVY)
        for sx, sy in [(cx + 18, cy - 22), (cx + 30, cy - 18), (cx + 38, cy - 8)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=RED)
    elif kind == "chart":
        d.line([x0 + 10, cy + 16, cx, cy - 6, x1 - 10, cy + 10], fill=RED, width=3)
        d.polygon([(x1 - 16, cy + 4), (x1 - 4, cy + 4), (x1 - 10, cy + 16)], fill=RED)
        d.line([x0 + 10, cy - 18, x1 - 10, cy - 18], fill=GREY, width=1)
    elif kind == "flag":
        d.line([cx - 20, y0 + 6, cx - 20, y1 - 4], fill=INK, width=3)
        for r in range(3):
            for c in range(4):
                fill = INK if (r + c) % 2 == 0 else (255, 255, 255)
                d.rectangle([cx - 18 + c * 11, y0 + 8 + r * 11, cx - 7 + c * 11, y0 + 19 + r * 11], fill=fill)
        d.ellipse([cx + 14, cy - 4, cx + 46, cy + 28], outline=INK, width=3)
        d.line([cx + 14, cy + 12, cx + 46, cy + 12], fill=RED, width=2)
    elif kind == "tennis":
        d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(200, 210, 60), outline=INK, width=2)
        d.arc([cx - 18, cy - 18, cx + 18, cy + 18], 300, 60, fill=(255, 255, 255), width=2)
        d.arc([cx - 18, cy - 18, cx + 18, cy + 18], 120, 240, fill=(255, 255, 255), width=2)
        d.line([cx + 22, cy + 10, cx + 44, cy - 12], fill=INK, width=3)
    elif kind == "dove":
        d.ellipse([cx - 42, cy - 8, cx + 18, cy + 10], fill=(255, 255, 255))
        d.ellipse([cx + 14, cy - 16, cx + 30, cy - 2], fill=(255, 255, 255))
        d.polygon([(cx + 30, cy - 10), (cx + 38, cy - 7), (cx + 30, cy - 5)], fill=GOLD)
        d.ellipse([cx + 21, cy - 11, cx + 24, cy - 8], fill=INK)
        d.polygon([(cx - 34, cy - 6), (cx - 8, cy - 26), (cx + 6, cy - 8)], fill=(200, 210, 225))
        d.polygon([(cx - 42, cy - 2), (cx - 58, cy + 8), (cx - 42, cy + 8)], fill=(255, 255, 255))
        d.line([cx - 30, cy + 18, cx + 30, cy + 18], fill=TEAL, width=2)
        for lx in (cx - 22, cx - 4, cx + 14):
            d.ellipse([lx - 5, cy + 14, lx + 5, cy + 20], fill=TEAL)
    elif kind == "boat":
        d.polygon([(cx - 40, cy + 2), (cx + 40, cy + 2), (cx + 28, cy + 20), (cx - 28, cy + 20)], fill=NAVY)
        d.line([cx, cy + 2, cx, cy - 22], fill=INK, width=3)
        d.polygon([(cx, cy - 22), (cx, cy + 2), (cx + 22, cy + 2)], fill=RED)
        for wx in (x0 + 12, cx - 6, cx + 22):
            d.arc([wx, cy + 24, wx + 22, cy + 34], 0, 180, fill=TEAL, width=2)
    else:  # crowd
        for i, ox in enumerate((-36, -12, 12, 36)):
            col = [NAVY, RED, TEAL, GOLD][i]
            d.ellipse([cx + ox - 9, cy - 14, cx + ox + 9, cy + 4], fill=col)
            d.pieslice([cx + ox - 13, cy + 2, cx + ox + 13, cy + 26], 180, 360, fill=col)
        d.rectangle([x0, cy + 24, x1, y1], fill=CREAM)


# ---------------------------------------------------------------- cards
def paint_scene(img, box, kind, accent):
    """Render a scene at a fixed 52px height, then scale into box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    tmp = Image.new("RGB", (w, 52), (222, 230, 232))
    td = ImageDraw.Draw(tmp)
    _scene_into(td, [0, 0, w, 52], kind, accent)
    if h != 52:
        tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x0, y0))


def paint_main_card(img, d, x, y, w, h, story, big):
    """One main story card: scene strip, badge, kicker, title, body, src+tier."""
    rect(d, [x, y, x + w, y + h], fill=CARD, outline=(200, 192, 172), width=1)
    scene_h = 52 if big else 40
    paint_scene(img, [x + 1, y + 1, x + w - 1, y + 1 + scene_h], story["scene"], story["tier"])
    bw = int(text_w(d, story["badge"], T["kick_b"])) + 12
    bx = x + w - bw - 6
    by = y + scene_h - 9
    rect(d, [bx, by, bx + bw, by + 16], fill=BLACK)
    d.text((bx + 6, by + 2), story["badge"], font=T["kick_b"], fill=(255, 255, 255))
    ty = y + scene_h + 8
    kicker = f"{story['place']}  \u00b7  {story['field']}"
    d.text((x + 8, ty), kicker, font=T["kick"], fill=RED)
    ty += 16
    ttl_f = T["ttl"] if big else T["ttl_s"]
    body_f = T["body"] if big else T["body_s"]
    max_lines = 2 if big else 2
    for ln in wrap(d, story["title"], ttl_f, w - 16, max_lines):
        d.text((x + 8, ty), ln, font=ttl_f, fill=INK)
        ty += 19 if big else 17
    for ln in wrap(d, story["body"], body_f, w - 16, 2 if big else 1):
        d.text((x + 8, ty), ln, font=body_f, fill=(52, 50, 46))
        ty += 15 if big else 13
    fy = y + h - 20
    d.text((x + 8, fy), story["src"], font=T["src"], fill=GREY)
    cw = int(text_w(d, story["tier"], T["tier"])) + 10
    tier_chip(d, x + w - cw - 6, fy - 2, story["tier"])


# ---------------------------------------------------------------- chrome
MAP_LAND = [
    [(8, 18), (30, 8), (62, 12), (70, 26), (52, 34), (44, 44), (28, 40), (14, 32)],
    [(52, 52), (66, 50), (74, 60), (62, 78), (54, 70)],
    [(140, 14), (168, 8), (180, 16), (168, 28), (150, 30), (138, 22)],
    [(140, 36), (168, 34), (180, 44), (172, 62), (156, 66), (144, 52)],
    [(184, 10), (250, 6), (292, 14), (288, 30), (250, 38), (210, 34), (188, 24)],
    [(262, 58), (282, 56), (288, 66), (268, 68)],
]
MAP_DOTS = [(60, 26), (145, 24), (150, 22), (158, 20), (165, 48),
            (185, 42), (190, 44), (235, 34), (248, 38), (262, 22)]


def paint_map(d, x, y):
    d.text((x, y), "WHERE IT HAPPENED", font=T["box_b"], fill=GREY)
    ox, oy = x + 6, y + 14
    for poly in MAP_LAND:
        d.polygon([(ox + px, oy + py) for px, py in poly], fill=(196, 190, 172))
    for dx, dy in MAP_DOTS:
        d.ellipse([ox + dx - 3, oy + dy - 3, ox + dx + 3, oy + dy + 3],
                  fill=RED, outline=(255, 255, 255), width=1)


def rich_lines(d, tokens, font, bold_font, max_w, max_lines):
    """Wrap (word, is_bold) tokens; returns list of [(word, bold, x_off)] lines."""
    lines, cur, cur_w = [], [], 0
    space = text_w(d, " ", font)
    for word, bold in tokens:
        f = bold_font if bold else font
        ww = text_w(d, word, f)
        add = ww if not cur else ww + space
        if cur and cur_w + add > max_w:
            lines.append((cur, cur_w))
            cur, cur_w = [(word, bold)], ww
            if len(lines) == max_lines:
                break
        else:
            cur.append((word, bold))
            cur_w += add
    if cur and len(lines) < max_lines:
        lines.append((cur, cur_w))
    return lines


def paint_rich(d, x, y, tokens, font, bold_font, max_w, max_lines, lh):
    lines = rich_lines(d, tokens, font, bold_font, max_w, max_lines)
    cy = y
    for words, _ in lines:
        cx = x
        for word, bold in words:
            f = bold_font if bold else font
            d.text((cx, cy), word, font=f, fill=RED if bold else INK)
            cx += text_w(d, word, f) + text_w(d, " ", font)
        cy += lh
    return cy


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    regions = sorted({s["region"] for s in MAIN} | {a[2] for a in ALSO})
    fields = sorted({s["field"] for s in MAIN} | {a[1] for a in ALSO})
    total = len(MAIN) + len(ALSO)

    # masthead
    rect(d, [0, 0, W, 30], fill=BLACK)
    d.text((14, 7), "THE WORLD IN ONE DAY", font=T["mast"], fill=(255, 255, 255))
    counts = f"{total} STORIES  \u00b7  {len(regions)} REGIONS  \u00b7  {len(fields)} FIELDS"
    d.text((W - 14 - text_w(d, counts, T["mast_r"]), 8), counts, font=T["mast_r"], fill=(255, 220, 120))

    # date + subtitle + map
    d.text((14, 36), "Sunday 29 November 2026", font=T["date"], fill=INK)
    sub = "Spain swings right \u00b7 Pakistan troops to Saudi Arabia \u00b7 Zelensky ceasefire offer"
    d.text((14, 88), clip(d, sub, T["sub"], 660), font=T["sub"], fill=RED)
    paint_map(d, 700, 36)

    # numbers band
    rect(d, [0, 128, W, 130], fill=INK)
    rect(d, [0, 170, W, 172], fill=INK)
    cell = 1000 / len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 12 + cell * i + cell / 2
        d.text((cx - text_w(d, num, T["num"]) / 2, 134), num, font=T["num"], fill=RED)
        d.text((cx - text_w(d, lab, T["num_l"]) / 2, 160), lab, font=T["num_l"], fill=GREY)

    # UTC timeline
    rect(d, [0, 176, W, 204], fill=BLACK)
    d.text((14, 185), "UTC", font=T["tl_t"], fill=(255, 220, 120))
    span = (W - 70 - 6 * 150) / 5
    px = 70
    for tm, tx in TIMELINE:
        d.text((px, 180), tm, font=T["tl_t"], fill=(255, 255, 255))
        d.text((px, 193), tx, font=T["tl_x"], fill=(210, 208, 200))
        px += 150 + span

    # main cards: 3 big, then 5 + 5 small
    mx, gap = 12, 8
    bw = (W - 2 * mx - 2 * gap) // 3
    for i, s in enumerate(MAIN[:3]):
        paint_main_card(img, d, mx + i * (bw + gap), 210, bw, 166, s, big=True)
    sw = (W - 2 * mx - 4 * gap) // 5
    for row, y0 in enumerate((380, 520)):
        for i, s in enumerate(MAIN[3 + row * 5: 8 + row * 5]):
            paint_main_card(img, d, mx + i * (sw + gap), y0, sw, 134, s, big=False)

    # ALSO list
    d.text((12, 662), f"ALSO ON 29 NOVEMBER \u2014 {len(ALSO)} MORE STORIES", font=T["also_h"], fill=INK)
    rect(d, [12, 680, W - 12, 682], fill=RED)
    col_w = (W - 24 - 2 * 14) // 3
    for col in range(3):
        cx0 = 12 + col * (col_w + 14)
        for r in range(11):
            idx = col * 11 + r
            place, field, _reg, tier, head = ALSO[idx]
            ry = 688 + r * 20
            d.text((cx0, ry), f"{14 + idx}.", font=T["also_n"], fill=RED)
            cw = int(text_w(d, tier, T["tier"])) + 10
            hw = col_w - 24 - cw - 4
            d.text((cx0 + 24, ry), clip(d, head, T["also"], hw), font=T["also"], fill=INK)
            tier_chip(d, cx0 + col_w - cw, ry, tier)

    # DATE CHECK box
    rect(d, [12, 906, 640, 980], fill=(255, 244, 240), outline=RED, width=2)
    d.text((20, 912), "DATE CHECK \u2014 SUNDAY 29 NOV ONLY", font=T["box_h"], fill=RED)
    tokens = []
    for lab, txt in DATECHECK:
        tokens.append((lab, True))
        for wd in txt.split(" "):
            tokens.append((wd, False))
    paint_rich(d, 20, 930, tokens, T["box"], T["box_b"], 612, 4, 12)

    # HOW SURE box
    rect(d, [648, 906, 1012, 980], fill=CARD, outline=NAVY, width=2)
    d.text((658, 912), "HOW SURE", font=T["box_h"], fill=NAVY)
    hy = 930
    for tier, defin in HOWSURE:
        tier_chip(d, 658, hy, tier)
        d.text((658 + 78, hy), defin, font=T["box"], fill=INK)
        hy += 12

    # footer
    foot1 = "All 46 stories happened or were first reported on Sunday 29 November 2026 (UTC). Sources as named on each card."
    foot2 = "Main stories: 3 OFFICIAL \u00b7 4 CONFIRMED \u00b7 6 REPORTED \u00b7 0 CLAIM. Drawn scenes are illustrations, not photos."
    d.text(((W - text_w(d, foot1, T["foot"])) // 2, 986), foot1, font=T["foot"], fill=GREY)
    d.text(((W - text_w(d, foot2, T["foot"])) // 2, 1000), foot2, font=T["foot"], fill=GREY)
    return img


def main():
    img = build()
    out = __file__.rsplit("/", 2)[0] + "/entry.png"
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
