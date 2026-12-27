"""Niche kit (2026-12, vet clinics / groomers / pet daycares / apartment communities): pet of the month frame
(MODEL_QUEUE row 113, build_priority_70 #31, cluster lead salon-licence-station-frame).

Concept: 09_Ideabook/image_queue/out/concept/pet-of-the-month-frame/main.png: a landscape walnut frame with rounded
corners standing on an easel leg, a photo window set toward the left, "PET OF THE MONTH" engraved above the window
and "MAPLE COMMONS" below it, the customer's photo behind clear glazing, and a raised orange acrylic paw print in
the top-right corner over the wide right border.

Overlap (top level of 05_3D_Models only): salon-licence-station-frame (clear acrylic over a swappable 4 x 6 card,
held off a birch back by round birch peg discs: the peg method is reused here, pins through the acrylic instead of
edge notches) and pet-profile-plaque (walnut over birch pet piece: shares only the walnut-on-birch look; no window,
no photo). The lettering and the measuring helpers come from award_plaque_common.py (read-only reuse).

Parts (ONE Ponoko order, 4 materials, 23 pieces, no finger joints):
  front    walnut 3.2, 212 x 170, R10, photo window 144 x 94 (R2) set 18 mm from the left edge. Title + business
           name engraved (per order).
  glazing  clear cast acrylic 3, the full 212 x 170 outline (its edge shows as a clear layer), 6 x 5.8 mm holes
           for the peg pins (hidden behind the walnut border).
  peg_pin    birch 3, 6 x 5 mm discs: in the glazing holes; the walnut front is glued to them.
  peg_spacer birch 3, 6 x 8 mm discs: between the glazing and the back = the 3 mm photo slot; the two bottom ones
           carry the print, the side ones keep it centred.
  back     birch 3, 212 x 170, R10, a hidden 3.15 x 30 mm slot for the easel strut tab.
  strut    birch 3 easel strut (side-view triangle), tab glued into the back's slot: the frame leans back 12 deg.
  paw_pad, paw_toe  orange cast acrylic 3: a pad and 4 toes glued on the walnut (top-right corner).
Photo: the customer's own standard 4 x 6 in (152 x 102 mm) landscape print. It drops into the open top of the
3 mm slot between the glazing and the back and rests on the bottom spacers; tip the frame forward / upside down to
slide it out. No tools, nothing to open.

World: frame centred on x = 0, back's rear face at y = 0, front toward -Y, bottom edge at z = 0, mm (pre-lean).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (read-only reuse: lettering + measuring)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "pet-of-the-month-frame"
TITLE, NAME = "PET OF THE MONTH", "MAPLE COMMONS"
TITLES = ("PET OF THE MONTH", "PUP OF THE MONTH", "CAT OF THE MONTH", "STAR OF THE MONTH", "PET OF THE WEEK",
          "STAR PATIENT")
LONG = dict(title="STAR OF THE MONTH", name="WILLOWBROOK GROOMING")     # widest title + a 20-character name
NAME_MAX = 20

PRICE = 85
MW, MA, MB = "walnut_3", "acrylic_clear_3", "birch_3"
MO = "acrylic_orange_potm_3"          # own key (other kits' orange keys may carry other render colours)
model.MATERIALS.setdefault(MO, dict(t=3.0, label="Cast acrylic, orange 3 mm (Ponoko stock colour)",
                                    render="orange_photo", laser=True))
costing.RATES.setdefault(MO, ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic "
                                                   "3 mm; Pololu-route cut rate as proxy)",
                              "https://www.ponoko.com/laser-cutting/acrylic"))
tW, tA, tB, tO = T(MW), T(MA), T(MB), T(MO)

# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.15, 9 x 12 in rigid flat mailer + stiffener + printed
# card 1.75
HW_COST = 0.30 + 0.15
BOX = 1.75
EXTRAS = (round(HW_COST + BOX, 2), "wood-glue sachet, 4 felt dots, 9x12 rigid flat mailer + stiffener + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
FEE = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
FAB_MAX = 0.5 * PRICE - FEE - (HW_COST + BOX)

# ------------------------------------------------------------------ frame + window (front coords, origin bottom-left)
FW, FH, FR = 212.0, 170.0, 10.0
PW, PH = 152.4, 101.6           # 4 x 6 in print, landscape
WW, WH, WR = 144.0, 94.0, 2.0   # window: the print overlaps it by 4.2 mm each side, 3.8 mm top and bottom
WX, WY = 18.0, 38.0             # window lower-left (left border 18 mm, right border 50 mm for the paw)
PX, PY = WX - (PW - WW) / 2, WY - (PH - WH) / 2     # print lower-left when it rests on the spacers
CLR = 1.0                       # print clearance each side / under it

# ------------------------------------------------------------------ pegs (pin through the glazing + spacer)
PIN_D, SPACER_D, HOLE_D = 5.0, 8.0, 5.8
_SR = SPACER_D / 2
PEGS = (
    (PX + 22.0, PY - CLR - _SR), (PX + PW - 22.0, PY - CLR - _SR),        # under the print (it rests on them)
    (PX - CLR - _SR, PY + 70.0), (PX + PW + CLR + _SR, PY + 70.0),        # side stops (keep it centred)
    (FW - 14.0, 22.0), (FW - 14.0, FH - 14.0),                             # wide right border (clamp)
)

# ------------------------------------------------------------------ easel strut
LEAN = 12.0
SLOT_W, SLOT_H, SLOT_Y = tB + SLOT_CLEARANCE, 30.0, 70.0
TAB = tB - 0.2                  # tab stops 0.2 mm short of the photo slot
ST_D, ST_H = 58.0, 112.0        # strut depth behind the back, height up the back

# ------------------------------------------------------------------ lettering
EDGE = 8.0                      # engraving stays this far inside the frame edge
T_CAP, T_MIN = 11.0, 10.0       # title caps (shrink to 10 mm for the widest title)
N_CAP, N_MIN = 12.0, 10.0       # business name caps (shrink to 10 mm, no further)
N_LONG = 10.5                   # cap for names too wide for the window column (centred on the frame instead)
TXT_CX = WX + WW / 2            # both lines centred on the window, as in the concept
MODE = "cond"
WIN_CLEAR = 4.0                 # text keeps 4 mm off the window
PAW_CLEAR = 4.0                 # title keeps 4 mm off the paw
DENY = ("PURINA", "IAMS", "EUKANUBA", "PEDIGREE", "ROYAL CANIN", "HILLS", "HILL'S", "SCIENCE DIET", "BLUE BUFFALO",
        "CHEWY", "PETCO", "PETSMART", "PET SUPPLIES PLUS", "CESAR", "FRISKIES", "MEOW MIX", "FANCY FEAST", "NUTRO",
        "ORIJEN", "ACANA", "MERRICK", "NUTRISH", "BENEFUL", "ALPO", "MILK-BONE", "MILKBONE", "GREENIES",
        "TEMPTATIONS", "WHISKAS", "SHEBA", "KONG", "NYLABONE", "FARMER'S DOG", "OLLIE", "WELLNESS", "NATURAL BALANCE",
        "BANFIELD", "VCA", "BLUEPEARL", "BLUE PEARL", "MEDVET", "THRIVE", "PATHWAY", "NVA", "PETVET", "MARS",
        "ETHOS", "VETCOR", "HEARTLAND", "PETIQ", "MISSION PET", "SOUTHERN VETERINARY", "AMERICAN VETERINARY GROUP",
        "ROVER", "WAG", "CAMP BOW WOW", "DOGTOPIA", "DOGGIE DISTRICT", "BARKBOX", "BARK", "ZOETIS", "ELANCO",
        "MERCK", "BOEHRINGER", "NEXGARD", "BRAVECTO", "SIMPARICA", "HEARTGARD", "FRONTLINE", "SERESTO", "AKC",
        "DISNEY", "SNOOPY", "SCOOBY", "GARFIELD", "PAW PATROL", "CLIFFORD", "TM", "(R)", "(C)")
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 &'.-"


def title_line(title=TITLE):
    s = A.norm(title or TITLE)
    if s not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)} -> NEEDS_REVIEW")
    return s


def name_line(name=NAME):
    return A.norm(name)


def deny_hits(s):
    w = " " + "".join(c if c.isalnum() or c in "'()-" else " " for c in s.upper()) + " "
    w = " ".join(w.split())
    return [d for d in DENY if f" {d} " in f" {w} "]


# ------------------------------------------------------------------ paw (traced by eye from the concept)
PAW_CX, PAW_CY = 187.0, 137.0   # centre of the paw on the front
PAW_W = 44.0


def paw_pieces():
    """[pad, toe x 4] in front coords. Pad: a rounded, slightly wider-at-the-bottom bean (three overlapping circles,
    softened); toes: four ovals fanned over it, the whole print turned ~10 deg clockwise as in the concept."""
    pad = unary_union([Point(0.0, 4.5).buffer(9.5, quad_segs=24), Point(-7.0, -2.5).buffer(8.5, quad_segs=24),
                       Point(7.0, -2.5).buffer(8.5, quad_segs=24)]).convex_hull
    pad = pad.buffer(-1.5, quad_segs=16).buffer(1.5, quad_segs=16)
    toes = [G.ellipse(-17.5, 11.0, 5.6, 7.0, 64, 25), G.ellipse(-6.8, 21.0, 5.6, 7.4, 64, 8),
            G.ellipse(6.8, 21.0, 5.6, 7.4, 64, -8), G.ellipse(17.5, 11.0, 5.6, 7.0, 64, -25)]
    g = [affinity.rotate(q, -10.0, origin=(0, 0)) for q in [pad] + toes]
    u = unary_union(g)
    minx, miny, maxx, maxy = u.bounds
    s = PAW_W / (maxx - minx)
    g = [affinity.scale(q, s, s, origin=(0, 0)) for q in g]
    u = unary_union(g)
    minx, miny, maxx, maxy = u.bounds
    return [affinity.translate(q, PAW_CX - (minx + maxx) / 2, PAW_CY - (miny + maxy) / 2) for q in g]


# ------------------------------------------------------------------ outlines
def outline():
    return G.rrect(FW, FH, FR, res=16)


def window():
    return G.rrect(WW, WH, WR, WX, WY, res=8)


def front_shape():
    return outline().difference(window())


def glazing_shape():
    return outline().difference(unary_union([G.circle(x, y, HOLE_D / 2, 32) for x, y in PEGS]))


def back_shape():
    slot = box(FW / 2 - SLOT_W / 2, SLOT_Y, FW / 2 + SLOT_W / 2, SLOT_Y + SLOT_H)
    return outline().difference(slot)


def disc(d):
    return G.circle(d / 2, d / 2, d / 2, 48)


def strut_shape():
    """Strut in its own plane: x = depth behind the back's rear face (tab at x < 0), y = height (pre-lean). The
    bottom edge lies on the floor line z = x tan(LEAN), so it sits flat once the frame leans back."""
    th = math.tan(math.radians(LEAN))
    pts = [(0.0, 0.0), (ST_D, ST_D * th), (ST_D, ST_D * th + 8.0), (12.0, ST_H), (0.0, ST_H),
           (0.0, SLOT_Y + SLOT_H - 0.3), (-TAB, SLOT_Y + SLOT_H - 0.3), (-TAB, SLOT_Y + 0.3), (0.0, SLOT_Y + 0.3)]
    g = Polygon(pts).buffer(0)
    return g.buffer(2.0, join_style=1).buffer(-4.0, join_style=1).buffer(2.0, join_style=1).union(
        box(-TAB, SLOT_Y + 0.3, 0.5, SLOT_Y + SLOT_H - 0.3))


# ------------------------------------------------------------------ engraving
def _fit(s, cap, cmin, maxw):
    c = cap
    while A.line_width(s, c, MODE) > maxw:
        c = round(c - A.CAP_STEP, 2)
        if c < cmin - 1e-6:
            return None
    return c


def front_engrave(name=NAME, title=TITLE):
    lt, ln = title_line(title), name_line(name)
    if not ln:
        raise ValueError("business name is required")
    if len(ln) > NAME_MAX:
        raise ValueError(f"name over {NAME_MAX} characters -> NEEDS_REVIEW")
    bad = [c for c in ln if c not in CHARS]
    if bad:
        raise ValueError(f"character(s) {''.join(sorted(set(bad)))!r} not engraved -> NEEDS_REVIEW")
    hits = deny_hits(ln)
    if hits:
        raise ValueError(f"name contains brand / pet-food / vet-chain word(s) {', '.join(hits)} -> NEEDS_REVIEW "
                         "(trademark check)")
    paw = unary_union(paw_pieces())
    t_max = 2 * min(TXT_CX - EDGE, paw.bounds[0] - PAW_CLEAR - TXT_CX)
    n_max = 2 * (TXT_CX - EDGE)
    ct = _fit(lt, T_CAP, T_MIN, t_max)
    cn, n_cx = _fit(ln, N_CAP, N_MIN, n_max), TXT_CX
    if cn is None:              # long names: centre on the frame instead of the window (no paw in the bottom band)
        n_max, n_cx = FW - 2 * EDGE - 0.4, FW / 2
        cn = _fit(ln, N_LONG, N_MIN, n_max)
    if ct is None:
        raise ValueError(f"title '{lt}' does not fit {t_max:.0f} mm at {T_MIN} mm caps -> NEEDS_REVIEW")
    if cn is None:
        raise ValueError(f"name '{ln}' is {A.line_width(ln, N_MIN, MODE):.0f} mm at {N_MIN} mm caps, over "
                         f"{n_max:.0f} mm -> NEEDS_REVIEW (shorten / abbreviate)")
    top_band = (WY + WH, FH)
    t_base = (top_band[0] + top_band[1]) / 2 - ct / 2 - 1.0
    n_base = WY / 2 - cn / 2
    text = unary_union([A.flat_line(lt, ct, MODE, TXT_CX, t_base), A.flat_line(ln, cn, MODE, n_cx, n_base)])
    if not outline().buffer(-EDGE).contains(text):
        raise ValueError("engraving runs within 8 mm of the edge -> NEEDS_REVIEW")
    if text.distance(window()) < WIN_CLEAR:
        raise ValueError("engraving runs into the window -> NEEDS_REVIEW")
    if text.distance(paw) < PAW_CLEAR:
        raise ValueError("title runs into the paw -> NEEDS_REVIEW")
    return text, ct, cn


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        n = p.qty
        mat = n * sqin / 144 * costing.WASTE * sqft
        cut_in = n * p.shape.boundary.length / 25.4
        eng_sqin = n * costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, qty=n, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def fab_unit(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price=PRICE):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = fab_unit(parts)
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + HW_COST + BOX + fee, v


# ------------------------------------------------------------------ assembly
# stack (front = -Y): back [0, -3], spacers [-3, -6] = photo slot, glazing [-6, -9] with the pins in its holes,
# walnut front [-9, -12.2], paw [-12.2, -15.2]
Y_SPC, Y_GLZ, Y_FRT = -tB, -tB - tB, -tB - tB - tA
Y_PAW = Y_FRT - tW


def build(name=NAME, title=TITLE):
    text, ct, cn = front_engrave(name, title)
    x0 = -FW / 2
    pad, *toes = paw_pieces()
    # print fit: between the side spacers, on the bottom spacers, overlapping the window on every side
    assert PEGS[3][0] - PEGS[2][0] - SPACER_D >= PW + 2 * CLR - 1e-6
    assert abs(PEGS[0][1] + _SR - (PY - CLR)) < 1e-6
    assert PX < WX and PX + PW > WX + WW and PY < WY and PY + PH > WY + WH
    for x, y in PEGS:      # every peg hidden behind the walnut border, clear of the print
        assert not G.circle(x, y, _SR).intersects(window().buffer(1.0)), (x, y)
        assert not G.circle(x, y, _SR).intersects(box(PX - CLR + 0.01, PY - CLR + 0.01, PX + PW + CLR - 0.01, FH + 1))
    parts = [
        Part("back", MB, back_shape(), poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 back: plain; the hidden 3.15 x 30 mm slot takes the easel strut's tab."),
        Part("peg_spacer", MB, disc(SPACER_D), poses=[upright(x0 + x - _SR, Y_SPC, y - _SR) for x, y in PEGS],
             note="6 spacer discs (8 mm): glued to the back under the glazing holes = the 3 mm photo slot. "
                  "The two bottom ones carry the print."),
        Part("glazing", MA, glazing_shape(), poses=[upright(x0, Y_GLZ, 0.0)],
             note="Clear cast acrylic 3 glazing, full frame outline, 6 x 5.8 mm peg holes (hidden behind the "
                  "walnut). Peel both films before assembly."),
        Part("peg_pin", MB, disc(PIN_D), poses=[upright(x0 + x - PIN_D / 2, Y_GLZ, y - PIN_D / 2) for x, y in PEGS],
             note="6 pin discs (5 mm): sit in the glazing holes, glued to the spacers and to the walnut front."),
        Part("front", MW, front_shape(), engrave=text, poses=[upright(x0, Y_FRT, 0.0)],
             note="Walnut 3.2 front: 144 x 94 mm photo window; title + business name engraved (per order)."),
        Part("paw_pad", MO, affinity.translate(pad, -pad.bounds[0], -pad.bounds[1]),
             poses=[upright(x0 + pad.bounds[0], Y_PAW, pad.bounds[1])],
             note="Orange acrylic paw pad, glued on the walnut (top-right corner)."),
    ]
    for i, tt in enumerate(toes):
        parts.append(Part(f"paw_toe{i + 1}", MO, affinity.translate(tt, -tt.bounds[0], -tt.bounds[1]),
                          poses=[upright(x0 + tt.bounds[0], Y_PAW, tt.bounds[1])],
                          note="Orange acrylic paw toe, glued on the walnut above the pad."))
    parts.append(Part("strut", MB, strut_shape(), poses=[Pose((-tB / 2, 0.0, 0.0), (90, 0, 90))],
                      note=f"Birch 3 easel strut: tab glued into the back's slot; the frame leans back {LEAN:.0f} deg."))
    v = fab_unit(parts)
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    return parts, dict(title_cap=ct, name_cap=cn, fab=v)


def front_parts(name=NAME, title=TITLE):
    return build(name, title)[0]


min_stroke, min_gap, min_web = A.min_stroke, A.min_gap, A.min_web


@product
def pet_of_the_month_frame():
    parts, info = build()
    front = next(p for p in parts if p.name == "front")
    glaz = next(p for p in parts if p.name == "glazing")
    ms, mg = min_stroke(front.engrave), min_gap(front.engrave)
    mw = min(min_web(front.shape), min_web(glaz.shape), min_web(next(p for p in parts if p.name == "strut").shape))
    assert ms >= A.MIN_STROKE, f"engraved stroke {ms:.2f} mm < 2 mm"
    assert mg >= A.MIN_GAP, f"inner gap {mg:.2f} mm < 1.5 mm"
    assert mw >= A.MIN_WEB, f"web {mw:.2f} mm < 2 mm"
    x0 = -FW / 2
    comps = [
        Component("photo_print_customer", "photo", (PW, PH), "photo",
                  [Pose((x0 + PX, Y_SPC - 0.6, PY), (90, 0, 0))],
                  note="customer's own 4 x 6 in landscape print (render stand-in)"),
    ]
    depth = tB + tB + tA + tW + tO
    prod = Product(
        SLUG, "Pet of the Month Frame", PRICE, "pet",
        f"Pet of the month photo frame, {FW:.0f} x {FH:.0f} x {depth:.0f} mm ({FW / 25.4:.1f} x {FH / 25.4:.1f} in): "
        f"a walnut front engraved \"{title_line()}\" / \"{name_line()}\" around a photo window with clear acrylic "
        f"glazing, a raised orange acrylic paw print and a birch back on an easel strut. Takes a standard 4 x 6 in "
        f"print, dropped in from the top (no tools).",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)", "4 felt dots"],
        assembly=[
            "Peel both protective films off the clear glazing.",
            "Glue the 6 spacer discs (8 mm) on the front of the birch back: lay the glazing on the back, edges "
            "flush, and drop a spacer through each hole to mark its place, then lift the glazing and glue them.",
            "Lay the glazing on the spacers (edges flush with the back), drop a 5 mm pin into each hole and glue it "
            "to the spacer under it.",
            "Put a drop of glue on each pin and lay the walnut front on top, edges flush. Weight with a book for 30 "
            "minutes. Keep glue off the glazing.",
            "Glue the pad and the four toes of the orange paw on the top-right corner of the walnut (use the "
            "printed placement card).",
            "Glue the strut's tab into the slot in the back (strut straight up the back, foot pointing away). Let it "
            "set 1 hour. Stick the felt dots under the back's bottom edge.",
            "Drop a 4 x 6 in landscape print into the slot at the top until it rests on the bottom pegs. To change "
            "it, tip the frame forward and let the print slide out.",
        ],
        sample_text=f"{title_line()} / {name_line()}",
        personalization=f"Title ({', '.join(TITLES)}) and the business name (up to {NAME_MAX} characters, letters, "
                        f"digits, space & ' . -), engraved in bold condensed capitals: title {T_CAP:.0f} mm, name "
                        f"{N_CAP:.0f} mm, both shrinking to {N_MIN:.0f} mm. Brand / pet-food / vet-chain words go to "
                        f"review.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = FW
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    eng = sum(r["eng_sqin"] for r in cost_rows(parts))
    lp, li = build(**LONG)
    cl, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: pet of the month frame (build_priority_70 #31). Price ${PRICE}.\n\n"
        f"Walnut 3.2 front {FW:.0f} x {FH:.0f} mm, window {WW:.0f} x {WH:.0f} mm; clear acrylic glazing; birch back; "
        f"6 pegs; orange paw; easel strut ({LEAN:.0f} deg). Takes a 4 x 6 in print. Title {info['title_cap']} mm, "
        f"name {info['name_cap']} mm caps. Stroke {ms:.2f} mm, gap {mg:.2f} mm, web {mw:.2f} mm. Engraving "
        f"{eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch 10 ${c10:.2f}, margin "
        f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single ${c1:.2f}. Long ({LONG['title']} / {LONG['name']}): fab "
        f"${vl:.2f}, batch 10 ${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod


if __name__ == "__main__":
    parts, info = build()
    for r in cost_rows(parts):
        print(f"{r['part']:11} {r['material']:22} x{r['qty']} mat {r['mat']:5.2f} cut {r['cut_in']:5.1f} in "
              f"${r['cut']:5.2f} eng {r['eng_sqin']:4.2f} sq in")
    for nm, kw in (("default", {}), ("long", LONG)):
        ps, inf = build(**kw)
        c10, v = unit_cost(ps, 10)
        c1, _ = unit_cost(ps, 1)
        cut = sum(r["cut_in"] for r in cost_rows(ps))
        eng = sum(r["eng_sqin"] for r in cost_rows(ps))
        fr = next(p for p in ps if p.name == "front")
        lo = next(pr for pr in range(40, 200) if (pr - (v + HW_COST + BOX + pr * 0.029 + 0.3)) / pr >= 0.5)
        print(f"{nm:8} fab ${v:.2f} (max ${FAB_MAX:.2f}) b10 ${c10:.2f} {100 * (PRICE - c10) / PRICE:.1f}%  "
              f"qty1 ${c1:.2f}  cut {cut:.1f} in  eng {eng:.2f} sq in  caps {inf['title_cap']}/{inf['name_cap']}  "
              f"stroke {A.min_stroke(fr.engrave):.2f} gap {A.min_gap(fr.engrave):.2f}  lowest 50% price ${lo}")
