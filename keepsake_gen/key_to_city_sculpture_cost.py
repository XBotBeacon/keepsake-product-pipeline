"""Step 0 / final cost check for key-to-city-sculpture. Read-only: prints, writes nothing.

REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError). New stock rates and EXTRAS are
set at runtime by the kit module only (ESTIMATE); costing.py and RATES are never edited.

Method (as the anchor peers: responder-badge, chapel, growth-giraffe):
  * per part costing.part_cost(): bbox x WASTE x $/sqft + cut x $/in + engraving x $1/sq in;
  * TEXT is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line) in place of its measured area;
  * order = the stricter of (A) costing.py route minimums and (B) the truck cost_sheet: max(fab x n, $50) + $15 per
    extra material; unit = order / n + extras + card fee;
  * price = the lowest whole dollar with >= 52 % margin at batch 10; batch 3 reported at that price;
  * labour line (ASSUMPTION $20/h) for information only; it does not set the price.

    python key_to_city_sculpture_cost.py [-v]
"""
import sys

import costing
import products
import kit_key_to_city_sculpture as K

ASSEMBLY_MIN = K.ASSEMBLY_MIN   # customer assembly estimate, from the kit (8 steps)
LABOUR_PER_H = 20.0        # ASSUMPTION placeholder rate

products.REGISTRY[:] = [K.key_to_city_sculpture]
prows, prods = costing.build_rows()
parts, _, info = K.build()
measured = {p: costing.engrave_sqin(g) for p, g in info["text"].items()}
DEEP_PASSES = 1                 # round 2b: a 2nd (deep) raster pass would add ~$34 to the price; the bolder weight is used instead
naive = DEEP_PASSES * sum(3.0 * len(s) * 0.62 * c * 1.35 * c for s, c, _ in K.text_lines()) / 645.16
for r in prows:
    if r["part"] in measured:
        r["engrave_sqin"] = max(0.0, r["engrave_sqin"] - measured[r["part"]]) + naive
extras = K.EXTRAS_COST


def unit(price, n):
    by_route, mats, fab = {}, {}, 0.0
    for r in prows:
        c, _ = costing.part_cost(r)
        fab += c
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    a = sum(max(v * n, costing.ROUTE_MIN.get(rt, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(rt, 0.0) *
                (len(mats[rt]) - 1)) for rt, v in by_route.items()) / n
    nm = len({r["material"] for r in prows})
    b = max(fab * n, 50.0) / n + 15.0 * (nm - 1) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(a, b) + extras + fee, fab, a, b, fee


def margin(price, n):
    u = unit(price, n)[0]
    return u, (price - u) / price * 100


price = 1
while margin(price, 10)[1] < 52.0:
    price += 1
u10, m10 = margin(price, 10)
u3, m3 = margin(price, 3)
_, fab, a10, b10, fee = unit(price, 10)
by_mat = {}
for r in prows:
    c, d = costing.part_cost(r)
    e = by_mat.setdefault(r["material"], [0, 0.0, 0.0, 0.0])
    e[0] += r["qty"]
    e[1] += r["cut_in"] * r["qty"]
    e[2] += r["w_in"] * r["h_in"] * r["qty"]
    e[3] += c
pieces = sum(r["qty"] for r in prows)
cut = sum(r["cut_in"] * r["qty"] for r in prows)
if "-v" in sys.argv:
    for r in sorted(prows, key=lambda r: -costing.part_cost(r)[0]):
        c, d = costing.part_cost(r)
        print(f"  {r['part']:18} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
              f"cut {r['cut_in']:6.1f} in  eng {r['engrave_sqin']:5.2f}  ${c:6.2f}")
print(f"{len(prows)} parts, {pieces} pieces, {len(by_mat)} materials, cut {cut:.0f} in, fab ${fab:.2f} "
      f"(text 3x naive x {DEEP_PASSES} deep passes = {naive:.2f} sq in; measured {sum(measured.values()):.2f})")
for m, (q, ci, sq, c) in sorted(by_mat.items(), key=lambda kv: -kv[1][3]):
    print(f"  {m:16} pcs {q:3}  cut {ci:7.1f} in  bbox {sq:6.1f} sq in  ${c:7.2f}  ({costing.RATES[m][3]})")
print(f"extras ${extras:.2f} ({K.EXTRAS[1]})")
print(f"PRICE ${price}: batch 10 unit ${u10:.2f} margin {m10:.1f}%  (route-min method ${a10:.2f}, truck method "
      f"${b10:.2f}, fee ${fee:.2f})")
print(f"            batch 3  unit ${u3:.2f} margin {m3:.1f}%")
lab = ASSEMBLY_MIN / 60 * LABOUR_PER_H
print(f"LABOUR (ASSUMPTION ${LABOUR_PER_H:.0f}/h x {ASSEMBLY_MIN} min = ${lab:.2f}): batch 10 unit incl. labour "
      f"${u10 + lab:.2f}, margin {(price - u10 - lab) / price * 100:.1f}%; batch 3 ${u3 + lab:.2f}, "
      f"{(price - u3 - lab) / price * 100:.1f}%")
print("plan band $130-260 (REBUILD_PLAN section 11, a guess); coordinator ceiling about $280")
