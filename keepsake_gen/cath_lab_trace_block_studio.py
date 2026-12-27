"""Studio renders for cath-lab-trace-block (Blender side only; never saves the .blend, never exports).

blender -b --factory-startup --python cath_lab_trace_block_studio.py -- --mode midcheck|main [--samples N]
           [--az -22] [--el 13]
Exec's studio_render.py's look in memory (the render_targets.py approach) and writes to
09_Ideabook/image_queue/out/blender/cath-lab-trace-block/: midcheck.png, or main.png (1536x1024), main_sq.png
(1024x1024) and measure.json.
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view

SLUG = "cath-lab-trace-block"
KG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(KG, "..", ".."))
STUDIO = os.path.join(KG, "studio_render.py")
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "09_Ideabook", "image_queue", "out", "blender",
                   SLUG)
_GUARD = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_GUARD + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
README_WH = (140.0, 91.0)
MM = 0.001

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = dict(mode="midcheck", samples="96", az="-22", el="13")
i = 0
while i < len(argv):
    opt[argv[i].lstrip("-")] = argv[i + 1]
    i += 2

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
ns = {"__name__": "studio_render_cath", "__file__": STUDIO}
saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", opt["samples"]]
exec(compile(src[:-len("main()")], STUDIO, "exec"), ns)
sys.argv = saved

# in-memory house-look tuning for this kit only (studio_render.py itself is not edited). Review r2: real birch figure,
# a warm honey tone and a thin laser-char edge round the cloud outline and the foot; warm dark-brown engraving.
ns["BIRCH"] = dict(ns["BIRCH"], light=(0.74, 0.56, 0.36), dark=(0.54, 0.37, 0.21), ring_k=0.30, streak_k=0.30,
                   figure_k=0.22, var_k=0.18)
ns["CHAR_BIRCH"] = (0.10, 0.05, 0.02)
ns["ENGRAVE_ON_BIRCH"] = (0.070, 0.032, 0.012)      # concept: warm dark-brown char, not near-black
MUG_D, MUG_H = 82.0, 95.0                           # ad prop: plain white ceramic mug at true size


def project(cam, pts, res):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    xs, ys = [], []
    for p in pts:
        c = world_to_camera_view(sc, cam, p)
        xs.append(c.x * res[0])
        ys.append((1 - c.y) * res[1])
    return min(xs), min(ys), max(xs), max(ys)


def _refl_cards(ctr, lo):
    """Hidden warm-white softbox strips for the gold mirror to reflect (unseen by camera, no shadow, no diffuse):
    a striped card lying on the desk in front (the vertical mirror, seen from above, reflects the desk there) and a
    tall striped card front-left, so the trace shows bright highlights and dark gaps like a real mirror."""
    import bmesh
    from mathutils import Vector
    sc = bpy.context.scene

    def card(nm, sz, loc, strength, col=(1.0, 0.86, 0.62)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(sz), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        sc.collection.objects.link(ob)
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = strength
        me.materials.append(m)
        ob.visible_camera = ob.visible_shadow = ob.visible_diffuse = False
        ob.visible_transmission = ob.visible_volume_scatter = False

    card("_refl_floor_base", (1.0, 0.7, 0.001), (ctr.x, ctr.y - 0.40, lo.z + 0.0015), 0.35, (1.0, 0.75, 0.40))
    for k in range(9):
        card(f"_refl_floor_{k}", (0.035, 0.7, 0.001), (ctr.x - 0.36 + k * 0.09, ctr.y - 0.40, lo.z + 0.0025), 4.0)
    for k in range(4):
        card(f"_refl_side_{k}", (0.001, 0.05, 0.5), (ctr.x - 0.45, ctr.y - 0.30 + k * 0.12, lo.z + 0.2), 3.0)


def _clear_standoffs(objs, mode):
    """hide: camera-invisible (hero 3/4 view: the real water-clear bars sit inside the stroke's footprint).
    clear: real clear acrylic (house mat_acrylic, IOR 1.49, transmission) with 12+ glossy/transmission bounces."""
    sc = bpy.context.scene
    for o in objs:
        if not o.name.startswith("standoff"):
            continue
        if mode == "hide":
            o.visible_camera = False
            o.visible_shadow = False
        else:
            m = ns["mat_acrylic"]("clear_standoff", (0.97, 0.98, 1.0), True, 0.02)
            for sl in o.material_slots:
                sl.material = m
    if mode == "clear":
        sc.cycles.glossy_bounces = max(sc.cycles.glossy_bounces, 12)
        sc.cycles.transmission_bounces = max(sc.cycles.transmission_bounces, 12)
        sc.cycles.max_bounces = max(sc.cycles.max_bounces, 16)


def _mug(x, y, z0):
    """Plain white glazed ceramic mug, 82 mm across x 95 mm tall, 2.5 mm wall, 6 mm base, simple C handle."""
    import bmesh
    from mathutils import Matrix, Vector
    r, ri, h = MUG_D / 2 * MM, (MUG_D / 2 - 2.5) * MM, MUG_H * MM
    prof = [(0.0, 0.0), (r - 0.002, 0.0), (r, 0.002), (r, h - 0.0008), (r - 0.0012, h), (ri + 0.0004, h),
            (ri, h - 0.001), (ri, 0.007), (ri - 0.003, 0.006), (0.0, 0.006)]
    bm = bmesh.new()
    vs = [bm.verts.new((px, 0.0, pz)) for px, pz in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=96,
                   use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new("_mug")
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    mug = bpy.data.objects.new("_mug", me)
    bpy.context.scene.collection.objects.link(mug)
    # C handle: a torus in the XZ plane on the +X side, trimmed where it would enter the mug wall
    bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.0048, major_segments=64, minor_segments=20)
    hd = bpy.context.active_object
    hd.name = "_mug_handle"
    hd.data.transform(Matrix.Rotation(math.radians(90), 4, "X"))
    hd.data.transform(Matrix.Translation(Vector((r + 0.006, 0.0, h * 0.52))))
    bm = bmesh.new()
    bm.from_mesh(hd.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(r - 0.0015, 0, 0),
                           plane_no=(-1, 0, 0), clear_outer=True)
    bm.to_mesh(hd.data)
    bm.free()
    for f in hd.data.polygons:
        f.use_smooth = True
    hd.scale = (1.0, 1.0, 1.15)
    m = bpy.data.materials.new("_mug_ceramic")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.86, 0.86, 0.84, 1)
    b.inputs["Roughness"].default_value = 0.30        # satin glaze: the gold's hidden striped cards stay blurred on it
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.22
    for o in (mug, hd):
        o.data.materials.clear()
        o.data.materials.append(m)
        o.location = Vector((x, y, z0))
    mug.rotation_euler = (0, 0, math.radians(-35))
    hd.parent = mug
    hd.location = (0, 0, 0)
    bpy.context.view_layer.update()
    return [mug, hd]


def main():
    mode = opt["mode"]
    _GUARD2 = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
    assert os.path.normcase(os.path.abspath(OUT)).startswith(_GUARD2 + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
    os.makedirs(OUT, exist_ok=True)
    root, objs = ns["load"](SLUG)
    print("MATERIALS", sorted({m.name for o in objs for m in o.data.materials if m}), flush=True)
    ns["setup_render"]()
    notes = ns["rematerial"]([o for o in objs if o.type == "MESH"])
    _clear_standoffs(objs, opt.get("standoffs", "hide"))
    print("FINAL MATERIALS", sorted({s.material.name for o in objs for s in o.material_slots if s.material}),
          f"standoffs={opt.get('standoffs', 'hide')}", flush=True)
    lo, hi = ns["bbox"](objs)
    block_ctr = (lo + hi) / 2
    lo_block, hi_block = lo.copy(), hi.copy()
    cut = [o for o in objs if o.get("material")]
    pts = [o.matrix_world @ v.co for o in cut for v in o.data.vertices]
    dims = [round((max(p[k] for p in pts) - min(p[k] for p in pts)) / MM, 1) for k in range(3)]
    az, el = float(opt["az"]), float(opt["el"])
    mug = []
    if mode == "ad":
        # block a little in front and to the left; mug to the right and 30 mm behind, same desk line
        mug = _mug(hi.x + 0.014 + MUG_D / 2 * MM, (lo.y + hi.y) / 2 + 0.012, lo.z)
        mpts = [o.matrix_world @ v.co for o in mug for v in o.data.vertices]
        from mathutils import Vector
        lo = Vector((min(lo.x, min(p.x for p in mpts)), min(lo.y, min(p.y for p in mpts)), lo.z))
        hi = Vector((max(hi.x, max(p.x for p in mpts)), max(hi.y, max(p.y for p in mpts)),
                     max(hi.z, max(p.z for p in mpts))))
    ns["build_room"](lo, hi, False)
    center = (lo + hi) / 2
    _refl_cards(block_ctr, lo)
    if mode == "midcheck":
        shots = [("midcheck", (1536, 1024))]
    elif mode == "ad":
        shots = [("ad_hero", (1536, 1024)), ("ad_hero_sq", (1024, 1024))]
    else:
        shots = [("main", (1536, 1024)), ("main_sq", (1024, 1024))]
    mpath = os.path.join(OUT, "measure.json")
    if mode == "ad" and os.path.exists(mpath):
        rep = json.load(open(mpath, encoding="utf-8"))
    else:
        rep = {"slug": SLUG, "materials": sorted(notes) if notes else [], "model_bbox_mm_xyz": dims,
               "readme_W_H_mm": list(README_WH), "cam_az_el": [az, el], "renders": {}}
    rep["standoffs_render"] = rep.get("standoffs_render", {})
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        allv = ns["verts"](objs) + ([o.matrix_world @ v.co for o in mug for v in o.data.vertices] if mug else [])
        if mode == "ad":
            cam, wf, hf, dist = ns["camera"](center, allv, lo, hi, az=az, el=el, target_w=0.60, max_h=0.50)
            asp = res[0] / res[1]
            cam.data.shift_y += (1.0 / asp if asp >= 1 else 1.0) * 0.16     # content down: top third left empty
        else:
            cam, wf, hf, dist = ns["camera"](center, allv, lo, hi, az=az, el=el)
        cams = [cam]
        bpy.context.view_layer.update()
        x0, y0, x1, y1 = project(cam, pts, res)
        w, h = x1 - x0, y1 - y0
        info = {"res": list(res), "silhouette_px": [round(w, 1), round(h, 1)], "silhouette_W_over_H": round(w / h, 3),
                "ratio_vs_readme_W_over_H": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                "cam_az_el": [az, el]}
        if mode == "ad":
            mx0, my0, mx1, my1 = project(cam, [o.matrix_world @ v.co for o in mug[:1] for v in o.data.vertices], res)
            from mathutils import Vector
            mug_o = mug[0].matrix_world.translation
            bx = (block_ctr.x)
            yb = (lo_block.y + hi_block.y) / 2
            fb = project(cam, [Vector((bx, yb, lo_block.z)), Vector((bx, yb, hi_block.z))], res)
            fm = project(cam, [Vector((mug_o.x, mug_o.y - MUG_D / 2 * MM, mug_o.z)),
                               Vector((mug_o.x, mug_o.y - MUG_D / 2 * MM, mug_o.z + MUG_H * MM))], res)
            info.update(front_line_block_px=round(fb[3] - fb[1], 1), front_line_mug_px=round(fm[3] - fm[1], 1),
                        block_over_mug_height_front_line=round((fb[3] - fb[1]) / (fm[3] - fm[1]), 3))
            info.update(mug_px_h=round(my1 - my0, 1), block_px_h=round(h, 1),
                        block_over_mug_height_px=round(h / (my1 - my0), 3),
                        true_ratio=round(dims[2] / MUG_H, 3), content_top_frac=round(min(y0, my0) / res[1], 3),
                        mug_mm=[MUG_D, MUG_H])
        rep["renders"][shot] = info
        rep["standoffs_render"][shot] = opt.get("standoffs", "hide")
        sc.render.filepath = os.path.join(OUT, f"{shot}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, json.dumps(info), flush=True)
    if mode != "midcheck":
        rep["model_bbox_mm_xyz"] = dims
        rep["readme_W_H_mm"] = list(README_WH)
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
