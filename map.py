"""Dotted world map for the news-image broadsheet.

Draws a stylised dot-grid world in equirectangular projection and places
numbered pins by latitude and longitude. The land outline is a hand-built
span table (5-degree rows from 90N down to 60S, 5-degree columns from
180W to 180E) composed for this entry; no external data, font or image
is read. Only the Python standard library and Pillow are used.
"""

# Latitude window of the map, in degrees. Antarctica is cropped out.
LAT_TOP = 90.0
LAT_BOTTOM = -60.0
COLS = 72          # 360 degrees / 5 degrees per column
ROWS = 30          # 150 degrees / 5 degrees per row

# Land spans per row. Row 0 is 85-90N, row 29 is 60-55S. Each row maps
# to a list of (first_column, last_column) inclusive spans; column 0 is
# 180-175W and column 71 is 175-180E.
LAND = {
    1: [(19, 23), (24, 32), (38, 42)],
    2: [(14, 22), (24, 32), (38, 41), (45, 49), (54, 58)],
    3: [(3, 8), (11, 22), (25, 32), (39, 42), (44, 71)],
    4: [(2, 8), (11, 23), (25, 31), (37, 71)],
    5: [(3, 8), (11, 24), (26, 28), (37, 71)],
    6: [(11, 25), (35, 36), (37, 71)],
    7: [(11, 25), (35, 63), (67, 68)],
    8: [(11, 23), (35, 62), (64, 65)],
    9: [(11, 22), (34, 65)],
    10: [(11, 21), (34, 64)],
    11: [(12, 20), (34, 60)],
    12: [(13, 20), (33, 47), (49, 53), (55, 58)],
    13: [(15, 21), (32, 47), (50, 53), (55, 57)],
    14: [(17, 20), (32, 47), (50, 52), (55, 57)],
    15: [(18, 20), (32, 46), (51, 52), (55, 57)],
    16: [(20, 22), (33, 46), (55, 60)],
    17: [(20, 26), (37, 44), (55, 64)],
    18: [(20, 29), (37, 44), (56, 65)],
    19: [(20, 29), (38, 44), (62, 66)],
    20: [(21, 29), (38, 46), (59, 65)],
    21: [(22, 28), (38, 46), (58, 65)],
    22: [(22, 28), (38, 43), (58, 66)],
    23: [(22, 26), (39, 42), (59, 66)],
    24: [(22, 25), (39, 41), (59, 65), (69, 71)],
    25: [(22, 23), (63, 65), (69, 71)],
    26: [(21, 23), (69, 71)],
    27: [(21, 23)],
    28: [(22, 23)],
}


def project(lat, lon, x, y, w, h):
    """Convert a latitude/longitude to pixel coordinates in the map box."""
    px = x + (lon + 180.0) / 360.0 * w
    py = y + (LAT_TOP - lat) / (LAT_TOP - LAT_BOTTOM) * h
    return px, py


def draw_map(d, x, y, w, h, dot=(70, 80, 92), sea=(226, 232, 238)):
    """Paint the sea background and one dot per land cell."""
    d.rectangle([x, y, x + w, y + h], fill=sea)
    cell_w = w / COLS
    cell_h = h / ROWS
    r = 1.6
    for row, spans in LAND.items():
        cy = y + (row + 0.5) * cell_h
        for first, last in spans:
            for col in range(first, last + 1):
                cx = x + (col + 0.5) * cell_w
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=dot)


def draw_pin(d, px, py, number, font, radius=7):
    """Draw a numbered red pin (a filled circle with a white number)."""
    d.ellipse([px - radius, py - radius, px + radius, py + radius],
              fill=(176, 30, 36), outline=(255, 255, 255), width=1)
    d.text((px, py), str(number), font=font, fill=(255, 255, 255),
           anchor="mm")
