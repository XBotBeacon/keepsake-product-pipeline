"""Niche kit (2026-12, dogs in weddings): dog-of-honor sign that hangs from the dog's collar on a satin ribbon.

Concept: 09_Ideabook/image_queue/out/concept/dog-of-honor-sign/main.png - a light birch stadium-shaped (rounded
ends) sign, ~200 x 90 mm, a walnut paw print (one pad + four separate toe beans) glued on at the left, "HERE COMES
/ THE BRIDE" engraved in heavy rounded dark caps on the right, a ribbon hole near each top corner and a white
satin ribbon loop rising from them.

Distinct from cat-sign-dog (dog-silhouette house sign), custom-collar-tag (metal ID tag) and wedding-welcome-sign
(easel acrylic welcome sign): this is a light ceremony sign the dog wears down the aisle.

Parts (one board + five overlay pieces):
  sign      birch 3, 200 x 90 mm stadium, two 7 mm ribbon holes, engraved phrase (2 lines, bold caps).
  pad       walnut 3.2, main paw pad, glued on.
  toe x4    walnut 3.2, toe beans, glued on round the pad (printed 1:1 placement card).
Hardware: 60 cm of 5/8 in (16 mm) white satin ribbon, wood-glue sachet, printed placement card, flat mailer.
Vendor: Ponoko only (2026-12-15, recost_47 (b)): sign and paw pieces on ONE Ponoko order, one $50 floor.

Phrase is an order field (PHRASES). World: sign centred on x = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as R
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product
from r10_art import chaikin
from shapely.geometry import Polygon

SLUG = "dog-of-honor-sign"
MAT_B, MAT_W = "birch_3", "walnut_3"
tb, tw = T(MAT_B), T(MAT_W)

W, H = 200.0, 90.0
HOLE_R = 3.5                                   # 7 mm ribbon holes (5/8 in satin gathers through)
HOLES = ((24.0, 75.5), (W - 24.0, 75.5))       # concept: just inside the rounded ends, near the top
FONT = "clean_bold"                            # Outfit SemiBold (OFL), rounded heavy sans like the concept
BOLD = 0.55                                    # faux-bold offset (mm) -> ~3 mm stems, concept-heavy
TEXT_CX, TEXT_MAXW = 120.0, 112.0 / 0.84
CAP, PITCH = 15.5, 23.5                        # 2-line block; pitch = baseline to baseline
COND = 0.84                                    # horizontal condense: the concept face is narrower than Outfit
TOE_K, TOE_OUT = 0.9, 1.3
PAW_C = (39.5, 27.0)                           # pad centre on the sign (concept)

PHRASES = {                                    # order field "phrase": key -> engraved lines
    "bride": ("HERE COMES", "THE BRIDE"),
    "humans": ("MY HUMANS ARE", "GETTING MARRIED"),
    "dog_of_honor": ("DOG OF", "HONOR"),
    "ring_security": ("RING", "SECURITY"),
}
DEFAULT = "bride"

RIBBON_COST, GLUE_COST, BOX_COST = 0.10, 0.30, 1.20   # ESTIMATES: 60 cm satin off a 100 yd roll; sachet; mailer+card
PRICE = 34.0
RHO_BIRCH, RHO_WALNUT = 0.68, 0.64             # g/cm3 (Baltic birch ply, black walnut)


# ------------------------------------------------------------------ geometry (sign coords, lower-left 0,0)
def sign_body():
    return G.rrect(W, H, H / 2 - 0.01, 0.0, 0.0, res=48)


def sign_shape():
    return sign_body().difference(unary_union([G.circle(x, y, HOLE_R, 32) for x, y in HOLES]))


def paw_pieces():
    """Pad + four toe beans traced by hand from the concept (pixel positions converted to mm on the sign):
    a tall, asymmetric pad (rounded apex top-left, bulging lobe bottom-right) and four ovals fanned round its
    upper-left, the whole print leaning ~15 deg left. Returns [pad, toe1..toe4] in sign coords."""
    px = [(225, 197), (262, 201), (300, 224), (334, 259), (352, 300), (350, 338), (331, 360), (292, 366),
          (252, 374), (212, 395), (172, 408), (140, 401), (125, 372), (127, 322), (144, 266), (178, 220), (204, 202)]
    pad = Polygon(chaikin([((x - 240) * 0.14, (300 - y) * 0.175) for x, y in px], 4, closed=True)).buffer(0)
    toes = [G.ellipse(-22.0, 10.5, 7.6, 10.4, 64, 6), G.ellipse(-15.0, 29.8, 7.6, 10.8, 64, 20),
            G.ellipse(0.0, 35.4, 6.7, 11.6, 64, 8), G.ellipse(12.8, 23.3, 6.3, 10.8, 64, -15)]
    c = pad.centroid
    fixed = []
    for tt in toes:                          # open the gaps a little (concept shows ~3 mm of birch between beans)
        q = tt.centroid
        d = math.hypot(q.x - c.x, q.y - c.y)
        tt = affinity.scale(tt, TOE_K, TOE_K, origin=q)
        fixed.append(affinity.translate(tt, (q.x - c.x) / d * TOE_OUT, (q.y - c.y) / d * TOE_OUT))
    return [affinity.translate(g, *PAW_C) for g in [pad] + fixed]


def lines_for(key):
    return PHRASES[key]


def text_engrave(key=DEFAULT):
    l1, l2 = lines_for(key)
    yc = H / 2
    b1, b2 = yc + PITCH / 2 - CAP / 2 + 0.0, yc - PITCH / 2 - CAP / 2
    g1, f1 = R.fit_text(l1, FONT, CAP, TEXT_CX, b1, TEXT_MAXW)
    g2, f2 = R.fit_text(l2, FONT, CAP, TEXT_CX, b2, TEXT_MAXW)
    f = min(f1, f2)
    if f < 1.0:                                # same cap height on both lines
        g1, _ = R.fit_text(l1, FONT, CAP * f, TEXT_CX, yc + PITCH * f / 2 - CAP * f / 2, 1e9)
        g2, _ = R.fit_text(l2, FONT, CAP * f, TEXT_CX, yc - PITCH * f / 2 - CAP * f / 2, 1e9)
    g = unary_union([g1, g2])
    g = affinity.scale(g, COND, 1.0, origin=(TEXT_CX, 0)).buffer(BOLD, quad_segs=6)
    return g, CAP * f


def min_stroke(g, lo=0.5, hi=6.0):
    """Largest stroke width d such that a morphological opening with a d-diameter disk leaves every stroke
    (only corners round off: Hausdorff distance <= d/2). Strokes thinner than d would vanish entirely."""
    def ok(d):
        r = d / 2
        op = g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
        return op.hausdorff_distance(g) <= r * 1.0 + 0.05
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


def weight_g(key=DEFAULT):
    s = sign_shape()
    eng, _ = text_engrave(key)
    vb = (s.area * tb - eng.intersection(s).area * 0.3) / 1000.0
    vw = sum(p.area for p in paw_pieces()) * tw / 1000.0
    ribbon = 0.6 * 16 * 0.15 * 1.4 / 1000 * 1000      # 60 cm x 16 mm x 0.15 mm polyester satin ~1.4 g/cm3
    return vb * RHO_BIRCH + vw * RHO_WALNUT + ribbon


# ------------------------------------------------------------------ 3D ribbon
def _euler_xyz(R):
    """Blender XYZ euler (deg) of a 3x3 rotation given as columns [x, y, z]."""
    r = lambda i, j: R[j][i]
    b = math.asin(max(-1.0, min(1.0, -r(2, 0))))
    a = math.atan2(r(2, 1), r(2, 2))
    c = math.atan2(r(1, 0), r(0, 0))
    return tuple(math.degrees(v) for v in (a, b, c))


def _norm(v):
    L = math.sqrt(sum(c * c for c in v))
    return tuple(c / L for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _strip(name, p0, p1, width, roll, thick=0.45, ext=0.5, mat="paper"):
    """Flat ribbon segment p0 -> p1. roll 0 = ribbon width along world Y (arch), 90 = along world X
    (lying on the sign face)."""
    t = _norm(tuple(p1[i] - p0[i] for i in range(3)))
    ph = math.radians(roll)
    wv = (math.sin(ph), math.cos(ph), 0.0)
    d = sum(wv[i] * t[i] for i in range(3))
    y = _norm(tuple(wv[i] - d * t[i] for i in range(3)))
    x = _cross(y, t)
    rot = _euler_xyz([x, y, t])
    L = math.dist(p0, p1) + 2 * ext
    o = tuple(p0[i] - t[i] * ext - x[i] * thick / 2 - y[i] * width / 2 for i in range(3))
    return Component(name, "box", (thick, width, L), mat, [Pose(o, rot)])


def ribbon_comps():
    """White satin loop: the ribbon comes up out of each hole on the front face, folds over the top edge,
    twists and rises into an arch above the sign (width front-to-back), knotted behind each hole."""
    xl = -W / 2
    (hx0, hz), (hx1, _) = HOLES
    x0, x1 = xl + hx0, xl + hx1
    edge_z = H / 2 + math.sqrt((H / 2) ** 2 - (H / 2 - hx0) ** 2)      # sign top edge above the hole
    yf, yc = -0.35, tb / 2
    # control path (x, y, z, roll, width): hole -> up the front face -> over the top edge (twisting) -> arch
    # (cubic Bezier, peak left of centre as in the concept) -> mirror down into the right hole
    def tail(x, sgn):
        return [(x, yf, hz - 1.0, 90.0, 7.0), (x, yf, hz + 3.0, 90.0, 7.5), (x, yf, edge_z - 2.0, 90.0, 9.0),
                (x + sgn * 0.5, yf - 0.8, edge_z + 2.5, 80.0, 11.0),
                (x + sgn * 1.5, yc - 2.5, edge_z + 8.0, 78.0, 13.5)]
    P = [(x0 + 3, edge_z + 14), (x0 - 6, edge_z + 80), (x1 - 34, edge_z + 62), (x1 - 3, edge_z + 14)]
    arch = []
    for i in range(1, 24):
        u = i / 24
        k = ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3)
        roll = 25.0 + 50.0 * abs(2 * u - 1) ** 1.5          # broad face toward the viewer on the sides
        arch.append((sum(k[j] * P[j][0] for j in range(4)), yc - 2.0, sum(k[j] * P[j][1] for j in range(4)),
                     roll, 15.0))
    path = tail(x0, 1) + arch + list(reversed(tail(x1, -1)))
    for _ in range(3):                       # Chaikin smoothing on all five channels, ends kept
        q = [path[0]]
        for a, b in zip(path, path[1:]):
            q.append(tuple(0.75 * a[j] + 0.25 * b[j] for j in range(5)))
            q.append(tuple(0.25 * a[j] + 0.75 * b[j] for j in range(5)))
        q.append(path[-1])
        path = q
    comps = []
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        comps.append(_strip(f"ribbon_{i:03d}", a[:3], b[:3], (a[4] + b[4]) / 2, (a[3] + b[3]) / 2, ext=0.25))
    for k, hx in enumerate((x0, x1)):
        comps.append(Component(f"ribbon_thru_{k}", "cyl", (HOLE_R - 0.3, tb + 1.0), "paper",
                               [Pose((hx, tb + 0.5, hz), (90, 0, 0))]))
        comps.append(Component(f"ribbon_knot_{k}", "cyl", (4.6, 3.0), "paper",
                               [Pose((hx, tb + 3.5, hz), (90, 0, 0))]))
    return comps


costing.EXTRAS.setdefault(SLUG, (round(RIBBON_COST + GLUE_COST + BOX_COST, 2),
                                 "60 cm white satin ribbon 5/8 in, wood-glue sachet, placement card, flat mailer"))


NOTES = """Ceremony sign for a dog of honor / ring-bearer dog: it hangs from the dog's collar on a white satin ribbon, so it is one 3 mm birch board ({wt:.0f} g with the paw and ribbon). Niche: dogs in weddings, engagement shoot through wedding day; the market is mostly chalkboard or printed signs, light engraved wood is rare. Niche price $20-45 (estimate), median ~$32; our price ${price:.0f} (ESTIMATE).

Size: {w:.0f} x {h:.0f} mm stadium, 3 mm birch + 3.2 mm walnut paw overlay (6.2 mm at the paw).

Lettering: {cap:.1f} mm caps, Outfit SemiBold (OFL) offset {bold} mm (measured minimum stroke {ms:.2f} mm), dark engraving on birch.

Phrase is an order field: {phrases}. Every phrase keeps the same cap height on both lines, >= 6 mm caps and >= 2 mm strokes (checked in BUILD_NOTES).

Paw print: drawn procedurally from the concept (spline pad with a scalloped base + four oval toe beans, leaning ~15 deg left as in the concept); the pieces are simple convex shapes, so a traced Codex drawing would add nothing.

How it differs from the concept: the concept board looks ~6 mm thick; this is 3 mm birch to keep it light on a collar (and 6 mm would add ~$3 of cut cost). Ribbon holes are 7 mm round holes like the concept, with the 5/8 in satin gathered through and knotted behind.

**Vendor split: Ponoko only, one order.** Birch sign (Baltic birch 3 mm, cut + engrave) and the five walnut 3.2 mm paw pieces (cut only) all at **Ponoko** on a single order, so there is one $50 order floor for the whole kit and no second vendor or cross-shipping. Pololu is closed to new laser projects through the end of 2026. costing.py has no Ponoko route, so it prices every part at its Pololu-route rates as the Ponoko proxy (walnut rate ESTIMATE); ESTIMATE until a real Ponoko quote. Laser cost is $12.69 a unit, so a batch of 10 is $126.90 and the floor does not bind (it binds below 4 units per order). At batch 10: unit cost $15.58, **54.2%** margin at $34 (recost_47 scenario (b)); a qty-1 order pays the whole $50 floor. No paint, no stain, no finishing.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Phrase choice -> files | Andrew (one-time) | Four phrase files are pre-generated; the order field picks one, no per-order editing |
| Cut + engrave birch sign, cut walnut paw (5 pieces), pack flat | Fabricator (Ponoko, one order) | All parts on one order (one $50 floor; batch 4+ signs per order); no finishing |
| Ribbon, glue sachet, printed 1:1 placement card | Hardware supplier drop-ship to Ponoko (or the packer) | Card shows the paw layout at full size |
| Glue paw, thread ribbon, tie to collar | Customer (5 minutes + 1 hour cure, no tools) | |
"""


def build(key=DEFAULT):
    eng, cap = text_engrave(key)
    xl = -W / 2
    pieces = paw_pieces()
    names = ["pad", "toe_1", "toe_2", "toe_3", "toe_4"]
    parts = [Part("sign", MAT_B, sign_shape(), engrave=eng, poses=[upright(xl, tb, 0.0)], engrave_render="eng_dark",
                  note="Birch 3 sign; engrave the phrase on the top (front) face, solid fill, dark pass. Two 7 mm "
                       "ribbon holes.")]
    for nm, g in zip(names, pieces):
        parts.append(Part(nm, MAT_W, g, poses=[upright(xl, 0.0, 0.0)],
                          note="Walnut 3.2 paw piece, cut only; glued on the sign front using the placement card."))
    return parts, ribbon_comps(), cap


@product
def dog_of_honor_sign():
    parts, comps, cap = build(DEFAULT)
    eng, _ = text_engrave(DEFAULT)
    ms = min_stroke(eng)
    l1, l2 = PHRASES[DEFAULT]
    prod = Product(
        SLUG, "Dog of Honor Wedding Sign", PRICE, "wedding",
        f"Dog-of-honor wedding sign, {W:.0f} x {H:.0f} mm, light birch with rounded ends, a walnut paw print and "
        f"\"{l1} {l2}\" engraved in bold letters; hangs from the dog's collar on a white satin ribbon "
        f"(~{weight_g():.0f} g).",
        parts, components=comps, camera="front_3q", stand="table", lean=9.0, priority=1,
        hardware=["1 x 60 cm white satin ribbon, 5/8 in (16 mm), pre-cut", "1 x wood-glue sachet (5 ml)",
                  "1 x printed card: 1:1 paw placement guide + tying instructions"],
        assembly=[
            "Lay the sign face up on the placement card so its outline matches. Glue the big walnut pad, then the "
            "four toe beans, on the printed shapes (a thin film of glue; wipe any squeeze-out). Weigh it down for "
            "1 hour.",
            "Push one end of the ribbon through the left hole from the front and tie a double knot behind. Do the "
            "same at the right hole, leaving a loop of the length you want.",
            "Tie the middle of the loop to the dog's collar (or slip the loop over the collar) so the sign hangs "
            "at the chest, words facing out. It weighs about 40 g; check that the dog "
            "is relaxed with it before the ceremony.",
        ],
        sample_text=f"{l1} / {l2}",
        personalization=("phrase (order field, pick one): " +
                         "; ".join(f"{k} = \"{' '.join(v)}\"" for k, v in PHRASES.items())),
    )
    prod._hw_cost = RIBBON_COST + GLUE_COST
    c10 = R.cost_per_unit(prod, 10, PRICE, box=BOX_COST)
    prod.process_notes = (NOTES.format(wt=weight_g(), price=PRICE, w=W, h=H, cap=cap, bold=BOLD, ms=ms,
                                       phrases=", ".join(f"\"{' '.join(v)}\"" for v in PHRASES.values()))
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c10:.2f}, margin "
                            f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE:.0f}.\n\n" + TOUCH)
    return prod
