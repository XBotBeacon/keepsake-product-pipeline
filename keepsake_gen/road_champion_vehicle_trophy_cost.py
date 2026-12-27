"""Step 0 / final cost for road-champion-vehicle-trophy (prints only; writes nothing).

python road_champion_vehicle_trophy_cost.py

costing.py is run on THIS kit only (products.REGISTRY limited to it; a full build_rows() trips on an unrelated
KeyError). EXTRAS and the new material rates go in at runtime from the kit module; costing.py is not edited.
Price rule: the lowest whole dollar with >= 52% margin at batch 10 (checked on costing.py's product_costs AND on the
truck anchor's packet sheet with text billed at 3x the naive box, the stricter of the two). Batch 3 is reported too.
"""
import math
import os
import sys
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import costing  # noqa: E402
import products  # noqa: E402

before = len(products.REGISTRY)
import kit_road_champion_vehicle_trophy as K  # noqa: E402

mine = [fn for fn in products.REGISTRY[before:]]
assert len(mine) == 1
products.REGISTRY[:] = mine
costing.EXTRAS[K.SLUG] = K.EXTRAS


def costing_py(price):
    K.PRICE = price
    prows, prods = costing.build_rows()
    for p in prods:
        p.price = price
    pc = costing.product_costs(prows, prods)[0]
    # batch 3: same order maths as product_costs, n = 3
    by_route, mats = {}, {}
    for r in prows:
        c, _ = costing.part_cost(r)
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    n = 3
    tot = sum(max(v * n, costing.ROUTE_MIN.get(rt, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(rt, 0.0) *
                  (len(mats[rt]) - 1)) for rt, v in by_route.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u3 = tot + K.EXTRAS_COST + fee
    return pc, u3, by_route


def sheet(price, batch):
    parts, comps, info = K.build()
    cs = K.cost_sheet(parts, price=price, batch=batch, text_geoms=info["text"])
    return cs


def main():
    pc, u3, routes = costing_py(K.PRICE)
    print(f"costing.py @ ${K.PRICE}: fab_variable ${pc['fab_variable']}  routes {pc['routes']} "
          f"{ {k: round(v, 2) for k, v in routes.items()} }")
    print(f"  batch10 unit ${pc['unit_cost_batch10']} margin {pc['margin_pct_batch10']}% | batch 3 unit ${u3:.2f} "
          f"margin {(K.PRICE - u3) / K.PRICE * 100:.1f}% | qty1 ${pc['unit_cost_qty1']} {pc['margin_pct_qty1']}%")
    cs = sheet(K.PRICE, 10)
    print(f"truck sheet @ ${K.PRICE}: fab(no text) ${cs['fab_no_text']:.2f}, naive text {cs['naive_text_sqin']:.2f} sq in, "
          f"cut {cs['cut_in']:.0f} in")
    for k in ("2.5_b10", "3.0_b10", "2.5_b3", "3.0_b3"):
        print(f"  {k}: unit ${cs['unit_' + k]:.2f}  margin {cs['margin_' + k]:.1f}%")
    # lowest whole-dollar price at >= 52% at batch 10, on the stricter method
    best = None
    for p in range(300, 800):
        pc_p, _, _ = costing_py(p)
        cs_p = sheet(p, 10) if pc_p["margin_pct_batch10"] >= 52.0 else None
        if cs_p and cs_p["margin_3.0_b10"] >= 52.0:
            best = (p, pc_p, cs_p)
            break
    p, pc_p, cs_p = best
    _, u3p, _ = costing_py(p)
    print(f"PRICE ${p}: costing.py batch10 ${pc_p['unit_cost_batch10']} ({pc_p['margin_pct_batch10']}%), batch3 "
          f"${u3p:.2f} ({(p - u3p) / p * 100:.1f}%); truck sheet 3x batch10 ${cs_p['unit_3.0_b10']:.2f} "
          f"({cs_p['margin_3.0_b10']:.1f}%), 3x batch3 ${cs_p['unit_3.0_b3']:.2f} ({cs_p['margin_3.0_b3']:.1f}%)")


if __name__ == "__main__":
    main()
