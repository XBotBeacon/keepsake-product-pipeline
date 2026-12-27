"""Round 17 kit (#213): pet profile plaque, "Their profile, exactly."

Concept (09_Ideabook/concepts/round17/PROMPT.md #213, written, no image): the customer's side-on photo of their pet
is traced to a silhouette and cut as a layered piece: a walnut silhouette over a slightly larger birch outline
(a 2.5 mm halo), on a round birch base of about 7 in, engraved with the name in an arc ("BISCUIT") and the line
"GOOD BOY · 2015–2026" (or "BEST GIRL", the customer's choice). It stands on a walnut foot or hangs on the wall.
Memorial-capable: warm and quiet, no clip art.

  disc    Baltic birch 6 mm (Pololu), 178 mm round (7 in). Front: the name arc (Fraunces SemiBold caps) along the
          lower rim, the dedication line (Josefin SemiBold caps), and a short engraved ground rule the halo sits on
          (it doubles as the placement guide).
  halo    Baltic birch 3 mm (Pololu): the silhouette offset outward by 2.5 mm, glued on the disc.
  pet     Walnut 3.2 mm (Ponoko): the silhouette itself, glued on the halo. ONE connected piece, every feature at
          least MIN_FEATURE mm wide (checked by a morphological opening), tiny holes filled.
  foot    Walnut 6.4 mm (Ponoko): one plate with a through slot; the disc drops in and rests on the table.
          Wall option: two removable adhesive picture-hanging strips on the back of the disc.

THE CUSTOM INPUT IS THE PRODUCT (trace_pet below):
  --art photo.png   the customer's side-on photo -> transparent PNG alpha if present, else the background colour
                    estimated from the photo's border and an Otsu threshold on the colour distance (or --threshold N
                    for a dark-on-light silhouette); largest blob; raster -> polygon; scaled to fit; smoothed;
                    thin legs / tails thickened to MIN_FEATURE; holes under 2.5 mm or 12 mm² filled.
  (no --art)        the drawn sample: a sitting beagle-type hound in profile (hand-placed spline points).
Fields: NAME, TAG ("GOOD BOY" / "BEST GIRL" / any short line), YEARS, MIRROR, DISPLAY (stand / wall).

    python kit_pet_profile_plaque.py --art biscuit.jpg --name BISCUIT --tag "GOOD BOY" --years 2015-2026 --order 1043
    python kit_pet_profile_plaque.py --csv orders.csv [--batch name]
        columns: order_id, art, name, tag, years, mirror, display, threshold
    python kit_pet_profile_plaque.py --cost

Blender (studio build, then this module re-dresses the scene: a sideboard and a plaster wall):
    blender -b --factory-startup --python blender_build.py -- --no-render pet-profile-plaque
    blender -b --factory-startup --python kit_pet_profile_plaque.py -- --samples 64 pet-profile-plaque
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "pet-profile-plaque"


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
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        for o in objs:
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave_burn_dark"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.05, 0.028, 0.015, 1)
                    b.inputs["Roughness"].default_value = 0.95
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        ob = bpy.data.objects.get("_backdrop")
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
        top = BB.wood("pp_sideboard", (0.56, 0.42, 0.27), (0.42, 0.30, 0.18), scale=1.0, rough=0.5, coat=0.05)
        slab("_sideboard", (1.6, 0.9, 0.03), (0.0, -0.12, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("pp_wall", (0.62, 0.58, 0.52), rough=0.95)                   # warm plaster
        slab("_wall", (2.4, 0.02, 1.4), (0.0, hi.y + 0.14, z0 + 0.6), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 28.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.7, z0 + 0.8)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.08)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.47))
        az, el = math.radians(-16), math.radians(9)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.55
        dist = span * 0.5 / (cam.data.sensor_height / 2 / cam.data.lens) if cam.data.sensor_fit == "VERTICAL" \
            else span * 0.5 / (cam.data.sensor_width * 0.75 / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.55
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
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
import json  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
import shapely  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# ------------------------------------------------------------------ personalisation (defaults = the concept)
NAME, TAG, YEARS = "BISCUIT", "GOOD BOY", "2015–2026"
DISPLAY = "stand"

# ------------------------------------------------------------------ dimensions (mm)
C = SLOT_CLEARANCE
R_DISC = 89.0                    # 178 mm (7 in) round birch base
T_DISC = model.MATERIALS["birch_6"]["t"]
HALO = 2.5                       # birch outline around the walnut
MIN_FEATURE = 2.5                # walnut 3.2: nothing narrower (legs, tail, ear tips)
EDGE = 7.0                       # halo stays this far inside the rim
GROUND_Y = -30.0                 # paws of the walnut silhouette
PET_H, PET_W = 106.0, 124.0      # silhouette fits this box (before the rim check)
RULE_W, RULE_OVER = 2.0, 8.0     # engraved ground rule under the halo, overhang each side
LINE_CAP, LINE_STEM = 5.5, 1.0   # dedication line caps / thickened stem
NAME_CAP, NAME_RB = 12.0, 77.0   # name arc caps / baseline radius
NAME_MAX_DEG = 112.0             # widest arc the name may use
FOOT = (124.0, 46.0, 10.0)       # walnut foot plate: length, depth, corner radius
T_FOOT = model.MATERIALS["walnut_6"]["t"]
FOOT_Y = 3.0                     # slot centre behind the plate centre (more plate in front: the layers lean it)


def tag_line(tag=TAG, years=YEARS):
    s = (tag or "").upper().strip()
    y = (years or "").strip().replace("-", "–")
    return f"{s} · {y}" if s and y else (s or y)


# ------------------------------------------------------------------ the drawn sample: a sitting beagle-type hound
# (x, y, corner) facing LEFT, sitting; y up, ground y = 0, ~100 units tall
_BEAGLE_PTS = [
    # nose, short square muzzle, stop, domed skull
    (3.0, 86.0, 0), (4.5, 88.6, 0), (11.5, 89.8, 0), (18.5, 91.8, 0), (22.0, 96.5, 0),
    (30.0, 100.5, 0), (39.0, 100.0, 0), (46.0, 96.5, 0),
    # nape, withers, back sloping into the rump
    (50.5, 90.0, 0), (54.0, 82.0, 0), (60.0, 74.5, 0), (67.0, 67.0, 0), (74.0, 58.5, 0), (81.0, 49.0, 0),
    (85.5, 42.5, 0), (87.5, 38.0, 0),
    # tail: a thick flag held up, curving slightly forward, brushy tip
    (88.5, 44.0, 0), (89.0, 52.0, 0), (88.6, 60.0, 0), (88.0, 66.5, 0), (88.8, 71.0, 0), (91.5, 72.6, 0),
    (94.0, 70.8, 0), (95.0, 65.0, 0), (95.6, 57.0, 0), (95.2, 48.5, 0), (93.6, 40.0, 0), (92.4, 34.0, 0),
    # haunch
    (93.0, 26.0, 0), (92.8, 17.0, 0), (90.5, 8.5, 0), (86.0, 2.8, 0), (79.0, 0.0, 1),
    # hind paw along the ground
    (48.0, 0.0, 1), (44.5, 1.5, 0), (44.2, 4.8, 0), (47.5, 7.3, 0), (54.0, 8.6, 0),
    # thigh front, belly
    (58.0, 14.0, 0), (58.5, 22.0, 0), (55.5, 29.0, 0), (48.0, 33.5, 0), (41.0, 34.0, 0),
    # front leg back edge, paw
    (37.5, 29.0, 0), (36.5, 18.0, 0), (36.5, 6.0, 0), (37.0, 1.5, 0), (35.5, 0.0, 1),
    (21.5, 0.0, 1), (18.5, 1.8, 0), (18.8, 5.0, 0), (22.0, 7.6, 0),
    # front leg front edge, deep chest
    (23.0, 18.0, 0), (22.6, 30.0, 0), (21.2, 39.0, 0), (21.0, 46.0, 0), (22.6, 51.5, 0), (26.0, 54.0, 0),
    (29.0, 55.0, 0), (29.8, 55.9, 0),
    # the long ear hanging over the throat (a small V between ear and chest)
    (27.6, 57.0, 0), (23.5, 58.6, 0), (21.6, 62.0, 0), (21.8, 67.0, 0), (23.6, 71.5, 0),
    # jaw, flews, square lip
    (22.5, 75.0, 0), (19.0, 75.6, 0), (15.5, 76.0, 0), (12.0, 75.0, 0), (8.5, 75.6, 0), (5.5, 78.0, 0),
    (3.8, 80.5, 0), (2.7, 83.0, 0),
]


def _catmull(pts, corners, n=10):
    """Closed centripetal Catmull-Rom through pts; corner points keep a sharp-ish turn."""
    P = np.array(pts, float)
    m = len(P)
    out = []
    for i in range(m):
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        if corners[i]:
            p0 = p1 - (p2 - p1) * 0.3
        if corners[(i + 1) % m]:
            p3 = p2 + (p2 - p1) * 0.3
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0), 1e-6) ** 0.5
        t2 = t1 + max(np.linalg.norm(p2 - p1), 1e-6) ** 0.5
        t3 = t2 + max(np.linalg.norm(p3 - p2), 1e-6) ** 0.5
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return [tuple(p) for p in out]


def beagle_profile(height=100.0):
    pts = [(x, y) for x, y, _ in _BEAGLE_PTS]
    cs = [c for _, _, c in _BEAGLE_PTS]
    g = Polygon(_catmull(pts, cs)).buffer(0)
    return affinity.scale(g, height / 100.0, height / 100.0, origin=(0, 0))


# ------------------------------------------------------------------ the customer's photo -> silhouette
def _otsu(v):
    h, e = np.histogram(v, 256)
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h)
    w1 = w0[-1] - w0
    m0 = np.cumsum(h * c) / np.maximum(w0, 1)
    m1 = (np.sum(h * c) - np.cumsum(h * c)) / np.maximum(w1, 1)
    return c[np.argmax(w0 * w1 * (m0 - m1) ** 2)]


def _mask_to_poly(m):
    """Binary mask (rows top->bottom) -> shapely geometry in px, y up (row runs unioned)."""
    H = m.shape[0]
    boxes = []
    for r in range(H):
        row = m[r]
        if not row.any():
            continue
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        for x0, x1 in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
            boxes.append(box(x0, H - r - 1, x1, H - r))
    return unary_union(boxes)


def trace_pet(path, mirror=False, threshold=None, long_px=700):
    """(geometry in px, y up, report). The pet is the largest foreground blob."""
    im = ImageOps.exif_transpose(Image.open(path))
    k = long_px / max(im.size)
    if k < 1:
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    rep = {"source": "customer photo", "px": list(im.size)}
    a = np.asarray(im.convert("RGBA"), np.float32)
    alpha = a[..., 3]
    if threshold is None and (alpha < 128).mean() > 0.05:
        m = alpha >= 128
        rep["method"] = "PNG transparency"
    elif threshold is not None:
        gray = np.asarray(im.convert("L"), np.float32)
        m = ndi.gaussian_filter(gray, 1.0) < threshold
        rep["method"] = f"dark-on-light threshold {threshold}"
    else:
        rgb = a[..., :3]
        bw = max(4, min(rgb.shape[:2]) // 40)
        ring = np.concatenate([rgb[:bw].reshape(-1, 3), rgb[-bw:].reshape(-1, 3),
                               rgb[:, :bw].reshape(-1, 3), rgb[:, -bw:].reshape(-1, 3)])
        bg = np.median(ring, axis=0)
        dist = ndi.gaussian_filter(np.sqrt(((rgb - bg) ** 2).sum(-1)), 1.5)
        t = _otsu(dist)
        m = dist > t
        rep["method"] = f"background colour {bg.round().astype(int).tolist()}, Otsu distance {t:.0f}"
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    if n == 0:
        raise ValueError("no pet found in the photo (empty mask)")
    sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (int(np.argmax(sizes)) + 1)
    m = ndi.binary_closing(m, iterations=3)
    m = ndi.gaussian_filter(m.astype(np.float32), 2.0) > 0.5          # soften jpeg / fur jaggies
    edge = np.concatenate([m[0], m[-1], m[:, 0], m[:, -1]])
    rep["fill"] = round(float(m.mean()), 3)
    rep["touches_border"] = round(float(edge.mean()), 3)
    if mirror:
        m = m[:, ::-1]
    g = _mask_to_poly(m)
    return g, rep


# ------------------------------------------------------------------ cleanup to cuttable walnut
def opening(g, w):
    return g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)


def thin_loss(g, w=MIN_FEATURE):
    """Share of the area narrower than w (what an opening of width w removes)."""
    return g.difference(opening(g, w * 0.98)).area / g.area


def cuttable(g, w=MIN_FEATURE, smooth=0.9):
    """Smooth, one piece, every feature >= w wide, tiny holes filled."""
    g = g.buffer(smooth, quad_segs=8).buffer(-smooth, quad_segs=8)            # close specks / notches
    g = g.buffer(-smooth * 0.6, quad_segs=8).buffer(smooth * 0.6, quad_segs=8)  # round staircase corners
    for _ in range(3):
        thin = g.difference(opening(g, w))
        thin = unary_union([p for p in G.polys(thin) if p.area > 0.05])
        if thin.is_empty:
            break
        g = unary_union([g, thin.buffer(w * 0.55, quad_segs=8)]).buffer(0)    # thicken legs / tails
    ps = G.polys(g)
    g = max(ps, key=lambda p: p.area)                                          # one connected piece
    holes = [h for h in g.interiors if Polygon(h).area >= 12.0 and not Polygon(h).buffer(-w / 2).is_empty]
    g = Polygon(g.exterior, holes)
    g = g.simplify(0.12, preserve_topology=True)
    return g.buffer(0.3, quad_segs=8).buffer(-0.3, quad_segs=8)


def place_pet(raw, height=PET_H, width=PET_W):
    """Scale raw (any units) to fit the pet box with its feet on GROUND_Y, centred; shrink until the halo
    clears the rim by EDGE."""
    x0, y0, x1, y1 = raw.bounds
    k = min(height / (y1 - y0), width / (x1 - x0))
    g = affinity.scale(raw, k, k, origin=(0, 0))
    for _ in range(30):
        x0, y0, x1, y1 = g.bounds
        g = affinity.translate(g, -(x0 + x1) / 2, GROUND_Y - y0)
        rim = Point(0, 0).buffer(R_DISC - EDGE, 128)
        if rim.contains(g.buffer(HALO)):
            break
        g = affinity.scale(g, 0.97, 0.97, origin=((x0 + x1) / 2, y0))
    return g


def pet_geometry(art=None, mirror=False, threshold=None):
    """(walnut silhouette in mm on the disc, report)."""
    if art:
        raw, rep = trace_pet(art, mirror, threshold)
    else:
        raw = beagle_profile(100.0)
        if mirror:
            raw = affinity.scale(raw, -1, 1, origin=(0, 0))
        rep = {"source": "drawn sample (sitting beagle-type hound, spline profile)"}
    g = place_pet(raw)
    g = cuttable(g)
    g = place_pet(g)          # re-centre after cleanup
    x0, y0, x1, y1 = g.bounds
    rep["size_mm"] = [round(x1 - x0, 1), round(y1 - y0, 1)]
    rep["thin_loss"] = round(thin_loss(g), 4)
    rep["pieces"] = len(G.polys(g))
    rep["holes"] = sum(len(p.interiors) for p in G.polys(g))
    return g, rep


# ------------------------------------------------------------------ engraving
def arc_text(s, font, cap, rb, max_deg=NAME_MAX_DEG, tracking=1.6):
    """Text along the lower rim, reading left to right, letters upright (tops toward the centre).
    rb = baseline radius."""
    g = G.text(s, font, cap, 0, 0, "center", tracking)
    rm = rb - cap * 0.5
    w = g.bounds[2] - g.bounds[0]
    if math.degrees(w / rm) > max_deg:
        k = math.radians(max_deg) * rm / w
        g = affinity.scale(g, k, k, origin=(0, 0))
    g = g.segmentize(0.4)

    def f(c):
        phi = c[:, 0] / rm
        r = rb - c[:, 1]
        return np.column_stack([r * np.sin(phi), -r * np.cos(phi)])
    return shapely.transform(g, f).buffer(0)


def line_geom(line, y):
    g = G.text(line, "engrave_sans", LINE_CAP, 0, y, "center", tracking=1.1, max_w=118)
    stem = 0.16 * LINE_CAP
    if stem < LINE_STEM:
        g = g.buffer((LINE_STEM - stem) / 2, quad_segs=4)
    return g


def disc_engraving(halo, name, line):
    hx0, hy0, hx1, _ = halo.bounds
    rule = G.rect(hx1 - hx0 + 2 * RULE_OVER, RULE_W, hx0 - RULE_OVER, hy0 - RULE_W)
    rule = rule.buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)     # soft ends
    ly = hy0 - RULE_W - 9.5 - LINE_CAP
    parts = [rule, line_geom(line, ly)] if line else [rule]
    if name:
        deg = NAME_MAX_DEG
        arc = arc_text(name.upper().strip(), "display", NAME_CAP, NAME_RB, deg)
        while arc.bounds[3] > ly - 4.0 and deg > 40:                   # a long name: keep its ends under the line
            deg -= 4
            arc = arc_text(name.upper().strip(), "display", NAME_CAP, NAME_RB, deg)
        parts.append(arc)
    return unary_union(parts), rule, ly


# ------------------------------------------------------------------ parts
def build_parts(pet, name, line, display):
    halo = pet.buffer(HALO, quad_segs=10)
    halo = Polygon(halo.exterior, [h for h in halo.interiors if not Polygon(h).buffer(-MIN_FEATURE / 2).is_empty])
    eng, rule, ly = disc_engraving(halo, name, line)
    disc = Point(0, 0).buffer(R_DISC, 180)
    zc = R_DISC                             # stand: the disc rests on the table through the foot's slot
    yb = FOOT_Y + T_DISC / 2                # disc back face
    parts = [
        Part("disc", "birch_6", disc, engrave=eng, poses=[upright(0, yb, zc)], engrave_render="eng_dark",
             note=(f"Baltic birch 6 mm, {2 * R_DISC:.0f} mm round. FRONT engraved (dark raster): the name arc "
                   f"\"{name}\" ({NAME_CAP:.0f} mm caps, Fraunces SemiBold), the line \"{line}\" "
                   f"({LINE_CAP} mm caps, Josefin SemiBold), and the {RULE_W:.0f} mm ground rule that places the "
                   f"halo. Wall option: 2 adhesive picture strips on the back.")),
        Part("halo", "birch_3", halo, poses=[upright(0, yb - T_DISC, zc)],
             note=f"Baltic birch 3 mm: the pet's silhouette offset {HALO} mm. Glue on the disc, its paws on the "
                  "engraved ground rule, equal rule showing at each end."),
        Part("pet", "walnut_3", pet, poses=[upright(0, yb - T_DISC - model.MATERIALS['birch_3']['t'], zc)],
             note=f"Walnut 3.2 mm: the silhouette, one piece, features >= {MIN_FEATURE} mm. Glue centred on the "
                  f"halo (an even {HALO} mm birch border all round)."),
    ]
    if display == "stand":
        L, D, r = FOOT
        chord = 2 * math.sqrt(R_DISC ** 2 - (R_DISC - T_FOOT) ** 2)
        sl = chord + 0.4
        foot = G.rrect(L, D, r, -L / 2, -D / 2).difference(
            G.rect(sl, T_DISC + C, -sl / 2, FOOT_Y - (T_DISC + C) / 2))
        parts.append(Part("foot", "walnut_6", foot, poses=[flat(0, 0, 0)],
                          note=f"Walnut 6.4 mm, {L:.0f} x {D:.0f} mm, one {sl:.1f} x {T_DISC + C:.2f} mm through "
                               "slot. The disc drops in and rests on the table; the slot's ends hold it upright."))
    return parts, halo, rule, ly


# ------------------------------------------------------------------ cost
STRIP_COST, BOX_COST = 0.80, 4.50
PRICE = 69
MARKET = ("custom pet silhouette / memorial plaques on Etsy: layered wood pet silhouettes from a photo sell for about "
          "$40-90; a two-wood layered piece with a stand sits mid-to-upper")

TOUCH = [
    ("Customer uploads one side-on photo of the pet (whole body, standing or sitting, plain background if possible; "
     "a cut-out PNG is best), and types name / line / years, stand or wall", "Customer",
     "Order form; the module flags a photo where the pet touches the frame edge or the mask looks wrong"),
    ("Run the module with `--art` (or `--csv` for the week); look at the proof PNG and email it for approval",
     "Andrew", "~3 min per order: the trace is automatic; a busy background needs a quick cut-out PNG first"),
    ("Cut + engrave the birch disc; cut the birch halo", "Pololu", "Birch 6 + 3 mm, one dark raster engrave"),
    ("Cut the walnut silhouette and the walnut foot", "Ponoko", "Walnut 3.2 + 6.4 mm, cut only"),
    ("Adhesive picture strips, glue sachet, kit box + card", "Hardware supplier / packer", "Drop-shipped"),
    ("Glue halo on disc, pet on halo; stand in the foot or hang", "Customer", "Wood glue, 20 min under books"),
]


def notes_head(name, line, rep, pet, display):
    src = rep.get("source")
    how = (f"Traced from the customer's photo ({rep.get('method')}; mask fill {rep.get('fill')}, touches border "
           f"{rep.get('touches_border')})." if rep.get("method") else f"{src}.")
    return f"""Round 17 kit #213, built from the WRITTEN concept (no concept image, no Codex, no image API). The custom part is the product: the pet's own profile.

## How an order is made
1. **The customer sends** one side-on photo of the pet (the whole pet in frame, standing or sitting, ideally against a plain wall or floor; a phone "lift subject" cut-out PNG is best), the name, the line (GOOD BOY / BEST GIRL / their own, about 14 characters) and the years, and picks stand or wall, and which way the pet faces (mirror).
2. **Run:** `python kit_pet_profile_plaque.py --art biscuit.jpg --name BISCUIT --tag "GOOD BOY" --years 2015-2026 --order 1043` (add `--mirror`, `--display wall`, or `--threshold 120` for a dark silhouette on white), or put the week's orders in a CSV (copy `example_orders.csv` in this folder) and run `--csv orders.csv`. trace_pet uses the PNG's transparency if it has one, else estimates the background colour from the photo's border and splits pet from background with an Otsu threshold; it keeps the largest blob, turns it into a polygon, scales it to fit ({PET_W:.0f} x {PET_H:.0f} mm box, the {HALO} mm halo at least {EDGE:.0f} mm inside the rim), smooths it, thickens every leg, tail or ear tip narrower than {MIN_FEATURE} mm, fills holes under {MIN_FEATURE} mm or 12 mm², and keeps one connected piece. Out come per-order DXF/SVG files for the disc (CUT + ENGRAVE), the halo, the pet and the foot, a proof PNG, and a manifest line with the thin-feature check.
3. **To the fabricators:** the disc and halo files to Pololu (birch, one engrave); the pet and foot files to Ponoko (walnut, cut only). Both ship to the packer.

**This order.** {how} Silhouette {rep['size_mm'][0]:.0f} x {rep['size_mm'][1]:.0f} mm, {rep['pieces']} piece, {rep['holes']} hole(s); thin-feature check: {rep['thin_loss'] * 100:.2f} % of the walnut narrower than {MIN_FEATURE} mm (limit 1 %). Name "{name}", line "{line}", display: {display}.

**Construction.** Disc: birch 6 mm, {2 * R_DISC:.0f} mm, engraved. Halo: birch 3 mm, the silhouette + {HALO} mm, glued on the disc with its paws on the engraved ground rule (the rule shows {RULE_OVER:.0f} mm at each end, so the customer can centre it by eye). Pet: walnut 3.2 mm, glued on the halo with an even birch border. Foot: one walnut 6.4 mm plate with a through slot as long as the disc's chord {T_FOOT} mm up, so the disc drops in, rests on the table and is held by the slot's ends. Wall: two adhesive picture strips on the back (no nails, no keyhole in the 6 mm ply).

**Vendor split.** Pololu: the birch disc (cut + engrave) and the birch halo, because Pololu has birch and engraving. Ponoko: the walnut silhouette and the walnut foot, because Pololu has no walnut. Two parcels meet at the packer; for a one-vendor build, Ponoko also stocks birch ply (slightly dearer). Strips and glue drop-shipped.

**Engraving.** Only the disc is engraved: the name arc (Fraunces SemiBold, {NAME_CAP:.0f} mm caps, stems about 2.4 mm), the line (Josefin SemiBold {LINE_CAP} mm caps thickened to a {LINE_STEM} mm stem) and a {RULE_W:.0f} mm ground rule. One dark raster pass. No clip art, no paw prints: the profile carries it."""


def build(art=None, name=NAME, tag=TAG, years=YEARS, mirror=False, display=DISPLAY, threshold=None, price=PRICE):
    if display not in ("stand", "wall"):
        raise ValueError("display must be stand or wall")
    line = tag_line(tag, years)
    pet, rep = pet_geometry(art, mirror, threshold)
    parts, halo, rule, ly = build_parts(pet, name.upper().strip(), line, display)
    H = 2 * R_DISC
    summary = (f"Pet profile plaque, {2 * R_DISC:.0f} mm ({2 * R_DISC / 25.4:.0f} in) round, {H:.0f} mm "
               f"({H / 25.4:.1f} in) tall on a {FOOT[0]:.0f} x {FOOT[1]:.0f} mm walnut foot. The pet's own side-on "
               f"silhouette, traced from the customer's photo, in walnut over a {HALO} mm birch halo on a round birch "
               f"base engraved \"{name}\" in an arc and \"{line}\". Stands on the walnut foot or hangs on the wall.")
    assembly = [
        "Lay the round birch disc face up. Find the short engraved line under where the pet sits: that is the "
        "ground the pet stands on.",
        "Spread a thin film of wood glue on the back of the birch outline (the larger, pale silhouette). Set it on "
        "the disc with its paws resting along the top edge of the engraved line and the same length of line "
        "showing at each end. Press for a minute.",
        "Glue the walnut silhouette on top of the birch outline so an even pale border shows all round. Weigh the "
        "whole disc down with a few books for 20 minutes; wipe any squeeze-out with a damp cloth.",
        "To stand it: set the walnut foot on a shelf and drop the disc straight down into the slot, pet facing "
        "out, until the disc touches the shelf. To hang it: press the two adhesive picture strips on the back, "
        "near the top, and hang it level.",
        "Dust with a dry soft cloth. Keep it out of strong sun so the walnut keeps its colour.",
    ]
    hw = ["2 x removable adhesive picture-hanging strip pairs (wall option)",
          "Wood glue, small sachet (halo on disc, pet on halo)"]
    prod = Product(SLUG, "Pet Profile Plaque", price, "memorial", summary, parts, camera="front_3q", priority=1,
                   hardware=hw, assembly=assembly, sample_text=f"{name}  |  {line}",
                   personalization=(
                       "ART = 1 side-on photo of the pet (whole pet, plain background or a cut-out PNG), MIRROR to "
                       "face it the other way; NAME (arc, ~10 letters), TAG (GOOD BOY / BEST GIRL / own, ~14 "
                       "characters), YEARS; DISPLAY stand / wall. CSV batch: python kit_pet_profile_plaque.py --csv "
                       "orders.csv"))
    prod._hw_cost = STRIP_COST + 0.40
    prod = XA.finish(prod, price, notes_head(name, line, rep, pet, display), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=f"(adhesive strips ${STRIP_COST:.2f}, glue sachet $0.40) ")
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price.** ${price} (a guess at the Etsy market: {MARKET}); 50% at batch 10 would need "
                           f"${p50:.0f}. The wall version (no foot) costs about $6 less to make.\n")
    prod._p50, prod._rep, prod._pet, prod._halo = p50, rep, pet, halo
    return prod


@product
def pet_profile_plaque():
    return build()


# ------------------------------------------------------------------ per-order files + proof + CSV batch
def proof_png(prod, path, px=5.0):
    """The disc as it will look: birch, engraving, birch halo (with a soft shadow), walnut pet."""
    from PIL import ImageDraw, ImageFilter
    S = int(2 * R_DISC * px + 40)
    o = S / 2

    def P(g):
        return [[(o + x * px, o - y * px) for x, y in p.exterior.coords] for p in G.polys(g)], \
               [[(o + x * px, o - y * px) for x, y in h.coords] for p in G.polys(g) for h in p.interiors]
    img = Image.new("RGB", (S, S), (236, 232, 224))
    d = ImageDraw.Draw(img)
    disc = [p for p in prod.parts if p.name == "disc"][0]

    def fill(g, col, hole=None):
        ext, holes = P(g)
        for e in ext:
            d.polygon(e, fill=col)
        for h in holes:
            d.polygon(h, fill=hole or (236, 232, 224))
    fill(disc.shape, (222, 196, 152))
    fill(disc.engrave, (92, 60, 36), (222, 196, 152))
    sh = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(sh)
    for e in P(affinity.translate(prod._halo, 1.2, -1.6))[0]:
        sd.polygon(e, fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img = Image.composite(Image.new("RGB", (S, S), (150, 125, 90)), img, sh)
    d = ImageDraw.Draw(img)
    fill(prod._halo, (232, 208, 166), (222, 196, 152))
    fill(prod._pet, (88, 58, 38), (232, 208, 166))
    img.save(path)


def write_order(prod, out):
    os.makedirs(out, exist_ok=True)
    for p in prod.parts:
        R.write_part_files(p, out, p.name, f"{SLUG} - {p.name} - {model.MATERIALS[p.material]['label']}")
    proof_png(prod, os.path.join(out, "proof.png"))
    json.dump({"report": prod._rep, "price": prod.price, "cost10": round(prod._cost10, 2)},
              open(os.path.join(out, "order.json"), "w", encoding="utf-8"), indent=1)


def _ok(rep):
    return rep["thin_loss"] <= 0.01 and rep["pieces"] == 1 and rep.get("touches_border", 0) <= 0.05


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        art = r.get("art") or None
        if art and not os.path.isabs(art):
            art = os.path.join(os.path.dirname(os.path.abspath(path)), art)
        rec = {"row": i, "order_id": oid, "name": "", "line": "", "pet_mm": "", "thin_loss": "", "cost10": "",
               "status": ""}
        try:
            mir = (r.get("mirror") or "").lower() in ("1", "y", "yes", "true", "x")
            thr = float(r["threshold"]) if r.get("threshold") else None
            prod = build(art, r.get("name") or NAME, r.get("tag") or TAG, r.get("years") or YEARS, mir,
                         (r.get("display") or DISPLAY).lower(), thr)
            nm = R.tag(r.get("name") or NAME)[:24]
            write_order(prod, os.path.join(out, f"{oid}_{nm}"))
            rep = prod._rep
            rec.update(name=(r.get("name") or NAME).upper(), line=prod.sample_text.split("|")[-1].strip(),
                       pet_mm="x".join(map(str, rep["size_mm"])), thin_loss=rep["thin_loss"],
                       cost10=round(prod._cost10, 2),
                       status="OK" if _ok(rep) else "CHECK: pet touches the photo edge, or thin / split outline")
        except Exception as e:  # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:40]:8} {oid} {rec['name']} {rec['line']}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Pet profile plaque: per-order cut + engrave files")
    ap.add_argument("--art", help="side-on photo of the pet (a cut-out PNG with transparency is best)")
    ap.add_argument("--mirror", action="store_true", help="flip the pet to face the other way")
    ap.add_argument("--threshold", type=float, default=None, help="dark-on-light silhouette: grey level 0-255")
    ap.add_argument("--name", default=NAME)
    ap.add_argument("--tag", default=TAG, help='"GOOD BOY", "BEST GIRL" or a short line of your own')
    ap.add_argument("--years", default=YEARS)
    ap.add_argument("--display", default=DISPLAY, choices=("stand", "wall"))
    ap.add_argument("--order", default=None, help="order id (output folder name)")
    ap.add_argument("--csv", help="columns order_id, art, name, tag, years, mirror, display, threshold")
    ap.add_argument("--batch", default=None, help="batch folder name for --csv")
    ap.add_argument("--sample", action="store_true", help="write per-order files for the drawn sample")
    ap.add_argument("--cost", action="store_true", help="cost + margin of the default order")
    a = ap.parse_args()
    if a.csv:
        man = run_csv(a.csv, a.batch)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    elif a.cost:
        p = build()
        print(f"price ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%  50% at ${p._p50:.0f}")
    elif a.art or a.sample:
        p = build(a.art, a.name, a.tag, a.years, a.mirror, a.display, a.threshold)
        oid = R.tag(a.order or "") or "order"
        out = os.path.join(ROOT, "06_Production_Files", SLUG, "orders", f"{oid}_{R.tag(a.name)[:24]}")
        write_order(p, out)
        print(f"{p._rep}\nprice ${p.price}  cost@10 ${p._cost10:.2f}  margin {p._margin10 * 100:.1f}%  "
              f"{'OK' if _ok(p._rep) else 'CHECK'}\n-> {out}")
    else:
        ap.print_help()
