"""Final preview render for kit_family_property_game.py (Blender side only; see that module).
Run after fixkit_post.py:
    blender -b --factory-startup --python family_property_game_blender.py -- --samples 64
Does not touch the GLB (the table top is render-only)."""
import math
import os
import sys

SLUG = "family-property-game"


def _blender_preview():
    """Final preview (run after fixkit_post): matte print finish (the post-step's glossy coat mirrors the key
    light off the far half of an 18 in board), a wood dining-table top under the game instead of the studio
    sweep (which curves up through the far half of an 18 in board), a closer camera.
    blender -b --factory-startup --python family_property_game_blender.py -- --samples 64"""
    import bpy
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    for m in bpy.data.materials:
        if m.name.startswith("uvprint_") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Roughness"].default_value = 0.62
            b.inputs["Coat Weight"].default_value = 0.0
            for n in m.node_tree.nodes:
                if n.type == "GAMMA":
                    n.inputs["Gamma"].default_value = 1.25
    bd = bpy.data.objects.get("_backdrop")      # the studio sweep starts curving up under the far board half
    if bd is not None:
        bpy.data.objects.remove(bd)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((2.4, 2.0, 0.03)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0.0, 0.4, -0.015 - 0.0002)), verts=bm.verts)
    me = bpy.data.meshes.new("_table")
    bm.to_mesh(me)
    bm.free()
    tab = bpy.data.objects.new("_table", me)
    bpy.context.scene.collection.objects.link(tab)
    tab.data.materials.append(BB.wood("table_wood", (0.42, 0.24, 0.12), (0.22, 0.11, 0.05), scale=2.2, rough=0.45))
    root = bpy.data.objects[SLUG]
    tab.location.z += root.location.z
    cam = bpy.context.scene.camera
    tgt = Vector((0.04, 0.12, root.location.z))
    az, el, dist = math.radians(-20), math.radians(48), 1.07
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.7
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)



if __name__ == "__main__":
    _blender_preview()
