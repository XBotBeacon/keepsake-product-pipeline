"""Write 05_3D_Models/SPECS.md (dimensions, materials, manifold check) and a
contact sheet of every preview render."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import products  # noqa: E402
import products2  # noqa: E402,F401
from model import MATERIALS  # noqa: E402

MODELS = os.path.join(ROOT, "05_3D_Models")
CAT = {"award": "Trophies & Awards", "wedding": "Weddings", "family": "Family & Baby", "memorial": "Memorial",
       "grad": "Graduation", "pet": "Pets", "home": "Home & Family"}


def main():
    prods = [f() for f in products.REGISTRY]
    prods.sort(key=lambda p: (p.priority, p.category, p.slug))
    L = ["# 3D models - specifications", "",
         "The website catalog gives no sizes, so these are the studio's standard sizes, based on common "
         "retail sizes for each product type and matched to the product photos on the site. Every "
         "model is built from the same outlines as the laser files in `06_Production_Files`, so the "
         "render, the DXF and the finished piece agree to the millimetre.", "",
         "Overall size = laser/blank parts only (no props such as cakes, bowls or easels), as displayed.", "",
         "| Pri | Product | Category | Price | Overall W x D x H (mm) | Materials | Parts (pieces) | Watertight |",
         "|---|---|---|---|---|---|---|---|"]
    for p in prods:
        rep_path = os.path.join(MODELS, p.slug, f"{p.slug}.model_report.json")
        rep = json.load(open(rep_path)) if os.path.exists(rep_path) else {}
        dims = rep.get("overall_dims_mm_xyz", ["?"] * 3)
        mats = sorted({MATERIALS[q.material]["label"].split(" (")[0].split(",")[0] for q in p.parts})
        pieces = sum(q.qty for q in p.parts)
        ok = "yes" if rep.get("all_manifold") else "CHECK"
        L.append(f"| {p.priority} | [{p.name}]({p.slug}/{p.slug}_preview.png) | {CAT.get(p.category, p.category)} "
                 f"| ${p.price} | {' x '.join(str(d) for d in dims)} | {'; '.join(mats)} | {len(p.parts)} ({pieces}) | {ok} |")
    L += ["", "Priority 1 = trophies/awards and the top plaques (built first), 2 = next wave, 3 = rest.", "",
          "## Per-product descriptions", ""]
    for p in prods:
        L.append(f"- **{p.name}** - {p.summary}")
    L += ["", "## What is in each folder", "",
          "- `<slug>.blend`: Blender 5.2 scene (model, materials, studio lights, camera). Open and press F12 to render.",
          "- `<slug>.glb`: the product only, Y-up, metres, real scale, baked wood textures, Draco-compressed (see GLB_VALIDATION.md) - drop into a web 3D viewer, "
          "PowerPoint, Windows 3D Viewer, or `<model-viewer>` on the website.",
          "- `<slug>_preview.png`: 1600 x 1200 Cycles render.",
          "- `<slug>.model_report.json`: overall size and the manifold (watertight) check per mesh.",
          "- `<slug>.geometry.json`: the 2D outlines the model was built from (input to the Blender script).", ""]
    with open(os.path.join(MODELS, "SPECS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mi
    import matplotlib.pyplot as plt
    have = [p for p in prods if os.path.exists(os.path.join(MODELS, p.slug, f"{p.slug}_preview.png"))]
    cols = 6
    rows = (len(have) + cols - 1) // cols
    fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.2, rows * 2.6))
    for ax in axs.flat:
        ax.axis("off")
    for ax, p in zip(axs.flat, have):
        ax.imshow(mi.imread(os.path.join(MODELS, p.slug, f"{p.slug}_preview.png")))
        ax.set_title(f"{p.name}  ${p.price}", fontsize=8)
    plt.tight_layout()
    fig.savefig(os.path.join(MODELS, "ALL_PRODUCTS_contact_sheet.jpg"), dpi=120)
    print("specs for", len(prods), "products;", len(have), "renders")


if __name__ == "__main__":
    main()
