"""Grade step for snowman-scene (run after run_kits.py + blender_build.py).

  python run_kits.py snowman-scene
  blender -b --factory-startup --python blender_build.py -- --no-render snowman-scene
  blender -b --factory-startup --python snowman_scene_blender.py -- [--glb] [--preview] [--samples 64]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look. Each is a through-coloured sheet,
so faces and cut edges carry the same material, except gold-mirror acrylic, whose mirror coat is on ONE face only:
  * acrylic_white_3 (snow; VERIFIED stock, round 3) -> "snow_white_cast": opaque white cast acrylic with its
    ordinary GLOSSY faces and flame-polished laser edges (no matte finish is claimed), no transmission
  * acrylic_gold_3 (sled runners) -> "gold_mirror_edge": mirror on the sheet faces; the cut edge (|object normal z|
    < 0.55) is the plain smoky-amber acrylic under the coat (thin, tinted, translucent)
  * acrylic_frost_3 (snowfall panel) -> "acrylic_frost_matte": full transmission 1.0 (studio_render's own acrylic: no
    extra absorption, it is a clear sheet) with roughness 0.68 for a sheet matte on BOTH faces; the same node values are
    used by the studio script and exported to the GLB (KHR transmission + roughness), so all three agree
  * brass components (rod, pin) -> polished brass
  * acrylic_orange_3 (carrot, beak) -> "carrot_orange": saturated orange, light gloss (no clear coat veil)
For the GLB (glTF has no node edge mask) the runner mesh is split by face: sheet faces (|normal z| >= 0.55) get a plain
gold mirror, cut edges get a plain smoky-amber transmissive acrylic, so the GLB matches the studio render.
Then saves the .blend; --glb re-exports the web GLB, --preview renders <slug>_preview.png with the default scene.
Edits only this kit's files. Every output path is asserted inside the Keepsake root.
"""
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (shared, read only: setup_render / plain / export_glb)

SLUG = "snowman-scene"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"

SNOW = dict(color=(0.86, 0.87, 0.88), rough=0.16)   # glossy cast white
GOLD_FACE = (1.0, 0.74, 0.30)
GOLD_EDGE = (0.62, 0.38, 0.10)
ORANGE = (0.86, 0.20, 0.004)


def snow_material():
    m = bpy.data.materials.get("snow_white_cast")
    if m is None:
        m = bpy.data.materials.new("snow_white_cast")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*SNOW["color"], 1)
        b.inputs["Roughness"].default_value = SNOW["rough"]
        b.inputs["IOR"].default_value = 1.49
        b.inputs["Specular IOR Level"].default_value = 0.5
        m.diffuse_color = (*SNOW["color"], 1)
    return m


def mirror_edge_material(name, face_col, edge_col):
    """One-face mirror acrylic: sheet faces metal mirror, cut edges plain tinted translucent acrylic."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mirror = nt.nodes.new("ShaderNodeBsdfPrincipled")
    mirror.inputs["Base Color"].default_value = (*face_col, 1)
    mirror.inputs["Metallic"].default_value = 1.0
    mirror.inputs["Roughness"].default_value = 0.04
    edge = nt.nodes.new("ShaderNodeBsdfPrincipled")
    edge.inputs["Base Color"].default_value = (*[min(1.0, c * 0.35 + 0.65) for c in edge_col], 1)
    edge.inputs["Transmission Weight"].default_value = 1.0
    edge.inputs["Roughness"].default_value = 0.06
    edge.inputs["IOR"].default_value = 1.49
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*edge_col, 1)
    vol.inputs["Density"].default_value = 300.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.55
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Normal"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ab.inputs[0])
    nt.links.new(ab.outputs[0], lt.inputs[0])
    nt.links.new(lt.outputs[0], mix.inputs["Fac"])
    nt.links.new(mirror.outputs[0], mix.inputs[1])
    nt.links.new(edge.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m.diffuse_color = (*face_col, 1)
    return m


FROST_ROUGH = 0.68


def frost_material():
    m = bpy.data.materials.get("acrylic_frost_matte")
    if m is None:
        m = BB.plain("acrylic_frost_matte", (0.97, 0.98, 1.0), rough=FROST_ROUGH, trans=1.0)
        m.diffuse_color = (0.93, 0.95, 0.97, 0.85)
    return m


def orange_material():
    m = bpy.data.materials.get("carrot_orange")
    if m is None:
        m = BB.plain("carrot_orange", ORANGE, rough=0.3)
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Specular IOR Level"].default_value = 0.3
    return m


def split_mirror_faces(objs):
    """GLB only: per-face materials on the gold-mirror runners (faces mirror, edges amber acrylic)."""
    face = BB.plain("gold_mirror_face", GOLD_FACE, rough=0.05, metal=1.0)
    edge = BB.plain("gold_mirror_cut_edge", tuple(min(1.0, c * 0.5 + 0.3) for c in GOLD_EDGE), rough=0.08, trans=1.0)
    done = set()
    for o in objs:
        if str(o.get("material", "")) != "acrylic_gold_3" or o.data.name in done:
            continue
        done.add(o.data.name)
        me = o.data
        me.materials.clear()
        me.materials.append(face)
        me.materials.append(edge)
        for p in me.polygons:
            p.material_index = 0 if abs(p.normal.z) >= 0.55 else 1
    return len(done)


def strip_hidden_numbers(objs):
    """GLB only (web size): the body slices' order numbers are engraved on faces covered by the next slice, so
    they can never be seen; their recess geometry (~90 % of each slice's vertices) is dropped from the web GLB
    only, and the slice meshes are decimated to 35 % for the web. The production files and the .blend keep
    full precision."""
    removed = 0
    for o in objs:
        if not o.name.startswith("body_"):
            continue
        me = o.data
        eng = {i for i, m in enumerate(me.materials) if m and m.name.startswith("engrave")}
        if not eng:
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        faces = [f for f in bm.faces if f.material_index in eng]
        removed += len(faces)
        bmesh.ops.delete(bm, geom=faces, context="FACES")
        bm.to_mesh(me)
        bm.free()
        # web GLB only: the slice outlines carry 512 segments (production precision); 35 % keeps them round on screen
        if me.users > 1:
            o.data = me = me.copy()
        mod = o.modifiers.new("glb_decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = 0.35
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    return removed


def grade(objs, for_glb=False):
    snow = snow_material()
    gold = mirror_edge_material("gold_mirror_edge", GOLD_FACE, GOLD_EDGE)
    orange = orange_material()
    frost = frost_material()
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    n = {"snow": 0, "gold": 0, "orange": 0, "frost": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if nm.startswith("engrave"):
                continue
            if m == "acrylic_white_3":
                slot.material = snow
                n["snow"] += 1
            elif m == "acrylic_gold_3" and not for_glb:
                slot.material = gold
                n["gold"] += 1
            elif m == "acrylic_frost_3":
                slot.material = frost
                n["frost"] += 1
            elif m == "acrylic_orange_3":
                slot.material = orange
                n["orange"] += 1
            elif o.get("component") and nm.startswith("brass"):
                slot.material = brass
                n["brass"] += 1
    if for_glb:
        n["gold_meshes_split"] = split_mirror_faces(objs)
        n["hidden_number_faces_dropped"] = strip_hidden_numbers(objs)
    return n


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = grade(objs)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    msg = f"GRADED {SLUG}: {n}"
    if "--preview" in argv:
        bpy.context.scene.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
        bpy.ops.render.render(write_still=True)
        msg += ", preview rendered"
    if "--glb" in argv:
        msg += f", GLB grade {grade(objs, for_glb=True)}"
        path = os.path.join(OUT, f"{SLUG}.glb")
        BB.export_glb(objs, root, path)
        msg += f", GLB {os.path.getsize(path) / 1e6:.2f} MB"
    print(msg, flush=True)


if __name__ == "__main__":
    main()
