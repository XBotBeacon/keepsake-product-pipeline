"""Kit (round 15, #199): family figure standees, "THE KIMS".

Concept (09_Ideabook/concepts/round15/PROMPT.md #199, written, no image): a row of 5 flat stand-up figures of
one family (mom, dad, two kids and the cat), illustrated from their photos, UV printed on 3 mm birch, cut to
outline, standing in a long walnut base engraved "THE KIMS". On a mantel.

Polish pass 2026-10-31 (ROUND 15 ART_DIRECTION): the chibi/sticker look is gone. One house illustration style
for every family: a flat folk-print manner (no outlines, no gradients, no cel shading), a limited muted palette
(ink navy, terracotta, sage, ochre, blush, cream, charcoal), small dot eyes, ~5-head adult proportions, tapered
limbs and posed characters (hands in pockets, hands clasped, waving, hands on hips, head tilts). The print
covers only the figure: a bare 2.4 mm birch margin is left round the art before the cut (no white sticker
border), so the material shows. Title engraved in Fraunces (geom.FONTS["display"]).

  figures  Baltic birch 3 mm, UV colour printed (Pololu) on the front only, cut 2.4 mm outside the art. A tab
           under each figure drops into a slot in the base. All of one order's figures are ONE ganged print
           layout (uv_print/figures_ganged_600dpi.png, transparent = unprinted birch); a 12 x 20 in bed holds
           ~3 families, which share the $50 setup.
  base     ONE walnut slab 6.4 mm (Ponoko), length scaling with the family. Two staggered slot lines (10 mm
           apart) so neighbours overlap a little, like a family photo. "THE KIMS" engraved along the front.
           4 felt pads under it.

The drawing is a PARAMETRIC CHARACTER BUILDER (no Codex, no font glyphs): each family member is a spec
    dict(kind="adult"|"teen"|"child"|"baby"|"cat"|"dog", build="broad"|"slim", skin=1..6, hair=<style>,
         hair_colour=<name>, outfit=<style>, top=<colour>, bottom=<colour>, shoes=<colour>, glasses=bool,
         beard=bool, smile="open"|"closed", pose="stand"|"wave"|"pockets"|"clasp"|"hips", tilt=<deg>,
         pattern="yoke"|"stripes"|"dots"|"collar", fur=..., belly=..., ears=..., collar=...)
See HAIR_STYLES, OUTFITS, POSES, SKIN, HAIR, COL below.

Personalisation (every field a parameter):  TITLE ("THE KIMS"), MEMBERS (2-8 specs, left to right).
CSV batch:  python kit_family_figure_standees.py --csv orders.csv [--name batch]
    columns: title, order_id, m1 ... m8 ; each member cell is "kind, key=value, key=value ..."
    e.g.  "adult, build=broad, hair=sidepart, hair_colour=black, skin=2, outfit=sweater, top=navy,
           bottom=khaki, glasses=yes, pose=pockets"

Blender (UV print on the front face only over the birch grain, birch edges and back; mantel scene; GLB):
    blender -b --factory-startup --python blender_build.py -- --no-render family-figure-standees
    blender -b --factory-startup --python kit_family_figure_standees.py -- --samples 64 family-figure-standees
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "family-figure-standees"


# ================================================================== Blender side
def _scene_mats(bpy):
    def principled(name, rgb, rough):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*rgb, 1)
        return m, m.node_tree, b

    # limewash plaster wall: warm greige with soft mottling + a faint bump
    wall, nt, b = principled("_plaster", (0.50, 0.46, 0.40), 0.9)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.44, 0.40, 0.345, 1)
    cr.color_ramp.elements[1].color = (0.56, 0.52, 0.46, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 120.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(nz2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # painted mantel (soft warm white, eggshell)
    mantel, _, _ = principled("_mantel_paint", (0.70, 0.67, 0.61), 0.55)
    glaze, _, _ = principled("_stoneware", (0.62, 0.58, 0.50), 0.35)
    stem, _, _ = principled("_stem", (0.20, 0.22, 0.14), 0.7)
    leaf, _, _ = principled("_leaf", (0.22, 0.27, 0.19), 0.6)
    return dict(wall=wall, mantel=mantel, glaze=glaze, stem=stem, leaf=leaf)


def _blender_scene(bpy, Vector, lo, hi):
    """A real setting instead of the studio sweep: a painted mantel against a limewash wall, a stoneware bud
    vase with a sprig, soft window daylight from the left."""
    import bmesh
    for o in list(bpy.data.objects):
        if o.name.startswith(("_backdrop", "_key", "_fill", "_rim")):
            bpy.data.objects.remove(o, do_unlink=True)
    M = _scene_mats(bpy)
    col = bpy.context.scene.collection

    def cube(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        o = bpy.context.active_object
        o.name = name
        o.scale = (x1 - x0, y1 - y0, z1 - z0)
        bpy.ops.object.transform_apply(scale=True)
        if bevel:
            m = o.modifiers.new("bev", "BEVEL")
            m.width = bevel
            m.segments = 3
        o.data.materials.append(mat)
        return o

    wall_y = hi.y + 0.085
    front = lo.y - 0.075
    cube("_mantel", -1.2, 1.2, front, wall_y, -0.05, 0.0, M["mantel"], 0.003)
    cube("_mantel_lip", -1.25, 1.25, front - 0.012, wall_y, -0.07, -0.05, M["mantel"], 0.004)
    cube("_wall", -2.5, 2.5, wall_y, wall_y + 0.02, -1.0, 1.6, M["wall"])
    # stoneware bud vase (lathe profile), right of the family
    prof = [(0.0, 0.0), (0.030, 0.0), (0.036, 0.012), (0.040, 0.040), (0.036, 0.070), (0.022, 0.092),
            (0.012, 0.104), (0.011, 0.118), (0.014, 0.123), (0.0, 0.123)]
    bm = bmesh.new()
    n = 48
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))
                      for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    me = bpy.data.meshes.new("_vase")
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    vase = bpy.data.objects.new("_vase", me)
    col.objects.link(vase)
    vx, vy = hi.x + 0.075, hi.y + 0.030
    vase.location = (vx, vy, 0.0)
    vase.scale = (0.85, 0.85, 0.85)
    me.materials.append(M["glaze"])
    # a sprig: three curved stems with small paired leaves
    import random
    rnd = random.Random(4)
    for k, (ang, h, lean) in enumerate(((-0.35, 0.25, -0.10), (0.15, 0.30, 0.02), (0.5, 0.22, 0.10))):
        cd = bpy.data.curves.new(f"_stem{k}", "CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.0012
        sp = cd.splines.new("BEZIER")
        sp.bezier_points.add(2)
        pts = [(vx, vy, 0.095), (vx + lean * 0.5 + 0.01 * ang, vy - 0.005, 0.11 + h * 0.5),
               (vx + lean + 0.03 * ang, vy - 0.01, 0.11 + h)]
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        so = bpy.data.objects.new(f"_stem{k}", cd)
        col.objects.link(so)
        cd.materials.append(M["stem"])
        for j in range(7):
            t = 0.25 + 0.11 * j
            p = Vector(pts[0]).lerp(Vector(pts[2]), t)
            p.x += lean * 0.5 * math.sin(math.pi * t) * 0.3
            for s in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1,
                                                     location=(p.x + s * 0.007, p.y, p.z + 0.002))
                lf = bpy.context.active_object
                lf.name = f"_leaf{k}_{j}_{s}"
                sz = 0.0085 * (1.15 - 0.5 * t)
                lf.scale = (sz, sz * 0.18, sz * 0.62)
                lf.rotation_euler = (rnd.uniform(-0.3, 0.3), s * 0.5, s * 0.6 + rnd.uniform(-0.2, 0.2))
                lf.data.materials.append(M["leaf"])
    # lights: big soft window light from front-left, low warm sun through it, cool sky bounce
    sc = bpy.context.scene
    w = sc.world
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.78, 0.82, 0.90, 1)
    bg.inputs["Strength"].default_value = 0.15
    ctr = (lo + hi) / 2

    def area(name, loc, energy, size, color):
        L = bpy.data.lights.new(name, "AREA")
        L.energy = energy
        L.shape = "RECTANGLE"
        L.size, L.size_y = size, size * 1.4
        L.color = color
        o = bpy.data.objects.new(name, L)
        col.objects.link(o)
        o.location = loc
        o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler()
    area("_window", Vector((-1.1, -0.75, 0.75)), 75, 1.0, (1.0, 0.97, 0.93))
    area("_bounce", Vector((0.9, -0.9, 0.25)), 10, 1.2, (0.93, 0.95, 1.0))
    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 1.1
    sun.angle = math.radians(6)
    sun.color = (1.0, 0.90, 0.78)
    so = bpy.data.objects.new("_sun", sun)
    col.objects.link(so)
    so.rotation_euler = (Vector((-0.9, -0.6, 0.55)).to_track_quat("Z", "Y")).to_euler()


def _blender_main():
    """UV print on each figure's FRONT face only (local +Z = world -Y when stood up), printed OVER the birch
    grain (transparent = bare birch); birch on the edges and the back. Mantel scene, preview render, GLB."""
    import bpy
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
        edge_mat = None
        for o in objs:
            if o.get("material", "").startswith("birch") and o.material_slots and o.material_slots[0].material:
                edge_mat = edge_mat or o.material_slots[0].material
        if edge_mat is not None:     # figures: vertical grain (cut along the grain) and a truer birch tone
            edge_mat = edge_mat.copy()
            edge_mat.name = "birch_figure"
            for nd in edge_mat.node_tree.nodes:
                if nd.bl_idname == "ShaderNodeTexWave":
                    nd.bands_direction = "X"
                elif nd.bl_idname == "ShaderNodeValToRGB":
                    els = nd.color_ramp.elements
                    els[0].color = (0.50, 0.35, 0.20, 1)
                    els[-1].color = (0.70, 0.54, 0.34, 1)
                    for e in els[1:-1]:
                        e.color = (0.63, 0.47, 0.29, 1)
            edge_mat.diffuse_color = (0.62, 0.46, 0.28, 1)
        uvm, glb_m, done = {}, {}, set()
        for o in objs:
            base = o.name.split(".")[0]
            info = meta.get("uv", {}).get(base)
            if info is None:
                continue
            me = o.data
            if me.name not in done:
                done.add(me.name)
                x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
                while me.uv_layers:
                    me.uv_layers.remove(me.uv_layers[0])
                uv = me.uv_layers.new(name="UVMap")
                for li, loop in enumerate(me.loops):
                    co = me.vertices[loop.vertex_index].co
                    uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
            if base not in uvm:
                # render material: the birch wood shader with the print mixed over it by the print's alpha
                m = edge_mat.copy()
                m.name = f"uvprint_{base}"
                nt = m.node_tree
                b = nt.nodes.get("Principled BSDF")
                wood_link = b.inputs["Base Color"].links[0]
                wood_out = wood_link.from_socket
                nt.links.remove(wood_link)
                uvn = nt.nodes.new("ShaderNodeUVMap")
                uvn.uv_map = "UVMap"
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                tex.interpolation = "Cubic"
                tex.extension = "CLIP"
                nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
                gam = nt.nodes.new("ShaderNodeGamma")
                gam.inputs["Gamma"].default_value = 1.2
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                nt.links.new(tex.outputs["Alpha"], mix.inputs["Factor"])
                nt.links.new(wood_out, mix.inputs[6])
                nt.links.new(gam.outputs["Color"], mix.inputs[7])
                nt.links.new(mix.outputs[2], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.62
                b.inputs["Coat Weight"].default_value = 0.0
                uvm[base] = m
                # GLB material: flat print composited over a birch tone (named *_gltf so it is not re-baked)
                g = bpy.data.materials.new(f"uvprint_{base}_gltf")
                g.use_nodes = True
                gb = g.node_tree.nodes.get("Principled BSDF")
                gt = g.node_tree.nodes.new("ShaderNodeTexImage")
                gt.image = bpy.data.images.load(os.path.join(out, "uv", info["flat"]), check_existing=True)
                g.node_tree.links.new(gt.outputs["Color"], gb.inputs["Base Color"])
                gb.inputs["Roughness"].default_value = 0.62
                g.diffuse_color = (0.75, 0.66, 0.52, 1)
                glb_m[base] = g
            if o.material_slots:
                o.material_slots[0].material = uvm[base]
            else:
                o.data.materials.append(uvm[base])
            if len(o.material_slots) < 2:
                o.data.materials.append(edge_mat)
            else:
                o.material_slots[1].material = edge_mat
            for poly in me.polygons:
                poly.material_index = 0 if poly.normal.z > 0.9 else 1
        bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        _blender_scene(bpy, Vector, lo, hi)
        sc = bpy.context.scene
        sc.view_settings.look = "AgX - Base Contrast"
        sc.view_settings.exposure = -0.2
        cam = sc.camera
        if cam is not None:                  # slightly off-axis, a touch above eye level, mantel in view
            tgt = (lo + hi) / 2
            tgt.x += (hi.x - lo.x) * 0.10
            tgt.z = lo.z + (hi.z - lo.z) * 0.44
            span = (hi.x - lo.x) * 1.30
            az, el = math.radians(-17), math.radians(9)
            d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
            cam.data.lens = 55
            dist = span * 0.5 / (cam.data.sensor_width / 2 / 55)
            cam.location = tgt + d * dist
            cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.data.dof.use_dof = True
            cam.data.dof.focus_distance = (tgt - cam.location).length
            cam.data.dof.aperture_fstop = 4.0
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for o in objs:
            base = o.name.split(".")[0]
            if base in glb_m:
                o.material_slots[0].material = glb_m[base]
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(uvm)} UV-printed figures, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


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
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

MAT_FIG, MAT_BASE = "birch_3_uv", "walnut_6"
model.MATERIALS.setdefault(MAT_FIG, dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
R.RATE_ALIAS.setdefault(MAT_FIG, "birch_3")


# ------------------------------------------------------------------ house palette (sRGB): muted, from ART_DIRECTION
INK = (43, 43, 43)                     # charcoal: eyes, mouths, glasses, the darkest shoes
NAVY, TERRA, SAGE, OCHRE = (31, 42, 68), (196, 106, 74), (138, 154, 123), (201, 154, 59)
BLUSH, CREAM = (217, 165, 160), (242, 235, 221)
BIRCH_RGB = (214, 184, 140)            # flat stand-in for bare birch (GLB texture, proofs)
SKIN = {1: (240, 216, 196), 2: (231, 198, 170), 3: (214, 172, 136), 4: (186, 136, 100),
        5: (142, 98, 70), 6: (102, 70, 52)}
HAIR = {"black": (46, 42, 42), "darkbrown": (76, 54, 42), "brown": (118, 84, 58), "auburn": (138, 74, 52),
        "ginger": (184, 108, 64), "blonde": (212, 178, 118), "platinum": (228, 214, 184), "grey": (158, 154, 148),
        "white": (226, 222, 212)}
# Every customer colour name maps onto the muted house set (the CSV keys stay the same as before).
COL = {"navy": NAVY, "blue": (72, 92, 124), "sky": (150, 168, 182), "teal": (72, 118, 116),
       "green": SAGE, "mint": (178, 190, 166), "olive": (118, 122, 84), "mustard": OCHRE,
       "yellow": (212, 172, 88), "coral": TERRA, "red": (168, 76, 58), "pink": BLUSH,
       "rose": (180, 110, 110), "purple": (106, 90, 116), "lavender": (168, 158, 178), "white": CREAM,
       "grey": (148, 146, 138), "charcoal": INK, "khaki": (192, 172, 134), "denim": (84, 102, 130),
       "brown": (104, 74, 54), "tan": (172, 134, 98), "black": INK, "cream": CREAM,
       "orange": (204, 126, 70), "burgundy": (118, 52, 56), "terracotta": TERRA, "sage": SAGE, "ochre": OCHRE,
       "blush": BLUSH}
FUR = {"orange": (204, 126, 70), "ginger": (196, 116, 66), "grey": (146, 144, 140), "black": (52, 50, 50),
       "white": CREAM, "cream": (236, 222, 196), "brown": (118, 82, 58), "golden": (206, 160, 92),
       "tan": (192, 152, 110), "chocolate": (92, 64, 48)}
HAIR_STYLES = ("short", "sidepart", "buzz", "bald", "curly", "long", "bob", "ponytail", "bun", "pigtails",
               "afro")
OUTFITS = ("tee", "sweater", "shirt", "dress", "skirt", "shorts", "overalls", "onesie")
POSES = ("stand", "wave", "pockets", "clasp", "hips")


def _c(v, table):
    if isinstance(v, (tuple, list)):
        return tuple(v)
    return table[v]


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def deep(c, t=0.22):
    """The one darker tone of a colour (stripes on fur etc.): toward charcoal, flat, no gradient."""
    return mix(c, INK, t)


# ------------------------------------------------------------------ shape helpers
def chaikin(pts, n=4, closed=True):
    pts = [tuple(p) for p in pts]
    for _ in range(n):
        out = []
        m = len(pts)
        rng = range(m) if closed else range(m - 1)
        if not closed:
            out.append(pts[0])
        for i in rng:
            a, b = pts[i], pts[(i + 1) % m]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        if not closed:
            out.append(pts[-1])
        pts = out
    return pts


def blob(pts, n=4):
    return Polygon(chaikin(pts, n)).buffer(0)


def sym(half, n=4):
    """Closed smooth symmetric shape from its right half (x >= 0), listed top-centre -> bottom-centre."""
    full = list(half) + [(-x, y) for x, y in reversed(half)]
    return blob(full, n)


def ell(cx, cy, rx, ry, ang=0.0):
    return G.ellipse(cx, cy, rx, ry, 64, ang)


def stroke(pts, w, n=3):
    pts = chaikin(pts, n, closed=False) if len(pts) > 2 else pts
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round")


def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def above(pts, top=1e3):
    """Region above an open curve (x increasing)."""
    return Polygon([(pts[0][0], top)] + list(pts) + [(pts[-1][0], top)]).buffer(0)


def limb(pts, w0, w1, t0=0.0, t1=1.0, n=3):
    """Tapered limb along a smooth path (width w0 -> w1, round ends); t0..t1 = the piece of it to return
    (a short sleeve is the first 40 %)."""
    pts = chaikin(pts, n, closed=False) if len(pts) > 2 else list(pts)
    line = LineString(pts)
    L = line.length
    m = max(10, int(L / 0.6))
    P = [line.interpolate(L * (t0 + (t1 - t0) * i / m)) for i in range(m + 1)]
    left, right = [], []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(m, i + 1)]
        dx, dy = b.x - a.x, b.y - a.y
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        t = t0 + (t1 - t0) * i / m
        w = (w0 + (w1 - w0) * t) / 2
        left.append((p.x + nx * w, p.y + ny * w))
        right.append((p.x - nx * w, p.y - ny * w))
    g = Polygon(left + right[::-1]).buffer(0)
    wa, wb = (w0 + (w1 - w0) * t0) / 2, (w0 + (w1 - w0) * t1) / 2
    return unary_union([g, Point(P[0].x, P[0].y).buffer(wa, 24), Point(P[-1].x, P[-1].y).buffer(wb, 24)])


class Fig:
    """Draw list of flat shapes (geom, fill), painted in order. No ink outline, no shading."""

    def __init__(self):
        self.items = []

    def add(self, g, fill, lw=0):
        if g is not None and not g.is_empty:
            self.items.append((g, tuple(fill), 0))
        return g


# ------------------------------------------------------------------ people
# ~5-head adults, ~3.8-head children (the old chibi figures were 3 heads tall).
PROPS = {   # shoe, leg, torso, neck, head scale k (ref head 19 x 20), shoulder, waist, hip, arm width, leg width
    "adult_broad": dict(shoe=3.6, leg=55, torso=42, neck=3.0, k=0.74, sh=33, waist=29, hip=29, arm=7.0, legw=9.6),
    "adult_slim": dict(shoe=3.6, leg=54, torso=38, neck=3.2, k=0.71, sh=27, waist=20, hip=25, arm=5.8, legw=8.0),
    "teen_broad": dict(shoe=3.3, leg=47, torso=35, neck=2.6, k=0.70, sh=28, waist=25, hip=25, arm=6.0, legw=8.2),
    "teen_slim": dict(shoe=3.3, leg=46, torso=33, neck=2.6, k=0.69, sh=25, waist=19, hip=23, arm=5.4, legw=7.4),
    "child": dict(shoe=3.2, leg=29, torso=27, neck=1.8, k=0.64, sh=22, waist=20, hip=21, arm=5.2, legw=6.6),
    "baby": dict(shoe=2.8, leg=14, torso=21, neck=0.6, k=0.60, sh=21, waist=21, hip=22, arm=5.0, legw=6.4),
}
RX, RY = 19.0, 20.0                    # reference head (the hair shapes are drawn on it, then scaled by k)


def _props(spec):
    k = spec.get("kind", "adult")
    if k in ("adult", "teen"):
        return PROPS[f"{k}_{spec.get('build', 'broad')}"]
    return PROPS[k]


def head_shape(cx, cy, rx, ry):
    pts = []
    for j in range(96):
        t = 2 * math.pi * j / 96
        s, c = math.sin(t), math.cos(t)
        if s < 0:                          # soft jaw, rounded chin
            k = 1.0 - 0.16 * (-s) ** 2.0
            y = cy + ry * s * 0.98
        else:
            k = 1.0 - 0.04 * s ** 3
            y = cy + ry * s
        pts.append((cx + rx * c * k, y))
    return Polygon(pts)


def _hair_parts(style, cx, cy, rx, ry, y_sh, torso, rng_side=1):
    """(back hair or None, cap, extras behind head, extras in front (ties) as (geom, colour key)). Drawn on the
    reference head; confident single shapes, no strands or highlights."""
    head = head_shape(cx, cy, rx, ry)
    vol = {"buzz": 1.0, "bald": 1.4, "short": 2.8, "sidepart": 3.0, "curly": 3.0}.get(style, 3.2)
    capbase = head.buffer(vol, quad_segs=24)
    back, behind, front = None, [], []
    s = rng_side
    if style in ("short", "sidepart", "buzz"):
        hl = [(-rx * 1.6, cy + ry * 0.05), (-rx * 0.99, cy + ry * 0.05), (-rx * 0.86, cy + ry * 0.32),
              (-rx * 0.45 * s, cy + ry * (0.52 if style != "buzz" else 0.60)),
              (rx * 0.10 * s, cy + ry * (0.46 if style != "buzz" else 0.58)),
              (rx * 0.62, cy + ry * 0.40), (rx * 0.92, cy + ry * 0.28), (rx * 0.99, cy + ry * 0.05),
              (rx * 1.6, cy + ry * 0.05)]
        if s < 0:
            hl = [(-x, y) for x, y in reversed(hl)]
        cap = capbase.intersection(above(chaikin(hl, 3, closed=False)))
        if style == "sidepart":       # one swept wave on top
            q = blob([(-rx * 0.85 * s, cy + ry * 0.75), (-rx * 0.2 * s, cy + ry * 1.20), (rx * 0.55 * s, cy + ry * 1.14),
                      (rx * 0.95 * s, cy + ry * 0.70), (rx * 0.2 * s, cy + ry * 0.90)], 4)
            cap = cap.union(q.intersection(capbase.buffer(2.2)))
        if style == "short":           # a tuft
            tuft = blob([(rx * 0.02, cy + ry + vol - 1), (rx * 0.20, cy + ry + vol + 5.0), (rx * 0.34, cy + ry + vol + 4.0),
                         (rx * 0.34, cy + ry + vol - 1.5)], 3)
            cap = cap.union(tuft)
        return back, cap, behind, front
    if style == "bald":
        band = capbase.difference(ell(cx, cy + ry * 0.35, rx * 0.86, ry * 0.95)).intersection(
            box(cx - 99, cy - ry * 0.05, cx + 99, cy + ry * 0.55))
        return None, band, behind, front
    if style in ("curly", "afro"):
        R0 = 1.0 if style == "curly" else 1.32
        cl = []
        for a in range(-30, 215, 18):
            t = math.radians(a)
            r = rx * (0.30 if style == "curly" else 0.36)
            cl.append(Point(cx + rx * R0 * math.cos(t) * 0.98, cy + ry * 0.12 + ry * R0 * math.sin(t) * 0.92).buffer(r, 20))
        cloud = unary_union(cl + [ell(cx, cy + ry * 0.2, rx * R0, ry * R0 * 0.95)])
        if style == "afro":
            back = cloud
            hl = [(-rx * 1.6, cy + ry * 0.10), (-rx * 0.95, cy + ry * 0.12), (-rx * 0.6, cy + ry * 0.42),
                  (0, cy + ry * 0.50), (rx * 0.6, cy + ry * 0.42), (rx * 0.95, cy + ry * 0.12), (rx * 1.6, cy + ry * 0.10)]
            cap = capbase.intersection(above(chaikin(hl, 3, closed=False)))
        else:
            hl = [(-rx * 1.6, cy + ry * 0.0), (-rx * 0.98, cy + ry * 0.0), (-rx * 0.7, cy + ry * 0.38),
                  (-rx * 0.25, cy + ry * 0.50), (rx * 0.25, cy + ry * 0.46), (rx * 0.7, cy + ry * 0.38),
                  (rx * 0.98, cy + ry * 0.0), (rx * 1.6, cy + ry * 0.0)]
            cap = cloud.intersection(above(chaikin(hl, 3, closed=False))).union(
                unary_union([Point(cx + x, cy + ry * 0.42).buffer(rx * 0.17, 16)
                             for x in (-rx * 0.6, -rx * 0.2, rx * 0.2, rx * 0.6)]))
        return back, cap, behind, front
    # ---- styles with a fringe / face-framing front
    if style in ("bob", "pigtails"):        # straight bangs
        fr = [(-rx * 1.6, cy - ry * 0.55), (-rx * 0.86, cy - ry * 0.55), (-rx * 0.82, cy + ry * 0.14),
              (-rx * 0.62, cy + ry * 0.34), (0, cy + ry * 0.34),
              (rx * 0.62, cy + ry * 0.34), (rx * 0.82, cy + ry * 0.14), (rx * 0.86, cy - ry * 0.55),
              (rx * 1.6, cy - ry * 0.55)]
    else:                                   # long / ponytail / bun: a centre parting, curtain fringe
        fr = [(-rx * 1.6, cy - ry * 0.70), (-rx * 0.90, cy - ry * 0.70), (-rx * 0.84, cy - ry * 0.05),
              (-rx * 0.62, cy + ry * 0.42), (-rx * 0.22, cy + ry * 0.66), (rx * 0.02, cy + ry * 0.80),
              (rx * 0.26, cy + ry * 0.62), (rx * 0.62, cy + ry * 0.38), (rx * 0.84, cy - ry * 0.05),
              (rx * 0.90, cy - ry * 0.70), (rx * 1.6, cy - ry * 0.70)]
        if style in ("ponytail", "bun"):
            fr = [(x, y if y < cy - ry * 0.3 else y + ry * 0.04) for x, y in fr]
            fr[1], fr[-2] = (fr[1][0], cy - ry * 0.05), (fr[-2][0], cy - ry * 0.05)
            fr[0], fr[-1] = (fr[0][0], cy - ry * 0.05), (fr[-1][0], cy - ry * 0.05)
    cap = capbase.intersection(above(chaikin(fr, 3, closed=False)))
    if style == "long":
        yb = y_sh - torso * 0.30
        half = [(0, cy + ry + 3.5), (rx * 0.75, cy + ry * 0.95), (rx + 3.8, cy + ry * 0.35), (rx + 4.6, cy - ry * 0.5),
                (rx + 6.0, y_sh), (rx + 6.4, yb + 5), (rx + 3.0, yb), (rx - 2.0, yb + 1.5),
                (rx * 0.62, y_sh - 2), (rx * 0.55, cy - ry * 0.75), (0, cy - ry * 0.75)]
        back = sym(half, 4)
    elif style == "bob":
        half = [(0, cy + ry + 3.5), (rx * 0.8, cy + ry * 0.95), (rx + 4.2, cy + ry * 0.3), (rx + 5.2, cy - ry * 0.55),
                (rx + 4.0, cy - ry * 0.98), (rx * 0.75, cy - ry * 0.86), (0, cy - ry * 0.8)]
        back = sym(half, 4)
    elif style == "ponytail":
        back = capbase.buffer(0.5)
        tail = blob([(cx + rx * 0.55 * s, cy + ry * 0.75), (cx + (rx + 9) * s, cy + ry * 0.85),
                     (cx + (rx + 13) * s, cy + ry * 0.1), (cx + (rx + 10) * s, cy - ry * 0.85),
                     (cx + (rx + 5) * s, cy - ry * 0.75), (cx + (rx + 6) * s, cy + ry * 0.1), (cx + rx * 0.7 * s, cy + ry * 0.3)], 4)
        behind.append((tail, "hair"))
        front.append((ell(cx + (rx + 3.5) * s, cy + ry * 0.62, 2.6, 3.4, -30 * s), "tie"))
    elif style == "bun":
        back = capbase.buffer(0.5)
        behind.append((ell(cx, cy + ry + 5.5, rx * 0.42, rx * 0.38), "hair"))
        front.append((ell(cx, cy + ry + 1.2, rx * 0.32, 2.0), "tie"))
    elif style == "pigtails":
        back = None
        for sx in (-1, 1):
            pt = blob([(cx + rx * 0.82 * sx, cy + ry * 0.30), (cx + (rx + 8) * sx, cy + ry * 0.18),
                       (cx + (rx + 11) * sx, cy - ry * 0.50), (cx + (rx + 8.5) * sx, cy - ry * 1.05),
                       (cx + (rx + 4.0) * sx, cy - ry * 0.60), (cx + rx * 0.9 * sx, cy - ry * 0.05)], 4)
            behind.append((pt, "hair"))
            front.append((ell(cx + (rx + 1.4) * sx, cy + ry * 0.10, 2.8, 3.6, 20 * sx), "tie"))
    return back, cap, behind, front


def _head_items(spec, kind, P, y_sh, torso, side):
    """(items drawn behind the body, items drawn over it) on the reference head centred at (0, 0)."""
    k = P["k"]
    skin = _c(spec.get("skin", 2), SKIN)
    hair = _c(spec.get("hair_colour", "black"), HAIR)
    tie = _c(spec.get("tie", "red"), COL)
    style = spec.get("hair", "short")
    back, cap, behind, front = _hair_parts(style, 0.0, 0.0, RX, RY, (y_sh - 0) / k, torso / k, side)
    B, Fr = [], []
    for g, _ in behind:
        B.append((g, hair))
    if back is not None:
        B.append((back, hair))
    head = head_shape(0, 0, RX, RY)
    if style not in ("long", "bob", "afro"):
        for sx in (-1, 1):
            Fr.append((ell(sx * RX * 0.97, -RY * 0.10, RX * 0.15, RY * 0.20), skin))
    Fr.append((head, skin))
    if spec.get("beard"):
        bd = head.buffer(1.2).difference(ell(0, RY * 0.10, RX * 0.86, RY * 0.88)).intersection(
            box(-99, -99, 99, -RY * 0.12))
        bd = bd.union(ell(0, -RY * 0.68, RX * 0.42, RY * 0.30)).difference(ell(0, -RY * 0.46, RX * 0.22, RY * 0.09))
        Fr.append((bd.intersection(head.buffer(1.2)), hair))
    Fr.append((cap, hair))
    for g, _ in front:
        Fr.append((g, tie))
    # face: dot eyes, a soft blush, one small mouth. Nothing else.
    ey, ex = -RY * 0.06, RX * 0.37
    young = kind in ("child", "baby")
    erx, ery = (1.75, 2.15) if young else (1.55, 1.95)
    for sx in (-1, 1):
        Fr.append((ell(sx * ex, ey, erx, ery), INK))
        Fr.append((ell(sx * RX * 0.58, -RY * 0.36, RX * 0.14, RY * 0.085), mix(skin, BLUSH, 0.75)))
    my = -RY * 0.47
    smile = spec.get("smile", "open" if young else "closed")
    if smile == "open":
        mw = RX * 0.17
        m = ell(0, my + 0.8, mw, mw * 0.85).intersection(box(-99, -99, 99, my + 0.8))
        Fr.append((m, (128, 62, 54)))
    else:
        Fr.append((stroke(arc_pts(0, my + 2.2, RX * 0.17, 2.6, 210, 330, 14), 1.25), INK))
    if spec.get("glasses"):
        gc = _c(spec.get("glasses_colour", "charcoal"), COL)
        for sx in (-1, 1):
            c0 = Point(sx * ex, ey)
            Fr.append((c0.buffer(4.7, 32).difference(c0.buffer(3.6, 32)), gc))
            Fr.append((stroke([(sx * (ex + 4.5), ey + 1.0), (sx * RX * 0.98, ey + 1.6)], 1.0), gc))
        Fr.append((stroke([(-ex + 3.9, ey + 1.2), (0, ey + 2.0), (ex - 3.9, ey + 1.2)], 1.0), gc))
    return B, Fr


def draw_person(spec):
    P = _props(spec)
    kind = spec.get("kind", "adult")
    skin = _c(spec.get("skin", 2), SKIN)
    top = _c(spec.get("top", "blue"), COL)
    bot = _c(spec.get("bottom", "denim"), COL)
    shoes = _c(spec.get("shoes", "charcoal" if kind == "adult" else "cream"), COL)
    outfit = spec.get("outfit", "tee")
    pose = spec.get("pose", "stand")
    pattern = spec.get("pattern") or ("stripes" if spec.get("stripes") else None)
    side = -1 if spec.get("flip") else 1
    F = Fig()
    shoe, leg, torso = P["shoe"], P["leg"], P["torso"]
    hip, sh, waist, arm, legw = P["hip"], P["sh"], P["waist"], P["arm"], P["legw"]
    k = P["k"]
    y_hip = shoe + leg
    y_sh = y_hip + torso
    cy = y_sh + P["neck"] + RY * k * 0.84
    xl = hip / 4 + 0.3                  # leg centre
    tilt = float(spec.get("tilt", 0))

    def head_xf(g):
        g = affinity.scale(g, k, k, origin=(0, 0))
        g = affinity.translate(g, 0, cy)
        return affinity.rotate(g, tilt, origin=(0, y_sh + P["neck"])) if tilt else g

    back_items, head_items = _head_items(spec, kind, P, y_sh - cy, torso, side)
    for g, c in back_items:                  # long hair / pigtails sit behind the body
        F.add(head_xf(g), c)

    # ---- legs, shoes
    def shoes_():
        for sx in (-1, 1):
            g = ell(sx * (xl + 1.0), shoe * 0.62, legw * 0.55 + 0.8, shoe * 0.95).intersection(box(-99, 0, 99, 99))
            F.add(g, shoes)

    def bare_legs(y_top):
        for sx in (-1, 1):
            F.add(limb([(sx * xl * 0.92, y_top), (sx * xl, shoe + 1.0)], legw * 0.56, legw * 0.46), skin)

    def trousers(y_bottom, col):
        legs = [limb([(sx * xl * 0.95, y_hip - 2), (sx * (xl + 0.2), y_bottom)], legw, legw * 0.84) for sx in (-1, 1)]
        seat = sym([(0, y_hip + 2.5), (hip / 2, y_hip + 2.5), (hip / 2 + 0.3, y_hip - 5), (0, y_hip - 6.5)], 2)
        g = unary_union(legs + [seat]).buffer(0.3).buffer(-0.3)
        F.add(g, col)
        return g

    pants = None
    if outfit in ("dress", "skirt"):
        bare_legs(y_hip - 4)
    elif outfit == "shorts":
        bare_legs(y_hip - 6)
        pants = trousers(y_hip - leg * 0.36, bot)
    elif outfit == "onesie":
        pants = trousers(shoe + 1.0, top)
    else:
        pants = trousers(shoe + 1.0, bot)
    shoes_()

    # ---- garment (one smooth silhouette)
    neck_w = arm * 1.0
    F.add(G.rrect(neck_w, cy - y_sh, neck_w * 0.4, -neck_w / 2, y_sh - 2), skin)
    upper = [(0, y_sh + 1.4), (sh / 2 - 4.2, y_sh + 1.2), (sh / 2, y_sh - 2.8), (sh / 2 - 1.0, y_sh - 11)]
    if outfit == "dress":
        hem_y, hem_x = y_hip - leg * 0.40, hip * 0.66
        half = upper + [(waist / 2, y_hip + torso * 0.22), (waist / 2 + 1.0, y_hip + torso * 0.10),
                        (hem_x, hem_y + 1.5), (hem_x - 0.6, hem_y), (0, hem_y - 1.4)]
    else:
        half = upper + [(waist / 2, y_hip + torso * 0.30), (hip / 2 + 0.6, y_hip - 0.5), (hip / 2 + 0.4, y_hip - 3),
                        (0, y_hip - 3.4)]
    garment = sym(half, 3)
    if outfit == "skirt":
        sk = sym([(0, y_hip + 3), (waist / 2 + 0.5, y_hip + 3), (hip * 0.62, y_hip - leg * 0.36 + 1.2),
                  (hip * 0.60, y_hip - leg * 0.36), (0, y_hip - leg * 0.36 - 1.2)], 3)
        F.add(sk, bot)
        garment = garment.intersection(box(-99, y_hip + 1.5, 99, 999))
    F.add(garment, top)
    if outfit == "overalls":
        F.add(G.rrect(hip * 0.56, torso * 0.42, 2.2, -hip * 0.28, y_hip - 2), bot)
        for sx in (-1, 1):
            F.add(stroke([(sx * hip * 0.24, y_hip + torso * 0.36), (sx * sh * 0.27, y_sh + 0.8)], 2.4), bot)
    # neckline
    if outfit == "dress" or spec.get("vneck"):
        nk = Polygon([(-neck_w * 0.62, y_sh + 2), (neck_w * 0.62, y_sh + 2), (0, y_sh - 5.0)]).buffer(0.6)
    else:
        nk = ell(0, y_sh + 1.4, neck_w * 0.58, 2.8 if kind != "baby" else 2.0)
    F.add(nk.intersection(garment), skin)
    # one pattern per figure, in cream (or the garment's deep tone on cream clothes)
    pc = CREAM if sum(top) < 600 else deep(top, 0.3)
    if pattern == "yoke":                    # a Fair Isle band: cream yoke with a row of small triangles
        band = box(-99, y_sh - 9.5, 99, y_sh - 3.6).intersection(garment).difference(nk.buffer(1.2))
        F.add(band, pc)
        tri = unary_union([Polygon([(x - 1.7, y_sh - 5.0), (x + 1.7, y_sh - 5.0), (x, y_sh - 8.2)])
                           for x in [i * 4.0 for i in range(-6, 7)]])
        F.add(tri.intersection(band), top)
    elif pattern == "stripes":
        st = unary_union([box(-99, y_hip + 1.5 + j * 4.6, 99, y_hip + 3.4 + j * 4.6) for j in range(int(torso / 4.6))])
        F.add(st.intersection(garment).difference(nk.buffer(1.2)), pc)
    elif pattern == "dots":
        dts = unary_union([Point(x + (2.6 if j % 2 else 0), y).buffer(0.75, 12)
                           for j, y in enumerate([y_sh - 6 - 5.2 * j for j in range(14)])
                           for x in [i * 5.2 for i in range(-8, 9)]])
        F.add(dts.intersection(garment.buffer(-1.0)).difference(nk.buffer(1.0)), pc)
    elif pattern == "collar":
        for sx in (-1, 1):
            F.add(blob([(sx * 0.3, y_sh + 1.4), (sx * neck_w * 1.15, y_sh + 1.8), (sx * neck_w * 1.25, y_sh - 2.6),
                        (sx * 0.6, y_sh - 2.4)], 3).intersection(garment.buffer(0.4)), pc)
    if outfit == "sweater":                   # ribbed hem as one deeper band
        F.add(box(-99, y_hip - 3.4, 99, y_hip - 0.6).intersection(garment), deep(top, 0.18))

    # ---- arms (tapered, posed); hands are simple skin ovals
    long_sleeve = outfit in ("sweater", "shirt", "onesie") and not spec.get("short_sleeves")

    def arm_path(sx, mode):
        S = (sx * (sh / 2 - arm * 0.40), y_sh - arm * 0.45)
        if mode == "wave":
            return [S, (sx * (sh / 2 + 7.5), y_sh - 2.5), (sx * (sh / 2 + 11.5), y_sh + 10.5)], True
        if mode == "pockets":
            return [S, (sx * (sh / 2 + 5.2), y_sh - torso * 0.52), (sx * (hip / 2 - 2.8), y_hip - 4.4)], False
        if mode == "clasp":
            return [S, (sx * (sh / 2 + 0.6), y_sh - torso * 0.52), (sx * 2.4, y_hip + torso * 0.18)], True
        if mode == "hips":
            return [S, (sx * (sh / 2 + 6.0), y_sh - torso * 0.42), (sx * (waist / 2 + 0.8), y_hip + torso * 0.16)], True
        return [S, (sx * (sh / 2 + 1.0), y_sh - torso * 0.46), (sx * (sh / 2 - 0.4), y_hip - 2.0)], True

    hands = []
    for sx in (-1, 1):
        mode = pose
        if pose == "wave" and sx != side:
            mode = "stand"
        pts, hand = arm_path(sx, mode)
        a = limb(pts, arm, arm * 0.74)
        if long_sleeve:                      # a hairline of the garment's deep tone separates arm and body
            F.add(a.buffer(0.8).intersection(garment), deep(top, 0.45))
            F.add(a, top)
        else:
            F.add(a, skin)
            if not spec.get("sleeveless"):
                F.add(limb(pts, arm + 1.4, arm * 0.74 + 1.4, 0.0, 0.36), top)
        if mode == "pockets" and pants is not None:     # the hand disappears into the trouser pocket
            F.add(a.buffer(0.5).intersection(box(-99, -99, 99, y_hip - 1.4)).intersection(pants.buffer(1.0)), bot)
        if hand:
            (x1, y1), (x0, y0) = pts[-1], pts[-2]
            d = math.hypot(x1 - x0, y1 - y0) or 1.0
            hc = (x1 + (x1 - x0) / d * arm * 0.30, y1 + (y1 - y0) / d * arm * 0.30)
            r = arm * (0.52 if mode == "wave" else 0.46)
            hands.append(ell(hc[0], hc[1], r, r * (1.15 if mode == "wave" else 1.0),
                             math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90))
    for h in hands:
        F.add(h, skin)

    # ---- head (scaled reference head, optional tilt)
    for g, c in head_items:
        F.add(head_xf(g), c)
    return F


# ------------------------------------------------------------------ pets (same flat manner)
def draw_cat(spec):
    fur = _c(spec.get("fur", "orange"), FUR)
    belly = _c(spec.get("belly", "cream"), FUR)
    stripes = spec.get("stripes", True)
    fdk = deep(fur, 0.22)
    side = -1 if spec.get("flip") else 1
    tilt = float(spec.get("tilt", 0))
    F = Fig()
    F.add(limb([(side * 10, 3.0), (side * 21, 3.5), (side * 25.5, 11), (side * 22.5, 19.5), (side * 18.5, 21)],
               5.6, 3.6), fur)                                           # tail curling up behind
    body = sym([(0, 34), (8, 33.5), (12.5, 26), (16.5, 13), (17.5, 4.5), (14.5, 0.4), (0, 0)], 4)
    F.add(body, fur)
    if stripes:
        for sx in (-1, 1):
            for j in range(3):
                y = 22 - j * 6.0
                F.add(stroke([(sx * 18, y + 1.0), (sx * 13.4, y - 0.4)], 1.8).intersection(body), fdk)
    F.add(sym([(0, 31), (5.6, 29.5), (7.0, 24), (4.6, 18.5), (0, 17)], 4), belly)
    for sx in (-1, 1):
        F.add(limb([(sx * 4.8, 19), (sx * 5.2, 2.8)], 5.8, 5.0), fur)
        F.add(ell(sx * 5.4, 2.2, 3.7, 2.2).intersection(box(-99, 0, 99, 99)), belly)
    hcy, hrx, hry = 42.0, 15.0, 12.6
    H = []
    for sx in (-1, 1):
        H.append((blob([(sx * 4.2, hcy + 8.5), (sx * 13.2, hcy + 18.0), (sx * 15.0, hcy + 2.5)], 2).buffer(1.0), fur))
        H.append((blob([(sx * 7.6, hcy + 9.0), (sx * 12.6, hcy + 14.6), (sx * 13.0, hcy + 6.0)], 2).buffer(0.3),
                  mix(fur, BLUSH, 0.6)))
    head = sym([(0, hcy + hry), (hrx * 0.62, hcy + hry * 0.95), (hrx * 1.02, hcy + hry * 0.25),
                (hrx * 1.04, hcy - hry * 0.35), (hrx * 0.70, hcy - hry * 0.92), (0, hcy - hry * 1.0)], 4)
    H.append((head, fur))
    if stripes:
        for dx, ln in ((-3.2, 4.2), (0, 5.4), (3.2, 4.2)):
            H.append((stroke([(dx, hcy + hry - 0.3), (dx * 0.8, hcy + hry - ln)], 1.8), fdk))
    H.append((unary_union([ell(-2.7, hcy - 5.6, 3.6, 2.8), ell(2.7, hcy - 5.6, 3.6, 2.8)]), belly))
    for sx in (-1, 1):
        H.append((ell(sx * 5.8, hcy + 0.6, 1.6, 2.0), INK))
    H.append((blob([(-1.7, hcy - 2.9), (1.7, hcy - 2.9), (0, hcy - 4.7)], 2).buffer(0.3), mix(BLUSH, TERRA, 0.4)))
    H.append((stroke(arc_pts(-1.3, hcy - 5.0, 1.3, 1.1, 190, 350, 8) + arc_pts(1.3, hcy - 5.0, 1.3, 1.1, 190, 350, 8)[1:],
                     0.8), INK))
    col = spec.get("collar")
    if col:
        H.append((ell(0, hcy - hry * 0.98, 9.0, 1.9).difference(head), _c(col, COL)))
    for g, c in H:
        F.add(affinity.rotate(g, tilt, origin=(0, hcy - hry)) if tilt else g, c)
    return F


def draw_dog(spec):
    fur = _c(spec.get("fur", "golden"), FUR)
    belly = _c(spec.get("belly", "cream"), FUR)
    ear_c = _c(spec.get("ear_colour", spec.get("fur", "golden")), FUR)
    if spec.get("ear_colour") is None:
        ear_c = deep(fur, 0.18)
    ears = spec.get("ears", "floppy")
    side = -1 if spec.get("flip") else 1
    tilt = float(spec.get("tilt", 0))
    sc = {"small": 0.86, "medium": 1.0, "large": 1.14}.get(spec.get("size", "medium"), 1.0)
    F = Fig()
    F.add(limb([(side * 12, 5), (side * 22, 9), (side * 27, 17), (side * 28, 25)], 5.0, 3.4), fur)
    body = sym([(0, 40), (11, 39), (17, 30), (20, 15), (20, 5), (16.5, 0.4), (0, 0)], 4)
    F.add(body, fur)
    F.add(sym([(0, 36), (6.4, 32), (8.6, 22), (7.2, 9), (0, 8)], 4), belly)
    for sx in (-1, 1):
        F.add(limb([(sx * 5.8, 24), (sx * 6.0, 3.6)], 7.0, 6.2), fur)
        F.add(ell(sx * 6.4, 2.6, 4.6, 2.6).intersection(box(-99, 0, 99, 99)), belly)
    hcy, hrx, hry = 49.0, 15.5, 14.0
    H = []
    if ears == "pointy":
        for sx in (-1, 1):
            H.append((blob([(sx * 4.5, hcy + 10), (sx * 12.5, hcy + 21.5), (sx * 15.5, hcy + 4.5)], 2).buffer(1.2), ear_c))
    head = sym([(0, hcy + hry), (hrx * 0.7, hcy + hry * 0.93), (hrx * 1.0, hcy + hry * 0.25),
                (hrx * 0.94, hcy - hry * 0.45), (hrx * 0.62, hcy - hry * 0.95), (0, hcy - hry * 1.02)], 4)
    H.append((head, fur))
    if spec.get("patch"):
        H.append((ell(side * -6.0, hcy + 2.5, 6.0, 5.6).intersection(head), _c(spec.get("patch_colour", "brown"), FUR)))
    muz = ell(0, hcy - 5.8, 8.0, 6.0)
    H.append((muz, belly))
    H.append((blob([(-3.0, hcy - 2.0), (3.0, hcy - 2.0), (2.8, hcy - 4.2), (0, hcy - 5.8), (-2.8, hcy - 4.2)], 3), INK))
    H.append((stroke(arc_pts(-2.2, hcy - 7.4, 2.2, 1.6, 190, 360, 8) + arc_pts(2.2, hcy - 7.4, 2.2, 1.6, 180, 350, 8)[1:],
                     0.8), INK))
    if spec.get("tongue", True):
        H.append((sym([(0, hcy - 8.6), (2.1, hcy - 8.8), (2.2, hcy - 11.4), (0, hcy - 12.2)], 3), mix(BLUSH, TERRA, 0.45)))
    for sx in (-1, 1):
        H.append((ell(sx * 5.8, hcy + 2.6, 1.7, 2.1), INK))
    if ears == "floppy":
        for sx in (-1, 1):
            H.append((blob([(sx * 9.0, hcy + 12.5), (sx * 16.5, hcy + 11.0), (sx * 19.5, hcy + 0.5), (sx * 19.0, hcy - 8.5),
                            (sx * 15.5, hcy - 10.0), (sx * 12.5, hcy - 3.5), (sx * 10.5, hcy + 6.5)], 4), ear_c))
    col = spec.get("collar", "red")
    if col:
        H.append((ell(0, hcy - hry * 0.98, 11.0, 2.3).difference(head).difference(muz), _c(col, COL)))
    for g, c in H:
        F.add(affinity.rotate(g, tilt, origin=(0, hcy - hry)) if tilt else g, c)
    F.items = [(affinity.scale(g, sc, sc, origin=(0, 0)), c, lw) for g, c, lw in F.items]
    return F


def draw(spec):
    k = spec.get("kind", "adult")
    if k == "cat":
        return draw_cat(spec)
    if k == "dog":
        return draw_dog(spec)
    return draw_person(spec)


# ------------------------------------------------------------------ figure = art + cut outline + tab
BORDER = 2.4            # bare birch margin between the printed art and the cut (no white sticker border)
FIG_SCALE = 1.08        # global size: adult ~149 mm tall (as before the polish)
TW = 6.4                # walnut base thickness
TAB_D = TW - 0.4        # tab depth (stays 0.4 mm above the base bottom)
C = SLOT_CLEARANCE


def figure(spec, scale=FIG_SCALE):
    """Returns dict(outline (cut, with tab), body (outline without tab), layers [(geom, rgb)], tab (x0, x1),
    w, h) in figure-local mm: ground (base top) at y = 0, x centred on the feet."""
    F = draw(spec)
    items = [(affinity.scale(g, scale, scale, origin=(0, 0)), c) for g, c, _ in F.items]
    sil = unary_union([g for g, _ in items])
    body = sil.buffer(BORDER + 3.0, quad_segs=16).buffer(-3.0, quad_segs=16)
    feet = sil.intersection(box(-999, -1, 999, 2.0))
    fx0, _, fx1, _ = feet.bounds
    body = unary_union([body, box(fx0 - BORDER, -BORDER, fx1 + BORDER, 3.0)]).buffer(1.5).buffer(-1.5)
    body = body.intersection(box(-999, -BORDER, 999, 999))
    if body.geom_type != "Polygon":
        body = max(G.polys(body), key=lambda p: p.area)
    body = Polygon(body.exterior)
    body = affinity.translate(body, 0, BORDER)
    layers = [(affinity.translate(g, 0, BORDER), c) for g, c in items]
    span = fx1 - fx0
    tw = max(14.0, min(40.0, 0.62 * (span + 2 * BORDER)))
    tcx = (fx0 + fx1) / 2
    tab = G.rect(tw, TAB_D + 0.6, tcx - tw / 2, -TAB_D)
    outline = unary_union([body, tab]).buffer(0)
    x0, _, x1, y1 = body.bounds
    return dict(outline=outline, body=body, layers=layers, tab=(tcx - tw / 2, tcx + tw / 2), w=x1 - x0, h=y1,
                x0=x0, x1=x1)


# ------------------------------------------------------------------ the family (exact concept: mom, dad, two kids, the cat)
TITLE = "THE KIMS"
MEMBERS = [
    dict(name="Dad", kind="adult", build="broad", skin=2, hair="sidepart", hair_colour="black", outfit="sweater",
         top="navy", bottom="khaki", shoes="charcoal", glasses=True, pattern="yoke", pose="pockets", tilt=-3),
    dict(name="Mom", kind="adult", build="slim", skin=2, hair="long", hair_colour="black", outfit="dress",
         top="terracotta", shoes="charcoal", pose="clasp", tilt=7, flip=True),
    dict(name="Daughter", kind="child", skin=2, hair="pigtails", hair_colour="black", outfit="dress", top="ochre",
         shoes="charcoal", tie="terracotta", pattern="collar", pose="wave", tilt=-6),
    dict(name="Son", kind="child", skin=2, hair="short", hair_colour="black", outfit="shorts", top="sage",
         bottom="navy", shoes="cream", pattern="stripes", pose="hips", flip=True),
    dict(name="Cat", kind="cat", fur="orange", belly="cream", collar="navy", tilt=9),
]


# ================================================================== layout, base, parts
FELT = 3.0
ZB = FELT + TW                    # base top
BASE_D = 52.0
END_MARGIN = 16.0
OVERLAP = 7.0                     # neighbouring figures overlap (they stand on different slot lines)
Y_FRONT, Y_BACK = -4.0, 6.0       # back faces of the front / back row figures (3 mm thick toward -Y)
BASE_MAX = 495.0                  # Ponoko walnut: largest part 295 x 508
TEXT_CAP, TEXT_Y = 11.5, -BASE_D / 2 + 5.5
TITLE_FONT, TITLE_TRACK = "display", 3.4      # Fraunces SemiBold, caps tracked out
TEX_PX_MM, PROD_DPI = 9.0, 600
SHEET = (305.0, 508.0)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def paint(layers, bounds, px_mm, path, bg=(255, 255, 255), ss=1):
    """Paint layers (in order) into a PNG covering bounds. ss = supersampling factor (anti-aliasing).
    bg=None: transparent background (RGBA) = unprinted birch."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = bounds
    k = px_mm * ss
    W, H = max(2, int(round((x1 - x0) * k))), max(2, int(round((y1 - y0) * k)))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)) if bg is None else Image.new("RGB", (W, H), tuple(bg))

    def xy(c, ox, oy):
        return [((x - x0) * k - ox, (y1 - y) * k - oy) for x, y in c]
    for g, rgb in layers:
        if g is None or g.is_empty:
            continue
        gx0, gy0, gx1, gy1 = g.bounds
        ox, oy = max(0, int((gx0 - x0) * k) - 2), max(0, int((y1 - gy1) * k) - 2)
        mw, mh = min(W, int((gx1 - x0) * k) + 3) - ox, min(H, int((y1 - gy0) * k) + 3) - oy
        if mw <= 0 or mh <= 0:
            continue
        mk = Image.new("L", (mw, mh), 0)
        md = ImageDraw.Draw(mk)
        for p in G.polys(g):
            md.polygon(xy(p.exterior.coords, ox, oy), fill=255)
            for r in p.interiors:
                md.polygon(xy(r.coords, ox, oy), fill=0)
        im.paste(Image.new(im.mode, (mw, mh), tuple(int(v) for v in rgb) + ((255,) if bg is None else ())),
                 (ox, oy), mk)
    if ss > 1:
        im = im.resize((W // ss, H // ss), Image.LANCZOS)
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path, dpi=(px_mm * 25.4, px_mm * 25.4))
    return im


def layout(members, scale=FIG_SCALE):
    """Figures left to right on two staggered slot lines. Shrinks the figures if the row would not fit the
    walnut. Returns dict(figs=[(spec, fig, x_offset, y_back)], L, scale)."""
    if not 2 <= len(members) <= 8:
        raise ValueError("2-8 family members")
    while True:
        figs = [figure(m, scale) for m in members]
        span = sum(f["w"] for f in figs) - OVERLAP * (len(figs) - 1)
        if span + 2 * END_MARGIN <= BASE_MAX or scale < 0.7:
            break
        scale *= 0.97
    # alternate rows; phase chosen so the shortest figure stands in front
    hs = [f["h"] for f in figs]
    short = hs.index(min(hs))
    rows = [((i - short) % 2 == 0) for i in range(len(figs))]       # True = front row
    out, x = [], -span / 2
    for m, f, front in zip(members, figs, rows):
        out.append((m, f, x - f["x0"], Y_FRONT if front else Y_BACK))
        x += f["w"] - OVERLAP
    L = math.ceil(span + 2 * END_MARGIN)
    return dict(figs=out, L=L, scale=scale, span=span)


def base_part(lay, title):
    L = lay["L"]
    top = G.rrect(L, BASE_D, 6.0, -L / 2, -BASE_D / 2)
    slots = []
    for m, f, dx, yb in lay["figs"]:
        t0, t1 = f["tab"]
        slots.append(G.rect(t1 - t0 + C, 3.0 + C, dx + t0 - C / 2, yb - 3.0 - C / 2))
    top = top.difference(unary_union(slots))
    txt = G.text(title, TITLE_FONT, TEXT_CAP, 0, TEXT_Y, "center", tracking=TITLE_TRACK, max_w=L - 40)
    return Part("base", MAT_BASE, top, engrave=txt, poses=[flat(0, 0, FELT)],
                note=f"Walnut 6.4 mm slab, {L:.0f} x {BASE_D:.0f} mm: {len(slots)} slots (two staggered lines 10 mm "
                     f"apart) for the figure tabs; \"{title}\" engraved along the front. 4 felt pads underneath")


def member_label(i, m):
    return m.get("name") or f"{m.get('kind', 'adult')} {i + 1}"


def build_parts(members, title, write_uv=True, prod_dir=None):
    lay = layout(members)
    parts = [base_part(lay, title)]
    prints = []
    for i, (m, f, dx, yb) in enumerate(lay["figs"]):
        nm = f"figure_{i + 1}_{R.tag(member_label(i, m)).replace('-', '_')}"[:40]
        parts.append(Part(nm, MAT_FIG, f["outline"], photo=f["body"], poses=[upright(dx, yb, ZB)],
                          note=f"{member_label(i, m)} ({m.get('kind', 'adult')}), birch 3 mm UV printed on the front "
                               f"(flat muted illustration, bare birch rim), cut to outline; "
                               f"{f['tab'][1] - f['tab'][0]:.0f} mm tab into the base ({'front' if yb == Y_FRONT else 'back'} "
                               f"slot line)"))
        prints.append((nm, f))
    if write_uv:
        meta = fixkit_post._load(SLUG)
        for nm, f in prints:
            b = f["outline"].bounds
            uvd = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
            paint(f["layers"], b, TEX_PX_MM, os.path.join(uvd, f"{nm}.png"), bg=None, ss=2)
            paint(f["layers"], b, TEX_PX_MM, os.path.join(uvd, f"{nm}_flat.png"), bg=BIRCH_RGB, ss=2)
            meta["uv"][nm] = {"file": f"{nm}.png", "flat": f"{nm}_flat.png", "bounds": list(b), "trans": 0.0}
        fixkit_post._save(SLUG, meta)
    gang = ganged_print(prints, prod_dir or os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print"))
    return parts, lay, gang


def ganged_print(prints, out_dir, gap=4.0):
    """ONE print layout per order: every figure (cut outline, tabs down) side by side in rows across the 508 mm
    bed direction. Writes figures_ganged_600dpi.png + figures_ganged_layout.svg (cut outlines in the same
    positions, for registration). Returns (w, h) mm."""
    placed, x, y, row_h = [], gap, gap, 0.0
    for nm, f in prints:
        b = f["outline"].bounds
        w, h = b[2] - b[0], b[3] - b[1]
        if x + w > SHEET[1] - gap:
            x, y, row_h = gap, y + row_h + gap, 0.0
        placed.append((nm, f, x - b[0], y - b[1]))
        x += w + gap
        row_h = max(row_h, h)
    W = max(dx + f["outline"].bounds[2] for _, f, dx, _ in placed) + gap
    H = y + row_h + gap
    layers = []
    for nm, f, dx, dy in placed:
        layers += [(affinity.translate(g, dx, dy), c) for g, c in f["layers"]]
    os.makedirs(out_dir, exist_ok=True)
    paint(layers, (0, 0, W, H), PROD_DPI / 25.4, os.path.join(out_dir, "figures_ganged_600dpi.png"), bg=None)
    with open(os.path.join(out_dir, "figures_ganged_layout.svg"), "w", encoding="utf-8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" '
                 f'viewBox="0 0 {W:.3f} {H:.3f}">\n')
        for nm, f, dx, dy in placed:
            g = affinity.translate(f["outline"], dx, dy)
            for p in G.polys(g):
                d = "M" + " L".join(f"{px:.3f},{H - py:.3f}" for px, py in p.exterior.coords) + " Z"
                fh.write(f'<path id="{nm}" d="{d}" fill="none" stroke="red" stroke-width="0.1"/>\n')
        fh.write("</svg>\n")
    return W, H


# ------------------------------------------------------------------ cost (COSTING.md method via r13_xmas_a)
ORDERS_PER_LAYOUT = 3              # one family's figures ~ 330 x 165 mm: ~3 families per 12 x 20 in UV bed
FELT_COST, BOX_COST = 0.60, 5.00
MARKET = ("custom illustrated family figure sets (cartoon standees on a wooden base) sell for about $49-99 on "
          "Etsy depending on family size")
PRICES = {2: 59, 3: 72, 4: 86, 5: 99, 6: 109, 7: 119, 8: 129}


def price_for_size(n):
    return PRICES.get(n, 99)


def uv_cost(parts):
    sq = sum(p.photo.area for p in parts if p.material == MAT_FIG) / 92903.04
    return sq * costing.UV_SQFT + costing.UV_SETUP / ORDERS_PER_LAYOUT, sq


# ------------------------------------------------------------------ product
def describe(m):
    k = m.get("kind", "adult")
    if k in ("cat", "dog"):
        return f"{k} ({m.get('fur', 'orange' if k == 'cat' else 'golden')})"
    bits = [f"{m.get('hair', 'short')} {m.get('hair_colour', 'black')} hair", m.get("outfit", "tee")]
    if m.get("glasses"):
        bits.append("glasses")
    return f"{k} ({', '.join(bits)})"


TOUCH = [
    ("Cut the walnut base (slots + engraved title)", "Ponoko", "Per order (length and slots change with the family)"),
    ("UV print the order's ganged figure layout on 3 mm birch, then cut the figure outlines (registered to the "
     "print)", "Pololu", "uv_print/figures_ganged_600dpi.png + figures_ganged_layout.svg; gang ~3 families per bed"),
    ("Felt pads", "Hardware supplier", "Drop-shipped to the packer"),
    ("Turn the customer's photos + answers into the member options (hair, outfit, colours, glasses), run `--csv`, "
     "send the proof", "Andrew", "~10 min per order; an order form with the same option pickers and a live "
     "preview would remove most of it"),
    ("Stand the figures in the base (2 minutes)", "Customer", "No glue, no tools"),
]


def notes_head(lay, members, title, gang, sq):
    figs = "; ".join(f"{member_label(i, m)}: {describe(m)}" for i, m in enumerate(members))
    return f"""Round 15 kit #199, built from the WRITTEN concept (no concept image). No Codex: every figure is drawn by this module's parametric character builder (shapely, Chaikin-smoothed spline shapes). Polish pass 2026-10-31: one house illustration style, a flat folk-print manner with no outlines, gradients or shading; a muted palette (ink navy, terracotta, sage, ochre, blush, cream, charcoal); dot eyes; ~5-head adults; tapered posed limbs (hands in pockets, clasped, waving, on hips; head tilts); one meaningful pattern per garment (Fair Isle yoke, stripes, dots, Peter Pan collar). The print stops 2.4 mm inside the cut, so a bare birch rim frames every figure (no white sticker border). Title engraved in Fraunces SemiBold, tracked caps (geom.FONTS["display"]).

**What the customer gets.** {len(members)} figures ({figs}). Adults ~{138 * lay['scale']:.0f} mm tall, children ~{92 * lay['scale']:.0f} mm, pets ~60-75 mm (scale {lay['scale']:.2f}). Base {lay['L']:.0f} x {BASE_D:.0f} x 6.4 mm walnut.

**"From their photos".** The customer uploads one photo per person/pet; the options (kind, build, skin tone, hair style and colour, outfit and colours, glasses, beard; pet fur/belly/ears/collar) are picked from the photo. Every family gets the same consistent house style instead of a per-order illustration (Etsy illustrators charge $20-40 a person for that). Andrew decides whether to add an "artist touch-up" upsell.

**Construction.** Figures: Baltic birch 3 mm, UV printed on the front (the art only: no white flood, a {BORDER} mm bare-birch rim inside the cut; the edges and back stay plain birch), cut to the outline. A tab (14-40 mm wide x {TAB_D:.1f} mm) under the feet drops into a {3.0 + C:.2f} mm slot in the 6.4 mm walnut base, flush with its underside (felt pads lift it). Two slot lines 10 mm apart let neighbours overlap {OVERLAP:.0f} mm like a family photo. Families of 7-8 are scaled down automatically to keep the base under {BASE_MAX:.0f} mm.

**Vendor split.** Pololu: the figures (birch + UV print + cut; one ganged layout per order, {gang[0]:.0f} x {gang[1]:.0f} mm, ~{ORDERS_PER_LAYOUT} families per 12 x 20 in bed). Ponoko: the walnut base (Pololu has no walnut). Two parcels meet at the packer; felt pads drop-shipped. No coloured acrylic.

**UV print.** {sq:.2f} sq ft printed per family; the $50 setup is shared by {ORDERS_PER_LAYOUT} families per bed (a lone rush order carries the whole $50: about +$33).

**Needs a test cut.** Tab fit of 3 mm birch in the {3.0 + C:.2f} mm walnut slots (snug, no wobble), print-to-cut registration on Pololu's UV + laser, and how the muted inks read on bare birch (Pololu prints a white underbase under the art only)."""


def build(members=None, title=TITLE, price=None, write_uv=True, prod_dir=None):
    members = MEMBERS if members is None else members
    if write_uv:
        fixkit_post.reset(SLUG)
    parts, lay, gang = build_parts(members, title, write_uv, prod_dir)
    n = len(members)
    price = price or price_for_size(n)
    H = max(f["h"] for _, f, _, _ in lay["figs"]) + ZB
    L = lay["L"]
    summary = (f"Family figure standees \"{title}\", {L:.0f} x {BASE_D:.0f} x {H:.0f} mm ({L / 25.4:.1f} x "
               f"{BASE_D / 25.4:.1f} x {H / 25.4:.1f} in). {n} illustrated figures of the family "
               f"({', '.join(member_label(i, m).lower() for i, m in enumerate(members))}), each UV printed in a "
               f"flat, muted folk-print style on 3 mm birch (the wood shows round the art) and cut to its outline, stand in a long walnut "
               f"base engraved \"{title}\". Two staggered slot lines let neighbours overlap like a family photo.")
    assembly = [
        "Stick the 4 felt pads under the walnut base, one near each corner.",
        "Peel any protective film off the figures. Each figure has a tab under its feet; the base has two lines of "
        "slots (front and back).",
        "Stand the figures in their slots from left to right as on the card: push the tab straight down until the "
        "feet sit on the walnut. Neighbours stand on different slot lines, so the front one hides a little of the "
        "next, like a family photo.",
        "Dust with a dry soft cloth; keep out of strong direct sun to keep the print bright.",
    ]
    prod = Product(SLUG, "Family Figure Standees", price, "family", summary, parts, camera="front_3q", priority=1,
                   hardware=["4 x self-adhesive felt pads 12 mm x 3 mm (under the base)"], assembly=assembly,
                   sample_text=title,
                   personalization=(
                       "TITLE (engraved, e.g. \"THE KIMS\", up to ~20 characters) and 2-8 family members, each built "
                       "from options: kind adult/teen/child/baby/cat/dog; build broad/slim; skin 1-6; hair "
                       + "/".join(HAIR_STYLES) + "; hair colour " + "/".join(HAIR) + "; outfit " + "/".join(OUTFITS)
                       + "; pose " + "/".join(POSES) + "; pattern yoke/stripes/dots/collar; head tilt"
                       + "; top/bottom/shoe colours " + "/".join(COL) + "; glasses, beard, stripes, wave; pets: fur "
                       + "/".join(FUR) + ", belly colour, ears floppy/pointy, collar colour. Base length scales "
                       "with the family. CSV batch: python kit_family_figure_standees.py --csv orders.csv"))
    uvc, sq = uv_cost(parts)
    prod._hw_cost = FELT_COST + uvc
    hw_note = (f"(felt ${FELT_COST:.2f}; UV print {sq:.2f} sq ft x ${costing.UV_SQFT:.0f} = "
               f"${sq * costing.UV_SQFT:.2f}; UV setup ${costing.UV_SETUP:.0f} / {ORDERS_PER_LAYOUT} families per "
               f"ganged bed) ")
    prod = XA.finish(prod, price, notes_head(lay, members, title, gang, sq), TOUCH, box=BOX_COST, market=MARKET,
                     hw_note=hw_note)
    p50 = XA.price_for(prod, 0.5, 10, BOX_COST)
    prod.process_notes += ("\n**Price ladder by family size** (market band $49-99): "
                           + ", ".join(f"{k} figures ${v}" for k, v in PRICES.items())
                           + f". This {n}-figure set: ${price}; 50% would need ${p50:.0f}.\n")
    prod._p50 = p50
    return prod


@product
def family_figure_standees():
    return build()


# ------------------------------------------------------------------ CSV batch
def parse_member(cell):
    bits = [b.strip() for b in cell.split(",") if b.strip()]
    if not bits:
        return None
    m = {"kind": bits[0].lower()}
    for b in bits[1:]:
        if "=" not in b:
            continue
        k, v = [t.strip() for t in b.split("=", 1)]
        k = k.lower()
        lv = v.lower()
        if k == "skin":
            v = int(v)
        elif lv in ("yes", "true", "y"):
            v = True
        elif lv in ("no", "false", "n"):
            v = False
        elif k != "name":
            v = lv
        m[k] = v
    return m


def run_csv(path, name=None):
    import csv
    rows = R.read_csv(path)
    bname = name or R.tag(os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", bname)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        title = (r.get("title") or TITLE).upper()
        rec = {"row": i, "order_id": oid, "title": title, "members": 0, "base_mm": "", "price": "", "status": ""}
        try:
            members = [m for m in (parse_member(r.get(f"m{k}", "") or "") for k in range(1, 9)) if m]
            d = os.path.join(out, f"{oid}_{R.tag(title)[:30]}")
            prod = build(members, title, write_uv=False, prod_dir=d)
            for p in prod.parts:
                R.write_part_files(p, d, p.name, f"{SLUG} - {p.name} - {title} - {model.MATERIALS[p.material]['label']}")
            b = prod.parts[0].shape.bounds
            rec.update(members=len(members), base_mm=f"{b[2] - b[0]:.0f}", price=prod.price, status="OK")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:60]:8} {oid} {title} {rec['members']} members")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family figure standees: per-order cut + print files")
    ap.add_argument("--csv", help="columns title, order_id, m1 ... m8 (each \"kind, key=value, ...\")")
    ap.add_argument("--name", default=None, help="batch folder name")
    ap.add_argument("--cost", action="store_true", help="cost + margin for 2..8 members")
    a = ap.parse_args()
    if a.cost:
        tmp = os.path.join(os.environ.get("TEMP", "."), "ffs_cost")
        for k in range(2, 9):
            p = build((MEMBERS * 2)[:k], write_uv=False, prod_dir=tmp)
            b = p.parts[0].shape.bounds
            print(k, p.price, f"margin {p._margin10 * 100:.1f}%  cost ${p._cost10:.2f}  50% at ${p._p50:.0f}  "
                  f"base {b[2] - b[0]:.0f} mm")
    elif a.csv:
        man = run_csv(a.csv, a.name)
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    else:
        ap.print_help()
