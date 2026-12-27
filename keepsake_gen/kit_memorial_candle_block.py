"""Profit kit (round 9, #88): memorial candle block - a walnut light box with a glowing tree-of-life panel.

Concept: 09_Ideabook/concepts/round9/88-memorial-candle-block.png (round9/PROMPT.md concept 88).
REBUILT 2026-10-29 (audit 88: "no frame, no glow, near-invisible white-on-frost text; frosted acrylic is
not Pololu stock"). Old module: _replaced/kit_memorial_candle_block_pre_rebuild.py.

  box     finger-jointed solid walnut 3.2 box (Ponoko), 150 x 80 x 175 mm: front with a window and the
          memorial text engraved on its bottom rail, back, two sides, bottom, lift-off lid (+ lip).
  panel   white cast acrylic 3 mm (LED diffuser, Pololu) behind the window, UV printed with the tree of
          life in dark walnut brown: a traced Codex drawing (art/memorial-candle-block/tree.png ->
          trace_art.py). The print is the same on every order, so its $50 UV setup is shared by a batch.
  light   bought warm-white LED tealight standing inside, behind the trunk: the panel glows, brightest
          at the foot of the tree, as in the picture.

Generator:          python run_kits.py memorial-candle-block
UV print file:      python kit_memorial_candle_block.py --prints   (PNG print layout -> 06_Production_Files)
Blender post-step:  blender -b --factory-startup --python kit_memorial_candle_block.py -- --samples 64
                    (after blender_build.py: print texture + LED glow on the panel, preview, GLB re-export)
World: box centred on the origin, front face toward -Y, bottom at z = 0, mm.
"""
import os
import sys

SLUG = "memorial-candle-block"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROD_DIR = os.path.join(ROOT, "06_Production_Files", SLUG)
PRINT_PNG = f"{SLUG}__tree_panel__UV-PRINT.png"
PRINT_PX_MM = 10.0
INK = (58, 36, 22)               # dark walnut-brown UV ink


# ====================================================================== Blender post-step
def _blender_post():
    import json

    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    MM = 0.001
    geo = json.load(open(os.path.join(out, f"{SLUG}.geometry.json"), encoding="utf-8"))
    vs = [p for p in geo["parts"] if p["name"] == "tree_panel"][0]["shape"]["v"]
    x0, y0 = min(v[0] for v in vs), min(v[1] for v in vs)
    x1, y1 = max(v[0] for v in vs), max(v[1] for v in vs)

    m = bpy.data.materials.new("mcb_print_glow")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(PROD_DIR, PRINT_PNG.replace(".png", "__render.png")),
                                     check_existing=True)
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    # back-light: warm, brightest low in the middle (the tealight behind the trunk)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(uvn.outputs["UV"], mp.inputs["Vector"])
    mp.inputs["Location"].default_value = (-0.5 / 1.1, -0.30 / 1.1, 0)
    mp.inputs["Scale"].default_value = (1 / 1.1, 1 / 1.1, 1)
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.55, 0.32, 0.12, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.70, 0.36, 1)
    nt.links.new(grad.outputs["Color"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 5.0

    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = 0
    for o in objs:
        name = o.name.split(".")[0]
        if name == "tree_panel":
            me = o.data
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
            uv = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                ax = max(range(3), key=lambda k: abs(poly.normal[k]))
                for li in poly.loop_indices:
                    co = me.vertices[me.loops[li].vertex_index].co
                    if ax == 2:
                        uv.data[li].uv = ((co.x / MM - x0) / (x1 - x0), (co.y / MM - y0) / (y1 - y0))
                    else:
                        uv.data[li].uv = (0.02, 0.02)
            for slot in o.material_slots:
                slot.material = m
            n += 1
        if name.startswith("led_tealight"):
            o.hide_render = True          # hidden behind the panel anyway; keeps it from blocking the glow
    # warm spill from inside the box onto the window reveal
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.45
    if sc.world and sc.world.node_tree:
        bg = sc.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Strength"].default_value *= 0.6
    print("glowing panels:", n, flush=True)
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"POST {SLUG}: GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_post()
        raise SystemExit(0)

# ====================================================================== generator side
from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
import model as _model  # noqa: E402
from builders import T, finger_box  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

_model.MATERIALS.setdefault("acrylic_white_3_uv", dict(
    t=3.0, label='Cast acrylic, white 3 mm (LED-diffusing), UV colour printed on the front face (Pololu)',
    render="cream", laser=True))

LINES = ["IN LOVING MEMORY —", "ELEANOR", "1941–2026"]
PRICE = 109
BW, BD, BH = 136.0, 60.0, 160.0             # box outside: width, depth, height
WAL = "walnut_3"
tW = T(WAL)
WIN = (12.0, 50.0, BW - 12.0, BH - 12.0)    # window in the front (front-panel coords x0, z0, x1, z1)
TREE_W = 100.0                              # printed tree width
PANEL = "acrylic_white_3_uv"
tP = T(PANEL)
PW, PH = BW - 2 * tW - 0.6, BH - 2 * tW - 1.0   # diffuser: between the side walls, under the lid lip
HW_COST = 2.30   # ESTIMATE: warm-white LED tealight with 6 h timer (CR2032) $1.10, spare CR2032 $0.30,
                 # 4 felt pads $0.10, small bottle of wood glue $0.60, bag $0.20


def tree_geom():
    """Traced Codex tree of life, TREE_W wide, in DIFFUSER-PANEL coordinates (0..PW, 0..PH):
    centred in the window, ground line 6 mm above the window's bottom edge."""
    g = art("memorial-candle-block/tree", width=TREE_W, cx=0.0, cy=0.0)
    g = G.drop_small_holes(g.buffer(0.1).buffer(-0.1), 0.8)
    wx = (WIN[0] + WIN[2]) / 2 - tW - 0.3          # window centre in panel x
    wz0 = WIN[1] - tW                              # window bottom in panel z
    b = g.bounds
    return affinity.translate(g, wx - (b[0] + b[2]) / 2, wz0 + 6.0 - b[1])


def front_engrave(lines=LINES):
    cx = BW / 2
    t1 = G.text(lines[0], "serif", 4.6, cx, 39.0, "center", 0.9, max_w=BW - 30)
    t2 = G.text(lines[1], "serif", 9.0, cx, 24.0, "center", 0.9, max_w=BW - 30)
    t3 = G.text(lines[2], "serif_book", 5.0, cx, 12.0, "center", 0.6, max_w=BW - 30)
    return unary_union([t1, t2, t3])


def write_prints():
    """UV print layout for the diffuser panel (front face as seen from the front, 10 px/mm):
    *__UV-PRINT.png = ink only on transparent, *__UV-PRINT__render.png = ink on white (3D texture)."""
    from PIL import Image, ImageDraw
    os.makedirs(PROD_DIR, exist_ok=True)
    W, H = int(round(PW * PRINT_PX_MM)), int(round(PH * PRINT_PX_MM))
    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    for p in G.polys(tree_geom()):
        def px(ring):
            return [(x * PRINT_PX_MM, H - y * PRINT_PX_MM) for x, y in ring.coords]
        d.polygon(px(p.exterior), fill=INK + (255,))
        for r in p.interiors:
            d.polygon(px(r), fill=(0, 0, 0, 0))
    ink.save(os.path.join(PROD_DIR, PRINT_PNG))
    bg = Image.new("RGBA", (W, H), (246, 242, 234, 255))
    bg.alpha_composite(ink)
    bg.convert("RGB").save(os.path.join(PROD_DIR, PRINT_PNG.replace(".png", "__render.png")))
    print("wrote", PRINT_PNG, W, "x", H)


NOTES = (
    "Profit-designed round 9 kit. REBUILT 2026-10-29 (audit 88: bare frosted plate in a slot block, no frame, no "
    "glow, near-invisible text, frosted acrylic not stocked). Now the concept's form: a solid walnut light box "
    "whose front window shows a glowing white panel with a dark tree of life, lit from inside by a warm LED "
    "tealight. The tree is a traced Codex drawing of the concept's tree (art/memorial-candle-block/tree.png -> "
    "trace_art.py: flared trunk, roots, ground line, wide dome crown of twigs and almond leaves, >= 2 mm "
    "strokes), UV printed in dark walnut brown on white 3 mm acrylic, so it reads dark-on-glow like the "
    "picture, lit or unlit. The memorial text is engraved deep and dark into the walnut rail under the window "
    "(always legible).\n\n"
    "DIFFERS FROM THE CONCEPT: in the picture the text sits on the glowing panel. Per-order text cannot be UV "
    "printed cheaply ($50 setup per layout), and engraved text on white acrylic is the near-invisible "
    "white-on-white the audit rejected, so the text moved to the walnut rail just below the window. The box is "
    "finger-jointed 3.2 mm walnut (visible box joints at the corners) instead of a seamless solid block. The "
    "glow is a real LED tealight: soft and warm, best in a dim room; daylight photos show the print more than "
    "the glow.\n\n"
    "{COST}\n\n"
    "**Vendor split.** Ponoko: the 7 walnut box parts (solid walnut 3.2 mm, cut + engrave; Pololu has no "
    "walnut). Pololu: the white acrylic diffuser, cut + UV printed (Ponoko does not UV print; Pololu's white "
    "acrylic and UV printer are local). The tree print is identical on every order, so Pololu prints a batch "
    "sheet of panels at once (one $50 setup per batch) and stocks them; per-order work is only Ponoko's "
    "walnut with the engraved name. LED tealights and batteries are drop-shipped.\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + UV print the tree panels in batches of ~10 (`python kit_memorial_candle_block.py --prints` "
    "makes the print layout) | Fabricator (Pololu) | Stock, not per order |\n"
    "| Cut and engrave the walnut box parts (name on the front rail) | Fabricator (Ponoko) | Per order |\n"
    "| Pack walnut parts + one stocked panel + LED bag | Andrew today (two vendors meet) | Remove it by having "
    "Pololu ship its stocked panels to Ponoko in bulk, so Ponoko packs complete kits |\n"
    "| LED tealights, CR2032, felt pads, glue | Hardware supplier | Drop-ship in bulk |\n"
    "| Glue the box, glue the panel in behind the window, switch on | Customer | 20 minutes + glue time |\n"
    "| Per-order name and dates into the SVG | Andrew | A web form that fills LINES and re-runs "
    "`python run_kits.py memorial-candle-block` removes it; memorial orders deserve a proof check |\n")

COST_NOTE = (
    "Price $109 (was $79) is a guess: lit walnut memorial boxes / tree-of-life memorial lights sell about "
    "$50-120 on Etsy; this is a real hollow walnut light box, which the audit costed at +$30-40 over the old "
    "slab-in-a-block. Cost (ESTIMATE, COSTING.md method via r12_corp.cost_per_unit, batch of 10): 7 walnut "
    "3.2 parts + the acrylic panel, 170 in of cut, text engraving 2.8 sq in = laser $37.99 + UV print $6.63 "
    "(0.11 sq ft at $15/sq ft + the $50 setup spread over a batch of 10; r12_corp does not count UV, added "
    "by hand) + LED tealight, battery, felt, glue $2.30 + kit box $4 + card fee $3.46 = $54.38 per kit, "
    "**50.1% margin at $109** (45% at $99). Cost pass first: the box went from 150 x 80 x 175 to "
    "136 x 60 x 160 mm (-$7) and the tree is printed, not engraved (an engraved 100 mm tree would be "
    "~$13 and near-invisible on white acrylic); then the price rise.")


@product
def memorial_candle_block(lines=None):
    lines = lines or LINES
    parts = finger_box(BW, BD, BH, WAL, name="box", finger=22.0, lid=True)
    for p in parts:
        if p.name == "box_front":
            p.shape = p.shape.difference(G.rrect(WIN[2] - WIN[0], WIN[3] - WIN[1], 2.0, WIN[0], WIN[1]))
            p.engrave = front_engrave(lines)
            p.note = ("Window cut; memorial text engraved on the outside face of the bottom rail. The UV printed "
                      "diffuser panel is glued behind the window.")
        elif p.name == "box_lid_top":
            p.note = "Lift-off lid: take it off to switch the tealight on or off."
    tree = tree_geom()
    pb = tree.bounds
    print_area = G.rect(pb[2] - pb[0] + 4, pb[3] - pb[1] + 4, pb[0] - 2, pb[1] - 2)
    y_panel = -BD / 2 + tW + 0.2                    # diffuser front face just behind the front wall
    panel = Part("tree_panel", PANEL, G.rect(PW, PH), photo=print_area,
                 poses=[Pose((-BW / 2 + tW + 0.3, y_panel + tP, tW + 0.2), (90, 0, 0))],
                 note="White 3 mm acrylic diffuser. UV print the tree (file " + PRINT_PNG + ", 10 px/mm, front "
                      "face, dark walnut brown) in the green print area. Glued behind the front window.")
    parts.append(panel)
    comps = [
        Component("led_tealight", "cyl", (19.0, 16.0), "cream", [Pose((0.0, 5.0, tW))]),
        Component("led_tealight_flame", "cyl", (3.0, 8.0), "brass", [Pose((0.0, 5.0, tW + 16.0))]),
        Component("felt_pads", "cyl", (5.0, 1.0), "rubber",
                  [Pose((sx * (BW / 2 - 12), sy * (BD / 2 - 12), -1.0)) for sx in (-1, 1) for sy in (-1, 1)]),
    ]
    summary = (f"Memorial light box, {BW:.0f} x {BD:.0f} x {BH:.0f} mm ({BW / 25.4:.1f} x {BD / 25.4:.1f} x "
               f"{BH / 25.4:.1f} in): a finger-jointed solid walnut box whose front window shows a glowing white "
               f"panel printed with a tree of life, lit from inside by a warm LED tealight, with "
               f"\"{' / '.join(lines)}\" engraved below the window.")
    prod = Product(
        SLUG, "Memorial Candle Block", PRICE, "memorial", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x warm-white flameless LED tealight, 38 mm, CR2032 included (6 h timer model)",
            "1 x spare CR2032 battery",
            "4 x 10 mm felt pads",
            "1 x 20 ml bottle of wood glue (PVA)",
        ],
        assembly=[
            "Peel the protective film off the printed acrylic panel (print side faces the front).",
            "Glue the box together: the front, back and two sides stand in the finger joints round the bottom "
            "panel. Run a thin line of wood glue along each joint, press the corners together and wipe off any "
            "squeeze-out. Let it set for 15 minutes.",
            "Put three small dots of glue on the inside of the front panel, on the walnut border round the window "
            "only. Lower the printed panel into the box, print facing the window, and press it against the front. "
            "Glue the lid lip centred under the lid top.",
            "Stick the felt pads under the box. Switch the tealight on, stand it in the middle of the bottom, "
            "behind the tree, and put the lid on.",
        ],
        sample_text=" / ".join(lines),
        personalization="LINES: 3 lines - heading (up to ~20 characters), name (up to ~12 at full size), dates. "
                        "The tree print is the same on every order.",
        process_notes=NOTES.replace("{COST}", COST_NOTE),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BH
    return prod


if __name__ == "__main__" and "--prints" in sys.argv:
    write_prints()
