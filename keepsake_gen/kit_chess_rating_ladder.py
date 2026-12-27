"""Niche kit (2026-12, chess players - rating milestones): chess rating ladder plaque + add-on milestone tab.

Concept: 09_Ideabook/image_queue/out/concept/chess-rating-ladder/main.png: a tall walnut board, a raised birch
chess king at the top, a birch name plate "ARJUN PATEL", then a ladder of tabs alternating birch / black
acrylic engraved 800, 1000, 1200, 1500, sitting in a recessed channel with stepped (notched) edges.

Distinct from chess-king (a 3D cross-slotted king trophy on a chessboard plinth): this is a flat wall/desk
plaque that grows with the player; new milestone tabs are a separate add-on product ordered by number.

Parts (all 3 mm, one layer on a back board, no finger joints, no rails):
  board      walnut 3.2, 100 x 280 mm (spec 120 x 320, trimmed for the price), rounded corners; 14 small
             rung ticks engraved either side of the ladder, so all 6 slots (2 still blank) read as a ladder.
  king       birch 3, traced king silhouette (art/chess-rating-ladder/king.png), glued on.
  nameplate  birch 3, rounded plate, "ARJUN PATEL" engraved.
  tab_*      birch 3 (800, 1200) and black cast acrylic 3, Ponoko (1000, 1500), stepped ends like the
             concept. Each tab presses on between its two ticks with two removable glue dots, so tabs can be
             added or moved later (slot-in, not a captured slide: a channel layer cost too much, see notes).
  6 rungs: 4 filled + 2 blank for the next milestones (add-on product chess-rating-ladder-tab).

World: board centred on x = 0, back face on y = 0, front toward -Y, bottom edge on z = 0, mm. The product
leans back LEAN degrees on a bought black plate stand (render only).

Per-order files:
    python kit_chess_rating_ladder.py --csv orders.csv [--name batch]       # main kit (name + up to 6 ratings)
        columns: name, ratings (e.g. "800 1000 1200 1500") [, order_id]
    python kit_chess_rating_ladder.py --addon addons.csv [--name week-51]  # add-on tabs, ganged
        columns: rating, rung (1-6, optional: picks the colour), colour (birch|black, optional) [, order_id]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import ART_DIR, art  # noqa: E402

SLUG = "chess-rating-ladder"
ADDON_SLUG = "chess-rating-ladder-tab"
NAME = "ARJUN PATEL"
RATINGS = ("800", "1000", "1200", "1500")

model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8"), Ponoko stock colour', render="black_metal", laser=True))
# costing.py has no coloured-acrylic rate yet: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
costing.RATES.setdefault("acrylic_black_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                             "https://www.ponoko.com/laser-cutting/acrylic"))

MW, MB, MK = "walnut_3", "birch_3", "acrylic_black_3"
TW, TB = T(MW), T(MB)
FONT = "clean_bold"                 # Outfit SemiBold (OFL, bundled): rounded geometric bold sans like the concept

# ------------------------------------------------------------------ dimensions (board coords, mm)
W, H, R_CORNER = 100.0, 280.0, 14.0     # spec 120 x 320: trimmed to fit the price (see notes)
N_RUNGS = 6                         # 4 filled + 2 blank future rungs
PITCH = 23.0                        # rung pitch
TAB_H = PITCH - 2.0                 # 2 mm walnut gap between tabs
TAB_W = 64.0                        # tab body width (ears add 2 x EAR)
EAR = 2.5                           # stepped tab ends (the concept's notched look)
EAR_Y0, EAR_Y1 = 0.20, 0.62         # ear spans this fraction of the tab height (lower half, as in the concept)
LAD_Y0 = 14.0                       # ladder bottom (board coords)
LAD_TOP = LAD_Y0 + N_RUNGS * PITCH
TICK_W, TICK_H, TICK_GAP = 5.0, 2.0, 1.5   # engraved rung ticks either side of the ladder
PLATE_W, PLATE_H, PLATE_R = TAB_W + 12.0, 19.0, 4.0
PLATE_Y = LAD_TOP + 4.0
KING_H = 84.0
KING_Y = PLATE_Y + PLATE_H + 7.0
NAME_CAP, NUM_CAP = 7.0, 8.0
LEAN = 9.0

PRICE = 49
ADDON_PRICE = 12
HW_COST = 1.51      # ESTIMATE: glue sachet 0.30 + 12 removable glue dots 0.11 + adhesive sawtooth hanger 0.20
                    #           + black plate stand (5-6 in, bulk) 0.90
BOX = 1.90          # ESTIMATE: flat kraft mailer 330 x 150 + printed card
ADDON_HW, ADDON_BOX = 0.05, 0.85     # 2 removable glue dots; stiff card envelope + card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 12 removable glue dots, sawtooth hanger, plate stand, flat mailer + card")
ADDON_EXTRAS = (round(ADDON_HW + ADDON_BOX, 2), "2 removable glue dots, stiff card envelope + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
costing.EXTRAS.setdefault(ADDON_SLUG, ADDON_EXTRAS)


def rung_y(i):
    """Bottom of tab i (0 = top rung) in board coords."""
    return LAD_Y0 + (N_RUNGS - 1 - i) * PITCH + (PITCH - TAB_H) / 2


def tab_colour(i):
    return MB if i % 2 == 0 else MK


# ------------------------------------------------------------------ shapes
def king_fallback(h=KING_H):
    """Hand-built front silhouette (used only if the traced art is missing)."""
    prof = [(23, 0), (23, 4.5), (20, 5.5), (20, 9), (17.5, 10.5), (14, 14.5), (12, 18), (9.5, 26), (7.6, 38),
            (6.8, 50), (7.2, 55), (11, 55.5), (11, 57.5), (13.5, 58), (13.5, 61), (10, 61.5), (10, 63.5),
            (7.5, 64), (9.5, 72), (12.5, 80), (14.5, 84), (14, 86), (4, 86.5), (3.2, 89)]
    pts = prof + [(-x, y) for x, y in reversed(prof)]
    body = Polygon(pts).buffer(0.8).buffer(-0.8)
    cross = unary_union([G.rrect(6.0, 13.0, 1.2, -3.0, 88.0), G.rrect(15.0, 5.0, 1.2, -7.5, 93.0)])
    g = unary_union([body, cross])
    return affinity.scale(g, h / 101.0, h / 101.0, origin=(0, 0))


def king_shape():
    """King silhouette, bottom centre at (0, 0)."""
    if os.path.exists(os.path.join(ART_DIR, SLUG, "king.json")):
        g = art(f"{SLUG}/king", height=KING_H)
        g = max(G.polys(g), key=lambda p: p.area)
        g = Polygon(g.exterior)                       # one solid piece, no stray holes
        g = g.buffer(-1.0).buffer(1.0)                # drop any web thinner than 2 mm
        g = max(G.polys(g), key=lambda p: p.area)
        g = g.simplify(0.05)
    else:
        g = king_fallback()
    b = g.bounds
    return affinity.translate(g, -(b[0] + b[2]) / 2, -b[1])


def tab_shape():
    """Tab, lower-left of the body at (EAR, 0); ears on both ends over the lower half."""
    body = G.rrect(TAB_W, TAB_H, 1.0, EAR, 0)
    e0, e1 = TAB_H * EAR_Y0, TAB_H * EAR_Y1
    ears = [G.rrect(EAR + 1.0, e1 - e0, 0.6, 0, e0), G.rrect(EAR + 1.0, e1 - e0, 0.6, EAR + TAB_W - 1.0, e0)]
    return unary_union([body] + ears)


def ticks():
    """Engraved rung ticks on the board (board coords): one either side of every rung boundary, so all 6 slots,
    the 2 blank ones included, read as a ladder and the customer can square each tab between two ticks."""
    xl = (W - TAB_W) / 2 - EAR - TICK_GAP - TICK_W
    xr = (W + TAB_W) / 2 + EAR + TICK_GAP
    return unary_union([G.rect(TICK_W, TICK_H, x, LAD_Y0 + j * PITCH - TICK_H / 2)
                        for j in range(N_RUNGS + 1) for x in (xl, xr)])


def plate_engraving(name, w=PLATE_W, h=PLATE_H):
    g, fit = R.fit_text(name.upper(), FONT, NAME_CAP, w / 2, h / 2 - NAME_CAP / 2, w - 10)
    return g.buffer(0.15, join_style="round"), fit


def tab_engraving(num):
    x0 = EAR
    g, fit = R.fit_text(str(num), FONT, NUM_CAP, x0 + TAB_W / 2, TAB_H / 2 - NUM_CAP / 2, TAB_W - 16, tracking=0.6)
    return g.buffer(0.15, join_style="round"), fit


# ------------------------------------------------------------------ assembly
def build(name=NAME, ratings=RATINGS):
    xl = -W / 2
    y_front = -TW                                     # front face of the board = back face of the front layer
    up = lambda x, z: upright(xl + x, y_front, z)     # noqa: E731 - front-layer pose from board coords
    parts = [Part("board", MW, G.rrect(W, H, R_CORNER), engrave=ticks(), poses=[upright(xl, 0.0, 0.0)],
                  note="Walnut 3.2 back board. Engrave the 14 small rung ticks (solid) on the front.")]
    k = king_shape()
    kb = k.bounds
    parts.append(Part("king", MB, affinity.translate(k, -kb[0], 0), poses=[up(W / 2 + kb[0], KING_Y)],
                      note="Birch 3 king silhouette (traced art). Cut only. Glue to the board."))
    pe, pfit = plate_engraving(name)
    parts.append(Part("nameplate", MB, G.rrect(PLATE_W, PLATE_H, PLATE_R), engrave=pe,
                      poses=[up((W - PLATE_W) / 2, PLATE_Y)],
                      note=f"Birch 3 name plate, \"{name.upper()}\" engraved solid. Glue to the board."))
    fits = [pfit]
    tab_x = (W - TAB_W) / 2 - EAR
    for i, num in enumerate(ratings):
        te, f = tab_engraving(num)
        fits.append(f)
        mat = tab_colour(i)
        col = "birch" if mat == MB else "black"
        parts.append(Part(f"tab_{i + 1}_{col}_{num}", mat, tab_shape(), engrave=te,
                          engrave_render=("eng_frost" if mat == MK else None),
                          poses=[up(tab_x, rung_y(i))],
                          note=(f"Rung {i + 1} tab, {'birch 3' if mat == MB else 'black cast acrylic 3 (Ponoko)'}, "
                                f"\"{num}\" engraved. Sits between its rung ticks on 2 removable glue dots.")))
    comps = stand_components()
    return parts, comps, min(fits)


def stand_components():
    """Black wire plate stand (bought, included): front ledge + back leg. Poses are in the pre-lean frame."""
    L = math.radians(LEAN)

    def unlean(y, z):                                  # world (after lean) -> root frame
        return y * math.cos(L) - z * math.sin(L), y * math.sin(L) + z * math.cos(L)

    comps = []
    for sx in (-1, 1):                                 # two front hooks with a lip
        x = sx * 34.0 - 4.0
        comps.append(Component(f"stand_hook_{'L' if sx < 0 else 'R'}", "box", (8.0, 10.0, 3.0), "black_metal",
                               [Pose((x, -TW - 10.0, 0.0))], note="plate stand (bought, included)"))
        comps.append(Component(f"stand_lip_{'L' if sx < 0 else 'R'}", "box", (8.0, 2.5, 9.0), "black_metal",
                               [Pose((x, -TW - 10.0, 0.0))], note="plate stand (bought, included)"))
    # back leg: from the board back at 125 mm up to the floor behind
    top_w = (125 * math.sin(L) + 1.0, 125 * math.cos(L))
    foot_w = (top_w[0] + 60.0, 0.0)
    dy, dz = top_w[0] - foot_w[0], top_w[1] - foot_w[1]
    phi = math.degrees(math.atan2(-dy, dz))
    ln = math.hypot(dy, dz)
    fy, fz = unlean(*foot_w)
    comps.append(Component("stand_leg", "box", (5.0, 3.0, ln), "black_metal",
                           [Pose((-2.5, fy, fz), (phi + LEAN, 0, 0))], note="plate stand (bought, included)"))
    return comps


# ------------------------------------------------------------------ cost
def margin(prod, price, box, n=10):
    c = R.cost_per_unit(prod, n, price, box=box)
    return c, (price - c) / price


NOTES = """Niche list: chess players, rating milestones (scholastic parents and adult club players; typical price US$25-45, niche list estimate $30-50). Built from the 2026-12 concept image.

**Design.** A walnut 3.2 board ({w:.0f} x {h:.0f} mm) carries everything on one 3 mm layer: a traced birch king (art/chess-rating-ladder/king.png, Codex, traced with trace_art.py), a birch name plate engraved "{name}" ({ncap:.0f} mm caps, Outfit SemiBold), and a ladder of {n} rungs marked by small engraved ticks either side (the 2 lower rungs stay blank for the next milestones). Tabs alternate birch / black acrylic (rung 1 birch, rung 2 black, ...), numbers {tcap:.0f} mm caps engraved solid (black acrylic engraves frosted white); their stepped ends copy the concept. Each tab sits between two ticks on two removable glue dots, so a tab can be added, moved or re-ordered later. No federation names or logos anywhere.

**Price fit (what changed from the spec).** The spec build (120 x 320 board, two notched walnut rails forming the recessed slide-in channel, 11 mm numbers) costs $32.85 at batch 10: 33% margin at $49. The channel alone is ~$4.50 of cut (a window + backing is ~$6.70), and the niche sells at $25-45. So this build drops the channel (the tabs press on between engraved ticks), trims the board to {w:.0f} x {h:.0f} mm, and uses 8 mm numbers / 7 mm name. Alternatives for Andrew: 110 x 300 with the same design at $55 (~51%); the full spec with the rail channel needs ~$66.

**Profit choices.** Cut length is the cost driver, so: one 3 mm layer, no finger joints, no channel, short engraved blocks only (ticks are tiny blocks). Stand: a bought black plate stand (included), or the adhesive sawtooth hanger for the wall.

**Vendor split.** Walnut board: Ponoko solid walnut 3.2 (Pololu has no walnut). King, name plate and birch tabs: Ponoko birch ply 3 mm so the whole kit is one Ponoko order and one shipment (Pololu birch is the cheaper alternative if Andrew splits it). Black tabs: Ponoko stock black cast acrylic 3 mm (1 acrylic colour). costing.py prices walnut and birch at its Pololu-route rates (walnut rate is an ESTIMATE) and black acrylic at the COSTING.md coloured-acrylic estimate ($6/sq ft, $0.15/in).

**Add-on (zero-touch repeat purchase).** New milestones are a separate product, `{addon}` (${aprice}), ordered by number: the order form asks for the rating and the rung (1-6), and the rung sets the colour (odd = birch, even = black) so the alternation continues with no decision by anyone. Add-on tabs are ganged weekly with the main-kit orders on the same Ponoko account (`--addon` CSV batch), so the vendor minimum is spread. Players past 6 milestones: sell the "extension ladder" later (decision for Andrew).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid orders -> CSV -> `kit_chess_rating_ladder.py --csv` (kits) and `--addon` (add-on tabs) -> files to Ponoko | **Store automation (not built yet; Andrew today)** | Same order-export step every personalised kit has. Name plate and tabs are generated per order with fit checks (CHECK if text shrinks below 85%); colour of an add-on tab comes from its rung number, so no manual choice |
| Cut + tick-engrave the board, cut the king, cut + engrave name plate and tabs, pack flat | Fabricator (Ponoko, one order: walnut 3.2, birch 3, black acrylic 3) | Comes off the laser finished; no stain, no paint |
| Glue sachet, glue dots, sawtooth hanger, plate stand | Hardware supplier, drop-shipped to the fabricator (or Ponoko-packed if they stock it) | Stock catalog items |
| Glue king and name plate to the board; press the tabs on | Customer (~10 min + 1 h glue) | |
| New milestone | Customer orders `chess-rating-ladder-tab` with the rating and rung number | Ships flat in a card envelope with 2 glue dots |
"""


@product
def chess_rating_ladder():
    parts, comps, fit = build()
    prod = Product(
        SLUG, "Chess Rating Ladder Plaque", PRICE, "hobby",
        f"Chess rating milestone plaque, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): a walnut board with a "
        f"raised birch chess king, an engraved birch name plate and a {N_RUNGS}-rung ladder of slot-in milestone "
        "tabs alternating birch and black acrylic (4 included, 2 blank rungs for the next milestones). Stands on "
        "the included plate stand or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)", "12 removable glue dots 8 mm (2 per tab + spares)",
                  "Self-adhesive sawtooth hanger", "Black plate stand 5-6 in (bulk)"],
        assembly=[
            "Lay the walnut board face up. Glue the name plate centred about 4 mm above the top pair of ticks, "
            "and the king centred above it. Weigh it down with books for 1 hour.",
            "Put two removable glue dots on the back of each tab and press the tabs on from the top rung down "
            "(lowest rating on top), each one squared between its two pairs of ticks. Leave the lower rungs "
            "empty for the next milestones.",
            "Stand it on the plate stand, or stick the sawtooth hanger centred on the back, 25 mm below the top edge.",
            "New milestone? Order the add-on tab with the rating and the rung number and press it into that rung.",
        ],
        sample_text=f"{NAME} / " + " / ".join(RATINGS),
        personalization="NAME (up to ~13 characters at full size) and up to 6 ratings (3-4 digits each); "
                        "4 tabs are included, extra tabs at order time or later are the add-on product.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    c, m = margin(prod, PRICE, BOX)
    a = make_addon()
    ac, am = margin(a, ADDON_PRICE, ADDON_BOX)
    prod.process_notes = (NOTES.format(w=W, h=H, name=NAME, ncap=NAME_CAP, tcap=NUM_CAP, n=N_RUNGS, addon=ADDON_SLUG,
                                       aprice=ADDON_PRICE)
                          + f"\n## Cost (costing.py method, batch of 10)\n\nKit: unit cost ${c:.2f}, margin "
                            f"**{m * 100:.1f}%** at ${PRICE}. Add-on tab (ganged 10 per order): ${ac:.2f}, margin "
                            f"**{am * 100:.1f}%** at ${ADDON_PRICE}. Prices are estimates.\n\n" + TOUCH)
    return prod


def make_addon(num="1800", rung=5, mat=None):
    mat = mat or tab_colour(rung - 1)
    te, _ = tab_engraving(num)
    a = Product(
        ADDON_SLUG, "Chess Rating Ladder - add-on milestone tab", ADDON_PRICE, "hobby",
        f"Add-on milestone tab for the Chess Rating Ladder: one {TAB_W:.0f} x {TAB_H:.0f} mm tab engraved with the "
        "new rating; birch for odd rungs, black acrylic for even rungs, so the ladder keeps alternating.",
        [Part("tab", mat, tab_shape(), engrave=te, engrave_render=("eng_frost" if mat == MK else None),
              poses=[upright(-TAB_W / 2 - EAR, 0.0, 0.0)],
              note=f"Add-on tab \"{num}\" for rung {rung}")],
        camera="front_3q", stand="table", priority=2,
        hardware=["2 removable glue dots 8 mm"],
        assembly=["Put the two glue dots on the back of the tab and press it on at its rung, squared between the ticks."],
        sample_text=num, personalization="Rating (3-4 digits) and rung number 1-6 (sets the colour).",
        process_notes="Repeat purchase for chess-rating-ladder. Ganged weekly with the kit orders (Ponoko). "
                      "Costed at a batch of 10 tabs.")
    a._hw_cost = ADDON_HW
    return a


@product
def chess_rating_ladder_tab():
    a = make_addon()
    c, m = margin(a, ADDON_PRICE, ADDON_BOX)
    a.process_notes += f" Unit cost ${c:.2f}, margin {m * 100:.1f}% at ${ADDON_PRICE}."
    return a


# ------------------------------------------------------------------ per-order CSV batches
def _ratings(s):
    out = [t for t in s.replace(",", " ").replace("/", " ").split() if t]
    for t in out:
        if not (t.isdigit() and 2 <= len(t) <= 4):
            raise ValueError(f"rating {t!r} must be 2-4 digits")
    if len(out) > N_RUNGS:
        raise ValueError(f"at most {N_RUNGS} ratings")
    return out


def make_order_plate(row):
    name = row["name"].strip()
    _ratings(row.get("ratings", "") or " ".join(RATINGS))      # invalid ratings -> ERROR row in the manifest
    pe, fit = plate_engraving(name)
    return Part("nameplate", MB, G.rrect(PLATE_W, PLATE_H, PLATE_R), engrave=pe), name, fit


def run_kits_batch(csv_path, name=None):
    out, man = R.run_csv_batch(SLUG, csv_path, name, ["name"], make_order_plate, ["order_id", "name", "ratings"],
                               shared_note="Also cut {n} x board (with ticks) and king from the standard files.")
    # tabs for every valid row (same folder)
    for i, r in enumerate(R.read_csv(csv_path), 1):
        try:
            nums = _ratings(r.get("ratings", "") or " ".join(RATINGS))
        except ValueError as e:
            print(f"row {i}: ERROR {e}")
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        for k, num in enumerate(nums):
            mat = tab_colour(k)
            te, fit = tab_engraving(num)
            R.write_part_files(Part("tab", mat, tab_shape(), engrave=te), out, f"{oid}_rung{k + 1}_{num}__tab",
                               f"{SLUG} - rung {k + 1} - {num} - {model.MATERIALS[mat]['label']}")
    return out, man


def make_addon_tab(row):
    num = _ratings(row["rating"])
    if len(num) != 1:
        raise ValueError("one rating per add-on row")
    rung = int(row.get("rung") or 0)
    col = (row.get("colour") or row.get("color") or "").strip().lower()
    if col in ("birch", "wood"):
        mat = MB
    elif col == "black":
        mat = MK
    elif 1 <= rung <= N_RUNGS:
        mat = tab_colour(rung - 1)
    else:
        raise ValueError("give rung 1-6 or colour birch/black")
    te, fit = tab_engraving(num[0])
    return Part("tab", mat, tab_shape(), engrave=te), f"{num[0]}-{'birch' if mat == MB else 'black'}", fit


def run_addon_batch(csv_path, name=None):
    return R.run_csv_batch(ADDON_SLUG, csv_path, name, ["rating"], make_addon_tab,
                           ["order_id", "rating", "rung", "colour"],
                           shared_note="{n} add-on tabs; pack each with 2 glue dots in a card envelope.")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chess rating ladder: per-order files")
    ap.add_argument("--csv", help="kit orders: name, ratings [, order_id]")
    ap.add_argument("--addon", help="add-on tabs: rating, rung | colour [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    if a.csv:
        o, m = run_kits_batch(a.csv, a.name)
        R.print_manifest(o, m, "name")
    if a.addon:
        o, m = run_addon_batch(a.addon, a.name)
        R.print_manifest(o, m, "rating")
    if not (a.csv or a.addon):
        ap.error("give --csv and/or --addon")
