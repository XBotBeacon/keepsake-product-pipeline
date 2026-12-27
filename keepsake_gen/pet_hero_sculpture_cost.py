"""Step 0 / final cost and price for pet-hero-sculpture. Read-only: prints, writes nothing.

    python pet_hero_sculpture_cost.py [-v]

* REGISTRY is limited to this kit (a full build_rows() fails on an unrelated KeyError).
* costing.py, RATES and every shared file are never edited: the solid-hardwood keys (costing.py's walnut_6 / maple_6
  hardwood rates, ESTIMATE, as chess-victory), the blue acrylic rate (ESTIMATE, COSTING.md coloured cast acrylic) and
  EXTRAS are set at runtime by the kit module, in this process only.
* Per part: costing.part_cost() (bbox x WASTE x $/sq ft + cut length x $/in + engraving x $1/sq in).
* TEXT is billed at 3x the truck anchor's naive box (len x 0.62c x 1.35c per line); the measured text area is taken
  out of the text parts (their engraving IS the text). Engraved features (eyes, brows, nose, mouth, the rosette paw)
  stay at their measured area x1.
* Order cost per unit = the stricter of
    A) costing.py route minimums (Pololu $25 + $15 per extra material, trophy shop $20, Ponoko none);
    B) the truck cost_sheet: one order, max(fab x n, $50) + $15 per extra material.
  Unit = order/n + extras + card fee (2.9 % + $0.30).
* Price = the lowest whole dollar with >= 52 % margin at batch 10. Batch 3 reported at that price.
* Labour line (ASSUMPTION, information only; the price ignores it): assembly minutes x $20/h.
* --solid14: sensitivity run with the haunted-pumpkin-patch solid-walnut rate ($14/sq ft) for the 6.4 walnut.
"""
import sys

import costing
import products
import kit_pet_hero_sculpture as K

ASSEMBLY_MIN = K.ASSEMBLY_MIN  # sum of the kit's numbered assembly steps (ESTIMATE; ships assembled)
LABOUR_RATE = 20.0           # $/h, ASSUMPTION (placeholder)
BAND_GUESS = "$140-240 (task band; REBUILD_PLAN.md family 6 says $110-180, a guess)"

if "--solid14" in sys.argv:
    for k in ("walnut_solid_6",):
        r = costing.RATES[k]
        costing.RATES[k] = (r[0], 14.0, r[2], "SENSITIVITY $14/sqft", r[4])


def rows():
    products.REGISTRY[:] = [K.pet_hero_sculpture]
    costing.EXTRAS[K.SLUG] = K.EXTRAS
    prows, prods = costing.build_rows()
    _, _, info = K.build()
    txt_area = {p: costing.engrave_sqin(g) for p, g in info["text"].items()}
    out = []
    for r in prows:
        r = dict(r)
        if r["part"] in txt_area:
            r["engrave_sqin"] = round(max(0.0, r["engrave_sqin"] - txt_area[r["part"]]), 3)
        out.append(r)
    mats = {p.name: p.material for p in prods[0].parts}
    for s, c, part in K.text_lines():
        sq = 3.0 * len(s) * 0.62 * c * 1.35 * c / 645.16
        mat = mats[part]
        out.append(dict(slug=K.SLUG, part=f"TEXT x3: {part}", material=mat, route=costing.RATES[mat][0], qty=1,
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
    return max(a, b) + K.EXTRAS_COST + fee, fab, ("A route minimums" if a >= b else "B truck cost_sheet")


def groups(rs):
    g = {}
    for r in rs:
        c, _ = costing.part_cost(r)
        n = r["part"]
        key = ("TEXT" if n.startswith("TEXT") else "dog" if n.startswith("dog_") else
               "rosette" if n.startswith("rosette") else "base")
        e = g.setdefault(key, [0, 0.0])
        e[0] += r["qty"] if not n.startswith("TEXT") else 0
        e[1] += c
    return g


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
            print(f"  {r['part']:22} {r['material']:16} x{r['qty']:<2} {r['w_in']:5.2f}x{r['h_in']:<5.2f} "
                  f"cut {r['cut_in']:6.1f} in eng {r['engrave_sqin']:5.2f}  ${c:7.2f}")
    print("material                 pcs   cut in   eng sqin        $   rate ($/sqft, $/in, note)")
    for m, (q, ci, e, c) in sorted(by.items(), key=lambda kv: -kv[1][3]):
        rt = costing.RATES[m]
        print(f"  {m:22} {q:4} {ci:8.1f} {e:9.2f} {c:9.2f}   {rt[1]}, {rt[2]}  {rt[3][:58]}")
    print("by group:", ", ".join(f"{k} {v[0]}pc ${v[1]:.2f}" for k, v in sorted(groups(rs).items(),
                                                                              key=lambda kv: -kv[1][1])))
    print(f"{nparts} parts, {pieces} pieces, {len(by)} materials, cut {cut:.0f} in, fab ${fab:.2f}, "
          f"extras ${K.EXTRAS_COST:.2f}")
    print(f"PRICE ${price} (lowest whole $ with >= 52 % at batch 10)")
    print(f"  batch 10: unit ${u10:.2f}  margin {(price - u10) / price * 100:.1f} %  [{how10}]")
    print(f"  batch 3 : unit ${u3:.2f}  margin {(price - u3) / price * 100:.1f} %  [{how3}]")
    print(f"  qty 1   : unit ${u1:.2f}  margin {(price - u1) / price * 100:.1f} %")
    lab = ASSEMBLY_MIN / 60.0 * LABOUR_RATE
    print(f"  LABOUR (ASSUMPTION ${LABOUR_RATE:.0f}/h x {ASSEMBLY_MIN} min) ${lab:.2f}: batch-10 unit incl. labour "
          f"${u10 + lab:.2f}, margin after labour {(price - u10 - lab) / price * 100:.1f} %")
    print(f"  band {BAND_GUESS}: real price is {price / 240:.2f}x the band top")
    return price


if __name__ == "__main__":
    main()
