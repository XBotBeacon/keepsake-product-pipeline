"""Step 0 / final cost and price for espresso-cup-sculpture (finish). Read-only: prints, writes nothing.

    python espresso_cup_sculpture_cost.py [-v]

* REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError).
* costing.py, RATES and every shared file are never edited: the solid-hardwood and opal acrylic rates (ESTIMATE) and
  EXTRAS are set at runtime by the kit module, in this process only.
* Per part: costing.part_cost() (bbox x WASTE x $/sq ft + cut length x $/in + engraving x $1/sq in).
* TEXT is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line) in place of its measured area
  (as the anchor peers).
* Order cost per unit = the stricter of
    A) costing.py route minimums (Pololu $25 + $15 per extra material);
    B) the truck cost_sheet: one order, max(fab x n, $50) + $15 per extra material.
  Unit = order/n + extras + card fee (2.9 % + $0.30).
* Price = the lowest whole dollar with >= 52 % margin at batch 10. Batch 3 reported at that price.
* Labour line (ASSUMPTION, information only; the price ignores it): (workshop + customer minutes) x $20/h.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import costing  # noqa: E402
import products  # noqa: E402
import kit_espresso_cup_sculpture as K  # noqa: E402

LABOUR_RATE = 20.0     # $/h, ASSUMPTION (placeholder)


def rows():
    products.REGISTRY[:] = [K.espresso_cup_sculpture]
    prows, _ = costing.build_rows()
    _, _, info = K.build()
    out = []
    for r in prows:
        r = dict(r)
        # PRICING HYGIENE (finish): customer text is billed at the LONGEST text personalization allows
        # (NAME_MAX / LINE_MAX / HIDDEN_MAX characters at their fixed caps), 3x the naive box, never the sample
        if r["part"] == "base_step":
            measured = costing.engrave_sqin(info["text"]["base_step"])
            naive = sum(3.0 * n * 0.62 * c * 1.35 * c for n, c in ((K.NAME_MAX, K.NAME_CAP),
                                                                     (K.LINE_MAX, K.LINE_CAP))) / 645.16
            r["engrave_sqin"] = round(max(0.0, r["engrave_sqin"] - measured) + naive, 3)
        if r["part"] == "hidden_disc":
            measured = costing.engrave_sqin(info["text"]["hidden_disc"])
            naive = 3.0 * K.HIDDEN_MAX * 0.62 * K.LINE_CAP * 1.35 * K.LINE_CAP / 645.16
            r["engrave_sqin"] = round(max(0.0, r["engrave_sqin"] - measured) + max(naive, measured), 3)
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
            print(f"  {r['part']:20} {r['material']:15} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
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
    mins = K.WORKSHOP_MIN + K.CUSTOMER_MIN
    lab = mins / 60 * LABOUR_RATE
    print(f"LABOUR (ASSUMPTION ${LABOUR_RATE:.0f}/h x {mins} min [workshop {K.WORKSHOP_MIN} + customer "
          f"{K.CUSTOMER_MIN}] = ${lab:.2f}): batch 10 unit incl. labour ${u10 + lab:.2f}, margin "
          f"{(price - u10 - lab) / price * 100:.1f}%; batch 3 ${u3 + lab:.2f}, {(price - u3 - lab) / price * 100:.1f}%")
    print("QUOTE PENDING (rule 42): the ESTIMATE rates " + ", ".join(K.QUOTE_PENDING) + " are runtime estimates "
          "awaiting a supplier quote; the price holds at 52 % at batch 10 until Andrew rules on rule E.")
    print(f"text billed at the longest allowed: name {K.NAME_MAX} ch @ {K.NAME_CAP} mm, line {K.LINE_MAX} ch @ "
          f"{K.LINE_CAP} mm, hidden {K.HIDDEN_MAX} ch @ {K.LINE_CAP} mm (3x naive box)")
    print("plan band $130-260 (REBUILD_PLAN s11, a guess); task aim $150-220; HOLD line about $250; finish target "
          "about $224")
    return price


if __name__ == "__main__":
    main()
