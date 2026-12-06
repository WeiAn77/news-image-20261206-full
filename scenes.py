"""Code-drawn illustrations for the news-image broadsheet.

Every scene is drawn with Pillow shapes only — no photos, no AI images,
no web assets. Each function paints one story's picture into a box
(x, y, w, h) on the given ImageDraw. `draw_scene` dispatches by key and
falls back to a plain skyline for an unknown key.

Panel-to-scene and caption-chip assignments for the 6 December 2026
edition live at the bottom of this file.
"""


def _tankers(d, x, y, w, h):
    """Burning tankers in a strait at dusk."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(122, 74, 52))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 52, 66))
    for cx, cy, r in ((0.22, 0.30, 16), (0.30, 0.20, 20), (0.72, 0.25, 18),
                      (0.80, 0.15, 14)):
        d.ellipse([x + cx * w - r, y + cy * h - r,
                   x + cx * w + r, y + cy * h + r], fill=(96, 96, 96))
    for hx in (0.08, 0.52):
        d.rectangle([x + hx * w, y + h * 0.62, x + (hx + 0.36) * w,
                     y + h * 0.78], fill=(24, 24, 28))
        d.rectangle([x + (hx + 0.26) * w, y + h * 0.50,
                     x + (hx + 0.32) * w, y + h * 0.62], fill=(24, 24, 28))
    for fx in (0.18, 0.62, 0.85):
        d.polygon([(x + fx * w, y + h * 0.60),
                   (x + (fx + 0.05) * w, y + h * 0.42),
                   (x + (fx + 0.10) * w, y + h * 0.60)],
                  fill=(232, 120, 30))


def _citynight(d, x, y, w, h):
    """A city skyline at night under a pale moon (neutral, no flag)."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 58))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.92, y + h * 0.30],
              fill=(240, 230, 190))
    heights = (0.55, 0.75, 0.60, 0.85, 0.68, 0.78, 0.58)
    bw = w / len(heights)
    for i, frac in enumerate(heights):
        bx = x + i * bw
        top = y + h - frac * h
        d.rectangle([bx + 1, top, bx + bw - 1, y + h], fill=(10, 14, 30))
        for wy in range(3):
            for wx in range(2):
                if (i + wy + wx) % 3 == 0:
                    d.rectangle([bx + 3 + wx * (bw / 2.4), top + 6 + wy * 12,
                                 bx + 7 + wx * (bw / 2.4), top + 10 + wy * 12],
                                fill=(255, 214, 90))


def _assembly(d, x, y, w, h):
    """A classical parliament building under a low sun."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 224, 204))
    d.ellipse([x + w * 0.80, y + h * 0.06, x + w * 0.94, y + h * 0.28],
              fill=(240, 200, 90))
    base_y = y + h * 0.82
    d.rectangle([x + w * 0.10, base_y, x + w * 0.90, y + h * 0.94],
                fill=(120, 110, 92))
    d.rectangle([x + w * 0.16, y + h * 0.34, x + w * 0.84, base_y],
                fill=(214, 202, 176))
    for i in range(5):
        cx = x + w * (0.22 + i * 0.14)
        d.rectangle([cx - 4, y + h * 0.40, cx + 4, base_y],
                    fill=(240, 232, 210))
    d.polygon([(x + w * 0.12, y + h * 0.34), (x + w * 0.50, y + h * 0.12),
               (x + w * 0.88, y + h * 0.34)], fill=(180, 164, 132))
    d.rectangle([x + w * 0.44, y + h * 0.62, x + w * 0.56, base_y],
                fill=(90, 78, 60))


def _marbles(d, x, y, w, h):
    """Glass marbles dropping into party-coloured ballot drums."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 224))
    colours = ((176, 30, 36), (31, 78, 121), (46, 107, 52))
    for i, col in enumerate(colours):
        cx = x + w * (0.20 + i * 0.30)
        d.ellipse([cx - 11, y + h * 0.10, cx + 11, y + h * 0.32], fill=col)
        d.rectangle([cx - 16, y + h * 0.42, cx + 16, y + h * 0.88],
                    fill=col)
        d.ellipse([cx - 16, y + h * 0.36, cx + 16, y + h * 0.48],
                  fill=(255, 255, 255), outline=col, width=2)
    d.ellipse([x + w * 0.08, y + h * 0.55, x + w * 0.16, y + h * 0.67],
              fill=(200, 160, 40))
    d.ellipse([x + w * 0.84, y + h * 0.50, x + w * 0.92, y + h * 0.62],
              fill=(90, 90, 160))


def _market(d, x, y, w, h):
    """A rising candlestick chart with an arrow."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 244, 238))
    for gy in range(1, 4):
        yy = y + gy * h / 4
        d.line([(x + 4, yy), (x + w - 4, yy)], fill=(210, 214, 206), width=1)
    sticks = ((0.10, 0.62, 0.48, 34), (0.26, 0.50, 0.36, 28),
              (0.42, 0.55, 0.44, 30), (0.58, 0.34, 0.22, 34),
              (0.74, 0.40, 0.28, 30))
    for fx, top_f, bot_f, col in sticks:
        colour = (34, 120, 60) if bot_f < top_f else (176, 30, 36)
        cx = x + fx * w
        d.line([(cx, y + top_f * h - 6), (cx, y + bot_f * h + 6)],
               fill=colour, width=2)
        d.rectangle([cx - 5, y + min(top_f, bot_f) * h,
                     cx + 5, y + max(top_f, bot_f) * h], fill=colour)
    d.line([(x + w * 0.08, y + h * 0.70), (x + w * 0.88, y + h * 0.22)],
           fill=(31, 78, 121), width=3)
    d.polygon([(x + w * 0.88, y + h * 0.22), (x + w * 0.76, y + h * 0.22),
               (x + w * 0.88, y + h * 0.36)], fill=(31, 78, 121))


def _coinfall(d, x, y, w, h):
    """Gold coins tumbling down a red chart."""
    d.rectangle([x, y, x + w, y + h], fill=(146, 32, 28))
    pts = [(0.05, 0.30), (0.25, 0.42), (0.45, 0.38), (0.65, 0.55),
           (0.85, 0.62)]
    for i in range(len(pts) - 1):
        d.line([(x + pts[i][0] * w, y + pts[i][1] * h),
                (x + pts[i + 1][0] * w, y + pts[i + 1][1] * h)],
               fill=(255, 220, 130), width=3)
    for fx, fy in ((0.20, 0.18), (0.48, 0.30), (0.74, 0.48), (0.88, 0.72)):
        cx, cy = x + fx * w, y + fy * h
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11],
                  fill=(232, 180, 60), outline=(160, 110, 20), width=2)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=(160, 110, 20),
                  width=1)


def _storm(d, x, y, w, h):
    """Dark storm clouds, driving rain and a lightning bolt."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 60, 74))
    for cx, cy, r in ((0.25, 0.22, 22), (0.45, 0.15, 26), (0.68, 0.24, 20),
                      (0.85, 0.16, 16)):
        d.ellipse([x + cx * w - r, y + cy * h - r * 0.6,
                   x + cx * w + r, y + cy * h + r * 0.6], fill=(30, 34, 46))
    for i in range(9):
        rx = x + (0.06 + i * 0.10) * w
        d.line([(rx, y + h * 0.55), (rx - 6, y + h * 0.95)],
               fill=(160, 180, 210), width=2)
    d.polygon([(x + w * 0.55, y + h * 0.30), (x + w * 0.45, y + h * 0.62),
               (x + w * 0.55, y + h * 0.62), (x + w * 0.48, y + h * 0.92),
               (x + w * 0.66, y + h * 0.55), (x + w * 0.56, y + h * 0.55)],
              fill=(255, 220, 80))


def _summit(d, x, y, w, h):
    """A row of flags above a delegates' table."""
    d.rectangle([x, y, x + w, y + h], fill=(228, 232, 238))
    flag_cols = ((176, 30, 36), (31, 78, 121), (46, 107, 52),
                 (200, 140, 20), (123, 45, 139))
    for i, col in enumerate(flag_cols):
        px = x + w * (0.12 + i * 0.19)
        d.line([(px, y + h * 0.10), (px, y + h * 0.62)], fill=(60, 60, 60),
               width=2)
        d.polygon([(px, y + h * 0.10), (px + 16, y + h * 0.16),
                   (px, y + h * 0.24)], fill=col)
    d.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.92, y + h * 0.78],
                fill=(90, 70, 50))
    for i in range(6):
        cx = x + w * (0.16 + i * 0.14)
        d.ellipse([cx - 5, y + h * 0.52, cx + 5, y + h * 0.62],
                  fill=(240, 220, 190))


def _temple(d, x, y, w, h):
    """A temple with a dome, steps and a small flag."""
    d.rectangle([x, y, x + w, y + h], fill=(244, 226, 196))
    d.ellipse([x + w * 0.78, y + h * 0.08, x + w * 0.92, y + h * 0.26],
              fill=(240, 190, 80))
    cx = x + w * 0.50
    d.ellipse([cx - 22, y + h * 0.22, cx + 22, y + h * 0.48],
              fill=(176, 90, 40))
    d.rectangle([cx - 30, y + h * 0.46, cx + 30, y + h * 0.78],
                fill=(214, 180, 130))
    d.rectangle([cx - 4, y + h * 0.58, cx + 4, y + h * 0.78],
                fill=(90, 60, 30))
    for step in range(3):
        d.rectangle([x + w * (0.20 + step * 0.04), y + h * (0.80 + step * 0.05),
                     x + w * (0.80 - step * 0.04), y + h * (0.85 + step * 0.05)],
                    fill=(160, 130, 95))
    d.line([(x + w * 0.14, y + h * 0.12), (x + w * 0.14, y + h * 0.50)],
           fill=(60, 60, 60), width=2)
    d.polygon([(x + w * 0.14, y + h * 0.12), (x + w * 0.14 + 14, y + h * 0.18),
               (x + w * 0.14, y + h * 0.24)], fill=(232, 120, 30))


def _pitch(d, x, y, w, h):
    """A football pitch under floodlights, with goal and ball."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 120, 62))
    d.rectangle([x + 3, y + 3, x + w - 3, y + h - 3], outline=(255, 255, 255),
                width=2)
    d.line([(x + w / 2, y + 3), (x + w / 2, y + h - 3)], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w * 0.38, y + h * 0.28, x + w * 0.62, y + h * 0.72],
              outline=(255, 255, 255), width=2)
    for fx in (0.12, 0.88):
        d.line([(x + fx * w, y + 4), (x + fx * w, y + h * 0.42)],
               fill=(255, 255, 255), width=3)
        d.line([(x + fx * w, y + h * 0.42), (x + fx * w, y + h - 4)],
               fill=(255, 255, 255), width=3)
    d.ellipse([x + w * 0.68, y + h * 0.60, x + w * 0.80, y + h * 0.78],
              fill=(255, 255, 255), outline=(40, 40, 40), width=2)
    d.polygon([(x + w * 0.72, y + h * 0.66), (x + w * 0.76, y + h * 0.70),
               (x + w * 0.72, y + h * 0.74), (x + w * 0.68, y + h * 0.70)],
              fill=(40, 40, 40))


def _circuit(d, x, y, w, h):
    """A night race circuit with a chequered flag and grandstand."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 22, 40))
    d.arc([x - w * 0.20, y + h * 0.10, x + w * 0.70, y + h * 1.30],
          start=270, end=90, fill=(200, 200, 210), width=8)
    d.arc([x + w * 0.30, y - h * 0.30, x + w * 1.20, y + h * 0.80],
          start=90, end=270, fill=(140, 140, 155), width=8)
    for i in range(4):
        d.ellipse([x + w * (0.15 + i * 0.08), y + h * 0.12,
                   x + w * (0.18 + i * 0.08), y + h * 0.17],
                  fill=(255, 220, 90))
    for row in range(3):
        for col in range(4):
            fill = (20, 20, 20) if (row + col) % 2 == 0 else (245, 245, 245)
            d.rectangle([x + w * 0.72 + col * 7, y + h * 0.55 + row * 7,
                         x + w * 0.72 + (col + 1) * 7,
                         y + h * 0.55 + (row + 1) * 7], fill=fill)
    d.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.60, y + h * 0.78],
                fill=(70, 76, 92))
    for i in range(8):
        d.ellipse([x + w * (0.12 + i * 0.06), y + h * 0.66,
                   x + w * (0.14 + i * 0.06), y + h * 0.70],
                  fill=(255, 220, 120))


def _skyline(d, x, y, w, h):
    """Generic dusk skyline, used when a story has no dedicated scene."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 180))
    d.ellipse([x + w * 0.72, y + h * 0.10, x + w * 0.86, y + h * 0.30],
              fill=(240, 190, 80))
    heights = (0.50, 0.70, 0.58, 0.80, 0.64)
    bw = w / len(heights)
    for i, frac in enumerate(heights):
        bx = x + i * bw
        d.rectangle([bx + 1, y + h - frac * h, bx + bw - 1, y + h],
                    fill=(60, 58, 66))


SCENES = {
    "tankers": _tankers,
    "citynight": _citynight,
    "assembly": _assembly,
    "marbles": _marbles,
    "market": _market,
    "coinfall": _coinfall,
    "storm": _storm,
    "summit": _summit,
    "temple": _temple,
    "pitch": _pitch,
    "circuit": _circuit,
    "skyline": _skyline,
}


def draw_scene(d, key, x, y, w, h):
    """Paint the scene named by `key` into the box; unknown keys get skyline."""
    fn = SCENES.get(key, _skyline)
    d.rectangle([x, y, x + w, y + h], fill=(230, 230, 220))
    fn(d, x, y, w, h)


# Panel number -> scene key for the 6 December 2026 edition.
PANEL_SCENES = {
    1: "tankers", 2: "citynight", 3: "assembly", 4: "marbles",
    5: "market", 6: "coinfall", 7: "storm", 8: "summit",
    9: "temple", 10: "pitch", 11: "circuit",
}

# Short caption chip shown on each panel's illustration (big panels only).
PANEL_CAPTIONS = {
    1: "5 TANKERS ABLAZE", 2: "4 KILLED, 9 HURT", 3: "MIDNIGHT DEADLINE",
    4: "BARROW 54.4%", 5: "23 HOURS A DAY", 6: "BTC $43,990",
    7: "ENHANCED RISK", 8: "6,750 DELEGATES", 9: "TIRUPATI",
    10: "PHOENIX GO TOP", 11: "HADJAR ON POLE",
}
