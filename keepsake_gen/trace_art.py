"""Traced line art for kits (the 2026-10-28 "art pass").

Concept pictures are illustrations; procedural circles and chevrons can't
match them. Instead, Codex draws a clean black-on-white line drawing of the
hero element, it is traced once to polygons here, and kits load the traced
shape with `art()`.

Two halves, because potrace lives only in the rembg venv:

1. Trace (run once per drawing, rembg venv):
       C:\\Users\\you\\.venvs\\rembg\\Scripts\\python.exe trace_art.py art/<slug>/<name>.png
   writes art/<slug>/<name>.json (outer rings + holes in pixel units, y up)
   and art/<slug>/<name>_trace.png (a preview to check against the drawing).

2. Use (any python, shapely only):
       from trace_art import art
       g = art("car-trophy/side_profile", width=380, cx=0, cy=0)

Drawings should be pure black shapes on pure white, no grey, no texture, no
text (text is set with geom.text so it stays editable). Black = material to
keep (or area to engrave, depending on how the kit uses it).
"""
import json
import os
import sys

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

ART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")


# ------------------------------------------------------------------ loading
def _load(name):
    path = os.path.join(ART_DIR, name + ".json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def art(name, width=None, height=None, cx=0.0, cy=0.0, mirror=False,
        simplify=0.08, min_area=0.5):
    """Traced drawing `name` (e.g. "car-trophy/side_profile") as a shapely
    geometry in mm, scaled to `width` or `height` (or both, non-uniform) and
    centred on (cx, cy). Islands smaller than `min_area` mm^2 are dropped."""
    data = _load(name)
    polys = []
    for item in data["shapes"]:
        p = Polygon(item["outer"], item.get("holes", []))
        if not p.is_valid:
            p = p.buffer(0)
        polys.append(p)
    g = unary_union(polys)
    x0, y0, x1, y1 = g.bounds
    w, h = x1 - x0, y1 - y0
    if width and height:
        sx, sy = width / w, height / h
    elif width:
        sx = sy = width / w
    elif height:
        sx = sy = height / h
    else:
        sx = sy = data.get("mm_per_px", 0.1)
    g = affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2)
    g = affinity.scale(g, -sx if mirror else sx, sy, origin=(0, 0))
    g = affinity.translate(g, cx, cy)
    if simplify:
        g = g.simplify(simplify, preserve_topology=True)
    parts = getattr(g, "geoms", [g])
    return unary_union([p for p in parts if p.area >= min_area])


# ------------------------------------------------------------------ tracing
def _bezier(p0, c1, c2, p1, n):
    out = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t**3 * p1[0],
                    u**3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t**3 * p1[1]))
    return out


def _xy(p):
    return (p.x, p.y) if hasattr(p, "x") else tuple(p)


def _curve_points(curve, steps=8):
    pts = [_xy(curve.start_point)]
    for seg in curve.segments:
        if seg.is_corner:
            pts += [_xy(seg.c), _xy(seg.end_point)]
        else:
            pts += _bezier(pts[-1], _xy(seg.c1), _xy(seg.c2), _xy(seg.end_point), steps)
    return pts


def trace(png, threshold=128, turdsize=20, alphamax=1.0, opttolerance=0.2):
    import numpy as np
    import potrace
    from PIL import Image

    im = Image.open(png).convert("L")
    a = np.array(im)
    h = a.shape[0]
    bm = potrace.Bitmap(a >= threshold)  # potracer traces the False pixels
    path = bm.trace(turdsize=turdsize, alphamax=alphamax, opticurve=True,
                    opttolerance=opttolerance)
    rings = []
    for curve in path:
        pts = [(x, h - y) for x, y in _curve_points(curve)]  # flip to y-up
        if len(pts) >= 3:
            p = Polygon(pts).buffer(0)
            if p.area > 0:
                rings.append(p)
    # potrace nests outlines and holes; even-odd fill rebuilds the shape.
    rings.sort(key=lambda p: -p.area)
    g = Polygon()
    for p in rings:
        g = g.symmetric_difference(p)
    shapes = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        shapes.append({"outer": [list(c) for c in p.exterior.coords],
                       "holes": [[list(c) for c in r.coords] for r in p.interiors]})
    return g, shapes, im.size


def _preview(g, size, out):
    from PIL import Image, ImageDraw
    w, h = size
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon":
            continue
        d.polygon([(x, h - y) for x, y in p.exterior.coords], fill=0)
        for r in p.interiors:
            d.polygon([(x, h - y) for x, y in r.coords], fill=255)
    im.save(out)


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    for png in argv:
        g, shapes, size = trace(png)
        base = os.path.splitext(png)[0]
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump({"source": os.path.basename(png), "size_px": size,
                       "shapes": shapes}, f)
        _preview(g, size, base + "_trace.png")
        print(f"{png}: {len(shapes)} shapes -> {base}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
