"""Niche kit (2026-12, niche list #3 youth sports coach gifts): home-plate signature plaque for a softball coach.

Concept: 09_Ideabook/image_queue/out/concept/coach-homeplate-signature-plaque/main.png (+ in-use.png).

A home-plate-shaped thank-you plaque, about 300 x 300 mm, leaning back on a slot-in birch easel:
  backer  Walnut 3.2 mm (Ponoko solid walnut): the full home plate, 294 mm wide (inside Ponoko's 295 mm walnut
          limit). Its wide top band is engraved "THANK YOU COACH DAVIS" / "2026 TIGERS"; a 16 mm walnut border
          shows round the signing panel.
  panel   Baltic birch 3 mm (Pololu): the signing area, the home plate inset 16 mm and cut below the title band,
          glued on the walnut by the customer. BARE birch: the team signs it with a fine black permanent marker
          (customer's own). Nothing is engraved there.
  foot x2 Baltic birch 3 mm (Pololu): two trestle feet, each with a slanted slot; the plaque's lower diagonal
          edges drop into the slots and it leans back 15 degrees. No glue, no screws.
  (Cost pass: the concept's walnut FRAME with an open window over a full birch backer cost $55 a kit, 30% margin.
  A solid walnut plate with the birch panel laid ON it looks the same from the front, drops the window cut and
  shrinks the birch: about $42 a kit, 50% at $85.)

The kids' signatures in the 3D model are customer-written marker, NOT engraving: they live only in a side file
(<slug>.signatures.json) that this module's Blender pass lays on the birch as a thin ink decal. They never go to
the laser files or the BOM.

    python run_kits.py coach-homeplate-signature-plaque
    blender -b --factory-startup --python blender_build.py -- --no-render coach-homeplate-signature-plaque
    blender -b --factory-startup --python kit_coach_homeplate_signature_plaque.py -- --samples 64 coach-homeplate-signature-plaque
    python kit_coach_homeplate_signature_plaque.py --cost
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SLUG = "coach-homeplate-signature-plaque"
LEAN = 15.0                       # degrees the plaque leans back in the feet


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
        # ---- the signatures: marker ink decal on the birch signing panel (customer-written, not engraved)
        backer = bpy.data.objects["panel"]
        old = bpy.data.objects.get("signatures_marker_ink")
        if old is not None:
            bpy.data.objects.remove(old)
        sig = json.load(open(os.path.join(out, f"{slug}.signatures.json"), encoding="utf-8"))
        so = BB.solid_from_geojson("signatures_marker_ink", sig["mesh"], 0.04, z0_mm=sig["z0"])
        ink = BB.plain("marker_ink_black", (0.012, 0.012, 0.014), rough=0.42)
        so.data.materials.append(ink)
        so.parent = backer
        so.matrix_parent_inverse.identity()
        so["component"] = True
        so["note"] = "customer-written marker signatures (not included, not engraved)"
        # ---- photo-matched woods: a richer, finer walnut and a warmer birch than the studio defaults
        wal = BB.wood("chp_walnut", (0.17, 0.075, 0.028), (0.055, 0.022, 0.008), scale=2.2, rough=0.5, coat=0.08)
        bir = BB.wood("chp_birch", (0.86, 0.62, 0.36), (0.74, 0.50, 0.27), scale=2.0, rough=0.6)
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                if s.material and s.material.name.split(".")[0] == "walnut":
                    s.material = wal
                elif s.material and s.material.name.split(".")[0] == "birch":
                    s.material = bir
        # ---- walnut engraving a touch darker so it reads like the concept's burned letters
        for o in root.children_recursive:
            if o.type != "MESH":
                continue
            for s in o.material_slots:
                m = s.material
                if m and m.name.startswith("engrave_burn_dark"):
                    b = m.node_tree.nodes.get("Principled BSDF")
                    b.inputs["Base Color"].default_value = (0.022, 0.011, 0.006, 1)
                    b.inputs["Roughness"].default_value = 0.95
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
        top = BB.wood("chp_table", (0.62, 0.45, 0.27), (0.46, 0.31, 0.17), scale=1.0, rough=0.55, coat=0.05)
        slab("_table", (1.8, 1.0, 0.03), (0.0, -0.05, z0 - 0.015 - 0.0002), top)
        wall = BB.plain("chp_wall", (0.80, 0.78, 0.74), rough=0.95)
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
        az, el = math.radians(-20), math.radians(12)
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

# ================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

# ------------------------------------------------------------------ personalisation (defaults = the concept)
LINE1 = "THANK YOU COACH DAVIS"
LINE2 = "2026 TIGERS"
PLAYERS = ["Ava", "Chloe", "Maya", "Jenna", "Ellie", "Josie", "Aria", "Sofia", "Kylie", "Mia", "Lily", "Harper"]

# ------------------------------------------------------------------ dimensions (mm)
W = 294.0                         # plate width (Ponoko walnut max 295)
H = 300.0                         # plate height, tip to top
SHOULDER = 125.0                  # height of the shoulder corners above the tip (V depth)
BORDER = 16.0                     # walnut border round the birch signing panel
WIN_TOP = 226.0                   # signing panel top edge (title band above it)
CAP = 13.0                        # title caps (shrinks to fit the band)
TEXT_W = 252.0                    # widest title line
BASE1, BASE2 = 262.0, 240.0       # title baselines
MB, MF, MFT = "walnut_3", "birch_3", "birch_3"   # backer, signing panel, feet
TB, TF, TFOOT = (model.MATERIALS[m]["t"] for m in (MB, MF, MFT))
T = TB + TF                       # plaque thickness in the feet
SLOT = T + SLOT_CLEARANCE + 0.2   # a little extra for the glue line
XF = 62.0                         # foot centre offset from the middle
Z0 = 1.0                          # tip clearance over the table
BOX = 4.0                         # ESTIMATE: flat kit mailer ~13 x 13 x 2 in + printed card (house rate, parts under 450 mm)
HW_COST = 0.35                    # ESTIMATE: wood glue sachet + 4 felt dots


def plate(inset=0.0):
    """The home plate, tip at (0, 0), top at y = H; offset inward by `inset`."""
    h = W / 2
    g = Polygon([(0, 0), (h, SHOULDER), (h, H), (-h, H), (-h, SHOULDER)])
    g = XA.smooth(g, 1.5)
    if inset:
        g = g.buffer(-inset, join_style="mitre")
    return g


def window():
    """The birch signing panel: the plate inset by BORDER, below the title band."""
    w = plate(BORDER)
    w = w.intersection(box(-W, -1, W, WIN_TOP))
    return XA.smooth(w, 1.0)


def title(l1=LINE1, l2=LINE2):
    a = XA.bold_text(l1, "sans_bold", CAP, 0.0, BASE1, "center", max_w=TEXT_W, stroke=2.6)
    b = XA.bold_text(l2, "sans_bold", CAP, 0.0, BASE2, "center", max_w=TEXT_W, stroke=2.6)
    return unary_union([a, b])


# ------------------------------------------------------------------ the feet
def _rot_pose(x_left):
    # local X -> world +Y, local Y -> world +Z, thickness -> world +X
    return Pose((x_left, 0.0, 0.0), (90.0, 0.0, 90.0))


def foot_shape():
    """Profile in world (Y, Z): Y toward the back, Z up. The plaque's back face passes through (0, Z0)."""
    L = math.radians(LEAN)
    d = (math.sin(L), math.cos(L))           # up the plaque
    nf = (-math.cos(L), math.sin(L))         # out of its front face
    k = SHOULDER / (W / 2)
    y_e = k * (XF - TFOOT / 2) - 0.6         # edge height (plate coords) at the foot's inner face, minus rounding

    def P(w, a):                              # w across the plaque (0 = back face), a along it
        return (w * nf[0] + a * d[0], Z0 + w * nf[1] + a * d[1])
    c0, c1 = -0.25, SLOT - 0.25
    block = Polygon([P(c0 - 8.0, y_e - 14), P(c1 + 8.0, y_e - 14), P(c1 + 8.0, y_e + 15), P(c0 - 8.0, y_e + 15)])
    ey = P(0, y_e)[0]
    floor = box(ey - 34.0, 0.0, ey + 62.0, 4.0)
    g = unary_union([block, floor]).convex_hull
    chan = Polygon([P(c0, y_e), P(c1, y_e), P(c1, y_e + 120), P(c0, y_e + 120)])
    notch = G.ellipse(ey + 12.0, 0.0, 24.0, 11.0, res=48)
    g = g.difference(chan).difference(notch).intersection(box(-500, 0, 500, 500))
    return XA.smooth(g, 1.2).intersection(box(-500, 0, 500, 500))


# ------------------------------------------------------------------ the signatures (customer marker, 3D only)
_SIG_CACHE = {}


def _doodle(kind, cx, cy, s):
    if kind == "heart":
        ring = G.heart(cx, cy, s).exterior
    else:
        ring = G.star(cx, cy, s / 2, s / 4.6).exterior
    return LineString(ring.coords).buffer(0.55, quad_segs=4)


def signatures(players=tuple(PLAYERS)):
    """Twelve marker signatures laid out like the concept (rows of 3-3-3-2-1 following the V)."""
    if players in _SIG_CACHE:
        return _SIG_CACHE[players]
    import handwriting_ink as HI
    slots = [(-88, 192, -4), (-2, 196, 3), (84, 194, 8),
             (-86, 158, 10), (2, 161, 2), (82, 156, 6),
             (-62, 123, 5), (6, 126, -2), (70, 121, 9),
             (-30, 90, 4), (40, 88, 7),
             (0, 54, 3)]
    extra = {2: "heart", 3: "star", 7: "heart"}
    out = []
    for i, name in enumerate(players[:len(slots)]):
        base = HI.layout([name], cap=16.0, seed=31 + 7 * i)          # a quick, loose signature: extra warp
        mask, org = HI.pen_ink(base, HI.PX_MM, w_min=0.85, w_max=1.45, warp_mm=1.7, seed=35 + 7 * i)
        g = HI.vectorize(mask, org, HI.PX_MM)
        x0, y0, x1, y1 = g.bounds
        sw = 60.0 if i < 9 else 56.0
        k = min(1.0, sw / (x1 - x0))
        g = affinity.scale(g, k, k, origin=(x0, y1))
        cx, cy, rot = slots[i]
        g = affinity.rotate(g, rot, origin="centroid")
        g = XA.centre_on(g, cx, cy)
        if i in extra:
            bx = g.bounds
            out.append(_doodle(extra[i], bx[2] + 6.0, bx[3] - 5.0, 9.0))
        out.append(g)
    ink = unary_union(out).intersection(window().buffer(-3.0))
    _SIG_CACHE[players] = ink
    return ink


def write_signatures(ink):
    d = os.path.join(ROOT, "05_3D_Models", SLUG)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{SLUG}.signatures.json"), "w", encoding="utf-8") as f:
        json.dump({"note": "customer-written marker signatures on the birch signing panel (3D decal only)",
                   "z0": TF + 0.005, "mesh": model.trimesh2d(ink)}, f)


# ------------------------------------------------------------------ notes
HEAD = """Niche-list kit (2026-12, #3 youth sports coach gifts). Concept: `09_Ideabook/image_queue/out/concept/coach-homeplate-signature-plaque/main.png`.

**Vendor split.** The walnut plate comes from Ponoko (solid walnut 3.2 mm; Pololu has no hardwood); it is 294 mm wide, inside Ponoko's 295 mm walnut limit. The birch signing panel and the two birch feet come from Pololu (Baltic birch 3 mm, one sheet). Ponoko can drop-ship the walnut part to Pololu so one box goes out, or each vendor ships to the customer.

**Built for margin.** The concept reads as a walnut frame with an open window over a birch backer. Built that way (walnut frame with a window cut + full birch backer) the kit cost ~$55 at batch 10 (30% margin at $79), and still about 46% at $79 after this change, so the price is $85. Here the walnut is a solid plate and the birch panel sits on top of it: from the front it is the same picture (walnut band and border, bare birch centre), with one long cut fewer and a smaller birch part. The birch panel stands 3 mm proud instead of sitting 3 mm down, and the concept's thin birch lip round the outside is gone.

**Signing area.** Bare, raw birch: no engraving, no finish. The team signs it with a fine black permanent marker or paint pen (customer's own, not included). The signatures in the 3D model are only a stand-in for that.

**No finishing by us or the fabricator.** Raw walnut and raw birch straight off the laser. The customer glues the panel to the walnut plate (wood glue sachet in the kit) and slots the plaque into the feet."""

TOUCH = [
    ("Cut + engrave the walnut plate", "Ponoko", "One walnut 3.2 part, engraved title band"),
    ("Cut the birch panel and 2 feet (one birch 3 mm sheet); pack the kit", "Pololu",
     "No engraving, no finishing; walnut part drop-shipped in from Ponoko"),
    ("Glue sachet, felt dots, printed card, mailer", "Hardware supplier / packer", "Pre-counted bags"),
    ("Per-order text: edit LINE1 / LINE2, run `python run_kits.py coach-homeplate-signature-plaque`, send the walnut SVG to Ponoko",
     "Andrew (~3 min)", "A web order form that writes the two lines removes it; an un-named stock version (\"THANK YOU COACH\") needs no edit"),
    ("Glue panel to plate, collect signatures, slot into the feet", "Customer", "Steps on the card"),
]


@product
def coach_homeplate_signature_plaque(line1=LINE1, line2=LINE2):
    L = math.radians(LEAN)
    a = 90.0 - LEAN
    P0 = (0.0, 0.0, Z0)
    backer = Part("backer", MB, plate(), engrave=title(line1, line2),
                  poses=[Pose(P0, (a, 0, 0))],
                  note="Solid walnut home plate; the title band is engraved; the birch panel is glued on below it.")
    panel = Part("panel", MF, window(),
                 poses=[Pose((0.0, -TB * math.cos(L), Z0 + TB * math.sin(L)), (a, 0, 0))],
                 note="Bare birch signing panel (no engraving): the team signs it in marker. Glued on the walnut.")
    foot = Part("foot", MFT, foot_shape(),
                poses=[_rot_pose(XF - TFOOT / 2), _rot_pose(-XF - TFOOT / 2)],
                note="Two identical trestle feet; the plaque's lower diagonal edges drop into the slanted slots.")
    write_signatures(signatures())
    summary = (f"Home-plate coach thank-you plaque, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): a walnut "
               f"plate engraved \"{line1}\" / \"{line2}\" with a bare birch panel that the team signs in "
               f"marker, leaning back {LEAN:.0f} degrees in two slot-in birch feet (about 294 mm wide, 100 mm deep, "
               f"295 mm tall on the table).")
    prod = Product(
        SLUG, "Coach Home Plate Signature Plaque", 85, "sports", summary, [backer, panel, foot],
        camera="front_3q", lean=0.0, priority=1,
        hardware=["Wood glue sachet (5 ml) for the panel-to-plate glue-up",
                  "4 x clear felt bumper dots 8 mm (under the feet)",
                  "Printed card: signing tips and assembly steps",
                  "NOT included: a fine black permanent marker or paint pen for the signatures (customer's own)"],
        assembly=[
            "Spread a thin film of the glue on the back of the birch panel (keep 10 mm clear of its edges) and lay "
            "it on the walnut plate below the title, with an even 16 mm walnut border all round. Weigh it down "
            "flat with books for 1 hour.",
            "Have each player sign the bare birch window with a fine black permanent marker or paint pen. "
            "Practise on the card first; let the ink dry 10 minutes before handling.",
            "Stick two felt dots under each foot. Stand the feet about 120 mm apart, slots facing the same way, "
            "with the long leg at the back.",
            "Lower the plaque into the slots so each lower diagonal edge sits in a foot; it leans back on its own. "
            "To hang it instead, use two removable picture-hanging strips on the back.",
        ],
        sample_text=f"{line1} / {line2}",
        personalization="LINE1 (default THANK YOU COACH DAVIS, shrinks to fit ~24 characters) and LINE2 (default "
                        "2026 TIGERS). Signatures are written by the team, not engraved.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    return XA.finish(prod, prod.price, HEAD, TOUCH, box=BOX,
                     market="niche list: home-plate / coach plaques US$17-55, signable award plaques higher; "
                            "this is a 300 mm two-wood plaque")


def cost_report():
    import costing
    prod = coach_homeplate_signature_plaque()
    costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX, "glue, felt dots, card, mailer"))
    import products as PR
    keep = PR.REGISTRY[:]
    PR.REGISTRY[:] = [coach_homeplate_signature_plaque]     # other modules' products are not ours to cost
    try:
        prows, prods = costing.build_rows()
    finally:
        PR.REGISTRY[:] = keep
    prows = [r for r in prows if r["slug"] == SLUG]
    prods = [p for p in prods if p.slug == SLUG]
    c = costing.product_costs(prows, prods)[0]
    print(f"costing.py: price ${c['price']}  unit@10 ${c['unit_cost_batch10']}  margin@10 {c['margin_pct_batch10']}%"
          f"  (qty1 ${c['unit_cost_qty1']}, {c['margin_pct_qty1']}%)")
    print(f"r13 notes: cost@10 ${prod._cost10:.2f}  margin {prod._margin10 * 100:.1f}%")
    for r in prows:
        print(r)


if __name__ == "__main__" and "--cost" in sys.argv:
    cost_report()
