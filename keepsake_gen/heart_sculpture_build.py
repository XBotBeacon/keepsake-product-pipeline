"""Build wrapper for heart-sculpture (writes only this slug's .blend / .glb / preview / model_report).

blender -b --factory-startup --python heart_sculpture_build.py -- [--samples N]

The arteries are costed as acrylic_ruby_3 (translucent ruby cast acrylic). The shared blender_build.py has no ruby
entry, so this stock's render key is "acrylic_clear" (the kit has no clear acrylic). blender_build.py is shared and
never edited; this wrapper exec's it in memory and, for THIS build only, puts a material NAMED "acrylic_ruby_3"
(through-tinted translucent ruby, no emission) under that render key, so the .blend and the .glb carry the costed
stock's name and colour.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "blender_build.py")
SLUG = "heart-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
_OUT = os.path.join(ROOT, "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(_OUT)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_OUT}"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--"] + [a for a in argv if a != SLUG] + [SLUG]
ns = {"__name__": "blender_build_heart", "__file__": SRC}
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
_orig = ns["build_materials"]


def build_materials():
    M = _orig()
    M["acrylic_clear"] = ns["plain"]("acrylic_ruby_3", (0.62, 0.02, 0.04), rough=0.04, trans=0.92)
    print("MATERIAL acrylic_clear render key -> material 'acrylic_ruby_3' (this build only)", flush=True)
    return M


ns["build_materials"] = build_materials
r = ns["build_product"](SLUG)
print(f"BUILT {SLUG}: dims {r['overall_dims_mm_xyz']} mm, manifold={r['all_manifold']}", flush=True)
