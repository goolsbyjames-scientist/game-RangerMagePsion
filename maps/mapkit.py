#!/usr/bin/env python3
"""mapkit - framework maps for the campaign (Pillow only, deterministic).

A *framework map* is a schematic but accurate map: a city, a district, a
building interior, a stretch of countryside. One scene description (a short
Python script that calls the primitives below) produces:

    <name>-layout.png    flat, high-contrast, NO text - the layout reference
                         handed to an AI image generator (img2img / ControlNet)
    <name>-gm.png        parchment sheet: labels, numbered sites, legend,
                         scale bar, north arrow, title, optional grid
    <name>.json          sidecar: every feature (world + pixel geometry),
                         the reveal groups and their region polygons
    <name>-player-*.png  player reveal: no gm_only features, fog over
                         everything outside the revealed groups
    <name>-player-*.json (on request) the player-safe sidecar of that reveal

and `fog_reveal()` applies the same fog to ANY raster of the same shape (the
finished artwork), using only the sidecar.

Coordinates: world units (feet or miles), origin top-left, +x right, +y DOWN.
Every drawing call takes world coordinates; pixels are `world * ppu`.

    from mapkit import Map, rect
    m = Map(1200, 900, units="ft", ppu=1.0, title="Hill District")
    m.ground("sand")
    m.road([(0, 450), (1200, 450)], width=30, name="Sage Road")
    m.building((500, 300, 80, 60), roof="flat", name="Wine shop", group="market",
               number=True)                      # a numbered site, on its centre
    m.build("out", "hill-district", reveals={"market": ["market"]})

Full reference: maps/README-MAPKIT.md
"""

from __future__ import annotations

import json
import math
import os
import random
import zlib
from functools import lru_cache

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont

__all__ = ["Map", "rect", "rrect", "ellipse", "regular", "fog_reveal", "save_preview",
           "LAYERS", "MATERIALS", "ROOFS", "BLOCK_STYLES", "FURNITURE", "LABEL_STYLES"]

SS = 2            # supersampling factor: draw at 2x, downscale once (anti-aliasing)
FONT_DIR = "C:/Windows/Fonts"

# Draw order. A feature is painted at its layer's z; ties keep insertion order.
LAYERS = {
    "ground": 0, "underlay": 5,
    # Ground cover shares ONE level, so these paint in the order you call them:
    # draw the garden and then the pool in it; the lake, the island, its trees.
    "zone": 20, "floor": 20, "terrain": 20, "water": 20, "island": 20, "vegetation": 20,
    "road_edge": 38, "road": 40, "plaza": 42, "bridge": 44, "block": 48,
    "building": 50, "furniture": 54, "detail": 55, "grid": 58, "wall": 60,
    "gate": 61, "door": 62, "tree": 66, "outline": 80, "anno": 85, "marker": 90,
    "label": 100,
}

# --------------------------------------------------------------- palettes
# Two palettes with the same keys. LAYOUT is loud and flat on purpose: an image
# model reads it as "dark = wall, blue = water, green = plants, light = road".
# PARCH is the muted ink-on-parchment look of the GM and player sheets.
#
# In LAYOUT, plaza and court are a dusty PINK on purpose. They used to be a
# cream one shade off the road's, and an image model given two near-equal
# creams paints one surface: the courtyard came back as more road. Pink is far
# from the road (cream), the sand (yellow) and the roofs (saturated), so a
# prompt can name it: "the dusty-pink areas are paved squares and courtyards".

_LAYOUT = {
    "paper": "#C8A46A", "ink": "#1A1A1A", "halo": "#FFFFFF",
    "ground": "#C8A46A", "sand": "#DDBB72", "dirt": "#B08A55", "paved": "#D8CDB4",
    "rock": "#8C8478", "grass": "#8FBF5A", "mud": "#7A6A4A",
    "road": "#F6F0DC", "road_edge": "#F6F0DC", "street": "#F6F0DC",
    "plaza": "#D4A99A", "alley": "#B08A55",
    "wall": "#1E1E1E", "wall_edge": "#1E1E1E", "tower": "#1E1E1E",
    "water": "#2F6FE0", "shore": "#1B4FB0", "ripple": "#2F6FE0",
    "forest": "#2E7D32", "forest_dot": "#1F5E24", "orchard": "#2E7D32",
    "field": "#9CCC65", "field_row": "#5E9B3A", "garden": "#58B368",
    "garden_dot": "#2E7D32", "tree": "#2E7D32", "tree_edge": "#1F5E24",
    "roof_flat": "#8D5524", "roof_gable": "#C0392B", "roof_hip": "#D9661F",
    "roof_dome": "#F1C40F", "roof_tile": "#A93226", "roof_slum": "#6B5B4B",
    "roof_ruin": "#7F8C8D", "roof_edge": "#3A2412", "court": "#D4A99A",
    "tent": "#8E44AD", "stall": "#C2185B", "stall2": "#F5E6C8",
    "well": "#1E1E1E", "fountain": "#2F6FE0",
    "floor": "#EFE8D8", "floor_wood": "#D2A679", "floor_dirt": "#C8A46A",
    "floor_tile": "#DDE3E6", "solid": "#3A3A3A",
    "iwall": "#141414", "door": "#9B5A1E", "stairs": "#C9C9C9",
    "stair_line": "#3A3A3A", "pillar": "#141414", "pit": "#050505",
    "arena": "#F4D774", "arena_dot": "#F4D774", "bars": "#141414",
    "cliff": "#5A3E28", "dune": "#E8C877", "dune_mark": "#C9A552",
    "rubble": "#4A5557", "furniture": "#6D4C41", "furn_edge": "#2E1F1A",
    "furn_soft": "#D8C9B0", "bridge": "#F6F0DC", "bridge_edge": "#1E1E1E",
    "island": "#C8A46A", "fog": "#2E251C", "marker_fill": "#FFFFFF",
    "marker_ink": "#1A1A1A", "gm": "#B22222", "grid": "#000000",
    "water_ink": "#123A7A",
}

_PARCH = {
    "paper": "#EBDDBB", "ink": "#3A2A1C", "halo": "#F4EAD0",
    "ground": "#E6D6AE", "sand": "#EBD9A6", "dirt": "#D9C49A", "paved": "#DDD2B8",
    "rock": "#BFB39B", "grass": "#C3CC96", "mud": "#B8A680",
    "road": "#F5EDD8", "road_edge": "#8B7355", "street": "#F5EDD8",
    "plaza": "#EFE6CC", "alley": "#D6C297",
    "wall": "#4B382A", "wall_edge": "#2A1D14", "tower": "#5A4434",
    "water": "#A7C4CC", "shore": "#4F7F8E", "ripple": "#6C9AA8",
    "forest": "#A9B878", "forest_dot": "#6F8750", "orchard": "#7F9A58",
    "field": "#D5D59B", "field_row": "#9DA468", "garden": "#B5C68A",
    "garden_dot": "#6F8750", "tree": "#8FA765", "tree_edge": "#4E6337",
    "roof_flat": "#D6B98C", "roof_gable": "#C98F68", "roof_hip": "#C49A6C",
    "roof_dome": "#DCC47C", "roof_tile": "#BE7F5E", "roof_slum": "#BDA98A",
    "roof_ruin": "#C9BEA6", "roof_edge": "#4A3626", "court": "#EFE6CC",
    "tent": "#B99AB0", "stall": "#C98A7E", "stall2": "#F1E3C4",
    "well": "#3A2A1C", "fountain": "#A7C4CC",
    "floor": "#F3EAD3", "floor_wood": "#E2C9A0", "floor_dirt": "#E0CDA4",
    "floor_tile": "#E6E3D6", "solid": "#8F7E66",
    "iwall": "#33261B", "door": "#9C6B3C", "stairs": "#E4DAC2",
    "stair_line": "#4B382A", "pillar": "#33261B", "pit": "#1F1711",
    "arena": "#F0DDA0", "arena_dot": "#C8AE6E", "bars": "#33261B",
    "cliff": "#5E4630", "dune": "#EDDCA8", "dune_mark": "#BFA56C",
    "rubble": "#8E836F", "furniture": "#B08D62", "furn_edge": "#4A3626",
    "furn_soft": "#EADCC0", "bridge": "#EADFC6", "bridge_edge": "#4B382A",
    "island": "#E6D6AE", "fog": "#3B3026", "marker_fill": "#FBF4E0",
    "marker_ink": "#3A2A1C", "gm": "#A32020", "grid": "#3A2A1C",
    "water_ink": "#2B5566",
}

PALETTES = {
    "layout": {k: ImageColor.getrgb(v) for k, v in _LAYOUT.items()},
    "parch": {k: ImageColor.getrgb(v) for k, v in _PARCH.items()},
}
assert set(_LAYOUT) == set(_PARCH), "palettes must define the same keys"

MATERIALS = ("ground", "sand", "dirt", "paved", "rock", "grass", "mud", "plaza",
             "court", "floor", "floor_wood", "floor_dirt", "floor_tile", "solid",
             "arena", "dune", "alley", "road")

# --------------------------------------------------------------- fonts
# Role -> candidate files, first one found wins. All the named files ship with
# Windows; anything missing falls through to Pillow's built-in font.
_FONT_ROLES = {
    "label": ("georgia.ttf", "pala.ttf", "times.ttf", "arial.ttf"),
    "bold": ("georgiab.ttf", "georgia.ttf", "arialbd.ttf"),
    "title": ("constan.ttf", "georgiab.ttf", "georgia.ttf"),
    "italic": ("pala.ttf", "constan.ttf", "georgia.ttf"),
    # Georgia and Constantia set OLD-STYLE figures: digits that jump above and
    # below the line (the 4 and the 9 hang, the 0 is small). Fine in a name,
    # hard to read as a measurement - so the numbers a person reads a distance
    # or a coordinate from use fonts with LINING figures instead.
    "figures": ("pala.ttf", "times.ttf", "arial.ttf"),          # scale bar, scale in words
    "ruler": ("arial.ttf", "segoeui.ttf", "tahoma.ttf", "verdana.ttf", "pala.ttf"),
}


@lru_cache(maxsize=256)
def _font(role: str, size: int):
    size = max(6, int(round(size)))
    for fname in _FONT_ROLES.get(role, _FONT_ROLES["label"]):
        path = os.path.join(FONT_DIR, fname)
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size)      # Pillow >= 10.1: scalable fallback
    except TypeError:
        return ImageFont.load_default()


# --------------------------------------------------------------- geometry
def rect(x, y, w, h):
    """Axis-aligned rectangle from its top-left corner: four world points."""
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def rrect(cx, cy, w, h, angle=0.0):
    """Rectangle w x h centred on (cx, cy), turned `angle` degrees clockwise."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return out


def ellipse(cx, cy, rx, ry=None, n=48, angle=0.0):
    """Ellipse (or circle when ry is omitted) as an n-sided polygon."""
    ry = rx if ry is None else ry
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        dx, dy = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return out


def regular(cx, cy, r, n=6, angle=0.0):
    """Regular n-gon of circumradius r; `angle` turns it clockwise (degrees)."""
    a0 = math.radians(angle) - math.pi / 2
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n),
             cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def _shape(s):
    """Accept the three ways an area can be given and return a point list.

    (x, y, w, h)            axis-aligned rectangle, top-left corner
    (cx, cy, w, h, angle)   rotated rectangle, centre + degrees clockwise
    [(x, y), (x, y), ...]   polygon
    """
    s = list(s)
    if s and isinstance(s[0], (int, float)):
        if len(s) == 4:
            return rect(*s)
        if len(s) == 5:
            return rrect(*s)
        raise ValueError("a shape of plain numbers must be (x, y, w, h) or "
                         "(cx, cy, w, h, angle)")
    pts = [(float(p[0]), float(p[1])) for p in s]
    if len(pts) < 3:
        raise ValueError("a polygon needs at least three points")
    return pts


def _sarea(p):
    """Signed area (shoelace). Sign tells the winding; abs() is the area."""
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
                     for i in range(len(p)))


def _area(p):
    return abs(_sarea(p))


def _centroid(p):
    a = _sarea(p)
    if abs(a) < 1e-9:
        return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    cx = cy = 0.0
    for i in range(len(p)):
        x1, y1 = p[i]
        x2, y2 = p[(i + 1) % len(p)]
        c = x1 * y2 - x2 * y1
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    return (cx / (6 * a), cy / (6 * a))


def _bbox(pts):
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _in_poly(pt, poly):
    """Even-odd point-in-polygon test."""
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _clip_half(poly, px, py, nx, ny):
    """Sutherland-Hodgman: keep the part of poly where (p - P) . n >= 0."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        da = (a[0] - px) * nx + (a[1] - py) * ny
        db = (b[0] - px) * nx + (b[1] - py) * ny
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _inset(poly, d):
    """Shrink a convex-ish polygon by d (move every edge inward). None if it
    collapses. Used for alleys between buildings, parapets and courtyards."""
    n = len(poly)
    a = _sarea(poly)
    if n < 3 or abs(a) < 1e-9:
        return None
    sgn = 1.0 if a > 0 else -1.0
    lines = []
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        if ln < 1e-9:
            continue
        nx, ny = -dy / ln * sgn, dx / ln * sgn          # inward normal
        lines.append((x1 + nx * d, y1 + ny * d, dx, dy))
    if len(lines) < 3:
        return None
    out = []
    m = len(lines)
    for i in range(m):
        x1, y1, dx1, dy1 = lines[i - 1]
        x2, y2, dx2, dy2 = lines[i]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-9:                             # parallel neighbours
            out.append((x2, y2))
            continue
        t = ((x2 - x1) * dy2 - (y2 - y1) * dx2) / den
        out.append((x1 + dx1 * t, y1 + dy1 * t))
    b = _sarea(out)
    if b * sgn <= 0 or abs(b) >= abs(a):
        return None
    for i in range(m):                                  # an edge that flipped = collapse
        ex, ey = out[(i + 1) % m][0] - out[i][0], out[(i + 1) % m][1] - out[i][1]
        if ex * lines[i][2] + ey * lines[i][3] <= 0:
            return None
    return out


def _path_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def _subpath(pts, a, b):
    """The piece of an open polyline between arc lengths a and b."""
    out = []
    s = 0.0
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        ln = math.dist(p, q)
        if ln < 1e-9:
            continue
        s0, s1 = s, s + ln
        if s1 >= a and s0 <= b:
            ta = max(0.0, (a - s0) / ln)
            tb = min(1.0, (b - s0) / ln)
            pa = (p[0] + (q[0] - p[0]) * ta, p[1] + (q[1] - p[1]) * ta)
            pb = (p[0] + (q[0] - p[0]) * tb, p[1] + (q[1] - p[1]) * tb)
            if not out or math.dist(out[-1], pa) > 1e-6:
                out.append(pa)
            if math.dist(out[-1], pb) > 1e-6:
                out.append(pb)
        s = s1
    return out


def _at(pts, a):
    """The point at arc length `a` along an open polyline; past either end,
    the end. (Asking _subpath for the last point of a path can come back
    empty: `total * 24 / 24` is not always `total` in floating point.)"""
    s, last = 0.0, pts[0]
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        ln = math.dist(p, q)
        if ln < 1e-9:
            continue
        if s + ln >= a:
            t = max(0.0, (a - s) / ln)
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        s, last = s + ln, q
    return last


def _nearest_on_path(pts, q):
    """Closest point of a polyline to q -> (arc length, point, unit direction)."""
    best = (float("inf"), 0.0, pts[0], (1.0, 0.0))
    s = 0.0
    for i in range(len(pts) - 1):
        p, r = pts[i], pts[i + 1]
        dx, dy = r[0] - p[0], r[1] - p[1]
        ln2 = dx * dx + dy * dy
        if ln2 < 1e-12:
            continue
        ln = math.sqrt(ln2)
        t = max(0.0, min(1.0, ((q[0] - p[0]) * dx + (q[1] - p[1]) * dy) / ln2))
        c = (p[0] + dx * t, p[1] + dy * t)
        d = math.dist(c, q)
        if d < best[0]:
            best = (d, s + ln * t, c, (dx / ln, dy / ln))
        s += ln
    return best[1], best[2], best[3]


def _cut_path(pts, gaps, closed=False):
    """Remove arc-length intervals from a polyline (gate gaps in a wall).
    Returns the surviving polylines."""
    path = list(pts) + ([pts[0]] if closed else [])
    total = _path_len(path)
    if not gaps:
        return [path]
    gaps = sorted((max(0.0, a), min(total, b)) for a, b in gaps)
    keeps, pos = [], 0.0
    for a, b in gaps:
        if a - pos > 1e-6:
            keeps.append((pos, a))
        pos = max(pos, b)
    if total - pos > 1e-6:
        keeps.append((pos, total))
    parts = [_subpath(path, a, b) for a, b in keeps]
    if closed and len(parts) >= 2 and keeps[0][0] <= 1e-6 and keeps[-1][1] >= total - 1e-6:
        parts = [parts[-1] + parts[0][1:]] + parts[1:-1]     # heal the seam
    return [p for p in parts if len(p) >= 2]


def _thick(pts, width, closed=False):
    """A thick polyline as one quad per segment (its footprint polygons)."""
    path = list(pts) + ([pts[0]] if closed else [])
    out = []
    for i in range(len(path) - 1):
        (x1, y1), (x2, y2) = path[i], path[i + 1]
        ln = math.hypot(x2 - x1, y2 - y1)
        if ln < 1e-9:
            continue
        nx, ny = -(y2 - y1) / ln * width / 2, (x2 - x1) / ln * width / 2
        out.append([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                    (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])
    return out


def _obb(poly):
    """Oriented box along the polygon's longest edge.
    -> (centre, u, v, len_u, len_v) with len_u >= len_v; u, v unit vectors."""
    best, u = -1.0, (1.0, 0.0)
    for i in range(len(poly)):
        dx = poly[(i + 1) % len(poly)][0] - poly[i][0]
        dy = poly[(i + 1) % len(poly)][1] - poly[i][1]
        ln = math.hypot(dx, dy)
        if ln > best:
            best, u = ln, (dx / ln, dy / ln)
    v = (-u[1], u[0])
    us = [p[0] * u[0] + p[1] * u[1] for p in poly]
    vs = [p[0] * v[0] + p[1] * v[1] for p in poly]
    lu, lv = max(us) - min(us), max(vs) - min(vs)
    cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    c = (cu * u[0] + cv * v[0], cu * u[1] + cv * v[1])
    if lv > lu:
        u, v, lu, lv = v, (-u[0], -u[1]), lv, lu
    return c, u, v, lu, lv


def _rng(*parts):
    """A private random stream named by its parts. crc32 (not hash(), which is
    salted per process) keeps two runs byte-identical."""
    return random.Random(zlib.crc32(":".join(str(p) for p in parts).encode("utf-8")))


def _scatter(poly, n, rng, margin=0.0):
    """n random points inside a polygon (rejection sampling, deterministic)."""
    x0, y0, x1, y1 = _bbox(poly)
    out, tries = [], 0
    while len(out) < n and tries < n * 30 + 50:
        tries += 1
        p = (rng.uniform(x0 + margin, x1 - margin), rng.uniform(y0 + margin, y1 - margin))
        if _in_poly(p, poly):
            out.append(p)
    return out


def _r(v, nd=2):
    """Round for the sidecar so the JSON is short and stable."""
    if isinstance(v, (list, tuple)):
        return [_r(x, nd) for x in v]
    return round(float(v), nd)


_QUOTES = "'`" + chr(0x2019)        # apostrophes: dropped from an id, not turned into "-"


def _slug(text):
    """A name as an id: "Overseer's house" -> "overseers-house"."""
    out = []
    for ch in str(text or "").lower():
        if ch.isalnum():
            out.append(ch)
        elif ch not in _QUOTES and out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")[:40].strip("-")


def _json_text(obj, width=100):
    """The sidecar as JSON a person can read and diff.

    json.dump(indent=1) puts every NUMBER on a line of its own, so a map of
    sixty features ran to four thousand lines. Here a list of numbers or of
    points stays together ("world": [[30.0, 20.0], [180.0, 20.0], ...]),
    plain values share a line ("id": "hall", "name": "Auction hall", ...),
    and everything wraps at `width` columns. Still ordinary JSON."""
    flat = lambda o: json.dumps(o, ensure_ascii=False, separators=(", ", ": "))

    def depth(o):                       # 0 a value, 1 a list of values, 2 a list of points ...
        if isinstance(o, dict):
            return 99
        if isinstance(o, (list, tuple)):
            return 1 + max((depth(v) for v in o), default=0)
        return 0

    def nested(o):                      # False: small enough to share a line with its neighbours
        return isinstance(o, dict) or (isinstance(o, (list, tuple))
                                       and (depth(o) > 1 or len(flat(o)) > 36))

    def fill(items, pad, room):         # pack short pieces onto lines no longer than `room`
        lines, run = [], ""
        for item in items:
            if run and len(run) + 2 + len(item) > room:
                lines.append(run)
                run = ""
            run = item if not run else run + ", " + item
        return [pad + " " + ln for ln in lines + [run]]

    def text(o, ind, lead=0):
        """`o` as text; it starts `lead` characters into a line indented `ind`."""
        pad, one = " " * ind, flat(o)
        fits = ind + lead + len(one) + 1 <= width
        if isinstance(o, dict):
            if not o or (fits and not any(isinstance(v, dict) for v in o.values())):
                return one
            lines, plain = [], []
            for key, v in o.items():
                key = json.dumps(key, ensure_ascii=False) + ": "
                if nested(v):
                    if plain:
                        lines += fill(plain, pad, width - ind - 2)
                        plain = []
                    lines.append(pad + " " + key + text(v, ind + 1, len(key)))
                else:
                    plain.append(key + flat(v))
            if plain:
                lines += fill(plain, pad, width - ind - 2)
            return "{\n" + ",\n".join(lines) + "\n" + pad + "}"
        if isinstance(o, (list, tuple)):
            if not o or (fits and depth(o) <= 2):
                return one
            if depth(o) <= 2:           # a long run of numbers or points: wrap it
                lines = fill([flat(v) for v in o], pad, width - ind - 2)
            else:                       # a list of polygons, of features ...: one per line
                lines = [pad + " " + text(v, ind + 1) for v in o]
            return "[\n" + ",\n".join(lines) + "\n" + pad + "]"
        return one

    return text(obj, 0) + "\n"


# --------------------------------------------------------------- render context
class _Ctx:
    """One render pass. Holds the canvas, the mode, the palette and the
    world -> pixel transform, plus the handful of drawing helpers every
    primitive uses. Everything is drawn at SS x the final size."""

    def __init__(self, mode, img, k, ox, oy, pal, ss):
        self.mode = mode                  # "layout" | "gm" | "player"
        self.flat = mode == "layout"      # flat = no texture, no ink flourishes
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.k = k                        # supersampled pixels per world unit
        self.ox, self.oy = ox, oy         # where world (0, 0) sits on the canvas
        self.pal = pal
        self.ss = ss
        self.boxes = []                   # label boxes already placed (collision)
        self.clip = None                  # map rectangle on the canvas, set by renderer

    # -- transforms
    def p(self, pt):
        return (self.ox + pt[0] * self.k, self.oy + pt[1] * self.k)

    def pts(self, pts):
        return [self.p(q) for q in pts]

    def w(self, world, min_px=1.0):
        """World length -> canvas pixels, never thinner than min_px final pixels."""
        return max(int(round(min_px * self.ss)), int(round(world * self.k)))

    def px(self, n):
        """Final-image pixels -> canvas pixels."""
        return max(1, int(round(n * self.ss)))

    def c(self, key):
        if isinstance(key, str):
            return self.pal[key] if key in self.pal else ImageColor.getrgb(key)
        return tuple(key)

    # -- drawing
    def poly(self, pts, fill=None, edge=None, width=1.0):
        q = self.pts(pts)
        if fill is not None:
            self.d.polygon(q, fill=self.c(fill))
        if edge is not None:
            self.d.line(q + [q[0], q[1]], fill=self.c(edge), width=self.px(width),
                        joint="curve")

    def path(self, pts, color, width_px, closed=False, caps=False):
        """Thick polyline, width in canvas pixels, round joints."""
        q = self.pts(pts)
        if len(q) < 2:
            return
        col = self.c(color)
        self.d.line(q + ([q[0], q[1]] if closed else []), fill=col,
                    width=int(width_px), joint="curve")
        if caps and not closed:
            r = width_px / 2.0
            for x, y in (q[0], q[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def disc(self, centre, r_px, fill=None, edge=None, width=1.0):
        x, y = self.p(centre)
        box = [x - r_px, y - r_px, x + r_px, y + r_px]
        self.d.ellipse(box, fill=self.c(fill) if fill is not None else None,
                       outline=self.c(edge) if edge is not None else None,
                       width=self.px(width))

    def seg(self, a, b, color, width=1.0):
        self.d.line([self.p(a), self.p(b)], fill=self.c(color), width=self.px(width))

    def dashed(self, pts, color, width=1.0, dash=9.0, gap=6.0, closed=False):
        q = self.pts(pts) + ([self.p(pts[0])] if closed else [])
        total, s = _path_len(q), 0.0
        dash, gap = dash * self.ss, gap * self.ss
        while s < total:
            piece = _subpath(q, s, min(total, s + dash))
            if len(piece) >= 2:
                self.d.line(piece, fill=self.c(color), width=self.px(width))
            s += dash + gap

    def clipped(self, poly, fn):
        """Run fn(draw, P) on a scratch layer and paste it through the polygon.
        This is how stipples, crop rows and hatching stay inside their area;
        an RGBA fill inside fn gives translucent tints."""
        q = self.pts(poly)
        x0 = max(0, int(math.floor(min(x for x, _ in q))))
        y0 = max(0, int(math.floor(min(y for _, y in q))))
        x1 = min(self.img.width, int(math.ceil(max(x for x, _ in q))) + 1)
        y1 = min(self.img.height, int(math.ceil(max(y for _, y in q))) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer), lambda pt: (self.ox + pt[0] * self.k - x0,
                                              self.oy + pt[1] * self.k - y0))
        mask = Image.new("L", layer.size, 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        alpha = ImageChops.multiply(layer.getchannel("A"), mask)
        self.img.paste(layer.convert("RGB"), (x0, y0), alpha)
        self.d = ImageDraw.Draw(self.img)


# --------------------------------------------------------------- features
# What every primitive accepts besides its own arguments ...
_COMMON = ("id", "name", "group", "gm_only", "secret", "layer", "allow_outside")
# ... and what every SHAPE accepts on top (annotation does not): number=True
# drops a numbered site on it, label=True writes its name on it.
_TAGS = ("number", "label")
# Feature kinds whose primitive goes by another name (for error messages).
_CALLS = {"iwall": "interior_wall", "block": "block_fill", "arena": "arena_floor"}


class Feature:
    """One thing on the map: what the sidecar records, plus its paint steps.

    gm_only  never drawn for the player, whatever is revealed
    secret   drawn for the player only once its own group is revealed
             (and left out of the player-safe layout): a discoverable secret
    group    the reveal group it belongs to (None = no group)
    """

    def __init__(self, fid, name, kind, layer, group, gm_only, secret, geom, props, legend):
        self.id, self.name, self.kind, self.layer = fid, name, kind, layer
        self.group, self.gm_only, self.secret = group, bool(gm_only), bool(secret)
        self.geom, self.props, self.legend = geom, props or {}, legend
        self.ops = []                 # (z, phase, fn)
        self.number = None            # numbered markers only
        self.key_pts = None           # {key line: sample points}, block fills only
        self.in_region = True         # False: does not grow its group's auto region
        self.shows_name = False       # True: its name is printed on the map (label, site)
        self.side = None              # a one-sided wall's exclusion entry (see wall())

    def footprint(self):
        """The ground this feature covers, as polygons (for auto reveal
        regions): its own shape, plus whatever it paints beside that shape -
        a gate's flanking towers (geom["extra"], polygons) and a wall's round
        towers (geom["discs"], (x, y, r))."""
        g = self.geom
        if g["type"] == "polygon":
            out = [g["pts"]]
        elif g["type"] == "multipolygon":
            out = list(g["polys"])
        elif g["type"] == "polyline":
            out = _thick(g["pts"], max(g.get("width", 0.0), 1e-6), g.get("closed", False))
        else:
            out = [ellipse(g["pts"][0][0], g["pts"][0][1], max(g.get("r", 0.0), 1e-6), n=16)]
        return out + [list(p) for p in g.get("extra", ())] \
            + [ellipse(x, y, r, n=16) for x, y, r in g.get("discs", ())]

    def samples(self):
        """Points spread over the feature, to ask "can any of this be seen?"."""
        g = self.geom
        if g["type"] == "polyline":
            path = g["pts"] + ([g["pts"][0]] if g.get("closed") else [])
            total = _path_len(path)
            if total <= 0:
                return [path[0]]
            return [_at(path, total * i / 24) for i in range(25)]
        out = [self.anchor()]
        for poly in self.footprint():
            for i, p in enumerate(poly):
                q = poly[(i + 1) % len(poly)]
                out += [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)]
        return out

    def anchor(self):
        g = self.geom
        if g["type"] == "polygon":
            return _centroid(g["pts"])
        if g["type"] == "multipolygon":
            return _centroid(g["polys"][0])
        if g["type"] == "polyline":
            return _at(g["pts"], _path_len(g["pts"]) / 2)
        return g["pts"][0]


# --------------------------------------------------------------- the map
class Map:
    """A framework map. Create it, call primitives in any order, then build().

    width, height  world size, in `units` ("ft" or "mi" - any label works)
    ppu            pixels per world unit in the final images
    north          bearing of north on the page: 0 = up, 90 = to the right
    grid           square grid cell in world units (None = no grid), GM/player only
    seed           changes every seeded pattern on the map at once
    panel, margin  side-panel width and sheet margin, in pixels
    rulers         world coordinates along the frame of the GM sheet
    player_title, player_subtitle
                   what the PLAYER sheets print instead of title / subtitle
                   (None = the same). The cartouche is on every player sheet,
                   so a title that gives the place away needs one of these.
    """

    def __init__(self, width, height, units="ft", ppu=1.0, title="", subtitle="",
                 north=0.0, grid=None, seed=1, panel=330, margin=26, rulers=True,
                 player_title=None, player_subtitle=None):
        self.width, self.height = float(width), float(height)
        self.units, self.ppu = units, float(ppu)
        self.title, self.subtitle = title, subtitle
        self.player_title, self.player_subtitle = player_title, player_subtitle
        self.north, self.grid, self.seed = float(north), grid, seed
        self.panel, self.margin, self.rulers = int(panel), int(margin), bool(rulers)
        self.px_w = int(round(self.width * self.ppu))       # final map-area pixels
        self.px_h = int(round(self.height * self.ppu))
        self.features = []
        self._ids = {}
        self._count = {}
        self._regions = {}            # group -> {"polys": [...], "pad": float, "exclude": [...]}
        self._underlay = None
        self.region_pad = 0.01 * min(self.width, self.height)   # auto-region padding
        self.region_spot = 0.04 * min(self.width, self.height)  # clearing round a site
        self.fog_soft = 0.012 * min(self.width, self.height)    # fog edge softness
        self._unit = min(self.width, self.height)               # size yardstick

    # -- bookkeeping -----------------------------------------------------
    def _auto_id(self, kind, kw):
        """The id a feature gets when it is given none: "building-3" is the
        third building() call. A numbered site is named after itself instead
        ("marker-main-gate"): its NUMBER is handed out later and in another
        order (hidden sites last), so "marker-2" could well be site 1 - and
        would become "marker-3" the day a site is added above it."""
        if kind == "marker":
            slug = _slug(kw.get("name"))
            if slug:
                fid, n = f"marker-{slug}", 1
                while fid in self._ids:
                    n += 1
                    fid = f"marker-{slug}-{n}"
                return fid
        return f"{kind}-{self._count.get(kind, 0) + 1}"

    def _who(self, kind, kw):
        """How an error names the call it is about: zone() 'zone-3'."""
        call = _CALLS.get(kind, "furniture" if kind in FURNITURE else kind)
        return f"{call}() {(kw.get('id') or self._auto_id(kind, kw))!r}"

    def _color(self, kind, kw, what, value, none_ok=False):
        """Check a material or colour when the primitive is CALLED. Left to the
        renderer, a typo surfaces as PIL's "unknown color specifier" from deep
        inside build(), with nothing to say which of a hundred features it was."""
        if value is None and none_ok:
            return
        if isinstance(value, str):
            if value in PALETTES["layout"]:
                return
            try:
                ImageColor.getrgb(value)
                return
            except ValueError:
                pass
        elif isinstance(value, (tuple, list)) and len(value) == 3 \
                and all(isinstance(v, int) and 0 <= v <= 255 for v in value):
            return
        raise ValueError(
            f"{self._who(kind, kw)}: unknown {what} {value!r}. Give a material "
            f"({', '.join(MATERIALS)}), another palette key, a CSS colour such as "
            f"'#806040', or an (r, g, b) tuple.")

    def _choice(self, kind, kw, what, value, options):
        """Check a keyword that must be one of a few words (a roof, a door kind)."""
        options = tuple(options)
        if not isinstance(value, str) or value not in options:
            raise ValueError(f"{self._who(kind, kw)}: unknown {what} {value!r}; "
                             f"choose from {', '.join(options)}")

    def _on_map(self, geom):
        """Is any of this geometry on the map? A point has to be ON it; a
        shape only has to reach it (roads run off the edge all the time)."""
        pts = geom["pts"] if "pts" in geom else [p for poly in geom["polys"] for p in poly]
        x0, y0, x1, y1 = _bbox(pts)
        m = max(geom.get("width", 0.0) / 2.0, geom.get("r", 0.0)) + 1e-9 * self._unit
        return x1 + m >= 0 and y1 + m >= 0 and x0 - m <= self.width and y0 - m <= self.height

    def _add(self, kind, geom, layer, kw, props=None, legend=None):
        """Register a feature. Every check that can be made when the primitive
        is called is made HERE, so that a mistake is reported at the line that
        made it and with the feature's id - not later, from inside render."""
        who = self._who(kind, kw)
        bad = set(kw) - set(_COMMON) - set(() if kind in _ANNOTATION else _TAGS)
        if bad:
            raise TypeError(f"{who}: unexpected argument(s) {sorted(bad)}")
        fid = kw.get("id")
        if fid is None:
            fid = self._auto_id(kind, kw)
        elif not isinstance(fid, str) or not fid:
            raise TypeError(f"{who}: id must be a non-empty string, not {fid!r}")
        if fid in self._ids:
            raise ValueError(f"duplicate feature id {fid!r}")
        name, group = kw.get("name"), kw.get("group")
        if name is not None and not isinstance(name, str):
            raise TypeError(f"{who}: name must be a string or None, not {name!r}")
        if group is not None and (not isinstance(group, str) or not group):
            raise TypeError(f"{who}: group must be ONE group name (a string) or None, "
                            f"not {group!r}")
        for flag in ("gm_only", "secret", "allow_outside"):
            v = kw.get(flag)
            if not (v is None or (isinstance(v, (bool, int)) and v in (0, 1))):
                hint = " (the group that reveals it goes in group=)" \
                    if flag == "secret" and isinstance(v, str) else ""
                raise TypeError(f"{who}: {flag} must be True or False, not {v!r}{hint}")
        layer = kw.get("layer") or layer
        if layer not in LAYERS:
            raise ValueError(f"{who}: unknown layer {layer!r}; choose from {', '.join(LAYERS)}")
        number, label = kw.get("number"), kw.get("label", False)
        self._tag_check(who, fid, name, number, label)
        if not kw.get("allow_outside") and not self._on_map(geom):
            if geom["type"] == "point":
                where = "({:g}, {:g}) is off the map".format(*geom["pts"][0])
            else:
                where = "lies entirely off the map"
            raise ValueError(f"{who}: {where} - the map is {self.width:g} x {self.height:g} "
                             f"{self.units}, origin top-left. A typo? Pass "
                             f"allow_outside=True if it is meant.")
        if kw.get("id") is None:
            self._count[kind] = self._count.get(kind, 0) + 1
        f = Feature(fid, name, kind, layer, group,
                    kw.get("gm_only", False), kw.get("secret", False), geom, props, legend)
        self.features.append(f)
        self._ids[fid] = f
        if (number is not None and number is not False) or label:
            self._tag(f, kw, number, label)
        return f

    def _tag_check(self, who, fid, name, number, label):
        """Refuse a bad number= or label= BEFORE the shape itself is registered,
        so that a refused call leaves nothing half-made behind."""
        numbered = number is not None and number is not False
        if numbered and number is not True and not isinstance(number, (int, str)):
            raise TypeError(f"{who}: number= is True, an int or a string such as \"7a\", "
                            f"not {number!r}")
        if label and not name:
            raise ValueError(f"{who}: label= needs a name= to write")
        if isinstance(label, str) and label not in LABEL_STYLES:
            raise ValueError(f"{who}: label= is True or a label style "
                             f"({', '.join(LABEL_STYLES)}), not {label!r}")
        for wanted, tail in ((numbered, "-mark"), (label, "-label")):
            if wanted and fid + tail in self._ids:
                raise ValueError(f"{who}: its {'site' if tail == '-mark' else 'label'} would "
                                 f"be {fid + tail!r}, and that id is taken")

    def _tag(self, f, kw, number=None, label=False, style="normal"):
        """number= and label= on a shape: a numbered site and / or the shape's
        name, at its anchor (the centroid of an area, the middle of a line).
        They are ordinary marker / label features, "<id>-mark" and "<id>-label",
        with the shape's group and secrecy."""
        x, y = f.anchor()
        numbered = number is not None and number is not False
        if numbered:
            self.marker((x, y), f.name, number=None if number is True else number,
                        **self._sub(kw, id=f.id + "-mark"))
        if label and f.name:
            drop = 15.0 / self.ppu if numbered else 0.0       # clear of the numbered disc
            self.label(f.name, (x, y + drop), style=label if isinstance(label, str) else style,
                       **self._sub(kw, id=f.id + "-label"))

    def _site(self, at, kw):
        """Where a marker, label or symbol goes: an (x, y) - or a FEATURE (or
        its id), which stands for the feature's anchor point and passes on its
        group and secrecy unless you give your own. -> ((x, y), feature or None)"""
        if isinstance(at, (Feature, str)):
            f = at if isinstance(at, Feature) else self._ids.get(at)
            if f is None:
                raise ValueError(f"no feature with id {at!r} (features so far: "
                                 f"{', '.join(list(self._ids)[-8:]) or 'none'})")
            for key in ("group", "gm_only", "secret"):
                kw.setdefault(key, getattr(f, key))
            kw.setdefault("allow_outside", True)        # its anchor is where it is
            return f.anchor(), f
        return (float(at[0]), float(at[1])), None

    def _names(self, groups):
        """A list of group names from ONE name or several, checked against the
        map. Everything that takes groups goes through here, so a bare string
        means that one group everywhere (and never its letters)."""
        names = [groups] if isinstance(groups, str) else list(groups or ())
        have = self.groups()
        unknown = [g for g in names if g not in have]
        if unknown:
            raise ValueError(f"unknown reveal group(s) {unknown}; this map has {have}")
        return names

    def _region(self, group):
        return self._regions.setdefault(group, {"polys": [], "pad": None, "exclude": []})

    def _op(self, f, fn, dz=0, phase="shape"):
        """Register a paint step. dz shifts it relative to the feature's layer
        (a road paints its casing at -2 so every casing lies under every fill).
        phase: "shape" = real ground; "pre"/"post" = annotation drawn only on
        the GM and player sheets, before / after the fog."""
        f.ops.append((LAYERS[f.layer] + dz, phase, fn))

    def _stream(self, fid, tag=""):
        return _rng(self.seed, fid, tag)

    def feature(self, fid):
        """Look a feature up by its id."""
        if fid not in self._ids:
            raise KeyError(f"no feature with id {fid!r}")
        return self._ids[fid]

    @staticmethod
    def _sub(kw, **over):
        """Common kwargs for a helper feature spawned by another (a road's name
        label, a cage's bars): same group and secrecy, never the same id or
        name. It is not checked against the map edge - its parent was, and a
        cage half off the map may well have one side wholly off it."""
        out = {k: kw[k] for k in ("group", "gm_only", "secret") if k in kw}
        out["allow_outside"] = True
        out.update(over)
        return out

    # -- ground and zones ------------------------------------------------
    def ground(self, material="sand", **kw):
        """Fill the whole map with a ground material (see MATERIALS)."""
        self._color("ground", kw, "material", material)
        geom = {"type": "polygon", "pts": rect(0, 0, self.width, self.height)}
        f = self._add("ground", geom, "ground", kw, {"material": material})
        f.in_region = False
        self._op(f, lambda c: c.poly(geom["pts"], fill=material))
        return f

    def zone(self, shape, material="dirt", edge=None, **kw):
        """Fill an area with a material: paving, bare rock, a dirt yard."""
        pts = _shape(shape)
        self._color("zone", kw, "material", material)
        self._color("zone", kw, "edge colour", edge, none_ok=True)
        f = self._add("zone", {"type": "polygon", "pts": pts}, "zone", kw,
                      {"material": material})
        self._op(f, lambda c: c.poly(pts, fill=material, edge=edge))
        return f

    def district(self, shape, name=None, label=True, **kw):
        """Dashed outline of a district or ward (annotation: never in the layout)."""
        pts = _shape(shape)
        kw = dict(kw, name=name)
        f = self._add("district", {"type": "polygon", "pts": pts}, "outline", kw)
        f.in_region = False
        self._op(f, lambda c: c.dashed(pts, "gm" if f.gm_only else "ink", 1.6, 11, 7,
                                       closed=True), phase="pre")
        if name and label:
            self.label(name, _centroid(pts), style="district",
                       **self._sub(kw, id=f.id + "-label"))
        return f

    # -- roads -----------------------------------------------------------
    def _run_off(self, pts, width):
        """A road that ends ON the map edge is drawn a little past it, so its
        round end cap falls outside the picture instead of nibbling the corner."""
        out = list(pts)
        for end, nxt in ((0, 1), (-1, -2)):
            x, y = out[end]
            if x <= 0 or y <= 0 or x >= self.width or y >= self.height:
                dx, dy = x - out[nxt][0], y - out[nxt][1]
                ln = math.hypot(dx, dy) or 1.0
                out[end] = (x + dx / ln * width, y + dy / ln * width)
        return out

    def road(self, points, width=20.0, material="road", label=False, kind="road", **kw):
        """A road: polyline with a world width. label=True writes its name along
        the longest straight stretch; label=(x, y) along the stretch nearest
        that point."""
        pts = [tuple(map(float, p)) for p in points]
        self._color(kind, kw, "material", material)
        if label and not kw.get("name"):
            raise ValueError(f"{self._who(kind, kw)}: label= needs a name= to write")
        if label is not True and label and not (isinstance(label, (tuple, list))
                                               and len(label) == 2):
            raise ValueError(f"{self._who(kind, kw)}: label= is True or a point (x, y), "
                             f"not {label!r}")
        f = self._add(kind, {"type": "polyline", "pts": pts, "width": width}, "road", kw,
                      {"material": material}, legend=("Road / street", "road"))
        run = self._run_off(pts, width)

        def casing(c):
            c.path(run, "road_edge", c.w(width) + 2 * c.px(1.3), caps=True)

        def fill(c):
            c.path(run, material, c.w(width), caps=True)

        self._op(f, casing, dz=-2)
        self._op(f, fill)
        if label and f.name:
            # the name runs along the road: on the longest straight stretch, or
            # on the stretch nearest the point given as label=(x, y)
            if label is True:
                i = max(range(len(pts) - 1), key=lambda j: math.dist(pts[j], pts[j + 1]))
                spot = ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                d = (pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            else:
                _, spot, d = _nearest_on_path(pts, (float(label[0]), float(label[1])))
            ang = math.degrees(math.atan2(d[1], d[0]))
            while ang >= 90:                           # keep the text the right way up
                ang -= 180
            while ang < -90:
                ang += 180
            self.label(f.name, spot, angle=ang, style="street",
                       **self._sub(kw, id=f.id + "-label"))
        return f

    def street(self, points, width=12.0, **kw):
        """A narrower road. Same thing, different default width and kind."""
        return self.road(points, width=width, kind="street", **kw)

    def plaza(self, shape, material="plaza", edge="road_edge", **kw):
        """An open paved square or court."""
        pts = _shape(shape)
        self._color("plaza", kw, "material", material)
        self._color("plaza", kw, "edge colour", edge, none_ok=True)
        f = self._add("plaza", {"type": "polygon", "pts": pts}, "plaza", kw,
                      {"material": material}, legend=("Plaza", "plaza"))
        self._op(f, lambda c: c.poly(pts, fill=material,
                                     edge=None if c.flat else edge, width=1.2))
        return f

    # -- walls and gates -------------------------------------------------
    def wall(self, points, thickness=10.0, closed=False, towers=None, tower_r=None,
             tower_shape="round", tower_every=None, gates=(), reveal_side=None, **kw):
        """A defensive wall: polyline with thickness.

        towers       None | "vertices" | list of (x, y)
        tower_every  also put a tower every N world units along the wall
        gates        [(x, y, width), ...] - a gap is cut where the wall passes
                     nearest each point; draw the gatehouse itself with gate()
        reveal_side  closed walls only. A wall in a reveal group uncovers a
                     strip of ground on BOTH sides of itself (the group's pad
                     plus the soft fog edge) - so a perimeter wall tagged with
                     the "outside" group shows the edge of everything built
                     against its inner face. reveal_side="outside" stops that:
                     the group shows the wall, its towers and its gates whole,
                     and nothing within them. "inside" is the reverse (the
                     view from the yard). None = both sides.
        """
        pts = [tuple(map(float, p)) for p in points]
        who = self._who("wall", kw)
        self._choice("wall", kw, "tower_shape", tower_shape, ("round", "square"))
        if isinstance(towers, str) and towers != "vertices":
            raise ValueError(f"{who}: towers is None, \"vertices\" or a list of points, "
                             f"not {towers!r}")
        if reveal_side is not None:
            self._choice("wall", kw, "reveal_side", reveal_side, ("outside", "inside"))
            if not closed:
                raise ValueError(f"{who}: reveal_side needs closed=True - an open wall has "
                                 f"no inside. Use reveal_region(group, exclude=<area>, "
                                 f"keep=[wall]) for the ground behind it.")
            if not kw.get("group"):
                raise ValueError(f"{who}: reveal_side needs group= - it is that group's "
                                 f"reveal which is cut at the wall")
            if kw.get("gm_only"):
                raise ValueError(f"{who}: a gm_only wall is in no player render and "
                                 f"uncovers nothing; reveal_side has nothing to cut")
        path = pts + ([pts[0]] if closed else [])
        gaps = []
        for gx, gy, gw in gates:
            s, _, _ = _nearest_on_path(path, (gx, gy))
            gaps.append((s - gw / 2.0, s + gw / 2.0))
        parts = _cut_path(pts, gaps, closed)
        tower_r = thickness * 1.15 if tower_r is None else tower_r
        tpts = []
        if towers == "vertices" or towers is True:
            tpts += pts
        elif towers:
            tpts += [tuple(map(float, t)) for t in towers]
        if tower_every:
            total, s = _path_len(path), tower_every
            while s < total - tower_every * 0.4:
                tpts.append(_at(path, s))
                s += tower_every
        # no tower may stand in a gate opening
        tpts = [t for t in tpts
                if not any(a - tower_r * 0.5 < _nearest_on_path(path, t)[0] < b + tower_r * 0.5
                           for a, b in gaps)]
        geom = {"type": "polyline", "pts": pts, "width": thickness, "closed": closed}
        if tpts and tower_shape == "square":
            # The towers stand proud of the wall's own band. Recording their
            # outlines lets everything that asks "what ground does this wall
            # cover?" (reveal regions, conceal, the kept side of a one-sided
            # wall) get the whole answer.
            geom["extra"] = [rect(t[0] - tower_r, t[1] - tower_r, 2 * tower_r, 2 * tower_r)
                             for t in tpts]
        elif tpts:
            geom["discs"] = [(t[0], t[1], tower_r) for t in tpts]
        f = self._add("wall", geom, "wall", kw,
                      {"towers": _r(tpts), "gates": _r([list(g) for g in gates])},
                      legend=("Wall", "wall"))
        if reveal_side is not None:
            # An exclusion on the wall's group: the ground inside the wall's
            # centre line (outside it, for "inside") - less the wall itself,
            # which is kept. gate(wall=...) adds itself to `keep`.
            f.props["reveal_side"] = reveal_side
            f.side = {"poly": list(pts), "invert": reveal_side == "inside", "keep": [f.id]}
            self._region(f.group)["exclude"].append(f.side)

        def draw(c):
            wpx = c.w(thickness, 2)
            for part in parts:
                whole = closed and not gaps
                loop = part[:-1] if whole else part
                c.path(loop, "wall_edge", wpx + 2 * c.px(1), closed=whole)
                c.path(loop, "wall", wpx, closed=whole)
            r = tower_r * c.k
            for t in tpts:
                if tower_shape == "square":
                    c.poly(rect(t[0] - tower_r, t[1] - tower_r, 2 * tower_r, 2 * tower_r),
                           fill="tower", edge="wall_edge", width=1.2)
                else:
                    c.disc(t, r, fill="tower", edge="wall_edge", width=1.2)

        self._op(f, draw)
        return f

    def gate(self, at, width=20.0, angle=0.0, depth=None, wall=None, towers=True, **kw):
        """A gatehouse across a wall. `angle` is the direction the WALL runs at
        the gate (degrees clockwise from +x); pass wall=<wall feature> to read
        it off the wall instead. Paints the opening itself, so it also works
        on a wall with no gap cut (a postern added later, a gm_only sally port)."""
        at = (float(at[0]), float(at[1]))
        thick = 10.0
        if wall is not None:
            if isinstance(wall, str):
                if wall not in self._ids:
                    raise ValueError(f"{self._who('gate', kw)}: wall={wall!r} is not the id "
                                     f"of a feature on this map")
                wall = self._ids[wall]
            g = wall.geom
            path = g["pts"] + ([g["pts"][0]] if g.get("closed") else [])
            _, at, d = _nearest_on_path(path, at)
            angle = math.degrees(math.atan2(d[1], d[0]))
            thick = g["width"]
        depth = thick * 1.5 if depth is None else depth
        opening = rrect(at[0], at[1], width, depth * 1.05, angle)
        a = math.radians(angle)
        ux, uy = math.cos(a), math.sin(a)
        tw = depth * 1.15                               # flanking tower size
        flank = [rrect(at[0] + s * ux * (width / 2 + tw / 2),
                       at[1] + s * uy * (width / 2 + tw / 2), tw, tw * 1.25, angle)
                 for s in (-1, 1)] if towers else []
        geom = {"type": "polygon", "pts": opening}
        if flank:
            geom["extra"] = flank                       # the towers beside the opening
        f = self._add("gate", geom, "gate", kw,
                      {"width": width, "angle": _r(angle)}, legend=("Gate", "door"))
        if wall is not None and wall.side is not None:
            wall.side["keep"].append(f.id)              # a one-sided wall shows its gates whole

        def draw(c):
            c.poly(opening, fill="road")
            for t in flank:
                c.poly(t, fill="tower", edge="wall_edge", width=1.2)
            # the leaves of the gate: a thin bar across the opening
            c.d.line([c.p((at[0] - ux * width / 2, at[1] - uy * width / 2)),
                      c.p((at[0] + ux * width / 2, at[1] + uy * width / 2))],
                     fill=c.c("door"), width=max(c.px(1.5), c.w(depth * 0.16)))

        self._op(f, draw)
        return f

    # -- water -----------------------------------------------------------
    def water(self, shape, shore=True, ripples=True, **kw):
        """Open water: a polygon with a shoreline."""
        pts = _shape(shape)
        f = self._add("water", {"type": "polygon", "pts": pts}, "water", kw,
                      legend=("Water", "water"))
        sp = 0.045 * self._unit
        rip = _scatter(pts, int(min(350, _area(pts) / (sp * sp))),
                       self._stream(f.id, "ripple")) if ripples else []

        def draw(c):
            c.poly(pts, fill="water", edge="shore" if shore else None,
                   width=2.6 if c.flat else 2.0)
            if rip and not c.flat:
                def marks(d, P):
                    for x, y in rip:
                        d.line([P((x - sp * 0.2, y)), P((x + sp * 0.2, y))],
                               fill=c.c("ripple") + (255,), width=c.px(1))
                c.clipped(pts, marks)

        self._op(f, draw)
        return f

    def river(self, points, width=10.0, **kw):
        """Running water: a polyline with a width and two banks."""
        pts = [tuple(map(float, p)) for p in points]
        f = self._add("river", {"type": "polyline", "pts": pts, "width": width}, "water",
                      kw, legend=("Water", "water"))
        run = self._run_off(pts, width)

        def draw(c):
            c.path(run, "shore", c.w(width) + 2 * c.px(1.6), caps=True)
            c.path(run, "water", c.w(width), caps=True)

        self._op(f, draw)
        return f

    def island(self, shape, material="island", **kw):
        """Dry ground standing in water."""
        pts = _shape(shape)
        self._color("island", kw, "material", material)
        f = self._add("island", {"type": "polygon", "pts": pts}, "island", kw,
                      {"material": material})
        self._op(f, lambda c: c.poly(pts, fill=material, edge="shore", width=2.0))
        return f

    def bridge(self, p1, p2, width=12.0, **kw):
        """A straight bridge deck with parapets, drawn over water and roads."""
        p1, p2 = tuple(map(float, p1)), tuple(map(float, p2))
        deck = _thick([p1, p2], width)[0]
        f = self._add("bridge", {"type": "polyline", "pts": [p1, p2], "width": width},
                      "bridge", kw, legend=("Bridge / causeway", "bridge"))

        def draw(c):
            c.poly(deck, fill="bridge")
            for a, b in ((deck[0], deck[1]), (deck[3], deck[2])):
                c.seg(a, b, "bridge_edge", 2.4)

        self._op(f, draw)
        return f

    def causeway(self, points, width=20.0, **kw):
        """A raised road across water or mud: a road with a heavy embankment edge."""
        pts = [tuple(map(float, p)) for p in points]
        f = self._add("causeway", {"type": "polyline", "pts": pts, "width": width},
                      "bridge", kw, legend=("Bridge / causeway", "bridge"))

        def draw(c):
            c.path(pts, "bridge_edge", c.w(width) + 2 * c.px(2.4))
            c.path(pts, "bridge", c.w(width))

        self._op(f, draw)
        return f

    # -- vegetation ------------------------------------------------------
    def forest(self, shape, density=1.0, tree_r=None, **kw):
        """Woodland: green fill stippled with canopies."""
        pts = _shape(shape)
        tree_r = 0.011 * self._unit if tree_r is None else tree_r
        f = self._add("forest", {"type": "polygon", "pts": pts}, "vegetation", kw,
                      legend=("Trees / scrub", "forest"))
        n = int(min(1500, density * _area(pts) / (tree_r * tree_r * 9)))
        rng = self._stream(f.id, "trees")
        dots = [(x, y, tree_r * rng.uniform(0.7, 1.25)) for x, y in _scatter(pts, n, rng)]

        def draw(c):
            c.poly(pts, fill="forest")

            def canopy(d, P):
                for x, y, r in dots:
                    cx, cy = P((x, y))
                    rr = r * c.k
                    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                              fill=c.c("forest_dot") + (255,))
            c.clipped(pts, canopy)

        self._op(f, draw)
        return f

    def _lattice(self, pts, spacing, angle):
        """Grid points inside a polygon, the grid turned by `angle` degrees."""
        cx, cy = _centroid(pts)
        x0, y0, x1, y1 = _bbox(pts)
        rad = math.hypot(x1 - x0, y1 - y0) / 2 + spacing
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        n = int(rad / spacing) + 1
        out = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                p = (cx + i * spacing * ca - j * spacing * sa,
                     cy + i * spacing * sa + j * spacing * ca)
                if _in_poly(p, pts):
                    out.append(p)
        return out

    def orchard(self, shape, spacing=None, angle=0.0, tree_r=None, **kw):
        """Trees planted on a regular grid."""
        pts = _shape(shape)
        spacing = 0.03 * self._unit if spacing is None else spacing
        tree_r = spacing * 0.33 if tree_r is None else tree_r
        f = self._add("orchard", {"type": "polygon", "pts": pts}, "vegetation", kw,
                      {"spacing": spacing, "angle": angle}, legend=("Orchard", "orchard"))
        dots = self._lattice(pts, spacing, angle)

        def draw(c):
            for q in dots:
                c.disc(q, tree_r * c.k, fill="orchard",
                       edge=None if c.flat else "tree_edge", width=1)

        self._op(f, draw)
        return f

    def field(self, shape, spacing=None, angle=0.0, **kw):
        """Cultivated ground: a light fill ruled with crop rows at `angle`."""
        pts = _shape(shape)
        spacing = 0.016 * self._unit if spacing is None else spacing
        f = self._add("field", {"type": "polygon", "pts": pts}, "vegetation", kw,
                      {"spacing": spacing, "angle": angle}, legend=("Fields", "field"))
        cx, cy = _centroid(pts)
        x0, y0, x1, y1 = _bbox(pts)
        rad = math.hypot(x1 - x0, y1 - y0) / 2 + spacing
        a = math.radians(angle)
        ux, uy = math.cos(a), math.sin(a)
        rows = []
        for i in range(-int(rad / spacing) - 1, int(rad / spacing) + 2):
            ox, oy = cx - uy * i * spacing, cy + ux * i * spacing
            rows.append(((ox - ux * rad, oy - uy * rad), (ox + ux * rad, oy + uy * rad)))

        def draw(c):
            c.poly(pts, fill="field")

            def rule(d, P):
                for p, q in rows:
                    d.line([P(p), P(q)], fill=c.c("field_row") + (255,),
                           width=c.px(1.6 if c.flat else 1.0))
            c.clipped(pts, rule)
            if not c.flat:
                c.poly(pts, edge="field_row", width=1.0)

        self._op(f, draw)
        return f

    def garden(self, shape, **kw):
        """An ornamental garden: green fill with shrubs."""
        pts = _shape(shape)
        f = self._add("garden", {"type": "polygon", "pts": pts}, "vegetation", kw,
                      legend=("Garden", "garden"))
        r = 0.007 * self._unit
        rng = self._stream(f.id, "shrubs")
        dots = _scatter(pts, int(min(400, _area(pts) / (r * r * 22))), rng, margin=r)

        def draw(c):
            c.poly(pts, fill="garden", edge=None if c.flat else "garden_dot", width=1.0)
            for q in dots:
                c.disc(q, r * c.k, fill="garden_dot")

        self._op(f, draw)
        return f

    def tree(self, at, r=None, **kw):
        """A single tree (canopy seen from above)."""
        at = (float(at[0]), float(at[1]))
        r = 0.012 * self._unit if r is None else r
        f = self._add("tree", {"type": "point", "pts": [at], "r": r}, "tree", kw,
                      legend=("Trees / scrub", "forest"))
        self._op(f, lambda c: c.disc(at, r * c.k, fill="tree", edge="tree_edge", width=1.2))
        return f

    # -- buildings -------------------------------------------------------
    def building(self, shape, roof="flat", courtyard=0.0, **kw):
        """A building seen from above.

        shape      (x, y, w, h) | (cx, cy, w, h, angle) | [(x, y), ...]
        roof       flat | gable | hip | dome | tile | slum | ruin
        courtyard  0..0.8 - open court in the middle, as a fraction of the
                   building's short side
        number, label  (as on every shape) number=True drops a numbered site
                   on it, label=True writes its name on it
        """
        pts = _shape(shape)
        self._choice("building", kw, "roof", roof, ROOFS)
        court = _inset(pts, _obb(pts)[4] * (1 - courtyard) / 2) if courtyard > 0 else None
        f = self._add("building", {"type": "polygon", "pts": pts}, "building", kw,
                      {"roof": roof}, legend=(ROOFS[roof], "roof_" + roof))

        def draw(c):
            _roof(c, pts, roof)
            if court:
                c.poly(court, fill="court", edge="roof_edge", width=1.0)

        self._op(f, draw)
        return f

    def block_fill(self, shape, style="tenement", seed=0, scale=1.0, base="alley", **kw):
        """Pack a city block with irregular building footprints and alleys.

        style  slum      tiny, crowded, crooked
               tenement  mid-sized, tight
               merchant  larger, some courtyards and pitched roofs
               noble     big walled estates with a house, courtyard and garden
        seed   another seed = another arrangement of the same block
        scale  multiplies building size (the presets assume feet)
        base   ground material showing between the buildings (None = leave)

        Works by cutting the polygon in two again and again (each cut across
        the piece's long side) until the pieces are lot-sized, then shrinking
        each lot to leave an alley. Best on convex or gently concave blocks.
        """
        pts = _shape(shape)
        self._choice("block", kw, "style", style, BLOCK_STYLES)
        self._color("block", kw, "base", base, none_ok=True)
        st = BLOCK_STYLES[style]
        f = self._add("block", {"type": "polygon", "pts": pts}, "block", kw,
                      {"style": style, "seed": seed})
        rng = self._stream(f.id, f"block{seed}")
        amin, amax = st["lot"][0] * scale * scale, st["lot"][1] * scale * scale
        parts = []                                     # (kind, pts, roof)
        for lot in _subdivide(pts, rng, amin, amax, st["turn"]):
            alley = rng.uniform(*st["alley"]) * scale
            body = _inset(lot, alley / 2)
            if body is None or rng.random() < st["skip"]:
                continue
            lv = _obb(body)[4]
            if style == "noble":
                parts.append(("garden", body, None))
                c0, u, _, lu, _ = _obb(body)
                house = _inset(body, lv * rng.uniform(0.10, 0.16))
                if house:                              # garden end: cut the house back
                    cut = lu * rng.uniform(0.08, 0.22) * rng.choice((-1, 1))
                    sgn = -1 if cut > 0 else 1
                    house = _clip_half(house, c0[0] + u[0] * cut, c0[1] + u[1] * cut,
                                       u[0] * sgn, u[1] * sgn)
                if house and len(house) >= 3 and _area(house) > amin * 0.12:
                    roof = _pick(rng, st["roofs"])
                    parts.append(("building", house, roof))
                    if roof != "dome" and rng.random() < st["court"]:
                        court = _inset(house, _obb(house)[4] * rng.uniform(0.27, 0.34))
                        if court:
                            parts.append(("court", court, None))
                continue
            amp = min(alley * 0.35, st["jitter"] * lv)   # crookedness, never into a neighbour
            body = [(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in body]
            roof = _pick(rng, st["roofs"])
            parts.append(("building", body, roof))
            if roof != "dome" and rng.random() < st["court"]:
                court = _inset(body, _obb(body)[4] * rng.uniform(0.28, 0.36))
                if court:
                    parts.append(("court", court, None))
        f.geom["parts"] = [p[1] for p in parts if p[0] == "building"]
        f.props["buildings"] = len(f.geom["parts"])
        # One key line per roof actually used - and, for each line, where those
        # roofs are, so a player sheet's key lists only what is out of the fog.
        f.key_pts = {}
        for kind, q, roof in parts:
            item = ("Garden", "garden") if kind == "garden" else \
                (ROOFS[roof], "roof_" + roof) if kind == "building" else None
            if item:
                f.key_pts.setdefault(item, []).append(_centroid(q))
        f.legend = sorted(f.key_pts, key=lambda it: list(_PARCH).index(it[1]))

        def draw(c):
            if base:
                c.poly(pts, fill=base)
            for kind, q, roof in parts:
                if kind == "garden":
                    c.poly(q, fill="garden", edge="wall", width=1.6)
                elif kind == "court":
                    c.poly(q, fill="court", edge="roof_edge", width=1.0)
                else:
                    _roof(c, q, roof)

        self._op(f, draw)
        return f

    # -- tents and stalls ------------------------------------------------
    def tent(self, at, w=12.0, h=None, angle=0.0, **kw):
        """A tent: a rectangle with its ridges and centre pole."""
        pts = rrect(at[0], at[1], w, w if h is None else h, angle)
        f = self._add("tent", {"type": "polygon", "pts": pts}, "building", kw,
                      legend=("Tent / stall", "tent"))

        def draw(c):
            c.poly(pts, fill="tent", edge="roof_edge", width=1.0)
            c.seg(pts[0], pts[2], "roof_edge", 1.0)
            c.seg(pts[1], pts[3], "roof_edge", 1.0)

        self._op(f, draw)
        return f

    def stall(self, at, w=10.0, h=6.0, angle=0.0, **kw):
        """A market stall under a striped awning."""
        pts = rrect(at[0], at[1], w, h, angle)
        f = self._add("stall", {"type": "polygon", "pts": pts}, "building", kw,
                      legend=("Tent / stall", "tent"))
        self._op(f, lambda c: _awning(c, pts))
        return f

    def market(self, shape, stall=(10.0, 6.0), gap=5.0, angle=0.0, seed=0, fill=0.8, **kw):
        """Rows of stalls filling an area. `fill` is the share of pitches taken."""
        pts = _shape(shape)
        f = self._add("market", {"type": "polygon", "pts": pts}, "building", kw,
                      {"seed": seed}, legend=("Tent / stall", "tent"))
        rng = self._stream(f.id, f"market{seed}")
        sw, sh = stall
        cx, cy = _centroid(pts)
        x0, y0, x1, y1 = _bbox(pts)
        rad = math.hypot(x1 - x0, y1 - y0) / 2
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        dx, dy = sw + gap * 0.5, sh + gap * 1.6          # tight along a row, a lane between rows
        stalls = []
        for j in range(-int(rad / dy) - 1, int(rad / dy) + 2):
            for i in range(-int(rad / dx) - 1, int(rad / dx) + 2):
                px, py = cx + i * dx * ca - j * dy * sa, cy + i * dx * sa + j * dy * ca
                q = rrect(px, py, sw * rng.uniform(0.8, 1.05), sh, angle + rng.uniform(-4, 4))
                if all(_in_poly(v, pts) for v in q) and rng.random() < fill:
                    stalls.append(q)
        f.geom["parts"] = stalls
        f.props["stalls"] = len(stalls)

        def draw(c):
            for q in stalls:
                _awning(c, q)

        self._op(f, draw)
        return f

    # -- small details ---------------------------------------------------
    def well(self, at, r=4.0, **kw):
        """A well: stone rim round dark water."""
        at = (float(at[0]), float(at[1]))
        f = self._add("well", {"type": "point", "pts": [at], "r": r}, "detail", kw,
                      legend=("Well / fountain", "fountain"))

        def draw(c):
            c.disc(at, r * c.k, fill="well")
            c.disc(at, r * 0.58 * c.k, fill="water")

        self._op(f, draw)
        return f

    def fountain(self, at, r=8.0, **kw):
        """A fountain: a round basin with a centre piece."""
        at = (float(at[0]), float(at[1]))
        f = self._add("fountain", {"type": "point", "pts": [at], "r": r}, "detail", kw,
                      legend=("Well / fountain", "fountain"))

        def draw(c):
            c.disc(at, r * c.k, fill="fountain", edge="wall_edge", width=2.0)
            c.disc(at, r * 0.24 * c.k, fill="well")

        self._op(f, draw)
        return f

    def pillar(self, at, r=1.5, shape="round", **kw):
        """A column or square pier."""
        at = (float(at[0]), float(at[1]))
        self._choice("pillar", kw, "shape", shape, ("round", "square"))
        f = self._add("pillar", {"type": "point", "pts": [at], "r": r}, "wall", kw)

        def draw(c):
            if shape == "square":
                c.poly(rect(at[0] - r, at[1] - r, 2 * r, 2 * r), fill="pillar")
            else:
                c.disc(at, r * c.k, fill="pillar")

        self._op(f, draw)
        return f

    def pit(self, shape, r=None, **kw):
        """A pit or shaft. Give a polygon, or a centre point plus r for a round one."""
        pts = ellipse(shape[0], shape[1], r) if r is not None else _shape(shape)
        f = self._add("pit", {"type": "polygon", "pts": pts}, "detail", kw,
                      legend=("Pit", "pit"))

        def draw(c):
            c.poly(pts, fill="pit", edge="ink", width=1.4)
            inner = None if c.flat else _inset(pts, _obb(pts)[4] * 0.14)
            if inner:
                c.poly(inner, edge="solid", width=1.0)

        self._op(f, draw)
        return f

    def arena_floor(self, shape, **kw):
        """Raked sand: the floor of an arena or fighting pit."""
        pts = _shape(shape)
        f = self._add("arena", {"type": "polygon", "pts": pts}, "zone", kw,
                      legend=("Arena sand", "arena"))
        sp = 0.02 * self._unit
        dots = _scatter(pts, int(min(900, _area(pts) / (sp * sp))), self._stream(f.id, "sand"))

        def draw(c):
            c.poly(pts, fill="arena", edge=None if c.flat else "arena_dot", width=1.2)
            if not c.flat:
                for q in dots:
                    c.disc(q, c.px(0.9), fill="arena_dot")

        self._op(f, draw)
        return f

    def bars(self, p1, p2, spacing=None, **kw):
        """Cage bars or a portcullis between two points: a rail with bar ends."""
        p1, p2 = tuple(map(float, p1)), tuple(map(float, p2))
        ln = math.dist(p1, p2)
        spacing = max(ln / 40, 0.0045 * self._unit) if spacing is None else spacing
        n = max(2, int(round(ln / spacing)) + 1)
        f = self._add("bars", {"type": "polyline", "pts": [p1, p2], "width": spacing * 0.5},
                      "door", kw, legend=("Bars", "bars"))

        def draw(c):
            c.seg(p1, p2, "bars", 1.0)
            r = max(c.px(1.3), spacing * 0.22 * c.k)
            for i in range(n):
                t = i / (n - 1)
                c.disc((p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t), r,
                       fill="bars")

        self._op(f, draw)
        return f

    def cage(self, shape, floor="floor_dirt", spacing=None, **kw):
        """A barred cage or slave pen: bars on every side."""
        pts = _shape(shape)
        self._color("cage", kw, "floor", floor)
        f = self._add("cage", {"type": "polygon", "pts": pts}, "floor", kw,
                      legend=("Bars", "bars"))
        self._op(f, lambda c: c.poly(pts, fill=floor))
        for i in range(len(pts)):
            self.bars(pts[i], pts[(i + 1) % len(pts)], spacing=spacing,
                      **self._sub(kw, id=f"{f.id}-bars{i + 1}"))
        return f

    def cells(self, x, y, w, h, n, front="s", floor="floor", thickness=None, **kw):
        """A row of n cells in the rectangle (x, y, w, h): solid walls on three
        sides, partitions between, bars across the `front` side (n/s/e/w)."""
        keep = self._wall_t()                   # cells must not change the map's default
        t = keep if thickness is None else thickness
        box = rect(x, y, w, h)
        self._choice("cells", kw, "front", front, ("n", "s", "e", "w"))
        self._color("cells", kw, "floor", floor)
        f = self._add("cells", {"type": "polygon", "pts": box}, "floor", kw,
                      {"cells": n, "front": front}, legend=("Bars", "bars"))
        self._op(f, lambda c: c.poly(box, fill=floor))
        sub = lambda i, tag: self._sub(kw, id=f"{f.id}-{tag}{i}")
        along_x = front in ("n", "s")
        side = {"n": (box[0], box[1]), "s": (box[3], box[2]),
                "w": (box[0], box[3]), "e": (box[1], box[2])}[front]
        back = {"n": [box[0], box[3], box[2], box[1]], "s": [box[3], box[0], box[1], box[2]],
                "w": [box[0], box[1], box[2], box[3]], "e": [box[1], box[0], box[3], box[2]]}[front]
        self.interior_wall(back, thickness=t, **sub(0, "wall"))
        for i in range(1, n):
            if along_x:
                a, b = (x + w * i / n, y), (x + w * i / n, y + h)
            else:
                a, b = (x, y + h * i / n), (x + w, y + h * i / n)
            self.interior_wall([a, b], thickness=t, **sub(i, "wall"))
        self.bars(side[0], side[1], **sub(0, "bars"))
        self._wt = keep
        return f

    def stairs(self, shape, direction=0.0, step=None, **kw):
        """A flight of stairs. `direction` is the way UP, in degrees clockwise
        from +x: 0 = climbing to the right of the page, 90 = down the page,
        180 = to the left, 270 = up the page."""
        pts = _shape(shape)
        a = math.radians(direction)
        ux, uy = math.cos(a), math.sin(a)
        proj = [p[0] * ux + p[1] * uy for p in pts]
        lo, hi = min(proj), max(proj)
        step = (hi - lo) / max(4, min(14, int((hi - lo) * self.ppu / 7))) if step is None else step
        cx, cy = _centroid(pts)
        span = math.hypot(*(_bbox(pts)[2 + i] - _bbox(pts)[i] for i in (0, 1)))
        treads, s = [], lo + step
        while s < hi - step * 0.2:
            ox = cx + ux * (s - (cx * ux + cy * uy))
            oy = cy + uy * (s - (cx * ux + cy * uy))
            treads.append(((ox - uy * span, oy + ux * span), (ox + uy * span, oy - ux * span)))
            s += step
        f = self._add("stairs", {"type": "polygon", "pts": pts}, "detail", kw,
                      {"up_deg": direction}, legend=("Stairs", "stairs"))

        def draw(c):
            c.poly(pts, fill="stairs")

            def lines(d, P):
                for p, q in treads:
                    d.line([P(p), P(q)], fill=c.c("stair_line") + (255,), width=c.px(1.1))
            c.clipped(pts, lines)
            c.poly(pts, edge="stair_line", width=1.1)

        self._op(f, draw)
        return f

    # -- rough ground ----------------------------------------------------
    def cliff(self, points, side="left", depth=None, spacing=None, **kw):
        """A cliff or steep slope: the crest line with hachures running down
        the `side` ("left" or "right" of the direction the points are given)."""
        pts = [tuple(map(float, p)) for p in points]
        self._choice("cliff", kw, "side", side, ("left", "right"))
        depth = 0.025 * self._unit if depth is None else depth
        spacing = depth * 0.42 if spacing is None else spacing
        sgn = 1.0 if side == "left" else -1.0
        total, s, i, ticks = _path_len(pts), 0.0, 0, []
        while s <= total:
            _, p, d = _nearest_on_path(pts, _at(pts, s))
            ln = depth * (1.0 if i % 2 == 0 else 0.6)
            ticks.append((p, (p[0] + d[1] * sgn * ln, p[1] - d[0] * sgn * ln)))
            s += spacing
            i += 1
        f = self._add("cliff", {"type": "polyline", "pts": pts, "width": depth * 2},
                      "terrain", kw, {"side": side}, legend=("Cliff / slope", "cliff"))

        def draw(c):
            for p, q in ticks:
                c.seg(p, q, "cliff", 1.6 if c.flat else 1.1)
            c.path(pts, "cliff", c.px(2.6))

        self._op(f, draw)
        return f

    def dunes(self, shape, density=1.0, **kw):
        """Dune sand: a sand fill stippled with crescents and grains."""
        pts = _shape(shape)
        f = self._add("dunes", {"type": "polygon", "pts": pts}, "terrain", kw,
                      legend=("Dunes", "dune"))
        sp = 0.05 * self._unit
        rng = self._stream(f.id, "dunes")
        arcs = [(x, y, sp * rng.uniform(0.25, 0.5))
                for x, y in _scatter(pts, int(min(500, density * _area(pts) / (sp * sp))), rng)]
        grains = _scatter(pts, len(arcs) * 4, rng)

        def draw(c):
            c.poly(pts, fill="dune")

            def marks(d, P):
                col = c.c("dune_mark") + (255,)
                for x, y, r in arcs:
                    cx, cy = P((x, y))
                    rr = r * c.k
                    d.arc([cx - rr, cy - rr * 0.6, cx + rr, cy + rr * 0.6], 200, 340,
                          fill=col, width=c.px(1.4 if c.flat else 1.1))
                if not c.flat:
                    for q in grains:
                        gx, gy = P(q)
                        e = c.px(0.7)
                        d.ellipse([gx - e, gy - e, gx + e, gy + e], fill=col)
            c.clipped(pts, marks)

        self._op(f, draw)
        return f

    def rubble(self, shape, r=None, density=1.0, **kw):
        """Fallen stone. A polygon, or a centre point plus r for a round patch."""
        pts = ellipse(shape[0], shape[1], r, n=20) if r is not None else _shape(shape)
        f = self._add("rubble", {"type": "polygon", "pts": pts}, "detail", kw,
                      legend=("Rubble", "rubble"))
        size = 0.006 * self._unit
        rng = self._stream(f.id, "rubble")
        stones = []
        for x, y in _scatter(pts, int(min(600, density * _area(pts) / (size * size * 9))), rng):
            rr, a0 = size * rng.uniform(0.5, 1.3), rng.uniform(0, 6.28)
            stones.append([(x + rr * rng.uniform(0.6, 1.0) * math.cos(a0 + k * 1.2566),
                            y + rr * rng.uniform(0.6, 1.0) * math.sin(a0 + k * 1.2566))
                           for k in range(5)])

        def draw(c):
            for q in stones:
                c.poly(q, fill="rubble", edge=None if c.flat else "ink", width=1.0)

        self._op(f, draw)
        return f

    # -- interiors -------------------------------------------------------
    def _wall_t(self):
        return getattr(self, "_wt", 1.0)

    def room(self, shape, floor="floor", name=None, number=None, label=False,
             walls=False, thickness=None, **kw):
        """A room: a floor fill. Doors and walls are separate calls.

        floor   floor | floor_wood | floor_dirt | floor_tile | any material
        number  True = next free number, or an explicit number: puts a numbered
                marker in the room and an entry in the legend
        label   True writes the room's name in it (or a label style: "small")
        walls   True also walls the room's outline (shared walls just overlap)
        """
        pts = _shape(shape)
        kw = dict(kw, name=name)
        self._color("room", kw, "floor", floor)
        self._tag_check(self._who("room", kw), kw.get("id") or self._auto_id("room", kw),
                        name, number, label)
        f = self._add("room", {"type": "polygon", "pts": pts}, "floor", kw, {"floor": floor})
        self._op(f, lambda c: c.poly(pts, fill=floor))
        if walls:
            self.interior_wall(pts, closed=True, thickness=thickness,
                               **self._sub(kw, id=f.id + "-walls"))
        self._tag(f, kw, number, label, style="room")
        return f

    def interior_wall(self, points, thickness=None, closed=False, **kw):
        """Wall segments of a building: a polyline with thickness (world units).
        The thickness given here becomes the default for later walls and doors."""
        pts = [tuple(map(float, p)) for p in points]
        t = self._wall_t() if thickness is None else float(thickness)
        self._wt = t
        ext = list(pts)
        if not closed and len(pts) >= 2:
            # square the ends off by half a thickness so corners made of
            # separate segments close up instead of leaving a notch
            for end, nxt in ((0, 1), (-1, -2)):
                dx, dy = ext[end][0] - ext[nxt][0], ext[end][1] - ext[nxt][1]
                ln = math.hypot(dx, dy) or 1.0
                ext[end] = (ext[end][0] + dx / ln * t / 2, ext[end][1] + dy / ln * t / 2)
        f = self._add("iwall", {"type": "polyline", "pts": pts, "width": t, "closed": closed},
                      "wall", kw, legend=("Wall", "iwall"))
        self._op(f, lambda c: c.path(ext, "iwall", c.w(t, 1.6), closed=closed))
        return f

    def door(self, at, width=4.0, angle=0.0, kind="door", thickness=None,
             floor="floor", **kw):
        """A door in a wall. `angle` is the direction the WALL runs (0 = a wall
        running left-right across the page, 90 = up-down).

        kind  door | double | arch | bars | secret
        A door paints its opening OVER the wall, so leaving a door out of a
        render (gm_only, or secret and not yet found) leaves the wall whole.
        kind="secret" sets secret=True unless you say otherwise.
        """
        at = (float(at[0]), float(at[1]))
        t = self._wall_t() if thickness is None else float(thickness)
        self._choice("door", kw, "kind", kind, ("door", "double", "arch", "bars", "secret"))
        self._color("door", kw, "floor", floor)
        if kind == "secret":
            kw.setdefault("secret", True)
        gap = rrect(at[0], at[1], width, t * 1.3, angle)
        leaf = rrect(at[0], at[1], width, t * 0.5, angle)
        a = math.radians(angle)
        ux, uy = math.cos(a), math.sin(a)
        f = self._add("door", {"type": "polygon", "pts": gap}, "door", kw,
                      {"door": kind, "width": width, "angle": angle},
                      legend=("Secret door", "gm") if kind == "secret" else ("Door", "door"))

        def draw(c):
            if kind == "secret":
                if c.flat:
                    return                      # to the artist a secret door is wall
                c.poly(gap, fill=floor)
                _text(c, at, "S", role="bold", size=max(9, min(width, t * 4) * self.ppu * 0.9),
                      color="gm", halo=False)
                return
            c.poly(gap, fill=floor)
            if kind == "bars":
                n = max(3, int(width * c.k / c.px(5)))
                for i in range(n):
                    s = (i / (n - 1) - 0.5) * width
                    c.disc((at[0] + ux * s, at[1] + uy * s), max(c.px(1.2), t * 0.2 * c.k),
                           fill="bars")
            elif kind != "arch":
                c.poly(leaf, fill="door", edge="furn_edge", width=1.0)
                if kind == "double":
                    c.seg((at[0] + uy * t * 0.25, at[1] - ux * t * 0.25),
                          (at[0] - uy * t * 0.25, at[1] + ux * t * 0.25), "furn_edge", 1.0)

        self._op(f, draw)
        return f

    def furniture(self, kind, at, w=None, h=None, angle=0.0, **kw):
        """A furniture glyph: bed, table, round_table, chest, altar, pool,
        bench, crate, barrel, statue, firepit, throne, shelf.
        w, h default to a sensible size in feet; `angle` turns it clockwise."""
        if not isinstance(kind, str) or kind not in FURNITURE:
            raise ValueError(f"furniture(): unknown kind {kind!r}; "
                             f"choose from {', '.join(FURNITURE)}")
        w = FURNITURE[kind][0] if w is None else w
        h = FURNITURE[kind][1] if h is None else h
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)

        def T(lx, ly):                          # glyph-local -> world
            return (at[0] + lx * ca - ly * sa, at[1] + lx * sa + ly * ca)

        def R(x0, y0, x1, y1):                  # local rectangle -> world polygon
            return [T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)]

        body = R(-w / 2, -h / 2, w / 2, h / 2)
        oval = [T(w / 2 * math.cos(i * math.pi / 14), h / 2 * math.sin(i * math.pi / 14))
                for i in range(28)]
        rnd = kind in ("round_table", "barrel", "statue", "firepit")
        f = self._add(kind, {"type": "polygon", "pts": oval if rnd else body},
                      "furniture", kw, {"w": w, "h": h, "angle": angle})

        def draw(c):
            e = "furn_edge"
            if kind == "bed":
                c.poly(body, fill="furn_soft", edge=e)
                c.poly(R(-w * 0.36, -h * 0.44, w * 0.36, -h * 0.24), fill="marker_fill", edge=e)
                c.seg(T(-w / 2, -h * 0.14), T(w / 2, -h * 0.14), e)
            elif kind in ("table", "bench", "shelf"):
                c.poly(body, fill="furniture", edge=e)
                if kind == "shelf":
                    for i in range(1, 4):
                        c.seg(T(-w / 2 + w * i / 4, -h / 2), T(-w / 2 + w * i / 4, h / 2), e)
            elif kind == "round_table":
                c.poly(oval, fill="furniture", edge=e)
            elif kind == "chest":
                c.poly(body, fill="furniture", edge=e, width=1.3)
                c.seg(T(-w / 2, -h * 0.12), T(w / 2, -h * 0.12), e)
                c.disc(T(0, 0.02 * h), max(c.px(1.1), w * 0.07 * c.k), fill=e)
            elif kind == "altar":
                c.poly(body, fill="rock", edge=e, width=1.6)
                c.poly(R(-w * 0.36, -h * 0.28, w * 0.36, h * 0.28), edge=e)
                c.disc(T(0, 0), min(w, h) * 0.13 * c.k, fill=e)
            elif kind == "pool":
                c.poly(body, fill="rock", edge=e, width=1.3)
                m = min(w, h) * 0.12
                c.poly(R(-w / 2 + m, -h / 2 + m, w / 2 - m, h / 2 - m), fill="water", edge="shore")
            elif kind == "crate":
                c.poly(body, fill="furniture", edge=e)
                c.seg(body[0], body[2], e)
                c.seg(body[1], body[3], e)
            elif kind == "barrel":
                c.poly(oval, fill="furniture", edge=e)
                c.disc(T(0, 0), min(w, h) * 0.28 * c.k, edge=e)
            elif kind == "statue":
                c.poly(oval, fill="rock", edge=e, width=1.3)
                c.disc(T(0, 0), min(w, h) * 0.2 * c.k, fill=e)
            elif kind == "firepit":
                c.poly(oval, fill="rock", edge=e, width=1.3)
                c.disc(T(0, 0), min(w, h) * 0.3 * c.k, fill="pit")
            elif kind == "throne":
                c.poly(body, fill="furniture", edge=e, width=1.3)
                c.poly(R(-w / 2, -h / 2, w / 2, -h * 0.22), fill=e)

        self._op(f, draw)
        return f

    # -- annotation (GM and player sheets only; never in the layout) -----
    def label(self, text, at, size=None, angle=0.0, style="normal", color=None,
              halo=True, nudge=True, **kw):
        """Text on the map, with a halo. `angle` rotates it (degrees clockwise).

        at     (x, y) - or a feature (or its id): the text then goes on the
               feature's anchor and takes its group and secrecy
        style  normal | title | district | street | water | room | small | gm
        size   final-image pixels; overrides the style's size
        nudge  False pins the text exactly where you put it

        A label must be ON the map: one placed outside it raises (a typo such
        as 4550 for 455 would otherwise be quietly pulled back to the edge).
        allow_outside=True keeps the old behaviour.
        """
        if not isinstance(text, str) or not text:
            raise TypeError(f"label(): the text must be a non-empty string, not {text!r}")
        kw.setdefault("name", text)
        self._choice("label", kw, "style", style, LABEL_STYLES)
        self._color("label", kw, "color", color, none_ok=True)
        at, _ = self._site(at, kw)
        role, base, col, upper = LABEL_STYLES[style]
        f = self._add("label", {"type": "point", "pts": [at], "r": 0.0}, "label", kw,
                      {"text": text, "angle": angle, "style": style})
        f.in_region = False
        f.shows_name = True
        shown = text.upper() if upper else text

        def draw(c):
            ink = color or ("gm" if f.gm_only and c.mode == "gm" else col)
            _place_label(c, shown, at, role, size or base, ink, angle, halo, nudge)

        self._op(f, draw, phase="post")
        return f

    def marker(self, at, name=None, number=None, label_at=None, show_name=False,
               note=None, **kw):
        """A numbered site: a numbered disc on the map and a line in the legend.

        at         the site: (x, y) - or a feature (or its id). m.marker(hall)
                   puts the site on the hall's centre and takes the hall's
                   name, group and secrecy; anything you pass overrides that.
        number     None = next free number; or your own (an int, or "7a")
        label_at   put the disc here and draw a leader line back to `at`
                   (use it where the site itself is too small or too crowded)
        show_name  also write the name beside the disc
        note       GM note, GM sidecar only

        The site must be ON the map: a point outside it raises instead of
        being drawn as a disc in the corner with a leader running off the
        sheet (4550 typed for 455). allow_outside=True permits it - the disc
        is then pulled inside, the site itself is never moved. `label_at` is
        only where the disc goes and is always pulled inside.
        """
        at, of = self._site(at, kw)
        if of is not None:
            name = of.name if name is None else name
            if "id" not in kw and of.id + "-mark" not in self._ids:
                kw["id"] = of.id + "-mark"
        kw = dict(kw, name=name)
        if number is True:
            number = None
        if number is not None and (isinstance(number, bool)
                                   or not isinstance(number, (int, str))):
            raise TypeError(f"{self._who('marker', kw)}: number is None, an int or a "
                            f"string such as \"7a\", not {number!r}")
        props = {"number": number}
        if note:
            props["note"] = note
        f = self._add("marker", {"type": "point", "pts": [at], "r": 0.0}, "marker", kw, props)
        f.number = number             # None = numbered later, by _assign_numbers()
        f.in_region = False
        f.shows_name = True           # in the legend, beside its number
        spot = None if label_at is None else (float(label_at[0]), float(label_at[1]))
        self._op(f, lambda c: _place_marker(c, f, at, spot, show_name), phase="post")
        return f

    def point(self, at, symbol="dot", name=None, label=True, size=7.0, **kw):
        """A symbol marker: dot | ring | square | diamond | triangle | star | cross.
        `size` is its radius in final pixels. label=True writes the name beside it.
        `at` is (x, y), or a feature (or its id) to sit on. Like a numbered
        site it must be on the map unless allow_outside=True."""
        at, of = self._site(at, kw)
        if of is not None and name is None:
            name = of.name
        kw = dict(kw, name=name)
        self._choice("point", kw, "symbol", symbol,
                     ("dot", "ring", "square", "diamond", "triangle", "star", "cross"))
        f = self._add("point", {"type": "point", "pts": [at], "r": 0.0}, "anno", kw,
                      {"symbol": symbol})
        f.in_region = False
        f.shows_name = bool(label and name)
        self._op(f, lambda c: _place_point(c, f, at, symbol, size, label), phase="post")
        return f

    def arrow(self, p1, p2, width=2.0, head=10.0, color=None, dashed=False, **kw):
        """An arrow from p1 to p2 (width and head in final pixels): a route, a
        current, the way a door opens. Annotation - not in the layout."""
        p1, p2 = tuple(map(float, p1)), tuple(map(float, p2))
        self._color("arrow", kw, "color", color, none_ok=True)
        f = self._add("arrow", {"type": "polyline", "pts": [p1, p2], "width": 0.0},
                      "anno", kw)
        f.in_region = False

        def draw(c):
            col = c.c(color or ("gm" if f.gm_only else "ink"))
            a, b = c.p(p1), c.p(p2)
            ln = math.dist(a, b) or 1.0
            ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
            hd = head * c.ss
            base = (b[0] - ux * hd, b[1] - uy * hd)
            if dashed:
                c.dashed([p1, ((base[0] - c.ox) / c.k, (base[1] - c.oy) / c.k)], col, width)
            else:
                c.d.line([a, base], fill=col, width=c.px(width))
            c.d.polygon([b, (base[0] - uy * hd * 0.45, base[1] + ux * hd * 0.45),
                         (base[0] + uy * hd * 0.45, base[1] - ux * hd * 0.45)], fill=col)

        self._op(f, draw, phase="pre")
        return f

    # -- tracing and reveal regions --------------------------------------
    def underlay(self, path, world_rect, opacity=0.5, on_top=False):
        """Place a raster (a crop of a published map) for tracing.

        world_rect  (x0, y0, x1, y1): the world rectangle the image covers
        opacity     0..1
        on_top      False: just above the ground fill, your shapes cover it
                    True: over everything, to check your tracing against it
        Shown only on the GM sheet (render_gm(underlay=False) hides it)."""
        self._underlay = {"path": str(path), "rect": tuple(map(float, world_rect)),
                          "opacity": float(opacity), "on_top": bool(on_top)}

    def reveal_region(self, group, shape=None, pad=None, exclude=None, keep=()):
        """Say exactly what ground a reveal group uncovers. Call it more than
        once to give a group several polygons; `pad` grows them (default 0).

        A group with no explicit region is AUTOMATIC: the union of its own
        features' footprints, grown by `region_pad` (1% of the map's short
        side). reveal_region(group, pad=0.5) keeps it automatic and only sets
        that group's padding.

        exclude  an area this group must NEVER uncover, however its region is
                 made: the inside of a compound seen from the street. Unlike
                 the rest of the fog, the edge along an exclusion is crisp and
                 nothing of the group shows past it - so run it along a wall.
                 Other groups still uncover that ground when THEY are revealed.
                 Call again for more areas.
        keep     features (or ids) that go on showing whole where the
                 exclusion crosses them: the wall it runs along, its gate.
                 wall(..., reveal_side="outside") is this, done for you.
        """
        if not isinstance(group, str) or not group:
            raise TypeError(f"reveal_region(): group must be one group name (a string), "
                            f"not {group!r}")
        ids = []
        for item in ([keep] if isinstance(keep, (Feature, str)) else list(keep or ())):
            if not isinstance(item, Feature) and item not in self._ids:
                raise ValueError(f"reveal_region({group!r}): keep={item!r} is not a feature "
                                 f"on this map (make the wall first, then keep it)")
            ids.append(item.id if isinstance(item, Feature) else item)
        if ids and exclude is None:
            raise ValueError(f"reveal_region({group!r}): keep= goes with exclude= "
                             f"(it names what stays visible inside the excluded area)")
        reg = self._region(group)
        if shape is not None:
            reg["polys"].append(_shape(shape))
        if pad is not None:
            reg["pad"] = float(pad)
        if exclude is not None:
            reg["exclude"].append({"poly": _shape(exclude), "invert": False, "keep": ids})

    def _assign_numbers(self):
        """Give every un-numbered marker its number: the sites the player can
        be shown first, in call order, THEN the secret and gm_only ones. A
        hidden site therefore never leaves a tell-tale gap (1, 2, 3, 5) in a
        player's legend. Numbers you set yourself are left alone."""
        taken = {f.number for f in self.features if f.number is not None}
        n = 1
        for hidden in (False, True):
            for f in self.features:
                if f.kind == "marker" and f.number is None \
                        and (f.gm_only or f.secret) == hidden:
                    while n in taken:
                        n += 1
                    f.number = f.props["number"] = n
                    taken.add(n)

    # -- reveal groups ---------------------------------------------------
    def groups(self):
        """Reveal group names, in the order they first appear."""
        seen = []
        for g in [f.group for f in self.features] + list(self._regions):
            if g is not None and g not in seen:
                seen.append(g)
        return seen

    def regions(self):
        """group -> {"source", "pad", "polys", "exclude"} in world units.

        explicit  the polygons given to reveal_region()
        auto      the footprints of the group's own (non gm_only) shapes,
                  grown by `region_pad` when the fog mask is drawn
        exclude   [{"poly", "invert", "keep": [feature ids]}]: ground the group
                  never uncovers (see reveal_region and wall(reveal_side=))
        """
        out = {}
        for g in self.groups():
            own = self._regions.get(g, {"polys": [], "pad": None})
            excl = [{"poly": list(e["poly"]), "invert": e["invert"], "keep": list(e["keep"])}
                    for e in own.get("exclude", ())]
            if own["polys"]:
                out[g] = {"source": "explicit", "pad": own["pad"] or 0.0,
                          "polys": [list(p) for p in own["polys"]], "exclude": excl}
                continue
            polys = []
            for f in self.features:
                if f.group != g or f.gm_only:
                    continue
                if f.in_region:
                    polys += [list(p) for p in f.footprint()]
                elif f.kind in ("marker", "point"):
                    # a numbered site always clears a small spot round itself,
                    # so it never ends up as a disc floating on fog
                    x, y = f.geom["pts"][0]
                    polys.append(ellipse(x, y, self.region_spot, n=24))
            out[g] = {"source": "auto", "polys": polys, "exclude": excl,
                      "pad": self.region_pad if own["pad"] is None else own["pad"]}
        return out

    def _mask_table(self, revealed):
        """regions(), made ready for _region_mask(): each exclusion's kept
        features become shapes - and only the features this reveal draws, so
        that keeping a hidden gate cannot leave its outline in the fog. The
        ids of those features stay in e["ids"]."""
        table = self.regions()
        for reg in table.values():
            for e in reg["exclude"]:
                e["ids"] = [fid for fid in e["keep"]
                            if self._visible(self._ids[fid], "player", revealed, False, ())]
                e["keep"] = [s for fid in e["ids"] for s in _extent(self._ids[fid].geom)]
        return table

    def _fog_masks(self, size, revealed, k, edge_px=1.0):
        """The reveal mask for a player image, and how to read it.

        -> (mask, clear)
           mask                           what the picture is composited with
           clear(point, level, feature)   is this world point out of the fog,
                                          as far as that feature is concerned?

        One subtlety. An exclusion KEEPS some features whole (a one-sided wall
        keeps itself). The ground under a kept wall is therefore un-fogged -
        but all that shows there is the wall, drawn on top. A shed whose
        corner runs under that wall is not "out of the fog", and must not be
        named in the key or listed in a player sidecar on the strength of it.
        So a feature is judged by a second, stricter mask in which nothing is
        kept and the kept features' own ground counts as fog - unless it is
        itself one of the kept features."""
        table = self._mask_table(revealed)
        soft, made = self.fog_soft * k, {}
        mask = strict = _region_mask(size, table, revealed, k, k, soft, edge_px=edge_px,
                                     _made=made)
        kept = {fid for g in revealed for e in table[g]["exclude"] for fid in e["ids"]}
        if kept:
            under = [s for g in revealed for e in table[g]["exclude"] for s in e["keep"]]
            for g in revealed:
                for e in table[g]["exclude"]:
                    e["keep"] = []
            strict = _region_mask(size, table, revealed, k, k, soft, hide=under,
                                  hide_grow=0.6 * edge_px, edge_px=edge_px, hide_soft=False,
                                  _made=made)

        def clear(q, level=140, f=None):
            x, y = q[0] * k, q[1] * k
            if not (0 <= x <= size[0] and 0 <= y <= size[1]):
                return False
            # text lies ON the wall, not under it: it is read off the picture's own mask
            m = mask if f is not None and (f.id in kept or f.kind in _ANNOTATION) else strict
            return m.getpixel((min(int(x), size[0] - 1), min(int(y), size[1] - 1))) >= level

        return mask, clear

    # -- rendering -------------------------------------------------------
    def _visible(self, f, mode, revealed, gm_layout, show_groups):
        """The one place that decides whether a feature may be drawn."""
        if mode == "gm" or (mode == "layout" and gm_layout):
            return True
        if f.gm_only:
            return False
        if f.secret:
            return f.group in (show_groups if mode == "layout" else revealed)
        return True

    def _draw_grid(self, c):
        mask = Image.new("L", c.img.size, 0)
        d = ImageDraw.Draw(mask)
        w, h = c.img.size
        for i in range(int(self.width / self.grid + 1e-6) + 1):
            x = i * self.grid * c.k
            d.line([(x, 0), (x, h)], fill=92, width=c.px(1))
        for j in range(int(self.height / self.grid + 1e-6) + 1):
            y = j * self.grid * c.k
            d.line([(0, y), (w, y)], fill=92, width=c.px(1))
        c.img.paste(Image.new("RGB", c.img.size, c.c("grid")), (0, 0), mask)
        c.d = ImageDraw.Draw(c.img)

    def _draw_underlay(self, c):
        u = self._underlay
        x0, y0, x1, y1 = u["rect"]
        im = Image.open(u["path"]).convert("RGBA")
        im = im.resize((max(1, int(round((x1 - x0) * c.k))),
                        max(1, int(round((y1 - y0) * c.k)))), Image.BICUBIC)
        alpha = im.getchannel("A").point(lambda v: int(v * u["opacity"]))
        c.img.paste(im.convert("RGB"), (int(round(x0 * c.k)), int(round(y0 * c.k))), alpha)
        c.d = ImageDraw.Draw(c.img)

    def _render_map(self, mode, revealed=(), gm_layout=False, show_groups=(), underlay=True,
                    fog=True):
        """Paint the map area (no sheet furniture) at SS x. Returns the context."""
        revealed, show_groups = self._names(revealed), self._names(show_groups)
        self._assign_numbers()
        size = (self.px_w * SS, self.px_h * SS)
        pal = PALETTES["layout" if mode == "layout" else "parch"]
        c = _Ctx(mode, Image.new("RGB", size, pal["paper"]), self.ppu * SS, 0, 0, pal, SS)
        c.clip = (0, 0, size[0], size[1])
        c.legend, c.keys = [], []
        steps = []
        for fi, f in enumerate(self.features):
            for oi, (z, phase, fn) in enumerate(f.ops):
                steps.append((z, 1, fi, oi, phase, fn, f))
        if mode != "layout" and self.grid:
            steps.append((LAYERS["grid"], 0, 0, 0, "shape", self._draw_grid, None))
        if mode == "gm" and underlay and self._underlay:
            z = LAYERS["outline"] - 1 if self._underlay["on_top"] else LAYERS["underlay"]
            steps.append((z, 0, 0, 0, "shape", self._draw_underlay, None))
        steps.sort(key=lambda s: s[:4])
        ok = lambda f: f is None or self._visible(f, mode, revealed, gm_layout, show_groups)

        drawn = []
        for z, _, _, _, phase, fn, f in steps:              # 1. the ground truth
            if phase == "shape" and ok(f):
                fn(c)
                if f is not None and f.legend and f not in drawn:
                    drawn.append(f)
        if mode == "layout":
            return c
        fogged = mode == "player" and fog                   # else every group counts as seen
        for z, _, _, _, phase, fn, f in steps:              # 2. line-work annotation
            if phase == "pre" and ok(f) and (not fogged or f.group is None
                                             or f.group in revealed):
                fn(c)
        clear = lambda q, level=140, f=None: True           # no fog: every point can be seen
        if fogged:                                          # 3. fog
            mask, clear = self._fog_masks(size, revealed, self.ppu * SS, edge_px=SS)
            c.img = Image.composite(c.img, _fog_layer(size, pal["fog"], self.seed), mask)
            c.d = ImageDraw.Draw(c.img)

        # The key lists only what can actually be seen: a kind of feature is
        # named once one of its points is FULLY clear (250), not merely caught
        # in the soft edge of the fog.
        for f in drawn:
            whole = f.samples()
            for item in (f.legend if isinstance(f.legend, list) else [f.legend]):
                where = f.key_pts[item] if f.key_pts else whole
                if item[0] not in [k[0] for k in c.keys] and \
                        any(clear(q, 250, f) for q in where):
                    c.keys.append(item)
        for z, _, _, _, phase, fn, f in steps:              # 4. text and markers
            if phase != "post" or not ok(f):
                continue
            if fogged:
                if f.group is not None:
                    if f.group not in revealed:
                        continue
                elif not clear(f.anchor(), f=f):            # ungrouped: only on clear ground
                    continue
            fn(c)
        return c

    def render_layout(self, gm=False, show_groups=()):
        """The LAYOUT image: flat colours, no text, no markers, no grid.

        By default it is PLAYER-SAFE: gm_only features are left out, and so are
        `secret` features unless their group is listed in show_groups (one
        group name or a list of them).
        gm=True draws everything (never hand that one to the player)."""
        c = self._render_map("layout", gm_layout=gm, show_groups=show_groups)
        return c.img.resize((self.px_w, self.px_h), Image.BOX)

    def _finish(self, c, mode, sheet):
        if sheet:
            return _sheet(self, c, mode)
        out = c.img.resize((self.px_w, self.px_h), Image.BOX)   # map area only
        return ImageChops.multiply(out, _mottle(out.size, self.seed, "paper", 241, 255))

    def render_gm(self, underlay=True, sheet=True):
        """The GM image: everything, labelled. sheet=True mounts it on a sheet
        with title, north arrow, scale bar and legend; sheet=False returns
        just the map area, pixel-for-pixel the size of the layout."""
        return self._finish(self._render_map("gm", underlay=underlay), "gm", sheet)

    def render_player(self, revealed=(), sheet=True, fog=True):
        """A player image: never a gm_only feature, `secret` features only for
        groups in `revealed`, and fog over everything outside those groups.

        revealed     the groups he has seen: a list of names, or one name
        sheet=False  the map area only (the size of the layout) - the form to
                     drop into maps/backgrounds/ for the battle-map viewer
        fog=False    no fog at all (the viewer has its own); every group's
                     labels and markers show, secrets still need their group
        """
        c = self._render_map("player", revealed=revealed, fog=fog)
        return self._finish(c, "player", sheet)

    # -- sidecar and build -----------------------------------------------
    def sidecar(self, name=None, files=None, player=False, revealed=()):
        """Everything a later tool needs, as a JSON-ready dict.

        player=False  the GM's file: every feature, every secret, every note.
        player=True   the reveal that render_player(revealed) draws, as data -
                      the file to give a player-facing tool. It holds
                        - only the groups in `revealed`. A group still under
                          fog is not even named: an automatic region IS the
                          outline of what stands in it;
                        - only the features at least partly out of the fog;
                          never a gm_only one; a `secret` one only if its
                          group is revealed; of a block or a market only the
                          buildings and stalls that show;
                        - no GM `note`; and a shape's `name` only if a label
                          or a numbered site prints it on the map;
                        - the player title and subtitle.
        """
        self._assign_numbers()
        k = self.ppu
        topx = lambda pts: _r([(x * k, y * k) for x, y in pts], 1)
        revealed = self._names(revealed)
        if player:
            # The same mask the player image is fogged with, at 1 px per
            # layout pixel: what it leaves clear is what the file may list.
            _, clear = self._fog_masks((self.px_w, self.px_h), revealed, k)

        def seen(f):
            """Does the player image show any of this feature? (The renderer's
            own rules: grouped text goes with its group, loose text needs clear
            ground under it, a shape needs one point right out of the fog.)"""
            if not player:
                return True
            if not self._visible(f, "player", revealed, False, ()):
                return False
            if f.kind in _ANNOTATION and f.group is not None:
                return f.group in revealed
            if f.kind in ("label", "marker", "point"):
                return clear(f.anchor(), 140, f)
            return any(clear(q, 250, f) for q in
                       f.samples() + [_centroid(p) for p in f.geom.get("parts", ())])

        def geo(f):
            g = f.geom
            out = {"type": g["type"]}
            if g["type"] == "multipolygon":
                out["world"] = [_r(p) for p in g["polys"]]
                out["px"] = [topx(p) for p in g["polys"]]
            else:
                out["world"], out["px"] = _r(g["pts"]), topx(g["pts"])
            for key in ("width", "r"):
                if g.get(key):
                    out[key], out[key + "_px"] = _r(g[key]), _r(g[key] * k, 1)
            if g.get("closed"):
                out["closed"] = True
            for key in ("parts", "extra"):
                if key in g:
                    polys = [p for p in g[key]
                             if not player or key == "extra" or clear(_centroid(p), 140, f)]
                    out[key] = [_r(p) for p in polys]
                    out[key + "_px"] = [topx(p) for p in polys]
            if "discs" in g:
                out["discs"] = [_r(c) for c in g["discs"]]
                out["discs_px"] = [_r([v * k for v in c], 1) for c in g["discs"]]
            return out

        feats, listed = [], set()
        for f in self.features:
            if not seen(f):
                continue
            listed.add(f.id)
            row = {"id": f.id, "name": f.name if f.shows_name or not player else None,
                   "kind": f.kind, "layer": f.layer,
                   "group": f.group, "gm_only": f.gm_only, "secret": f.secret,
                   "geometry": geo(f)}
            props = {key: v for key, v in f.props.items() if not (player and key == "note")}
            if player and "parts" in row["geometry"]:       # count what is listed, no more
                for key in ("buildings", "stalls"):
                    if key in props:
                        props[key] = len(row["geometry"]["parts"])
            if props:
                row["props"] = props
            feats.append(row)
        groups = {}
        for g, reg in self.regions().items():
            if player and g not in revealed:
                continue
            groups[g] = {"source": reg["source"], "pad": _r(reg["pad"]),
                         "pad_px": _r(reg["pad"] * k, 1),
                         "polygons": [_r(p) for p in reg["polys"]],
                         "polygons_px": [topx(p) for p in reg["polys"]]}
            if reg["exclude"]:
                groups[g]["exclude"] = [
                    {"world": _r(e["poly"]), "px": topx(e["poly"]), "invert": e["invert"],
                     "keep": [fid for fid in e["keep"] if fid in listed]}
                    for e in reg["exclude"]]
            groups[g]["features"] = [f.id for f in self.features
                                     if f.group == g and f.id in listed]
        own = lambda mine, theirs: theirs if player and theirs is not None else mine
        meta = {"name": name, "view": "player" if player else "gm",
                "title": own(self.title, self.player_title),
                "subtitle": own(self.subtitle, self.player_subtitle),
                "units": self.units, "world_size": [self.width, self.height],
                "ppu": self.ppu, "image_px": [self.px_w, self.px_h],
                "north_deg": self.north, "grid": self.grid, "seed": self.seed,
                "origin": "top-left; +x right, +y down",
                "sheet": {"map_offset_px": [self.margin, self.margin],
                          "panel_px": self.panel},
                "fog": {"soft": _r(self.fog_soft), "soft_px": _r(self.fog_soft * k, 1),
                        "color": "#%02X%02X%02X" % PALETTES["parch"]["fog"]}}
        if player:
            meta["revealed"] = revealed
        else:
            for key in ("player_title", "player_subtitle"):
                if getattr(self, key) is not None:
                    meta[key] = getattr(self, key)
        if files:
            meta["files"] = files
        return {"mapkit": 2, "meta": meta, "layers": LAYERS, "groups": groups,
                "features": feats}

    def build(self, out_dir, name, reveals=None, gm_layout=False, show_groups=(),
              previews=True, player_sidecars=False):
        """Write every output for this map into out_dir.

        reveals     {"tag": [group, ...]} - one player image per entry (one
                    group name will do in place of a list)
        gm_layout   also write <name>-layout-GM.png (gm_only features included)
        show_groups secret groups to include in the player-safe layout
        previews    also write reduced .jpg previews of the sheets
        player_sidecars
                    also write <name>-player-<tag>.json beside each player
                    image: sidecar(player=True) for that reveal

        Returns {key: path}:
            layout                  <name>-layout.png
            layout-GM               <name>-layout-GM.png        gm_layout=True
            gm                      <name>-gm.png
            gm-preview              <name>-gm-preview.jpg       previews=True
            player-<tag>            <name>-player-<tag>.png     one per reveal
            player-<tag>-preview    ...-player-<tag>-preview.jpg  previews=True
            player-<tag>-sidecar    <name>-player-<tag>.json    player_sidecars=True
            sidecar                 <name>.json
        """
        # check every group name BEFORE the first file is written
        reveals = {str(tag): self._names(groups) for tag, groups in (reveals or {}).items()}
        show_groups = self._names(show_groups)
        os.makedirs(out_dir, exist_ok=True)
        paths = {}

        def save(img, suffix, preview=False):
            path = os.path.join(out_dir, f"{name}{suffix}.png")
            img.save(path, "PNG", optimize=False, compress_level=6)
            paths[suffix.lstrip("-") or "map"] = path
            if preview and previews:
                paths[suffix.lstrip("-") + "-preview"] = save_preview(img, path)

        save(self.render_layout(show_groups=show_groups), "-layout")
        if gm_layout:
            save(self.render_layout(gm=True), "-layout-GM")
        save(self.render_gm(), "-gm", preview=True)
        for tag, groups in reveals.items():
            save(self.render_player(groups), f"-player-{tag}", preview=True)

        def write(data, suffix, key):
            path = os.path.join(out_dir, f"{name}{suffix}.json")
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_json_text(data))
            paths[key] = path

        if player_sidecars:
            for tag, groups in reveals.items():
                key = f"player-{tag}"
                mine = {part: os.path.basename(paths[key + end])
                        for part, end in (("image", ""), ("preview", "-preview"))
                        if key + end in paths}
                write(self.sidecar(name, mine, player=True, revealed=groups),
                      f"-player-{tag}", key + "-sidecar")
        files = {k: os.path.basename(v) for k, v in paths.items()}
        write(self.sidecar(name, files), "", "sidecar")
        return paths


# --------------------------------------------------------------- style tables
ROOFS = {"flat": "Flat roof", "gable": "Pitched roof", "hip": "Hipped roof",
         "dome": "Dome", "tile": "Tiled roof", "slum": "Hovel", "ruin": "Ruin"}

# lot = (smallest, largest) lot area in square world units (feet assumed);
# alley = (narrowest, widest) gap between neighbours; jitter = crookedness;
# skip = share of lots left empty; turn = how far a cut may stray from square.
BLOCK_STYLES = {
    "slum": {"lot": (150, 440), "alley": (2.5, 5.0), "jitter": 0.14, "skip": 0.05,
             "turn": 13, "court": 0.0, "roofs": (("slum", 1.0),)},
    "tenement": {"lot": (700, 1900), "alley": (4.0, 7.5), "jitter": 0.06, "skip": 0.04,
                 "turn": 6, "court": 0.05, "roofs": (("flat", 0.88), ("gable", 0.12))},
    "merchant": {"lot": (1600, 3800), "alley": (7.0, 11.0), "jitter": 0.04, "skip": 0.04,
                 "turn": 4, "court": 0.22,
                 "roofs": (("flat", 0.60), ("gable", 0.28), ("hip", 0.12))},
    "noble": {"lot": (9000, 22000), "alley": (14.0, 22.0), "jitter": 0.0, "skip": 0.0,
              "turn": 3, "court": 0.75,
              "roofs": (("flat", 0.50), ("hip", 0.30), ("dome", 0.20))},
}

FURNITURE = {"bed": (3.5, 6.5), "table": (4.0, 7.0), "round_table": (4.5, 4.5),
             "chest": (3.0, 2.0), "altar": (7.0, 3.5), "pool": (10.0, 8.0),
             "bench": (6.0, 1.5), "crate": (3.0, 3.0), "barrel": (2.5, 2.5),
             "statue": (3.0, 3.0), "firepit": (4.0, 4.0), "throne": (3.5, 3.5),
             "shelf": (6.0, 1.5)}

# style -> (font role, size in final pixels, palette colour, upper-case?)
LABEL_STYLES = {
    "normal": ("label", 13, "ink", False), "title": ("bold", 20, "ink", False),
    "district": ("title", 19, "ink", True), "street": ("italic", 13, "ink", False),
    "water": ("italic", 14, "water_ink", False), "room": ("label", 12, "ink", False),
    "small": ("label", 10, "ink", False), "gm": ("bold", 12, "gm", False),
}

_ANNOTATION = ("label", "marker", "point", "arrow", "district")   # never in artwork


# --------------------------------------------------------------- block packing
def _pick(rng, weighted):
    x = rng.random() * sum(w for _, w in weighted)
    for item, w in weighted:
        x -= w
        if x <= 0:
            return item
    return weighted[-1][0]


def _subdivide(poly, rng, amin, amax, turn):
    """Cut a polygon into lots: split across the long side, near the middle,
    again and again, until a piece is no bigger than a randomly drawn target
    between amin and amax. `turn` (degrees) lets cuts stray from square."""
    out, stack = [], [(poly, 0)]
    while stack:
        p, depth = stack.pop()
        a = _area(p)
        if a < amin * 0.3:
            continue                                   # a sliver: leave it as yard
        ctr, u, _, lu, lv = _obb(p)
        slim = lu > 2.6 * lv and a > amin * 1.3
        if depth >= 16 or (not slim and (a <= rng.uniform(amin, amax)
                                         or lu < 1.2 * math.sqrt(amin))):
            out.append(p)
            continue
        off = rng.uniform(-0.12, 0.12) * lu
        ang = math.radians(rng.uniform(-turn, turn))
        nx = u[0] * math.cos(ang) - u[1] * math.sin(ang)
        ny = u[0] * math.sin(ang) + u[1] * math.cos(ang)
        px, py = ctr[0] + u[0] * off, ctr[1] + u[1] * off
        a1, a2 = _clip_half(p, px, py, nx, ny), _clip_half(p, px, py, -nx, -ny)
        if len(a1) < 3 or len(a2) < 3:
            out.append(p)
            continue
        stack.append((a2, depth + 1))
        stack.append((a1, depth + 1))
    return out


def _roof(c, pts, style):
    """Paint one building footprint with its roof style."""
    ctr, u, _, lu, lv = _obb(pts)
    # Ridge and hip lines are laid out on the footprint's bounding box, so
    # they are only drawn where there is room AND the footprint is box-like
    # (on a triangle or an L the ridge would poke out through the wall).
    big = lv * c.k >= c.px(11) and _area(pts) > 0.72 * lu * lv
    if style == "dome":
        c.poly(pts, fill="roof_flat", edge="roof_edge", width=1.0)
        c.disc(ctr, 0.40 * lv * c.k, fill="roof_dome", edge="roof_edge", width=1.0)
        return
    if style == "ruin":
        c.poly(pts, fill="roof_ruin")
        c.dashed(pts, "roof_edge", 1.5, 6, 4, closed=True)
        return
    c.poly(pts, fill="roof_" + style, edge="roof_edge", width=1.0)
    if style in ("gable", "tile") and big:
        h = lu * 0.43
        c.seg((ctr[0] - u[0] * h, ctr[1] - u[1] * h),
              (ctr[0] + u[0] * h, ctr[1] + u[1] * h), "roof_edge", 1.0)
    elif style == "hip" and big:
        h = max(0.0, lu / 2 - lv / 2)
        e1 = (ctr[0] - u[0] * h, ctr[1] - u[1] * h)
        e2 = (ctr[0] + u[0] * h, ctr[1] + u[1] * h)
        c.seg(e1, e2, "roof_edge", 1.0)
        for q in pts:
            ahead = (q[0] - ctr[0]) * u[0] + (q[1] - ctr[1]) * u[1] > 0
            c.seg(e2 if ahead else e1, q, "roof_edge", 1.0)
    elif style == "flat" and big and not c.flat:
        inner = _inset(pts, lv * 0.13)         # the parapet of a flat mud-brick roof
        if inner:
            c.poly(inner, edge="roof_edge", width=1.0)


def _awning(c, pts):
    """A striped stall awning across the long side of a 4-point rectangle."""
    p0, p1, p2, p3 = pts
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    n = max(3, min(7, int(round(math.dist(p0, p1) / max(1e-6, math.dist(p1, p2)) * 2.2))))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        c.poly([lerp(p0, p1, t0), lerp(p0, p1, t1), lerp(p3, p2, t1), lerp(p3, p2, t0)],
               fill="stall" if i % 2 == 0 else "stall2")
    c.poly(pts, edge="roof_edge", width=1.0)


# --------------------------------------------------------------- text
def _tile(text, font, ink, halo, halo_w):
    """Text on a transparent tile, so it can be rotated and alpha-pasted.
    The tile starts as fully transparent HALO colour (not black): that keeps
    the soft edge of the halo from picking up a dark fringe."""
    sw = halo_w if halo is not None else 0
    l, t, r, b = font.getbbox(text, stroke_width=sw)
    tile = Image.new("RGBA", (r - l + 4, b - t + 4), (halo or ink) + (0,))
    ImageDraw.Draw(tile).text((2 - l, 2 - t), text, font=font, fill=ink + (255,),
                              stroke_width=sw,
                              stroke_fill=(halo + (255,)) if halo is not None else None)
    return tile


def _settle(c, x, y, w, h, nudge=True, step=None, shrink=0.0):
    """Find where a w x h box may go: always inside the map (never clipped),
    and - the collision nudge - if it lands on an earlier label, the nearest
    free spot on a widening ring of eight directions. Returns its top-left."""
    x0, y0, x1, y1 = c.clip
    pad = c.px(3)

    def clamp(bx, by):
        return (min(max(bx, x0 + pad), x1 - pad - w), min(max(by, y0 + pad), y1 - pad - h))

    def hits(bx, by):
        a = (bx + w * shrink, by + h * shrink, bx + w * (1 - shrink), by + h * (1 - shrink))
        return any(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                   for b in c.boxes)

    bx, by = clamp(x, y)
    if nudge and hits(bx, by):
        step = step or h * 0.6
        for ring in range(1, 10):
            for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (1, -1), (-1, -1), (1, 1), (-1, 1)):
                tx, ty = clamp(x + dx * ring * step, y + dy * ring * step)
                if not hits(tx, ty):
                    return tx, ty
    return bx, by


def _place_label(c, text, at, role, size, color, angle=0.0, halo=True, nudge=True,
                 canvas_xy=None):
    """Draw a label centred on world point `at` (or left-aligned at canvas_xy)."""
    tile = _tile(text, _font(role, size * c.ss), c.c(color),
                 c.c("halo") if halo else None, c.px(1.7))
    if angle:
        tile = tile.rotate(-angle, resample=Image.BICUBIC, expand=True)
    w, h = tile.size
    if canvas_xy is None:
        x, y = c.p(at)
        x, y = x - w / 2, y - h / 2
    else:
        x, y = canvas_xy[0], canvas_xy[1] - h / 2
    shrink = 0.28 if angle else 0.06            # a turned label's box is mostly air
    bx, by = _settle(c, x, y, w, h, nudge, shrink=shrink)
    c.img.paste(tile, (int(round(bx)), int(round(by))), tile)
    c.boxes.append((bx + w * shrink, by + h * shrink,
                    bx + w * (1 - shrink), by + h * (1 - shrink)))


def _text(c, at, text, role="label", size=12, color="ink", angle=0.0, halo=True):
    """Text drawn exactly at a world point: no nudge, no collision record."""
    tile = _tile(text, _font(role, size * c.ss), c.c(color),
                 c.c("halo") if halo else None, c.px(1.7))
    if angle:
        tile = tile.rotate(-angle, resample=Image.BICUBIC, expand=True)
    x, y = c.p(at)
    c.img.paste(tile, (int(round(x - tile.width / 2)), int(round(y - tile.height / 2))), tile)


def _place_marker(c, f, at, spot, show_name):
    """A numbered disc. If it cannot sit on the site (label_at given, or the
    spot is taken) it moves and a leader line points back to the site."""
    num = str(f.number)
    r = c.px(9.5 if len(num) < 3 else 11.5)
    gm = f.gm_only and c.mode == "gm"
    ink = c.c("gm" if gm else "marker_ink")
    tx, ty = c.p(at)
    cx, cy = c.p(spot) if spot else (tx, ty)
    bx, by = _settle(c, cx - r, cy - r, 2 * r, 2 * r, True, step=r * 1.3)
    cx, cy = bx + r, by + r
    if math.dist((cx, cy), (tx, ty)) > r * 0.7:
        c.d.line([(tx, ty), (cx, cy)], fill=c.c("halo"), width=c.px(3.4))
        c.d.line([(tx, ty), (cx, cy)], fill=ink, width=c.px(1.4))
        e = c.px(2.8)
        c.d.ellipse([tx - e, ty - e, tx + e, ty + e], fill=ink, outline=c.c("halo"),
                    width=c.px(1))
    c.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c.c("marker_fill"), outline=ink,
                width=c.px(1.8))
    c.d.text((cx, cy), num, font=_font("bold", (11.5 if len(num) < 2 else 10) * c.ss),
             fill=ink, anchor="mm")
    c.boxes.append((cx - r, cy - r, cx + r, cy + r))
    c.legend.append(f)
    if show_name and f.name:
        _place_label(c, f.name, at, "label", 12, "gm" if gm else "ink",
                     canvas_xy=(cx + r + c.px(3), cy))


def _place_point(c, f, at, symbol, size, label):
    x, y = c.p(at)
    r = size * c.ss
    gm = f.gm_only and c.mode == "gm"
    ink, halo, lw = c.c("gm" if gm else "ink"), c.c("halo"), c.px(1)
    box = [x - r, y - r, x + r, y + r]
    if symbol == "ring":
        c.d.ellipse(box, fill=halo, outline=ink, width=c.px(2))
    elif symbol == "square":
        c.d.rectangle(box, fill=ink, outline=halo, width=lw)
    elif symbol in ("diamond", "triangle", "star"):
        if symbol == "diamond":
            q = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
        elif symbol == "triangle":
            q = [(x, y - r), (x + r * 0.9, y + r * 0.75), (x - r * 0.9, y + r * 0.75)]
        else:
            q = [(x + (r if i % 2 == 0 else r * 0.42) * math.sin(i * math.pi / 5),
                  y - (r if i % 2 == 0 else r * 0.42) * math.cos(i * math.pi / 5))
                 for i in range(10)]
        c.d.polygon(q, fill=ink, outline=halo)
    elif symbol == "cross":
        for a, b in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
            c.d.line([a, b], fill=halo, width=c.px(4.2))
            c.d.line([a, b], fill=ink, width=c.px(2.2))
    else:
        c.d.ellipse(box, fill=ink, outline=halo, width=lw)
    c.boxes.append(tuple(box))
    if label and f.name:
        _place_label(c, f.name, at, "label", 12, "gm" if gm else "ink",
                     canvas_xy=(x + r + c.px(4), y))


# --------------------------------------------------------------- fog
def _mottle(size, seed, tag, lo, hi, cell=56):
    """Soft low-frequency noise as an RGB image with values lo..hi, to MULTIPLY
    onto something (parchment blotches, uneven fog). Seeded, so it is stable:
    a coarse grid of random greys, enlarged smoothly."""
    rng = _rng(seed, tag, size[0], size[1])
    w, h = max(2, size[0] // cell + 2), max(2, size[1] // cell + 2)
    small = Image.new("L", (w, h))
    small.putdata([rng.randint(lo, hi) for _ in range(w * h)])
    big = small.resize(size, Image.BICUBIC)
    return Image.merge("RGB", (big, big, big))


def _fog_layer(size, color, seed):
    return ImageChops.multiply(Image.new("RGB", size, tuple(color)),
                               _mottle(size, seed, "fog", 190, 255))


def _extent(g):
    """Everything a feature paints, as shapes a mask can be stamped with:
    ("poly", pts) | ("line", pts, width, closed) | ("disc", (x, y), r), in
    world units. Takes a Feature's geom or a sidecar row's "geometry" - they
    name the points differently and mean the same."""
    pts = g["pts"] if "pts" in g else g.get("world")
    if g["type"] == "polygon":
        out = [("poly", pts)]
    elif g["type"] == "multipolygon":
        out = [("poly", p) for p in g.get("polys", pts)]
    elif g["type"] == "polyline":
        out = [("line", pts, g.get("width", 0.0), bool(g.get("closed")))]
    else:
        out = [("disc", pts[0], g.get("r", 0.0))]
    return out + [("poly", p) for p in g.get("extra", ())] \
        + [("disc", (x, y), r) for x, y, r in g.get("discs", ())]   # gate flanks, towers


def _stamp(d, shapes, kx, ky, fill, grow=0.0, disc_grow=None, origin=(0, 0)):
    """Paint _extent() shapes into a mask, each grown by `grow` pixels (round
    corners, round ends - the way the wall or road itself is drawn). Discs
    may be given their own growth: a tower's outline is drawn INSIDE its
    circle, a polygon's outline straddles its edge. `origin` is the pixel of
    the whole raster that sits at (0, 0) of this mask, when it is a crop."""
    ox, oy = origin
    for s in shapes:
        if s[0] == "disc":
            (x, y), r = s[1], s[2] * kx + (grow if disc_grow is None else disc_grow)
            d.ellipse([x * kx - ox - r, y * ky - oy - r, x * kx - ox + r, y * ky - oy + r],
                      fill=fill)
            continue
        q = [(x * kx - ox, y * ky - oy) for x, y in s[1]]
        if s[0] == "poly":
            if len(q) >= 3:
                d.polygon(q, fill=fill)
            w, loop = 2.0 * grow, True
        else:
            w, loop = s[2] * kx + 2.0 * grow, s[3]
        if w >= 1 and len(q) >= 2:
            d.line(q + ([q[0], q[1]] if loop else []), fill=fill, width=int(round(w)),
                   joint="curve")
            if not loop:
                for x, y in (q[0], q[-1]):
                    d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=fill)


def _excluded(size, entries, kx, ky, edge_px=1.0):
    """Where a group must NOT uncover the ground: inside each of its exclusion
    polygons (for an inverted one: outside it) - except on the features that
    exclusion keeps, such as the wall it runs along.

    -> (box, area): `area` is an "L" image the size of `box`, 255 where the
    ground is shut out. Working in the box of the exclusion, not on the whole
    raster, is what keeps a map of thirty walled compounds quick.

    The box takes in the kept features too, although only their part inside
    the polygon matters. Pillow truncates coordinates toward zero, so a tower
    stamped at a NEGATIVE offset (its centre on the corner of a tight box)
    would land a pixel away from the tower the renderer painted, and a sliver
    of whatever lies under the tower's rim would show."""
    W, H = size
    todo = []
    for e in entries:
        if e.get("invert"):
            b = (0, 0, W, H)
        else:
            xs, ys = [x * kx for x, _ in e["poly"]], [y * ky for _, y in e["poly"]]
            for s in e.get("keep", ()):
                m = (s[2] * kx if s[0] == "disc" else s[2] * kx / 2 if s[0] == "line" else 0)
                for x, y in ([s[1]] if s[0] == "disc" else s[1]):
                    xs += [x * kx - m, x * kx + m]
                    ys += [y * ky - m, y * ky + m]
            b = (max(0, int(min(xs)) - 3), max(0, int(min(ys)) - 3),
                 min(W, int(max(xs)) + 4), min(H, int(max(ys)) + 4))
        if b[2] > b[0] and b[3] > b[1]:
            todo.append((e, b))
    if not todo:
        return None, None
    box = (min(b[0] for _, b in todo), min(b[1] for _, b in todo),
           max(b[2] for _, b in todo), max(b[3] for _, b in todo))
    out = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    for e, b in todo:
        inv = bool(e.get("invert"))
        layer = Image.new("L", (b[2] - b[0], b[3] - b[1]), 255 if inv else 0)
        d = ImageDraw.Draw(layer)
        d.polygon([(x * kx - b[0], y * ky - b[1]) for x, y in e["poly"]],
                  fill=0 if inv else 255)
        # kept features, plus the ink line they are outlined with (it straddles
        # their edge) - and no more, or a hairline of yard shows round a tower
        _stamp(d, e.get("keep", ()), kx, ky, 0, 0.6 * edge_px, disc_grow=0.0, origin=b[:2])
        at = (b[0] - box[0], b[1] - box[1])
        seat = at + (at[0] + layer.width, at[1] + layer.height)
        out.paste(ImageChops.lighter(out.crop(seat), layer), at)
    return box, out


def _region_mask(size, table, revealed, kx, ky, soft_px, hide=(), hide_grow=0.0,
                 edge_px=1.0, hide_soft=True, _made=None):
    """The reveal mask: white where the player may see, black under fog.

    table      group -> {"pad", "polys", "exclude"} in world units; each
               exclusion is {"poly", "invert", "keep": [_extent shapes]}
    kx, ky     pixels per world unit of THIS raster
    soft_px    width of the soft fog edge, in this raster's pixels
    hide       _extent shapes that stay under full fog whatever is revealed
    hide_grow  how far those are grown first, in pixels
    hide_soft  False: no soft edge round them, just the shapes themselves
    edge_px    this raster's pixels per pixel of the layout
    _made      a dict to share between two calls on the same regions, so the
               second need not blur what the first already has

    Each region is grown by its pad (plus half the soft edge, so the blur
    does not eat into what was revealed), then the whole mask is blurred.
    That soft edge spills about soft_px PAST a region - right in open ground,
    wrong wherever the fog is there to stop at something. So two things are
    then cut exactly:

    exclusions  Ground a group must not uncover (the inside of a wall seen
                from outside). Inside one, the mask is rebuilt from the OTHER
                revealed groups alone: the excluding group gives no light
                there, not even its blur, and its edge is crisp. Where two
                groups shut out the same ground, both are left out.
    hide        The conceal shapes: full fog over a hard core, softening
                only OUTWARD, so that no pixel of a hidden feature - outline
                included - lies under less than full fog."""
    W, H = size
    blur = ImageFilter.GaussianBlur(soft_px / 2.0) if soft_px >= 0.5 else None
    reach = int(math.ceil(2.0 * soft_px)) + 4       # further than the blur can carry light
    made = {} if _made is None else _made

    def light(groups, box=None):
        """The soft mask of these groups alone - of the whole raster, or of
        `box` only (worked out on a patch `reach` wider, so that the blur
        inside the box comes out the same as it would on the whole)."""
        key = (frozenset(groups), box)
        if key not in made:
            x0, y0, x1, y1 = (0, 0, W, H) if box is None else \
                (max(0, box[0] - reach), max(0, box[1] - reach),
                 min(W, box[2] + reach), min(H, box[3] + reach))
            m = Image.new("L", (x1 - x0, y1 - y0), 0)
            d = ImageDraw.Draw(m)
            for g in dict.fromkeys(groups):
                reg = table[g]
                grow = reg["pad"] * kx + soft_px * 0.5
                for poly in reg["polys"]:
                    q = [(x * kx - x0, y * ky - y0) for x, y in poly]
                    d.polygon(q, fill=255)
                    if grow >= 1:
                        d.line(q + [q[0], q[1]], fill=255, width=int(round(2 * grow)),
                               joint="curve")
            if blur and key[0]:
                m = m.filter(blur)
            made[key] = m if box is None else \
                m.crop((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))
        return made[key]

    mask = light(revealed).copy()
    shut_out = [g for g in dict.fromkeys(revealed) if table[g].get("exclude")]
    if shut_out:
        # Number the map into zones by WHICH groups are shut out of each
        # pixel (zone 0: none), then give every other zone the light of the
        # groups that are still allowed in it. Each step works in the box of
        # the exclusion it is about, not on the whole raster.
        zone, who, where = Image.new("L", size, 0), [frozenset()], {}
        for g in shut_out:
            box, area = _excluded(size, table[g]["exclude"], kx, ky, edge_px)
            if box is None:
                continue
            part = zone.crop(box)
            for z, n in enumerate(part.histogram(mask=area)):
                if not n:
                    continue
                new = who[z] | {g}
                if new not in who and len(who) >= 255:
                    new = frozenset(shut_out)           # out of zone numbers: fog more, never less
                if new not in who:
                    who.append(new)
                i = who.index(new)
                part.paste(i, None,
                           ImageChops.darker(part.point(lambda v, z=z: 255 if v == z else 0), area))
                b = where.get(i, box)                   # the box zone i lies in, so far
                where[i] = (min(b[0], box[0]), min(b[1], box[1]),
                            max(b[2], box[2]), max(b[3], box[3]))
            zone.paste(part, box[:2])
        rim = int(math.ceil(2.0 * edge_px)) + 2
        for z in sorted(where):
            b = where[z]
            box = (max(0, b[0] - rim), max(0, b[1] - rim), min(W, b[2] + rim), min(H, b[3] + rim))
            part = zone.crop(box)
            here = part.point(lambda v, z=z: 255 if v == z else 0)
            if here.getbbox() is None:
                continue                                # another exclusion took all of it over
            # Anti-alias the cut on the OPEN side only (over the line round
            # the wall). Every pixel of the zone itself takes the other
            # groups' light whole: nothing of the shut-out group, not a
            # half-pixel, shows inside its exclusion.
            edge = ImageChops.darker(here.filter(ImageFilter.GaussianBlur(0.5 * edge_px)),
                                     part.point(lambda v: 255 if v == 0 else 0))
            mask.paste(light([g for g in revealed if g not in who[z]], box), box[:2],
                       ImageChops.lighter(here, edge))
    if hide:
        core = Image.new("L", size, 255)
        _stamp(ImageDraw.Draw(core), hide, kx, ky, 0, hide_grow)
        if blur and hide_soft:
            halo = Image.new("L", size, 255)
            _stamp(ImageDraw.Draw(halo), hide, kx, ky, 0, hide_grow + soft_px)
            core = ImageChops.darker(core, halo.filter(blur))
        mask = ImageChops.darker(mask, core)
    return mask


def fog_reveal(image_path, sidecar_path, revealed_groups, out_path, soft=None,
               conceal=False, fog_color=None, conceal_pad=None):
    """Fog ANY raster of the map - above all the finished artwork - so that
    only the revealed groups show. Needs nothing but the sidecar.

    image_path       the raster; any size with the map's aspect ratio (the
                     regions are scaled to fit it)
    revealed_groups  group names from the sidecar's "groups": a list, or one
                     name
    soft             fog edge softness in world units (default: the sidecar's)
    conceal          True if the raster SHOWS gm_only / secret features (it was
                     made from the -layout-GM image). Each one then stays
                     under FULL fog: all it paints (towers and gate flanks
                     included), grown by conceal_pad, with the soft edge
                     outside that. Leave False for art made from the
                     player-safe -layout image, where there is nothing to hide.
    conceal_pad      how far past a hidden feature the full fog reaches, in
                     world units (default: the sidecar's fog softness). Raise
                     it when the artwork paints thick walls or long shadows.
    Returns out_path. PNG or JPG by extension."""
    with open(sidecar_path, encoding="utf-8") as fh:
        side = json.load(fh)
    meta = side["meta"]
    img = Image.open(image_path).convert("RGB")
    ww, wh = meta["world_size"]
    kx, ky = img.width / ww, img.height / wh
    if abs(kx / ky - 1.0) > 0.02:
        raise ValueError(f"{image_path}: {img.width}x{img.height} does not have the map's "
                         f"shape ({ww:g} x {wh:g} {meta['units']}); crop or pad it first")
    revealed = [revealed_groups] if isinstance(revealed_groups, str) else list(revealed_groups)
    player_file = meta.get("view") == "player"
    unknown = [g for g in revealed if g not in side["groups"]]
    if unknown:
        raise ValueError(f"unknown reveal group(s) {unknown}; "
                         f"the sidecar has {list(side['groups'])}"
                         + (" (a player sidecar holds only the groups it was written for)"
                            if player_file else ""))
    if conceal and player_file:
        raise ValueError(f"{sidecar_path} is a player sidecar: it does not list the hidden "
                         f"features, so conceal=True has nothing to go by. Use the GM "
                         f"sidecar (<name>.json).")
    rows = {f["id"]: f for f in side["features"]}
    hidden = lambda f: f["gm_only"] or (f["secret"] and f["group"] not in revealed)
    table = {}
    for g, r in side["groups"].items():
        # what an exclusion keeps: the features it names, unless they are hidden
        excl = [{"poly": e["world"], "invert": e.get("invert", False),
                 "keep": [s for fid in e.get("keep", ())
                          if fid in rows and not hidden(rows[fid])
                          for s in _extent(rows[fid]["geometry"])]}
                for e in r.get("exclude", ())]
        table[g] = {"pad": r["pad"], "polys": r["polygons"], "exclude": excl}
    hide = []
    if conceal:
        for f in side["features"]:
            if f["kind"] not in _ANNOTATION and hidden(f):
                hide += _extent(f["geometry"])
    soft_w = meta["fog"]["soft"] if soft is None else soft
    edge = kx / meta["ppu"]                 # this raster's pixels per layout pixel
    pad_w = meta["fog"]["soft"] if conceal_pad is None else conceal_pad
    mask = _region_mask(img.size, table, revealed, kx, ky, soft_w * kx, hide,
                        hide_grow=pad_w * kx + 2.0 * edge, edge_px=edge)
    color = ImageColor.getrgb(fog_color or meta["fog"]["color"])
    out = Image.composite(img, _fog_layer(img.size, color, meta.get("seed", 1)), mask)
    if str(out_path).lower().endswith((".jpg", ".jpeg")):
        out.save(out_path, "JPEG", quality=90)
    else:
        out.save(out_path, "PNG", optimize=False, compress_level=6)
    return out_path


def save_preview(src, path=None, max_side=1400, quality=82):
    """Save a reduced JPG preview of an image (a PIL image or a file path).

    path  a .jpg path to write, or the full-size file's path - the preview then
          goes beside it as <name>-preview.jpg. Returns the path written."""
    img = src if isinstance(src, Image.Image) else Image.open(src)
    path = str(path if path is not None else src)
    out = path if path.lower().endswith((".jpg", ".jpeg")) \
        else os.path.splitext(path)[0] + "-preview.jpg"
    img = img.convert("RGB")
    s = max_side / max(img.size)
    if s < 1:
        img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))),
                         Image.LANCZOS)
    img.save(out, "JPEG", quality=quality)
    return out


# --------------------------------------------------------------- the sheet
def _wrap(text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and font.getlength(trial) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else (lines or [""])


def _nice(maxv, mants=(5, 2.5, 2, 1)):
    """Largest 1, 2, 2.5 or 5 x 10^n not above maxv -> (length, mantissa)."""
    e = math.floor(math.log10(maxv))
    for mant in mants:
        if mant * 10 ** e <= maxv * (1 + 1e-9):
            return mant * 10 ** e, mant
    return 10 ** e, 1


# Round lengths a scale bar may have (x 10^n), and how many divisions each is
# cut into so that the divisions are round as well: 60 ft = 3 x 20, 250 = 5 x 50.
# Closely spaced, so that the bar always fills at least two thirds of its room.
_BAR = {8: 4, 6: 3, 5: 5, 4: 4, 3: 3, 2.5: 5, 2: 4, 1.5: 3, 1: 4}


def _scale_bar(d, x, y, room, m, pal, ss):
    """A bar exactly `length` world units long at the map's own scale, with
    every division numbered. `room` is the width there is for it; the bar
    takes the longest round length that fits (the panel aims that at a fifth
    to a quarter of the map's width, long enough to judge a real distance by)."""
    k = m.ppu * ss
    f = _font("figures", 10.5 * ss)
    length, mant = _nice(room / k, tuple(_BAR))
    end = f"{length:g} {m.units}"
    if length * k + f.getlength(end) / 2 > room:        # "100 ft" overhangs the last tick
        length, mant = _nice(max(room - f.getlength(end) / 2, room * 0.3) / k, tuple(_BAR))
        end = f"{length:g} {m.units}"
    segs = _BAR[mant]
    wpx, h, ink = length * k, 7 * ss, pal["ink"]
    for i in range(segs):
        d.rectangle([x + wpx * i / segs, y, x + wpx * (i + 1) / segs, y + h],
                    fill=ink if i % 2 == 0 else pal["marker_fill"], outline=ink, width=ss)
    # a number under every division - or under every second one, or just the
    # two ends, when the bar is too short for the numbers to stand side by side
    texts = [f"{length * i / segs:g}" for i in range(segs)] + [end]
    gap = max(f.getlength(t) for t in texts) + 6 * ss
    stride = next((s for s in (1, 2) if s * wpx / segs >= gap), segs)
    for i in [j for j in range(0, segs, stride) if segs - j >= stride] + [segs]:
        d.text((x + wpx * i / segs, y + h + 3 * ss), texts[i], font=f, fill=ink, anchor="ma")
    d.text((x, y - 5 * ss), "Scale", font=_font("bold", 10.5 * ss), fill=ink, anchor="ls")


def _north(d, cx, cy, r, bearing, pal, ss):
    """Compass needle. bearing = where north lies on the page, clockwise from up."""
    a = math.radians(bearing)
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = -uy, ux
    ink = pal["ink"]
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=ss)
    tip = (cx + ux * r * 0.92, cy + uy * r * 0.92)
    back = (cx - ux * r * 0.32, cy - uy * r * 0.32)
    tail = (cx - ux * r * 0.92, cy - uy * r * 0.92)
    left = (cx - ux * r * 0.55 + vx * r * 0.38, cy - uy * r * 0.55 + vy * r * 0.38)
    right = (cx - ux * r * 0.55 - vx * r * 0.38, cy - uy * r * 0.55 - vy * r * 0.38)
    d.line([back, tail], fill=ink, width=ss)
    d.polygon([tip, left, back], fill=ink)
    d.polygon([tip, right, back], fill=pal["marker_fill"], outline=ink)
    d.text((cx + ux * (r + 11 * ss), cy + uy * (r + 11 * ss)), "N",
           font=_font("bold", 14 * ss), fill=ink, anchor="mm")


def _heading(d, x0, x1, y, text, pal, ss):
    f = _font("bold", 11 * ss)
    d.text((x0, y), text, font=f, fill=pal["ink"])
    y += int(f.size * 1.45)
    d.line([(x0, y), (x1, y)], fill=pal["ink"], width=ss)
    return y + 7 * ss


def _panel(m, d, box, mode, c, pal, ss):
    """Draw the side panel (title, north, scale, sites, key) top-down inside
    box. Returns the y where the content ends, so a dry run can size the sheet."""
    x0, y, x1, _ = box
    ink, red, pw, pad = pal["ink"], pal["gm"], box[2] - box[0], 12 * ss

    # title cartouche. It is on every sheet, the player's too - so the player
    # sheet takes player_title / player_subtitle when the map has them.
    for_player = lambda own, theirs: theirs if mode == "player" and theirs is not None else own
    title = for_player(m.title, m.player_title)
    subtitle = for_player(m.subtitle, m.player_subtitle)
    ft, fs, fg = _font("title", 25 * ss), _font("italic", 14 * ss), _font("bold", 11 * ss)
    lines = _wrap(title or "Untitled map", ft, pw - 2 * pad)
    sub = _wrap(subtitle, fs, pw - 2 * pad) if subtitle else []
    lh, sh = int(ft.size * 1.18), int(fs.size * 1.3)
    hc = pad + lh * len(lines) + sh * len(sub) + int(fg.size * 2.1) + pad // 2
    d.rectangle([x0, y, x1 - 1, y + hc], outline=ink, width=2 * ss)
    d.rectangle([x0 + 4 * ss, y + 4 * ss, x1 - 1 - 4 * ss, y + hc - 4 * ss],
                outline=ink, width=ss)
    ty = y + pad
    for ln in lines:
        d.text((x0 + pw / 2, ty), ln, font=ft, fill=ink, anchor="ma")
        ty += lh
    for ln in sub:
        d.text((x0 + pw / 2, ty), ln, font=fs, fill=ink, anchor="ma")
        ty += sh
    d.text((x0 + pw / 2, ty + int(fg.size * 0.5)),
           "GAME MASTER ONLY" if mode == "gm" else "PLAYER MAP",
           font=fg, fill=red if mode == "gm" else ink, anchor="ma")
    y += hc + 14 * ss

    # north arrow, with the scale in WORDS beside it. Said in grid squares and
    # in the map's own size it stays true on a print and on artwork made at
    # another size, which "3 px = 1 ft" did not.
    rn = 26 * ss
    ncx, ncy = x0 + rn + 20 * ss, y + rn + 20 * ss
    _north(d, ncx, ncy, rn, m.north, pal, ss)
    fw, tx = _font("figures", 12 * ss), ncx + rn + 30 * ss
    words = ([f"1 grid square = {m.grid:g} {m.units}"] if m.grid else []) \
        + [f"Map {m.width:g} {chr(0xD7)} {m.height:g} {m.units}"]    # 0xD7: the "times" sign
    said = [ln for w in words for ln in _wrap(w, fw, x1 - tx)]
    wh = int(fw.size * 1.4)
    ty = ncy - wh * (len(said) - 1) / 2
    for ln in said:
        d.text((tx, ty), ln, font=fw, fill=ink, anchor="lm")
        ty += wh
    y += 2 * rn + 44 * ss

    # the scale bar, on a row of its own so that it can be long: up to a
    # quarter of the map's width (and not under 170 px), as far as the panel goes
    bx = x0 + 6 * ss
    _scale_bar(d, bx, y + 14 * ss, min(x1 - bx - 2 * ss, max(0.25 * m.px_w, 170) * ss),
               m, pal, ss)
    y += 54 * ss

    # numbered sites
    sites = sorted(c.legend, key=lambda f: (0, f.number, "") if isinstance(f.number, int)
                   else (1, 0, str(f.number)))
    if sites:
        y = _heading(d, x0, x1, y, "SITES", pal, ss)
        fn_ = _font("label", 12.5 * ss)
        r, row = 8.5 * ss, int(fn_.size * 1.22)
        for f in sites:
            col = red if f.gm_only else ink
            tag = "  [GM]" if f.gm_only else "  [secret]" if f.secret and mode == "gm" else ""
            name = (f.name or "(unnamed)") + tag
            num = str(f.number)
            d.ellipse([x0 + ss, y, x0 + ss + 2 * r, y + 2 * r], fill=pal["marker_fill"],
                      outline=col, width=int(1.6 * ss))
            d.text((x0 + ss + r, y + r), num, fill=col, anchor="mm",
                   font=_font("bold", {1: 10, 2: 8.5}.get(len(num), 7) * ss))
            wrapped = _wrap(name, fn_, pw - 2 * r - 12 * ss)
            ty = y + r - row * 0.5
            for ln in wrapped:
                d.text((x0 + 2 * r + 9 * ss, ty + row * 0.5), ln, font=fn_, fill=col,
                       anchor="lm")
                ty += row
            y += max(2 * r + 5 * ss, row * len(wrapped) + 5 * ss)
        y += 8 * ss

    # key to the colours
    if c.keys:
        y = _heading(d, x0, x1, y, "KEY", pal, ss)
        fk, colw, rowh = _font("label", 11 * ss), pw // 2, 19 * ss
        for i, (text, key) in enumerate(c.keys):
            kx, ky = x0 + (i % 2) * colw, y + (i // 2) * rowh
            d.rectangle([kx + ss, ky + 2 * ss, kx + 19 * ss, ky + 13 * ss], fill=pal[key],
                        outline=ink, width=ss)
            d.text((kx + 25 * ss, ky + 7.5 * ss), text, font=fk, fill=ink, anchor="lm")
        y += ((len(c.keys) + 1) // 2) * rowh
    return int(y)


def _rulers(m, sheet, mg, pal, ss):
    """World coordinates along the top and left of the map frame (GM sheet
    only): what you read a position off when tracing an underlay or deciding
    where the next building goes. One tick per grid line, or about ten per
    side when there is no grid.

    The numbers are mostly read in the reduced preview, so they are set in
    lining figures and grow with the sheet: about 1/160 of its long side,
    never under 10 px, never more than the margin has room for (a big map
    wants a wider margin=). Those up the left side are turned to read upward,
    which gives a four-figure coordinate the same room as a one-figure one."""
    d = ImageDraw.Draw(sheet)
    k = m.ppu * ss
    step = m.grid or _nice(max(m.width, m.height) / 10)[0]
    size = max(10.0, min(max(sheet.size) / ss / 160.0, 0.52 * m.margin))
    f, ink, b = _font("ruler", size * ss), pal["ink"], 4 * ss
    widest = max(f.getlength(f"{i * step:g}") for extent in (m.width, m.height)
                 for i in range(int(extent / step + 1e-9) + 1))
    every = max(1, math.ceil(max(36 * ss, widest + 8 * ss) / (step * k)))   # no crowding
    base = mg - b - 5 * ss                      # the numbers' baseline, clear of the ticks
    for axis, extent in ((0, m.width), (1, m.height)):
        i = 0
        while i * step <= extent + 1e-9:
            v, p = i * step, mg + i * step * k
            text = f"{v:g}" if i % every == 0 else None
            if axis == 0:
                d.line([(p, mg - b - 3 * ss), (p, mg - b)], fill=ink, width=ss)
                if text:
                    d.text((p, base), text, font=f, fill=ink, anchor="ms")
            else:
                d.line([(mg - b - 3 * ss, p), (mg - b, p)], fill=ink, width=ss)
                if text:
                    w, h = int(f.getlength(text)) + 4 * ss, int(f.size * 1.1)
                    tile = Image.new("L", (w, h), 0)
                    ImageDraw.Draw(tile).text((w / 2, h - ss), text, font=f, fill=255,
                                              anchor="ms")
                    tile = tile.rotate(90, expand=True)     # bottom edge -> right edge
                    sheet.paste(ink, (int(round(base + ss - h)), int(round(p - w / 2))), tile)
            i += 1


def _sheet(m, c, mode):
    """Mount the painted map on a parchment sheet with its side panel, then
    downscale once (the anti-aliasing step) and add the paper mottle."""
    ss, pal = c.ss, PALETTES["parch"]
    mg, pw = m.margin * ss, m.panel * ss
    mw, mh = c.img.size
    scrap = ImageDraw.Draw(Image.new("RGB", (8, 8)))          # dry run: panel height
    need = _panel(m, scrap, (0, 0, pw, 10 ** 7), mode, c, pal, ss)
    W, H = mw + pw + 3 * mg, max(mh, need) + 2 * mg
    W, H = W + W % ss, H + H % ss
    sheet = Image.new("RGB", (W, H), pal["paper"])
    sheet.paste(c.img, (mg, mg))
    d = ImageDraw.Draw(sheet)
    b = 4 * ss
    d.rectangle([mg - b, mg - b, mg + mw + b - 1, mg + mh + b - 1], outline=pal["ink"],
                width=2 * ss)
    if mode == "gm" and m.rulers:
        _rulers(m, sheet, mg, pal, ss)
    _panel(m, ImageDraw.Draw(sheet), (mw + 2 * mg, mg, W - mg, H - mg), mode, c, pal, ss)
    out = sheet.resize((W // ss, H // ss), Image.BOX)
    return ImageChops.multiply(out, _mottle(out.size, m.seed, "paper", 241, 255))


# --------------------------------------------------------------- command line
def _main(argv=None):
    """python maps/mapkit.py fog <image> <sidecar.json> <out> [group ...]
    python maps/mapkit.py preview <image> [out.jpg]"""
    import argparse
    ap = argparse.ArgumentParser(prog="mapkit.py", description=_main.__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fog", help="fog a raster down to the revealed groups")
    s.add_argument("image")
    s.add_argument("sidecar")
    s.add_argument("out")
    s.add_argument("groups", nargs="*")
    s.add_argument("--conceal", action="store_true",
                   help="the raster shows gm_only/secret features: keep them fogged")
    s.add_argument("--conceal-pad", type=float, default=None, metavar="UNITS",
                   help="how far past a hidden feature the full fog reaches, in world "
                        "units (default: the map's fog softness)")
    s = sub.add_parser("preview", help="write a reduced JPG preview")
    s.add_argument("image")
    s.add_argument("out", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "fog":
        print(fog_reveal(a.image, a.sidecar, a.groups, a.out, conceal=a.conceal,
                         conceal_pad=a.conceal_pad))
    else:
        print(save_preview(a.image, a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
