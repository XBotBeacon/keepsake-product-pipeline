"""Niche kit (plein air paint-outs, build by 2027-03; MODEL_QUEUE row 90): plein air "quick draw" easel award.

Concept: 09_Ideabook/image_queue/out/concept/plein-air-quick-draw-easel/main.png - a walnut A-frame mini easel (two
legs meeting at the apex, a walnut crossbar near the top and a walnut ledge across the legs), a birch "canvas" panel
inside a gold mirror frame standing on the ledge, a birch rear leg, and three bold engraved lines on the canvas
("QUICK DRAW" / "FIRST PLACE" / "2027"). Spec 150 x 230 mm. build_priority_70 rank 9: BUILD, $89 (ceiling ~$111).

Duplicate check (top level of 05_3D_Models listed, not searched): no easel kit (magic-club-contest-easel is not built).
Closest is art-league-palette-award (art-show award, walnut + engraved title/event/name, glyph engine shared via
award_plaque_common); it is a palette on feet, not an easel. No duplicate. Built standalone (award_plaque_common is
only imported for its glyph engine, min_stroke / min_web and cost rows; it is not modified).

Parts (6 laser pieces, 5 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  aframe    walnut 3.2, A-frame (two legs, solid behind the canvas, open between the legs below the ledge), a
            mortise for the rear leg behind the crossbar, apex "two legs" line engraved (standard part).
  crossbar  walnut 3.2, 84 x 13 bar glued across the A-frame near the top (closes the mortise in front).
  ledge     walnut 6.4, 150 x 16 bar glued across the legs; the canvas + frame (6 mm stack) stand on its top edge.
  canvas    Baltic birch 3, 140 x 116 panel; title / event / name engraved (per order).
  frame     gold mirror acrylic 3, 140 x 116 frame, 7 mm border, glued on the canvas front.
  rear_leg  Baltic birch 3, slot-together strut: its top tab goes into the A-frame mortise (shoulder against the
            A-frame back), flat foot on the table. Sets the 17 degree lean.
Bought: wood-glue sachet, 3 g super-glue gel (acrylic frame to birch), 3 felt dots (feet).
The customer glues crossbar, ledge, frame and canvas, then pushes the rear leg in. No hand work by us.

Lettering: Outfit SemiBold capitals set glyph by glyph by award_plaque_common (per-glyph emboldening to >= 2 mm
strokes, condensed 0.8 with A/M/W/4/8 kept wider, 1.7 mm letter gaps); every line is measured on each build with
min_stroke and kit_drive_safe_keychain.min_gap.

World: easel centred on x = 0, A-frame back-bottom edge on y = 0 / z = 0 (front toward -Y, leaning back), mm.

    python run_kits.py plein-air-quick-draw-easel
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender_build.py -- --no-render plein-air-quick-draw-easel
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python kit_plein_air_quick_draw_easel.py -- --samples 64 plein-air-quick-draw-easel
    python kit_plein_air_quick_draw_easel.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "plein-air-quick-draw-easel"


# ================================================================== Blender side (photo-matched preview render)
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        sc = bpy.context.scene
        if "--samples" in sys.argv:
            sc.cycles.samples = int(sys.argv[sys.argv.index("--samples") + 1])
        root = bpy.data.objects[slug]
        wal = BB.wood("pae_walnut", (0.115, 0.048, 0.022), (0.042, 0.016, 0.007), scale=2.0, rough=0.45, coat=0.12)
        bir = BB.wood("pae_birch", (0.84, 0.69, 0.48), (0.76, 0.60, 0.41), scale=1.2, rough=0.6)
        # the shared gold_mirror reflects the grey studio and renders dark / olive: a brighter polished gold here only
        gold = BB.plain("pae_gold", (0.95, 0.60, 0.07), rough=0.24, metal=0.9)
        gold.diffuse_color = (0.95, 0.75, 0.25, 1)
        burn = BB.plain("pae_burn", (0.045, 0.018, 0.007), rough=0.9)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if not m:
                    continue
                base = m.name.split(".")[0]
                if base == "walnut":
                    s.material = wal
                elif base == "birch":
                    s.material = bir
                elif base.startswith("gold_mirror"):
                    s.material = gold
                elif m.name.startswith("engrave_burn") or m.name.startswith("eng_dark"):
                    s.material = burn
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        for nm in ("_backdrop", "_table", "_wall", "_window"):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                bpy.data.objects.remove(ob)

        def slab(name, size, loc, mat):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            o2 = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(o2)
            o2.location = Vector(loc)
            o2.data.materials.append(mat)
            return o2
        z0 = lo.z
        top = BB.wood("pae_table", (0.62, 0.40, 0.20), (0.46, 0.28, 0.12), scale=1.0, rough=0.5, coat=0.08)
        slab("_table", (1.4, 0.9, 0.03), (0.0, 0.0, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("pae_wall", (0.82, 0.79, 0.73), rough=0.95)
        slab("_wall", (2.4, 0.02, 1.4), (0.0, hi.y + 0.12, z0 + 0.6), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 28.0
        L.size = 1.0
        L.color = (1.0, 0.95, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.7, lo.y - 0.6, z0 + 0.7)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 - 0.02, z0 + (hi.z - z0) * 0.47))
        az, el = math.radians(-36), math.radians(12)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - lo.z) * 1.30
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens) * 1.5
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
        sc.view_settings.exposure = -0.2
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bf = os.path.join(out, f"{slug}.blend")
        try:                                  # OneDrive can lock the .blend1 version backup
            bpy.ops.wm.save_as_mainfile(filepath=bf, compress=True)
        except RuntimeError as e:
            print("blend save warning:", e, flush=True)
        if os.path.exists(bf + "@"):
            os.replace(bf + "@", bf)
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: GLB {os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (glyph engine + measuring; registers no product, not modified)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ text defaults (concept, ALL CAPS)
TITLE, EVENT, NAME = "QUICK DRAW", "FIRST PLACE", "2027"
LONG = dict(title="PEOPLE'S CHOICE", event="PAINT THE TOWN 2027", name="MARGARET OKONKWO-HALL")
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,'&-#/"

# ------------------------------------------------------------------ materials
MW, MW6, MB, MG = "walnut_3", "walnut_6", "birch_3", "acrylic_gold_3"
TW, TW6, TB, TG = (model.MATERIALS[k]["t"] for k in (MW, MW6, MB, MG))

# ------------------------------------------------------------------ geometry (frame coords: X across, s up the slope
# from the A-frame bottom edge, n out of the A-frame back face toward the front)
LEAN = 17.0                                    # degrees the easel face leans back
S_TOP = 238.0                                  # slope length of the A-frame (230 mm tall leaned)
X_BOT, X_TOP = 65.0, 7.0                       # outer half-width at the feet / at the apex
LEG_W = 16.0                                   # leg width (horizontal) where the legs show below the ledge
OPEN_TOP = 50.0                                # opening between the legs stops behind the ledge
LEDGE = (150.0, 16.0, 44.0)                    # w, h, s of its bottom edge
PANEL = (140.0, 116.0)                         # canvas / frame size; stands on the ledge top
BORDER = 7.0                                   # gold frame border
CROSS = (84.0, 13.0, 186.0)                    # crossbar w, h, s bottom
MORT_H = 10.0                                  # rear-leg tab width (mortise height along the slope)
S_MORT = CROSS[2] + CROSS[1] / 2               # mortise centre (behind the crossbar)
TAB_IN = TW - 0.2                              # tab reaches 0.2 mm short of the crossbar
RL_W, RL_PHI = 20.0, 20.0                      # rear leg width, angle from vertical
APEX_LINE = (CROSS[2] + CROSS[1] + 3.0, S_TOP - 5.0)   # engraved "two legs" line on the apex
EDGE_IN = 4.0                                  # text stays this far inside the frame opening

S_LEDGE_TOP = LEDGE[2] + LEDGE[1]
S_PANEL_TOP = S_LEDGE_TOP + PANEL[1]

# ------------------------------------------------------------------ price / extras / floor
PRICE = 89
PONOKO_MIN = 50.0
GLUE, CA, FELT = 0.30, 0.45, 0.15             # ESTIMATES: wood-glue sachet, 3 g super-glue gel, 3 felt dots
PACK = 2.10                                    # ESTIMATE: ~270 x 200 flat kraft mailer + stiffener + card
HW_COST = GLUE + CA + FELT
EXTRAS = (round(HW_COST + PACK, 2), "wood-glue sachet, 3 g super-glue gel tube, 3 felt dots, 270 x 200 flat mailer "
          "+ stiffener + placement card")


def fab_max(price=PRICE):
    """Largest laser cost per kit (batch 10, floor not binding) that keeps >= 50% margin at `price`."""
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


# ------------------------------------------------------------------ measuring
def min_stroke(g):
    return A.min_stroke(g)


def min_web(shape):
    return A.min_web(shape)


def min_gap(g):
    """kit_drive_safe_keychain.min_gap (imported lazily: that module registers a product on import)."""
    import kit_drive_safe_keychain as DS
    return DS.min_gap(g)


# ------------------------------------------------------------------ outlines (frame coords, X centred)
def x_out(s):
    return X_BOT - (X_BOT - X_TOP) * s / S_TOP


def _rounded(g, r):
    return g.buffer(-r, join_style=1).buffer(r, join_style=1)


def mortise():
    w = TB + SLOT_CLEARANCE
    h = MORT_H + SLOT_CLEARANCE
    return box(-w / 2, S_MORT - h / 2, w / 2, S_MORT + h / 2)


def aframe_shape():
    outer = Polygon([(-X_BOT, 0.0), (X_BOT, 0.0), (X_TOP, S_TOP), (-X_TOP, S_TOP)])
    outer = _rounded(outer, 3.0)
    xi0, xi1 = x_out(-10.0) - LEG_W, x_out(OPEN_TOP) - LEG_W
    opening = _rounded(Polygon([(-xi0, -10.0), (xi0, -10.0), (xi1, OPEN_TOP), (-xi1, OPEN_TOP)]), 4.0)
    g = outer.difference(opening)
    g = g.difference(mortise())
    return g.simplify(0.02)


def apex_engrave():
    return LineString([(0.0, APEX_LINE[0]), (0.0, APEX_LINE[1])]).buffer(1.1, quad_segs=8)


def bar(w, h, r=2.0):
    return G.rrect(w, h, r) if hasattr(G, "rrect") else box(0, 0, w, h)


def frame_shape():
    W, H = PANEL
    return G.rrect(W, H, 1.5).difference(box(BORDER, BORDER, W - BORDER, H - BORDER))


def canvas_outline():
    return G.rrect(PANEL[0], PANEL[1], 1.5)


def text_zone():
    W, H = PANEL
    return box(BORDER + EDGE_IN, BORDER + EDGE_IN, W - BORDER - EDGE_IN, H - BORDER - EDGE_IN)


# ------------------------------------------------------------------ world mapping (lean)
SIN, COS = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))


def world(s, n):
    """Frame (s, n) -> world (y, z)."""
    return s * SIN - n * COS, s * COS + n * SIN


def frame_of(y, z):
    return y * SIN + z * COS, -y * COS + z * SIN


def lean_pose(x0, s0, n0):
    """Pose for a flat part on the easel face: local lower-left at frame (x0, s0), back face at n0."""
    y, z = world(s0, n0)
    return Pose((x0, y, z), (90.0 - LEAN, 0.0, 0.0))


def rear_leg_world():
    """Rear leg in world (y, z): strip from the mortise to a flat foot, clipped behind the A-frame back face, plus
    the tab through the mortise."""
    py, pz = world(S_MORT, 0.0)
    fy = py + pz * math.tan(math.radians(RL_PHI))
    dx, dz = fy - py, -pz
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    ext = 40.0
    a = (py - ux * ext, pz - uz * ext)
    strip = LineString([a, (fy + ux * 30.0, uz * 30.0)]).buffer(RL_W / 2, cap_style=2)
    # behind the back face: n <= 0  <=>  -y cos + z sin <= 0
    far = 1000.0
    behind = Polygon([world(-far, 0.0), world(far, 0.0), world(far, -far), world(-far, -far)])
    g = strip.intersection(behind).intersection(box(-far, 0.0, far, far))
    g = _rounded(g, 2.0)
    g = g.intersection(box(-far, 0.0, far, far))             # flat foot
    h = MORT_H
    tab = Polygon([world(S_MORT - h / 2, -1.0), world(S_MORT + h / 2, -1.0), world(S_MORT + h / 2, TAB_IN),
                   world(S_MORT - h / 2, TAB_IN)])
    g = unary_union([g, tab])
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02), (fy, 0.0)


# ------------------------------------------------------------------ lettering
def _clean(s, what, required=True):
    s = A.norm(s)
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"{what}: character(s) {''.join(bad)!r} not offered")
    if required and not s:
        raise ValueError(f"{what} is required")
    return s


def splits(s):
    """Two-line breaks, most balanced first: at a space, or after a hyphen (kept on line 1)."""
    out = []
    for k, ch in enumerate(s):
        if ch == " ":
            out.append((s[:k].strip(), s[k + 1:].strip()))
        elif ch == "-" and 0 < k < len(s) - 1:
            out.append((s[:k + 1].strip(), s[k + 1:].strip()))
    out = [(a, b) for a, b in out if a and b]
    return sorted(out, key=lambda ab: max(A.line_width(ab[0], 10.0, "cond"), A.line_width(ab[1], 10.0, "cond")))


CAP_MAX, CAP_MIN, STEP = 15.0, 10.0, 0.25


def _line_fit(s, cmax, width):
    """Largest (cap, mode) <= cmax that fits `width`: natural width first, then condensed."""
    c = cmax
    while c >= CAP_MIN - 1e-6:
        for mode in ("wide", "cond"):
            if A.line_width(s, c, mode) <= width + 1e-6:
                return round(c, 2), mode
        c -= STEP
    return None


def engraving(title=TITLE, event=EVENT, name=NAME, cap_max=None):
    """Centred lines on the canvas (canvas coords, lower-left 0,0). Title, event, optional name; a line too wide at
    10 mm condensed caps breaks onto two lines. One nominal cap (15 mm down to 10) for the block: each line takes the
    largest cap <= nominal that fits the frame opening, the block must fit its height. Raises ValueError
    (-> NEEDS_REVIEW) if nothing fits at 10 mm."""
    vals = [_clean(title, "award title"), _clean(event, "event / year")]
    nm = _clean(name, "name", required=False)
    if nm:
        vals.append(nm)
    zone = text_zone()
    x0, y0, x1, y1 = zone.bounds
    W, H = x1 - x0, y1 - y0
    lines = []
    for s in vals:
        if _line_fit(s, CAP_MIN, W):
            lines.append(s)
            continue
        ok = [ab for ab in splits(s) if _line_fit(ab[0], CAP_MIN, W) and _line_fit(ab[1], CAP_MIN, W)]
        if not ok:
            raise ValueError(f"'{s}' is {A.line_width(s, CAP_MIN, 'cond'):.0f} mm at {CAP_MIN:.0f} mm condensed caps "
                             f"(canvas takes {W:.0f} mm) and has no break that fits -> NEEDS_REVIEW")
        lines += list(ok[0])
    c = CAP_MAX if cap_max is None else cap_max
    while c >= CAP_MIN - 1e-6:
        fits = [_line_fit(s, c, W) for s in lines]
        gap = max(0.55 * c, 5.0)
        geo, y = [], 0.0
        for s_, (cap, mode) in zip(lines, fits):
            y -= cap
            geo.append(A.flat_line(s_, cap, mode, (x0 + x1) / 2, y))
            y -= gap
        g = unary_union(geo)
        gx0, gy0, gx1, gy1 = g.bounds                       # real ink (bolding / overshoot / Q tail included)
        if gy1 - gy0 <= H + 1e-6:
            g = affinity.translate(g, 0.0, (y0 + y1) / 2 - (gy0 + gy1) / 2)
            if not zone.contains(g):
                raise ValueError("engraving leaves the frame opening -> NEEDS_REVIEW")
            return g, dict(lines=lines, caps=[f for f in fits], nominal=round(c, 2), gap=round(gap, 2))
        c -= STEP
    raise ValueError(f"{len(lines)} lines do not fit the {H:.0f} mm canvas at {CAP_MIN:.0f} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ parts
def parts(title=TITLE, event=EVENT, name=NAME, cap_max=None):
    eng, info = engraving(title, event, name, cap_max)
    af = aframe_shape()
    out = [Part("aframe", MW, affinity.translate(af, X_BOT, 0.0), engrave=affinity.translate(apex_engrave(), X_BOT, 0),
                poses=[lean_pose(-X_BOT, 0.0, 0.0)],
                note="Walnut 3.2 A-frame (standard part): two legs, solid behind the canvas, mortise for the rear leg "
                     "behind the crossbar, apex line engraved.")]
    cw, ch, cs = CROSS
    out.append(Part("crossbar", MW, G.rrect(cw, ch, 2.0), poses=[lean_pose(-cw / 2, cs, TW)],
                    note="Walnut 3.2 crossbar (standard part): glue across the A-frame top, over the mortise."))
    lw, lh, ls = LEDGE
    out.append(Part("ledge", MW6, G.rrect(lw, lh, 2.0), poses=[lean_pose(-lw / 2, ls, TW)],
                    note="Walnut 6.4 ledge (standard part): glue across the legs; the canvas stands on it."))
    pw, ph = PANEL
    out.append(Part("canvas", MB, canvas_outline(), engrave=eng, poses=[lean_pose(-pw / 2, S_LEDGE_TOP, TW)],
                    note="Baltic birch 3 canvas: title / event / name engraved (per order). Stands on the ledge, glued "
                         "to the A-frame."))
    out.append(Part("frame", MG, frame_shape(), poses=[lean_pose(-pw / 2, S_LEDGE_TOP, TW + TB)],
                    note="Gold mirror acrylic 3 mm frame (standard part): super-glue onto the canvas border; stands "
                         "on the ledge with it."))
    rl, foot = rear_leg_world()
    u0 = rl.bounds[0]
    out.append(Part("rear_leg", MB, affinity.translate(rl, -u0, 0.0), poses=[Pose((-TB / 2, u0, 0.0), (90, 0, 90))],
                    note="Baltic birch 3 rear leg (standard part): push the top tab into the A-frame mortise from "
                         "behind until the shoulder meets the A-frame; flat foot on the table."))
    info["foot_y"] = foot[0]
    return out, info


def fab(ps):
    """Laser cost of one kit (costing.py method via award_plaque_common.cost_rows, x each part's quantity)."""
    return sum((r["mat"] + r["cut"] + r["eng"]) * p.qty for r, p in zip(A.cost_rows(ps), ps))


def fit_parts(title=TITLE, event=EVENT, name=NAME):
    """Parts at the largest text block (nominal caps 15 mm down to 10 in 0.5 mm steps) whose laser cost keeps the
    50% margin at $PRICE: engraving is billed by each line's box, so long texts are set smaller. Raises ValueError
    (-> NEEDS_REVIEW) if even 10 mm caps are over budget."""
    c = CAP_MAX
    while c >= CAP_MIN - 1e-6:
        ps, info = parts(title, event, name, c)
        v = fab(ps)
        if v <= fab_max() + 1e-9:
            info["budget_cap"] = c
            return ps, info
        c -= 0.5
    raise ValueError(f"parts cost ${v:.2f} > ${fab_max():.2f} budget (50% margin at ${PRICE}) even at {CAP_MIN:.0f} mm "
                     f"caps -> NEEDS_REVIEW")


def build(title=TITLE, event=EVENT, name=NAME):
    """Per-order builder (personalize.py). Raises ValueError -> NEEDS_REVIEW (fit, characters, budget)."""
    return fit_parts(title, event, name)[0]


def checks(ps):
    can = next(p for p in ps if p.name == "canvas")
    af = ps[0]
    return dict(text_stroke=min_stroke(can.engrave), text_gap=min_gap(can.engrave),
                apex_stroke=min_stroke(af.engrave), web=min(min_web(p.shape) for p in ps))


# ------------------------------------------------------------------ stability (centre of mass vs footprint)
DENS = {MW: 0.66, MW6: 0.66, MB: 0.68, MG: 1.19}      # g/cm3 (ply ~0.65-0.7, cast acrylic 1.19)


def stability(ps):
    """Centre of mass (world) and the tip angles over each footprint edge."""
    M = my = mz = 0.0
    for p in ps:
        m = p.shape.area * p.t * DENS[p.material] / 1000.0
        cx, cy = p.shape.centroid.x, p.shape.centroid.y
        if p.name == "rear_leg":
            wy, wz = p.poses[0].loc[1] + cx, cy
        else:
            s0 = p.poses[0].loc
            # invert lean_pose: loc = world(s0, n0); centroid at local (cx, cy, t/2)
            s_ll, n_ll = frame_of(s0[1], s0[2])
            wy, wz = world(s_ll + cy, n_ll + p.t / 2)
        M += m
        my += m * wy
        mz += m * wz
    gy, gz = my / M, mz / M
    fy = next(p for p in ps if p.name == "rear_leg").poses[0].loc[1] + \
        next(p for p in ps if p.name == "rear_leg").shape.bounds[2]
    # footprint: front feet (A-frame bottom, x = +/-X_BOT, y ~ 0) and the rear foot (x 0, y ~ foot)
    yfront = 0.0
    fwd = math.degrees(math.atan2(gy - yfront, gz))
    A_, B_ = (X_BOT, yfront), (0.0, fy - 10.0)
    cross = abs((B_[0] - A_[0]) * (gy - A_[1]) - (B_[1] - A_[1]) * (0.0 - A_[0])) / math.hypot(B_[0] - A_[0],
                                                                                              B_[1] - A_[1])
    side = math.degrees(math.atan2(cross, gz))
    back = math.degrees(math.atan2(fy - 10.0 - gy, gz))
    return dict(mass_g=round(M, 0), com_y=round(gy, 1), com_z=round(gz, 1), rear_foot_y=round(fy, 1),
                tip_forward_deg=round(fwd, 1), tip_side_deg=round(side, 1), tip_back_deg=round(back, 1))


def unit_cost(ps, n, price=PRICE):
    v = fab(ps)
    laser = max(v * n, PONOKO_MIN) / n
    return laser + EXTRAS[0] + price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1], v


def _components():
    fy = rear_leg_world()[1][0]
    return [Component("felt_dot", "cyl", (4.0, 1.0), "black_metal",
                      [Pose((s * (X_BOT - 8.0), 2.0, -1.0)) for s in (-1, 1)] + [Pose((0.0, fy - 6.0, -1.0))],
                      note="included: 3 felt dots under the feet")]


HEAD = """Niche kit (plein air paint-outs, build by 2027-03; MODEL_QUEUE row 90; build_priority_70 rank 9, BUILD at $89, ceiling ~$111). Concept: `09_Ideabook/image_queue/out/concept/plein-air-quick-draw-easel/main.png`.

Design: a walnut A-frame mini easel (walnut crossbar near the apex, walnut 6.4 ledge across the legs) with a slot-together birch rear leg; a birch canvas engraved with the award title, event / year and optional name in bold capitals inside a gold mirror acrylic frame stands on the ledge. Everything on ONE Ponoko order (vendors {"*": "Ponoko"}); costing.py Pololu-route rates used as the Ponoko proxy, Ponoko $50 floor applied. Indoor use."""


@product
def plein_air_quick_draw_easel(title=TITLE, event=EVENT, name=NAME):
    ps, info = fit_parts(title, event, name)
    H = world(S_TOP, 0.0)[1]
    prod = Product(
        SLUG, "Plein Air Quick Draw Easel Award", PRICE, "corporate",
        f"Plein air quick draw award, {LEDGE[0]:.0f} x {H:.0f} mm ({LEDGE[0] / 25.4:.1f} x {H / 25.4:.1f} in): a walnut "
        f"A-frame mini easel with a slot-in birch rear leg, holding a birch canvas engraved \"{A.norm(title)}\" / "
        f"\"{A.norm(event)}\"" + (f" / \"{A.norm(name)}\"" if A.norm(name) else "") + " in a gold mirror frame.",
        ps, components=_components(), camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["1 x wood-glue sachet, ~3 ml", "1 x super-glue gel 3 g (gold frame onto the canvas)",
                  "3 x felt dots 8 mm (under the feet)",
                  "Printed placement card: A-frame outline full size with the crossbar and ledge positions"],
        assembly=[
            "Peel the protective film off the gold frame.",
            "Lay the A-frame face up on the placement card. Glue the crossbar across the top (it covers the small "
            "slot) and the thick ledge across the legs at the marked line, flush at the bottom; wipe squeeze-out.",
            "Super-glue the gold frame onto the canvas border (small dots, 3 mm in from the edges), edges flush.",
            "Spread wood glue on the A-frame where the canvas will sit, stand the canvas + frame on the ledge, centred, "
            "and press it to the A-frame. Leave flat under a book for 1 hour.",
            "Push the birch rear leg's top tab into the slot from behind until its shoulder sits flat on the A-frame "
            "(foot toward the back). Stick a felt dot under each foot and stand it up. Indoor use only.",
        ],
        sample_text=" / ".join(x for x in (A.norm(title), A.norm(event), A.norm(name)) if x),
        personalization="Award title (e.g. QUICK DRAW, PEOPLE'S CHOICE), second line (place / event / year, e.g. "
                        "FIRST PLACE or PAINT THE TOWN 2027) and an optional third line (year or winner's name). "
                        "Bold capitals 15 mm, stepping down to 10 mm; a line too wide breaks onto two. ALL CAPS; A-Z "
                        "0-9 space . , ' & - # /. Anything that does not fit goes to NEEDS_REVIEW.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(ps, 10)
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in ps)
    prod.process_notes = (HEAD + f"\n\n## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch-10 "
                          f"unit ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}. Billed "
                          f"engraving {eng:.2f} sq in. EXTRAS = {EXTRAS}.\n")
    return prod


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
def cost_report(price=PRICE, verbose=True, **kw):
    import products as PR
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = plein_air_quick_draw_easel(**kw)
        p.price = price
        return p
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [one]                            # full registry fails (KeyError 'ivory_3'): ours only
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    c = costing.product_costs(prows, prods)[0]
    var = c["fab_variable"]
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u10 = max(var * 10, PONOKO_MIN) / 10 + EXTRAS[0] + fee
    u1 = max(var, PONOKO_MIN) + EXTRAS[0] + fee
    eng = sum(r["engrave_sqin"] * r["qty"] for r in prows)
    cut = sum(r["cut_in"] * r["qty"] for r in prows)
    res = dict(fab=var, u10=u10, m10=(price - u10) / price, u1=u1, m1=(price - u1) / price, eng=eng, cut=cut,
               c_m10=c["margin_pct_batch10"], rows=prows)
    if verbose:
        print(f"[{kw or 'default'}] ${price}: fab ${var:.2f} (budget ${fab_max(price):.2f})  Ponoko batch10 ${u10:.2f} "
              f"-> {res['m10'] * 100:.1f}%  (floor {'BINDS' if var * 10 < PONOKO_MIN else 'not binding'}: "
              f"${var * 10:.0f} vs $50)  single ${u1:.2f} -> {res['m1'] * 100:.1f}%  engraved {eng:.2f} sq in  "
              f"cut {cut:.1f} in; costing.product_costs b10 {c['margin_pct_batch10']}%")
        for r in prows:
            cc, br = costing.part_cost(r)
            print(f"   {r['part']:10s} {r['material']:16s} x{r['qty']} {r['w_in']}x{r['h_in']} in cut {r['cut_in']} in "
                  f"eng {r['engrave_sqin']} -> ${cc:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items() if v))
    return res


if __name__ == "__main__" and "--cost" in sys.argv:
    for kw in ({}, LONG):
        cost_report(**kw)
        ps, info = fit_parts(**kw)
        print("   text:", info)
        print("   checks:", {k: round(v, 2) for k, v in checks(ps).items()})
        print("   stability:", stability(ps))
