"""Round 13 (concepts 143-148: Christmas B2B ornament, Christmas Eve box, stocking tags, flag-case plate,
Rosh Hashanah honey dish, tooth fairy box) - shared helpers, drawn as our own geometry.

Not a kit module (no @product); imported by kit_corporate_ornament.py ... kit_tooth_fairy_box.py.
Costing uses r12_corp.cost_per_unit (the COSTING.md method); this module adds a RETAIL margin table
(qty 1 / 10 / 25 / 50 at one price) and the "price for 50%" for the non-B2B kits.
"""
import math

from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
import r12_corp as R            # registers rowmark_gold_black + RATE_ALIAS used by the flag plate
from model import Component, Pose

FONT_HEAD = "sans_bold"
FONT_BODY = "sans"

# ------------------------------------------------------------------ bought blanks (engrave only, laser=False)
model.MATERIALS.setdefault("walnut_flag_case_blank", dict(
    t=83.0, label="Solid walnut folded-flag display case for a 5 x 9.5 ft memorial flag, glass front, with "
                  "pedestal base; about 24 x 12 x 3-1/4 in (bought, packed as supplied)",
    render="walnut", laser=False))
model.MATERIALS.setdefault("walnut_honey_dish_8_blank", dict(
    t=6.0, label="Turned solid walnut round dish 8 in (203 mm) across, flat floor ~6-1/2 in (165 mm), "
                 "rim ~1 in tall (bought blank; floor engraved only)",
    render="walnut", laser=False))
model.MATERIALS.setdefault("basswood_box_3x3_lid_blank", dict(
    t=6.0, label="Unfinished basswood hinged box 3 x 3 x 1-1/2 in with magnetic or hook clasp "
                 "(bought blank; lid top engraved only)",
    render="birch", laser=False))


# ------------------------------------------------------------------ retail margin table
def retail_notes(prod, price, box=4.0, qtys=(1, 10, 25, 50), unit="kit", market=""):
    """Margin of one retail price at several production batch sizes (cost = r12_corp.cost_per_unit).
    Returns (markdown, margin at batch 10, cost at batch 10)."""
    L = [f"| Production batch ({unit}s) | Retail price | Est. cost per {unit} | Margin |", "|---|---|---|---|"]
    res = {}
    for q in qtys:
        c = R.cost_per_unit(prod, q, price, box)
        res[q] = c
        L.append(f"| {q} | ${price:,.2f} | ${c:,.2f} | **{(price - c) / price * 100:.1f}%** |")
    c10 = res.get(10, R.cost_per_unit(prod, 10, price, box))
    base = c10 - price * 0.029                       # cost without the card fee share that scales with price
    p50 = base / (1 - 0.5 - 0.029)
    br = R.breakdown(prod)
    parts = ", ".join(f"{r} ${v:,.2f}" for r, v in br.items())
    m10 = (price - c10) / price
    txt = (f"## Price and margin (ESTIMATE)\n\n"
           f"Cost per {unit} uses the COSTING.md method and rates (r12_corp.cost_per_unit): laser parts by "
           f"bounding box x 1.15 + cut length ($0.15/in 3 mm) + engraving ($1/sq in of each text block's box), "
           f"bought blanks at the estimates below, vendor minimums ($25 Pololu; $20 trophy shop) spread over "
           f"the batch, hardware ${getattr(prod, '_hw_cost', 0.0):.2f}, kit box / mailer + card ${box:.2f}, "
           f"card fee 2.9% + $0.30.\n\nVariable cost per {unit} before minimums: {parts}.\n\n"
           + "\n".join(L) +
           f"\n\n**Margin at batch 10: {m10 * 100:.1f}%** at ${price:,.2f} (target 50%; the price for exactly "
           f"50% is ${p50:,.2f}). {market}\n")
    return txt, m10, c10


def b2b_notes(prod, tiers, box, unit, hw_note="", box_note=None):
    """r12_corp.cost_notes + the batch-10 margin line."""
    txt, res = R.cost_notes(prod, tiers, box=box, unit=unit, hw_note=hw_note, box_note=box_note)
    m10 = [m for q, _, _, m in res if q == 10][0]
    return txt, m10, res


# ------------------------------------------------------------------ cut-through (stencil) lettering
def stencil(text_geom, bridge=2.6):
    """Make cut-out letters keep their counters: every letter hole (O, A, D...) is tied to the
    surrounding sheet by a vertical bridge `bridge` mm wide through the hole's centre.
    Returns the geometry to SUBTRACT from the panel (letters minus bridges)."""
    out = []
    for p in G.polys(text_geom):
        if not p.interiors:
            out.append(p)
            continue
        minx, miny, maxx, maxy = p.bounds
        bars = []
        for ring in p.interiors:
            c = Polygon(ring).centroid
            bars.append(G.rect(bridge, maxy - miny + 2.0, c.x - bridge / 2, miny - 1.0))
        out.append(Polygon(p.exterior).difference(unary_union(bars)).difference(
            unary_union([Polygon(r) for r in p.interiors])))
    g = unary_union(out)
    return G.drop_small_holes(g, 2.0)


# ------------------------------------------------------------------ shapes / art (our own geometry)
def snowflake(R_tip=50.0, r_disc=31.0, arm_w=8.0, branch_at=0.78, branch_len=10.0, branch_w=5.5, rot=90.0, nubs=False):
    """Six-arm snowflake around a solid central medallion (cut outline). Centre at (0, 0)."""
    arms = []
    for k in range(6):
        a = rot + 60 * k
        bar = A.ln([(0, 0), (R_tip - arm_w / 2, 0)], arm_w)
        d = r_disc + (R_tip - r_disc) * branch_at - 6.0
        br = [A.ln([(d, 0), (d + branch_len * math.cos(math.radians(s * 50)),
                             branch_len * math.sin(math.radians(s * 50)))], branch_w) for s in (-1, 1)]
        arms.append(A.place(unary_union([bar] + br), 0, 0, a))
    # small points between the arms, on the medallion edge
    nb = [A.place(G.star(r_disc + 1.0, 0, 6.5, 2.6, n=4, rot=0).buffer(0.8), 0, 0, rot + 30 + 60 * k)
          for k in range(6)] if nubs else []
    g = unary_union([G.circle(0, 0, r_disc, 96)] + arms + nb)
    return g.buffer(0.6, quad_segs=8).buffer(-0.6, quad_segs=8)       # soften inside corners for the laser


def spike(L, w, tip=None):
    """Pointed bar from (0, 0) along +x: width w, length L, pointed tip."""
    tip = tip or w * 1.1
    return Polygon([(0, -w / 2), (L - tip, -w / 2), (L, 0), (L - tip, w / 2), (0, w / 2)])


def snowflake2(R_tip=58.0, r_disc=33.0, arm_w=6.5, branches=((0.45, 11.0), (0.78, 7.0)), branch_w=4.6,
               rot=90.0, hex_disc=False):
    """Six pointed arms with forward-angled pointed branches round a solid medallion (cut outline)."""
    arms = []
    span = R_tip - r_disc
    for k in range(6):
        a = rot + 60 * k
        g = [spike(R_tip, arm_w, arm_w * 1.3)]
        for frac, bl in branches:
            d = r_disc + span * frac
            for s in (-1, 1):
                g.append(A.place(spike(bl, branch_w, branch_w * 1.2), d, 0, s * 48))
        arms.append(A.place(unary_union(g), 0, 0, a))
    if hex_disc:
        disc = Polygon([(r_disc * math.cos(math.radians(rot + 60 * k)), r_disc * math.sin(math.radians(rot + 60 * k)))
                        for k in range(6)])
    else:
        disc = G.circle(0, 0, r_disc, 96)
    g = unary_union([disc] + arms)
    return g.buffer(0.5, quad_segs=8).buffer(-0.5, quad_segs=8)


def tooth(cx, cy, h=30.0):
    """Molar outline polygon (crown with two cusps, two roots), height h, centred on (cx, cy)."""
    s = h / 30.0
    pts = [(-12, 8), (-11, 13), (-7, 15.5), (-3, 14.5), (0, 13), (3, 14.5), (7, 15.5), (11, 13), (12, 8),
           (10.5, 1), (9.5, -6), (8, -12.5), (5.5, -14.5), (3.5, -12), (2, -5), (0, -3), (-2, -5), (-3.5, -12),
           (-5.5, -14.5), (-8, -12.5), (-9.5, -6), (-10.5, 1)]
    p = Polygon(A.chaikin(pts, 3, closed=True)).buffer(0)
    p = affinity.scale(p, s, s, origin=(0, 0))
    return affinity.translate(p, cx, cy)


def outline_stroke(poly, w=2.2):
    """Bold engraved outline (inside the shape's edge), w mm wide."""
    return poly.difference(poly.buffer(-w, join_style="round"))


def pomegranate(cx, cy, d=26.0):
    """Filled pomegranate: round body, five-point crown, one leaf, and three un-engraved seed
    windows (kept >= 2.5 mm so they read). Overall width ~d."""
    r = d / 2 * 0.86
    body = G.circle(cx, cy, r, 64)
    crown_pts = [(-4.2, 0), (-5.2, 5.5), (-2.6, 3.4), (0, 6.8), (2.6, 3.4), (5.2, 5.5), (4.2, 0)]
    crown = affinity.translate(Polygon(crown_pts).buffer(0.5, join_style="mitre"), cx, cy + r - 1.5)
    leaf = A.place(A.lens(d * 0.42, 0.42), cx + r * 0.55, cy + r * 0.8, 35)
    seeds = unary_union([G.ellipse(cx + dx, cy + dy, 1.7, 2.1, 24, ang) for dx, dy, ang in
                         ((-r * 0.35, -r * 0.15, 20), (r * 0.1, -r * 0.4, -10), (r * 0.38, r * 0.05, 30))])
    shine = A.ln([(cx - r * 0.62, cy + r * 0.05), (cx - r * 0.45, cy + r * 0.45)], 1.8)
    return unary_union([body, crown, leaf]).difference(seeds).difference(shine)


def label_plate(w, h, notch=7.0):
    """Classic label / gift-tag plate: rectangle with concave (scooped) corners."""
    p = G.rect(w, h)
    cuts = [G.circle(x, y, notch, 32) for x in (0, w) for y in (0, h)]
    return p.difference(unary_union(cuts)).buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)


def sparkle(cx, cy, r):
    from r11_life import star4
    return star4(cx, cy, r, 0.3)


# ------------------------------------------------------------------ 3D helpers (components)
def open_box(name, L, W, H, wall, floor, mat, x0, y0, z0=0.0):
    """Open-top box (bought box body) from 5 box components, outside L x W x H, lower-left (x0, y0, z0)."""
    return [
        Component(f"{name}_floor", "box", (L, W, floor), mat, [Pose((x0, y0, z0))]),
        Component(f"{name}_side", "box", (L, wall, H - floor), mat,
                  [Pose((x0, y0, z0 + floor)), Pose((x0, y0 + W - wall, z0 + floor))]),
        Component(f"{name}_end", "box", (wall, W - 2 * wall, H - floor), mat,
                  [Pose((x0, y0 + wall, z0 + floor)), Pose((x0 + L - wall, y0 + wall, z0 + floor))]),
    ]


def hinged(hinge_y, hinge_z, depth, theta, x, local=(0.0, 0.0, 0.0)):
    """Pose for a flat item lying on a lid that is hinged along its BACK edge (world y = hinge_y,
    z = hinge_z = underside of the lid) and opened by theta degrees. `local` = (x, y, z) of the item's
    origin in lid coordinates (y = 0 at the lid's front edge, z = 0 at the lid underside)."""
    th = math.radians(theta)
    lx, ly, lz = local
    ry = ly - depth                                  # relative to the hinge
    # rotation by -theta about X: y' = y cos + z sin ; z' = -y sin + z cos
    y = hinge_y + ry * math.cos(th) + lz * math.sin(th)
    z = hinge_z - ry * math.sin(th) + lz * math.cos(th)
    return Pose((x + lx, y, z), (-theta, 0, 0))


def tri_steps(name, cx, z0, half_w, height, y, depth, mat, step=4.0):
    """An isosceles right-angle triangle (apex up) built as a staircase of thin boxes, for render props
    that sit behind a frame which hides the steps."""
    out = []
    n = int(height / step)
    poses = []
    for i in range(n):
        z = z0 + i * step
        w = 2 * half_w * (1 - (i + 0.5) / n) + step
        poses.append((w, z))
    return [Component(f"{name}_{i:02d}", "box", (w, depth, step + 0.2), mat, [Pose((cx - w / 2, y, z))])
            for i, (w, z) in enumerate(poses)]


def twine(name, x0, z0, x1, z1, y, r=0.9, mat="pine"):
    dx, dz = x1 - x0, z1 - z0
    return Component(name, "cyl", (r, math.hypot(dx, dz)), mat,
                     [Pose((x0, y, z0), (0, math.degrees(math.atan2(dx, dz)), 0))])


def dots_in_triangle(cx, z0, half_w, height, n_rows=4, margin=18.0):
    """Star positions (x, z) filling a triangle with apex up."""
    pts = []
    for i in range(n_rows):
        z = z0 + margin + (height - 2.6 * margin) * i / max(n_rows - 1, 1)
        w = half_w * (1 - (z - z0) / height) - margin
        k = max(1, int(2 * w / 34))
        for j in range(k + 1):
            pts.append((cx - w + 2 * w * j / max(k, 1) if k else cx, z))
    return pts


def centre_pose(w, h, x, y, z, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return Pose((x - (c * w / 2 - s * h / 2), y - (s * w / 2 + c * h / 2), z), (0, 0, a))


def ring_hole(cx, cy, r):
    return Point(cx, cy).buffer(r, quad_segs=24)
