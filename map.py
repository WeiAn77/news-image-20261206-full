"""Dotted world map for the broadsheet.

A dot-grid map: land is approximated by a set of rectangles in a
(lat, lon) -> dot grid, sea is left blank. draw_pin places numbered pins
on stories using an equirectangular projection.
"""
import math

# Land blocks as (lat_max, lat_min, lon_min, lon_max). Loose rectangles are
# deliberate: this is a stylised dot map, not a coastline atlas.
LAND = [
    # North America
    (71, 55, -168, -120), (60, 50, -125, -95), (55, 42, -95, -67),
    (42, 30, -90, -70), (32, 25, -97, -80), (24, 16, -110, -86),
    (18, 10, -92, -83), (11, 8, -85, -77),
    # South America
    (5, -10, -78, -53), (-5, -20, -70, -40), (-15, -35, -70, -55),
    (-30, -55, -70, -65), (-10, -20, -58, -45),
    # Europe
    (58, 50, -10, 0), (60, 55, 5, 30), (55, 45, 0, 10), (50, 42, 8, 30),
    (45, 36, 10, 30), (44, 38, -10, 0), (60, 66, 5, 30),
    (70, 60, 5, 30), (55, 52, 19, 40),
    # Africa
    (32, 20, -6, 12), (28, 15, 12, 33), (18, 4, -17, -5), (8, -2, -17, 15),
    (10, 2, 32, 42), (-2, -12, 12, 35), (-12, -22, 12, 34),
    (-18, -35, 16, 33), (15, 5, 35, 51),
    # Middle East / Asia
    (40, 30, 26, 44), (36, 24, 44, 60), (30, 16, 42, 55),
    (35, 25, 60, 75), (30, 8, 68, 88), (20, 6, 97, 105),
    (25, 12, 92, 102), (50, 40, 60, 75), (58, 44, 75, 100),
    (65, 55, 95, 130), (55, 45, 130, 165), (45, 32, 122, 145),
    (40, 30, 128, 142), (35, 20, 100, 122), (10, -5, 95, 110),
    # Oceania
    (-11, -25, 112, 142), (-20, -35, 142, 152), (-30, -39, 115, 140),
    (-37, -47, 166, 178),
]


def _is_land(lat, lon):
    for lat_max, lat_min, lon_min, lon_max in LAND:
        if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
            return True
    return False


def _lat_lon_to_xy(x, y, w, h, lat, lon):
    """Equirectangular: lon -180..180 -> x..x+w, lat 75..-50 -> y..y+h."""
    px = x + (lon + 180) / 360 * w
    py = y + (75 - lat) / 125 * h
    return px, py


def pin_xy(x, y, w, h, lat, lon):
    return _lat_lon_to_xy(x, y, w, h, lat, lon)


def draw_dot_map(d, x, y, w, h, dot_colour=(70, 80, 92),
                 sea_colour=(226, 232, 238)):
    """Draw the dot grid map; sea is a plain rectangle behind it."""
    d.rectangle([x, y, x + w, y + h], fill=sea_colour)
    step = 6
    for lat_i in range(75, -51, -3):
        for lon_i in range(-180, 181, 3):
            if _is_land(lat_i, lon_i):
                px, py = _lat_lon_to_xy(x, y, w, h, lat_i, lon_i)
                d.ellipse([px - 1.2, py - 1.2, px + 1.2, py + 1.2],
                          fill=dot_colour)
    return step


def draw_pin(d, px, py, n, font, radius=7, fill=(176, 30, 36),
             text_fill=(255, 255, 255)):
    """A numbered pin: red circle with white number, subtle halo."""
    d.ellipse([px - radius - 1.5, py - radius - 1.5,
               px + radius + 1.5, py + radius + 1.5], fill=(255, 255, 255))
    d.ellipse([px - radius, py - radius, px + radius, py + radius], fill=fill)
    d.text((px, py), str(n), font=font, fill=text_fill, anchor="mm")


def label(d, x, y, text, font, fill=(17, 17, 17)):
    d.text((x, y), text, font=font, fill=fill)
