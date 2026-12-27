"""Advanced flat-pack kit: science-fair atom trophy.

Concept: 09_Ideabook/concepts/round6/43-science-atom.png (round6/PROMPT.md concept #43).

Three intersecting elliptical orbit rings (blue 2 x 3 mm laminated, blue 3 mm, clear 3 mm acrylic)
slot together around a layered birch "nucleus", standing on a two-tier finger-jointed walnut
base with an engraved beaker and the plate STEM EXPO — GRAND PRIZE 2026.

Ring geometry (the tricky part)
-------------------------------
The three ring planes are mutually perpendicular: they are the three coordinate planes of a
frame e1, e2, e3 whose body diagonal D = (e1 + e2 + e3)/sqrt(3) is the common axis. The rings
are identical ellipses (semi-axes A x B) rotated 120 degrees about D, so seen along D their
major axes sit at 60 degree intervals: the classic atom symbol. Each ring's major axis is
perpendicular to D; that makes every ring cross both neighbours on its 45-degree diagonals,
where all three rings have exactly the same radius, so every crossing is band-on-band.

Ring A (2 x 3 mm blue, laminated) stands vertically, major axis upright, its foot tab through both base
tiers. Ring C (clear) crosses A with a half-depth slot pair at each of its two crossings: the
pair is cut "outer" on one crossing and "inner" on the opposite one, so A and C slide together
in one straight move along their shared line. Three closed rings can never all be half-lapped
(each pair needs its own sliding direction), so ring B (blue 3 mm) is cut into two identical
halves along its crossing line with A. Each half half-laps into C and its two end tabs press
into mortises in A from either side. The nucleus (12 stacked birch discs on a 3 x 60 mm pin)
is glued on a clear hub carried by two clear spokes of ring C.

World: X right, Y back (front faces -Y), Z up, mm. Base bottom at z = 0.

Run inside Blender (after blender_build.py has built the model) to give the blue acrylic
parts their blue tint, re-render and re-export the GLB:
  blender -b --factory-startup --python kit_science_atom.py -- --samples 64
"""
import math
import os
import sys

SLUG = "science-atom"


# ------------------------------------------------------------------ Blender post-step
def _blender_tint():
    """blender_build.py has no blue acrylic, so the blue parts are built with the clear
    acrylic material. This swaps in a blue-tinted transmissive acrylic on every object
    whose material key is acrylic_blue_3, re-renders, saves and re-exports
    the GLB. (Copied from kit_fishing_trophy.py.)"""
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import blender_build as BB   # parses --samples / --res after "--"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    blue = BB.plain("acrylic_blue", (0.06, 0.38, 0.92), rough=0.04, trans=0.92)
    blue.diffuse_color = (0.10, 0.40, 0.90, 1)
    deep = BB.plain("acrylic_blue_deep", (0.02, 0.10, 0.75), rough=0.04, trans=0.80)
    deep.diffuse_color = (0.03, 0.12, 0.70, 1)
    tints = {"acrylic_blue_3": blue}   # one Ponoko blue (audit fix 2026-10-29); ring A = 2 laminated layers
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        m = tints.get(o.get("material"))
        if m is None:
            continue
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("acrylic_clear"):
                slot.material = m
        n += 1
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"TINTED {SLUG}: {n} blue parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_tint()
        raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from builders import T  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# Blue-tinted cast acrylic does not exist in the shared library: add it here (definition
# copied from kit_fishing_trophy.py). render key reuses "acrylic_clear"; the Blender
# post-step above tints it blue.
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label='Cast acrylic, transparent blue 3 mm (1/8"), e.g. Plexiglas/Acrylite 2069 or 2424 blue',
    render="acrylic_clear", laser=True))
# AUDIT FIX 2026-10-29: no 6 mm colour sheet exists, so ring A is two laminated 3 mm blue layers
# (same blue as ring B: one Ponoko colour); maple -> birch; the plate is gold mirror acrylic.

ENGRAVING = "STEM EXPO — GRAND PRIZE 2026"
SC = SLOT_CLEARANCE
tW = T("walnut_6")          # 6.4
tRA = 2 * T("acrylic_blue_3")   # ring A, 2 x 3.0 laminated
tRB = T("acrylic_blue_3")   # ring B halves, 3.0
tRC = T("acrylic_clear_3")  # ring C, 3.0
tM = T("birch_6")           # nucleus layers, 6.0

# ---- rings
RA, RB = 130.0, 90.0        # outer semi-axes (major along the ring's view-perpendicular axis)
BAND = 18.0                 # band width at the major / minor ends
FOOT_W, FOOT_PAD = 44.0, 12.0
TAB_W = 30.0                # ring A tab width (along Y)
HUB_R, SPOKE_W = 16.0, 10.0
B_TAB_GAP = 0.2             # gap between the two B tabs meeting inside A's mortise

# ---- base (finger-jointed walnut boxes)
PLINTH = (254.0, 142.0)
LOWER = (240.0, 128.0, 44.0)   # L, W, H (H includes the top panel)
UPPER = (150.0, 90.0, 42.0)
Z_LOWER = tW
Z_UPPER = Z_LOWER + LOWER[2]
Z_TOP = Z_UPPER + UPPER[2]
TAB_LEN = UPPER[2] + tW - 0.4  # through the upper top and into the lower top (0.4 short of flush)

# ---- nucleus (stepped sphere of 6 mm birch discs on both faces of the clear hub)
NUC_R = 40.0
NUC_LAYERS = 6


# ------------------------------------------------------------------ vector helpers
def v_add(a, b): return tuple(x + y for x, y in zip(a, b))
def v_sub(a, b): return tuple(x - y for x, y in zip(a, b))
def v_mul(a, s): return tuple(x * s for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a))
    return tuple(x / n for x in a)


def euler_xyz(U, V, N):
    """Blender XYZ euler (degrees) of the rotation whose columns are U, V, N."""
    R = [[U[0], V[0], N[0]], [U[1], V[1], N[1]], [U[2], V[2], N[2]]]
    if abs(R[2][0]) < 0.99999:
        b = -math.asin(R[2][0])
        a = math.atan2(R[2][1], R[2][2])
        c = math.atan2(R[1][0], R[0][0])
    else:                                   # gimbal: c = 0
        c = 0.0
        b = math.pi / 2 if R[2][0] < 0 else -math.pi / 2
        a = math.atan2(-R[1][2], R[1][1])
    # self-check: rebuild and compare
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    Rb = [[cb * cc, sa * sb * cc - ca * sc, ca * sb * cc + sa * sc],
          [cb * sc, sa * sb * sc + ca * cc, ca * sb * sc - sa * cc],
          [-sb, sa * cb, ca * cb]]
    err = max(abs(Rb[i][j] - R[i][j]) for i in range(3) for j in range(3))
    assert err < 1e-6, f"euler decomposition failed ({err})"
    return tuple(math.degrees(x) for x in (a, b, c))


def frame_pose(U, V, origin, t, centred=True):
    """Pose mapping local (x, y) onto origin + x U + y V, thickness along N = U x V.
    centred=True puts the sheet's mid-plane on the plane through origin."""
    N = cross(U, V)
    loc = v_sub(origin, v_mul(N, t / 2)) if centred else origin
    return Pose(loc, euler_xyz(U, V, N))


def axis_pose(start, direction):
    """Pose for a 'cyl' component (built along local +Z) starting at `start`."""
    N = unit(direction)
    helper = (1.0, 0.0, 0.0) if abs(N[0]) < 0.9 else (0.0, 1.0, 0.0)
    U = unit(cross(helper, N))
    V = cross(N, U)
    return Pose(start, euler_xyz(U, V, N))


def ell_r(a, b, ux, uy):
    """Radius of an (a, b) ellipse along the unit local direction (ux, uy)."""
    return a * b / math.sqrt((b * ux) ** 2 + (a * uy) ** 2)


def strip(d2, r0, r1, half_w):
    """Closed strip along local unit direction d2 from radius r0 to r1, half-width half_w."""
    return LineString([(d2[0] * r0, d2[1] * r0), (d2[0] * r1, d2[1] * r1)]).buffer(half_w, cap_style="flat")


# ------------------------------------------------------------------ the atom frame
S3, S2 = math.sqrt(3.0), math.sqrt(2.0)
E1 = (0.0, -1 / S2, -1 / S2)    # A/C crossing line (front-lower)
E2 = (0.0, -1 / S2, 1 / S2)     # A/B crossing line (front-upper)
E3 = (-1.0, 0.0, 0.0)           # B/C crossing line (left)
AXIS = unit(v_add(v_add(E1, E2), E3))   # common axis, horizontal, points front-left at the camera
CENTRE = (0.0, 0.0, Z_TOP + RA)

# ring frames: U = major axis (perpendicular to AXIS), V = minor axis
RING = {
    "A": dict(U=unit(v_sub(E2, E1)), V=unit(v_add(E1, E2)), lines=(E1, E2)),   # plane (e1, e2): vertical YZ, U = +Z
    "B": dict(U=unit(v_sub(E2, E3)), V=unit(v_add(E2, E3)), lines=(E2, E3)),   # plane (e2, e3)
    "C": dict(U=unit(v_sub(E3, E1)), V=unit(v_add(E3, E1)), lines=(E3, E1)),   # plane (e3, e1)
}
THICK = {"A": tRA, "B": tRB, "C": tRC}


def local(ring, d):
    f = RING[ring]
    x, y = dot(d, f["U"]), dot(d, f["V"])
    n = math.hypot(x, y)
    return (x / n, y / n)


def band_at(d2):
    return ell_r(RA - BAND, RB - BAND, *d2), ell_r(RA, RB, *d2)


def ring_outline():
    return G.ellipse(0, 0, RA, RB, res=96).difference(G.ellipse(0, 0, RA - BAND, RB - BAND, res=96))


def half_lap(ring, d, other, outer):
    """Notch in `ring` at the crossing along 3D direction d with ring `other`.
    outer=True: cut from the outer edge to mid-band (this ring keeps the inner half)."""
    d2 = local(ring, d)
    r_in, r_out = band_at(d2)
    mid = (r_in + r_out) / 2
    hw = (THICK[other] + SC) / 2
    return strip(d2, mid, r_out + 8, hw) if outer else strip(d2, r_in - 8, mid, hw)


def mortise_span(d2):
    r_in, r_out = band_at(d2)
    return r_in + 3.6, r_out - 3.6


# ------------------------------------------------------------------ ring parts
def ring_a():
    """Ring A: whole, stands in the base. Notches for C at +-e1, mortises for B at +-e2,
    foot pad + tab at the bottom of its (vertical) major axis."""
    g = ring_outline()
    # foot (local -x is world down because U = +Z)
    pad = G.rect(FOOT_PAD, FOOT_W, -RA, -FOOT_W / 2)
    g = unary_union([g, pad])
    g = g.buffer(3, quad_segs=8).buffer(-3, quad_segs=8)          # soften pad corners into the arc
    g = g.union(G.ellipse(0, 0, RA, RB, res=96).difference(G.ellipse(0, 0, RA - BAND, RB - BAND, res=96)))
    tab = G.rect(TAB_LEN + 1.0, TAB_W, -RA - TAB_LEN, -TAB_W / 2)
    g = unary_union([g, tab])
    cuts = [half_lap("A", E1, "C", outer=True), half_lap("A", v_mul(E1, -1), "C", outer=False)]
    for d in (E2, v_mul(E2, -1)):
        d2 = local("A", d)
        r0, r1 = mortise_span(d2)
        cuts.append(strip(d2, r0, r1, (tRB + SC) / 2))
    return g.difference(unary_union(cuts))


def ring_b_half():
    """One half of ring B (the half on the +e3 side of ring A). Two identical halves:
    the second is the same part flipped over. Half-lap into C at +e3, end tabs into A."""
    g = ring_outline()
    e2l, e3l = local("B", E2), local("B", E3)
    # keep the side with e3-coordinate >= tA/2 (ring A's face)
    big = 400.0
    side = Polygon([(e2l[0] * -big, e2l[1] * -big), (e2l[0] * big, e2l[1] * big),
                    (e2l[0] * big + e3l[0] * big, e2l[1] * big + e3l[1] * big),
                    (e2l[0] * -big + e3l[0] * big, e2l[1] * -big + e3l[1] * big)])
    side = affinity.translate(side, e3l[0] * tRA / 2, e3l[1] * tRA / 2)
    g = g.intersection(side)
    tabs = []
    for s in (1, -1):
        d2 = (e2l[0] * s, e2l[1] * s)
        r0, r1 = mortise_span(d2)
        r0, r1 = r0 + SC / 2, r1 - SC / 2
        lo, hi = B_TAB_GAP / 2, tRA / 2 + 0.5     # from near A's mid-plane out past A's face
        mid = (lo + hi) / 2
        st = strip(d2, r0, r1, (hi - lo) / 2)
        tabs.append(affinity.translate(st, e3l[0] * mid, e3l[1] * mid))
    g = unary_union([g] + tabs)
    g = g.difference(half_lap("B", E3, "C", outer=False))
    return g


def ring_c():
    """Ring C: whole, clear. Half-laps with A at +-e1 (opposite sense to A), outer notches for
    the B halves at +-e3, plus a hub on two spokes (minor axis) that carries the nucleus."""
    g = ring_outline()
    hub = unary_union([G.circle(0, 0, HUB_R, 48),
                       G.rect(SPOKE_W, 2 * (RB - BAND) + 6, -SPOKE_W / 2, -(RB - BAND) - 3)])
    hub = hub.buffer(2.5, quad_segs=8).buffer(-2.5, quad_segs=8)
    g = unary_union([g, hub])
    g = g.buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)       # fillet spoke roots
    cuts = [half_lap("C", E1, "A", outer=False), half_lap("C", v_mul(E1, -1), "A", outer=True),
            half_lap("C", E3, "B", outer=True), half_lap("C", v_mul(E3, -1), "B", outer=True),
            G.circle(0, 0, 1.55, 24)]
    return g.difference(unary_union(cuts))


def ring_pose(name, flip_e3=False):
    f = RING[name]
    U, V = f["U"], f["V"]
    if flip_e3:   # mirror across ring A's plane (e3 -> -e3): the second B half
        U = (-U[0], U[1], U[2])
        V = (-V[0], V[1], V[2])
    return frame_pose(U, V, CENTRE, THICK[name])


# ------------------------------------------------------------------ nucleus
def nucleus_parts():
    """Five birch disc sizes, two of each (one stack each side of the clear hub)."""
    f = RING["C"]
    N = cross(f["U"], f["V"])
    parts = []
    for k in range(1, NUC_LAYERS + 1):
        z_mid = tRC / 2 + tM * (k - 0.5)
        r = math.sqrt(max(NUC_R ** 2 - z_mid ** 2, 0.0))
        r = max(r, 8.0)
        disc = G.circle(0, 0, r, 72)
        cap = k == NUC_LAYERS
        if not cap:
            disc = disc.difference(G.circle(0, 0, 1.55, 24))
        z0 = tRC / 2 + tM * (k - 1)
        poses = []
        for s in (1, -1):
            if s > 0:
                o = v_add(CENTRE, v_mul(N, z0))
                poses.append(frame_pose(f["U"], f["V"], o, tM, centred=False))
            else:   # mirrored stack on the back face: flip the disc over (U -> -U)
                o = v_add(CENTRE, v_mul(N, -z0))
                poses.append(frame_pose(v_mul(f["U"], -1), f["V"], o, tM, centred=False))
        parts.append(Part(f"nucleus_disc_{k}", "birch_6", disc, poses=poses,
                          note=(f"Nucleus layer {k} of {NUC_LAYERS} (2 per kit, one each side of the hub). "
                                + ("Solid cap, no pin hole." if cap else "3.1 mm centre hole for the pin."))))
    pin_len = 60.0
    pin = Component("nucleus_pin", "cyl", (1.5, pin_len), "brass",
                    [axis_pose(v_sub(CENTRE, v_mul(N, pin_len / 2)), N)])
    return parts, pin


# ------------------------------------------------------------------ base
def closed_box(name, L, W, H, z0, engrave_front=None, top_holes=None, top_engrave=None,
               front_holes=None, front_note="", top_note=""):
    """Finger-jointed walnut box with a top and no bottom, centred on x/y, bottom at z0.
    Panels in their own coordinates; holes/engraving given in top-panel / front-panel coords."""
    t = tW
    ox, oy = -L / 2, -W / 2
    rank = {"top": 0, "front": 1, "back": 2, "left": 3, "right": 4}

    def own(a, b):
        return rank[a] < rank[b]

    def corner_owner(me, n1, n2):
        names = [n for n in (me, n1, n2) if n]
        return min(names, key=lambda n: rank[n]) == me

    spec = {
        "top":   (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front": (L, H, {"v0": None, "v1": "top", "u0": "left", "u1": "right"}),
        "back":  (L, H, {"v0": None, "v1": "top", "u0": "left", "u1": "right"}),
        "left":  (W, H, {"v0": None, "v1": "top", "u0": "front", "u1": "back"}),
        "right": (W, H, {"v0": None, "v1": "top", "u0": "front", "u1": "back"}),
    }
    poses = {
        "top":   Pose((ox, oy, z0 + H - t), (0, 0, 0)),
        "front": Pose((ox, oy + t, z0), (90, 0, 0)),
        "back":  Pose((ox, oy + W, z0), (90, 0, 0)),
        "left":  Pose((ox, oy, z0), (90, 0, 90)),
        "right": Pose((ox + L - t, oy, z0), (90, 0, 90)),
    }
    shapes = {}
    for pname, (A, B, nb) in spec.items():
        edges = {e: (own(pname, n) if n else None) for e, n in nb.items()}
        corners = {(cu, cv): corner_owner(pname, nb[cu], nb[cv]) for cu in ("u0", "u1") for cv in ("v0", "v1")}
        shapes[pname] = G.finger_panel(A, B, t, edges, corners)
    if top_holes is not None:
        shapes["top"] = shapes["top"].difference(top_holes)
    if front_holes is not None:
        shapes["front"] = shapes["front"].difference(front_holes)
    parts = [
        Part(f"{name}_top", "walnut_6", shapes["top"], engrave=top_engrave, poses=[poses["top"]], note=top_note),
        Part(f"{name}_front", "walnut_6", shapes["front"], engrave=engrave_front, poses=[poses["front"]],
             note=front_note),
        Part(f"{name}_back", "walnut_6", shapes["back"], poses=[poses["back"]]),
        Part(f"{name}_side", "walnut_6", shapes["left"], poses=[poses["left"], poses["right"]],
             note="2 identical ends (left and right)."),
    ]
    # left and right have the same finger pattern only if their edge ownership matches
    assert shapes["left"].equals(shapes["right"])
    return parts


def guide_frame(L, W, x0, y0, width=0.6):
    """Engraved locating line along the mid-thickness of a box's walls (hidden once glued)."""
    i = tW / 2
    o = G.rect(L - 2 * i + width, W - 2 * i + width, x0 + i - width / 2, y0 + i - width / 2)
    n = G.rect(L - 2 * i - width, W - 2 * i - width, x0 + i + width / 2, y0 + i + width / 2)
    return o.difference(n)


def beaker(cx, by, h):
    """Erlenmeyer flask with liquid and bubbles, base centre (cx, by), height h (engrave art)."""
    s = h / 30.0
    lw = 1.1 * s
    neck_w, body_w = 7.0 * s, 22.0 * s
    neck_top, shoulder = by + 28.0 * s, by + 18.0 * s
    outline = Polygon([(cx - body_w / 2, by), (cx + body_w / 2, by), (cx + neck_w / 2, shoulder),
                       (cx + neck_w / 2, neck_top), (cx - neck_w / 2, neck_top), (cx - neck_w / 2, shoulder)])
    outline = outline.buffer(1.0 * s, join_style="round").buffer(-1.0 * s, join_style="round")
    wall = outline.difference(outline.buffer(-lw, join_style="mitre"))
    rim = G.rrect(neck_w + 4 * s, 2.0 * s, 0.8 * s, cx - neck_w / 2 - 2 * s, neck_top - 0.6 * s)
    inner = outline.buffer(-lw - 1.0 * s, join_style="mitre")
    liquid = inner.intersection(box(cx - 50, by, cx + 50, by + 9.5 * s))
    # wavy surface
    wave = Polygon([(cx - 15 * s + i * 1.5 * s, by + 9.5 * s + 0.8 * s * math.sin(i * 1.3)) for i in range(21)]
                   + [(cx + 15 * s, by), (cx - 15 * s, by)]).buffer(0)
    liquid = inner.intersection(wave)
    bubbles_in = unary_union([G.circle(cx - 3.5 * s, by + 4.5 * s, 1.4 * s, 16),
                              G.circle(cx + 3.0 * s, by + 3.2 * s, 1.0 * s, 16),
                              G.circle(cx + 0.5 * s, by + 6.8 * s, 0.8 * s, 16)])
    liquid = liquid.difference(bubbles_in)
    bubbles_out = unary_union([G.ring(G.circle(cx + 1.0 * s, by + 13.5 * s, 1.5 * s, 20), G.circle(cx + 1.0 * s, by + 13.5 * s, 0.8 * s, 20)),
                               G.ring(G.circle(cx - 1.5 * s, by + 16.2 * s, 1.0 * s, 16), G.circle(cx - 1.5 * s, by + 16.2 * s, 0.45 * s, 16)),
                               G.circle(cx + 9.0 * s, by + 31.5 * s, 1.0 * s, 16),
                               G.circle(cx + 5.5 * s, by + 34.0 * s, 0.7 * s, 16)])
    ticks = unary_union([G.line_rect(cx - body_w / 2 + 4.6 * s + 0.0, by + y * s, cx - body_w / 2 + 7.6 * s, by + y * s, 0.6 * s)
                         for y in (12.5, 15.0)])
    return unary_union([wall, rim, liquid, bubbles_out, ticks])


def base_parts():
    pw, pd = PLINTH
    L1, W1, H1 = LOWER
    L2, W2, H2 = UPPER
    plinth = G.rrect(pw, pd, 3.0, -pw / 2, -pd / 2)
    slot = G.rect(tRA + SC, TAB_W + SC, -(tRA + SC) / 2, -(TAB_W + SC) / 2)     # world xy, centred

    def to_top(g, L, W):        # world xy -> top-panel local
        return affinity.translate(g, L / 2, W / 2)

    parts = [Part("base_plinth", "walnut_6", plinth,
                  engrave=guide_frame(L1, W1, -L1 / 2, -W1 / 2),
                  poses=[Pose((0.0, 0.0, 0.0), (0, 0, 0))],
                  note="Bottom slab. The engraved line is a gluing guide for the lower box walls "
                       "(hidden once glued).")]
    # lower box: top with the tab slot and the upper box's guide line; front with pin holes
    plate_w, plate_h = PLATE
    pz = H1 / 2 - 2.0
    pin_x = (L1 - plate_w) / 2 + 6.0
    front_holes = unary_union([G.circle(pin_x, pz + plate_h / 2, 0.6, 16),
                               G.circle(L1 - pin_x, pz + plate_h / 2, 0.6, 16)])
    parts += closed_box("lower_box", L1, W1, H1, Z_LOWER,
                        top_holes=to_top(slot, L1, W1),
                        top_engrave=to_top(guide_frame(L2, W2, -L2 / 2, -W2 / 2), L1, W1),
                        front_holes=front_holes,
                        front_note="Front: the name plate goes here; two 1.2 mm pilot holes for its pins.",
                        top_note="Slot takes the end of ring A's tab; the engraved line locates the upper box.")
    art = beaker(L2 / 2, 4.0, 27.0)
    parts += closed_box("upper_box", L2, W2, H2, Z_UPPER,
                        top_holes=to_top(slot, L2, W2), engrave_front=art,
                        front_note="Front with the engraved beaker.",
                        top_note="Slot for ring A's tab.")
    return parts, (pin_x, pz)


PLATE = (190.0, 24.0)


def name_plate(pin_x, pz):
    W, H = PLATE
    r = 3.2
    plate = G.rect(W, H)
    for (x, y) in ((0, 0), (W, 0), (0, H), (W, H)):
        plate = plate.difference(G.circle(x, y, r, 24))           # concave corners
    holes = unary_union([G.circle(6.0, H / 2, 0.75, 20), G.circle(W - 6.0, H / 2, 0.75, 20)])
    txt = G.text(ENGRAVING, "sans", 8.6, W / 2, H / 2 - 4.3, "center", 0.5, W - 30)
    border = plate.buffer(-1.4).difference(plate.buffer(-1.9))
    eng = unary_union([txt, border])
    L1, W1, H1 = LOWER
    y_front = -W1 / 2
    z0 = Z_LOWER + pz
    x0 = -W / 2
    p = Part("name_plate", "acrylic_gold_3", plate.difference(holes), engrave=eng, engrave_render="eng_dark",
             poses=[Pose((x0, y_front, z0), (90, 0, 0))],
             note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK face "
                  "(mirror the engraving layer) so the text shows the dark walnut: dark text on gold. Tap the 2 brass "
                  "escutcheon pins through its end holes into the pilot holes in the lower box front.")
    pins = Component("plate_pin_head", "cyl", (1.5, 1.2), "brass",
                     [Pose((x, y_front - 3.0 - 1.2, z0 + H / 2), (-90, 0, 0)) for x in (x0 + 6.0, -x0 - 6.0)])
    return p, pins


# ------------------------------------------------------------------ product
@product
def science_atom():
    parts = []
    fA = RING["A"]
    nA = cross(fA["U"], fA["V"])
    tB3 = T("acrylic_blue_3")
    parts.append(Part("ring_A_layer", "acrylic_blue_3", ring_a(),
                      poses=[frame_pose(fA["U"], fA["V"], v_add(CENTRE, v_mul(nA, s * tB3 / 2)), tB3)
                             for s in (-1, 1)],
                      note="2 identical blue 3 mm layers, glued face to face (a thin coat of clear "
                           "5-minute epoxy) into the 6 mm ring that stands in the base. Two half-depth notches for the "
                           "clear ring, two small mortises for the blue half-ring tabs, tab at the foot."))
    parts.append(Part("ring_B_half", "acrylic_blue_3", ring_b_half(),
                      poses=[ring_pose("B"), ring_pose("B", flip_e3=True)],
                      note="2 identical halves of the blue ring (the second is flipped over). Each "
                           "half-laps into the clear ring and its two end tabs press into ring A."))
    parts.append(Part("ring_C_hub", "acrylic_clear_3", ring_c(), poses=[ring_pose("C")],
                      note="Clear ring with the nucleus hub on two spokes. Half-laps with ring A and both "
                           "blue halves."))
    nparts, npin = nucleus_parts()
    parts += nparts
    bparts, (pin_x, pz) = base_parts()
    parts += bparts
    plate, plate_pins = name_plate(pin_x, pz)
    parts.append(plate)
    comps = [npin, plate_pins]

    # sheet-limit check (305 x 508 mm)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        assert w <= 305 and h <= 508, f"{p.name} {w:.0f} x {h:.0f} mm exceeds the 305 x 508 sheet"

    height = CENTRE[2] + RA
    pw, pd = PLINTH
    summary = (f"Science-fair atom trophy, {pw:.0f} x {pd:.0f} mm footprint, {height:.0f} mm tall "
               f"({pw / 25.4:.1f} x {pd / 25.4:.1f} x {height / 25.4:.1f} in). Three interlocking elliptical "
               f"orbit rings ({2 * RA:.0f} x {2 * RB:.0f} mm; a laminated 6 mm blue ring, a 3 mm blue ring and a clear ring) "
               f"slot together at 60-degree intervals around a stepped birch nucleus, on a two-tier "
               f"finger-jointed walnut base with an engraved beaker and a gold plate: {ENGRAVING}.")
    fulfil = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the clear ring C | Pololu | Clear acrylic is Pololu stock. |
| Cut + engrave the walnut base, birch nucleus discs, the 4 blue 3 mm ring pieces and the gold mirror plate | Ponoko | Every part comes off the laser finished: no stain, paint, sanding or solvent work. Leave the masking film on the acrylic. |
| Pack the flat sheets and loose parts with the printed assembly card | Fabricator | The 12 small birch discs and the plate in a zip bag. Rings packed flat between card so the notches don't snap. |
| Hardware bag: 1 dowel pin 3 x 60 mm, 2 brass escutcheon pins, 4 felt bumpers, 10 ml wood glue, 2 g CA gel | Hardware supplier (McMaster-Carr / Amazon) drop-ships, or the fabricator stocks pre-packed bags | All standard catalogue items. |
| Glue the two base boxes and the nucleus stack; slot the rings together; fit the plate | Customer | About 1.5 h including clamp time. Needs only a few heavy books (or clamps), a small hammer or spoon handle, and a paper towel. |
| Personalise the plate text, re-run the generator, send files | Andrew | ~5 min per order (edit ENGRAVING, `python run_kits.py science-atom`, upload SVGs). |

**Still needs Andrew's hands:** (1) the per-order text edit + file upload, (2) pairing the hardware bag with the laser box if supplier and fabricator ship separately, and (3) one test cut of the ring joints before the first sale.
Ideas to remove them: (1) a website form that writes the plate text into the generator and emails the SVGs to the fabricator; (2) have the fabricator keep pre-packed hardware bags in stock (one supplier order a quarter); (3) ask the fabricator to cut the three rings first on the calibration order and photo the dry-fit, then it never needs repeating.
"""
    return Product(
        SLUG, "Science Fair Atom Trophy", 119, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x dowel pin 3 mm x 60 mm (ISO 2338, stainless or brass) for the nucleus stack (hidden inside)",
            "2 x brass escutcheon pin #18 x 1/2 in (round head) for the name plate",
            "Wood glue (Titebond II), about 10 ml, for the base boxes and the nucleus discs",
            "Clear CA gel, 2 g, one small drop per blue half-ring tab (optional, the tabs press-fit)",
            "Clear 5-minute epoxy, 1 x 4 ml syringe, to laminate the two ring A layers",
            "4 x 10 mm self-adhesive felt bumpers under the base (optional)",
        ],
        assembly=[
            "Peel the masking film off all acrylic parts (the two blue ring A layers, the two blue half-rings B "
            "and the clear ring C) and the protective film off the gold name plate.",
            "Ring A: spread a thin coat of clear 5-minute epoxy on one blue ring A layer and press the second "
            "layer on it, edges and notches exactly flush (push a spare 6 mm strip of card through the notches to "
            "line them up). Leave 15 minutes.",
            "Lower box: dry-fit the walnut lower-box top, front, back and the two ends (the finger joints only go "
            "together one way). Glue the joints and stand the box on the walnut plinth, walls on the engraved "
            "guide line. Weigh down flat for 30 minutes.",
            "Upper box: assemble the smaller walnut box the same way (the front carries the engraved beaker) and "
            "glue it centred on the lower box top, walls on its engraved guide line. Line up the two slots in the "
            "box tops by pushing ring A's foot tab through both while the glue is wet, then pull it out again.",
            "Nucleus: push the 3 x 60 mm pin through the centre hole of the clear ring's hub. Glue birch discs "
            "1 to 5 (largest to smallest) onto the pin on one face of the hub, then the solid cap disc 6. "
            "Repeat on the other face. Press the stack together and leave for 30 minutes.",
            "Rings A and C: hold the laminated blue ring A upright (foot tab down) and the clear ring C so their notches "
            "face each other at the two crossings. Slide them together along the notches until the edges are "
            "flush: one notch pair closes from the outside, the opposite pair from the inside.",
            "Blue half-rings: take one blue half ring, put its notch over the clear ring's outer notch at the side "
            "and push it in towards the centre: its two end tabs drop into the small mortises in ring A. Repeat "
            "with the second half (flipped over) from the other side, so its tabs meet the first half's tabs "
            "inside ring A. Add a tiny drop of CA gel on each tab if they feel loose (wipe any excess at once: "
            "CA can fog clear acrylic).",
            "Stand the atom in the base: push ring A's foot tab down through the upper box top into the lower box "
            "top until the foot sits on the upper box.",
            "Tap the two brass escutcheon pins through the name plate's end holes into the pilot holes on the "
            "lower box front. Stick the felt bumpers under the plinth.",
        ],
        sample_text=ENGRAVING,
        personalization="Name plate: event and award (one line, up to ~32 characters). The beaker can be "
                        "swapped for another science icon (microscope, DNA, robot) in `beaker()`.",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #44): 6 mm coloured acrylic is not stocked, so ring A is two "
            "laminated 3 mm layers of the same Ponoko blue as ring B (one colour; ring A reads deeper because it "
            "is doubled). Maple nucleus discs -> birch 6; the gold/black two-tone plate -> gold mirror acrylic, "
            "reverse-engraved. Vendor split: Ponoko cuts the walnut 6.4 base (Pololu has no walnut), the birch "
            "discs, the blue 3 mm rings (Pololu has no colour acrylic) and the gold mirror plate: one order. "
            "Pololu cuts only the clear ring C (or Ponoko does too, to make it a single shipment). No paint, "
            "stain or solvent work: ring A is glued with epoxy by the customer. Price $119 is a retail guess. "
            "Ring joints: the three ring planes are mutually perpendicular, so every slot is exactly the partner "
            "thickness + 0.15 mm. A and C, and each B half with C, are true half-depth slot pairs. Three closed "
            "rings cannot all be half-lapped (each pair would need a different sliding direction), so ring B is "
            "split into two identical halves whose end tabs press into 13 mm mortises in ring A. TEST CUT the "
            "three rings once before selling: acrylic sheet thickness varies (+-10 %), and the half-lap fit "
            "should be snug but not forced or the notches can crack. Plate font: Bahnschrift (`sans` in geom.py)."
            + fulfil),
    )
