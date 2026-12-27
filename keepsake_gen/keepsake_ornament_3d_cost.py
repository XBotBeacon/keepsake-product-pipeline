"""Step 0 / final cost check for keepsake-ornament-3d. Read-only: prints, writes nothing.

REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError). New stock rates and EXTRAS are
set at runtime by the kit module only (ESTIMATE); costing.py and RATES are never edited.

Method (as the pumpkin-patch / truck anchor cost scripts):
  * per part costing.part_cost(): bbox x WASTE x $/sqft + cut x $/in + engraving x $1/sq in;
  * TEXT is billed at 3x the naive box (len x 0.62c x 1.35c) in place of its measured area (the face's line
    engraving is art, billed at its measured costing.engrave_sqin);
  * order = the stricter of (A) costing.py route minimums ($25 Pololu + $15 per extra material) and (B) the truck
    cost_sheet: max(fab x n, $50) + $15 per extra material; unit = order / n + extras + card fee;
  * price = the lowest whole dollar with >= 52 % margin at batch 10; batch 3 and batch 50 reported at that price;
  * two products: the bauble on its own (ornament box) and the bauble with its stand;
  * labour line (ASSUMPTION $20/h) for information only; it does not set the price.

    python keepsake_ornament_3d_cost.py [-v]
"""
import sys

import costing
import geom as G
import kit_keepsake_ornament_3d as K
from model import Product

LABOUR_PER_H = 20.0          # ASSUMPTION placeholder rate
ASSEMBLY_MIN = {"bauble": 14, "stand": 20}   # workshop assembly estimate (BUILD_NOTES Buildability 4)


def rows_for(parts):
    pr = Product(K.SLUG, "x", 1, "holiday", "", parts)
    out = []
    for p in pr.parts:
        minx, miny, maxx, maxy = p.shape.bounds
        cut_in = (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) / 25.4
        out.append(dict(part=p.name, material=p.material, route=costing.RATES[p.material][0], qty=p.qty,
                        w_in=round((maxx - minx) / 25.4, 2), h_in=round((maxy - miny) / 25.4, 2), cut="yes",
                        cut_in=round(cut_in, 1), engrave_sqin=round(costing.engrave_sqin(p.engrave), 2),
                        photo_sqft=0.0, photo_kind=""))
    return out


def text_fix(rows, info):
    """Bill the engraved text at 3x the naive glyph-area estimate (cap x 0.62 cap x 1.35 per character)."""
    naive = {"year_tag": (K.YEAR, info["tag_text"], K.CAP), "step_maple": (K.name_text(), info["name_text"], K.CAP_NAME)}
    for r in rows:
        if r["part"] in naive:
            s, geom, cap = naive[r["part"]]
            r["engrave_sqin"] = max(0.0, r["engrave_sqin"] - costing.engrave_sqin(geom)) + \
                3.0 * len(s) * 0.62 * cap * 1.35 * cap / 645.16
    return rows


def unit(rows, extras, price, n):
    by_route, mats, fab = {}, {}, 0.0
    for r in rows:
        c, _ = costing.part_cost(r)
        fab += c
        by_route[r["route"]] = by_route.get(r["route"], 0.0) + c
        mats.setdefault(r["route"], set()).add(r["material"])
    a = sum(max(v * n, costing.ROUTE_MIN.get(rt, 0.0) + costing.ROUTE_MIN_EXTRA_MAT.get(rt, 0.0) *
                (len(mats[rt]) - 1)) for rt, v in by_route.items()) / n
    nm = len({r["material"] for r in rows})
    b = max(fab * n, 50.0) / n + 15.0 * (nm - 1) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(a, b) + extras + fee, fab, a, b, fee, nm


def report(label, rows, extras, extras_note, minutes, verbose):
    def margin(price, n):
        u = unit(rows, extras, price, n)[0]
        return u, (price - u) / price * 100
    price = 1
    while margin(price, 10)[1] < 52.0:
        price += 1
    u10, m10 = margin(price, 10)
    u3, m3 = margin(price, 3)
    u50, m50 = margin(price, 50)
    u1, m1 = margin(price, 1)
    _, fab, a10, b10, fee, nm = unit(rows, extras, price, 10)
    pieces = sum(r["qty"] for r in rows)
    cut = sum(r["cut_in"] * r["qty"] for r in rows)
    print(f"\n=== {label}: {len(rows)} parts, {pieces} pieces, {nm} materials, cut {cut:.0f} in, fab ${fab:.2f}")
    by_mat = {}
    for r in rows:
        c, d = costing.part_cost(r)
        e = by_mat.setdefault(r["material"], [0, 0.0, 0.0, 0.0, 0.0])
        e[0] += r["qty"]
        e[1] += r["cut_in"] * r["qty"]
        e[2] += r["w_in"] * r["h_in"] * r["qty"]
        e[3] += c
        e[4] += d["eng"] * r["qty"]
    for m, (q, ci, sq, c, eg) in sorted(by_mat.items(), key=lambda kv: -kv[1][3]):
        print(f"  {m:16} pcs {q:2}  cut {ci:6.1f} in  bbox {sq:5.1f} sq in  engraving ${eg:5.2f}  ${c:6.2f}")
    if verbose:
        for r in sorted(rows, key=lambda r: -costing.part_cost(r)[0]):
            c, d = costing.part_cost(r)
            print(f"    {r['part']:16} {r['material']:16} {r['w_in']:4.2f}x{r['h_in']:<4.2f} cut {r['cut_in']:5.1f} in "
                  f"eng {r['engrave_sqin']:4.2f}  ${c:5.2f}")
    print(f"  extras ${extras:.2f} ({extras_note})")
    print(f"  PRICE ${price}: batch 10 unit ${u10:.2f} margin {m10:.1f}%  (route-min ${a10:.2f}, truck method "
          f"${b10:.2f}, card fee ${fee:.2f})")
    print(f"            batch 3  unit ${u3:.2f} margin {m3:.1f}%")
    print(f"            batch 50 unit ${u50:.2f} margin {m50:.1f}%")
    print(f"            qty 1    unit ${u1:.2f} margin {m1:.1f}%")
    lab = minutes / 60 * LABOUR_PER_H
    print(f"  LABOUR (ASSUMPTION ${LABOUR_PER_H:.0f}/h x {minutes} min = ${lab:.2f}): batch 10 unit incl. labour "
          f"${u10 + lab:.2f}, margin {(price - u10 - lab) / price * 100:.1f}%; batch 3 ${u3 + lab:.2f}, "
          f"{(price - u3 - lab) / price * 100:.1f}%; batch 50 ${u50 + lab:.2f}, {(price - u50 - lab) / price * 100:.1f}%")
    return price


def main():
    v = "-v" in sys.argv
    parts, _, info = K.build(True)
    bauble = [p for p in parts if p.name not in K.STAND_PARTS]
    stand = [p for p in parts if p.name in K.STAND_PARTS]
    pb = report("BAUBLE ON ITS OWN (core product)", text_fix(rows_for(bauble), info), K.EXTRAS_BAUBLE[0],
                K.EXTRAS_BAUBLE[1], ASSEMBLY_MIN["bauble"], v)
    pst = report("STAND ON ITS OWN (add-on)", text_fix(rows_for(stand), info), K.EXTRAS_STAND[0], K.EXTRAS_STAND[1],
                 ASSEMBLY_MIN["stand"], v)
    pbu = report("BAUBLE + STAND (bundle, one order)", text_fix(rows_for(parts), info), K.EXTRAS_BUNDLE[0],
                 K.EXTRAS_BUNDLE[1], ASSEMBLY_MIN["bauble"] + ASSEMBLY_MIN["stand"], v)
    np_ = lambda ps: sum(len(G.polys(p.shape)) * p.qty for p in ps)
    print(f"\nbauble ${pb} (target <= $60), stand add-on ${pst}, bundle ${pbu} (bauble + stand bought "
          f"separately ${pb + pst}); pieces: bauble {np_(bauble)}, stand {np_(stand)}, total {np_(parts)}")


main()
