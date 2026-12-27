"""Final preview render for kit_family_trivia_game.py (Blender side only; see that module).
Run after fixkit_post.py:
    blender -b --factory-startup --python family_trivia_game_blender.py -- --samples 64
Does not touch the GLB (the table top is render-only)."""
import math
import os
import sys

SLUG = "family-trivia-game"


def _partial_prints(bpy, BB, out):
    """Polish 2026-10-31: the board and tiles are printed with partial coverage. Where uv/<part>_ink.png is 0
    the bare birch shows, so each such uvprint_ material becomes birch grain (BB.wood) mixed with the matte
    print by that mask. Render only: the GLB keeps the plain print texture (birch-tone ground)."""
    uvdir = os.path.join(out, "uv")
    for m in list(bpy.data.materials):
        if not m.name.startswith("uvprint_"):
            continue
        base = m.name[len("uvprint_"):]
        mask_p = os.path.join(uvdir, f"{base}_ink.png")
        tex_p = os.path.join(uvdir, f"{base}.png")
        if not os.path.exists(mask_p):
            continue
        w = BB.wood(f"printwood_{base}", (0.86, 0.74, 0.56), (0.70, 0.56, 0.38), scale=1.3, rough=0.62, coat=0.0)
        nt = w.node_tree
        outn = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        wood_sh = outn.inputs["Surface"].links[0].from_socket
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(tex_p, check_existing=True)
        mk = nt.nodes.new("ShaderNodeTexImage")
        mk.image = bpy.data.images.load(mask_p, check_existing=True)
        mk.image.colorspace_settings.name = "Non-Color"
        gam = nt.nodes.new("ShaderNodeGamma")
        gam.inputs["Gamma"].default_value = 1.15
        pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
        pr.inputs["Roughness"].default_value = 0.55
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
        nt.links.new(gam.outputs["Color"], pr.inputs["Base Color"])
        nt.links.new(mk.outputs["Color"], mix.inputs["Fac"])
        nt.links.new(wood_sh, mix.inputs[1])
        nt.links.new(pr.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], outn.inputs["Surface"])
        n_obj = 0
        for o in bpy.data.objects:
            for slot in o.material_slots:
                if slot.material is m:
                    slot.material = w
                    n_obj += 1
        print(f"partial print {base}: {n_obj} slots", flush=True)


def _blender_preview():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    for m in bpy.data.materials:          # matte UV print on birch, not the glossy post-step coat
        if m.name.startswith("uvprint_") and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Roughness"].default_value = 0.6
            b.inputs["Coat Weight"].default_value = 0.0
            for n in m.node_tree.nodes:
                if n.type == "GAMMA":
                    n.inputs["Gamma"].default_value = 1.2
    _partial_prints(bpy, BB, out)
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((2.4, 2.0, 0.03)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0.05, 0.2, -0.015 - 0.0002)), verts=bm.verts)
    me = bpy.data.meshes.new("_table")
    bm.to_mesh(me)
    bm.free()
    tab = bpy.data.objects.new("_table", me)
    bpy.context.scene.collection.objects.link(tab)
    # dark oiled oak table, so the bare-birch board and tiles read against it (was a mid orange wood)
    tab.data.materials.append(BB.wood("table_wood", (0.17, 0.10, 0.055), (0.075, 0.04, 0.022), scale=2.2, rough=0.5))
    root = bpy.data.objects[SLUG]
    tab.location.z += root.location.z
    cam = bpy.context.scene.camera
    tx, ty, az, el, dist, lens = [float(v) for v in os.environ.get("TRIVIA_CAM", "0.06,-0.03,-12,52,0.72,50").split(",")]
    tgt = Vector((tx, ty, root.location.z))
    az, el = math.radians(az), math.radians(el)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc = bpy.context.scene
    sc.view_settings.exposure = float(os.environ.get("TRIVIA_EXPOSURE", "-0.6"))
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath, flush=True)


if __name__ == "__main__":
    _blender_preview()
