"""Niche kit (2026-12, Pastor and ministry appreciation; peaks in Pastor Appreciation Month, October 2027, build by
July 2027; bought by congregations as a group gift): Pastor appreciation plaque.

Concept: 09_Ideabook/image_queue/out/concept/pastor-appreciation-plaque/main.png: a walnut arch frame (straight
sides, round arch on top) over a birch panel; the walnut top band carries a simple Latin cross drawn as a walnut
outline around a cut-out cross (birch shows inside), whose stem runs down into the birch window. Engraved in a bold
rounded sans, centred: "Pastor Michael Reed" / "Thank you for 15 years" / "Grace Community Church". The concept
stands in a slot-in stand (dropped here, see Step 0 in BUILD_NOTES).

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  panel   birch 3, 250 x 200 mm arch: the back layer; the three engraved lines (top face) show through the window.
  frame   walnut 3.2, 250 x 200 mm arch with an arched window and the cross outline / cross cut-out at the top.
Customer glues the walnut frame onto the birch panel (outlines match), sticks the sawtooth hanger and felt dots on
the back, or stands it on the clear plate stand. Nothing is assembled by us. Non-denominational: a plain Latin
cross only, no other symbols or scripture.

World: plaque centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Part, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "pastor-appreciation-plaque"
NAME = "Pastor Michael Reed"
MESSAGE = "Thank you for 15 years"
CHURCH = "Grace Community Church"

MF, MP = "walnut_3", "birch_3"
tf, tp = T(MF), T(MP)
FONT = "clean_bold"          # Outfit SemiBold (OFL): bold rounded geometric sans, close to the concept's lettering

# ------------------------------------------------------------------ dimensions (mm)
W, H = 250.0, 200.0          # pre-screen simplification of the concept's ~280 x 220 (same 1.25 : 1 proportion)
SIDE_H = 88.0                # straight sides; a half-ellipse (a = W/2, b = H - SIDE_H) on top
CORNER = 5.0                 # bottom corner radius
RIM = 16.0                   # walnut rim left / right / bottom
TOP_BAND = 30.0              # walnut band at the top centre (window top = H - TOP_BAND)
WIN_SIDE_H = SIDE_H          # window straight sides end at the same height as the outer sides
WIN_CORNER = 4.0
# cross (outer = walnut outline, inner = cut-out showing birch); smaller than the concept, as suggested
CR_W, CR_H = 50.0, 66.0      # outer overall width / height
CR_BAR = 18.0                # outer bar width
CR_ARM_Y = 0.30              # crossbar centre, as a fraction of the height from the top
CR_LINE = 4.5                # walnut outline width (inner bar = 9 mm)
CR_TOP_GAP = 12.0            # cross top below the arch top
CR_R = 1.0                   # corner radius of the inner cut-out (outer corners stay crisp like the concept)

# ------------------------------------------------------------------ text (Step 0: below concept scale)
NAME_CAP, MSG_CAP, CH_CAP = 12.0, 9.0, 9.0       # design caps (shrink to fit the widths)
NAME_W, MSG_W, CH_W = 176.0, 170.0, 176.0        # max text widths
NAME_MAX, MSG_MAX, CH_MAX = 28, 32, 34           # characters (personalization.json mirrors these)
MIN_NAME_CAP, MIN_MSG_CAP, MIN_CH_CAP = 8.0, 6.0, 6.0
GAP_12, GAP_23 = 6.5, 5.5    # ink gaps between lines (> 4 mm so each line bills as its own box)
MIN_CAP, MIN_STROKE, MIN_WEB = 6.0, 2.0, 2.0
BOLDS = (0.0, 0.15, 0.3, 0.45, 0.6, 0.75)
ENGRAVE_BUDGET = 11.0        # sq in of billed engraving boxes per order (Step 0 at the chosen price)
TEXT_CLEAR = 6.0             # text kept this far inside the visible birch (window minus cross outline)

PRICE = 79
HW_COST = 1.20   # ESTIMATE: wood-glue sachet 0.30, self-adhesive sawtooth hanger 0.20, 4 felt dots 0.20,
#                  small clear acrylic plate stand 0.50 (bulk)
BOX = 1.90       # ESTIMATE: flat kraft mailer ~280 x 230 mm with card stiffener + printed card
EXTRAS = (round(HW_COST + BOX, 2),
          "glue sachet, self-adhesive sawtooth hanger, 4 felt dots, clear plate stand, 280 x 230 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ outline
def _arch(x0, y0, w, side_h, top, corner):
    """Straight-sided arch: rectangle x0..x0+w, y0..y0+side_h, with a half-ellipse up to y = top."""
    cx, a, b = x0 + w / 2, w / 2, top - (y0 + side_h)
    pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + side_h)]
    n = 180
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((cx + a * math.cos(t), y0 + side_h + b * math.sin(t)))
    pts.append((x0, y0 + side_h))
    g = Polygon(pts).buffer(0)
    return g.buffer(-corner, join_style=1).buffer(corner, join_style=1)


def arch_shape():
    return _arch(0.0, 0.0, W, SIDE_H, H, CORNER)


def window_shape():
    return _arch(RIM, RIM, W - 2 * RIM, WIN_SIDE_H - RIM, H - TOP_BAND, WIN_CORNER)


def _latin_cross(cx, top, w, h, bar, arm_y):
    stem = box(cx - bar / 2, top - h, cx + bar / 2, top)
    ay = top - h * arm_y
    arm = box(cx - w / 2, ay - bar / 2, cx + w / 2, ay + bar / 2)
    return unary_union([stem, arm])


def cross_outer():
    return _latin_cross(W / 2, H - CR_TOP_GAP, CR_W, CR_H, CR_BAR, CR_ARM_Y)


def cross_inner():
    g = cross_outer().buffer(-CR_LINE, join_style=2)
    return g.buffer(-CR_R, join_style=1).buffer(CR_R, join_style=1)


def visible_birch():
    """Birch seen through the frame: the window minus the cross outline, plus the cross cut-out. Window slivers
    under 3 mm (between the cross arms and the window arc) are closed so no thin walnut or birch strip remains."""
    win = window_shape().difference(cross_outer())
    win = win.buffer(-1.5, join_style=1).buffer(1.5, join_style=1)
    return win


def frame_shape():
    g = arch_shape().difference(visible_birch()).difference(cross_inner())
    g = g.buffer(-1.05, join_style=1).buffer(1.05, join_style=1)        # no walnut neck under 2.1 mm
    g = max(G.polys(g), key=lambda q: q.area)
    return g.simplify(0.02).buffer(0)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.4, hi=2.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses nothing
    but corner tips (< 0.6 mm^2 pieces). Same test as kit_shubh_griha_nameplate / kit_family_recipe_plaque."""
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


def _clean(s, what):
    s = " ".join((s or "").split())
    if not s:
        raise ValueError(f"{what} is empty")
    return s


def text_geom(name, message, church, k=1.0):
    name, message, church = _clean(name, "name line"), _clean(message, "message line"), _clean(church, "church line")
    l1, c1 = _bold_line(name, NAME_CAP * k, NAME_W, MIN_NAME_CAP)
    l2, c2 = _bold_line(message, MSG_CAP * k, MSG_W, MIN_MSG_CAP)
    l3, c3 = _bold_line(church, CH_CAP * k, CH_W, MIN_CH_CAP)
    # lines stacked from the top of the free field (under the cross), pitch = cap + descender room + gap
    blocks = [(l1, c1), (l2, c2), (l3, c3)]
    gaps = [GAP_12, GAP_23]
    field_top = cross_outer().bounds[1] - 13.0     # first cap line hangs 13 mm under the cross (as in the concept)
    # line pitch: cap + descender room (0.28 cap) + gap
    hts = [c * 1.28 for _, c in blocks]
    total = sum(hts) + sum(gaps)
    top = field_top
    out = []
    for i, (g, c) in enumerate(blocks):
        base = top - c                     # baseline: caps sit on it, descenders go 0.28 cap below
        out.append(affinity.translate(g, W / 2, base))
        top -= hts[i] + (gaps[i] if i < len(gaps) else 0.0)
    eng = unary_union(out).simplify(0.03, preserve_topology=True).buffer(0)
    return eng, (c1, c2, c3)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, message=MESSAGE, church=CHURCH):
    panel = arch_shape()
    frame = frame_shape()
    k = 1.0
    for _ in range(25):
        eng, caps = text_geom(name, message, church, k)
        eng_sqin = costing.engrave_sqin(eng)
        if eng_sqin <= ENGRAVE_BUDGET:
            break
        k *= min(0.985, (ENGRAVE_BUDGET / eng_sqin) ** 0.7)
    if eng_sqin > ENGRAVE_BUDGET:
        raise ValueError(f"engraving bills {eng_sqin:.1f} sq in > {ENGRAVE_BUDGET} sq in budget: shorten the lines")
    field = visible_birch().buffer(-TEXT_CLEAR)
    if not field.contains(eng):
        raise ValueError(f"engraving runs within {TEXT_CLEAR} mm of the walnut frame or the cross")
    parts = [
        Part("panel", MP, panel, engrave=eng, poses=[upright(-W / 2, 0.0, 0.0)],
             note="Birch 3 back panel, full arch outline. Name, message and church lines engraved (top face)."),
        Part("frame", MF, frame, poses=[upright(-W / 2, -tp, 0.0)],
             note="Walnut 3.2 arch frame with the window and the cross cut-out. Cut only (no engraving). Glue onto "
                  "the engraved face of the birch panel, outlines matching."),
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


LONG = ("Reverend Jonathan Whitfield", "Thank you for 25 faithful years", "New Hope Community Baptist Church")

NOTES = """Niche list: Pastor and ministry appreciation (build_priority_43 rank 26, NEEDS-SIMPLIFY). Market US$30-80 (group gift budget). Pre-screen price $64; built at **${price}** (see Step 0: $64 cannot carry the two-tone frame and readable text at 50%). An estimate.

**Design.** Birch 3 back panel {w:.0f} x {h:.0f} mm arch (straight sides, half-ellipse top) with a walnut 3.2 frame of the same outline glued on it: {rim:.0f} mm rim left, right and bottom, {band:.0f} mm band at the top, and a plain Latin cross ({cw:.0f} x {ch:.0f} mm) drawn as a {cl} mm walnut outline around a cut-out cross, its stem running down into the window. Engraved on the birch: "{name}" ({c1:.1f} mm caps) / "{msg}" ({c2:.1f} mm) / "{church}" ({c3:.1f} mm) in Outfit SemiBold (geom.FONTS "clean_bold", OFL). Measured narrowest engraved stroke **{ms:.2f} mm**, narrowest walnut web **{mw:.2f} mm**. Billed engraving {eng:.2f} sq in (budget {bud} sq in, enforced per order).

**Display.** No slot-in stand (pre-screen simplification): a self-adhesive sawtooth hanger and felt dots for the wall, and a stock clear plate stand for a desk or shelf.

**Vendor.** Ponoko only, one order (Pololu is closed to new laser projects through 2026). Costed at costing.py's Pololu-route rates (walnut_3 ESTIMATE) as a stand-in for Ponoko's own prices, which are not verified. Ponoko parts cost ${v:.2f} a unit, far above the $5 at which the $50 floor binds at batch 10.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name, message and church lines -> `personalize.py --csv` writes the personalised birch panel file + packing slip | Store automation (`personalize.py`) | Only the panel changes per order. Long lines shrink to fit; letters under the floors (8 / 6 / 6 mm), strokes under 2 mm or engraving over the 11 sq in budget go to NEEDS_REVIEW.csv |
| Cut + engrave the birch panel; cut the walnut frame | Fabricator: Ponoko (one order, both parts) | Off the laser finished; no stain, paint or sealer |
| Glue sachet, sawtooth hanger, felt dots, plate stand, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the frame on the panel; stick on the hanger and felt dots | Customer (~5 min + 1 h glue) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately |
"""


@product
def pastor_appreciation_plaque():
    parts, caps, eng_sqin = build()
    panel, frame = parts
    ms = min_stroke(panel.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    from export import min_web
    mw = min_web(frame.shape)
    assert mw >= MIN_WEB, f"walnut web {mw:.2f} mm < {MIN_WEB} mm"
    depth = tf + tp
    prod = Product(
        SLUG, "Pastor Appreciation Plaque", PRICE, "faith",
        f"Pastor appreciation plaque, {W:.0f} x {H:.0f} x {depth:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): a "
        f"walnut arch frame with a cut-out Latin cross over a birch panel engraved \"{NAME}\", \"{MESSAGE}\" and "
        f"\"{CHURCH}\". Hangs on the wall or stands on the included clear plate stand.",
        parts, components=[], camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "Self-adhesive sawtooth picture hanger",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Small clear acrylic plate stand (desk / shelf display)"],
        assembly=[
            "Lay the birch panel engraved side up. Set the walnut frame on it so the two arch outlines line up all "
            "round; the engraving shows through the window and the birch through the cross.",
            "Lift the frame and spread a thin layer of glue on its back, keeping 3 mm clear of the window and cross "
            "edges. Press it back in place, wipe off any squeeze-out, lay a book on top for 1 hour.",
            "To hang: stick the sawtooth hanger on the back, centred, about 25 mm below the top of the arch, and the "
            "felt dots on the back corners. To stand: set it on the clear plate stand.",
            "Indoors only: it is unfinished wood. Dust with a dry cloth.",
        ],
        sample_text=f"{NAME} / {MESSAGE} / {CHURCH}",
        personalization=f"Name line (up to {NAME_MAX} characters, e.g. Pastor Michael Reed), message line (up to "
                        f"{MSG_MAX} characters, e.g. Thank you for 15 years) and church line (up to {CH_MAX} "
                        "characters, e.g. Grace Community Church), engraved as typed (mixed case). Long lines "
                        "shrink to fit.",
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
        NOTES.format(price=PRICE, w=W, h=H, rim=RIM, band=TOP_BAND, cw=CR_W, ch=CR_H, cl=CR_LINE, name=NAME,
                     msg=MESSAGE, church=CHURCH, c1=caps[0], c2=caps[1], c3=caps[2], ms=ms, mw=mw, eng=eng_sqin,
                     bud=ENGRAVE_BUDGET, v=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n{tbl}\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Long text "
          f"(\"{LONG[0]}\" / \"{LONG[1]}\" / \"{LONG[2]}\", caps {lcaps[0]:.1f} / {lcaps[1]:.1f} / {lcaps[2]:.1f} mm, "
          f"{leng:.2f} sq in): batch 10 ${cl10:.2f}, margin {(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n"
          + TOUCH)
    return prod
