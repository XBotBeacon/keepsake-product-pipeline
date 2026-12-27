"""Niche-list kit (2026-12): car-dealership delivery gift - sedan key tag + presentation tray. Two SKUs.

Concept: 09_Ideabook/image_queue/out/concept/dealer-delivery-keytag/main.png - a walnut sedan-silhouette key tag with a
birch face (windows cut through so the walnut shows), engraved "Congrats, Priya!" / "Delivered 12.14.2026", on a steel
split ring with the customer's car key, lying in a small birch tray engraved "SUMMIT MOTORS". No car-brand logos.

SKU (b) dealer-delivery-keytag       - delivery gift: 2-layer tag (walnut base + birch face) + 2-layer birch tray.
SKU (a) dealer-delivery-keytag-pack  - key tag alone for the 25-pack: ONE birch layer (same silhouette and text,
                                       no window cut-outs, no walnut base) so it fits the $6-12 per-tag band.

Vendor: Ponoko only (2026-12-15, recost_47 (b)): every part of an order on ONE Ponoko order, one $50 floor
(gift: walnut + birch together; 25-pack: all 25 tags together).

The engraved text must keep caps >= 6 mm AND strokes >= 2 mm. "Delivered 12.14.2026" at 6 mm caps is 79 mm wide
in Outfit SemiBold, so the lines are condensed (line 1 to 80 %, line 2 to 75 %) and the tag is 88 x 41 mm
instead of the spec's 80 x 35 (precedent: sourdough tag 100 x 63 instead of 90 x 55).

World: the tray lying on a table centred on the origin, mm, z up, front toward -Y.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as XA
from model import Component, Part, Pose, Product
from products import product

SLUG = "dealer-delivery-keytag"
SLUG_PACK = "dealer-delivery-keytag-pack"
LINE1, LINE2, DEALER = "Congrats, Priya!", "Delivered 12.14.2026", "SUMMIT MOTORS"
FONT = "clean_bold"            # Outfit SemiBold (OFL): bold geometric sans like the concept
STROKE = 2.15                  # target engraved stroke (rule: >= 2.0 mm)
WALNUT, BIRCH = "walnut_3", "birch_3"

# ------------------------------------------------------------------ tag layout (tag-local mm, x centred, y=0 bottom)
TAG_W, TAG_H = 88.0, 41.0
RIM = 1.8                                       # walnut edge left showing round the birch face
HOLE = (-37.0, 15.0, 2.75)                      # 5.5 mm ring hole (25 mm split ring, 1.6 mm wire)
L1 = dict(cap=6.5, k=0.80, base=17.0, trk=0.6, cx=2.0, max_w=67.0)
L2 = dict(cap=6.0, k=0.75, base=7.0, trk=0.6, cx=2.5, max_w=76.0)
# ------------------------------------------------------------------ tray
TRAY_W, TRAY_H, TRAY_R = 150.0, 100.0, 12.0
TRAY_RIM = 8.0
TRAY_IN_R = 6.0
D = dict(cap=8.5, k=1.0, base=-37.0, trk=0.8, cx=0.0, max_w=118.0)

PRICE_GIFT = 42.0               # per gift at 10+ (niche $25-45, median $35; +20 %)
PRICE_TAG = 10.0                # per tag in a 25-pack (niche $6-12, median $9; +11 %)
RING, GLUE = 0.05, 0.15         # 25 mm nickel-plated steel split ring (1000-pack); wood-glue sachet
GIFT_BOX = 0.75                 # kraft tuck box ~6.5 x 4.5 x 1 in (100s)
PACK_BOX = 0.05                 # share of one kraft 25-pack box per tag
EXTRAS_GIFT = (round(RING + GLUE + GIFT_BOX, 2), "steel split ring 25 mm, wood-glue sachet, kraft gift box")
EXTRAS_PACK = (round(RING + PACK_BOX, 2), "steel split ring 25 mm, share of 25-pack kraft box")


# ------------------------------------------------------------------ helpers
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (same method and
    calibration as the sourdough / coin-plaque kits: a 2.0 mm bar reads 2.0)."""
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def line(s, cap, k, base, trk, cx, max_w):
    """Condensed bold line: natural text scaled to k in x, shrunk to max_w (never below 6 mm caps),
    then thickened so every stroke is >= STROKE. Returns (geometry, cap mm)."""
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", tracking=trk)
    g = affinity.scale(g, k, 1.0, origin=(0, 0))
    w = g.bounds[2] - g.bounds[0] + 1.2
    f = min(1.0, max_w / w)
    if f < 1.0:
        g = affinity.scale(g, f, f, origin=(0, 0))
    capm = cap * f
    if capm < 6.0 - 1e-6:
        raise ValueError(f"'{s}' would be {capm:.1f} mm caps (< 6 mm) in its {max_w:.0f} mm line")
    need = (STROKE - min_stroke(g, 0.2, 4.0)) / 2
    if need > 0:
        g = g.buffer(need, quad_segs=6)
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, base), capm


def _spline(pts, n=10):
    """Closed Catmull-Rom through pts."""
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[a] + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                                    + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t3) for a in range(2)))
    return Polygon(out).buffer(0)


# sedan side profile, rear (trunk) on the left, nose on the right: (x / W, y / H)
BODY = [(-0.49, 0.12), (-0.50, 0.35), (-0.49, 0.58), (-0.45, 0.65), (-0.30, 0.67), (-0.22, 0.82), (-0.13, 0.955),
        (0.0, 0.995), (0.11, 0.975), (0.19, 0.87), (0.28, 0.70), (0.40, 0.665), (0.48, 0.60), (0.505, 0.45),
        (0.50, 0.20), (0.475, 0.10), (0.30, 0.08), (-0.30, 0.08), (-0.47, 0.10)]
WHEEL_X, WHEEL_R = 0.285, 6.3


def car_outline():
    W, H = TAG_W, TAG_H
    body = _spline([(x * W, y * H) for x, y in BODY], 8)
    wheels = unary_union([G.circle(s * WHEEL_X * W, WHEEL_R, WHEEL_R, 64) for s in (-1, 1)])
    return XA.smooth(unary_union([body, wheels]), 1.6).simplify(0.02)


def windows():
    """Two side windows (rear + front door glass) with a 3 mm B-pillar, kept >= 2.4 mm inside the face edge."""
    W, H = TAG_W, TAG_H
    rear = Polygon([(-0.245 * W, 0.70 * H), (-0.18 * W, 0.82 * H), (-0.11 * W, 0.925 * H), (-0.03 * W, 0.94 * H),
                    (-0.03 * W, 0.70 * H)])
    front = Polygon([(0.005 * W, 0.70 * H), (0.005 * W, 0.94 * H), (0.09 * W, 0.93 * H), (0.15 * W, 0.86 * H),
                     (0.245 * W, 0.70 * H)])
    face = car_outline().buffer(-RIM)
    lim = face.buffer(-2.4)
    return XA.smooth(unary_union([rear, front]).intersection(lim), 1.0)


def hole():
    return G.circle(HOLE[0], HOLE[1], HOLE[2], 48)


def tag_base_shape():
    return car_outline().difference(hole())


def tag_face_shape(with_windows=True):
    face = car_outline().buffer(-RIM, join_style="round").difference(hole())
    return face.difference(windows()) if with_windows else face


def tag_pack_shape():
    return car_outline().difference(hole())


def tag_engraving(line1=LINE1, line2=LINE2, face=None):
    a, c1 = line(line1, **L1)
    b, c2 = line(line2, **L2)
    g = unary_union([a, b])
    face = face if face is not None else tag_face_shape()
    if not g.within(face.buffer(-1.0)):
        raise ValueError("tag text runs into the tag edge, the ring hole or a window")
    return g, (c1, c2)


def tray_base_shape():
    return G.rrect(TRAY_W, TRAY_H, TRAY_R, -TRAY_W / 2, -TRAY_H / 2, res=16)


def tray_floor():
    return G.rrect(TRAY_W - 2 * TRAY_RIM, TRAY_H - 2 * TRAY_RIM, TRAY_IN_R, -TRAY_W / 2 + TRAY_RIM,
                   -TRAY_H / 2 + TRAY_RIM, res=12)


def tray_rim_shape():
    return tray_base_shape().difference(tray_floor())


def tray_engraving(dealer=DEALER):
    g, c = line(dealer, **D)
    if not g.within(tray_floor().buffer(-3.0)):
        raise ValueError("dealer name runs into the tray rim")
    return g, c


# ------------------------------------------------------------------ 3D scene
TB = 3.0                     # tray base thickness (birch 3)
FLOOR_Z = TB                 # floor top
TAG_C = (20.0, -1.0)         # tag-local origin (x centre, y bottom) placed here in the tray
TAG_Y0 = TAG_C[1] - 20.5     # tag bottom edge (world y)
TW = 3.2                     # walnut 3 thickness


def _tag_world(x, y):
    return (TAG_C[0] + x, TAG_Y0 + y)


FOB = dict(c=(-46.0, 8.0), rot=-12.0, w=27.0, L=64.0, t=11.0)


def fob(z0=FLOOR_Z):
    """The customer's own smart key (not included): a plain black fob, three blank buttons, a chrome key tip.
    No brand badge."""
    n = "customer's car key (not included)"
    f = FOB
    a = math.radians(f["rot"])
    ca, sa = math.cos(a), math.sin(a)

    def at(lx, ly):
        return (f["c"][0] + lx * ca - ly * sa, f["c"][1] + lx * sa + ly * ca)
    r = f["w"] / 2
    core = f["L"] - f["w"]
    c = [Component("fob_body", "box", (f["w"], core, f["t"]), "black_metal",
                   [Pose((*at(-r, -core / 2), z0), (0, 0, f["rot"]))], note=n)]
    for i, s in enumerate((-1, 1)):
        c.append(Component(f"fob_end_{i}", "cyl", (r, f["t"]), "black_metal", [Pose((*at(0, s * core / 2), z0))], note=n))
    for i, ly in enumerate((16.0, 2.0, -12.0)):
        c.append(Component(f"fob_button_{i}", "box", (18.0, 12.0, 0.6), "rubber",
                           [Pose((*at(-9.0, ly - 6.0), z0 + f["t"]), (0, 0, f["rot"]))], note=n))
    c.append(Component("fob_key_tip", "box", (14.0, 6.0, 6.0), "brushed_alu",
                       [Pose((*at(-7.0, -core / 2 - r - 1.5), z0 + 3.5), (0, 0, f["rot"]))], note=n))
    return c


def split_ring(hx, hy, zh, toward=(-1.0, 0.0), tilt=12.0):
    """25 mm steel split ring through the tag hole: lowest at the hole, rising toward the fob."""
    R = 12.0
    ang = math.degrees(math.atan2(toward[1], toward[0]))
    cx, cy = hx + R * math.cos(math.radians(ang)), hy + R * math.sin(math.radians(ang))
    cz = zh + R * math.sin(math.radians(tilt))
    # torus lies in XY; tilt about the axis perpendicular to `toward`, so the hole side dips
    return [Component("split_ring", "torus", (R, 0.8), "brushed_alu",
                      [Pose((cx, cy, cz), (0.0, tilt, ang + 180.0))], note="25 mm steel split ring (included)")]


def gift_parts(line1=LINE1, line2=LINE2, dealer=DEALER):
    teng, tcaps = tag_engraving(line1, line2)
    deng, dcap = tray_engraving(dealer)
    tz = FLOOR_Z
    base = Part("tag_base", WALNUT, tag_base_shape(), poses=[Pose((TAG_C[0], TAG_Y0, tz))],
                note="Walnut 3.2 mm sedan-silhouette key tag 88 x 41 mm with a 5.5 mm ring hole (Ponoko).")
    face = Part("tag_face", BIRCH, tag_face_shape(), engrave=teng, poses=[Pose((TAG_C[0], TAG_Y0, tz + TW))],
                note="Birch 3 mm tag face (1.8 mm inside the walnut edge), two side windows cut through so the walnut "
                     "shows; customer name + delivery date engraved. Glued on the walnut base.")
    tbase = Part("tray_base", BIRCH, tray_base_shape(), engrave=deng, poses=[Pose((0, 0, 0))],
                 note="Birch 3 mm tray floor 150 x 100 mm, R12 corners; dealer name engraved.")
    trim = Part("tray_rim", BIRCH, tray_rim_shape(), poses=[Pose((0, 0, TB))],
                note="Birch 3 mm tray rim, 8 mm wide; glued on the floor.")
    return [base, face, tbase, trim], dict(line1=tcaps[0], line2=tcaps[1], dealer=dcap)


def pack_parts(line1=LINE1, line2=LINE2):
    shape = tag_pack_shape()
    teng, tcaps = tag_engraving(line1, line2, face=shape)
    tag = Part("tag", BIRCH, shape, engrave=teng, poses=[Pose((0, 0, 0))],
               note="Birch 3 mm sedan-silhouette key tag 88 x 41 mm, 5.5 mm ring hole; name + date engraved.")
    return [tag], dict(line1=tcaps[0], line2=tcaps[1])


GREETING = "Congrats, "


def pick_line1(name_bang, line2=LINE2, face=None):
    """Line 1 for an order. `name_bang` is the name with its "!" ("Jennifer!", from the JSON template).
    1) "Congrats, Jennifer!"; 2) if that can't keep 6 mm caps / 2 mm strokes inside the face: "Jennifer!";
    3) otherwise raise, so personalize.py sends the order to NEEDS_REVIEW."""
    errs = []
    for cand in (GREETING + name_bang, name_bang):
        try:
            tag_engraving(cand, line2, face)
            return cand
        except ValueError as e:
            errs.append(str(e))
    raise ValueError("name does not fit line 1 even without the greeting: " + errs[-1])


def build(line1=LINE1, line2=LINE2, dealer=DEALER):
    """Builder for the standard files: returns the parts (tag_face and tray_base carry the text)."""
    return gift_parts(line1, line2, dealer)[0]


def build_order(name=None, line2=LINE2, dealer=DEALER):
    """personalize.py builder for gift orders: line 1 with the greeting fallback (pick_line1)."""
    return gift_parts(pick_line1(name, line2), line2, dealer)[0]


def build_pack(line1=LINE1, line2=LINE2):
    return pack_parts(line1, line2)[0]


def build_pack_order(name=None, line2=LINE2):
    """personalize.py builder for 25-pack tag orders, same fallback on the single-layer tag."""
    return pack_parts(pick_line1(name, line2, face=tag_pack_shape()), line2)[0]


# ------------------------------------------------------------------ notes
HEAD_GIFT = """Niche-list kit (2026-12): car-dealership delivery gift (niche row 16: ~17k US franchised dealers, buys monthly in bulk; peaks December and spring tax-refund season). Concept: `09_Ideabook/image_queue/out/concept/dealer-delivery-keytag/main.png`. SKU (b) of two; SKU (a) is `dealer-delivery-keytag-pack` (the tag alone, one birch layer, per tag in a 25-pack).

Design: a walnut sedan-silhouette key tag with a birch face glued on; the face has two side windows cut through so the walnut shows (the concept's two-tone look), and carries the customer line and the delivery date. A steel split ring puts it on the customer's car key (the key is not ours, not in the BOM). The tag lies in a 150 x 100 mm birch presentation tray (floor + 8 mm rim, two 3 mm layers) engraved with the dealer name. Generic sedan profile drawn procedurally (no Codex art needed); no car-brand logo, badge or model name anywhere.

The engraving keeps caps >= 6 mm and every stroke >= 2 mm (`min_stroke()`, measured). At those sizes "Delivered 12.14.2026" cannot fit an 80 mm tag, so the lines are condensed (80 % / 75 %) and the tag is 88 x 41 mm instead of 80 x 35.

Personalisation: the dealer name on the tray is fixed per dealer account; the customer line and the date change per order (`personalization.json`).

**Vendor split: Ponoko only, one order.** All four parts at **Ponoko** on a single order: tag base in solid walnut 3.2 mm (cut only); tag face, tray floor and tray rim in Baltic birch 3 mm (cut + engrave). One $50 order floor for the whole gift, no second vendor or cross-shipping. Pololu is closed to new laser projects through the end of 2026. costing.py has no Ponoko route, so it prices every part at its Pololu-route rates as the Ponoko proxy (walnut rate ESTIMATE); ESTIMATE until a real Ponoko quote. Laser cost is $17.96 a gift, so a batch of 10 is $179.60 and the floor does not bind (it binds below 3 gifts per order). At batch 10: unit cost $20.43, **51.4%** margin at $42 (recost_47 scenario (b)): only 1.4 points of headroom, so get a real Ponoko quote before launch. The cost table below still applies costing.py's Pololu minimums at batch 1; on the Ponoko route a qty-1 order pays the whole $50 floor instead. Split rings, glue sachets and kraft boxes are drop-shipped stock items."""

HEAD_PACK = """Niche-list kit (2026-12): SKU (a) of the car-dealership delivery set - the sedan key tag alone, sold per tag in a 25-pack (dealers buy monthly in bulk). Concept: `09_Ideabook/image_queue/out/concept/dealer-delivery-keytag/main.png` (the tag in it).

To reach the $6-12 per-tag band the pack tag is ONE layer of birch 3 mm: same 88 x 41 mm sedan silhouette, ring hole and engraving as the gift tag, but no walnut base and no window cut-outs (two layers + windows cost ~$7.3 a tag, which needs ~$16 retail). Text: caps >= 6 mm, strokes >= 2 mm (measured).

**Vendor split: Ponoko only, one order.** One part, one vendor: Baltic birch 3 mm cut + engrave at **Ponoko**, all 25 tags of a pack on a single order (one $50 order floor). Pololu is closed to new laser projects through the end of 2026; costing.py's Pololu-route rates stand in for Ponoko (ESTIMATE until a real Ponoko quote). Laser cost is $4.08 a tag, so a 25-tag order is $102 and the floor does not bind; it binds below 13 tags per order. A full 25-tag order: $4.77 a tag, **52.3%** margin at $10 (recost_47 scenario (b)). A 10-tag reorder on its own pays the floor ($5.00 a tag laser) and drops to 43.1%, so the pack is sold and ordered as 25 tags only. Split rings and the pack box are stock items."""

TOUCH_GIFT = [
    ("Cut + engrave tag face, tray floor, tray rim (birch); cut tag base (walnut)", "Fabricator (Ponoko, one order)",
     "All 4 parts on one order (one $50 floor; batch 3+ gifts per order); off the laser finished"),
    ("Pack each gift: 4 parts + split ring + glue sachet in a kraft box", "Ponoko (or a pack-out service)", "One gift per box"),
    ("Per-order customer line + date -> tag face file", "personalize.py (automatic)",
     "Dealer name stays fixed per dealer account; orders run through `personalize.py --csv`"),
    ("Glue tag face on base, rim on tray; put the tag on the customer's key", "Dealer staff (the customer)",
     "10 minutes + 30 minutes under a book"),
]
TOUCH_PACK = [
    ("Cut + engrave 25 tags (birch)", "Fabricator (Ponoko, one order)",
     "All 25 tags on one order (one $50 floor; never fewer than 13 tags per order); off the laser finished"),
    ("Pack 25 tags + 25 split rings in one kraft box", "Ponoko (or a pack-out service)", ""),
    ("Per-tag customer line + date -> tag file", "personalize.py (automatic)", "One CSV row per tag"),
    ("Put the tag on the customer's key at delivery", "Dealer staff", "No glue"),
]


def _scene_gift():
    hx, hy = _tag_world(HOLE[0], HOLE[1])
    return fob() + split_ring(hx, hy, FLOOR_Z + 3.0, toward=(-1.0, 0.25), tilt=14.0)


@product
def dealer_delivery_keytag():
    ps, caps = gift_parts()
    prod = Product(
        SLUG, "Dealer Delivery Key Tag & Tray Gift", PRICE_GIFT, "business",
        f"Car-delivery gift: a walnut sedan-silhouette key tag 88 x 41 x {TW + 3:.1f} mm with a birch face "
        f"engraved \"{LINE1}\" / \"{LINE2}\" on a 25 mm steel split ring, in a 150 x 100 x 6 mm birch "
        f"presentation tray engraved \"{DEALER}\". 4 laser parts; the dealer glues the two layers of each.",
        ps, components=_scene_gift(), camera="top_3q", stand="table", priority=1,
        hardware=["1 x 25 mm nickel-plated steel split ring",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)",
                  "Car key / fob: the customer's own (not included)"],
        assembly=[
            "Tray: spread a thin layer of glue on the back of the rim, lay it on the floor with the outer edges "
            "flush and the engraved dealer name inside the opening. Press flat under a book for 30 minutes.",
            "Tag: spread a thin layer of glue on the back of the birch face, keeping 1 mm clear of the windows "
            "and the ring hole. Lay it on the walnut tag so the holes line up and an even walnut edge shows all "
            "round. Press for 30 minutes.",
            "Open the split ring with a thumbnail and wind it through the tag's hole, then onto the customer's key.",
            "Present the key on its tag in the tray at delivery. Wipe clean with a dry cloth.",
        ],
        sample_text=f"{LINE1} / {LINE2} / {DEALER}",
        personalization="Customer line (\"Congrats, <name>!\") and delivery date per order; dealer name fixed per "
                        "dealer account.",
    )
    prod._hw_cost = RING + GLUE
    prod._caps = caps
    return XA.finish(prod, PRICE_GIFT, HEAD_GIFT, TOUCH_GIFT, box=GIFT_BOX,
                     market="niche row 16: $25-45 per delivery gift (median $35); priced at 10+",
                     hw_note="(split ring + glue sachet) ")


@product
def dealer_delivery_keytag_pack():
    ps, caps = pack_parts()
    prod = Product(
        SLUG_PACK, "Dealer Delivery Key Tag (25-pack)", PRICE_TAG, "business",
        f"Key tag sold per tag in packs of 25: a birch sedan-silhouette tag 88 x 41 x 3 mm engraved \"{LINE1}\" / "
        f"\"{LINE2}\", with a 25 mm steel split ring. 1 laser part per tag, no assembly.",
        ps, components=[Component("split_ring", "torus", (12.0, 0.8), "brushed_alu",
                                  [Pose((HOLE[0] - 12.0, HOLE[1], 1.5), (0, 0, 0))],
                                  note="25 mm steel split ring (included)")],
        camera="top_3q", stand="table", priority=1,
        hardware=["1 x 25 mm nickel-plated steel split ring per tag", "Car key: the customer's own (not included)"],
        assembly=["Open the split ring with a thumbnail, wind it through the tag's hole and onto the customer's key."],
        sample_text=f"{LINE1} / {LINE2}",
        personalization="Customer line and delivery date per tag (one CSV row per tag).",
    )
    prod._hw_cost = RING
    prod._caps = caps
    return XA.finish(prod, PRICE_TAG, HEAD_PACK, TOUCH_PACK, box=PACK_BOX,
                     market="niche row 16: $6-12 per key tag in bulk (median $9); per tag in a 25-pack",
                     hw_note="(split ring) ")
