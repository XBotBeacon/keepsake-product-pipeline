"""Niche kit (2026-12, MODEL_QUEUE row 47; Valentine's 14 Feb 2027): "Reasons I Love You" note box.

Concept: 09_Ideabook/image_queue/out/concept/reasons-love-box/main.png: a finger-jointed birch box with a thumb scoop
in the front wall, a walnut lid standing open behind it engraved "Reasons I Love You" / "Sam & Jess" in a bold
rounded sans, and the box heaped with small rolled paper notes, each tied with thin red string.

Simplified up front for the Step 0 cost budget (see 05_3D_Models/reasons-love-box/BUILD_NOTES.md):
  * no hinge hardware: the walnut lid LIFTS OFF. Two small tabs on its back edge (the concept's "knuckles") drop
    into two slanted slots in the side walls, so the lid stands open behind the notes, leaning back 10 degrees,
    with its engraved face toward you. Closed, it lies on the rim engraved face down (like the concept's hinged lid,
    the words are the reveal when it is opened); the tabs then stick out 8 mm at the back like hinge knuckles.
  * 6 laser parts only: 5 birch 3 mm finger-jointed panels + 1 walnut 3.2 lid; 5 fingers up each corner, coarse ones along the bottom.
  * walls 60 mm tall (concept proportions; the brief's "about 80" includes the heap of notes and the lid).
  * notes + red twine are EXTRAS (a printed note-strip set and a hank of twine), not laser parts.

Parts (Ponoko only: Pololu is closed to new laser projects through the end of 2026):
  box_bottom / box_front / box_back / box_left / box_right   birch 3, finger jointed; front has the thumb scoop,
                                                             sides have the slanted lid-stand slots
  lid                                                        walnut 3.2, 150 x 100 (+2 tabs), engraved title + names

World: box centred on the origin, front toward -Y, bottom at z = 0, mm.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from shapely.geometry import box as sbox  # noqa: E402
import shapely  # noqa: E402
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "reasons-love-box"
TITLE = "Reasons I Love You"
NAMES = "Sam & Jess"

MB, ML = "birch_3", "walnut_3"
tb, tl = T(MB), T(ML)

# ------------------------------------------------------------------ dimensions (mm)
L, W, H = 150.0, 100.0, 60.0         # box outside, walls H tall (bottom included)
N_VERT = 5                            # finger segments on each vertical corner (concept: fine fingers)
N_BOT_L, N_BOT_W = 5, 3               # segments on the long / short bottom edges (coarse: less cut length)
LD = W                                # lid depth (front-back when closed) = box depth
LID_R = 6.0                           # rounded corners on the lid's free edge
TAB_L, TAB_W = 8.0, 7.0               # lid tabs ("knuckles"): length out of the back edge, width (over the wall + 4)
LEAN = 10.0                           # open lid leans back this far from vertical
SLOT_W = tl + 0.3                     # slanted lid-stand slot in each side wall
SLOT_WEB = 2.5                        # web between the slot and the back-corner finger cut-outs
SCOOP_C, SCOOP_SAG = 44.0, 9.0        # thumb scoop in the front wall: chord, depth

# ------------------------------------------------------------------ engraving (lid "top" face = shown when open)
FONT = "clean_bold"                   # Outfit SemiBold (OFL), rounded by the emboldening below
BOLD = 0.35                           # outward offset, round joins (rounded friendly letters like the concept)
K = 0.88                              # glyph x-scale (the concept's lettering is a touch condensed)
TITLE_CAP, NAMES_CAP = 9.6, 9.6
TITLE_BASE, NAMES_BASE = 55.0, 34.0   # baselines in lid coords (y = 0 is the tab / hinge edge, y = 100 the free edge)
TITLE_COL, NAMES_COL = 130.0, 120.0   # max widths
MIN_CAP = 6.0
MIN_STROKE = 2.0

# ------------------------------------------------------------------ notes (EXTRAS, render only)
N_NOTES = 52
NOTE_R, NOTE_LEN = 5.5, 70.0          # a 70 x 100 mm strip rolled round a pencil

# ------------------------------------------------------------------ money
MEDIAN = 45.0
PRICE = 56
NOTES_SET = 0.45       # ESTIMATE: 52 cream note strips 70 x 100 mm, 7 A4 sheets 120 gsm, printed light rule + perforated
TWINE = 0.45           # ESTIMATE: 11 m red cotton twine (bulk 100 m spool ~$4)
GLUE = 0.30            # wood-glue sachet ~3 ml
FELT = 0.10            # 4 felt dots under the box
BOX = 1.60             # ESTIMATE: flat kraft mailer 220 x 160 x 40 + printed card (how to tie the notes)
HW_COST = round(TWINE + GLUE + FELT, 2)
EXTRAS = (round(NOTES_SET + TWINE + GLUE + FELT + BOX, 2),
          "52 printed note strips (perforated card set), 11 m red cotton twine, wood-glue sachet, 4 felt dots, "
          "flat kraft mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)


# ------------------------------------------------------------------ text
def _line(s, cap, max_w, k=K, bold=BOLD):
    """Bold condensed line centred on x = 0, baseline 0. Shrinks the cap to fit max_w. Returns (geom, cap)."""
    if not s.strip():
        raise ValueError("empty line")
    g = G.text(s, FONT, cap, 0.0, 0.0, "left")
    g = affinity.scale(g, k, 1.0, origin=(0, 0))
    w = g.bounds[2] - g.bounds[0] + 2 * bold
    if w > max_w:
        f = max_w / w
        g = affinity.scale(g, f, f, origin=(0, 0))
        cap *= f
    if cap < MIN_CAP - 1e-6:
        raise ValueError(f"'{s}' needs {cap:.1f} mm letters to fit (< {MIN_CAP} mm)")
    g = g.buffer(bold, join_style=1)
    cx = (g.bounds[0] + g.bounds[2]) / 2
    return affinity.translate(g, -cx, 0.0), cap


def lid_text(title=TITLE, names=NAMES):
    a, c1 = _line(title, TITLE_CAP, TITLE_COL)
    b, c2 = _line(names, NAMES_CAP, NAMES_COL)
    a = affinity.translate(a, L / 2, TITLE_BASE)
    b = affinity.translate(b, L / 2, NAMES_BASE)
    return unary_union([a, b]), min(c1, c2)


def min_stroke(geom, lo=0.5, hi=1.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses nothing
    but corner tips (< 0.6 mm^2 pieces). Same test as kit_academy_class_plaque / kit_collar_pinning_rank_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


# ------------------------------------------------------------------ shapes
def lid_shape():
    """Lid in its own coords: x 0..L, y 0..LD; tabs at y -TAB_L..0 over each side wall; rounded free edge."""
    body = G.rrect(L, LD, LID_R).union(G.rect(L, LID_R + 1, 0, 0))   # rounded free edge, square hinge corners
    tabs = unary_union([G.rect(TAB_W, TAB_L + 0.5, 0, -TAB_L), G.rect(TAB_W, TAB_L + 0.5, L - TAB_W, -TAB_L)])
    return body.union(tabs).buffer(0)


def slot_u():
    """Slot centre (along the side wall, from the front) where it meets the rim."""
    return W - tb - SLOT_WEB - (SLOT_W / 2) / math.cos(math.radians(LEAN))


def side_slot():
    a = math.radians(LEAN)
    d = (-math.sin(a), -math.cos(a))
    u0 = slot_u()
    p0 = (u0 - d[0] * 4.0, H - d[1] * 4.0)            # start above the rim so the slot opens cleanly
    p1 = (u0 + d[0] * (TAB_L + 0.4), H + d[1] * (TAB_L + 0.4))
    return LineString([p0, p1]).buffer(SLOT_W / 2, cap_style=2)


def scoop():
    r = (SCOOP_C ** 2 / 4 + SCOOP_SAG ** 2) / (2 * SCOOP_SAG)
    return G.circle(L / 2, H + r - SCOOP_SAG, r, res=96)



# ------------------------------------------------------------------ finger box (own copy of builders.finger_box /
# geom.finger_panel with a segment count per edge: fine fingers up the corners, coarse ones along the bottom)
def _segs(length):
    if abs(length - (H - 2 * tb)) < 1e-6:
        n = N_VERT
    elif abs(length - (L - 2 * tb)) < 1e-6:
        n = N_BOT_L
    else:
        n = N_BOT_W
    return [(length * i / n, length * (i + 1) / n) for i in range(n)]


def _panel(A, B, t, edges, corners):
    cut = []
    for e, own_even in edges.items():
        if own_even is None:
            continue
        along = A if e in ("v0", "v1") else B
        for i, (s0, s1) in enumerate(_segs(along - 2 * t)):
            if (i % 2 == 0) == own_even:
                continue
            a, b = t + s0, t + s1
            cut.append({"v0": sbox(a, 0, b, t), "v1": sbox(a, B - t, b, B),
                        "u0": sbox(0, a, t, b), "u1": sbox(A - t, a, A, b)}[e])
    for (cu, cv), own in corners.items():
        if not own:
            x0 = 0 if cu == "u0" else A - t
            y0 = 0 if cv == "v0" else B - t
            cut.append(sbox(x0, y0, x0 + t, y0 + t))
    return shapely.set_precision(sbox(0, 0, A, B).difference(unary_union(cut)).buffer(0), 0.001)


def box_panels():
    """Open-top finger-jointed box L x W x H centred on the origin (same ownership rules as builders.finger_box)."""
    t = tb
    ox, oy = -L / 2, -W / 2
    rank = {"bottom": 0, "front": 1, "back": 2, "left": 3, "right": 4}
    spec = {
        "bottom": (L, W, {"v0": "front", "v1": "back", "u0": "left", "u1": "right"}),
        "front": (L, H, {"v0": "bottom", "v1": None, "u0": "left", "u1": "right"}),
        "back": (L, H, {"v0": "bottom", "v1": None, "u0": "left", "u1": "right"}),
        "left": (W, H, {"v0": "bottom", "v1": None, "u0": "front", "u1": "back"}),
        "right": (W, H, {"v0": "bottom", "v1": None, "u0": "front", "u1": "back"}),
    }
    poses = {
        "bottom": Pose((ox, oy, 0), (0, 0, 0)),
        "front": Pose((ox, oy + t, 0), (90, 0, 0)),
        "back": Pose((ox, oy + W, 0), (90, 0, 0)),
        "left": Pose((ox, oy, 0), (90, 0, 90)),
        "right": Pose((ox + L - t, oy, 0), (90, 0, 90)),
    }
    parts = []
    for pn, (A, B, nb) in spec.items():
        edges = {e: (rank[pn] < rank[n] if n else None) for e, n in nb.items()}
        corners = {}
        for cu in ("u0", "u1"):
            for cv in ("v0", "v1"):
                names = [n for n in (pn, nb[cu], nb[cv]) if n]
                corners[(cu, cv)] = min(names, key=lambda n: rank[n]) == pn
        parts.append(Part(f"box_{pn}", MB, _panel(A, B, t, edges, corners), poses=[poses[pn]]))
    return parts


# ------------------------------------------------------------------ notes (render)
def notes():
    """Render poses for the rolled notes: regular hex layers underneath, a loose random top layer like the concept.
    Returns (roll poses, tie poses, bow poses); rolls are cylinders along their local Z turned onto X, then yawed."""
    from shapely.geometry import Point
    rnd = random.Random(14)
    rolls, ties, bows = [], [], []
    ln = NOTE_LEN
    x0, x1 = -L / 2 + tb + 0.8, L / 2 - tb - 0.8
    y0, y1 = -W / 2 + tb + 0.8, -W / 2 + slot_u() - tl / 2 - 2.5      # stay in front of the standing lid
    step = 2 * NOTE_R + 0.6
    rows = int((y1 - y0 - 2 * NOTE_R) // step) + 1
    dz = 2 * NOTE_R * 0.87

    def add(xc, yc, zc, yaw, bow):
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        rolls.append(Pose((xc - ln / 2 * c, yc - ln / 2 * s_, zc), (0.0, 90.0, yaw)))
        f = rnd.uniform(-0.12, 0.12) * ln
        tx, ty = xc + f * c, yc + f * s_
        ties.append(Pose((tx, ty, zc), (0.0, 90.0, yaw)))
        if bow:
            for sg in (-1, 1):       # two small loops on top, splayed along the roll
                bows.append(Pose((tx + sg * 2.4 * c, ty + sg * 2.4 * s_, zc + NOTE_R + 2.2), (90.0, sg * 35.0, yaw)))

    n, layer, zc = 0, 0, tb + NOTE_R
    top_n = 8                                    # the loose top layer(s)
    while n < N_NOTES - top_n:
        off = (step / 2) if layer % 2 else 0.0
        for col in (0, 1):
            for r in range(rows - (1 if off else 0)):
                if n >= N_NOTES - top_n:
                    break
                yc = y0 + NOTE_R + off + r * step + rnd.uniform(-0.3, 0.3)
                xc = (x0 + ln / 2 if col == 0 else x1 - ln / 2) + rnd.uniform(-1.0, 1.0)
                add(xc, yc, zc, rnd.uniform(-2.0, 2.0), False)
                n += 1
        layer += 1
        zc += dz
    # loose top layer: random yaw, footprints may not overlap, all inside the box
    zt = zc - dz + 2 * NOTE_R * 0.97
    inner = G.rect(x1 - x0, y1 - y0, x0, y0)
    placed, tries = [], 0
    while n < N_NOTES:
        tries += 1
        if tries > 4000:              # layer full: start another loose layer on top
            placed, tries, zt = [], 0, zt + dz
        yaw = rnd.uniform(-28.0, 28.0)
        xc, yc = rnd.uniform(x0 + 20, x1 - 20), rnd.uniform(y0 + NOTE_R, y1 - NOTE_R)
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        fp = LineString([(xc - ln / 2 * c, yc - ln / 2 * s_), (xc + ln / 2 * c, yc + ln / 2 * s_)]).buffer(NOTE_R + 0.4)
        if not inner.contains(fp) or any(fp.intersects(q) for q in placed):
            continue
        placed.append(fp)
        add(xc, yc, zt + rnd.uniform(0, 1.5), yaw, True)
        n += 1
    return rolls, ties, bows


# ------------------------------------------------------------------ build
def lid_part(title=TITLE, names=NAMES):
    eng, cap = lid_text(title, names)
    shp = lid_shape()
    if not G.rect(L - 2 * 6.0, LD - 2 * 6.0, 6.0, 6.0).contains(eng):
        raise ValueError("lid engraving runs within 6 mm of the edge")
    ms = min_stroke(eng)
    if ms < MIN_STROKE:
        raise ValueError(f"lid engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    th = math.radians(90.0 - LEAN)
    ys = -W / 2 + slot_u()
    loc = (-L / 2, ys + tl / 2 * math.sin(th), H - tl / 2 * math.cos(th))
    part = Part("lid", ML, shp, engrave=eng, poses=[Pose(loc, (90.0 - LEAN, 0.0, 0.0))],
                note="Walnut 3.2 lift-off lid: title + names engraved on ONE face (the inside when closed, shown "
                     "when the lid stands open). Two 7 x 8 mm tabs drop into the side-wall slots.")
    return part, cap, ms


def build(title=TITLE, names=NAMES):
    """All laser parts for one order (the lid is the only personalised part)."""
    title = (title or "").strip() or TITLE
    parts = box_panels()
    for p in parts:
        if p.name == "box_front":
            p.shape = p.shape.difference(scoop())
            p.note = "Birch 3 front wall with the thumb scoop (top edge)."
        elif p.name in ("box_left", "box_right"):
            p.shape = p.shape.difference(side_slot())
            p.note = "Birch 3 side wall; the slanted slot near the back takes a lid tab when the lid stands open."
        elif p.name == "box_bottom":
            p.note = "Birch 3 bottom; stick the 4 felt dots under the corners."
        else:
            p.note = "Birch 3 back wall."
    lid, cap, ms = lid_part(title, names)
    parts.append(lid)
    rolls, ties, bows = notes()
    comps = [
        Component("note_rolls", "cyl", (NOTE_R, NOTE_LEN), "paper", rolls,
                  note=f"included (EXTRAS): {N_NOTES} printed note strips, rolled by the customer"),
        Component("twine_ties", "torus", (NOTE_R + 0.45, 0.5), "velvet", ties,
                  note="included (EXTRAS): red cotton twine"),
        Component("twine_bows", "torus", (2.4, 0.5), "velvet", bows, note="included (EXTRAS): red cotton twine"),
    ]
    return parts, comps, cap, ms


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", sqin=sqin,
                         mat=sqin / 144 * costing.WASTE * sqft, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng, eng=eng * costing.ENGRAVE_PER_SQIN))
    return rows


def unit_cost(parts, n, price):
    """Unit cost for an order of n kits, everything on one Ponoko order with its $50 floor."""
    fab = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(fab * n, PONOKO_MIN) / n + EXTRAS[0] + fee, fab


NOTES = """Niche list: wives and girlfriends ("reasons I love you" / love notes, batch 11, typical $10-50, engraved custom $25-49) and Valentine's / Galentine's keepsakes (batch 03, $8-35). Comparables named in the list: Uncommon Goods "A Dozen Reasons I Love You", an Etsy engraved reasons box, and the Holly.co oak "Reasons I Love You" jar at GBP 49 (~$62). Median used for an engraved hardwood reasons box with the notes included: **${median:.0f}** (ceiling ${ceil:.2f}); price **${price}** (+{over:.0f}%), an estimate. The Uncommon Goods and Etsy prices are not in the list and were not looked up (no network).

**Design.** A {L:.0f} x {W:.0f} x {H:.0f} mm finger-jointed birch 3 box (5 fingers up each corner, coarser ones along the bottom; thumb scoop in the front wall) and a {L:.0f} x {LD:.0f} mm walnut 3.2 lift-off lid. Two {TW:.0f} x {TL:.0f} mm tabs on the lid's back edge drop into slanted slots near the back of the side walls, so the open lid stands behind the notes leaning back {lean:.0f} degrees, engraved face forward, like the concept's open hinged lid; closed, it lies on the rim with the words inside and the tabs out at the back like knuckles. No hinge, pin or screw. Lettering: Outfit SemiBold (geom.FONTS "clean_bold", OFL) condensed to x {k:.2f} and emboldened {bold} mm with round joins; caps {cap:.1f} mm. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`).

**Vendor split.** Ponoko only, one order and one shipment: the 5 birch panels and the walnut lid (Pololu is closed to new laser projects through the end of 2026). costing.py has no Ponoko route, so birch, walnut and engraving are costed at costing.py's RATES (Pololu-route rates for birch and engraving, the walnut ESTIMATE) as an ESTIMATE of Ponoko's, plus Ponoko's $50 per-order floor. Ponoko parts cost ${fab:.2f} a unit, above the $5.00 a unit at which the floor binds at batch 10.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title (optional) + names -> `personalize.py --csv` writes the lid file + packing slip; the 5 box panels are standard files | Store automation (`personalize.py`) | Too-long text, < 6 mm letters or < 2 mm strokes go to NEEDS_REVIEW.csv |
| Cut the 5 birch panels; cut + engrave the walnut lid | Fabricator: Ponoko (one order) | Off the laser finished; no sanding, stain or glue by us |
| 52 printed note strips, red twine, glue sachet, felt dots, mailer + card | Print / craft supplier, drop-shipped to the packer (or Ponoko packs them) | Note strips: one 7-sheet perforated A4 set, printed with a light rule |
| Assemble the box (press-fit fingers + glue), write, roll and tie the notes | Customer (~20 min + glue time, then the writing) | |
| Remaining Andrew touch | None in the routine flow | The printed notes and twine must reach the packer: have Ponoko pack them, or ship them separately to the customer |
"""


@product
def reasons_love_box():
    parts, comps, cap, ms = build()
    c10, fab = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    prod = Product(
        SLUG, "Reasons I Love You Box", PRICE, "anniversary",
        f"Reasons-I-love-you note box, {L:.0f} x {W:.0f} x {H:.0f} mm ({L / 25.4:.1f} x {W / 25.4:.1f} x "
        f"{H / 25.4:.1f} in) plus a {tl:.1f} mm lid: finger-jointed birch box with a thumb scoop, walnut lift-off lid "
        f"engraved \"{TITLE}\" / \"{NAMES}\" that stands open in two slots, and {N_NOTES} paper notes with red twine "
        f"to write, roll and tie.",
        parts, components=comps, camera="top_3q", stand="table", priority=1,
        hardware=[f"{N_NOTES} cream note strips 70 x 100 mm (printed, perforated A4 card set, 7 sheets)",
                  "Red cotton twine, 11 m (about 20 cm per note)",
                  "Wood glue sachet (~3 ml)",
                  "4 felt dots, 8 mm (under the box corners)"],
        assembly=[
            "Dry-fit first: push the front, back and two side walls into the bottom panel's fingers (the side walls' "
            "slots go at the BACK, opening at the top). Tap the joints home with the heel of your hand.",
            "Take it apart one wall at a time, run a thin bead of glue along the fingers, and press it back. Wipe off "
            "any squeeze-out with a damp cloth. Leave 1 hour.",
            "Stick the 4 felt dots under the corners.",
            "Write one reason on each note strip, roll it from the short end round a pencil, slide it off and tie it "
            "with about 20 cm of red twine in a bow.",
            "Fill the box. To open it, lift the lid off and drop its two back tabs into the slots in the side walls: "
            "it stands up behind the notes with the names facing you. To close it, lay it on the rim words-down.",
        ],
        sample_text=f"{TITLE} / {NAMES}",
        personalization="Names line (Sam & Jess), up to 20 characters; optional title line, up to 22 characters "
                        "(default 'Reasons I Love You'). Both shrink to fit; under 6 mm letters goes to review.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = cap / TITLE_CAP
    prod.process_notes = (
        NOTES.format(median=MEDIAN, ceil=MEDIAN * 1.25, price=PRICE, over=(PRICE / MEDIAN - 1) * 100, L=L, W=W,
                     H=H, LD=LD, TW=TAB_W, TL=TAB_L, lean=LEAN, k=K, bold=BOLD, cap=cap, ms=ms, fab=fab)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f} "
          f"({(PRICE - c1) / PRICE * 100:.1f}%). EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
