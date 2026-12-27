"""Niche kit (2026-12, MODEL_QUEUE row 76): school orchestra senior plaque, "LUCAS CHEN / PRINCIPAL CELLO /
CLASS OF 2027".

Concept: 09_Ideabook/image_queue/out/concept/orchestra-senior-plaque/main.png - a large walnut cello silhouette
(scroll, 4 pegs, f-holes, strings, bridge, tailpiece and endpin engraved / cut) layered on a birch back with
rounded corners; a birch name strip across the bottom, engraved with the player's name, section and class year.
Concept about 170 x 230 mm. Niche: build_priority_61 row 5, BUILD-AT-PRICE $64 (ALL CAPS), market $54-60,
ceiling $68.

Base kit: senior-athlete-silhouette (one bold silhouette over a backing layer + an engraved name line). This module
re-uses its silhouette construction tools (senior_athlete_poses.catmull: Catmull-Rom outlines; the same "close +
open at the web" clean-up so the silhouette is ONE piece with every web and slit >= 2 mm) and swaps the athlete
pose library for an instrument library (INSTRUMENTS: cello, violin, viola, double bass, one outline family). It
does NOT import kit_senior_athlete_silhouette (that module registers a product and writes fixkit_post state on
build), so senior-athlete-silhouette's files are untouched. The form follows the concept: a flat layered plaque
instead of the athlete trophy's standing base.

Parts (3 laser parts, 2 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  back        Baltic birch 3 mm, 170 x 230 mm, R6 corners. Cut only.
  instrument  Walnut 3.2 mm silhouette (cello default), 63 x 164 mm: f-holes CUT through (the birch shows through),
              strings + nut + bridge + tailpiece + scroll eye ENGRAVED (2 mm strokes, 1.5 mm gaps).
  strip       Baltic birch 3 mm name strip, 156 x 52 mm, R5: NAME (12 mm caps) / SECTION / CLASS line (9.5 mm caps),
              ALL CAPS, strokes >= 2 mm, inner gaps >= 1.5 mm (min_gap from kit_drive_safe_keychain).
Display: stands on a shelf in the included clear acrylic plate stand (leans ~12 deg), or hangs on the wall from
the included self-adhesive sawtooth hanger. Indoor use.

    python run_kits.py orchestra-senior-plaque
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python blender_build.py -- --no-render orchestra-senior-plaque
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python kit_orchestra_senior_plaque.py -- --samples 64 orchestra-senior-plaque
    python kit_orchestra_senior_plaque.py --cost      (Step 0 / final costing, filtered registry)
    python kit_orchestra_senior_plaque.py --sheet     (instrument library proof sheet)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SLUG = "orchestra-senior-plaque"
LEAN = 12.0


# ================================================================== Blender side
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
        # photo-matched woods: pale birch, rich figured walnut (the concept photo)
        wal = BB.wood("osp_walnut", (0.135, 0.050, 0.020), (0.052, 0.017, 0.006), scale=2.0, rough=0.5, coat=0.10)
        bir = BB.wood("osp_birch", (0.80, 0.64, 0.44), (0.72, 0.56, 0.37), scale=1.2, rough=0.6)
        for m in (wal, bir):                 # grain runs up the parts (vertical), as in the concept photo
            for nd in m.node_tree.nodes:
                if nd.type == "MAPPING":
                    nd.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(90))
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
                elif m.name.startswith("engrave_burn") or m.name.startswith("eng_"):
                    b = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
                    if b is not None:
                        b.inputs["Base Color"].default_value = (0.040, 0.014, 0.005, 1)
                        b.inputs["Roughness"].default_value = 0.9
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
        top = BB.wood("osp_shelf", (0.50, 0.32, 0.16), (0.34, 0.20, 0.09), scale=1.0, rough=0.5, coat=0.08)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.20, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("osp_wall", (0.80, 0.78, 0.73), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.03, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.6, z0 + 0.8)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.48))
        az, el = math.radians(-16), math.radians(8)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.18
        dist = span * 0.5 / (cam.data.sensor_width * 0.75 / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 1200, 1600
        sc.view_settings.exposure = -0.35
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
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
import senior_athlete_poses as AP  # noqa: E402  (shared silhouette construction: Catmull-Rom outlines)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation (defaults = the concept, ALL CAPS)
NAME = "LUCAS CHEN"
SECTION = "PRINCIPAL CELLO"
YEAR = "CLASS OF 2027"
INSTRUMENT = "cello"

# ------------------------------------------------------------------ materials + sizes (mm)
BACK_MAT, INST_MAT, STRIP_MAT = "birch_3", "walnut_3", "birch_3"
TB, TI, TS = (model.MATERIALS[m]["t"] for m in (BACK_MAT, INST_MAT, STRIP_MAT))
BW, BH, BR = 170.0, 230.0, 6.0          # back
SW, SH, SR = 156.0, 52.0, 5.0           # name strip (concept: 0.92 of the back width)
SY0 = 8.0                               # strip bottom above the back's bottom edge
STRIP_TOP = SY0 + SH                    # 60: the endpin tip touches it (concept)
V_TOP = 224.0                           # scroll top (6 mm below the back's top edge, concept)

FONT = "clean_bold"                     # Outfit SemiBold (OFL): the concept's heavy rounded sans
CAP_NAME, CAP_LINE = 12.0, 9.5          # 9.5 mm caps is the smallest where E/B/S/8 keep 1.5 mm gaps at 2 mm strokes
NAME_CAPS = (CAP_NAME, 10.5, CAP_LINE)    # a long name steps down, never below 9.5 mm
STROKE = 2.05                           # engraved stroke target (rule >= 2.0)
GAP = 1.5                               # rule: every unengraved gap inside the text >= 1.5 mm
LETTER_GAP = 1.6                        # clear gap between thickened letters
SPACE_K = 0.30                          # word space = 0.30 x caps on top of the letter gap
LINE_GAP = 4.2                          # clear gap between lines (> 4 mm: each line is its own billed box)
TEXT_W = SW - 2 * 7.0                   # 142 mm usable line width
EDGE_CLEAR = 3.0
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .'-"   # no & (its gaps close at 9.5 mm); 4 is our own open 4

PRICE = 64.0
GLUE, HANGER, FELT, STAND = 0.15, 0.15, 0.10, 0.45   # ESTIMATES: glue sachet, sawtooth hanger, 4 felt dots,
                                                     # clear acrylic plate stand ~100 mm (bulk)
PACK = 2.45                             # ESTIMATE: 250 x 300 mm flat kraft mailer + stiffener + printed card
HW_COST = GLUE + HANGER + FELT + STAND
EXTRAS = (round(HW_COST + PACK, 2),
          "glue sachet, sawtooth hanger, 4 felt dots, clear acrylic plate stand, 250 x 300 flat mailer + card")
PONOKO_FLOOR = 50.0

# ------------------------------------------------------------------ instrument library (one outline family)
# Right-half body profile measured on the concept cello (dark-pixel extents per row, 645 px body), normalised to
# the body length: (half-width / L, height / L) from the bottom centre to the top centre. Corner tips at 0.457
# (lower) and 0.667 (upper); C-bout waist 0.163.
BODY_VIOLIN = [(0.0, 0.0), (0.146, 0.023), (0.209, 0.054), (0.245, 0.085), (0.267, 0.116), (0.284, 0.147),
               (0.295, 0.178), (0.299, 0.215), (0.298, 0.260), (0.291, 0.302), (0.280, 0.338), (0.266, 0.372),
               (0.256, 0.405), (0.258, 0.440), (0.268, 0.462), (0.226, 0.472), (0.190, 0.492), (0.172, 0.522),
               (0.164, 0.556), (0.164, 0.592), (0.172, 0.626), (0.192, 0.652), (0.232, 0.668), (0.222, 0.684),
               (0.219, 0.712), (0.226, 0.745), (0.233, 0.778), (0.231, 0.818), (0.222, 0.858), (0.207, 0.892),
               (0.186, 0.925), (0.150, 0.955), (0.090, 0.984), (0.0, 1.0)]
# double bass: same lower bout and C-bouts, sloping viol shoulders into the neck, no upper corner
BODY_BASS = BODY_VIOLIN[:19] + [(0.168, 0.600), (0.188, 0.640), (0.205, 0.680), (0.207, 0.720), (0.196, 0.770),
                                (0.170, 0.830), (0.135, 0.890), (0.098, 0.945), (0.072, 0.985), (0.0, 1.0)]

# name: (label, body profile, width factor, endpin length, body L, neck, head, chinrest)
# The chinrest (an engraved kidney, lower left) is coded but off: it adds ~0.5 sq in of billed engraving and pushes
# a long-text violin under 50%. Violin / viola read by their missing endpin and their proportions.
INSTRUMENTS = {
    "cello":       ("Cello", BODY_VIOLIN, 1.00, 9.0, 105.0, 23.0, 27.0, False),
    "violin":      ("Violin", BODY_VIOLIN, 0.97, 0.0, 110.0, 25.0, 27.0, False),
    "viola":       ("Viola", BODY_VIOLIN, 1.03, 0.0, 110.0, 25.0, 27.0, False),
    "double bass": ("Double bass", BODY_BASS, 1.08, 11.0, 101.0, 25.0, 27.0, False),
}
WEB = 2.2                               # silhouette clean-up (athlete kit: close + open at 2.2 mm)
NECK_W0, NECK_W1 = 15.6, 14.6           # neck width at the body / at the nut (4 strings at 3.5 mm pitch + margins)
PEGBOX_W = 12.5
PEG_R, PEG_STEM, PEG_X = 3.2, 3.0, 11.3
STR_W, STR_PITCH_NUT, STR_PITCH_BRIDGE = 2.05, 3.55, 4.4
FHOLE_W = 2.2                           # f-hole slot width (>= 2 mm slit rule)


def _body(profile, L, kx, v0):
    pts_r = [(x * L * kx, v0 + y * L) for x, y in profile]
    pts_l = [(-x, y) for x, y in reversed(pts_r[1:-1])]
    return Polygon(AP.catmull(pts_r + pts_l, 10)).buffer(0)


def _fhole(L, kx, v0, side):
    """Stylised f-hole slot: gentle S stem FHOLE_W wide, round eyes at both ends, a nick across the middle."""
    c = [(0.112, 0.592), (0.124, 0.566), (0.136, 0.534), (0.141, 0.502), (0.146, 0.470), (0.156, 0.442),
         (0.168, 0.416)]
    pts = [(side * x * L * kx, v0 + y * L) for x, y in c]
    line = LineString(AP.catmull(pts, 8, closed=False))
    g = unary_union([line.buffer(FHOLE_W / 2, quad_segs=8), Point(pts[0]).buffer(2.3, quad_segs=16),
                     Point(pts[-1]).buffer(2.7, quad_segs=16)])
    mid = pts[3]
    nick = affinity.rotate(G.rect(6.4, 2.0, mid[0] - 3.2, mid[1] - 1.0), -12 * side, origin=mid)
    return unary_union([g, nick])


def instrument(kind=INSTRUMENT):
    """(silhouette with f-hole cut-outs, engraving, info) in back coordinates: x centred, v up from the back's bottom
    edge. One connected walnut piece; webs and slits >= 2 mm."""
    if kind not in INSTRUMENTS:
        raise ValueError(f"instrument '{kind}' not offered ({', '.join(INSTRUMENTS)})")
    label, prof, kx, pin, L, neck, head, chin = INSTRUMENTS[kind]
    v_bb = STRIP_TOP + (pin if pin else 2.0)            # body bottom
    v_bt = v_bb + L                                     # body top
    v_nut = v_bt + neck
    if abs(v_nut + head - V_TOP) > 0.01:
        raise ValueError(f"{kind}: layout does not reach the scroll top ({v_nut + head:.1f} vs {V_TOP})")
    body = _body(prof, L, kx, v_bb)
    neck_g = Polygon([(-NECK_W0 / 2, v_bt - 6.0), (NECK_W0 / 2, v_bt - 6.0), (NECK_W1 / 2, v_nut + 1.0),
                      (-NECK_W1 / 2, v_nut + 1.0)])
    v_sc = V_TOP - 6.2                                  # scroll centre
    pegbox = G.rrect(PEGBOX_W, v_sc - v_nut, 3.0, -PEGBOX_W / 2, v_nut)
    scroll = Point(0, v_sc).buffer(6.2, quad_segs=24)
    pegs = []
    for vp in (v_nut + 4.6, v_nut + 13.2):
        for s in (-1, 1):
            pegs += [G.rect(PEG_X - 4.0, PEG_STEM, s * 4.0 if s > 0 else -PEG_X, vp - PEG_STEM / 2),
                     Point(s * PEG_X, vp).buffer(PEG_R, quad_segs=16)]
    parts = [body, neck_g, pegbox, scroll] + pegs
    if pin:
        collar = G.rrect(6.0, 3.0, 1.0, -3.0, v_bb - 2.0)
        spike = Polygon([(-1.8, v_bb - 1.0), (1.8, v_bb - 1.0), (1.25, STRIP_TOP + 1.25), (-1.25, STRIP_TOP + 1.25)])
        tip = Point(0, STRIP_TOP + 1.25).buffer(1.25, quad_segs=12)
        parts += [collar, spike, tip]
    g = unary_union(parts)
    r = WEB / 2
    g = g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)          # close: no slit under the web
    g = g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)          # open: no web under 2.2 mm
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    g = Polygon(g.exterior).buffer(0)
    if pin:                                                         # pin tip exactly on the strip top
        g = g.intersection(box(-BW, STRIP_TOP, BW, BH))
    fh = unary_union([_fhole(L, kx, v_bb, s) for s in (-1, 1)])
    sil = g.difference(fh).buffer(0)

    # ---- engraving: strings (nut -> bridge, fanning), nut bar, bridge, tailpiece, scroll eye, chinrest
    v_br = v_bb + 0.50 * L
    strings = []
    for i in range(4):
        k = i - 1.5
        strings.append(LineString([(k * STR_PITCH_NUT, v_nut + 1.0), (k * STR_PITCH_BRIDGE, v_br)])
                       .buffer(STR_W / 2, cap_style=2))
    nut = G.rect(STR_PITCH_NUT * 3 + STR_W + 1.0, 2.2, -(STR_PITCH_NUT * 3 + STR_W + 1.0) / 2, v_nut - 0.2)
    bw_ = STR_PITCH_BRIDGE * 3 + STR_W + 1.6
    bridge = G.rrect(bw_, 2.6, 0.8, -bw_ / 2, v_br - 1.3)
    tp_top, tp_bot = v_bb + 0.355 * L, v_bb + 0.075 * L
    tail = XA.smooth(Polygon([(-5.6, tp_top), (5.6, tp_top), (2.4, tp_bot), (-2.4, tp_bot)]), 1.0)
    eye = Point(0, v_sc).buffer(3.6, quad_segs=16).difference(Point(0, v_sc).buffer(1.55, quad_segs=16))
    eng = [unary_union(strings + [nut, bridge]), tail, eye]
    if chin:                                                        # violin / viola chinrest, lower left
        cr = affinity.rotate(Point(0, 0).buffer(1.0, quad_segs=16), 0)
        cr = affinity.scale(cr, 9.0, 5.0)
        cr = affinity.translate(cr, -0.165 * L * kx, v_bb + 0.085 * L)
        eng.append(affinity.rotate(cr, -18, origin="centroid"))
    eng = unary_union(eng).intersection(sil.buffer(-0.7))
    info = dict(label=label, v_bb=v_bb, v_bt=v_bt, v_nut=v_nut, v_br=v_br,
                width=sil.bounds[2] - sil.bounds[0], height=sil.bounds[3] - sil.bounds[1])
    return sil, eng, info


# ------------------------------------------------------------------ measuring (same methods as the 2026-12 kits)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (a 2.0 mm bar reads
    2.0; same method / calibration as kit_drive_safe_keychain / kit_class_autograph_apple)."""
    if g is None or g.is_empty:
        return 0.0
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def min_web(shape):
    """Narrowest solid material (mm) in a cut part, same opening method."""
    return min_stroke(shape, 0.5, 10.0)


def min_slit(shape):
    """Narrowest cut-out (f-hole slot) in a part: min_stroke of its holes."""
    holes = unary_union([Polygon(r) for p in G.polys(shape) for r in p.interiors])
    return min_stroke(holes, 0.5, 10.0) if not holes.is_empty else 99.0


def min_gap(g):
    """Narrowest unengraved gap (mm): kit_drive_safe_keychain.min_gap (imported lazily: that module registers a
    product on import)."""
    import kit_drive_safe_keychain as DS
    return DS.min_gap(g)


# ------------------------------------------------------------------ lettering (drive-safe method, two cap sizes)
def _glyph_A(cap):
    """Flat-topped A (Outfit's pointed A closes its counter at 2 mm strokes), scaled from the drive-safe A."""
    y0, y1 = -0.3, cap + 0.3
    w, top, yb, s = 9.2 * cap / 9.0, 3.8 * cap / 9.0, 2.0 * cap / 9.0, 2.1
    h, half = y1 - y0, (w - top) / 2
    m = half / h
    d = s / math.cos(math.atan2(half, h))
    xl = lambda y: m * (y - y0) + d                       # noqa: E731
    xr = lambda y: w - m * (y - y0) - d                   # noqa: E731
    lo = y0 - 5
    yc = (w - 2 * d) / (2 * m) + y0
    yt = min(yc, y1 + 20)
    inner = Polygon([(xl(lo), lo), (xr(lo), lo), (xr(yt), yt), (xl(yt), yt)]).buffer(0)
    outer = Polygon([(0, y0), (w, y0), (w - half, y1), (half, y1)])
    counter = inner.intersection(box(-50, yb + s, 50, y1 - s))
    notch = inner.intersection(box(-50, y0 - 1, 50, yb))
    return XA.smooth(outer.difference(counter).difference(notch).buffer(0), 0.3)


def _glyph_4(cap):
    """Open-top 4 (Outfit's 4 has a small closed triangle that shuts at 2 mm strokes, even at 10 mm caps): a short
    left upright, the crossbar and a full-height stem, all STROKE wide, the top left open."""
    w, h = 0.70 * cap, STROKE / 2
    yb = 0.36 * cap
    arm = LineString([(0.12 * w, cap + 0.3), (0.12 * w, yb)])
    bar = LineString([(0.12 * w, yb), (w, yb)])
    stem = LineString([(0.74 * w, -0.3), (0.74 * w, cap + 0.3)])
    g = unary_union([arm.buffer(h, cap_style=2, join_style=2), bar.buffer(h, cap_style=2, join_style=2),
                     stem.buffer(h, cap_style=2), Point(0.12 * w, yb).buffer(h, cap_style=3)])
    return XA.smooth(g, 0.3)


def _thick(g):
    for _ in range(4):
        need = (STROKE - min_stroke(g, 0.2, 4.0)) / 2
        if need <= 0.01:
            break
        g = g.buffer(need + 0.02, quad_segs=6)
    return g


_GLYPHS = {}


def glyph(ch, cap):
    """One capital thickened to >= STROKE; raises if a counter closes or a gap falls under GAP."""
    from kit_drive_safe_keychain import _gap_fails
    key = (ch, cap)
    if key not in _GLYPHS:
        if ch == "A":
            g = _glyph_A(cap)
        elif ch == "4":
            g = _glyph_4(cap)
        else:
            g0 = G.text(ch, FONT, cap, 0.0, 0.0, "left")
            g = _thick(g0)
            if sum(len(p.interiors) for p in G.polys(g)) != sum(len(p.interiors) for p in G.polys(g0)):
                raise ValueError(f"'{ch}' closes a counter at {cap} mm caps")
        ps = G.polys(g)
        if any(a.distance(b) < GAP for i, a in enumerate(ps) for b in ps[i + 1:]):
            raise ValueError(f"'{ch}': its parts are under {GAP} mm apart at {cap} mm caps")
        if _gap_fails(g, GAP):
            raise ValueError(f"'{ch}' has a gap under {GAP} mm at {cap} mm caps")
        _GLYPHS[key] = g
    return _GLYPHS[key]


def line_geom(s, cap):
    """ALL CAPS line set letter by letter (LETTER_GAP clear between thickened glyphs). Returns (geom from x=0 on
    baseline 0, width). Raises if a character is not offered or the line is wider than TEXT_W."""
    s = " ".join(s.upper().split())
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"character(s) {''.join(bad)!r} not offered")
    x, out, prev = 0.0, [], False
    for ch in s:
        if ch == " ":
            x += SPACE_K * cap
            continue
        g = glyph(ch, cap)
        g = affinity.translate(g, x + (LETTER_GAP if prev else 0.0) - g.bounds[0], 0)
        out.append(g)
        x, prev = g.bounds[2], True
    if x > TEXT_W + 1e-6:
        raise ValueError(f"'{s}' is {x:.0f} mm wide at {cap} mm caps; the strip allows {TEXT_W:.0f} mm")
    return unary_union(out), x


def strip_shape():
    return G.rrect(SW, SH, SR, -SW / 2, SY0, res=12)


def engraving(name=NAME, section=SECTION, year=YEAR):
    """Name / section / class lines centred on the strip (back coordinates). Empty section or year is allowed."""
    lines = [(name, CAP_NAME)] + [(t, CAP_LINE) for t in (section, year) if (t or "").strip()]
    if not (name or "").strip():
        raise ValueError("empty name")
    gs = []
    for i, (t, cap) in enumerate(lines):
        caps = NAME_CAPS if i == 0 else (cap,)
        for j, c in enumerate(caps):                # a long name steps down 12 -> 10.5 -> 9.5 mm caps
            try:
                g, w = line_geom(t, c)
                break
            except ValueError:
                if j == len(caps) - 1:
                    raise
        gs.append(affinity.translate(g, -w / 2, 0))
    y = 0.0
    placed = []
    for g in reversed(gs):                          # bottom line first
        g = affinity.translate(g, 0, y - g.bounds[1])
        placed.append(g)
        y = g.bounds[3] + LINE_GAP
    eng = unary_union(placed)
    _, y0, _, y1 = eng.bounds
    eng = affinity.translate(eng, 0, SY0 + SH / 2 - (y0 + y1) / 2)
    if (y1 - y0) > SH - 2 * EDGE_CLEAR:
        raise ValueError(f"text block {y1 - y0:.1f} mm tall; the strip allows {SH - 2 * EDGE_CLEAR:.1f}")
    if not eng.within(strip_shape().buffer(-EDGE_CLEAR)):
        raise ValueError("engraving runs into the strip edge")
    return eng


# ------------------------------------------------------------------ parts
def parts(name=NAME, section=SECTION, year=YEAR, kind=INSTRUMENT):
    up = (90, 0, 0)
    sil, ieng, info = instrument(kind)
    back = Part("back", BACK_MAT, G.rrect(BW, BH, BR, -BW / 2, 0.0, res=12), poses=[Pose((0.0, TB, 0.0), up)],
                note="Baltic birch 3 mm back, R6 corners. Cut only. Sawtooth hanger stuck on the back for wall use.")
    inst = Part("instrument", INST_MAT, sil, engrave=ieng, poses=[Pose((0.0, 0.0, 0.0), up)],
                note=f"Walnut 3.2 mm {info['label'].lower()} silhouette, one piece: f-holes cut through (birch shows), "
                     "strings / nut / bridge / tailpiece / scroll eye engraved. Glued on the back, endpin tip on the "
                     "strip's top edge.")
    strip = Part("strip", STRIP_MAT, strip_shape(), engrave=engraving(name, section, year),
                 poses=[Pose((0.0, 0.0, 0.0), up)],
                 note="Baltic birch 3 mm name strip, R5: name / section / class engraved. Glued on the back, 8 mm "
                      "above its bottom edge.")
    return [back, inst, strip], info


def build(name=NAME, section=SECTION, year=YEAR, instrument=INSTRUMENT):
    """Per-order builder (personalize.py): the strip and the instrument change per order."""
    ps, _ = parts(name, section, year, (instrument or INSTRUMENT).lower())
    return ps


def checks(ps):
    back, inst, strip = ps
    return dict(text_stroke=min_stroke(strip.engrave), text_gap=min_gap(strip.engrave),
                inst_stroke=min_stroke(inst.engrave), inst_gap=min_gap(inst.engrave),
                inst_web=min_web(inst.shape), fhole_slit=min_slit(inst.shape),
                eng_to_fhole=min(inst.engrave.distance(Polygon(r)) for p in G.polys(inst.shape) for r in p.interiors))


HEAD = """Niche kit (2026-12, MODEL_QUEUE row 76): school orchestra senior plaque. Concept: `09_Ideabook/image_queue/out/concept/orchestra-senior-plaque/main.png`. Niche: May senior nights / orchestra banquets (build_priority_61 row 5: BUILD-AT-PRICE $64 ALL CAPS, market $54-60, ceiling $68). Base kit: senior-athlete-silhouette (silhouette + name form; its Catmull-Rom outline tools and close/open web clean-up are re-used, the athlete pose library is replaced by an instrument library).

Design: three laser parts on ONE Ponoko order. A Baltic birch 3 mm back (170 x 230 mm, R6). A walnut 3.2 mm instrument silhouette (cello default; violin, viola, double bass), drawn from the concept's measured body profile: scroll, 4 pegs, neck, C-bouts with corners, f-holes CUT through so the birch shows, strings (4, fanning from the nut to the bridge), nut, bridge, tailpiece and scroll eye ENGRAVED. A birch 3 mm name strip (156 x 52 mm) with the name (12 mm caps) and the section and class lines (9.5 mm caps), ALL CAPS, every stroke >= 2 mm and every gap >= 1.5 mm.

**ALL CAPS, 9.5 mm.** With 2 mm strokes, E/B/S/8 need ~9.2 mm of letter height to keep 1.5 mm gaps (drive-safe-keychain rule), so the section and class lines are 9.5 mm caps, not the concept's ~7.5 mm mixed case. Lines do not shrink: a line over 142 mm (about 17-18 characters at 9.5 mm, 14 at 12 mm) raises -> NEEDS_REVIEW.

**Vendor.** Everything at **Ponoko** on one order (birch 3 mm cut + engrave; walnut 3.2 mm cut + engrave), vendors {"*": "Ponoko"}. costing.py has no Ponoko route; its Pololu-route rates are the proxy (walnut rate ESTIMATE). Ponoko's $50 per-order floor does not bind at a batch of 10. Hardware drop-shipped to the packer.

**Display.** Stands on a shelf in the included clear acrylic plate stand (leans ~12 deg, as in the concept), or hangs flat on the wall from the self-adhesive sawtooth hanger on the back. Indoor use (raw birch / walnut, no finish)."""

TOUCH = [
    ("Cut the birch back; cut + engrave the walnut instrument and the birch strip (one order)", "Fabricator (Ponoko)",
     "Comes off the laser finished; no sanding or finish"),
    ("Pack: 3 parts + glue sachet + sawtooth hanger + felt dots + plate stand + card in a flat mailer",
     "Ponoko (or a pack-out service)", "One kit per mailer"),
    ("Glue sachets, sawtooth hangers, felt dots, clear plate stands", "Hardware supplier, drop-shipped to the packer",
     "Stock items"),
    ("Per-order name / section / class / instrument -> strip + instrument files", "personalize.py (automatic)",
     "`python personalize.py --csv orders.csv`; failed or risky orders go to NEEDS_REVIEW.csv"),
    ("Glue the instrument and the strip on the back; stick on the hanger or set it in the stand", "Customer",
     "About 10 minutes + 30 minutes under a book"),
]


def _components():
    """3D only: sawtooth hanger on the back, felt dots, clear plate stand ledges in front of the bottom edge."""
    return [
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu", [Pose((-20.0, TB + 0.05, BH - 30.0))],
                  note="included: self-adhesive sawtooth hanger (wall use)"),
        Component("plate_stand_ledge", "box", (22.0, 7.0, 5.0), "acrylic_clear",
                  [Pose((-52.0, -7.0, 0.0)), Pose((30.0, -7.0, 0.0))],
                  note="included: clear acrylic plate stand (front ledges; render only)"),
        Component("plate_stand_back", "box", (10.0, 3.0, 95.0), "acrylic_clear", [Pose((-5.0, TB + 0.6, 0.0))],
                  note="included: clear acrylic plate stand (back strut; render only)"),
    ]


@product
def orchestra_senior_plaque(name=NAME, section=SECTION, year=YEAR, kind=INSTRUMENT):
    ps, info = parts(name, section, year, kind)
    prod = Product(
        SLUG, "Orchestra Senior Plaque", PRICE, "award",
        f"Orchestra senior plaque, {BW:.0f} x {BH:.0f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in): a walnut "
        f"{info['label'].lower()} silhouette ({info['width']:.0f} x {info['height']:.0f} mm, f-holes cut through, "
        f"strings, bridge and tailpiece engraved) layered on a birch back, with a birch name strip engraved "
        f"\"{name}\" / \"{section}\" / \"{year}\". 3 laser parts glued by the customer; stands in the included "
        f"plate stand or hangs on the sawtooth hanger.",
        ps, components=_components(), camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["1 x wood-glue sachet, ~3 ml (Titebond II or similar)",
                  "1 x self-adhesive sawtooth hanger, ~40 mm (no nails)",
                  "4 x clear felt bumper dots 8 mm",
                  "1 x clear acrylic plate stand, ~100 mm (for shelf display)",
                  "Printed card: assembly steps"],
        assembly=[
            "Lay the birch back flat. Dry-fit the strip: bottom edge 8 mm above the back's bottom edge, centred "
            "(7 mm of back showing each side). Glue it on (thin dots, keep 3 mm from its edges).",
            f"Glue the walnut {info['label'].lower()} on: centred, its endpin tip just touching the strip's top edge "
            "(scroll 6 mm below the top edge). Keep glue off the f-hole openings. Wipe squeeze-out with a damp "
            "cloth and leave it flat under a book for 30 minutes.",
            "Shelf: stick 2 felt dots on the back near the bottom corners and set the plaque in the clear plate stand.",
            "Wall: peel and stick the sawtooth hanger centred on the back, about 30 mm below the top edge; put the "
            "other 2 felt dots near the bottom corners so it hangs flat.",
        ],
        sample_text=f"{name} / {section} / {year}",
        personalization="NAME (12 mm caps, up to ~14 characters), SECTION / CHAIR line (9.5 mm caps, up to ~17, "
                        "e.g. PRINCIPAL CELLO, 2ND VIOLIN, CONCERTMASTER), CLASS line (9.5 mm caps, e.g. CLASS OF "
                        "2027), INSTRUMENT (cello, violin, viola, double bass). ALL CAPS; letters A-Z, digits, "
                        "space . ' - &. Lines never shrink: too-long text -> NEEDS_REVIEW.",
    )
    prod._hw_cost = HW_COST
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="build_priority_61: market $54-60, ceiling $68, BUILD-AT-PRICE $64 (ALL CAPS)",
                     hw_note="(glue sachet + sawtooth hanger + felt dots + plate stand) ")


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
LONG = ("MAXIMILIAN ORTIZ", "PRINCIPAL CELLIST", "CLASS OF 2027")   # 16 / 17 / 13 characters: every line full


def cost_report(price=PRICE, name=NAME, section=SECTION, year=YEAR, kind=INSTRUMENT, verbose=True):
    import costing
    import products as PR
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = orchestra_senior_plaque(name, section, year, kind)
        p.price = price
        return p
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [one]                            # full registry fails (KeyError 'ivory_3'): ours only
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    prows = [r for r in prows if r["slug"] == SLUG]
    prods = [p for p in prods if p.slug == SLUG]
    c = costing.product_costs(prows, prods)[0]
    var = c["fab_variable"]
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u10_floor = max(var * 10, PONOKO_FLOOR) / 10 + EXTRAS[0] + fee
    m_floor = (price - u10_floor) / price * 100
    eng = sum(r["engrave_sqin"] * r["qty"] for r in prows)
    if verbose:
        print(f"[{name} / {section} / {year} / {kind}] price ${price:.0f}  fab ${var:.2f}  unit@10 "
              f"${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%  (qty1 ${c['unit_cost_qty1']}, "
              f"{c['margin_pct_qty1']}%)  engraved {eng:.2f} sq in")
        print(f"   Ponoko-only with $50 floor: unit@10 ${u10_floor:.2f}  margin {m_floor:.1f}%  "
              f"(floor binds: {var * 10 < PONOKO_FLOOR})")
        for r in prows:
            cost, br = costing.part_cost(r)
            print(f"   {r['part']:10s} {r['material']:9s} {r['w_in']}x{r['h_in']} in  cut {r['cut_in']} in  "
                  f"eng {r['engrave_sqin']} sqin  -> ${cost:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items()))
    return c, u10_floor, m_floor, eng


def sheet(path=None):
    """Proof sheet of the instrument library (walnut over birch, as cut)."""
    from PIL import Image, ImageDraw
    path = path or os.path.join(ROOT, "06_Production_Files", SLUG, "instrument_library.png")
    S = 3.0
    cells = []
    for k in INSTRUMENTS:
        sil, eng, info = instrument(k)
        im = Image.new("RGB", (int(BW * S) + 20, int(BH * S) + 50), "white")
        d = ImageDraw.Draw(im)

        def f(c):
            return [((x + BW / 2) * S + 10, (BH - y) * S + 40) for x, y in c]
        for geo, col, hole in ((G.rrect(BW, BH, BR, -BW / 2, 0.0), (226, 200, 160), (226, 200, 160)),
                               (strip_shape(), (236, 214, 176), (236, 214, 176)),
                               (sil, (110, 58, 30), (226, 200, 160)), (eng, (50, 22, 10), (110, 58, 30))):
            for p in G.polys(geo):
                d.polygon(f(p.exterior.coords), fill=col)
                for r in p.interiors:
                    d.polygon(f(r.coords), fill=hole)
        d.text((10, 10), f"{k}: {info['width']:.0f} x {info['height']:.0f} mm", fill="black")
        cells.append(im)
    W = sum(c.size[0] for c in cells) + 20 * len(cells)
    out = Image.new("RGB", (W, cells[0].size[1]), "white")
    x = 0
    for c in cells:
        out.paste(c, (x, 0))
        x += c.size[0] + 20
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print("->", path)


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
    cost_report(name=LONG[0], section=LONG[1], year=LONG[2])
    for k in INSTRUMENTS:
        if k != INSTRUMENT:
            cost_report(kind=k, section="PRINCIPAL " + k.split()[-1].upper())
    print("checks (default):", {k: round(v, 2) for k, v in checks(parts()[0]).items()})
    print("checks (long):", {k: round(v, 2) for k, v in checks(parts(*LONG)[0]).items()})
    for k in INSTRUMENTS:
        print(f"checks ({k}):", {kk: round(v, 2) for kk, v in checks(parts(kind=k)[0]).items()})
elif __name__ == "__main__" and "--sheet" in sys.argv:
    sheet()
