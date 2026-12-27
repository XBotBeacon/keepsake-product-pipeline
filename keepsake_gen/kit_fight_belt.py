"""Advanced flat-pack kit: championship fight belt on a slotted walnut stand.

Concept: 09_Ideabook/concepts/round5/32-fight-belt.png (round5/PROMPT.md concept #32).
Generic design: no real organisation's belt (UFC, WBC, WBA, IBF, WWE...) is copied.

Construction
  * Centre plate: 3 layers (walnut 6.4 backer, birch 3 trim, gold mirror acrylic 3 engraved
    with a laurel wreath, two traced fists, stars and the title). Held together by brass Chicago
    screws (the same fastener real belts use): the 4 at the strap level also clamp the strap
    ends behind the plate.
  * Strap: ONE flat walnut 3.2 living-hinge band per side (same file, qty 2; the left one is
    the right one turned upside down). Rigid zones alternate with living-hinge zones, so the
    band drapes into a horseshoe of flat "segments" with flexible joints. Walnut pads with
    engraved stitching are glued onto the rigid zones; 4 layered side plates (walnut / birch /
    gold, engraved star) are riveted on with 2 Chicago screws each.
  * Stand: two LOW slotted walnut cradles just outside the centre plate, behind its face and
    below the strap centre line, joined at the back by a stretcher with keyed through-tenons
    (knock-down tusk joint). The strap drops into the cradle slots; the belt curves back in a
    deep horseshoe (three 30-degree bends per side) like the concept.
FIX 2026-10-29 (audit 1, kit #36): traced fists, deeper curve, 32 -> 16 Chicago screws,
maple -> birch, no wax fill. Previous version: _replaced/kit_fight_belt_pre_fix.py.
The 3D model shows the flat strap bent in place with render-only bands (like music-box-kit).

World: x to the right, -Y faces the camera, z up, table at z = 0.

Blender post-step (after blender_build.py has built the model): the shared gold_mirror
material reflects the pale studio backdrop and renders cream. This swaps a richer polished
gold onto the gold acrylic parts only, re-renders the preview, saves and re-exports the GLB:
  blender -b --factory-startup --python kit_fight_belt.py -- --samples 64
"""
import math
import os
import sys

SLUG = "fight-belt"


def _blender_gold():
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    gold = BB.plain("gold_polished", (0.80, 0.42, 0.05), rough=0.28, metal=1.0)
    gold.diffuse_color = (0.85, 0.55, 0.15, 1)
    walnut = BB.wood("walnut_dark", (0.11, 0.055, 0.03), (0.035, 0.017, 0.01), rough=0.5)
    # FIX 2026-10-29: no wax fill (no customer finishing). The engraving is shown as it comes off
    # the laser: frosted, matte satin gold against the polished mirror gold.
    frost = BB.plain("gold_engrave_frosted", (0.42, 0.28, 0.10), rough=0.85, metal=0.0)
    frost.diffuse_color = (0.42, 0.28, 0.10, 1)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        if o.get("material", "").startswith("walnut"):
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("walnut") and "dark" not in slot.material.name:
                    slot.material = walnut
        if o.get("material") == "acrylic_gold_3":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("gold_mirror"):
                    slot.material = gold
                elif slot.material and slot.material.name.startswith("engrave_frost"):
                    slot.material = frost
            n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GOLD {SLUG}: {n} gold parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_gold()
        raise SystemExit(0)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product, trimesh2d
from products import product
from trace_art import art

TITLE_1 = "VEGAS FIGHT NIGHT —"
TITLE_2 = "CHAMPION"

tW6, tW3, tM3, tG = T("walnut_6"), T("walnut_3"), T("birch_3"), T("acrylic_gold_3")

# ------------------------------------------------------------------ sizes
ZC = 100.0                     # height of the strap centre line
STRAP_H = 80.0
HOLE_D = 5.2                   # Chicago screw barrel 5 mm
HEAD_R, HEAD_T = 5.0, 1.6      # 10 mm brass head
CW, CH = 220.0, 170.0          # centre plate (walnut backer) overall
TRIM_IN, GOLD_IN = 4.5, 8.5    # inset of birch trim / gold plate from the walnut edge
SW, SH = 64.0, 98.0            # side plate backer
S_TRIM_IN, S_GOLD_IN = 3.0, 6.0
PAD_L, PAD_H = 28.0, 74.0
PAD_SCREW_DX, PAD_SCREW_DY = 7.0, 26.0
X0 = 70.0                      # strap starts behind the centre plate at |x| = 70
X_UP = 116.0                   # inner face of the right stand cradle
HINGE_L, HINGE_ANG = 16.0, 30.0   # FIX 2026-10-29: deeper curve (was 12 mm / 20 deg)

# strap path elements (right side), measured on the strap's INNER face
# a deep horseshoe: three 30-degree bends, so the strap ends point straight back (90 deg)
ELEMS = [("L", 140.0 - X0, "S0"), ("A", HINGE_L, HINGE_ANG), ("L", 66.0, "S1"),
         ("A", HINGE_L, HINGE_ANG), ("L", 66.0, "S2"), ("A", HINGE_L, HINGE_ANG),
         ("L", 34.0, "S3")]


def build_path():
    """Walk the elements. Returns list of dicts (kind, s0, s1, p0, h0, name) with p0 the
    inner-face start point and h0 the heading (rad)."""
    x, y, h, s = X0, tW3, 0.0, 0.0
    out = []
    for e in ELEMS:
        if e[0] == "L":
            L = e[1]
            out.append(dict(kind="L", s0=s, s1=s + L, p0=(x, y), h0=h, name=e[2]))
            x, y, s = x + L * math.cos(h), y + L * math.sin(h), s + L
        else:
            L, ang = e[1], math.radians(e[2])
            r = L / ang
            out.append(dict(kind="A", s0=s, s1=s + L, p0=(x, y), h0=h, r=r, ang=ang))
            cx, cy = x - r * math.sin(h), y + r * math.cos(h)
            h += ang
            x, y, s = cx + r * math.sin(h), cy - r * math.cos(h), s + L
    return out


PATH = build_path()
STRAP_L = PATH[-1]["s1"]
SEG = {e["name"]: e for e in PATH if e["kind"] == "L"}


def at(s):
    """Inner-face point (x, y) and heading at path length s (right side)."""
    for e in PATH:
        if e["s0"] - 1e-4 <= s <= e["s1"] + 1e-4:
            d = s - e["s0"]
            x0, y0 = e["p0"]
            h = e["h0"]
            if e["kind"] == "L":
                return (x0 + d * math.cos(h), y0 + d * math.sin(h)), h
            r = e["r"]
            cx, cy = x0 - r * math.sin(h), y0 + r * math.cos(h)
            h2 = h + d / r
            return (cx + r * math.sin(h2), cy - r * math.cos(h2)), h2
    raise ValueError(s)


def s_at_x(seg, x):
    e = SEG[seg]
    return e["s0"] + (x - e["p0"][0]) / math.cos(e["h0"])


# ------------------------------------------------------------------ pose maths
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame_pose(loc, ex, ez):
    """Pose whose local X/Z axes point along ex/ez (world unit vectors); ey = ez x ex."""
    ey = cross(ez, ex)
    R = [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]]
    ry = math.asin(max(-1.0, min(1.0, -R[2][0])))
    if abs(math.cos(ry)) > 1e-6:
        rx = math.atan2(R[2][1], R[2][2])
        rz = math.atan2(R[1][0], R[0][0])
    else:
        rx, rz = math.atan2(-R[1][2], R[1][1]), 0.0
    return Pose(tuple(round(v, 4) for v in loc), tuple(round(math.degrees(a), 4) for a in (rx, ry, rz)))


def strap_frame(s, side, flip=False):
    """Frame on the strap's OUTER face at path length s. side = +1 right, -1 left.
    Local X runs along the strap (away from the centre), local Z points outward."""
    (x, y), h = at(s)
    tx, ty = math.cos(h), math.sin(h)
    ox, oy = math.sin(h), -math.cos(h)          # outward (right side)
    if side < 0:
        x, tx, ox = -x, -tx, -ox
    ex = (tx, ty, 0.0)
    ez = (ox, oy, 0.0)
    if flip:
        ex = (-ex[0], -ex[1], 0.0)
    outer = (x + ox * tW3, y + oy * tW3)
    return outer, (x, y), ex, ez


def upright_frame(ez):
    """Y-up frame for a rigid plate whose outward normal is ez (horizontal)."""
    ey = (0.0, 0.0, 1.0)
    ex = cross(ey, ez)
    return ex, ez


def local_to_world(origin, ex, ez, u, v, w=0.0):
    ey = cross(ez, ex)
    return tuple(origin[i] + ex[i] * u + ey[i] * v + ez[i] * w for i in range(3))


# ------------------------------------------------------------------ outlines
def centre_master():
    r = [(0, 85), (28, 85), (40, 77), (84, 77), (92, 69), (92, 56), (101, 56), (110, 46)]
    pts = r + [(x, -y) for x, y in reversed(r)]
    pts = pts + [(-x, y) for x, y in reversed(pts)]
    return Polygon(pts).buffer(1.5, join_style="round").buffer(-1.5, join_style="round")


def side_master():
    c = 12.0
    w, h = SW / 2, SH / 2
    return Polygon([(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h),
                    (-w, h - c), (-w, -h + c)]).buffer(1.0, join_style="round").buffer(-1.0, join_style="round")


CENTRE_SCREWS_STRAP = [(sx * 91.0, sy * 30.0) for sx in (-1, 1) for sy in (-1, 1)]   # 5/8 in
CENTRE_SCREWS_FACE = [(sx * 72.0, sy * 54.0) for sx in (-1, 1) for sy in (-1, 1)]    # 1/2 in
SIDE_SCREWS = [(-19.0, 30.0), (19.0, -30.0)]   # FIX: 2 diagonal rivets per side plate (was 4)


def holes(pts):
    return unary_union([G.circle(x, y, HOLE_D / 2, 24) for x, y in pts])


def keepout(pts, r=6.8):
    return unary_union([G.circle(x, y, r, 24) for x, y in pts])


# ------------------------------------------------------------------ engraving art
FIST_W = 46.0


def fist(facing=1):
    """Clenched fist with forearm, knuckles toward +x (facing=1), FIST_W mm wide, centred on the
    origin. Traced line art (art/fight-belt/fist.png, an original Codex drawing traced with
    trace_art.py; the drawing's knuckles point -x, so facing=1 mirrors it). FIX 2026-10-29:
    replaces the hand-built rounded-rectangle fist that read as a boomerang."""
    g = art("fight-belt/fist", width=FIST_W, cx=0.0, cy=0.0, mirror=(facing > 0))
    g = g.buffer(0.15).buffer(-0.15)
    return G.drop_small_holes(g, 1.5)


def laurel_branch(cx, cy, r, a0, a1, n, leaf=(6.5, 2.4), side=1):
    """Leaves on both sides of an arc stem from angle a0 to a1 (deg)."""
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 40)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 40))) for i in range(41)]
    stem = LineString(pts)
    out = [stem.buffer(0.55)]
    for i in range(n):
        t = (i + 0.6) / (n + 0.2)
        p = stem.interpolate(t, normalized=True)
        q = stem.interpolate(min(t + 0.01, 1.0), normalized=True)
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        sc = 1.0 - 0.35 * t
        for k in (1, -1):
            lf = G.ellipse(0, 0, leaf[0] * sc, leaf[1] * sc, res=16)
            lf = affinity.translate(lf, leaf[0] * sc * 0.9, 0)
            lf = affinity.rotate(lf, ang + k * 38, origin=(0, 0))
            out.append(affinity.translate(lf, p.x, p.y))
    tip = stem.interpolate(1.0, normalized=True)
    out.append(G.ellipse(tip.x, tip.y, 2.6, 1.4, res=12, angle=a1 + 90 * (1 if a1 > a0 else -1)))
    return unary_union(out)


def centre_art(gold):
    g = []
    g.append(gold.buffer(-3.2, join_style="mitre").difference(gold.buffer(-4.0, join_style="mitre")))
    # title
    g.append(G.text(TITLE_1, "sans_bold", 10.0, 0, -15.0, "center", 0.4, 128))
    g.append(G.text(TITLE_2, "sans_bold", 15.5, 0, -36.5, "center", 1.0, 104))
    g.append(G.line_rect(-62, -1.5, 62, -1.5, 0.8))
    # fists bumping
    fl = fist(1)                                   # knuckles meet 5 mm apart at x = 0
    g.append(affinity.translate(fl, -2.5 - fl.bounds[2], 22.0 - (fl.bounds[1] + fl.bounds[3]) / 2))
    fr = fist(-1)
    g.append(affinity.translate(fr, 2.5 - fr.bounds[0], 22.0 - (fr.bounds[1] + fr.bounds[3]) / 2))
    # stars and rays
    g.append(G.star(0, 8.0, 5.0))
    g.append(G.star(0, 52.0, 6.5))
    g.append(G.star(-15, 47.0, 2.8))
    g.append(G.star(15, 47.0, 2.8))
    g.append(G.star(0, -51.0, 5.0))
    for k in range(9):
        a = math.radians(40 + k * 12.5)
        if abs(k - 4) < 1:
            continue
        r0, r1 = 47.0, 60.0
        g.append(G.line_rect(r0 * math.cos(a), 20 + r0 * math.sin(a) * 0.8,
                             r1 * math.cos(a), 20 + r1 * math.sin(a) * 0.8, 0.7))
    # laurel: upper branches around the fists, lower branches under the title
    for sd in (-1, 1):
        a0, a1 = (182, 128) if sd < 0 else (-2, 52)
        g.append(laurel_branch(0, 4, 72, a0, a1, 7, side=sd))
        b0, b1 = (262, 214) if sd < 0 else (278, 326)
        g.append(laurel_branch(0, 30, 92, b0, b1, 5, leaf=(5.5, 2.1), side=sd))
    art = unary_union(g)
    return art.difference(keepout(CENTRE_SCREWS_STRAP + CENTRE_SCREWS_FACE)).intersection(
        gold.buffer(-0.6))


def side_art(gold):
    g = [gold.buffer(-2.6, join_style="mitre").difference(gold.buffer(-3.4, join_style="mitre"))]
    g.append(G.star(0, 0, 21.0, 3.6, n=4))
    g.append(G.star(0, 0, 9.0, 2.6, n=4, rot=45))
    inner = gold.buffer(-6.0)
    for k in range(16):
        a = math.radians(k * 22.5 + 11.25)
        g.append(G.line_rect(14 * math.cos(a), 14 * math.sin(a), 40 * math.cos(a), 40 * math.sin(a), 0.6)
                 .intersection(inner))
    return unary_union(g).difference(keepout(SIDE_SCREWS))


def stitches(w, h, inset=3.2, dash=3.0, gap=2.0, wid=0.7):
    """Dashed 'saddle stitch' rectangle centred on the origin."""
    x0, y0, x1, y1 = -w / 2 + inset, -h / 2 + inset, w / 2 - inset, h / 2 - inset
    ring = LineString([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
    out, s = [], 0.0
    while s + dash <= ring.length:
        seg = [ring.interpolate(s + d) for d in (0.0, dash)]
        out.append(LineString([(p.x, p.y) for p in seg]).buffer(wid / 2, cap_style="round"))
        s += dash + gap
    return unary_union(out)


# ------------------------------------------------------------------ strap (flat part)
def strap_layout():
    """Hinge zones, pad stations and side-plate stations along the strap (path length s)."""
    hinges = [(e["s0"], e["s1"]) for e in PATH if e["kind"] == "A"]
    s0_pad = s_at_x("S0", 111.0) + PAD_L / 2        # pad covers x 111..139 on S0
    s3_pad = (SEG["S3"]["s0"] + SEG["S3"]["s1"]) / 2
    pads = [("S0", s0_pad, False), ("S3", s3_pad, False)]
    plates = [("S1", (SEG["S1"]["s0"] + SEG["S1"]["s1"]) / 2), ("S2", (SEG["S2"]["s0"] + SEG["S2"]["s1"]) / 2)]
    return hinges, pads, plates


HINGES, PADS, PLATES = strap_layout()


def strap_shape():
    shp = G.rect(STRAP_L, STRAP_H, 0, -STRAP_H / 2)
    slots = []
    for a, b in HINGES:
        slots.append(G.living_hinge(a + 1.3, -STRAP_H / 2, (b - a) - 2.6, STRAP_H,
                                    slot_len=22.0, gap=3.0, pitch=2.6))
    pts = []
    for x, y in CENTRE_SCREWS_STRAP:
        if x > 0:
            pts.append((x - X0, y))
    for _, sc in PLATES:
        pts += [(sc + x, y) for x, y in SIDE_SCREWS]
    return shp.difference(unary_union(slots + [holes(pts)]))


class BeltProduct(Product):
    """Adds render-only bands that show the flat living-hinge straps bent in place."""
    strap = None

    def to_json(self):
        data = super().to_json()
        sk = self.strap
        cuts = [0.0]
        for e in PATH:
            if e["kind"] == "L":
                cuts.append(e["s1"])
            else:
                n = max(2, int(round((e["s1"] - e["s0"]) / 2.6)))
                cuts += [e["s0"] + (e["s1"] - e["s0"]) * (i + 1) / n for i in range(n)]
        cuts = sorted(set(round(c, 6) for c in cuts))
        bands = []
        for side in (1, -1):
            for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
                piece = sk.shape.intersection(box(a, -STRAP_H, b, STRAP_H))
                piece = affinity.translate(piece, -a, 0)
                pa, _ = at(a)
                pb, _ = at(b)
                dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                L = math.hypot(dx, dy)
                tx, ty = dx / L, dy / L
                ox, oy = ty, -tx
                x0 = pa[0]
                if side < 0:
                    x0, tx, ox = -x0, -tx, -ox
                pose = frame_pose((x0, pa[1], ZC), (tx, ty, 0.0), (ox, oy, 0.0))
                bands.append({
                    "name": f"strap_band_{'R' if side > 0 else 'L'}{i + 1:02d}", "material": sk.material,
                    "render": MATERIALS[sk.material]["render"], "t": sk.t,
                    "shape": trimesh2d(piece), "engrave": None, "engrave_face": "top", "photo": None,
                    "engrave_left": None, "engrave_render": None, "engrave_right": None,
                    "engrave_upper": None, "grooves": None, "poses": [pose.as_dict()],
                })
        data["parts"] += bands
        return data


# ------------------------------------------------------------------ stand
def stand_parts():
    """Two LOW cradles (YZ plane) just outside the centre plate, behind its front face and
    below the strap's centre line. The strap (+ pad) drops into a shallow slot in each
    cradle top; a keyed stretcher at the back joins the cradles."""
    slot_w = 2 * tW3 + 0.3
    y_c = 0.0                                 # strap + pad centre at the front run
    u0, u1 = -10.0, 150.0                     # front edge stays behind the gold face (y = -12.6)
    top = ZC - STRAP_H / 2 + 16.0             # 16 mm deep slot; strap bottom rests at ZC - 40
    back_h = 34.0
    ym = 112.0
    z_mid = 22.0
    mort = (20.0 + SLOT_CLEARANCE, tW6 + SLOT_CLEARANCE)
    up = Polygon([(u0, 0), (u1, 0), (u1, back_h), (u0 + 40, top), (u0, top)])
    up = up.buffer(4.0, join_style="round").buffer(-4.0, join_style="round")
    up = up.intersection(G.rect(u1 - u0, top, u0, 0))
    feet = G.arch_top(52, 10, 20, -1, rise=5).union(G.arch_top(30, 8, ym - 52, -1, rise=4))
    win = G.rrect(34, 16, 8, 6, 30)
    slot = G.rect(slot_w, 17, y_c - slot_w / 2, top - 16)
    mortise = G.rect(mort[1], mort[0], ym - mort[1] / 2, z_mid - mort[0] / 2)
    up = up.difference(unary_union([feet, win, mortise, slot]))
    xo = X_UP + tW6
    body = G.rect(2 * X_UP, 28.0, -X_UP, z_mid - 14.0).difference(
        G.arch_top(2 * X_UP - 60.0, 6.0, -X_UP + 30.0, z_mid - 14.0 - 6.0 + 4.0, rise=4.0)
        .union(G.rect(2 * X_UP - 60.0, 3.0, -X_UP + 30.0, z_mid - 14.0 - 3.0)))
    tenons, keyholes = [], []
    for sx in (-1, 1):
        x_in = sx * X_UP
        tenons.append(G.rect(tW6 + 14.0, 20.0, x_in if sx > 0 else x_in - tW6 - 14.0, z_mid - 10.0))
        kx = xo - 0.3 if sx > 0 else -xo - 3.3
        keyholes.append(G.rect(3.6, 14.0, kx, z_mid - 7.0))
    stretcher = unary_union([body] + tenons).difference(unary_union(keyholes))
    key = Polygon([(-15, -5.5), (15, -7.5), (15, 7.5), (-15, 5.5)])
    parts = [
        Part("stand_cradle", "walnut_6", up,
             poses=[frame_pose((X_UP, 0, 0), (0, 1, 0), (1, 0, 0)),
                    frame_pose((-X_UP - tW6, 0, 0), (0, 1, 0), (1, 0, 0))],
             note="Left and right (same part). The strap beside the centre plate drops into the top slot."),
        Part("stand_stretcher", "walnut_6", stretcher,
             poses=[frame_pose((0, ym + tW6 / 2, 0), (1, 0, 0), (0, -1, 0))],
             note="Through-tenons go through the cradles' mortises; locked with the two keys."),
        Part("stand_key", "walnut_3", key,
             poses=[frame_pose((xo, ym, z_mid), (0, 1, 0), (1, 0, 0)),
                    frame_pose((-xo - tW3, ym, z_mid), (0, 1, 0), (1, 0, 0))],
             note="Tapered wedge key: push down through the hole in each tenon end until snug."),
    ]
    return parts, (u0, u1, top)


# ------------------------------------------------------------------ the kit
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave walnut 6.4, walnut 3.2 and gold mirror acrylic 3 | Ponoko | Send the `.svg` files. Laser edges are the finish: no sanding, stain, paint or glue by us. Engrave the gold acrylic on the FRONT (top) face with the masking film on, then cut. |
| Cut the birch 3 trims | Pololu (or Ponoko, to keep one shipment: see Vendor split) | Plain cut, no engraving. |
| Pack the parts + hardware bag + QR assembly card | Fabricator | Leave small parts (pads, keys) in their sheet on micro-tabs so nothing is lost. |
| Hardware: 12 x 5/8 in and 4 x 1/2 in solid-brass Chicago screws (10 mm head, 5 mm barrel), 4 felt pads, small wood glue | Hardware supplier (drop-ship) or fabricator stock | All standard catalog items, sold in 50/100 packs. Tools: a flat screwdriver. |
| Personalised title (event name / weight class / year) | Andrew -> fabricator | Edit TITLE_1 / TITLE_2 at the top of `kit_fight_belt.py`, run `python run_kits.py fight-belt`, send the one changed gold SVG. Remove this touch with an order form that fills the text and runs the generator. |
| Assembly (about 30 min) | Customer | Screw the layers together, glue the 4 pads, bend the straps by hand, drop the belt into the stand. No paint, wax or finish. |
| First article / test cut | Andrew (once) | Check the living hinge bends 30 deg in 16 mm on the real walnut 3.2 ply without cracking, the 5.2 mm screw holes, and that the 6.7 mm stand slots hold strap + pad snugly. Afterwards nothing needs Andrew's hands. |
"""


@product
def fight_belt():
    # ---- centre plate stack
    master = centre_master()
    trim = master.buffer(-TRIM_IN, join_style="mitre")
    gold = master.buffer(-GOLD_IN, join_style="mitre")
    h_all = holes(CENTRE_SCREWS_STRAP + CENTRE_SCREWS_FACE)
    cpose = lambda y: frame_pose((0, y, ZC), (1, 0, 0), (0, -1, 0))
    parts = [
        Part("centre_backer", "walnut_6", master.difference(h_all), poses=[cpose(0.0)],
             note="Back layer of the centre plate. The strap ends sit behind it."),
        Part("centre_trim", "birch_3", trim.difference(h_all), poses=[cpose(-tW6)],
             note="Birch layer: shows as a thin light outline round the gold plate."),
        Part("centre_plate_gold", "acrylic_gold_3", gold.difference(h_all), engrave=centre_art(gold),
             poses=[cpose(-tW6 - tM3)],
             note="Gold mirror acrylic, engraved on the FRONT face (film on). Laurel, fists, stars, title."),
    ]
    # ---- side plates (2 per side), on strap segments S1 and S2
    sm = side_master()
    s_trim = sm.buffer(-S_TRIM_IN, join_style="mitre")
    s_gold = sm.buffer(-S_GOLD_IN, join_style="mitre")
    sh = holes(SIDE_SCREWS)
    sp = {"b": [], "t": [], "g": []}
    comps_front, comps_back = [], []
    for side in (1, -1):
        for seg, sc in PLATES:
            outer, inner, ex_s, ez = strap_frame(sc, side)
            ex, ez = upright_frame(ez)
            for k, off in (("b", 0.0), ("t", tW6), ("g", tW6 + tM3)):
                loc = (outer[0] + ez[0] * off, outer[1] + ez[1] * off, ZC)
                sp[k].append(frame_pose(loc, ex, ez))
            for x, y in SIDE_SCREWS:
                front = local_to_world((outer[0], outer[1], ZC), ex, ez, x, y, tW6 + tM3 + tG)
                back = local_to_world((inner[0], inner[1], ZC), ex, ez, x, y, 0.0)
                comps_front.append(frame_pose(front, ex, ez))
                comps_back.append(frame_pose(back, ex, (-ez[0], -ez[1], 0.0)))
    parts += [
        Part("side_backer", "walnut_6", sm.difference(sh), poses=sp["b"],
             note="4 side plates (2 each side) sit on the strap's rigid zones next to the hinges."),
        Part("side_trim", "birch_3", s_trim.difference(sh), poses=sp["t"]),
        Part("side_plate_gold", "acrylic_gold_3", s_gold.difference(sh), engrave=side_art(s_gold),
             poses=sp["g"], note="Gold mirror acrylic, engraved 4-point star on the FRONT face."),
    ]
    # ---- centre screws
    for x, y in CENTRE_SCREWS_STRAP + CENTRE_SCREWS_FACE:
        comps_front.append(frame_pose((x, -tW6 - tM3 - tG, ZC + y), (1, 0, 0), (0, -1, 0)))
        back_y = tW3 if (x, y) in CENTRE_SCREWS_STRAP else 0.0
        comps_back.append(frame_pose((x, back_y, ZC + y), (1, 0, 0), (0, 1, 0)))
    # ---- pads
    pad_shape = G.rect(PAD_L, PAD_H, -PAD_L / 2, -PAD_H / 2)     # FIX: glued on, no rivets
    pad_eng = stitches(PAD_L, PAD_H)
    pad_eng = pad_eng.union(G.line_rect(-PAD_L / 2 + 6.5, -PAD_H / 2 + 7, -PAD_L / 2 + 6.5, PAD_H / 2 - 7, 0.6))
    pad_poses = []
    for side in (1, -1):
        for seg, sc, flip in PADS:
            outer, inner, ex, ez = strap_frame(sc, side, flip)
            pad_poses.append(frame_pose((outer[0], outer[1], ZC), ex, ez))
    parts.append(Part("strap_pad", "walnut_3", pad_shape, engrave=pad_eng, poses=pad_poses,
                      note="Leather-look pads with engraved stitching on the strap's rigid zones."))
    # ---- strap
    strap = Part("strap_living_hinge", "walnut_3", strap_shape(), poses=[], count=2,
                 note=("Living-hinge strap, left and right (same part; the left one is turned upside "
                       "down). Bend only at the slotted zones. Test-cut once."))
    parts.append(strap)
    # ---- stand
    st_parts, (u0, u1, top) = stand_parts()
    parts += st_parts

    comps = [
        Component("chicago_screw_head", "cyl", (HEAD_R, HEAD_T), "brass", comps_front,
                  note="Brass Chicago screw, front (male) head"),
        Component("chicago_screw_back", "cyl", (HEAD_R, HEAD_T), "brass", comps_back,
                  note="Brass Chicago screw, back (female) barrel head"),
    ]

    width = 2 * max(at(s)[0][0] for s in [i * 0.5 for i in range(int(STRAP_L * 2))]) + 2 * (tW3 + tW6 + tM3 + tG)
    depth = (u1 - u0)
    height = ZC + CH / 2
    pieces = sum(p.qty for p in parts)
    summary = (f"Desk display of a championship belt, about {width:.0f} x {depth:.0f} mm footprint and "
               f"{height:.0f} mm tall. Layered {CW:.0f} x {CH:.0f} mm centre plate (gold mirror acrylic over "
               f"birch and walnut) engraved with a laurel wreath, two bumping fists and \"{TITLE_1} {TITLE_2}\"; "
               f"four layered side plates; a walnut living-hinge strap that bends into a horseshoe of flat "
               f"leather-look segments; brass Chicago-screw rivets; a slotted walnut stand. "
               f"{len(parts)} distinct parts, {pieces} pieces, no glue.")
    prod = BeltProduct(
        "fight-belt", "Fight Night Championship Belt Display", 139, "award", summary, parts, comps,
        camera="front_3q", priority=1,
        hardware=[
            "12 x solid-brass Chicago screws 5/8 in (15.9 mm), 10 mm head, 5 mm barrel: centre-plate corners "
            "at strap level (4) and side plates (8, two diagonal per plate) - each goes through gold + birch + "
            "walnut 6.4 + strap",
            "4 x solid-brass Chicago screws 1/2 in (12.7 mm), same head/barrel: upper and lower centre-plate studs "
            "(gold + birch + walnut 6.4)",
            "Wood glue (Titebond II), small bottle: the 4 strap pads",
            "4 x 10 mm self-adhesive felt pads under the stand feet",
        ],
        assembly=[
            "Peel the masking film from the gold acrylic parts (front and back). Lay out the parts: the large "
            "centre plate (walnut, birch, gold), 4 small side plates (walnut, birch, gold each), the two long "
            "slotted straps, 4 stitched pads and the stand (2 cradles, stretcher, 2 keys).",
            "Stand: push the stretcher's end tenons through the rectangular holes in the two cradles (tall "
            "slotted ends facing forward). Drop a tapered key down through the hole in each tenon end, thin end "
            "first, and press it snug. Stick the felt pads under the four feet.",
            "Centre plate: stack walnut, birch, then gold (engraving facing you) so the holes line up. Push the "
            "four 1/2 in Chicago screws through the upper and lower holes from the front and screw the backs on.",
            "Lay the two straps on the table, slotted zones flat. Put the plain end of each strap (the end with "
            "two holes) behind the centre plate, one left and one right, so the holes line up with the four "
            "middle holes of the plate. Fix each with two 5/8 in Chicago screws from the front.",
            "Side plates: stack walnut, birch and gold (engraving out) on the first two long rigid zones of each "
            "strap, after the first and second slotted zone, so the two diagonal holes line up with the strap. "
            "Fix each with two 5/8 in Chicago screws from the front.",
            "Pads: glue a stitched pad onto the two remaining rigid zones of each strap (thin film of wood glue, "
            "stitching out): the zone next to the centre plate and the short end zone. Clamp or weight 30 min.",
            "Gently bend each strap backwards at the three slotted zones (about 30 degrees each) so the belt "
            "forms a deep horseshoe. Bend slowly; the slotted zones flex, the rest stays flat.",
            "Lower the belt into the stand from above: the padded strap zone just beside the centre plate "
            "drops into the slot on top of each cradle. Square the belt up so the centre plate faces forward "
            "and both sides arc back evenly.",
        ],
        sample_text=f"{TITLE_1} {TITLE_2}",
        personalization=("Centre plate title: line 1 up to ~20 characters (event name), line 2 up to ~10 "
                         "characters (CHAMPION, weight class or year). Optional: name or year on the side plates."),
        process_notes=(
            "FIX 2026-10-29 (audit 1, kit #36): the fists are now traced line art (art/fight-belt/fist.png, an "
            "original Codex drawing traced with trace_art.py, mirrored for the left fist) instead of the "
            "boomerang-shaped primitives; the strap curves deeper (three 30-degree bends in 16 mm hinge zones "
            "instead of 20 degrees in 12 mm, so the ends point straight back like the concept's horseshoe); "
            "Chicago screws cut from 32 to 16 (side plates 2 diagonal rivets each instead of 4, the strap pads "
            "are glued instead of riveted); maple trims -> Baltic birch; the optional wax fill of the engraving "
            "is dropped (no customer finishing). Previous version: _replaced/kit_fight_belt_pre_fix.py.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $439). "
            "Price (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates): old "
            "$139 at about $227 unit cost incl. $17 screws/felt/wax/box (-63 % margin). New about $209 incl. $11 "
            "hardware/box (16 screws). Most of the cost is cut length (2 living-hinge straps about $43, 6.4 mm "
            "walnut outlines) and the centre-plate engraving (about $36). 50 % margin (incl. the 2.9 % card fee) would need $439; the price "
            "stays $139 (50 % would be about 3x). FLAG for Andrew: get a real Ponoko quote (the walnut cut rate is an "
            "estimate), or plan a LITE SKU (single-layer plates, straight strap, fewer parts) for a ~$149 slot.\n\n"
            "Vendor split. Ponoko: walnut 6.4 (centre and side backers, stand), walnut 3.2 (straps, pads, keys) "
            "and the gold mirror acrylic plates (a Ponoko stock colour; the kit's only acrylic colour) - Pololu "
            "has no walnut or coloured acrylic. Pololu: the Baltic birch 3 mm trims only (Pololu stock). Because "
            "that is just 5 small plain-cut parts, the simpler route is to have Ponoko cut the birch too (Ponoko "
            "stocks birch) and ship one box; the Pololu split is only worth it when Pololu batches other kits.\n\n"
            "Local niche: Las Vegas hosts fight events most weekends (major arena cards, regional MMA and boxing "
            "promotions, amateur Golden Gloves, gym smokers and fight-night parties). A personalised belt for a "
            "gym's in-house champion, a fight-night party winner or a fantasy-league champion is a natural "
            "local seller, and Pololu (Las Vegas) can cut it in town. Keep the design GENERIC: no UFC, WBC, WBA, "
            "IBF, WBO, WWE or other organisation's belt layout, logo, colours or name; do not engrave customer "
            "requests that copy one.\n\n"
            f"Sheets (305 x 508 mm): every part fits; the longest is the strap ({STRAP_L:.0f} x {STRAP_H:.0f} mm) "
            f"and the stand cradle ({u1 - u0:.0f} x {top:.0f} mm). Estimated use: 1 walnut 6.4 sheet (centre "
            "backer, 4 side backers, 2 cradles, stretcher), 1 walnut 3.2 sheet (2 straps, 4 pads, 2 keys), birch 3 (trims, half a sheet "
            "or an offcut), 1 gold mirror acrylic sheet (centre + 4 side plates). 4 sheets in total.\n\n"
            "Living hinge: slot pitch 2.6 mm (2.3 mm webs), 22 mm slots with 3 mm bridges, three 16 mm zones per "
            "strap, each bent 30 degrees (about R31 inside); the same pattern bends R24 on the music-box-kit lid. "
            "Test-cut one strap before the first order; if it cracks, lengthen the hinge zones (change HINGE_L).\n\n"
            "Engraving: gold mirror acrylic is engraved on the top (front) face, which frosts the gold to a matte "
            "pale gold (it is not mirrored, so the generator's mirrored-back bug does not apply). There is no "
            "fill (no paint or wax by the customer or Andrew): the engraving reads as matte satin gold against "
            "the polished mirror gold, and the preview shows it that way (darker than the concept's paint-filled "
            "look). The preview also uses a slug-specific Blender post-step "
            "(run kit_fight_belt.py in Blender after blender_build.py) for polished gold and darker walnut.\n\n"
            "Differences from the concept: the strap segments are rigid zones of one living-hinge band with "
            "brass Chicago-screw rivets rather than separate blocks on pins; the stand's round dowel is a flat "
            "walnut stretcher with keyed tenons, set low at the back so it is hidden; the belt is held only by the "
            "two front cradle slots (16 mm deep, snug on strap + pad), so check on the test build that it sits "
            "upright; the belt's back is open (no buckle).\n" + FULFILMENT),
    )
    prod.strap = strap
    return prod
