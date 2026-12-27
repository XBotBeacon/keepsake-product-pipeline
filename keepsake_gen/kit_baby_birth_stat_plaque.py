"""Niche kit (2026-12, niche list #1 new-baby birth-stat keepsake): two-layer birth announcement plaque.

Concept: 09_Ideabook/image_queue/out/concept/baby-birth-stat-plaque/main.png (+ in-use.png).

About 204 x 152 mm, standing on two slot-in birch feet:
  frame    Walnut 3.2 (Ponoko solid walnut): the cloud-topped front layer. The baby's first name is cut THROUGH it
           in a connected script (geom.FONTS "script_neon", Yellowtail, OFL), warped onto a gentle arch, so the
           birch shows through as the letters. Its lower edge is a gentle wave above the engraved stats.
  counters Walnut 3.2, same sheet: the letter counters (inside of the O, the a, the l loop) that drop out of the
           name cut. The customer glues them back onto the birch, centred in their letters.
  back     Baltic birch 3 mm (Pololu): the frame outline grown 2 mm (a thin birch rim shows round the walnut),
           engraved with the stats below the wave.
  foot x2  Baltic birch 3 mm (Pololu): rounded feet with a slot from the top; the birch back drops in.
  (Default WINDOW = False: the walnut stops at a wave above the stats instead of framing them; see HEAD.)

Different from the catalog kits `birth-stat-plaque` (one walnut arch with footprint cut-outs) and
`baby-stats-plaque` (flat birch panel in an acrylic frame): here the name is cut through a walnut layer over birch.

    python run_kits.py baby-birth-stat-plaque
    blender -b --factory-startup --python blender_build.py -- --samples 64 baby-birth-stat-plaque
    blender -b --factory-startup --python kit_baby_birth_stat_plaque.py -- --samples 64 baby-birth-stat-plaque
    python kit_baby_birth_stat_plaque.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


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
        # ---- photo-matched woods: a richer, finer walnut and a warmer birch than the studio defaults
        wal = BB.wood("bbs2_walnut", (0.105, 0.042, 0.016), (0.035, 0.013, 0.005), scale=2.2, rough=0.5, coat=0.08)
        bir = BB.wood("bbs_birch", (0.90, 0.74, 0.52), (0.80, 0.62, 0.41), scale=2.0, rough=0.6)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                if s.material and s.material.name.split(".")[0] == "walnut":
                    s.material = wal
                elif s.material and s.material.name.split(".")[0] == "birch":
                    s.material = bir
        # ---- birch engraving a deep burned brown like the concept
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.10, 0.045, 0.018, 1)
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
        top = BB.wood("bbs2_table", (0.42, 0.25, 0.12), (0.28, 0.15, 0.06), scale=1.0, rough=0.55, coat=0.05)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.05, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("bbs_wall", (0.80, 0.78, 0.74), rough=0.95)
        slab("_wall", (2.6, 0.02, 1.6), (0.0, hi.y + 0.20, z0 + 0.7), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 30.0
        L.size = 1.2
        L.color = (1.0, 0.95, 0.88)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.9, lo.y - 0.6, z0 + 0.8)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.12)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 - 0.01, z0 + (hi.z - z0) * 0.48))
        az, el = math.radians(-24), math.radians(10)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.z - z0) * 1.30
        dist = span * 0.5 / (cam.data.sensor_width * 0.75 / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.45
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


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ================================================================== generator side

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import shapely

import geom as G
import model
import r13_xmas_a as XA
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "baby-birth-stat-plaque"
NAME = "Olivia"
LINE1 = "March 14, 2026"
LINE2 = "7 lb 4 oz  20 in"

MW, MB, MFT = "walnut_3", "birch_3", "birch_3"
TW, TB, TFT = (model.MATERIALS[m]["t"] for m in (MW, MB, MFT))
T = TW + TB
RIM = 2.0                     # birch rim showing round the walnut
WINDOW = False                # True: walnut frame with a stats window; False: walnut header ends in a wave
WAVE_TOP = 64.0               # mean height of the wavy edge above the stats
W = 200.0                     # walnut width (x from -100 to 100)
NAME_FONT = "script_neon"     # Yellowtail (OFL), bundled in ./fonts
NAME_W = 158.0                # name width before the arch
ARCH_R = 380.0                # arch radius of the name baseline (gentle)
NAME_Y = 80.0                 # name baseline at the middle, walnut coords
STAT_FONT = "clean_bold"      # Outfit SemiBold (OFL)
CAP = 10.0
BASE1, BASE2 = 44.0, 23.0     # stat baselines (walnut coords)
STAT_W = 132.0
FOOT_L, FOOT_H = 58.0, 17.0
SLOT_D = 12.0
XF = 66.0                     # foot centre offset from the middle
Z0 = FOOT_H - SLOT_D          # birch bottom height over the table (rests on the slot floor)
BOX = 4.0                     # ESTIMATE: flat kit mailer + printed card
HW_COST = 0.35                # ESTIMATE: wood glue sachet + 4 felt dots
PRICE = 62.0


# ------------------------------------------------------------------ outlines (walnut coords: x centred, y up)
def outline():
    """Cloud-topped walnut outline: rounded body, two big bumps and two shoulders, concave joins filleted."""
    body = G.rrect(W, 124.0, 16.0, -W / 2, RIM)
    bumps = [G.circle(-28.0, 118.0, 34.0, 96), G.circle(0.0, 113.0, 30.0, 96), G.circle(27.0, 117.0, 33.0, 96),
             G.circle(-71.0, 113.0, 24.0, 96), G.circle(71.0, 111.0, 24.0, 96)]
    g = unary_union([body] + bumps).intersection(box(-W / 2, RIM, W / 2, 400))
    g = g.buffer(9.0, quad_segs=12).buffer(-9.0, quad_segs=12)        # fillet the dips between bumps
    return g.buffer(-1.5, quad_segs=8).buffer(1.5, quad_segs=8)


def back_outline():
    return outline().buffer(RIM, quad_segs=12)


def wave_y(x):
    u = (x + W / 2) / W
    return WAVE_TOP + 2.6 * math.sin(2 * math.pi * 1.3 * u + 0.4)


def below_wave():
    n = 80
    pts = [(-W, -10.0), (W, -10.0)] + [(W / 2 + 5 - (W + 10) * i / n, wave_y(W / 2 + 5 - (W + 10) * i / n))
                                       for i in range(n + 1)]
    return Polygon(pts).buffer(0)


def window():
    """Stats window: rounded box with a gentle wavy top (or, WINDOW False, everything below the wave)."""
    g = below_wave()
    if not WINDOW:
        return g
    g = g.intersection(box(-W / 2 + 9.0, RIM + 9.0, W / 2 - 9.0, 200))
    return XA.smooth(g, 7.0)


def _arch(g, r=ARCH_R, y0=NAME_Y):
    """Bend geometry onto an arch: baseline y0 becomes a circle of radius r, crown at x = 0."""
    g = g.segmentize(1.0)

    def f(x, y, z=None):
        th = x / r
        rr = r + (y - y0)
        return (rr * math.sin(th), y0 + rr * math.cos(th) - r)
    return shapely.transform(g, lambda c: __import__("numpy").array([f(x, y) for x, y in c]))


def name_letters(name=NAME, k=None):
    """k = scale on 50 mm caps. None (the standard file) = fit the name to NAME_W; personalize() passes a
    capped k so short names stay centred and narrower instead of growing too tall."""
    g = G.text(name, NAME_FONT, 50.0, 0.0, 0.0, "left")
    if k is None:
        k = NAME_W / (g.bounds[2] - g.bounds[0])
    g = affinity.scale(g, k, k, origin=(0, 0))
    g = affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, NAME_Y)
    g = _arch(g)
    # close gaps narrower than ~2.4 mm so no thin walnut fingers are left between strokes
    g = g.buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)
    clear = outline().buffer(-6.0).difference(below_wave().buffer(5.0))
    assert g.within(clear), f"name crowds the edge or the wave: {g.difference(clear).area:.0f} mm2 outside"
    return g


def name_hole_and_counters(name=NAME, k=None):
    """(outer letter area cut from the frame, counter islands >= 25 mm2 with >= 2 mm webs)."""
    g = name_letters(name, k)
    hole = unary_union([Polygon(p.exterior) for p in G.polys(g)])
    counters = []
    for p in G.polys(g):
        for r in p.interiors:
            c = Polygon(r)
            c = c.buffer(-1.0, quad_segs=6).buffer(1.0, quad_segs=6)     # drop slivers under 2 mm
            for q in G.polys(c):
                if q.area >= 25.0:
                    counters.append(q)
    counters = unary_union(counters) if counters else None
    if counters is not None:
        hole = hole.difference(counters.buffer(0.01))      # tiny counters stay open (birch shows)
        hole = hole.difference(counters)
    return hole, counters


def frame_shape(name=NAME, k=None):
    hole, _ = name_hole_and_counters(name, k)
    g = outline().difference(window()).difference(unary_union([Polygon(p.exterior) for p in G.polys(hole)]))
    if not WINDOW:
        g = XA.smooth(g, 1.0)
    return g


def stats(l1=LINE1, l2=LINE2):
    a = XA.bold_text(l1, STAT_FONT, CAP, 0.0, BASE1, "center", max_w=STAT_W, stroke=2.2)
    b = XA.bold_text(l2, STAT_FONT, CAP, 0.0, BASE2, "center", max_w=STAT_W, stroke=2.2)
    g = unary_union([a, b])
    assert g.within(window().intersection(back_outline()).buffer(-6.0)), "stats run outside the window"
    return g


def locating_rings(counters):
    """Hidden 1.2 mm engraved rings, 0.6 mm inside each counter: the customer sets the counters on them."""
    if counters is None:
        return None
    out = []
    for c in G.polys(counters):
        a = c.buffer(-0.6, quad_segs=6)
        b = c.buffer(-1.8, quad_segs=6)
        out.append(a.difference(b) if not b.is_empty else a)
    return unary_union(out)


# ------------------------------------------------------------------ feet
def foot_shape():
    """Profile in world (Y, Z): Y toward the back, Z up; the plaque's back face is at Y = 0.
    Quarter-round nose in front (like the concept), small round on the back top corner."""
    y0 = -T - 26.0
    bk = y0 + FOOT_L
    g = unary_union([G.rect(bk - (y0 + FOOT_H), FOOT_H, y0 + FOOT_H, 0.0),
                     G.circle(y0 + FOOT_H, 0.0, FOOT_H, 96).intersection(box(y0, 0, y0 + FOOT_H, FOOT_H))])
    g = g.difference(box(bk - 7, FOOT_H - 7, bk + 1, FOOT_H + 1)).union(
        G.circle(bk - 7, FOOT_H - 7, 7.0, 48).intersection(box(bk - 7, FOOT_H - 7, bk, FOOT_H)))
    s = (T + 0.2 if WINDOW else TB) + SLOT_CLEARANCE   # (+0.2 glue line when both layers sit in it)
    slot = G.rect(s, SLOT_D + 1.0, -s + 0.1, FOOT_H - SLOT_D)
    return XA.smooth(g.buffer(0), 0.8).difference(slot).buffer(0)


def _foot_pose(xc):
    # local X -> world +Y, local Y -> world +Z, thickness -> world +X
    return Pose((xc - TFT / 2, 0.0, 0.0), (90.0, 0.0, 90.0))


HEAD = """Niche-list kit (2026-12, #1 new-baby birth-stat keepsake). Concept: `09_Ideabook/image_queue/out/concept/baby-birth-stat-plaque/main.png`.

**Design.** A walnut name layer with a cloud top; the baby's name is cut through it in a connected script on a gentle arch, so the birch back shows through as the letters. The walnut ends in a gentle wave over the birch back, which carries the stats engraved below the wave. A 2 mm birch rim shows round the walnut. Two rounded birch feet with a slot take the birch back's lower edge.

**Cost decision (differs from the concept).** The concept's walnut layer is a full frame with a second, wavy-topped window round the stats. Built that way (`WINDOW = True` in this module) the kit costs $35.09 at batch 10: 40.5% at $59, and 50% needs ~$71, far above the niche's typical price. With the walnut stopping at the wave (`WINDOW = False`, the default) the window cut, the lower frame and half the walnut go: $30.59 at batch 10, 50.7% at $62. From the front it is the same walnut-name-over-birch picture; what is lost is the walnut border round the stats.

**Font.** Name: `geom.FONTS["script_neon"]` (Yellowtail, OFL, bundled). The concept's script is more upright and rounder; Yellowtail is the closest open-licence connected script in FONTS. Stats: `clean_bold` (Outfit SemiBold, OFL), 11.5 mm caps, strokes >= 2.2 mm.

**Letter counters.** The insides of the O, the l loop and the a are walnut islands that drop out of the name cut (they are cut anyway, so no extra cutting). They are listed as their own part, `counters`, and the customer glues them back on the birch, centred in each letter by eye (the even letter stroke round them is the guide). Engraved locating rings were tried and dropped to save ~$1.50 a kit. Counters under 25 mm2 are left open (birch shows).

**Vendor split.** Walnut frame + counters from Ponoko (solid walnut 3.2 mm; Pololu has no hardwood). Birch back and the two feet (one birch 3 mm sheet) from Pololu, which also engraves the stats. Ponoko drop-ships the walnut part to Pololu so one box ships, or each vendor ships to the customer.

**No finishing.** Raw walnut and raw birch off the laser. No paint, stain or clear coat."""

TOUCH = [
    ("Cut the walnut frame + counters (one walnut 3.2 sheet)", "Ponoko", "Cut only, no engraving"),
    ("Cut + engrave the birch back; cut 2 birch 3 mm feet; pack the kit", "Pololu",
     "Walnut drop-shipped in from Ponoko"),
    ("Glue sachet, felt dots, printed card, mailer", "Hardware supplier / packer", "Pre-counted bags"),
    ("Per-order name and stats: edit NAME / LINE1 / LINE2, run `python run_kits.py baby-birth-stat-plaque`, "
     "send the walnut SVG to Ponoko and the birch SVG to Pololu", "Andrew (~3 min)",
     "A web order form that writes the three fields and uploads the SVGs removes it"),
    ("Glue the frame and counters to the back, slot into the feet", "Customer", "Steps on the card, ~10 min + 1 h dry"),
]


@product
def baby_birth_stat_plaque(name=NAME, line1=LINE1, line2=LINE2, name_k=None):
    hole, counters = name_hole_and_counters(name, name_k)
    frame = Part("frame", MW, frame_shape(name, name_k), poses=[Pose((0.0, -TB, Z0), (90, 0, 0))],
                 note="Walnut front layer: name cut through on an arch, wavy lower edge. Cut only. Glued on the back.")
    eng = stats(line1, line2)
    back = Part("back", MB, back_outline(), engrave=eng, poses=[Pose((0.0, 0.0, Z0), (90, 0, 0))],
                note="Birch back: stats engraved below the walnut wave.")
    parts = [frame, back]
    if counters is not None:
        parts.insert(1, Part("counters", MW, counters, poses=[Pose((0.0, -TB, Z0), (90, 0, 0))],
                             note="Walnut letter counters (inside of O, l, a): glued on the birch, centred in each letter."))
    foot = Part("foot", MFT, foot_shape(), poses=[_foot_pose(XF), _foot_pose(-XF)],
                note="Two identical birch 3 mm feet; the birch back's lower edge drops into the slots.")
    parts.append(foot)
    bw, bh = back_outline().bounds[2] - back_outline().bounds[0], back_outline().bounds[3]
    summary = (f"Two-layer birth announcement plaque, {bw:.0f} x {bh:.0f} mm ({bw / 25.4:.1f} x {bh / 25.4:.1f} in): "
               f"\"{name}\" cut through walnut on a gentle arch over a birch back engraved \"{line1}\" / "
               f"\"{line2}\", standing in two slot-in birch feet.")
    prod = Product(
        SLUG, "Birth Announcement Name Plaque", PRICE, "baby", summary, parts,
        camera="front_3q", priority=1,
        hardware=["Wood glue sachet (5 ml)", "4 x clear felt bumper dots 8 mm (under the feet)",
                  "Printed card: assembly steps"],
        assembly=[
            "Lay the birch back engraved side up. Spread a thin film of glue on the back of the walnut frame "
            "(keep 3 mm clear of the letter edges) and lay it on the top of the birch with an even 2 mm birch rim round the cloud edge.",
            "Put a dot of glue on each small walnut counter and set it in its letter (inside of the O, the l loop, "
            "the a) so the birch stroke round it is even. Press flat.",
            "Weigh the plaque down flat with books for 1 hour.",
            "Stick two felt dots under each foot. Stand the feet about 130 mm apart, rounded ends forward, and "
            "lower the plaque's bottom edge into the slots.",
        ],
        sample_text=f"{name} / {line1} / {line2}",
        personalization="NAME: first name, up to ~9 letters (fitted to 158 mm on the arch). LINE1: birth date. "
                        "LINE2: weight and length (each line shrinks to fit 150 mm).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = bw
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=BOX,
                     market="niche list: birth-stat keepsakes US$10-30 typical, premium framed AU$90; this is a "
                            "two-wood layered plaque")


NAME_MAX_CAP = 55.5     # per-order name: cap height ceiling (mm). The standard file (Olivia) is 55.2 mm.
NAME_MIN_CAP = 6.0


def personalize(fields, outdir=None):
    """personalize.py hook (see PERSONALIZATION.md). The name is fitted to NAME_W but never taller than
    NAME_MAX_CAP, so short names (Mia, Ava, Noah) stay centred and narrower. If the arched name still crowds the
    edge or the wave (descenders: Sophia), it steps down 5% at a time until it clears, never below NAME_MIN_CAP.
    The standard run_kits file is unchanged (name_k=None). Writes no files itself."""
    name = fields.get("name") or NAME
    l1, l2 = fields.get("line1") or LINE1, fields.get("line2") or LINE2
    g = G.text(name, NAME_FONT, 50.0, 0.0, 0.0, "left")
    k = min(NAME_W / (g.bounds[2] - g.bounds[0]), NAME_MAX_CAP / 50.0)
    from export import min_web
    while True:
        try:
            name_letters(name, k)
            if min_web(frame_shape(name, k)) >= 2.05:      # walnut webs between letters / edge >= 2 mm
                break
        except AssertionError:
            pass
        k *= 0.95
        if 50.0 * k < NAME_MIN_CAP:
            raise ValueError(f"name does not fit the arch at {NAME_MIN_CAP:.0f} mm letters with 2 mm webs")
    prod = baby_birth_stat_plaque(name, l1, l2, name_k=k)

    def cap(s):
        w = G.text_width(s, STAT_FONT, CAP) + 0.6 * max(len(s) - 1, 0)
        return CAP * min(1.0, STAT_W / w) if w else CAP
    return dict(parts=[p for p in prod.parts if p.name in ("frame", "counters", "back")],
                caps={"name": 50.0 * k, "line1": cap(l1), "line2": cap(l2)},
                checks={"name_clearance": True}, info=dict(name_cap_mm=round(50.0 * k, 1)))


def cost_report():
    import costing
    import products as PR
    costing.EXTRAS[SLUG] = (HW_COST + BOX, "glue sachet, felt dots, card, mailer")
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [baby_birth_stat_plaque]
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    c = costing.product_costs(prows, prods)[0]
    print(f"EXTRAS[{SLUG!r}] = {costing.EXTRAS[SLUG]}")
    print(f"costing.py: price ${c['price']}  unit@10 ${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%"
          f"  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)")
    for r in prows:
        print(r)


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
