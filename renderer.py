"""Broadsheet renderer for the news-image-20261206 full edition.

Reads data.json (11 illustrated panels, 20 also-stories, stats, timeline,
regions, date check) and draws a 1024x1024 front page with Pillow only.
Layout follows the winning pattern of the daily news-image contests:
masthead + big serif date + 3-story sub-headline, 6-stat strip, region
strip, UTC timeline, 3 large illustrated panels, 8 small illustrated
panels, dot world map with numbered pins, numbered also-list, DATE CHECK,
footer. All pictures are drawn in code (scenes.py / map.py).

Run: python3 renderer.py  ->  writes entry.png next to this file.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map as worldmap
from scenes import draw_scene, PANEL_SCENES, PANEL_CAPTIONS

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN

PAPER = (248, 243, 232)
INK = (17, 17, 17)
NAVY = (11, 42, 91)
RED = (176, 30, 36)
GREY = (90, 90, 88)
RULE = (60, 60, 60)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_BLACK = FONT_DIR + "/noto/NotoSerifDisplay-Black.ttf"
SERIF_BOLD = FONT_DIR + "/noto/NotoSerifDisplay-Bold.ttf"
SERIF = FONT_DIR + "/noto/NotoSerif-Regular.ttf"
SERIF_ITALIC = FONT_DIR + "/noto/NotoSerifDisplay-Italic.ttf"
SANS = FONT_DIR + "/noto/NotoSans-Regular.ttf"
SANS_BOLD = FONT_DIR + "/noto/NotoSans-Bold.ttf"

_FONT_CACHE = {}

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

REGION_COLOURS = {
    "North America": (31, 78, 121), "Europe": (46, 107, 52),
    "East & SE Asia": (179, 84, 30), "Middle East": (123, 45, 139),
    "Sub-Saharan Africa": (166, 124, 0), "South Asia": (192, 57, 43),
    "North Africa": (14, 124, 123), "Latin America": (74, 124, 89),
    "Oceania": (91, 127, 166), "Global": (90, 90, 90),
}

BADGE_COLOURS = {"CONFIRMED": (34, 120, 60), "OFFICIAL": (11, 42, 91),
                 "CLAIM": (200, 140, 20)}

# Short phrases for the red sub-headline under the date (first 3 panels).
SUB_LINES = ["Tankers ablaze in the Strait", "Gaza strike kills four",
             "Eisenkot's midnight deadline"]

# Short timeline labels keyed by UTC time (each 16 chars or fewer).
SHORT_LABELS = {
    "00:11": "Tankers ablaze", "03:00": "Barrow 54.4%",
    "04:00": "Phoenix go top", "06:00": "Tornado warning",
    "07:00": "Gaza strike", "11:15": "Modi in Madurai",
    "13:00": "F1 lights out",
}

ACRONYMS = {"EU", "US", "UK", "AI", "NFL", "NBA", "F1", "F2", "BOJ",
            "NATO", "UN", "GPS", "Gaza", "Hamas", "IDF"}
SMALL_WORDS = {"a", "an", "the", "and", "or", "of", "to", "in", "on",
               "at", "as", "by", "for", "with"}


def get_font(path, size):
    """Load a TrueType font, cached by (path, size)."""
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def wrap_text(d, text, font, max_w):
    """Greedy word wrap; returns the list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_wrap(d, text, font, max_w, max_lines):
    """Wrap text; shrink the font one step at a time until it fits."""
    size, path = font.size, font.path
    lines = wrap_text(d, text, font, max_w)
    while len(lines) > max_lines and size > 9:
        size -= 1
        font = get_font(path, size)
        lines = wrap_text(d, text, font, max_w)
    return lines, font


def clip_text(d, text, font, max_w):
    """Cut text to fit max_w, ending at a word boundary with an ellipsis."""
    if d.textlength(text, font=font) <= max_w:
        return text
    while text and d.textlength(text + "...", font=font) > max_w:
        text = text[:-1]
    text = text.strip()
    if " " in text:
        text = text.rsplit(" ", 1)[0]
    return text + "..."


def title_case(headline):
    """ALL-CAPS headline -> Title Case, keeping acronyms upper-case."""
    out = []
    for i, word in enumerate(headline.split()):
        bare = word.strip(".,;:!?\"'")
        if bare.upper() in ACRONYMS or bare.replace(",", "").isdigit():
            out.append(word)
        elif i > 0 and bare.lower() in SMALL_WORDS:
            out.append(word.lower())
        else:
            out.append(word[:1].upper() + word[1:].lower() if word else word)
    return " ".join(out)


def draw_rule(d, x, y, w, weight=2, colour=RULE):
    """A horizontal rule line."""
    d.line([(x, y), (x + w, y)], fill=colour, width=weight)


def draw_badge(d, x, y, label, font):
    """Verification badge (coloured chip with white text); returns width."""
    bg = BADGE_COLOURS.get(label, (90, 90, 90))
    tw = d.textlength(label, font=font)
    pad = 5
    d.rectangle([x, y, x + tw + pad * 2, y + 13], fill=bg)
    d.text((x + pad, y + 6), label, font=font, fill=(255, 255, 255),
           anchor="lm")
    return tw + pad * 2


def badge_width(d, label, font):
    """Width of a verification badge (text plus padding)."""
    return d.textlength(label, font=font) + 10


def day_strings(data):
    """Return (long date, UPPER date) from data.json's day + edition date."""
    year, month, day = data["edition_date"].split("-")
    long_date = "%s %d %s %s" % (data["day_name"], int(day),
                                MONTHS[int(month) - 1], year)
    upper_date = "%s %d %s %s" % (data["day_name"].upper(), int(day),
                                 MONTHS[int(month) - 1].upper(), year)
    return long_date, upper_date


def big_panel(d, p, x, y, w):
    """One large illustrated story panel; returns the height it used."""
    art_h = 92
    scene = PANEL_SCENES.get(p["n"], "skyline")
    draw_scene(d, scene, x, y, w, art_h)
    d.ellipse([x + 6, y + 6, x + 30, y + 30], fill=NAVY,
              outline=(255, 255, 255), width=2)
    d.text((x + 18, y + 18), str(p["n"]), font=get_font(SANS_BOLD, 14),
           fill=(255, 255, 255), anchor="mm")
    caption = PANEL_CAPTIONS.get(p["n"], "")
    if caption:
        cf = get_font(SANS_BOLD, 10)
        tw = d.textlength(caption, font=cf)
        d.rectangle([x + w - tw - 12, y + art_h - 20, x + w, y + art_h],
                    fill=(17, 17, 17))
        d.text((x + w - 6, y + art_h - 10), caption, font=cf,
               fill=(255, 214, 90), anchor="rm")
    ty = y + art_h + 5
    kf = get_font(SANS_BOLD, 10)
    kicker = p["kicker"].replace(" - ", " \u00b7 ")
    d.text((x, ty + 5), kicker, font=kf, fill=RED, anchor="lm")
    bw = badge_width(d, p["verify"], get_font(SANS_BOLD, 8))
    draw_badge(d, x + w - bw, ty - 1, p["verify"], get_font(SANS_BOLD, 8))
    ty += 15
    headline = title_case(p["headline"])
    hf = get_font(SERIF_BLACK, 19)
    lines, hf = shrink_wrap(d, headline, hf, w, 3)
    for line in lines:
        d.text((x, ty), line, font=hf, fill=INK)
        ty += hf.size + 2
    ty += 1
    bf = get_font(SANS, 11)
    for line in wrap_text(d, p["body"], bf, w)[:2]:
        d.text((x, ty), line, font=bf, fill=(40, 40, 40))
        ty += bf.size + 3
    wf = get_font(SERIF_ITALIC, 11)
    why = clip_text(d, "WHY IT MATTERS  " + p["why"], wf, w)
    d.text((x, ty), why, font=wf, fill=(60, 60, 60))
    ty += wf.size + 3
    sf = get_font(SANS, 9)
    d.text((x, ty), "(%s)   %s UTC" % (p["source"], p["utc"]), font=sf,
           fill=GREY)
    ty += sf.size + 2
    return ty - y


def small_panel(d, p, x, y, w):
    """One small illustrated story panel; returns the height it used."""
    art_h = 40
    scene = PANEL_SCENES.get(p["n"], "skyline")
    draw_scene(d, scene, x, y, w, art_h)
    d.rectangle([x + 4, y + 4, x + 22, y + 22], fill=NAVY)
    d.text((x + 13, y + 13), str(p["n"]), font=get_font(SANS_BOLD, 11),
           fill=(255, 255, 255), anchor="mm")
    ty = y + art_h + 5
    kf = get_font(SANS_BOLD, 9)
    kicker = p["kicker"].replace(" - ", " \u00b7 ")
    d.text((x, ty + 5), kicker, font=kf, fill=RED, anchor="lm")
    bw = badge_width(d, p["verify"], get_font(SANS_BOLD, 8))
    draw_badge(d, x + w - bw, ty - 1, p["verify"], get_font(SANS_BOLD, 8))
    ty += 15
    headline = title_case(p["headline"])
    hf = get_font(SERIF_BLACK, 13)
    lines, hf = shrink_wrap(d, headline, hf, w, 2)
    for line in lines:
        d.text((x, ty), line, font=hf, fill=INK)
        ty += hf.size + 2
    ty += 1
    bf = get_font(SANS, 10)
    for line in wrap_text(d, p["body"], bf, w)[:2]:
        d.text((x, ty), line, font=bf, fill=(40, 40, 40))
        ty += bf.size + 3
    sf = get_font(SANS, 8)
    d.text((x, ty), "(%s)" % p["source"], font=sf, fill=GREY)
    ty += sf.size + 2
    return ty - y


def build_page(data):
    """Draw the whole front page from data.json; returns the image."""
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    panels = data["panels"]
    also = data["also"]
    long_date, upper_date = day_strings(data)
    y = 9
    # ---- top strip ----
    d.text((MARGIN, y + 7), data["title"], font=get_font(SANS_BOLD, 12),
           fill=NAVY, anchor="lm")
    n_stories = len(panels) + len(also)
    fields = len({p["topic"] for p in panels})
    right = ("%d DATED STORIES \u00b7 %d REGIONS \u00b7 %d FIELDS \u2014 "
             "ALL FROM %s" % (n_stories, len(data["regions"]), fields,
                              upper_date))
    d.text((W - MARGIN, y + 7), right, font=get_font(SANS_BOLD, 11),
           fill=INK, anchor="rm")
    y += 16
    draw_rule(d, MARGIN, y, CW, 2)
    y += 4
    # ---- big serif date ----
    d.text((W // 2, y + 27), long_date, font=get_font(SERIF_BLACK, 54),
           fill=INK, anchor="mm")
    y += 58
    # ---- red italic sub-headline ----
    sub = "  \u00b7  ".join(SUB_LINES)
    d.text((W // 2, y + 10), sub, font=get_font(SERIF_ITALIC, 17), fill=RED,
           anchor="mm")
    y += 22
    draw_rule(d, MARGIN, y, CW, 2)
    y += 5
    # ---- stat strip ----
    stats = data["stats"]
    cell = CW // len(stats)
    for i, s in enumerate(stats):
        cx = MARGIN + i * cell
        d.text((cx + cell // 2, y + 12), s["value"],
               font=get_font(SERIF_BLACK, 24), fill=INK, anchor="mm")
        lf = get_font(SANS, 9)
        ly = y + 26
        for line in wrap_text(d, s["label"], lf, cell - 10)[:2]:
            d.text((cx + cell // 2, ly), line, font=lf, fill=(60, 60, 60),
                   anchor="ma")
            ly += 11
        if i:
            d.line([(cx, y + 4), (cx, y + 36)], fill=(180, 175, 160), width=1)
    y += 42
    draw_rule(d, MARGIN, y, CW, 1)
    y += 3
    # ---- region strip ----
    rf = get_font(SANS_BOLD, 10)
    rx = MARGIN
    for r in data["regions"]:
        label = "%s %d" % (r["name"], r["count"])
        tw = d.textlength(label, font=rf)
        col = REGION_COLOURS.get(r["name"], (90, 90, 90))
        d.rectangle([rx, y, rx + tw + 12, y + 18], fill=col)
        d.text((rx + 6, y + 9), label, font=rf, fill=(255, 255, 255),
               anchor="lm")
        rx += tw + 12 + 4
    y += 22
    draw_rule(d, MARGIN, y, CW, 1)
    y += 3
    # ---- timeline strip ----
    d.text((MARGIN, y + 8), "THE DAY IN UTC", font=get_font(SANS_BOLD, 10),
           fill=NAVY, anchor="lm")
    tx = MARGIN + 108
    items = []
    for t in data["timeline"]:
        label = SHORT_LABELS.get(t["time"], t["event"])
        if len(label) > 16:
            label = label[:16].rsplit(" ", 1)[0] + "\u2026"
        items.append("%s %s" % (t["time"], label))
    tl = "   \u00b7   ".join(items)
    tl = clip_text(d, tl, get_font(SANS, 10), W - MARGIN - tx)
    d.text((tx, y + 8), tl, font=get_font(SANS, 10), fill=INK, anchor="lm")
    y += 20
    draw_rule(d, MARGIN, y, CW, 2)
    y += 6
    # ---- 3 big panels ----
    gap = 12
    bw = (CW - 2 * gap) // 3
    big_h = 0
    for i, p in enumerate(panels[:3]):
        h = big_panel(d, p, MARGIN + i * (bw + gap), y, bw)
        big_h = max(big_h, h)
    y += big_h + 6
    draw_rule(d, MARGIN, y, CW, 1)
    y += 6
    # ---- 8 small panels, 2 rows x 4 ----
    sw = (CW - 3 * gap) // 4
    for row in range(2):
        row_h = 0
        for col in range(4):
            p = panels[3 + row * 4 + col]
            h = small_panel(d, p, MARGIN + col * (sw + gap), y, sw)
            row_h = max(row_h, h)
        y += row_h + 5
    draw_rule(d, MARGIN, y, CW, 1)
    y += 5
    # ---- map + also ----
    sec_top = y
    map_w = 330
    d.text((MARGIN, y + 7), "WHERE IT HAPPENED",
           font=get_font(SANS_BOLD, 12), fill=INK, anchor="lm")
    d.text((MARGIN + map_w, y + 7),
           "numbers match pictures 1\u2013%d" % len(panels),
           font=get_font(SANS, 9), fill=GREY, anchor="rm")
    y += 18
    map_h = 120
    worldmap.draw_map(d, MARGIN, y, map_w, map_h)
    pf = get_font(SANS_BOLD, 8)
    seen = {}
    placed = []
    for p in panels:
        px, py = worldmap.project(p["lat"], p["lon"], MARGIN, y, map_w, map_h)
        key = (round(p["lat"], 1), round(p["lon"], 1))
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            px += 13 * (seen[key] - 1)
        for qx, qy in placed:
            if abs(px - qx) < 15 and abs(py - qy) < 15:
                px += 15
                py -= 11
        placed.append((px, py))
        worldmap.draw_pin(d, px, py, p["n"], pf, radius=7)
    map_bottom = y + map_h
    ly = map_bottom + 4
    lf = get_font(SANS, 9)
    for i, r in enumerate(data["regions"]):
        col = REGION_COLOURS.get(r["name"], (90, 90, 90))
        lx = MARGIN + (i % 3) * 112
        if i % 3 == 0 and i:
            ly += 12
        d.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=col)
        d.text((lx + 10, ly + 5), "%s (%d)" % (r["name"], r["count"]),
               font=lf, fill=INK, anchor="lm")
    # also list, right of map
    ax = MARGIN + map_w + 16
    aw = W - MARGIN - ax
    ay = sec_top
    d.text((ax, ay + 7),
           "ALSO ON %s \u2014 %d MORE DATED STORIES"
           % (upper_date.rsplit(" ", 1)[0], len(also)),
           font=get_font(SANS_BOLD, 12), fill=INK, anchor="lm")
    ay += 20
    col_w = (aw - 12) // 2
    af = get_font(SANS, 10)
    abf = get_font(SANS_BOLD, 10)
    half = (len(also) + 1) // 2
    for i, a in enumerate(also):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        ix = ax + col * (col_w + 12)
        iy = ay + row * 13
        d.text((ix, iy), str(a["n"]), font=abf, fill=RED)
        nw = d.textlength(str(a["n"]), font=abf)
        text = "%s: %s (%s)" % (a["city"], a["headline"], a["source"])
        text = clip_text(d, text, af, col_w - nw - 6)
        d.text((ix + nw + 4, iy), text, font=af, fill=INK)
    y = max(map_bottom + 4 + ((len(data["regions"]) + 2) // 3) * 12,
            ay + half * 13)
    y += 6
    draw_rule(d, MARGIN, y, CW, 1)
    y += 4
    # ---- HOW SURE ----
    d.text((MARGIN, y + 6),
           "HOW SURE:  OFFICIAL = authority record  \u00b7  "
           "CONFIRMED = 2+ wires  \u00b7  CLAIM = unverified side "
           "\u2014 sources named in every story",
           font=get_font(SANS, 9), fill=(60, 60, 60), anchor="lm")
    y += 16
    # ---- DATE CHECK ----
    dc = [e if len(e) <= 50 else e[:50].rsplit(" ", 1)[0] + "\u2026"
          for e in data["date_check"]["excluded"]]
    dcf = get_font(SANS, 9)
    dcb = get_font(SANS_BOLD, 10)
    label = "DATE CHECK  "
    lw = d.textlength(label, font=dcb)
    text = "Left out as other days' news: " + "; ".join(dc) + "."
    lines = wrap_text(d, text, dcf, CW - lw - 8)
    box_h = max(22, len(lines) * 12 + 6)
    d.rectangle([MARGIN, y, MARGIN + CW, y + box_h], outline=RED, width=2)
    d.text((MARGIN + 6, y + box_h // 2), label, font=dcb, fill=RED,
           anchor="lm")
    ly = y + 6
    for line in lines:
        d.text((MARGIN + 6 + lw, ly), line, font=dcf, fill=INK)
        ly += 12
    y += box_h + 5
    # ---- footer ----
    d.text((W // 2, y + 6),
           "Every story happened or was first reported %s" % long_date,
           font=get_font(SANS_BOLD, 10), fill=INK, anchor="ma")
    y += 14
    srcs = "Original vector art & map  \u00b7  Sources: " + data["sources"]
    srcs = clip_text(d, srcs, get_font(SANS, 9), CW)
    d.text((W // 2, y + 5), srcs, font=get_font(SANS, 9), fill=GREY,
           anchor="ma")
    y += 12
    print("final y = %d (canvas %d)" % (y, H))
    assert y <= H, "layout overflow: final y %d > %d" % (y, H)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = build_page(data)
    out = os.path.join(here, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, img.size[0],
                                          img.size[1]))
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
