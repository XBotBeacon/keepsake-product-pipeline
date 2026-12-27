"""Round 11 (concepts 105-112: holidays and life moments) - small shared helpers, drawn as our own geometry.

Not a kit module (no @product); imported by kit_eid_lantern.py ... kit_back_to_school_sign.py.
"""
import math

from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
from model import SLOT_CLEARANCE, Component, Pose

# ------------------------------------------------------------------ bought blanks (engrave only)
model.MATERIALS.setdefault("walnut_plaque_8x10", dict(
    t=19.0, label='Solid walnut plaque blank 8 x 10 x 3/4 in, square edge (bought, engraved)', render="walnut",
    laser=False))
model.MATERIALS.setdefault("walnut_plaque_12x12", dict(
    t=19.0, label='Solid walnut plaque blank 12 x 12 x 3/4 in, square edge (bought, engraved)', render="walnut",
    laser=False))
model.MATERIALS.setdefault("acrylic_frost_3", dict(
    t=3.0, label='Frosted (satin) cast acrylic 3 mm', render="acrylic_frost", laser=True))


def foot_shape(length, height, t_panel):
    """Low arched foot with a slot down from the top centre (cross-laps onto a panel slot)."""
    slot = t_panel + SLOT_CLEARANCE
    s = G.rrect(length, height, 2.0)
    s = unary_union([G.rect(length, 5.0), s.intersection(G.ellipse(length / 2, 0.0, length / 2 + 2, height * 1.05))])
    return s.difference(G.rect(slot, height / 2 + 1.0, length / 2 - slot / 2, height / 2))


def panel_slot(x, height, t_foot):
    """Slot up from the bottom edge of a panel at x (centre), for a cross-lap foot of `height`."""
    slot = t_foot + SLOT_CLEARANCE
    return G.rect(slot, height / 2 + 1.0, x - slot / 2, -1.0)


def foot_pose(x, length, t_foot):
    """Foot standing in the YZ plane, centred on x, running front-back."""
    return Pose((x - t_foot / 2, -length / 2, 0.0), (90, 0, 90))


def cord(holes, y, rise=70.0, name="jute_cord"):
    """Straight cord runs from each (x, z) hole up to one nail above their middle (render only)."""
    top = max(z for _, z in holes) + rise
    nail_x = sum(x for x, _ in holes) / len(holes)
    out = []
    for i, (hx, hz) in enumerate(holes):
        dx, dz = nail_x - hx, top - hz
        out.append(Component(f"{name}_{i + 1}", "cyl", (1.3, math.hypot(dx, dz)), "pine",
                             [Pose((hx, y, hz), (0, math.degrees(math.atan2(dx, dz)), 0))]))
    return out


def dash_line(x0, x1, y, w=0.9):
    return G.line_rect(x0, y, x1, y, w)


def star4(cx, cy, r, waist=0.22):
    """Four-point sparkle star (filled)."""
    pts = []
    for i in range(8):
        a = math.radians(90 + 45 * i)
        rr = r if i % 2 == 0 else r * waist
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts)


def scale_to(g, w=None, h=None):
    minx, miny, maxx, maxy = g.bounds
    k = min((w / (maxx - minx)) if w else 1e9, (h / (maxy - miny)) if h else 1e9)
    return affinity.scale(g, k, k, origin=(0, 0))


def ring_line(cx, cy, r, w):
    return Point(cx, cy).buffer(r + w / 2, quad_segs=32).difference(Point(cx, cy).buffer(r - w / 2, quad_segs=32))
