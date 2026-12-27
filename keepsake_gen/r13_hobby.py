"""Round 13 (concepts 155-160: home and hobby niches, profit-first) - shared helpers.

Not a kit module (no @product); imported by kit_lake_house_sign.py, kit_happy_campers_sign.py,
kit_shut_the_box.py, kit_book_club_bookmarks.py, kit_team_sport_award.py and kit_flight_paddle.py.

* Costing: thin wrappers round r12_corp.cost_per_unit / tier_table (the COSTING.md method and rates),
  so every kit reports its margin at the batch-of-10 cost the same way, plus a retail price table.
* Rotation helpers: poses for parts that turn about an arbitrary pivot (shut-the-box tiles, fans of
  bookmarks), converted to the Blender XYZ euler the Pose model uses.
* Small shared geometry: wall hangers, cord runs, paddle silhouettes (lake-house sign + flight-paddle look).
Round 13 rule: engraving is billed at $1 per sq in of each text block's bounding box (capped at 6x the
inked area), so blocks are kept short and compact and anything big is CUT instead.
"""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as R
from model import Component, Pose

FONT_HEAD = "serif_bold"
FONT_SANS = "sans_bold"
FONT_BODY = "sans"
BATCH = 10                       # COSTING.md headline: unit cost in a batch of 10


# ------------------------------------------------------------------ costing
def unit_cost(prod, price, n=BATCH, box=4.0):
    return R.cost_per_unit(prod, n, price, box)


def margin(prod, price, n=BATCH, box=4.0):
    return (price - unit_cost(prod, price, n, box)) / price


def engrave_sqin(part):
    return costing.engrave_sqin(part.engrave)


def retail_notes(prod, price, box=4.0, box_note=None, extra_tiers=(1, 10, 25), hw_note=""):
    """Retail kit: the same price at several batch sizes (qty 1 shows the vendor minimum)."""
    tiers = [(q, price) for q in extra_tiers]
    txt, res = R.cost_notes(prod, tiers, box=box, unit="kit", hw_note=hw_note, box_note=box_note)
    txt = txt.replace("## B2B quantity-tier pricing (ESTIMATE)", "## Cost and margin (ESTIMATE)")
    txt = txt.replace("Prices are guesses for B2B buyers; shipping is charged separately.",
                      "One retail price; the rows show how the vendor minimums spread over a production batch. "
                      "Shipping is charged separately.")
    m10 = [m for q, _, _, m in res if q == BATCH]
    return txt, (m10[0] if m10 else None), res


def headline(prod, price, box=4.0, n=BATCH):
    c = unit_cost(prod, price, n, box)
    return f"est. cost ${c:,.2f} per kit at a batch of {n}, **{(price - c) / price * 100:.1f}% margin at ${price}**"


def eng_lines(prod):
    """'part: x.x sq in' for every engraved part (for the notes)."""
    out = []
    for p in prod.parts:
        if p.engrave is not None and not p.engrave.is_empty:
            out.append(f"{p.name} {engrave_sqin(p):.2f} sq in")
    return ", ".join(out) or "none"


# ------------------------------------------------------------------ rotations (Blender XYZ euler: R = Rz Ry Rx)
def rx(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler_xyz(Rm):
    """Blender 'XYZ' euler (degrees) of rotation matrix Rm = Rz(z) Ry(y) Rx(x)."""
    sy = -Rm[2, 0]
    sy = max(-1.0, min(1.0, sy))
    y = math.asin(sy)
    if abs(math.cos(y)) > 1e-6:
        x = math.atan2(Rm[2, 1], Rm[2, 2])
        z = math.atan2(Rm[1, 0], Rm[0, 0])
    else:                                   # gimbal lock
        x = math.atan2(-Rm[1, 2], Rm[1, 1])
        z = 0.0
    return tuple(math.degrees(v) for v in (x, y, z))


def pose_pivot(Rm, local_pivot, world_pivot):
    """Pose that rotates a part by matrix Rm and puts its local point `local_pivot` (x, y, z in the part's
    flat frame) at `world_pivot`."""
    loc = np.array(world_pivot, float) - Rm @ np.array(local_pivot, float)
    return Pose(tuple(float(v) for v in loc), euler_xyz(Rm))


UPRIGHT = rx(90)                    # part's XY plane -> world XZ, front face toward -Y
SIDEWAYS = rz(90) @ rx(90)          # part's XY plane -> world YZ (local x -> +Y), thickness toward +X


# ------------------------------------------------------------------ hanging + props
def sawtooth(cx, back_y, z_top, w=40.0):
    """Sawtooth hanger on the back of a plank whose back face is at y = back_y."""
    return Component("sawtooth_hanger", "box", (w, 1.0, 8.0), "brass", [Pose((cx - w / 2, back_y, z_top - 8.0))])


def cord_runs(holes, y, rise=60.0, name="jute_cord"):
    """Straight jute-cord runs from each (x, z) hole to one nail above their middle (render only)."""
    top = max(z for _, z in holes) + rise
    nx = sum(x for x, _ in holes) / len(holes)
    out = []
    for i, (hx, hz) in enumerate(holes):
        dx, dz = nx - hx, top - hz
        out.append(Component(f"{name}_{i + 1}", "cyl", (1.3, math.hypot(dx, dz)), "pine",
                             [Pose((hx, y, hz), (0, math.degrees(math.atan2(dx, dz)), 0))]))
    out.append(Component("wall_nail", "cyl", (1.6, 6.0), "brass", [Pose((nx, y + 4.0, top), (90, 0, 0))]))
    return out


# ------------------------------------------------------------------ shared drawing
def canoe_paddle(length, blade_w, shaft_w=None, grip_w=None):
    """Canoe paddle silhouette pointing up (+y), grip at the top, base of the blade at (0, 0)."""
    shaft_w = shaft_w or blade_w * 0.26
    grip_w = grip_w or blade_w * 0.62
    bl = length * 0.42                                   # blade length
    blade = G.ellipse(0, bl * 0.5, blade_w / 2, bl * 0.5, res=64)
    blade = blade.intersection(G.rect(blade_w, bl * 0.9, -blade_w / 2, 0)).union(
        Polygon([(-blade_w / 2 * 0.98, bl * 0.42), (blade_w / 2 * 0.98, bl * 0.42), (shaft_w / 2, bl * 0.98),
                 (-shaft_w / 2, bl * 0.98)]))
    blade = blade.union(G.ellipse(0, bl * 0.06, blade_w * 0.46, bl * 0.12, res=48))
    shaft = G.rect(shaft_w, length - bl - grip_w * 0.35, -shaft_w / 2, bl * 0.9)
    gy = length - grip_w * 0.38
    grip = G.rrect(grip_w, grip_w * 0.38, grip_w * 0.16, -grip_w / 2, gy - grip_w * 0.19)
    return unary_union([blade, shaft, grip]).buffer(0.3).buffer(-0.3)


def crossed(shape, angle, cx, cy, blades_up=False):
    """Two copies of an upward-pointing shape (centred on x = 0) crossed at +/- angle about their
    mid-length, centred at (cx, cy). blades_up flips the shape first (paddle blades at the top)."""
    if blades_up:
        shape = affinity.scale(shape, 1, -1, origin=(0, 0))
    minx, miny, maxx, maxy = shape.bounds
    mid = (miny + maxy) / 2
    s = affinity.translate(shape, 0, -mid)
    a = affinity.rotate(s, angle, origin=(0, 0))
    b = affinity.rotate(affinity.scale(s, -1, 1, origin=(0, 0)), -angle, origin=(0, 0))
    return affinity.translate(unary_union([a, b]), cx, cy)


def rule(x0, x1, y, w=2.0):
    return G.rect(x1 - x0, w, x0, y - w / 2)


def text_box(s, font, cap, cx, y, max_w, tracking=0.0):
    """Centred text, shrunk to max_w. Returns geometry (scale is checked by the caller's proof)."""
    return G.text(s, font, cap, cx, y, "center", tracking, max_w=max_w)


# ------------------------------------------------------------------ cut-through seam channels
def channel_windows(lines, width, clip, bridge_pts=(), bridge=3.0):
    """Cut-through channels (windows) along `lines` (LineStrings), `width` wide, clipped to `clip`, with a
    solid bridge of `bridge` mm round each point in bridge_pts (so the part stays in one piece).
    Round 13: a cut window reads like a bold seam line at no engraving cost."""
    from shapely.geometry import Point
    ch = unary_union([ln.buffer(width / 2, cap_style="round", quad_segs=6) for ln in lines]).intersection(clip)
    if bridge_pts:
        ch = ch.difference(unary_union([Point(p).buffer(bridge / 2 + width / 2, quad_segs=12) for p in bridge_pts]))
    return ch


def crossings(lines):
    """All crossing points between pairs of LineStrings (for bridges)."""
    from shapely.geometry import MultiPoint, Point
    pts = []
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            x = lines[i].intersection(lines[j])
            if x.is_empty:
                continue
            if isinstance(x, Point):
                pts.append((x.x, x.y))
            elif isinstance(x, MultiPoint):
                pts += [(p.x, p.y) for p in x.geoms]
    return pts


def arc(cx, cy, r, a0, a1, n=48):
    from shapely.geometry import LineString
    return LineString([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                        cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)])
