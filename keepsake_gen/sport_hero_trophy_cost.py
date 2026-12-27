"""Step 0 / real costing for sport-hero-trophy with costing.py's own rates and formulas (read only).
REGISTRY is limited to this kit; EXTRAS and the blue-acrylic rate are set at runtime by the kit module.
    python sport_hero_trophy_cost.py
Prints the batch-10 and batch-3 unit cost and the lowest whole-dollar price with >= 52% margin at batch 10."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import costing  # noqa: E402
import products  # noqa: E402

n0 = len(products.REGISTRY)
import kit_sport_hero_trophy as K  # noqa: E402

products.REGISTRY[:] = products.REGISTRY[n0:]
prows, prods = costing.build_rows()
pr = prods[0]
rows = [r for r in prows if r["slug"] == pr.slug]


def unit(price, n):
    by_route, mats = {}, {}
    for r in rows:
        c, _ = costing.part_cost(r)
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    tot = 0.0
    for route, v in by_route.items():
        mn = costing.ROUTE_MIN.get(route, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(route, 0.0) * (len(mats[route]) - 1)
        tot += max(v * n, mn)
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return tot / n + costing.EXTRAS[pr.slug][0] + fee, by_route


if __name__ == "__main__":
    by_mat = {}
    for r in rows:
        c, d = costing.part_cost(r)
        m = by_mat.setdefault(r["material"], [0, 0.0, 0.0, 0.0])
        m[0] += r["qty"]; m[1] += c; m[2] += r["cut_in"] * r["qty"]; m[3] += r["engrave_sqin"] * r["qty"]
    for k, (q, c, ci, e) in sorted(by_mat.items()):
        print(f"  {k:16} pcs {q:3}  ${c:7.2f}  cut {ci:6.1f} in  eng {e:5.2f} sq in")
    print("parts", len(rows), "pieces", sum(r["qty"] for r in rows), "cut in",
          round(sum(r["cut_in"] * r["qty"] for r in rows)))
    top = sorted(rows, key=lambda r: -costing.part_cost(r)[0])[:10]
    for r in top:
        print(f"    {r['part']:18} {r['material']:16} ${costing.part_cost(r)[0]:6.2f} cut {r['cut_in']:6.1f} eng {r['engrave_sqin']}")
    price = 1
    while True:
        u, _ = unit(price, 10)
        if (price - u) / price >= 0.52:
            break
        price += 1
    for p in sorted({price, K.PRICE}):
        u10, br = unit(p, 10)
        u3, _ = unit(p, 3)
        print(f"price ${p}: batch10 unit ${u10:.2f} ({(p - u10) / p * 100:.1f}%), batch3 unit ${u3:.2f} "
              f"({(p - u3) / p * 100:.1f}%)  routes {dict((k, round(v, 2)) for k, v in br.items())}")
    print("LOWEST PRICE AT >=52% (batch 10):", price)
