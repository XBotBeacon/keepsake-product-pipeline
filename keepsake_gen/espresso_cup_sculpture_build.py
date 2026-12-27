"""Build wrapper for espresso-cup-sculpture (writes only this slug's .blend / .glb / preview / model_report).

blender -b --factory-startup --python espresso_cup_sculpture_build.py -- [--samples N]

FINISH must-do 7 (material label): the steam is costed as acrylic_opal_3 (satin opal white cast acrylic). The shared
blender_build.py has no opal entry, so its render key for this stock is "acrylic_frost" (a clear frosted glass
material). blender_build.py is shared and never edited; this wrapper exec's it in memory and, for THIS build only,
puts a material NAMED "acrylic_opal_3" (opaque satin white, light subsurface, no transmission, no emission) under
that render key. The .blend, the .glb and the studio renders then all carry the costed stock's name.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "blender_build.py")
SLUG = "espresso-cup-sculpture"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--"] + [a for a in argv if a != SLUG] + [SLUG]
ns = {"__name__": "blender_build_ecs", "__file__": SRC}
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
_orig = ns["build_materials"]


def build_materials():
    M = _orig()
    m = ns["plain"]("acrylic_opal_3", (0.94, 0.94, 0.92), rough=0.42, trans=0.0)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.97, 0.90)
    b.inputs["Subsurface Scale"].default_value = 0.0015
    M["acrylic_frost"] = m
    print("MATERIAL acrylic_frost render key -> material 'acrylic_opal_3' (this build only)", flush=True)
    return M


ns["build_materials"] = build_materials
r = ns["build_product"](SLUG)
print(f"BUILT {SLUG}: dims {r['overall_dims_mm_xyz']} mm, manifold={r['all_manifold']}", flush=True)
