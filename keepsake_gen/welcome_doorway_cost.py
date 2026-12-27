"""Step 0 / midcheck cost and price for welcome-doorway. Read-only: prints, writes nothing.

    python welcome_doorway_cost.py [-v]

Same method as farmstead_diorama_cost.py (copied, not imported):
* REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError).
* costing.py, RATES, BLANKS and every shared file are never edited: the solid-hardwood, coloured-acrylic and brass
  rates (all ESTIMATE) and EXTRAS are set at runtime by the kit module, in this process only.
* Per part: costing.part_cost() (bbox x WASTE x $/sq ft + cut length x $/in + engraving x $1/sq in).
* TEXT (nameplate, key tag) is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line) in place of
  its measured area.
* Order cost per unit = the stricter of
    A) costing.py route minimums (Pololu $25 + $15 per extra material, SendCutSend $39, ...), Ponoko billed like
       the kit's rates (no minimum in costing.py);
    B) the truck cost_sheet: one order, max(fab x n, $50) + $15 per extra material.
  Unit = order/n + extras + card fee (2.9 % + $0.30).
* Price = the lowest whole dollar with >= 52 % margin at batch 10. Batch 3 reported at that price.
* Labour line (ASSUMPTION, information only; the price ignores it): minutes x $20/h.
"""
import os
import sys

import costing
import products
import kit_welcome_doorway as K

# WDW_BIRCH=1: the birch option for Andrew's pending maple-vs-birch ruling (this process only): the solid-maple parts
# costed at the house birch_3 rate. Not the build of record.
if os.environ.get("WDW_BIRCH") == "1":
    costing.RATES["maple_solid_3"] = costing.RATES["birch_3"]

WORKSHOP_MIN = 12 + (5 if K.LAM6 else 0)   # door (5), toran blooms + leaves (4), lantern (3); + 5 walnut 6.4 lamination pairs
CUSTOMER_MIN = 30            # steps 4-10: base, arch, blocks, trim, hood, toran, lantern, steps, pot, key
LABOUR_RATE = 20.0           # $/h, ASSUMPTION (placeholder)


def rows():
    products.REGISTRY[:] = [K.welcome_doorway]
    prows, prods = costing.build_rows()
    _, _, info = K.build()
    out = []
    for r in prows:
        r = dict(r)
        if r["part"] in ("nameplate", "key_tag"):
            key = "nameplate" if r["part"] == "nameplate" else "tag"
            lines = K.plate_lines() if key == "nameplate" else [(K.HOUSE_NO, K.TAG_CAP)]
            measured = costing.engrave_sqin(info["text"][key])
            naive = sum(3.0 * len(s) * 0.62 * c * 1.35 * c for s, c in lines) / 645.16
            r["engrave_sqin"] = round(max(0.0, r["engrave_sqin"] - measured) + naive, 3)
        out.append(r)
    return out


def unit(rs, price, n):
    by_route, mats = {}, {}
    fab = 0.0
    for r in rs:
        c, _ = costing.part_cost(r)
        fab += c
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    a = sum(max(v * n, costing.ROUTE_MIN.get(rt, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(rt, 0.0) *
                (len(mats[rt]) - 1)) for rt, v in by_route.items()) / n
    nm = len({r["material"] for r in rs})
    b = max(fab * n, 50.0) / n + 15.0 * (nm - 1) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(a, b) + K.EXTRAS_COST + fee, fab, ("A route minimums" if a >= b else "B truck cost_sheet")


def main():
    rs = rows()
    price = 1
    while True:
        u10, fab, how10 = unit(rs, price, 10)
        if (price - u10) / price >= 0.52:
            break
        price += 1
    u3, _, how3 = unit(rs, price, 3)
    u1, _, _ = unit(rs, price, 1)
    pieces = sum(r["qty"] for r in rs)
    cut = sum(r["cut_in"] * r["qty"] for r in rs)
    by = {}
    for r in rs:
        c, d = costing.part_cost(r)
        m = by.setdefault(r["material"], [0, 0.0, 0.0, 0.0])
        m[0] += r["qty"]
        m[1] += r["cut_in"] * r["qty"]
        m[2] += r["engrave_sqin"] * r["qty"]
        m[3] += c
    if "-v" in sys.argv:
        for r in sorted(rs, key=lambda r: -costing.part_cost(r)[0]):
            c, d = costing.part_cost(r)
            print(f"  {r['part']:18} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
                  f"cut {r['cut_in']:6.1f} in eng {r['engrave_sqin']:5.2f}  ${c:7.2f}")
    print("material                 pcs   cut in   eng sqin        $   route")
    for m, (q, ci, e, c) in sorted(by.items(), key=lambda kv: -kv[1][3]):
        rt = costing.RATES.get(m) or costing.BLANKS[m]
        print(f"  {m:22} {q:4} {ci:8.1f} {e:9.2f} {c:9.2f}   {rt[0]}, ${rt[1]}/sqft, ${rt[2]}/in  {str(rt[3])[:40]}")
    print(f"{len(rs)} parts, {pieces} part rows, {len(by)} materials, cut {cut:.0f} in, fab ${fab:.2f}, "
          f"extras ${K.EXTRAS_COST:.2f}")
    print(f"PRICE ${price} (lowest whole $ with >= 52 % at batch 10)")
    print(f"  batch 10: unit ${u10:.2f}  margin {(price - u10) / price * 100:.1f} %  [{how10}]")
    print(f"  batch 3 : unit ${u3:.2f}  margin {(price - u3) / price * 100:.1f} %  [{how3}]")
    print(f"  qty 1   : unit ${u1:.2f}  margin {(price - u1) / price * 100:.1f} %")
    for lbl, mins in (("workshop", WORKSHOP_MIN), ("workshop + customer steps (if shipped assembled)",
                                                   WORKSHOP_MIN + CUSTOMER_MIN)):
        lab = mins / 60.0 * LABOUR_RATE
        print(f"  LABOUR (ASSUMPTION ${LABOUR_RATE:.0f}/h), {lbl}: {mins} min = ${lab:.2f} -> batch-10 unit incl. "
              f"labour ${u10 + lab:.2f}, margin after labour {(price - u10 - lab) / price * 100:.1f} %; batch 3 "
              f"{(price - u3 - lab) / price * 100:.1f} %")
    print(f"  customer assembly {CUSTOMER_MIN} min (steps 4-10, done by the buyer)")
    print("  plan band $120-200 (REBUILD_PLAN section 13, a guess)")
    return price


if __name__ == "__main__":
    main()
