"""Round 15 kit (#195): kid's drawing keepsake, "BY LILY, AGE 5 — 2026".

Concept (09_Ideabook/concepts/round15/PROMPT.md #195, written, no image): a child's crayon drawing of their family
(stick figures, a sun and a house) turned into a stand-up keepsake. It is UV printed exactly as drawn onto birch
and cut along the drawing's outline, on a birch foot engraved "BY LILY, AGE 5 — 2026". The paper original sits
next to it on the table.

  drawing  Baltic birch 3 mm, UV colour printed (Pololu): the child's drawing exactly as drawn (crayon grain and
           all) on a white "paper" print zone, cut along the drawing's own outline with a 4 mm margin; a 2 mm
           bare-birch rim between print and cut hides print-to-cut drift. A tab under the flat stance drops into
           the foot.
  foot     Baltic birch 6 mm (Pololu), rounded plate with a through slot near the back, "BY LILY, AGE 5 — 2026"
           engraved along the front between two hearts. 4 felt pads.

THE PRODUCT IS THE PIPELINE (kids_drawing_pipeline.py): customer photo/scan -> paper found (rembg when its model
is installed, else brightness) + perspective-corrected -> paper keyed out (lighting flattened) -> transparent
cut-out -> outline offset + closing until one piece, necks >= 9 mm, flat stance -> registered 600 dpi print (RGBA
+ white channel) + cut file. Every order runs it unattended; Andrew only glances at the proof.

The render's drawing is NOT a stock image: kids_drawing_art.py draws "Lily's" crayon family by hand (wobbly
strokes, scribble fills, wax-on-paper-tooth texture) and fakes a phone photo of the sheet on a table; that photo
is run through the real pipeline to make the part, so the preview shows the pipeline's actual output.

Personalisation (every field a parameter): NAME, AGE, YEAR (or a free LINE), DRAWING (photo/scan path), SIZE
small/standard/large, STYLE paper/wood, MARGIN.
CSV batch:  python kit_kids_drawing_keepsake.py --csv orders.csv [--name batch]
    columns: order_id, name, age, year, line, drawing, size, style
Blender (print on the front face over the birch, a table with the paper original + crayons, preview + GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render kids-drawing-keepsake
    blender -b --factory-startup --python kit_kids_drawing_keepsake.py -- --samples 64 kids-drawing-keepsake
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "kids-drawing-keepsake"


# ================================================================== Blender side
def _blender_main():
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
        birch = None
        for o in objs:
            if o.get("material", "").startswith("birch") and o.material_slots and o.material_slots[0].material:
                birch = birch or o.material_slots[0].material
        info = meta["uv"]["drawing"]
        for o in objs:
            if o.name.split(".")[0] != "drawing":
                continue
            me = o.data
            x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
            uv = me.uv_layers.new(name="UVMap")
            for li, loop in enumerate(me.loops):
                co = me.vertices[loop.vertex_index].co
                uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
            # front face: the birch shader with the UV print laid over it by the print's alpha (white ink is
            # opaque, so the birch only shows in the rim and through the crayon grain on the 'wood' style)
            m = birch.copy()
            m.name = "kdk_drawing_print"
            nt = m.node_tree
            b = nt.nodes.get("Principled BSDF")
            wood_out = b.inputs["Base Color"].links[0].from_socket
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
            tex.interpolation = "Cubic"
            tex.extension = "CLIP"
            uvn = nt.nodes.new("ShaderNodeUVMap")
            uvn.uv_map = "UVMap"
            nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
            gam = nt.nodes.new("ShaderNodeGamma")
            gam.inputs["Gamma"].default_value = 1.25
            nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            fac = nt.nodes.new("ShaderNodeMath")          # one white pass on birch: grain faintly shows through
            fac.operation = "MULTIPLY"
            fac.inputs[1].default_value = 0.9
            nt.links.new(tex.outputs["Alpha"], fac.inputs[0])
            nt.links.new(fac.outputs[0], mix.inputs["Factor"])
            nt.links.new(wood_out, mix.inputs[6])
            nt.links.new(gam.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = 0.6       # UV ink on birch: matte
            b.inputs["Coat Weight"].default_value = 0.0
            m.diffuse_color = (0.85, 0.82, 0.76, 1)
            o.material_slots[0].material = m
            if len(o.material_slots) < 2:
                o.data.materials.append(birch)
            else:
                o.material_slots[1].material = birch
            for poly in me.polygons:
                poly.material_index = 0 if poly.normal.z > 0.9 else 1
        sc = bpy.context.scene
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        bd = bpy.data.objects.get("_backdrop")
        if bd is not None:
            bpy.data.objects.remove(bd)

        def slab(name, size, loc, mat, rot=0.0):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
            me2 = bpy.data.meshes.new(name)
            bm.to_mesh(me2)
            bm.free()
            ob = bpy.data.objects.new(name, me2)
            sc.collection.objects.link(ob)
            ob.location = Vector(loc)
            ob.rotation_euler = (0, 0, math.radians(rot))
            ob.data.materials.append(mat)
            return ob
        z0 = lo.z
        table = BB.wood("kdk_table", (0.26, 0.13, 0.06), (0.12, 0.05, 0.02), scale=2.4, rough=0.38)
        slab("_table", (1.8, 1.2, 0.03), (0.15, 0.25, z0 - 0.015 - 0.0002), table)
        wall = BB.plain("kdk_wall", (0.74, 0.76, 0.72), rough=0.9)
        slab("_wall", (2.4, 0.02, 1.2), (0.15, 0.62, z0 + 0.6), wall)
        # ---- the paper original, lying on the table to the right
        pw, ph = 0.297, 0.210
        bpy.ops.mesh.primitive_plane_add(size=1.0)
        paper = bpy.context.active_object
        paper.name = "_paper_original"
        paper.scale = (pw, ph, 1)
        paper.location = (hi.x + 0.005 + pw / 2 * 0.95, lo.y - 0.045, z0 + 0.0004)
        paper.rotation_euler = (0, 0, math.radians(7))
        pm = bpy.data.materials.new("kdk_paper")
        pm.use_nodes = True
        pnt = pm.node_tree
        pb = pnt.nodes.get("Principled BSDF")
        ptex = pnt.nodes.new("ShaderNodeTexImage")
        ptex.image = bpy.data.images.load(os.path.join(out, "uv", meta["paper"]["file"]), check_existing=True)
        pnt.links.new(ptex.outputs["Color"], pb.inputs["Base Color"])
        pb.inputs["Roughness"].default_value = 0.85
        paper.data.materials.append(pm)
        # ---- a few crayons (render only)
        cols = [(0.62, 0.03, 0.04), (0.02, 0.10, 0.50), (0.85, 0.55, 0.01), (0.03, 0.30, 0.06), (0.20, 0.05, 0.35)]
        cx0, cy0 = paper.location.x - 0.17, paper.location.y - 0.128
        for k, c in enumerate(cols):
            ang = math.radians([-14, -9, -16, -6, 18][k])
            L, r = 0.088, 0.0042
            mat = BB.plain(f"kdk_crayon{k}", c, rough=0.45)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=L)
            cy = bpy.context.active_object
            cy.name = f"_crayon{k}"
            cy.data.materials.append(mat)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0.0012, depth=0.011)
            tip = bpy.context.active_object
            tip.name = f"_crayon_tip{k}"
            tip.data.materials.append(mat)
            tip.location = (0, 0, L / 2 + 0.0055)
            tip.parent = cy
            px = cx0 + [0.0, 0.03, 0.012, 0.05, 0.215][k]
            py = cy0 + [0.0, 0.016, 0.032, 0.047, 0.004][k]
            cy.location = (px, py, z0 + r)
            cy.rotation_euler = (math.radians(90), 0, ang + math.radians(90))
        cam = sc.camera
        tgt = Vector(((lo.x + paper.location.x + pw / 2) / 2 - 0.03, lo.y - 0.03, z0 + (hi.z - lo.z) * 0.30))
        tgt.x += 0.012
        az, el = math.radians(-10), math.radians(21)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.data.lens = 55
        span = (paper.location.x + pw / 2 - lo.x) * 1.07
        dist = span * 0.5 / (cam.data.sensor_width / 2 / cam.data.lens)
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.view_settings.exposure = -0.45
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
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
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import kids_drawing_pipeline as KP  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

MAT_ART, MAT_FOOT = "birch_3_uv", "birch_6"
model.MATERIALS.setdefault(MAT_ART, dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
R.RATE_ALIAS.setdefault(MAT_ART, "birch_3")

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(HERE, "art", SLUG)
DEFAULT_DRAWING = os.path.join(ART, "lily_phone_photo.jpg")

# ------------------------------------------------------------------ personalisation (defaults = the concept)
NAME, AGE, YEAR = "LILY", "5", "2026"
SIZES = {   # longest side of the DRAWING (mm), foot depth (mm), engraving caps (mm), price (USD)
    "small": (150.0, 46.0, 6.0, 45), "standard": (200.0, 52.0, 6.5, 59), "large": (240.0, 58.0, 7.5, 75)}
SIZE, STYLE = "standard", "paper"

C = SLOT_CLEARANCE
TF = 6.0                    # foot thickness (birch 6)
TAB_D = TF - 0.4            # tab depth (0.4 mm above the foot's underside)
FELT = 3.0
ZB = FELT + TF              # top of the foot
TEX_PX_MM = 7.0
BED = (305.0, 508.0)        # Pololu UV bed = laser sheet


def foot_line(name=NAME, age=AGE, year=YEAR, line=None):
    if line:
        return line.upper()
    s = f"BY {name.upper()}"
    if age:
        s += f", AGE {age}"
    if year:
        s += f" — {year}"
    return s


# ------------------------------------------------------------------ STEP 1-3 (cached per source file)
def cutout(drawing):
    """The pipeline's transparent cut-out of `drawing` (cached next to the source as <name>_cutout.png)."""
    base = os.path.splitext(drawing)[0]
    cache = base + "_cutout.png"
    if os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(drawing) \
            and os.path.getmtime(cache) >= os.path.getmtime(KP.__file__):
        rgba = np.asarray(Image.open(cache).convert("RGBA")).copy()
        rep = {"input": os.path.basename(drawing), "cached": True}
    else:
        ex = KP.extract(drawing, cache)
        rgba, rep = ex["rgba"], ex["report"]
    return rgba, rep


def plan_for(rgba, size, margin=KP.MARGIN):
    L = SIZES[size][0]
    h, w = rgba.shape[:2]
    a = rgba[..., 3].astype(np.float32) / 255.0
    plan = KP.plan_outline(a, width_mm=L if w >= h else None, height_mm=None if w >= h else L, margin=margin)
    # move into part coordinates: stance on y = 0, centred on the stance
    bx0, bx1, yb = plan["base"]
    dx, dy = -(bx0 + bx1) / 2, -yb
    for k in ("outline", "print_zone"):
        plan[k] = affinity.translate(plan[k], dx, dy)
    x0, y0, x1, y1 = plan["image_box"]
    plan["image_box"] = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
    plan["base"] = (bx0 + dx, bx1 + dx, 0.0)
    return plan


def drawing_part(plan):
    bx0, bx1, _ = plan["base"]
    tw = round(min(90.0, 0.45 * (bx1 - bx0)))
    tab = G.rect(tw, TAB_D + 0.6, -tw / 2, -TAB_D)
    shape = unary_union([plan["outline"], tab]).buffer(0)
    return shape, (-tw / 2, tw / 2)


def heart(cx, cy, s):
    t = np.linspace(0, 2 * math.pi, 80)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    from shapely.geometry import Polygon
    return Polygon(np.stack([cx + x * s / 32, cy + (y + 2.5) * s / 32], 1)).buffer(0)


def foot_part(shape, tab, line, size):
    _, D, cap, _ = SIZES[size]
    probe = G.text(line, "sans_bold", cap, 0, 0, "center", tracking=0.6)
    tx = probe.bounds[2] - probe.bounds[0]
    x0, _, x1, _ = shape.bounds
    hs = cap * 1.25
    L = math.ceil(max(tab[1] - tab[0] + 36, tx + 2 * hs + 26, 0.55 * (x1 - x0), 110))
    plate = G.rrect(L, D, 12.0, -L / 2, -D / 2)
    yb = D / 2 - 12.0                       # back face of the drawing: 12 mm in from the back edge
    slot = G.rect(tab[1] - tab[0] + C, 3.0 + C, tab[0] - C / 2, yb - 3.0 - C / 2)
    plate = plate.difference(slot)
    ty = -D / 2 + (yb - 3.0 + D / 2) / 2 - cap / 2
    txt = G.text(line, "sans_bold", cap, 0, ty, "center", tracking=0.6)
    b = txt.bounds
    eng = unary_union([txt, heart(b[0] - hs * 0.95, ty + cap / 2, hs), heart(b[2] + hs * 0.95, ty + cap / 2, hs)])
    note = (f"Birch 6 mm, {L:.0f} x {D:.0f} mm rounded plate: {tab[1] - tab[0] + C:.1f} x {3 + C:.2f} mm through "
            f"slot for the drawing's tab, \"{line}\" engraved ({cap:.1f} mm caps) between two hearts. 4 felt pads")
    return Part("foot", MAT_FOOT, plate, engrave=eng, poses=[flat(0, 0, FELT)], note=note), L, D, yb


def build_parts(drawing, line, size, style, margin=KP.MARGIN, write_uv=True, prod_dir=None):
    rgba, rep = cutout(drawing)
    plan = plan_for(rgba, size, margin)
    shape, tab = drawing_part(plan)
    foot, L, D, yb = foot_part(shape, tab, line, size)
    art = Part("drawing", MAT_ART, shape, photo=plan["print_zone"], poses=[upright(0, yb, ZB)],
               note=f"The child's drawing, UV printed on the FRONT of 3 mm birch ({style} style: "
                    f"{'white ink fills the print zone, colours exactly as drawn' if style == 'paper' else 'white underbase only under the crayon'}), "
                    f"cut to its outline ({KP.MARGIN:.0f} mm margin, {KP.RIM:.0f} mm bare-birch rim) registered to "
                    f"the print; {tab[1] - tab[0]:.0f} x {TAB_D:.1f} mm tab")
    pdir = prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")
    meta = KP.write_files(rgba, plan, pdir, "drawing", style, cut_shape=shape, report=rep)
    if write_uv:
        uvdir = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
        os.makedirs(uvdir, exist_ok=True)
        tex, _ = KP.render_print(rgba, plan, style, TEX_PX_MM * 25.4, bounds=shape.bounds)
        tex.save(os.path.join(uvdir, "drawing.png"))
        paper = Image.open(os.path.join(ART, "lily_paper.png")).convert("RGB")
        paper.resize((2048, int(2048 * paper.height / paper.width)), Image.LANCZOS).save(
            os.path.join(uvdir, "paper_original.jpg"), quality=90)
        m = {"uv": {"drawing": {"file": "drawing.png", "bounds": list(shape.bounds), "trans": 0.0}},
             "tints": {}, "paper": {"file": "paper_original.jpg"}}
        fixkit_post._save(SLUG, m)
    return [foot, art], plan, shape, L, D, meta


# ------------------------------------------------------------------ cost
FELT_COST, BOX_COST = 0.60, 4.50
MARKET = ("custom 'your child's drawing' keepsakes on Etsy: printed/cut wood or acrylic cut-outs on a stand sell "
          "for about $35-75 by size (engraved-only drawing plaques $25-45)")


def per_bed(shape):
    b = shape.bounds
    w, h = b[2] - b[0] + 4, b[3] - b[1] + 4
    return max(int(BED[0] // w) * int(BED[1] // h), int(BED[0] // h) * int(BED[1] // w), 1)


def uv_cost(plan, shape):
    sq = plan["print_zone"].area / 92903.04
    nb = per_bed(shape)
    return sq * costing.UV_SQFT + costing.UV_SETUP / nb, sq, nb


TOUCH = [
    ("Customer uploads a phone photo or scan of the drawing (flat, whole sheet in frame, daylight) and types "
     "name / age / year", "Customer", "Order form; the pipeline rejects < 150 dpi at the chosen size"),
    ("Run `--csv` (pipeline: paper found + flattened, keyed, outlined, print + cut files, proof); glance at the "
     "proof and email it", "Andrew", "~2-3 min per order; an upload form that shows the proof live removes it"),
    ("UV print the week's ganged bed on 3 mm birch (white + CMYK), then cut the outlines registered to the print; "
     "cut + engrave the 6 mm feet", "Pololu", "bed_N_print_600dpi.png + bed_N_cut.svg from the batch; ~4 standard "
                                              "drawings share one $50 setup"),
    ("Felt pads + kit box", "Hardware supplier / packer", "Drop-shipped"),
    ("Peel any film, push the tab into the foot's slot", "Customer", "No glue, no tools"),
]


def notes_head(drawing, line, size, style, plan, shape, L, D, meta, sq, nb):
    x0, y0, x1, y1 = shape.bounds
    return f"""Round 15 kit #195, built from the WRITTEN concept (no concept image, no Codex). The product is a pipeline: whatever the child drew becomes the part.

**Production pipeline (kids_drawing_pipeline.py, runs unattended per order).**
1. *Load* the customer's photo or scan (EXIF-rotated). A PNG that already has transparency skips to step 4.
2. *Find the paper*: rembg (u2net, the rembg venv) segments the paper sheet from the table when its model file is installed (it never downloads one); otherwise the brightest low-saturation region (Otsu split). The sheet's 4 corners come from its convex hull and the photo is perspective-corrected (fixes a tilted phone and keystone). Note: rembg is not used on the drawing itself - a salient-object model would drop a lone sun or a signature.
3. *Key the paper*: a cubic "paper colour" surface is fitted to the paper pixels and divided out (window light, hand shadow), ink = 1 - min(R,G,B)/paper, soft alpha so crayon grain survives; dust specks dropped. Output: a transparent cut-out PNG.
4. *Outline* (the trace_art.py idea on the ink mask, at 4 px/mm at the final size): exact {KP.MARGIN:.0f} mm offset of the (slightly smoothed) ink, morphological closing whose radius grows until the outline is ONE piece with no neck under {KP.NECK:.0f} mm, holes filled, vectorised and smoothed; a flat stance is added at the bottom (hull of the lowest 10 mm, >= {KP.STANCE:.0%} of the height) and the kit adds a tab.
5. *Print + cut*: print zone = outline inset {KP.RIM:.0f} mm (bare-birch rim hides registration drift). Style "paper" = white ink fills the zone so colours look exactly as drawn; "wood" = white only under the crayon, birch between strokes. Files: drawing_print_600dpi.png (RGBA, registered), drawing_white_600dpi.png (white channel), drawing_cut.svg (outline + tab, same origin), drawing_proof.png, drawing_placement.json (paper corners, closing radius, source dpi at size, warnings).

**Tested** on kids_drawing_art.py's hand-drawn crayon family: a fake phone photo (A4 sheet on a walnut table, rotated 2.3 deg, keystoned, window light + hand shadow, sensor noise). Result for this order: paper method `{meta.get("paper_method", "cached")}`, closing radius {plan["close_mm"]:.0f} mm, {plan["bridges"]} extra bridges, necks ok {plan["necks_ok"]}, source {meta["source_dpi_at_size"]} dpi at size (warn < 150).

**This order.** Drawing {x1 - x0:.0f} x {y1 - y0:.0f} mm incl. tab (size {size}, style {style}) on a {L:.0f} x {D:.0f} x 6 mm birch foot engraved "{line}". Print area {sq:.2f} sq ft.

**Vendor split.** All Pololu: the printed + cut birch drawing and the engraved birch foot (birch, UV print and engraving are all Pololu's stock services). No Ponoko part, no coloured acrylic: one parcel. Felt pads drop-shipped.

**UV print + ganging.** {nb} drawings of this size fit one 12 x 20 in bed, so the $50 setup is spread over {nb} orders (`--csv` writes the ganged beds). A lone rush order carries the whole $50: batch weekly.

**Needs a test cut.** Print-to-cut registration on Pololu's UV + laser (the {KP.RIM:.0f} mm rim hides ~1 mm drift), white-ink opacity on birch (paper style should look like paper), 3 mm tab in the {3 + C:.2f} mm slot of 6 mm birch, and a stability check of the large size."""


def build(drawing=DEFAULT_DRAWING, name=NAME, age=AGE, year=YEAR, line=None, size=SIZE, style=STYLE, price=None,
          margin=KP.MARGIN, write_uv=True, prod_dir=None):
    if size not in SIZES:
        raise ValueError(f"size must be one of {tuple(SIZES)}")
    if style not in ("paper", "wood"):
        raise ValueError("style must be paper or wood")
    ln = foot_line(name, age, year, line)
    parts, plan, shape, L, D, meta = build_parts(drawing, ln, size, style, margin, write_uv, prod_dir)
    price = price or SIZES[size][3]
    x0, y0, x1, y1 = shape.bounds
    H = y1 + ZB
    W = max(L, x1 - x0)
    summary = (f"Kid's drawing keepsake \"{ln}\", {W:.0f} x {D:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{H / 25.4:.1f} in). The child's own drawing (here a crayon family with a sun, a house and the dog) "
               f"UV printed exactly as drawn onto 3 mm birch and cut along the drawing's outline with a small white "
               f"margin and birch rim, standing in a 6 mm birch foot engraved \"{ln}\" between two hearts.")
    assembly = [
        "Stick the 4 felt pads under the birch foot, one near each corner.",
        "Push the tab under the drawing straight down into the slot until the bottom edge sits flat on the foot. "
        "The engraved line faces front.",
        "Dust with a dry soft cloth; keep out of strong direct sun to keep the colours bright.",
    ]
    prod = Product(SLUG, "Kid's Drawing Keepsake", price, "family", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the foot)"], assembly=assembly,
                   sample_text=ln,
                   personalization=(
                       "NAME, AGE, YEAR (engraved \"BY NAME, AGE N — YEAR\", or a free LINE up to ~28 characters), "
                       "DRAWING = 1 photo or scan of the drawing (whole sheet in frame, flat, daylight; any phone "
                       "photo works, ~150 dpi at the chosen size minimum), SIZE small/standard/large (longest side "
                       "150/200/240 mm), STYLE paper (white behind the drawing, default) / wood (birch between the "
                       "strokes). CSV batch: python kit_kids_drawing_keepsake.py --csv orders.csv"))
    uvc, sq, nb = uv_cost(plan, shape)
    prod._hw_cost = FELT_COST + uvc
    hw_note = (f"(felt ${FELT_COST:.2f}; UV print {sq:.2f} sq ft x ${costing.UV_SQFT:.0f} = ${sq * costing.UV_SQFT:.2f}; "
               f"UV setup ${costing.UV_SETUP:.0f} / {nb} drawings per ganged bed) ")
    prod = XA.finish(prod, price, notes_head(drawing, ln, size, style, plan, shape, L, D, meta, sq, nb), TOUCH,
                     box=BOX_COST, market=MARKET, hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += (f"\n**Price ladder** (market $35-75): " + ", ".join(f"{k} ${v[3]}" for k, v in SIZES.items())
                           + f". This {size} keepsake: ${price}; 50% would need ${p50:.0f}. Prices are a guess.\n")
    prod._p50, prod._plan, prod._shape, prod._rgba_src = p50, plan, shape, drawing
    return prod


@product
def kids_drawing_keepsake():
    return build()


# ------------------------------------------------------------------ CSV batch + ganged beds
def gang_bed(entries, out_dir, tag="bed"):
    """entries: [(order_id, rgba, plan, shape, style)]. Nests the orders' drawings (rows, 4 mm gaps) on
    12 x 20 in beds: one $50 UV setup per bed. Writes <tag>_<n>_print_600dpi.png (RGBA), <tag>_<n>_white_600dpi.png
    and <tag>_<n>_cut.svg (all in the same bed coordinates). Returns the bed count."""
    beds, cur, x, y, row_h = [], [], 4.0, 4.0, 0.0
    for e in entries:
        b = e[3].bounds
        w, h = b[2] - b[0], b[3] - b[1]
        if x + w > BED[0] - 4:
            x, y, row_h = 4.0, y + row_h + 4, 0.0
        if y + h > BED[1] - 4:
            beds.append(cur)
            cur, x, y, row_h = [], 4.0, 4.0, 0.0
        cur.append((e, x - b[0], y - b[1]))
        x += w + 4
        row_h = max(row_h, h)
    if cur:
        beds.append(cur)
    os.makedirs(out_dir, exist_ok=True)
    k = KP.DPI / 25.4
    for n, bed in enumerate(beds, 1):
        W, H = int(BED[0] * k), int(BED[1] * k)
        pim = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        wim = Image.new("L", (W, H), 0)
        cuts = []
        for (oid, rgba, plan, shape, style), dx, dy in bed:
            im, white = KP.render_print(rgba, plan, style, KP.DPI, bounds=shape.bounds)
            b = shape.bounds
            px, py = int(round((b[0] + dx) * k)), int(round((BED[1] - (b[3] + dy)) * k))
            pim.paste(im, (px, py), im)
            wim.paste(white, (px, py), white)
            cuts.append(affinity.translate(shape, dx, dy))
        pim.save(os.path.join(out_dir, f"{tag}_{n}_print_600dpi.png"), dpi=(KP.DPI, KP.DPI))
        wim.save(os.path.join(out_dir, f"{tag}_{n}_white_600dpi.png"), dpi=(KP.DPI, KP.DPI))
        KP.cut_svg(cuts, (0, 0, BED[0], BED[1]), os.path.join(out_dir, f"{tag}_{n}_cut.svg"))
    return len(beds)


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man, gang = [], []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        nm = (r.get("name") or NAME).upper()
        size = (r.get("size") or SIZE).lower()
        style = (r.get("style") or STYLE).lower()
        drw = r.get("drawing") or DEFAULT_DRAWING
        if not os.path.isabs(drw):
            drw = os.path.join(os.path.dirname(os.path.abspath(path)), drw)
        rec = {"row": i, "order_id": oid, "line": "", "size": size, "style": style, "price": "", "dpi": "",
               "status": ""}
        try:
            d = os.path.join(out, f"{oid}_{R.tag(nm)[:24]}")
            prod = build(drw, nm, r.get("age", AGE), r.get("year", YEAR), r.get("line") or None, size, style,
                         write_uv=False, prod_dir=d)
            for p in prod.parts:
                R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {nm} - {model.MATERIALS[p.material]['label']}")
            rgba, _ = cutout(drw)
            gang.append((oid, rgba, prod._plan, prod._shape, style))
            dpi = round(25.4 / prod._plan["scale"])
            rec.update(line=prod.sample_text, price=prod.price, dpi=dpi,
                       status="OK" if dpi >= 150 else "CHECK: low-res photo")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:40]:8} {oid} {rec['line']} {size} {style}")
    beds = gang_bed(gang, os.path.join(out, "uv_beds")) if gang else 0
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print(f"-> {out}  ({beds} UV bed layout(s))")
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Kid's drawing keepsake: per-order cut + print files")
    ap.add_argument("--csv", help="columns order_id, name, age, year, line, drawing, size, style")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="cost + margin per size")
    a = ap.parse_args()
    if a.cost:
        tmp = os.path.join(os.environ.get("TEMP", "."), "kdk_cost")
        for k in SIZES:
            p = build(size=k, write_uv=False, prod_dir=tmp)
            b = p._shape.bounds
            print(k, p.price, f"margin {p._margin10 * 100:.1f}%  cost ${p._cost10:.2f}  50% at ${p._p50:.0f}  "
                  f"{b[2] - b[0]:.0f} x {b[3] - b[1]:.0f} mm, {per_bed(p._shape)} per bed")
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    else:
        ap.print_help()
