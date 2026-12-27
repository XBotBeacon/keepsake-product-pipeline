"""Grade step for chess-victory (run after run_kits.py + blender_build.py).

  python run_kits.py chess-victory
  blender -b --factory-startup --python blender_build.py -- --no-render chess-victory
  blender -b --factory-startup --python chess_victory_blender.py -- [--glb] [--preview]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look. Every stock is coloured right
through, so faces and cut edges carry the same material:
  * acrylic_smoke_3 (rating chart) -> "acrylic_smoke_tint": transmissive grey (Ponoko smoke stock); the same values are
    used by the studio script and exported to the GLB (KHR transmission), so all three agree. No mirror acrylic is
    used anywhere in this kit, so no edge masking is needed.
  * brass components (hidden rods) -> polished brass.
  * solid walnut / solid maple keep blender_build's wood (no ply lines in the .blend / GLB).
Then saves the .blend; --glb re-exports the web GLB, --preview renders <slug>_preview.png with the default scene.
Edits only this kit's files. Every output path is asserted inside the Keepsake root.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402  (shared, read only: setup_render / plain / export_glb)

SLUG = "chess-victory"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"

SMOKE = (0.50, 0.50, 0.52)          # tint of the smoke stock (studio adds volume absorption for its depth)
SMOKE_ABSORB = (0.30, 0.29, 0.28)


def smoke_material(volume=True):
    name = "acrylic_smoke_tint" + ("" if volume else "_glb")
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = BB.plain(name, SMOKE, rough=0.03, trans=1.0)
    if volume:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
        vol.inputs["Color"].default_value = (*SMOKE_ABSORB, 1)
        vol.inputs["Density"].default_value = 160.0
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m.diffuse_color = (*SMOKE, 0.6)
    return m


def grade(objs, for_glb=False):
    smoke = smoke_material(volume=not for_glb)
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    n = {"smoke": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material or slot.material.name.startswith("engrave"):
                continue
            if m == "acrylic_smoke_3":
                slot.material = smoke
                n["smoke"] += 1
            elif o.get("component") and slot.material.name.startswith("brass"):
                slot.material = brass
                n["brass"] += 1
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
