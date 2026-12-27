"""Generate production files + 3D geometry JSON for the advanced flat-pack kits.

Each kit lives in its own module, kit_<slug_with_underscores>.py, and registers
its Product with @product (from products.py), just like the catalog products.

    python run_kits.py guitar-trophy          # one kit
    python run_kits.py                        # every kit_*.py

Then build the 3D model / GLB / preview with blender_build.py and the same slug.
"""
import glob
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import products  # noqa: E402
from export import export_product  # noqa: E402

PROD = os.path.join(ROOT, "06_Production_Files")
MODELS = os.path.join(ROOT, "05_3D_Models")


def main(only):
    before = len(products.REGISTRY)
    for path in sorted(glob.glob(os.path.join(HERE, "kit_*.py"))):
        mod = os.path.splitext(os.path.basename(path))[0]
        if only and mod[4:].replace("_", "-") not in only:
            continue
        importlib.import_module(mod)
    for fn in products.REGISTRY[before:]:
        prod = fn()
        if only and prod.slug not in only:
            continue
        t1 = time.time()
        rows, problems = export_product(prod, PROD, MODELS)
        status = "OK" if not problems else "CHECK"
        print(f"{status:5} {prod.slug:28} {len(rows):2} part files  {time.time() - t1:5.1f}s"
              + ("" if not problems else "  -> " + " | ".join(problems)))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
