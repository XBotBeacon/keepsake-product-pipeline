"""Niche kit (2026-12, basketball 1,000-point scorers): 1,000-point ball plaque.

Concept: 09_Ideabook/image_queue/out/concept/thousand-point-ball-plaque/main.png

Three laser parts, one vendor (Ponoko), customer glues the layers:
  backer  Birch 3: the ball outline + 6 mm rim, grown into two wings behind the banner tails; flat foot so it
          leans on a shelf. Plain (no engraving).
  ball    Orange cast acrylic 3 (Ponoko stock colour): the basketball. Seams are CUT channels (2.6 mm), not
          engraving: per inch they are cheaper than engraved curves at the COSTING rate ($1/sq in of each block's box,
          capped at 6x inked area) and they read as real grooves like the concept. The channels stop 2.5 mm short of
          the rim and of each other, so the ball stays ONE piece. "1,000 CAREER POINTS" / date engraved (frosts pale).
  banner  Walnut 3.2: ribbon banner with stepped swallowtail ends, name + number engraved (dark).

Lettering: Outfit SemiBold (geom.FONTS "clean_bold", OFL) condensed to 78% and thickened so every stem is
>= 2.5 mm: the concept's heavy condensed sans, at a lower engraved-box area than a wide face.

World: plaque centred on x = 0, front toward -Y, foot on the table (z = 0), mm. Leans back 7 deg (Product.lean).

    python run_kits.py thousand-point-ball-plaque
    python kit_thousand_point_ball_plaque.py --cost
    blender -b --factory-startup --python blender_build.py -- --no-render thousand-point-ball-plaque
    blender -b --factory-startup --python kit_thousand_point_ball_plaque.py -- --samples 64 thousand-point-ball-plaque
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "thousand-point-ball-plaque"
ORANGE_KEY = "acrylic_orange_3"
ORANGE_RGB = (0.85, 0.095, 0.0)          # linear, Ponoko orange cast acrylic (as kit_family_handprints)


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
        orange = BB.plain("tpb_orange_acrylic", ORANGE_RGB, rough=0.45, coat=0.15)
        frost = BB.plain("tpb_orange_frost", (0.80, 0.36, 0.17), rough=0.9)   # engraved cast acrylic frosts pale
        wal = BB.wood("tpb_walnut", (0.10, 0.045, 0.02), (0.04, 0.016, 0.007), scale=3.0, rough=0.5, coat=0.08)
        bir = BB.wood("tpb_birch", (0.86, 0.68, 0.45), (0.74, 0.56, 0.36), scale=2.0, rough=0.6)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            is_orange = o.get("material") == ORANGE_KEY
            for i, s in enumerate(o.material_slots):
                n = s.material.name.split(".")[0] if s.material else ""
                if is_orange:
                    s.material = frost if n.startswith("engrave") else orange
                elif n == "walnut":
                    s.material = wal
                elif n == "birch":
                    s.material = bir
                elif n.startswith("engrave"):
                    b = s.material.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.022, 0.010, 0.005, 1)
                    b.inputs["Roughness"].default_value = 0.9
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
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
        top = BB.wood("tpb_table", (0.55, 0.36, 0.19), (0.40, 0.25, 0.12), scale=1.0, rough=0.55, coat=0.05)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.05, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("tpb_wall", (0.80, 0.77, 0.72), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.012, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 34.0
        L.size = 1.2
        L.color = (1.0, 0.94, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.6, z0 + 0.8)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 - 0.01, z0 + (hi.z - z0) * 0.50))
        az, el = math.radians(-22), math.radians(8)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.x - lo.x) * 1.12
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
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

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

model.MATERIALS.setdefault(ORANGE_KEY, dict(
    t=3.0, label="Cast acrylic, orange 3 mm (Ponoko stock colour)", render="ochre_photo", laser=True))
# costing.py has no coloured-acrylic rate: same runtime estimate as the red / black / pink kits (not edited in costing.py)
costing.RATES.setdefault(ORANGE_KEY, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                      "https://www.ponoko.com/laser-cutting/acrylic"))

NAME = "JORDAN ELLIS #23"
LINE2 = "1,000 CAREER POINTS"
LINE3 = "JAN 17, 2027"

MB, MA, MW = "birch_3", ORANGE_KEY, "walnut_3"
TB, TA, TW = (model.MATERIALS[m]["t"] for m in (MB, MA, MW))

# ------------------------------------------------------------------ dimensions (mm), plaque coords: ball centre = (0, 0)
R = 86.0                 # ball radius
RIM = 6.0                # birch rim round the ball
WING = 3.0               # birch margin round the banner
FOOT = 3.0               # flat cut off the bottom of the backer (it leans on a shelf)
BH = 34.0                # banner height (main band)
YB0 = -0.12 * R          # banner bottom at the middle
ARCH = 3.0               # banner rises this much at the middle
BX = 104.0               # main band half-width
HALF = 117.0             # tail tip half-width
DROP = 7.0               # tails step down
TAIL_H = 30.0            # tail height
NOTCH = 12.0             # swallowtail notch depth
SW = 2.6                 # seam channel width
EDGE = 2.5               # acrylic web left between a channel end and the rim
FONT = "clean_bold"      # Outfit SemiBold (OFL)
SX = 0.64                # horizontal condense
STROKE = 2.5             # min stem after thickening
GAP = 0.8                # min gap between letters after thickening
NAMECAP, CAP2 = 12.5, 7.5
STEM = 0.1935            # Outfit SemiBold 'I' stem / cap (measured)

PRICE = 62.0
HW_COST = 0.40           # ESTIMATE: wood-glue sachet 0.30 + 2 felt dots 0.10
BOX = 2.00               # ESTIMATE: flat kraft mailer ~290 x 230 + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 2 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


# ------------------------------------------------------------------ helpers
def ctext(s, cap, y, max_w=None):
    """Condensed heavy text centred on x = 0, baseline y; every stem >= STROKE; letters kept GAP apart."""
    need = max(0.0, (STROKE - STEM * cap * SX) / 2)
    track = (2 * need + GAP) / SX
    g = G.text(s, FONT, cap, 0.0, y, "center", tracking=track)
    k = 1.0
    w = g.bounds[2] - g.bounds[0]
    if max_w and w * SX + 2 * need > max_w:
        k = max_w / (w * SX + 2 * need)
    g = affinity.scale(g, SX * k, k, origin=(0, y))
    if need > 0:
        g = g.buffer(need * k, quad_segs=4)
    return g, k


def arc(cx, cy, r, a0, a1, n=160):
    return LineString([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                        cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)])


def min_stroke(g, lo=0.5, hi=6.0):
    """Largest d (mm) such that a morphological opening of diameter d removes no piece bigger than corner
    trimming (area > 0.6 d^2): i.e. the narrowest stroke or web in g is about d."""
    def ok(d):
        o = g.buffer(-d / 2, quad_segs=8).buffer(d / 2, quad_segs=8)
        gone = g.difference(o.buffer(0.01))
        return all(p.area <= 0.6 * d * d for p in G.polys(gone))
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ok(m) else (lo, m)
    return lo


# ------------------------------------------------------------------ shapes
def banner_top(x):
    return YB0 + BH + ARCH * (1 - (x / BX) ** 2)


def banner_shape():
    n = 60
    xs = [-BX + 2 * BX * i / n for i in range(n + 1)]
    band = Polygon([(x, YB0 + ARCH * (1 - (x / BX) ** 2)) for x in xs]
                   + [(x, banner_top(x)) for x in reversed(xs)])
    tails = []
    for s in (-1, 1):
        y0 = YB0 - DROP
        x_in = s * (BX - 14.0)                      # tail tucks under the band end
        pts = [(x_in, y0), (s * HALF, y0), (s * (HALF - NOTCH), y0 + TAIL_H / 2), (s * HALF, y0 + TAIL_H),
               (x_in, y0 + TAIL_H)]
        tails.append(Polygon(pts).buffer(0))
    g = unary_union([band] + tails)
    return g.buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)


def ball_disc():
    return Point(0, 0).buffer(R, 256)


def seam_lines():
    yt = banner_top(0.0)
    return [
        LineString([(0, yt - 6.0), (0, R)]),                                   # vertical, top
        arc(-1.55 * R, 0.30 * R, 1.25 * R, -40, 40),                           # left side curve
        arc(1.55 * R, 0.30 * R, 1.25 * R, 140, 220),                           # right side curve
        arc(0.0, 1.37 * R, 2.15 * R, 228, 312),                                # bottom curve (concave up)
    ]


def seam_channels():
    """Channel polygons: clipped EDGE inside the rim; upper seams end under the banner, lower ones stay below
    the text; nothing outside the banner closes a loop, so the ball stays one piece."""
    inside = ball_disc().buffer(-EDGE - SW / 2)
    keep_lo = box(-R, -R, R, -0.55 * R)                                        # lower seams: under the text block
    xs = [-R + 2 * R * i / 40 for i in range(41)]
    upper = Polygon([(x, banner_top(max(-BX, min(BX, x))) - 4.0) for x in xs] + [(R, R + 1), (-R, R + 1)])
    chans = []
    for i, ln in enumerate(seam_lines()):
        c = ln.intersection(inside)
        if c.is_empty:
            continue
        zone = upper if i < 3 else keep_lo
        c = c.intersection(zone)
        chans.append(c.buffer(SW / 2, quad_segs=6))
    return unary_union(chans)


def ball_shape():
    g = ball_disc().difference(seam_channels())
    assert g.geom_type == "Polygon", "seam channels split the ball"
    return g


def ball_text(l2=LINE2, l3=LINE3):
    b2 = YB0 - 7.0 - CAP2
    b3 = b2 - CAP2 - 6.5
    a, k2 = ctext(l2, CAP2, b2, max_w=2 * math.sqrt(R ** 2 - b2 ** 2) - 30)
    b, k3 = ctext(l3, CAP2, b3, max_w=2 * math.sqrt(R ** 2 - b3 ** 2) - 30)
    g = unary_union([a, b])
    assert g.within(ball_shape().buffer(-3.0)), "ball text runs into a seam or the rim"
    return g, min(k2, k3)


def name_text(name=NAME):
    yc = YB0 + BH / 2 + ARCH * 0.6
    g, k = ctext(name, NAMECAP, yc - NAMECAP / 2, max_w=2 * BX - 22)
    assert g.within(banner_shape().buffer(-3.0)), "name runs off the banner"
    return g, k


def backer_shape():
    tails = [box(min(s * (BX - 14.0), s * HALF), YB0 - DROP, max(s * (BX - 14.0), s * HALF), YB0 - DROP + TAIL_H)
             for s in (-1, 1)]                                                 # notch filled: shorter outline
    g = unary_union([Point(0, 0).buffer(R + RIM, 256),
                     unary_union([banner_shape()] + tails).buffer(WING, quad_segs=8)])
    g = g.buffer(10.0, quad_segs=10).buffer(-10.0, quad_segs=10)              # fillet the wing joins
    return g.difference(box(-400, -400, 400, -(R + RIM) + FOOT))


Y_FOOT = -(R + RIM) + FOOT                                                     # plaque y of the flat foot


def _pose(y_back):
    return Pose((0.0, y_back, -Y_FOOT), (90, 0, 0))


HEAD = """Niche-list kit (2026-12, basketball 1,000-point scorers). Concept: `09_Ideabook/image_queue/out/concept/thousand-point-ball-plaque/main.png`.

**Design.** A birch backer (ball + 6 mm rim, with wings behind the banner tails) carries an orange cast-acrylic basketball. The seams are 2.6 mm channels cut through the acrylic (birch shows in the grooves, like the concept's recessed seams). A walnut ribbon banner with stepped swallowtail ends crosses the upper middle, engraved with the name and number; "1,000 CAREER POINTS" and the date are engraved on the ball below it. No team, league or brand marks.

**Budget-first choices.** Seams cut, not engraved (engraved curves cost ~2x per mm at the COSTING rate and merge with the text into one big billed box); the equator seam hides under the banner and is not cut at all; the concept's extra arc above the banner is left out (+$1.90). Lettering is Outfit SemiBold condensed to 78% and thickened to >= 2.5 mm stems (measured min 2.18 mm): it looks like the concept's heavy condensed sans and has ~30% less engraved box area than the plain face. Three parts, one vendor.

**Vendor split.** All three parts from Ponoko: birch 3 mm, solid walnut 3.2 mm and stock orange cast acrylic 3 mm in one order and one shipment (Pololu has no walnut or coloured acrylic, so a Pololu birch backer would only add a second order). costing.py prices birch and walnut at its Pololu-route rates and orange acrylic at the runtime coloured-acrylic estimate ($6/sq ft, $0.15/in, as the red/black/pink kits).

**Engraving on orange acrylic.** Engraved cast acrylic frosts to a pale matte orange, not the concept's dark brown; the render shows it honestly. No paint fill.

**No finishing.** Raw birch and walnut off the laser, acrylic with its film peeled by the customer."""

TOUCH = [
    ("Per order: name/number and the two ball lines into the CSV row -> `python run_kits.py` (or the batch personaliser) -> "
     "SVGs to Ponoko", "Store automation (Andrew today, ~3 min)", "Fit check flags any line shrunk below 85%"),
    ("Cut birch backer; cut + engrave the orange ball and the walnut banner; pack flat", "Ponoko (one order)",
     "Parts come off the laser finished"),
    ("Glue sachet, felt dots, printed card, mailer", "Hardware supplier / packer", "Stock items"),
    ("Peel the acrylic film, glue ball to backer and banner across the ball", "Customer (~10 min + 1 h dry)", ""),
]


@product
def thousand_point_ball_plaque(name=NAME, line2=LINE2, line3=LINE3):
    ball_eng, k_ball = ball_text(line2, line3)
    name_eng, k_name = name_text(name)
    parts = [
        Part("backer", MB, backer_shape(), poses=[_pose(0.0)],
             note="Birch 3 backer: ball outline + 6 mm rim with wings behind the banner tails; flat foot. Plain."),
        Part("ball", MA, ball_shape(), engrave=ball_eng, poses=[_pose(-TB)],
             note="Orange cast acrylic 3 (Ponoko): basketball with cut seam channels; two lines engraved (frost)."),
        Part("banner", MW, banner_shape(), engrave=name_eng, poses=[_pose(-TB - TA)],
             note="Walnut 3.2 ribbon banner, name + number engraved. Glued across the ball; tails stand 3 mm "
                  "off the birch wings."),
    ]
    comps = []                      # felt dots sit on the hidden back face; not modelled
    bk = backer_shape().bounds
    w, h = bk[2] - bk[0], bk[3] - bk[1]
    prod = Product(
        SLUG, "1,000-Point Basketball Plaque", PRICE, "sports",
        f"Basketball 1,000-point plaque, {w:.0f} x {h:.0f} mm ({w / 25.4:.1f} x {h / 25.4:.1f} in), 9 mm deep: "
        f"an orange acrylic basketball with cut seams on a birch backer, a walnut ribbon banner engraved "
        f"\"{name}\" and \"{line2}\" / \"{line3}\" engraved on the ball.",
        parts, components=comps, camera="front_3q", stand="table", lean=7.0, priority=1,
        hardware=["Wood glue sachet (5 ml)", "2 x clear felt bumper dots 8 mm (on the back near the top, so it leans without "
                  "marking the wall)", "Printed card: assembly steps"],
        assembly=[
            "Peel the protective film off both faces of the orange ball.",
            "Lay the birch backer flat, foot toward you. Spread a thin film of glue on the back of the ball (keep "
            "3 mm clear of the seam grooves) and set it on the backer so the birch rim is an even 6 mm all round.",
            "Glue the walnut banner across the ball: its upper edge sits just above the side-seam ends and its "
            "tails line up with the birch wings (they stand 3 mm off the wings). Glue only where it touches the ball.",
            "Weigh it down flat with books for 1 hour.",
            "Stick the two felt dots on the back near the top. Stand it on its flat foot, "
            "leaning against the wall, or on a plate stand.",
        ],
        sample_text=f"{name} / {line2} / {line3}",
        personalization="NAME + NUMBER on the banner (up to ~18 characters, fitted to 190 mm). LINE 2 (milestone, "
                        "e.g. 1,000 CAREER POINTS) and LINE 3 (date or opponent) on the ball, each fitted to the "
                        "ball's width. Lines that shrink below 85% are flagged.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = min(k_ball, k_name)
    prod._max_mm = w
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=BOX,
                     market="niche list: Keepsake US$40-60 (median $50, ceiling ~$62.50); seen US$20-143")


def report():
    """Budget check, stroke check and the costing.py row for this slug only."""
    import products as PR
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [thousand_point_ball_plaque]
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    c = costing.product_costs(prows, prods)[0]
    print(f"EXTRAS[{SLUG!r}] = {costing.EXTRAS[SLUG]}")
    print(f"costing.py: price ${c['price']}  unit@10 ${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%"
          f"  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)  fab variable ${c['fab_variable']}")
    for r in prows:
        cost, br = costing.part_cost(r)
        print(f"  {r['part']:7} {r['material']:17} {r['w_in']}x{r['h_in']} in  cut {r['cut_in']} in  "
              f"eng {r['engrave_sqin']} sq in  -> ${cost:.2f}  " + ", ".join(f"{k} {v:.2f}" for k, v in br.items() if v))
    be, _ = ball_text()
    ne, _ = name_text()
    print(f"min stroke: ball text {min_stroke(be):.2f} mm, name {min_stroke(ne):.2f} mm; "
          f"ball web {min_stroke(ball_shape()):.2f} mm; caps {NAMECAP} / {CAP2} mm")


if __name__ == "__main__" and "--cost" in sys.argv:
    report()
