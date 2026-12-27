"""Generate production files + 3D geometry JSON for every product.

    python run_all.py                 # all products
    python run_all.py engraved-award  # just one (or several) slugs
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import products  # noqa: E402
import products2  # noqa: E402,F401  (registers the remaining products)
from export import export_product  # noqa: E402

PROD = os.path.join(ROOT, "06_Production_Files")
MODELS = os.path.join(ROOT, "05_3D_Models")


def main(only):
    all_rows, report = [], []
    t0 = time.time()
    for fn in products.REGISTRY:
        prod = fn()
        if only and prod.slug not in only:
            continue
        t1 = time.time()
        rows, problems = export_product(prod, PROD, MODELS)
        all_rows += rows
        status = "OK" if not problems else "CHECK"
        report.append((prod.slug, prod.name, len(rows), sum(r["qty_per_product"] for r in rows),
                       status, problems))
        print(f"{status:5} {prod.slug:28} {len(rows):2} part files  {time.time() - t1:5.1f}s"
              + ("" if not problems else "  -> " + " | ".join(problems)))
    if not only:
        with open(os.path.join(PROD, "ALL_PARTS.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            w.writeheader()
            w.writerows(all_rows)
        with open(os.path.join(PROD, "VALIDATION.md"), "w", encoding="utf-8") as f:
            f.write("# Production file validation\n\n")
            f.write("Every DXF was re-read and checked for: mm units, closed CUT paths, no duplicate "
                    "CUT segments, no self-intersections, no tiny features (<0.5 mm2), engraving inside "
                    "the part, and minimum material web >= 2 mm.\n\n")
            f.write("| Product | Part files | Pieces | Result | Notes |\n|---|---|---|---|---|\n")
            for slug, name, n, q, st, pr in report:
                f.write(f"| {name} (`{slug}`) | {n} | {q} | {st} | {'; '.join(pr)} |\n")
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
