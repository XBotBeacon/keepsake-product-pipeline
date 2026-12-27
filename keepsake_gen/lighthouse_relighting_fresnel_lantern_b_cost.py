"""Step 0 / final cost check for lighthouse-relighting-fresnel-lantern-b. Read-only: prints, writes nothing.
REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError); EXTRAS set at runtime only.
    python lighthouse_relighting_fresnel_lantern_b_cost.py [price]
"""
import sys

import costing
import products
import kit_lighthouse_relighting_fresnel_lantern_b as K

price = float(sys.argv[1]) if len(sys.argv) > 1 else None
products.REGISTRY[:] = [K.lantern_relight_b]
costing.EXTRAS[K.SLUG] = K.EXTRAS_B
prows, prods = costing.build_rows()
if price:
    for p in prods:
        p.price = price
by_mat, cut = {}, 0.0
for r in prows:
    c, d = costing.part_cost(r)
    by_mat[r["material"]] = by_mat.get(r["material"], 0.0) + c
    cut += r["cut_in"] * r["qty"]
    print(f"{r['part']:16} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} cut {r['cut_in']:6.1f} in"
          f"  eng {r['engrave_sqin']:5.2f} sqin  ${c:6.2f}")
c = costing.product_costs(prows, prods)[0]
pieces = sum(r["qty"] for r in prows)
print({k: round(v, 2) for k, v in by_mat.items()}, f"cut {cut:.1f} in, {len(prows)} parts, {pieces} pieces")
pr = c["price"]
fee = c["payment_fee"]
# batch 3: same order model as costing.order_cost
import math  # noqa: E402
by_route, mats = {}, {}
for r in prows:
    v, _ = costing.part_cost(r)
    by_route[r["route"]] = by_route.get(r["route"], 0.0) + v
    mats.setdefault(r["route"], set()).add(r["material"])


def order(n):
    t = 0.0
    for route, v in by_route.items():
        mn = costing.ROUTE_MIN.get(route, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(route, 0.0) * (len(mats[route]) - 1)
        t += max(v * n, mn)
    return t / n


u3 = order(3) + c["extras"] + fee
print(f"price ${pr}  fab ${c['fab_variable']}  extras ${c['extras']}  fee ${fee}")
print(f"batch10 unit ${c['unit_cost_batch10']}  margin {c['margin_pct_batch10']}%")
print(f"batch3  unit ${u3:.2f}  margin {(pr - u3) / pr * 100:.1f}%")
print(f"qty1    unit ${c['unit_cost_qty1']}  margin {c['margin_pct_qty1']}%")
