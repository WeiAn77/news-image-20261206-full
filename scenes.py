"""Code-drawn illustration scenes for the news-image-20261206 broadsheet.

Every scene is pure PIL vector drawing: no photos, no AI images, no web
assets. Each function draws one recognisable picture inside the box
(x, y, w, h) handed to it. Scenes are picked by panel topic in renderer.py.
"""
from PIL import ImageDraw

LABEL_FONT = None


def set_label_font(font):
    """Renderer sets a real TTF for in-scene text labels (e.g. the 40%)."""
    global LABEL_FONT
    LABEL_FONT = font


def _sky(d, x, y, w, h, top, bottom):
    """Vertical gradient sky drawn as horizontal bands."""
    steps = max(2, h // 4)
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.rectangle([x, y + i * h / steps, x + w, y + (i + 1) * h / steps + 1],
                    fill=c)


def _sun(d, cx, cy, r, colour=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def _stars(d, x, y, w, h, n, seed=7):
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        sx = x + rnd.random() * w
        sy = y + rnd.random() * h * 0.6
        r = rnd.choice([1, 1, 1.5])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 240))


def _buildings(d, x, y, w, h, colour, seed=3, lit=(255, 214, 90)):
    """Dark city skyline with a few lit windows, base at y+h."""
    import random
    rnd = random.Random(seed)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(14, 30)
        bh = rnd.randint(int(h * 0.25), int(h * 0.85))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=colour)
        for _ in range(rnd.randint(1, 4)):
            wx = bx + rnd.randint(2, max(3, bw - 5))
            wy = y + h - bh + rnd.randint(3, max(4, bh - 6))
            d.rectangle([wx, wy, wx + 2, wy + 3], fill=lit)
        bx += bw + rnd.randint(2, 6)


def _waves(d, x, y, w, h, colour, n=4):
    for i in range(n):
        yy = y + h * (i + 1) / (n + 1)
        amp = h * 0.08
        pts = []
        for px in range(0, int(w) + 8, 8):
            pts.append((x + px, yy + amp * ((px // 8) % 2 * 2 - 1) * 0.5))
        d.line(pts, fill=colour, width=2)


def _flag(d, x, y, w, h, stripes, canton=None):
    """Horizontal stripes; stripes = list of colours top to bottom."""
    n = len(stripes)
    for i, c in enumerate(stripes):
        d.rectangle([x, y + i * h / n, x + w, y + (i + 1) * h / n + 1], fill=c)
    if canton:
        d.rectangle([x, y, x + w * 0.4, y + h * 0.55], fill=canton)


def _eu_stars(d, cx, cy, r, colour=(255, 204, 0)):
    import math
    for i in range(12):
        a = -math.pi / 2 + i * math.pi / 6
        sx = cx + r * math.cos(a)
        sy = cy + r * math.sin(a)
        d.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5], fill=colour)


def _chart_bars(d, x, y, w, h, values, up_colour, down_colour):
    n = len(values)
    bw = w / n
    vmax = max(values)
    for i, v in enumerate(values):
        bh = h * v / vmax
        c = up_colour if i == 0 or v >= values[i - 1] else down_colour
        d.rectangle([x + i * bw + 2, y + h - bh, x + (i + 1) * bw - 2, y + h],
                    fill=c)


def scene_storm(d, x, y, w, h):
    _sky(d, x, y, w, h, (28, 34, 58), (74, 88, 120))
    _stars(d, x, y, w, h, 8, seed=11)
    # storm clouds
    for cx, cy, cw in [(0.2, 0.22, 0.42), (0.55, 0.14, 0.5), (0.78, 0.3, 0.34)]:
        d.ellipse([x + w * cx, y + h * cy, x + w * (cx + cw), y + h * (cy + 0.22)],
                  fill=(52, 60, 84))
    # lightning bolt
    bx, by = x + w * 0.62, y + h * 0.30
    d.polygon([(bx, by), (bx - 10, by + 26), (bx - 1, by + 26),
               (bx - 12, by + 52), (bx + 8, by + 20), (bx - 1, by + 20)],
              fill=(255, 220, 60))
    # rain streaks
    for i in range(26):
        rx = x + (i * 37) % int(w)
        ry = y + (i * 53) % int(h * 0.7)
        d.line([(rx, ry), (rx - 5, ry + 12)], fill=(170, 190, 220), width=1)
    # house + leaning power pole, dark street
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(16, 20, 34))
    d.polygon([(x + w * 0.10, y + h * 0.78), (x + w * 0.18, y + h * 0.62),
               (x + w * 0.26, y + h * 0.78)], fill=(38, 44, 66))
    d.rectangle([x + w * 0.12, y + h * 0.78, x + w * 0.24, y + h * 0.97],
                fill=(48, 54, 78))
    d.rectangle([x + w * 0.15, y + h * 0.83, x + w * 0.18, y + h * 0.88],
                fill=(255, 214, 90))
    d.rectangle([x + w * 0.20, y + h * 0.83, x + w * 0.23, y + h * 0.88],
                fill=(255, 214, 90))
    d.line([(x + w * 0.72, y + h * 0.55), (x + w * 0.68, y + h * 0.97)],
           fill=(20, 24, 40), width=4)
    d.line([(x + w * 0.66, y + h * 0.60), (x + w * 0.78, y + h * 0.64)],
           fill=(20, 24, 40), width=3)


def scene_drones(d, x, y, w, h):
    _sky(d, x, y, w, h, (20, 16, 34), (64, 40, 48))
    _stars(d, x, y, w, h, 14, seed=5)
    # explosion: jagged burst, not a smooth oval
    import math
    cx, cy = x + w * 0.74, y + h * 0.42
    pts = []
    for i in range(16):
        a = i * math.pi * 2 / 16
        r = h * (0.42 if i % 2 == 0 else 0.22)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.75))
    d.polygon(pts, fill=(226, 116, 40))
    d.ellipse([cx - 11, cy - 9, cx + 11, cy + 9], fill=(255, 200, 90))
    # smoke puffs above the burst
    for sx, sy, r in [(0.62, 0.16, 9), (0.72, 0.10, 11), (0.84, 0.16, 8)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(96, 88, 92))
    # drone silhouettes
    for dx, dy, s in [(0.18, 0.24, 9), (0.38, 0.14, 7), (0.52, 0.32, 8)]:
        cx, cy = x + w * dx, y + h * dy
        d.ellipse([cx - s, cy - 3, cx + s, cy + 3], fill=(12, 12, 20))
        d.line([(cx - s - 4, cy - 4), (cx - s + 4, cy - 4)], fill=(200, 200, 200), width=2)
        d.line([(cx + s - 4, cy - 4), (cx + s + 4, cy - 4)], fill=(200, 200, 200), width=2)
    # dotted flight path
    for i in range(9):
        px = x + w * (0.10 + i * 0.045)
        py = y + h * (0.55 - i * 0.028)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 120, 60))
    _buildings(d, x, y + h * 0.55, w, h * 0.45, (14, 14, 24), seed=9)


def scene_smoke(d, x, y, w, h):
    _sky(d, x, y, w, h, (96, 74, 62), (176, 128, 84))
    _sun(d, x + w * 0.78, y + h * 0.26, 13, (255, 196, 110))
    # damaged buildings
    d.rectangle([x + w * 0.05, y + h * 0.55, x + w * 0.30, y + h], fill=(52, 44, 40))
    d.polygon([(x + w * 0.05, y + h * 0.55), (x + w * 0.18, y + h * 0.42),
               (x + w * 0.30, y + h * 0.55)], fill=(52, 44, 40))
    d.rectangle([x + w * 0.38, y + h * 0.62, x + w * 0.62, y + h], fill=(62, 52, 46))
    d.rectangle([x + w * 0.70, y + h * 0.50, x + w * 0.95, y + h], fill=(46, 40, 38))
    # smoke plumes
    for cx, cy, r in [(0.18, 0.34, 16), (0.24, 0.24, 20), (0.80, 0.30, 18),
                      (0.86, 0.20, 15), (0.50, 0.38, 14)]:
        d.ellipse([x + w * cx - r, y + h * cy - r, x + w * cx + r, y + h * cy + r],
                  fill=(120, 112, 108))
    # fire glow at base
    d.polygon([(x + w * 0.42, y + h), (x + w * 0.48, y + h * 0.80),
               (x + w * 0.54, y + h)], fill=(232, 120, 40))
    d.polygon([(x + w * 0.74, y + h), (x + w * 0.80, y + h * 0.84),
               (x + w * 0.86, y + h)], fill=(232, 120, 40))


def scene_flags(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 228, 240), (240, 236, 220))
    # three flag poles: US, China, EU
    poles = [(0.16, "us"), (0.44, "cn"), (0.72, "eu")]
    for fx, kind in poles:
        px = x + w * fx
        d.line([(px, y + h * 0.18), (px, y + h * 0.92)], fill=(60, 60, 60), width=3)
        fw, fh = w * 0.20, h * 0.26
        if kind == "us":
            _flag(d, px + 2, y + h * 0.18, fw, fh,
                  [(178, 34, 52), (255, 255, 255)] * 4, canton=(60, 59, 110))
        elif kind == "cn":
            d.rectangle([px + 2, y + h * 0.18, px + 2 + fw, y + h * 0.18 + fh],
                        fill=(222, 41, 16))
            d.ellipse([px + 8, y + h * 0.20, px + 16, y + h * 0.20 + 8],
                      fill=(255, 222, 0))
        else:
            d.rectangle([px + 2, y + h * 0.18, px + 2 + fw, y + h * 0.18 + fh],
                        fill=(0, 51, 153))
            _eu_stars(d, px + 2 + fw / 2, y + h * 0.18 + fh / 2, fh * 0.30)
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(90, 100, 80))
    # big percent badge
    d.ellipse([x + w * 0.60, y + h * 0.58, x + w * 0.94, y + h * 0.94],
              fill=(176, 30, 36))
    if LABEL_FONT is not None:
        d.text((x + w * 0.77, y + h * 0.76), "40%", font=LABEL_FONT,
               fill=(255, 255, 255), anchor="mm")


def scene_chart(d, x, y, w, h, palette=((196, 30, 40), (34, 120, 60))):
    _sky(d, x, y, w, h, (240, 238, 228), (250, 248, 240))
    _chart_bars(d, x + w * 0.06, y + h * 0.30, w * 0.88, h * 0.55,
                [0.35, 0.42, 0.38, 0.55, 0.62, 0.95], palette[0], palette[1])
    # rising trend line with arrow
    pts = [(x + w * 0.08, y + h * 0.72), (x + w * 0.28, y + h * 0.60),
           (x + w * 0.48, y + h * 0.64), (x + w * 0.68, y + h * 0.42),
           (x + w * 0.90, y + h * 0.22)]
    d.line(pts, fill=(16, 60, 30), width=3)
    ax, ay = pts[-1]
    d.polygon([(ax, ay - 10), (ax + 12, ay + 2), (ax - 2, ay + 8)], fill=(16, 60, 30))
    d.line([(x, y + h * 0.85), (x + w, y + h * 0.85)], fill=(120, 120, 120), width=1)


def scene_chart_red(d, x, y, w, h):
    """Shanghai: red/gold market surge with a pagoda silhouette."""
    _sky(d, x, y, w, h, (146, 28, 28), (214, 110, 60))
    _sun(d, x + w * 0.82, y + h * 0.24, 12, (255, 222, 120))
    _chart_bars(d, x + w * 0.06, y + h * 0.34, w * 0.60, h * 0.52,
                [0.30, 0.38, 0.34, 0.52, 0.60, 0.98], (255, 222, 120), (255, 255, 255))
    # pagoda
    px = x + w * 0.74
    for i, pw in enumerate([0.16, 0.13, 0.10]):
        yy = y + h * (0.62 + i * 0.12)
        d.rectangle([px - w * pw / 2, yy, px + w * pw / 2, yy + h * 0.10],
                    fill=(90, 16, 16))
        d.polygon([(px - w * pw / 2 - 4, yy), (px, yy - 6),
                   (px + w * pw / 2 + 4, yy)], fill=(255, 222, 120))
    d.rectangle([px - 2, y + h * 0.50, px + 2, y + h * 0.62], fill=(90, 16, 16))


def scene_summit(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 42, 96), (40, 80, 150))
    # EU circle of stars, big
    _eu_stars(d, x + w * 0.30, y + h * 0.42, h * 0.30, (255, 204, 0))
    d.ellipse([x + w * 0.30 - 5, y + h * 0.42 - 5, x + w * 0.30 + 5, y + h * 0.42 + 5],
              fill=(255, 204, 0))
    # hemicycle seats
    for row, rr in enumerate([0.52, 0.66, 0.80]):
        for i in range(7 - row):
            sx = x + w * (0.56 + i * 0.065)
            sy = y + h * rr
            d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4],
                      fill=(255, 204, 0) if i % 2 else (230, 230, 230))
    # flags of members
    for i, c in enumerate([(0, 51, 153), (222, 41, 16), (0, 122, 80), (176, 30, 36)]):
        fx = x + w * (0.56 + i * 0.11)
        d.line([(fx, y + h * 0.30), (fx, y + h * 0.52)], fill=(240, 240, 240), width=2)
        d.rectangle([fx + 1, y + h * 0.30, fx + w * 0.09, y + h * 0.30 + 12], fill=c)
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(12, 28, 64))


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 222, 196), (246, 240, 224))
    _sun(d, x + w * 0.85, y + h * 0.22, 11, (255, 200, 80))
    # classical parliament: columns + pediment
    d.rectangle([x + w * 0.12, y + h * 0.30, x + w * 0.88, y + h * 0.88],
                fill=(196, 180, 150))
    d.polygon([(x + w * 0.08, y + h * 0.30), (x + w * 0.50, y + h * 0.12),
               (x + w * 0.92, y + h * 0.30)], fill=(176, 158, 126))
    for i in range(5):
        cx = x + w * (0.20 + i * 0.15)
        d.rectangle([cx - 5, y + h * 0.36, cx + 5, y + h * 0.80], fill=(240, 232, 214))
    d.rectangle([x + w * 0.12, y + h * 0.80, x + w * 0.88, y + h * 0.88],
                fill=(160, 140, 108))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(120, 140, 100))
    # flag on top
    d.line([(x + w * 0.50, y + h * 0.02), (x + w * 0.50, y + h * 0.12)],
           fill=(60, 60, 60), width=2)
    d.rectangle([x + w * 0.50, y + h * 0.02, x + w * 0.62, y + h * 0.09],
                fill=(176, 30, 36))


def scene_boat(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 190, 214), (214, 228, 238))
    _sun(d, x + w * 0.80, y + h * 0.20, 11, (255, 214, 110))
    # sea
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(28, 84, 128))
    _waves(d, x, y + h * 0.52, w, h * 0.48, (160, 200, 230), n=3)
    # small overloaded boat
    bx, by = x + w * 0.30, y + h * 0.56
    d.polygon([(bx, by), (bx + w * 0.42, by), (bx + w * 0.36, by + 14),
               (bx + w * 0.06, by + 14)], fill=(90, 52, 32))
    for i in range(5):
        px = bx + w * (0.06 + i * 0.07)
        d.ellipse([px, by - 9, px + 7, by - 2], fill=(30, 30, 40))
    # life ring floating
    rx, ry = x + w * 0.80, y + h * 0.72
    d.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], outline=(255, 255, 255), width=4)
    d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], outline=(255, 90, 60), width=3)
    # gulls
    for gx, gy in [(0.55, 0.18), (0.65, 0.26)]:
        d.arc([x + w * gx - 8, y + h * gy - 5, x + w * gx + 8, y + h * gy + 5],
              200, 340, fill=(40, 40, 40), width=2)


def scene_chip(d, x, y, w, h):
    _sky(d, x, y, w, h, (24, 28, 48), (52, 64, 96))
    # laptop
    d.rectangle([x + w * 0.18, y + h * 0.22, x + w * 0.82, y + h * 0.72],
                fill=(16, 18, 30), outline=(150, 160, 190), width=2)
    d.rectangle([x + w * 0.22, y + h * 0.26, x + w * 0.78, y + h * 0.68],
                fill=(10, 40, 60))
    # code lines on screen
    for i, ln in enumerate([0.55, 0.38, 0.62, 0.30]):
        yy = y + h * (0.32 + i * 0.09)
        d.rectangle([x + w * 0.26, yy, x + w * (0.26 + ln), yy + 4],
                    fill=(90, 220, 140))
    d.polygon([(x + w * 0.12, y + h * 0.72), (x + w * 0.88, y + h * 0.72),
               (x + w * 0.94, y + h * 0.82), (x + w * 0.06, y + h * 0.82)],
              fill=(120, 130, 150))
    # shield badge
    sx, sy = x + w * 0.78, y + h * 0.30
    d.polygon([(sx, sy - 12), (sx + 11, sy - 7), (sx + 11, sy + 4),
               (sx, sy + 13), (sx - 11, sy + 4), (sx - 11, sy - 7)],
              fill=(255, 204, 0))
    d.line([(sx - 5, sy), (sx - 1, sy + 5), (sx + 6, sy - 4)], fill=(20, 20, 20),
           width=2)


def scene_space(d, x, y, w, h):
    _sky(d, x, y, w, h, (8, 10, 30), (28, 34, 72))
    _stars(d, x, y, w, h, 22, seed=21)
    # Kuiper belt: ring of dots
    cx, cy = x + w * 0.50, y + h * 0.55
    for i in range(26):
        import math
        a = i * math.pi * 2 / 26
        px = cx + w * 0.44 * math.cos(a)
        py = cy + h * 0.30 * math.sin(a)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(180, 200, 235))
    # comet with tail
    d.line([(x + w * 0.18, y + h * 0.30), (x + w * 0.42, y + h * 0.46)],
           fill=(200, 220, 255), width=3)
    d.ellipse([x + w * 0.40, y + h * 0.42, x + w * 0.48, y + h * 0.50],
              fill=(255, 240, 200))
    # water drop
    dx, dy = x + w * 0.72, y + h * 0.68
    d.polygon([(dx, dy - 14), (dx + 10, dy + 4), (dx - 10, dy + 4)], fill=(90, 180, 235))
    d.ellipse([dx - 10, dy - 2, dx + 10, dy + 12], fill=(90, 180, 235))
    # planet
    d.ellipse([x + w * 0.08, y + h * 0.62, x + w * 0.26, y + h * 0.80],
              fill=(90, 140, 200))
    d.line([(x + w * 0.04, y + h * 0.72), (x + w * 0.30, y + h * 0.68)],
           fill=(220, 220, 220), width=2)


def scene_stadium(d, x, y, w, h):
    _sky(d, x, y, w, h, (18, 32, 66), (44, 76, 130))
    # floodlights
    for fx in [0.12, 0.88]:
        d.line([(x + w * fx, y + h * 0.10), (x + w * fx, y + h * 0.55)],
               fill=(200, 200, 200), width=3)
        d.ellipse([x + w * fx - 9, y + h * 0.06, x + w * fx + 9, y + h * 0.16],
                  fill=(255, 240, 180))
    # stands
    d.rectangle([x, y + h * 0.42, x + w, y + h * 0.62], fill=(120, 30, 40))
    for i in range(14):
        d.ellipse([x + w * (0.04 + i * 0.066), y + h * 0.48, x + w * (0.04 + i * 0.066) + 4,
                   y + h * 0.48 + 5], fill=(255, 255, 255))
    # field
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(34, 130, 60))
    for i in range(5):
        d.line([(x, y + h * (0.68 + i * 0.07)), (x + w, y + h * (0.68 + i * 0.07))],
               fill=(255, 255, 255), width=1)
    # goalposts + ball
    d.line([(x + w * 0.44, y + h * 0.62), (x + w * 0.44, y + h * 0.80)],
           fill=(255, 220, 60), width=3)
    d.line([(x + w * 0.56, y + h * 0.62), (x + w * 0.56, y + h * 0.80)],
           fill=(255, 220, 60), width=3)
    d.line([(x + w * 0.44, y + h * 0.62), (x + w * 0.56, y + h * 0.62)],
           fill=(255, 220, 60), width=3)
    bx, by = x + w * 0.50, y + h * 0.86
    d.ellipse([bx - 7, by - 5, bx + 7, by + 5], fill=(139, 90, 43))
    d.line([(bx - 7, by), (bx + 7, by)], fill=(255, 255, 255), width=1)


def scene_gas(d, x, y, w, h):
    """LNG carrier with spherical Moss tanks + flare stack at a terminal."""
    _sky(d, x, y, w, h, (250, 214, 170), (238, 190, 140))
    _sun(d, x + w * 0.82, y + h * 0.20, 11, (255, 236, 170))
    # sea
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(40, 96, 132))
    _waves(d, x, y + h * 0.62, w, h * 0.38, (170, 205, 230), n=2)
    # storage tanks on shore, left
    for i in range(2):
        tx = x + w * (0.05 + i * 0.11)
        d.rectangle([tx, y + h * 0.40, tx + w * 0.09, y + h * 0.62],
                    fill=(220, 220, 214), outline=(120, 120, 116))
    # LNG carrier hull + four spherical tanks (tanks sit on the deck)
    hx = x + w * 0.30
    d.polygon([(hx, y + h * 0.60), (hx + w * 0.62, y + h * 0.60),
               (hx + w * 0.58, y + h * 0.80), (hx + w * 0.04, y + h * 0.80)],
              fill=(120, 30, 34))
    for i in range(4):
        sx = hx + w * (0.08 + i * 0.135)
        sy = y + h * 0.56
        d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11],
                  fill=(245, 245, 240), outline=(150, 150, 146))
        d.arc([sx - 7, sy - 7, sx + 7, sy + 7], 200, 340,
              fill=(180, 180, 175), width=1)
    # flare stack flame
    fx = x + w * 0.94
    d.line([(fx, y + h * 0.30), (fx, y + h * 0.66)], fill=(70, 70, 70), width=3)
    d.polygon([(fx - 6, y + h * 0.32), (fx, y + h * 0.12),
               (fx + 6, y + h * 0.32)], fill=(255, 140, 40))
    d.polygon([(fx - 3, y + h * 0.30), (fx, y + h * 0.20),
               (fx + 3, y + h * 0.30)], fill=(255, 220, 90))


def scene_jets(d, x, y, w, h):
    """Two jets scrambling under a radar sweep."""
    _sky(d, x, y, w, h, (96, 122, 158), (178, 196, 216))
    _stars(d, x, y, w, h, 6, seed=31)
    # radar arcs, bottom left
    for r in [14, 26, 38]:
        d.arc([x + w * 0.10 - r, y + h * 0.92 - r, x + w * 0.10 + r,
               y + h * 0.92 + r], 270, 360, fill=(255, 255, 255), width=2)
    # jets: delta wings climbing right
    for jx, jy, s in [(0.30, 0.55, 1.0), (0.55, 0.32, 0.8)]:
        cx, cy = x + w * jx, y + h * jy
        d.polygon([(cx + 26 * s, cy - 6 * s), (cx - 16 * s, cy - 12 * s),
                   (cx - 10 * s, cy), (cx - 16 * s, cy + 12 * s)],
                  fill=(40, 44, 56))
        d.line([(cx - 16 * s, cy), (cx - 44 * s, cy + 8 * s)],
               fill=(255, 255, 255), width=2)
    # distant drone dot + warning triangle
    d.ellipse([x + w * 0.82, y + h * 0.16, x + w * 0.82 + 6, y + h * 0.16 + 6],
              fill=(176, 30, 36))
    d.polygon([(x + w * 0.88, y + h * 0.62), (x + w * 0.96, y + h * 0.78),
               (x + w * 0.80, y + h * 0.78)], outline=(176, 30, 36), width=2)
    d.text((x + w * 0.88, y + h * 0.72), "!", fill=(176, 30, 36),
           anchor="mm")


def scene_skyline(d, x, y, w, h):
    _sky(d, x, y, w, h, (236, 224, 200), (248, 242, 228))
    _sun(d, x + w * 0.82, y + h * 0.22, 11, (255, 200, 80))
    _buildings(d, x, y + h * 0.30, w, h * 0.70, (70, 78, 96), seed=13,
               lit=(255, 230, 140))


def scene_ballot(d, x, y, w, h):
    """Gambia votes: glass marbles drop into party-coloured drums."""
    _sky(d, x, y, w, h, (214, 228, 240), (244, 238, 222))
    _sun(d, x + w * 0.84, y + h * 0.18, 10, (255, 204, 90))
    # table
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 96, 66))
    d.rectangle([x, y + h * 0.78, x + w, y + h * 0.82], fill=(150, 122, 84))
    # three voting drums (cylinders) in party colours
    colours = [(34, 120, 60), (176, 30, 36), (220, 170, 30)]
    for i, c in enumerate(colours):
        dx = x + w * (0.12 + i * 0.30)
        dw = w * 0.22
        d.rectangle([dx, y + h * 0.38, dx + dw, y + h * 0.78], fill=c)
        d.ellipse([dx, y + h * 0.32, dx + dw, y + h * 0.42], fill=(240, 240, 235))
        d.ellipse([dx + dw * 0.30, y + h * 0.34, dx + dw * 0.70, y + h * 0.40],
                  fill=(40, 40, 40))
    # a marble falling into the middle drum (centre 0.53w)
    mx = x + w * 0.53
    my = y + h * 0.02
    for i in range(3):
        d.ellipse([mx - 2, my + i * 7 - 2, mx + 2, my + i * 7 + 2],
                  fill=(120, 120, 120))
    d.ellipse([mx - 6, my + 20 - 6, mx + 6, my + 20 + 6], fill=(255, 255, 255),
              outline=(60, 60, 60), width=1)


def scene_military(d, x, y, w, h):
    """US flag on its pole; thirteen stars for the thirteen victims."""
    _sky(d, x, y, w, h, (16, 28, 64), (44, 62, 104))
    # thirteen stars
    import random
    rnd = random.Random(13)
    for _ in range(13):
        sx = x + rnd.random() * w
        sy = y + rnd.random() * h * 0.55
        d.ellipse([sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5], fill=(255, 255, 240))
    # flagpole + US flag, left
    px = x + w * 0.18
    d.line([(px, y + h * 0.10), (px, y + h * 0.92)], fill=(200, 200, 200), width=3)
    fw, fh = w * 0.44, h * 0.30
    _flag(d, px + 2, y + h * 0.10, fw, fh,
          [(178, 34, 52), (255, 255, 255)] * 4, canton=(60, 59, 110))
    # canton stars (a few dots)
    for i in range(6):
        sx = px + 6 + (i % 3) * 10
        sy = y + h * 0.12 + (i // 3) * 8
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # ground + low wall
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(20, 24, 40))
    d.rectangle([x + w * 0.55, y + h * 0.78, x + w * 0.95, y + h * 0.92],
                fill=(40, 44, 60))


def scene_crash(d, x, y, w, h):
    """Bitcoin crash: falling bars, a red downtrend, a tumbling coin."""
    _sky(d, x, y, w, h, (58, 20, 24), (120, 42, 42))
    # descending bars
    vals = [0.95, 0.80, 0.86, 0.62, 0.70, 0.48, 0.30]
    n = len(vals)
    bw = w * 0.62 / n
    for i, v in enumerate(vals):
        bh = h * 0.55 * v
        d.rectangle([x + w * 0.06 + i * bw + 2, y + h * 0.78 - bh,
                     x + w * 0.06 + (i + 1) * bw - 2, y + h * 0.78],
                    fill=(200, 60, 50) if i % 2 == 0 else (160, 40, 40))
    # downtrend line with arrow
    pts = [(x + w * 0.08, y + h * 0.18), (x + w * 0.28, y + h * 0.30),
           (x + w * 0.48, y + h * 0.28), (x + w * 0.62, y + h * 0.52)]
    d.line(pts, fill=(255, 220, 90), width=3)
    ax, ay = pts[-1]
    d.polygon([(ax - 10, ay - 2), (ax + 2, ay + 12), (ax + 8, ay - 6)],
              fill=(255, 220, 90))
    # tumbling gold coin with B
    cx, cy = x + w * 0.82, y + h * 0.30
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 204, 0),
              outline=(160, 110, 0), width=2)
    if LABEL_FONT is not None:
        d.text((cx, cy), "B", font=LABEL_FONT, fill=(120, 80, 0), anchor="mm")
    d.line([(x, y + h * 0.85), (x + w, y + h * 0.85)], fill=(120, 120, 120), width=1)


def scene_airliner(d, x, y, w, h):
    """A parked airliner on the tarmac: the fleet is grounded."""
    _sky(d, x, y, w, h, (214, 228, 240), (242, 238, 224))
    _sun(d, x + w * 0.84, y + h * 0.18, 10, (255, 204, 90))
    # tarmac
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(90, 96, 104))
    d.line([(x, y + h * 0.72), (x + w, y + h * 0.72)], fill=(255, 255, 255), width=1)
    # fuselage
    fx0, fy = x + w * 0.10, y + h * 0.42
    fw, fh = w * 0.72, h * 0.16
    d.rounded_rectangle([fx0, fy, fx0 + fw, fy + fh], radius=fh // 2,
                        fill=(245, 245, 240), outline=(120, 120, 120), width=1)
    # nose (right) + tail fin (left)
    d.polygon([(fx0 + fw, fy + fh * 0.15), (fx0 + fw + w * 0.06, fy + fh * 0.5),
               (fx0 + fw, fy + fh * 0.85)], fill=(245, 245, 240))
    d.polygon([(fx0 + w * 0.02, fy), (fx0 + w * 0.02, fy - h * 0.22),
               (fx0 + w * 0.10, fy)], fill=(176, 30, 36))
    # cheatline + windows
    d.rectangle([fx0, fy + fh * 0.62, fx0 + fw, fy + fh * 0.78], fill=(176, 30, 36))
    for i in range(9):
        wx = fx0 + w * (0.08 + i * 0.07)
        d.ellipse([wx, fy + fh * 0.25, wx + 4, fy + fh * 0.25 + 4],
                  fill=(40, 60, 90))
    # wing + engine
    d.polygon([(fx0 + w * 0.34, fy + fh), (fx0 + w * 0.46, fy + fh),
               (fx0 + w * 0.40, y + h * 0.72)], fill=(220, 220, 214))
    d.ellipse([fx0 + w * 0.38, y + h * 0.66, fx0 + w * 0.38 + 12,
               y + h * 0.66 + 8], fill=(200, 200, 194), outline=(120, 120, 120))
    # cone (parked)
    d.polygon([(x + w * 0.86, y + h * 0.72), (x + w * 0.88, y + h * 0.60),
               (x + w * 0.90, y + h * 0.72)], fill=(255, 140, 40))


def scene_shrine(d, x, y, w, h):
    """Coromoto shrine: a domed church, a tricolour flag, a crowd."""
    _sky(d, x, y, w, h, (250, 200, 150), (240, 180, 120))
    _sun(d, x + w * 0.82, y + h * 0.20, 11, (255, 220, 130))
    # church: nave + dome + cross
    cx = x + w * 0.42
    d.pieslice([cx - w * 0.20, y + h * 0.30, cx + w * 0.20, y + h * 0.60],
               180, 360, fill=(176, 30, 36))
    d.rectangle([cx - w * 0.20, y + h * 0.45, cx + w * 0.20, y + h * 0.92],
                fill=(245, 238, 220), outline=(160, 140, 110), width=1)
    d.line([(cx, y + h * 0.12), (cx, y + h * 0.30)], fill=(60, 60, 60), width=2)
    d.line([(cx - 6, y + h * 0.18), (cx + 6, y + h * 0.18)], fill=(60, 60, 60), width=2)
    # door + window
    d.rectangle([cx - 6, y + h * 0.74, cx + 6, y + h * 0.92], fill=(90, 60, 40))
    d.ellipse([cx - 4, y + h * 0.58, cx + 4, y + h * 0.58 + 8], fill=(40, 60, 90))
    # Venezuelan tricolour on a pole, right
    px = x + w * 0.78
    d.line([(px, y + h * 0.18), (px, y + h * 0.92)], fill=(60, 60, 60), width=2)
    _flag(d, px + 2, y + h * 0.18, w * 0.16, h * 0.24,
          [(255, 204, 0), (0, 51, 153), (206, 17, 38)])
    # ground, then the crowd on it
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(120, 100, 70))
    for row, yy in enumerate([0.94, 0.985]):
        for i in range(10):
            hx = x + w * (0.04 + i * 0.09 + (0.045 if row else 0))
            d.ellipse([hx, y + h * yy, hx + 6, y + h * yy + 6], fill=(40, 40, 50))


SCENES = {
    "storm": scene_storm,
    "drones": scene_drones,
    "smoke": scene_smoke,
    "flags": scene_flags,
    "chart": scene_chart,
    "chart_red": scene_chart_red,
    "summit": scene_summit,
    "parliament": scene_parliament,
    "boat": scene_boat,
    "chip": scene_chip,
    "space": scene_space,
    "stadium": scene_stadium,
    "skyline": scene_skyline,
    "gas": scene_gas,
    "jets": scene_jets,
    "ballot": scene_ballot,
    "military": scene_military,
    "crash": scene_crash,
    "airliner": scene_airliner,
    "shrine": scene_shrine,
}

# Panel number -> scene key for the 6 Dec 2026 edition.
PANEL_SCENES = {
    1: "smoke", 2: "skyline", 3: "parliament", 4: "ballot", 5: "chart",
    6: "chart_red", 7: "storm", 8: "summit", 9: "shrine",
    10: "stadium", 11: "skyline",
}

# Short caption chip shown on each panel's illustration (big panels only).
PANEL_CAPTIONS = {
    1: "5 TANKERS ABLAZE", 2: "4 KILLED, 9 HURT", 3: "MIDNIGHT DEADLINE",
    4: "BARROW 54.4%", 5: "23 HOURS A DAY", 6: "BTC $43,990",
    7: "ENHANCED RISK", 8: "6,750 DELEGATES", 9: "TIRUPATI",
    10: "PHOENIX GO TOP", 11: "HADJAR ON POLE",
}


def draw_scene(d, key, x, y, w, h):
    """Draw scene `key` into box (x, y, w, h). Unknown keys fall back to skyline."""
    fn = SCENES.get(key, scene_skyline)
    d.rectangle([x, y, x + w, y + h], fill=(230, 230, 220))
    fn(d, x, y, w, h)
