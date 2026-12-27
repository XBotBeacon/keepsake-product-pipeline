"""Grade step for pet-hero-sculpture (run after run_kits.py + blender_build.py).

  python run_kits.py pet-hero-sculpture
  blender -b --factory-startup --python blender_build.py -- --no-render pet-hero-sculpture
  blender -b --factory-startup --python pet_hero_sculpture_blender.py -- [--glb] [--preview]

Opens 05_3D_Models/<slug>/<slug>.blend and gives the kit's stocks their real look. Every stock is coloured right
through, so faces and cut edges carry the same material:
  * acrylic_blue_3 (rosette) keeps blender_build's opaque blue acrylic (paint_blue_acrylic): through-coloured stock;
  * brass components (the crook, hidden pins) -> polished brass;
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

SLUG = "pet-hero-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"


def merge_crook(root):
    """The crook is one bent 3/16 in brass rod. blender_build models it as straight cylinder segments (its component
    kinds have no bent rod); replace them by ONE swept tube along the same centre line (same rod, smooth bends), so
    the .blend, studio renders and GLB all show a single continuous rod. Returns the new object (or None)."""
    from mathutils import Vector
    segs = sorted([o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("crook_")],
                  key=lambda o: o.name)
    if not segs:
        return None
    pts = []
    for o in segs:
        mw = o.matrix_world
        zs = [v.co.z for v in o.data.vertices]
        pts.append(mw @ Vector((0, 0, min(zs))))
    o = segs[-1]
    pts.append(o.matrix_world @ Vector((0, 0, max(v.co.z for v in o.data.vertices) - 0.0006)))
    r = max(abs(v.co.x) for v in segs[0].data.vertices)
    cu = bpy.data.curves.new("crook_rod", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p_, v in zip(sp.points, pts):
        p_.co = (v.x, v.y, v.z, 1.0)
    co = bpy.data.objects.new("crook_rod", cu)
    bpy.context.scene.collection.objects.link(co)
    mat = segs[0].material_slots[0].material
    bpy.context.view_layer.objects.active = co
    for o in bpy.context.selected_objects:
        o.select_set(False)
    co.select_set(True)
    bpy.ops.object.convert(target="MESH")
    co = bpy.context.view_layer.objects.active
    co.data.materials.clear()
    co.data.materials.append(mat)
    for f in co.data.polygons:
        f.use_smooth = True
    mw = co.matrix_world.copy()
    co.parent = root
    co.matrix_world = mw
    co["component"] = True
    for o in segs:
        bpy.data.objects.remove(o, do_unlink=True)
    return co


def grade(objs):
    brass = BB.plain("brass_polished", (0.86, 0.66, 0.30), rough=0.16, metal=1.0)
    brass.diffuse_color = (0.80, 0.60, 0.25, 1)
    n = {"brass": 0}
    for o in objs:
        for slot in o.material_slots:
            if not slot.material or slot.material.name.startswith("engrave"):
                continue
            if o.get("component") and slot.material.name.startswith("brass"):
                slot.material = brass
                n["brass"] += 1
    return n


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    merge_crook(root)
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    n = grade(objs)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{SLUG}.blend"), compress=True)
    msg = f"GRADED {SLUG}: {n}"
    if "--preview" in argv:
        bpy.context.scene.render.filepath = os.path.join(OUT, f"{SLUG}_preview.png")
        bpy.ops.render.render(write_still=True)
        msg += ", preview rendered"
    if "--glb" in argv:
        path = os.path.join(OUT, f"{SLUG}.glb")
        BB.export_glb(objs, root, path)
        msg += f", GLB {os.path.getsize(path) / 1e6:.2f} MB"
    print(msg, flush=True)


if __name__ == "__main__":
    main()
