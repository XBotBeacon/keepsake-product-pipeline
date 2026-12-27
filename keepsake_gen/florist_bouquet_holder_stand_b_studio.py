"""Studio renders for kit_florist_bouquet_holder_stand_b.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python florist_bouquet_holder_stand_b_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--empty] [--no-heads] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py / the held kit's studio script: studio_render.py's look is
exec'd in memory, the model is loaded from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the invisible window occluder is removed, and the world is a plain warm-neutral colour (no HDRI streaks in
the glass). The key is a warm window-sized area light from the left.

Display props (NOT included in the kit; the five glass vials ARE included): eucalyptus posies tied with twine,
standing in water in three vials (holes 2-4, as in the concept), with a few billy-button heads; the outer two vials
are left empty. --empty renders the stand with its empty vials only; --no-heads drops the billy buttons.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png                        (--mode midcheck; refuses to overwrite)
  main.png, main_sq.png, measure.json (--mode main)
  front.png (+ measure.json entry)    (--mode front)
and 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), 05_3D_Models/<slug>/_test.png (--mode test).
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

SLUG = "florist-bouquet-holder-stand-b"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
KG = os.path.join(ROOT, "08_Tools", "keepsake_gen")
OUT = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREV_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (OUT, PREV_DIR):
    assert os.path.isabs(_d)
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
STUDIO = os.path.join(KG, "studio_render.py")
MM = 0.001
README_WH = (500.0, 102.0)
CONCEPT = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "concept", "florist-bouquet-holder-stand", "main.png")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, EMPTY, HEADS, BORDER = "main", 160, None, False, True, None
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--empty":
        EMPTY = True; i += 1; continue
    if a == "--no-heads":
        HEADS = False; i += 1; continue
    if a == "--border":
        BORDER = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 4.0) if MODE == "front" else (-19.0, 10.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_fbhs_b", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade (as the held kit's studio script): paler creamy birch, walnut a touch less orange, browner burn
ns["BIRCH"].update(light=(0.80, 0.67, 0.49), dark=(0.66, 0.52, 0.34), figure_k=0.16)
ns["WALNUT"].update(light=(0.128, 0.070, 0.042), dark=(0.030, 0.016, 0.010))
ns["ENGRAVE_ON_WALNUT"] = (0.016, 0.0075, 0.0035)
# birch cut edges: a medium laser-char tan instead of near-black, so the two 3 mm layers' ply stacks
# (alternating plies + dark glue lines, from studio_render's own ply shader) read on the top's edge (midcheck fix 5)
ns["CHAR_BIRCH"] = (0.38, 0.24, 0.12)

# vial numbers (mm), as the kit module / grade script
V_R, V_WALL, V_BOT, V_L = 19.0, 1.2, 1.8, 56.0
TOP_Z = 102.0 * MM
TIE_DZ = 30.0 * MM            # twine tie height above the rail top
PROPS = []
BUNCH_HOLES = (1, 2, 3)      # vials with posies (0-based, left to right); 0 and 4 stay empty


# ------------------------------------------------------------------ materials
def nodes_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes.get("Principled BSDF")


def water_mat():
    m, nt, b = nodes_mat("prop_water")
    b.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Transmission Weight"].default_value = 1.0
    return m


def leaf_mat():
    """Eucalyptus: glaucous sage-green, waxy sheen, slight translucency, faint lighter midrib, per-leaf variation."""
    m, nt, b = nodes_mat("prop_eucalyptus_leaf")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])
    d = nt.nodes.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Y"], d.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    nt.links.new(d.outputs[0], ab.inputs[0])
    rib = nt.nodes.new("ShaderNodeMapRange")
    rib.inputs["From Min"].default_value = 0.012
    rib.inputs["From Max"].default_value = 0.035
    rib.inputs["To Min"].default_value = 1.0
    rib.inputs["To Max"].default_value = 0.0
    nt.links.new(ab.outputs[0], rib.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0
    nt.links.new(uv.outputs["UV"], nz.inputs["Vector"])
    base = nt.nodes.new("ShaderNodeMix"); base.data_type = "RGBA"
    base.inputs[6].default_value = (0.120, 0.180, 0.135, 1)
    base.inputs[7].default_value = (0.185, 0.245, 0.190, 1)
    nt.links.new(nz.outputs["Fac"], base.inputs[0])
    var = nt.nodes.new("ShaderNodeHueSaturation")
    vr = nt.nodes.new("ShaderNodeMapRange")
    vr.inputs["To Min"].default_value = 0.82
    vr.inputs["To Max"].default_value = 1.15
    nt.links.new(oi.outputs["Random"], vr.inputs["Value"])
    nt.links.new(vr.outputs["Result"], var.inputs["Value"])
    nt.links.new(base.outputs[2], var.inputs["Color"])
    ribmix = nt.nodes.new("ShaderNodeMix"); ribmix.data_type = "RGBA"
    nt.links.new(rib.outputs["Result"], ribmix.inputs[0])
    nt.links.new(var.outputs["Color"], ribmix.inputs[6])
    ribmix.inputs[7].default_value = (0.30, 0.34, 0.25, 1)
    nt.links.new(ribmix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.48
    b.inputs["Specular IOR Level"].default_value = 0.35
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.5
        b.inputs["Sheen Roughness"].default_value = 0.4
        b.inputs["Sheen Tint"].default_value = (0.75, 0.82, 0.80, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (0.20, 0.30, 0.08, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.18
    out = nt.nodes.get("Material Output")
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.15, 0.22, 0.17, 1)
    return m


def flat_mat(name, col, rough=0.5, sheen=0.0):
    m, nt, b = nodes_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    m.diffuse_color = (*col, 1)
    return m


def button_mat():
    """Billy buttons: tightly packed tiny florets -> Voronoi bump + colour in the crevices, matte mustard."""
    m, nt, b = nodes_mat("prop_billy_button")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 520.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.0006
    nt.links.new(vo.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.32, 0.16, 0.005, 1)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].color = (0.80, 0.50, 0.02, 1)
    ramp.color_ramp.elements[1].position = 0.12
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = 0.1
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.001
    m.diffuse_color = (0.8, 0.5, 0.02, 1)
    return m


def twine_mat():
    """Jute twine (copied from the held kit's studio script)."""
    m, nt, b = nodes_mat("prop_twine_jute")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 900.0
    wv.inputs["Distortion"].default_value = 6.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2500.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.21, 0.11, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.49, 0.30, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.0004
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], mx.inputs[0])
    nt.links.new(nz.outputs["Fac"], mx.inputs[1])
    nt.links.new(mx.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.8
    m.diffuse_color = (0.5, 0.38, 0.22, 1)
    return m


# ------------------------------------------------------------------ meshes
def link(name, me, mat=None):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat is not None and not me.materials:
        me.materials.append(mat)
    o["prop"] = True
    PROPS.append(o)
    return o


def revolve(name, prof, cx, cy, segs=64):
    bm = bmesh.new()
    rings = []
    for pr, pz in prof:
        if pr == 0.0:
            rings.append([bm.verts.new((cx, cy, pz))])
        else:
            rings.append([bm.verts.new((cx + pr * math.cos(2 * math.pi * s / segs),
                                        cy + pr * math.sin(2 * math.pi * s / segs), pz)) for s in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for s in range(segs):
            if len(a) == 1:
                bm.faces.new((a[0], b[s], b[(s + 1) % segs]))
            elif len(b) == 1:
                bm.faces.new((a[s], b[0], a[(s + 1) % segs]))
            else:
                bm.faces.new((a[s], b[s], b[(s + 1) % segs], a[(s + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def water(base, mat):
    """Water column: touches the glass's inner wall (0.02 mm into it), flat meniscus 20 mm below the vial top,
    with a small upturn where it meets the glass. Closed, outward normals."""
    x, y, z0 = base
    r = (V_R - V_WALL + 0.02) * MM
    fi = 2.8 * MM
    zb = z0 + V_BOT * MM
    zt = z0 + (V_L - 20.0) * MM
    prof = [(0.0, zb)]
    for k in range(7):
        a = math.radians(90 * k / 6)
        prof.append((r - fi + fi * math.sin(a), zb + fi - fi * math.cos(a)))
    prof += [(r, zt + 1.0 * MM), (r - 0.5 * MM, zt + 0.3 * MM), (r - 1.8 * MM, zt + 0.04 * MM), (0.0, zt)]
    return link("prop_water", revolve("prop_water", prof, x, y), mat)


def leaf_mesh(name, length, width, cup=0.10, droop=0.10):
    """Ovate eucalyptus leaf, base at the origin, pointing +X, normal +Z; cupped across, drooping along.
    UV: u along the length, v across (midrib at v = 0.5)."""
    nu, nv = 14, 8
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i in range(nu + 1):
        t = i / nu
        half = 0.5 * width * (math.sin(math.pi * min(1.0, t ** 0.75)) ** 0.85)
        half = max(half, 0.25 * MM) if 0 < i < nu else 0.0
        row = []
        for j in range(nv + 1):
            s = j / nv * 2 - 1
            yv = s * half
            z = cup * width * (s * s) * (half / (0.5 * width)) - droop * length * t * t
            row.append((bm.verts.new((t * length, yv, z)), (t, j / nv)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            vs = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
            try:
                f = bm.faces.new([v for v, _ in vs])
            except ValueError:
                continue
            for lp, (_, uv) in zip(f.loops, vs):
                lp[uvl].uv = uv
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def curve_obj(name, pts, radii, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for k, (p, r) in enumerate(zip(pts, radii)):
        sp.points[k].co = (p.x, p.y, p.z, 1)
        sp.points[k].radius = r
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o["prop"] = True
    PROPS.append(o)
    return o


def bez(p0, p1, p2, t):
    return p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t


def frame_from(tang, d):
    """Orthonormal basis with x = leaf direction d, y across the leaf, z = leaf face normal."""
    x = d.normalized()
    y = tang.cross(x)
    if y.length < 1e-6:
        y = Vector((0, 1, 0)).cross(x)
    y = y.normalized()
    z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()


LEAVES = {}


def place_leaf(size, at, tang, side, rng, mat):
    me = LEAVES[size]
    o = bpy.data.objects.new("prop_leaf", me)
    bpy.context.scene.collection.objects.link(o)
    if not me.materials:
        me.materials.append(mat)
    o["prop"] = True
    PROPS.append(o)
    lift = math.radians(rng.uniform(35, 65))           # leaf angle up from the side direction toward the tip
    d = (side.normalized() * math.cos(lift) + tang.normalized() * math.sin(lift)).normalized()
    R = frame_from(tang, d)
    roll = Matrix.Rotation(math.radians(rng.uniform(-35, 35)), 3, "X")
    o.matrix_world = Matrix.Translation(at + d * 1.0 * MM) @ (R @ roll).to_4x4()
    return o


def sprig(root_pt, tie, tilt_deg, az, length, rng, stem_m, leaf_m):
    """One eucalyptus sprig: straight in the vial below the tie, then a gentle outward arc; decussate leaf pairs
    getting smaller toward the tip."""
    up = Vector((0, 0, 1))
    d0 = Vector((math.sin(math.radians(tilt_deg * 0.45)) * math.cos(az),
                 math.sin(math.radians(tilt_deg * 0.45)) * math.sin(az), 1)).normalized()
    d1 = Vector((math.sin(math.radians(tilt_deg)) * math.cos(az),
                 math.sin(math.radians(tilt_deg)) * math.sin(az), math.cos(math.radians(tilt_deg)))).normalized()
    p0 = tie
    p2 = tie + d1 * length
    p1 = tie + d0 * length * 0.55
    n = 18
    pts = [root_pt, root_pt.lerp(tie, 0.5)] + [bez(p0, p1, p2, k / n) for k in range(n + 1)]
    radii = [1.25 * MM] * 3 + [max(0.45, 1.25 - 0.8 * k / n) * MM for k in range(1, n + 1)]
    curve_obj("prop_stem", pts, radii, stem_m)
    t = 0.12 + rng.uniform(0, 0.06)
    phase = rng.uniform(0, math.pi)
    k = 0
    while t <= 0.97:
        at = bez(p0, p1, p2, t)
        tang = (bez(p0, p1, p2, min(1, t + 0.02)) - bez(p0, p1, p2, max(0, t - 0.02))).normalized()
        ref = up if abs(tang.dot(up)) < 0.95 else Vector((1, 0, 0))
        s1 = tang.cross(ref).normalized()
        s2 = tang.cross(s1).normalized()
        ang = phase + k * math.pi / 2                    # decussate pairs
        side = (s1 * math.cos(ang) + s2 * math.sin(ang)).normalized()
        size = "L" if t < 0.5 else ("M" if t < 0.8 else "S")
        for sg in (1, -1):
            if rng.random() < 0.93:
                place_leaf(size, at, tang, side * sg, rng, leaf_m)
        t += (0.16 if size == "L" else 0.12) * (150 * MM / length) * rng.uniform(0.85, 1.15)
        k += 1
    tip = bez(p0, p1, p2, 1.0)
    tt = (tip - bez(p0, p1, p2, 0.96)).normalized()
    ref = up if abs(tt.dot(up)) < 0.95 else Vector((1, 0, 0))
    place_leaf("S", tip, tt, tt.cross(ref).normalized(), rng, leaf_m)


def twine_wrap(c, turns, r, mat):
    cu = bpy.data.curves.new("prop_twine", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.9 * MM
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    n = int(turns * 24)
    sp.points.add(n - 1)
    for k in range(n):
        a = k / 24 * 2 * math.pi
        sp.points[k].co = (c.x + math.cos(a) * r, c.y + math.sin(a) * r, c.z - 6 * MM + k / 24 * 1.9 * MM, 1)
    o = bpy.data.objects.new("prop_twine", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o["prop"] = True
    PROPS.append(o)
    for sg in (1, -1):                                # two short loose ends
        e = bpy.data.curves.new("prop_twine_end", "CURVE")
        e.dimensions = "3D"
        e.bevel_depth = 0.85 * MM
        s2 = e.splines.new("POLY")
        s2.points.add(3)
        p = Vector((c.x + sg * 0.3 * r, c.y - r, c.z))
        for j in range(4):
            q = p + Vector((sg * 3 * j * MM, -2.5 * j * MM, -4 * j * j * MM))
            s2.points[j].co = (q.x, q.y, q.z, 1)
        eo = bpy.data.objects.new("prop_twine_end", e)
        bpy.context.scene.collection.objects.link(eo)
        eo.data.materials.append(mat)
        eo["prop"] = True
        PROPS.append(eo)


def billy_button(root_pt, tie, top, rng, stem_m, btn_m):
    mid = tie.lerp(top, 0.5) + Vector((rng.uniform(-3, 3) * MM, rng.uniform(-3, 3) * MM, 0))
    curve_obj("prop_bb_stem", [root_pt, tie, mid, top], [1.0 * MM, 1.0 * MM, 0.9 * MM, 0.8 * MM], stem_m)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0)
    o = bpy.context.active_object
    o.name = "prop_billy_button"
    tex = bpy.data.textures.get("bb_florets") or bpy.data.textures.new("bb_florets", "VORONOI")
    tex.noise_scale = 0.085                       # florets ~0.9 mm across on a 10 mm head
    tex.distance_metric = "DISTANCE"
    dm = o.modifiers.new("florets", "DISPLACE")
    dm.texture = tex
    dm.texture_coords = "LOCAL"
    dm.strength = 0.07
    dm.mid_level = 0.6
    r = rng.uniform(9.0, 11.0) * MM
    o.scale = (r, r, r * 0.97)
    o.location = top + Vector((0, 0, r * 0.85))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(btn_m)
    o["prop"] = True
    PROPS.append(o)


def bunch(base, seed, mats, heads):
    rng = random.Random(seed)
    x, y, z0 = base
    tie = Vector((x, y, TOP_Z + TIE_DZ))
    floor = z0 + (V_BOT + 4.0) * MM
    stem_m, leaf_m, tw_m, btn_m = mats
    n = 8
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(2, 9) * MM
        root_pt = Vector((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.8, floor))
        tpt = tie + Vector((math.cos(a) * 3.5 * MM, math.sin(a) * 3.5 * MM, 0))
        # fan mostly left/right (in the rail's plane), like the concept's posies; a few lean forward/back
        az = (0.0 if k % 2 == 0 else math.pi) + rng.uniform(-0.75, 0.75)
        tilt = rng.uniform(8, 38) if k > 1 else rng.uniform(0, 10)
        length = rng.uniform(105, 175) * MM if k > 1 else rng.uniform(165, 195) * MM
        sprig(root_pt, tpt, tilt, az, length, rng, stem_m, leaf_m)
    for j in range(heads):
        a = rng.uniform(0, 2 * math.pi)
        root_pt = Vector((x + math.cos(a) * 4 * MM, y + math.sin(a) * 4 * MM, floor))
        ang = (j - (heads - 1) / 2) * 0.32 + rng.uniform(-0.08, 0.08)
        top = tie + Vector((math.sin(ang) * 0.11, rng.uniform(-0.012, 0.010),
                            math.cos(ang) * 0.11 + rng.uniform(0.0, 0.035)))
        billy_button(root_pt, tie, top, rng, stem_m, btn_m)
    twine_wrap(tie, 5.5, 8.6 * MM, tw_m)


def make_physical():
    """Undo the studio's non-physical tricks: light linking, ray-visibility-limited lights, invisible occluder;
    warm-neutral uniform world (no HDRI streaks in the glass)."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("fbhs_b_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.79, 0.69, 1)
    bg.inputs["Strength"].default_value = 0.30
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.transmission_bounces = 16
    sc.cycles.max_bounces = 20
    sc.cycles.volume_bounces = 4
    sc.cycles.transparent_max_bounces = 24


def key_light(lo, hi):
    """Warm window light from the left (a big soft area, as a window) so the posies throw soft shadows on the
    wall behind; physical, lights everything."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.86, 0.68)
    loc = ctr + Vector((-1.0, -0.15, 0.55)).normalized() * span * 2.2
    L.energy = 5.0 * (span * 2.2) ** 2
    o = bpy.data.objects.new("_key_left_window", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (ctr - loc).to_track_quat("-Z", "Y").to_euler()
    # soft overhead (ceiling bounce): lights down into the open vials and puts a bright edge on the glass lips
    S = bpy.data.lights.new("_overhead_soft", "AREA")
    S.shape = "RECTANGLE"
    S.size, S.size_y = span * 1.6, span * 0.8
    S.color = (1.0, 0.95, 0.88)
    sloc = ctr + Vector((0.0, 0.10, 1.0)).normalized() * span * 1.8
    S.energy = 1.6 * (span * 1.8) ** 2
    so = bpy.data.objects.new("_overhead_soft", S)
    bpy.context.scene.collection.objects.link(so)
    so.location = sloc
    so.rotation_euler = (ctr - sloc).to_track_quat("-Z", "Y").to_euler()


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    for o in objs:
        if o.name.startswith("top_"):
            bv = o.modifiers.new("seam_bevel", "BEVEL")
            bv.width = 0.8 * MM                 # the glue seam between the two 3 mm layers reads as a line
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    vials = sorted([o for o in objs if o.get("component")], key=lambda o: o.matrix_world.translation.x)
    lo, hi = ns["bbox"](parts)
    ns["build_room"](lo, hi, False)
    make_physical()
    key_light(lo, hi)
    if not EMPTY:
        LEAVES.update(L=leaf_mesh("leaf_L", 36 * MM, 29 * MM), M=leaf_mesh("leaf_M", 27 * MM, 22 * MM),
                      S=leaf_mesh("leaf_S", 17 * MM, 14 * MM, droop=0.06))
        mats = (flat_mat("prop_euc_stem", (0.16, 0.085, 0.055), 0.5, sheen=0.3), leaf_mat(), twine_mat(),
                button_mat())
        wm = water_mat()
        for k in BUNCH_HOLES:
            p = vials[k].matrix_world.translation
            water((p.x, p.y, p.z), wm)
            bunch((p.x, p.y, p.z), 31 + 7 * k, mats, (2 if k == 2 else 1) if HEADS else 0)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    prop_pts = []
    for o in PROPS:
        if o.type == "MESH" and o.name.startswith(("prop_leaf", "prop_billy")):
            prop_pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    frame_pts = ns["verts"](objs) + prop_pts
    ctr = center.copy()
    if prop_pts:
        ctr.z = (lo.z + max(p.z for p in frame_pts)) / 2
    os.makedirs(OUT, exist_ok=True)
    lo2, hi2 = ns["bbox"](objs)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "model_bbox_with_vials_mm_xyz": [round((hi2[k] - lo2[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": ("none (empty stand; the 5 glass vials are included)" if EMPTY else
                             "NOT included: eucalyptus posies, billy buttons, twine and water in vials 2-4; "
                             "the 5 glass vials ARE included"),
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, "
                       "uniform warm world",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE == "midcheck":
        shots = (("midcheck", (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, "midcheck.png")), "midcheck.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1536, 1024)),)
    elif EMPTY:                                     # --mode main --empty: honest empty-stand alternative only
        shots = (("main_empty", (1536, 1024)),)
    else:
        shots = (("main", (1536, 1024)), ("main_sq", (1024, 1024)))
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        tw = 0.80 if shot == "front" else (0.76 if res[0] > res[1] else 0.86)
        cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.84)
        L = 100.0                                   # longer lens from further back: product-photo perspective
        k = L / cam.data.lens
        cam.location = ctr + (cam.location - ctr) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.42,
                                                              center.z))).length
        cam.data.dof.aperture_fstop = 3.2           # slight depth of field: the wall and desk edge soften
        cams = [cam]
        bpy.context.view_layer.update()
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "cut_parts_fraction_of_width": round(w / res[0], 3),
                                "silhouette_W_over_H": round(w / h, 3),
                                "readme_W_over_H": round(README_WH[0] / README_WH[1], 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": list(AZEL), "lens_mm": L}
        if shot == "preview":
            path = os.path.join(PREV_DIR, f"{SLUG}_preview.png")
        elif shot == "test":
            path = os.path.join(PREV_DIR, "_test.png")      # scratch render, deleted after use
            if BORDER:
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                (sc.render.border_min_x, sc.render.border_min_y,
                 sc.render.border_max_x, sc.render.border_max_y) = BORDER
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE == "front" and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {})["front"] = rep["renders"]["front"]
        rep = old
    if MODE in ("main", "front") and not EMPTY:
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
