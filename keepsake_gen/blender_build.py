"""Build dimensioned 3D models from <slug>.geometry.json (written by run_all.py).

Run headless (Blender 5.2):
  blender -b --factory-startup --python blender_build.py -- [--samples 128] [--no-render] slug1 slug2 ...
  (no slugs = every product folder in 05_3D_Models)

For each product it writes 05_3D_Models/<slug>/<slug>.blend, <slug>.glb,
<slug>_preview.png and <slug>.model_report.json (dimensions + manifold check).
Every laser part is the exact outline from the DXF, extruded to the material
thickness; engraving is a real boolean recess (0.15-0.4 mm deep).
"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MODELS = os.path.join(ROOT, "05_3D_Models")
MM = 0.001

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = 128
RENDER = True
RES = (1600, 1200)
GLB_ONLY = False
VIEW = "AgX"
EXPOSURE = -0.3
slugs = []
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--no-render":
        RENDER = False; i += 1; continue
    if a == "--glb-only":
        GLB_ONLY = True; i += 1; continue
    if a == "--view":
        VIEW, EXPOSURE = argv[i + 1], float(argv[i + 2]); i += 3; continue
    if a == "--res":
        RES = (int(argv[i + 1]), int(argv[i + 2])); i += 3; continue
    slugs.append(a); i += 1


# ------------------------------------------------------------------ materials
def _bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    return nt, nt.nodes.get("Principled BSDF")


def wood(name, light, dark, scale=1.0, rough=0.55, coat=0.15):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2 * scale, 14.0 * scale, 1.2 * scale)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.0
    nz.inputs["Detail"].default_value = 10.0
    nz.inputs["Roughness"].default_value = 0.6
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 3.0
    wv.inputs["Distortion"].default_value = 12.0
    wv.inputs["Detail"].default_value = 6.0
    wv.inputs["Detail Scale"].default_value = 1.5
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*dark, 1)
    cr.color_ramp.elements[1].color = (*light, 1)
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[1].position = 0.95
    mid = cr.color_ramp.elements.new(0.55)
    mid.color = (*[(2 * l + d) / 3 for l, d in zip(light, dark)], 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], mix.inputs["A"])
    nt.links.new(nz.outputs["Fac"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    m.diffuse_color = (*[(l + d) / 2 for l, d in zip(light, dark)], 1)
    return m


def plain(name, color, rough=0.5, metal=0.0, trans=0.0, ior=1.49, coat=0.0, alpha=1.0, aniso=0.0):
    m = bpy.data.materials.new(name)
    nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Alpha"].default_value = alpha
    if aniso:
        b.inputs["Anisotropic"].default_value = aniso
    m.diffuse_color = (*color, 1)
    return m


def photo_mat():
    """Stand-in for a customer photo: warm sunset gradient with a soft vignette."""
    m = bpy.data.materials.new("photo_placeholder")
    nt, b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].color = (0.18, 0.12, 0.10, 1)
    els[1].color = (0.98, 0.72, 0.42, 1)
    e = els.new(0.55)
    e.color = (0.85, 0.45, 0.28, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    m.diffuse_color = (0.8, 0.55, 0.35, 1)
    return m


def build_materials():
    M = {
        "walnut": wood("walnut", (0.20, 0.11, 0.06), (0.07, 0.035, 0.02), rough=0.5),
        "maple": wood("maple", (0.86, 0.72, 0.52), (0.70, 0.54, 0.35), rough=0.5),
        "birch": wood("birch", (0.88, 0.76, 0.58), (0.74, 0.60, 0.42), scale=1.3, rough=0.6),
        "pine": wood("pine", (0.85, 0.66, 0.42), (0.62, 0.42, 0.22), scale=0.8, rough=0.6),
        "sage": plain("sage_paint", (0.47, 0.53, 0.43), rough=0.7),
        "cream": plain("cream", (0.90, 0.86, 0.76), rough=0.45),
        "acrylic_clear": plain("acrylic_clear", (0.95, 0.97, 0.98), rough=0.02, trans=1.0),
        "acrylic_frost": plain("acrylic_frost", (0.93, 0.95, 0.96), rough=0.35, trans=1.0),
        "gold_mirror": plain("gold_mirror", (0.95, 0.75, 0.38), rough=0.08, metal=1.0),
        "navy": plain("navy_plastic", (0.02, 0.04, 0.13), rough=0.35, coat=0.3),
        "black_metal": plain("black_powdercoat", (0.02, 0.02, 0.02), rough=0.45, metal=0.3),
        "brushed_alu": plain("brushed_alu", (0.80, 0.80, 0.82), rough=0.3, metal=1.0, aniso=0.6),
        "brushed_gold": plain("brushed_gold", (0.86, 0.66, 0.32), rough=0.3, metal=1.0, aniso=0.6),
        "brass": plain("brass", (0.80, 0.60, 0.25), rough=0.25, metal=1.0),
        "leather": plain("leather", (0.20, 0.10, 0.06), rough=0.65),
        "hardboard": plain("hardboard", (0.32, 0.22, 0.14), rough=0.8),
        "glass": plain("glass", (0.95, 0.97, 0.97), rough=0.0, trans=1.0, ior=1.5),
        "bottle_glass": plain("bottle_glass", (0.05, 0.12, 0.05), rough=0.05, trans=0.9, ior=1.5),
        "velvet": plain("velvet", (0.35, 0.03, 0.06), rough=0.9),
        "paper": plain("paper", (0.95, 0.93, 0.88), rough=0.85),
        "tassel": plain("tassel_silk", (0.08, 0.12, 0.35), rough=0.6),
        "rubber": plain("rubber", (0.05, 0.05, 0.05), rough=0.9),
        "photo": photo_mat(),
        # engraving finishes
        "eng_dark": plain("engrave_burn_dark", (0.035, 0.02, 0.012), rough=0.9),
        "eng_burn": plain("engrave_burn", (0.075, 0.035, 0.015), rough=0.9),
        "eng_frost": plain("engrave_frost", (0.92, 0.93, 0.94), rough=0.85),
        "eng_gold": plain("engrave_gold", (0.85, 0.65, 0.28), rough=0.35, metal=0.9),
        "eng_black": plain("engrave_black", (0.03, 0.025, 0.02), rough=0.6),
        "eng_silver": plain("engrave_silver", (0.75, 0.75, 0.76), rough=0.4, metal=1.0),
        "eng_sage": plain("engrave_sage_fill", (0.30, 0.38, 0.28), rough=0.7),
    }
    # Extra photo-matched finishes are used only by explicitly rebuilt products.
    M.update({
        'oak_photo': wood('oak_photo', (0.50,0.28,0.10), (0.23,0.11,0.035), scale=4, rough=0.58),
        'pale_photo': wood('pale_photo', (0.68,0.48,0.24), (0.50,0.32,0.14), scale=4, rough=0.58),
        'pink_photo': plain('blush_paint', (0.65,0.40,0.36), rough=0.7),
        'rust_photo': plain('rust_brown_paint', (0.30,0.10,0.05), rough=0.7),
        'champagne_photo': plain('champagne_frame', (0.45,0.39,0.28), rough=0.4, metal=0.35),
        'navy_photo': plain('navy_photo_finish', (0.006,0.012,0.03), rough=0.45),
        'forest_photo': plain('forest_paint', (0.075,0.14,0.095), rough=0.7),
        'burgundy_photo': plain('burgundy_paint', (0.30,0.035,0.055), rough=0.7),
        'ochre_photo': plain('ochre_paint', (0.60,0.36,0.09), rough=0.65),
        'ivory_photo': plain('ivory_paint', (0.84,0.78,0.65), rough=0.65),
        'orange_photo': plain('orange_acrylic', (0.85,0.17,0.01), rough=0.25, coat=0.3),  # award-plaque icons
        'red_photo': plain('red_acrylic', (0.36,0.006,0.008), rough=0.25, coat=0.3),  # award-plaque icons (tractor)
        'yellow_photo': plain('yellow_acrylic', (0.62,0.25,0.0), rough=0.25, coat=0.3),  # award-plaque icons (school bus)
        'teal_photo': plain('teal_acrylic', (0.003,0.105,0.08), rough=0.45, coat=0.2),  # upright-trophy icons (climbing hold)
        'paint_red_photo': plain('paint_red_acrylic', (0.42,0.004,0.003), rough=0.22, coat=0.35),  # art-league-palette-award dabs
        'paint_yellow_photo': plain('paint_yellow_acrylic', (0.80,0.42,0.0), rough=0.3, coat=0.15),  # art-league-palette-award dabs
        'paint_blue_photo': plain('paint_blue_acrylic', (0.010,0.045,0.40), rough=0.22, coat=0.35),  # art-league-palette-award dabs
        'paint_green_photo': plain('paint_green_acrylic', (0.006,0.14,0.020), rough=0.22, coat=0.35),  # art-league-palette-award dabs
        'paint_white_photo': plain('paint_white_acrylic', (0.80,0.80,0.77), rough=0.22, coat=0.35),  # art-league-palette-award dabs
    })
    return M


ENGRAVE_FOR = {
    'navy_photo':'eng_gold', 'oak_photo':'eng_dark', 'pale_photo':'eng_dark', 'pink_photo':'eng_gold', 'forest_photo':'eng_gold',
    'burgundy_photo':'eng_gold', 'ochre_photo':'eng_dark', 'ivory_photo':'eng_dark',
    "walnut": "eng_dark", "maple": "eng_burn", "birch": "eng_burn", "pine": "eng_burn",
    "hardboard": "eng_dark", "sage": "eng_burn", "cream": "eng_dark",
    "acrylic_clear": "eng_frost", "acrylic_frost": "eng_frost", "gold_mirror": "eng_frost",
    "navy": "eng_gold", "black_metal": "eng_silver", "brushed_alu": "eng_black",
    "brushed_gold": "eng_black", "brass": "eng_black", "leather": "eng_dark",
}


# ------------------------------------------------------------------ geometry
def _rings(gj):
    if gj is None:
        return []
    if gj["type"] == "Polygon":
        return [r for r in gj["coordinates"]]
    if gj["type"] == "MultiPolygon":
        return [r for poly in gj["coordinates"] for r in poly]
    if gj["type"] == "GeometryCollection":
        out = []
        for g in gj["geometries"]:
            out += _rings(g)
        return out
    return []


def solid_from_geojson(name, tm, thickness_mm, z0_mm=0.0):
    """Extrude a pre-triangulated 2D shape {v, t, r} (see model.trimesh2d) into a
    watertight prism from z0 to z0+thickness (mm -> m)."""
    z0, z1 = z0_mm * MM, (z0_mm + thickness_mm) * MM
    bm = bmesh.new()
    lo = [bm.verts.new((x * MM, y * MM, z0)) for x, y in tm["v"]]
    hi = [bm.verts.new((x * MM, y * MM, z1)) for x, y in tm["v"]]
    for a, b, c in tm["t"]:
        try:
            bm.faces.new((hi[a], hi[b], hi[c]))
            bm.faces.new((lo[a], lo[c], lo[b]))
        except ValueError:
            pass
    for ring in tm["r"]:
        n = len(ring)
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            try:
                bm.faces.new((lo[a], lo[b], hi[b], hi[a]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def boolean_cut(target, cutter_gj, z0, depth, mat, transform=None):
    """Recess `cutter_gj` into target between z0 and z0+depth (mm, local)."""
    if cutter_gj is None:
        return
    cut = solid_from_geojson(target.name + "_cutter", cutter_gj, depth, z0)
    if transform is not None:
        cut.data.transform(transform)
    cut.data.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(cut.data)
    cutter_ok = all(e.is_manifold for e in bm.edges)
    bm.free()
    for solver in (("MANIFOLD", "EXACT") if cutter_ok else ("EXACT",)):
        mod = target.modifiers.new("engrave", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        try:
            mod.solver = solver
        except Exception:
            target.modifiers.remove(mod)
            continue
        mod.object = cut
        try:
            mod.material_mode = "TRANSFER"
        except Exception:
            pass
        bpy.context.view_layer.objects.active = target
        before = len(target.data.polygons)
        with bpy.context.temp_override(object=target, active_object=target):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        if len(target.data.polygons) != before:
            break
    bpy.data.objects.remove(cut)


def apply_pose(obj, pose):
    rx, ry, rz = [math.radians(a) for a in pose["rot"]]
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = (rx, ry, rz)
    obj.location = Vector(pose["loc"]) * MM


def build_part(p, M, root):
    t = p["t"]
    base_mat = M[p["render"]]
    objs = []
    proto = solid_from_geojson(p["name"], p["shape"], t)
    proto.data.materials.append(base_mat)
    d = min(0.4, t * 0.3)
    top = p["engrave_face"] == "top"
    if p.get("engrave"):
        boolean_cut(proto, p["engrave"], (t - d) if top else -d, 2 * d, M[p.get('engrave_render') or ENGRAVE_FOR.get(p["render"], "eng_dark")])
    if p.get('engrave_left'):
        transform=Matrix.Translation((0,0,t*MM)) @ Matrix.Rotation(math.pi/2,4,'Y')
        boolean_cut(proto,p['engrave_left'],-d,2*d,M[p.get('engrave_render') or ENGRAVE_FOR.get(p['render'],'eng_dark')],transform)
    if p.get('engrave_right'):
        width=max(v[0] for v in p['shape']['v'])
        transform=Matrix.Translation((width*MM,0,0)) @ Matrix.Rotation(-math.pi/2,4,'Y')
        boolean_cut(proto,p['engrave_right'],-d,2*d,M[ENGRAVE_FOR.get(p['render'],'eng_dark')],transform)
    if p.get('engrave_upper'):
        height=max(v[1] for v in p['shape']['v'])
        transform=Matrix.Translation((0,height*MM,0)) @ Matrix.Rotation(math.pi/2,4,'X')
        boolean_cut(proto,p['engrave_upper'],-d,2*d,M[ENGRAVE_FOR.get(p['render'],'eng_dark')],transform)
    if p.get("photo"):
        boolean_cut(proto, p["photo"], t - 0.05, 0.1, M["photo"])
    if p.get("grooves"):
        boolean_cut(proto, p["grooves"], t - 0.3, 0.6, M["eng_dark"])
    for i, pose in enumerate(p["poses"]):
        o = proto if i == 0 else proto.copy()
        if i:
            o.data = proto.data          # linked duplicate - same mesh, saves memory
            bpy.context.scene.collection.objects.link(o)
            o.name = f"{p['name']}.{i + 1:02d}"
        apply_pose(o, pose)
        o.parent = root
        o["material"] = p["material"]
        o["thickness_mm"] = t
        objs.append(o)
    if not p["poses"]:
        bpy.data.objects.remove(proto)
    return objs


def build_component(c, M, root):
    k, d = c["kind"], c["dims"]
    objs = []
    for pose in c["poses"]:
        bm = bmesh.new()
        if k == "box":
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector((d[0] * MM, d[1] * MM, d[2] * MM)), verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector((d[0] / 2 * MM, d[1] / 2 * MM, d[2] / 2 * MM)), verts=bm.verts)
        elif k == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d[0] * MM, radius2=d[0] * MM,
                                  depth=d[1] * MM)
            bmesh.ops.translate(bm, vec=Vector((0, 0, d[1] / 2 * MM)), verts=bm.verts)
        elif k == "torus":
            # ring of radius d[0], tube radius d[1]
            segs, sides = 48, 12
            verts = []
            for i in range(segs):
                a = 2 * math.pi * i / segs
                row = []
                for j in range(sides):
                    b = 2 * math.pi * j / sides
                    r = d[0] + d[1] * math.cos(b)
                    row.append(bm.verts.new((r * math.cos(a) * MM, r * math.sin(a) * MM, d[1] * math.sin(b) * MM)))
                verts.append(row)
            for i in range(segs):
                for j in range(sides):
                    bm.faces.new((verts[i][j], verts[(i + 1) % segs][j],
                                  verts[(i + 1) % segs][(j + 1) % sides], verts[i][(j + 1) % sides]))
        elif k == "bottle":
            r, h = d[0], d[1]
            prof = [(0, 0), (r, 0), (r, h * 0.62), (r * 0.42, h * 0.78), (r * 0.36, h * 0.98), (0, h * 0.98)]
            segs = 48
            rings = []
            for (pr, pz) in prof:
                rings.append([bm.verts.new((pr * math.cos(2 * math.pi * s / segs) * MM,
                                            pr * math.sin(2 * math.pi * s / segs) * MM, pz * MM))
                              for s in range(segs)])
            for a, b in zip(rings, rings[1:]):
                for s in range(segs):
                    bm.faces.new((a[s], a[(s + 1) % segs], b[(s + 1) % segs], b[s]))
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        elif k == "photo":
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=Vector((d[0] * MM, d[1] * MM, 0.4 * MM)), verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector((d[0] / 2 * MM, d[1] / 2 * MM, 0.2 * MM)), verts=bm.verts)
        me = bpy.data.meshes.new(c["name"])
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(c["name"], me)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(M[c["material"]] if c["material"] in M else M["black_metal"])
        if k in ("cyl", "torus", "bottle"):
            for f in o.data.polygons:
                f.use_smooth = True
        apply_pose(o, pose)
        o.parent = root
        o["component"] = True
        objs.append(o)
    return objs


# ------------------------------------------------------------------ scene
def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.film_transparent = False
    sc.view_settings.view_transform = VIEW
    if VIEW == "AgX":
        sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = EXPOSURE
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.unit_settings.scale_length = 1.0
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                if any(d.type == dev_type for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == dev_type
                    sc.cycles.device = "GPU"
                    break
            except Exception:
                continue
    except Exception:
        pass
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.93, 0.91, 0.88, 1)
    bg.inputs["Strength"].default_value = 0.25


def backdrop(bb_min, bb_max, wall, M):
    """Seamless photo-studio sweep (floor curving up into a back wall)."""
    span = max((bb_max - bb_min).length, 0.1)
    width = span * 12
    if wall:
        # product hangs on a flat wall: wall plane touching its back, floor far below
        back_y = bb_max.y + 0.0003
        r = span * 0.05
        floor_z = bb_min.z - span * 0.6
    else:
        back_y = bb_max.y + span * 0.8
        r = span * 1.0
        floor_z = bb_min.z
    prof = [(-span * 8, floor_z)]
    for k in range(17):
        a = math.radians(270 + 90 * k / 16)
        prof.append((back_y - r + r * math.cos(a) + r * 0, floor_z + r + r * math.sin(a)))
    prof.append((back_y, floor_z + span * 8))
    bm = bmesh.new()
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new("_backdrop")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("_backdrop", me)
    bpy.context.scene.collection.objects.link(o)
    for f in me.polygons:
        f.use_smooth = True
    o.data.materials.append(plain("backdrop", (0.80, 0.77, 0.72) if not wall else (0.84, 0.82, 0.78),
                                  rough=0.85))


def lights(center, radius):
    def area(name, direction, power, size, color=(1, 0.97, 0.92)):
        L = bpy.data.lights.new(name, "AREA")
        dist = radius * 4.5
        L.energy = power * dist ** 2      # constant illuminance whatever the product size
        L.size = size * radius
        L.color = color
        o = bpy.data.objects.new(name, L)
        bpy.context.scene.collection.objects.link(o)
        o.location = center + Vector(direction).normalized() * dist
        o.rotation_euler = (center - o.location).to_track_quat("-Z", "Y").to_euler()
    area("_key", (-1.0, -1.6, 1.4), 32, 2.5)
    area("_fill", (1.6, -1.0, 0.6), 10, 3.0, (0.92, 0.95, 1.0))
    area("_rim", (1.2, 0.35, 1.9), 22, 2.0)


def camera(center, bb_min, bb_max, mode):
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("_camera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    if mode == "wall":
        az, el = -14, 8
    elif mode == "top_3q":
        az, el = -28, 42
    else:
        az, el = -28, 16
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                -math.cos(math.radians(az)) * math.cos(math.radians(el)),
                math.sin(math.radians(el))))
    # fit: distance so the bounding box corners fall inside the frame
    fov = 2 * math.atan(cam_data.sensor_width / 2 / cam_data.lens)
    aspect = RES[0] / RES[1]
    corners = [Vector((x, y, z)) for x in (bb_min.x, bb_max.x) for y in (bb_min.y, bb_max.y)
               for z in (bb_min.z, bb_max.z)]
    dist = 0.05
    for _ in range(60):
        cam.location = center + d * dist
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        ok = True
        for c in corners:
            p = inv @ c
            if p.z >= -1e-4:
                ok = False
                break
            sx = abs(p.x / -p.z) / math.tan(fov / 2)
            sy = abs(p.y / -p.z) / math.tan(fov / 2) * aspect
            if sx > 0.86 or sy > 0.86:
                ok = False
                break
        if ok:
            break
        dist *= 1.12
    cam_data.clip_start = 0.005
    cam_data.clip_end = 100


def manifold_report(objs):
    rep = []
    for o in objs:
        if o.type != "MESH" or o.get("component"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        rep.append({"object": o.name, "non_manifold_edges": nm, "faces": len(bm.faces)})
        bm.free()
    return rep


# ------------------------------------------------------------------ glTF export
# Procedural (node) wood does not survive glTF, so for the .glb each procedural
# material is baked once to a tileable-enough 1024 px texture covering TILE_M x
# TILE_M of real wood, every mesh gets real-scale box-projected UVs, and the
# export uses plain image-textured copies of the materials. The .blend keeps the
# procedural originals.
TILE_M = 0.6
TEX_DIR = os.path.join(MODELS, "_textures")


def _is_procedural(mat):
    if not mat or not mat.use_nodes or mat.name.endswith("_gltf"):
        return False
    b = mat.node_tree.nodes.get("Principled BSDF")
    return b is not None and b.inputs["Base Color"].is_linked


def bake_texture(mat, size=1024):
    os.makedirs(TEX_DIR, exist_ok=True)
    path = os.path.join(TEX_DIR, f"{mat.name}.jpg")
    if os.path.exists(path):
        return bpy.data.images.load(path, check_existing=True)
    sc = bpy.context.scene
    old_samples = sc.cycles.samples
    sc.cycles.samples = 4
    bpy.ops.mesh.primitive_plane_add(size=TILE_M, location=(0, 0, -50))
    plane = bpy.context.active_object
    tmp = mat.copy()
    plane.data.materials.append(tmp)
    img = bpy.data.images.new(f"{mat.name}_bake", size, size)
    tex = tmp.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tmp.node_tree.nodes.active = tex
    bpy.ops.object.select_all(action="DESELECT")
    plane.select_set(True)
    bpy.context.view_layer.objects.active = plane
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=0, use_clear=True)
    img.filepath_raw = path
    img.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    img.save()
    bpy.data.objects.remove(plane)
    bpy.data.materials.remove(tmp)
    sc.cycles.samples = old_samples
    return bpy.data.images.load(path, check_existing=True)


def box_uvs(me):
    """Real-scale box projection: 1 UV unit = TILE_M metres; grain runs along local X."""
    if me.uv_layers:
        return
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a, b = ((co.x, co.y) if ax == 2 else (co.x, co.z) if ax == 1 else (co.y, co.z))
            uv.data[li].uv = (a / TILE_M, b / TILE_M)


def gltf_material(mat):
    b = mat.node_tree.nodes.get("Principled BSDF")
    em = bpy.data.materials.new(mat.name + "_gltf")
    em.use_nodes = True
    eb = em.node_tree.nodes.get("Principled BSDF")
    for k in ("Roughness", "Metallic", "Coat Weight"):
        eb.inputs[k].default_value = b.inputs[k].default_value
    if mat.name.startswith("photo"):
        # stand-in for the customer's photo: a flat warm tone is enough
        eb.inputs["Base Color"].default_value = (0.80, 0.55, 0.38, 1)
    else:
        tex = em.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bake_texture(mat)
        em.node_tree.links.new(tex.outputs["Color"], eb.inputs["Base Color"])
        eb.inputs["Base Color"].default_value = (*mat.diffuse_color[:3], 1)
    em.diffuse_color = mat.diffuse_color
    return em


def export_glb(objs, root, path):
    swap = {}
    for o in objs:
        if o.type != "MESH":
            continue
        box_uvs(o.data)
        for slot in o.material_slots:
            m = slot.material
            if _is_procedural(m):
                if m.name not in swap:
                    swap[m.name] = gltf_material(m)
                slot.material = swap[m.name]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    root.select_set(True)
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
              export_image_format="JPEG", export_draco_mesh_compression_enable=True,
              export_draco_mesh_compression_level=6)
    try:
        bpy.ops.export_scene.gltf(**kw, export_jpeg_quality=85)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)


def export_glb_from_blend(slug):
    """Re-export the .glb from a saved .blend (no rebuild, no re-render)."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODELS, slug, f"{slug}.blend"))
    setup_render()   # re-detect the GPU for baking
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    export_glb(objs, root, os.path.join(MODELS, slug, f"{slug}.glb"))


def build_product(slug, M_cache=None):
    path = os.path.join(MODELS, slug, f"{slug}.geometry.json")
    data = json.load(open(path, encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render()
    M = build_materials()
    root = bpy.data.objects.new(slug, None)
    bpy.context.scene.collection.objects.link(root)
    objs = []
    for p in data["parts"]:
        objs += build_part(p, M, root)
    for c in data["components"]:
        objs += build_component(c, M, root)
    # lean (easel display) about the bottom-front edge
    if data.get("lean"):
        root.rotation_euler = (math.radians(-data["lean"]), 0, 0)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    bb_min = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    bb_max = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    # rest the product on the floor
    root.location.z -= bb_min.z
    bb_max.z -= bb_min.z
    bb_min.z = 0
    bpy.context.view_layer.update()
    part_objs = [o for o in objs if not o.get("component")]
    ppts = [o.matrix_world @ Vector(v) for o in part_objs for v in o.bound_box]
    dims_mm = [round((max(p[i] for p in ppts) - min(p[i] for p in ppts)) / MM, 1) for i in range(3)]
    center = (bb_min + bb_max) / 2
    radius = max((bb_max - bb_min).length / 2, 0.02)
    backdrop(bb_min, bb_max, data["stand"] == "wall", M)
    lights(center, radius)
    camera(center, bb_min, bb_max, data["camera"])
    outdir = os.path.join(MODELS, slug)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, f"{slug}.blend"), compress=True)
    rep = {"slug": slug, "overall_dims_mm_xyz": dims_mm, "objects": manifold_report(objs),
           "parts": len(part_objs), "components": len(objs) - len(part_objs)}
    rep["all_manifold"] = all(r["non_manifold_edges"] == 0 for r in rep["objects"])
    if RENDER:
        bpy.context.scene.render.filepath = os.path.join(outdir, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
    # GLB last: it swaps in baked-texture materials (the saved .blend keeps the procedural ones)
    export_glb(objs, root, os.path.join(outdir, f"{slug}.glb"))
    json.dump(rep, open(os.path.join(outdir, f"{slug}.model_report.json"), "w"), indent=1)
    return rep


if __name__ == "__main__":
    if not slugs:
        slugs = sorted(d for d in os.listdir(MODELS)
                       if os.path.exists(os.path.join(MODELS, d, f"{d}.geometry.json")))
    for s in slugs:
        t0 = time.time()
        if GLB_ONLY:
            try:
                export_glb_from_blend(s)
                print(f"GLB {s}: {os.path.getsize(os.path.join(MODELS, s, s + '.glb')) / 1e6:.2f} MB, "
                      f"{time.time() - t0:.0f}s", flush=True)
            except Exception as e:
                import traceback
                traceback.print_exc()
                print(f"FAILED {s}: {e}", flush=True)
            continue
        try:
            r = build_product(s)
            print(f"BUILT {s}: dims {r['overall_dims_mm_xyz']} mm, manifold={r['all_manifold']}, "
                  f"{time.time() - t0:.0f}s", flush=True)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"FAILED {s}: {e}", flush=True)
