"""Round 14 (concepts 161-167: Christmas ornaments, snowman, card holder, porch sign, teacher bulk) -
shared helpers, drawn as our own geometry.

Not a kit module (no @product); imported by kit_memorial_ornament.py, kit_first_christmas_married.py,
kit_pet_paw_ornament.py, kit_snowman_figure.py, kit_christmas_card_holder.py, kit_christmas_porch_sign.py
and kit_teacher_ornament_bulk.py.

* The shared ORNAMENT HANGER pattern (every round 14 ornament uses it):
    - one 5 mm ribbon hole (HOLE_R), always with at least 3.5 mm of wood round it;
    - where the outline has no solid wood at the top (a disc, a paw), a round BAIL (BAIL_R) is fused onto
      the top centre and the hole sits in the bail;
    - the same ribbon: 1/8 in (3 mm) red satin ribbon, 25 cm, threaded through the hole, knotted and
      looped over the branch (RIBBON_LINE / RIBBON_COST);
    - the same 3D hanging scene (fir bough + ribbon + bow): hang_scene().
* cut-through names: stencil bridges (r13_xmas_b.stencil), one_piece_column() for a word cut out as one
  connected vertical piece (porch sign).
* csv_batch(): the `--csv` batch for personalised ornaments (r12_corp.run_csv_batch + a nested sheet).
* costing: r13_xmas_a.finish (retail table, batch 1/10/25/50) and r13_xmas_b.b2b_notes (B2B tiers).
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import model
import r12_corp as R
import r13_xmas_a as XA
import r13_xmas_b as XB
from model import Component, Pose

FONT_HEAD = "sans_bold"
FONT_SERIF = "serif_bold"

# ------------------------------------------------------------------ bought blanks
model.MATERIALS.setdefault("pine_plank_1x6_5ft_blank", dict(
    t=19.0, label="Unfinished pine board 1x6 x 5 ft (5.5 x 60 x 3/4 in actual), square ends, sanded "
                  "(bought blank; not lasered)", render="pine", laser=False))

# ------------------------------------------------------------------ shared hanger + ribbon
HOLE_R = 2.5            # 5 mm hole: 1/8 in ribbon folded through it
BAIL_R = 7.0            # bail radius: 4.5 mm of wood round the hole
WEB_MIN = 3.5           # wood kept round any ribbon hole
RIBBON_LINE = "1 x 25 cm red satin ribbon 1/8 in (3 mm), pre-cut (bought by the 100 yd roll), per ornament"
RIBBON_COST = 0.08      # ESTIMATE: 25 cm of 1/8 in satin ribbon from a 100 yd roll (~$7)
RIBBON_STEPS = ["Fold the ribbon in half and push the fold through the hole at the top from the front.",
                "Pass both ends through the fold and pull snug (a lark's-head knot), then tie the ends together "
                "about 8 cm above the ornament to make the hanging loop.",
                "Hang the loop over a branch."]


def smooth_join(g, r=1.2):
    """Round the inside corners where pieces were fused (keeps the outer size)."""
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def add_bail(shape, cx=0.0, top=None, rise=2.0):
    """Fuse the round bail onto the top of `shape` at x = cx and cut the ribbon hole in it.
    Returns (shape, (hole_x, hole_y))."""
    if top is None:
        col = shape.intersection(G.rect(2.0, 1e4, cx - 1.0, -5e3))
        top = col.bounds[3]
    hy = top + rise
    bail = G.circle(cx, hy, BAIL_R, 64)
    neck = G.rect(BAIL_R * 1.5, rise + 4.0, cx - BAIL_R * 0.75, top - 4.0)
    g = smooth_join(unary_union([shape, bail, neck]), 2.0)
    return g.difference(G.circle(cx, hy, HOLE_R, 32)), (cx, hy)


def hole_in(shape, cx, cy):
    """Ribbon hole straight through solid wood (checks the WEB_MIN rule)."""
    h = G.circle(cx, cy, HOLE_R, 32)
    ring = G.circle(cx, cy, HOLE_R + WEB_MIN, 48)
    if not ring.within(shape.buffer(0.01)):
        raise ValueError(f"ribbon hole at ({cx:.1f}, {cy:.1f}) has less than {WEB_MIN} mm of wood round it")
    return shape.difference(h), (cx, cy)


# ------------------------------------------------------------------ 3D: hanging scene
def _dir_rot(dx, dy, dz):
    """Blender XYZ euler (deg) that turns local +Z onto the direction (dx, dy, dz)."""
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    dx, dy, dz = dx / L, dy / L, dz / L
    rx = math.asin(max(-1.0, min(1.0, -dy)))
    ry = math.atan2(dx, dz)
    return (math.degrees(rx), math.degrees(ry), 0.0)


def stick(name, p0, p1, w, d, mat):
    """Thin box from p0 to p1 (w across x-ish, d thick), as a Component."""
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    rot = _dir_rot(dx, dy, dz)
    return Component(name, "box", (w, d, L), mat, [Pose((p0[0] - w / 2, p0[1] - d / 2, p0[2]), rot)])


def bough(prefix, x0, x1, z, y, r=4.0, needle=24.0, step=7.0, mat="forest_photo", droop=0.0, seed=1):
    """A fir bough along +X: a stem plus needles (thin boxes) fanned round it and swept toward the tip."""
    L = x1 - x0
    comps = [Component(f"{prefix}_stem", "cyl", (r, L), "rust_photo",
                       [Pose((x0, y, z), (0.0, 90.0, 0.0))])]
    poses = []
    n = int(L / step)
    k = seed
    for i in range(n):
        x = x0 + (i + 0.5) * step
        f = i / max(n - 1, 1)
        nl = needle * (1.0 - 0.45 * f)          # shorter toward the tip
        for j in range(7):
            k = (k * 1103515245 + 12345) & 0x7FFFFFFF
            jit = (k % 1000) / 1000.0 - 0.5
            a = math.radians(360 / 7 * j + 22 * jit + (i % 2) * 25)
            dy, dz = math.cos(a), math.sin(a) * 0.75
            d = (0.55 + 0.1 * jit, dy, dz - droop)
            rot = _dir_rot(*d)
            poses.append(Pose((x - 0.6, y - 0.6 + dy * r * 0.6, z - 0.6 + dz * r * 0.6), rot))
    del nl
    comps.append(Component(f"{prefix}_needles", "box", (1.3, 1.3, needle * 0.85), mat, poses))
    return comps


def ribbon(prefix, hx, hz, y_mid, t, knot_z, mat="velvet"):
    """Ribbon through a hole at (hx, hz) in an ornament whose mid-plane is y = y_mid: a front and a back
    leg up to the knot, a short piece through the hole, and a small bow at the knot."""
    zt = hz + HOLE_R - 0.8
    yf, yb = y_mid - t / 2 - 0.4, y_mid + t / 2 + 0.4
    return [
        stick(f"{prefix}_ribbon_front", (hx, yf, zt), (hx, y_mid - 0.4, knot_z), 3.0, 0.5, mat),
        stick(f"{prefix}_ribbon_back", (hx, yb, zt), (hx, y_mid + 0.4, knot_z), 3.0, 0.5, mat),
        Component(f"{prefix}_ribbon_thru", "box", (3.0, t + 1.6, 0.8), mat,
                  [Pose((hx - 1.5, y_mid - t / 2 - 0.8, zt - 0.4))]),
        Component(f"{prefix}_bow", "torus", (3.6, 1.1), mat,
                  [Pose((hx + s * 3.8, y_mid - 1.6, knot_z + 0.5), (90, 0, s * 25)) for s in (-1, 1)]),
        Component(f"{prefix}_knot", "cyl", (1.8, 3.0), mat, [Pose((hx, y_mid - 0.2, knot_z - 1.0))]),
    ]


def hang_scene(prefix, hole_world, y_mid, t, size=(120.0, 100.0), above=0.0, loop=24.0):
    """The shared 'hanging on the tree' scene for one ornament (overall size (W, H); `above` = how far its
    outline rises above the hole) whose ribbon hole is at world (hx, hz): the ribbon rises to a bow and loops
    over a fir bough running left-right, clear of the ornament's top; behind it, a dense wall of boughs over a
    dark slab so the wood reads against the tree."""
    hx, hz = hole_world
    W, H = size
    loop = max(loop, above + 26.0)
    knot_z = hz + loop
    br = 4.0
    bz = knot_z + br + 2.0
    L = max(1.9 * W, 200.0)
    comps = ribbon(prefix, hx, hz, y_mid, t, knot_z)
    comps.append(Component(f"{prefix}_loop", "torus", (br + 2.0, 1.0), "velvet",
                           [Pose((hx, y_mid, bz), (0, 90, 0))]))
    comps += bough(f"{prefix}_bough", hx - L * 0.55, hx + L * 0.45, bz, y_mid, br, droop=0.25)
    # foliage behind: boughs at staggered heights / depths over a slab inset from their tips
    x0, x1 = hx - 1.1 * W - 20, hx + 1.1 * W + 20
    z0, z1 = hz - (H - above) - 40, bz + 40
    comps.append(Component(f"{prefix}_foliage", "box", (x1 - x0 - 70, 10.0, z1 - z0 - 50), "forest_photo",
                           [Pose((x0 + 35, y_mid + 66.0, z0 + 25))]))
    rows = max(5, int((z1 - z0) / 24))
    for i in range(rows):
        f = i / (rows - 1)
        z = z1 - 8 - f * (z1 - z0 - 16)
        sx = (-0.18, 0.12, -0.05, 0.2, -0.22, 0.0)[i % 6]
        comps += bough(f"{prefix}_bg{i}", x0 + (x1 - x0) * max(sx, 0), x1 - (x1 - x0) * max(-sx, 0),
                       z, y_mid + 34.0 + 9 * (i % 3), 4.0, needle=38.0, step=8.5, droop=0.35, seed=5 + 3 * i)
    return comps


def hang_pose(shape, hole, hole_world, y_mid, t):
    """Upright pose (part plane XZ, front toward -Y) that puts the part's hole at world (hx, hz)."""
    hx, hz = hole_world
    return Pose((hx - hole[0], y_mid + t / 2, hz - hole[1]), (90, 0, 0))


# ------------------------------------------------------------------ text
def bold_lines(lines, cx, top, font=FONT_HEAD, gap=5.0):
    """Stack bold lines (each (text, cap, max_w)) downward from `top`; returns (geometry, bottom, min fit).
    Each line is buffered to 2 mm strokes (r13_xmas_a.bold_text) and is its own billed engraving box
    when the gap left after the 2 mm-stroke buffer is over 4 mm (default 5.0)."""
    out, y, fits = [], top, []
    for s, cap, max_w in lines:
        y -= cap
        w = G.text_width(s, font, cap) + 0.6 * max(len(s) - 1, 0)
        fits.append(min(1.0, max_w / w) if (max_w and w) else 1.0)
        out.append(XA.bold_text(s, font, cap, cx, y, "center", 0.0, max_w=max_w))
        y -= gap
    return unary_union(out), y + gap, min(fits)


def dash_year(year, cap, cx, y, rule=7.0, gap=3.0, font=FONT_HEAD):
    """The concept texts' "— 2026" ending as its own line: the year (bold, 2 mm strokes) flanked by two short
    engraved rules (2.4 mm tall). Baseline y. Shared by the round14 ornaments."""
    g = XA.bold_text(year, font, cap, cx, y, "center", 0.0)
    minx, _, maxx, _ = g.bounds
    ym = y + cap / 2 - 1.2
    rules = [G.rect(rule, 2.4, minx - gap - rule, ym), G.rect(rule, 2.4, maxx + gap, ym)]
    return unary_union([g] + rules)


def cut_name(name, font, cap, cx, y, max_w, tracking=1.8, bridge=2.6):
    """Name cut THROUGH a panel: returns (geometry to subtract, fit). Letter centres stay on stencil bridges."""
    w = G.text_width(name, font, cap) + tracking * max(len(name) - 1, 0)
    g = G.text(name, font, cap, cx, y, "center", tracking, max_w=max_w)
    g = g.buffer(0.08, join_style="mitre").buffer(-0.08, join_style="mitre")   # fuse overlapping glyph contours
    return XB.stencil(g, bridge), (min(1.0, max_w / w) if w else 1.0)


def one_piece_column(word, font, cap, pitch, bar=6.0, x0=0.0, bite=3.0):
    """A word set VERTICALLY (letters stacked top to bottom, centred on x0) and cut out as ONE connected
    piece: each pair of neighbouring letters is joined by a `bar` mm wide upright running from the upper
    letter's lowest wood to the lower letter's highest wood at the same x (biting `bite` mm into both).
    The x is the shortest such bar, nearest the centre on ties. Returns (geometry with the top letter's top
    at y = 0 going down, height)."""
    letters = [G.text(ch, font, cap, x0, -(i * pitch) - cap, "center") for i, ch in enumerate(word)]
    joins = []
    for a, b in zip(letters, letters[1:]):
        lo = max(a.bounds[0], b.bounds[0]) + bar / 2
        hi = min(a.bounds[2], b.bounds[2]) - bar / 2
        best = None
        x = lo
        while x <= hi + 1e-6:
            strip = G.rect(bar, 1e3, x - bar / 2, -5e2 + (a.bounds[1] + b.bounds[3]) / 2)
            sa, sb = a.intersection(strip), b.intersection(strip)
            if not sa.is_empty and not sb.is_empty:
                # lowest y where the upper letter covers the whole bar width, highest for the lower letter
                ya = _full_edge(a, x, bar, "bottom")
                yb = _full_edge(b, x, bar, "top")
                if ya is not None and yb is not None:
                    L = ya - yb
                    key = (round(L, 0), abs(x - x0))
                    if best is None or key < best[0]:
                        best = (key, x, ya, yb)
            x += 2.0
        if best is None:
            raise ValueError(f"no straight join between letters in {word!r}")
        _, x, ya, yb = best
        joins.append(G.rect(bar, ya - yb + 2 * bite, x - bar / 2, yb - bite))
    g = unary_union(letters + joins).buffer(0)
    return g, -g.bounds[1]


def _full_edge(letter, x, w, side, step=0.5):
    """Lowest (side='bottom') / highest ('top') y, within the outer 45% of the letter's height, at which a
    w-wide band centred on x is fully inside `letter` (with 3 mm of wood above / below it). None if none."""
    minx, miny, maxx, maxy = letter.bounds
    n = int(0.45 * (maxy - miny) / step)
    ys = [miny + k * step for k in range(n)] if side == "bottom" else [maxy - k * step for k in range(n)]
    col = letter.intersection(G.rect(w + 0.2, maxy - miny + 2, x - w / 2 - 0.1, miny - 1)).buffer(0.05)
    for y in ys:
        probe = G.rect(w, 3.0, x - w / 2, y if side == "bottom" else y - 3.0)
        if probe.within(col):
            return y
    return None


# ------------------------------------------------------------------ CSV batch (personalised ornaments)
def csv_batch(slug, csv_path, name, required, make, fields, label, extra_note="Plus {n} ribbons."):
    """run_csv_batch (one SVG/DXF per row + batch_manifest.csv) and a nested 12 x 20 in sheet of all rows."""
    out, man = R.run_csv_batch(slug, csv_path, name, required, make, fields, shared_note=extra_note)
    rows = [r for r in R.read_csv(csv_path) if all(r.get(k) for k in required)]
    parts = []
    for r in rows:
        try:
            parts.append(make(r)[0])
        except Exception:   # noqa: BLE001 - already reported in the manifest
            pass
    n, s = R.write_nest(parts, out, "nest", label)
    print(f"nested {n} pieces on {s} sheet(s)")
    R.print_manifest(out, man, required[0])
    return out, man


def batch_cli(slug, required, make, fields, label, desc, extra_note="Plus {n} ribbons."):
    """Standard `python kit_x.py --csv file.csv [--name folder]` entry point."""
    import argparse
    import sys
    ap = argparse.ArgumentParser(description=desc)
    ap.add_argument("--csv", required=True, help="columns " + ", ".join(fields) + " [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = csv_batch(slug, a.csv, a.name, required, make, fields, label, extra_note)
    sys.exit(0 if all(m["file"] for m in man) else 1)


# ------------------------------------------------------------------ costing (re-exports)
finish = XA.finish                 # retail: batch 1/10/25/50 table + 50% price + touch table
b2b_notes = XB.b2b_notes           # B2B tiers (every tier's margin)
touch_table = XA.touch_table
price_for = XA.price_for


def centre(g, cx=0.0, cy=0.0):
    return XA.centre_on(g, cx, cy)


def mirror(g, cx=0.0):
    return affinity.scale(g, -1, 1, origin=(cx, 0))


def poly(pts, n=3):
    from r10_art import chaikin
    return Polygon(chaikin(pts, n, closed=True)).buffer(0)


def size_of(g):
    minx, miny, maxx, maxy = g.bounds
    return (maxx - minx, maxy - miny)
