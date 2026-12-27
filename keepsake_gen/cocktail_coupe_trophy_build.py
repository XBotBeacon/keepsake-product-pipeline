"""Build wrapper for cocktail-coupe-trophy (writes only this slug's .blend / .glb / preview / model_report).

blender -b --factory-startup --python cocktail_coupe_trophy_build.py -- [--samples N] [--no-render]

The ruby cocktail is costed as acrylic_ruby_3 (ruby red TRANSPARENT cast acrylic, through-tinted). The shared
blender_build.py has no ruby entry, so this kit's MATERIALS entry uses its own render key "acrylic_ruby".
blender_build.py is shared and never edited: this wrapper exec's it in memory and, for THIS build only, adds a material
NAMED "acrylic_ruby_3" (transmissive, ruby base colour, no emission) under that key. The .blend, the .glb and the studio
renders then all carry the costed stock's name. A plain blender_build.py run would raise KeyError on "acrylic_ruby":
build this slug with this wrapper.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "blender_build.py")
SLUG = "cocktail-coupe-trophy"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", SLUG)
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--"] + [a for a in argv if a != SLUG] + [SLUG]
ns = {"__name__": "blender_build_cct", "__file__": SRC}
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
assert os.path.normcase(os.path.abspath(os.path.join(ns["MODELS"], SLUG))) == os.path.normcase(os.path.abspath(OUT))
_orig = ns["build_materials"]


def build_materials():
    M = _orig()
    M["acrylic_ruby"] = ns["plain"]("acrylic_ruby_3", (0.62, 0.02, 0.05), rough=0.03, trans=1.0)
    print("MATERIAL acrylic_ruby render key -> material 'acrylic_ruby_3' (this build only)", flush=True)
    return M


ns["build_materials"] = build_materials
r = ns["build_product"](SLUG)
print(f"BUILT {SLUG}: dims {r['overall_dims_mm_xyz']} mm, manifold={r['all_manifold']}", flush=True)
