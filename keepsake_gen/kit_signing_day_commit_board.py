"""Niche kit (2026-12, niche list: high-school signing day): "COMMITTED" signing-day plaque with a pen cradle.

Concept: 09_Ideabook/image_queue/out/concept/signing-day-commit-board/main.png

A 250 x 180 mm desk plaque that leans back in two slot-in feet:
  backer   Walnut 3.2 mm (Ponoko solid walnut): rounded rectangle, plain; two small slots hold the pen brackets.
  letters  Baltic birch 3 mm (Pololu): "COMMITTED" CUT OUT as nine raised letters (heavy condensed sans),
           glued on the walnut by the customer using the printed placement guide on the card.
  panel    Baltic birch 3 mm (Pololu): the name plate, engraved "AVA BROOKS - VOLLEYBALL" / "SIGNED 11.12.2026",
           glued on the walnut below the word.
  bracket x2 Clear acrylic 3 mm (Pololu): J-hook pen brackets (floor + front wall); each tab pushes into a walnut
           slot. Together with the pen they read as the concept's clear pen cradle. (A full-length shelf + lip
           trough cost ~$3.50 more and pushed the margin to 47% at $75.)
  foot x2  Baltic birch 3 mm (Pololu): trestle feet with a slanted slot; the walnut's bottom edge drops in.
The pen is the customer's own (or the one used on signing day): a 3D stand-in only, never in the BOM.
No college names, colours or logos anywhere.

    python run_kits.py signing-day-commit-board
    blender -b --factory-startup --python blender_build.py -- --no-render signing-day-commit-board
    blender -b --factory-startup --python kit_signing_day_commit_board.py -- --samples 64 signing-day-commit-board
    python kit_signing_day_commit_board.py --cost
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SLUG = "signing-day-commit-board"
LEAN = 10.0                       # degrees the plaque leans back in the feet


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
        # ---- photo-matched woods: a rich dark walnut and a pale birch, as in the concept
        wal = BB.wood("sdc_walnut", (0.085, 0.038, 0.018), (0.042, 0.018, 0.008), scale=2.6, rough=0.48, coat=0.1)
        pen_black = BB.plain("sdc_pen_black", (0.006, 0.006, 0.007), rough=0.38, coat=0.2)
        pen_gold = BB.plain("sdc_pen_gold", (0.92, 0.70, 0.32), rough=0.18, metal=1.0)
        for o in root.children_recursive:
            if o.type == "MESH" and o.name.startswith("pen_"):
                o.material_slots[0].material = pen_gold if o.material_slots[0].material.name.startswith("brass") \
                    else pen_black
                for f in o.data.polygons:            # flat end caps, smooth sides
                    f.use_smooth = abs(f.normal.z) < 0.5 if "clip" not in o.name else False
        bir = BB.wood("sdc_birch", (0.84, 0.62, 0.38), (0.72, 0.50, 0.29), scale=2.0, rough=0.6)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                n = s.material.name.split(".")[0] if s.material else ""
                if n == "walnut":
                    s.material = wal
                elif n == "birch":
                    s.material = bir
                elif n.startswith("engrave_burn"):
                    b = s.material.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.05, 0.022, 0.01, 1)
                    b.inputs["Roughness"].default_value = 0.92
        bpy.context.view_layer.update()
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))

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
        for nm in ("_backdrop", "_table", "_wall"):
            ob = bpy.data.objects.get(nm)
            if ob is not None:
                bpy.data.objects.remove(ob)
        z0 = lo.z
        top = BB.wood("sdc_table", (0.62, 0.43, 0.24), (0.46, 0.30, 0.15), scale=1.0, rough=0.55, coat=0.05)
        slab("_table", (1.6, 0.9, 0.03), (0.0, 0.0, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("sdc_wall", (0.82, 0.79, 0.74), rough=0.95)
        slab("_wall", (2.4, 0.02, 1.4), (0.0, hi.y + 0.18, z0 + 0.6), wall)
        L = bpy.data.lights.new("_window", "AREA")
        L.energy = 26.0
        L.size = 1.0
        L.color = (1.0, 0.94, 0.86)
        wo = bpy.data.objects.new("_window", L)
        sc.collection.objects.link(wo)
        wo.location = (lo.x - 0.7, lo.y - 0.5, z0 + 0.6)
        wo.rotation_euler = (Vector((0, 0, z0 + 0.09)) - wo.location).to_track_quat("-Z", "Y").to_euler()
        rim = bpy.data.objects.get("_rim")
        if rim is not None:
            rim.data.energy *= 0.6
        cam = sc.camera
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z0 + (hi.z - z0) * 0.47))
        az, el = math.radians(-14), math.radians(9)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 60
        span = (hi.x - lo.x) * 1.22
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.4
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
from model import SLOT_CLEARANCE, Component, Part, Pose  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation (defaults = the concept)
WORD = "COMMITTED"
LINE1 = "AVA BROOKS - VOLLEYBALL"
LINE2 = "SIGNED 11.12.2026"

# ------------------------------------------------------------------ dimensions (mm), plaque coords: x centred, y up
W, H, R = 250.0, 180.0, 9.0       # walnut backer
WORD_W = 226.0                    # raised word width
WORD_CAP = 44.0                   # raised letter height
WORD_BASE = 124.0                 # raised word baseline
WORD_GAP = 3.0                    # gap between the cut letters
WORD_BOLD = 1.5                   # outward thickening of the condensed glyphs
PANEL = (204.0, 44.0, 5.0)        # name plate w, h, corner r
PANEL_Y = 68.0                    # name plate bottom edge
CAP1, CAP2 = 8.5, 8.5             # engraved caps
SHELF_Y = 47.0                    # pen shelf top surface (plaque y)
XB = 50.0                         # pen brackets at x = +-XB
TR_D = 12.0                       # clear gap between the walnut face and the bracket's front wall
FLOOR_T, WALL_T, WALL_H = 4.0, 4.0, 13.0   # bracket floor thickness, front wall thickness / height
TAB_H = 9.0                       # bracket tab height (through the walnut)
MB, MF, MA = "walnut_3", "birch_3", "acrylic_clear_3"
TB, TF, TA = (model.MATERIALS[m]["t"] for m in (MB, MF, MA))
SLOT = TB + SLOT_CLEARANCE        # foot slot width
XF = 92.0                         # foot centre offset from the middle
Z0 = 5.0                          # plaque bottom edge above the table (slot floor)
BOX = 1.9                         # ESTIMATE: flat kit mailer ~11 x 8 x 1.5 in + printed card with placement guide
HW_COST = 0.35                    # ESTIMATE: wood glue sachet + 4 felt dots
PEN_L, PEN_R = 132.0, 5.2         # stand-in pen (customer's own)


def backer_shape():
    g = G.rrect(W, H, R, -W / 2, 0.0)
    for sx in (-1, 1):                               # pen bracket slots
        g = g.difference(G.rect(TA + SLOT_CLEARANCE, TAB_H + SLOT_CLEARANCE,
                                sx * XB - (TA + SLOT_CLEARANCE) / 2, SHELF_Y - TAB_H - SLOT_CLEARANCE / 2))
    return g


def word(s=WORD):
    """Nine separate heavy condensed capitals with softly rounded corners, WORD_W wide and WORD_CAP tall:
    Arial Bold glyphs condensed horizontally, then thickened by WORD_BOLD all round (the concept's chunky
    letters), and re-spaced with a fixed WORD_GAP so each letter is its own cut piece."""
    bb = WORD_BOLD
    g = G.text(s, "sans_bold", WORD_CAP - 2 * bb, 0.0, 0.0, "center", tracking=0.0)
    letters = sorted(G.polys(g), key=lambda p: p.bounds[0])
    total = sum(p.bounds[2] - p.bounds[0] for p in letters)
    k = (WORD_W - WORD_GAP * (len(letters) - 1) - 2 * bb * len(letters)) / total
    out, x = [], -WORD_W / 2
    for p in letters:
        q = affinity.scale(p, k, 1.0, origin=(p.bounds[0], 0)).buffer(bb, quad_segs=6)
        q = G.drop_small_holes(q, 20.0)
        q = affinity.translate(q, x - q.bounds[0], WORD_BASE + bb)
        x = q.bounds[2] + WORD_GAP
        out.append(q)
    return unary_union(out)


def panel_shape():
    w, h, r = PANEL
    return G.rrect(w, h, r, -w / 2, PANEL_Y)


def name_text(l1=LINE1, l2=LINE2):
    w, h, _ = PANEL
    a = XA.bold_text(l1, "sans_bold", CAP1, 0.0, PANEL_Y + h * 0.58, "center", max_w=w - 18, stroke=2.0)
    b = XA.bold_text(l2, "sans_bold", CAP2, 0.0, PANEL_Y + h * 0.16, "center", max_w=w - 18, stroke=2.0)
    return unary_union([a, b])


# ------------------------------------------------------------------ the pen cradle (clear acrylic)
def bracket_shape():
    """Side profile in world (Y, Z), like the feet: a J-hook. A tab through the walnut slot, a floor the pen
    rests on, and a front wall that stops it rolling off."""
    tab = Polygon([_P(-0.3, SHELF_Y - TAB_H), _P(TB, SHELF_Y - TAB_H), _P(TB, SHELF_Y), _P(-0.3, SHELF_Y)])
    floor = Polygon([_P(TB - 0.5, SHELF_Y - FLOOR_T), _P(TB + TR_D + WALL_T, SHELF_Y - FLOOR_T),
                     _P(TB + TR_D + WALL_T, SHELF_Y), _P(TB - 0.5, SHELF_Y)])
    wall = Polygon([_P(TB + TR_D, SHELF_Y - FLOOR_T), _P(TB + TR_D + WALL_T, SHELF_Y - FLOOR_T),
                    _P(TB + TR_D + WALL_T, SHELF_Y + WALL_H), _P(TB + TR_D, SHELF_Y + WALL_H)])
    g = unary_union([tab, floor, wall])
    g = g.buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)          # fillet the inside corners
    return unary_union([g.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6), tab])


# ------------------------------------------------------------------ the feet
def _rot_pose(x_left):
    return Pose((x_left, 0.0, 0.0), (90.0, 0.0, 90.0))


def _P(w, a):
    """Plaque frame -> foot (world Y, Z): w across the plaque from its back face (toward the front), a up it."""
    L = math.radians(LEAN)
    return (w * -math.cos(L) + a * math.sin(L), Z0 + w * math.sin(L) + a * math.cos(L))


def foot_shape():
    c0, c1 = -SLOT_CLEARANCE / 2, TB + SLOT_CLEARANCE / 2
    block = Polygon([_P(c0 - 7.0, -Z0 - 3), _P(c1 + 7.0, -Z0 - 3), _P(c1 + 7.0, 24), _P(c0 - 7.0, 24)])
    ey = _P(0, 0)[0]
    floor = box(ey - 24.0, 0.0, ey + 36.0, 6.0)
    g = unary_union([block, floor]).convex_hull
    chan = Polygon([_P(c0, 0), _P(c1, 0), _P(c1, 80), _P(c0, 80)])
    g = g.difference(chan).intersection(box(-500, 0, 500, 500))
    return XA.smooth(g, 1.0).intersection(box(-500, 0, 500, 500))


# ------------------------------------------------------------------ notes
HEAD = """Niche-list kit (2026-12, high-school signing day). Concept: `09_Ideabook/image_queue/out/concept/signing-day-commit-board/main.png`.

**Vendor split.** The walnut backer comes from Ponoko (solid walnut 3.2 mm; Pololu has no hardwood). The raised birch letters, the engraved birch name plate and the two birch feet (Baltic birch 3 mm, one sheet) and the two clear acrylic cradle parts (clear cast acrylic 3 mm) come from Pololu. Ponoko drop-ships the walnut to Pololu so one box goes out, or each vendor ships to the customer.

**Raised letters are cut, not engraved.** "COMMITTED" is nine separate birch letters; the customer glues them on, using the full-size placement guide printed on the kit card. No college names, colours or logos.

**Pen.** The pen in the pictures is the customer's own (the pen used on signing day). It is not included and not in the BOM.

**No finishing by us or the fabricator.** Raw walnut, raw birch and clear acrylic straight off the laser."""

TOUCH = [
    ("Cut the walnut backer (2 slots)", "Ponoko", "One walnut 3.2 part, no engraving"),
    ("Cut 9 letters, engrave + cut the name plate, cut 2 feet (one birch 3 mm sheet); cut 2 clear acrylic "
     "cradle parts; pack the kit", "Pololu", "Walnut part drop-shipped in from Ponoko"),
    ("Glue sachet, felt dots, printed card with placement guide, mailer", "Hardware supplier / packer",
     "Pre-counted bags"),
    ("Per-order text: edit LINE1 / LINE2, run `python run_kits.py signing-day-commit-board`, send the birch SVG to Pololu",
     "Andrew (~3 min)", "A web order form that writes the two lines removes it"),
    ("Glue letters and name plate on, push in the pen cradle, slot into the feet", "Customer", "Steps on the card"),
]


@product
def signing_day_commit_board(line1=LINE1, line2=LINE2):
    L = math.radians(LEAN)
    a = 90.0 - LEAN
    nf = (0.0, -math.cos(L), math.sin(L))           # out of the walnut's front face (world)

    def front(off):
        return Pose((0.0, nf[1] * off, Z0 + nf[2] * off), (a, 0, 0))
    backer = Part("backer", MB, backer_shape(), poses=[front(0.0)],
                  note="Plain walnut backer; two slots take the clear pen shelf's tabs.")
    letters = Part("letters", MF, word(), poses=[front(TB)],
                   note="Nine cut birch letters, COMMITTED, glued on the walnut (placement guide on the card).")
    panel = Part("panel", MF, panel_shape(), engrave=name_text(line1, line2), poses=[front(TB)],
                 note="Engraved birch name plate, glued on the walnut.")
    bracket = Part("bracket", MA, bracket_shape(), poses=[_rot_pose(XB - TA / 2), _rot_pose(-XB - TA / 2)],
                   note="Two clear J-hook pen brackets; each tab pushes into a slot in the walnut.")
    foot = Part("foot", MF, foot_shape(), poses=[_rot_pose(XF - TF / 2), _rot_pose(-XF - TF / 2)],
                note="Two identical trestle feet; the walnut's bottom edge drops into the slanted slots.")
    # stand-in pen (customer's own): lies in the trough against the walnut
    pw, pa = TB + 0.4 + PEN_R, SHELF_Y + PEN_R
    py, pz = _P(pw, pa)
    x0 = -PEN_L / 2
    rot = (0.0, 90.0, 0.0)

    def seg(name, r, x, ln, mat):
        return Component(name, "cyl", (r, ln), mat, [Pose((x, py, pz), rot)],
                         note="customer's own pen, not included")
    comps = [
        seg("pen_tip_customers_own", 1.2, x0, 6.0, "brass"),
        seg("pen_nose_customers_own", 3.4, x0 + 5.0, 6.0, "brass"),
        seg("pen_barrel_customers_own", PEN_R, x0 + 10.0, 66.0, "rubber"),
        seg("pen_band_customers_own", PEN_R + 0.15, x0 + 76.0, 6.0, "brass"),
        seg("pen_cap_customers_own", PEN_R, x0 + 82.0, 52.0, "rubber"),
        seg("pen_end_customers_own", PEN_R * 0.8, x0 + 134.0, 4.0, "brass"),
    ]
    cy, cz = _P(pw + PEN_R + 1.2, pa + 1.0)
    comps.append(Component("pen_clip_customers_own", "box", (40.0, 1.2, 2.6), "brass",
                           [Pose((x0 + 92.0, cy, cz - 1.3), (0.0, 0.0, 0.0))],
                           note="customer's own pen, not included"))
    summary = (f"Signing-day plaque, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): a walnut backer with "
               f"raised cut birch letters \"{WORD}\", a birch name plate engraved \"{line1}\" / \"{line2}\", and a clear "
               f"acrylic pen cradle for the signing pen (pen not included), leaning back {LEAN:.0f} degrees in two "
               f"slot-in birch feet.")
    prod = Product(
        SLUG, "Signing Day Commit Board", 75, "sports", summary,
        [backer, letters, panel, bracket, foot], components=comps,
        camera="front_3q", lean=0.0, priority=1,
        hardware=["Wood glue sachet (5 ml) for the letters and name plate",
                  "4 x clear felt bumper dots 8 mm (under the feet)",
                  "Printed card: full-size letter placement guide and assembly steps",
                  "NOT included: the signing pen (customer's own)"],
        assembly=[
            "Cut out the placement guide on the card and lay it on the walnut, top edges aligned. Glue each birch "
            "letter in its outline with small dots of glue (keep 2 mm from the edges), then slide the guide out.",
            "Glue the engraved name plate below the word, centred, with its bottom edge on the guide's line. "
            "Weigh both down flat with books for 1 hour.",
            "Peel the film off the two clear pen brackets and push each one's tab into a small slot in the walnut "
            "from the front, the front wall facing out.",
            "Stick two felt dots under each foot, stand the feet about 180 mm apart with the long leg at the back, "
            "and drop the plaque's bottom edge into the slots. Lay the signing pen in the cradle.",
        ],
        sample_text=f"{WORD} / {line1} / {line2}",
        personalization="LINE1 (default AVA BROOKS - VOLLEYBALL, shrinks to fit ~26 characters) and LINE2 "
                        "(default SIGNED 11.12.2026). The raised word stays COMMITTED. No college names or logos.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    return XA.finish(prod, prod.price, HEAD, TOUCH, box=BOX,
                     market="niche list: signing-day plaques US$30-60; a two-wood plaque with raised letters")


def cost_report():
    import costing
    signing_day_commit_board()
    costing.EXTRAS[SLUG] = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, printed card + placement guide, flat mailer")
    import products as PR
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [signing_day_commit_board]
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    prows = [r for r in prows if r["slug"] == SLUG]
    prods = [p for p in prods if p.slug == SLUG]
    c = costing.product_costs(prows, prods)[0]
    print("EXTRAS", costing.EXTRAS[SLUG])
    print(f"costing.py: price ${c['price']}  unit@10 ${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%"
          f"  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)")
    for r in prows:
        p, _ = costing.part_cost(r)
        print(f"  {r['part']:8} {r['material']:16} {r['w_in']:5} x {r['h_in']:5} in  cut {r['cut_in']:6} in  "
              f"eng {r['engrave_sqin']:5} sqin  qty {r['qty']}  ${p:.2f}")


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
