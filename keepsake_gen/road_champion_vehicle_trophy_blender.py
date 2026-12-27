"""Grade step for road-champion-vehicle-trophy (run after blender_build.py --no-render).

  blender -b --factory-startup --python road_champion_vehicle_trophy_blender.py -- [--glb] [--preview] [--samples N]

Copied approach from truck_championship_sculpture_blender.py (that file is untouched). Opens
05_3D_Models/<slug>/<slug>.blend and gives the kit's materials their real look:
  * acrylic_smoke_3  -> grey-tinted transparent acrylic ("smoke_tint"; objects re-tagged so studio_render keeps it)
  * acrylic_black_3  -> glossy black acrylic
  * mirror_silver_3  -> polished mirror ("chrome_mirror", which studio_render.py keeps) on the two faces only; its
                        cut edges get "mirror_edge_greyglass" (dark grey glass, as real mirror acrylic's edge looks):
                        the Buildability gate's "edges match faces" - the render never colours an edge silver
  * acrylic_yellow_3 stays on the studio's house yellow (studio_render ACRYLIC_TINT["yellow"], school-bus yellow)
Saves the .blend; --glb re-exports the web GLB; --preview renders <slug>_preview.png with blender_build's look.
Writes only inside 05_3D_Models/<slug>/.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv
sys.argv = [sys.argv[0], "--", "--no-render", "__none__"]
import blender_build as BB  # noqa: E402
sys.argv = _argv

SLUG = "road-champion-vehicle-trophy"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"


def grade(objs):
    smoke = BB.plain("smoke_tint", (0.30, 0.30, 0.31), rough=0.04, trans=0.85)
    smoke.diffuse_color = (0.12, 0.12, 0.12, 0.8)
    black = BB.plain("acrylic_black_gloss", (0.012, 0.012, 0.013), rough=0.08, coat=0.6)
    black.diffuse_color = (0.02, 0.02, 0.02, 1)
    chrome = BB.plain("chrome_mirror", (0.93, 0.93, 0.94), rough=0.035, metal=1.0)
    chrome.diffuse_color = (0.85, 0.85, 0.87, 1)
    edge = BB.plain("mirror_edge_greyglass", (0.10, 0.105, 0.11), rough=0.10, coat=0.4)
    edge.diffuse_color = (0.10, 0.10, 0.11, 1)
    n = {"smoke": 0, "black": 0, "chrome": 0, "mirror_edge_faces": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if m == "acrylic_smoke_3" and nm.startswith("acrylic_clear"):
                slot.material = smoke
                n["smoke"] += 1
            elif m == "acrylic_black_3" and nm.startswith("black_powdercoat"):
                slot.material = black
                n["black"] += 1
            elif m == "mirror_silver_3" and nm.startswith("brushed_alu"):
                slot.material = chrome
                n["chrome"] += 1
        if m == "acrylic_smoke_3":
            o["material"] = "smoke_tint_acrylic_3"
        if m == "mirror_silver_3" and o.data.users >= 1 and "mirror_edge_greyglass" not in o.data.materials:
            # side faces (normal in the sheet plane; the sheet normal is local Z) -> grey-glass edge material
            o.data.materials.append(edge)
            ei = len(o.data.materials) - 1
            for poly in o.data.polygons:
                if abs(poly.normal.z) < 0.5:
                    poly.material_index = ei
                    n["mirror_edge_faces"] += 1
    return n


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    bpy.context.scene.cycles.samples = samples
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = grade(objs)
    if "--preview" in argv:
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    if "--glb" in argv:     # last: export_glb swaps in baked materials (the saved .blend keeps the graded ones)
        BB.export_glb(objs, root, os.path.join(OUT, f"{SLUG}.glb"))
    print(f"GRADED {SLUG}: {n}", flush=True)


main()
