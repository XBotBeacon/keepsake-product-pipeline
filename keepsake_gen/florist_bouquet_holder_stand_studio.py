"""Studio renders for kit_florist_bouquet_holder_stand.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python florist_bouquet_holder_stand_studio.py -- --mode midcheck|main
        [--samples N] [--azel AZ,EL] [--no-flowers]

Same approach as the scratchpad render_targets.py: studio_render.py's look is exec'd in memory, the model is
loaded from its .blend and never re-saved. Adds display-prop bouquets (NOT included in the kit) in three of
the five holes, as in the concept. Writes into 09_Ideabook/image_queue/out/blender/<slug>/:
  midcheck.png                       (--mode midcheck)
  main.png, main_sq.png, measure.json (--mode main)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

SLUG = "florist-bouquet-holder-stand"
KG = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    r"C:\Users\you\OneDrive\Desktop\Keepsake Brand\08_Tools\keepsake_gen"
ROOT = os.path.abspath(os.path.join(KG, "..", ".."))
OUT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand\09_Ideabook\image_queue\out\blender\florist-bouquet-holder-stand"
assert os.path.isabs(OUT)
_KROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
STUDIO = os.path.join(KG, "studio_render.py")
MM = 0.001
README_WH = (500.0, 102.0)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, FLOWERS = "midcheck", 96, (-18.0, 10.0), False
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--flowers":
        FLOWERS = True; i += 1; continue
    i += 1

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_fbhs", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
# kit grade (reviewer 12-24): paler creamy birch, walnut a touch less orange, browner engraving char
ns["BIRCH"].update(light=(0.80, 0.67, 0.49), dark=(0.66, 0.52, 0.34), figure_k=0.16)
ns["WALNUT"].update(light=(0.128, 0.070, 0.042), dark=(0.030, 0.016, 0.010))
ns["ENGRAVE_ON_WALNUT"] = (0.016, 0.0075, 0.0035)   # darker burn, as the concept


# ------------------------------------------------------------------ display-prop bouquets (not included)
def pmat(name, col, rough=0.6, sss=0.0, sheen=0.0, var=0.18):
    """Soft botanical surface: matte, sheen, a little subsurface, and per-instance colour variation."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    rgb = nt.nodes.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = (*col, 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 1.0 - var
    mr.inputs["To Max"].default_value = 1.0 + var
    nt.links.new(oi.outputs["Random"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], hsv.inputs["Value"])
    nt.links.new(rgb.outputs[0], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = max(rough, 0.72)
    b.inputs["Specular IOR Level"].default_value = 0.25
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = max(sss, 0.15)
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.002
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = max(sheen, 0.5)
        b.inputs["Sheen Roughness"].default_value = 0.5
    m.diffuse_color = (*col, 1)
    return m


def twine_wrap(x, y, z0, turns, r, mat):
    """Jute twine: a helix of 1.8 mm fibrous cord around the stems."""
    cu = bpy.data.curves.new("prop_twine", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.9 * MM
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    n = int(turns * 24)
    sp.points.add(n - 1)
    for k in range(n):
        a = k / 24 * 2 * math.pi
        sp.points[k].co = (x + math.cos(a) * r, y + math.sin(a) * r, z0 + k / 24 * 2.0 * MM, 1)
    o = bpy.data.objects.new("prop_twine", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    PROPS.append(o)
    return o


def twine_mat():
    m = bpy.data.materials.get("prop_twine_jute")
    if m:
        return m
    m = bpy.data.materials.new("prop_twine_jute")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 900.0
    wv.inputs["Distortion"].default_value = 6.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2500.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.21, 0.11, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.49, 0.30, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.0004
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], mx.inputs[0])
    nt.links.new(nz.outputs["Fac"], mx.inputs[1])
    nt.links.new(mx.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.8
    m.diffuse_color = (0.5, 0.38, 0.22, 1)
    return m


_proto = {}


def proto(kind):
    """Shared meshes (instanced by linked duplicates) so the prop stays light."""
    if kind in _proto:
        return _proto[kind]
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1.0)
    elif kind == "sphere_hi":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.0, depth=1.0)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=32, minor_segments=6)
    o = bpy.context.active_object
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = True
    _proto[kind] = me
    return me


PROPS = []


def inst(kind, mat, loc, scale, rot=(0, 0, 0), name="prop"):
    me = proto(kind)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    o.scale = scale
    o.rotation_euler = rot
    # per-object material (object-linked slot) so instances of one mesh can differ in colour
    if not me.materials:
        me.materials.append(mat)
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = mat
    o["prop"] = True
    PROPS.append(o)
    return o


def stem(p0, p1, r, mat):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = inst("cyl", mat, (p0 + p1) / 2, (r, r, d.length))
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def leaf(at, size, mat, rng):
    rot = (rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0, 6.28))
    return inst("sphere", mat, at, (size, size * 0.62, size * 0.08), rot)


def cluster(center, radius, n, r_ball, mat, rng, flat=0.7):
    for _ in range(n):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * flat))
        v = v.normalized() * radius * rng.uniform(0.35, 1.0)
        inst("sphere", mat, Vector(center) + v, (r_ball,) * 3)


def dahlia(center, R, mat, mat_c, rng):
    c = Vector(center)
    for ring, (rr, tilt, n) in enumerate(((1.0, 1.25, 22), (0.78, 0.95, 18), (0.55, 0.6, 14), (0.32, 0.3, 10))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring) / n
            pl = R * 0.42
            pos = c + Vector((math.cos(a) * R * rr * 0.6, math.sin(a) * R * rr * 0.6, R * 0.18 * (1 - rr)))
            o = inst("sphere", mat, pos, (pl, pl * 0.42, pl * 0.12))
            o.rotation_euler = (0, tilt, a)
            o.rotation_mode = "ZYX"
            o.rotation_euler = (tilt * 0.9, 0, a + math.pi / 2)
    inst("sphere", mat_c, c + Vector((0, 0, R * 0.2)), (R * 0.2, R * 0.2, R * 0.12))


def along(p0, p1, t):
    return Vector(p0).lerp(Vector(p1), t)


def bouquet(x, y, z_top, base_z, style, seed):
    """One hand-tied posy: stems from the hidden shelf up through the hole, a twine tie, and flower heads that
    each sit on the end of their own stem (nothing floats)."""
    rng = random.Random(seed)
    green = pmat("prop_stem_green", (0.10, 0.20, 0.05), 0.5)
    euc = pmat("prop_eucalyptus", (0.24, 0.34, 0.27), 0.55, sheen=0.4)
    twine = pmat("prop_twine", (0.50, 0.38, 0.22), 0.9)
    tie_z = z_top + 32 * MM
    heads = []                                         # (end point, kind)

    def head_pt(rad, h0, h1, back=0.0):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0.2, 1.0) * rad * MM
        return Vector((x + math.cos(a) * r, y + math.sin(a) * r * 0.7 + back * MM, z_top + rng.uniform(h0, h1) * MM))

    def add_stem(end, r=1.2):
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(1, 8) * MM
        p0 = Vector((x + math.cos(a) * rr * 0.7, y + math.sin(a) * rr * 0.7, base_z))
        pt = Vector((x + math.cos(a) * rr, y + math.sin(a) * rr, tie_z))
        stem(p0, pt, r * MM, green)
        stem(pt, end, r * 0.9 * MM, green)
        return pt

    def eucalyptus_stem(end):
        pt = add_stem(end, 1.0)
        for t in (0.35, 0.5, 0.62, 0.74, 0.86, 0.97):
            c = along(pt, end, t)
            for sgn in (-1, 1):
                off = Vector((sgn * rng.uniform(5, 8) * MM, rng.uniform(-4, 4) * MM, rng.uniform(-2, 2) * MM))
                leaf(c + off, rng.uniform(9, 12) * MM, euc, rng)

    def spray(end, n, r, mat, length=22.0):
        pt = add_stem(end, 0.8)
        d = (end - pt).normalized()
        for k in range(n):
            q = end - d * (k / max(1, n - 1)) * length * MM
            side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * rng.uniform(0, 3.5) * MM
            if side.length > 0.5 * MM:
                stem(q, q + side, 0.4 * MM, green)
            inst("sphere", mat, q + side, (r * MM,) * 3)

    def dome(end, R, n, r_ball, mat, flat=0.55, stem_r=1.6):
        add_stem(end, stem_r)
        for _ in range(n):
            th = rng.uniform(0, 6.28)
            ph = math.acos(rng.uniform(0.15, 1.0))
            v = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph) * flat))
            q = end + v * R
            o = inst("sphere", mat, q, (r_ball * MM, r_ball * MM, r_ball * 0.55 * MM))
            o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()

    for k in range(7):
        eucalyptus_stem(head_pt(55, 60, 125))
    twine_wrap(x, y, tie_z - 7 * MM, 6.5, 10.8 * MM, twine_mat())
    if style == "white":            # hydrangea + pink sedum + waxflower sprays
        cream = pmat("prop_hydrangea", (0.80, 0.84, 0.62), 0.5, sss=0.2)
        pink = pmat("prop_pink_cluster", (0.62, 0.36, 0.42), 0.6, sss=0.2)
        wax = pmat("prop_waxflower", (0.92, 0.88, 0.84), 0.5, sss=0.2)
        dome(Vector((x - 12 * MM, y - 4 * MM, z_top + 128 * MM)), 36 * MM, 170, 5.5, cream)
        dome(Vector((x + 30 * MM, y - 18 * MM, z_top + 92 * MM)), 16 * MM, 55, 3.0, pink, flat=0.7, stem_r=1.0)
        dome(Vector((x + 14 * MM, y - 26 * MM, z_top + 70 * MM)), 13 * MM, 40, 2.8, pink, flat=0.7, stem_r=1.0)
        for k in range(8):
            spray(head_pt(60, 120, 175), 6, 2.2, wax)
    elif style == "dahlia":         # coral dahlia + pink snapdragon spires + daisies + statice
        coral = pmat("prop_dahlia", (0.80, 0.24, 0.18), 0.55, sss=0.25)
        dc = Vector((x - 4 * MM, y - 14 * MM, z_top + 108 * MM))
        add_stem(dc, 1.8)
        dahlia(dc, 40 * MM, coral, pmat("prop_dahlia_c", (0.62, 0.14, 0.09)), rng)
        snap = pmat("prop_snapdragon", (0.92, 0.58, 0.55), 0.55, sss=0.2)
        for dx in (-14, 10, 22):
            base = Vector((x + dx * MM, y + 8 * MM, z_top + 120 * MM))
            top = base + Vector((rng.uniform(-6, 6) * MM, 0, rng.uniform(55, 75) * MM))
            add_stem(top, 1.2)
            for j in range(9):
                q = along(base, top, j / 8)
                a = j * 2.2
                r = 5.5 - j * 0.35
                inst("sphere", snap, q + Vector((math.cos(a) * 3 * MM, math.sin(a) * 3 * MM, 0)),
                     (r * MM, r * MM, r * 0.85 * MM))
        white = pmat("prop_daisy", (0.90, 0.90, 0.86), 0.5)
        yel = pmat("prop_daisy_c", (0.82, 0.56, 0.08), 0.6)
        for k in range(5):
            p = head_pt(45, 60, 100) + Vector((22 * MM, -14 * MM, 0))
            add_stem(p, 0.8)
            inst("sphere", white, p, (9 * MM, 9 * MM, 1.6 * MM), (rng.uniform(-0.6, 0.2), rng.uniform(-0.5, 0.5), 0))
            inst("sphere", yel, p + Vector((0, 0, 1.2 * MM)), (3.2 * MM, 3.2 * MM, 2.2 * MM))
        lav = pmat("prop_statice", (0.45, 0.38, 0.60), 0.7)
        for k in range(6):
            spray(head_pt(55, 100, 160) + Vector((-28 * MM, 0, 0)), 7, 2.4, lav)
    else:                           # purple statice + yellow yarrow + dried grass sprays
        purple = pmat("prop_purple", (0.27, 0.15, 0.52), 0.7)
        yarrow = pmat("prop_yarrow", (0.82, 0.58, 0.06), 0.7)
        tan = pmat("prop_dried", (0.70, 0.60, 0.45), 0.8)
        for c in ((-14, -6, 132), (6, 4, 140), (-2, -14, 120)):
            dome(Vector((x + c[0] * MM, y + c[1] * MM, z_top + c[2] * MM)), 13 * MM, 45, 4.0, purple,
                 flat=0.8, stem_r=1.0)
        for c in ((24, -18, 100), (34, -6, 92)):
            dome(Vector((x + c[0] * MM, y + c[1] * MM, z_top + c[2] * MM)), 15 * MM, 70, 2.6, yarrow,
                 flat=0.3, stem_r=1.0)
        for k in range(9):
            spray(head_pt(60, 130, 185), 8, 2.0, tan, 28.0)


def main():
    root, objs = ns["load"](SLUG)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    for o in objs:
        if o.name.startswith("top_"):
            bv = o.modifiers.new("seam_bevel", "BEVEL")
            bv.width = 0.6 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    lo, hi = ns["bbox"](objs)
    ns["build_room"](lo, hi, False)
    if FLOWERS:
        z_top = hi.z
        for k, style in ((1, "white"), (2, "dahlia"), (3, "purple")):
            bouquet((k - 2) * 98.0 * MM, 0.0, z_top, z_top - 58.0 * MM + 0.5 * MM, style, 11 + k)
        blk = bpy.data.collections.get("_studio_blockers")
        if blk is not None:
            for o in PROPS:
                blk.objects.link(o)
    center = (lo + hi) / 2
    pts_prod = ns["verts"](objs)
    os.makedirs(OUT, exist_ok=True)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH), "display_props": ("bouquets and twine (NOT included)" if FLOWERS else "none: empty stand"),
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    else:
        shots = (("midcheck", (1536, 1024)),) if MODE == "midcheck" else (("main", (1536, 1024)),
                                                                            ("main_sq", (1024, 1024)))
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        frame_pts = pts_prod + ([o.matrix_world.translation for o in PROPS] if PROPS else [])
        ctr = center.copy()
        if PROPS:
            ctr.z = (lo.z + max(p.z for p in frame_pts)) / 2
        cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo, hi, az=AZEL[0], el=AZEL[1],
                                          target_w=0.82, max_h=0.86)
        # longer lens from further back (same framing): a flatter, product-photo perspective
        L = 115.0
        k = L / cam.data.lens
        cam.location = ctr + (cam.location - ctr) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, lo.y + (hi.y - lo.y) * 0.25,
                                                              center.z))).length
        cams = [cam]
        bpy.context.view_layer.update()
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "silhouette_W_over_H": round(w / h, 3),
                                "readme_W_over_H": round(README_WH[0] / README_WH[1], 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": list(AZEL)}
        sc.render.filepath = os.path.join(OUT, f"{shot}.png")
        bpy.ops.render.render(write_still=True)
        if shot == "main" and not FLOWERS:
            import shutil
            shutil.copyfile(sc.render.filepath, os.path.join(OUT, "main_empty.png"))
            rep["renders"]["main_empty"] = "same render as main (empty stand, no props)"
        print("RENDERED", shot, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "concept", SLUG, "main.png")
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE == "front" and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {})["front"] = rep["renders"]["front"]
        rep = old
    if MODE != "midcheck":
        with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
