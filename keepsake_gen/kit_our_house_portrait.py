"""Round 15 kit (#205): "Our House" layered portrait - the family's own house as a warm illustrated
3-layer birch picture in a walnut frame.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 205 (built from the written concept; no image):
  a layered illustrated portrait of the family's own house, drawn from their photo, with its real colours,
  front door, trees and the family car in the drive. UV printed on 3 layers of birch for depth, in a walnut
  frame engraved "1427 DESERT BLOOM LANE — HOME SINCE 2018". On a living-room shelf.

Construction (front to back; World: X right, -Y = front/room, Z up, mm; frame leans back 10 deg on a strut):
  layer 3  FRONT YARD  birch 3 UV: the sidewalk, boulders, agave / golden barrels / sage and the family car
           (cut to the outline)  +  TREE birch 3 UV: palo verde (or fan palm) cut to its silhouette; its
           canopy breaks out of the arch over the walnut, 9 mm proud of it.
  layer 2  HOUSE       birch 3 UV: the house cut along its roofline, with the gravel yard, drive and walk,
           on a hidden unprinted birch 3 spacer (so all 4 printed parts share ONE 3 mm print layout).
  layer 1  SKY         birch 3 UV: arch-topped sky, sun glow, clouds, two mountain ranges.
  frame    walnut 3.2 (Ponoko): arch-topped panel, 20 mm walnut border round the art, the address line
           engraved on the bottom rail; a hidden slot behind the sky takes the easel strut.
  strut    birch 3 easel strut (tab glued into the slot): the frame leans back 10 deg on a shelf.
  The customer glues the stack (wood glue). Depth from the layers: sky 3 mm proud of the walnut, house 6 mm
  in front of the sky, yard + tree 3 mm in front of the house (the canopy floats 6-9 mm over sky/walnut).

House drawer: imports kit_house_suncatcher's helpers (shade, spline, strips, cut_by, its DOOR palette and its
option-check pattern), but draws a WARM ILLUSTRATION, not stained glass: stucco texture + foam trim, S-tile
courses with barrel highlights and hip caps (or shingles / flat parapet), windows with frames, grids, sky
reflections and sills, an arched recessed entry with lanterns and the house number, stone veneer, a carriage
garage door, eave and foundation shadows, desert landscaping. Desert-modern defaults (Las Vegas valley).
Options: stories 1|2, roof tile|shingle|flat, garage right|left|none, windows 1-4, wall / trim / roof /
door / garage colours, tree palo_verde|palm|none, car suv|sedan|minivan|pickup|none + colour, sky golden|blue,
mountains yes|no. Text: address, since (year), text (full override), house_number.

Personalisation (parameters + --csv batch, 2 orders' printed parts per 305 x 508 mm UV layout):
    python kit_our_house_portrait.py --csv orders.csv [--name batch-name]
columns: order_id, address, since, text, house_number + any option above.

Blender (after run_kits.py):
    blender -b --factory-startup --python blender_build.py -- --no-render our-house-portrait
    blender -b --factory-startup --python kit_our_house_portrait.py -- --samples 64 our-house-portrait
"""
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "our-house-portrait"
PRINTED = ("sky_layer", "house_layer", "yard_layer", "tree_layer")


# ====================================================================== Blender side
def _blender_main():
    import bpy
    import bmesh
    from mathutils import Vector
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    meta = json.load(open(os.path.join(out, "uv", "post.json"), encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    edge = BB.plain("laser_edge_birch", (0.20, 0.11, 0.05), rough=0.8)
    edge_gltf = bpy.data.materials.new("laser_edge_birch_gltf")
    edge_gltf.use_nodes = True
    edge_gltf.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.20, 0.11, 0.05, 1)
    edge_gltf.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.8
    back = bpy.data.materials.get("birch")
    render_mats, glb_mats = {}, {}
    for o in objs:
        base = o.name.split(".")[0]
        info = meta["uv"].get(base)
        if info is None:
            continue
        me = o.data
        x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        uv = me.uv_layers.new(name="UVMap")
        for li, loop in enumerate(me.loops):
            co = me.vertices[loop.vertex_index].co
            uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
        img = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
        # render material: matte UV ink on birch, the grain faintly showing through
        m = bpy.data.materials.new(f"uvprint_{base}")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (40.0, 900.0, 40.0)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        rmp = nt.nodes.new("ShaderNodeMapRange")
        rmp.inputs["To Min"].default_value = 0.90
        rmp.inputs["To Max"].default_value = 1.03
        nt.links.new(nz.outputs["Fac"], rmp.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(tex.outputs["Color"], mul.inputs[6])
        nt.links.new(rmp.outputs["Result"], mul.inputs[7])
        gam = nt.nodes.new("ShaderNodeGamma")
        gam.inputs["Gamma"].default_value = 1.12
        nt.links.new(mul.outputs[2], gam.inputs["Color"])
        nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.58
        b.inputs["Coat Weight"].default_value = 0.0
        m.diffuse_color = (0.7, 0.6, 0.5, 1)
        render_mats[base] = m
        g = bpy.data.materials.new(f"uvprint_{base}_gltf")
        g.use_nodes = True
        gb = g.node_tree.nodes.get("Principled BSDF")
        gt = g.node_tree.nodes.new("ShaderNodeTexImage")
        gt.image = img
        g.node_tree.links.new(gt.outputs["Color"], gb.inputs["Base Color"])
        gb.inputs["Roughness"].default_value = 0.6
        g.diffuse_color = (0.7, 0.6, 0.5, 1)
        glb_mats[base] = g
        # slots: 0 print (front = local +z), 1 laser edge, 2 plain birch back
        me.materials.clear()
        me.materials.append(m)
        me.materials.append(edge)
        me.materials.append(back if back is not None else edge)
        for poly in me.polygons:
            n = poly.normal
            poly.material_index = 0 if n.z > 0.5 else (2 if n.z < -0.5 else 1)
    bpy.context.view_layer.update()

    def swap(to_glb):
        for o in objs:
            base = o.name.split(".")[0]
            if base in render_mats:
                o.data.materials[0] = glb_mats[base] if to_glb else render_mats[base]
                o.data.materials[1] = edge_gltf if to_glb else edge

    # --- GLB first (true print colours), then the shelf scene for the preview
    swap(True)
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)
    swap(False)

    for o in list(bpy.data.objects):
        if o.name.startswith("_backdrop") or (o.type == "LIGHT"):
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    zmin = min(p.z for p in pts)
    ymax = max(p.y for p in pts)
    ztop = max(p.z for p in pts)

    def boxo(name, xa, xb, ya, yb, za, zb, mat, bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((xb - xa, yb - ya, zb - za)), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2)), verts=bm.verts)
        if bevel:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, affect="EDGES")
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(name, mesh)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    def cyl(name, r1, r2, h, loc, mat, segs=48):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=h)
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

    def sphere(name, r, loc, mat, scale=(1, 1, 1)):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(name, mesh)
        sc.collection.objects.link(ob)
        ob.location = Vector(loc)
        ob.scale = Vector(scale)
        ob.data.materials.append(mat)
        for f in mesh.polygons:
            f.use_smooth = True
        return ob

    # living-room shelf: oak floating shelf on a warm plaster wall, books, a succulent in a clay pot
    z0 = zmin
    shelf = BB.wood("shelf_oak", (0.60, 0.43, 0.27), (0.46, 0.31, 0.18), scale=0.6, rough=0.5)
    boxo("_shelf", -0.62, 0.62, -0.17, 0.09, z0 - 0.032, z0, shelf, bevel=0.002)
    wall = BB.plain("wall_plaster_warm", (0.70, 0.64, 0.56), rough=0.92)
    boxo("_wall", -3.0, 3.0, 0.09, 0.12, z0 - 1.5, z0 + 2.0, wall)
    cols = [(0.16, 0.24, 0.30), (0.62, 0.50, 0.36), (0.42, 0.14, 0.10), (0.80, 0.74, 0.62)]
    y = 0.0
    for k, (h, c) in enumerate(zip((0.028, 0.022, 0.034, 0.018), cols)):
        boxo(f"_book{k}", 0.15 + 0.004 * k, 0.33 - 0.006 * k, -0.07 + 0.004 * k, 0.07, z0 + y, z0 + y + h,
             BB.plain(f"book{k}", c, rough=0.7), bevel=0.0015)
        y += h
    clay = BB.plain("clay_pot", (0.55, 0.27, 0.15), rough=0.75)
    px, py = -0.19, -0.03
    cyl("_pot", 0.034, 0.04, 0.062, (px, py, z0), clay)
    cyl("_soil", 0.037, 0.037, 0.004, (px, py, z0 + 0.058), BB.plain("soil", (0.10, 0.07, 0.05), rough=1.0))
    leaf = BB.plain("succulent", (0.25, 0.42, 0.33), rough=0.55, coat=0.2)
    rng = random.Random(4)
    for k in range(14):
        a = k * 2.4
        rr = 0.008 + 0.0018 * k
        sphere(f"_leaf{k}", 0.013, (px + math.cos(a) * rr, py + math.sin(a) * rr, z0 + 0.07 + 0.004 * rng.random()),
               leaf, scale=(1.0, 0.45, 0.38)).rotation_euler = (0.3, 0.0, a)
    # warm room: soft window light from the left-front, a dim fill, warm world
    def area(name, loc, power, size, color):
        L = bpy.data.lights.new(name, "AREA")
        L.energy = power
        L.size = size
        L.color = color
        ob = bpy.data.objects.new(name, L)
        sc.collection.objects.link(ob)
        ob.location = Vector(loc)
        ob.rotation_euler = (Vector((0.0, 0.0, z0 + 0.1)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob
    area("_key", (-0.75, -0.65, z0 + 0.65), 26.0, 0.35, (1.0, 0.92, 0.82))
    area("_fill", (0.9, -1.1, z0 + 0.25), 6.0, 1.2, (0.92, 0.95, 1.0))
    area("_rim", (0.3, 0.05, z0 + 0.6), 2.0, 0.4, (1.0, 0.9, 0.8))
    w = sc.world
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.80, 0.72, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.12

    cam = sc.camera
    tgt = Vector((0.0, -0.02, z0 + (ztop - z0) * 0.48))
    az, el, dist = math.radians(-22), math.radians(10), 0.56
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (tgt - cam.location).length
    cam.data.dof.aperture_fstop = 5.6
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"     # polish: calmer than Punchy
    except TypeError:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.2
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)
    # straight-on detail view
    cam.data.dof.use_dof = False
    tgt2 = Vector((0.0, -0.01, z0 + (ztop - z0) * 0.5))
    cam.location = tgt2 + Vector((0.0, -0.46, 0.04))
    cam.rotation_euler = (tgt2 - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1300
    sc.render.filepath = os.path.join(out, f"{SLUG}_front.png")
    bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y = BB.RES
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    print("FRONT", sc.render.filepath, flush=True)
    del ymax


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ====================================================================== generator side
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import kit_house_suncatcher as HS  # noqa: E402   (reused helpers; that module is not edited)
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_home as HM  # noqa: E402
import r14_home2 as H2  # noqa: E402
from builders import upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

shade, spline = HS.shade, HS.spline          # reused from the suncatcher house drawer

# ------------------------------------------------------------------ materials
B3, B6, WAL = "birch_3_uv", "birch_6_uv", "walnut_3"
model.MATERIALS.setdefault(B3, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
model.MATERIALS.setdefault(B6, dict(
    t=6.0, label="Baltic birch ply 6 mm, UV colour printed (Pololu)", render="birch", laser=True))
R.RATE_ALIAS.setdefault(B3, "birch_3")
R.RATE_ALIAS.setdefault(B6, "birch_6")
T3, T6, TW = 3.0, 6.0, model.MATERIALS[WAL]["t"]

# ------------------------------------------------------------------ sizes (mm)
AW, AH, RISE = 196.0, 146.0, 26.0      # art (sky piece): width, height, arch rise
GY = 27.0                              # house ground line (art coords)
BORDER = 20.0                          # walnut border round the sky
OX, OY = BORDER, 34.0                  # sky piece lower-left on the walnut panel
PW = AW + 2 * BORDER                   # 236
PH = OY + AH + BORDER                  # 200
CAP = 6.2                              # address line caps (>= 6 mm rule)
TEXT_Y = 13.0
HOUSE_TOP = 98.0                       # house piece max height (art coords): keeps the 2-up gang
YARD_TOP = 30.0
TREE_BOX = (104.0, 150.0)
LEAN = 10.0
SHEET = (305.0, 508.0)
PER_SHEET = 2                           # orders per 305 x 508 UV layout (see gang())
SLOT = (T3, 30.0)                       # strut tab slot (3 mm strut + clearance) in the walnut, hidden
SLOT_Y = 70.0

# ------------------------------------------------------------------ palette (sRGB)
WALL = {"sand": (226, 202, 166), "desert_tan": (214, 186, 146), "cream": (238, 226, 202),
        "adobe": (206, 160, 120), "white": (240, 237, 230), "grey": (196, 192, 184), "sage": (190, 194, 164),
        "blue": (166, 190, 210)}
TRIM = {"cream": (244, 234, 214), "white": (248, 247, 242), "bronze": (88, 70, 56), "brown": (128, 94, 66),
        "sand": (206, 184, 148), "black": (46, 44, 44)}
ROOF = {"terracotta": (196, 106, 74), "brown_blend": (140, 96, 70), "charcoal": (88, 84, 82),
        "mission_red": (162, 70, 50), "sand_blend": (190, 152, 112), "slate": (82, 96, 112)}
DOOR = dict(HS.DOOR)
DOOR.update({"wood": (128, 80, 44), "bronze": (78, 60, 48), "sage": (120, 140, 110), "turquoise": (40, 150, 150)})
GARAGE = {"cream": (236, 226, 206), "white": (244, 242, 236), "tan": (200, 176, 140), "wood": (150, 100, 62),
          "brown": (120, 86, 60), "grey": (170, 170, 168)}
CAR = {"red": (164, 72, 60), "white": (236, 234, 228), "silver": (184, 186, 186), "black": (52, 54, 58),
       "blue": (56, 76, 112), "grey": (120, 122, 124), "green": (88, 108, 86), "gold": (196, 164, 106)}
STONE = [(190, 170, 140), (176, 156, 128)]
BOULDER = [(178, 150, 122), (190, 160, 130), (170, 142, 116)]
GRAVEL = (222, 204, 172)
GLASS_TOP, GLASS_BOT = (176, 190, 196), (120, 136, 148)
# polish pass (2026-10-31): one limited, muted palette from ART_DIRECTION + fine ink linework
INK = (38, 46, 66)                     # ink navy #1F2A44, a touch lifted so 0.3 mm lines print soft
CREAM = (242, 235, 221)                # #F2EBDD
SAGE = (138, 154, 123)                 # #8A9A7B
SAGE_DK = (104, 120, 94)
OCHRE_PALE = (226, 200, 150)
MUTE, CREAM_K = 0.16, 0.05             # final desaturate + cream wash on every printed raster

DEFAULT = dict(address="1427 DESERT BLOOM LANE", since="2018", text="", house_number="",
               stories="1", roof="tile", garage="right", windows="2", wall_colour="sand", trim_colour="cream",
               roof_colour="terracotta", door_colour="wood", garage_colour="cream", tree="palo_verde",
               tree_side="auto", car="suv", car_colour="red", sky="golden", mountains="yes")
OPTIONS = dict(stories=("1", "2"), roof=("tile", "shingle", "flat"), garage=("right", "left", "none"),
               windows=("1", "2", "3", "4"), wall_colour=tuple(WALL), trim_colour=tuple(TRIM),
               roof_colour=tuple(ROOF), door_colour=tuple(DOOR), garage_colour=tuple(GARAGE),
               tree=("palo_verde", "palm", "none"), tree_side=("auto", "left", "right"),
               car=("suv", "sedan", "minivan", "pickup", "none"), car_colour=tuple(CAR),
               sky=("golden", "blue"), mountains=("yes", "no"))
TEXT_KEYS = ("address", "since", "text", "house_number")


def options(**kw):
    """Same pattern as kit_house_suncatcher.options: defaults, lower-cased choices, checked."""
    o = dict(DEFAULT)
    for k, v in kw.items():
        if v is None or str(v).strip() == "" or k not in DEFAULT:
            continue
        o[k] = str(v).strip() if k in TEXT_KEYS else str(v).strip().lower().replace(" ", "_")
    for k, allowed in OPTIONS.items():
        if o[k] not in allowed:
            raise ValueError(f"{k}={o[k]!r}: choose one of {', '.join(allowed)}")
    if o["tree_side"] == "auto":
        o["tree_side"] = "right" if o["garage"] == "left" else "left"
    return o


def address_line(o):
    return (o["text"] or f"{o['address']} — HOME SINCE {o['since']}").upper()


def house_number(o):
    if o["house_number"]:
        return o["house_number"]
    m = re.match(r"\s*(\d+)", o["address"])
    return m.group(1) if m else ""


# ====================================================================== illustration painter
class Art:
    """A list of paint operations in mm; painted in order by Canvas. Every geometry is shapely."""

    def __init__(self):
        self.ops = []

    def fill(self, g, rgb):
        self._add("fill", g, rgb=tuple(rgb))

    def tint(self, g, rgb, a):
        self._add("tint", g, rgb=tuple(rgb), a=a)

    def grad(self, g, stops, keep=False):
        """stops: [(y_mm, rgb), ...] vertical gradient (absolute y). Polish pass: the illustration is FLAT,
        so a gradient becomes one fill in its mean colour unless keep=True (only the calm sky keeps one)."""
        if not keep:
            n = len(stops)
            self.fill(g, tuple(sum(c[i] for _, c in stops) / n for i in range(3)))
            return
        self._add("grad", g, stops=[(y, tuple(c)) for y, c in stops])

    def vgrad(self, g, top, bot):
        b = g.bounds
        self.grad(g, [(b[3], top), (b[1], bot)])

    def ink(self, g, w=0.32, rgb=None):
        """Fine printed linework (architectural-illustration outline). UV print, not engraving."""
        if g is None or g.is_empty:
            return
        self._add("fill", g.boundary.buffer(w / 2, quad_segs=4), rgb=tuple(rgb or INK))

    def shade(self, g, k):
        """k < 1 darker (multiply), k > 1 lighter (toward white by k - 1)."""
        self._add("shade", g, k=k)

    def noise(self, g, amp, cell, seed=0):
        """Polish pass: no speckle textures anywhere (they read as AI-made). Kept as a no-op."""
        return

    def glow(self, cx, cy, r, rgb, a):
        """Polish pass: no soft glows (sun halo, lantern bloom). Kept as a no-op."""
        return

    def _add(self, kind, g, **kw):
        if g is None or g.is_empty:
            return
        self.ops.append(dict(kind=kind, g=g, **kw))

    def extend(self, other):
        self.ops += other.ops

    def map(self, fn, yfn):
        """Apply an affine geometry map fn and its y-coordinate map yfn (for gradients / glows)."""
        for op in self.ops:
            op["g"] = fn(op["g"])
            if "stops" in op:
                op["stops"] = [(yfn(y), c) for y, c in op["stops"]]
            if "c" in op:
                p = fn(Point(*op["c"]))
                op["c"] = (p.x, p.y)
                op["r"] = op["g"].bounds[2] - p.x
            if "cell" in op:
                op["cell"] = op["cell"] * op.get("_s", 1.0)


def _hash_noise(xs, ys, cell, seed):
    """Smooth value noise in mm space (identical at any print resolution)."""
    gx, gy = xs / cell, ys / cell
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(i, j):
        v = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return v - np.floor(v)
    a, b = h(ix, iy), h(ix + 1, iy)
    c, d = h(ix, iy + 1), h(ix + 1, iy + 1)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class Canvas:
    def __init__(self, bounds, px, bg=(255, 255, 255)):
        self.x0, self.y0, self.x1, self.y1 = bounds
        self.px = px
        self.W = max(2, int(math.ceil((self.x1 - self.x0) * px)))
        self.H = max(2, int(math.ceil((self.y1 - self.y0) * px)))
        self.img = np.empty((self.H, self.W, 3), np.float32)
        self.img[:] = np.array(bg, np.float32)

    def mask(self, g):
        bx0, by0, bx1, by1 = g.bounds
        c0, c1 = max(0, int((bx0 - self.x0) * self.px) - 1), min(self.W, int((bx1 - self.x0) * self.px) + 2)
        r0, r1 = max(0, int((self.y1 - by1) * self.px) - 1), min(self.H, int((self.y1 - by0) * self.px) + 2)
        if c1 <= c0 or r1 <= r0:
            return None
        im = Image.new("L", (c1 - c0, r1 - r0), 0)
        d = ImageDraw.Draw(im)
        px, x0, y1 = self.px, self.x0, self.y1

        def f(cs):
            return [((x - x0) * px - c0, (y1 - y) * px - r0) for x, y in cs]
        for p in G.polys(g):
            d.polygon(f(p.exterior.coords), fill=255)
            for r in p.interiors:
                d.polygon(f(r.coords), fill=0)
        m = np.asarray(im, np.float32) / 255.0
        if not m.any():
            return None
        return (slice(r0, r1), slice(c0, c1)), m

    def coords(self, sl):
        rs, cs = sl
        ys = self.y1 - (np.arange(rs.start, rs.stop, dtype=np.float32) + 0.5) / self.px
        xs = self.x0 + (np.arange(cs.start, cs.stop, dtype=np.float32) + 0.5) / self.px
        return np.meshgrid(xs, ys)

    def paint(self, ops):
        for op in ops:
            mk = self.mask(op["g"])
            if mk is None:
                continue
            sl, m = mk
            m3 = m[:, :, None]
            reg = self.img[sl]
            k = op["kind"]
            if k == "fill":
                reg[:] = reg * (1 - m3) + np.array(op["rgb"], np.float32) * m3
            elif k == "tint":
                a = m3 * op["a"]
                reg[:] = reg * (1 - a) + np.array(op["rgb"], np.float32) * a
            elif k == "shade":
                kk = op["k"]
                tgt = reg * kk if kk <= 1 else reg + (255 - reg) * (kk - 1)
                reg[:] = reg * (1 - m3) + tgt * m3
            elif k == "grad":
                X, Y = self.coords(sl)
                st = sorted(op["stops"])
                ys = np.array([s[0] for s in st], np.float32)
                col = np.stack([np.interp(Y, ys, [s[1][i] for s in st]) for i in range(3)], -1)
                reg[:] = reg * (1 - m3) + col * m3
            elif k == "noise":
                X, Y = self.coords(sl)
                n = _hash_noise(X, Y, op["cell"], op["seed"]) - 0.5
                f = 1 + 2 * op["amp"] * n
                reg[:] = reg * (1 - m3) + np.clip(reg * f[:, :, None], 0, 255) * m3
            elif k == "glow":
                X, Y = self.coords(sl)
                d = np.hypot(X - op["c"][0], Y - op["c"][1]) / max(op["r"], 1e-3)
                a = (np.clip(1 - d, 0, 1) ** 2 * op["a"])[:, :, None] * m3
                reg[:] = reg * (1 - a) + np.array(op["rgb"], np.float32) * a
        return self

    def image(self, clip=None, bg=(255, 255, 255)):
        img = self.img.copy()
        lum = (img @ np.array([0.299, 0.587, 0.114], np.float32))[:, :, None]
        img = img + (lum - img) * MUTE
        img = img * (1 - CREAM_K) + np.array(CREAM, np.float32) * CREAM_K
        if clip is not None:
            mk = self.mask(clip)
            full = np.zeros((self.H, self.W), np.float32)
            if mk is not None:
                full[mk[0]] = mk[1]
            img = img * full[:, :, None] + np.array(bg, np.float32) * (1 - full[:, :, None])
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


# ------------------------------------------------------------------ small drawing helpers
def bar(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def line(pts, w):
    return LineString(pts).buffer(w / 2, cap_style=2, join_style=2)


def blob(cx, cy, rx, ry, seed, n=7, wob=0.18):
    rng = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        k = 1 + rng.uniform(-wob, wob)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return spline(pts, 8)


def boulder(A, cx, by, w, h, seed):
    """A flat-bottomed desert boulder with a lit top-left and a shaded underside."""
    g = blob(cx, by + h * 0.45, w / 2, h * 0.62, seed, 7, 0.14).intersection(bar(cx - w, by, cx + w, by + h * 2))
    c = BOULDER[seed % len(BOULDER)]
    A.fill(g, c)
    A.noise(g, 0.10, 1.2, seed)
    A.shade(g.intersection(affinity.translate(g, -w * 0.12, h * 0.16).buffer(-h * 0.12)), 1.16)
    A.shade(g.difference(affinity.translate(g, -w * 0.06, h * 0.22)), 0.72)
    A.shade(bar(cx - w * 0.55, by - 0.6, cx + w * 0.55, by + 0.5).intersection(g.buffer(1.2)), 0.7)
    A.ink(g)
    return g


def agave(A, cx, by, s, seed, col=(112, 150, 132)):
    """Agave rosette: pointed leaves fanning up (each leaf >= 2 mm wide at its base, tip rounded)."""
    rng = random.Random(seed)
    leaves = []
    angs = [-70, -48, -28, -10, 8, 26, 46, 68]
    for i, a in enumerate(angs):
        a = math.radians(90 - a + rng.uniform(-4, 4))
        L = s * (0.75 + 0.25 * math.cos(math.radians(angs[i] * 1.2)))
        bw = s * 0.16
        tip = (cx + math.cos(a) * L, by + math.sin(a) * L)
        nx, ny = -math.sin(a), math.cos(a)
        leaves.append((i, Polygon([(cx - nx * bw, by - ny * bw), (cx + nx * bw, by + ny * bw),
                                   (tip[0] + nx * 0.6, tip[1] + ny * 0.6),
                                   (tip[0] - nx * 0.6, tip[1] - ny * 0.6)]).buffer(0.5).buffer(-0.2)))
    order = sorted(leaves, key=lambda t: -abs(angs[t[0]]))
    out = []
    for i, lf in order:
        lf = lf.intersection(bar(cx - s * 2, by, cx + s * 2, by + s * 2))
        A.fill(lf, shade(col, -0.10 if angs[i] < 0 else 0.06))
        A.shade(lf.intersection(affinity.translate(lf, 0.5, 0)).difference(affinity.translate(lf, 0.7, 0)), 0.8)
        out.append(lf)
    u = unary_union(out)
    A.ink(u, 0.28)
    return u


def barrel(A, cx, by, r, seed):
    """Golden barrel cactus: ribbed ball with yellow spines."""
    g = Point(cx, by + r * 0.85).buffer(r, 40).intersection(bar(cx - r, by, cx + r, by + 2 * r))
    A.fill(g, SAGE)
    for k in (-2, 0, 2):
        x = cx + k * r * 0.3
        A.fill(line([(x, by), (x + k * 0.15, by + r * 1.8)], 0.3).intersection(g), SAGE_DK)
    A.fill(Point(cx, by + r * 1.75).buffer(r * 0.3).intersection(g), OCHRE_PALE)
    A.shade(g.difference(affinity.translate(g, -r * 0.2, r * 0.15)), 0.85)
    A.ink(g, 0.28)
    return g


def sage_bush(A, cx, by, w, h, seed, bloom=(160, 110, 178)):
    """Texas sage: a round silver-green shrub dotted with purple blooms."""
    rng = random.Random(seed)
    g = unary_union([Point(cx + rng.uniform(-w * 0.32, w * 0.32), by + h * rng.uniform(0.35, 0.62))
                     .buffer(w * rng.uniform(0.22, 0.3), 24) for _ in range(6)] +
                    [box(cx - w * 0.42, by, cx + w * 0.42, by + h * 0.4)])
    g = g.intersection(bar(cx - w, by, cx + w, by + h * 1.2)).buffer(0.6).buffer(-0.6)
    A.fill(g, (164, 172, 146))
    A.shade(g.difference(affinity.translate(g, -w * 0.08, h * 0.12)), 0.84)
    A.ink(g, 0.28)
    return g


def stone_veneer(A, g, seed):
    """Ledgestone: rows of stones in 4-5 tones with mortar gaps."""
    rng = random.Random(seed)
    A.fill(g, (120, 104, 88))
    x0, y0, x1, y1 = g.bounds
    rows, y = [], y0
    groups = {i: [] for i in range(len(STONE))}
    while y < y1:
        h = rng.uniform(1.6, 2.6)
        x = x0 - rng.uniform(0, 3)
        while x < x1:
            w = rng.uniform(2.6, 6.0)
            groups[rng.randrange(len(STONE))].append(box(x + 0.22, y + 0.22, x + w - 0.22, y + h - 0.22))
            x += w
        y += h
    for i, ps in groups.items():
        A.fill(unary_union(ps).intersection(g), STONE[i])
    A.noise(g, 0.12, 0.7, seed)
    A.shade(g.difference(affinity.translate(g, -0.6, 0)), 0.8)


# ------------------------------------------------------------------ house parts
def tile_roof(A, poly, rc, kind, seed, hips=()):
    """Concrete S-tile (barrel highlights + course shadows + hip caps) or architectural shingles."""
    A.fill(poly, rc)
    x0, y0, x1, y1 = poly.bounds
    if kind == "tile":
        A.noise(poly, 0.14, 2.8, seed)                        # blended tile colours
        hi, mid, lo = [], [], []
        x = x0 - 3.0
        while x < x1:
            hi.append(box(x + 0.5, y0 - 1, x + 1.3, y1 + 1))       # barrel crown
            mid.append(box(x + 1.3, y0 - 1, x + 1.9, y1 + 1))
            lo.append(box(x + 2.3, y0 - 1, x + 2.9, y1 + 1))       # pan (valley) in shade
            x += 3.1
        A.shade(unary_union(hi).intersection(poly), 1.07)
        A.shade(unary_union(lo).intersection(poly), 0.90)
        ln = []
        y = y0 + 3.8
        while y < y1:
            ln.append(box(x0 - 1, y - 0.45, x1 + 1, y))
            y += 3.8
        A.shade(unary_union(ln).intersection(poly), 0.82)
    else:
        rng = random.Random(seed)
        cuts, tabs = [], {0: [], 1: [], 2: []}
        y, row = y0, 0
        while y < y1:
            x = x0 - (row % 2) * 2.6 - rng.uniform(0, 1)
            while x < x1:
                w = rng.uniform(4.0, 6.4)
                tabs[rng.randrange(3)].append(box(x, y, x + w, y + 3.1))
                cuts.append(box(x - 0.18, y, x + 0.18, y + 3.1))
                x += w
            cuts.append(box(x0 - 1, y, x1 + 1, y + 0.5))
            y += 3.1
            row += 1
        for i, k in ((0, 1.10), (1, 0.92), (2, 0.84)):
            A.shade(unary_union(tabs[i]).intersection(poly), k)
        A.shade(unary_union(cuts).intersection(poly), 0.58)
    caps = []
    for a, b in hips:
        caps.append(line([a, b], 2.0))
    if caps:
        cg = unary_union(caps).intersection(poly)
        A.fill(cg, shade(rc, 0.06))
        A.shade(unary_union([line([a, b], 0.5) for a, b in hips]).intersection(poly), 0.62)


def hip_roof(A, x0, x1, base, rh, rc, kind, seed, trim, overhang=3.5, min_top=8.0):
    """Hip roof seen from the street: a trapezoid; returns its polygon."""
    xa, xb = x0 - overhang, x1 + overhang
    inset = min(rh * 1.35, (xb - xa - min_top) / 2)
    top = base + rh
    poly = Polygon([(xa, base), (xb, base), (xb - inset, top), (xa + inset, top)])
    tile_roof(A, poly, rc, kind, seed, hips=[((xa + 0.6, base + 0.4), (xa + inset, top)),
                                             ((xb - 0.6, base + 0.4), (xb - inset, top)),
                                             ((xa + inset, top - 0.5), (xb - inset, top - 0.5))])
    # right hip face is in shade
    A.shade(Polygon([(xb - inset, top), (xb, base), (xb - inset - 1.0, base)]).intersection(poly), 0.86)
    fascia = box(xa, base - 1.5, xb, base + 0.3)
    A.fill(fascia, trim)
    A.shade(box(xa, base - 1.5, xb, base - 1.0), 0.85)
    return poly.union(fascia)


def stucco_wall(A, g, col, seed):
    A.fill(g, col)
    A.noise(g, 0.05, 0.6, seed)
    A.noise(g, 0.06, 7.0, seed + 1)


def eave_shadow(A, wall, base, x0, x1):
    A.shade(box(x0, base - 3.6, x1, base - 1.4).intersection(wall), 0.78)
    A.shade(box(x0, base - 5.5, x1, base - 3.6).intersection(wall), 0.9)


def window(A, x, y, w, h, o, wall_c, grid=(2, 2), arch=False):
    trim, frame = TRIM[o["trim_colour"]], (TRIM["white"] if o["trim_colour"] != "white" else (236, 236, 232))
    if o["trim_colour"] in ("bronze", "black", "brown"):
        frame = TRIM[o["trim_colour"]]
    sur = box(x - 2.0, y - 2.0, x + w + 2.0, y + h + 2.0)
    if arch:
        sur = G.arch_top(w + 4.0, h + 4.0, x - 2.0, y - 2.0, rise=(w + 4) * 0.22)
    A.shade(affinity.translate(sur, 0.8, -0.8).difference(sur), 0.8)          # pop-out trim shadow
    A.fill(sur, shade(wall_c, 0.12) if o["trim_colour"] in ("bronze", "black", "brown") else trim)
    A.noise(sur, 0.04, 0.6, 3)
    fr = box(x, y, x + w, y + h) if not arch else G.arch_top(w, h, x, y, rise=w * 0.22)
    A.fill(fr, frame)
    gl = fr.buffer(-0.9, join_style=2)
    A.grad(gl, [(y + h, GLASS_TOP), (y + h * 0.55, (150, 182, 206)), (y, GLASS_BOT)])
    A.tint(Polygon([(x + w * 0.20, y), (x + w * 0.42, y), (x + w * 0.92, y + h), (x + w * 0.70, y + h)]).intersection(gl),
           (255, 255, 255), 0.14)                                                       # one quiet reflection
    A.shade(box(x, y + h - 2.2, x + w, y + h).intersection(gl), 0.80)                 # head shadow
    bars = []
    for i in range(1, grid[0]):
        xx = x + w * i / grid[0]
        bars.append(box(xx - 0.35, y, xx + 0.35, y + h))
    for j in range(1, grid[1]):
        yy = y + h * j / grid[1]
        bars.append(box(x, yy - 0.35, x + w, yy + 0.35))
    if bars:
        A.fill(unary_union(bars).intersection(gl), frame)
    A.fill(box(x - 2.8, y - 2.9, x + w + 2.8, y - 1.6), shade(trim, -0.02))            # sill
    A.shade(box(x - 2.8, y - 3.6, x + w + 2.8, y - 2.9), 0.8)
    A.ink(sur, 0.28)
    A.ink(fr, 0.24)
    return sur


def lantern(A, cx, y, s=1.0):
    A.glow(cx, y + 2.6 * s, 7.0 * s, (255, 214, 140), 0.35)
    body = Polygon([(cx - 1.3 * s, y), (cx + 1.3 * s, y), (cx + 1.7 * s, y + 4.2 * s), (cx - 1.7 * s, y + 4.2 * s)])
    A.fill(body.buffer(0.35), (58, 46, 38))
    A.fill(body.buffer(-0.35), OCHRE_PALE)
    A.fill(Polygon([(cx - 2.2 * s, y + 4.2 * s), (cx + 2.2 * s, y + 4.2 * s), (cx, y + 6.0 * s)]), (58, 46, 38))
    A.fill(box(cx - 0.6 * s, y - 1.2 * s, cx + 0.6 * s, y), (58, 46, 38))


def door(A, cx, w, h, o):
    c = DOOR[o["door_colour"]]
    d = box(cx - w / 2, 0.0, cx + w / 2, h)
    A.vgrad(d, shade(c, 0.08), shade(c, -0.12))
    if o["door_colour"] in ("wood", "bronze"):
        A.noise(d, 0.12, 0.5, 9)                               # grain
    for px0, px1 in ((cx - w / 2 + 1.0, cx - 0.5), (cx + 0.5, cx + w / 2 - 1.0)):
        for py0, py1 in ((1.2, h * 0.45), (h * 0.5, h - 4.6)):
            pnl = box(px0, py0, px1, py1)
            A.shade(pnl, 0.9)
            A.shade(box(px0, py1 - 0.4, px1, py1), 0.7)
            A.shade(box(px0, py0, px1, py0 + 0.35), 1.2)
    lite = box(cx - w / 2 + 1.0, h - 3.8, cx + w / 2 - 1.0, h - 1.0)
    A.fill(lite, OCHRE_PALE)
    A.fill(box(cx + w / 2 - 1.9, h * 0.44, cx + w / 2 - 1.2, h * 0.52), (220, 190, 120))
    A.ink(d, 0.3)
    return d


def garage_door(A, x0, x1, h, o):
    c = GARAGE[o["garage_colour"]]
    d = box(x0, 0.0, x1, h)
    A.fill(d, c)
    if o["garage_colour"] in ("wood", "brown"):
        A.noise(d, 0.14, 0.45, 5)
    rows, cols = 4, max(4, int(round((x1 - x0) / 6.0)))
    pw, ph = (x1 - x0) / cols, h / rows
    hi, lo, pn = [], [], []
    for i in range(cols):
        for j in range(rows):
            a, b = x0 + i * pw + 0.7, j * ph + 0.7
            c2, d2 = x0 + (i + 1) * pw - 0.7, (j + 1) * ph - 0.7
            pn.append(box(a, b, c2, d2))
            lo.append(box(a, b, c2, b + 0.45))
            lo.append(box(c2 - 0.4, b, c2, d2))
            hi.append(box(a, d2 - 0.45, c2, d2))
    A.shade(unary_union(pn), 0.95)
    A.shade(unary_union(lo), 0.74)
    A.shade(unary_union(hi), 1.25)
    # top row: small windows
    win = [box(x0 + i * pw + 1.4, 3 * ph + 1.6, x0 + (i + 1) * pw - 1.4, 4 * ph - 1.6) for i in range(cols)]
    A.grad(unary_union(win), [(h, (120, 140, 160)), (3 * ph, (60, 70, 84))])
    A.shade(box(x0, 0.0, x0 + 0.5, h), 0.6)
    A.shade(box(x0, h - 1.4, x1, h), 0.6)                         # header shadow (recess)
    A.ink(d, 0.3)
    return d


# ------------------------------------------------------------------ the house (local: ground y = 0)
def house(o):
    """Desert-modern house from options. Returns (Art, solid outline, anchors) in natural mm, ground y = 0."""
    A = Art()
    two = o["stories"] == "2"
    n = int(o["windows"])
    wall_c, trim, rc = WALL[o["wall_colour"]], TRIM[o["trim_colour"]], ROOF[o["roof_colour"]]
    kind = o["roof"]
    WH = 56.0 if two else 31.0
    WW, WHh, GAP, SIDE = 13.0, 15.5, 8.0, 7.0
    EW = 25.0                                        # entry tower width
    MW = SIDE + n * WW + (n - 1) * GAP + 8.0 + EW + 4.0
    GW, GH = (0.0, 0.0) if o["garage"] == "none" else (60.0, 29.0)
    solids = []
    sid = 1
    # ---- main body (behind)
    mainw = box(0, 0, MW, WH + (6.0 if kind == "flat" else 0.0))
    stucco_wall(A, mainw, wall_c, sid)
    solids.append(mainw)
    if kind == "flat":
        cap = box(-1.0, WH + 6.0, MW + 1.0, WH + 8.0)
        A.fill(cap, trim)
        A.shade(box(-1.0, WH + 4.6, MW + 1.0, WH + 6.0).intersection(mainw), 0.8)
        solids.append(cap)
        roof_main = cap
        A.fill(box(0, WH - 2.6, MW, WH - 1.2), shade(wall_c, 0.12))          # foam band
        A.shade(box(0, WH - 3.4, MW, WH - 2.6), 0.85)
    else:
        rh = 19.0 if two else 16.0
        roof_main = hip_roof(A, 0, MW, WH, rh, rc, kind, 11, trim)
        eave_shadow(A, mainw, WH, 0, MW)
        solids.append(roof_main)
    for g in solids:                                   # fine ink linework, drawn mass by mass (back to front)
        A.ink(g, 0.38)
    nink = len(solids)
    # windows on the main body
    ex0 = SIDE + n * WW + (n - 1) * GAP + 8.0          # entry tower left edge
    for i in range(n):
        x = SIDE + i * (WW + GAP)
        window(A, x, 9.0, WW, WHh, o, wall_c, grid=(2, 2))
        if two:
            window(A, x, 36.0, WW, 13.0, o, wall_c, grid=(2, 2))
    if two:
        window(A, ex0 + EW / 2 - 7.0, 37.0, 14.0, 12.0, o, wall_c, grid=(3, 1))
        A.fill(box(0, 29.0, MW, 30.6), shade(wall_c, 0.10))                   # belly band
        A.shade(box(0, 28.4, MW, 29.0), 0.82)
    # ---- garage wing (forward of the main body)
    gx0 = MW - 3.0
    anchors = {}
    if GW:
        gw = box(gx0, 0, gx0 + GW, GH)
        stucco_wall(A, gw, shade(wall_c, 0.03), sid + 1)
        A.shade(box(gx0 - 1.2, 0, gx0, GH + 2), 0.8)                          # step shadow on the main wall
        solids.append(gw)
        if kind == "flat":
            gcap = box(gx0 - 0.5, GH + 4.0, gx0 + GW + 0.8, GH + 6.0)
            A.fill(box(gx0, GH, gx0 + GW, GH + 4.0), shade(wall_c, 0.03))
            A.fill(gcap, trim)
            solids += [gcap, box(gx0, GH, gx0 + GW, GH + 4.0)]
        else:
            groof = hip_roof(A, gx0, gx0 + GW, GH, 13.0, rc, kind, 12, trim)
            eave_shadow(A, gw, GH, gx0, gx0 + GW)
            solids.append(groof)
        A.fill(box(gx0, GH - 7.0, gx0 + GW, GH - 5.6), shade(wall_c, 0.12))   # foam band
        A.shade(box(gx0, GH - 7.6, gx0 + GW, GH - 7.0), 0.85)
        gd0, gd1 = gx0 + 7.0, gx0 + GW - 7.0
        garage_door(A, gd0, gd1, 21.5, o)
        A.shade(box(gd0 - 0.8, 0, gd0, 22.3), 0.7)
        lantern(A, gd0 - 3.6, 13.5)
        lantern(A, gd1 + 3.6, 13.5)
        stone_veneer(A, box(gx0, 0, gd0 - 6.0, 9.0), 21)
        stone_veneer(A, box(gd1 + 6.0, 0, gx0 + GW, 9.0), 22)
        anchors["garage"] = (gd0, gd1)
    for g in solids[nink:]:
        A.ink(g, 0.38)
    nink = len(solids)
    # ---- entry tower (front-most)
    TH = WH + (10.0 if not two else 4.0)
    tw = box(ex0, 0, ex0 + EW, TH)
    stucco_wall(A, tw, shade(wall_c, -0.05), sid + 2)
    A.shade(box(ex0 - 1.0, 0, ex0, TH), 0.8)
    solids.append(tw)
    if kind == "flat":
        tcap = box(ex0 - 1.0, TH, ex0 + EW + 1.0, TH + 2.0)
        A.fill(tcap, trim)
        solids.append(tcap)
    else:
        troof = hip_roof(A, ex0, ex0 + EW, TH, 9.5, rc, kind, 13, trim, overhang=3.0, min_top=4.0)
        eave_shadow(A, tw, TH, ex0, ex0 + EW)
        solids.append(troof)
    for g in solids[nink:]:
        A.ink(g, 0.38)
    cx = ex0 + EW / 2
    arch = G.arch_top(15.0, 24.5, cx - 7.5, 0.0, rise=6.0)
    A.fill(arch.buffer(1.1), shade(wall_c, 0.14))
    A.grad(arch, [(24.5, (70, 56, 46)), (0.0, (128, 106, 86))])                # recessed porch
    door(A, cx, 9.4, 19.5, o)
    A.shade(box(cx - 7.5, 19.5, cx + 7.5, 24.5).intersection(arch), 0.75)
    A.fill(box(cx - 9.0, -0.6, cx + 9.0, 1.0), (206, 200, 190))                # step
    stone_veneer(A, box(ex0, 0, cx - 8.6, 13.0), 31)
    stone_veneer(A, box(cx + 8.6, 0, ex0 + EW, 13.0), 32)
    lantern(A, cx - 10.4, 15.5, 0.85)
    num = house_number(o)
    if num:
        plq = G.rrect(13.0, 5.6, 1.0, cx - 6.5, 26.0)
        A.fill(plq, (232, 220, 196))
        A.shade(affinity.translate(plq, 0.5, -0.5).difference(plq), 0.75)
        cap = 3.4 if len(num) <= 4 else 3.4 * 4 / len(num)
        A.fill(G.text(num, "display", cap, cx, 27.1, "center", tracking=0.25), (66, 52, 42))
    anchors["door"] = cx
    anchors["width"] = (gx0 + GW) if GW else MW
    A.ink(arch, 0.3)
    sol = unary_union(solids)
    # garage on the left: mirror everything (numbers re-drawn readable)
    if o["garage"] == "left":
        W = anchors["width"]
        mir = lambda g: affinity.scale(g, -1, 1, origin=(W / 2, 0))   # noqa: E731
        num_ops = [op for op in A.ops if op["kind"] == "fill" and op.get("rgb") == (66, 52, 42)]
        A.map(mir, lambda y: y)
        for op in num_ops:
            b = op["g"].bounds
            op["g"] = affinity.scale(op["g"], -1, 1, origin=((b[0] + b[2]) / 2, 0))
        sol = mir(sol)
        anchors["door"] = W - anchors["door"]
        if "garage" in anchors:
            a, b = anchors["garage"]
            anchors["garage"] = (W - b, W - a)
    return A, sol, anchors


# ------------------------------------------------------------------ sky
def sky_art(o, outline):
    """Calm architectural-print sky: a soft two-tone wash (pale sky to cream at the horizon), one flat low
    sun disc half behind the hills, no clouds, no glow. Two flat hill ranges with a fine ink ridge line."""
    A = Art()
    if o["sky"] == "golden":
        stops = [(AH, (196, 208, 208)), (AH * 0.55, (222, 224, 214)), (GY + 10, (240, 230, 210)), (0, (240, 230, 210))]
        sun_c = (234, 206, 156)
    else:
        stops = [(AH, (184, 200, 208)), (AH * 0.55, (214, 222, 222)), (0, (236, 234, 226))]
        sun_c = (240, 226, 196)
    A.grad(outline, stops, keep=True)
    sx = AW * (0.80 if o["tree_side"] == "left" else 0.20)
    A.fill(Point(sx, AH * 0.74).buffer(9.5, 96).intersection(outline), sun_c)
    if o["mountains"] == "yes":
        far = [(-5, GY + 10)]
        for x, y in ((8, GY + 24), (22, GY + 34), (34, GY + 30), (50, GY + 46), (64, GY + 38), (80, GY + 42),
                     (98, GY + 30), (118, GY + 36), (136, GY + 52), (150, GY + 44), (168, GY + 40),
                     (184, GY + 30), (201, GY + 26)):
            far.append((x, y))
        fg = Polygon(HM.open_spline(far, 6) + [(201, GY - 5), (-5, GY - 5)]).buffer(0).intersection(outline)
        A.fill(fg, (196, 198, 186))
        A.ink(fg, 0.26, (120, 128, 128))
        near = [(-5, GY + 4), (14, GY + 16), (30, GY + 12), (46, GY + 20), (70, GY + 10), (100, GY + 16),
                (128, GY + 8), (150, GY + 18), (176, GY + 12), (201, GY + 18)]
        ng = Polygon(HM.open_spline(near, 6) + [(201, GY - 5), (-5, GY - 5)]).buffer(0).intersection(outline)
        A.fill(ng, (222, 200, 172))
        A.ink(ng, 0.26, (150, 128, 112))
    A.fill(box(-5, -5, AW + 5, GY + 2).intersection(outline), GRAVEL)
    return A


# ------------------------------------------------------------------ trees
def palo_verde(A, cx, by, h, seed=3):
    """Palo verde, drawn as a stylised architectural-illustration silhouette: a low-forking trunk with a few
    clean limbs under a broad umbrella canopy made of 7 smooth lobes. Flat sage fills, one darker underside
    band, fine ink outline. No leaf speckle, no blossom confetti."""
    trunk_c = (150, 136, 108)
    fork = by + h * 0.24
    cw, c0, c1 = h * 0.36, by + h * 0.40, by + h * 0.90
    limbs = []
    for ang in (-44, -16, 14, 42):
        a = math.radians(90 + ang)
        ex = cx + math.cos(a) * cw * 0.62
        ey = c0 + (c1 - c0) * 0.30
        mx, my = cx + (ex - cx) * 0.30, fork + (ey - fork) * 0.55
        limbs.append([(cx + ang * 0.02, fork - 2.0), (mx, my), (ex, ey)])
    widths = [2.6, 3.0, 3.0, 2.6]
    wood = unary_union([LineString(HM.open_spline(l, 10)).buffer(w / 2, cap_style=1) for l, w in zip(limbs, widths)]
                       + [Polygon([(cx - 4.0, by), (cx + 3.8, by), (cx + 2.6, fork + 1.0), (cx - 2.8, fork + 1.0)])])
    lobes = []
    for u, v, r in ((-0.78, 0.34, 0.22), (-0.48, 0.60, 0.26), (-0.14, 0.76, 0.27), (0.20, 0.72, 0.28),
                    (0.52, 0.58, 0.25), (0.80, 0.34, 0.21), (-0.32, 0.30, 0.26), (0.30, 0.30, 0.26)):
        lobes.append(Point(cx + u * cw, c0 + (c1 - c0) * v).buffer(r * cw, 64))
    canopy = unary_union(lobes).buffer(2.5).buffer(-2.5)
    canopy = canopy.intersection(bar(cx - 2 * cw, c0 - 2.0, cx + 2 * cw, c1 + 2 * cw))
    canopy = unary_union([Polygon(q.exterior) for q in G.polys(canopy)])
    A.fill(wood, trunk_c)
    A.shade(wood.difference(affinity.translate(wood, -0.9, 0)), 0.80)
    A.ink(wood, 0.32)
    A.fill(canopy, SAGE)
    A.fill(canopy.difference(affinity.translate(canopy, 0.0, 4.0)), SAGE_DK)          # underside in shade
    # quiet lobe contours inside the mass (the only interior detail)
    for lb in lobes[1:5]:
        r_ = (lb.bounds[2] - lb.bounds[0]) / 2
        arc = lb.boundary.intersection(bar(lb.bounds[0] - 1, lb.bounds[1] - 1, lb.bounds[2] + 1, lb.centroid.y - r_ * 0.35))
        A.fill(arc.buffer(0.22).intersection(canopy.buffer(-1.2)), SAGE_DK)
    A.ink(canopy, 0.38)
    return unary_union([wood, canopy])


def fan_palm(A, cx, by, h, seed=4):
    """Mexican fan palm: a tall slim ringed trunk, a skirt of dry fronds and a head of drooping fan fronds."""
    rng = random.Random(seed)
    top = by + h - 16.0
    trunk = Polygon([(cx - 2.8, by), (cx + 2.8, by), (cx + 1.7, top), (cx - 1.7, top)])
    A.fill(trunk, (150, 120, 92))
    rings = [box(cx - 4, y, cx + 4, y + 0.45) for y in np.arange(by + 1.5, top, 2.2)]
    A.shade(unary_union(rings).intersection(trunk), 0.72)
    A.shade(trunk.difference(affinity.translate(trunk, -0.9, 0)), 0.78)
    skirt = Polygon([(cx - 3.0, top - 10), (cx + 3.0, top - 10), (cx + 6.4, top + 1), (cx - 6.4, top + 1)])
    A.fill(skirt, (178, 148, 104))
    A.shade(unary_union([box(x, top - 10, x + 0.45, top + 1) for x in np.arange(cx - 6.4, cx + 6.4, 1.3)])
            .intersection(skirt), 0.7)
    hub = (cx, top + 2.0)
    fronds = []
    for k in range(13):
        a = math.radians(-35 + k * 250 / 12)                    # from drooping right, over the top, to drooping left
        L = rng.uniform(14.0, 17.5) * (0.85 if 70 < math.degrees(a) < 110 else 1.0)
        droop = 0.22 * L * abs(math.cos(a))
        pts = [hub, (hub[0] + math.cos(a) * L * 0.5, hub[1] + math.sin(a) * L * 0.5 + 1.0),
               (hub[0] + math.cos(a) * L, hub[1] + math.sin(a) * L - droop)]
        spine = LineString(HM.open_spline(pts, 8))
        blade = unary_union([spine.interpolate(t, normalized=True).buffer(0.9 + 3.2 * t * (1.25 - t), 12)
                             for t in np.linspace(0.05, 1.0, 14)])
        fronds.append((k, blade, spine))
    head = unary_union([b for _, b, _ in fronds] + [Point(*hub).buffer(3.6)])
    for k, b, sp in sorted(fronds, key=lambda t: abs(math.cos(math.radians(-35 + t[0] * 250 / 12)))):
        col = SAGE_DK if k % 2 else SAGE
        A.fill(b, col)
        A.shade(sp.buffer(0.35), 0.7)
        A.shade(b.difference(affinity.translate(b, 0, 0.9)), 0.8)
    A.noise(head, 0.18, 0.7, seed)
    A.fill(Point(*hub).buffer(3.0), (120, 104, 70))
    A.ink(unary_union([trunk, skirt]), 0.3)
    A.ink(head, 0.36)
    return unary_union([trunk, skirt, head])


# ------------------------------------------------------------------ cars (side view, nose toward x-)
CARS = {
    # body outline points (length 1 = 50 mm, height in mm), wheel x (fractions), greenhouse
    "suv":     dict(L=50.0, body=[(0, 3.2), (0.6, 9.4), (5.5, 11.0), (12.0, 11.6), (16.5, 19.0), (43.0, 19.4),
                                  (48.6, 18.6), (50.0, 12.0), (50.0, 3.2)],
                    glass=[(15.2, 12.4), (18.5, 17.6), (42.0, 17.8), (47.0, 17.0), (47.4, 12.4)], wheels=(9.6, 40.6), r=4.4),
    "sedan":   dict(L=48.0, body=[(0, 3.4), (0.4, 8.6), (6.0, 10.0), (14.0, 10.6), (19.5, 16.4), (33.0, 16.6),
                                  (40.5, 11.6), (47.6, 10.8), (48.0, 3.4)],
                    glass=[(15.6, 11.4), (20.4, 15.4), (32.4, 15.6), (38.4, 11.4)], wheels=(9.0, 39.0), r=4.0),
    "minivan": dict(L=51.0, body=[(0, 3.2), (0.5, 9.6), (6.0, 11.0), (11.0, 12.6), (18.0, 20.6), (47.5, 20.8),
                                  (50.6, 18.6), (51.0, 3.2)],
                    glass=[(13.4, 13.0), (19.0, 19.2), (47.6, 19.2), (49.0, 17.6), (49.0, 13.0)], wheels=(9.4, 42.0), r=4.2),
    "pickup":  dict(L=56.0, body=[(0, 3.4), (0.5, 10.6), (7.0, 12.0), (13.0, 12.6), (16.6, 20.0), (29.5, 20.2),
                                  (31.0, 13.4), (56.0, 13.4), (56.0, 3.4)],
                    glass=[(15.6, 13.4), (18.0, 18.8), (28.6, 18.8), (29.4, 13.4)], wheels=(10.6, 45.6), r=4.6),
}


def car(A, kind, x0, by, col, flip=False):
    spec = CARS[kind]
    L = spec["L"]
    raw = Polygon([(x0 + x, by + y) for x, y in spec["body"]]).buffer(0)
    body = raw.buffer(-1.6, join_style=1).buffer(1.6, join_style=1).buffer(0.5).buffer(-0.5)   # rounded corners
    wheels = [Point(x0 + wx, by + spec["r"] - 0.6).buffer(spec["r"], 40) for wx in spec["wheels"]]
    arches = [Point(x0 + wx, by + spec["r"] - 0.6).buffer(spec["r"] + 0.9, 40) for wx in spec["wheels"]]
    glass = Polygon([(x0 + x, by + y) for x, y in spec["glass"]]).buffer(0.7).buffer(-0.7)
    shadow = G.ellipse(x0 + L / 2, by - 0.2, L * 0.55, 1.6)
    A.tint(shadow, (40, 36, 32), 0.55)
    A.vgrad(body, shade(col, 0.16), shade(col, -0.22))
    A.shade(unary_union(arches).intersection(body), 0.35)
    bt = body.bounds[3]
    A.fill(glass, (52, 62, 74))
    A.grad(glass, [(glass.bounds[3], (118, 140, 162)), (glass.bounds[1], (44, 52, 62))])
    A.tint(Polygon([(x0 + L * 0.42, by + 11), (x0 + L * 0.5, by + 11), (x0 + L * 0.58, by + bt), (x0 + L * 0.5, by + bt)])
           .intersection(glass), (255, 255, 255), 0.14)
    gx = [p[0] for p in spec["glass"]]
    for k in (0.42, 0.7):
        xx = x0 + gx[0] + (gx[-1] - gx[0]) * k
        A.fill(box(xx - 0.5, by + 10, xx + 0.5, by + bt).intersection(glass.buffer(0.2)), shade(col, -0.35))
        A.shade(box(xx - 0.2, by + 3.5, xx + 0.2, by + 10.6).intersection(body), 0.6)              # door gaps
    A.fill(box(x0 + 0.2, by + 6.6, x0 + 2.8, by + 8.6).intersection(body), (250, 244, 220))    # headlight
    A.fill(box(x0 + L - 1.6, by + 7.0, x0 + L - 0.2, by + 10.2).intersection(body), (176, 74, 60))
    A.fill(box(x0 + 2.0, by + 3.4, x0 + L - 2.0, by + 4.4).intersection(body), shade(col, -0.45))
    for wv in wheels:
        c = wv.centroid
        A.fill(wv, (34, 34, 36))
        A.fill(Point(c.x, c.y).buffer(spec["r"] * 0.56, 32), (196, 198, 204))
        A.shade(Point(c.x, c.y).buffer(spec["r"] * 0.56, 32).difference(Point(c.x - 0.5, c.y + 0.5).buffer(spec["r"] * 0.5)), 0.7)
        A.fill(Point(c.x, c.y).buffer(0.8, 16), (90, 92, 96))
    A.ink(body, 0.3)
    A.ink(glass, 0.24)
    return unary_union([body] + wheels)


# ====================================================================== composition
def compose(o):
    """Returns dict piece -> (outline in ART coords, Art ops) plus fit info."""
    # ---- house: natural size, then fitted into the art box
    HA, hsol, anc = house(o)
    hb = hsol.bounds
    tree_room = 34.0 if o["tree"] != "none" else 10.0
    avail_w = AW - tree_room - 8.0
    s = min(avail_w / (hb[2] - hb[0]), (HOUSE_TOP - GY - 2.0) / hb[3], 1.25)
    if o["tree_side"] == "left":
        hx = AW - 6.0 - (hb[2] - hb[0]) * s
    else:
        hx = 6.0
    if o["tree"] == "none":
        hx = (AW - (hb[2] - hb[0]) * s) / 2

    def fit(g):
        return affinity.translate(affinity.scale(affinity.translate(g, -hb[0], 0), s, s, origin=(0, 0)), hx, GY)

    def fy(y):
        return y * s + GY
    for op in HA.ops:
        if "cell" in op:
            op["cell"] *= s
    HA.map(fit, fy)
    hsol = fit(hsol)
    doorx = hx + (anc["door"] - hb[0]) * s
    gar = None
    if "garage" in anc:
        gar = (hx + (anc["garage"][0] - hb[0]) * s, hx + (anc["garage"][1] - hb[0]) * s)

    # ---- house layer: ground band (gravel yard, drive, walk, plants) + the house
    L2 = Art()
    ground = box(0, 0, AW, GY + 0.6)
    L2.fill(ground, GRAVEL)
    L2.noise(ground, 0.10, 0.8, 41)
    L2.tint(box(0, GY - 3, AW, GY + 0.6), (176, 150, 116), 0.22)
    if gar:
        drive = Polygon([(gar[0] - 1.0, GY), (gar[1] + 1.0, GY), (gar[1] + 9.0, 0), (gar[0] - 9.0, 0)])
        L2.grad(drive, [(GY, (214, 210, 202)), (0, (232, 228, 220))])
        L2.noise(drive, 0.05, 1.5, 3)
        mid = (gar[0] + gar[1]) / 2
        L2.shade(line([(mid, GY), (mid, 0)], 0.4), 0.82)
        L2.shade(line([(gar[0] - 5.0, GY / 2), (gar[1] + 5.0, GY / 2)], 0.4).intersection(drive), 0.82)
        L2.shade(drive.difference(affinity.translate(drive, 0.0, -0.8)), 0.9)
    walk_top = doorx
    walk = Polygon([(walk_top - 5.0, GY), (walk_top + 5.0, GY), (walk_top + 5.5, 0), (walk_top - 5.5, 0)])
    if gar and min(abs(walk_top - gar[0]), abs(walk_top - gar[1])) < 40:
        edge = gar[0] + 1.0 if walk_top < gar[0] else gar[1] - 1.0
        walk = unary_union([box(walk_top - 4.5, GY - 12.0, walk_top + 4.5, GY),
                            bar(walk_top, GY - 12.0, edge, GY - 5.5)])
    L2.fill(walk, (196, 172, 140))
    wb = walk.bounds
    pav = [line([(wb[0] - 1, y), (wb[2] + 1, y)], 0.35) for y in np.arange(1.5, GY, 3.0)]
    pav += [line([(x, 0), (x, GY)], 0.35) for x in np.arange(wb[0] + 1.0, wb[2], 3.4)]
    L2.shade(unary_union(pav).intersection(walk), 0.86)
    L2.extend(HA)
    hb2 = hsol.bounds
    L2.shade(box(hb2[0] + 2, GY - 1.6, hb2[2] - 2, GY + 0.2).difference(gar and box(gar[0], 0, gar[1], GY + 1)
                                                                          or Polygon()), 0.68)
    # foundation planting: boulders, sage, agave, barrels (between the windows and beside the garage)
    plants = []
    xs_free = []
    x = hb2[0] + 4.0
    while x < hb2[2] - 4.0:
        if not (gar and gar[0] - 4 < x < gar[1] + 4) and abs(x - doorx) > 11:
            xs_free.append(x)
        x += 9.0
    for i, x in enumerate(xs_free):
        if i % 3 == 0:
            plants.append(sage_bush(L2, x, GY - 2.0, 11.0, 9.0, 100 + i))
        elif i % 3 == 1:
            plants.append(agave(L2, x, GY - 1.5, 7.5, 200 + i))
        else:
            plants.append(boulder(L2, x, GY - 2.4, 9.0, 5.5, 300 + i))
            plants.append(barrel(L2, x + 5.0, GY - 2.6, 2.4, 301 + i))
    for i, x in enumerate((AW * 0.08, AW * 0.30, AW * 0.55)):
        if not (gar and gar[0] - 12 < x < gar[1] + 12) and abs(x - doorx) > 10:
            boulder(L2, x, 9.0 + (i % 2) * 3, 10.0, 6.0, 400 + i)
    house_outline = unary_union([ground, hsol] + plants).buffer(0.3).buffer(-1.3).buffer(1.0)
    house_outline = max(G.polys(house_outline), key=lambda q: q.area)
    house_outline = Polygon(house_outline.exterior).simplify(0.05).intersection(box(0, 0, AW, HOUSE_TOP))

    # ---- yard layer (front): sidewalk, boulders, plants, the car
    L3 = Art()
    walkw = box(0, 0, AW, 6.0)
    L3.grad(walkw, [(6.0, (226, 222, 214)), (0, (204, 200, 192))])
    L3.noise(walkw, 0.05, 1.0, 51)
    L3.shade(unary_union([line([(x, 0), (x, 6.0)], 0.35) for x in np.arange(12, AW, 22)]), 0.78)
    L3.shade(box(0, 5.4, AW, 6.0), 1.15)
    L3.fill(box(0, 5.85, AW, 6.2), INK)
    yard = [walkw]
    tree_x = 31.0 if o["tree_side"] == "left" else AW - 31.0
    spots = []
    if gar:
        car_kind = o["car"]
    else:
        car_kind = o["car"]
    car_g = None
    if car_kind != "none":
        L = CARS[car_kind]["L"] * s / 1.1
        L = min(L, 62.0)
        cs = L / CARS[car_kind]["L"]
        if gar:
            cx0 = (gar[0] + gar[1]) / 2 - L / 2
        else:
            cx0 = (doorx - L - 16.0) if doorx > AW / 2 else (doorx + 16.0)
            cx0 = min(max(cx0, 8.0), AW - L - 8.0)
            pad = box(cx0 - 3.0, 0, cx0 + L + 3.0, GY * 0.55)              # parking pad on the house layer
            L2.ops.insert(5, dict(kind="grad", g=pad, stops=[(GY * 0.55, (214, 210, 202)), (0, (232, 228, 220))]))
        CA = Art()
        car_g = car(CA, car_kind, 0.0, 0.0, CAR[o["car_colour"]])
        mapf = lambda g: affinity.translate(affinity.scale(g, cs, cs, origin=(0, 0)), cx0, 3.2)   # noqa: E731
        for op in CA.ops:
            if "cell" in op:
                op["cell"] *= cs
        CA.map(mapf, lambda y: y * cs + 3.2)
        car_g = mapf(car_g)
        if o["tree_side"] == "right":                        # nose away from the tree side
            m2 = lambda g: affinity.scale(g, -1, 1, origin=(cx0 + L / 2, 0))   # noqa: E731
            CA.map(m2, lambda y: y)
            car_g = m2(car_g)
        L3.extend(CA)
        yard.append(car_g)
        spots.append((cx0 - 2, cx0 + L + 2))
    free = lambda x, w: all(x + w < a or x - w > b for a, b in spots) and abs(x - tree_x) > 9   # noqa: E731
    items = [(0.10, "boulder"), (0.17, "barrel"), (0.30, "agave"), (0.40, "boulder"), (0.47, "barrel"),
             (0.86, "agave"), (0.93, "boulder"), (0.66, "sage"), (0.76, "boulder")]
    for i, (fx, kind) in enumerate(items):
        x = AW * fx
        if not free(x, 6):
            continue
        if kind == "boulder":
            yard.append(boulder(L3, x, 5.2, 13.0, 8.0, 500 + i))
        elif kind == "barrel":
            yard.append(barrel(L3, x, 5.0, 3.4, 510 + i))
        elif kind == "agave":
            yard.append(agave(L3, x, 5.2, 11.0, 520 + i))
        else:
            yard.append(sage_bush(L3, x, 5.2, 14.0, 10.0, 530 + i))
    yard_outline = unary_union(yard).buffer(0.4).buffer(-1.4).buffer(1.0)
    yard_outline = max(G.polys(yard_outline), key=lambda q: q.area)
    yard_outline = Polygon(yard_outline.exterior).simplify(0.05)
    yard_outline = yard_outline.intersection(box(-1, 0, AW + 1, YARD_TOP))

    # ---- tree layer (same depth as the yard; abuts it)
    L4, tree_outline = Art(), None
    if o["tree"] != "none":
        th = 118.0 if o["tree"] == "palo_verde" else 128.0
        tg = palo_verde(L4, tree_x, 5.0, th) if o["tree"] == "palo_verde" else fan_palm(L4, tree_x, 5.0, th)
        tg = tg.buffer(0.3).buffer(-1.3).buffer(1.0)
        tg = tg.difference(yard_outline.buffer(0.4))
        tg = max(G.polys(tg), key=lambda q: q.area)
        tg = Polygon(tg.exterior).simplify(0.05)
        tree_outline = tg

    # ---- sky
    sky_outline = G.arch_top(AW, AH, 0, 0, rise=RISE)
    L1 = sky_art(o, sky_outline)
    return dict(sky=(sky_outline, L1), house=(house_outline, L2), yard=(yard_outline, L3),
                tree=(tree_outline, L4), scale=s, garage=gar, door=doorx)


# ------------------------------------------------------------------ walnut frame + strut
def panel_shape():
    sky = affinity.translate(G.arch_top(AW, AH, 0, 0, rise=RISE), OX, OY)
    outer = unary_union([sky.buffer(BORDER, quad_segs=24), G.rrect(PW, OY + 30, 8.0, 0, 0)])
    outer = outer.intersection(box(0, 0, PW, 1e3))
    outer = Polygon(outer.exterior).simplify(0.05)
    sw, sh = SLOT[0] + SLOT_CLEARANCE, SLOT[1] + SLOT_CLEARANCE
    slot = box(PW / 2 - sw / 2, SLOT_Y, PW / 2 + sw / 2, SLOT_Y + sh)
    return outer.difference(slot)


def _fit_text(s, font, cap, y, tracking, max_w):
    g = G.text(s, font, cap, PW / 2, y, "center", tracking=tracking)
    w = g.bounds[2] - g.bounds[0] if not g.is_empty else 0
    if w > max_w:
        k = max_w / w
        cap, tracking = cap * k, tracking * k
        g = G.text(s, font, cap, PW / 2, y, "center", tracking=tracking)
    gb = g.bounds                                   # re-centre on the ink (trailing tracking)
    return affinity.translate(g, PW / 2 - (gb[0] + gb[2]) / 2, 0), cap


def engraving(o):
    """Two-line type lock-up on the bottom rail: the address in Fraunces SemiBold (display serif, title
    case, the hero line), and HOME SINCE <year> in tracked Josefin caps under it. A full `text` override
    stays one line in the serif."""
    max_w = PW - 30
    if o["text"]:
        return _fit_text(o["text"], "display", CAP + 0.8, TEXT_Y - 2.0, 0.4, max_w)
    addr = " ".join(w if w.isdigit() else w.capitalize() for w in o["address"].split())
    hero, cap = _fit_text(addr, "display", CAP + 1.2, 17.0, 0.35, max_w)
    sub, _ = _fit_text(f"HOME SINCE {o['since']}".upper(), "engrave_sans", 4.2, 7.6, 1.7, max_w)
    rule_y = 9.7
    sb = sub.bounds
    rules = unary_union([box(sb[0] - 16.0, rule_y - 0.5, sb[0] - 5.0, rule_y + 0.5),
                         box(sb[2] + 5.0, rule_y - 0.5, sb[2] + 16.0, rule_y + 0.5)])
    return unary_union([hero, sub, rules]), cap


def strut_shape():
    """Easel strut in its own plane: x = depth behind the walnut (tab at x < 0), y = height (pre-lean)."""
    th = math.tan(math.radians(LEAN))
    D, Ht = 62.0, 118.0
    pts = [(0.0, 0.0), (D, D * th), (D, D * th + 7.0)]
    pts += HM.open_spline([(D - 4.0, D * th + 12.0), (28.0, 60.0), (10.0, Ht - 16.0), (5.0, Ht - 2.0)], 8)
    pts += [(0.0, Ht), (0.0, SLOT_Y + SLOT[1]), (-TW, SLOT_Y + SLOT[1]), (-TW, SLOT_Y), (0.0, SLOT_Y)]
    g = Polygon(pts).buffer(0)
    return g


# ------------------------------------------------------------------ build (geometry + prints)
UV_TEX_PX = 7.0


def spacer_shape(house_outline):
    """Unprinted spacer hidden behind the house layer: its outline inset 4 mm, smoothed (short cut path)."""
    g = house_outline.buffer(-4.0).intersection(box(-1, -1, AW + 1, GY + 24.0)).buffer(-6.0).buffer(6.0)
    g = max(G.polys(g), key=lambda q: q.area)
    return Polygon(g.exterior).simplify(2.5)


def to_panel(g):
    return affinity.translate(g, OX, OY) if g is not None else None


def pieces(o):
    C = compose(o)
    out = {}
    for key, part in (("sky", "sky_layer"), ("house", "house_layer"), ("yard", "yard_layer"), ("tree", "tree_layer")):
        outline, art = C[key]
        if outline is None:
            continue
        out[part] = (outline, art)
    return out, C


def render_piece(outline, art, px, path=None, bleed=1.0):
    b = outline.buffer(bleed).bounds
    cv = Canvas(b, px).paint(art.ops)
    im = cv.image(clip=outline.buffer(bleed))
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path, dpi=(px * 25.4, px * 25.4))
    return im, b


def write_prints(P, write_prod=True):
    uvdir = os.path.join(R.ROOT if hasattr(R, "ROOT") else os.path.join(HERE, "..", ".."), "05_3D_Models", SLUG, "uv")
    uvdir = os.path.abspath(uvdir)
    meta = {"uv": {}, "tints": {}}
    for name, (outline, art) in P.items():
        pg = to_panel(outline)
        moved = Art()
        moved.ops = [dict(op) for op in art.ops]
        moved.map(to_panel, lambda y: y + OY)
        im, b = render_piece(pg, moved, UV_TEX_PX, os.path.join(uvdir, f"{name}.png"), bleed=0.0)
        meta["uv"][name] = {"file": f"{name}.png", "bounds": list(pg.bounds), "trans": 0.0}
        if write_prod:
            render_piece(pg, moved, 600 / 25.4,
                         os.path.join(R.PROD_DIR, SLUG, "uv_print", f"{name}_UVPRINT_600dpi.png"), bleed=1.0)
    os.makedirs(uvdir, exist_ok=True)
    json.dump(meta, open(os.path.join(uvdir, "post.json"), "w", encoding="utf-8"), indent=1)


def proof(o, P, path, px=6.0):
    """Front-view proof: walnut panel, engraving, the layers with small depth shadows."""
    pan = panel_shape()
    eng, _ = engraving(o)
    cv = Canvas(pan.bounds, px, bg=(246, 244, 240))
    A = Art()
    A.fill(pan, (104, 70, 48))
    A.noise(pan, 0.10, 0.9, 77)
    A.shade(eng, 0.55)
    for name, depth in (("sky_layer", 1.0), ("house_layer", 3.0), ("yard_layer", 1.6), ("tree_layer", 2.2)):
        if name not in P:
            continue
        outline, art = P[name]
        pg = to_panel(outline)
        A.tint(affinity.translate(pg, depth * 0.7, -depth), (20, 14, 10), 0.35)
        moved = Art()
        moved.ops = [dict(op) for op in art.ops]
        moved.map(to_panel, lambda y: y + OY)
        clip = pg
        for op in moved.ops:
            op["g"] = op["g"].intersection(clip)
        A.extend(moved)
    cv.paint(A.ops)
    im = cv.image(clip=Polygon(pan.exterior), bg=(246, 244, 240))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return im


# ------------------------------------------------------------------ gang layout (2 orders per 305 x 508 sheet)
def gang(order_pieces):
    """order_pieces: [(oid, {part: outline_art_coords})]. Sheet landscape 508 (x) x 305 (y).
    Each order is a column 196 wide: sky, house, yard stacked; the trees go in the 104 mm strip at the right.
    Returns [(sheet_index, [(oid, part, placed_outline, dx, dy)])]."""
    sheets, cur, slot = [], [], 0
    gap = 3.0
    for oid, P in order_pieces:
        if slot == PER_SHEET:
            sheets.append(cur)
            cur, slot = [], 0
        x = gap + slot * (AW + gap)
        y = gap
        for name in ("sky_layer", "house_layer", "yard_layer"):
            g = P.get(name)
            if g is None:
                continue
            b = g.bounds
            dx, dy = x - b[0], y - b[1]
            cur.append((oid, name, affinity.translate(g, dx, dy), dx, dy))
            y += b[3] - b[1] + gap
        if y - gap > SHEET[0] - gap:
            raise ValueError(f"{oid}: printed column {y:.0f} mm is taller than the sheet")
        t = P.get("tree_layer")
        if t is not None:
            b = t.bounds
            tx = gap + PER_SHEET * (AW + gap)
            ty = gap + slot * (SHEET[0] / 2)
            if b[2] - b[0] > SHEET[1] - tx - gap or b[3] - b[1] > SHEET[0] / 2 - gap:
                raise ValueError(f"{oid}: tree {b[2] - b[0]:.0f} x {b[3] - b[1]:.0f} mm does not fit its gang slot")
            dx, dy = tx - b[0], ty - b[1]
            cur.append((oid, "tree_layer", affinity.translate(t, dx, dy), dx, dy))
        slot += 1
    if cur:
        sheets.append(cur)
    return sheets


# ------------------------------------------------------------------ cost
UV_SETUP, UV_SQFT = costing.UV_SETUP, costing.UV_SQFT
GLUE = 0.40            # ESTIMATE: 10 ml wood glue sachet
BOX = 4.50             # ESTIMATE: rigid mailer 11 x 10 in + tissue + care card
PRICE = 129.0


def print_sqft(P):
    return sum(o_.area for o_, _ in P.values()) / 92903.04


TOUCH = [
    ("Pick the house options from the customer's photo, write the CSV row (address, since, options); check the "
     "proof PNG with the customer", "Andrew", "~5 min per order. An order form with the options + a live proof "
     "would remove most of it; a real 'drawn from your photo' service needs an illustrator (see notes)"),
    ("Run `python kit_our_house_portrait.py --csv orders.csv`: per-order proofs + 2 orders per 305 x 508 print "
     "sheet (600 dpi print PNG + cut SVG/DXF on one registration)", "Andrew", "Seconds"),
    ("UV print the birch sheets, then cut on the same registration; cut the struts", "Pololu",
     "One $50 layout per 2 orders: hold single orders for the weekly print run"),
    ("Cut + engrave the walnut frame panel", "Ponoko", "Batch 10-20 panels per sheet order"),
    ("Pack the 5 birch parts + walnut panel + glue sachet; ship flat", "Pololu (Ponoko ships walnut to Pololu)",
     "Two vendors meet in one box: ask Ponoko to ship walnut panels to Pololu in bulk"),
    ("Glue the layers, push the strut in", "Customer", "15 min + 1 h glue"),
]

NOTES_HEAD = """Round 15 kit #205, built from the WRITTEN concept (no concept image). No Codex, no image API: every shape is drawn here as shapely geometry (Catmull-Rom splines for the tree, plants, boulders, mountains, car; boxes and polygons for the architecture) and painted by a small numpy raster painter.

**Polish pass (2026-10-31, Andrew: "looks AI").** One architectural-illustration manner throughout: flat fills (no value-noise speckle, no glows, no glossy gradients; only the sky keeps a soft two-tone wash), fine ink-navy linework (0.25-0.4 mm, UV printed) round every mass, window, door, plant and the car, a limited muted palette (cream, sage, terracotta roof, ochre-pale accents, ink navy), and a final 16% desaturate + cream wash on every print. Removed: cartoon clouds, the glowing sun (now one flat pale disc low behind the hills), gravel/blossom/sage-bloom confetti, window gloss streaks. The palo verde is now a stylised silhouette (7 smooth canopy lobes, a darker underside band, 5 clean limbs): it also cuts a much shorter, smoother outline. Type: the engraving is a two-line lock-up, the address in Fraunces SemiBold (`display`) over tracked Josefin caps (`engrave_sans`) "HOME SINCE <year>" between two short rules; the house number plaque uses Fraunces. No Windows fonts.

**What it is.** A shelf picture of the family's own house, 3 layers deep. Back: an arch-topped sky (birch 3, UV): a calm wash, a flat low sun disc and two flat hill ranges. Middle: the house (birch 3, UV, on a hidden unprinted birch 3 spacer so every printed part shares one 3 mm print layout) cut along its roofline, standing in its gravel yard with the drive and front walk. Front: the front yard (birch 3, UV): sidewalk, boulders, agave, golden barrels, Texas sage and the family car in the drive; plus the tree (birch 3, UV), a palo verde whose silhouette canopy breaks out of the arch over the walnut. The walnut panel (Ponoko 3.2 mm) is the frame: a 20 mm walnut border round the arch, the address (Fraunces) and HOME SINCE line (Josefin caps) engraved on the bottom rail. A birch easel strut, tab glued into a hidden slot behind the sky, leans it back 10 deg.

**Reuse.** `kit_house_suncatcher` is imported, not edited: its `shade`/`spline` helpers, DOOR palette and option-check pattern. Its stained-glass `house_scene()` is NOT reused for the picture: it builds glass pieces outlined by leading, which can't become a warm illustration, so `house()` here is a new desert-modern drawer (stucco texture + foam trim bands, S-tile courses with barrel highlights and hip caps or shingles or a flat parapet, framed windows with grids, sky reflections and sills, an arched recessed entry with lanterns + printed house number, ledgestone veneer, a carriage garage door, eave/step/foundation shadows).

**Honest limits.** "Drawn from their photo" = picked from options (1-2 storeys, tile/shingle/flat roof, garage side, 1-4 windows, 6 colour sets, tree, car type + colour, sky). A Las Vegas tract house is well served; a Victorian, a ranch with a porch, or a house with a bay window is only approximated. A truly custom portrait needs an illustrator ($15-30 per house on Fiverr-type services) - the print/cut pipeline here accepts any 3-layer artwork. The car is generic (no make/model, no badges).

**Print.** Pololu UV prints full colour on birch (white underbase under the colour so it stays bright; the grain shows faintly in the lightest areas), then cuts on the same registration. Files: `uv_print/<layer>_UVPRINT_600dpi.png`, 1 mm bleed outside the cut line.

**Vendor split.** Pololu: the 4 printed birch layers (UV print + cut), the hidden spacer and the birch strut (birch and UV printing only exist at Pololu). Ponoko: the walnut frame panel, engraved (Pololu has no walnut). Ponoko ships the walnut panels to Pololu in bulk; Pololu packs. The glue sachet is a drop-shipped stock item."""


def build(o, write=True):
    P, C = pieces(o)
    if write:
        write_prints(P)
        proof(o, P, os.path.join(R.PROD_DIR, SLUG, "uv_print", "proof_front-view.png"))
    return P, C


@product
def our_house_portrait(**kw):
    o = options(**kw)
    P, C = build(o)
    pan = panel_shape()
    eng, cap = engraving(o)
    x_left = -PW / 2
    parts = [Part("frame_panel", WAL, pan, engrave=eng, poses=[upright(x_left, 0.0, 0.0)],
                  note="Walnut 3.2 mm (Ponoko): the frame. Engrave the address line on the front, then cut. The "
                       f"{SLOT[1]:.0f} mm slot behind the sky takes the strut tab.")]
    order = [("sky_layer", -TW, "Sky (back layer)"), ("house_layer", -TW - 2 * T3, "House (middle layer)"),
             ("yard_layer", -TW - 3 * T3, "Front yard + car (front layer)"),
             ("tree_layer", -TW - 3 * T3, "Tree (front layer)")]
    for name, yb, label in order:
        if name not in P:
            continue
        outline = to_panel(P[name][0])
        parts.append(Part(name, B3, outline, photo=outline.buffer(-0.01), poses=[upright(x_left, yb, 0.0)],
                          note=f"{label}: {model.MATERIALS[B3]['label']}. UV print the front (uv_print/{name}_"
                               "UVPRINT_600dpi.png, 1 mm bleed), then cut on the same registration."))
    parts.append(Part("house_spacer", "birch_3", to_panel(spacer_shape(P["house_layer"][0])),
                      poses=[upright(x_left, -TW - T3, 0.0)],
                      note="Hidden spacer, birch 3 mm, unprinted: glued between the sky and the house layer so the "
                           "house stands 6 mm proud of the sky (and the tree canopy floats 6 mm over it)."))
    st = strut_shape()
    parts.append(Part("easel_strut", "birch_3", st, poses=[Pose((-T3 / 2, 0.0, 0.0), (90, 0, 90))],
                      note="Easel strut, birch 3 mm, unprinted: its tab is glued into the walnut slot; the frame "
                           f"leans back {LEAN:.0f} deg."))
    line_ = address_line(o)
    sq = print_sqft(P)
    hw = GLUE + sq * UV_SQFT + UV_SETUP / PER_SHEET
    pts = [g.bounds for g in [pan]]
    W, Hh = pts[0][2] - pts[0][0], pts[0][3] - pts[0][1]
    summary = (f"Our House layered portrait \"{line_}\": {W:.0f} x {Hh:.0f} mm ({W / 25.4:.1f} x {Hh / 25.4:.1f} in) "
               f"arch-topped walnut frame, 3 depth layers of UV-printed birch (sky; the house cut to its roofline; "
               f"front yard with the family car + a {o['tree'].replace('_', ' ')}), ~16 mm deep, leaning back "
               f"{LEAN:.0f} deg on a birch easel strut. Desert-modern house from options "
               f"({o['stories']}-storey, {o['roof']} roof, garage {o['garage']}, {o['door_colour']} door, "
               f"{o['car_colour']} {o['car']}).")
    prod = Product(
        SLUG, "Our House Layered Portrait", PRICE, "family", summary, parts, components=[],
        camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet, 10 ml (Titebond II or similar)"],
        assembly=[
            "Peel any masking. Lay the walnut frame face down on a towel and push the strut's tab into the slot "
            "from the back with a dot of glue; check it stands square to the panel.",
            "Turn the frame face up. Spread thin glue lines (not to the edges) on the back of the SKY layer and lay "
            "it in the arch, 20 mm walnut showing all round. Press for a minute.",
            "Glue the HOUSE layer (the thick one) on the sky, bottom edges flush with the sky's bottom edge.",
            "Glue the FRONT YARD layer (sidewalk + car) on the house layer, bottom edges flush.",
            "Glue the TREE so its trunk foot meets the top of the sidewalk; its canopy overhangs the sky and the "
            "walnut (glue only where it touches the house layer).",
            "Lay it face up for 1 hour under a light book on a cloth (not on the tree). Then stand it on the strut.",
            "Care: dust with a soft dry brush. Keep out of all-day direct sun so the print stays bright.",
        ],
        sample_text=line_,
        personalization=("Address (Fraunces, up to ~30 characters at 7.4 mm caps) over \"HOME SINCE <YEAR>\" "
                         "(Josefin caps), or one free line, house number on the entry, and the house options: storeys, roof (tile / shingle / "
                         "flat), garage side, windows, wall / trim / roof / door / garage colours, tree (palo verde / "
                         "fan palm / none) and side, car (SUV / sedan / minivan / pickup / none) + colour, sky, "
                         "mountains. The customer uploads ONE straight-on photo of the house (and of the car); we "
                         "pick the options and send the proof PNG before printing."),
    )
    prod._hw_cost = hw
    prod._max_mm = max(W, Hh)
    market = ("custom illustrated house portraits on Etsy: printed/digital $25-60; layered or 3D wood house "
              "portraits $69-129 (price guide), premium multi-layer framed pieces $120-180")
    hwn = (f"(UV print {sq:.2f} sq ft x ${UV_SQFT:.0f} = ${sq * UV_SQFT:.2f}; UV setup ${UV_SETUP:.0f} / {PER_SHEET} "
           f"orders per ganged sheet; glue ${GLUE:.2f}) ")
    head = NOTES_HEAD + (f"\n\n**This build.** {W:.0f} x {Hh:.0f} mm, address line {cap:.1f} mm caps, house drawn at "
                         f"{C['scale']:.2f}x. Options: " + ", ".join(f"{k}={v}" for k, v in o.items()
                                                                  if k not in ('text',)) + ".")
    prod = H2.finish(prod, PRICE, head, TOUCH, box=BOX, market=market, hw_note=hwn)
    import r13_xmas_a as XA
    p50 = XA.price_for(prod, 0.5, 10, BOX)
    one = R.cost_per_unit(prod, 10, PRICE, BOX) + UV_SETUP * (1 - 1 / PER_SHEET)
    prod.process_notes += (
        f"\n\n**Price decision.** ${PRICE:.0f} is the top of the $69-129 guide for layered wood house portraits "
        f"(this one is 3 printed layers + a real walnut frame, so it sits at the top). It MISSES 50%: 50% needs "
        f"${p50:.0f} at batch 10. Where the money goes: the $50 UV setup shared by only 2 orders (a 305 x 508 "
        f"layout holds 2 orders' 4 printed parts), {sq:.2f} sq ft of print, and costing.py's $/inch cut rates on "
        f"the tree / house outlines and the walnut arch. Cuts already made: walnut 3.2 not 6.4 (frame is a "
        f"panel with a border, not a moulding), no spacer rings (one small hidden spacer behind the house only), a strut "
        f"instead of a walnut foot, no engraved border line. Options for Andrew: (a) list at ${math.ceil(p50)} (50%; still inside the $120-180 band for framed multi-layer pieces); "
        f"(b) get a Pololu machine-time quote (the $/inch rates are proxies); (c) if Pololu's 24 x 16.5 in bed "
        f"takes 2 sheets per setup, 4 orders share $50 (+~6 points). A lone rush order carries the whole $50 "
        f"(cost ~${one:.0f}).\n")
    return prod


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out, exist_ok=True)
    man, ok = [], []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        rec = {"row": i, "order_id": oid, "line": "", "cap_mm": "", "sheet": "", "status": ""}
        try:
            o = options(**{k: v for k, v in r.items() if k in DEFAULT})
            P, C = pieces(o)
            eng, cap = engraving(o)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        rec.update(line=address_line(o), cap_mm=f"{cap:.1f}",
                   status="OK" if cap >= 6.0 else "CHECK: address line shrunk below 6 mm caps")
        proof(o, P, os.path.join(out, f"{oid}__proof.png"))
        od = os.path.join(out, oid)
        os.makedirs(od, exist_ok=True)
        R.write_part_files(Part("frame_panel", WAL, panel_shape(), engrave=eng), od, f"{oid}__frame_panel__walnut",
                           f"{SLUG} {oid} - walnut frame panel - {model.MATERIALS[WAL]['label']}")
        R.write_part_files(Part("house_spacer", "birch_3", spacer_shape(P["house_layer"][0])), od,
                           f"{oid}__house_spacer__birch3", f"{SLUG} {oid} - hidden spacer - birch 3 mm, unprinted")
        ok.append((oid, P))
        man.append(rec)
    try:
        sheets = gang([(oid, {k: v[0] for k, v in P.items()}) for oid, P in ok])
    except ValueError as e:
        print("GANG ERROR:", e)
        sheets = []
    arts = {oid: P for oid, P in ok}
    px = 600 / 25.4
    for si, sh in enumerate(sheets, 1):
        for mat in (B3,):
            items = list(sh)
            tag = "birch3"
            shape = unary_union([it[2] for it in items])
            R.write_part_files(Part(f"sheet_{si:02d}_{tag}", mat, shape), out, f"sheet_{si:02d}__{tag}__cut",
                               f"{SLUG} - sheet {si} {tag} - {model.MATERIALS[mat]['label']}")
            cv = Canvas((0, 0, SHEET[1], SHEET[0]), px)
            for oid, name, g, dx, dy in items:
                moved = Art()
                moved.ops = [dict(op) for op in arts[oid][name][1].ops]
                moved.map(lambda gg, dx=dx, dy=dy: affinity.translate(gg, dx, dy), lambda yy, dy=dy: yy + dy)
                for op in moved.ops:
                    op["g"] = op["g"].intersection(g.buffer(1.0))
                cv.paint(moved.ops)
            cv.image(clip=shape.buffer(1.0)).save(os.path.join(out, f"sheet_{si:02d}__{tag}__UVPRINT_600dpi.png"),
                                                  dpi=(600, 600))
        for m in man:
            if any(it[0] == m["order_id"] for it in sh):
                m["sheet"] = f"{si:02d}"
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
        f.write(f"\n# {len(ok)} orders on {len(sheets)} UV sheet layout(s) (${UV_SETUP:.0f} each; birch 3 mm). "
                "Walnut panel + spacer per order folder; the easel strut is the same in every kit.\n")
    return out, man, len(sheets)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Our House portrait: per-order proofs + 2-up ganged print sheets")
    ap.add_argument("--csv", required=True, help="columns order_id, address, since, text, house_number + options")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man, ns = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:6]:7} {m['order_id']:10} {m['sheet']:4} {m['line']}")
    print(f"{ns} sheet(s) ->", out)
    sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
