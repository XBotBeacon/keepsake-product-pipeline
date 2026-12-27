"""Grade step for kit_florist_bouquet_holder_stand_b.py (Blender side only). Run after blender_build.py:
    blender -b --factory-startup --python florist_bouquet_holder_stand_b_blender.py
then `blender_build.py --glb-only florist-bouquet-holder-stand-b` re-exports the GLB from the saved .blend.

blender_build draws each bought-in vial as a solid glass cylinder. This swaps every `glass_vial*` mesh for the
real shape (38 x 56 mm, hollow, 1.2 mm wall, flat rounded bottom, flared 46 mm glass lip that rests on the top rail) with a clear
glass material named `clear_glass_vial`, and saves the .blend. Nothing else is changed; no render here (the
studio script florist_bouquet_holder_stand_b_studio.py renders previews and mains without saving).
"""
import math
import os

import bmesh
import bpy

SLUG = "florist-bouquet-holder-stand-b"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
MM = 0.001

# vial (mm), matches the kit module: body OD 38, overall 56, flared lip OD 46 (flat underside 1.65 mm below the top)
R, L, RIM_R, WALL, BOT_T, FILLET = 19.0, 56.0, 23.0, 1.2, 1.8, 4.0


def vial_profile():
    """Closed (r, z) profile, z = 0 at the vial bottom; revolved about the z axis. A thin wall that flares out into
    a rolled lip (clear glass all through, as a real rimmed tube), not a thick solid collar."""
    out = [(0.0, 0.0)]
    for k in range(7):                                    # outer bottom fillet
        a = math.radians(90 * k / 6)
        out.append((R - FILLET + FILLET * math.sin(a), FILLET - FILLET * math.cos(a)))
    # flat-bottomed lip: from r 20 (the hole edge) out to 23 its underside is flat, so it sits on the birch and the
    # birch shows through the clear glass; only the 1 mm over the hole gap looks into the vial
    out += [(R, L - 2.8), (R + 0.35, L - 1.85), (R + 1.0, L - 1.65), (RIM_R - 0.6, L - 1.65),
            (RIM_R - 0.15, L - 1.45), (RIM_R, L - 0.85), (RIM_R - 0.15, L - 0.22), (RIM_R - 0.6, L),
            (R - WALL + 0.8, L), (R - WALL + 0.2, L - 0.4), (R - WALL, L - 1.2)]
    fi = FILLET - WALL
    for k in range(7):                                    # inner bottom fillet
        a = math.radians(90 * (6 - k) / 6)
        out.append((R - WALL - fi + fi * math.sin(a), BOT_T + fi - fi * math.cos(a)))
    out.append((0.0, BOT_T))
    return out


def vial_mesh(name, segs=64):
    prof = vial_profile()
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r == 0.0:
            rings.append([bm.verts.new((0, 0, z * MM))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * s / segs) * MM,
                                        r * math.sin(2 * math.pi * s / segs) * MM, z * MM)) for s in range(segs)])
    n = len(rings)
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for s in range(segs):
            if len(a) == 1:
                bm.faces.new((a[0], b[s], b[(s + 1) % segs]))
            elif len(b) == 1:
                bm.faces.new((a[s], b[0], a[(s + 1) % segs]))
            else:
                bm.faces.new((a[s], b[s], b[(s + 1) % segs], a[(s + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def glass_mat():
    m = bpy.data.materials.get("clear_glass_vial") or bpy.data.materials.new("clear_glass_vial")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.96, 0.985, 0.975, 1)
    b.inputs["Roughness"].default_value = 0.01
    b.inputs["IOR"].default_value = 1.52
    b.inputs["Transmission Weight"].default_value = 1.0
    m.diffuse_color = (0.9, 0.95, 0.95, 0.35)
    return m


def main():
    blend = os.path.join(OUT, f"{SLUG}.blend")
    bpy.ops.wm.open_mainfile(filepath=blend)
    me = vial_mesh("glass_vial_mesh")
    me.materials.append(glass_mat())
    n = 0
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name.startswith("glass_vial"):
            old = o.data
            o.data = me
            o["component"] = True
            o["included"] = "yes: bought-in glass vial"
            if old.users == 0:
                bpy.data.meshes.remove(old)
            n += 1
    assert n == 5, f"expected 5 vials, found {n}"
    bpy.ops.wm.save_mainfile(filepath=blend, compress=True)
    print(f"GRADED {SLUG}: {n} vials swapped to hollow rimmed glass; saved {blend}", flush=True)


main()
