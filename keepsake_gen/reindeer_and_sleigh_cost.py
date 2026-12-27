"""Step 0 / final cost and price for reindeer-and-sleigh. Read-only: prints, writes nothing.

    python reindeer_and_sleigh_cost.py [-v] [--two-deer] [--no-sign]

Round 3: the main build is the ONE-deer kit on a 290 mm base (kit default). --two-deer costs the round-2 two-deer
  variant (sets RDS_VARIANT=two before the kit is imported; 376 mm base). --no-sign drops the NORTH POLE signpost,
  its board and its text (a what-if, not built).
Labour (gate line 6): assembly minutes x $20/h, an ASSUMPTION; reported as unit cost incl. labour and margin after
  labour. The price is still set by the 52 % rule without labour.

* REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError).
* costing.py, RATES and every shared file are never edited: the coloured / frosted / silver-mirror acrylic rates
  (ESTIMATE, COSTING.md convention) and EXTRAS are set at runtime by the kit module, in this process only.
* Per part: costing.part_cost() (bbox x WASTE x $/sq ft + cut length x $/in + engraving x $1/sq in).
* TEXT is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line), replacing the measured text area
  on the three text parts; all other engraving (eye, bell slits, sack tie) at its measured area x1.
* Order cost per unit = the stricter of
    A) costing.py route minimums: Pololu $25 + $15 per extra material, trophy shop $20, Ponoko none;
    B) the truck cost_sheet: one order, max(fab x n, $50) + $15 per extra material.
  Unit = order/n + extras + card fee (2.9 % + $0.30).
* Price = the lowest whole dollar with >= 52 % margin at batch 10. Batch 3 reported at that price.
"""
import os
import sys

if "--two-deer" in sys.argv:
    os.environ["RDS_VARIANT"] = "two"
import costing
import products
import kit_reindeer_and_sleigh as K

TEXT_PARTS = {"nameplate", "sleigh_cartouche", "sign_board"}
NOSIGN = "--no-sign" in sys.argv
EXTRAS_COST = K.EXTRAS_COST
LABOUR_RATE = 20.0                      # $/h  ASSUMPTION
ASSEMBLY_MIN = (123.0 if K.TWO else 94.0) - (3.0 if NOSIGN else 0.0)   # BUILD_NOTES.md steps


def naive_text_sqin():
    return sum(len(s) * 0.62 * c * 1.35 * c for s, c in K.text_lines()) / 645.16


def rows():
    products.REGISTRY[:] = [K.reindeer_and_sleigh]
    costing.EXTRAS[K.SLUG] = K.EXTRAS
    prows, prods = costing.build_rows()
    out = []
    for r in prows:
        r = dict(r)
        if r["part"] in TEXT_PARTS:
            r["engrave_sqin_measured"] = r["engrave_sqin"]
            r["engrave_sqin"] = 0.0
        if NOSIGN and r["part"] in ("sign_post", "sign_board"):
            continue
        out.append(r)
    # text billed separately at 3x naive, on the route of the part that carries it
    text_route = {"nameplate": costing.RATES[K.BAND][0], "sleigh_cartouche": costing.RATES[K.M3][0],
                  "sign_board": costing.RATES[K.M3][0]}
    lines = dict(zip(["nameplate", "sleigh_cartouche", "sign_board"], K.text_lines()))
    for part, (s, c) in lines.items():
        if NOSIGN and part == "sign_board":
            continue
        sq = 3.0 * len(s) * 0.62 * c * 1.35 * c / 645.16
        mat = K.BAND if part == "nameplate" else K.M3
        out.append(dict(slug=K.SLUG, part=f"TEXT x3: {part}", material=mat, route=text_route[part], qty=1,
                        w_in=0.0, h_in=0.0, cut="yes", cut_in=0.0, engrave_sqin=round(sq, 2), photo_sqft=0.0,
                        photo_kind=""))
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
    return max(a, b) + EXTRAS_COST + fee, fab, ("A route minimums" if a >= b else "B truck cost_sheet")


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
    pieces = sum(r["qty"] for r in rs if not r["part"].startswith("TEXT"))
    nparts = sum(1 for r in rs if not r["part"].startswith("TEXT"))
    cut = sum(r["cut_in"] * r["qty"] for r in rs)
    by = {}
    for r in rs:
        c, d = costing.part_cost(r)
        m = by.setdefault(r["material"], [0, 0.0, 0.0, 0.0])
        m[0] += r["qty"] if not r["part"].startswith("TEXT") else 0
        m[1] += r["cut_in"] * r["qty"]
        m[2] += r["engrave_sqin"] * r["qty"]
        m[3] += c
    if "-v" in sys.argv:
        for r in rs:
            c, d = costing.part_cost(r)
            print(f"  {r['part']:26} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
                  f"cut {r['cut_in']:6.1f} in eng {r['engrave_sqin']:5.2f}  ${c:7.2f}")
    print("material            pcs   cut in   eng sqin        $   rate ($/sqft, $/in, note)")
    for m, (q, ci, e, c) in sorted(by.items(), key=lambda kv: -kv[1][3]):
        rt = costing.RATES[m]
        print(f"  {m:16} {q:4} {ci:8.1f} {e:9.2f} {c:9.2f}   {rt[1]}, {rt[2]}  {rt[3][:60]}")
    print(f"{nparts} parts, {pieces} pieces, {len(by)} materials, cut {cut:.0f} in, fab ${fab:.2f}, "
          f"text naive {naive_text_sqin():.2f} sq in (billed x3 = ${3 * naive_text_sqin():.2f}), "
          f"extras ${EXTRAS_COST:.2f}")
    print(f"VARIANT {K.VARIANT}-deer, base {K.PL[1] - K.PL[0]:.0f} mm" + (", NO SIGN (what-if)" if NOSIGN else ""))
    print(f"PRICE ${price} (lowest whole $ with >= 52 % at batch 10)")
    print(f"  batch 10: unit ${u10:.2f}  margin {(price - u10) / price * 100:.1f} %  [{how10}]")
    print(f"  batch 3 : unit ${u3:.2f}  margin {(price - u3) / price * 100:.1f} %  [{how3}]")
    print(f"  qty 1   : unit ${u1:.2f}  margin {(price - u1) / price * 100:.1f} %")
    lab = ASSEMBLY_MIN / 60.0 * LABOUR_RATE
    for n, u in ((10, u10), (3, u3), (1, u1)):
        print(f"  labour ASSUMPTION {ASSEMBLY_MIN:.0f} min x ${LABOUR_RATE:.0f}/h = ${lab:.2f}; batch {n}: unit incl. "
              f"labour ${u + lab:.2f}, margin after labour {(price - u - lab) / price * 100:.1f} %")
    print("  plan band $70-160 (guess); Step-0 paper estimate $500 (small one-reindeer variant $191)")
    return price


if __name__ == "__main__":
    main()
