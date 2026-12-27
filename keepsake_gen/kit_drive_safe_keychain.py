"""Niche-list kit (2026-12): new-driver keychain, "DRIVE SAFE" / "LOVE, DAD" (MODEL_QUEUE row 61).

Concept: 09_Ideabook/image_queue/out/concept/drive-safe-keychain/main.png - a walnut rounded-rectangle key tag
with a birch top layer (an even walnut edge showing all round), a ring hole at the left end through both layers,
two lines of bold sans engraved on the birch, on a steel split ring with a plain car key.
Niche (build_priority_43 row 9): new drivers / first car, US$8-25 each.

READABILITY REBUILD (2026-12-15, coordinator option 1). The first build (70 x 30 mm, mixed case at 7 mm) closed up:
with engraved strokes >= 2 mm, the "e" eye filled in and letters almost touched. Rules now: strokes >= 2 mm AND
every inner gap (counters, slots, letter spacing, line spacing) >= 1.5 mm. Three stacked bars (E, B, S, 8) need
3 x 2.05 + 2 x 1.5 = ~9.2 mm of letter height, and lowercase would need a 9 mm x-height, so the text is ALL CAPS at
9.3 mm (G only opens to 1.5 mm at 9.3), set letter by letter with a 1.6 mm gap. Outfit's A has a triangular
counter that only reaches 1.5 mm at 10 mm caps, so A is our own flat-topped A (counter ~1.8 mm). "4", "&", "!"
and "?" cannot open to 1.5 mm at this size and are not offered. No condensing (it narrows counters); a line that does not
fit the text width raises -> NEEDS_REVIEW (about 10 characters).

Two laser parts + one bought split ring:
  base   walnut 3.2 mm, 98 x 32 mm, R6 corners, 5.5 mm ring hole. Cut only.
  face   Baltic birch 3 mm, 94 x 28 mm, R4 corners (2 mm walnut edge showing), 6.0 mm hole over the walnut's
         5.5 mm hole. Two lines engraved. Glued on the base by the customer.
  ring   bought 25 mm nickel-plated steel split ring.

Vendor: Ponoko only, both parts on one order (one $50 floor). costing.py has no Ponoko route; its Pololu-route
rates are the Ponoko proxy (walnut rate ESTIMATE).

World: the tag lying flat on a table, mm, z up, front toward -Y; the key to its left.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as RC
import r13_xmas_a as XA
from model import Component, Part, Pose, Product
from products import product

SLUG = "drive-safe-keychain"
LINE1, LINE2 = "DRIVE SAFE", "LOVE, DAD"
FONT = "clean_bold"             # Outfit SemiBold (OFL): bold geometric sans like the concept
STROKE = 2.05                   # target engraved stroke (rule >= 2.0 mm)
GAP = 1.5                       # rule: every unengraved gap inside the text >= 1.5 mm
BASE_MAT, FACE_MAT = "walnut_3", "birch_3"
TB, TF = 3.2, 3.0               # walnut / birch thickness
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ012356789 ,.'-"   # no 4 & ! ? (gaps cannot open to 1.5 mm at this size)

# ------------------------------------------------------------------ layout (tag-local mm, centred on the origin)
W, H, R = 98.0, 32.0, 6.0
RIM = 2.0                       # walnut edge showing round the birch
FW, FH, FR = W - 2 * RIM, H - 2 * RIM, R - RIM
HOLE_D_BASE, HOLE_D_FACE = 5.5, 6.0
HOLE_X = -FW / 2 + 2.5 + HOLE_D_FACE / 2         # 2.5 mm birch web left of the hole
CAP = 9.3
LETTER_GAP = 1.6                # clear gap between thickened letters
SPACE = 2.0                     # extra width of a word space (gap either side comes on top)
TXT_X0 = HOLE_X + HOLE_D_FACE / 2 + 2.0          # text area: 2 mm right of the hole ...
TXT_X1 = FW / 2 - 1.5                            # ... to 1.5 mm inside the birch edge
MAX_W = TXT_X1 - TXT_X0
LINE_GAP = 1.6                  # clear gap between the two lines
EDGE_CLEAR = 1.5                # text to birch edge, top / bottom

# ------------------------------------------------------------------ price + extras (ESTIMATES)
PRICE = 17.0                    # single (niche $8-25 each)
PRICE_2, PRICE_5 = 33.0, 81.0   # 2-pack (e.g. "LOVE, DAD" + "LOVE, MOM"), 5-pack (driving school / family)
RING, GLUE = 0.05, 0.15         # 25 mm nickel-plated steel split ring (1000-pack); wood-glue sachet ~2 ml
CARD = 0.35                     # kraft backer card + cello bag (single)
BOX_2, BOX_5 = 0.45, 0.60       # kraft box for a 2-pack / 5-pack
EXTRAS = (round(RING + GLUE + CARD, 2), "steel split ring 25 mm, wood-glue sachet, kraft backer card + cello bag")
FLOOR = 50.0                    # Ponoko per-order minimum


# ------------------------------------------------------------------ measuring
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (same method and
    calibration as the dealer-keytag / coin-plaque kits: a 2.0 mm bar reads 2.0)."""
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def min_web(shape):
    """Narrowest solid material (mm) in a cut part, same opening method."""
    return min_stroke(shape, 0.5, 10.0)


def _gap_fails(g, d, band=2.5):
    """True if some unengraved gap in g is narrower than d: a counter (hole) that a d-wide disc cannot enter, or a
    slot / aperture round a glyph that an opening of width d removes as a band longer than `band` mm (acute
    corners, which every bold letter has, leave only short wedges and are not counted)."""
    for p in G.polys(g):
        for r in p.interiors:
            if Polygon(r).buffer(-d / 2).is_empty:
                return True
        white = p.envelope.buffer(d + 1.0).difference(p).buffer(0)
        lost = white.difference(white.buffer(-d / 2).buffer(d / 2)).buffer(-0.05)
        for q in G.polys(lost):
            xs, ys = q.minimum_rotated_rectangle.exterior.coords.xy
            L = max(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(4))
            if L > band and q.area > 0.3:
                return True
    return False


def min_gap(g):
    """Narrowest unengraved gap (mm): min of the counters / slots inside each letter (binary search on
    _gap_fails) and the clear distance between separate letters / lines."""
    lo, hi = 0.2, 4.0
    for _ in range(12):
        m = (lo + hi) / 2
        if _gap_fails(g, m):
            hi = m
        else:
            lo = m
    ps = G.polys(g)
    sp = min([a.distance(b) for i, a in enumerate(ps) for b in ps[i + 1:]] or [99.0])
    return min(lo, sp)


# ------------------------------------------------------------------ shapes
def base_shape():
    return G.rrect(W, H, R, -W / 2, -H / 2, res=16).difference(G.circle(HOLE_X, 0, HOLE_D_BASE / 2, 48))


def face_outline():
    return G.rrect(FW, FH, FR, -FW / 2, -FH / 2, res=16)


def face_shape():
    return face_outline().difference(G.circle(HOLE_X, 0, HOLE_D_FACE / 2, 48))


# ------------------------------------------------------------------ lettering
A_W, A_TOP, A_BAR, A_S = 9.2 * CAP / 9.0, 3.8 * CAP / 9.0, 2.0 * CAP / 9.0, 2.1


def glyph_A():
    """Our own flat-topped A (Outfit's pointed A closes its counter at 2 mm strokes): outer trapezoid with a
    flat apex, legs and apex bar A_S thick, crossbar low enough that the counter clears ~1.8 mm and the gap
    between the legs below it stays open. Spans the same height as the thickened Outfit capitals."""
    y0, y1 = -0.3, CAP + 0.3
    w, top, yb, s = A_W, A_TOP, A_BAR, A_S
    h, half = y1 - y0, (w - top) / 2
    m = half / h
    d = s / math.cos(math.atan2(half, h))
    xl = lambda y: m * (y - y0) + d                       # noqa: E731 - inner edge of the left leg
    xr = lambda y: w - m * (y - y0) - d                   # noqa: E731
    lo = y0 - 5
    yc = (w - 2 * d) / (2 * m) + y0                       # inner edges meet here (above the apex bar if flat)
    yt = min(yc, y1 + 20)
    inner = Polygon([(xl(lo), lo), (xr(lo), lo), (xr(yt), yt), (xl(yt), yt)]).buffer(0)
    outer = Polygon([(0, y0), (w, y0), (w - half, y1), (half, y1)])
    counter = inner.intersection(box(-50, yb + s, 50, y1 - s))
    notch = inner.intersection(box(-50, y0 - 1, 50, yb))
    return XA.smooth(outer.difference(counter).difference(notch).buffer(0), 0.3)


def _thick(g):
    for _ in range(4):
        need = (STROKE - min_stroke(g, 0.2, 4.0)) / 2
        if need <= 0.01:
            break
        g = g.buffer(need + 0.02, quad_segs=6)
    return g


_GLYPHS = {}


def glyph(ch):
    """One capital, thickened so every stroke is >= STROKE; raises if a counter closes or a gap < GAP."""
    if ch not in _GLYPHS:
        if ch == "A":
            g = glyph_A()
        else:
            g0 = G.text(ch, FONT, CAP, 0.0, 0.0, "left")
            g = _thick(g0)
            if sum(len(p.interiors) for p in G.polys(g)) != sum(len(p.interiors) for p in G.polys(g0)):
                raise ValueError(f"'{ch}' closes a counter at {CAP} mm caps")
        ps = G.polys(g)
        if any(a.distance(b) < GAP for i, a in enumerate(ps) for b in ps[i + 1:]):
            raise ValueError(f"'{ch}': its parts are under {GAP} mm apart at {CAP} mm caps")
        if _gap_fails(g, GAP):
            raise ValueError(f"'{ch}' has a gap under {GAP} mm at {CAP} mm caps")
        _GLYPHS[ch] = g
    return _GLYPHS[ch]


def _line(s):
    """ALL CAPS line set letter by letter: each thickened glyph LETTER_GAP clear of the last; word space adds
    SPACE. Returns (geometry from x=0 on baseline 0, width). Raises if a character is not offered or the line
    is wider than MAX_W (order -> NEEDS_REVIEW)."""
    s = " ".join(s.upper().split())
    bad = sorted({c for c in s if c not in CHARS})
    if bad:
        raise ValueError(f"character(s) {''.join(bad)!r} not offered (gaps would close at {CAP} mm)")
    x, out, prev = 0.0, [], False
    for ch in s:
        if ch == " ":
            x += SPACE
            continue
        g = glyph(ch)
        g = affinity.translate(g, x + (LETTER_GAP if prev else 0.0) - g.bounds[0], 0)
        out.append(g)
        x, prev = g.bounds[2], True
    if x > MAX_W + 1e-6:
        raise ValueError(f"'{s}' is {x:.1f} mm wide; the line allows {MAX_W:.1f} mm (about 10 characters)")
    return unary_union(out), x


def engraving(line1=LINE1, line2=LINE2):
    """Two lines, each centred in the text area right of the hole; block centred vertically on the face."""
    a, w1 = _line(line1)
    b, w2 = _line(line2)
    cx = (TXT_X0 + TXT_X1) / 2
    a = affinity.translate(a, cx - w1 / 2, 0)
    b = affinity.translate(b, cx - w2 / 2, 0)
    a = affinity.translate(a, 0, b.bounds[3] + LINE_GAP - a.bounds[1])
    g = unary_union([a, b])
    _, y0, _, y1 = g.bounds
    g = affinity.translate(g, 0, -(y0 + y1) / 2)
    if (y1 - y0) > FH - 2 * EDGE_CLEAR + 1e-6:
        raise ValueError(f"the two lines are {y1 - y0:.1f} mm tall; the face allows {FH - 2 * EDGE_CLEAR:.1f}")
    lim = face_outline().buffer(-EDGE_CLEAR).difference(G.circle(HOLE_X, 0, HOLE_D_FACE / 2 + 2.0, 48))
    if not g.within(lim):
        raise ValueError("engraving runs into the birch edge or the ring hole")
    return g, dict(line1=CAP, line2=CAP, w1=w1, w2=w2)


# ------------------------------------------------------------------ 3D scene
TAG_C = (14.0, 0.0)             # tag centre (world)


def split_ring():
    """25 mm steel split ring through the tag hole, rising toward the key on the left."""
    Rr, tilt = 12.0, 14.0
    hx = TAG_C[0] + HOLE_X
    cx, cy = hx - Rr, 0.0
    cz = TB + TF * 0.5 + Rr * math.sin(math.radians(tilt))
    return [Component("split_ring", "torus", (Rr, 0.8), "brushed_alu", [Pose((cx, cy, cz), (0.0, tilt, 0.0))],
                      note="25 mm nickel-plated steel split ring (included)")]


def car_key():
    """The customer's own plain car key (not included): black plastic head (round top, ring eye near it) and a
    steel blade, no brand badge. Key-local frame: +y toward the tag, eye at (0, -4); the key runs away down-left."""
    n = "customer's car key (not included)"
    rot = -53.0
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    ex, ey = TAG_C[0] + HOLE_X - 22.5, 0.0          # where the ring wire passes through the key's eye
    ox, oy = ex - (0 * ca - (-4.0) * sa), ey - (0 * sa + (-4.0) * ca)

    def at(lx, ly):
        return (ox + lx * ca - ly * sa, oy + lx * sa + ly * ca)
    return [Component("key_head_top", "cyl", (10.0, 6.0), "rubber", [Pose((*at(0.0, -8.0), 0.0))], note=n),
            Component("key_head", "box", (20.0, 18.0, 6.0), "rubber", [Pose((*at(-10.0, -26.0), 0.0), (0, 0, rot))],
                      note=n),
            Component("key_blade", "box", (7.0, 36.0, 2.0), "brushed_alu", [Pose((*at(-3.5, -61.0), 2.0), (0, 0, rot))],
                      note=n)]


def parts(line1=LINE1, line2=LINE2):
    eng, caps = engraving(line1, line2)
    base = Part("base", BASE_MAT, base_shape(), poses=[Pose((TAG_C[0], TAG_C[1], 0.0))],
                note=f"Walnut 3.2 mm key tag {W:.0f} x {H:.0f} mm, R6 corners, 5.5 mm ring hole (Ponoko, cut only).")
    face = Part("face", FACE_MAT, face_shape(), engrave=eng, poses=[Pose((TAG_C[0], TAG_C[1], TB))],
                note=f"Birch 3 mm face {FW:.0f} x {FH:.0f} mm, R4 corners, 6 mm hole; message + signer engraved. Glued centred on "
                     "the walnut base (2 mm walnut edge all round).")
    return [base, face], caps


def build(line1=LINE1, line2=LINE2):
    """personalize.py builder: returns the parts (face carries the text)."""
    return parts(line1, line2)[0]


# ------------------------------------------------------------------ Ponoko-floor price table
def laser_cost(prod):
    return sum(RC.breakdown(prod).values())


def tier_rows(prod):
    """[(label, price, tags per sale, extras per sale)] -> unit costs with the $50 floor at batch 10 sales."""
    v = laser_cost(prod)
    tiers = [("Single", PRICE, 1, RING + GLUE + CARD), ("2-pack", PRICE_2, 2, 2 * (RING + GLUE) + BOX_2),
             ("5-pack", PRICE_5, 5, 5 * (RING + GLUE) + BOX_5)]
    out = []
    for name, price, n, ex in tiers:
        fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
        row = dict(name=name, price=price, tags=n, extras=ex, fee=fee)
        for sales in (1, 10):
            tags = n * sales
            laser = max(v * tags, FLOOR) / sales
            cost = laser + ex + fee
            row[f"cost{sales}"] = cost
            row[f"m{sales}"] = (price - cost) / price
            row[f"floor{sales}"] = v * tags < FLOOR
        out.append(row)
    return v, out


def floor_notes(prod):
    v, rows = tier_rows(prod)
    nbind = math.ceil(FLOOR / v)
    L = ["## Ponoko floor and pack prices (ESTIMATE, Pololu-route rates as the Ponoko proxy)", "",
         f"Laser cost per tag (walnut base + engraved birch face): **${v:.2f}**. Ponoko's $50 order floor binds "
         f"below **{nbind} tags** per order (50 / {v:.2f} = {FLOOR / v:.1f}).", "",
         "| SKU | Price | Tags | Extras | Batch 10 sales: tags | floor binds? | cost per sale | margin | qty 1 alone |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['name']} | ${r['price']:.0f} | {r['tags']} | ${r['extras']:.2f} | {10 * r['tags']} | "
                 f"{'YES' if r['floor10'] else 'no'} | ${r['cost10']:.2f} | **{r['m10'] * 100:.1f}%** | "
                 f"{r['m1'] * 100:.0f}% |")
    L += ["", "Singles must never be cut one at a time (a lone order pays the whole $50). Batch them weekly to "
          f"{nbind}+ tags, or put them on a combined Ponoko order with other kits so the floor is shared.", ""]
    return "\n".join(L)


HEAD = """Niche-list kit (2026-12): new-driver keychain (build_priority_43 row 9: first car / new licence, US$8-25 each, year-round with spring/summer licence peaks). Concept: `09_Ideabook/image_queue/out/concept/drive-safe-keychain/main.png`. MODEL_QUEUE row 61.

Design: a walnut rounded-rectangle key tag 98 x 32 mm with a birch face glued on (2 mm walnut edge all round), a ring hole at the left end through both layers, and two lines engraved on the birch ("DRIVE SAFE" / "LOVE, DAD"), on a 25 mm steel split ring. The car key in the render is the customer's own (not in the BOM).

Engraving (readability rebuild): ALL CAPS 9.3 mm, set letter by letter 1.6 mm apart, our own flat-topped A; every stroke >= 2 mm (`min_stroke()`) and every gap inside the text >= 1.5 mm (`min_gap()`), both measured. The concept size (70 x 30 mm, mixed case at 7 mm) closed up under the 2 mm stroke rule, so the tag is 98 x 32 mm. No condensing or shrinking: a line wider than the 82 mm text width (about 10 characters) raises and the order goes to NEEDS_REVIEW. "4", "&", "!" and "?" are not offered.

**Vendor: Ponoko only, one order.** Walnut base (cut only) and birch face (cut + engrave) on a single Ponoko order. Pololu is closed to new laser projects through the end of 2026; costing.py has no Ponoko route, so every part is priced at its Pololu-route rates as the Ponoko proxy (walnut rate ESTIMATE). The table below still applies costing.py's Pololu minimums; the Ponoko-floor table after it is the one to use."""

TOUCH = [
    ("Cut walnut base; cut + engrave birch face", "Fabricator (Ponoko, one order)",
     "Both parts on one order; batch 7+ tags per order (or ride a combined order) so the $50 floor does not bind"),
    ("Pack: base + face + split ring + glue sachet on a kraft backer card in a cello bag", "Ponoko (or a pack-out service)",
     "2-/5-packs in one kraft box"),
    ("Per-order message + signer -> face file", "personalize.py (automatic)", "One CSV row per tag"),
    ("Glue the face on the base; wind the ring on", "Customer", "5 minutes + 30 minutes under a book"),
]


@product
def drive_safe_keychain():
    ps, caps = parts()
    prod = Product(
        SLUG, "Drive Safe Keychain", PRICE, "gift",
        f"New-driver key tag {W:.0f} x {H:.0f} x {TB + TF:.1f} mm: a walnut base with a birch face (2 mm walnut edge) "
        f"engraved \"{LINE1}\" / \"{LINE2}\", on a 25 mm steel split ring. 2 laser parts, glued by the customer.",
        ps, components=split_ring() + car_key(), camera="top_3q", stand="table", priority=1,
        hardware=["1 x 25 mm nickel-plated steel split ring",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)",
                  "Car key: the new driver's own (not included)"],
        assembly=[
            "Spread a thin layer of glue on the back of the birch face, keeping 1 mm clear of its edge and the hole.",
            "Lay it on the walnut base so the holes line up and an even walnut edge shows all round. Press, wipe any "
            "squeeze-out with a damp cloth, and leave it flat under a book for 30 minutes.",
            "Open the split ring with a thumbnail, wind it through the hole, then onto the car key.",
        ],
        sample_text=f"{LINE1} / {LINE2}",
        personalization="ALL CAPS. Line 1 message and line 2 signer, max 10 characters each and at most 82 mm wide "
                        "(e.g. \"DRIVE SAFE\" / \"LOVE, DAD\", \"BUCKLE UP\" / \"LOVE, MOM\"); too-wide lines go to review.",
    )
    prod._hw_cost = RING + GLUE
    prod._caps = caps
    prod = XA.finish(prod, PRICE, HEAD, TOUCH, box=CARD,
                     market="build_priority_43 row 9: $8-25 each; priced $17 single, $33 2-pack, $81 5-pack",
                     hw_note="(split ring + glue sachet) ")
    prod.process_notes = prod.process_notes.rstrip() + "\n\n" + floor_notes(prod)
    return prod
