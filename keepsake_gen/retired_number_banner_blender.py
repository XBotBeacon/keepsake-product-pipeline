"""Final preview render for kit_retired_number_banner.py (Blender side only; see that module).
Run after blender_build.py --no-render and fixkit_post.py:
    blender -b --factory-startup --python retired_number_banner_blender.py -- --samples 64 [--cpu]
A coach's-office desk (pale oak top, deep green-grey painted wall) instead of the studio sweep, soft window light from
the left, a slightly off-axis camera. Deep gloss navy body, warm gold mirror trim. Does not touch the GLB."""
import math
import os
import sys

SLUG = "retired-number-banner"


def _mat(bpy, name, color, rough, noise_scale=None, var=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    if noise_scale:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 8.0
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = tuple(max(0, c - var) for c in color) + (1,)
        r.color_ramp.elements[1].color = tuple(c + var for c in color) + (1,)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value = tuple(color) + (1,)
    return m


def _oak(bpy):
    """Pale oak desk top: stretched noise for the grain."""
    m = bpy.data.materials.new("desk_oak")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 40.0, 2.0)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.0
    n.inputs["Detail"].default_value = 10.0
    n.inputs["Distortion"].default_value = 2.0
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (0.42, 0.28, 0.15, 1)
    r.color_ramp.elements[1].color = (0.62, 0.45, 0.27, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.15
    return m


def _box(bpy, bmesh, Vector, name, size, loc, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def _preview():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    if "--cpu" in sys.argv:
        sc.cycles.device = "CPU"

    # ---- materials
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        if m.name.startswith("tint_acrylic_blue"):
            b.inputs["Base Color"].default_value = (0.008, 0.018, 0.075, 1)
            b.inputs["Roughness"].default_value = 0.10
            b.inputs["Coat Weight"].default_value = 0.4
            b.inputs["Coat Roughness"].default_value = 0.04
            b.inputs["Specular IOR Level"].default_value = 0.3
        elif m.name.startswith("tint_acrylic_white"):
            b.inputs["Base Color"].default_value = (0.86, 0.86, 0.84, 1)
            b.inputs["Roughness"].default_value = 0.22
            b.inputs["Coat Weight"].default_value = 0.2
        elif m.name == "gold_mirror":
            b.inputs["Base Color"].default_value = (0.95, 0.66, 0.24, 1)
            b.inputs["Roughness"].default_value = 0.30

    # ---- desk + wall (replace the studio sweep)
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    desk = _box(bpy, bmesh, Vector, "_desk", (1.8, 1.3, 0.03), (ctr.x + 0.1, ctr.y + 0.25, lo.z - 0.015), _oak(bpy))
    desk.rotation_euler = (0, 0, math.radians(0.0))
    wall = _mat(bpy, "wall_paint", (0.070, 0.085, 0.078), 0.9, noise_scale=220.0, var=0.012, bump=0.04)
    _box(bpy, bmesh, Vector, "_wall", (3.0, 0.02, 2.0), (ctr.x, ctr.y + 0.60, lo.z + 0.9), wall)
    # ---- lights: soft window key from the upper left, warm fill from the right, top bounce
    for n in ("_key", "_fill", "_rim"):
        o = bpy.data.objects.get(n)
        if o is not None:
            bpy.data.objects.remove(o)

    def area(name, loc, power, size, color):
        L = bpy.data.lights.new(name, "AREA")
        L.energy = power
        L.size = size
        L.color = color
        o = bpy.data.objects.new(name, L)
        sc.collection.objects.link(o)
        o.location = ctr + Vector(loc)
        o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler()
    area("_key", (0.8, -0.9, 0.9), 85, 0.6, (1.0, 0.96, 0.90))
    area("_fill", (-1.1, -0.9, 0.4), 20, 1.4, (1.0, 0.90, 0.78))
    area("_top", (0.2, -0.3, 1.0), 10, 0.8, (1.0, 0.97, 0.92))
    w = sc.world.node_tree.nodes.get("Background")
    w.inputs["Color"].default_value = (0.36, 0.32, 0.27, 1)
    w.inputs["Strength"].default_value = 0.35

    # ---- camera: a little left of centre and a little above, so the layer depth and the stand show
    cam = sc.camera
    az, el, dist = math.radians(-22), math.radians(9), 1.18
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.004, 0.0, -0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 70
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = 5.6
    sc.view_settings.exposure = -0.1
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
