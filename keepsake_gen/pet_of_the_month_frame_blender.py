"""Colour grade + final preview for kit_pet_of_the_month_frame.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python blender_build.py -- --no-render pet-of-the-month-frame
    blender -b --factory-startup --python pet_of_the_month_frame_blender.py -- --samples 96
    blender -b --factory-startup --python blender_build.py -- --glb-only pet-of-the-month-frame
Same approach as heart_warrior_heartiversary_stand_blender.py (copied, not imported).

Saved into the kit's .blend (so the --glb-only re-export carries it): walnut graded mid-dark brown with visible grain,
birch graded honey-beige, the paw a clear saturated orange gloss acrylic, the glazing a clean clear acrylic with a
faint reflection, engraving near-black, and a plain placeholder print: a flat sage-to-warm-grey "outdoor" ground with
a simple generic cartoon dog face made of flat discs (no real photo). Render only (not saved): a light oak desk, a
cream wall, warm window light and a front 3/4 camera from the right like the concept. Writes <slug>_preview.png."""
import math
import os
import sys

SLUG = "pet-of-the-month-frame"
ORANGE = (0.60, 0.105, 0.003, 1)    # linear: reads #E8731A-ish orange under AgX (brighter values go peach)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 96

# photo window geometry from the kit (root-local mm, pre-lean): print lower-left / size and its front face
PRINT_X0, PRINT_Z0, PRINT_W, PRINT_H = -106.0 + 13.8, 34.2, 152.4, 101.6
PRINT_FRONT_Y = -4.0


def _preview():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    BB.SAMPLES = SAMPLES
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    sc = bpy.context.scene
    MM = 0.001

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [l for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not links:
            return
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        src = ramp.outputs["Color"] if ramp is not None else links[0].from_socket
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(src, hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])

    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("orange_acrylic"):
            b.inputs["Base Color"].default_value = ORANGE
            b.inputs["Roughness"].default_value = 0.15
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.2
                b.inputs["Coat Roughness"].default_value = 0.05
            m.diffuse_color = ORANGE
        elif m.name.startswith("walnut"):
            grade(m, 0.49, 1.25, 0.40)             # mid-dark brown, grain kept
            b.inputs["Roughness"].default_value = 0.55
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.0      # no lacquer haze over the engraving
        elif m.name.startswith("birch"):
            grade(m, 0.48, 2.0, 0.82)              # honey-beige with visible grain
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.012, 0.006, 0.003, 1)
            b.inputs["Roughness"].default_value = 0.85
            m.diffuse_color = (0.012, 0.006, 0.003, 1)
        elif m.name.startswith("acrylic_clear"):
            b.inputs["Base Color"].default_value = (0.96, 0.98, 0.99, 1)
            b.inputs["Roughness"].default_value = 0.03
            b.inputs["Transmission Weight"].default_value = 1.0
            b.inputs["IOR"].default_value = 1.49
            m.diffuse_color = (0.90, 0.94, 0.96, 0.25)
        elif m.name.startswith("photo_placeholder"):
            nt = m.node_tree
            ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
            if ramp is not None:                   # plain ground: sage lawn at the bottom to warm grey at the top
                els = ramp.color_ramp.elements
                els[0].position, els[0].color = 0.0, (0.16, 0.21, 0.11, 1)
                els[-1].position, els[-1].color = 1.0, (0.55, 0.53, 0.48, 1)
                for e in list(els)[1:-1]:
                    e.position, e.color = 0.55, (0.30, 0.33, 0.22, 1)
            b.inputs["Roughness"].default_value = 0.5
            m.diffuse_color = (0.33, 0.35, 0.27, 1)

    # generic cartoon dog face on the placeholder print: flat discs just in front of the print (saved, exported)
    root = bpy.data.objects[SLUG]

    def flat_mat(name, col, rough=0.6):
        m = bpy.data.materials.get(name) or BB.plain(name, col[:3], rough=rough)
        return m

    def disc(name, cx, cz, rx, rz, layer, mat, rot=0.0, segs=48, half=False):
        bm = bmesh.new()
        y0 = (PRINT_FRONT_Y - 0.05 - 0.12 * layer) * MM
        y1 = y0 - 0.10 * MM
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        ring = []
        for i in range(segs):
            a = (math.pi * i / (segs - 1)) if half else 2 * math.pi * i / segs
            u, v = rx * math.cos(a), rz * math.sin(a)
            ring.append(((cx + u * ca - v * sa) * MM, (cz + u * sa + v * ca) * MM))
        back = [bm.verts.new((x, y0, z)) for x, z in ring]
        front = [bm.verts.new((x, y1, z)) for x, z in ring]
        bm.faces.new(back[::-1])
        bm.faces.new(front)
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((back[i], back[j], front[j], front[i]))
        bm.normal_update()
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        o.data.materials.append(mat)
        o.parent = root
        o["component"] = True
        return o

    cream = flat_mat("dog_cream", (0.72, 0.52, 0.30), 0.7)
    tan = flat_mat("dog_tan", (0.42, 0.22, 0.09), 0.7)
    light = flat_mat("dog_muzzle", (0.85, 0.72, 0.52), 0.7)
    dark = flat_mat("dog_dark", (0.02, 0.015, 0.012), 0.4)
    pink = flat_mat("dog_tongue", (0.75, 0.25, 0.30), 0.5)
    cx = PRINT_X0 + PRINT_W / 2 - 2.0      # window centre (the print overlaps it evenly)
    cz = PRINT_Z0 + 44.0
    disc("dog_body", cx, PRINT_Z0 + 0.5, 30.0, 30.0, 0, cream, half=True)
    disc("dog_ear_l", cx - 21.0, cz + 4.0, 9.0, 19.0, 0, tan, rot=-18)
    disc("dog_ear_r", cx + 21.0, cz + 4.0, 9.0, 19.0, 0, tan, rot=18)
    disc("dog_head", cx, cz + 6.0, 20.0, 21.0, 1, cream)
    disc("dog_muzzle", cx, cz - 3.0, 11.0, 8.5, 2, light)
    disc("dog_tongue", cx, cz - 10.0, 4.0, 5.5, 2.5, pink)
    disc("dog_nose", cx, cz + 1.0, 4.2, 3.2, 3, dark)
    disc("dog_eye_l", cx - 8.0, cz + 12.0, 2.4, 2.6, 3, dark)
    disc("dog_eye_r", cx + 8.0, cz + 12.0, 2.4, 2.6, 3, dark)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))

    # ---------------------------------------------------------------- render only from here on (not saved)
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    objs = [o for o in root.children_recursive if o.type == "MESH" and not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    floor = lo.z

    def slab(name, scale, loc, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    slab("_desk", (1.6, 1.0, 0.02), (ctr.x, ctr.y - 0.2, floor - 0.0100),
         BB.wood("desk_oak", (0.46, 0.27, 0.12), (0.30, 0.16, 0.06), scale=0.5))
    slab("_wall", (3.0, 0.02, 2.0), (ctr.x, hi.y + 0.25, floor + 0.5),
         BB.plain("wall_paint", (0.86, 0.82, 0.74), rough=0.9))
    for nm, sz, loc in (("_refl_front", (0.9, 0.01, 1.6), (ctr.x - 0.55, ctr.y - 1.1, floor + 0.9)),
                        ("_refl_right", (0.01, 1.6, 1.2), (ctr.x + 0.9, ctr.y - 0.5, floor + 0.5))):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.90, 0.75, 1)
        bs.inputs["Emission Strength"].default_value = 0.35
        card.visible_camera = False
        card.visible_shadow = False

    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 2.0
    sun.color = (1.0, 0.93, 0.82)
    so = bpy.data.objects.new("_sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(30))

    cam = sc.camera
    az, el, dist = math.radians(22), math.radians(10), 0.62
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = ctr + Vector((0.0, 0.0, -0.004))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _preview()
