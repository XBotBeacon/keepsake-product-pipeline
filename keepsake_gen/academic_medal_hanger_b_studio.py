"""House-studio renders for academic-medal-hanger-b (copied from the held kit's studio script; Blender-only; never saves the .blend or exports anything).

blender -b --factory-startup --python academic_medal_hanger_b_studio.py -- --mode midcheck|final [--samples N]

studio_render.py's look is exec'd in memory (same approach as the 2026-12-24 render_targets.py, copied, not
imported). The piece hangs flush on the warm wall above the oak desk; the medals are display props (customer's own).
  midcheck -> 09_Ideabook/image_queue/out/blender/<slug>/midcheck.png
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
SLUG = "academic-medal-hanger-b"
OUT = os.path.join(ROOT_RAW, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREVIEW = os.path.join(ROOT_RAW, "05_3D_Models", SLUG, f"{SLUG}_preview.png")
for _d in (OUT, os.path.dirname(PREVIEW)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES = "midcheck", 96
AZ, EL = float(os.environ.get("AMHB_AZ", "-22")), float(os.environ.get("AMHB_EL", "12"))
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
ns = {"__name__": "studio_render_amhb", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
MM = 0.001
README_WH = (200.0, 100.0)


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


def world_dims(objs):
    p = obj_pts(objs)
    return [round((max(v[k] for v in p) - min(v[k] for v in p)) / MM, 1) for k in range(3)]


def main():
    os.makedirs(OUT, exist_ok=True)
    root, objs = ns["load"](SLUG)
    cut = [o for o in objs if o.get("material") and not o.get("component")]
    ns["setup_render"]()
    # concept walnut (final review fix 3): a cooler chocolate mid-brown with visible figure, less horizontal smear
    # (render-time tweak of the house walnut parameters in this script's own namespace; studio_render.py untouched)
    ns["WALNUT"].update(light=(0.200, 0.100, 0.056), dark=(0.050, 0.024, 0.0135), spacing=6.0, figure_k=0.80,
                        streak_k=0.12, var_k=0.35, warp=9.0, warp_v=0.045)
    # crisp laser edge: a 0.2 mm bevel catches a hairline highlight on the cut edges (render only)
    for o in cut:
        if o.name.split(".")[0] in ("header", "bar", "hook", "book"):
            b = o.modifiers.new("laser_edge", "BEVEL")
            b.width = 0.0002
            b.segments = 1
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(60)
            b.harden_normals = False
    # engraving floors: dark charred brown, not jet-black (final review fix 4, rule 55); walls from the real recess
    ns["ENGRAVE_ON_WALNUT"] = (0.020, 0.0095, 0.0050)
    ns["ENGRAVE_ON_BIRCH"] = (0.040, 0.018, 0.0075)
    # hooks: the SAME house laser char as the bar and header (final review fix 5: no hook-only char lift); only the
    # ply striping is calmed to thin, faint glue lines (B midcheck fix 5), as on real 6 mm birch ply
    hooks = [o for o in cut if o.name.split(".")[0] == "hook"]
    notes_h = ns["rematerial"](hooks)
    for m in {s_.material for o in hooks for s_ in o.material_slots if s_.material}:
        if not m.node_tree:
            continue
        for nd in m.node_tree.nodes:
            if nd.bl_idname == "ShaderNodeMath" and nd.operation == "MULTIPLY_ADD":
                a, b = nd.inputs[1].default_value, nd.inputs[2].default_value
                if abs(a - 0.45) < 1e-6 and abs(b - 0.85) < 1e-6:      # alternating ply brightness
                    nd.inputs[1].default_value, nd.inputs[2].default_value = 0.10, 0.95
                elif abs(a + 0.62) < 1e-6 and abs(b - 1.0) < 1e-6:     # glue lines
                    nd.inputs[1].default_value = -0.28
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH" and o not in hooks])
    notes = sorted(set(notes) | set(notes_h)) if isinstance(notes, (set, list)) else notes
    # ribbons (display props): grosgrain ribs as a procedural bump, low sheen (B midcheck fix 4)
    for o in objs:
        if o.name.startswith("customers_own_ribbon_"):
            old_m = o.data.materials[0]
            ob = old_m.node_tree.nodes.get("Principled BSDF") if old_m.node_tree else None
            col = tuple(ob.inputs["Base Color"].default_value[:3]) if ob else tuple(old_m.diffuse_color[:3])
            m = bpy.data.materials.new(f"ribbon_grosgrain_{o.name[-1]}")
            m.use_nodes = True
            nt = m.node_tree
            bs = nt.nodes["Principled BSDF"]
            bs.inputs["Base Color"].default_value = (*col, 1)
            bs.inputs["Roughness"].default_value = 0.72
            bs.inputs["Sheen Weight"].default_value = 0.25
            bs.inputs["Sheen Roughness"].default_value = 0.45
            bs.inputs["Specular IOR Level"].default_value = 0.30
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 1000.0
            nt.links.new(tc.outputs["Object"], sc_.inputs[0])
            wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
            wv.inputs["Scale"].default_value = 0.63; wv.inputs["Distortion"].default_value = 0.0   # 0.5 mm rib pitch
            wv.inputs["Detail"].default_value = 1.0
            nt.links.new(sc_.outputs[0], wv.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9
            bp.inputs["Distance"].default_value = 0.00018
            nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
            m.diffuse_color = (*col, 1)
            o.data.materials[0] = m
    # medals (display props): die-struck read (final review fix 2): darker patina in the recesses from a short-range
    # AO, bright polished high points, satin antiqued field
    done = set()
    for o in objs:
        if not o.name.startswith("customers_own_medal"):
            continue
        for sl in o.material_slots:
            mm = sl.material
            if mm is None or mm.name in done or not mm.name.startswith("medal_") or not mm.node_tree:
                continue
            done.add(mm.name)
            nt = mm.node_tree
            bs = nt.nodes.get("Principled BSDF")
            if bs is None:
                continue
            base = tuple(bs.inputs["Base Color"].default_value[:3])
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.only_local = True
            ao.inputs["Distance"].default_value = 0.0009
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
            fld = mm.name.endswith("_field")
            dark = tuple(v * (0.18 if fld else 0.35) for v in base)
            bright = tuple(min(1.0, v * (0.62 if fld else 1.15)) for v in base)
            mix.inputs[6].default_value = (*dark, 1)
            mix.inputs[7].default_value = (*bright, 1)
            pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
            nt.links.new(ao.outputs["AO"], pw.inputs[0])
            nt.links.new(pw.outputs[0], mix.inputs[0])
            nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value = 0.55 if fld else 0.30   # satin antiqued field, polished relief
    # crisp die-struck edges on the medal relief: a 0.1 mm bevel catches a hairline highlight
    for o in objs:
        if o.name.startswith(("customers_own_medal_rim", "customers_own_medal_laurel", "customers_own_medal_icon")):
            b = o.modifiers.new("struck_edge", "BEVEL")
            b.width = 0.0001
            b.segments = 1
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(60)
    lo, hi = ns["bbox"](objs)
    lo_room = lo.copy()
    lo_room.z -= 0.040                     # desk 45 mm below the lowest medal: everything hangs free
    ns["build_room"](lo_room, hi, True)    # wall right behind the bar's back (flush mount)
    center = (lo + hi) / 2
    rep = {"slug": SLUG, "materials": notes, "model_bbox_mm_xyz": world_dims(cut),
           "model_bbox_with_props_mm_xyz": world_dims(objs), "readme_W_H_mm": list(README_WH),
           "display_props": "medals + ribbons are the customer's own (not included); shown as props", "renders": {}}
    shots = [("midcheck", (1536, 1024), AZ, EL)] if MODE == "midcheck" else \
        [("main", (1536, 1024), AZ, EL), ("main_sq", (1024, 1024), AZ, EL), ("front", (1536, 1024), -2.0, 6.0)]
    cams = []
    sc = bpy.context.scene
    for shot, res, az, el in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        cams = []
        cam, wf, hf, dist = ns["camera"](center, ns["verts"](objs), lo, hi, az=az, el=el)
        cams.append(cam)
        x0, y0, x1, y1 = project(cam, obj_pts(cut), res)
        wh = (x1 - x0) / (y1 - y0)
        rep["renders"][shot] = {"res": list(res), "az_el": [az, el], "cut_parts_px_W_H": [round(x1 - x0, 1), round(y1 - y0, 1)],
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
    if MODE != "midcheck":
        with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
