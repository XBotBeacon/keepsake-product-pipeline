"""Step 0 / final cost and price for artist-easel-sculpture. Read-only: prints, writes nothing.

    python artist_easel_sculpture_cost.py [-v]

* REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError).
* costing.py, RATES, BLANKS and every shared file are never edited: the solid-hardwood and coloured / opal acrylic
  rates (ESTIMATE) and EXTRAS are set at runtime by the kit module, in this process only.
* Per part: costing.part_cost() (bbox x WASTE x $/sq ft + cut length x $/in + engraving x $1/sq in).
* TEXT is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line) in place of its measured area.
* Order cost per unit = the stricter of
    A) costing.py route minimums (Pololu $25 + $15 per extra material);
    B) the truck cost_sheet: one order, max(fab x n, $50) + $15 per extra material.
  Unit = order/n + extras + card fee (2.9 % + $0.30).
* Price = the lowest whole dollar with >= 52 % margin at batch 10. Batch 3 reported at that price.
* Labour line (ASSUMPTION, information only; the price ignores it): minutes x $20/h.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import costing  # noqa: E402
import products  # noqa: E402
import kit_artist_easel_sculpture as K  # noqa: E402

# Ships ASSEMBLED: workshop minutes are our labour; customer minutes are unboxing only.
WORKSHOP_MIN = 62      # round 3: + cross-brace glue-up (1). round 2: painting stack glue-up incl. cloud spacer + 6.4 tree (9), print pocket
#                        U-strip (2), dabs (2), brush tuft/ferrule (4), base (5), easel frame: tray + rear leg (8),
#                        stand feet + palette tab (6), canvas + clamp (4), palette (2), ribbon thread + weld (6),
#                        brush epoxy + tuft seat (4), felt, check, foam-pack (6), slack (3)
CUSTOMER_MIN = 2       # unbox, peel the acrylic film; it arrives in one piece
LABOUR_RATE = 20.0     # $/h, ASSUMPTION (placeholder)


def rows():
    products.REGISTRY[:] = [K.artist_easel_sculpture]
    prows, prods = costing.build_rows()
    _, _, info = K.build()
    out = []
    for r in prows:
        r = dict(r)
        if r["part"] == "base_maple":
            measured = costing.engrave_sqin(info["text"]["base_maple"])
            naive = sum(3.0 * len(s) * 0.62 * c * 1.35 * c for s, c in K.text_lines()) / 645.16
            r["engrave_sqin"] = round(max(0.0, r["engrave_sqin"] - measured) + naive, 3)
        out.append(r)
    return out


PROWS = rows()
EXTRAS = K.EXTRAS_COST


def unit(price, n):
    by_route, mats, fab = {}, {}, 0.0
    for r in PROWS:
        c, _ = costing.part_cost(r)
        fab += c
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    a = sum(max(v * n, costing.ROUTE_MIN.get(rt, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(rt, 0.0) *
                (len(mats[rt]) - 1)) for rt, v in by_route.items()) / n
    nm = len({r["material"] for r in PROWS})
    b = max(fab * n, 50.0) / n + 15.0 * (nm - 1) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(a, b) + EXTRAS + fee, fab, a, b, fee


def margin(price, n):
    u = unit(price, n)[0]
    return u, (price - u) / price * 100


def main():
    price = 1
    while margin(price, 10)[1] < 52.0:
        price += 1
    u10, m10 = margin(price, 10)
    u3, m3 = margin(price, 3)
    u1, m1 = margin(price, 1)
    _, fab, a10, b10, fee = unit(price, 10)
    by_mat = {}
    for r in PROWS:
        c, _ = costing.part_cost(r)
        e = by_mat.setdefault(r["material"], [0, 0.0, 0.0, 0.0])
        e[0] += r["qty"]
        e[1] += r["cut_in"] * r["qty"]
        e[2] += r["engrave_sqin"] * r["qty"]
        e[3] += c
    pieces = sum(r["qty"] for r in PROWS)
    cut = sum(r["cut_in"] * r["qty"] for r in PROWS)
    if "-v" in sys.argv:
        for r in sorted(PROWS, key=lambda r: -costing.part_cost(r)[0]):
            c, d = costing.part_cost(r)
            print(f"  {r['part']:18} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
                  f"cut {r['cut_in']:6.1f} in  eng {r['engrave_sqin']:5.2f}  ${c:6.2f}  "
                  f"(mat {d['mat']:.2f} cut {d['cut']:.2f} eng {d['eng']:.2f})")
    print(f"{len(PROWS)} parts, {pieces} pieces, {len(by_mat)} materials, cut {cut:.0f} in, fab ${fab:.2f}")
    for m, (q, ci, eng, c) in sorted(by_mat.items(), key=lambda kv: -kv[1][3]):
        print(f"  {m:16} pcs {q:3}  cut {ci:6.1f} in  eng {eng:5.2f} sq in  ${c:6.2f}")
    print(f"extras ${EXTRAS:.2f} ({K.EXTRAS[1]})")
    print(f"PRICE ${price}: batch 10 unit ${u10:.2f} margin {m10:.1f}%  (route-min ${a10:.2f}, truck ${b10:.2f}, "
          f"fee ${fee:.2f})")
    print(f"            batch 3  unit ${u3:.2f} margin {m3:.1f}%")
    print(f"            qty 1    unit ${u1:.2f} margin {m1:.1f}%")
    mins = WORKSHOP_MIN + CUSTOMER_MIN
    lab = mins / 60 * LABOUR_RATE
    print(f"LABOUR (ASSUMPTION ${LABOUR_RATE:.0f}/h x {mins} min [workshop {WORKSHOP_MIN} + customer {CUSTOMER_MIN}] "
          f"= ${lab:.2f}): batch 10 unit incl. labour ${u10 + lab:.2f}, margin {(price - u10 - lab) / price * 100:.1f}%;"
          f" batch 3 ${u3 + lab:.2f}, {(price - u3 - lab) / price * 100:.1f}%")
    print("plan band $120-200 (REBUILD_PLAN s15, a guess); task HOLD line about $240")
    return price


if __name__ == "__main__":
    main()
