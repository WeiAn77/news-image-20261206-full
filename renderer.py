"""Broadsheet renderer for news-image-20261206 (full rebuild).

Reads data.json (11 illustrated panels, 20 also-stories, stats, timeline,
regions, date check) and draws a 1024x1024 front page with PIL only.
Layout follows the winning pattern of news-image-20261126 top 1-2:
masthead + big serif date + 3-story sub-headline, 6-stat strip, region
strip, UTC timeline, 3 large illustrated panels, 8 small illustrated
panels, dot world map with numbered pins, numbered also-list, DATE CHECK,
footer. All pictures are drawn in code (scenes.py / map.py).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map as worldmap
from scenes import draw_scene, PANEL_SCENES, PANEL_CAPTIONS, set_label_font

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996

PAPER = (248, 243, 232)
INK = (17, 17, 17)
NAVY = (11, 42, 91)
RED = (176, 30, 36)
GREY = (90, 90, 88)
RULE = (60, 60, 60)

FDIR = "/usr/share/fonts/truetype"
SERIF_BLACK = f"{FDIR}/noto/NotoSerifDisplay-Black.ttf"
SERIF_BOLD = f"{FDIR}/noto/NotoSerifDisplay-Bold.ttf"
SERIF = f"{FDIR}/noto/NotoSerif-Regular.ttf"
SERIF_IT = f"{FDIR}/noto/NotoSerifDisplay-Italic.ttf"
SANS = f"{FDIR}/noto/NotoSans-Regular.ttf"
SANS_BOLD = f"{FDIR}/noto/NotoSans-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


REGION_COLOURS = {
    "North America": (31, 78, 121), "Europe": (46, 107, 52),
    "East & SE Asia": (179, 84, 30), "Middle East": (123, 45, 139),
    "Sub-Saharan Africa": (166, 124, 0), "South Asia": (192, 57, 43),
    "North Africa": (14, 124, 123), "Latin America": (74, 124, 89),
    "Oceania": (91, 127, 166), "Global": (90, 90, 90),
}

BADGE = {"CONFIRMED": (34, 120, 60), "OFFICIAL": (11, 42, 91),
         "CLAIM": (200, 140, 20)}

KEEP_UPPER = {"EU", "US", "UK", "AI", "CSI", "NFL", "IORA", "ECB", "CSI",
              "NASA", "ISS", "Gaza", "Macy's"}
SMALL_WORDS = {"a", "an", "the", "and", "or", "of", "to", "in", "on", "at",
               "as", "by", "for", "with", "hits", "hit"}


def titlecase(headline):
    """ALL-CAPS headline -> Title Case, keeping acronyms upper-case."""
    words = headline.split()
    out = []
    for i, w in enumerate(words):
        clean = w.strip(".,;:!?\"'")
        if clean.upper() in KEEP_UPPER or clean in ("980,000", "1,705"):
            out.append(w)
        elif i > 0 and clean.lower() in SMALL_WORDS and clean.lower() not in ("hits",):
            out.append(w.lower())
        elif clean.replace(",", "").replace(".", "").isdigit():
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:].lower() if w else w)
    return " ".join(out)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, max_w, max_lines):
    """Wrap text; if it overflows max_lines, shrink the font one step."""
    lines = wrap(d, text, fnt, max_w)
    size = fnt.size
    path = fnt.path
    while len(lines) > max_lines and size > 9:
        size -= 1
        fnt = font(path, size)
        lines = wrap(d, text, fnt, max_w)
    return lines, fnt


def trunc(d, text, fnt, max_w, ell="..."):
    """Truncate to fit max_w, cutting at a word boundary where possible."""
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + ell, font=fnt) > max_w:
        text = text[:-1]
    text = text.strip()
    if " " in text:
        text = text.rsplit(" ", 1)[0]
    return text + ell


def rule(d, x, y, w, weight=2, colour=RULE):
    d.line([(x, y), (x + w, y)], fill=colour, width=weight)


def badge(d, x, y, text, fnt):
    """Verification badge, top-left anchored; returns its width."""
    bg = BADGE.get(text, (90, 90, 90))
    tw = d.textlength(text, font=fnt)
    pad = 5
    d.rectangle([x, y, x + tw + pad * 2, y + 13], fill=bg)
    d.text((x + pad, y + 6), text, font=fnt, fill=(255, 255, 255), anchor="lm")
    return tw + pad * 2


SUBHEAD = {1: "Gambia votes in 7-way race", 2: "Ukraine rations power",
           3: "First US execution since 1961"}

# Short timeline labels (time -> ≤16 chars) so all 7 fit on one line.
TIMELINE_SHORT = {
    "01:01": "Bitcoin $43,984", "04:00": "Ukraine cuts on",
    "08:00": "Gambia votes", "12:30": "Chelsea v Reds",
    "14:00": "WWC second legs", "17:00": "Gambia polls end",
    "19:00": "Hasan executed",
}


def draw_panel(d, p, x, y, w, big):
    """One illustrated story panel. Returns height used."""
    art_h = 92 if big else 40
    scene = PANEL_SCENES.get(p["n"], "skyline")
    draw_scene(d, scene, x, y, w, art_h)
    # number badge on the art
    if big:
        d.ellipse([x + 6, y + 6, x + 30, y + 30], fill=NAVY,
                  outline=(255, 255, 255), width=2)
        d.text((x + 18, y + 18), str(p["n"]), font=font(SANS_BOLD, 14),
               fill=(255, 255, 255), anchor="mm")
        cap = PANEL_CAPTIONS.get(p["n"], "")
        if cap:
            cf = font(SANS_BOLD, 10)
            tw = d.textlength(cap, font=cf)
            d.rectangle([x + w - tw - 12, y + art_h - 20, x + w, y + art_h],
                        fill=(17, 17, 17))
            d.text((x + w - 6, y + art_h - 10), cap, font=cf,
                   fill=(255, 214, 90), anchor="rm")
    else:
        d.rectangle([x + 4, y + 4, x + 22, y + 22], fill=NAVY)
        d.text((x + 13, y + 13), str(p["n"]), font=font(SANS_BOLD, 11),
               fill=(255, 255, 255), anchor="mm")
    ty = y + art_h + 5
    # kicker + badge
    kf = font(SANS_BOLD, 10 if big else 9)
    kicker = p["kicker"].replace(" - ", " · ")
    d.text((x, ty + 5), kicker, font=kf, fill=RED, anchor="lm")
    bw = badge(d, x + w - 62, ty - 1, p["verify"], font(SANS_BOLD, 8))
    ty += 15
    # headline
    hl = titlecase(p["headline"])
    hf = font(SERIF_BLACK, 19 if big else 13)
    lines, hf = fit_lines(d, hl, hf, w, 3 if big else 2)
    for ln in lines:
        d.text((x, ty), ln, font=hf, fill=INK)
        ty += hf.size + 2
    ty += 1
    # body
    bf = font(SANS, 11 if big else 10)
    blines = wrap(d, p["body"], bf, w)
    for ln in blines[:2]:
        d.text((x, ty), ln, font=bf, fill=(40, 40, 40))
        ty += bf.size + 3
    if big:
        # WHY IT MATTERS — one line, truncated
        wf = font(SERIF_IT, 11)
        why = trunc(d, "WHY IT MATTERS  " + p["why"], wf, w)
        d.text((x, ty), why, font=wf, fill=(60, 60, 60))
        ty += wf.size + 3
    # source
    sf = font(SANS, 9 if big else 8)
    src = f"({p['source']})"
    if big:
        src += f"   {p['utc']} UTC"
    d.text((x, ty), src, font=sf, fill=GREY)
    ty += sf.size + 2
    return ty - y


def render(data):
    set_label_font(font(SANS_BOLD, 13))
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    panels = data["panels"]
    also = data["also"]
    y = 9
    # ---- top strip ----
    f_top = font(SANS_BOLD, 12)
    d.text((MARGIN, y + 7), "THE WORLD IN ONE DAY", font=f_top, fill=NAVY,
           anchor="lm")
    n_stories = len(panels) + len(also)
    fields = len({p["topic"] for p in panels})
    right = (f"{n_stories} DATED STORIES · {len(data['regions'])} REGIONS · "
             f"{fields} FIELDS — ALL FROM SATURDAY 5 DECEMBER 2026")
    d.text((W - MARGIN, y + 7), right, font=font(SANS_BOLD, 11), fill=INK,
           anchor="rm")
    y += 16
    rule(d, MARGIN, y, CW, 2)
    y += 4
    # ---- big serif date ----
    df = font(SERIF_BLACK, 54)
    d.text((W // 2, y + 27), "Sunday 6 December 2026", font=df, fill=INK,
           anchor="mm")
    y += 58
    # ---- red italic sub-headline ----
    sub = "  ·  ".join(SUBHEAD.get(p["n"], titlecase(p["headline"]))
                       for p in panels[:3])
    sf = font(SERIF_IT, 17)
    d.text((W // 2, y + 10), sub, font=sf, fill=RED, anchor="mm")
    y += 22
    rule(d, MARGIN, y, CW, 2)
    y += 5
    # ---- stat strip ----
    stats = data["stats"]
    cell = CW // len(stats)
    for i, s in enumerate(stats):
        cx = MARGIN + i * cell
        vf = font(SERIF_BLACK, 24)
        d.text((cx + cell // 2, y + 12), s["value"], font=vf, fill=INK,
               anchor="mm")
        lf = font(SANS, 9)
        lab = wrap(d, s["label"], lf, cell - 10)
        ly = y + 26
        for ln in lab[:2]:
            d.text((cx + cell // 2, ly), ln, font=lf, fill=(60, 60, 60),
                   anchor="ma")
            ly += 11
        if i:
            d.line([(cx, y + 4), (cx, y + 36)], fill=(180, 175, 160), width=1)
    y += 42
    rule(d, MARGIN, y, CW, 1)
    y += 3
    # ---- region strip ----
    rf = font(SANS_BOLD, 10)
    rx = MARGIN
    for r in data["regions"]:
        label = f"{r['name']} {r['count']}"
        tw = d.textlength(label, font=rf)
        col = REGION_COLOURS.get(r["name"], (90, 90, 90))
        d.rectangle([rx, y, rx + tw + 12, y + 18], fill=col)
        d.text((rx + 6, y + 9), label, font=rf, fill=(255, 255, 255),
               anchor="lm")
        rx += tw + 12 + 4
    y += 22
    rule(d, MARGIN, y, CW, 1)
    y += 3
    # ---- timeline strip ----
    tf = font(SANS_BOLD, 10)
    d.text((MARGIN, y + 8), "THE DAY IN UTC", font=tf, fill=NAVY, anchor="lm")
    tx = MARGIN + 108
    items = []
    for t in data["timeline"]:
        ev = TIMELINE_SHORT.get(t["time"], t["event"])
        if len(ev) > 16:
            ev = ev[:16].rsplit(" ", 1)[0] + "…"
        items.append(f"{t['time']} {ev}")
    tl = "   ·   ".join(items)
    lf = font(SANS, 10)
    tl = trunc(d, tl, lf, W - MARGIN - tx)
    d.text((tx, y + 8), tl, font=lf, fill=INK, anchor="lm")
    y += 20
    rule(d, MARGIN, y, CW, 2)
    y += 6
    # ---- 3 big panels ----
    gap = 12
    bw = (CW - 2 * gap) // 3
    big_h = 0
    for i, p in enumerate(panels[:3]):
        h = draw_panel(d, p, MARGIN + i * (bw + gap), y, bw, big=True)
        big_h = max(big_h, h)
    y += big_h + 6
    rule(d, MARGIN, y, CW, 1)
    y += 6
    # ---- 8 small panels, 2 rows x 4 ----
    sw = (CW - 3 * gap) // 4
    for row in range(2):
        row_h = 0
        for col in range(4):
            p = panels[3 + row * 4 + col]
            h = draw_panel(d, p, MARGIN + col * (sw + gap), y, sw, big=False)
            row_h = max(row_h, h)
        y += row_h + 5
    rule(d, MARGIN, y, CW, 1)
    y += 5
    # ---- map + also ----
    sec_top = y
    map_w = 330
    d.text((MARGIN, y + 7), "WHERE IT HAPPENED", font=font(SANS_BOLD, 12),
           fill=INK, anchor="lm")
    d.text((MARGIN + map_w, y + 7),
           f"numbers match pictures 1–{len(panels)}",
           font=font(SANS, 9), fill=GREY, anchor="rm")
    y += 18
    map_h = 120
    worldmap.draw_dot_map(d, MARGIN, y, map_w, map_h, dot_colour=(70, 80, 92),
                          sea_colour=(226, 232, 238))
    pf = font(SANS_BOLD, 8)
    seen = {}
    placed = []
    for p in panels:
        px, py = worldmap.pin_xy(MARGIN, y, map_w, map_h, p["lat"], p["lon"])
        key = (round(p["lat"], 1), round(p["lon"], 1))
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:  # same city twice: nudge the pin so both show
            px += 13 * (seen[key] - 1)
        # declutter: keep pins from covering each other (Europe cluster)
        for qx, qy in placed:
            if abs(px - qx) < 15 and abs(py - qy) < 15:
                px += 15
                py -= 11
        placed.append((px, py))
        worldmap.draw_pin(d, px, py, p["n"], pf, radius=7)
    map_bottom = y + map_h
    # legend under map: 3 columns
    ly = map_bottom + 4
    lf = font(SANS, 9)
    for i, r in enumerate(data["regions"]):
        col = REGION_COLOURS.get(r["name"], (90, 90, 90))
        lx = MARGIN + (i % 3) * 112
        if i % 3 == 0 and i:
            ly += 12
        d.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=col)
        d.text((lx + 10, ly + 5), f"{r['name']} ({r['count']})", font=lf,
               fill=INK, anchor="lm")
    # also list, right of map
    ax = MARGIN + map_w + 16
    aw = W - MARGIN - ax
    ay = sec_top
    d.text((ax, ay + 7),
           f"ALSO ON SATURDAY 5 DECEMBER — {len(also)} MORE DATED STORIES",
           font=font(SANS_BOLD, 12), fill=INK, anchor="lm")
    ay += 20
    col_w = (aw - 12) // 2
    af = font(SANS, 10)
    abf = font(SANS_BOLD, 10)
    half = (len(also) + 1) // 2
    for i, a in enumerate(also):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        ix = ax + col * (col_w + 12)
        iy = ay + row * 13
        d.text((ix, iy), f"{a['n']}", font=abf, fill=RED)
        nw = d.textlength(str(a["n"]), font=abf)
        text = f"{a['city']}: {a['headline']} ({a['source']})"
        text = trunc(d, text, af, col_w - nw - 6)
        d.text((ix + nw + 4, iy), text, font=af, fill=INK)
    y = max(map_bottom + 4 + ((len(data["regions"]) + 2) // 3) * 12,
            ay + half * 13)
    y += 6
    rule(d, MARGIN, y, CW, 1)
    y += 4
    # ---- HOW SURE ----
    hf = font(SANS, 9)
    d.text((MARGIN, y + 6),
           "HOW SURE:  OFFICIAL = authority record  ·  CONFIRMED = 2+ wires  ·  "
           "CLAIM = unverified side — sources named in every story",
           font=hf, fill=(60, 60, 60), anchor="lm")
    y += 16
    # ---- DATE CHECK ----
    dc = [e if len(e) <= 50 else e[:50].rsplit(" ", 1)[0] + "…"
          for e in data["date_check"]["excluded"]]
    dcf = font(SANS, 9)
    dcb = font(SANS_BOLD, 10)
    label = "DATE CHECK  "
    lw = d.textlength(label, font=dcb)
    text = "Left out as other days' news: " + "; ".join(dc) + "."
    lines = wrap(d, text, dcf, CW - lw - 8)
    box_h = max(22, len(lines) * 12 + 6)
    d.rectangle([MARGIN, y, MARGIN + CW, y + box_h], outline=RED, width=2)
    d.text((MARGIN + 6, y + box_h // 2), label, font=dcb, fill=RED, anchor="lm")
    ly = y + 6
    for ln in lines:
        d.text((MARGIN + 6 + lw, ly), ln, font=dcf, fill=INK)
        ly += 12
    y += box_h + 5
    # ---- footer ----
    ff = font(SANS_BOLD, 10)
    d.text((W // 2, y + 6),
           "Every story happened or was first reported Sunday 6 December 2026",
           font=ff, fill=INK, anchor="ma")
    y += 14
    sf = font(SANS, 9)
    srcs = "Original vector art & map  ·  Sources: " + data["sources"]
    srcs = trunc(d, srcs, sf, CW)
    d.text((W // 2, y + 5), srcs, font=sf, fill=GREY, anchor="ma")
    y += 12
    print(f"final y = {y} (canvas {H})")
    assert y <= H, f"layout overflow: final y {y} > {H}"
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = render(data)
    out = os.path.join(here, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} ({size} bytes, {img.size[0]}x{img.size[1]})")
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
