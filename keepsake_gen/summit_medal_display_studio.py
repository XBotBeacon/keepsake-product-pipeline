"""Studio renders for kit_summit_medal_display.py (render only: never saves a .blend or GLB).

blender -b --factory-startup --python summit_medal_display_studio.py -- --mode midcheck|main|front|preview|test
        [--samples N] [--azel AZ,EL] [--empty] [--border x0,y0,x1,y1 (test mode)]

Same approach as the scratchpad render_targets.py and our_place_diorama_studio.py: studio_render.py's look is exec'd in
memory, the model is loaded from its .blend and never re-saved.

Lighting is physical: the studio's shadow-linking (light linking) is cleared, every light is visible to every ray
type, the window-frame occluder is removed, and the world is a plain warm-neutral colour. The key is a big warm
window-sized area light from the left; a soft overhead area adds the ceiling bounce. There is no bounce card, and
every area-light corner is asserted outside every camera frame.

DISPLAY PROPS (the buyer's own, NOT in the kit or the BOM; hidden with --empty): four generic race medals (gold,
silver, bronze; a raised rim, a laurel-free plain field with a star and a mountain relief: no text, no race names or
logos) on satin ribbons draped over the arms' saddles. They are built here in memory from the kit's MEDALS table.
Writes into 09_Ideabook/image_queue/out/blender/<slug>/ (midcheck.png is never overwritten):
  midcheck.png (--mode midcheck), main.png + main_sq.png + measure.json (--mode main), front.png (--mode front)
and 05_3D_Models/<slug>/<slug>_preview.png (--mode preview), 05_3D_Models/<slug>/_test.png (--mode test).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

SLUG = "summit-medal-display"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
KG = os.path.join(ROOT, "08_Tools", "keepsake_gen")
OUT = os.path.join(ROOT, "09_Ideabook", "image_queue", "out", "blender", SLUG)
PREV_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (OUT, PREV_DIR):
    assert os.path.isabs(_d)
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
STUDIO = os.path.join(KG, "studio_render.py")
MM = 0.001
README_WH = (429.9, 287.7)     # model bbox W x H (cut parts)
CONCEPT = "no concept image (new anchor-class product, REBUILD_PLAN.md section 12); compare with " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_truck-championship-sculpture.png") + " ; " + \
    os.path.join(ROOT, "09_Ideabook", "anchors", "ANCHOR_5_fishing-trophy-bass.png")



class _Tables:
    """The kit's medal / arm tables, read from the kit module by the system Python (Blender's has no shapely).
    Read only: the subprocess prints JSON and writes nothing."""

    def __init__(self):
        import subprocess
        code = ("import sys, json; sys.path.insert(0, r'%s'); import kit_summit_medal_display as K; "
                "print('JSON' + json.dumps(dict(Y_H=K.Y_H, Y_A=K.Y_A, tW6=K.tW6, Z_TOP=K.Z_TOP, SADDLE_D=K.SADDLE_D, "
                "KEEP_TOP=K.KEEP_TOP, KEEP_H=K.KEEP_H, KEEP_W=K.KEEP_W, RIBBON_W=K.RIBBON_W, MEDALS=K.MEDALS, "
                "SAD={str(m[0]): [K.saddle_floor(m[0]), min(K.arm_soffit(m[0] + d) for d in (-16, -8, 0, 8, 16))] "
                "for m in K.MEDALS})))" % KG)
        out = subprocess.run(["python", "-c", code], capture_output=True, text=True, cwd=KG).stdout
        d = json.loads([ln for ln in out.splitlines() if ln.startswith("JSON")][0][4:])
        self.__dict__.update(d)

    def sad(self, u):
        return self.SAD[str(u)]


K = _Tables()

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE, SAMPLES, AZEL, EMPTY, BORDER = "main", 160, None, False, None
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--mode":
        MODE = argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(argv[i + 1]); i += 2; continue
    if a == "--azel":
        AZEL = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    if a == "--empty":
        EMPTY = True; i += 1; continue
    if a == "--border":
        BORDER = tuple(float(v) for v in argv[i + 1].split(",")); i += 2; continue
    i += 1
if AZEL is None:
    AZEL = (-3.0, 6.0) if MODE == "front" else (-22.0, 13.0)

src = open(STUDIO, encoding="utf-8").read().rstrip()
assert src.endswith("main()")
src = src[: -len("main()")]
ns = {"__name__": "studio_render_smd", "__file__": STUDIO}
_saved = sys.argv
sys.argv = ["blender", "--", "--out", OUT, "--samples", str(SAMPLES)]
exec(compile(src, STUDIO, "exec"), ns)
sys.argv = _saved
ns["BIRCH"].update(light=(0.80, 0.66, 0.47), dark=(0.66, 0.51, 0.33), figure_k=0.18)
ns["WALNUT"].update(light=(0.150, 0.080, 0.046), dark=(0.040, 0.020, 0.012))
ns["ENGRAVE_ON_WALNUT"] = (0.014, 0.0065, 0.0030)
ns["CHAR_BIRCH"] = (0.36, 0.23, 0.12)


def make_physical():
    """Undo the studio's non-physical tricks: light linking, ray-visibility-limited lights, the window occluder;
    warm-neutral uniform world."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            try:
                o.light_linking.blocker_collection = None
                o.light_linking.receiver_collection = None
            except Exception:
                pass
            for attr in ("visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter"):
                if hasattr(o, attr):
                    setattr(o, attr, True)
    blk = bpy.data.collections.get("_studio_blockers")
    if blk is not None:
        bpy.data.collections.remove(blk)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("_window"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("smd_world")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.86, 0.80, 0.71, 1)
    bg.inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = w
    sc = bpy.context.scene
    sc.cycles.max_bounces = 16


def key_light(lo, hi):
    """Warm window light from the left, raking across the front; plus a soft overhead (ceiling bounce)."""
    ctr = (lo + hi) / 2
    span = (hi - lo).length
    for o in list(bpy.context.scene.objects):
        if o.name == "_key_window":
            o.data.energy *= 0.55
    L = bpy.data.lights.new("_key_left_window", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = span * 0.9, span * 1.2
    L.color = (1.0, 0.88, 0.72)
    loc = ctr + Vector((-1.0, -0.35, 0.55)).normalized() * span * 2.2
    L.energy = 4.6 * (span * 2.2) ** 2
    o = bpy.data.objects.new("_key_left_window", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (ctr - loc).to_track_quat("-Z", "Y").to_euler()
    S = bpy.data.lights.new("_overhead_soft", "AREA")
    S.shape = "RECTANGLE"
    S.size, S.size_y = span * 1.6, span * 0.8
    S.color = (1.0, 0.95, 0.88)
    sloc = ctr + Vector((0.0, 0.10, 1.0)).normalized() * span * 1.8
    S.energy = 1.4 * (span * 1.8) ** 2
    so = bpy.data.objects.new("_overhead_soft", S)
    bpy.context.scene.collection.objects.link(so)
    so.location = sloc
    so.rotation_euler = (ctr - sloc).to_track_quat("-Z", "Y").to_euler()


def pmat(name, col, rough, metal=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    m.diffuse_color = (*col, 1)
    return m


def kit_mats(objs):
    """Satin opal white snowcap (white subsurface, satin) and polished brass flag poles: this kit's parts only."""
    op = bpy.data.materials.new("studio_acrylic_opal")
    op.use_nodes = True
    b = op.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.93, 0.93, 0.91, 1)
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 0.95)
    b.inputs["Subsurface Scale"].default_value = 2.5 * MM
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Roughness"].default_value = 0.45
    op.diffuse_color = (0.93, 0.93, 0.91, 1)
    br = pmat("studio_brass_polished", (0.86, 0.64, 0.28), 0.2, 1.0)
    n = {"opal": 0, "brass": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for s in o.material_slots:
            if not s.material or "engrave" in s.material.name.lower():
                continue
            if m == "acrylic_opal_3":
                s.material = op
                n["opal"] += 1
            elif o.get("component") and o.name.startswith("flag_pole"):
                s.material = br
                n["brass"] += 1
    print("KIT MATS", n, flush=True)


# ------------------------------------------------------------------ display props: the buyer's medals
MEDAL_COL = {"gold": (0.88, 0.66, 0.26), "silver": (0.80, 0.80, 0.78), "bronze": (0.62, 0.36, 0.20)}
RIBBON_COL = [(0.10, 0.17, 0.36), (0.58, 0.10, 0.10), (0.06, 0.36, 0.38), (0.74, 0.36, 0.08)]


def mesh_obj(name, bm, mat, root_z):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location.z += root_z
    o["display_prop"] = True
    return o


def disc_y(bm, cx, cy, cz, r, y0, y1, segs=64):
    """A cylinder with its axis along world Y, from y0 to y1 (m)."""
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=abs(y1 - y0))
    vs = ret["verts"]
    bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
    bmesh.ops.translate(bm, verts=vs, vec=Vector((cx, (y0 + y1) / 2, cz)))
    return vs


def prism_y(bm, poly_pts, y0, y1):
    """Extrude a 2D (x, z) polygon (m) along Y from y0 to y1."""
    top = [bm.verts.new((x, y0, z)) for x, z in poly_pts]
    bot = [bm.verts.new((x, y1, z)) for x, z in poly_pts]
    try:
        bm.faces.new(top)
        bm.faces.new(bot[::-1])
    except ValueError:
        pass
    n = len(poly_pts)
    for k in range(n):
        bm.faces.new((top[k], top[(k + 1) % n], bot[(k + 1) % n], bot[k]))


def strip(bm, quad, th):
    """A thin flat strip through 4 corner points (m), thickened th along its normal."""
    a, b, c, d = (Vector(p) for p in quad)
    nrm = (b - a).cross(d - a).normalized() * th / 2
    vs = [bm.verts.new(p + s * nrm) for s in (-1, 1) for p in (a, b, c, d)]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    for idx in f:
        bm.faces.new([vs[k] for k in idx])


def add_medals(root_z):
    objs = []
    yc = K.Y_A * MM                     # medals hang in the ARMS plane (behind the massif)
    yf, yb = (K.Y_A - K.tW6 / 2) * MM, (K.Y_A + K.tW6 / 2) * MM
    for k, (u, dia, hc, kind) in enumerate(K.MEDALS):
        x, zc, r = u * MM, (K.Z_TOP + hc) * MM, dia / 2 * MM
        th = 3.6 * MM
        metal = pmat(f"prop_medal_{kind}_{k}", MEDAL_COL[kind], 0.28, 1.0)
        bm = bmesh.new()
        disc_y(bm, x, yc, zc, r, yc - th / 2, yc + th / 2)
        disc_y(bm, x, yc, zc, r * 0.97, yc - th / 2 - 0.9 * MM, yc - th / 2 + 0.1 * MM)         # raised rim
        objs.append(mesh_obj(f"prop_medal_{k}", bm, metal, root_z))
        # sunk field + reliefs (a mountain and a star), generic, no text
        bm = bmesh.new()
        disc_y(bm, x, yc, zc, r * 0.82, yc - th / 2 - 0.95 * MM, yc - th / 2 - 0.3 * MM)
        objs.append(mesh_obj(f"prop_medal_field_{k}", bm, pmat(f"prop_field_{k}", tuple(c * 0.82 for c in MEDAL_COL[kind]),
                                                                0.45, 1.0), root_z))
        bm = bmesh.new()
        mt = [(-0.55, -0.35), (-0.18, 0.22), (-0.05, 0.08), (0.12, 0.34), (0.55, -0.35)]
        prism_y(bm, [(x + px * r, zc + pz * r) for px, pz in mt], yc - th / 2 - 1.9 * MM, yc - th / 2 - 0.9 * MM)
        st = []
        for j in range(10):
            a = math.pi / 2 + j * math.pi / 5
            rr = (0.17 if j % 2 == 0 else 0.07) * r
            st.append((x + 0.0 * r + rr * math.cos(a), zc + 0.55 * r + rr * math.sin(a)))
        prism_y(bm, st, yc - th / 2 - 1.9 * MM, yc - th / 2 - 0.9 * MM)
        objs.append(mesh_obj(f"prop_medal_relief_{k}", bm, metal, root_z))
        # top bail: a short bar the ribbon passes through
        bm = bmesh.new()
        ring_z = zc + r + 2.5 * MM
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=1.6 * MM, radius2=1.6 * MM, depth=14 * MM)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "Y"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((x, yc, ring_z)))
        disc_y(bm, x, yc, zc + r + 0.6 * MM, 3.0 * MM, yc - 1.2 * MM, yc + 1.2 * MM, 16)
        objs.append(mesh_obj(f"prop_medal_bail_{k}", bm, metal, root_z))
        # ribbon (32 mm satin): over the level saddle floor, down both faces of the arm; the surplus is folded and
        # fed through the keeper slot under the saddle, its swallowtail end hanging over the front strand; below the
        # arm the two strands fall to the bail with a soft twist (never a tidy short V).
        rib = pmat(f"prop_ribbon_{k}", RIBBON_COL[k % len(RIBBON_COL)], 0.55, 0.0, sheen=0.4)
        fl, sof = K.sad(u)
        zs = (K.Z_TOP + fl) * MM
        za = (K.Z_TOP + sof) * MM
        zk0 = (K.Z_TOP + fl - K.KEEP_TOP - K.KEEP_H) * MM
        hw = K.RIBBON_W / 2 * MM
        bm = bmesh.new()
        gap = 0.35 * MM
        T = 0.45 * MM
        strip(bm, [(x - hw, yf - gap, zs + 0.3 * MM), (x + hw, yf - gap, zs + 0.3 * MM),
                   (x + hw, yb + gap, zs + 0.3 * MM), (x - hw, yb + gap, zs + 0.3 * MM)], T)
        for yy in (yf - gap, yb + gap):
            strip(bm, [(x - hw, yy, zs + 0.3 * MM), (x + hw, yy, zs + 0.3 * MM), (x + hw, yy, za),
                       (x - hw, yy, za)], T)
        # the folded surplus: out of the keeper slot on the front face, a doubled band hanging over the strand,
        # ending in a swallowtail a little below the arm
        yk = yf - gap - 0.9 * MM
        sk = 1 if k % 2 else -1
        tail_bot = za - 22 * MM
        strip(bm, [(x - hw * 0.94, yk, zk0 + 1.0 * MM), (x + hw * 0.94, yk, zk0 + 1.0 * MM),
                   (x + hw * 0.94 + sk * 3 * MM, yk - 1.2 * MM, tail_bot + 6 * MM),
                   (x - hw * 0.94 + sk * 3 * MM, yk - 1.2 * MM, tail_bot + 6 * MM)], T)
        xC, z6, yt = x + sk * 3 * MM, tail_bot + 6 * MM, yk - 1.3 * MM
        xL, xR, wl = xC - hw * 0.94, xC + hw * 0.94, hw * 0.94
        strip(bm, [(xL, yt, z6), (xC, yt, z6), (xL + 0.45 * wl, yt, tail_bot), (xL, yt, tail_bot)], T)   # swallowtail
        strip(bm, [(xC, yt, z6), (xR, yt, z6), (xR, yt, tail_bot), (xR - 0.45 * wl, yt, tail_bot)], T)
        # strands from the arm to the bail: a soft twist at mid-drop
        for yy, tw_ in ((yf - gap, 1.0), (yb + gap, -1.0)):
            zm = (za + ring_z) / 2
            ym = yc + (yy - yc) * 0.55
            xm = x + tw_ * sk * 2.5 * MM
            strip(bm, [(x - hw, yy, za), (x + hw, yy, za), (xm + hw * 0.62, ym, zm), (xm - hw * 0.62, ym, zm)], T)
            strip(bm, [(xm - hw * 0.62, ym, zm), (xm + hw * 0.62, ym, zm), (x + 6.5 * MM, yc + (yy - yc) * 0.2, ring_z),
                       (x - 6.5 * MM, yc + (yy - yc) * 0.2, ring_z)], T)
        objs.append(mesh_obj(f"prop_ribbon_{k}", bm, rib, root_z))
    return objs



def fix_boolean_material_leaks(objs):
    """blender_build's engraving boolean (material TRANSFER) can hand the engrave material to un-recessed faces of the
    sheet's top surface (seen as a flat dark wedge on the deck). Engraving is a recess, so any face lying ON the
    sheet's top or bottom plane gets the sheet's own material back. Geometry is untouched."""
    fixed = 0
    for o in objs:
        if o.get("component") or len(o.material_slots) < 2:
            continue
        me = o.data
        zs = [v.co.z for v in me.vertices]
        zt, zb = max(zs), min(zs)
        eng = {k for k, sl in enumerate(o.material_slots) if sl.material and "engrave" in sl.material.name.lower()}
        base = next((k for k, sl in enumerate(o.material_slots) if k not in eng), 0)
        for f in me.polygons:
            if f.material_index in eng and abs(f.normal.z) > 0.99:
                fz = [me.vertices[v].co.z for v in f.vertices]
                if all(abs(z - zt) < 2e-6 for z in fz) or all(abs(z - zb) < 2e-6 for z in fz):
                    f.material_index = base
                    fixed += 1
    print("BOOLEAN MATERIAL LEAKS FIXED", fixed, flush=True)


def main():
    root, objs = ns["load"](SLUG)
    fix_boolean_material_leaks(objs)
    ns["setup_render"]()
    notes = ns["rematerial"](objs)
    kit_mats(objs)
    for o in objs:
        # no edge bevel on the text-engraved sheets: on the boolean-cut glyph mesh the bevel modifier threw a stray
        # dark wedge across the deck text (a render artefact, not geometry)
        if not o.get("component") and not (o.name == "deck" or o.name.startswith("flag_")):
            bv = o.modifiers.new("edge_soft", "BEVEL")
            bv.width = 0.35 * MM
            bv.segments = 2
            bv.limit_method = "ANGLE"
    parts = [o for o in objs if not o.get("component")]
    props = [] if EMPTY else add_medals(root.location.z)
    lo, hi = ns["bbox"](parts)
    lo2, hi2 = ns["bbox"](parts + props + [o for o in objs if o.get("component")])
    ns["build_room"](lo2, hi2, False)
    make_physical()
    key_light(lo2, hi2)
    bpy.context.view_layer.update()
    center = (lo + hi) / 2
    pts_prod = ns["verts"](parts)
    frame_pts = ns["verts"](parts + props)
    ctr = (lo2 + hi2) / 2
    os.makedirs(OUT, exist_ok=True)
    rep = {"slug": SLUG, "model_bbox_mm_xyz": [round((hi[k] - lo[k]) / MM, 1) for k in range(3)],
           "model_bbox_with_props_mm_xyz": [round((hi2[k] - lo2[k]) / MM, 1) for k in range(3)],
           "readme_W_H_mm": list(README_WH),
           "display_props": "four medals on ribbons (the buyer's own; not in parts.csv or the BOM)",
           "lighting": "physical: no light linking, all lights visible to all rays, no hidden occluder, no bounce "
                       "card, uniform warm world; every area-light corner checked outside every camera frame; no "
                       "emitters in the model",
           "renders": {}}
    if MODE == "front":
        shots = (("front", (1536, 1024)),)
    elif MODE.startswith("midcheck"):
        shots = ((MODE, (1536, 1024)),)
        assert not os.path.exists(os.path.join(OUT, MODE + ".png")), f"{MODE}.png exists: never overwrite it"
    elif MODE == "preview":
        shots = (("preview", (1600, 1200)),)
    elif MODE == "test":
        shots = (("test", (1536, 1024)),)
    elif EMPTY:
        shots = (("main_empty", (1536, 1024)),)
    else:
        shots = (("main", (1536, 1024)), ("main_sq", (1024, 1024)))
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cams = []
    for shot, res in shots:
        ns["RES"] = res
        sc.render.resolution_x, sc.render.resolution_y = res
        for c in cams:
            bpy.data.objects.remove(c, do_unlink=True)
        tw = 0.80 if shot == "front" else (0.76 if res[0] > res[1] else 0.86)
        cam, wf, hf, dist = ns["camera"](ctr, frame_pts, lo2, hi2, az=AZEL[0], el=AZEL[1], target_w=tw, max_h=0.88)
        L = 100.0
        k = L / cam.data.lens
        cam.location = ctr + (cam.location - ctr) * k
        cam.data.lens = L
        dist *= k
        cam.data.dof.focus_distance = (cam.location - Vector((center.x, K.Y_H * MM, center.z))).length
        cam.data.dof.aperture_fstop = 5.6
        cams = [cam]
        bpy.context.view_layer.update()
        xs, ys = [], []
        for p in pts_prod:
            q = world_to_camera_view(sc, cam, p)
            xs.append(q.x * res[0]); ys.append((1 - q.y) * res[1])
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        rep["renders"][shot] = {"res": list(res), "cut_parts_px_W_H": [round(w, 1), round(h, 1)],
                                "cut_parts_fraction_of_width": round(w / res[0], 3),
                                "silhouette_W_over_H": round(w / h, 3),
                                "readme_W_over_H": round(README_WH[0] / README_WH[1], 3),
                                "ratio_to_readme": round((w / h) / (README_WH[0] / README_WH[1]), 3),
                                "cam_mm": round(dist / MM), "az_el": list(AZEL), "lens_mm": L}
        if shot == "preview":
            path = os.path.join(PREV_DIR, f"{SLUG}_preview.png")
        elif shot == "test":
            path = os.path.join(PREV_DIR, "_test.png")
            if BORDER:
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                (sc.render.border_min_x, sc.render.border_min_y,
                 sc.render.border_max_x, sc.render.border_max_y) = BORDER
        else:
            path = os.path.join(OUT, f"{shot}.png")
        assert os.path.normcase(os.path.abspath(path)).startswith(_KROOT + os.sep)
        for lo_ in [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "AREA"]:
            # physical lighting rule: no light panel (or bounce card) may sit inside any camera frame
            hs = [lo_.matrix_world @ Vector((a * lo_.data.size / 2, b * (lo_.data.size_y if lo_.data.shape in
                  ("RECTANGLE", "ELLIPSE") else lo_.data.size) / 2, 0)) for a in (-1, 1) for b in (-1, 1)]
            for p in hs + [lo_.matrix_world.translation]:
                q = world_to_camera_view(sc, cam, p)
                inside = q.z > 0 and -0.05 <= q.x <= 1.05 and -0.05 <= q.y <= 1.05
                assert not inside, f"LIGHT PANEL IN FRAME: {lo_.name} ({shot})"
        assert not [o for o in sc.objects if o.type == "MESH" and o.name.startswith(("_card", "_bounce"))]
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, path, json.dumps(rep["renders"][shot]), flush=True)
    rep["concept"] = CONCEPT
    rep["materials"] = notes
    mpath = os.path.join(OUT, "measure.json")
    if MODE == "front" and os.path.exists(mpath):
        old = json.load(open(mpath, encoding="utf-8"))
        old.setdefault("renders", {})["front"] = rep["renders"]["front"]
        rep = old
    if MODE in ("main", "front") and not EMPTY:
        with open(mpath, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    print("MEASURE", json.dumps(rep["renders"]), flush=True)


main()
# nothing is saved: no save_mainfile / export anywhere in this script
