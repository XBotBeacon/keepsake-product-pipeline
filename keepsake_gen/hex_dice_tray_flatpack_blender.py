"""Slug-specific Blender post-step for hex-dice-tray-flatpack.

blender_build.py draws components only as boxes / cylinders, and its walnut is a mid brown. After
`blender_build.py --no-render hex-dice-tray-flatpack`, run:

  blender -b --factory-startup --python hex_dice_tray_flatpack_blender.py -- --samples 64

It turns the six prop dice (customer's own, not included) into real polyhedra (d20, d12, d10, d8, d6, d4) in
glossy resin colours, resting on a face; gives the walls the concept's darker oiled-walnut tone and the birch
engraving a deep burn; re-renders the preview, saves the .blend and re-exports the Draco GLB as
blender_build.export_glb does.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (argv after -- is parsed there: --samples / --res)

SLUG = "hex-dice-tray-flatpack"
OUT = os.path.join(BB.MODELS, SLUG)
PHI = (1 + 5 ** 0.5) / 2
CAM_K = 0.80


def cyc(v):
    a, b, c = v
    return [(a, b, c), (b, c, a), (c, a, b)]


def signs(v):
    out = set()
    for sx in (-1, 1) if v[0] else (1,):
        for sy in (-1, 1) if v[1] else (1,):
            for sz in (-1, 1) if v[2] else (1,):
                out.add((sx * v[0], sy * v[1], sz * v[2]))
    return list(out)


def verts_for(kind):
    if kind == "d20":
        return [p for b in cyc((0, 1, PHI)) for p in signs(b)]
    if kind == "d12":
        return signs((1, 1, 1)) + [p for b in cyc((0, 1 / PHI, PHI)) for p in signs(b)]
    if kind == "d8":
        return [p for b in cyc((1, 0, 0)) for p in signs(b)]
    if kind == "d6":
        return signs((1, 1, 1))
    if kind == "d4":
        return [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    if kind == "d10":
        v = [(0, 0, 1.0), (0, 0, -1.0)]
        for k in range(10):
            a = math.radians(36 * k)
            v.append((math.cos(a), math.sin(a), 0.105 * (1 if k % 2 else -1)))
        return v
    raise ValueError(kind)


def polyhedron_mesh(name, kind, size, spin):
    bm = bmesh.new()
    for p in verts_for(kind):
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts, edges=bm.edges)
    bm.normal_update()
    # rest on the face whose normal points most nearly down (d10: a kite face)
    f = min(bm.faces, key=lambda f: f.normal.z)
    q = f.normal.rotation_difference(Vector((0, 0, -1)))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector(), matrix=q.to_matrix())
    bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector(), matrix=Matrix.Rotation(math.radians(spin), 3, "Z"))
    xs = [v.co for v in bm.verts]
    ext = max(max(c[i] for c in xs) - min(c[i] for c in xs) for i in range(3))
    s = size / ext * BB.MM
    bmesh.ops.scale(bm, vec=Vector((s, s, s)), verts=bm.verts)
    zmin = min(v.co.z for v in bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, -zmin)), verts=bm.verts)
    # small bevel so the resin dice catch highlights on their edges
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=size * 0.035 * BB.MM, segments=2, affect="EDGES",
                    profile=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


DICE = {  # object-name prefix -> (kind, colour, spin)
    "die_d20_blue": ("d20", (0.010, 0.030, 0.140), 10),
    "die_d12_purple": ("d12", (0.090, 0.025, 0.120), 25),
    "die_d8_green": ("d8", (0.030, 0.110, 0.040), 15),
    "die_d10_teal": ("d10", (0.015, 0.060, 0.075), 40),
    "die_d6_amber": ("d6", (0.600, 0.330, 0.040), 20),
    "die_d4_red": ("d4", (0.300, 0.012, 0.012), 0),
}


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    walnut = BB.wood("walnut_oiled", (0.130, 0.046, 0.014), (0.040, 0.011, 0.003), scale=1.8, rough=0.42)
    burn = BB.plain("engrave_burn_deep", (0.030, 0.014, 0.006), rough=0.9)
    n = 0
    for o in objs:
        base = o.name.split(".")[0]
        if base == "wall":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("walnut"):
                    slot.material = walnut
                    n += 1
        elif base == "base":
            for slot in o.material_slots:
                if slot.material and slot.material.name.startswith("engrave"):
                    slot.material = burn
                    n += 1
        else:
            key = next((k for k in DICE if base.startswith(k)), None)
            if key is None:
                continue
            kind, col, spin = DICE[key]
            size = o.dimensions.x / BB.MM
            centre = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
            bottom = min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
            yaw = o.matrix_world.to_euler().z
            o.data = polyhedron_mesh(o.name + "_mesh", kind, size * (1.0 if kind != "d4" else 1.15),
                                     spin + math.degrees(yaw))
            o.matrix_world = Matrix.Translation(Vector((centre.x, centre.y, bottom)))
            mat = BB.plain(f"resin_{kind}", col, rough=0.12, coat=0.6)
            o.data.materials.clear()
            o.data.materials.append(mat)
            for p in o.data.polygons:
                p.use_smooth = False
            n += 1
    sp = os.path.join(OUT, f"{SLUG}.score.json")
    base_obj = next((o for o in objs if o.name.split(".")[0] == "base"), None)
    if os.path.exists(sp) and base_obj is not None:      # d20 vector-engrave lines: thin burnt strips on the base
        import json
        sd = json.load(open(sp, encoding="utf-8"))
        w, t = sd["width_mm"], base_obj.dimensions.z / BB.MM
        bm = bmesh.new()
        for (a, b) in sd["segments"]:
            a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
            d = (b - a).normalized()
            nrm = Vector((-d.y, d.x, 0)) * (w / 2)
            a2, b2 = a - d * (w / 2), b + d * (w / 2)
            z0, z1 = t - 0.15, t + 0.03
            vs = [bm.verts.new(((p + q).x * BB.MM, (p + q).y * BB.MM, z * BB.MM))
                  for z in (z0, z1) for p, q in ((a2, -nrm), (b2, -nrm), (b2, nrm), (a2, nrm))]
            for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                bm.faces.new([vs[i] for i in f])
        me = bpy.data.meshes.new("base_d20_vector_engrave")
        bm.to_mesh(me)
        bm.free()
        so = bpy.data.objects.new("base_d20_vector_engrave", me)
        bpy.context.scene.collection.objects.link(so)
        so.data.materials.append(burn)
        so.parent = root
        so.matrix_world = base_obj.matrix_world.copy()
        objs.append(so)
        n += 1
    cam = bpy.context.scene.camera
    if cam is not None:      # the turned hexagon's axis-aligned box is loose: move in so the tray fills the frame
        pts = [o.matrix_world @ Vector(c) for o in objs if o.name.split(".")[0] in ("wall", "base") for c in o.bound_box]
        c = sum(pts, Vector()) / len(pts)
        cam.location = c + (cam.location - c) * CAM_K
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
    if BB.RENDER:
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"POST {SLUG}: {n} objects / slots updated, GLB "
          f"{os.path.getsize(os.path.join(OUT, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


main()
