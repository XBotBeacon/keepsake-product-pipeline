"""Grade step for kit_cologne_valet_organizer.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python cologne_valet_organizer_blender.py
then `blender_build.py --glb-only cologne-valet-organizer` re-exports the GLB from the saved .blend.

blender_build draws each customer's-own bottle as a plain glass box or cylinder. This swaps the six for generic,
unbranded display bottles (no logos, no labels, no trademark shapes): a thick-walled glass body with softened edges,
a coloured fill inside, a short metal collar and a plain cap (box or cylinder). They stay Components marked
"customer's own, NOT included". Materials use the prop_ prefix so studio_render's rematerial leaves them alone;
the kit's own materials keep blender_build's house names (walnut, birch, engrave_burn_*). Saves the .blend only.
"""
import os

import bmesh
import bpy
from mathutils import Vector

SLUG = "cologne-valet-organizer"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
MM = 0.001

LIQUID = {"straw": (0.93, 0.80, 0.42), "smoke": (0.16, 0.16, 0.17), "ice": (0.66, 0.80, 0.88),
          "amber": (0.80, 0.45, 0.12), "navy": (0.10, 0.22, 0.62), "clear": (0.95, 0.92, 0.80)}
FILL = {"straw": 0.78, "smoke": 0.0, "ice": 0.72, "amber": 0.80, "navy": 0.85, "clear": 0.70}
# cap: (kind, size, height, material key)
CAPS = {"gunmetal": ("cyl", 15.5, 26, "gunmetal"), "black": ("box", 27, 26, "black"),
        "chrome": ("cyl", 13.5, 24, "chrome"), "black_round": ("cyl", 12.5, 22, "black")}


def mat(name, col, rough=0.3, metal=0.0, trans=0.0, ior=1.5, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    m.diffuse_color = (*col, alpha)
    return m


def materials():
    M = {"glass": mat("prop_glass_clear", (0.97, 0.985, 0.98), rough=0.0, trans=1.0, ior=1.5, alpha=0.3),
         "smoke_glass": mat("prop_glass_smoke", (0.10, 0.10, 0.11), rough=0.03, trans=1.0, ior=1.5, alpha=0.8),
         "gunmetal": mat("prop_cap_gunmetal", (0.36, 0.35, 0.34), rough=0.38, metal=1.0),
         "black": mat("prop_cap_black", (0.012, 0.012, 0.013), rough=0.42),
         "chrome": mat("prop_cap_chrome", (0.92, 0.92, 0.93), rough=0.06, metal=1.0)}
    for k, c in LIQUID.items():
        M["liq_" + k] = mat(f"prop_liquid_{k}", c, rough=0.0, trans=1.0, ior=1.34, alpha=0.6)
    return M


def rounded_box(name, w, d, h, r, top_r=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w * MM, d * MM, h * MM)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2 * MM)), verts=bm.verts)
    vert_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
    bmesh.ops.bevel(bm, geom=vert_edges, offset=r * MM, segments=5, affect="EDGES", profile=0.5)
    flat = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7]
    bmesh.ops.bevel(bm, geom=flat, offset=(top_r or 1.2) * MM, segments=3, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def rounded_cyl(name, rad, h, bot_r=1.5, top_r=1.5, segs=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rad * MM, radius2=rad * MM, depth=h * MM)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2 * MM)), verts=bm.verts)
    rim_bot = [e for e in bm.edges if all(abs(v.co.z) < 1e-7 for v in e.verts) and
               all((v.co.x ** 2 + v.co.y ** 2) > (rad * MM * 0.9) ** 2 for v in e.verts)]
    rim_top = [e for e in bm.edges if all(abs(v.co.z - h * MM) < 1e-7 for v in e.verts) and
               all((v.co.x ** 2 + v.co.y ** 2) > (rad * MM * 0.9) ** 2 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=rim_top, offset=top_r * MM, segments=6, affect="EDGES", profile=0.5)
    rim_bot = [e for e in rim_bot if e.is_valid]
    bmesh.ops.bevel(bm, geom=rim_bot, offset=bot_r * MM, segments=3, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def add(name, me, m, loc, root, note):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o.location = loc
    o.parent = root
    o["component"] = True
    o["included"] = note
    return o


def main():
    blend = os.path.join(OUT, f"{SLUG}.blend")
    bpy.ops.wm.open_mainfile(filepath=blend)
    root = bpy.data.objects[SLUG]
    M = materials()
    olds = [o for o in root.children_recursive if o.type == "MESH" and o.name.startswith("bottle")]
    assert len(olds) == 6, f"expected 6 bottle stand-ins, found {len(olds)}"
    note = "no: customer's own bottle, display prop (not included)"
    made = 0
    for o in olds:
        nm = o.name.split(".")[0]
        assert nm.endswith("_customers_own_glass"), nm
        bits = nm[: -len("_customers_own_glass")].split("_")
        kind, liq, capk = bits[1], bits[2], "_".join(bits[3:])
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
        hi = Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
        w, d, h = [(hi[k] - lo[k]) / MM for k in range(3)]
        c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        rootinv = root.matrix_world.inverted()
        base = nm.replace("_glass", "")
        gm = M["smoke_glass"] if liq == "smoke" else M["glass"]
        if kind == "square":
            body = rounded_box(base + "_body", w, d, h, 4.0, 1.6)
            add(base + "_body", body, gm, rootinv @ c, root, note)
            if FILL[liq]:
                fh = (h - 9.0) * FILL[liq]
                lm = rounded_box(base + "_fill", w - 7, d - 7, fh, 2.5, 1.0)
                add(base + "_fill", lm, M["liq_" + liq], rootinv @ (c + Vector((0, 0, 6.5 * MM))), root, note)
        else:
            rad = w / 2
            dome = 13.0 if liq == "ice" else (6.0 if liq == "navy" else 2.2)
            body = rounded_cyl(base + "_body", rad, h, 2.0, dome)
            add(base + "_body", body, gm, rootinv @ c, root, note)
            if FILL[liq]:
                fh = (h - 9.0) * FILL[liq]
                lm = rounded_cyl(base + "_fill", rad - 3.5, fh, 1.0, 1.0)
                add(base + "_fill", lm, M["liq_" + liq], rootinv @ (c + Vector((0, 0, 6.5 * MM))), root, note)
        top = c + Vector((0, 0, h * MM))
        col = rounded_cyl(base + "_collar", 7.5, 7.0, 0.4, 0.8, 48)
        add(base + "_collar", col, M["chrome"], rootinv @ top, root, note)
        ck, cs, chh, cm = CAPS[capk]
        ctop = top + Vector((0, 0, 6.0 * MM))
        if ck == "box":
            cap = rounded_box(base + "_cap", cs, cs, chh, 2.2, 1.2)
        else:
            cap = rounded_cyl(base + "_cap", cs, chh, 0.8, 1.4, 64)
        add(base + "_cap", cap, M[cm], rootinv @ ctop, root, note)
        bpy.data.objects.remove(o, do_unlink=True)
        made += 1
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    assert made == 6
    bpy.ops.wm.save_mainfile(filepath=blend, compress=True)
    print(f"GRADED {SLUG}: {made} bottle stand-ins swapped for generic display bottles; saved {blend}", flush=True)


main()
