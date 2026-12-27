"""Niche kit (2026-12, Filipino debut "18 Roses"): 18 Roses keepsake board, 350 x 350 mm.

Concept: 09_Ideabook/image_queue/out/concept/eighteen-roses-board/main.png

A square walnut board with a raised walnut frame. A blush-pink acrylic centre plaque is engraved with the
debutante's name in script and "DEBUT 18"; around it sit 18 birch tiles, each engraved with an outline rose and
one escort's name (TITO BEN, KUYA MARCO ...). Leans on a shelf / easel or hangs on the wall.

  back_left / back_right   Walnut 3.2 (Ponoko): the board in two pieces (350 > Ponoko's 295 mm max part); the
                           seam sits under the 3rd tile column and the plaque, so it never shows.
  frame_strips             Walnut 3.2 (Ponoko): FOUR identical 336 x 14 mm strips, common-line cut as one block
                           (open cuts between them). Glued pinwheel-fashion round the edge.
  rose_tiles               Baltic birch 3 mm (Pololu): all 18 tiles (47.5 x 58 mm) common-line cut as one 3 x 6
                           grid, each engraved with the rose and one name. (tile_01..18 are the 3D view only.)
  plaque                   Cast acrylic, pink 3 mm (Ponoko stock colour): name + DEBUT 18 + rose divider.

Personalisation is fully automatic: NAMES (18 strings from the order form), DEBUTANTE and SUBTITLE.
Names are upper-cased, set at 6 mm caps and wrapped to two lines if they are too wide; an over-long word raises.

    python run_kits.py eighteen-roses-board
    blender -b --factory-startup --python blender_build.py -- --samples 64 eighteen-roses-board
    blender -b --factory-startup --python kit_eighteen_roses_board.py -- --samples 64 eighteen-roses-board
    python kit_eighteen_roses_board.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "eighteen-roses-board"


# ================================================================== Blender side (scene + render + GLB)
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
        wal = BB.wood("erb_walnut", (0.085, 0.036, 0.015), (0.03, 0.012, 0.005), scale=2.2, rough=0.5, coat=0.08)
        bir = BB.wood("erb_birch", (0.90, 0.75, 0.53), (0.80, 0.63, 0.42), scale=2.0, rough=0.6)
        pink = BB.plain("erb_pink_acrylic", (0.80, 0.36, 0.34), rough=0.18, coat=0.4)
        frost = BB.plain("erb_pink_frost", (0.93, 0.80, 0.78), rough=0.85)
        burn = BB.plain("erb_burn", (0.035, 0.014, 0.006), rough=0.9)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                n = s.material.name.split(".")[0] if s.material else ""
                if n == "walnut":
                    s.material = wal
                elif n == "birch":
                    s.material = bir
                elif n == "blush_paint":
                    s.material = pink
                elif n == "engrave_frost":
                    s.material = frost
                elif n.startswith("engrave_burn"):
                    s.material = burn
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        for nm in ("_backdrop",):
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
        top = BB.wood("erb_table", (0.45, 0.27, 0.13), (0.30, 0.17, 0.07), scale=1.0, rough=0.55, coat=0.05)
        slab("_table", (2.0, 1.0, 0.03), (0.0, hi.y - 0.30, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("erb_wall", (0.82, 0.79, 0.74), rough=0.95)
        slab("_wall", (2.8, 0.02, 1.8), (0.0, hi.y + 0.011, z0 + 0.8), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 40.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.7, z0 + 0.9)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.17)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.5))
        az, el = math.radians(-20), math.radians(9)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.22
        dist = span * 0.5 / (cam.data.sensor_width * 0.75 / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.85
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # GPU memory: retry on the CPU
            print("GPU render failed, CPU fallback:", e, flush=True)
            sc.cycles.device = "CPU"
            bpy.ops.render.render(write_still=True)
        bf = os.path.join(out, f"{slug}.blend")
        try:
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

import geom as G  # noqa: E402
import model  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

model.MATERIALS.setdefault("acrylic_pink_3", dict(
    t=3.0, label="Cast acrylic, pink 3 mm (Ponoko stock colour)", render="pink_photo", laser=True))
PINK_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
             "https://www.ponoko.com/laser-cutting/acrylic")
try:                                   # costing.py has no coloured-acrylic rate yet (runtime only, not edited)
    import costing as _C
    _C.RATES.setdefault("acrylic_pink_3", PINK_RATE)
except Exception:                      # pragma: no cover
    pass

DEBUTANTE = "Isabella"
SUBTITLE = "DEBUT 18"
NAMES = ["DAD", "TITO BEN", "KUYA MARCO", "LOLO JOSE", "TITO RAY", "KUYA JM",
         "NINONG AL", "TITO JUN", "MIGUEL", "PAOLO", "CARLO", "TITO NOEL",
         "KUYA JAKE", "NINONG TOM", "RAFA", "ENZO", "LUIS", "GABBY"]

MB, MF, MT, MP = "walnut_3", "walnut_3", "birch_3", "acrylic_pink_3"
TB, TF, TT, TP = (model.MATERIALS[m]["t"] for m in (MB, MF, MT, MP))
OUT = 350.0                  # board size
FW = 14.0                    # frame strip width
SPLIT = 150.0                # back seam x (under tile column 3 and the plaque)
NC, NR = 6, 5                # tile ring: 6 across, 5 down -> 6 + 6 + 3 + 3 = 18
MARGIN, GAP = 6.0, 5.0
TW = (OUT - 2 * FW - 2 * MARGIN - (NC - 1) * GAP) / NC      # 47.5
TH = (OUT - 2 * FW - 2 * MARGIN - (NR - 1) * GAP) / NR      # 58.0
ROSE_W = 20.0                # tile rose width (mm)
NAME_CAP = 6.0
NAME_FONT = "sans"           # Bahnschrift (geom.FONTS "sans"): narrow bold-able sans, fits 1-line names
NAME_MAXW = TW - 6.0
PLAQUE_R = 7.0
LEAN = 12.0                  # leaning on the wall / easel
PRICE = 235.0                # = 50% at batch 10; the niche price ($45-90) is NOT reachable, see BUILD_NOTES
HW_COST = 0.95               # ESTIMATE: glue sachet 0.35, 2 sawtooth hangers 0.30, 4 felt dots 0.10, spacer card 0.20
BOX = 3.40                   # ESTIMATE: 15 x 15 in flat kit box + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 2 sawtooth hangers, felt dots, spacer card, 15 in flat box + card")


# ------------------------------------------------------------------ the rose (hand-built line art, 2 mm strokes)
def _spline(pts, n=24):
    """Catmull-Rom through pts -> LineString."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return LineString(out)


def _leaf(base, tip, wdt):
    """Solid almond leaf from base to tip."""
    (x0, y0), (x1, y1) = base, tip
    L = math.hypot(x1 - x0, y1 - y0)
    pts = [(L * s, wdt / 2 * math.sin(math.pi * s) ** 0.8) for s in [i / 20 for i in range(21)]]
    pts += [(L * s, -wdt / 2 * math.sin(math.pi * s) ** 0.8) for s in [i / 20 for i in range(20, -1, -1)]]
    g = Polygon(pts).buffer(0)
    g = affinity.rotate(g, math.degrees(math.atan2(y1 - y0, x1 - x0)), origin=(0, 0))
    return affinity.translate(g, x0, y0)


def rose_design():
    """Outline rose in design units (~22 wide, 2.0 strokes): a big open spiral heart (the rose's signature), two
    wrapping side petals with turned-out tips, a cup under the bloom, a short curved stem and two solid leaves."""
    w = 1.0     # half stroke
    cy = 7.0
    lines = []
    # spiral heart: 1.45 turns, 3.6 mm pitch (1.6 mm gap between turns)
    sp = []
    for i in range(0, 131):
        th = i / 130 * 2 * math.pi * 1.45
        r = 0.7 + 3.6 * th / (2 * math.pi)
        sp.append((r * math.cos(th + 1.2), cy + 1.2 + 0.88 * r * math.sin(th + 1.2)))
    lines.append(LineString(sp))
    # left petal wraps from the top round the left side to the bottom centre; right petal mirrors, overlapping
    lines.append(_spline([(-1.5, cy + 9.2), (-6.4, cy + 8.6), (-9.6, cy + 4.0), (-9.4, cy - 1.8), (-5.6, cy - 6.4),
                          (0.8, cy - 7.4)], 10))
    lines.append(_spline([(1.2, cy + 9.6), (6.6, cy + 8.2), (9.8, cy + 3.0), (9.0, cy - 2.6), (4.8, cy - 6.8),
                          (-1.2, cy - 7.0)], 10))
    # turned-out tip of the left petal
    lines.append(_spline([(-6.4, cy + 8.6), (-8.4, cy + 10.4), (-10.2, cy + 10.0)], 8))
    # stem
    lines.append(_spline([(0.0, cy - 7.6), (-0.3, cy - 11.0), (0.4, cy - 14.5), (1.6, cy - 17.4)]))
    g = unary_union([ln.buffer(w, quad_segs=6) for ln in lines])
    lf1 = _leaf((-0.2, cy - 11.6), (-8.6, cy - 8.8), 4.2)
    lf2 = _leaf((0.5, cy - 14.0), (8.8, cy - 12.2), 4.2)
    veins = [LineString([(-1.8, cy - 11.1), (-7.0, cy - 9.4)]).buffer(0.45),
             LineString([(2.1, cy - 13.6), (7.2, cy - 12.5)]).buffer(0.45)]
    g = unary_union([g, lf1, lf2]).difference(unary_union(veins))
    return G.drop_small_holes(g, 0.8)


_ROSE = None


def rose(width, cx, cy):
    """Rose `width` mm wide, centred on (cx, cy)."""
    global _ROSE
    if _ROSE is None:
        _ROSE = rose_design()
    g = _ROSE
    x0, y0, x1, y1 = g.bounds
    k = width / (x1 - x0)
    g = affinity.scale(g, k, k, origin=((x0 + x1) / 2, (y0 + y1) / 2))
    return XA.centre_on(g, cx, cy)


# ------------------------------------------------------------------ layout (board coords, origin lower-left, y up)
def tile_slots():
    """18 (x, y) lower-left corners in reading order: top row L->R, right column down, bottom row R->L, left up."""
    xs = [FW + MARGIN + i * (TW + GAP) for i in range(NC)]
    ys = [FW + MARGIN + j * (TH + GAP) for j in range(NR)]           # j = 0 bottom row
    top = [(x, ys[-1]) for x in xs]
    right = [(xs[-1], ys[j]) for j in range(NR - 2, 0, -1)]
    bottom = [(x, ys[0]) for x in reversed(xs)]
    left = [(xs[0], ys[j]) for j in range(1, NR - 1)]
    return top + right + bottom + left


def plaque_box():
    x0 = FW + MARGIN + TW + GAP
    y0 = FW + MARGIN + TH + GAP
    return x0, y0, OUT - x0, OUT - y0


def _name_lines(name):
    name = " ".join(name.upper().split())
    w = G.text_width(name, NAME_FONT, NAME_CAP) + 0.6 * (len(name) - 1) + 1.2
    if w <= NAME_MAXW:
        return [name]
    words = name.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        m = max(G.text_width(s, NAME_FONT, NAME_CAP) + 0.6 * (len(s) - 1) + 1.2 for s in (a, b))
        if best is None or m < best[0]:
            best = (m, [a, b])
    if best is None or best[0] > NAME_MAXW:
        raise ValueError(f"name too long for a {TW:.1f} mm tile at {NAME_CAP} mm caps: {name!r}")
    return best[1]


def tile_engrave(name):
    """Engraving of one tile in tile coords (0..TW, 0..TH): rose above, name below (>4 mm apart)."""
    lines = _name_lines(name)
    parts = []
    base = 7.0 if len(lines) == 1 else 15.5
    for k, s in enumerate(lines):
        parts.append(XA.bold_text(s, NAME_FONT, NAME_CAP, TW / 2, base - k * 9.0, "center", stroke=2.0))
    txt = unary_union(parts)
    top_txt = txt.bounds[3]
    r = rose(ROSE_W, TW / 2, 0)
    rh = r.bounds[3] - r.bounds[1]
    ry = TH - 5.0 - rh / 2
    if ry - rh / 2 < top_txt + 4.6:      # keep the two engravings separate (separate bounding boxes)
        r = rose(ROSE_W * (TH - 5.0 - top_txt - 4.6) / rh, TW / 2, 0)
        rh = r.bounds[3] - r.bounds[1]
        ry = TH - 5.0 - rh / 2
    r = XA.centre_on(r, TW / 2, ry)
    return unary_union([r, txt])


def tile_shape():
    return G.rect(TW, TH)


def plaque_shape():
    x0, y0, x1, y1 = plaque_box()
    return G.rrect(x1 - x0, y1 - y0, PLAQUE_R, 0.0, 0.0)


def plaque_art(name=DEBUTANTE, sub=SUBTITLE):
    """Name, subtitle, rose and two rules in plaque coords: CUT THROUGH the pink acrylic so the walnut back shows
    as dark-brown lettering (like the concept); gaps under 2.4 mm are closed so no thin acrylic webs are left."""
    x0, y0, x1, y1 = plaque_box()
    W, H = x1 - x0, y1 - y0
    nm = G.text(name.upper(), "script_neon", 30.0, 0, 0, "left")
    k = min(1.0, (W - 36) / (nm.bounds[2] - nm.bounds[0]))
    nm = affinity.scale(nm, k, k, origin=(0, 0))
    nm = nm.buffer(0.6, quad_segs=4)
    nm = XA.centre_on(nm, W / 2, H - 52)
    sb = XA.bold_text(sub.upper(), "clean_bold", 13.0, W / 2, 0, "center", tracking=0.8, stroke=2.4)
    sb = XA.centre_on(sb, W / 2, H - 92)
    r = plaque_rose()
    ry0, ry1 = r.bounds[1], r.bounds[3]
    yl = (ry0 + ry1) / 2 + 4.0
    rules = unary_union([G.line_rect(W / 2 - 66, yl, W / 2 - 23, yl, 2.2),
                         G.line_rect(W / 2 + 23, yl, W / 2 + 66, yl, 2.2)])
    return unary_union([nm, sb, rules]).buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)


def plaque_rose():
    """The divider rose is ENGRAVED (frosted), not cut: cut through, its petals would drop out as fragile slivers."""
    x0, y0, x1, y1 = plaque_box()
    return rose(26.0, (x1 - x0) / 2, (y1 - y0) - 130)


MIN_ISLAND = 8.0     # counters smaller than this (mm2) are left open (walnut shows)


def plaque_cut(name=DEBUTANTE, sub=SUBTITLE):
    """Plaque outline minus the art. The letter counters / rose centre drop out as separate islands; they stay in
    the same part (same cut, no double counting) and the customer glues them back in place."""
    g = plaque_shape().difference(plaque_art(name, sub))
    ps = []
    for q in G.polys(g):                 # opening per piece: drop acrylic slivers behind necks under 2.2 mm
        e = G.polys(q.buffer(-1.1, quad_segs=6))
        if e:
            ps.append(max(e, key=lambda u: u.area).buffer(1.1, quad_segs=6).intersection(q))
    ps = sorted(ps, key=lambda q: -q.area)
    keep = [ps[0]] + [q for q in ps[1:] if q.area >= MIN_ISLAND and q.buffer(-1.0).area > 0]
    return unary_union(keep), len(keep) - 1


def frame_block():
    """Four 336 x FW strips, common-line cut: outline + 3 open cuts."""
    L = OUT - FW
    shape = G.rect(L, 4 * FW)
    opens = [LineString([(0, FW * i), (L, FW * i)]) for i in (1, 2, 3)]
    return shape, opens


def tiles_block(names):
    """3 x 6 grid of tiles, common-line cut, each engraved."""
    cols, rows = 3, 6
    shape = G.rect(cols * TW, rows * TH)
    opens = [LineString([(TW * i, 0), (TW * i, rows * TH)]) for i in range(1, cols)]
    opens += [LineString([(0, TH * j), (cols * TW, TH * j)]) for j in range(1, rows)]
    eng = []
    for k, n in enumerate(names):
        c, r = k % cols, rows - 1 - k // cols
        eng.append(affinity.translate(tile_engrave(n), c * TW, r * TH))
    return shape, opens, unary_union(eng)


def _P(x, y, layer):
    """Board-plane pose: board x -> world X, board y -> world Z (up), front = -Y. layer 0 = back."""
    return Pose((x - OUT / 2, -(TB if layer else 0.0), y), (90, 0, 0))


HEAD = """Niche-list kit (2026-12, Filipino / Filipino-American debut, "18 Roses"). Concept: `09_Ideabook/image_queue/out/concept/eighteen-roses-board/main.png`.

**Design.** A 350 x 350 mm walnut board (two pieces, seam hidden under the tiles and plaque) with a 14 mm walnut frame of four identical strips glued round the edge pinwheel-fashion. In the middle a blush-pink acrylic plaque engraved with the debutante's name (script), "DEBUT 18" and a rose between two rules. Around it 18 birch tiles (6 + 3 + 6 + 3), each engraved with the same outline rose and one escort's name, in the order the roses are danced (reading order from the top left, clockwise).

**Differences from the concept.** The concept shows 16 tiles (5 x 5 ring); the spec needs 18, so the ring is 6 across x 5 down and the tiles are a little narrower (47.5 x 58 mm, portrait). Tiles have square corners (they are common-line cut as one grid to save ~$11 of cutting a kit). The rose is a hand-built bold line rose (Codex image tool was at its usage limit), ~21 mm wide on the tiles so engraving stays affordable; the concept's roses fill the tile. Each tile carries a name under its rose (spec), which the concept does not show. Engraved pink acrylic goes frosted pale pink, not the concept's dark brown lettering (no paint fill allowed). The frame is 3.2 mm walnut on the board (flush with the tiles' face), not the concept's deep moulded frame.

**Personalisation (automatic, no manual steps).** The order form's 18-name list feeds `NAMES` (upper-cased; 6 mm caps; a name too wide for one line wraps to two at a space; a single word over ~9 letters raises an error at order time so the form can cap the field at 16 characters / 9 per word). `DEBUTANTE` is fitted to the plaque width. Running `python run_kits.py eighteen-roses-board` with the order's fields regenerates the two personalised files (`rose_tiles`, `plaque`); the walnut files never change.

**Vendor split.** Walnut back halves + frame strips + pink plaque: Ponoko (solid walnut 3.2 mm and stock pink cast acrylic; Pololu has neither). Birch tile grid: Pololu (birch ply, engraving) - or put the whole kit on the Ponoko order (Ponoko also cuts birch ply) so one box ships; costing uses the Pololu birch rate as a proxy.

**No finishing.** Raw walnut, raw birch, cast acrylic off the laser. No paint, stain or clear coat."""

TOUCH = [
    ("Cut the walnut back halves + frame strips; cut + engrave the pink plaque", "Ponoko",
     "Walnut files are fixed; plaque file is per order"),
    ("Cut + engrave the birch tile grid (per order); pack the kit", "Pololu (or Ponoko, one order)",
     "Walnut drop-shipped in, or the whole kit on Ponoko"),
    ("Glue sachet, sawtooth hangers, felt dots, spacer card, printed card, box", "Hardware supplier / packer",
     "Pre-counted bag"),
    ("Per-order text: the web order form writes DEBUTANTE + the 18 NAMES, a script runs run_kits and uploads the "
     "two per-order SVGs", "Automatic (order webhook)", "No Andrew touch once the webhook is wired; until then ~3 min"),
    ("Glue the frame strips and the back seam, lay out and glue tiles + plaque", "Customer",
     "Steps on the card, ~20 min + 1 h dry"),
]


@product
def eighteen_roses_board(names=None, debutante=DEBUTANTE, subtitle=SUBTITLE):
    names = list(names or NAMES)
    assert len(names) == 18, "the 18 Roses board needs exactly 18 names"
    parts = []
    # back: two walnut pieces
    parts.append(Part("back_left", MB, G.rect(SPLIT, OUT), poses=[_P(0, 0, 0)],
                      note="Walnut back, left piece (seam under tile column 3 and the plaque)."))
    parts.append(Part("back_right", MB, G.rect(OUT - SPLIT, OUT), poses=[_P(SPLIT, 0, 0)],
                      note="Walnut back, right piece."))
    # frame: production block + 3D strips
    fshape, fopens = frame_block()
    parts.append(Part("frame_strips", MF, fshape, open_cuts=fopens, poses=[], count=1,
                      note=f"FOUR identical {OUT - FW:.0f} x {FW:.0f} mm strips, common-line cut (open cuts on the CUT "
                           "layer). Glued round the board edge pinwheel-fashion."))
    L = OUT - FW
    strip = G.rect(L, FW)
    fposes = [_P(0, 0, 1)]                                                   # bottom
    fposes.append(Pose((OUT / 2, -TB, 0.0), (90, -90, 0)))                    # right (rotated)
    fposes.append(Pose((OUT / 2, -TB, OUT), (90, 180, 0)))                    # top
    fposes.append(Pose((-OUT / 2, -TB, OUT), (90, 90, 0)))                    # left
    parts.append(Part("view_frame_strip", MF, strip, poses=fposes, count=0,
                      note="3D view only (qty 0): the strips come from the frame_strips file."))
    # tiles: production grid + 3D tiles
    tshape, topens, teng = tiles_block(names)
    parts.append(Part("rose_tiles", MT, tshape, engrave=teng, open_cuts=topens, poses=[], count=1,
                      note="All 18 tiles common-line cut as a 3 x 6 grid; tile k (reading order) = k-th name. "
                           "Per-order file."))
    for k, ((x, y), n) in enumerate(zip(tile_slots(), names)):
        parts.append(Part(f"view_tile_{k + 1:02d}", MT, tile_shape(), engrave=tile_engrave(n),
                          poses=[_P(x, y, 1)], count=0, note="3D view only (qty 0): cut from rose_tiles."))
    x0, y0, x1, y1 = plaque_box()
    pshape, nisl = plaque_cut(debutante, subtitle)
    parts.append(Part("plaque", MP, pshape, engrave=plaque_rose(), engrave_render="eng_frost", poses=[_P(x0, y0, 1)],
                      note=f"Blush-pink acrylic centre plaque; name, DEBUT 18 and rules cut THROUGH so the walnut "
                           f"shows as the lettering. Includes {nisl} small counter pieces (insides of letters) "
                           f"that the customer glues back in place. Per-order file."))
    comps = [Component("sawtooth hanger", "box", (40.0, 1.0, 8.0), "brass",
                       poses=[Pose((-20.0, 1.0, OUT - 40.0), (0, 0, 0))])]
    summary = (f"18 Roses debut keepsake board, {OUT:.0f} x {OUT:.0f} mm ({OUT / 25.4:.1f} in square): walnut board "
               f"and frame, blush-pink acrylic centre plaque engraved \"{debutante.upper()}\" / \"{subtitle}\", and 18 "
               f"birch tiles each engraved with a rose and an escort's name. Leans on a shelf or hangs on the wall.")
    prod = Product(
        SLUG, "18 Roses Debut Keepsake Board", PRICE, "milestone", summary, parts, components=comps,
        camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (10 ml)", "2 x sawtooth picture hangers with nails",
                  "4 x clear felt bumper dots 8 mm", "Printed spacer card (5 mm gap guide) + assembly card"],
        assembly=[
            "Lay the two walnut back pieces face up on a flat table, the straight seam edges pushed tight together.",
            "Glue the four frame strips round the edge, pinwheel-fashion (each strip's end butts the side of the "
            "next). They hold the two back pieces together.",
            "Peel both films off the pink plaque and glue it in the centre (the spacer card gives the 5 mm gap to "
            "the tile ring).",
            "Snap the 18 tiles out of the grid and lay them round the plaque in name order: top row left to right, "
            "down the right side, bottom row right to left, up the left side. Use the spacer card for 5 mm gaps, "
            "then glue each one down.",
            "Weigh flat for 1 hour. Fix the sawtooth hangers to the back 40 mm from the top for the wall, or stick "
            "the felt dots under the bottom edge and lean it on a shelf or easel.",
        ],
        sample_text=f"{debutante.upper()} / {subtitle} / " + ", ".join(names[:3]) + " ...",
        personalization="DEBUTANTE (first name, fitted to the plaque); SUBTITLE (default DEBUT 18); NAMES: exactly 18 "
                        "escort names from the order form list, max 16 characters, max ~9 letters per word; wraps to "
                        "two lines automatically.",
    )
    prod._hw_cost = HW_COST
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=BOX,
                     market="niche list: Filipino debut 18 Roses keepsake boards US$45-90 typical")


def cost_report(price=None):
    import costing
    import products as PR
    costing.RATES.setdefault("acrylic_pink_3", PINK_RATE)
    costing.EXTRAS[SLUG] = EXTRAS
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [eighteen_roses_board]
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    if price:
        prods[0].price = price
    c = costing.product_costs(prows, prods)[0]
    print(f"EXTRAS[{SLUG!r}] = {costing.EXTRAS[SLUG]}")
    print(f"costing.py: price ${c['price']}  unit@10 ${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%"
          f"  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)  fab ${c['fab_variable']}")
    for r in prows:
        if r["qty"]:
            pc, d = costing.part_cost(r)
            print(f"  {r['part']:14} {r['material']:15} cut {r['cut_in']:6.1f} in  eng {r['engrave_sqin']:5.2f} sqin  "
                  f"${pc:6.2f}  " + " ".join(f"{k}={v:.2f}" for k, v in d.items() if v))
    return c


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
