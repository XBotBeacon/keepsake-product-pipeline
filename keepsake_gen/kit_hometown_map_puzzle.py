"""Round 15 kit (#189): a hometown map jigsaw puzzle in an engraved walnut frame tray.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 189 (built from the written concept; no picture):
  a 12 x 16 in jigsaw puzzle of an illustrated, colourful hometown map with the family's house, school,
  church and favourite diner marked, UV printed on 3 mm birch. It sits in a walnut frame tray engraved
  "OUR LITTLE TOWN — HENDERSON". A few pieces are out, on a table.

  puzzle  16 x 12 in (406.4 x 304.8 mm) Baltic birch 3 mm, UV colour printed full bleed (Pololu). 48 classic
          tab-and-blank pieces (8 x 6, ~51 mm each) from this module's own jigsaw generator (jittered grid,
          randomised lollipop tabs, every neck measured). 12 in is the full width of Pololu's 12 x 20 in sheet,
          so the board is printed and cut as TWO halves split along the middle jigsaw row line (406 x ~166 mm
          each): the split is just another piece boundary, so the customer never sees it.
  map     a hand-drawn town (own shapely geometry, no font glyphs for pictures): desert hills along the top with
          the town-name ribbon and a compass rose, a winding river with two bridges, a park with a pond,
          downtown shops, neighbourhood houses, trees, cars, street names, and the family's 4 landmarks drawn
          as big illustrated buildings with name banners (house with a heart pin, school, church, diner).
          Not a real street map: a believable invented layout, the same for every town.
  tray    Ponoko walnut 3.2 mm frame of 4 rails (bottom rail engraved "OUR LITTLE TOWN — <TOWN>") glued by the
          customer onto a 2-piece birch 3 mm base (puzzle-knob seam). Opening = puzzle + 0.8 mm a side; the
          puzzle top sits flush with the walnut (3.0 vs 3.2 mm).

Market: ADULT / FAMILY keepsake jigsaw, labelled 14+ (not a children's product, so no CPSIA children's-product
testing); pieces are ~51 mm anyway, all far outside the small-parts cylinder.

Personalisation (parameters, every one in the --csv batch): TOWN, LANDMARKS = 4 x (kind, label) in the slots
house / school / church / diner (kinds: house, school, church, diner, library, shop), STREETS (4 street names),
PARK (park name).
    python kit_hometown_map_puzzle.py --csv orders.csv [--name batch-name]
columns: town, label_1..label_4 [, kind_1..kind_4, street_1..street_4, park, order_id].

Blender (print on the puzzle tops with birch edges, wood table, loose pieces, preview + GLB), after run_kits:
    blender -b --factory-startup --python blender_build.py -- --no-render hometown-map-puzzle
    blender -b --factory-startup --python kit_hometown_map_puzzle.py -- --samples 64 --view Standard -2.0 hometown-map-puzzle

World: tray flat on the table, x right, y back, z up, mm; tray centred on the origin.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "hometown-map-puzzle"


# ====================================================================== Blender side
def _blender_main():
    """Planar UV print on the TOP faces of the puzzle parts only (cut edges and backs stay birch, the jigsaw
    grooves stay dark), a wood table instead of the studio sweep, a 3/4 camera on the tray + loose pieces."""
    import bpy
    import bmesh
    import json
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
        uvm, prints, done = {}, [], set()
        for o in objs:
            base = o.name.split(".")[0]
            info = meta.get("uv", {}).get(base)
            if info is None:
                continue
            me = o.data
            if me.name in done:
                continue
            done.add(me.name)
            x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
            uv = me.uv_layers.new(name="UVMap")
            for li, loop in enumerate(me.loops):
                co = me.vertices[loop.vertex_index].co
                uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
            key = info["file"]
            if key not in uvm:
                m = bpy.data.materials.new(f"uvprint_{os.path.splitext(key)[0]}")
                m.use_nodes = True
                nt = m.node_tree
                b = nt.nodes.get("Principled BSDF")
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", key), check_existing=True)
                gam = nt.nodes.new("ShaderNodeGamma")
                gam.inputs["Gamma"].default_value = 1.10
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.55
                b.inputs["Coat Weight"].default_value = 0.04
                m.diffuse_color = (0.75, 0.72, 0.6, 1)
                uvm[key] = m
                prints.append((nt, tex, b))
            me.materials.append(uvm[key])
            k = len(me.materials) - 1
            t = o.get("thickness_mm", 3.0) * 0.001
            for poly in me.polygons:      # top faces of the base material only (groove floors keep theirs)
                if poly.material_index == 0 and poly.normal.z > 0.9 and poly.center.z > t * 0.8:
                    poly.material_index = k
        # ---- wood dining table instead of the studio sweep
        bd = bpy.data.objects.get("_backdrop")
        if bd is not None:
            bpy.data.objects.remove(bd)
        z0 = root.location.z
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((2.6, 2.0, 0.03)), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector((0.1, 0.35, z0 - 0.015 - 0.0002)), verts=bm.verts)
        me = bpy.data.meshes.new("_table")
        bm.to_mesh(me)
        bm.free()
        tab = bpy.data.objects.new("_table", me)
        bpy.context.scene.collection.objects.link(tab)
        tab.data.materials.append(BB.wood("table_oak", (0.70, 0.52, 0.34), (0.48, 0.32, 0.18), scale=2.0,
                                          rough=0.42))
        sc = bpy.context.scene
        cam = sc.camera
        tgt = Vector((0.054, -0.022, z0))
        az, el, dist = math.radians(-16), math.radians(52), 0.86
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 50
        if BB.VIEW == "AgX":
            sc.view_settings.exposure = -0.55
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for nt_, tex, b_ in prints:          # GLB: true print colours straight from the texture
            nt_.links.new(tex.outputs["Color"], b_.inputs["Base Color"])
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(done)} printed meshes, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ====================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polygonize, unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_home as HM  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ materials
PRINT_MAT, BASE_MAT, RAIL_MAT = "birch_3_uv", "birch_3", "walnut_3"
model.MATERIALS.setdefault(PRINT_MAT, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
R.RATE_ALIAS.setdefault(PRINT_MAT, "birch_3")
tP, tB, tR = 3.0, 3.0, 3.2

# ------------------------------------------------------------------ personalisation
TOWN = "HENDERSON"
TITLE = "OUR LITTLE TOWN — {town}"
# 4 landmark slots (house / school / church / diner positions on the map): (kind, label)
LANDMARKS = [("house", "OUR HOUSE"), ("school", "MESA VIEW ELEMENTARY"), ("church", "HILLSIDE CHAPEL"),
             ("diner", "LUCY'S DINER")]
STREETS = ["MAIN ST", "OAK AVE", "FOOTHILL DR", "ELM ST"]
PARK = "TOWN PARK"

# ------------------------------------------------------------------ puzzle + tray layout (mm)
W, H = 406.4, 304.8            # 16 x 12 in
COLS, ROWS = 8, 6              # 48 pieces, 50.8 mm cells
SEED = 189
CORNER_R = 3.0
CLR = 0.8                      # tray opening clearance per side
RAIL_S, RAIL_T, RAIL_B = 18.0, 18.0, 40.0
TW = W + 2 * CLR + 2 * RAIL_S
TH = H + 2 * CLR + RAIL_T + RAIL_B
TRAY_R = 6.0
KNOB_NECK, KNOB_R, KNOB_C = 10.0, 7.5, 13.0
SHEET = (305.0, 508.0)
WALNUT_MAX = (295.0, 508.0)

# ------------------------------------------------------------------ palette (sRGB)
C = dict(
    land=(244, 233, 204), land2=(236, 221, 184), ink=(70, 56, 62), road=(255, 251, 240),
    road_edge=(128, 112, 116), dash=(244, 188, 66), water=(96, 168, 214), water2=(156, 208, 238),
    bank=(70, 128, 176), grass=(160, 204, 114), grass2=(118, 170, 90), tree=(82, 150, 90),
    tree2=(124, 186, 104), tree3=(58, 118, 80), trunk=(140, 96, 64), mtn=(228, 160, 120), mtn2=(198, 120, 94),
    mtn_far=(242, 200, 168), mtn_far2=(228, 180, 150), red=(214, 70, 62), red2=(170, 46, 46),
    coral=(238, 122, 96), mustard=(238, 178, 60), teal=(42, 150, 150), navy=(44, 68, 118), blue=(70, 128, 204),
    plum=(134, 84, 142), pink=(238, 144, 164), cream=(255, 248, 232), white=(255, 255, 255),
    brick=(196, 94, 72), brick2=(170, 74, 58), stone=(216, 208, 194), glass=(170, 214, 238), wall=(252, 226, 164),
    slate=(84, 96, 126), wood=(166, 106, 64), sand=(240, 214, 160), cactus=(98, 150, 92), chrome=(200, 222, 226),
    mint=(140, 206, 196), grey=(150, 150, 160), yard1=(226, 236, 194), yard2=(250, 238, 204),
    yard3=(236, 230, 212), yard_town=(250, 224, 204))
ROOFS = ["red", "coral", "teal", "navy", "plum", "mustard", "slate", "brick"]
WALLS = ["cream", "wall", "pink", "mint", "white", "stone"]
BANNER = ["red", "navy", "plum", "teal"]


# ====================================================================== jigsaw generator
def _tab_profile(rnd, n=6):
    """One classic lollipop tab in edge units: s along the edge 0..1, d out of the edge (tab height ~0.29).
    Neck waist ~0.14 (7 mm on a 51 mm edge), head ~0.26 wide, so each tab locks by ~3 mm a side."""
    s0 = 0.5 + rnd.uniform(-0.045, 0.045)
    nw = rnd.uniform(0.066, 0.076)          # half neck width
    hr = rnd.uniform(0.122, 0.136)          # head radius
    hc = rnd.uniform(0.146, 0.160)          # head centre height
    tilt = rnd.uniform(-0.018, 0.018)
    wig = rnd.uniform(-0.014, 0.014)
    pts = [(0.0, 0.0), (0.2, wig), (s0 - nw - 0.07, -0.004), (s0 - nw, 0.02)]
    for k in range(15):
        a = math.radians(235.0 - k * (290.0 / 14))
        pts.append((s0 + tilt + hr * math.cos(a), hc + hr * math.sin(a)))
    pts += [(s0 + nw, 0.02), (s0 + nw + 0.07, -0.004), (0.8, -0.7 * wig), (1.0, 0.0)]
    return HM.open_spline(pts, n)


def _edge(p0, p1, sign, rnd):
    (x0, y0), (x1, y1) = p0, p1
    L = math.dist(p0, p1)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy * sign, ux * sign
    return [(x0 + ux * s * L + nx * d * L, y0 + uy * s * L + ny * d * L) for s, d in _tab_profile(rnd)]


def _extend(pts, e=0.6):
    """Push the two end points e mm outwards (so polygonize nodes them cleanly on the outline)."""
    (ax, ay), (bx, by) = pts[0], pts[1]
    L = math.dist((ax, ay), (bx, by))
    a = (ax - (bx - ax) / L * e, ay - (by - ay) / L * e)
    (cx, cy), (dx, dy) = pts[-2], pts[-1]
    L = math.dist((cx, cy), (dx, dy))
    b = (dx + (dx - cx) / L * e, dy + (dy - cy) / L * e)
    return [a] + list(pts[1:-1]) + [b]


def neck_width(poly, hi=20.0):
    """Narrowest material width of a piece: the largest d for which buffer(-d/2) stays one piece."""
    lo = 0.0
    for _ in range(16):
        mid = (lo + hi) / 2
        g = poly.buffer(-mid / 2)
        if not g.is_empty and len(G.polys(g)) == 1:
            lo = mid
        else:
            hi = mid
    return lo


def jigsaw(w=W, h=H, cols=COLS, rows=ROWS, seed=SEED, jitter=0.045):
    """Classic tab/blank jigsaw. Returns dict(outline, hlines, vlines (clipped, for cutting),
    cells {(r, c): piece polygon}, pts (corner grid))."""
    rnd = random.Random(seed)
    cw, ch = w / cols, h / rows
    pts = [[None] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows + 1):
        for c in range(cols + 1):
            x, y = c * cw, r * ch
            if 0 < c < cols:
                x += rnd.uniform(-jitter, jitter) * cw
            if 0 < r < rows:
                y += rnd.uniform(-jitter, jitter) * ch
            pts[r][c] = (x, y)
    outline = G.rrect(w, h, CORNER_R, 0, 0, 16)
    hl, vl = [], []
    for r in range(1, rows):
        seq = []
        for c in range(cols):
            e = _edge(pts[r][c], pts[r][c + 1], rnd.choice((-1, 1)), rnd)
            seq += e if not seq else e[1:]
        hl.append(_extend(seq))
    for c in range(1, cols):
        seq = []
        for r in range(rows):
            e = _edge(pts[r][c], pts[r + 1][c], rnd.choice((-1, 1)), rnd)
            seq += e if not seq else e[1:]
        vl.append(_extend(seq))
    raw = [LineString(p) for p in hl + vl]
    pieces = list(polygonize(unary_union([outline.boundary] + raw)))
    cells = {}
    for r in range(rows):
        for c in range(cols):
            q = [pts[r][c], pts[r][c + 1], pts[r + 1][c], pts[r + 1][c + 1]]
            ctr = Point(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
            hit = [p for p in pieces if p.contains(ctr)]
            if len(hit) != 1:
                raise ValueError(f"jigsaw: cell {r},{c} has {len(hit)} pieces")
            cells[(r, c)] = hit[0]
    if len(pieces) != rows * cols:
        raise ValueError(f"jigsaw: {len(pieces)} pieces for a {cols} x {rows} grid")
    hcut = [LineString(p).intersection(outline) for p in hl]
    vcut = [LineString(p).intersection(outline) for p in vl]
    return dict(outline=outline, hlines=hcut, vlines=vcut, cells=cells, pts=pts, cw=cw, ch=ch)


def _lines(g):
    if g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g] if g.length > 0.5 else []
    if hasattr(g, "geoms"):
        return [x for k in g.geoms for x in _lines(k)]
    return []


def halves(J, rows=ROWS):
    """Production halves split along the middle row line: (lower, upper, lower_cuts, upper_cuts)."""
    k = rows // 2
    lower = unary_union([p for (r, c), p in J["cells"].items() if r < k]).buffer(0)
    upper = unary_union([p for (r, c), p in J["cells"].items() if r >= k]).buffer(0)
    split = J["hlines"][k - 1]
    others = [ln for ln in J["hlines"] if ln is not split] + J["vlines"]
    lc = [x for ln in others for x in _lines(ln.intersection(lower.buffer(-0.02)))]
    uc = [x for ln in others for x in _lines(ln.intersection(upper.buffer(-0.02)))]
    return lower, upper, lc, uc


def jigsaw_stats(J):
    necks = {rc: neck_width(p) for rc, p in J["cells"].items()}
    sizes = [min(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) for p in J["cells"].values()]
    cut = sum(ln.length for ln in J["hlines"] + J["vlines"])
    return dict(min_neck=min(necks.values()), min_size=min(sizes), interior_cut=cut,
                outline_cut=J["outline"].boundary.length)


# ====================================================================== drawing helpers
class Ink:
    """(pass, colour, geometry) items -> paint layers; consecutive same (pass, colour) items are merged."""

    def __init__(self):
        self.items = []

    def add(self, p, col, g):
        if g is not None and not g.is_empty:
            self.items.append((p, C[col] if isinstance(col, str) else tuple(col), g))

    def layers(self, clip=None):
        out = []
        for p, rgb, g in sorted(self.items, key=lambda it: it[0]):
            if out and out[-1][0] == (p, rgb):
                out[-1][1].append(g)
            else:
                out.append([(p, rgb), [g]])
        res = []
        for (p, rgb), gs in out:
            g = unary_union(gs)
            if clip is not None:
                g = g.intersection(clip)
            for u in unnest(g):
                res.append((u, rgb))
        return res


def unnest(g):
    """fixkit_post paints each polygon's holes with 0, so split by nesting depth (outer shapes first)."""
    ps = [p for p in G.polys(g) if p.area > 1e-4]
    if len(ps) < 2:
        return [g]
    shells = [Polygon(q.exterior) for q in ps]
    depth = []
    for i, q in enumerate(ps):
        pt = q.representative_point()
        depth.append(sum(1 for j, sh in enumerate(shells) if j != i and sh.area > q.area and sh.contains(pt)))
    return [unary_union([q for q, d in zip(ps, depth) if d == k]) for k in sorted(set(depth))]


def paint(outline, layers, bg, px_mm, path):
    """fixkit_post._paint, but each layer's mask covers only that layer's bounding box (the map has ~400
    layers; full-size masks at 600 dpi are far too slow). Same pixel grid and dpi tag as fixkit_post."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = outline.bounds
    Wp, Hp = max(2, int(round((x1 - x0) * px_mm))), max(2, int(round((y1 - y0) * px_mm)))
    im = Image.new("RGB", (Wp, Hp), tuple(bg))
    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        gx0, gy0, gx1, gy1 = g.bounds
        c0 = max(0, int(math.floor((gx0 - x0) * px_mm)) - 1)
        r0 = max(0, int(math.floor((y1 - gy1) * px_mm)) - 1)
        c1 = min(Wp, int(math.ceil((gx1 - x0) * px_mm)) + 2)
        r1 = min(Hp, int(math.ceil((y1 - gy0) * px_mm)) + 2)
        if c1 <= c0 or r1 <= r0:
            continue
        mk = Image.new("L", (c1 - c0, r1 - r0), 0)
        md = ImageDraw.Draw(mk)

        def xy(cs):
            return [((x - x0) * px_mm - c0, (y1 - y) * px_mm - r0) for x, y in cs]
        for p in G.polys(g):
            md.polygon(xy(p.exterior.coords), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords), fill=0)
        im.paste(Image.new("RGB", mk.size, tuple(int(v) for v in rgb)), (c0, r0), mk)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))


def stroke(pts, w, smooth=False, cap="round"):
    if smooth:
        pts = HM.open_spline(pts, 10)
    return LineString(pts).buffer(w / 2, cap_style=cap, join_style="round", quad_segs=6)


def P(*pts):
    return Polygon(pts)


def circ(x, y, r, n=40):
    return G.circle(x, y, r, n)


def blob(pts, n=10):
    return Polygon(HM.catmull_rom(pts, n)).buffer(0)


def soft(g, r=0.8):
    return g.buffer(-r, quad_segs=5).buffer(2 * r, quad_segs=5).buffer(-r, quad_segs=5)


def arch(x0, y0, w, h):
    """Rectangle with a round top (door / window), lower-left at (x0, y0)."""
    r = w / 2
    return unary_union([box(x0, y0, x0 + w, y0 + h - r), circ(x0 + r, y0 + h - r, r, 24)])


def wrap(text, font, cap, max_w):
    lines = []
    for wd in text.split():
        if lines and G.text_width(lines[-1] + " " + wd, font, cap) <= max_w:
            lines[-1] += " " + wd
        else:
            lines.append(wd)
    return lines


# ====================================================================== pictures (front elevations)
class Pic:
    """A drawing in local mm (base centre at 0, 0): list of (geometry, colour) painted in order."""

    def __init__(self):
        self.items = []

    def add(self, g, col):
        if g is not None and not g.is_empty:
            self.items.append((g, col))
        return self

    def sil(self):
        return unary_union([g for g, _ in self.items])

    def place(self, ink, p, cx, by, s=1.0, ang=0.0, halo=True, outline=0.75):
        """Into `ink` at pass p (uses p .. p+0.3): ink outline (+ cream halo), then the fills."""
        def tf(g):
            g = affinity.scale(g, s, s, origin=(0, 0))
            if ang:
                g = affinity.rotate(g, ang, origin=(0, 0))
            return affinity.translate(g, cx, by)
        sil = self.sil()
        if halo:
            ink.add(p, "cream", tf(sil.buffer(2.6 / s, quad_segs=6)))
        ink.add(p + 0.1, "ink", tf(sil.buffer(outline / s, quad_segs=6)))
        for g, col in self.items:
            ink.add(p + 0.2, col, tf(g))
        return tf(sil.buffer(2.6 / s))


def tree_pic(a, x, y, r, col="tree", hi="tree2"):
    a.add(box(x - r * 0.16, y, x + r * 0.16, y + r * 0.9), "trunk")
    a.add(unary_union([circ(x, y + r * 1.55, r), circ(x - r * 0.55, y + r * 1.2, r * 0.7),
                       circ(x + r * 0.55, y + r * 1.2, r * 0.7)]), col)
    a.add(circ(x - r * 0.32, y + r * 1.85, r * 0.34), hi)
    return a


def win(a, x0, y0, w, h, frame="white", pane="glass", bars=True):
    a.add(box(x0, y0, x0 + w, y0 + h), frame)
    a.add(box(x0 + 0.7, y0 + 0.7, x0 + w - 0.7, y0 + h - 0.7), pane)
    if bars:
        a.add(box(x0 + w / 2 - 0.3, y0, x0 + w / 2 + 0.3, y0 + h), frame)
    return a


def pic_house():
    a = Pic()
    tree_pic(a, -21, 0, 7.2)
    a.add(box(6, 22, 10.5, 33), "brick")                                  # chimney
    a.add(box(-14, 0, 14, 21), "wall")
    a.add(soft(P((-18, 19.5), (18, 19.5), (0, 33.5)), 0.6), "red")
    a.add(box(-16.5, 19.0, 16.5, 20.4), "red2")
    a.add(circ(0, 25.2, 2.6), "white")
    a.add(circ(0, 25.2, 1.8), "glass")
    a.add(arch(-3.2, 0, 6.4, 11.5), "blue")
    a.add(circ(1.6, 5.4, 0.55), "mustard")
    win(a, -11.5, 8, 6, 6.5)
    win(a, 5.5, 8, 6, 6.5)
    a.add(box(-15, 0, 15, 1.2), "stone")
    for k in range(5):                                                    # picket fence
        x = 16.5 + k * 2.4
        a.add(P((x, 0), (x + 1.4, 0), (x + 1.4, 5), (x + 0.7, 6), (x, 5)), "white")
    a.add(box(16.5, 2.4, 27.5, 3.3), "white")
    a.add(G.heart(0, 45.0, 13.0), "red")                                 # "home" heart pin
    a.add(P((-2.2, 40.5), (2.2, 40.5), (0, 36.0)), "red")
    a.add(G.heart(0, 45.4, 6.0), "white")
    return a


def pic_school():
    a = Pic()
    a.add(box(-25, 0, 25, 18), "brick")
    a.add(box(-26, 17, 26, 19.4), "stone")
    a.add(box(-8.5, 0, 8.5, 25), "brick2")
    a.add(soft(P((-11, 24.4), (11, 24.4), (0, 32.5)), 0.5), "slate")
    a.add(box(-2.6, 31, 2.6, 36.5), "white")
    a.add(soft(P((-4.2, 36.2), (4.2, 36.2), (0, 40.5)), 0.4), "slate")
    a.add(circ(0, 20.5, 3.4), "white")
    a.add(stroke([(0, 20.5), (0, 22.6)], 0.6), "ink")
    a.add(stroke([(0, 20.5), (1.6, 20.5)], 0.6), "ink")
    for side in (-1, 1):
        for row in (3.0, 10.0):
            for k in range(3):
                x = side * (12.0 + k * 4.6)
                win(a, x - 1.6, row, 3.2, 4.4, bars=False)
    a.add(box(-3.4, 0, 3.4, 9.0), "wood")
    a.add(box(-0.25, 0, 0.25, 9.0), "brick2")
    a.add(box(-5, 0, 5, 1.2), "stone")
    a.add(box(28.5, 0, 29.4, 33), "grey")                                  # flag pole + flag
    a.add(P((29.4, 33), (37.5, 31.4), (29.4, 28.2)), "red")
    a.add(circ(29.0, 33.6, 0.9), "mustard")
    # school bus
    a.add(G.rrect(16, 7.5, 1.6, -42, 1.4), "mustard")
    for k in range(3):
        a.add(box(-40.6 + k * 4.2, 4.6, -37.8 + k * 4.2, 7.2), "glass")
    a.add(box(-42, 3.4, -26, 4.0), "ink")
    a.add(circ(-38.5, 1.6, 1.7), "ink")
    a.add(circ(-30, 1.6, 1.7), "ink")
    return a


def pic_church():
    a = Pic()
    tree_pic(a, 19, 0, 6.0)
    a.add(box(-13, 0, 13, 19), "white")
    a.add(soft(P((-15.5, 18.4), (15.5, 18.4), (0, 27)), 0.5), "slate")
    a.add(box(-5, 18, 5, 35), "white")
    a.add(arch(-2.4, 27.5, 4.8, 6.0), "slate")
    a.add(soft(P((-6.4, 34.4), (6.4, 34.4), (0, 50)), 0.4), "navy")
    a.add(box(-0.7, 49, 0.7, 57), "mustard")
    a.add(box(-2.6, 53.2, 2.6, 54.6), "mustard")
    a.add(arch(-3.4, 0, 6.8, 11), "wood")
    a.add(box(-0.25, 0, 0.25, 8.2), "red2")
    a.add(circ(0, 14.8, 2.6), "mustard")
    a.add(circ(0, 14.8, 1.7), "coral")
    for x in (-10.5, 7.5):
        a.add(arch(x, 4, 3.0, 8.5), "glass")
    a.add(box(-14, 0, 14, 1.2), "stone")
    return a


def pic_diner():
    a = Pic()
    a.add(G.rrect(50, 17, 6.5, -25, 0), "chrome")
    a.add(box(-25, 3.0, 25, 5.6).intersection(G.rrect(50, 17, 6.5, -25, 0)), "red")
    a.add(box(-25, 14.6, 25, 17).intersection(G.rrect(50, 17, 6.5, -25, 0)), "red")
    for k in range(7):
        x = -21 + k * 6.0
        if -4 < x < 3:
            continue
        a.add(G.rrect(4.6, 6.2, 0.8, x, 7.0), "glass")
    a.add(G.rrect(7, 13, 1.0, -3.5, 0), "red2")
    a.add(G.rrect(4.2, 5.6, 0.6, -2.1, 6.0), "glass")
    a.add(box(-12, 17, -10.6, 21.5), "grey")
    a.add(box(10.6, 17, 12, 21.5), "grey")
    a.add(G.rrect(42, 11.5, 2.5, -21, 21), "teal")
    a.add(G.rrect(39.6, 9.1, 1.8, -19.8, 22.2), "cream")
    a.add(G.text("DINER", "sans_bold", 6.0, 0.0, 23.8, "center", 0.6), "red")
    a.add(G.star(-15.6, 26.8, 3.0, 1.3), "mustard")
    a.add(G.star(15.6, 26.8, 3.0, 1.3), "mustard")
    a.add(box(-26, 0, 26, 1.2), "stone")
    return a


def pic_library():
    a = Pic()
    a.add(box(-22, 0, 22, 4), "stone")
    a.add(box(-20, 4, 20, 21), "cream")
    for k in range(6):
        x = -17 + k * 6.8
        a.add(box(x - 1.3, 4, x + 1.3, 20), "white")
    a.add(soft(P((-23, 21), (23, 21), (0, 31)), 0.4), "teal")
    a.add(P((-17, 22.4), (17, 22.4), (0, 28.6)), "cream")
    a.add(box(-3, 4, 3, 13), "wood")
    a.add(box(-23, 20, 23, 22), "stone")
    return a


def pic_shop():
    a = Pic()
    a.add(box(-18, 0, 18, 24), "pink")
    a.add(box(-19, 23, 19, 26), "plum")
    for k in range(6):
        col = "red" if k % 2 == 0 else "white"
        a.add(P((-18 + k * 6, 16), (-12 + k * 6, 16), (-12 + k * 6, 13), (-18 + k * 6, 13)), col)
    a.add(box(-14, 2, -3, 12), "glass")
    a.add(box(3, 0, 10, 12), "wood")
    a.add(box(-14, 17.5, 14, 22), "cream")
    return a


PICTURES = {"house": pic_house, "school": pic_school, "church": pic_church, "diner": pic_diner,
            "library": pic_library, "shop": pic_shop}


def small_house(ink, x, y, s, roof, wall, p=40):
    """Little neighbourhood house, base centre (x, y), ~9 mm wide at s = 1."""
    body = box(x - 3.8 * s, y, x + 3.8 * s, y + 5.2 * s)
    rf = P((x - 5.0 * s, y + 4.9 * s), (x + 5.0 * s, y + 4.9 * s), (x, y + 9.0 * s))
    ink.add(p, "ink", unary_union([body, rf]).buffer(0.55, quad_segs=4))
    ink.add(p + 1, wall, body)
    ink.add(p + 2, roof, rf)
    ink.add(p + 3, "ink", box(x - 0.9 * s, y, x + 0.9 * s, y + 2.8 * s))
    ink.add(p + 3, "glass", box(x + 1.6 * s, y + 2.2 * s, x + 3.0 * s, y + 3.6 * s))
    return unary_union([body, rf]).buffer(1.5)


def shop_block(ink, x, y, s, wall, awning, p=40):
    """Little downtown shop (2 storeys, flat roof, striped awning), base centre (x, y)."""
    w, h = 9.0 * s, 10.5 * s
    body = box(x - w / 2, y, x + w / 2, y + h)
    ink.add(p, "ink", body.buffer(0.55, quad_segs=4))
    ink.add(p + 1, wall, body)
    ink.add(p + 2, awning, box(x - w / 2 - 0.6, y + 3.6 * s, x + w / 2 + 0.6, y + 5.0 * s))
    ink.add(p + 3, "glass", box(x - w / 2 + 1.0, y + 6.3 * s, x - 0.6, y + 8.6 * s))
    ink.add(p + 3, "glass", box(x + 0.6, y + 6.3 * s, x + w / 2 - 1.0, y + 8.6 * s))
    ink.add(p + 3, "ink", box(x - 1.0, y, x + 1.0, y + 3.2 * s))
    return body.buffer(1.5)


def small_tree(ink, x, y, r, p=40, shade=0):
    cols = [("tree", "tree2"), ("tree3", "tree"), ("grass2", "tree2")][shade % 3]
    can = unary_union([circ(x, y + r, r, 20), circ(x + r * 0.55, y + r * 0.7, r * 0.7, 16)])
    ink.add(p, "ink", can.buffer(0.5, quad_segs=4))
    ink.add(p + 1, cols[0], can)
    ink.add(p + 2, cols[1], circ(x - r * 0.3, y + r * 1.3, r * 0.38, 12))
    return can.buffer(1.0)


def cactus(ink, x, y, s, p=40):
    g = unary_union([G.rrect(2.4 * s, 9 * s, 1.2 * s, x - 1.2 * s, y),
                     stroke([(x - 1.0 * s, y + 3.6 * s), (x - 3.4 * s, y + 3.6 * s), (x - 3.4 * s, y + 6.6 * s)],
                            1.8 * s),
                     stroke([(x + 1.0 * s, y + 4.8 * s), (x + 3.2 * s, y + 4.8 * s), (x + 3.2 * s, y + 7.4 * s)],
                            1.8 * s)])
    ink.add(p, "ink", g.buffer(0.45, quad_segs=4))
    ink.add(p + 1, "cactus", g)
    return g.buffer(1.0)


def car(ink, x, y, ang, col, p=60):
    body = G.rrect(5.6, 2.8, 1.0, -2.8, -1.4)
    cab = G.rrect(2.6, 2.0, 0.5, -1.5, -1.0)
    tf = lambda g: affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), x, y)   # noqa: E731
    ink.add(p, "ink", tf(body.buffer(0.4)))
    ink.add(p + 1, col, tf(body))
    ink.add(p + 2, "glass", tf(cab))


def banner(ink, text, cx, cy, col, p=80, max_w=58.0, cap=4.4, font="sans_bold"):
    """Rounded name plate centred at (cx, cy), 1-2 lines. Returns (footprint, fit)."""
    c = cap
    while True:
        lines = wrap(text, font, c, max_w)
        if (len(lines) <= 2 and all(G.text_width(ln, font, c) + 0.3 * len(ln) <= max_w for ln in lines)) \
                or c <= 3.0:
            break
        c -= 0.1
    lead = c * 1.5
    tw = max(G.text_width(ln, font, c) + 0.3 * (len(ln) - 1) for ln in lines)
    bw, bh = tw + 7.0, c + (len(lines) - 1) * lead + 5.0
    plate = G.rrect(bw, bh, 2.2, cx - bw / 2, cy - bh / 2)
    ink.add(p, "cream", plate.buffer(1.4))
    ink.add(p + 0.1, "ink", plate.buffer(0.6))
    ink.add(p + 0.2, col, plate)
    top = cy + ((len(lines) - 1) * lead + c) / 2
    txt = unary_union([G.text(ln, font, c, cx, top - c - i * lead, "center", 0.3) for i, ln in enumerate(lines)])
    ink.add(p + 0.3, "cream", txt)
    return plate.buffer(2.0), c / cap


def along(line, frac):
    """(x, y, angle deg) on a line at a fraction of its length; angle kept readable (-90..90)."""
    L = line.length
    a, b = line.interpolate(max(0, frac * L - 2)), line.interpolate(min(L, frac * L + 2))
    ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
    if ang > 90:
        ang -= 180
    elif ang < -90:
        ang += 180
    m = line.interpolate(frac * L)
    return m.x, m.y, ang


def road_text(ink, line, frac, text, cap=3.4, p=70, col="road_edge"):
    x, y, ang = along(line, frac)
    g = G.text(text, "sans_bold", cap, x, y - cap / 2, "center", 0.5)
    ink.add(p, col, affinity.rotate(g, ang, origin=(x, y)))


def compass(ink, cx, cy, r, p=85):
    pts8 = []
    for k in range(16):
        a = math.radians(90 + k * 22.5)
        rr = r if k % 4 == 0 else (r * 0.55 if k % 2 == 0 else r * 0.24)
        pts8.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    star = Polygon(pts8)
    ink.add(p, "cream", circ(cx, cy, r * 0.82).buffer(1.2))
    ink.add(p + 0.1, "ink", star.buffer(0.6))
    ink.add(p + 0.2, "cream", star)
    halves_ = []
    for k in range(4):
        a = math.radians(90 + k * 90)
        tip = (cx + r * math.cos(a), cy + r * math.sin(a))
        side = (cx + r * 0.24 * math.cos(a - math.pi / 4) * 1.0, cy + r * 0.24 * math.sin(a - math.pi / 4))
        halves_.append(P((cx, cy), tip, side))
    ink.add(p + 0.3, "red" , halves_[0])
    ink.add(p + 0.3, "navy", unary_union(halves_[1:]))
    ink.add(p + 0.4, "mustard", circ(cx, cy, r * 0.12))
    n = G.text("N", "serif_bold", r * 0.42, cx, cy + r + 1.6, "center")
    ink.add(p + 0.4, "ink", n)
    return circ(cx, cy, r + 5)


# ====================================================================== the town
RIVER = [(236, 318), (238, 268), (250, 238), (282, 214), (300, 182), (296, 148), (306, 118), (334, 92),
         (352, 62), (350, 28), (360, -12)]
MAIN = [(-12, 118), (60, 124), (130, 119), (200, 125), (270, 120), (340, 126), (420, 121)]
OAK = [(166, -12), (160, 50), (166, 120), (161, 190), (168, 254)]
FOOT = [(-12, 248), (70, 254), (150, 251), (230, 255), (300, 249), (420, 254)]
ELM = [(-12, 86), (50, 90), (110, 84), (162, 88)]
MINOR = [
    [(236, -12), (232, 60), (238, 121)],                         # school street
    [(166, 186), (226, 190), (290, 186)],                        # downtown cross street
    [(226, 122), (222, 186), (228, 252)],                        # downtown north street
    [(338, 124), (366, 160), (372, 205), (392, 252)],            # east road to the church
    [(70, 120), (74, 86)], [(118, 86), (114, 20), (122, -12)],    # neighbourhood
    [(28, 86), (24, 40), (40, 22), (70, 18), (110, 22)],        # crescent
    [(400, 124), (396, 60), (404, -12)],
]
PARK_BLOB = [(14, 140), (70, 134), (138, 140), (148, 178), (142, 226), (96, 236), (40, 234), (14, 212)]
POND = [(64, 168), (88, 160), (110, 170), (108, 190), (84, 198), (62, 190)]
SLOTS = [  # (picture base x, y, scale), (banner centre x, y), banner colour
    ((70, 40, 1.0), (70, 30), "red"),        # house
    ((284, 46, 0.95), (276, 35), "navy"),    # school
    ((344, 170, 0.95), (343, 160), "plum"),  # church
    ((194, 136, 0.95), (194, 127.2), "teal"),  # diner (on Main St)
]


def _spl(pts):
    return LineString(HM.open_spline(pts, 12))


def map_layers(town=TOWN, landmarks=LANDMARKS, streets=STREETS, park=PARK, seed=SEED):
    """The whole printed map in board mm (0..W, 0..H). Returns (layers, min text fit)."""
    rnd = random.Random(seed * 7 + 3)
    ink = Ink()
    board = G.rrect(W, H, CORNER_R, 0, 0, 16)
    inner = box(7.5, 7.5, W - 7.5, H - 7.5)
    fits = []
    taken = []                                  # footprints the scatter must avoid
    ink.add(0, "land", board)
    # ---- hills along the top (two ranges, shaded right faces) + foothill sand
    ink.add(1, "land2", box(0, 238, W, H))
    far, near, shade = [], [], []
    x = -20.0
    while x < W + 20:
        wdt = rnd.uniform(46, 70)
        far.append(P((x, 252), (x + wdt / 2, 252 + rnd.uniform(34, 44)), (x + wdt, 252)))
        x += wdt * rnd.uniform(0.55, 0.75)
    x = -10.0
    while x < W + 20:
        wdt = rnd.uniform(34, 52)
        top = 256 + rnd.uniform(18, 28)
        tri = P((x, 256), (x + wdt / 2, top), (x + wdt, 256))
        near.append(tri)
        shade.append(P((x + wdt / 2, top), (x + wdt, 256), (x + wdt * 0.62, 256)))
        x += wdt * rnd.uniform(0.62, 0.8)
    farg = soft(unary_union(far), 1.2)
    nearg = soft(unary_union(near), 1.0)
    ink.add(2, "mtn_far", farg)
    ink.add(2.1, "mtn_far2", unary_union([P((t.exterior.coords[1]), t.exterior.coords[2],
                                             (t.exterior.coords[1][0] + 6, 252)) for t in far]).intersection(farg))
    ink.add(2.2, "ink", nearg.buffer(0.6).difference(box(-50, -50, W + 50, 256.2)))
    ink.add(2.3, "mtn", nearg)
    ink.add(2.4, "mtn2", unary_union(shade).intersection(nearg))
    taken.append(box(0, 236, W, H))
    # ---- river
    river = _spl(RIVER)
    ink.add(3, "bank", river.buffer(10.6, cap_style="flat"))
    ink.add(3.1, "water", river.buffer(9.0, cap_style="flat"))
    rip = []
    for k in range(26):
        f = (k + 0.5) / 26
        px, py, ang = along(river, f)
        off = (-3.5 if k % 2 else 3.2)
        a = math.radians(ang + 90)
        cx_, cy_ = px + off * math.cos(a), py + off * math.sin(a)
        d = (math.cos(math.radians(ang)) * 3.2, math.sin(math.radians(ang)) * 3.2)
        rip.append(stroke([(cx_ - d[0], cy_ - d[1]), (cx_, cy_ + 0.5), (cx_ + d[0], cy_ + d[1])], 0.8))
    ink.add(3.2, "water2", unary_union(rip).intersection(river.buffer(8.0)))
    taken.append(river.buffer(14))
    # ---- park + pond
    pk = blob(PARK_BLOB)
    ink.add(4, "grass2", pk.buffer(1.0))
    ink.add(4.1, "grass", pk)
    pond = blob(POND)
    path = LineString(HM.catmull_rom([(36, 152), (90, 146), (130, 160), (132, 206), (96, 222), (44, 218),
                                      (30, 186)], 10) + [(36, 152)])
    dashes = []
    L = path.length
    k = 0.0
    while k < L:
        seg = LineString([path.interpolate(k), path.interpolate(min(L, k + 3.2))])
        dashes.append(seg.buffer(1.0, cap_style="round"))
        k += 5.6
    ink.add(4.2, "sand", unary_union(dashes).difference(pond.buffer(2.5)))
    ink.add(4.3, "bank", pond.buffer(1.0))
    ink.add(4.4, "water", pond)
    ink.add(4.5, "water2", stroke([(76, 178), (82, 180), (88, 178)], 0.8))
    # bandstand
    bs = Pic()
    bs.add(box(-6, 0, 6, 1.4), "stone")
    for xx in (-5, -1.6, 1.6, 5):
        bs.add(box(xx - 0.5, 1.4, xx + 0.5, 7), "white")
    bs.add(soft(P((-8, 6.8), (8, 6.8), (0, 12.5)), 0.4), "red")
    taken.append(bs.place(ink, 50, 116, 196, 1.0, halo=False, outline=0.55))
    taken.append(pond.buffer(3))
    # ---- roads (main 10 mm, minor 6 mm), outlines first so junctions merge
    mains = [_spl(MAIN), _spl(OAK), _spl(FOOT)]
    minors = [_spl(ELM)] + [_spl(m) for m in MINOR]
    roads = [(l, 5.0) for l in mains] + [(l, 3.0) for l in minors]
    ink.add(10, "road_edge", unary_union([l.buffer(w + 0.9) for l, w in roads]))
    ink.add(10.1, "road", unary_union([l.buffer(w) for l, w in roads]))
    for l, w in roads:
        taken.append(l.buffer(w + 4.5))
    # bridges over the river: stone parapets + shadow
    rv = river.buffer(10.6, cap_style="flat")
    for l, w in roads:
        if l.intersects(river):
            span = l.buffer(w + 2.6, cap_style="flat").intersection(rv.buffer(2.0))
            ink.add(9.8, "ink", span.buffer(0.6))
            ink.add(9.9, "stone", span)
            ink.add(10.2, "road", l.buffer(w).intersection(rv.buffer(3.0)))
    # centre dashes on the main roads (not at junctions or on the river)
    dash = []
    others = unary_union([l.buffer(w + 3.5) for l, w in roads])
    for l in mains:
        L = l.length
        k = 4.0
        own = l.buffer(5.6)
        cross = others.difference(own).buffer(0)
        while k < L - 2:
            seg = LineString([l.interpolate(k), l.interpolate(min(L, k + 3.6))])
            if not seg.intersects(cross):
                dash.append(seg.buffer(0.55, cap_style="flat"))
            k += 7.2
    lab_clear = []
    for line, frac, txt in ((mains[0], 0.12, streets[0]), (mains[1], 0.30, streets[1]),
                            (mains[2], 0.63, streets[2]), (minors[0], 0.30, streets[3])):
        x_, y_, _ = along(line, frac)
        lab_clear.append(circ(x_, y_, G.text_width(txt, "sans_bold", 3.4) / 2 + 3))
    ink.add(10.3, "dash", unary_union(dash).difference(unary_union(lab_clear)))
    # yards / blocks: the land between the roads, tinted by district
    cutters = unary_union([l.buffer(w + 0.9) for l, w in roads] + [river.buffer(10.6, cap_style="flat"),
                                                                   box(0, 236, W, H), pk.buffer(1.0)])
    blocks = [b.buffer(-2.4).buffer(-2.0).buffer(2.0) for b in G.polys(inner.difference(cutters))]
    for i, b in enumerate(sorted([b for b in blocks if b.area > 150], key=lambda q: (q.centroid.x, q.centroid.y))):
        cx_, cy_ = b.centroid.x, b.centroid.y
        tint = "yard_town" if (168 < cx_ < 296 and 126 < cy_ < 248) else ["yard1", "yard2", "yard3"][i % 3]
        ink.add(1.5, tint, b)
    # ---- landmarks
    for (kind, label), ((px, py, s), (bx, by), col) in zip(landmarks, SLOTS):
        pic = PICTURES[kind]()
        taken.append(pic.place(ink, 50, px, py, s))
        fp, fit = banner(ink, label, bx, by, col, max_w=58.0)
        taken.append(fp)
        fits.append(fit)
    # ---- park + street names, town ribbon, compass
    fp, fit = banner(ink, park, 92, 228, "teal", cap=3.8, max_w=50)
    taken.append(fp)
    fits.append(fit)
    for line, frac, txt in ((mains[0], 0.12, streets[0]), (mains[1], 0.30, streets[1]),
                            (mains[2], 0.63, streets[2]), (minors[0], 0.30, streets[3])):
        road_text(ink, line, frac, txt, cap=3.4 if line in mains else 2.9)
    # town ribbon over the hills
    rw = min(150.0, max(96.0, G.text_width(town, "serif_bold", 12.0) + 34))
    ry = 278.0
    for sx in (-1, 1):
        x_in = W / 2 + sx * (rw / 2 - 6)
        x_out = W / 2 + sx * (rw / 2 + 13)
        tail = P((x_in, ry - 11), (x_out, ry - 11), (x_out - sx * 6, ry - 5.5), (x_out, ry), (x_in, ry))
        ink.add(90, "ink", tail.buffer(0.6))
        ink.add(90.1, "red2", tail)
    rib = G.rrect(rw, 19, 2.0, W / 2 - rw / 2, ry - 7)
    ink.add(90.2, "ink", rib.buffer(0.6))
    ink.add(90.3, "red", rib)
    ink.add(90.4, "cream", G.ring(G.rrect(rw - 4, 15, 1.4, W / 2 - rw / 2 + 2, ry - 5),
                                  G.rrect(rw - 5.6, 13.4, 1.0, W / 2 - rw / 2 + 2.8, ry - 4.2)))
    tt, fit = R.fit_text(town, "serif_bold", 9.0, W / 2, ry - 2.0, rw - 16, tracking=1.4)
    ink.add(90.5, "cream", tt)
    fits.append(fit)
    comp_fp = compass(ink, 30, 268, 15)
    # ---- scatter: houses, shops, trees, cacti
    block = unary_union(taken + [pk.buffer(2.0)])
    free = inner.difference(block)
    placed = []
    tries = 0
    while tries < 20000:
        tries += 1
        x, y = rnd.uniform(9, W - 9), rnd.uniform(9, 236)
        downtown = 168 < x < 296 and 126 < y < 248
        kind = "shop" if downtown and rnd.random() < 0.7 else ("house" if rnd.random() < 0.55 else "tree")
        fp = box(x - 6.0, y - 0.8, x + 6.0, y + 11.0) if kind != "tree" else box(x - 4.4, y - 0.6, x + 5.4, y + 8.6)
        if not free.contains(fp) or any(fp.intersects(o) for o in placed):
            continue
        if kind == "house":
            small_house(ink, x, y, rnd.uniform(1.0, 1.15), rnd.choice(ROOFS), rnd.choice(WALLS))
        elif kind == "shop":
            shop_block(ink, x, y, 1.0, rnd.choice(WALLS), rnd.choice(["red", "teal", "mustard", "plum", "blue"]))
        else:
            small_tree(ink, x, y, rnd.uniform(3.2, 4.2), shade=rnd.randrange(3))
        placed.append(fp)
    # trees in the park (dense, avoiding pond, path, bandstand, label)
    park_free = pk.buffer(-3).difference(unary_union([pond.buffer(4), path.buffer(3.5)] + taken))
    ptaken = []
    for _ in range(2500):
        x, y = rnd.uniform(14, 150), rnd.uniform(134, 238)
        fp = box(x - 4.2, y - 0.6, x + 5.2, y + 8.6)
        if park_free.contains(fp) and not any(fp.intersects(o) for o in ptaken):
            small_tree(ink, x, y, rnd.uniform(3.4, 4.4), shade=rnd.randrange(3))
            ptaken.append(fp)
    # cacti on the foothills
    no_cactus = unary_union([river.buffer(12)] + [l.buffer(w + 3) for l, w in roads] + [farg, nearg.buffer(1)]
                            + [comp_fp, pk])
    for _ in range(400):
        x = rnd.uniform(12, W - 12)
        y = rnd.uniform(240, 246)
        fp = box(x - 4, y - 0.5, x + 4, y + 9)
        if inner.contains(fp) and not fp.intersects(unary_union(taken[:1] and [river.buffer(12)] +
                                                                    [l.buffer(w + 3) for l, w in roads])) \
                and not any(fp.intersects(o) for o in ptaken):
            cactus(ink, x, y, rnd.uniform(0.9, 1.15))
            ptaken.append(fp.buffer(9))
    # cars on the main roads
    cols = ["red", "blue", "mustard", "teal", "coral", "white"]
    for i, (l, f) in enumerate(((mains[0], 0.33), (mains[0], 0.77), (mains[1], 0.12), (mains[1], 0.82),
                                (mains[2], 0.30), (mains[2], 0.88), (minors[1], 0.5))):
        x, y, ang = along(l, f)
        a = math.radians(ang + 90)
        off = 2.4 if i % 2 else -2.4
        car(ink, x + off * math.cos(a), y + off * math.sin(a), ang, cols[i % len(cols)])
    # ---- border: navy band + gold pinstripe
    ink.add(95, "navy", board.difference(box(5.0, 5.0, W - 5.0, H - 5.0)))
    ink.add(95, "mustard", G.ring(box(6.2, 6.2, W - 6.2, H - 6.2), box(7.0, 7.0, W - 7.0, H - 7.0)))
    return ink.layers(clip=board), min(fits)


# ====================================================================== tray
def knob(x, y, d):
    neck = box(x - KNOB_NECK / 2, y - (0.5 if d > 0 else KNOB_C), x + KNOB_NECK / 2, y + (KNOB_C if d > 0 else 0.5))
    return unary_union([neck, circ(x, y + d * KNOB_C, KNOB_R, 48)])


def tray_base():
    full = G.rrect(TW, TH, TRAY_R, 0, 0, 16)
    ys = TH / 2
    ups = unary_union([knob(TW * 0.28, ys, +1)])
    dns = unary_union([knob(TW * 0.72, ys, -1)])
    lower = full.intersection(box(0, 0, TW, ys)).union(ups).difference(dns).buffer(0)
    upper = full.intersection(box(0, ys, TW, TH)).union(dns).difference(ups).buffer(0)
    return lower, upper


def map_pin(cx, cy, s):
    """Engraved map pin: round head with a hole + point (strokes >= 2 mm)."""
    head = circ(cx, cy + 2.2 * s, 2.6 * s, 32)
    tip = P((cx - 2.15 * s, cy + 1.0 * s), (cx + 2.15 * s, cy + 1.0 * s), (cx, cy - 3.6 * s))
    return unary_union([head, tip]).difference(circ(cx, cy + 2.4 * s, 1.0 * s, 24))


def rails(town=TOWN):
    """(name, shape, engrave) in tray coords."""
    out = G.rrect(TW, TH, TRAY_R, 0, 0, 16)
    bot = out.intersection(box(0, 0, TW, RAIL_B))
    top = out.intersection(box(0, TH - RAIL_T, TW, TH))
    left = box(0, RAIL_B, RAIL_S, TH - RAIL_T)
    right = box(TW - RAIL_S, RAIL_B, TW, TH - RAIL_T)
    title = TITLE.format(town=town)
    txt, fit = R.fit_text(title, "serif_bold", 10.0, TW / 2, RAIL_B / 2 - 5.0, TW - 90, tracking=1.0)
    tw_ = txt.bounds[2] - txt.bounds[0]
    pins = unary_union([map_pin(TW / 2 - tw_ / 2 - 14, RAIL_B / 2, 2.0), map_pin(TW / 2 + tw_ / 2 + 14, RAIL_B / 2, 2.0)])
    eng = unary_union([txt, pins])
    return [("rail_bottom", bot, eng), ("rail_top", top, None), ("rail_side", left, None)], right, fit


def rail_sheet(rl):
    """Nest the 4 rails on common lines: back rail (rounded edge down), 2 side rails, front rail (rounded edge up).
    Returns (outline, shared cut lines, engraving)."""
    d = {nm: (g, e) for nm, g, e in rl}
    side = TH - RAIL_T - RAIL_B
    back = affinity.translate(d["rail_top"][0], 0, -(TH - RAIL_T))
    back = affinity.rotate(back, 180, origin=(TW / 2, RAIL_T / 2))
    s1 = box(0, RAIL_T, side, RAIL_T + RAIL_S)
    s2 = box(0, RAIL_T + RAIL_S, side, RAIL_T + 2 * RAIL_S)
    y0 = RAIL_T + 2 * RAIL_S
    fg, fe = d["rail_bottom"]
    front = affinity.translate(affinity.rotate(fg, 180, origin=(TW / 2, RAIL_B / 2)), 0, y0)
    feng = affinity.translate(affinity.rotate(fe, 180, origin=(TW / 2, RAIL_B / 2)), 0, y0)
    sheet = unary_union([back, s1, s2, front]).buffer(0)
    cuts = [LineString([(0, y), (side, y)]) for y in (RAIL_T, RAIL_T + RAIL_S, y0)]
    return sheet, cuts, feng


# ====================================================================== build
LOOSE = [  # (r, c): (x, y, rz, flipped) world target of the piece centre (tray centred at 0, 0)
    ((0, 7), (300.0, -118.0, 18.0, False)),
    ((1, 7), (268.0, -30.0, -24.0, False)),
    ((0, 6), (316.0, 62.0, 64.0, True)),
    ((1, 5), (128.0, -236.0, -9.0, False)),     # the school piece, in front of the tray
    ((0, 5), (262.0, 146.0, 14.0, False)),
]


def board_origin():
    return -TW / 2 + RAIL_S + CLR, -TH / 2 + RAIL_B + CLR


def build(town=TOWN, landmarks=LANDMARKS, streets=STREETS, park=PARK, render=True):
    if len(landmarks) != 4:
        raise ValueError("LANDMARKS needs 4 (kind, label) pairs")
    for k, _ in landmarks:
        if k not in PICTURES:
            raise ValueError(f"landmark kind {k!r}: use one of {', '.join(PICTURES)}")
    J = jigsaw()
    lower, upper, lc, uc = halves(J)
    layers, fit = map_layers(town, landmarks, streets, park)
    parts = []
    bx, by = board_origin()
    # production halves (not shown in 3D: the view parts below are cut from them)
    for nm, g, cuts, txt in (("puzzle_lower_half", lower, lc, "lower (rows 1-3)"),
                             ("puzzle_upper_half", upper, uc, "upper (rows 4-6)")):
        parts.append(Part(nm, PRINT_MAT, g, open_cuts=cuts, photo=g.buffer(-0.01), poses=[], count=1,
                          note=f"Puzzle, {txt} half: birch 3 mm, UV printed full bleed on the top face "
                               f"(uv_print/{nm}_600dpi.png), THEN cut on the same registration: the outline plus "
                               f"{len(cuts)} open single jigsaw lines (no offset, kerf only). 24 pieces drop out."))
        if render:
            paint(g, layers, C["land"], 600 / 25.4,
                               os.path.join(R.PROD_DIR, SLUG, "uv_print", f"{nm}_600dpi.png"))
    # 3D view: the puzzle in the tray minus the loose pieces, and the loose pieces on the table
    out_cells = {rc for rc, _ in LOOSE}
    k = ROWS // 2
    views = []
    for nm, rows_ in (("view_puzzle_lower", range(0, k)), ("view_puzzle_upper", range(k, ROWS))):
        g = unary_union([p for (r, c), p in J["cells"].items() if r in rows_ and (r, c) not in out_cells])
        g = g.buffer(-0.1).buffer(0)
        grooves = [x for ln in J["hlines"] + J["vlines"] for x in _lines(ln.intersection(g.buffer(-0.35)))]
        parts.append(Part(nm, PRINT_MAT, g, open_cuts=grooves, poses=[Pose((bx, by, tB))], count=0,
                          note="3D view only (qty 0): the assembled pieces in the tray, cut from the halves."))
        views.append(nm)
    for (r, c), (tx, ty, rz, flip) in LOOSE:
        p = J["cells"][(r, c)].buffer(-0.1)
        cx, cy = p.centroid.x, p.centroid.y
        if flip:
            cy = -cy
        a = math.radians(rz)
        rx_, ry_ = cx * math.cos(a) - cy * math.sin(a), cx * math.sin(a) + cy * math.cos(a)
        pose = Pose((tx - rx_, ty - ry_, tP if flip else 0.0), (180.0 if flip else 0.0, 0.0, rz))
        nm = f"view_piece_r{r + 1}c{c + 1}"
        parts.append(Part(nm, PRINT_MAT, p, poses=[pose], count=0,
                          note="3D view only (qty 0): a loose piece on the table" + (" (face down)" if flip else "")))
        views.append(nm)
    # tray
    bl, bu = tray_base()
    tx0, ty0 = -TW / 2, -TH / 2
    parts.append(Part("tray_base_lower", BASE_MAT, bl, poses=[Pose((tx0, ty0, 0.0))],
                      note="Tray base, front half: plain birch 3 mm. Locks to the back half on the 2 seam knobs; "
                           "customer glues the seam and the walnut rails on top."))
    parts.append(Part("tray_base_upper", BASE_MAT, bu, poses=[Pose((tx0, ty0, 0.0))],
                      note="Tray base, back half: plain birch 3 mm."))
    rl, right, rfit = rails(town)
    names = {"rail_bottom": "view_rail_front", "rail_top": "view_rail_back", "rail_side": "view_rail_side"}
    for nm, g, eng in rl:
        poses = [Pose((tx0, ty0, tB))]
        if nm == "rail_side":
            poses.append(Pose((tx0 + TW - RAIL_S, ty0, tB)))
        parts.append(Part(names[nm], RAIL_MAT, g, engrave=eng, poses=poses, count=0,
                          note="3D view only (qty 0): this rail is cut from the walnut_rails common-line file."))
    sheet, cuts, seng = rail_sheet(rl)
    parts.append(Part("walnut_rails", RAIL_MAT, sheet, engrave=seng, open_cuts=cuts, poses=[], count=1,
                      note=f"All 4 frame rails nested on common lines (one Ponoko walnut 3.2 mm part, "
                           f"{sheet.bounds[2]:.0f} x {sheet.bounds[3]:.0f} mm): cut the outline + {len(cuts)} shared single "
                           f"lines. Top strip = FRONT rail (shown upside down here), engraved "
                           f"\"{TITLE.format(town=town)}\" between two map pins (per order); bottom strip = back rail; "
                           f"the two short strips = side rails."))
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        lim = WALNUT_MAX if p.material == RAIL_MAT else SHEET
        if p.qty and (a > lim[0] or b > lim[1]):
            raise ValueError(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} mm exceeds the {lim} mm sheet")
    if render:
        tex = "map_print.png"
        paint(J["outline"], layers, C["land"], 7.0,
                           os.path.join(R.ROOT, "05_3D_Models", SLUG, "uv", tex))
        meta = fixkit_post._load(SLUG)
        for nm in views:
            meta["uv"][nm] = {"file": tex, "bounds": [0.0, 0.0, W, H], "trans": 0.0}
        fixkit_post._save(SLUG, meta)
    return parts, J, min(fit, rfit)


# ====================================================================== cost + product
PRICE = 119.0
BATCH = 10
HALVES_PER_LAYOUT = 8         # 406 x 166 mm halves on Pololu's 24 x 48 in UV bed: 4 orders per layout
HW = dict(glue=0.40, bag=0.30, card=0.60)       # ESTIMATES
BOX = 7.0                     # 18 x 15 x 2 in mailer (ESTIMATE)


def uv_costs():
    sqft = W * H / 92903.04
    setup = costing.UV_SETUP * math.ceil(2 * BATCH / HALVES_PER_LAYOUT) / BATCH
    return sqft, sqft * costing.UV_SQFT, setup


def alt_cost(cols, rows):
    """Cut $ of the puzzle interior lines for another grid (same generator)."""
    J = jigsaw(cols=cols, rows=rows)
    st = jigsaw_stats(J)
    return st["interior_cut"] / 25.4 * costing.RATES["birch_3"][2], st


@product
def hometown_map_puzzle(town=TOWN, landmarks=LANDMARKS, streets=STREETS, park=PARK):
    fixkit_post.reset(SLUG)
    parts, J, fit = build(town, landmarks, streets, park)
    st = jigsaw_stats(J)
    sqft, uv, setup = uv_costs()
    hw = sum(HW.values()) + uv + setup
    n_laser = sum(p.qty for p in parts if p.qty)
    summary = (f"Hometown map jigsaw: a {W / 25.4:.0f} x {H / 25.4:.0f} in ({W:.0f} x {H:.0f} mm) illustrated town "
               f"map of {town.title()} UV printed on 3 mm birch, {COLS * ROWS} classic tab-and-blank pieces (~51 mm), "
               f"the family's {', '.join(k for k, _ in landmarks)} drawn in with name banners; in a walnut frame "
               f"tray {TW:.0f} x {TH:.0f} x {tB + tR:.1f} mm engraved \"{TITLE.format(town=town)}\".")
    prod = Product(
        SLUG, f"Hometown Map Puzzle ({town.title()})", PRICE, "game", summary, parts,
        camera="top_3q", priority=1,
        hardware=["1 x wood glue sachet, 10 ml (PVA, e.g. Titebond II) for the tray",
                  "1 x zip bag for the 48 pieces; printed card (assembly + 'how we drew your town')",
                  "Kit box ~18 x 15 x 2 in (tray parts flat, puzzle halves already cut into pieces in the bag)"],
        assembly=[
            "Peel any masking off the walnut rails and the birch tray base.",
            "Lay the two birch base halves on a flat table and press the two seam knobs together so the base "
            "lies flat (the knobs only fit one way). Run a thin bead of wood glue along the seam from below "
            "first if you like a stiffer tray.",
            "Spread a thin line of wood glue under the front rail (the engraved one), lay it on the front edge of "
            "the base with the outer corners flush. Do the same with the back rail, then the two side rails "
            "between them. Wipe off any squeeze-out inside the frame at once.",
            "Weigh the frame down evenly with books for 1 hour (no weight on the middle).",
            "Tip the 48 pieces out picture side up and start with the edge pieces (the navy border) and the town "
            "ribbon. The finished puzzle drops into the tray with a little play and sits flush with the walnut.",
            "Care: dust with a dry cloth; keep out of direct sun (UV ink fades over years) and away from water.",
        ],
        sample_text=TITLE.format(town=town),
        personalization="TOWN (engraved on the frame and printed on the map ribbon, up to ~16 letters), 4 "
                        "LANDMARKS as (kind, label) in the house / school / church / diner spots (kinds: "
                        f"{', '.join(PICTURES)}; labels up to ~24 characters, 2 lines), 4 STREETS names, PARK name. "
                        "The town layout is the same invented map for every order (not a real street map). "
                        "CSV batch: `python kit_hometown_map_puzzle.py --csv orders.csv`.",
    )
    prod._hw_cost = hw
    prod._max_mm = TW
    prod._text_fit = fit
    alts = {}
    for cr in ((6, 4), (7, 5), (10, 8)):
        alts[cr] = alt_cost(*cr)
    head = HEAD.format(
        n=COLS * ROWS, neck=st["min_neck"], size=st["min_size"], icut=st["interior_cut"] / 1000,
        icut_in=st["interior_cut"] / 25.4, icut_d=st["interior_cut"] / 25.4 * costing.RATES["birch_3"][2],
        sqft=sqft, uv=uv, setup=setup, hw=hw, pieces=n_laser, fit=fit,
        a24=alts[(6, 4)][0], a35=alts[(7, 5)][0], a80=alts[(10, 8)][0],
        n24=alts[(6, 4)][1]["min_neck"], n80=alts[(10, 8)][1]["min_neck"], TW=TW, TH=TH)
    XA.finish(prod, PRICE, head, TOUCH, box=BOX,
              market="custom wooden map puzzles sell for about $59-119 on Etsy; $119 is the top of that band, "
                     "fair for a hand-illustrated map in a walnut tray",
              hw_note=f"(UV print {sqft:.2f} sq ft x $15 = ${uv:.2f} + ${setup:.2f} setup share, glue, bag, card) ")
    p50 = XA.price_for(prod, 0.5, BATCH, BOX)
    prod.process_notes += (
        f"\n**Price decision (FLAG FOR ANDREW).** ${PRICE:.0f} is the top of the $59-119 Etsy band. 50% at the "
        f"costing.py rates needs **${p50:.0f}**. The jigsaw cut alone is {st['interior_cut'] / 1000:.1f} m "
        f"(${st['interior_cut'] / 25.4 * costing.RATES['birch_3'][2]:.0f} at $0.15/in); a laser cuts that in ~4-5 "
        f"minutes, so a machine-time quote from Pololu (or cutting in-house) is the real lever, not fewer pieces. "
        f"Already cut: 3 mm (not 6 mm) birch everywhere, walnut only on the visible rails (3.2 mm), plain birch "
        f"base, 48 pieces (low end of 48-80).\n")
    return prod


HEAD = """Round 15 kit #189, built from the WRITTEN concept (no concept image). Codex/image generation was not used:
the whole map (hills, river, park, roads, every building, tree, car, the compass and the 4 landmark pictures) is
hand-built shapely geometry in this module; text uses geom.FONTS only. The price is my guess.

**Market decision: adult / family keepsake, labelled 14+.** A jigsaw for adults is not a children's product under
the CPSIA (designed primarily for 12 and under), so no third-party lab testing or CPC is needed as long as the
listing, photos and box say 14+ and it is not marketed as a toy. Even so, every piece is ~51 mm (smallest piece
dimension {size:.0f} mm, far outside the 31.7 mm small-parts cylinder) and the necks are wide.

**Jigsaw generator (this module).** 8 x 6 = {n} classic tab-and-blank pieces on a jittered grid (corners moved up
to 4.5% of a cell), each interior edge a randomised lollipop tab (centre, neck, head size, tilt, wiggle) with a
random in/out direction, seeded so the cut is repeatable. The pieces are found by polygonizing the cut lines and
checked: exactly one piece per cell, and the **narrowest neck of any piece is {neck:.1f} mm** (target >= 2 mm; a
3 mm birch neck under 5 mm snaps, so the tabs are sized for ~7 mm). Other grids, same generator: 24 pieces (6 x 4,
76 mm pieces, neck {n24:.1f} mm), 35 (7 x 5), 80 (10 x 8, 41 mm pieces, neck {n80:.1f} mm).

**Two halves.** The 16 x 12 in board is 304.8 mm deep, the full width of Pololu's 12 x 20 in sheet, so it is printed
and cut as two 406 x ~166 mm halves split along the middle jigsaw row line. The customer never sees the split (it
is just another piece edge). Pololu prints both halves on one bed layout, then cuts each on the same registration:
outline + open single jigsaw lines, kerf only (no offset), so the pieces fit snugly and hold together when lifted.

**Cut length (the big cost, costed honestly).** Jigsaw interior lines {icut:.1f} m ({icut_in:.0f} in = ${icut_d:.0f} at
$0.15/in) on top of the outlines. Fewer, larger pieces barely help because the line count only falls with the grid:
24 pieces ${a24:.0f}, 35 pieces ${a35:.0f}, 48 pieces ${icut_d:.0f}, 80 pieces ${a80:.0f} of jigsaw cut. 48 is the sweet
spot: a real puzzle (an hour's fun for a family) for ~$10 more than a 24-piece toddler tray.

**Tray.** Walnut only where it shows: 4 Ponoko walnut 3.2 mm rails (front rail 40 mm with the engraving, others
18 mm) glued by the customer onto a plain birch 3 mm base in 2 halves (knob seam). Outer {TW:.0f} x {TH:.0f} mm;
walnut's largest part is 444 x 40 mm (Ponoko max 295 x 508). Opening = puzzle + 0.8 mm a side.

**Vendor split.** Pololu: the 2 printed + cut puzzle halves and the 2 birch base halves (birch + UV print, which only
Pololu does). Ponoko: the 4 walnut rails with the engraving (Pololu has no walnut). Two parcels meet at the packer
(see touch points). UV print {sqft:.2f} sq ft x $15 = ${uv:.2f} + ${setup:.2f} setup share (4 orders' halves per $50 bed
layout, batch of 10 = 3 layouts). Hardware/print line: ${hw:.2f}.

**Test cut (Andrew):** one half on 3 mm birch: (1) kerf-only jigsaw fit (snug but not tight; if tight, offset the
lines 0.05 mm), (2) print-to-cut registration (the border must stay even), (3) neck strength (flex a piece),
(4) the base knob seam. Smallest map text scale {fit:.2f} (1.00 = full size). {pieces} laser parts per kit.
"""

TOUCH = [
    ("Enter town, 4 landmark labels, street names into the order CSV", "Andrew (order form)",
     "`python kit_hometown_map_puzzle.py --csv orders.csv` writes per-order print PNGs + cut files; an order form "
     "that writes the CSV removes this step"),
    ("UV print the 2 puzzle halves (4 orders per bed layout), cut outlines + jigsaw lines; cut the 2 base halves",
     "Pololu", "Print first, cut on the same registration; bag the 48 pieces"),
    ("Cut + engrave the walnut rails (front rail engraved per order)", "Ponoko", "Batch a week's rails on one sheet"),
    ("Pack puzzle bag, base halves, rails, glue, card; ship", "Pololu (Ponoko ships the rails to Pololu)",
     "Two vendors meet in one box: ask Ponoko to drop-ship rails to Pololu weekly"),
    ("Glue the tray (once, 1 h), do the puzzle", "Customer", "~10 min of work"),
]


# ====================================================================== CSV batch
def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out_root, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        town = (r.get("town") or "").strip().upper()
        rec = {"row": i, "order": "", "town": town, "text_scale": "", "status": ""}
        if not town:
            rec["status"] = "SKIPPED: town required"
            man.append(rec)
            continue
        try:
            lms = []
            for k in range(4):
                kind = (r.get(f"kind_{k + 1}") or LANDMARKS[k][0]).strip().lower()
                label = (r.get(f"label_{k + 1}") or LANDMARKS[k][1]).strip().upper()
                lms.append((kind, label))
            sts = [((r.get(f"street_{k + 1}") or "").strip().upper() or STREETS[k]) for k in range(4)]
            park = (r.get("park") or PARK).strip().upper()
            parts, J, fit = build(town, lms, sts, park, render=False)
            layers, _ = map_layers(town, lms, sts, park)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(town)}")
        os.makedirs(od, exist_ok=True)
        for p in parts:
            if p.name.startswith("puzzle_") or p.name == "rail_bottom":
                R.write_part_files(p, od, f"{SLUG}__{p.name}",
                                   f"{SLUG} - {p.name} - {town} - {model.MATERIALS[p.material]['label']}")
            if p.name.startswith("puzzle_"):
                paint(p.shape, layers, C["land"], 600 / 25.4, os.path.join(od, f"{p.name}_UVPRINT_600dpi.png"))
        paint(J["outline"], layers, C["land"], 4.0, os.path.join(od, "proof_map.png"))
        rec.update(order=os.path.basename(od), text_scale=f"{fit:.2f}",
                   status="OK" if fit >= 0.75 else "CHECK: long name shrunk, review proof_map.png")
        man.append(rec)
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=["row", "order", "town", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# Each order folder: 2 printed puzzle halves (cut DXF/SVG with open jigsaw lines + 600 dpi UV PNG), "
                "the engraved walnut front rail, a proof PNG. Shared every kit: tray_base_lower/upper, rail_top, "
                "rail_side (main production folder).\n")
    for m in man:
        print(f"{m['status'][:6]:7} {m['order'] or '-':36} {m['town']}")
    print("->", out_root)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Hometown map puzzle: per-order print + cut files")
    ap.add_argument("--csv", required=True, help="columns town, label_1..4 [, kind_1..4, street_1..4, park, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    m = run_batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
