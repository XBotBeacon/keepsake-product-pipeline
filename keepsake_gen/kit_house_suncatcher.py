"""Round 15 kit (#193): a window suncatcher of the family's own house, as a stained-glass illustration.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 193 (built from the written concept; no concept image):
  the family's house as a stained-glass illustration, UV printed in translucent colours on clear acrylic and cut
  to the house outline, with a small engraved "THE COOPER HOME — 2019". It hangs in a sunny window and throws
  coloured light onto the sill.

Construction (one laser part + bought hanging hardware):
  panel   clear cast acrylic 3 mm (Pololu), cut to the outline of house + tree + sun + a lawn band.
          UV printed CMYK on the BACK face (mirrored file), NO white underbase, so every colour is translucent
          like cathedral glass: each "glass piece" is its own flat colour with a printed mottle, and every piece
          is outlined by 2 mm black printed "leading" (3 mm round the edge, like a lead came).
          The family line is frost-ENGRAVED on the back (mirrored), knocked out of the green lawn band.
          Two 4 mm hanging holes in the roof, ringed with printed solder-black, either side of the centre of mass.
  hanging a clear suction cup with a hook + 60 cm of waxed cotton cord (drop-shipped); the cord runs through
          both holes so the house self-levels.

Parametric house drawer (house_scene): every customer's house is approximated from options:
  stories 1|2; roof gable|side_gable|cross_gable|hip|gambrel|shed; gable_side left|right (cross gable);
  windows_up 0-5, windows_down 0-4; door left|center|right; door_colour, wall_colour, roof_colour,
  shutters (a door colour or "none"); chimney none|left|right; tree none|left|right + tree_kind round|pine;
  garage none|left|right; porch yes|no; shrubs yes|no; sun none|left|right; glow warm|cool (window glass).
  The scene is drawn at natural size, then scaled to fit 160 x 129 mm (+16 mm lawn band), so six orders
  always gang on one 305 x 508 mm sheet = ONE $50 UV layout.

Personalisation (parameters + --csv batch, 6 houses per nested sheet):
    python kit_house_suncatcher.py --csv orders.csv [--name batch-name]
columns: order_id, family, year, text (optional full line), and any house option above.

Blender (after run_kits.py):
    blender -b --factory-startup --python blender_build.py -- --no-render house-suncatcher
    blender -b --factory-startup --python kit_house_suncatcher.py -- --samples 64 house-suncatcher
  maps the print, writes the GLB, then renders the sunny-window scene (coloured light on the sill) as
  <slug>_preview.png and a straight-on view <slug>_front.png.

World: panel vertical in the XZ plane, x right, z up, its front face toward -y (the room), back face at y = 0.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "house-suncatcher"
PANEL = "suncatcher_panel"
GLASS_Y = 10.0        # mm: window glass behind the panel's back face (suction cup depth)


# ====================================================================== Blender side
def _blender_main():
    import bpy
    from mathutils import Vector
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    meta = json.load(open(os.path.join(out, "uv", "post.json"), encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    info = meta["uv"][PANEL]
    img = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
    x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
    panels = [o for o in objs if o.name.split(".")[0] == PANEL]
    me = panels[0].data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))

    # --- GLB material (plain Principled + the print texture; name ends _gltf so export_glb keeps it)
    g = bpy.data.materials.new("uvprint_suncatcher_gltf")
    g.use_nodes = True
    gb = g.node_tree.nodes.get("Principled BSDF")
    gt = g.node_tree.nodes.new("ShaderNodeTexImage")
    gt.image = img
    g.node_tree.links.new(gt.outputs["Color"], gb.inputs["Base Color"])
    gb.inputs["Roughness"].default_value = 0.08
    gb.inputs["Transmission Weight"].default_value = 0.55
    g.diffuse_color = (0.8, 0.7, 0.5, 1)
    clear = bpy.data.materials.get("acrylic_clear") or BB.plain("acrylic_clear", (0.95, 0.97, 0.98), rough=0.02,
                                                                 trans=1.0)
    # slot 0 = printed faces, slot 1 = engraving (frost), slot 2 = cut edges
    while len(me.materials) < 3:
        me.materials.append(clear)
    me.materials[0] = g
    me.materials[2] = clear
    for poly in me.polygons:
        if poly.material_index == 0 and abs(poly.normal.z) < 0.5:
            poly.material_index = 2
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)

    # --- render materials: translucent ink = coloured Transparent BSDF (casts coloured shadows in Cycles)
    def node_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")

    m, nt, mo = node_mat("stained_print")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    dens = nt.nodes.new("ShaderNodeGamma")                  # 2 ink passes (as specified): denser colour
    dens.inputs["Gamma"].default_value = 1.3
    nt.links.new(tex.outputs["Color"], dens.inputs["Color"])
    nt.links.new(dens.outputs["Color"], tr.inputs["Color"])
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent")         # ink scatters a little: the glass "glows"
    nt.links.new(tex.outputs["Color"], tl.inputs["Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tex.outputs["Color"], bw.inputs["Color"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "MULTIPLY_ADD"                          # (bw * -0.25) + 0.25 : no ink -> clear
    inv.inputs[1].default_value = -0.25
    inv.inputs[2].default_value = 0.25
    nt.links.new(bw.outputs["Val"], inv.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(inv.outputs["Value"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(tl.outputs[0], mx.inputs[2])
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.04
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    mx2.inputs["Fac"].default_value = 0.05
    nt.links.new(mx.outputs[0], mx2.inputs[1])
    nt.links.new(gl.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], mo.inputs["Surface"])

    def clear_mat(name, glossy=0.08, tint=(0.97, 0.99, 0.99)):
        cm, cnt, co_ = node_mat(name)
        t_ = cnt.nodes.new("ShaderNodeBsdfTransparent")
        t_.inputs["Color"].default_value = (*tint, 1)
        gg = cnt.nodes.new("ShaderNodeBsdfGlossy")
        gg.inputs["Roughness"].default_value = 0.02
        mm = cnt.nodes.new("ShaderNodeMixShader")
        mm.inputs["Fac"].default_value = glossy
        cnt.links.new(t_.outputs[0], mm.inputs[1])
        cnt.links.new(gg.outputs[0], mm.inputs[2])
        cnt.links.new(mm.outputs[0], co_.inputs["Surface"])
        return cm

    me.materials[0] = m
    me.materials[2] = clear_mat("acrylic_edge", 0.12, (0.93, 0.98, 0.97))

    # --- the sunny window scene (render only)
    for o in list(bpy.data.objects):
        if o.name.startswith("_backdrop") or (o.type == "LIGHT" and o.name.startswith("_")):
            bpy.data.objects.remove(o)
    MM = 0.001
    GAP = 0.052                              # panel bottom above the sill
    root.location = Vector((0.0, 0.0, GAP))
    bpy.context.view_layer.update()
    ppts = [p.matrix_world @ Vector(v) for p in panels for v in p.bound_box]
    ptop = max(p.z for p in ppts)
    pw = max(p.x for p in ppts) - min(p.x for p in ppts)

    def boxo(name, xa, xb, ya, yb, za, zb, mat):
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((xb - xa, yb - ya, zb - za)), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2)), verts=bm.verts)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(name, mesh)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    def cyl(name, r, h, loc, mat, segs=64):
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=h)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(name, mesh)
        sc.collection.objects.link(ob)
        ob.location = Vector((loc[0], loc[1], loc[2] + h / 2))
        ob.data.materials.append(mat)
        for f in mesh.polygons:
            f.use_smooth = True
        return ob

    paint = BB.plain("window_paint", (0.86, 0.85, 0.82), rough=0.38, coat=0.2)
    wallm = BB.plain("wall_plaster", (0.74, 0.70, 0.64), rough=0.9)
    sillm = BB.plain("sill_paint", (0.84, 0.83, 0.80), rough=0.62, coat=0.0)
    glass = clear_mat("window_glass", 0.03)
    ox, oz = 0.34, 0.86                      # window opening half-width, height above the sill
    gy = GLASS_Y * MM
    boxo("_glass", -ox, ox, gy, gy + 0.004, 0.0, oz, glass)
    fr = 0.045
    boxo("_stile_l", -ox - 0.01, -ox + fr, gy - 0.03, gy + 0.05, -0.001, oz, paint)
    boxo("_stile_r", ox - fr, ox + 0.01, gy - 0.03, gy + 0.05, -0.001, oz, paint)
    boxo("_rail_bot", -ox, ox, gy - 0.025, gy + 0.05, -0.001, 0.022, paint)
    boxo("_rail_mid", -ox, ox, gy - 0.03, gy + 0.05, 0.43, 0.47, paint)
    boxo("_rail_top", -ox, ox, gy - 0.03, gy + 0.05, oz - fr, oz, paint)
    wy0, wy1 = -0.11, 0.20
    boxo("_wall_l", -1.8, -ox - 0.01, wy0, wy1, -1.0, 2.0, wallm)
    boxo("_wall_r", ox + 0.01, 1.8, wy0, wy1, -1.0, 2.0, wallm)
    boxo("_wall_top", -ox - 0.02, ox + 0.02, wy0, wy1, oz, 2.0, wallm)
    boxo("_wall_bot", -1.8, 1.8, wy0, wy1, -1.0, -0.032, wallm)
    boxo("_sill", -0.56, 0.56, -0.33, wy1, -0.032, 0.0, sillm)
    boxo("_counter_front", -1.8, 1.8, -0.36, -0.33, -1.0, 0.0, sillm)
    # outside: a sunny lawn, a hedge and trees far behind (blurred by the lens)
    lawn = BB.plain("lawn_out", (0.36, 0.42, 0.24), rough=0.9)
    boxo("_lawn", -12, 12, 0.25, 30, -1.2, -1.15, lawn)
    boxo("_patio", -1.5, 1.5, 0.25, 1.6, -1.15, -1.13, BB.plain("patio", (0.55, 0.50, 0.44), rough=0.8))
    boxo("_hedge", -12, 12, 7.0, 8.0, -1.15, 0.9, BB.plain("hedge", (0.16, 0.22, 0.12), rough=0.9))
    for k, (tx, ty, tr_) in enumerate([(-2.5, 12, 2.2), (1.8, 14, 2.8), (5.5, 11, 2.0), (-6, 13, 2.5)]):
        tob = cyl(f"_tree{k}", tr_, tr_ * 1.6, (tx, ty, 0.4), BB.plain(f"tree{k}", (0.05, 0.14 + 0.02 * k, 0.04),
                                                                       rough=0.9), 24)

    # world: sky
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    wo = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.92, 0.94, 0.95, 1)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.40, 0.58, 0.92, 1)
    mapr = nt.nodes.new("ShaderNodeMapRange")
    mapr.inputs["From Min"].default_value = -1.0
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mapr.inputs["Value"])
    nt.links.new(mapr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(bg.outputs[0], wo.inputs["Surface"])

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 9.0
    sun.angle = math.radians(0.6)
    sun.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    az, el = math.radians(-18), math.radians(50)
    pos = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    so.rotation_euler = (-pos).to_track_quat("-Z", "Y").to_euler()
    fill = bpy.data.lights.new("_room_fill", "AREA")
    fill.energy = 7.0
    fill.size = 1.6
    fill.color = (1.0, 0.92, 0.82)
    fo = bpy.data.objects.new("_room_fill", fill)
    sc.collection.objects.link(fo)
    fo.location = Vector((-0.5, -1.4, 0.9))
    fo.rotation_euler = (Vector((0, 0, 0.1)) - fo.location).to_track_quat("-Z", "Y").to_euler()

    cam = sc.camera
    tgt = Vector((0.0, -0.07, GAP + (ptop - GAP) * 0.42))
    cam.location = Vector((-0.12, -0.50, 0.27))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector((0, -0.002, (GAP + ptop) / 2)) - cam.location).length
    cam.data.dof.aperture_fstop = 4.0
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = -0.8
    sc.cycles.max_bounces = 10
    sc.cycles.transparent_max_bounces = 24
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)

    # straight-on view of the artwork against the window
    cam.data.dof.use_dof = False
    cam.location = Vector((0.0, -0.62, (GAP + ptop) / 2 + 0.01))
    cam.rotation_euler = (Vector((0.0, 0.0, (GAP + ptop) / 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50 * 0.62 / max(pw * 1.55, 0.05) * 0.036 / 0.036
    cam.data.lens = 36.0 * 0.62 / (pw * 1.45)
    sc.render.resolution_x, sc.render.resolution_y = 1200, 1200
    sc.render.filepath = os.path.join(out, f"{SLUG}_front.png")
    bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y = BB.RES
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    print("FRONT", sc.render.filepath, flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ====================================================================== generator side
import random  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_home as HM  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

MAT = "acrylic_clear_3_uv"
model.MATERIALS.setdefault(MAT, dict(
    t=3.0, label="Cast acrylic, clear 3 mm, UV colour printed CMYK on the back, NO white underbase (Pololu)",
    render="acrylic_clear", laser=True))
R.RATE_ALIAS.setdefault(MAT, "acrylic_clear_3")

# ------------------------------------------------------------------ sizes (mm)
W_MAX, H_MAX = 160.0, 145.0      # 6 per 305 x 508 sheet (3 x 2 cells of 166 x 151)
BAND = 16.0                      # lawn band with the family line
LEAD, BORDER = 2.0, 3.0          # printed leading; edge came
HOLE_D = 4.0
CAP = 6.1                        # family line cap height (>= 6 mm rule)
SHEET = (305.0, 508.0)
PER_SHEET = 6

# ------------------------------------------------------------------ palette (sRGB, chosen for CMYK-only on clear)
WALL = {"cream": (247, 222, 160), "white": (240, 236, 222), "yellow": (250, 208, 80), "blue": (128, 172, 222),
        "sage": (156, 192, 138), "grey": (172, 180, 192), "brick": (200, 92, 62), "tan": (226, 186, 132),
        "pink": (240, 168, 170), "teal": (96, 184, 182), "lavender": (186, 164, 220)}
ROOF = {"slate": (64, 92, 132), "charcoal": (72, 76, 90), "brown": (128, 78, 46), "red": (176, 58, 44),
        "green": (54, 112, 72), "black": (48, 48, 54), "teal": (34, 112, 120)}
DOOR = {"red": (204, 34, 40), "navy": (34, 56, 134), "black": (44, 42, 48), "green": (30, 122, 72),
        "yellow": (250, 186, 24), "teal": (16, 140, 150), "purple": (112, 56, 152), "wood": (150, 90, 44),
        "blue": (36, 108, 204), "orange": (238, 118, 26), "white": (236, 234, 226)}
GLOW = {"warm": [(255, 214, 104), (255, 190, 72)], "cool": [(160, 206, 240), (120, 180, 230)]}
LEAF = [(92, 164, 64), (60, 136, 56), (128, 186, 72)]
PINE = [(44, 120, 72), (28, 96, 60)]
TRUNK = [(128, 82, 44), (104, 64, 34)]
LAWN = [(104, 168, 66), (86, 150, 58)]
SUN = [(255, 200, 40), (252, 150, 30), (255, 222, 90)]
STONE = (196, 188, 174)
GARAGE_DOOR = [(226, 226, 230), (206, 208, 214)]
LEAD_RGB = (24, 22, 26)

# Art-glass palette (round 15 polish, 2026-10-31). The dicts above are KEPT unchanged because
# kit_our_house_portrait imports DOOR; the drawer now paints with these ART_* colours instead (same option keys).
# Pale, slightly grey "cathedral" tints for the big areas so light comes through, the house-style accents
# (ink navy, terracotta, sage, ochre) for the small ones. One focal warm note: the amber window glass.
ART_WALL = {"cream": (238, 226, 198), "white": (236, 234, 224), "yellow": (234, 212, 150), "blue": (184, 198, 206),
            "sage": (190, 200, 172), "grey": (200, 200, 194), "brick": (200, 136, 112), "tan": (224, 200, 162),
            "pink": (228, 200, 190), "teal": (170, 196, 190), "lavender": (200, 192, 208)}
ART_ROOF = {"slate": (92, 104, 120), "charcoal": (88, 88, 90), "brown": (126, 94, 68), "red": (156, 88, 68),
            "green": (102, 118, 92), "black": (66, 64, 66), "teal": (80, 110, 112)}
ART_DOOR = {"red": (172, 82, 64), "navy": (52, 64, 90), "black": (56, 54, 56), "green": (96, 118, 86),
            "yellow": (201, 154, 59), "teal": (70, 116, 118), "purple": (112, 90, 116), "wood": (146, 104, 68),
            "blue": (82, 104, 138), "orange": (196, 112, 78), "white": (232, 228, 216)}
ART_GLOW = {"warm": [(242, 208, 132), (230, 184, 100)], "cool": [(200, 216, 222), (176, 200, 210)]}
ART_LEAF = [(128, 144, 100), (106, 126, 86), (150, 160, 112), (92, 112, 80), (138, 150, 96)]
ART_PINE = [(88, 110, 86), (72, 96, 76)]
ART_TRUNK = [(122, 92, 66), (102, 76, 56)]
ART_LAWN = [(116, 132, 92), (104, 122, 84)]
ART_SUN = [(234, 196, 112), (222, 172, 88), (242, 214, 150)]
ART_STONE = (200, 192, 178)
ART_GARAGE = [(228, 224, 214), (214, 210, 200)]
ART_SILL = (244, 242, 236)
NAME_FONT = "engrave_sans"     # Josefin Sans SemiBold, tracked caps (geom.FONTS, open licence)
NAME_TRACK = 0.7               # mm letter-spacing on the family line
LEAD_FINE, LEAD_MAIN = 1.25, 2.1   # printed came widths: inside an element / between elements (edge = BORDER)

DEFAULT = dict(family="COOPER", year="2019", text="", stories="2", roof="cross_gable", gable_side="left",
               windows_up="3", windows_down="2", door="center", door_colour="red", wall_colour="cream",
               roof_colour="slate", shutters="navy", chimney="right", tree="right", tree_kind="round",
               garage="none", porch="yes", shrubs="yes", sun="left", glow="warm")
OPTIONS = dict(stories=("1", "2"), roof=("gable", "side_gable", "cross_gable", "hip", "gambrel", "shed"),
               gable_side=("left", "right"), door=("left", "center", "right"),
               door_colour=tuple(DOOR), wall_colour=tuple(WALL), roof_colour=tuple(ROOF),
               shutters=("none",) + tuple(DOOR), chimney=("none", "left", "right"),
               tree=("none", "left", "right"), tree_kind=("round", "pine"), garage=("none", "left", "right"),
               porch=("yes", "no"), shrubs=("yes", "no"), sun=("none", "left", "right"), glow=tuple(GLOW))


def options(**kw):
    o = dict(DEFAULT)
    for k, v in kw.items():
        if v is None or v == "":
            continue
        o[k] = str(v).strip().lower() if k not in ("family", "year", "text") else str(v).strip()
    for k, allowed in OPTIONS.items():
        if o[k] not in allowed:
            raise ValueError(f"{k}={o[k]!r}: choose one of {', '.join(allowed)}")
    for k, hi in (("windows_up", 5), ("windows_down", 4)):
        if not o[k].isdigit() or int(o[k]) > hi:
            raise ValueError(f"{k}={o[k]!r}: 0-{hi}")
    return o


def family_line(o):
    return (o["text"] or f"THE {o['family']} HOME — {o['year']}").upper()


# ------------------------------------------------------------------ geometry helpers
def shade(rgb, k):
    """k > 0 lighter, k < 0 darker (ink density)."""
    if k >= 0:
        return tuple(int(round(c + (255 - c) * k)) for c in rgb)
    return tuple(int(round(c * (1 + k))) for c in rgb)


def spline(pts, n=10):
    return Polygon(HM.catmull_rom(pts, n)).buffer(0)


def strips(poly, normal_deg, step, phase=0.0):
    """Cut poly into strips with parallel cut lines perpendicular to the direction normal_deg."""
    g = affinity.rotate(poly, -normal_deg, origin=(0, 0))
    x0, y0, x1, y1 = g.bounds
    out, x = [], x0 - phase
    while x < x1:
        piece = g.intersection(box(x, y0 - 1, x + step, y1 + 1))
        for p in G.polys(piece):
            if p.area > 0.5:
                out.append(affinity.rotate(p, normal_deg, origin=(0, 0)))
        x += step
    return out


def cut_by(poly, lines):
    """Split poly by a list of (thin) cut lines."""
    pieces = [poly]
    for ln in lines:
        knife = ln.buffer(0.01)
        nxt = []
        for p in pieces:
            nxt += [q for q in G.polys(p.difference(knife)) if q.area > 0.5]
        pieces = nxt
    return pieces


def top_y(g, x):
    seg = g.intersection(LineString([(x, -1e4), (x, 1e4)]))
    return None if seg.is_empty else seg.bounds[3]


# ------------------------------------------------------------------ the house drawer
class Scene:
    def __init__(self, seed=7):
        self.panes = []        # [geom, rgb] painter order (later on top)
        self.dots = []         # print-only details (door knobs)
        self.rng = random.Random(seed)
        self.roof = []         # roof geometries (for the hanging holes)
        self.chimney = None
        self.grp = 0           # element id: heavier came between elements, fine came inside one

    def group(self):
        self.grp += 1
        return self.grp

    def add(self, g, rgb):
        if g is not None and not g.is_empty:
            self.panes.append([g, rgb, self.grp])

    def addmany(self, pieces, cols, jitter=0.0):
        for i, p in enumerate(pieces):
            c = cols[i % len(cols)]
            if jitter:
                c = shade(c, self.rng.uniform(-jitter, jitter))
            self.add(p, c)


def window(S, x, y, w, h, o, shutters=True):
    cols = ART_GLOW[o["glow"]]
    g = box(x, y, x + w, y + h)
    q = [box(x, y, x + w / 2, y + h / 2), box(x + w / 2, y + h / 2, x + w, y + h),
         box(x + w / 2, y, x + w, y + h / 2), box(x, y + h / 2, x + w / 2, y + h)]
    S.group()
    S.add(box(x - 1.6, y - 2.6, x + w + 1.6, y + 0.2), ART_SILL)              # sill (near-clear glass)
    S.group()
    S.addmany(q, [cols[0], cols[0], cols[1], cols[1]], jitter=0.03)
    if shutters and o["shutters"] != "none":
        c = ART_DOOR[o["shutters"]]
        S.add(box(x - 6.2, y, x - 0.4, y + h), c)
        S.add(box(x + w + 0.4, y, x + w + 6.2, y + h), shade(c, -0.06))
    return g


def door(S, x, o, w=13.0, h=23.0, porch=True):
    c = ART_DOOR[o["door_colour"]]
    S.group()
    S.add(box(x - 3.5, -0.5, x + w + 3.5, 2.6), ART_STONE)                      # step
    y = 2.6
    S.group()
    S.add(box(x, y, x + w / 2, y + h), c)
    S.add(box(x + w / 2, y, x + w, y + h), shade(c, -0.10 if sum(c) > 200 else 0.12))
    S.group()
    S.add(box(x + 2.6, y + h - 8.0, x + w - 2.6, y + h - 2.6), ART_GLOW[o["glow"]][0])   # door lite
    S.dots.append((Point(x + w - 2.4, y + h * 0.42).buffer(1.05), LEAD_RGB))
    if porch:
        top = y + h + 1.5
        tri = Polygon([(x - 6.5, top), (x + w + 6.5, top), (x + w / 2, top + 9.0)])
        rc = ART_ROOF[o["roof_colour"]]
        S.group()
        S.add(tri.intersection(box(-1e3, -1e3, x + w / 2, 1e3)), rc)
        S.add(tri.intersection(box(x + w / 2, -1e3, 1e3, 1e3)), shade(rc, 0.12))
        S.roof.append(tri)


def gable_band(S, outer, base_y, thick, rc, wall_c, attic=True, o=None):
    """Front-facing gable: a roof band of `thick` round the slopes, wall-coloured gable inside."""
    # extend the slopes below the eave line, offset inward, clip at the eave: band of even width
    cs = list(outer.exterior.coords)[:-1]
    ylo = min(c[1] for c in cs)
    ext = []
    for i, v in enumerate(cs):
        if abs(v[1] - ylo) < 1e-6:
            u = next(cs[j % len(cs)] for j in (i - 1, i + 1) if abs(cs[j % len(cs)][1] - ylo) > 1e-6)
            k = 3 * thick / (u[1] - v[1])
            ext.append((v[0] + (v[0] - u[0]) * k, v[1] + (v[1] - u[1]) * k))
        else:
            ext.append(v)
    inner = Polygon(ext).buffer(-thick, join_style="mitre").intersection(box(-1e3, base_y, 1e3, 1e3))
    if inner.is_empty:
        return
    band = outer.difference(inner)
    apex_x = max(outer.exterior.coords, key=lambda c: c[1])[0]
    S.group()
    for side, sgn in ((box(-1e3, -1e3, apex_x, 1e3), 1), (box(apex_x, -1e3, 1e3, 1e3), -1)):
        part = band.intersection(side)
        for p in G.polys(part):
            # a few long barge pieces along the slope (real came work), not a row of tiles
            pts = list(p.exterior.coords)
            lo = min(pts, key=lambda c: c[1])
            hi = max(pts, key=lambda c: c[1])
            ang = math.degrees(math.atan2(hi[1] - lo[1], hi[0] - lo[0]))
            S.addmany(strips(p, ang, 19.0, phase=3.0), [rc, shade(rc, 0.10), shade(rc, -0.06)], jitter=0.03)
    S.roof.append(outer)
    S.group()
    wall_pieces = cut_by(inner, [LineString([(apex_x, base_y), (apex_x, 1e3)])])
    S.addmany(wall_pieces, [wall_c, shade(wall_c, -0.05)])
    if attic:
        ib = inner.bounds
        cy = base_y + (ib[3] - base_y) * 0.38
        r = min(5.0, (ib[3] - base_y) * 0.25)
        if r >= 3.2:
            c = Point(apex_x, cy).buffer(r, 48)
            cols = ART_GLOW[o["glow"]]
            S.group()
            S.addmany([c.intersection(box(apex_x - 9 + 9 * i, cy - 9 + 9 * j, apex_x + 9 * i, cy + 9 * j))
                       for i in (0, 1) for j in (0, 1)], [cols[0], cols[1], cols[1], cols[0]])


def slope_roof(S, x0, x1, y, rh, end, rc, rows=6.6, tile=15.0):
    """Side gable / hip seen from the front: two or three long courses, each cut into a few staggered sheets
    (glass is cut in big pieces; a tile-per-piece roof reads as clip art)."""
    O = 5.0
    poly = Polygon([(x0 - O, y - 1), (x1 + O, y - 1), (x1 + O - end, y + rh), (x0 - O + end, y + rh)])
    n = max(2, int(round(rh / 11.0)))
    rowsg = strips(poly, 90, (rh + 1.01) / n)
    S.group()
    for i, rw in enumerate(rowsg):
        S.addmany(strips(rw, 0, 30.0, phase=(i % 2) * 15.0 + 6.0), [rc, shade(rc, 0.10), shade(rc, -0.06)],
                  jitter=0.04)
    S.roof.append(poly)
    return poly


def chimney(S, x, roofg, rc_wall):
    ty = top_y(roofg, x)
    if ty is None:
        return
    base = ty - 10
    top = ty + 9.0
    brick = (178, 112, 90)                       # terracotta glass
    body = box(x - 6, base, x + 6, top)
    S.group()
    S.addmany(cut_by(body, [LineString([(x - 7, top - 7.5), (x + 7, top - 6.0)])]), [brick, shade(brick, -0.08)])
    S.group()
    S.add(box(x - 7.8, top - 0.2, x + 7.8, top + 3.6), (96, 92, 94))
    S.chimney = box(x - 7.8, base, x + 7.8, top + 3.6)


def _two_colour(pieces, cols, rng, lift=None):
    """Give each glass piece a colour that differs from every piece it touches (greedy), as a glazier
    would; lift(piece) returns a small lightening for the sunlit side."""
    out = []
    for p in pieces:
        near = {c for q, c in out if q.distance(p) < 0.6}
        options_ = [c for c in cols if c not in near] or list(cols)
        c = rng.choice(options_)
        out.append((p, c))
    return [(p, shade(c, lift(p)) if lift else c) for p, c in out]


def tree_round(S, cx, h):
    """Leaded-glass tree: a softly irregular crown cut into irregular leaf pieces (Voronoi cells, like a
    glazier's cut-line drawing) in muted greens, lighter on the sunlit upper left; a tapering trunk whose
    two limbs run up into the crown."""
    from shapely.geometry import MultiPoint
    from shapely.ops import voronoi_diagram
    rng = random.Random(23)
    R_ = h * 0.33
    cy = h - R_ * 1.02
    pts = []
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n + 0.25
        rr = R_ * (1 + 0.07 * math.sin(3 * a + 0.6) + 0.04 * math.sin(5 * a + 1.3))
        pts.append((cx + math.cos(a) * rr * 1.05, cy + math.sin(a) * rr * 0.94))
    canopy = spline(pts, 8)
    # trunk + limbs (drawn first; the crown covers the limb tops)
    tw = max(5.2, h * 0.07)
    trunk = Polygon([(cx - tw * 1.35, 0.0), (cx - tw * 0.62, h * 0.10), (cx - tw * 0.55, cy - R_ * 0.55),
                     (cx - R_ * 0.48, cy - R_ * 0.05), (cx - R_ * 0.36, cy + R_ * 0.02),
                     (cx - tw * 0.1, cy - R_ * 0.38), (cx + R_ * 0.30, cy + R_ * 0.10),
                     (cx + R_ * 0.40, cy + R_ * 0.02), (cx + tw * 0.55, cy - R_ * 0.55),
                     (cx + tw * 0.62, h * 0.10), (cx + tw * 1.35, 0.0)]).buffer(0)
    trunk = trunk.union(box(cx - tw * 1.35, -1.0, cx + tw * 1.35, 0.6))
    S.group()
    S.addmany(cut_by(trunk, [LineString([(cx + 0.3, -5), (cx - 0.2, cy - R_ * 0.3)])]), ART_TRUNK)
    # seed points with a minimum spacing -> pieces of a cuttable size
    seeds, tries = [], 0
    bx0, by0, bx1, by1 = canopy.bounds
    inside = canopy.buffer(-R_ * 0.12)
    while len(seeds) < 15 and tries < 4000:
        tries += 1
        p = (rng.uniform(bx0, bx1), rng.uniform(by0, by1))
        if inside.contains(Point(p)) and all(math.dist(p, q) > R_ * 0.42 for q in seeds):
            seeds.append(p)
    cells = voronoi_diagram(MultiPoint(seeds), envelope=canopy.envelope.buffer(10))
    pieces = [q for c in cells.geoms for q in G.polys(c.intersection(canopy)) if q.area > 2.0]
    pieces.sort(key=lambda q: (-q.centroid.y, q.centroid.x))

    def lift(p):
        dx, dy = (p.centroid.x - cx) / R_, (p.centroid.y - cy) / R_
        return 0.10 * max(-1.0, min(1.0, (dy - dx) * 0.6))

    S.group()
    for p, c in _two_colour(pieces, ART_LEAF, rng, lift):
        S.add(p, c)
    return canopy.union(trunk)


def tree_pine(S, cx, h):
    tw = max(5.0, h * 0.06)
    S.group()
    S.add(box(cx - tw / 2, -1.0, cx + tw / 2, h * 0.2), ART_TRUNK[0])
    tiers = [(h * 0.12, h * 0.55, h * 0.36), (h * 0.36, h * 0.78, h * 0.29), (h * 0.58, h * 1.0, h * 0.21)]
    for y0, y1, hw in tiers:
        pts = [(cx, y1), (cx + hw * 0.55, y0 + (y1 - y0) * 0.45), (cx + hw * 0.45, y0 + (y1 - y0) * 0.42),
               (cx + hw, y0 + 1.5), (cx + hw * 0.5, y0 - 1.2), (cx, y0 + 0.8), (cx - hw * 0.5, y0 - 1.2),
               (cx - hw, y0 + 1.5), (cx - hw * 0.45, y0 + (y1 - y0) * 0.42),
               (cx - hw * 0.55, y0 + (y1 - y0) * 0.45)]
        tier = Polygon(pts).buffer(0.8, join_style="round").buffer(-0.8)
        S.group()
        S.addmany(cut_by(tier, [LineString([(cx, y0 - 5), (cx, y1 + 5)])]), ART_PINE)


def shrub(S, cx, w, h):
    pts = [(cx - w / 2, 0.0), (cx - w * 0.52, h * 0.45), (cx - w * 0.3, h * 0.92), (cx - w * 0.05, h * 0.78),
           (cx + w * 0.15, h * 1.0), (cx + w * 0.42, h * 0.75), (cx + w * 0.52, h * 0.3), (cx + w / 2, 0.0)]
    g = spline(pts, 8).union(box(cx - w / 2, -1.0, cx + w / 2, 0.5))
    S.group()
    S.addmany(cut_by(g, [LineString([(cx - w * 0.1, -2), (cx + w * 0.12, h * 1.2)])]), [ART_LEAF[1], ART_LEAF[4]])


def sun(S, cx, cy, r):
    """A plain amber roundel (no clip-art rays): a jewel centre in a ring of eight segments, the way a
    glazier leads a sun into a window."""
    S.group()
    outer = Point(cx, cy).buffer(r * 1.12, 96)
    inner = Point(cx, cy).buffer(r * 0.6, 96)
    cuts = [LineString([(cx, cy), (cx + math.cos(math.radians(a)) * r * 3, cy + math.sin(math.radians(a)) * r * 3)])
            for a in range(22, 360, 45)]
    S.addmany(cut_by(outer.difference(inner), cuts), [ART_SUN[1], ART_SUN[0]])
    S.group()
    S.add(inner, ART_SUN[2])
    return outer


def house_scene(o):
    """Natural-size scene (mm before fitting), ground at y = 0. Returns Scene."""
    S = Scene()
    two = o["stories"] == "2"
    nu, nd = int(o["windows_up"]), int(o["windows_down"])
    WW, WH, DW, GAP, SIDE = 12.0, 16.0, 13.0, 9.0, 9.0
    if o["shutters"] != "none":
        GAP, SIDE = 18.0, 14.0
    items = ["w"] * nd
    pos = {"left": 0, "right": len(items), "center": (len(items) + 1) // 2}[o["door"]]
    items.insert(pos, "d")
    widths = [DW if it == "d" else WW for it in items]
    row_w = sum(widths) + GAP * (len(items) - 1) + 2 * SIDE
    up_w = (nu * WW + (nu - 1) * GAP + 2 * SIDE) if (two and nu) else 0
    BW = max(row_w, up_w, 62.0)
    HW = 64.0 if two else 35.0
    wall_c, rc = ART_WALL[o["wall_colour"]], ART_ROOF[o["roof_colour"]]

    # --- garage wing (behind the main body)
    gx = None
    if o["garage"] != "none":
        GW, GH = 46.0, 29.0
        gx = BW - 1 if o["garage"] == "right" else -GW + 1
        body = box(gx, 0, gx + GW, GH)
        S.group()
        S.add(body, shade(wall_c, -0.04))
        slope_roof(S, gx + 2, gx + GW - 2, GH, 11.0, 6.0, rc, rows=5.6)
        dx = gx + 7
        gd = box(dx, 0, dx + GW - 14, 20.0)
        S.group()
        S.addmany(strips(gd, 90, 6.8), ART_GARAGE)
    roof_top = HW

    # --- sun and chimney sit behind the roof: draw first
    if o["roof"] in ("gable", "gambrel"):
        O, pitch = 5.0, math.radians(38 if o["roof"] == "gable" else 30)
        RH = (BW / 2 + O) * math.tan(pitch) * (1.25 if o["roof"] == "gambrel" else 1.0)
    elif o["roof"] == "shed":
        RH = max(18.0, BW * 0.26)
    elif o["roof"] == "hip":
        RH = min(26.0, max(16.0, BW * (0.22 if two else 0.18)))
    else:
        RH = min(34.0, max(22.0 if two else 16.0, BW * (0.30 if two else 0.2)))
    roof_top = HW + RH
    sun_g = None
    if o["sun"] != "none":
        sx = -3.0 if o["sun"] == "left" else BW + 3.0
        if gx is not None and ((o["sun"] == "left") == (gx < 0)):
            sx = gx + (-2.0 if gx < 0 else 46.0 + 2.0)
        sy = HW + RH * 0.55 if o["roof"] in ("gable", "gambrel") else HW + RH * 0.75
        sun_g = sun(S, sx, sy, 10.5)
    # --- main roof first pass to know where the chimney sits
    if o["roof"] in ("side_gable", "cross_gable", "hip"):
        end = RH * (0.3 if o["roof"] != "hip" else 1.0)
        tmp = Polygon([(-5, HW - 1), (BW + 5, HW - 1), (BW + 5 - end, HW + RH), (-5 + end, HW + RH)])
    elif o["roof"] == "shed":
        tmp = Polygon([(-5, HW - 1), (BW + 5, HW - 1), (BW + 5, HW + RH), (-5, HW + 8)])
    elif o["roof"] == "gable":
        tmp = Polygon([(-5, HW - 1), (BW + 5, HW - 1), (BW / 2, HW + RH)])
    else:
        tmp = Polygon([(-5, HW - 1), (-5 + BW * 0.12, HW + RH * 0.55), (BW / 2, HW + RH),
                       (BW + 5 - BW * 0.12, HW + RH * 0.55), (BW + 5, HW - 1)])
    if o["chimney"] != "none":
        cxm = BW * (0.22 if o["chimney"] == "left" else 0.78)
        if o["roof"] == "cross_gable":
            gl = o["gable_side"]
            if (gl == "left" and o["chimney"] == "left") or (gl == "right" and o["chimney"] == "right"):
                cxm = BW * (0.78 if gl == "left" else 0.22)
        chimney(S, cxm, tmp, wall_c)

    # --- walls: glass pieces with a belt course between storeys
    walls = box(0, 0, BW, HW)
    # cut lines run plumb through the gaps between the ground-floor openings (where a glazier would cut)
    k = len(items)
    sp = (BW - 2 * SIDE - sum(widths)) / max(k - 1, 1)
    xs, x = [], SIDE
    for w in widths[:-1]:
        xs.append(x + w + sp / 2)
        x += w + sp
    if not xs:
        xs = [BW * 0.5]
    cuts = [LineString([(xc, -1), (xc, HW + RH + 1)]) for xc in xs]
    if two:
        cuts.append(LineString([(-1, 31.0), (BW + 1, 31.0)]))
    if o["roof"] == "shed":
        walls = Polygon([(0, 0), (BW, 0), (BW, HW + RH - 8), (0, HW + 1)])
    S.group()
    S.addmany(cut_by(walls, cuts), [wall_c, shade(wall_c, -0.04), shade(wall_c, 0.05)], jitter=0.02)

    # --- roof
    if o["roof"] in ("side_gable", "hip"):
        slope_roof(S, 0, BW, HW, RH, RH * (0.3 if o["roof"] == "side_gable" else 1.0), rc)
    elif o["roof"] == "cross_gable":
        slope_roof(S, 0, BW, HW, RH, RH * 0.3, rc)
        bw = BW * 0.5
        bx0 = 0.0 if o["gable_side"] == "left" else BW - bw
        O = 4.0
        grh = (bw / 2 + O) * math.tan(math.radians(46))
        outer = Polygon([(bx0 - O, HW - 1), (bx0 + bw + O, HW - 1), (bx0 + bw / 2, HW - 1 + grh)])
        gable_band(S, outer, HW - 1, 6.5, rc, wall_c, o=o)
        roof_top = max(roof_top, HW - 1 + grh)
    elif o["roof"] in ("gable", "gambrel"):
        gable_band(S, tmp, HW - 1, 8.0, rc, wall_c, o=o)
    elif o["roof"] == "shed":
        band = Polygon([(-5, HW - 2), (BW + 5, HW + RH - 9), (BW + 5, HW + RH), (-5, HW + 8)])
        ang = math.degrees(math.atan2(RH - 9 - 6, BW + 10))
        S.group()
        S.addmany(strips(band, ang, 24.0), [rc, shade(rc, 0.10), shade(rc, -0.06)])
        S.roof.append(band)
        # clerestory strip under the high side
        cl = Polygon([(BW * 0.45, HW + 1 + (RH - 9) * 0.45), (BW - 4, HW + RH - 12.5), (BW - 4, HW + RH - 18.5),
                      (BW * 0.45, HW - 5 + (RH - 9) * 0.45)])
        S.group()
        S.addmany(strips(cl, 0, 10.0), ART_GLOW[o["glow"]])

    # --- windows and door
    if two and nu:
        sp = (BW - 2 * SIDE - nu * WW) / max(nu - 1, 1)
        for i in range(nu):
            x = SIDE + i * (WW + sp) if nu > 1 else BW / 2 - WW / 2
            window(S, x, 39.0, WW, WH, o)
    k = len(items)
    sp = (BW - 2 * SIDE - sum(widths)) / max(k - 1, 1)
    x = SIDE if k > 1 else BW / 2 - widths[0] / 2
    door_x = None
    for it, w in zip(items, widths):
        if it == "d":
            door_x = x
            door(S, x, o, porch=o["porch"] == "yes")
        else:
            window(S, x, 9.0, WW, WH, o)
        x += w + sp
    if o["shrubs"] == "yes":
        shrub(S, 3.0, 17.0, 9.5)
        shrub(S, BW - 3.0, 17.0, 9.5)
    # --- tree in front of the house edge
    if o["tree"] != "none":
        th = min(max(roof_top * 0.86, 58.0), 92.0)
        edge_l = min(0.0, gx if gx is not None else 0.0)
        edge_r = max(BW, gx + 46.0 if gx is not None else BW)
        tx = edge_r + th * 0.25 if o["tree"] == "right" else edge_l - th * 0.25
        if o["tree_kind"] == "pine":
            tree_pine(S, tx, th)
        else:
            tree_round(S, tx, th)
    S.door_x = door_x
    return S


# ------------------------------------------------------------------ fit, outline, leading, holes
def name_set(line):
    """Typeset the family line: a spaced middle dot instead of the long dash (reads better tracked out)."""
    return " · ".join(p.strip() for p in line.replace("—", "|").replace(" - ", "|").split("|"))


def _name_geom(line, cap, x, y):
    return G.text(line, NAME_FONT, cap, x, y, "center", tracking=NAME_TRACK)


def compose(o):
    S = house_scene(o)
    allg = unary_union([p[0] for p in S.panes])
    x0, y0, x1, y1 = allg.bounds
    s = min((W_MAX - 2) / (x1 - x0), (H_MAX - BAND) / (y1 - y0), 1.25)

    def fit(g):
        g = affinity.translate(g, -x0, -y0)
        return affinity.scale(g, s, s, origin=(0, 0))

    for p in S.panes:
        p[0] = fit(p[0])
    S.dots = [(fit(g), c) for g, c in S.dots]
    S.roof = [fit(g) for g in S.roof]
    S.chimney = fit(S.chimney) if S.chimney is not None else None
    hw = (x1 - x0) * s
    # lawn band with the family line (mm)
    for p in S.panes:
        p[0] = affinity.translate(p[0], 1.0, BAND)
    S.dots = [(affinity.translate(g, 1.0, BAND), c) for g, c in S.dots]
    S.roof = [affinity.translate(g, 1.0, BAND) for g in S.roof]
    if S.chimney is not None:
        S.chimney = affinity.translate(S.chimney, 1.0, BAND)
    W = hw + 2.0
    band = G.rrect(W, BAND + 2.0, 5.0, 0, 0)
    band = band.difference(box(-1, BAND + 0.6, W + 1, BAND + 9))
    line = name_set(family_line(o))
    tw = _name_geom(line, CAP, 0, 0).bounds
    tw = tw[2] - tw[0]
    cap = CAP if tw <= W - 18 else CAP * (W - 18) / tw
    txt = _name_geom(line, cap, W / 2, BAND / 2 - cap / 2 - 0.2)
    tw = txt.bounds[2] - txt.bounds[0]
    xa, xb = W / 2 - tw / 2 - 4.5, W / 2 + tw / 2 + 4.5
    cuts = []
    if xa > 9:
        cuts.append(LineString([(xa + 2, -1), (xa - 2, BAND + 2)]))
    if W - xb > 9:
        cuts.append(LineString([(xb - 2, -1), (xb + 2, BAND + 2)]))
    S.grp += 1
    S.panes = [[p, ART_LAWN[i % 2], S.grp] for i, p in enumerate(cut_by(band, cuts))] + S.panes
    S.text, S.cap, S.W = txt, cap, W
    return S


def finalize(S):
    """Painter's order -> disjoint panes; outline; leading; hanging holes."""
    covered, final, groups = Polygon(), [], []
    for g, c, grp in reversed(S.panes):
        vis = g.difference(covered)
        covered = covered.union(g)
        vis = unary_union([q for q in G.polys(vis) if q.area > 0.8])
        if not vis.is_empty:
            final.append((vis, c))
            groups.append(grp)
    final.reverse()
    groups.reverse()
    U = unary_union([g for g, _ in final])
    cut = U.buffer(2.6, join_style="round", quad_segs=10).buffer(-2.0, join_style="round", quad_segs=10)
    cut = max(G.polys(cut), key=lambda q: q.area)
    cut = Polygon(cut.exterior).simplify(0.05)
    # hanging holes: symmetric about the centre of mass, inside the roof
    roof = unary_union(S.roof)
    cx = cut.centroid.x
    rx0, _, rx1, _ = roof.bounds
    holes = []
    for d in (0.30, 0.26, 0.22, 0.18, 0.14, 0.34, 0.38):
        dx = (rx1 - rx0) * d
        hs = []
        for x in (cx - dx, cx + dx):
            ty = top_y(roof, x)
            if ty is None:
                break
            for drop in (6.5, 7.5, 8.5, 9.5, 11.0):
                h = Point(x, ty - drop).buffer(HOLE_D / 2, 48)
                if (h.buffer(2.4).within(cut) and (S.chimney is None or not h.buffer(1.0).intersects(S.chimney))):
                    hs.append(h)
                    break
            else:
                break
        if len(hs) == 2:
            holes = hs
            break
    if not holes:
        raise ValueError("no room for the hanging holes")
    shape = Polygon(cut.exterior, [h.exterior.coords for h in holes])
    # varied came weights, like real leaded glass: fine lines inside one element (window muntins, leaf
    # pieces), heavier lines between elements, the heaviest round the edge
    fine = unary_union([g.boundary for g, _ in final]).buffer(LEAD_FINE / 2, quad_segs=6)
    by_grp = {}
    for (g, _), grp in zip(final, groups):
        by_grp.setdefault(grp, []).append(g)
    main = unary_union([unary_union(v).buffer(0.05).buffer(-0.05).boundary for v in by_grp.values()])
    lead = unary_union([fine, main.buffer(LEAD_MAIN / 2, quad_segs=6)])
    lead = unary_union([lead, cut.difference(cut.buffer(-BORDER)),
                        unary_union([h.buffer(HOLE_D / 2 + 1.7).difference(h) for h in holes])])
    lead = lead.intersection(shape)
    engrave = S.text.buffer(0.25).intersection(shape.buffer(-1.0))
    knock = S.text.buffer(0.55)
    return dict(final=final, cut=cut, shape=shape, holes=holes, lead=lead, engrave=engrave, knock=knock,
                dots=S.dots, text=S.text, cap=S.cap)


# ------------------------------------------------------------------ painting (translucent CMYK on clear)
def _raster(g, x0, y1, px, H, W):
    m = np.zeros((H, W), bool)
    for p in G.polys(g):
        bx0, by0, bx1, by1 = p.bounds
        c0, c1 = max(0, int((bx0 - x0) * px) - 1), min(W, int((bx1 - x0) * px) + 2)
        r0, r1 = max(0, int((y1 - by1) * px) - 1), min(H, int((y1 - by0) * px) + 2)
        if c1 <= c0 or r1 <= r0:
            continue
        im = Image.new("L", (c1 - c0, r1 - r0), 0)
        d = ImageDraw.Draw(im)

        def f(cs):
            return [((x - x0) * px - c0, (y1 - y) * px - r0) for x, y in cs]
        d.polygon(f(p.exterior.coords), fill=255)
        for r in p.interiors:
            d.polygon(f(r.coords), fill=0)
        m[r0:r1, c0:c1] |= np.asarray(im) > 127
    return m


def _noise(H, W, px, cw, ch, seed):
    rng = np.random.default_rng(seed)
    gh, gw = max(2, int(H / (ch * px)) + 3), max(2, int(W / (cw * px)) + 3)
    a = (rng.random((gh, gw)) * 255).astype(np.uint8)
    im = Image.fromarray(a).resize((W, H), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def _streaks(H, W, px, ang, seed):
    """Directional streak noise (long thin cells) rotated to `ang` degrees."""
    Dg = int(math.hypot(W, H)) + 4
    big = _noise(Dg, Dg, px, 1.6, 15, seed)
    im = Image.fromarray(big, "F").rotate(ang - 90, resample=Image.BILINEAR)
    l, t = (Dg - W) // 2, (Dg - H) // 2
    return np.asarray(im.crop((l, t, l + W, t + H)), np.float32)


def paint(D, px, path, mirror=False):
    x0, y0, x1, y1 = D["shape"].bounds
    W, H = int(round((x1 - x0) * px)) + 1, int(round((y1 - y0) * px)) + 1
    img = np.full((H, W, 3), 255.0, np.float32)
    # Cathedral-glass texture, per piece (as real sheet glass): soft density blotches, a fine hammered
    # ripple, streaks whose direction changes from piece to piece (each piece was cut from the sheet at
    # its own angle), a few seed bubbles, and the ink a little denser where it meets the came.
    blot = _noise(H, W, px, 9, 9, 3)
    hammer = _noise(H, W, px, 1.2, 1.2, 7)
    streaks = [_streaks(H, W, px, ang, 5 + i) for i, ang in enumerate((90, 62, 118, 28))]
    leadm = _raster(D["lead"], x0, y1, px, H, W)
    near = Image.fromarray((leadm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1.0, 0.9 * px)))
    near = np.asarray(near, np.float32) / 255.0
    rng = random.Random(11)
    bub = np.zeros((H, W), np.float32)
    bim = Image.fromarray(bub, "F")
    bd = ImageDraw.Draw(bim)
    for _ in range(int((x1 - x0) * (y1 - y0) * 0.004)):
        bx, by, br = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.10, 0.22) * px
        bd.ellipse([bx - br, by - br, bx + br, by + br], fill=1.0)
    bub = np.asarray(bim, np.float32)
    for g, c in D["final"]:
        m = _raster(g, x0, y1, px, H, W)
        if not m.any():
            continue
        st = streaks[rng.randrange(len(streaks))]
        n = 0.35 * blot[m] + 0.40 * st[m] + 0.25 * hammer[m]
        dens = (1.0 + 0.55 * (n - 0.5)) * rng.uniform(0.92, 1.06) + 0.22 * near[m] - 0.22 * bub[m]
        ink = 255.0 - np.array(c, np.float32)
        img[m] = np.clip(255.0 - ink[None, :] * dens[:, None], 0, 255)
    for g, c in D["dots"]:
        img[_raster(g, x0, y1, px, H, W)] = c
    img[leadm] = LEAD_RGB
    img[_raster(D["knock"], x0, y1, px, H, W)] = 255.0
    img[~_raster(D["shape"], x0, y1, px, H, W)] = 255.0
    im = Image.fromarray(img.astype(np.uint8), "RGB")
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, dpi=(px * 25.4, px * 25.4))
    return im


def write_prints(D, write_tex=True):
    if write_tex:
        tex = os.path.join(R.ROOT if hasattr(R, "ROOT") else os.path.join(HERE, "..", ".."), "05_3D_Models", SLUG,
                           "uv", f"{PANEL}.png")
        tex = os.path.abspath(tex)
        paint(D, 8.0, tex)
        meta_p = os.path.join(os.path.dirname(tex), "post.json")
        json.dump({"uv": {PANEL: {"file": f"{PANEL}.png", "bounds": list(D["shape"].bounds), "trans": 1.0}},
                   "tints": {}}, open(meta_p, "w", encoding="utf-8"), indent=1)
    prod = os.path.join(R.PROD_DIR, SLUG, "uv_print")
    paint(D, 600 / 25.4, os.path.join(prod, f"{PANEL}_print_BACK-MIRRORED_600dpi.png"), mirror=True)
    paint(D, 150 / 25.4, os.path.join(prod, f"{PANEL}_proof_front-view_150dpi.png"))


# ------------------------------------------------------------------ cost
UV_SETUP, UV_SQFT = costing.UV_SETUP, costing.UV_SQFT
HW_SUCTION = 0.45     # ESTIMATE: clear 45 mm suction cup with hook, bulk 100-pack
HW_CORD = 0.12        # ESTIMATE: 60 cm waxed cotton cord
BOX = 3.0             # ESTIMATE: rigid flat mailer + backing card + printed care card
PRICE = 49.0


def print_sqft(shape):
    return shape.area / 92903.04


def uv_cost(shape):
    return print_sqft(shape) * UV_SQFT + UV_SETUP / PER_SHEET


TOUCH = [
    ("Collect the week's orders (house options + family line) into the CSV; check each proof PNG against the "
     "customer's house photo", "Andrew", "~3 min per order. An order form with the options and a live preview "
     "would write the CSV and remove this step"),
    ("Run `python kit_house_suncatcher.py --csv orders.csv`: 6 houses per nested 305 x 508 sheet (cut DXF/SVG + "
     "one mirrored 600 dpi print layout per sheet)", "Andrew", "Seconds; no hand drawing"),
    ("Engrave the family lines (back, mirrored), UV print the sheet on the BACK, CMYK only, no white, then cut",
     "Pololu", "One $50 layout per 6 orders; leave the masking film on the front"),
    ("Bag each panel with a suction cup, cord and care card; ship flat", "Pololu",
     "Suction cups + cord drop-shipped to Pololu in bulk"),
    ("Thread the cord, stick the cup on the window", "Customer", "1 minute, no tools"),
]

NOTES_HEAD = """Round 15 kit #193, built from the WRITTEN concept (no concept image). No Codex: every shape is hand-drawn here as shapely geometry (Catmull-Rom spline canopy, sun, shrubs and pine tiers; boxes and polygons for the architecture), and the family line is set in `geom.FONTS["engrave_sans"]` (Josefin Sans SemiBold, open licence), tracked caps.

**Polish pass (2026-10-31).** Art-glass palette (pale cathedral tints for walls, muted slate/ink roofs, sage leaf greens, one amber accent in the windows) replaces the saturated primaries; three came weights (1.25 mm inside an element, 2.1 mm between elements, 3 mm edge) instead of one even line; per-piece cathedral texture (blotch + hammered ripple + streaks at a per-piece angle + seed bubbles + denser ink at the came); the spiky clip-art sun is now a leaded amber roundel; the cartoon cloud tree is a glazier-style crown of irregular leaf pieces; roof/gable/chimney are cut in a few large sheets instead of tile-per-piece.

**What it is.** One 3 mm clear cast-acrylic panel cut to the outline of the family's house (with its tree, sun and a lawn band), UV printed as stained glass: flat translucent colour pieces, each with a printed glass mottle, outlined by 2 mm black "leading" (3 mm round the edge, like a lead came). The family line is frost-engraved on the back, knocked out of the green lawn band. Two 4 mm hanging holes in the roof (ringed in printed solder-black) take one cord that runs to a suction-cup hook, so the house self-levels. Sun through it throws coloured light on the sill.

**Parametric house drawer.** `house_scene()` builds the house from options: stories 1/2, roof gable / side gable / cross gable / hip / gambrel / shed (modern), 0-5 upper and 0-4 ground-floor windows, door left/centre/right and its colour, wall and roof colours, shutters, chimney left/right, tree (round or pine) left/right, attached garage left/right, porch pediment, shrubs, sun left/right, warm or cool window glass. Everything is fitted into a 160 x 145 mm box so SIX orders always share one 305 x 508 mm sheet and one $50 print layout. It is an approximation from options, not a portrait: an unusual house (turret, wrap-around porch, dormers) is only approximated.

**Translucent print without a white underlayer - HONEST STATUS: UNVERIFIED.** Pololu's published UV-print page (pololu.com/docs/0J24/2, read 2026-10-24) gives only the $50 setup, ~$15/sq ft at 600 dpi and a 24 x 16.5 in bed. It says nothing about white ink, printing CMYK with NO white underbase, extra density passes, or printing on the back face mirrored. Technically a CMYK(+W) UV flatbed does this simply by leaving the white channel off, and the result is translucent like cathedral glass (that is the whole effect; the diwali-lantern kit relies on the same assumption). The risks: (1) one CMYK pass on clear is fairly PALE against the light, so ask for 2 passes on the colour and 3 on the black leading (and quote it); (2) if their RIP adds white automatically, the panel turns opaque and the suncatcher fails; (3) UV ink in direct sun can fade over a few years (yellows/magentas first) - window glass blocks most UV-B, but say "keep out of harsh direct sun for longest life" on the care card. **Order one test sheet (6 houses, ~$65 with the setup) before listing**, and ask Pololu these three questions in writing.

**Print face.** CMYK on the BACK, mirrored (file `uv_print/suncatcher_panel_print_BACK-MIRRORED_600dpi.png`; white = no ink): the room sees glossy acrylic with the colour 3 mm behind it, like real glass, and the ink faces the window where nobody touches it. The engraving (also back, mirrored) is done BEFORE printing; its letters are left un-inked.

**Vendor split.** All Pololu: clear 3 mm acrylic cut, engrave and UV print, one vendor, one parcel. No Ponoko parts (no coloured acrylic is needed: the print carries all the colour). Suction cups and cord are drop-shipped to Pololu in bulk by a hardware supplier."""


def build(o, write=True):
    S = compose(o)
    D = finalize(S)
    if write:
        write_prints(D)
    return S, D


@product
def house_suncatcher(**kw):
    o = options(**kw)
    S, D = build(o)
    shape = D["shape"]
    x0, y0, x1, y1 = shape.bounds
    W, H = x1 - x0, y1 - y0
    t = model.MATERIALS[MAT]["t"]
    panel = Part(PANEL, MAT, shape, engrave=D["engrave"], engrave_face="bottom",
                 poses=[Pose((-W / 2 - x0, 0.0, -y0), (90, 0, 0))],
                 note="Clear 3 mm acrylic. 1) Engrave the family line on the BACK (file mirrored). 2) UV print the "
                      "BACK, CMYK only, NO white underbase, 2 passes colour / 3 passes black; file "
                      "uv_print/suncatcher_panel_print_BACK-MIRRORED_600dpi.png (white = no ink). 3) Cut. Leave the "
                      "front masking film on.")
    # hanging hardware: suction cup on the glass, stem, one cord through both holes
    hx = (D["holes"][0].centroid.x + D["holes"][1].centroid.x) / 2 - W / 2 - x0
    hz = (y1 - y0) + 42.0
    comps = [Component("suction_cup_45mm", "cyl", (22.0, 3.0), "acrylic_frost",
                       [Pose((hx, GLASS_Y - 3.0, hz), (-90, 0, 0))]),
             Component("suction_cup_hook", "cyl", (2.4, GLASS_Y - 3.0 + t / 2 + 2.0), "acrylic_frost",
                       [Pose((hx, -t / 2 - 2.0, hz), (-90, 0, 0))])]
    for i, h in enumerate(D["holes"]):
        ax, az = h.centroid.x - W / 2 - x0, h.centroid.y - y0
        dx, dz = hx - ax, hz - az
        L = math.hypot(dx, dz)
        comps.append(Component(f"cord_{i + 1}", "cyl", (0.75, L), "paper",
                               [Pose((ax, -t / 2, az), (0, math.degrees(math.atan2(dx, dz)), 0))]))
    line = family_line(o)
    summary = (f"House suncatcher \"{line}\", {W:.0f} x {H:.0f} x {t:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): "
               f"the family's own house drawn as stained glass from options ({o['stories']}-storey, "
               f"{o['roof'].replace('_', ' ')} roof, {o['door_colour']} door, {o['tree_kind']} tree), UV printed in "
               f"translucent colour with black leading on clear acrylic, cut to the house outline, family line "
               f"frost-engraved; hangs from a suction cup and throws coloured light on the sill.")
    prod = Product(
        SLUG, "House Suncatcher", PRICE, "family", summary, [panel], components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x clear suction cup 45 mm with hook (bulk, drop-shipped)",
                  "1 x 60 cm waxed cotton cord, natural (pre-cut)"],
        assembly=[
            "Peel the masking film off the front (the glossy side). The colour is printed on the back, so the "
            "front can be wiped with a soft damp cloth.",
            "Thread the cord in through one roof hole from the front and out through the other, so both ends hang "
            "in front. Tie the two ends together in a double knot about 15 cm above the roof.",
            "Clean the window glass where it gets the most sun. Press the suction cup on firmly, hook up, about "
            "20 cm above the sill (lower = the coloured light lands on the sill, higher = on the floor).",
            "Hang the loop on the hook with the glossy side facing the room. The house levels itself; slide the "
            "knot to fine-tune.",
            "Care: no glass cleaner on the printed back (water only). Colours last longest out of harsh all-day sun.",
        ],
        sample_text=line,
        personalization=("Family line (default \"THE <SURNAME> HOME — <YEAR>\", up to ~28 characters) and the house "
                         "options: stories, roof style, windows per floor, door side and colour, wall / roof / "
                         "shutter colours, chimney, tree (round or pine) and side, garage, porch, shrubs, sun, "
                         "window glow. The customer uploads ONE front photo of the house; we pick the options and "
                         "send a proof PNG before printing."),
    )
    prod._hw_cost = HW_SUCTION + HW_CORD + uv_cost(shape)
    prod._max_mm = max(W, H)
    market = ("custom printed-acrylic house suncatchers / house portraits sell for about $35-65 on Etsy; real "
              "leaded-glass house portraits $120+. Price guide for this kit: $39-79")
    sq = print_sqft(shape)
    hwn = (f"(suction cup ${HW_SUCTION:.2f} + cord ${HW_CORD:.2f}; UV print {sq:.2f} sq ft x ${UV_SQFT:.0f} = "
           f"${sq * UV_SQFT:.2f}; UV setup ${UV_SETUP:.0f} / {PER_SHEET} houses per ganged sheet) ")
    head = NOTES_HEAD + (f"\n\n**This build.** {W:.0f} x {H:.0f} mm, family line {D['cap']:.1f} mm caps, "
                         f"{len(D['final'])} glass pieces. Options: " +
                         ", ".join(f"{k}={v}" for k, v in o.items() if k not in ('text',)) + ".")
    prod = XA.finish(prod, PRICE, head, TOUCH, box=BOX, market=market, hw_note=hwn)
    p50 = XA.price_for(prod, 0.5, 10, BOX)
    one = R.cost_per_unit(prod, 10, PRICE, BOX) + UV_SETUP * (1 - 1 / PER_SHEET)
    prod.process_notes += (
        f"\n\n**Price decision.** ${PRICE:.0f} is mid-band for printed-acrylic house suncatchers; 50% needs "
        f"${p50:.2f} at batch 10. The margin depends on GANGING: it assumes 6 houses share one $50 print layout. "
        f"A lone rush order carries the whole $50 (cost ~${one:.0f}, a loss at ${PRICE:.0f}): hold single orders "
        f"until a sheet fills (weekly print run) or charge a $30 rush fee. Customer photo -> options -> proof is "
        f"the real labour (~3 min/order); it is not in the cost.\n")
    return prod


# ------------------------------------------------------------------ CSV batch: per-order proofs + 6-up sheets
def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out, exist_ok=True)
    man, ok = [], []
    keys = set(DEFAULT)
    for i, r in enumerate(R.read_csv(csv_path), 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        rec = {"row": i, "order_id": oid, "line": "", "size_mm": "", "sheet": "", "status": ""}
        try:
            o = options(**{k: v for k, v in r.items() if k in keys})
            S, D = build(o, write=False)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        b = D["shape"].bounds
        rec.update(line=family_line(o), size_mm=f"{b[2] - b[0]:.0f} x {b[3] - b[1]:.0f}",
                   status="OK" if D["cap"] >= 6.0 else "CHECK: family line shrunk below 6 mm caps")
        paint(D, 150 / 25.4, os.path.join(out, f"{oid}__proof_front-view.png"))
        ok.append((oid, D))
        man.append(rec)
    cw, ch = (SHEET[1] - 6) / 3, (SHEET[0] - 4) / 2
    sheets = [ok[k:k + PER_SHEET] for k in range(0, len(ok), PER_SHEET)]
    for si, sh in enumerate(sheets, 1):
        shapes, engr, layers = [], [], []
        for j, (oid, D) in enumerate(sh):
            col, row = j % 3, j // 3
            b = D["shape"].bounds
            dx = 3 + col * cw + (cw - (b[2] - b[0])) / 2 - b[0]
            dy = 2 + row * ch + (ch - (b[3] - b[1])) / 2 - b[1]
            mv = lambda g: affinity.translate(g, dx, dy)   # noqa: E731
            shapes.append(mv(D["shape"]))
            engr.append(mv(D["engrave"]))
            layers.append({k: (mv(v) if hasattr(v, "geom_type") else v) for k, v in D.items()
                           if k in ("shape", "lead", "knock", "engrave")} |
                          {"final": [(mv(g), c) for g, c in D["final"]], "dots": [(mv(g), c) for g, c in D["dots"]]})
            for m in man:
                if m["order_id"] == oid:
                    m["sheet"] = f"{si:02d}-{j + 1}"
        # Both files are drawn as seen from the BACK (mirrored about the sheet centre) and share one origin:
        # the lower-left of the mirrored outlines' bounding box, so cut and print register exactly.
        mir = lambda g: affinity.scale(g, -1, 1, origin=(SHEET[1] / 2, 0))   # noqa: E731
        allshape = unary_union([mir(g) for g in shapes])
        bx0, by0, bx1, by1 = allshape.bounds
        part = Part(f"sheet_{si:02d}", MAT, allshape, engrave=unary_union([mir(g) for g in engr]))
        R.write_part_files(part, out, f"sheet_{si:02d}__cut-and-engrave__BACK-VIEW-MIRRORED",
                           f"{SLUG} - sheet {si} ({len(sh)} houses), drawn as seen from the back - "
                           f"{model.MATERIALS[MAT]['label']}")
        px = 600 / 25.4
        canvas = Image.new("RGB", (int(round((bx1 - bx0) * px)) + 1, int(round((by1 - by0) * px)) + 1),
                           (255, 255, 255))
        for L in layers:
            im = paint(L, px, os.path.join(out, "_tmp.png"), mirror=True)
            b = mir(L["shape"]).bounds
            canvas.paste(im, (int(round((b[0] - bx0) * px)), int(round((by1 - b[3]) * px))))
        canvas.save(os.path.join(out, f"sheet_{si:02d}__print_BACK-MIRRORED_600dpi.png"), dpi=(600, 600))
        os.remove(os.path.join(out, "_tmp.png"))
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# {len(ok)} houses on {len(sheets)} sheet(s) of 305 x 508 mm = {len(sheets)} UV layout(s) "
                f"(${UV_SETUP:.0f} each). Print the BACK, CMYK only, no white underbase.\n")
    return out, man, len(sheets)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="House suncatcher: per-order proofs + 6-up nested sheets")
    ap.add_argument("--csv", required=True, help="columns order_id, family, year, text, + house options")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man, ns = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:6]:7} {m['order_id']:10} {m['size_mm']:10} {m['sheet']:6} {m['line']}")
    print(f"{ns} sheet(s) ->", out)
    sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
