"""Blender post-step for kit_family_milestone_timeline.py (UV print on CLEAR acrylic).
Run after blender_build.py --no-render for both slugs:
    blender -b --factory-startup --python family_milestone_timeline_blender.py -- --samples 64 [slug ...]
Maps each printed part's RGBA texture planar onto it (part-local XY = outline mm) and mixes printed ink
(alpha = 1, white underlayer) with clear acrylic (alpha = 0). Renders <slug>_preview.png, saves the .blend and
re-exports the GLB with alpha-blended texture materials (clear areas 30 % opaque)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUGS_DEFAULT = ["family-milestone-timeline", "family-milestone-timeline-marker"]


def main():
    import bpy
    from mathutils import Vector
    sys.path.insert(0, HERE)
    import blender_build as BB
    slugs = BB.slugs or SLUGS_DEFAULT
    for slug in slugs:
        out = os.path.join(BB.MODELS, slug)
        meta = json.load(open(os.path.join(out, "uv", "post.json"), encoding="utf-8"))
        bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
        BB.setup_render()
        root = bpy.data.objects[slug]
        objs = [o for o in root.children_recursive if o.type == "MESH"]
        mats, glb_mats, done = {}, {}, set()
        for o in objs:
            base = o.name.split(".")[0]
            info = meta["uv"].get(base)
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
            if base not in mats:
                m = bpy.data.materials.new(f"clearprint_{base}")
                m.use_nodes = True
                nt = m.node_tree
                for n in list(nt.nodes):
                    nt.nodes.remove(n)
                outn = nt.nodes.new("ShaderNodeOutputMaterial")
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
                gam = nt.nodes.new("ShaderNodeGamma")
                gam.inputs["Gamma"].default_value = 1.3
                ink = nt.nodes.new("ShaderNodeBsdfPrincipled")
                ink.inputs["Roughness"].default_value = 0.35
                ink.inputs["Coat Weight"].default_value = 0.4
                glass = nt.nodes.new("ShaderNodeBsdfPrincipled")
                glass.inputs["Base Color"].default_value = (0.95, 0.97, 0.98, 1)
                glass.inputs["Roughness"].default_value = 0.02
                glass.inputs["Transmission Weight"].default_value = 1.0
                glass.inputs["IOR"].default_value = 1.49
                mix = nt.nodes.new("ShaderNodeMixShader")
                nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
                nt.links.new(gam.outputs["Color"], ink.inputs["Base Color"])
                nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
                nt.links.new(glass.outputs["BSDF"], mix.inputs[1])
                nt.links.new(ink.outputs["BSDF"], mix.inputs[2])
                nt.links.new(mix.outputs["Shader"], outn.inputs["Surface"])
                m.diffuse_color = (0.85, 0.88, 0.9, 1)
                mats[base] = m
                g = bpy.data.materials.new(f"clearprint_{base}_gltf")    # "_gltf": export_glb leaves it alone
                g.use_nodes = True
                gb = g.node_tree.nodes.get("Principled BSDF")
                gt = g.node_tree.nodes.new("ShaderNodeTexImage")
                gt.image = bpy.data.images.load(os.path.join(out, "uv", info["glb"]), check_existing=True)
                g.node_tree.links.new(gt.outputs["Color"], gb.inputs["Base Color"])
                g.node_tree.links.new(gt.outputs["Alpha"], gb.inputs["Alpha"])
                gb.inputs["Roughness"].default_value = 0.2
                try:
                    g.surface_render_method = "BLENDED"
                except Exception:
                    pass
                try:
                    g.blend_method = "BLEND"
                except Exception:
                    pass
                glb_mats[base] = g
            for slot in o.material_slots:
                slot.material = mats[base]
        sc = bpy.context.scene
        cam = sc.camera
        if slug == SLUGS_DEFAULT[0]:            # a touch more angle so the two marker tiers read in depth
            pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
            c = Vector((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts),
                        (min(p.z for p in pts) + max(p.z for p in pts)) / 2))
            az, el = math.radians(-20), math.radians(9)
            d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
            dist = (cam.location - c).length * 0.82
            cam.location = c + d * dist
            cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
        for o in objs:
            base = o.name.split(".")[0]
            if base in glb_mats:
                for slot in o.material_slots:
                    slot.material = glb_mats[base]
        BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
        print(f"POST {slug}: {len(mats)} printed parts, GLB "
              f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
