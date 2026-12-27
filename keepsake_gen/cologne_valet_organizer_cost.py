"""Step 0 / final cost check for cologne-valet-organizer. Read-only: prints, writes nothing.
REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError); EXTRAS set at runtime only,
costing.py and RATES are never edited.
    python cologne_valet_organizer_cost.py [price]
"""
import math  # noqa: F401
import sys

import costing
import products
import kit_cologne_valet_organizer as K

price = float(sys.argv[1]) if len(sys.argv) > 1 else None
products.REGISTRY[:] = [K.cologne_valet_organizer]
costing.EXTRAS[K.SLUG] = K.EXTRAS
prows, prods = costing.build_rows()
if price:
    for p in prods:
        p.price = price
by_mat, cut = {}, 0.0
for r in prows:
    c, d = costing.part_cost(r)
    by_mat[r["material"]] = by_mat.get(r["material"], 0.0) + c
    cut += r["cut_in"] * r["qty"]
    print(f"{r['part']:12} {r['material']:9} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} cut {r['cut_in']:6.1f} in"
          f"  eng {r['engrave_sqin']:5.2f} sqin  ${c:6.2f}  (mat {d['mat']:.2f} cut {d['cut']:.2f} eng {d['eng']:.2f})")
c = costing.product_costs(prows, prods)[0]
pieces = sum(r["qty"] for r in prows)
print({k: round(v, 2) for k, v in by_mat.items()}, f"cut {cut:.1f} in, {len(prows)} parts, {pieces} pieces")
pr = c["price"]
fee = c["payment_fee"]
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
need = (c["fab_variable"] + c["extras"] + costing.PAYMENT_FEE[1]) / (1 - 0.52 - costing.PAYMENT_FEE[0])
print(f"price for 52% at batch 10: ${need:.2f}")
