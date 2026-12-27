"""Colour grade + final preview for kit_k9_paw_relief_ornament.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python k9_paw_relief_ornament_blender.py -- --samples 128
then re-export the GLB from the graded .blend:
    blender -b --factory-startup --python blender_build.py -- --glb-only k9-paw-relief-ornament

1. Grades THIS kit's materials and saves them into its .blend (so the GLB re-export bakes them): walnut mid-dark brown
   with visible grain, birch honey-beige with grain, gold mirror bright yellow, engraving near-black, leather cord dark
   brown. The graded wood materials get kit-specific names so the shared bake cache (05_3D_Models/_textures) bakes new
   textures instead of reusing the ungraded walnut / birch tiles.
2. Render only (not saved): a cream wall 12 mm behind the ornament, a brass peg the leather loop hangs from, a low
   RAKING key light from the left so the relief layers and the 3 mm shadow gap cast readable shadows, a soft fill,
   and warm out-of-shot panels for the gold mirror to reflect. Adapted from golden_spike_layout_plaque_blender.py
   (copied, not imported)."""
import colorsys
import math
import os
import sys

SLUG = "k9-paw-relief-ornament"
BIRCH_GLB = (1.45, 0.86)      # (saturation, value) saved into the .blend -> GLB bake
BIRCH_RENDER = (2.7, 0.80)    # preview render only


def _main():
    import bpy
    import bmesh
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    blend = os.path.join(out, f"{SLUG}.blend")
    bpy.ops.wm.open_mainfile(filepath=blend)
    BB.setup_render()
    sc = bpy.context.scene

    def grade(m, hue=0.5, sat=1.0, val=1.0):
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        links = [l for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not links:
            c = b.inputs["Base Color"].default_value
            h, s_, v = colorsys.rgb_to_hsv(c[0], c[1], c[2])
            r, g, bb = colorsys.hsv_to_rgb(h, min(1, s_ * sat), v * val)
            b.inputs["Base Color"].default_value = (r, g, bb, 1)
            return
        if any(n.type == "HUE_SAT" for n in nt.nodes):
            return                                  # already graded (script re-run)
        ramp = next((n for n in nt.nodes if n.type == "VALTORGB"), None)
        src = ramp.outputs["Color"] if ramp is not None else links[0].from_socket
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat
        hsv.inputs["Value"].default_value = val
        nt.links.new(src, hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])

    # ---- 1. grade, saved into the .blend
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.node_tree.nodes.get("Principled BSDF") is None:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if m.name.startswith("walnut"):
            grade(m, 0.495, 1.2, 0.32)                  # mid-dark walnut, grain kept
            b.inputs["Roughness"].default_value = 0.5
            m.diffuse_color = (0.16, 0.085, 0.045, 1)
            m.name = "walnut_k9orn"
        elif m.name.startswith("birch"):
            grade(m, 0.497, BIRCH_GLB[0], BIRCH_GLB[1])   # honey-beige birch with grain (GLB albedo)
            m.diffuse_color = (0.72, 0.54, 0.32, 1)
            m.name = "birch_k9orn"
        elif m.name.startswith("gold_mirror"):
            b.inputs["Base Color"].default_value = (1.0, 0.78, 0.10, 1)
            b.inputs["Metallic"].default_value = 1.0
            b.inputs["Roughness"].default_value = 0.12
            m.diffuse_color = (1.0, 0.78, 0.10, 1)
        elif m.name.startswith("engrave_burn") or m.name.startswith("engrave_dark"):
            b.inputs["Base Color"].default_value = (0.004, 0.002, 0.001, 1)
            b.inputs["Roughness"].default_value = 0.95
            m.diffuse_color = (0.004, 0.002, 0.001, 1)
        elif m.name.startswith("leather"):
            b.inputs["Base Color"].default_value = (0.03, 0.013, 0.006, 1)
            b.inputs["Roughness"].default_value = 0.6
            m.diffuse_color = (0.03, 0.013, 0.006, 1)
    bpy.ops.wm.save_mainfile(filepath=blend)
    print("GRADED + SAVED", blend, flush=True)

    # ---- 2. render-only scene
    # AgX desaturates the render, so the birch gets more saturation for the preview only (the GLB keeps
    # BIRCH_GLB, which bakes to a honey-beige albedo for neutral web viewers)
    for m in bpy.data.materials:
        if m.name == "birch_k9orn":
            for n in m.node_tree.nodes:
                if n.type == "HUE_SAT":
                    n.inputs["Saturation"].default_value = BIRCH_RENDER[0]
                    n.inputs["Value"].default_value = BIRCH_RENDER[1]
    for nm in ("_backdrop", "_key", "_fill", "_rim"):
        o = bpy.data.objects.get(nm)
        if o is not None:
            bpy.data.objects.remove(o)

    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH" and not o.get("component")]
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    cord = [o for o in root.children_recursive if o.name.startswith("leather_cord_loop")]
    ctop = max((o.matrix_world @ Vector(v)).z for o in cord for v in o.bound_box) if cord else hi.z + 0.05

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

    wall_y = hi.y + 0.012
    slab("_wall", (2.0, 0.02, 2.0), (ctr.x, wall_y + 0.01, ctr.z), BB.plain("wall_paint", (0.80, 0.76, 0.68), rough=0.9))
    # brass peg from the wall to the top of the cord loop
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0022, radius2=0.0022, depth=wall_y - lo.y + 0.004)
    me = bpy.data.meshes.new("_peg")
    bm.to_mesh(me)
    bm.free()
    peg = bpy.data.objects.new("_peg", me)
    sc.collection.objects.link(peg)
    peg.data.materials.append(BB.plain("peg_brass", (0.80, 0.58, 0.22), rough=0.25, metal=1.0))
    peg.rotation_euler = (math.radians(90), 0, 0)
    peg.location = (ctr.x, (wall_y + lo.y - 0.004) / 2, ctop - 0.0025)
    for f in peg.data.polygons:
        f.use_smooth = True

    # warm out-of-shot panels: the gold mirror picks these up and reads bright yellow
    # the camera's mirror direction off the face (+x, -y, slightly down) gets two stacked warm panels, a bright
    # one above a dim one, split at the ring's middle: the ring reflects bright at the top and deep amber at the
    # bottom, so it reads as a mirror rather than flat paint
    rdir = Vector((0.30, -1.0, -0.06)).normalized()
    rc = ctr + rdir * 0.6
    for nm, sz, loc, st in (("_refl_hi", (0.7, 0.01, 0.35), (rc.x, rc.y, rc.z + 0.175 + 0.004), 2.6),
                            ("_refl_lo", (0.7, 0.01, 0.35), (rc.x, rc.y, rc.z - 0.175 + 0.004), 0.55),
                            ("_refl_top", (0.6, 0.6, 0.01), (ctr.x, ctr.y - 0.25, ctr.z + 0.45), 0.6)):
        card = slab(nm, sz, loc, BB.plain(nm, (0.04, 0.03, 0.02), rough=0.6))
        bs = card.data.materials[0].node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (1.0, 0.76, 0.12, 1)
        bs.inputs["Emission Strength"].default_value = st
        card.visible_camera = False
        card.visible_shadow = False

    def area(name, loc, power, size, color):
        L = bpy.data.lights.new(name, "AREA")
        L.energy = power
        L.size = size
        L.color = color
        o = bpy.data.objects.new(name, L)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler()
        return o

    # raking key: from the left, low over the face (about 20 deg off the surface plane), slightly above
    d = Vector((-0.92, -0.34, 0.20)).normalized()
    area("_rake", ctr + d * 0.45, 24.0, 0.05, (1.0, 0.93, 0.82))
    area("_fill", ctr + Vector((0.35, -0.9, 0.15)).normalized() * 0.8, 6.0, 0.5, (0.92, 0.95, 1.0))
    area("_top", ctr + Vector((0.1, -0.4, 1.0)).normalized() * 0.7, 4.0, 0.4, (1.0, 0.96, 0.9))
    sc.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.12

    cam = sc.camera
    az, el, dist = math.radians(-16), math.radians(5), 0.62
    dv = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    tgt = Vector((ctr.x, ctr.y, (lo.z + ctop) / 2 - 0.012))
    cam.location = tgt + dv * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 85
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _main()
