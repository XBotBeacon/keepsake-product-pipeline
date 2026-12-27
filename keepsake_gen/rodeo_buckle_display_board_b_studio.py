"""House-studio renders for rodeo-buckle-display-board-b (approach copied from the academic-medal-hanger-b studio
script and the 2026-12-24 render_targets.py; Blender-only; never saves the .blend or exports anything).

blender -b --factory-startup --python rodeo_buckle_display_board_b_studio.py -- --mode midcheck|final [--samples N]

studio_render.py's look is exec'd in memory (studio_render.py itself is never edited). As in the concept, the board
leans upright against the warm wall on the oak desk (8 degrees back, render-only pose). The buckles are display
props (the customer's own, not included).

Lighting is physical (hard rule): after the house room is built, this script removes the house shadow linking
(blocker collections), turns every light's ray visibility back on (the house fill hides from glossy rays), and
removes the window-frame occluder that only shadowed the sun. No light linking, no object-only lights, no bounce
cards.
  midcheck -> 09_Ideabook/image_queue/out/blender/<slug>/midcheck.png (never overwritten)
  final    -> main.png (1536x1024), main_sq.png (1024x1024), front.png, measure.json in the same folder, and
              05_3D_Models/<slug>/<slug>_preview.png
"""
import json
import math
import os
import shutil
import sys

import bpy

ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
KG = os.path.join(ROOT_RAW, "08_Tools", "keepsake_gen")
STUDIO = os.path.join(KG, "studio_render.py")
SLUG = "rodeo-buckle-display-board-b"
OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREVIEW = os.path.join(ROOT_RAW, "05_3D_Models", SLUG, f"{SLUG}_preview.png")
for _d in (OUT, os.path.dirname(PREVIEW)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES = "midcheck", 96
AZ, EL = float(os.environ.get("RBDB_AZ", "-22")), float(os.environ.get("RBDB_EL", "12"))
LEAN = float(os.environ.get("RBDB_LEAN", "8"))
SHOW_PROPS = os.environ.get("RBDB_PROPS", "1") == "1"
i = 0
while i < len(argv):
    if argv[i] == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if argv[i] == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    i += 1

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_rbdb", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
MM = 0.001
README_WH = (420.0, 240.0)


def project(cam, pts, res):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0]); ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def obj_pts(objs):
    out = []
    for o in objs:
        mw = o.matrix_world
        out += [mw @ v.co for v in o.data.vertices]
    return out


def local_dims(root, objs):
    inv = root.matrix_world.inverted()
    p = [inv @ q for q in obj_pts(objs)]
    return [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]


def make_physical():
    """Undo the house studio's non-physical tricks (copied from the florist-b approach)."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter",
                         "visible_camera", "visible_shadow"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.context.scene.objects:            # nothing is hidden from any ray type
        for attr in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission",
                     "visible_shadow"):
            if hasattr(o, attr) and not getattr(o, attr):
                setattr(o, attr, True)


def main():
    os.makedirs(OUT, exist_ok=True)
    root, objs = ns["load"](SLUG)
    cut = [o for o in objs if o.get("material") and not o.get("component")]
    props = [o for o in objs if o.name.startswith("customers_own_")]
    if not SHOW_PROPS:
        for o in props:
            o.hide_render = True
    ns["setup_render"]()
    # lean the board back against the wall (render-only pose, never saved): pivot on the back-bottom edge
    root.rotation_euler.x = math.radians(-LEAN)
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    root.location.z -= zmin
    bpy.context.view_layer.update()
    # walnut: a rich chocolate mid-brown with visible figure (render-time tweak in this script's own namespace)
    ns["WALNUT"].update(light=(0.200, 0.100, 0.056), dark=(0.050, 0.024, 0.0135), spacing=6.0, figure_k=0.80,
                        streak_k=0.12, var_k=0.35, warp=9.0, warp_v=0.045)
    ns["ENGRAVE_ON_WALNUT"] = (0.018, 0.0085, 0.0045)
    ns["ENGRAVE_ON_BIRCH"] = (0.040, 0.018, 0.0075)
    for o in cut:
        b = o.modifiers.new("laser_edge", "BEVEL")
        b.width, b.segments, b.limit_method = 0.0002, 1, "ANGLE"
        b.angle_limit = math.radians(60)
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    # buckle props: antiqued field (AO patina in the recesses), polished relief
    done = set()
    for o in props:
        for sl in o.material_slots:
            mm = sl.material
            if mm is None or mm.name in done or not mm.node_tree:
                continue
            done.add(mm.name)
            nt = mm.node_tree
            bs = nt.nodes.get("Principled BSDF")
            if bs is None:
                continue
            base = tuple(bs.inputs["Base Color"].default_value[:3])
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.only_local = True
            ao.inputs["Distance"].default_value = 0.0012
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
            fld = mm.name.endswith("_field")
            mix.inputs[6].default_value = (*(v * (0.25 if fld else 0.40) for v in base), 1)
            mix.inputs[7].default_value = (*(min(1.0, v * (1.0 if fld else 1.12)) for v in base), 1)
            pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.0
            nt.links.new(ao.outputs["AO"], pw.inputs[0])
            nt.links.new(pw.outputs[0], mix.inputs[0])
            nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    for o in props:
        if not o.name.startswith("customers_own_buckle_") or o.name.split("_")[-2] in ("buckle",):
            continue
        b = o.modifiers.new("struck_edge", "BEVEL")
        b.width, b.segments, b.limit_method = 0.00012, 1, "ANGLE"
        b.angle_limit = math.radians(60)
    vis = [o for o in objs if not o.hide_render]
    lo, hi = ns["bbox"](vis)
    ns["build_room"](lo, hi, True)       # wall touching the leaning board's top back edge
    make_physical()
    center = (lo + hi) / 2
    rep = {"slug": SLUG, "materials": notes, "model_bbox_mm_xyz": local_dims(root, cut),
           "model_bbox_with_props_mm_xyz": local_dims(root, objs), "readme_W_H_mm": list(README_WH),
           "pose": f"leaning {LEAN} deg back against the wall on the desk (render-only)",
           "lighting": "physical: house key/fill/sun, light linking removed, all ray visibility on, window occluder "
                       "removed, no bounce cards",
           "display_props": "3 trophy buckles are the customer's own (not included); shown as props", "renders": {}}
    shots = [("midcheck", (1536, 1024), AZ, EL)] if MODE == "midcheck" else \
        [("trial", (1536, 1024), AZ, EL)] if MODE == "trial" else \
        [("main", (1536, 1024), AZ, EL), ("main_sq", (1024, 1024), AZ, EL), ("front", (1536, 1024), -2.0, 5.0)]
    cams = []
    sc = bpy.context.scene
    for shot, res, az, el in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cams = []
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](vis), lo, hi, az=az, el=el)
        cams.append(cam)
        x0, y0, x1, y1 = project(cam, obj_pts(cut), res)
        wh = (x1 - x0) / (y1 - y0)
        rep["renders"][shot] = {"res": list(res), "az_el": [az, el], "cut_parts_px_W_H": [round(x1 - x0, 1),
                                                                                           round(y1 - y0, 1)],
                                "cut_parts_img_W_over_H": round(wh, 3),
                                "ratio_vs_readme_W_over_H": round(wh / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "fstop": round(cam.data.dof.aperture_fstop, 1)}
        sc.render.filepath = os.path.join(OUT, f"{shot}.png")
        if shot == "midcheck":
            assert not os.path.exists(sc.render.filepath), "midcheck.png exists: never overwrite it"
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {shot}", json.dumps(rep["renders"][shot]), flush=True)
        if shot == "main":
            shutil.copyfile(os.path.join(OUT, "main.png"), PREVIEW)
    if MODE not in ("midcheck", "trial"):
        with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
