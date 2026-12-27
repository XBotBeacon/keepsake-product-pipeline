"""Niche kit (2026-12, niche list: horse memorials): horse tail-hair memorial plaque.

Concept: 09_Ideabook/image_queue/out/concept/tail-hair-memorial/main.png.

THREE laser files, glued by the customer; the lock of tail hair is the customer's own:
  backer     Walnut 3.2 mm (Ponoko), 172 x 250 mm, cut only.
  head_jaw   Birch 3 mm (Pololu): the horse-head silhouette (traced from the concept, art/tail-hair-memorial/
             horse_head) merged with a hidden "jaw" bar behind the nameplate. The jaw has two key pockets.
  nameplate  Birch 3 mm (Pololu): engraved DAKOTA / 2004 - 2026 / FOREVER MY HEART HORSE, two hair slots.
  key x2     Birch 3 mm (Pololu): toggle keys that sit in the pockets.

Hair clamp (no metal): each half of the lock is folded round a birch key, the key sits in its pocket in the jaw
layer and both tails come out forward through the nameplate slot. The key (8 x 16 mm) cannot pass the slot
(5.5 x 10 mm), and once the nameplate is glued down the fold is pinched between key, walnut and nameplate.

World: back of the walnut on the wall plane y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r13_home as H
from builders import T, upright
from model import Component, Pose, Part, Product
from products import product
from trace_art import art

SLUG = "tail-hair-memorial"
NAME, YEARS, TAG = "DAKOTA", "2004 - 2026", "FOREVER MY HEART HORSE"
BACKER, BIRCH = "walnut_3", "birch_3"
W, HT, R_OUT = 172.0, 250.0, 8.0                         # board (6.8 x 9.8 in)
# nameplate (board coords)
PX0, PY0, PW, PH, PR = 5.0, 92.0, 162.0, 44.0, 6.0
JAW_INSET = 1.0
# hair slot + key pocket (slot centre in nameplate coords)
SLOT_W, SLOT_H = 5.5, 10.0             # upright stadium
SLOT_CX, SLOT_CY = 9.0, 30.0
KEY_W, KEY_H, KEY_R = 8.0, 16.0, 2.0   # upright key
POCKET_W, POCKET_H, POCKET_R = 12.0, 20.0, 3.0
# head art placement (board coords), from the rectified concept
HEAD_W, HEAD_CX, HEAD_CY = 129.2, 81.5, 187.8
FONT = "clean_bold"
CAP_NAME, CAP_YEARS, CAP_TAG = 11.0, 7.5, 6.0
PRICE = 69
HW_COST = 0.25 + 0.60 + 0.10           # ESTIMATE: glue sachet, 2 pairs removable hanging strips, 4 felt dots
BOX = 2.05                             # flat mailer + printed card with the hair-prep steps
EXTRAS = (round(HW_COST + BOX, 2), "wood-glue sachet, 2 pairs removable hanging strips, 4 felt dots, "
                                   "flat mailer + hair-prep card")


# ------------------------------------------------------------------ geometry helpers
def stadium(cx, cy, w, h):
    r = min(w, h) / 2
    return G.rrect(w, h, r - 0.01, cx - w / 2, cy - h / 2, res=16)


def rr(cx, cy, w, h, r):
    return G.rrect(w, h, r, cx - w / 2, cy - h / 2)


def slot_centres():
    """Slot centres in nameplate coordinates (left, right)."""
    return [(SLOT_CX, SLOT_CY), (PW - SLOT_CX, SLOT_CY)]


def board_slot_centres():
    return [(PX0 + x, PY0 + y) for x, y in slot_centres()]


def min_stroke(geom, lo=0.5, hi=3.0):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same method as kit_first_salute_coin_plaque."""
    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


# ------------------------------------------------------------------ parts
def backer_shape():
    return G.rrect(W, HT, R_OUT)


def head_art():
    return art("tail-hair-memorial/horse_head", width=HEAD_W, cx=HEAD_CX, cy=HEAD_CY)


def jaw_shape():
    i = JAW_INSET
    return G.rrect(PW - 2 * i, PH - 2 * i, PR - i, PX0 + i, PY0 + i)


def pockets():
    return unary_union([rr(x, y, POCKET_W, POCKET_H, POCKET_R) for x, y in board_slot_centres()])


def head_jaw_shape():
    g = unary_union([head_art(), jaw_shape()]).buffer(0.6).buffer(-0.6)   # fuse the overlap cleanly
    g = G.drop_small_holes(g, 4.0)
    return g.difference(pockets()).buffer(0)


def head_engraving():
    """Eye, nostril, brow and cheek lines as in the concept (filled, strokes >= 2 mm)."""
    eye_pts = [(-5.0, 0.0), (-2.0, 1.7), (2.0, 2.3), (5.0, 0.0), (2.0, -1.6), (-2.0, -1.4)]
    eye = Polygon(H.catmull_rom(eye_pts, 10)).buffer(0)
    dx = HEAD_CX - 75.5                          # feature points were measured with the head at x = 75.5
    eye = affinity.rotate(affinity.translate(eye, 114.4, 201.4), -22, origin=(114.4, 201.4))
    nostril = Polygon(H.catmull_rom([(0, 4.0), (1.9, 1.0), (1.7, -2.6), (0, -3.6), (-1.7, -2.4), (-1.4, 1.0)], 10))
    nostril = affinity.translate(nostril.buffer(0), 133.1, 162.6)
    brow = H.stroke([(112.6, 218.0), (117.5, 214.0), (121.5, 210.5), (125.0, 207.2)], 2.2, smooth=True)
    cheek = H.stroke([(95.6, 211.4), (93.4, 204.0), (91.4, 197.0), (90.2, 191.6)], 2.2, smooth=True)
    g = affinity.translate(unary_union([eye, nostril, brow, cheek]), dx, 0.0)
    return g.intersection(head_jaw_shape().buffer(-1.0))


def nameplate_shape():
    holes = unary_union([stadium(x, y, SLOT_W, SLOT_H) for x, y in slot_centres()])
    return G.rrect(PW, PH, PR).difference(holes)


def text_block(name=NAME, years=YEARS, tag=TAG):
    """Three centred lines in nameplate coordinates. The name sits between the two slots."""
    cx = PW / 2
    gap_x = SLOT_CX + SLOT_W / 2 + 5.0           # keep the name clear of the slots
    n, _ = H.bold_text(name, FONT, CAP_NAME, cx, 29.0, max_w=PW - 2 * gap_x)
    y, _ = H.bold_text(years, FONT, CAP_YEARS, cx, 16.2, max_w=PW - 2 * gap_x)
    # tagline between the two hair drapes (the hair hangs from the slots over x < 12 and x > PW - 12)
    t, _ = H.bold_text(tag, FONT, CAP_TAG, cx, 4.6, max_w=PW - 2 * (SLOT_CX + SLOT_W / 2 + 0.5))
    return n, y, t


def nameplate_engraving(name=NAME, years=YEARS, tag=TAG):
    return unary_union(text_block(name, years, tag))


def key_shape():
    return G.rrect(KEY_W, KEY_H, KEY_R)


# ------------------------------------------------------------------ customer's hair (render only)
def _seg_pose(p0, p1, w, t):
    """Box (w x t x L, local z along the strand) from p0 to p1: Euler XYZ (a, b, 0)."""
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    a = math.asin(max(-1.0, min(1.0, -uy)))
    b = math.atan2(ux, uz)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    # R = Ry(b) Rx(a); offset of the box's local (w/2, t/2, 0)
    ox, oy = w / 2, t / 2
    rx = (ox * cb + oy * sa * sb, oy * ca, -ox * sb + oy * sa * cb)
    loc = (p0[0] - rx[0], p0[1] - rx[1], p0[2] - rx[2])
    return Pose(loc, (math.degrees(a), math.degrees(b), 0.0)), L


def hair(y_plate_front):
    """The customer's lock of tail hair: two halves, each looped through a nameplate slot and hanging in front
    of the walnut, converging toward the middle like the concept. Thin ribbons in three chestnut tones."""
    import random
    rnd = random.Random(7)
    tones = ["rust_photo", "leather", "ochre_photo"]
    groups = {m: [] for m in tones}
    for side, (sx, sz) in zip((-1, 1), board_slot_centres()):
        sx -= W / 2
        for k in range(64):
            f = k / 63.0
            x_top = sx + (f - 0.5) * (SLOT_W - 2.5)
            sz_k = sz + (rnd.random() - 0.5) * (SLOT_H - 4.0)
            # the strand drapes over the plate's lower edge then fans toward the middle
            spread = rnd.uniform(0.0, 1.0)
            x_end = sx - side * (5.0 + 78.0 * spread ** 0.9) + rnd.uniform(-4, 4)
            z_end = rnd.uniform(3.0, 16.0)
            y0 = y_plate_front - 1.0 - rnd.uniform(0.0, 1.4)
            pts = [(x_top, y0 + 0.5, sz_k),
                   (x_top + rnd.uniform(-1, 1), y0 - 0.6, sz_k - 12.0),
                   (x_top + rnd.uniform(-1.5, 1.5), y0 - 0.4, PY0 - 2.0)]
            # below the plate: ease back toward the walnut and sweep inward with a soft wave
            n = 4
            ya = y0 - 0.4
            yb = -T(BACKER) - 1.0 - rnd.uniform(0.3, 2.5)
            z0 = PY0 - 2.0
            for j in range(1, n + 1):
                u = j / n
                xx = pts[2][0] + (x_end - pts[2][0]) * (u ** 0.4) + 2.0 * math.sin(u * 3.1 + k) * u
                pts.append((xx, ya + (yb - ya) * min(1.0, u * 1.6), z0 + (z_end - z0) * u))
            w = rnd.uniform(2.0, 3.4)
            tone = rnd.choices(tones, weights=(55, 20, 25))[0]
            for p0, p1 in zip(pts, pts[1:]):
                pose, L = _seg_pose(p0, p1, w, 0.35)
                groups[tone].append((pose, L, w))
    comps = []
    for tone, segs in groups.items():
        # one component per (tone, rounded length/width) bucket keeps the geometry list short
        buckets = {}
        for pose, L, w in segs:
            key = (round(L + 0.6, 0), round(w, 1))
            buckets.setdefault(key, []).append(pose)
        for (L, w), poses in buckets.items():
            comps.append(Component(f"tail_hair_customers_own_not_included_{tone}", "box", (w, 0.35, L), tone, poses))
    return comps


def key_components(y_back):
    """The birch keys (laser parts, shown here in their pockets)."""
    return [upright(x - W / 2 - KEY_W / 2, y_back, y - KEY_H / 2) for x, y in board_slot_centres()]


# ------------------------------------------------------------------ notes
NOTES_HEAD = """Niche-list kit (horse memorials). Three laser files (walnut backer, birch head + jaw, birch nameplate) plus
two small birch keys; the lock of tail hair is the customer's own and is not in the BOM (shown in the 3D model as
"customer's own, not included").

**Art:** the horse head is traced from the concept itself (rectified photo -> threshold -> potrace,
`art/tail-hair-memorial/horse_head.png/.json`), smoothed so every web and gap is >= 2.5 mm. Eye, nostril, brow and
cheek line are engraved (strokes >= 2 mm). No Codex run was needed.

**Hair clamp (no metal):** the head layer continues as a hidden jaw bar behind the nameplate with two 12 x 20 mm
pockets. The customer splits the lock in two, folds each half round an 8 x 16 mm birch key, threads both tails out
through the 5.5 x 10 mm nameplate slot from behind, drops the key into its pocket and glues the nameplate on. The
grip is mechanical: the key is wider and taller than the slot, so it cannot pull through, and the 3 mm pocket is the
same depth as the key, so the fold is pinched between key, walnut and nameplate. A drop of the supplied glue on the
fold makes it permanent.

**Vendor split:** walnut backer -> **Ponoko** (solid walnut 3.2 mm, cut only). Birch head, nameplate and keys ->
**Pololu** (birch 3 mm, cut + engrave). Two vendors, because Pololu has no walnut. Ponoko's $50 order floor is
spread over a 10-unit order (see the Ponoko table below).

**Decisions:** scaled down from the 200 x 300 mm spec to **172 x 250 mm** to hit the price (172 wide, not 160, so the 6 mm-cap tagline fits between the
two hair drapes) (Step 0 budget, in
BUILD_NOTES.md). The backer is 3.2 mm walnut (the concept's board looks thicker). Raw walnut + raw birch, no stain.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the walnut backer | Ponoko | Solid walnut 3.2 mm, cut only; ships to Pololu (packer) |
| Cut + engrave head/jaw, nameplate, 2 keys | Pololu | Birch 3 mm; one engrave job (eye/nostril + 3 text lines) |
| Glue sachet, hanging strips, felt dots, mailer, hair-prep card | Hardware supplier -> Pololu | Catalog items |
| Pack all parts + hardware bag + card | Pololu (packer) | |
| Per-order text | `personalize.py --csv` | name / years / tagline; failures go to NEEDS_REVIEW.csv |
| Prepare the hair, assemble, glue, hang or lean | Customer (20 min + glue time) | |

Andrew's hands: none (orders run through personalize.py).
"""


def cost_ponoko(prod, price, n=10):
    """Two-vendor unit cost: Ponoko walnut with its $50 order floor, Pololu birch with its $25 minimum."""
    import costing
    rows = {"Ponoko": 0.0, "Pololu": 0.0}
    for p in prod.parts:
        _, sqft, cut_rate, *_ = costing.RATES[p.material]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) * (maxy - miny) / 645.16 / 144 * costing.WASTE * sqft
        cut = p.shape.boundary.length / 25.4 * cut_rate
        eng = costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        v = p.qty * (mat + cut + eng)
        rows["Ponoko" if p.material.startswith("walnut") else "Pololu"] += v
    floors = {"Ponoko": 50.0, "Pololu": 25.0}
    fab = sum(max(v * n, floors[r]) for r, v in rows.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = fab + EXTRAS[0] + fee
    return dict(var=rows, fab=fab, fee=fee, unit=unit, margin=(price - unit) / price)


@product
def tail_hair_memorial(name=NAME, years=YEARS, tag=TAG):
    tb, tj, tp = T(BACKER), T(BIRCH), T(BIRCH)
    backer = Part("backer", BACKER, backer_shape(), poses=[upright(-W / 2, 0.0, 0.0)],
                  note="Walnut 3.2 mm, cut only (Ponoko).")
    hj = head_jaw_shape()
    head = Part("head_jaw", BIRCH, hj, engrave=head_engraving(), poses=[upright(-W / 2, -tb, 0.0)],
                note="Birch 3 mm: horse head + hidden jaw bar with the two key pockets; eye, nostril, brow and "
                     "cheek engraved. Shape drawn in board coordinates (board origin = lower-left of the backer).")
    plate = Part("nameplate", BIRCH, nameplate_shape(), engrave=nameplate_engraving(name, years, tag),
                 poses=[upright(PX0 - W / 2, -(tb + tj), PY0)],
                 note=f"Birch 3 mm: \"{name}\" / \"{years}\" / \"{tag}\" engraved, two 5.5 x 10 mm hair slots.")
    keys = Part("hair_key", BIRCH, key_shape(), poses=key_components(-tb),
                note="Birch 3 mm toggle key, 2 per kit: the hair is folded round it inside the pocket.")
    y_front = -(tb + tj + tp)
    comps = hair(y_front)
    summary = (f"Horse tail-hair memorial, {W:.0f} x {HT:.0f} x {tb + tj + tp:.1f} mm ({W / 25.4:.1f} x "
               f"{HT / 25.4:.1f} in): a walnut backer with a raised birch horse head and an engraved birch nameplate "
               f"(\"{name}\" / \"{years}\" / \"{tag}\") whose slotted birch clamp holds a lock of the horse's own tail "
               f"hair (hair not included).")
    prod = Product(
        SLUG, "Horse Tail-Hair Memorial", PRICE, "memorial", summary, [backer, head, plate, keys], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x wood glue sachet (5 ml)",
                  "2 pairs of medium removable picture-hanging strips (hook-and-loop type)",
                  "4 x clear felt bumper dots 8 mm (for leaning on a shelf)",
                  "Printed card: how to cut, tie off and split the hair lock",
                  "NOT included: the lock of tail hair (customer's own)"],
        assembly=[
            "Prepare the hair: comb the lock straight, wrap the cut end tightly with a few turns of cotton thread "
            "and split it into two equal halves (each about pencil thickness).",
            "Glue the birch head (with its long bar at the bottom) onto the walnut: line the bar's ends up 6 mm from "
            "each side edge and 93 mm from the bottom (the printed card has a full-size guide). Press for 2 minutes.",
            "Take one half of the hair and fold its tied end round a small birch key so the key sits in the middle "
            "of the fold. From the BACK of the nameplate, push both tails out through the slot at one end. Repeat "
            "with the other half and the other slot.",
            "Lay the two keys in the two pockets of the bar, hair hanging down. Put a drop of glue on each fold.",
            "Spread glue on the bar (not in the pockets), lower the nameplate onto it so the slots sit over the "
            "pockets, and press. Lay a book on the nameplate for an hour.",
            "Comb the hair down in front of the walnut. Hang with the strips at the two top corners, or put the felt "
            "dots on the back corners and lean it on a shelf.",
        ],
        sample_text=f"{name} / {years} / {tag}",
        personalization="NAME (up to 10 characters), YEARS (e.g. 2004 - 2026) and a TAGLINE (up to 24 characters).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = HT
    notes, _, _ = H.profit_notes(prod, PRICE, "niche list: horse memorial keepsakes US$45-95, median about $65; "
                                 "Etsy layered-wood tail keepsakes from US$78", box=BOX,
                                 hw_note="(glue, hanging strips, felt dots) ")
    c = cost_ponoko(prod, PRICE)
    pon = (f"\n### Two-vendor check with the Ponoko floor (batch of 10)\n\n"
           f"| Vendor | Variable per kit | Order floor | Per kit at 10 |\n|---|---|---|---|\n"
           f"| Ponoko (walnut) | ${c['var']['Ponoko']:.2f} | $50 | ${max(c['var']['Ponoko'] * 10, 50) / 10:.2f} |\n"
           f"| Pololu (birch) | ${c['var']['Pololu']:.2f} | $25 | ${max(c['var']['Pololu'] * 10, 25) / 10:.2f} |\n\n"
           f"Fabrication ${c['fab']:.2f} + extras ${EXTRAS[0]:.2f} + card fee ${c['fee']:.2f} = unit cost "
           f"**${c['unit']:.2f}**, margin **{c['margin'] * 100:.1f}%** at ${PRICE}.\n")
    prod.process_notes = NOTES_HEAD + "\n" + notes + pon + "\n" + TOUCH
    return prod
