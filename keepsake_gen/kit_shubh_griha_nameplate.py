"""Niche kit (2026-12, South Asian door nameplates for Indian-diaspora homes; evergreen, peaks at griha pravesh /
house-warmings and Diwali 29 Oct 2027): Shubh Griha family nameplate.

Concept: 09_Ideabook/image_queue/out/concept/shubh-griha-nameplate/main.png (+ in-use.png beside a front door):
a walnut arch-shaped plaque (straight sides, flat elliptical arch on top) about 300 x 200 mm with a birch inner
panel. Along the top of the panel a marigold garland: 7 round scalloped marigold flowers joined by hanging swags,
the walnut showing above the swags. Engraved in a bold rounded sans: "The Sharma Family", a divider (two rules and a
small lotus), "Anand Villa".

Different from address-plaque (black + white acrylic house-NUMBER plaque with cut-out numerals and a small street
name, made for outdoor mounting): this is a two-tone wood family + house NAME plaque with a cut-out marigold
garland, for indoor or covered-porch use only.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  back    walnut 3.2, 300 x 200 mm arch: the dark backdrop, a 13 mm walnut rim and the band above the garland.
  panel   birch 3, 274 x ~173 mm: arch panel whose top edge is the marigold garland (flowers + swags), family
          name, divider and house name engraved; petal ring + centre engraved on every flower.
Customer glues the birch panel onto the walnut back (13 mm rim left, right and bottom), sticks the sawtooth hanger
and the felt dots on the back. Nothing is assembled by us. No deity images; no Devanagari in the default.

World: plaque centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Part, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "shubh-griha-nameplate"
FAMILY = "The Sharma Family"
HOUSE = "Anand Villa"

MB, MP = "walnut_3", "birch_3"
tb, tp = T(MB), T(MP)
FONT = "clean_bold"          # Outfit SemiBold (OFL): rounded bold geometric sans, close to the concept's lettering

# ------------------------------------------------------------------ dimensions (mm)
W, H = 300.0, 200.0          # walnut back (concept "about 300 x 200")
SIDE_H = 110.0               # straight sides; a flat half-ellipse (a = W/2, b = H - SIDE_H) on top
CORNER = 6.0                 # bottom corner radius
RIM = 13.0                   # walnut rim left / right / bottom (concept ~13 mm)
# marigold garland: flower centres on the arch offset F_OFF inward, equally spaced by arc length
N_FLOWERS = 7
F_OFF = 23.0                 # flower centre to the walnut edge (flower tops ~13 mm from the edge)
F_END_Y = 124.0              # end flowers sit this high (just above where the sides meet the arch)
F_R, F_R_MID = 9.2, 10.0     # flower radius (the centre flower is a touch bigger, as in the concept)
LOBES = 11                   # scalloped petals per flower
SAG = 9.0                    # swag sag below the chord between flowers
ROPE = 3.2                   # garland rope width
END_DROP = 13.0              # outer half-swags drop this far to the rim
# engraved marigold detail (inner petal ring + centre dot)
RING_N, RING_R, RING_LOBE, RING_CORE, DOT_R = 8, 4.6, 2.0, 2.9, 1.4

# ------------------------------------------------------------------ text (Step 0: ~65-75% of concept scale)
FAM_CAP, HOUSE_CAP = 15.0, 19.0      # design caps (shrink to fit the widths)
FAM_W, HOUSE_W = 200.0, 180.0        # max text widths
FAM_MAX, HOUSE_MAX = 24, 20          # characters (personalization.json mirrors these)
DIV_LINE, DIV_T, LOTUS_GAP = 60.0, 2.4, 5.0   # divider rules: length, thickness, gap to the lotus (> 4 mm)
GAP_L1_DIV, GAP_DIV_L2 = 6.0, 6.5    # ink gaps (> 4 mm so each element bills as its own box)
TEXT_CY = 80.0                       # centre of the text block (walnut-back coordinates)
MIN_CAP, MIN_STROKE, MIN_WEB = 6.0, 2.0, 2.0
MIN_FAM_CAP, MIN_HOUSE_CAP = 9.0, 10.0   # kit's own legibility floors (brief minimum is 6 mm)
BOLDS = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75)
ENGRAVE_BUDGET = 16.5        # sq in of billed engraving boxes per order (Step 0 at $84; see BUILD_NOTES)

PRICE = 84
HW_COST = 0.70   # ESTIMATE: wood-glue sachet 0.30, self-adhesive sawtooth hanger 0.20, 4 felt dots 0.20
BOX = 2.00       # ESTIMATE: flat kraft mailer ~330 x 240 mm with card stiffener + printed card
EXTRAS = (round(HW_COST + BOX, 2),
          "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, 330 x 240 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ outline
def arch_shape():
    cx, a, b = W / 2, W / 2, H - SIDE_H
    pts = [(0.0, 0.0), (W, 0.0), (W, SIDE_H)]
    n = 180
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((cx + a * math.cos(t), SIDE_H + b * math.sin(t)))
    pts.append((0.0, SIDE_H))
    g = Polygon(pts).buffer(0)
    return g.buffer(-CORNER, join_style=1).buffer(CORNER, join_style=1)


def flower_path(n=3000):
    """Flower-centre path: the top arch offset F_OFF mm inward (parallel to the walnut edge, as in the concept),
    from the left end (y = F_END_Y) over the top to the right end."""
    cx, a, b = W / 2, W / 2, H - SIDE_H
    pts = []
    for i in range(n + 1):
        t = math.pi * (1 - i / n)                       # left (pi) -> right (0)
        nx, ny = b * math.cos(t), a * math.sin(t)
        L = math.hypot(nx, ny)
        pts.append((cx + a * math.cos(t) - F_OFF * nx / L, SIDE_H + b * math.sin(t) - F_OFF * ny / L))
    return [q for q in pts if q[1] >= F_END_Y]


def flower_centres():
    pts = flower_path()
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + math.dist(pts[i - 1], pts[i]))
    out, j = [], 0
    for k in range(N_FLOWERS):
        target = s[-1] * k / (N_FLOWERS - 1)
        while j < len(s) - 1 and s[j] < target:
            j += 1
        out.append(pts[j])
    return out                # left to right


def marigold(cx, cy, r, n=LOBES):
    """Round scalloped marigold: a core disc plus n overlapping petal discs on a ring."""
    rl = r * 0.34
    ring = r - rl
    discs = [G.circle(cx + ring * math.cos(2 * math.pi * i / n + math.pi / 2),
                      cy + ring * math.sin(2 * math.pi * i / n + math.pi / 2), rl, 40) for i in range(n)]
    return unary_union([G.circle(cx, cy, ring + 0.2, 72)] + discs).buffer(0)


def flower_detail(cx, cy, k=1.0):
    """Engraved inner petal ring + centre dot (strokes >= 2 mm)."""
    lobes = [G.circle(cx + RING_R * k * math.cos(2 * math.pi * i / RING_N + math.pi / 8),
                      cy + RING_R * k * math.sin(2 * math.pi * i / RING_N + math.pi / 8), RING_LOBE * k, 36)
             for i in range(RING_N)]
    ring = unary_union(lobes + [G.circle(cx, cy, RING_R * k, 60)]).difference(G.circle(cx, cy, RING_CORE * k, 60))
    return unary_union([ring, G.circle(cx, cy, DOT_R * k, 32)]).buffer(0)


def _swag(p, q, sag=SAG, n=40):
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    c = (mx, my - 2 * sag)
    return [((1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c[0] + t * t * q[0],
             (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * c[1] + t * t * q[1]) for t in (i / n for i in range(n + 1))]


def garland_line():
    fc = flower_centres()
    left = (RIM - 4.0, fc[0][1] - END_DROP)
    right = (W - RIM + 4.0, fc[-1][1] - END_DROP)
    pts = _swag(left, fc[0], SAG * 0.5)
    for p, q in zip(fc, fc[1:]):
        pts += _swag(p, q)[1:]
    pts += _swag(fc[-1], right, SAG * 0.5)[1:]
    return pts


def panel_shape():
    """Birch panel in walnut-back coordinates: the arch inset by RIM, cut along the garland swags, plus the rope
    and the flowers. Narrow necks are opened so every birch web is >= 2 mm."""
    base = arch_shape().buffer(-RIM, join_style=1)
    line = garland_line()
    below = Polygon([(-5.0, line[0][1])] + line + [(W + 5.0, line[-1][1]), (W + 5.0, -5.0), (-5.0, -5.0)])
    rope = LineString(line).buffer(ROPE / 2, cap_style=1)
    fc = flower_centres()
    mid = N_FLOWERS // 2
    flowers = [marigold(x, y, F_R_MID if i == mid else F_R) for i, (x, y) in enumerate(fc)]
    g = unary_union([base.intersection(below), base.intersection(rope)] + flowers)
    g = g.buffer(-1.05, join_style=1).buffer(1.05, join_style=1)        # no birch neck under 2.1 mm
    g = max(G.polys(g), key=lambda q: q.area)
    return Polygon(g.exterior).simplify(0.02).buffer(0)


def garland_engrave():
    fc = flower_centres()
    mid = N_FLOWERS // 2
    return unary_union([flower_detail(x, y, F_R_MID / F_R if i == mid else 1.0) for i, (x, y) in enumerate(fc)])


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.4, hi=2.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses nothing
    but corner tips (< 0.6 mm^2 pieces). Same test as kit_mezuzah_layered_kit / kit_family_recipe_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        o = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(o)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def fit_cap(s, cap, max_w):
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _bold_line(s, cap, max_w, floor):
    c = fit_cap(s, cap, max_w)
    if c < max(MIN_CAP, floor) - 1e-6:
        raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {max(MIN_CAP, floor)} mm)")
    g0 = G.text(s, FONT, c, x=0.0, y=0.0, align="center")
    for b in BOLDS:
        g = g0.buffer(b, join_style=1) if b else g0
        g = G.drop_small_holes(g, 0.8)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def lotus(cx, cy):
    """Small solid three-petal lotus (generic floral motif; no religious figure). Base at (cx, cy)."""
    def petal(length, width):
        n = 30
        up = [(width / 2 * math.sin(math.pi * (i / n)) ** 0.9, length * i / n) for i in range(n + 1)]
        return Polygon(up + [(-x, y) for x, y in up[::-1]]).buffer(0)
    mid = petal(10.5, 6.0)
    side = petal(8.5, 4.8)
    g = unary_union([mid, affinity.rotate(side, 52, origin=(0, 0)), affinity.rotate(side, -52, origin=(0, 0)),
                     G.circle(0, 0.6, 1.6, 24)])
    g = g.buffer(0.25, join_style=1)
    return affinity.translate(g, cx, cy)


def divider(cx, cy):
    lt = lotus(0.0, 0.0)
    lt = affinity.translate(lt, cx, cy - (lt.bounds[1] + lt.bounds[3]) / 2)
    half = (lt.bounds[2] - lt.bounds[0]) / 2
    rules = [LineString([(cx + s * (half + LOTUS_GAP + DIV_T / 2), cy),
                         (cx + s * (half + LOTUS_GAP + DIV_LINE - DIV_T / 2), cy)]).buffer(DIV_T / 2, cap_style=1)
             for s in (-1, 1)]
    return unary_union([lt] + rules)


def text_geom(family, house, k=1.0):
    family, house = (family or "").strip(), (house or "").strip()
    if not family:
        raise ValueError("family name is empty")
    if not house:
        raise ValueError("house name is empty")
    l1, c1 = _bold_line(family, FAM_CAP * k, FAM_W, MIN_FAM_CAP)
    l2, c2 = _bold_line(house, HOUSE_CAP * k, HOUSE_W, MIN_HOUSE_CAP)
    dv = divider(0.0, 0.0)
    blocks = [l1, dv, l2]
    gaps = [GAP_L1_DIV, GAP_DIV_L2]
    hts = [b.bounds[3] - b.bounds[1] for b in blocks]
    total = sum(hts) + sum(gaps)
    top = TEXT_CY + total / 2
    out = []
    for i, b in enumerate(blocks):
        out.append(affinity.translate(b, W / 2, top - b.bounds[3]))
        top -= hts[i] + (gaps[i] if i < len(gaps) else 0.0)
    eng = unary_union(out).simplify(0.03, preserve_topology=True).buffer(0)
    return eng, (c1, c2)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(family=FAMILY, house=HOUSE):
    back = arch_shape()
    panel = panel_shape()
    flowers_eng = garland_engrave()
    k = 1.0
    for _ in range(25):
        txt, caps = text_geom(family, house, k)
        eng = unary_union([txt, flowers_eng])
        eng_sqin = costing.engrave_sqin(eng)
        if eng_sqin <= ENGRAVE_BUDGET:
            break
        k *= min(0.985, (ENGRAVE_BUDGET / eng_sqin) ** 0.7)
    if eng_sqin > ENGRAVE_BUDGET:
        raise ValueError(f"engraving bills {eng_sqin:.1f} sq in > {ENGRAVE_BUDGET} sq in budget: shorten the names")
    # text must stay inside the plain birch field: 7 mm from the panel edge and clear of the garland
    line = garland_line()
    above = Polygon([(-5.0, line[0][1])] + line + [(W + 5.0, line[-1][1]), (W + 5.0, H + 5.0), (-5.0, H + 5.0)])
    field = panel.buffer(-7.0).difference(above.buffer(8.0 + ROPE / 2))
    if not field.contains(txt):
        raise ValueError("engraving runs within 7 mm of the panel edge or into the garland")
    if not panel.buffer(-1.0).contains(flowers_eng):
        raise ValueError("flower detail runs off the flowers")
    x0, y0 = panel.bounds[0], panel.bounds[1]
    sh = lambda g: affinity.translate(g, -x0, -y0)  # noqa: E731
    parts = [
        Part("back", MB, back, poses=[upright(-W / 2, 0.0, 0.0)],
             note="Walnut 3.2 arch back. Cut only (no engraving)."),
        Part("panel", MP, sh(panel), engrave=sh(eng), poses=[upright(-W / 2 + x0, -tb, y0)],
             note="Birch 3 panel with the marigold garland edge; names, divider and flower detail engraved "
                  "(top face). Glue onto the walnut back: 13 mm walnut rim left, right and bottom."),
    ]
    return parts, caps, eng_sqin


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=sqin))
    return rows


def unit_cost(parts, n, price=PRICE):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + EXTRAS[0] + fee, v


LONG = ("The Venkataraman Family", "Shanti Niketan Villa")

NOTES = """Niche list: South Asian door nameplates (Indian-diaspora homes; build_priority_43 rank 13, BUILD-NOW). Typical US$40-120, median used **$80** (ceiling +25% = $100). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Walnut 3.2 arch back {w:.0f} x {h:.0f} mm (straight sides, flat elliptical arch). Birch 3 panel glued on it with a 13 mm walnut rim; the panel's top edge is a marigold garland: 7 scalloped marigolds (19-20 mm) joined by hanging swags, walnut showing above. Each marigold has an engraved inner petal ring and centre. Engraved: "{fam}" ({c1:.1f} mm caps) / two rules and a small lotus / "{house}" ({c2:.1f} mm caps) in Outfit SemiBold (geom.FONTS "clean_bold", OFL). Measured narrowest engraved stroke **{ms:.2f} mm**, narrowest birch web **{mw:.2f} mm**. Billed engraving {eng:.2f} sq in (budget {bud} sq in, enforced per order).

**Indoor / covered porch only.** Unfinished birch and walnut ply are not weatherproof and nothing is finished by hand. No vendor-applied clear coat is costed or confirmed at Ponoko.

**Vendor.** Ponoko only, one order (Pololu is closed to new laser projects through 2026). Costed at costing.py's Pololu-route rates (walnut_3 ESTIMATE) as a stand-in for Ponoko's own prices, which are not verified. Ponoko parts cost ${v:.2f} a unit, far above the $5 at which the $50 floor binds at batch 10.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> family line + house line -> `personalize.py --csv` writes the personalised birch panel file + packing slip | Store automation (`personalize.py`) | Only the panel changes per order. Long names shrink to fit; letters under the floors (9 / 10 mm), strokes under 2 mm or engraving over the 16.5 sq in budget go to NEEDS_REVIEW.csv |
| Cut + engrave the birch panel; cut the walnut back | Fabricator: Ponoko (one order, both parts) | Off the laser finished; no stain, paint or sealer |
| Glue sachet, sawtooth hanger, felt dots, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the panel on the back; stick on the hanger and felt dots | Customer (~5 min + 1 h glue) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately |
"""


@product
def shubh_griha_nameplate():
    parts, caps, eng_sqin = build()
    panel = parts[1]
    ms = min_stroke(panel.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    from export import min_web
    mw = min_web(panel.shape)
    depth = tb + tp
    prod = Product(
        SLUG, "Shubh Griha Family Nameplate", PRICE, "home",
        f"House-warming family nameplate, {W:.0f} x {H:.0f} x {depth:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): "
        f"walnut arch with a birch panel edged by a cut-out marigold garland, engraved \"{FAMILY}\", a small lotus "
        f"divider and \"{HOUSE}\". For indoor or covered-porch use (unfinished wood, not weatherproof).",
        parts, components=[], camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "Self-adhesive sawtooth picture hanger",
                  "4 clear felt bumper dots (back corners, wall-safe)"],
        assembly=[
            "Lay the walnut arch face up. Place the birch panel on it so the walnut rim is even (13 mm) on the left, "
            "right and bottom; the marigolds sit on the walnut band at the top.",
            "Lift the panel and spread a thin layer of glue on its back, keeping 3 mm clear of the edges and of the "
            "flowers' scallops. Press it back in place, wipe off any squeeze-out, lay a book on top for 1 hour.",
            "Stick the sawtooth hanger on the back, centred, about 25 mm below the top of the arch, and the felt "
            "dots on the back corners.",
            "Hang it indoors beside the front door or on a covered porch that stays dry. It is unfinished wood: keep "
            "it out of rain, sprinklers and direct weather.",
        ],
        sample_text=f"{FAMILY} / {HOUSE}",
        personalization=f"Family line (up to {FAM_MAX} characters, e.g. The Sharma Family) and house name (up to "
                        f"{HOUSE_MAX} characters, e.g. Anand Villa), engraved as typed (mixed case). Long names "
                        "shrink to fit. Latin letters only: Devanagari is an optional upgrade pending a "
                        "native-speaker check.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, lcaps, leng = build(*LONG)
    cl10, vl = unit_cost(lp, 10)
    rows = cost_rows(parts)
    tbl = "| Part | Material | Sheet (sq in) | Cut (in) | Engrave (sq in) | $ |\n|---|---|---|---|---|---|\n" + "".join(
        f"| {r['part']} | {r['material']} | {r['sqin']:.1f} | {r['cut_in']:.1f} | {r['eng_sqin']:.2f} | "
        f"{r['mat'] + r['cut'] + r['eng']:.2f} |\n" for r in rows)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 80 - 1) * 100, w=W, h=H, fam=FAMILY, house=HOUSE, c1=caps[0],
                     c2=caps[1], ms=ms, mw=mw, eng=eng_sqin, bud=ENGRAVE_BUDGET, v=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n{tbl}\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Long text "
          f"(\"{LONG[0]}\" / \"{LONG[1]}\", caps {lcaps[0]:.1f} / {lcaps[1]:.1f} mm, {leng:.2f} sq in): batch 10 "
          f"${cl10:.2f}, margin {(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
