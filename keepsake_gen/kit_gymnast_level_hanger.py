"""Niche kit (2026-12, MODEL_QUEUE row 51, competitive gymnasts): gymnast level medal hanger "HARPER / LEVEL 6".

Concept: 09_Ideabook/image_queue/out/concept/gymnast-level-hanger/main.png: a long birch bar with rounded corners,
two screw holes near the ends, six medal-ribbon slots along the bottom edge and the name + level engraved in a
heavy geometric sans; a walnut gymnast in a split leap (ponytail, arms spread) sits along the bar's top edge,
her legs spanning almost the whole bar.

Distinct from medal-hanger (600 mm walnut runners skyline, MILES & MEDALS, brass cup hooks) and from
race-medal-bib-pr-hanger (one board with a raised runner + raised walnut name + slot-in hooks): here the walnut
split-leap gymnast is a topper ABOVE the bar, the name and the personalised gymnastics level are engraved, and the
medals hang through slots in the bar (no hooks).

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko):
  bar      birch 3, 400 x 72 mm: 6 ribbon slots, 2 screw holes, name + level engraved.
  gymnast  walnut 3.2, ~316 x 100 mm split-leap silhouette, traced from the concept image itself
           (art/gymnast-level-hanger/gymnast.png: walnut pixels segmented and perspective-corrected locally,
           smoothed, potrace; no Codex, no image API). Glued over the bar's top edge (8 mm overlap).
Medals and ribbons are the customer's own (3D display props, NOT in the kit or the BOM).

Bar coordinates: x 0..400 left to right, y 0..72 bottom to top (mm).
World: wall plane y = 0, front toward -Y, bar bottom at z = 0, x = 0 on the bar's centre line, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

SLUG = "gymnast-level-hanger"
NAME = "HARPER"
LEVEL = "LEVEL 6"
LEVELS = [f"LEVEL {i}" for i in range(1, 11)] + \
         [f"XCEL {c}" for c in ("BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND")] + ["ELITE"]

MB, MG = "birch_3", "walnut_3"
tB, tG = T(MB), T(MG)
FONT = "clean_bold"            # Outfit SemiBold (OFL), emboldened: the concept's heavy geometric sans

# ------------------------------------------------------------------ dimensions (mm)
W, H, R = 400.0, 72.0, 8.0     # bar (concept: 400 x 75, perspective-corrected)
SLOT_N, SLOT_PITCH, SLOT_L, SLOT_W, SLOT_Y = 6, 61.0, 30.0, 5.0, 10.0
HOLE_D, HOLE_X, HOLE_Y = 4.5, 13.0, 55.0
GYM_W = 316.0                  # gymnast width (concept ~362 on a 400 bar; trimmed to the Step 0 budget)
GYM_DX = -8.0                  # concept: the leap sits slightly left of the bar's centre
OVERLAP = 8.0                  # the gymnast's lowest edge sits this far below the bar's top edge (glue zone)
NAME_CAP, NAME_BASE, NAME_MAXW = 21.0, 33.0, 125.0
LEVEL_CAP, LEVEL_BASE, LEVEL_MAXW = 10.0, 17.5, 80.0
MIN_CAP, MIN_STROKE = 6.0, 2.0
BOLD_NAME = 0.9                # outward offset: concept letters are heavier than Outfit SemiBold
BOLDS = (0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95)   # level line: tried in turn until strokes are >= 2 mm

PRICE = 64
HW_COST = 0.85        # ESTIMATE: 2 pan-head screws #6 x 1 in + 2 wall anchors 0.30, wood-glue sachet 0.30,
#                       2 clear bumper dots 10 x 3 mm 0.10, printed level-up card 0.15
BOX = 2.45            # ESTIMATE: rigid flat mailer ~430 x 200 mm with card stiffener
EXTRAS = (round(HW_COST + BOX, 2), "2 screws + anchors, glue sachet, 2 bumper dots, 430 x 200 rigid flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0     # Ponoko per-order floor (task rule 2026-12-15)
MEDIAN, CEILING = 55.0, 68.75
WORST_NAMES = ("HARPER", "MCKENZIE", "MADELINE", "ALEXANDRIA", "OLIVIA", "AVA")


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_k9_retirement_plaque / academy plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def fit_cap(s, cap, max_w):
    """Shrink-to-fit cap height (personalize.effective_cap with fit = shrink)."""
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


# ------------------------------------------------------------------ geometry
def bar_outline():
    return G.rrect(W, H, R)


def slot_xs():
    return [W / 2 + (i - (SLOT_N - 1) / 2) * SLOT_PITCH for i in range(SLOT_N)]


def cutouts():
    sl = [G.rrect(SLOT_L, SLOT_W, SLOT_W / 2 - 0.01, x - SLOT_L / 2, SLOT_Y - SLOT_W / 2) for x in slot_xs()]
    holes = [G.circle(x, HOLE_Y, HOLE_D / 2, 32) for x in (HOLE_X, W - HOLE_X)]
    return unary_union(sl + holes)


def gymnast():
    """Traced split-leap silhouette in bar coordinates: lowest edge OVERLAP mm below the bar's top."""
    g = art(f"{SLUG}/gymnast", width=GYM_W, simplify=0.25)
    g = max(G.polys(g), key=lambda q: q.area)
    g = g.buffer(1.6, join_style=1).buffer(-3.2, join_style=1).buffer(1.6, join_style=1)  # smooth; >= 3.2 mm tips/webs
    g = max(G.polys(g), key=lambda q: q.area)
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, W / 2 + GYM_DX - (x0 + x1) / 2, H - OVERLAP - y0).simplify(0.08)


def _line(s, cap, base, max_w, bolds):
    c = fit_cap(s, cap, max_w)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"'{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    g0 = G.text(s, FONT, c, W / 2, base, "center")
    for b in bolds:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"'{s}': strokes stay under {MIN_STROKE} mm")


def text_geom(name=NAME, level=LEVEL):
    name, level = name.strip().upper(), level.strip().upper()
    a, c1 = _line(name, NAME_CAP, NAME_BASE, NAME_MAXW, (BOLD_NAME, BOLD_NAME + 0.2, BOLD_NAME + 0.4))
    b, c2 = _line(level, LEVEL_CAP, LEVEL_BASE, LEVEL_MAXW, BOLDS)
    return unary_union([a, b]), (c1, c2)


def build(name=NAME, level=LEVEL):
    """Bar (personalised) + gymnast. Raises ValueError when the layout rules fail (personalize.py -> NEEDS_REVIEW)."""
    outline = bar_outline()
    cuts = cutouts()
    bar = outline.difference(cuts)
    eng, caps = text_geom(name, level)
    gym = gymnast()
    if not outline.buffer(-5.0).contains(eng):
        raise ValueError("engraving runs within 5 mm of the bar edge")
    if eng.intersects(cuts.buffer(3.0)):
        raise ValueError("engraving runs into a slot or screw hole")
    if eng.intersects(gym.buffer(3.0)):
        raise ValueError("engraving runs under the gymnast")
    if gym.intersects(cuts.buffer(3.0)):
        raise ValueError("gymnast covers a screw hole")
    glue = gym.intersection(outline.buffer(-1.0)).area
    if glue < 800.0:
        raise ValueError(f"glue overlap only {glue:.0f} mm^2")
    X0 = -W / 2
    parts = [
        Part("bar", MB, bar, engrave=eng, poses=[upright(X0, 0.0, 0.0)],
             note="Birch 3 mm bar: cut outline, 6 ribbon slots and 2 screw holes; engrave the name and level."),
        Part("gymnast", MG, gym, poses=[upright(X0, -tB, 0.0)],
             note="Walnut 3.2 split-leap gymnast (one piece). Glued over the bar's top edge."),
    ]
    info = dict(caps=caps, glue=glue)
    return parts, info


def components(gym):
    X0 = -W / 2
    comps = []
    # 2 screws (included) and 2 clear bumper dots behind the gymnast (included; she sits 3 mm off the wall)
    for x in (HOLE_X, W - HOLE_X):
        comps.append(Component(f"screw_head_{int(x)}", "cyl", (4.2, 1.6), "brushed_alu",
                               [Pose((X0 + x, -tB, HOLE_Y), (90, 0, 0))], note="included: #6 pan-head screw"))
    gx0, gy0, gx1, gy1 = gym.bounds
    gw, gh = gx1 - gx0, gy1 - gy0
    # body window / head window (fractions of the gymnast's box): the dot sits at the middle of the walnut there,
    # at least 5 mm inside her outline, so it hides behind the walnut
    for i, (fa, fb, ya, yb) in enumerate(((0.50, 0.62, 0.30, 0.80), (0.46, 0.58, 0.72, 1.0))):
        band = gym.intersection(G.rect((fb - fa) * gw, (yb - ya) * gh, gx0 + fa * gw, gy0 + ya * gh))
        core = max(G.polys(band.buffer(-5.0)), key=lambda q: q.area)
        pt = (core.centroid.x, core.centroid.y) if core.contains(core.centroid) else \
            (core.representative_point().x, core.representative_point().y)
        comps.append(Component(f"bumper_dot_{i + 1}", "cyl", (5.0, tB), "acrylic_clear",
                               [Pose((X0 + pt[0], 0.0, pt[1]), (90, 0, 0))],
                               note="included: clear bumper dot behind the gymnast"))
    # display props: the customer's own meet medals (NOT included, NOT in the BOM)
    medals = ["gold", "silver", "gold", "silver", "gold", "silver"]
    rib_len = [50.0, 44.0, 52.0, 46.0, 50.0, 42.0]
    y_rib = -(tB + 0.6)
    for i, x in enumerate(slot_xs()):
        X, L = X0 + x, rib_len[i]
        top = SLOT_Y + SLOT_W / 2 - 0.5
        zc = top - L - 22.0
        comps += [
            Component(f"customers_own_ribbon_{i + 1}", "box", (24.0, 0.8, L), f"ribbon_{i + 1}",
                      [Pose((X - 12.0, y_rib, top - L))], note="customer's own (not included)"),
            Component(f"customers_own_medal_loop_{i + 1}", "torus", (3.5, 1.1), f"medal_{medals[i]}",
                      [Pose((X, y_rib - 1.0, top - L - 1.0), (90, 0, 0))], note="customer's own"),
            Component(f"customers_own_medal_{i + 1}", "cyl", (21.0, 2.6), f"medal_{medals[i]}",
                      [Pose((X, y_rib + 0.6, zc), (90, 0, 0))], note="customer's own (not included)"),
            Component(f"customers_own_medal_rim_{i + 1}", "torus", (20.0, 1.4), f"medal_{medals[i]}",
                      [Pose((X, y_rib - 1.6, zc), (90, 0, 0))], note="customer's own"),
        ]
    return comps


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price=PRICE):
    """Unit cost for an order of n kits, one Ponoko order with its $50 floor."""
    fab = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(fab * n, PONOKO_MIN) / n + EXTRAS[0] + fee, fab


def margin(parts, price=PRICE, n=10):
    c, _ = unit_cost(parts, n, price)
    return (price - c) / price * 100, c


# ------------------------------------------------------------------ notes
HEAD = """Niche kit (2026-12, MODEL_QUEUE row 51, competitive gymnasts; build by 8 Mar 2027 for the spring meet and state season). Median used **$55** (build_priority_43, band US$30-80); ceiling +25% = $68.75. Price ${price} (+{over:.0f}% over the median), an estimate.

**Design.** Birch 3 mm bar {w:.0f} x {h:.0f} mm with rounded corners, 6 ribbon slots ({sl:.0f} x {sw:.0f} mm, {sp:.0f} mm pitch) and 2 screw holes; the name and the level engraved in Outfit SemiBold (geom.FONTS "clean_bold", OFL), emboldened (name {c1:.1f} mm caps, level {c2:.1f} mm caps). A walnut 3.2 split-leap gymnast ({gw:.0f} x {gh:.0f} mm) is glued over the bar's top edge ({ov:.0f} mm overlap, {glue:.0f} mm^2 of glue). Overall {w:.0f} x {oh:.0f} mm. The gymnast is traced from the concept image itself (walnut pixels segmented, perspective-corrected with the bar corners, smoothed, potrace; no Codex, no image API) and smoothed with a 1.6 mm open/close so every tip and web is >= 3 mm. No federation or brand marks. Measured narrowest engraved stroke: **{ms:.2f} mm**.

**Level line.** Personalised from a fixed list: LEVEL 1-10, XCEL BRONZE / SILVER / GOLD / PLATINUM / DIAMOND, ELITE. Long ones shrink to fit {lmw:.0f} mm (XCEL PLATINUM: {cpl:.1f} mm caps), never under 6 mm.

**Vendor split.** Ponoko only, one order and one shipment: the birch bar and the walnut gymnast (Pololu is closed to new laser projects through the end of 2026). **Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's prices** (Ponoko's birch / engraving prices are not verified); walnut at costing.py's walnut_3 ESTIMATE rate. Ponoko parts cost ${fab:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).

**Concept differences.** The bar is 3 mm birch (the concept's looks ~6 mm; 6 mm would add ~$6 of cut). The gymnast is {gw:.0f} mm wide, {gpct:.0f}% of the concept's ~362 mm; the name is {c1:.0f} mm caps against the concept's ~27 mm and the level line {c2:.0f} mm against ~18 mm (Step 0 budget). Slots are 30 x 5 mm (standard 7/8 in and 1 in medal ribbons fit); the concept's look ~40 mm. Fingers, the hair-tie, the ponytail's strand slit and the face profile are softened (3.2 mm smoothing); the open space between the ponytail and the back arm is a cut-out window, because the ponytail tip touches the arm at this size. The medals are plain discs (customer's own).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name + level -> `personalize.py --csv` writes the personalised bar file + packing slip | Store automation (`personalize.py`) | Only the bar changes per order; the gymnast never changes. Names that would drop under 6 mm letters, or strokes under 2 mm, go to NEEDS_REVIEW.csv |
| Cut + engrave the birch bar; cut the walnut gymnast; pack flat with the hardware bag | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint |
| Screws + anchors, glue sachet, bumper dots, mailer + card | Hardware supplier, drop-shipped to Ponoko (or Ponoko packs stock items) | Stock catalogue items |
| Glue the gymnast on, stick the bumper dots, screw to the wall | Customer (~10 min + 1 h glue) | The gymnast's lowest edge lines up 8 mm below the bar's top edge, centred 8 mm left of the bar's middle (card shows it) |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | If Ponoko will not pack third-party hardware, ship the hardware bag separately to the customer |
"""


@product
def gymnast_level_hanger():
    parts, info = build()
    bar, gym = parts
    ms = min_stroke(bar.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    gx0, gy0, gx1, gy1 = gym.shape.bounds
    oh = gy1
    c1, c2 = info["caps"]
    prod = Product(
        SLUG, "Gymnast Level Medal Hanger", PRICE, "award",
        f"Gymnastics medal hanger, {W:.0f} x {oh:.0f} mm ({W / 25.4:.1f} x {oh / 25.4:.1f} in), {tB + tG:.1f} mm "
        f"thick: birch bar with the gymnast's name and level engraved (\"{NAME}\" / \"{LEVEL}\") and 6 ribbon "
        f"slots, topped by a walnut split-leap gymnast silhouette. Screws to the wall. Medals not included.",
        parts, components=components(gym.shape), camera="wall", stand="wall", priority=1,
        hardware=["2 x pan-head screws #6 x 1 in + 2 plastic wall anchors",
                  "1 x wood-glue sachet (~3 ml)",
                  "2 x clear bumper dots 10 mm x 3 mm (behind the gymnast, keep her parallel to the wall)",
                  "Printed card: placement guide + level-up note"],
        assembly=[
            "Lay the birch bar face up on a flat table, slots at the bottom.",
            "Dry-fit the walnut gymnast over the top edge: her lowest edge sits 8 mm below the bar's top edge and "
            "she is centred 8 mm left of the bar's middle (use the placement card). Her feet should not cover "
            "either screw hole.",
            "Lift her off, spread a thin layer of glue on the strip of her back that overlaps the bar (stay 2 mm "
            "from her edges), press her back in place, wipe any squeeze-out and leave flat under a book for 1 hour.",
            "Stick the two clear bumper dots on her back: one behind her body, one behind her head. They rest on "
            "the wall and keep her parallel to it.",
            "Hold the hanger level on the wall, mark the two holes, drill and fit the anchors, and screw it up "
            "(do not over-tighten).",
            "Loop each medal's ribbon through a slot from behind so the medal hangs in front of the bar. Standard "
            "7/8 in and 1 in medal ribbons fit.",
        ],
        sample_text=f"{NAME} / {LEVEL}",
        personalization=f"Name (1-10 letters, {NAME_CAP:.0f} mm caps; names wider than {NAME_MAXW:.0f} mm shrink to fit, never under 6 mm) "
                        "and level from a list: LEVEL 1-10, XCEL BRONZE/SILVER/GOLD/PLATINUM/DIAMOND, ELITE.",
    )
    prod._hw_cost = HW_COST
    m10, c10 = margin(parts)
    m1, c1u = margin(parts, n=1)
    _, fab = unit_cost(parts, 10)
    rows = cost_rows(parts)
    cpl = fit_cap("XCEL PLATINUM", LEVEL_CAP, LEVEL_MAXW)
    worst = min((margin(build(n, lv)[0])[0], n, lv) for n in WORST_NAMES for lv in ("XCEL PLATINUM", "LEVEL 6"))
    mw, wn, wl = worst
    table = "\n".join(f"| {r['part']} | {r['material']} | {r['sqin']:.1f} | {r['cut_in']:.1f} | {r['eng_sqin']:.2f} | "
                      f"${r['mat'] + r['cut'] + r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        HEAD.format(price=PRICE, over=(PRICE / MEDIAN - 1) * 100, w=W, h=H, sl=SLOT_L, sw=SLOT_W, sp=SLOT_PITCH,
                    c1=c1, c2=c2, gw=gx1 - gx0, gh=gy1 - gy0, ov=OVERLAP, glue=info["glue"], oh=oh, ms=ms,
                    lmw=LEVEL_MAXW, cpl=cpl, fab=fab, gpct=(gx1 - gx0) / 362 * 100)
        + "\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n"
          "| Part | Material | Sheet sq in | Cut in | Engrave sq in (billed) | $ |\n|---|---|---|---|---|---|\n"
        + table
        + f"\n\nFabrication ${fab:.2f}/unit + EXTRAS ${EXTRAS[0]:.2f} + card fee. Batch 10: unit cost ${c10:.2f}, "
          f"margin **{m10:.1f}%** at ${PRICE}. Single unit (whole $50 floor): ${c1u:.2f}, margin {m1:.1f}%. "
          f"Worst case over test names ({', '.join(WORST_NAMES)}) x (XCEL PLATINUM, LEVEL 6): {wn} / {wl}, "
          f"margin {mw:.1f}%. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod
