"""Niche-list kit (2026-12): end-of-school class autograph apple, "MRS. CARTER'S CLASS" / "2026".

Concept: 09_Ideabook/image_queue/out/concept/class-autograph-apple/main.png - a large birch apple (~300 x 320 mm)
with a walnut stem-and-leaf layer at the top, the teacher's class name and the year engraved across the top, and
the rest left as bare birch that the kids sign in marker. Niche: end-of-school-year class autograph keepsakes
(US$25-50 group gift, median $37.50; build_priority_43 row 8). BUILD BY 15 Mar 2027 (teacher appreciation week
in May, last day of school May-Jun).

Step 0 (cost) set the size and the stack before any drawing (budget table in BUILD_NOTES.md):
  apple      Baltic birch 3 mm, ONE part: the apple body, 250 mm wide (concept ~300). Engraved: line 1 (12.5 mm caps)
             and the year (14 mm caps), each its own billed box. Everything below is bare birch for signatures.
  stem_leaf  Walnut 3.2 mm, ONE part: the curved stem and the leaf in one piece, glued on the front of the apple's
             top dimple (the stem's foot overlaps the birch ~12 mm). Plain leaf, no vein: an engraved midrib bills
             ~$1.4 (6x-inked-area rule on a tilted 70 mm line) and a 2.4 mm through-slot vein ~$0.77 of walnut cut;
             either pushes the kit under 50% at $44 (slot version: $45 at 50.5%).
  Hardware   self-adhesive sawtooth hanger + 4 felt dots + glue sachet; printed card with the paint-marker
             recommendation and a signing layout. The kids' signatures are the customer's job (marker), never
             engraved: in 3D they are a thin ink decal from <slug>.signatures.json laid on by this module's Blender
             pass, and they are not in the laser files or the BOM.
Both parts on ONE Ponoko order (vendors {"*": "Ponoko"}); Pololu is closed to new laser projects through end 2026.

    python run_kits.py class-autograph-apple
    blender -b --factory-startup --python blender_build.py -- --no-render class-autograph-apple
    blender -b --factory-startup --python kit_class_autograph_apple.py -- --samples 64 class-autograph-apple
    python kit_class_autograph_apple.py --cost
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SLUG = "class-autograph-apple"
LEAN = 9.0                        # degrees the apple leans back against the wall (the concept's pose)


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
        root = bpy.data.objects[slug]
        # ---- the signatures: marker ink decal on the birch (customer-written, not engraved)
        apple = bpy.data.objects["apple"]
        old = bpy.data.objects.get("signatures_marker_ink")
        if old is not None:
            bpy.data.objects.remove(old)
        sig = json.load(open(os.path.join(out, f"{slug}.signatures.json"), encoding="utf-8"))
        so = BB.solid_from_geojson("signatures_marker_ink", sig["mesh"], 0.04, z0_mm=sig["z0"])
        ink = BB.plain("marker_ink_black", (0.010, 0.010, 0.012), rough=0.40)
        so.data.materials.append(ink)
        so.parent = apple
        so.matrix_parent_inverse.identity()
        so["component"] = True
        so["note"] = "customer-written marker signatures (not included, not engraved)"
        # ---- photo-matched woods: warm birch and a rich walnut, as in the concept photo
        wal = BB.wood("caa_walnut", (0.15, 0.050, 0.018), (0.050, 0.015, 0.005), scale=2.0, rough=0.5, coat=0.08)
        bir = BB.wood("caa_birch", (0.78, 0.56, 0.31), (0.64, 0.43, 0.22), scale=1.6, rough=0.6)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                if s.material and s.material.name.split(".")[0] == "walnut":
                    s.material = wal
                elif s.material and s.material.name.split(".")[0] == "birch":
                    s.material = bir
        # ---- birch engraving: a deep warm brown, like the concept's burned letters
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave_burn"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    if b is not None:
                        b.inputs["Base Color"].default_value = (0.045, 0.017, 0.006, 1)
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
        top = BB.wood("caa_table", (0.50, 0.30, 0.15), (0.33, 0.19, 0.08), scale=1.0, rough=0.5, coat=0.08)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.20, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("caa_wall", (0.80, 0.77, 0.71), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.012, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 34.0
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
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 - 0.01, z0 + (hi.z - z0) * 0.50))
        az, el = math.radians(-14), math.radians(10)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.22
        dist = span * 0.5 / (cam.data.sensor_width * 0.75 / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.40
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
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation (defaults = the concept)
LINE1 = "MRS. CARTER'S CLASS"
LINE2 = "2026"
KIDS = ["Ava", "Liam", "Noah", "Emma", "Mateo", "Zoe", "Elijah", "Mia", "Lucas", "Aria", "Owen", "Chloe",
        "Leo", "Ivy", "Jack", "Nora", "Ezra", "Lily", "Sam", "Ruby", "Eli", "Maya"]

# ------------------------------------------------------------------ dimensions (mm)
W = 250.0                         # apple body width (concept ~300; Step 0: 250 fits 22-25 fine-tip signatures)
HB = 0.93 * W                     # apple body height, bottom lobes to shoulders (232.5)
FONT = "clean_bold"               # Outfit SemiBold (OFL): the concept's heavy rounded sans
CAP1, CAP2 = 12.5, 14.0           # line 1 / year caps (Step 0: 12.5/14 keeps the boxes ~6.8 sq in)
BASE1 = 0.770 * HB                # line 1 baseline (concept: caps from 0.79 to 0.875 of the body height)
LINE_GAP = 6.5                    # clear gap between the two lines (> 4 mm: each line is its own billed box)
STROKE = 2.0                      # engraving rule (bold_text thickens to at least this)
GROW = 0.10                       # embolden a touch: the concept's letters are heavy
EDGE_CLEAR = 7.0                  # text kept this far inside the apple edge
LINE2_MAX_W = 110.0               # the year line is held to this width (cost cap for "2025-2026" etc.)
AP, SL = "birch_3", "walnut_3"
TA, TS = (model.MATERIALS[m]["t"] for m in (AP, SL))

GLUE_COST = 0.15                  # ESTIMATE: wood-glue sachet (2 ml)
HANGER_COST = 0.15                # ESTIMATE: self-adhesive sawtooth hanger (bulk)
FELT_COST = 0.10                  # ESTIMATE: 4 clear felt dots
HW_COST = GLUE_COST + HANGER_COST + FELT_COST
PACK = 2.55                       # ESTIMATE: flat kraft mailer ~330 x 300 mm with stiffener + printed card
                                  # (paint-marker recommendation + signing layout on the card)
EXTRAS = (round(HW_COST + PACK, 2),
          "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, 330 x 300 flat mailer + marker-tips card")
PRICE = 44.0

# image px -> mm mapping used to lift the stem and leaf from the concept (apple 905 px wide, centre x 748,
# bottom 990, shoulders 190 px; the vertical gets the same 0.93 body ratio as the apple)
_PX = W / 905.0
_PY = HB / 800.0


def _px(x, y):
    return ((x - 748.0) * _PX, (990.0 - y) * _PY)


# ------------------------------------------------------------------ measuring
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (same method and
    calibration as the healthcare-hero / coin-plaque kits: a 2.0 mm bar reads 2.0)."""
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


# ------------------------------------------------------------------ shapes
def _catmull(pts, n=14):
    """Closed Catmull-Rom spline through pts."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


# apple body, normalised (x across the width, -0.5..0.5; y up the body height, 0..1), traced from the concept
# and evened out left/right (the photo is a 3/4 view). Counter-clockwise from the top dimple.
_APPLE = [(-0.030, 0.935), (-0.075, 0.978), (-0.170, 1.002), (-0.265, 0.996), (-0.345, 0.972), (-0.405, 0.925),
          (-0.448, 0.860), (-0.482, 0.750), (-0.498, 0.620), (-0.494, 0.480), (-0.470, 0.345), (-0.428, 0.225),
          (-0.360, 0.110), (-0.270, 0.035), (-0.170, 0.004), (-0.095, 0.010), (-0.040, 0.042), (0.012, 0.016),
          (0.090, 0.000), (0.190, 0.010), (0.290, 0.045), (0.375, 0.120), (0.440, 0.230), (0.480, 0.350),
          (0.499, 0.490), (0.497, 0.630), (0.480, 0.760), (0.445, 0.865), (0.395, 0.935), (0.320, 0.982),
          (0.225, 1.000), (0.130, 0.994), (0.045, 0.968)]


def apple_shape():
    pts = [(x * W, y * HB) for x, y in _APPLE]
    g = Polygon(_catmull(pts)).buffer(0)
    return g.simplify(0.05).buffer(0)


def stem_shape():
    """Chunky walnut stem, ~17 mm at the foot flaring to ~27 mm at the oblique top and leaning left (concept)."""
    left = [_px(724, 262), _px(719, 205), _px(707, 148), _px(690, 100), _px(672, 64), _px(668, 44)]
    top = [_px(690, 33), _px(728, 34), _px(762, 44)]
    right = [_px(770, 70), _px(774, 120), _px(778, 175), _px(781, 220), _px(782, 262)]
    P = Polygon(left + top + right).buffer(0)
    return XA.smooth(P, 5.0)


def leaf_shape():
    upper = [_px(778, 212), _px(790, 160), _px(818, 112), _px(866, 74), _px(935, 46), _px(1012, 34), _px(1075, 36),
             _px(1120, 47)]
    lower = [_px(1108, 72), _px(1072, 114), _px(1020, 156), _px(955, 186), _px(885, 205), _px(825, 216)]
    P = Polygon(_catmull(upper + lower, 10)).buffer(0)
    return P


def stem_leaf_shape():
    g = unary_union([stem_shape(), leaf_shape()])
    g = g.buffer(2.5, quad_segs=8).buffer(-2.5, quad_segs=8)       # fillet the stem-leaf join
    return G.drop_small_holes(g, 4.0).simplify(0.03).buffer(0)


# ------------------------------------------------------------------ text
def _chord(y0, y1, inset=EDGE_CLEAR):
    """Usable width of the apple between heights y0..y1, inset from the edge (centred on x = 0)."""
    band = apple_shape().buffer(-inset).intersection(box(-W, y0, W, y1))
    if band.is_empty:
        return 0.0, 0.0
    # widest x-range that is inside the apple over the whole band: intersect the two band edges' spans
    lo = max(band.intersection(box(-W, y, W, y + 0.01)).bounds[0] for y in (y0, (y0 + y1) / 2, y1 - 0.01))
    hi = min(band.intersection(box(-W, y, W, y + 0.01)).bounds[2] for y in (y0, (y0 + y1) / 2, y1 - 0.01))
    return lo, hi


def _line(s, cap, base, max_w=None):
    """Bold line centred on the apple at baseline `base`, shrunk to fit its chord (and max_w), never below
    6 mm caps; strokes >= 2 mm. Returns (geometry, cap)."""
    lo, hi = _chord(base - 1.0, base + cap + 1.0)
    room = min(hi - lo, 2 * min(-lo, hi))                # centred on x = 0
    if max_w:
        room = min(room, max_w)
    w = G.text_width(s, FONT, cap) + 0.6 * max(len(s) - 1, 0) + 2 * GROW
    f = min(1.0, room / w) if w else 1.0
    capm = cap * f
    if capm < 6.0 - 1e-6:
        raise ValueError(f"'{s}' would be {capm:.1f} mm caps (< 6 mm) in its {room:.0f} mm line")
    g = XA.bold_text(s, FONT, capm, 0.0, base, "center", 0.0, stroke=STROKE).buffer(GROW, quad_segs=4)
    ms = min_stroke(g)
    if ms < STROKE + 0.02:
        g = g.buffer((STROKE + 0.05 - ms) / 2, quad_segs=4)
    return g, capm


def engraving(line1=LINE1, line2=LINE2):
    line1 = (line1 or "").strip().upper()
    line2 = (line2 or "").strip().upper()
    if not line1:
        raise ValueError("empty line 1")
    g1, c1 = _line(line1, CAP1, BASE1)
    geoms, caps = [g1], {"line1": c1}
    if line2:
        base2 = g1.bounds[1] - LINE_GAP - CAP2
        g2, c2 = _line(line2, CAP2, base2, LINE2_MAX_W)
        dy = (g1.bounds[1] - LINE_GAP) - g2.bounds[3]   # pin the gap after any shrinking
        g2 = affinity.translate(g2, 0, dy)
        geoms.append(g2)
        caps["line2"] = c2
    eng = unary_union(geoms)
    if not apple_shape().buffer(-EDGE_CLEAR + 1.0).contains(eng):
        raise ValueError("engraving comes within 6 mm of the apple edge")
    if eng.distance(stem_leaf_shape()) < 6.0:
        raise ValueError("engraving runs under / too close to the walnut stem and leaf")
    return eng, caps


# ------------------------------------------------------------------ the signatures (customer marker, 3D only)
_SIG_CACHE = {}


def signing_area(line1=LINE1, line2=LINE2):
    eng, _ = engraving(line1, line2)
    a = apple_shape().buffer(-12.0)
    return a.intersection(box(-W, 0, W, eng.bounds[1] - 6.0))


def signatures(kids=tuple(KIDS)):
    """22 fine-tip marker signatures scattered like the concept (rows of 3-4, a little tilt)."""
    if kids in _SIG_CACHE:
        return _SIG_CACHE[kids]
    import handwriting_ink as HI
    area = signing_area()
    rows = [(138, (-70, 0, 70)), (119, (-85, -20, 50)), (100, (-75, -5, 70)), (82, (-90, -25, 40, 95)),
            (63, (-75, 5, 75)), (45, (-55, 10, 70)), (27, (-12, 50))]
    slots = []
    rng = 0
    for y, xs in rows:
        for x in xs:
            rng += 1
            slots.append((x + (rng * 37 % 13) - 6, y * HB / 232.5 + (rng * 53 % 9) - 4, ((rng * 29) % 17) - 8))
    out = []
    for i, name in enumerate(kids[:len(slots)]):
        base = HI.layout([name], cap=12.0, seed=41 + 7 * i)
        mask, org = HI.pen_ink(base, HI.PX_MM, w_min=0.55, w_max=0.95, warp_mm=2.2, seed=45 + 7 * i)
        g = HI.vectorize(mask, org, HI.PX_MM)
        x0, y0, x1, y1 = g.bounds
        sw = 44.0 + (i * 7 % 9)
        k = min(1.0, sw / (x1 - x0))
        g = affinity.scale(g, k, k, origin=(x0, y1))
        cx, cy, rot = slots[i]
        g = affinity.rotate(g, rot, origin="centroid")
        g = XA.centre_on(g, cx, cy)
        out.append(g)
    ink = unary_union(out).intersection(area)
    _SIG_CACHE[kids] = ink
    return ink


def write_signatures(ink):
    d = os.path.join(ROOT, "05_3D_Models", SLUG)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{SLUG}.signatures.json"), "w", encoding="utf-8") as f:
        json.dump({"note": "customer-written marker signatures on the bare birch (3D decal only)",
                   "z0": TA + 0.005, "mesh": model.trimesh2d(ink)}, f)


# ------------------------------------------------------------------ parts
def parts(line1=LINE1, line2=LINE2):
    eng, caps = engraving(line1, line2)
    up = (90, 0, 0)
    apple = Part("apple", AP, apple_shape(), engrave=eng, poses=[Pose((0.0, TA, 0.0), up)],
                 note="Baltic birch 3 mm apple: line 1 and the year engraved; the rest is bare birch for the "
                      "class to sign in marker.")
    sl = Part("stem_leaf", SL, stem_leaf_shape(), poses=[Pose((0.0, 0.0, 0.0), up)],
              note="Walnut 3.2 mm stem + leaf in one piece. Cut only. Glued on the front "
                   "of the apple's top dimple (the stem's foot overlaps the birch).")
    return [apple, sl], caps


def build(line1=LINE1, line2=LINE2):
    """Per-order builder (personalize.py): only the apple changes per order."""
    ps, _ = parts(line1, line2)
    return ps


HEAD = """Niche-list kit (2026-12): end-of-school class autograph apple (niche: end-of-school-year class autograph keepsakes, US$25-50 group gift, median $37.50). Concept: `09_Ideabook/image_queue/out/concept/class-autograph-apple/main.png`. BUILD BY 15 Mar 2027 (teacher appreciation week, early May; last day of school May-Jun).

Design: two laser parts. A Baltic birch 3 mm apple, 250 mm wide, with the class line ("MRS. CARTER'S CLASS", 12.5 mm caps) and the year (14 mm caps) engraved across the top in a heavy rounded sans (Outfit SemiBold, strokes >= 2 mm); everything below is bare birch for 20-25 signatures. A walnut 3.2 mm stem + leaf in ONE piece, glued on the front of the apple's top dimple (plain leaf: the concept's engraved vein is left off for cost). All exact geometry drawn here from the concept (spline apple, stem, leaf); no traced art, no Codex.

**Signatures are the customer's job**, not engraving: the class signs the bare birch with fine-tip paint markers (customer's own; the card recommends a fine 0.7-1 mm oil-based paint marker such as a black fine-tip paint pen, and shows a 4-per-row layout so 22-25 names fit). The signatures in the 3D model are a stand-in decal only.

**Size (Step 0 lever).** 250 mm instead of the concept's ~300 mm: at 300 mm the birch, the outline cut and (proportional) text cost ~$22.6 a kit, needing ~$57 for 50% (ceiling $46.88). 250 mm leaves ~27,400 sq mm of signing area: about 22-25 fine-tip signatures at ~45 x 12 mm with spacing (a 300 mm apple fits ~34).

**Vendor split.** Both parts at **Ponoko** on one order (Baltic birch 3 mm cut + engrave; solid walnut 3.2 mm cut only). Pololu is closed to new laser projects through the end of 2026; costing.py has no Ponoko route, so its figures use the Pololu-route rates as the Ponoko proxy. Ponoko's $50 per-order floor does not bind at a batch of 10 (about $16.8 x 10 = $168 of laser work). Hardware drop-shipped to the packer.

**No finishing by us or the fabricator.** Raw birch and raw walnut straight off the laser; the customer glues the stem/leaf on and sticks the hanger on."""

TOUCH = [
    ("Cut + engrave the birch apple; cut the walnut stem/leaf (one order)", "Fabricator (Ponoko)",
     "Comes off the laser finished; no sanding or finish"),
    ("Pack: apple + stem/leaf + glue sachet + sawtooth hanger + felt dots + marker-tips card in a flat mailer",
     "Ponoko (or a pack-out service)", "One kit per mailer"),
    ("Glue sachets, self-adhesive sawtooth hangers, felt dots", "Hardware supplier, drop-shipped to the packer",
     "Stock items"),
    ("Per-order text -> apple file", "personalize.py (automatic)",
     "`python personalize.py --csv orders.csv`; failed or risky orders go to NEEDS_REVIEW.csv"),
    ("Glue the stem/leaf on, collect the class's signatures in marker, stick on the hanger", "Customer",
     "Steps and marker tips on the card"),
]


def sawtooth():
    return [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                      [Pose((-20.0, TA + 1.0, HB - 40.0))], note="included: self-adhesive sawtooth hanger")]


@product
def class_autograph_apple(line1=LINE1, line2=LINE2):
    ps, caps = parts(line1, line2)
    write_signatures(signatures())
    sb = ps[1].shape.bounds
    ab = ps[0].shape.bounds
    Htot = max(sb[3], ab[3]) - ab[1]
    Wtot = max(sb[2], ab[2]) - min(sb[0], ab[0])
    prod = Product(
        SLUG, "Class Autograph Apple", PRICE, "gift",
        f"Class autograph apple, {Wtot:.0f} x {Htot:.0f} mm ({Wtot / 25.4:.1f} x {Htot / 25.4:.1f} in): a birch apple "
        f"engraved \"{line1}\" / \"{line2}\" across the top, bare birch below for the class to sign in fine-tip "
        f"paint marker, with a walnut stem and leaf. 2 laser parts, glued by the customer; leans on a shelf or "
        f"hangs on the included sawtooth hanger.",
        ps, components=sawtooth(), camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["1 x wood-glue sachet, ~2 ml (Titebond II or similar)",
                  "1 x self-adhesive sawtooth hanger, ~40 mm (no nails)",
                  "4 x clear felt bumper dots 8 mm",
                  "Printed card: assembly, signing layout and paint-marker recommendation",
                  "NOT included: the markers for the signatures (customer's own; a fine-tip paint marker is "
                  "recommended; optional add-on)"],
        assembly=[
            "Lay the birch apple flat, engraved side up. Put small dots of glue on the back of the walnut stem's "
            "lower end and on the back of the leaf where it meets the apple's top edge.",
            "Set the stem in the dip at the top of the apple so its foot covers the dip by about 12 mm and the leaf "
            "rests on the apple's right shoulder. Press, wipe any squeeze-out with a damp cloth, and leave it flat "
            "under a book for 30 minutes.",
            "Collect the signatures: each child signs the bare birch below the year with a fine-tip paint marker "
            "(practise on the card first; work row by row from the top, about four names to a row, so 20-25 fit). "
            "Let the ink dry 15 minutes.",
            "To hang: peel and stick the sawtooth hanger centred on the back, about 40 mm below the top edge. "
            "To stand: stick two felt dots on the back near the bottom and lean it on a shelf or desk.",
        ],
        sample_text=f"{line1} / {line2}",
        personalization="LINE1 (class line, default MRS. CARTER'S CLASS, up to 24 characters, shrinks to fit, "
                        ">= 6 mm caps) and LINE2 (year, default 2026, up to 9 characters, e.g. 2025-2026). "
                        "Signatures are written by the class, not engraved.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = min(caps.values()) / CAP1
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="niche list: end-of-school class autograph keepsakes US$25-50 group gift (median "
                            "$37.50); build_priority_43 estimated $44",
                     hw_note="(glue sachet + sawtooth hanger + felt dots) ")


# ------------------------------------------------------------------ cost check (costing.py, filtered registry)
PONOKO_FLOOR = 50.0


def cost_report(price=PRICE, line1=LINE1, line2=LINE2, verbose=True):
    import costing
    import products as PR
    costing.EXTRAS[SLUG] = EXTRAS                     # runtime only; the coordinator adds it to costing.py

    def one():
        p = class_autograph_apple(line1, line2)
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
    if verbose:
        print(f"costing.py: price ${c['price']}  fab ${var}  unit@10 ${c['unit_cost_batch10']}  "
              f"margin@10 {c['margin_pct_batch10']}%  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)")
        print(f"Ponoko-only with $50 floor: unit@10 ${u10_floor:.2f}  margin {m_floor:.1f}%")
        for r in prows:
            cost, br = costing.part_cost(r)
            print(f"  {r['part']:10s} {r['material']:9s} {r['w_in']}x{r['h_in']} in  cut {r['cut_in']} in  "
                  f"eng {r['engrave_sqin']} sqin  -> ${cost:.2f} " + " ".join(f"{k}={v:.2f}" for k, v in br.items()))
    return c, u10_floor, m_floor


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
