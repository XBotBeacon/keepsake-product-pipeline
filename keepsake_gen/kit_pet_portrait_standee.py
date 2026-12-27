"""Round 15 kit (#194): pet portrait standee, "BISCUIT — GOODEST BOY".

Concept (09_Ideabook/concepts/round15/PROMPT.md #194, written, no image): a full-colour illustrated portrait of a
specific golden retriever, UV printed on white acrylic and cut to the dog's outline, standing in a slotted walnut
base engraved "BISCUIT — GOODEST BOY", on a bookshelf.

  portrait  Cast acrylic, WHITE 3 mm, UV colour printed (Pololu), cut to the pet's outline + a 3 mm white border.
            A head-and-chest bust: a semi-realistic flat-vector illustration (tone bands, fur tufts and strands,
            eyes with catchlights, wet nose highlight). A tab under the chest drops into the base slot.
  base      ONE walnut slab 6.4 mm (Ponoko), rounded "pill" plate with a slot near the back, the name line
            engraved along the front between two paw prints. 4 felt pads under it.

Different from `acrylic-pet-block` (a photo ENGRAVED into a bought clear block, LED base) and
`pet-silhouette-wall-art` (a walnut wall panel with an engraved silhouette): this is a FULL-COLOUR illustrated
cut-out that stands on a shelf.

The art is a PARAMETRIC PET PORTRAIT BUILDER drawn by hand in shapely (no Codex, no font glyphs):
    BREEDS  golden_retriever, labrador, french_bulldog, tabby_cat, black_cat
    COATS   per breed (e.g. labrador yellow/black/chocolate, french_bulldog fawn/cream/brindle/black,
            tabby_cat brown/orange/grey); plus collar colour, tag, tongue, eye colour (cats), head tilt.
Personalisation (every field a parameter): NAME, TAGLINE (engraved "NAME — TAGLINE"), BREED, COAT, COLLAR,
TONGUE, EYES, TILT, SIZE (small / standard / large).
CSV batch:  python kit_pet_portrait_standee.py --csv orders.csv [--name batch]
    columns: order_id, name, tagline, breed, coat, collar, tongue, eyes, tilt, size
Preview sheet of every breed/coat without the 3D pipeline:  python kit_pet_portrait_standee.py --sheet out.png

Blender (UV print on the front face only, white acrylic edges and back, then render + GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render pet-portrait-standee
    blender -b --factory-startup --python kit_pet_portrait_standee.py -- --samples 64 pet-portrait-standee
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "pet-portrait-standee"


# ================================================================== Blender side
def _blender_main():
    """UV print on the portrait's FRONT face only (local +Z = world -Y when stood up); white acrylic on the
    edges and back. A bookshelf setting (shelf board + back panel + a few book spines), then the preview + GLB."""
    import bpy
    import json
    import bmesh
    from mathutils import Vector
    import fixkit_post as FP
    import blender_build as BB
    for slug in BB.slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(FP._meta_path(slug), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        edge = BB.plain("white_acrylic_edge", (0.86, 0.86, 0.84), rough=0.18, coat=0.2)
        uvm, prints, done = {}, [], set()
        for o in objs:
            base = o.name.split(".")[0]
            info = meta.get("uv", {}).get(base)
            if info is None:
                continue
            me = o.data
            if me.name not in done:
                done.add(me.name)
                x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
                while me.uv_layers:
                    me.uv_layers.remove(me.uv_layers[0])
                uv = me.uv_layers.new(name="UVMap")
                for li, loop in enumerate(me.loops):
                    co = me.vertices[loop.vertex_index].co
                    uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
            if base not in uvm:
                m = bpy.data.materials.new(f"uvprint_{base}")
                m.use_nodes = True
                nt = m.node_tree
                b = nt.nodes.get("Principled BSDF")
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                tex.interpolation = "Cubic"
                gam = nt.nodes.new("ShaderNodeGamma")      # render only: studio light washes prints out
                gam.inputs["Gamma"].default_value = 1.3
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.42      # UV ink on acrylic: satin
                b.inputs["Coat Weight"].default_value = 0.0
                m.diffuse_color = (0.8, 0.7, 0.5, 1)
                uvm[base] = m
                prints.append((nt, tex, b))
            if o.material_slots:
                o.material_slots[0].material = uvm[base]
            else:
                o.data.materials.append(uvm[base])
            if len(o.material_slots) < 2:
                o.data.materials.append(edge)
            else:
                o.material_slots[1].material = edge
            for poly in me.polygons:
                poly.material_index = 0 if poly.normal.z > 0.9 else 1
        sc = bpy.context.scene
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        # ---- bookshelf: shelf board, back panel, a few book spines to the right (render only, not in the GLB)
        bd = bpy.data.objects.get("_backdrop")
        if bd is not None:
            bpy.data.objects.remove(bd)

        def slab(name, size, loc, mat):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            ob = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(ob)
            ob.data.materials.append(mat)
            return ob
        shelf_w = BB.wood("shelf_oak", (0.62, 0.46, 0.30), (0.42, 0.28, 0.16), scale=3.0, rough=0.5)
        wall = BB.plain("shelf_back", (0.80, 0.76, 0.68), rough=0.85, coat=0.0)
        z0 = lo.z
        slab("_shelf", (1.4, 0.34, 0.025), (0.12, 0.08, z0 - 0.0125 - 0.0002), shelf_w)
        slab("_shelf_back", (1.4, 0.02, 0.8), (0.12, 0.20, z0 + 0.4), wall)
        books = [(0.034, 0.215, (0.16, 0.24, 0.36)), (0.026, 0.235, (0.55, 0.20, 0.14)),
                 (0.040, 0.200, (0.80, 0.70, 0.52)), (0.030, 0.225, (0.18, 0.34, 0.26)),
                 (0.024, 0.190, (0.30, 0.18, 0.28))]
        x = hi.x + 0.07
        for i, (w, h, c) in enumerate(books):
            slab(f"_book{i}", (w, 0.16, h), (x + w / 2, 0.10, z0 + h / 2),
                 BB.plain(f"book{i}", c, rough=0.7, coat=0.0))
            x += w + 0.002
        lean = slab("_book_lean", (0.03, 0.15, 0.205), (0, 0, 0), BB.plain("book_lean", (0.62, 0.48, 0.20),
                                                                         rough=0.7, coat=0.0))
        lean.rotation_euler = (0, math.radians(-14), 0)
        lean.location = (x + 0.035, 0.10, z0 + 0.0995)
        cam = sc.camera
        tgt = (lo + hi) / 2
        tgt.z = lo.z + (hi.z - lo.z) * 0.50
        span = max(hi.x - lo.x, hi.z - lo.z) * 1.75
        az, el = math.radians(-18), math.radians(11)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 70
        dist = span * 0.5 / (cam.data.sensor_width / 2 / 70)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for nt, tex, b in prints:      # GLB: true print colours straight from the texture
            nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(uvm)} UV-printed parts, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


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


# ------------------------------------------------------------------ colour + shape helpers
def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def chaikin(pts, n=4, closed=True):
    pts = [tuple(p) for p in pts]
    for _ in range(n):
        out = []
        m = len(pts)
        if not closed:
            out.append(pts[0])
        for i in (range(m) if closed else range(m - 1)):
            a, b = pts[i], pts[(i + 1) % m]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        if not closed:
            out.append(pts[-1])
        pts = out
    return pts


def blob(pts, n=4):
    return Polygon(chaikin(pts, n)).buffer(0)


def sym(half, n=4):
    """Closed smooth symmetric shape from its right half (x >= 0), listed top-centre -> bottom-centre."""
    full = list(half) + [(-x, y) for x, y in reversed(half) if x != 0]
    return blob(full, n)


def mirror(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def both(g):
    return unary_union([g, mirror(g)])


def ell(cx, cy, rx, ry, ang=0.0):
    return G.ellipse(cx, cy, rx, ry, 72, ang)


def disc(cx, cy, r):
    return Point(cx, cy).buffer(r, 24)


def stroke(pts, w, n=3):
    pts = chaikin(pts, n, closed=False) if len(pts) > 2 else pts
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round")


def _bez(p0, p1, p2, t):
    a = (1 - t) ** 2
    b = 2 * (1 - t) * t
    c = t * t
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def strand(p0, p2, w, bend=0.0, kind="lens", n=14):
    """A tapered fur stroke along a quadratic curve from p0 to p2. bend = sideways bulge as a fraction of
    the length (+ = to the left of the direction). kind 'lens' = pointed both ends (a fur strand),
    'tuft' = wide at p0, pointed at p2 (a tuft that grows out of an edge)."""
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    p1 = ((p0[0] + p2[0]) / 2 + nx * bend * L, (p0[1] + p2[1]) / 2 + ny * bend * L)
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        x, y = _bez(p0, p1, p2, t)
        x2, y2 = _bez(p0, p1, p2, min(1, t + 1e-3))
        x1, y1 = _bez(p0, p1, p2, max(0, t - 1e-3))
        tx, ty = x2 - x1, y2 - y1
        tl = math.hypot(tx, ty) or 1e-6
        qx, qy = -ty / tl, tx / tl
        if kind == "lens":
            h = w / 2 * math.sin(math.pi * t) ** 0.75
        else:
            h = w / 2 * (1 - t) ** 0.9
        left.append((x + qx * h, y + qy * h))
        right.append((x - qx * h, y - qy * h))
    return Polygon(left + right[::-1]).buffer(0)


def fringe(path, length, width, direction, spacing=None, bend=0.25, jitter=0.25, seed=1, inset=0.35):
    """Tufts growing out of a polyline `path` (a fur edge). direction = (dx, dy) unit-ish vector the tufts
    point to (or a function of the anchor point). Deterministic pseudo-random jitter so every print is equal."""
    pts = _resample(chaikin(path, 2, closed=False), spacing or width * 0.7)
    out = []
    for i, (x, y) in enumerate(pts):
        r = _rand(seed, i)
        d = direction(x, y) if callable(direction) else direction
        dl = math.hypot(*d) or 1
        L = length * (1 + jitter * (r - 0.5) * 2)
        ux, uy = d[0] / dl, d[1] / dl
        x0, y0 = x - ux * L * inset, y - uy * L * inset
        out.append(strand((x0, y0), (x0 + ux * L, y0 + uy * L), width * (0.85 + 0.3 * r),
                          bend * (1 if i % 2 else 0.6), kind="tuft"))
    return unary_union(out)


def _resample(pts, step):
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc + seg >= step:
            t = (step - acc) / seg
            a = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            out.append(a)
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            acc = 0.0
        acc += seg
    return out


def _rand(seed, i):
    v = math.sin(seed * 12.9898 + i * 78.233) * 43758.5453
    return v - math.floor(v)


def side_band(g, x_cut, side=-1, soft=0.0):
    """Part of g on one side of a vertical line (a crude terminator); side -1 = left."""
    x0, y0, x1, y1 = g.bounds
    if side < 0:
        return g.intersection(box(x0 - 1, y0 - 1, x_cut, y1 + 1))
    return g.intersection(box(x_cut, y0 - 1, x1 + 1, y1 + 1))


class Art:
    """Draw list of (geometry, rgb) painted in order; clip() keeps later strokes inside a shape."""

    def __init__(self):
        self.items = []

    def add(self, g, rgb, clip=None):
        if g is None or g.is_empty:
            return g
        if clip is not None:
            g = g.intersection(clip)
            if g.is_empty:
                return g
        self.items.append((g, tuple(rgb)))
        return g

    def transform(self, fn, start=0):
        self.items[start:] = [(fn(g), c) for g, c in self.items[start:]]

    def silhouette(self):
        return unary_union([g for g, _ in self.items]).buffer(0)


# ------------------------------------------------------------------ palettes (sRGB)
WHITE = (255, 255, 255)
COLLARS = {"red": (200, 40, 48), "navy": (36, 56, 110), "blue": (48, 112, 196), "green": (40, 130, 84),
           "teal": (24, 140, 140), "pink": (232, 104, 150), "purple": (120, 76, 170), "orange": (236, 120, 40),
           "black": (40, 40, 44), "tan": (176, 128, 78)}
TAG = {"gold": ((232, 184, 72), (180, 130, 40), (255, 236, 160)),
       "silver": ((196, 200, 206), (140, 146, 156), (246, 248, 250))}


def coat(base, light, pale, shadow, deep, ear=None, line=None, **kw):
    d = dict(base=base, light=light, pale=pale, shadow=shadow, deep=deep, ear=ear or base,
             line=line or mix(deep, (30, 16, 10), 0.4))
    d.update(kw)
    return d


COATS = {
    "golden_retriever": {
        "golden": coat((214, 148, 66), (234, 182, 102), (247, 216, 158), (178, 108, 40), (122, 64, 22),
                       ear=(196, 118, 46)),
        "light": coat((228, 184, 112), (242, 208, 148), (250, 232, 192), (196, 146, 80), (140, 92, 44),
                      ear=(214, 156, 86)),
        "red": coat((186, 98, 40), (212, 132, 66), (232, 178, 118), (150, 72, 26), (98, 44, 14),
                    ear=(166, 80, 30)),
    },
    "labrador": {
        "yellow": coat((232, 196, 136), (244, 220, 170), (250, 238, 210), (204, 160, 98), (150, 108, 58),
                       ear=(220, 176, 112)),
        "black": coat((44, 42, 46), (78, 80, 90), (112, 116, 128), (28, 26, 30), (14, 13, 15),
                      ear=(38, 36, 40), line=(10, 10, 12)),
        "chocolate": coat((112, 70, 44), (146, 98, 64), (176, 128, 90), (84, 50, 30), (54, 30, 18),
                          ear=(100, 62, 38)),
    },
    "french_bulldog": {
        "fawn": coat((214, 168, 112), (232, 196, 146), (246, 226, 192), (184, 134, 82), (130, 88, 50),
                     mask=(70, 54, 48)),
        "cream": coat((238, 222, 194), (248, 238, 220), (252, 248, 238), (214, 192, 156), (164, 140, 106),
                      mask=(206, 184, 150)),
        "brindle": coat((92, 68, 52), (124, 96, 74), (160, 130, 104), (64, 46, 36), (38, 28, 22),
                        mask=(40, 32, 30), stripes=(58, 40, 30)),
        "black": coat((48, 46, 50), (80, 82, 90), (112, 114, 124), (30, 28, 32), (16, 15, 17),
                      mask=(28, 26, 30), bib=(240, 238, 232)),
    },
    "tabby_cat": {
        "brown": coat((150, 120, 86), (186, 158, 120), (232, 216, 190), (110, 84, 58), (62, 46, 32),
                      stripe=(70, 52, 36), eye=(126, 168, 72)),
        "orange": coat((230, 150, 72), (244, 184, 112), (250, 228, 196), (200, 112, 46), (150, 76, 30),
                       stripe=(184, 92, 36), eye=(196, 168, 56)),
        "grey": coat((150, 152, 158), (184, 186, 192), (232, 232, 236), (112, 114, 122), (64, 66, 72),
                     stripe=(78, 80, 88), eye=(150, 186, 96)),
    },
    "black_cat": {
        "black": coat((40, 38, 44), (70, 74, 88), (104, 112, 132), (24, 22, 28), (12, 11, 14),
                      line=(8, 8, 10), eye=(222, 176, 44)),
    },
}
BREEDS = tuple(COATS)
DEFAULT_COAT = {"golden_retriever": "golden", "labrador": "yellow", "french_bulldog": "fawn",
                "tabby_cat": "brown", "black_cat": "black"}
NOSE = (52, 36, 34)
TONGUE, TONGUE_SH = (232, 108, 118), (192, 72, 90)
MOUTH = (78, 34, 36)


# ================================================================== the illustrations
# Every drawer works in mm at the STANDARD size: chest bottom on y = 0, x centred, ~170 mm tall. Light comes
# from the upper right, so the left side carries the shadow bands.
def _eye(A, cx, cy, rx, ry, ang, iris, rim, look=(0.0, 0.0), pupil="round", lid=None, hi=WHITE):
    """Almond eye: dark rim, iris with a lighter lower crescent, pupil, two catchlights, a heavy upper lid."""
    A.add(ell(cx, cy, rx + 1.3, ry + 1.2, ang), rim)
    ball = ell(cx, cy, rx, ry, ang)
    ix, iy = cx + look[0], cy + look[1]
    if pupil == "round":
        A.add(ell(ix, iy, ry * 1.02, ry * 1.02, ang), iris, clip=ball)
        ir = ry * 1.02
    else:
        A.add(ball, iris)
        ir = ry
    A.add(ell(ix + 0.3, iy - ir * 0.36, ir * 0.78, ir * 0.48, ang), mix(iris, (255, 236, 170), 0.35), clip=ball)
    if pupil == "round":
        A.add(disc(ix, iy + 0.2, ir * 0.5), (16, 12, 12), clip=ball)
    else:                                                            # cat: vertical slit
        A.add(ell(ix, iy, ir * 0.24, ir * 0.95), (14, 12, 12), clip=ball)
    A.add(ell(cx, cy + ry * 0.85, rx * 1.15, ry * 0.4, ang), mix(rim, iris, 0.2), clip=ball)  # lid shadow
    A.add(disc(ix + ir * 0.4, iy + ir * 0.38, ir * 0.27), hi)
    A.add(disc(ix - ir * 0.38, iy - ir * 0.38, ir * 0.11), hi)
    a = math.radians(ang)
    top = [(cx + rx * 1.06 * math.cos(t) * math.cos(a) - ry * 1.1 * math.sin(t) * math.sin(a),
            cy + rx * 1.06 * math.cos(t) * math.sin(a) + ry * 1.1 * math.sin(t) * math.cos(a))
           for t in [math.radians(v) for v in range(-10, 195, 15)]]
    A.add(stroke(top, 1.5, 2), rim)
    if lid is not None:
        A.add(stroke(top[3:-3], 1.2, 2).buffer(0.15), lid)


def _tag(A, spec, x, y):
    """Round ID tag hanging from the collar ring at (x, y)."""
    tg = TAG.get(spec.get("tag", "gold"), TAG["gold"])
    if spec.get("tag", "gold") == "none":
        return
    A.add(stroke([(x, y), (x, y - 7)], 2.4), tg[1])
    A.add(disc(x, y - 13.5, 8.2), tg[1])
    A.add(disc(x + 0.4, y - 13.1, 7.0), tg[0])
    A.add(stroke([(x - 3.6, y - 10.2), (x - 1.0, y - 7.6)], 1.6), tg[2])
    A.add(disc(x, y - 13.5, 2.0).difference(disc(x, y - 13.5, 1.1)), tg[1])


CROP = 30.0          # the busts are cut off this far up the chest (the chest is a frame, the face is the hero)


def draw_retriever(spec):
    """Golden retriever (long feathered coat) and labrador (short coat, shorter ears). Head-and-chest bust."""
    breed = spec.get("breed", "golden_retriever")
    lab = breed == "labrador"
    C = COATS[breed][spec.get("coat") or DEFAULT_COAT[breed]]
    dark = sum(C["base"]) < 400                     # black / chocolate coats: cool highlights instead of pale
    A = Art()
    base, light, pale, sh, deep, line = C["base"], C["light"], C["pale"], C["shadow"], C["deep"], C["line"]
    mid = mix(base, sh, 0.5)

    # ---------------- chest + shoulders
    body = sym([(0, 150), (32, 147), (47, 130), (55, 106), (62, 80), (69, 52), (73, 24), (76, -10), (0, -10)], 4)
    floor = box(-200, CROP, 200, 300)
    body = body.intersection(floor)
    if not lab:
        fr = fringe([(47, 126), (55, 104), (61, 82), (67, 56), (71, 30), (73, 6)], 13, 7.5, (0.55, -1.0),
                    spacing=6.0, bend=0.22, seed=3)
    else:
        fr = fringe([(50, 120), (58, 96), (64, 72)], 6, 6, (0.5, -1.0), spacing=6.5, bend=0.2, seed=3)
    body = unary_union([body, both(fr)]).intersection(floor)
    A.add(body, base)
    A.add(body.intersection(ell(-80, 40, 34, 120)), sh)                  # left side in shadow
    A.add(body.intersection(ell(-86, 40, 22, 120)), mix(sh, deep, 0.4))
    A.add(body.intersection(ell(72, 70, 14, 60)), light)                 # rim light on the right shoulder
    # chest bib + chevrons of fur
    bib = sym([(0, 100), (16, 96), (28, 76), (35, 48), (39, 20), (42, -10), (0, -10)], 4).intersection(body)
    if not lab:
        bfr = fringe([(28, 74), (34, 50), (38, 26), (40, 6)], 11, 7, (0.45, -1.0), spacing=6.5, bend=0.25, seed=7)
        bib = unary_union([bib, both(bfr)]).intersection(body)
    A.add(bib, light if not dark else mix(base, light, 0.45))
    if not dark:
        A.add(bib.intersection(ell(14, 60, 16, 40)), pale)
    rows = [(88, 4, 15), (74, 5, 17), (60, 6, 18), (47, 7, 18)] if not lab else         [(84, 3, 9), (68, 4, 10), (52, 5, 10)]
    for r, (yy, n, L) in enumerate(rows):
        for k in range(n):
            xx = (k - (n - 1) / 2) * (9.5 if not lab else 13) + (2.5 if r % 2 else -2.5)
            sgn = 1 if xx >= 0 else -1
            col = [pale, mid, light, pale][(k + r) % 4] if not dark else [light, deep, mix(base, light, 0.6), deep][(k + r) % 4]
            if lab and col == mid:
                col = mix(base, sh, 0.3)
            A.add(strand((xx, yy), (xx + sgn * (2.5 + abs(xx) * 0.12), yy - L), 2.4 if not lab else 2.0,
                         0.16 * sgn), col, clip=body)
    for sx in (-1, 1):                                                    # long side strands
        for (x0, y0) in [(52, 100), (57, 82), (61, 64), (64, 48)]:
            A.add(strand((sx * x0, y0), (sx * (x0 + 6), y0 - 20), 3.0, -0.12 * sx),
                  (mid if sx > 0 else deep) if not lab else mid, clip=body)
    # head outline (needed for the neck shadow)
    if lab:
        head = sym([(0, 170), (22, 168), (37, 160), (45, 148), (48, 135), (48.5, 122), (45, 110), (37, 100),
                    (24, 92), (10, 88.5), (0, 88)], 4)
    else:
        head = sym([(0, 171), (20, 169), (34, 162), (42, 150), (45.5, 137), (46.5, 124), (43.5, 112), (36, 101),
                    (24, 93), (10, 89), (0, 88)], 4)
    tilt = spec.get("tilt", 4.0)
    rot = (lambda g: affinity.rotate(g, tilt, origin=(0, 92))) if tilt else (lambda g: g)
    A.add(affinity.translate(rot(head), 0, -7).intersection(body), mix(base, sh, 0.7))
    A.add(affinity.translate(rot(head), 0, -2.5).intersection(body), mix(sh, deep, 0.15))
    # collar + tag
    collar = spec.get("collar", "red")
    if collar and collar != "none":
        cc = COLLARS.get(collar, COLLARS["red"])
        band = stroke([(-56, 96), (-38, 82), (-18, 75), (0, 73.5), (18, 75), (38, 82), (56, 96)], 9.0, 3)
        band = band.intersection(body)
        A.add(band, cc)
        A.add(band.difference(affinity.translate(band, 0, -2.6)), mix(cc, WHITE, 0.25))
        A.add(band.difference(affinity.translate(band, 0, 3.0)), mix(cc, (20, 10, 10), 0.35))
        A.add(band.intersection(ell(-78, 80, 40, 40)), mix(cc, (20, 10, 10), 0.3))
        _tag(A, spec, 0, 73)

    # ---------------- head (everything from here tilts together)
    h0 = len(A.items)
    if not lab:   # cheek fur spilling over the neck under the ears
        cf = fringe([(44, 116), (40, 104), (32, 96), (22, 91)], 9, 6.5, (0.25, -1.0), spacing=4.6, bend=0.25, seed=11)
        A.add(cf, base)
        A.add(mirror(cf), mid)
    A.add(head, base)
    A.add(head.intersection(ell(-50, 128, 20, 52)), sh)                  # left temple + cheek shadow
    A.add(head.intersection(ell(-54, 128, 12, 46)), mix(sh, deep, 0.35))
    A.add(head.intersection(ell(42, 150, 13, 22, -15)), light)            # right temple light
    A.add(sym([(0, 168), (9, 166), (14, 158), (10, 149), (0, 147)], 4), light)   # forehead highlight
    A.add(strand((-2, 167), (3, 151), 4.4, 0.1), pale if not dark else mix(light, pale, 0.5))
    for sx in (-1, 1):
        A.add(strand((sx * 8, 166), (sx * 20, 160), 3.2, 0.25 * sx), light if sx > 0 else mid)
        A.add(strand((sx * 26, 163), (sx * 37, 153), 3.0, 0.2 * sx), light if sx > 0 else sh)
    # eye sockets + stop
    for sx in (-1, 1):
        A.add(ell(sx * 19.5, 147.5, 12.5, 9.5, -sx * 8), mix(base, sh, 0.55 if sx < 0 else 0.4))
    A.add(strand((0, 156), (0, 138), 5.0), mid)
    # muzzle
    if lab:
        muz = sym([(0, 150), (8, 148), (14, 140), (21, 132), (28, 122), (30.5, 112), (27, 102), (16, 95.5),
                   (0, 94)], 4)
    else:
        muz = sym([(0, 151), (7, 149), (12.5, 141), (19, 133), (26.5, 123), (29, 113), (25.5, 103), (15, 96.5),
                   (0, 95)], 4)
    A.add(muz, light if not dark else mix(base, light, 0.35))
    A.add(muz.intersection(ell(-30, 112, 14, 24)), mix(base, sh, 0.35) if not dark else sh)
    A.add(sym([(0, 148), (4.5, 146), (7, 139), (6, 132), (0, 130)], 4), pale if not dark else light)
    A.add(both(ell(10.5, 121.5, 11.5, 7.5, 8)), pale if not dark else mix(base, light, 0.5))   # whisker pads
    for sx in (-1, 1):
        for (px, py) in [(7.5, 119), (11.5, 120.5), (15.5, 122), (10, 116.5), (14, 118)]:
            A.add(disc(sx * px, py, 0.55), mix(sh, deep, 0.5))
    # eyes
    for sx in (-1, 1):
        _eye(A, sx * 19.5, 147.5, 6.6, 5.0, -sx * 9, (104, 58, 26), line, look=(0.6, -0.2), lid=deep)
        A.add(strand((sx * 11, 153.5), (sx * 28, 154), 4.0, 0.22 * sx),
              (light if sx > 0 else mid) if not dark else mix(base, light, 0.7))      # brow tuft
        A.add(strand((sx * 13.5, 156.5), (sx * 25, 158.5), 2.4, 0.25 * sx), pale if not dark else light)
    # nose
    nose = sym([(0, 138.5), (7, 139), (12, 136.5), (13.2, 132), (10.5, 127.4), (4.5, 124.2), (0, 123.6)], 4)
    A.add(nose.buffer(1.1), mix(base, deep, 0.5) if not dark else deep)
    A.add(nose, NOSE)
    A.add(ell(-2.5, 135.6, 5.2, 1.9, 6), (126, 108, 108))
    A.add(disc(4.2, 136.1, 1.15), (236, 230, 230))
    for sx in (-1, 1):
        A.add(blob([(sx * 2.4, 130.6), (sx * 6.2, 131.4), (sx * 8.6, 129.2), (sx * 7.4, 127.8), (sx * 4.2, 128.4)], 2),
              (20, 14, 14))
    A.add(stroke([(0, 124.5), (0, 118.2)], 1.3), MOUTH)
    # mouth (open smile) + tongue
    if spec.get("tongue", True):
        inner = sym([(0, 118.4), (6, 114.6), (13, 113.4), (19, 115.0), (23.5, 118.6), (19.5, 109.5),
                     (11, 104), (0, 102)], 3)
        A.add(inner, MOUTH)
        A.add(inner.intersection(ell(0, 103, 16, 4)), mix(MOUTH, (255, 140, 150), 0.25))
        tg = affinity.translate(sym([(0, 112.5), (8.5, 111.5), (11.2, 103), (11.0, 94), (8.2, 88.4), (0, 86.4)],
                                    4), 1.4, 0)
        A.add(tg, TONGUE)
        A.add(tg.intersection(ell(-10, 100, 8, 16)), TONGUE_SH)
        A.add(stroke([(1.4, 109.5), (1.6, 102), (1.4, 94.5)], 1.5), TONGUE_SH)
        A.add(strand((6.4, 108.5), (8.0, 95.5), 2.6, -0.05), (250, 168, 174))
        A.add(ell(-4.2, 101, 1.5, 3.5, -8), (250, 168, 174))
        lip = [(0, 118.2), (6, 114.4), (13, 113.4), (19, 115.0), (24, 119.6)]
    else:
        lip = [(0, 118.2), (6, 115.6), (13, 115.2), (19, 116.6), (23, 119.2)]
    for sx in (-1, 1):
        A.add(stroke([(sx * x, y) for x, y in lip], 1.7), MOUTH)
        A.add(stroke([(sx * (lip[-1][0] - 1.5), lip[-1][1] + 0.4), (sx * (lip[-1][0] + 1.8), lip[-1][1] + 2.4)], 1.4),
              mix(base, deep, 0.5))
    # ---------------- ears (over the head sides)
    if not lab:
        ear = blob([(29, 165), (41, 166.5), (51, 160), (58.5, 147), (62.5, 130), (63.5, 113), (61, 100), (55.5, 92.5),
                    (48, 90.5), (43.5, 96), (41.5, 110), (40.5, 126), (38.5, 142), (33.5, 154)], 4)
        efr = fringe([(59, 140), (62.8, 122), (63, 106), (59.5, 96), (52, 91), (46, 93)], 10, 6.2,
                     lambda x, y: (0.35 if y > 100 else 0.1, -1.0), spacing=4.2, bend=0.3, seed=21)
        ear = affinity.scale(unary_union([ear, efr]), 0.94, 0.82, origin=(38, 166))
    else:
        ear = blob([(33, 166), (45, 166), (55, 158), (61, 145), (62.5, 132), (59, 122), (52, 118.5), (46, 122),
                    (42.5, 132), (39, 148), (34, 158)], 4)
    for sx in (-1, 1):
        e = ear if sx > 0 else mirror(ear)
        ec = C["ear"] if sx > 0 else mix(C["ear"], sh, 0.4)
        A.add(e.buffer(0.6), mix(sh, deep, 0.5))
        A.add(e, ec)
        A.add(e.intersection(ell(sx * 41, 125, 7.5, 34)), mix(ec, deep, 0.45))   # fold next to the cheek
        A.add(e.intersection(ell(sx * 54, 152, 9, 13, sx * 20)), light if sx > 0 else mix(ec, base, 0.5))
        if not lab:
            A.add(e.intersection(ell(sx * 60, 100, 9, 14)), mix(ec, deep, 0.25))
            for k, (a, b, w) in enumerate([((47, 156), (52, 112), 3.2), ((52, 150), (58, 116), 2.8),
                                          ((56, 140), (61, 104), 2.6), ((45, 136), (48, 100), 2.4),
                                          ((50, 124), (56, 96), 2.4)]):
                col = [light, mix(ec, deep, 0.35), pale][k % 3] if sx > 0 else [mix(ec, deep, 0.4), base, sh][k % 3]
                if dark:
                    col = [light, deep, mix(base, light, 0.5)][k % 3]
                A.add(strand((sx * a[0], a[1]), (sx * b[0], b[1]), w, 0.07 * sx), col, clip=e)
        else:
            A.add(strand((sx * 47, 160), (sx * 56, 132), 2.6, 0.08 * sx), light if sx > 0 else mid, clip=e)
    if tilt:
        A.transform(rot, h0)
    return A


DRAWERS = {"golden_retriever": draw_retriever, "labrador": draw_retriever}


def draw(spec):
    return DRAWERS[spec.get("breed", "golden_retriever")](spec)


def paint(layers, bounds, px_mm, path=None, bg=(255, 255, 255), ss=1):
    """Paint layers (in order) into a PNG covering bounds. ss = supersampling factor (anti-aliasing)."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = bounds
    k = px_mm * ss
    W, H = max(2, int(round((x1 - x0) * k))), max(2, int(round((y1 - y0) * k)))
    im = Image.new("RGB", (W, H), tuple(bg))

    def xy(c, ox, oy):
        return [((x - x0) * k - ox, (y1 - y) * k - oy) for x, y in c]
    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        gx0, gy0, gx1, gy1 = g.bounds
        ox, oy = max(0, int((gx0 - x0) * k) - 2), max(0, int((y1 - gy1) * k) - 2)
        mw, mh = min(W, int((gx1 - x0) * k) + 3) - ox, min(H, int((y1 - gy0) * k) + 3) - oy
        if mw <= 0 or mh <= 0:
            continue
        mk = Image.new("L", (mw, mh), 0)
        md = ImageDraw.Draw(mk)
        for p in G.polys(g):
            md.polygon(xy(p.exterior.coords, ox, oy), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords, ox, oy), fill=0)
        im.paste(Image.new("RGB", (mw, mh), tuple(int(v) for v in rgb)), (ox, oy), mk)
    if ss > 1:
        im = im.resize((W // ss, H // ss), Image.LANCZOS)
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return im


def _collar(A, spec, body, pts, w, tag_at, default="red"):
    collar = spec.get("collar", default)
    if not collar or collar == "none":
        return
    cc = COLLARS.get(collar, COLLARS["red"])
    band = stroke(pts, w, 3).intersection(body)
    A.add(band, cc)
    A.add(band.difference(affinity.translate(band, 0, -w * 0.28)), mix(cc, WHITE, 0.25))
    A.add(band.difference(affinity.translate(band, 0, w * 0.32)), mix(cc, (20, 10, 10), 0.35))
    A.add(band.intersection(ell(-86, tag_at[1] + 8, 40, 40)), mix(cc, (20, 10, 10), 0.3))
    _tag(A, spec, *tag_at)


def draw_frenchie(spec):
    """French bulldog: bat ears, broad flat face, big round eyes, short muzzle with a fold and heavy flews."""
    C = COATS["french_bulldog"][spec.get("coat") or DEFAULT_COAT["french_bulldog"]]
    base, light, pale, sh, deep, line = C["base"], C["light"], C["pale"], C["shadow"], C["deep"], C["line"]
    dark = sum(base) < 400
    mid = mix(base, sh, 0.5)
    A = Art()
    floor = box(-200, CROP, 200, 300)
    body = sym([(0, 120), (36, 117), (54, 104), (64, 84), (70, 62), (74, 40), (77, 20), (0, 20)], 4).intersection(floor)
    A.add(body, base)
    A.add(body.intersection(ell(-82, 50, 32, 90)), sh)
    A.add(body.intersection(ell(-88, 50, 20, 90)), mix(sh, deep, 0.4))
    A.add(body.intersection(ell(76, 70, 14, 50)), light)
    bibc = C.get("bib", pale if not dark else None)
    if bibc:
        bib = sym([(0, 92), (14, 88), (24, 70), (28, 46), (30, 20), (0, 20)], 4).intersection(body)
        A.add(bib, bibc)
        A.add(bib.intersection(ell(-26, 50, 14, 50)), mix(bibc, sh, 0.25))
    for k, (x, y) in enumerate([(-30, 84), (30, 84), (-44, 64), (44, 64), (-16, 58), (16, 58)]):   # chest folds
        s = 1 if x > 0 else -1
        A.add(strand((x, y), (x + s * 8, y - 14), 3.0, 0.2 * s), mid if x > 0 else deep, clip=body)
    if "stripes" in C:
        for k in range(9):
            x = -60 + k * 15
            A.add(strand((x, 108), (x + 6, 34), 2.6, 0.08 * (1 if k % 2 else -1)), C["stripes"], clip=body)
    head = sym([(0, 154), (22, 152), (38, 145), (47, 131), (50, 115), (48, 101), (41, 90), (27, 83), (12, 80.5),
                (0, 80)], 4)
    tilt = spec.get("tilt", 4.0)
    rot = (lambda g: affinity.rotate(g, tilt, origin=(0, 86))) if tilt else (lambda g: g)
    A.add(affinity.translate(rot(head), 0, -8).intersection(body), mix(sh, deep, 0.3))
    A.add(affinity.translate(rot(head), 0, -4).intersection(body), deep)
    _collar(A, spec, body, [(-60, 92), (-40, 78), (-18, 72), (0, 70.5), (18, 72), (40, 78), (60, 92)], 9.0, (0, 70))
    h0 = len(A.items)
    ear = blob([(18, 147), (23, 165), (31, 181), (41, 189), (50, 186), (54, 172), (53, 155), (49, 139), (40, 131)], 4)
    inner = blob([(25, 148), (29, 164), (36, 177), (43, 181), (47, 176), (48, 160), (45, 146), (38, 140)], 4)
    for sx in (-1, 1):
        e = ear if sx > 0 else mirror(ear)
        i = inner if sx > 0 else mirror(inner)
        A.add(e.buffer(0.7), deep)
        A.add(e, base if sx > 0 else mix(base, sh, 0.5))
        A.add(i, (226, 150, 146) if not dark else (150, 100, 104))
        A.add(i.intersection(affinity.translate(i, sx * 5, -3)).symmetric_difference(i).intersection(i),
              (196, 112, 112) if not dark else (110, 70, 76))
        A.add(strand((sx * 48, 150), (sx * 45, 182), 2.4, 0.1 * sx), light if sx > 0 else mid, clip=e)
    A.add(head, base)
    if "stripes" in C:
        for k in range(7):
            x = -40 + k * 13
            A.add(strand((x, 150), (x * 1.15 + 3, 96), 2.2, 0.1 * (1 if k % 2 else -1)), C["stripes"], clip=head)
    A.add(head.intersection(ell(-54, 118, 20, 48)), sh)
    A.add(head.intersection(ell(-58, 118, 12, 44)), mix(sh, deep, 0.35))
    A.add(head.intersection(ell(46, 136, 12, 20, -15)), light)
    A.add(sym([(0, 151), (8, 149), (12, 140), (8, 130), (0, 128)], 4), light)
    if dark and "bib" in C:                       # black + white blaze
        A.add(sym([(0, 150), (3.5, 146), (5, 132), (4, 124), (0, 122)], 4), C["bib"])
    for sx in (-1, 1):                             # forehead wrinkles
        A.add(strand((sx * 4, 140), (sx * 13, 133), 2.4, -0.25 * sx), mid)
    A.add(strand((-6, 145), (6, 145), 2.0, -0.3), mid)
    # mask / muzzle
    muz = sym([(0, 120), (12, 119), (22, 113), (27, 103), (25, 93), (15, 86), (0, 84)], 4)
    mask = C.get("mask", deep)
    A.add(ell(0, 104, 30, 22).intersection(head), mix(base, mask, 0.45))
    A.add(muz, mask)
    for sx in (-1, 1):                             # flews
        fl = ell(sx * 11, 92, 13, 9.5, sx * 10)
        A.add(fl, mix(mask, light, 0.18) if not dark else mix(mask, light, 0.3))
        A.add(fl.intersection(ell(sx * 11, 87, 13, 5)), mix(mask, deep, 0.4))
        for (px, py) in [(6, 95), (10, 96.5), (14, 97), (9, 92), (13, 93)]:
            A.add(disc(sx * px, py, 0.6), mix(mask, (0, 0, 0), 0.5))
    A.add(stroke([(-24, 113), (-14, 118.5), (0, 120.5), (14, 118.5), (24, 113)], 2.4), mix(mask, (0, 0, 0), 0.35))
    A.add(stroke([(-22, 115.5), (-12, 121), (0, 123), (12, 121), (22, 115.5)], 1.8), mix(base, mask, 0.6))
    if spec.get("tongue", True):
        tg = sym([(0, 89), (5, 88.5), (6.4, 83), (5, 79.5), (0, 78.5)], 3)
        A.add(tg, TONGUE)
        A.add(stroke([(0, 87.5), (0, 81.5)], 1.2), TONGUE_SH)
    A.add(stroke([(-12, 88.5), (-5, 88.8), (0, 90.5), (5, 88.8), (12, 88.5)], 1.6), MOUTH)
    nose = sym([(0, 112.5), (8, 112.5), (11, 109.5), (10, 105), (5, 102.4), (0, 102)], 4)
    A.add(nose.buffer(0.8), (24, 18, 18))
    A.add(nose, NOSE)
    A.add(ell(-2.5, 110.3, 4.5, 1.5, 5), (126, 108, 108))
    A.add(disc(3.8, 110.6, 1.0), (236, 230, 230))
    for sx in (-1, 1):
        A.add(ell(sx * 5.2, 106, 2.6, 1.3, sx * 25), (20, 14, 14))
    A.add(stroke([(0, 102.4), (0, 90.5)], 1.2), mix(mask, (0, 0, 0), 0.5))
    # big round eyes, wide set
    for sx in (-1, 1):
        A.add(ell(sx * 22, 123.5, 11.5, 10.5), mix(base, sh, 0.5 if sx < 0 else 0.35))
        _eye(A, sx * 22, 123.5, 7.8, 7.3, 0, (70, 42, 26), line, look=(0.5, -0.4), lid=deep)
        A.add(strand((sx * 13, 133.5), (sx * 31, 134), 3.0, 0.25 * sx), light if sx > 0 else mid)
    if tilt:
        A.transform(rot, h0)
    return A


def draw_cat(spec):
    """Cat bust (tabby or black): round head, cheek ruff, tall ears with tufts, almond eyes with slit pupils."""
    breed = spec.get("breed", "tabby_cat")
    C = COATS[breed][spec.get("coat") or DEFAULT_COAT[breed]]
    base, light, pale, sh, deep, line = C["base"], C["light"], C["pale"], C["shadow"], C["deep"], C["line"]
    dark = sum(base) < 200
    stripe = C.get("stripe")
    mid = mix(base, sh, 0.5)
    A = Art()
    floor = box(-200, CROP, 200, 300)
    body = sym([(0, 112), (28, 108), (44, 94), (54, 74), (60, 54), (64, 30), (66, 20), (0, 20)], 4)
    fr = fringe([(44, 94), (54, 74), (60, 52), (63, 34)], 9, 7, (0.6, -1.0), spacing=6, bend=0.25, seed=5)
    body = unary_union([body, both(fr)]).intersection(floor)
    A.add(body, base)
    A.add(body.intersection(ell(-74, 50, 30, 90)), sh)
    A.add(body.intersection(ell(66, 70, 12, 50)), light)
    bibc = pale if not dark else mix(base, light, 0.35)
    bib = sym([(0, 92), (16, 88), (26, 70), (30, 46), (32, 20), (0, 20)], 4)
    bfr = fringe([(26, 72), (30, 52), (32, 34)], 10, 7, (0.4, -1.0), spacing=6, bend=0.3, seed=9)
    bib = unary_union([bib, both(bfr)]).intersection(body)
    A.add(bib, bibc)
    if stripe:                                     # tabby "necklaces" across the chest
        for k, y in enumerate([82, 64, 46]):
            for sx in (-1, 1):
                A.add(strand((sx * 66, y + 10), (sx * 22, y - 6), 4.2 - k * 0.5, -0.12 * sx), stripe, clip=body)
    for k, (x, y) in enumerate([(-10, 86), (8, 80), (-4, 66), (14, 60), (-14, 54), (4, 44)]):
        A.add(strand((x, y), (x + (3 if x > 0 else -3), y - 13), 2.2, 0.15), light if not dark else mid, clip=bib)
    head = sym([(0, 150), (20, 148.5), (34, 141), (43, 128), (47, 113), (46, 101), (40, 91), (28, 83.5), (14, 80),
                (0, 79)], 4)
    tilt = spec.get("tilt", 4.0)
    rot = (lambda g: affinity.rotate(g, tilt, origin=(0, 84))) if tilt else (lambda g: g)
    A.add(affinity.translate(rot(head), 0, -7).intersection(body), mix(sh, deep, 0.3))
    _collar(A, spec, body, [(-52, 88), (-34, 77), (-16, 72), (0, 71), (16, 72), (34, 77), (52, 88)], 7.0, (0, 70),
            default="none")
    h0 = len(A.items)
    # ears (behind the head)
    ear = blob([(14, 146), (24, 166), (33, 180), (38, 182), (42, 176), (45, 158), (46, 136)], 3)
    inner = blob([(20, 145), (28, 162), (35, 173), (38.5, 172), (40.5, 160), (41, 141)], 3)
    for sx in (-1, 1):
        e = ear if sx > 0 else mirror(ear)
        i = inner if sx > 0 else mirror(inner)
        A.add(e.buffer(0.6), deep)
        A.add(e, base if sx > 0 else mix(base, sh, 0.45))
        A.add(i, (232, 160, 160) if not dark else (88, 74, 86))
        A.add(i.intersection(ell(sx * 26, 150, 8, 14)), (206, 124, 128) if not dark else (60, 50, 60))
        for k in range(3):
            A.add(strand((sx * (30 + k * 2.5), 146 + k * 3), (sx * (32 + k * 3), 166 + k * 4), 1.4, 0.15 * sx),
                  pale if not dark else (120, 122, 136), clip=e.buffer(-0.5))
    # cheek ruff
    ruff = fringe([(44, 118), (47, 104), (43, 92), (33, 84), (20, 80)], 10, 7.5,
                  lambda x, y: (1.0 if y > 100 else 0.6, -0.5 if y > 100 else -1.0), spacing=4.5, bend=0.3, seed=13)
    A.add(both(ruff), base)
    A.add(mirror(ruff), mid)
    A.add(head, base)
    A.add(head.intersection(ell(-52, 112, 18, 44)), sh)
    A.add(head.intersection(ell(44, 132, 11, 18, -15)), light)
    if stripe:
        for x0, x1, w, bd in [(0, 0, 3.2, 0.0), (-7, -9, 2.6, 0.12), (7, 9, 2.6, -0.12),
                              (-14, -17, 2.2, 0.15), (14, 17, 2.2, -0.15)]:   # forehead "M" bars
            A.add(strand((x0, 149), (x1, 129 + abs(x0) * 0.3), w, bd), stripe, clip=head)
        for sx in (-1, 1):
            for k, (a, b) in enumerate([((28, 116), (44, 120)), ((30, 108), (46, 108)), ((25, 101), (40, 95))]):
                A.add(strand((sx * a[0], a[1]), (sx * b[0], b[1]), 2.8 - k * 0.3, -0.15 * sx), stripe)
            A.add(strand((sx * 18, 145), (sx * 32, 136), 2.4, 0.2 * sx), stripe)
    else:
        for sx in (-1, 1):
            A.add(strand((sx * 8, 147), (sx * 24, 140), 3.0, 0.2 * sx), light if sx > 0 else mid)
            A.add(strand((sx * 30, 120), (sx * 44, 112), 2.4, 0.2 * sx), light if sx > 0 else mid)
        A.add(strand((-1, 148), (2, 132), 3.4, 0.1), light)
    # muzzle + whisker pads + chin
    A.add(ell(0, 99, 18, 12).intersection(head), mix(base, pale, 0.45) if not dark else mix(base, light, 0.2))
    for sx in (-1, 1):
        A.add(ell(sx * 6.5, 95.5, 8.5, 6.5, sx * 10), pale if not dark else mix(base, light, 0.35))
        for (px, py) in [(4.5, 96), (8, 97.5), (11.5, 97), (7, 94), (10.5, 94.5)]:
            A.add(disc(sx * px, py, 0.5), mix(sh, deep, 0.5) if not dark else (20, 20, 24))
    A.add(ell(0, 87.5, 7.5, 4.5), pale if not dark else mix(base, light, 0.25))
    # eyes
    eye_col = C.get("eye", (126, 168, 72))
    eye_col = {"green": (110, 170, 70), "amber": (222, 160, 44), "yellow": (226, 196, 60), "blue": (110, 168, 220),
               "copper": (204, 120, 50)}.get(spec.get("eyes"), eye_col)
    for sx in (-1, 1):
        A.add(ell(sx * 17.5, 116, 12.5, 9.5, sx * 12), mix(base, sh, 0.55 if sx < 0 else 0.35))
        _eye(A, sx * 17.5, 116, 9.0, 6.6, sx * 12, eye_col, line, look=(0.3, 0), pupil="slit", lid=deep)
    # nose + mouth
    nose = sym([(0, 104.5), (4.5, 104.5), (5.6, 103), (3, 99.5), (0, 98.6)], 3)
    A.add(nose.buffer(0.6), mix(base, deep, 0.6))
    A.add(nose, (228, 140, 144) if not dark else (70, 62, 72))
    A.add(ell(-1.2, 103.2, 2.2, 0.8), (248, 196, 196) if not dark else (130, 126, 140))
    A.add(stroke([(0, 99), (0, 95.5)], 1.0), line)
    for sx in (-1, 1):
        A.add(stroke([(0, 95.5), (sx * 2.5, 93.6), (sx * 5.5, 93.8), (sx * 7.5, 95.4)], 1.1), line)
    # whiskers (printed, inside the head + ruff)
    wc = (250, 250, 248) if not dark else (190, 194, 206)
    for sx in (-1, 1):
        for k, (y0, y1) in enumerate([(97, 102), (95.5, 95), (94, 88)]):
            A.add(stroke([(sx * 12, y0), (sx * 30, (y0 + y1) / 2 + 1), (sx * 50, y1)], 0.7), wc,
                  clip=head.buffer(5))
    if tilt:
        A.transform(rot, h0)
    return A


DRAWERS.update(french_bulldog=draw_frenchie, tabby_cat=draw_cat, black_cat=draw_cat)


# ================================================================== product: portrait part, base, prints, cost
import costing  # noqa: E402
import fixkit_post  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

MAT_ART, MAT_BASE = "acrylic_white_3_uv", "walnut_6"
model.MATERIALS.setdefault(MAT_ART, dict(
    t=3.0, label="Cast acrylic, white 3 mm, UV colour printed (Pololu)", render="cream", laser=True))
R.RATE_ALIAS.setdefault(MAT_ART, "acrylic_white_3")

# ------------------------------------------------------------------ personalisation (defaults = the concept)
NAME, TAGLINE = "BISCUIT", "GOODEST BOY"
PET = dict(breed="golden_retriever", coat="golden", collar="red", tag="gold", tongue=True, tilt=4.0)
SIZES = {   # art scale, price (USD). "standard" is sized so 2 portraits sit side by side on a 12 in UV bed.
    "small": (0.70, 49), "standard": (0.86, 65), "large": (1.09, 95)}
SIZE = "standard"

BORDER = 3.0            # white acrylic border round the ink line (cut line)
OUTLINE_LW = 0.9        # outer ink line round the painted pet
TW = 6.4                # walnut base thickness
TAB_D = TW - 0.4        # tab depth (stays 0.4 mm above the base underside)
C = SLOT_CLEARANCE
FELT = 3.0
ZB = FELT + TW          # base top
YB = 12.0               # back face of the standee (the slot sits toward the back, the name in front)
BASE_D = 64.0
TEX_PX_MM, PROD_DPI = 9.0, 600
BED = (305.0, 508.0)    # Pololu UV print bed = laser sheet
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def portrait(spec, scale):
    """dict(outline (cut, with tab), body (outline without tab), layers [(geom, rgb)], tab (x0, x1), w, h) in
    part-local mm: base top at y = 0, x centred."""
    A = draw(spec)
    items = [(affinity.translate(affinity.scale(g, scale, scale, origin=(0, 0)), 0, -CROP * scale), c)
             for g, c in A.items]
    floor = box(-500, 0, 500, 500)
    items = [(g.intersection(floor), c) for g, c in items]
    sil = unary_union([g for g, _ in items]).buffer(0)
    line = COATS[spec.get("breed", "golden_retriever")][spec.get("coat") or DEFAULT_COAT[spec.get("breed",
                                                                                             "golden_retriever")]]["line"]
    ink = sil.buffer(OUTLINE_LW, quad_segs=12).intersection(floor)
    body = ink.buffer(BORDER + 4.0, quad_segs=16).buffer(-4.0, quad_segs=16)
    bx0, _, bx1, _ = sil.intersection(box(-500, 0, 500, 1.0)).bounds
    body = unary_union([body, box(bx0 - BORDER, 0, bx1 + BORDER, 6)]).intersection(floor)
    body = Polygon(max(G.polys(body), key=lambda p: p.area).exterior)
    layers = [(body, WHITE), (ink, line)] + items
    span = bx1 - bx0
    tw = round(min(110.0, 0.6 * span))
    tab = G.rect(tw, TAB_D + 0.6, -tw / 2, -TAB_D)
    outline = unary_union([body, tab]).buffer(0)
    x0, _, x1, y1 = body.bounds
    return dict(outline=outline, body=body, layers=layers, tab=(-tw / 2, tw / 2), w=x1 - x0, h=y1, x0=x0, x1=x1,
                span=span)


def paw(cx, cy, s):
    """Paw print (engraving, ~s mm tall): main pad + 4 toe beans, all >= 2 mm features."""
    g = [ell(cx, cy - s * 0.12, s * 0.3, s * 0.24)]
    for dx, dy, r in [(-0.36, 0.14, 0.12), (-0.13, 0.32, 0.125), (0.13, 0.32, 0.125), (0.36, 0.14, 0.12)]:
        g.append(ell(cx + dx * s, cy + dy * s, r * s, r * s * 1.2, -dx * 40))
    return unary_union(g)


def base_part(pf, name, tagline, scale):
    line = f"{name} — {tagline}" if tagline else name
    cap = max(6.0, round(7.5 * scale / 0.86, 1))
    pw = 9.0
    L = math.ceil(max(pf["w"] + 30, 150))
    while True:               # shrink the caps to fit the plate, down to the 6 mm rule; then widen the plate
        probe = G.text(line, "serif_bold", cap, 0, 0, "center", tracking=1.0)
        tx = probe.bounds[2] - probe.bounds[0]
        if tx + 2 * pw + 28 <= L:
            break
        if cap > 6.0:
            cap = max(6.0, cap - 0.25)
        else:
            L += 2
    L = min(L, 500)
    plate = G.rrect(L, BASE_D, 14.0, -L / 2, -BASE_D / 2)
    t0, t1 = pf["tab"]
    slot = G.rect(t1 - t0 + C, 3.0 + C, t0 - C / 2, YB - 3.0 - C / 2)
    plate = plate.difference(slot)
    ty = -BASE_D / 2 + (YB - 3.0 + BASE_D / 2) / 2 - cap / 2 - 1.0
    txt = G.text(line, "serif_bold", cap, 0, ty, "center", tracking=1.0)
    tb = txt.bounds
    eng = unary_union([txt, paw(tb[0] - pw * 0.9, ty + cap / 2, pw), paw(tb[2] + pw * 0.9, ty + cap / 2, pw)])
    return Part("base", MAT_BASE, plate, engrave=eng, poses=[flat(0, 0, FELT)],
                note=f"Walnut 6.4 mm, {L:.0f} x {BASE_D:.0f} mm rounded plate: {t1 - t0 + C:.1f} x {3 + C:.2f} mm slot "
                     f"for the portrait tab, \"{line}\" engraved ({cap:.1f} mm caps) between two paw prints. "
                     f"4 felt pads underneath"), line, cap, L


def build_parts(spec, name, tagline, size, write_uv=True, prod_dir=None):
    scale = SIZES[size][0]
    pf = portrait(spec, scale)
    base, line, cap, L = base_part(pf, name, tagline, scale)
    art = Part("portrait", MAT_ART, pf["outline"], photo=pf["body"], poses=[upright(0, YB, ZB)],
               note=f"{spec.get('breed')} ({spec.get('coat') or DEFAULT_COAT[spec.get('breed')]}) portrait, white "
                    f"cast acrylic 3 mm UV printed on the FRONT (full colour + {BORDER:.0f} mm white border), cut to "
                    f"the outline registered to the print; {pf['tab'][1] - pf['tab'][0]:.0f} x {TAB_D:.1f} mm tab")
    pdir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    os.makedirs(pdir, exist_ok=True)
    b = pf["outline"].bounds
    paint(pf["layers"], b, PROD_DPI / 25.4, os.path.join(pdir, "portrait_600dpi.png"))
    if write_uv:
        meta = fixkit_post._load(SLUG)
        paint(pf["layers"], b, TEX_PX_MM, os.path.join(ROOT, "05_3D_Models", SLUG, "uv", "portrait.png"),
              bg=WHITE, ss=2)
        meta["uv"]["portrait"] = {"file": "portrait.png", "bounds": list(b), "trans": 0.0}
        fixkit_post._save(SLUG, meta)
    return [base, art], pf, line, cap, L


def per_bed(pf):
    """How many portraits of this outline fit one 12 x 20 in UV bed (simple rows, 4 mm gaps, 0/90 deg)."""
    b = pf["outline"].bounds
    w, h = b[2] - b[0] + 4, b[3] - b[1] + 4
    return max(int(BED[0] // w) * int(BED[1] // h), int(BED[0] // h) * int(BED[1] // w), 1)


def gang_bed(entries, out_dir, tag="bed"):
    """Nest several orders' portraits (rows, 4 mm gaps) on 12 x 20 in beds: one $50 UV setup per bed.
    entries: [(order_id, pf)]. Writes <tag>_<n>_600dpi.png + <tag>_<n>_cut.svg; returns bed count."""
    beds, cur, x, y, row_h = [], [], 4.0, 4.0, 0.0
    for oid, pf in entries:
        b = pf["outline"].bounds
        w, h = b[2] - b[0], b[3] - b[1]
        if x + w > BED[0] - 4:
            x, y, row_h = 4.0, y + row_h + 4, 0.0
        if y + h > BED[1] - 4:
            beds.append(cur)
            cur, x, y, row_h = [], 4.0, 4.0, 0.0
        cur.append((oid, pf, x - b[0], y - b[1]))
        x += w + 4
        row_h = max(row_h, h)
    if cur:
        beds.append(cur)
    os.makedirs(out_dir, exist_ok=True)
    for n, bed in enumerate(beds, 1):
        layers = []
        for oid, pf, dx, dy in bed:
            layers += [(affinity.translate(g, dx, dy), c) for g, c in pf["layers"]]
        paint(layers, (0, 0, BED[0], BED[1]), PROD_DPI / 25.4, os.path.join(out_dir, f"{tag}_{n}_600dpi.png"))
        with open(os.path.join(out_dir, f"{tag}_{n}_cut.svg"), "w", encoding="utf-8") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{BED[0]}mm" height="{BED[1]}mm" '
                     f'viewBox="0 0 {BED[0]} {BED[1]}">\n')
            for oid, pf, dx, dy in bed:
                for p in G.polys(affinity.translate(pf["outline"], dx, dy)):
                    d = "M" + " L".join(f"{px:.3f},{BED[1] - py:.3f}" for px, py in p.exterior.coords) + " Z"
                    fh.write(f'<path id="{oid}" d="{d}" fill="none" stroke="red" stroke-width="0.1"/>\n')
            fh.write("</svg>\n")
    return len(beds)


# ------------------------------------------------------------------ cost
FELT_COST, BOX_COST = 0.60, 4.50
MARKET = ("custom illustrated pet portrait standees (UV-printed acrylic cut-outs on a wood base) sell for about "
          "$39-79 on Etsy by size")


def uv_cost(pf, parts):
    sq = sum(p.photo.area for p in parts if p.material == MAT_ART) / 92903.04
    nb = per_bed(pf)
    return sq * costing.UV_SQFT + costing.UV_SETUP / nb, sq, nb


TOUCH = [
    ("Pick breed / coat / collar from the customer's photo, run `--csv`, email the proof", "Andrew",
     "~5 min per order; an order form with the same pickers + live preview would remove it"),
    ("UV print the week's ganged bed on white 3 mm acrylic, then cut the outlines registered to the print", "Pololu",
     "bed_N_600dpi.png + bed_N_cut.svg from the batch; ~6 standard portraits per bed share the $50 setup"),
    ("Cut + engrave the walnut base", "Ponoko", "Per order (name line changes)"),
    ("Felt pads", "Hardware supplier", "Drop-shipped to the packer"),
    ("Peel the film, push the tab into the slot", "Customer", "No glue, no tools"),
]


def notes_head(spec, size, pf, line, L, sq, nb):
    return f"""Round 15 kit #194, built from the WRITTEN concept (no concept image, no Codex). The portrait is drawn by this module's parametric pet-portrait builder: semi-realistic flat vector in shapely (Chaikin-smoothed spline shapes, 4-5 tone bands per coat with light from the upper right, tapered fur strands and tufted fringes, eyes with iris crescents, lid shadows and two catchlights, a wet-nose highlight). Fonts are used only for the engraved name line (geom.FONTS["serif_bold"]); the paw prints are drawn geometry.

**Option set (a real product, not a one-off).** Breeds: {", ".join(BREEDS)}. Coats: {"; ".join(f"{b}: {'/'.join(COATS[b])}" for b in BREEDS)}. Collar: {"/".join(COLLARS)}/none, tag gold/silver/none, tongue out yes/no, cat eye colour green/amber/yellow/blue/copper, head tilt (deg). Sizes: {", ".join(f"{k} (scale {v[0]}, ${v[1]})" for k, v in SIZES.items())}. A breed outside the set is an "artist custom" upsell (Andrew decides).

**This order.** {spec.get("breed")} / {spec.get("coat") or DEFAULT_COAT[spec.get("breed")]}, size {size}: portrait {pf["w"]:.0f} x {pf["h"]:.0f} mm on a {L:.0f} x {BASE_D:.0f} x 6.4 mm walnut base, engraved "{line}".

**Construction.** Portrait: white cast acrylic 3 mm, UV printed on the front only (the white acrylic is the underbase, so colours are bright with no white ink pass), a {OUTLINE_LW} mm ink line and a {BORDER:.0f} mm white border round the pet, cut to the outline; the chest runs straight to the bottom edge so the bust sits flat on the walnut. A {pf["tab"][1] - pf["tab"][0]:.0f} x {TAB_D:.1f} mm tab drops into a {3 + C:.2f} mm slot through the 6.4 mm walnut (flush with the underside; felt pads lift it). The slot sits {YB:.0f} mm behind centre so the name line has the front of the base.

**Vendor split.** Pololu: the portrait (white acrylic + UV print + registered cut). Ponoko: the walnut base (Pololu has no walnut). Two parcels meet at the packer; felt pads drop-shipped. No coloured acrylic.

**UV print + ganging.** {sq:.2f} sq ft printed per portrait; {nb} portraits of this size fit one 12 x 20 in bed, so the $50 setup is spread over {nb} orders (the `--csv` batch writes the ganged beds). A lone rush order carries the whole $50 and loses money: batch weekly.

**Needs a test cut.** Print-to-cut registration on Pololu's UV + laser (the 3 mm border hides up to ~1 mm drift), tab fit of 3 mm acrylic in the {3 + C:.2f} mm walnut slot, white-acrylic colour vs the proof."""


def build(spec=None, name=NAME, tagline=TAGLINE, size=SIZE, price=None, write_uv=True, prod_dir=None):
    spec = dict(PET, **(spec or {}))
    if spec["breed"] not in COATS:
        raise ValueError(f"breed must be one of {BREEDS}")
    if spec.get("coat") and spec["coat"] not in COATS[spec["breed"]]:
        raise ValueError(f"coat for {spec['breed']} must be one of {tuple(COATS[spec['breed']])}")
    if write_uv:
        fixkit_post.reset(SLUG)
    parts, pf, line, cap, L = build_parts(spec, name, tagline, size, write_uv, prod_dir)
    price = price or SIZES[size][1]
    H = pf["h"] + ZB
    summary = (f"Pet portrait standee \"{line}\", {L:.0f} x {BASE_D:.0f} x {H:.0f} mm ({L / 25.4:.1f} x "
               f"{BASE_D / 25.4:.1f} x {H / 25.4:.1f} in). A full-colour illustrated portrait of the customer's pet "
               f"(here a golden retriever with a red collar and gold tag) UV printed on white acrylic and cut to the "
               f"pet's outline with a white border, standing in a slotted walnut base engraved \"{line}\" between "
               f"two paw prints.")
    assembly = [
        "Stick the 4 felt pads under the walnut base, one near each corner.",
        "Peel the protective film off the back of the portrait (the printed front has no film).",
        "Push the tab under the portrait straight down into the slot until the bottom edge sits flat on the walnut. "
        "The name faces front.",
        "Dust with a dry soft cloth; keep out of strong direct sun to keep the print bright.",
    ]
    prod = Product(SLUG, "Pet Portrait Standee", price, "pet", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the base)"], assembly=assembly,
                   sample_text=line,
                   personalization=(
                       "NAME + TAGLINE (engraved \"NAME — TAGLINE\", up to ~26 characters), BREED "
                       + "/".join(BREEDS) + ", COAT per breed, COLLAR " + "/".join(COLLARS) + "/none, TAG "
                       "gold/silver/none, TONGUE yes/no, EYES (cats), TILT, SIZE small/standard/large. Customer "
                       "uploads 1-2 clear photos of the pet (face + chest) to pick the options. CSV batch: "
                       "python kit_pet_portrait_standee.py --csv orders.csv"))
    uvc, sq, nb = uv_cost(pf, parts)
    prod._hw_cost = FELT_COST + uvc
    hw_note = (f"(felt ${FELT_COST:.2f}; UV print {sq:.2f} sq ft x ${costing.UV_SQFT:.0f} = ${sq * costing.UV_SQFT:.2f}; "
               f"UV setup ${costing.UV_SETUP:.0f} / {nb} portraits per ganged bed) ")
    prod = XA.finish(prod, price, notes_head(spec, size, pf, line, L, sq, nb), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price ladder** (market $39-79): " + ", ".join(f"{k} ${v[1]}" for k, v in SIZES.items())
                           + f". This {size} standee: ${price}; 50% would need ${p50:.0f}.\n")
    prod._p50, prod._pf = p50, pf
    return prod


@product
def pet_portrait_standee():
    return build()


# ------------------------------------------------------------------ CSV batch
def _spec_from_row(r):
    breed = (r.get("breed") or PET["breed"]).lower().replace(" ", "_").replace("-", "_")
    s = dict(breed=breed, coat=(r.get("coat") or "").lower() or None, collar=(r.get("collar") or "red").lower(),
             tag=(r.get("tag") or "gold").lower(), tongue=(r.get("tongue") or "yes").lower() not in ("no", "n", "false"),
             tilt=float(r.get("tilt") or PET["tilt"]))
    if r.get("eyes"):
        s["eyes"] = r["eyes"].lower()
    if breed in ("tabby_cat", "black_cat") and not r.get("collar"):
        s["collar"] = "none"
    return s


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man, gang = [], {}
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        nm = (r.get("name") or NAME).upper()
        tl = (r.get("tagline") or "").upper()
        size = (r.get("size") or SIZE).lower()
        rec = {"row": i, "order_id": oid, "name": nm, "tagline": tl, "breed": "", "size": size, "price": "",
               "status": ""}
        try:
            spec = _spec_from_row(r)
            d = os.path.join(out, f"{oid}_{R.tag(nm)[:24]}")
            prod = build(spec, nm, tl, size, write_uv=False, prod_dir=d)
            for p in prod.parts:
                R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {nm} - {model.MATERIALS[p.material]['label']}")
            gang.setdefault(size, []).append((oid, prod._pf))
            rec.update(breed=f"{spec['breed']}/{spec.get('coat') or DEFAULT_COAT[spec['breed']]}", price=prod.price,
                       status="OK")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:60]:8} {oid} {nm} {rec['breed']} {size}")
    beds = sum(gang_bed(v, os.path.join(out, "uv_beds"), f"{k}_bed") for k, v in gang.items())
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}  ({beds} UV bed layout(s))")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Pet portrait standee: per-order cut + print files")
    ap.add_argument("--csv", help="columns order_id, name, tagline, breed, coat, collar, tag, tongue, eyes, tilt, size")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--sheet", help="write a PNG sheet of every breed/coat")
    ap.add_argument("--cost", action="store_true", help="cost + margin per size")
    a = ap.parse_args()
    if a.sheet:
        from PIL import Image
        ims = []
        for b in BREEDS:
            for c in COATS[b]:
                pf = portrait(dict(PET, breed=b, coat=c, collar="none" if "cat" in b else "red"), 0.86)
                ims.append(paint(pf["layers"], pf["body"].buffer(3).bounds, 4, None, bg=(232, 228, 220), ss=2))
        cols = 6
        cw, ch = max(i.width for i in ims), max(i.height for i in ims)
        sh = Image.new("RGB", (cols * cw, ((len(ims) + cols - 1) // cols) * ch), (232, 228, 220))
        for k, im in enumerate(ims):
            sh.paste(im, ((k % cols) * cw + (cw - im.width) // 2, (k // cols) * ch + ch - im.height))
        sh.save(a.sheet)
        print(a.sheet, len(ims), "portraits")
    elif a.cost:
        tmp = os.path.join(os.environ.get("TEMP", "."), "pps_cost")
        for k in SIZES:
            p = build(size=k, write_uv=False, prod_dir=tmp)
            print(k, p.price, f"margin {p._margin10 * 100:.1f}%  cost ${p._cost10:.2f}  50% at ${p._p50:.0f}  "
                  f"{p._pf['w']:.0f} x {p._pf['h']:.0f} mm, {per_bed(p._pf)} per bed")
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    else:
        ap.print_help()
