"""Niche kit (2026-12, high-school wrestlers: senior night, banquets, state): wrestler season plaque.

Concept: 09_Ideabook/image_queue/out/concept/wrestler-season-plaque/main.png: a landscape birch plaque (about
300 x 220 mm) carrying two raised walnut silhouettes of wrestlers facing each other in a neutral stance (heads
in, hands reaching, staggered legs, wrestling shoes, headgear), with two lines of bold engraved text below:
"MASON REYES" / "2026 SEASON  32-4". Generic figures: no school, league or federation logos.

Distinct from sport-plaque (walnut board with a blue acrylic text panel, no figure) and from
senior-athlete-silhouette (one free-standing acrylic athlete on a walnut base): here two cut walnut wrestlers
are glued onto a flat engraved birch panel.

Parts (3 laser parts, 2 materials, 1 vendor: Ponoko):
  board        birch 3, 260 x 195 mm, R6 corners; the text lines are engraved into it.          (Ponoko)
  wrestler_l   walnut 3.2, left wrestler (facing right), traced from the concept.               (Ponoko)
  wrestler_r   walnut 3.2, right wrestler (facing left), traced from the concept.               (Ponoko)
The silhouettes are traced from the concept itself (perspective-corrected, colour-thresholded, potrace via
trace_art.py): art/wrestler-season-plaque/wrestlers.png. No Codex, no image API.
Customer glues the two wrestlers onto the board; nothing is assembled by us.

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

SLUG = "wrestler-season-plaque"
NAME, SEASON, RECORD = "MASON REYES", "2026 SEASON", "32-4"     # concept text: "2026 SEASON  32-4"
EXTRA_SAMPLE = "VARSITY 2023-2026"                          # optional third line (costed as a variant)

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"     # geom.FONTS key: Outfit SemiBold (OFL), a round heavy grotesque like the concept

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 260.0, 195.0, 6.0  # concept "about 300 x 220"; scaled to fit the Step 0 budget (BUILD_NOTES)
ART_W = 274.4                   # traced wrestler group width at concept scale (300 x 220 board)
S = 0.85                        # wrestler scale: group ~236 mm across a 260 mm board (concept: 277 on 300)
TOP = 8.0                       # board top edge to the top of the heads
SMOOTH = 1.5                    # open/close radius on the traced outline: no tip or web under 3 mm
# text: (design cap, max text width). Concept caps are ~22.5 / 17.5 mm; reduced to keep the billed
# engraving boxes inside the Step 0 budget.
# Two lines (standard): name 14 / record 9. With the optional third line the block steps down to
# 12 / 7.5 / 6.5 so the billed engraving (and the margin) stays inside the budget.
LINES2 = ((14.0, 150.0), (9.0, 125.0))                    # (design cap, max width) per line
LINES3 = ((12.0, 128.0), (7.5, 104.0), (6.5, 90.0))
GAP_1, GAP_2 = 7.0, 5.0         # name -> record line, record -> optional line (between cap bands)
BOTTOM, FEET_CLEAR = 13.0, 5.0  # text block stays between the bottom margin and 5 mm under the feet
MIN_CAP = 6.0                   # brief: text >= 6 mm caps
MIN_STROKE = 2.0
BOLDS = (0.30, 0.40, 0.50, 0.60, 0.70, 0.80)   # outward offset tried in turn until strokes are >= 2 mm

PRICE = 59
HW_COST = 0.65         # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15
BOX = 2.00             # ESTIMATE: flat kraft mailer ~300 x 240 mm with card stiffener + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 300 x 240 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)
PONOKO = ("walnut", "birch")   # Ponoko-only: Pololu closed to new laser projects through the end of 2026


# ------------------------------------------------------------------ board + wrestlers
def board_shape():
    return G.rrect(BW, BH, BR)


def wrestlers():
    """[left, right] walnut wrestlers in board coords (mm), traced from the concept."""
    g = art("wrestler-season-plaque/wrestlers", width=ART_W * S, cx=0.0, cy=0.0, simplify=0.1)
    g = g.buffer(SMOOTH, join_style=1).buffer(-2 * SMOOTH, join_style=1).buffer(SMOOTH, join_style=1)
    ps = sorted((p for p in G.polys(g) if p.area > 100), key=lambda p: p.bounds[0])
    if len(ps) != 2:
        raise ValueError(f"expected 2 wrestlers, traced {len(ps)}")
    grp = unary_union(ps)
    x0, y0, x1, y1 = grp.bounds
    dx, dy = BW / 2 - (x0 + x1) / 2, BH - TOP - y1
    out = []
    for p, ear in zip(ps, EARS):
        p = affinity.translate(_smooth(G.drop_small_holes(p, 50.0)), dx, dy)
        if EAR_GUARDS:
            p = p.difference(ear_slot(*_ear_xy(ear)))
            p = max(G.polys(p), key=lambda q: q.area)
        out.append(p.simplify(0.05))
    return out


def _smooth(p, step=0.5, win=4.0):
    """Moving-average the traced outline along its length (4 mm window): takes out the pixel wobble of the
    trace (cleaner edge, ~1 in less cut) without moving the pose."""
    ring = p.exterior
    n = int(ring.length / step)
    pts = [ring.interpolate(i * ring.length / n).coords[0] for i in range(n)]
    h = int(win / step) // 2
    out = []
    for i in range(n):
        win_pts = [pts[(i + j) % n] for j in range(-h, h + 1)]
        out.append((sum(q[0] for q in win_pts) / len(win_pts), sum(q[1] for q in win_pts) / len(win_pts)))
    return Polygon(out).buffer(0)


# headgear ear guards: centre of each ear cup in the rectified concept (mm from the concept board's top-left,
# 300 x 220 frame), and the traced group's bounds in that frame.
EARS = ((128.0, 26.5), (184.0, 27.0))
ART_CX, ART_TOP = 151.25, 9.25
EAR_GUARDS = True
EAR_R, SLOT_W, EAR_GAP = 4.6, 2.2, 3.0      # ring centre-line radius, slot width, opening at the bottom


def _ear_xy(e):
    return BW / 2 + (e[0] - ART_CX) * S, BH - TOP - (e[1] - ART_TOP) * S


def ear_slot(cx, cy):
    """C-shaped 2.2 mm cut-through slot: the birch shows through as a light ear-guard ring. Open at the
    bottom (where the chin strap runs), so the inner disc stays attached to the head."""
    ring = Point(cx, cy).buffer(EAR_R + SLOT_W / 2, 64).difference(Point(cx, cy).buffer(EAR_R - SLOT_W / 2, 64))
    gap = G.rect(EAR_GAP, EAR_R + SLOT_W, cx - EAR_GAP / 2, cy - EAR_R - SLOT_W)
    return ring.difference(gap)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_k9_retirement_plaque."""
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
    """Shrink-to-fit cap height (same rule as personalize.effective_cap with fit = shrink)."""
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _line(s, cap, cy, max_w):
    """One bold line centred on the board, caps centred on cy. Emboldened just enough for >= 2 mm strokes."""
    c = fit_cap(s, cap, max_w)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    g0 = G.text(s, FONT, c, x=BW / 2, y=cy - c / 2, align="center")
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def record_line(season, record):
    season, record = (season or "").strip().upper(), (record or "").strip().upper()
    return f"{season}  {record}" if season and record else (season or record)


def text_geom(name, season, record, extra, feet_y):
    """Engraving for 2 or 3 lines, block centred between the bottom margin and the wrestlers' feet."""
    texts = [name.strip().upper(), record_line(season, record)]
    if extra and extra.strip():
        texts.append(extra.strip().upper())
    lines = [(t, c, w) for t, (c, w) in zip(texts, LINES3 if len(texts) == 3 else LINES2)]
    caps = [fit_cap(s, c, w) for s, c, w in lines]
    gaps = [GAP_1, GAP_2][:len(lines) - 1]
    block = sum(caps) + sum(gaps)
    zone_lo, zone_hi = BOTTOM, feet_y - FEET_CLEAR
    if block > zone_hi - zone_lo:
        raise ValueError("text block does not fit under the wrestlers")
    top = (zone_lo + zone_hi) / 2 + block / 2
    out, used = [], []
    for i, (s, cap, w) in enumerate(lines):
        cy = top - caps[i] / 2
        g, c = _line(s, cap, cy, w)
        out.append(g)
        used.append(c)
        top -= caps[i] + (gaps[i] if i < len(gaps) else 0.0)
    return unary_union(out), used


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, season=SEASON, record=RECORD, extra=""):
    board = board_shape()
    wl, wr = wrestlers()
    feet_y = min(wl.bounds[1], wr.bounds[1])
    eng, caps = text_geom(name or "", season or "", record or "", extra or "", feet_y)
    if not board.buffer(-8.0).contains(eng):
        raise ValueError("engraving runs within 8 mm of the board edge")
    for w in (wl, wr):
        if w.buffer(3.0).intersects(eng):
            raise ValueError("engraving runs under a wrestler")
        if not board.buffer(-4.0).contains(w):
            raise ValueError("wrestler overhangs the board")
    if wl.distance(wr) < 4.0:
        raise ValueError("wrestlers touch")
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(-BW / 2, 0.0, 0.0)],
             note="Birch 3 panel, text engraved (top face). Peel the masking after engraving."),
    ]
    for nm, w, side in (("wrestler_l", wl, "left, facing right"), ("wrestler_r", wr, "right, facing left")):
        x0, y0 = w.bounds[0], w.bounds[1]
        parts.append(Part(nm, MW, affinity.translate(w, -x0, -y0), poses=[upright(-BW / 2 + x0, -tb, y0)],
                          note=f"Walnut 3.2 wrestler ({side}). Glue to the board."))
    comps = [
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                  [Pose((-20.0, 0.0, BH - 30.0))], note="included: self-adhesive sawtooth hanger"),
    ]
    return parts, comps, caps


def placement(parts=None):
    """Customer placement guide (mm from the board's bottom-left corner)."""
    if parts is None:
        parts = build()[0]
    out = {}
    for p in parts[1:]:
        x_left = p.poses[0].loc[0] + BW / 2
        out[p.name] = (x_left, p.poses[0].loc[2])
    return out


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def _route(mat):
    return "Ponoko" if mat.startswith(PONOKO) else costing.RATES[mat][0]


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route=_route(p.material), mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits: Ponoko floor $50 per order."""
    by = {}
    for r in cost_rows(parts):
        by[r["route"]] = by.get(r["route"], 0.0) + r["mat"] + r["cut"] + r["eng"]
    mins = {"Pololu": costing.ROUTE_MIN["Pololu"], "Ponoko": PONOKO_MIN}
    fab = sum(max(v * n, mins.get(rt, 0.0)) for rt, v in by.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, by


NOTES = """Niche list: high-school wrestlers (senior night, end-of-season banquets, state qualifiers and placers; parents, coaches and booster clubs). Niche typical price $30-65: median used **$47.50** (build_priority_43; ceiling +25% = $59.38). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Birch 3 panel {bw:.0f} x {bh:.0f} mm (R6 corners) with two raised walnut 3.2 wrestlers facing each other in a neutral stance ({gw:.0f} x {gh:.0f} mm as a pair), traced from the approved concept itself (perspective-corrected, colour-thresholded, potrace; no Codex, no image API). Generic figures: no school, league or federation logos. Text engraved in the birch: Outfit SemiBold (geom.FONTS "clean_bold", OFL), caps {caps} mm, emboldened until every stroke is >= 2 mm. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`, morphological opening test). Optional third line (weight class, state placer or varsity years) at 7 mm caps.

**Vendor split.** Ponoko only, one order and one shipment: birch panel and both walnut wrestlers (Pololu is closed to new laser projects through the end of 2026). Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (Ponoko's own birch / engraving prices are not verified); walnut at costing.py's walnut_3 ESTIMATE rate. Ponoko parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name, season, record (+ optional line) -> `personalize.py --csv` writes the personalised birch board file + packing slip | Store automation (`personalize.py`) | Only the board changes per order; the wrestlers never change. Long lines are shrunk to fit; under 6 mm letters or a stroke under 2 mm goes to NEEDS_REVIEW.csv |
| Cut + engrave the birch board; cut the two walnut wrestlers | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint. Pololu closed to new laser work through 2026 |
| Glue sachet, felt dots, sawtooth hanger, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the wrestlers to the board; stick on the hanger or felt dots | Customer (~5 min + 1 h glue) | Placement guide in the assembly steps |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def wrestler_season_plaque():
    parts, comps, caps = build()
    board = parts[0]
    ms = min_stroke(board.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    wl, wr = parts[1], parts[2]
    pl = placement(parts)
    gx0 = pl["wrestler_l"][0]
    gx1 = pl["wrestler_r"][0] + wr.shape.bounds[2]
    gh = max(wl.shape.bounds[3], wr.shape.bounds[3])
    feet = min(pl["wrestler_l"][1], pl["wrestler_r"][1])
    prod = Product(
        SLUG, "Wrestler Season Plaque", PRICE, "sport",
        f"Wrestling season plaque, {BW:.0f} x {BH:.0f} x {tb + tw:.1f} mm "
        f"({BW / 25.4:.1f} x {BH / 25.4:.1f} in): birch panel with two raised walnut wrestlers facing off "
        f"in stance, engraved \"{NAME}\" / \"{record_line(SEASON, RECORD)}\". Optional third line for weight "
        f"class, state placer or varsity years. Generic figures, no logos. Leans on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            f"Lay the birch panel face up, text at the bottom. Dry-fit the two walnut wrestlers facing each "
            f"other: the left wrestler's back foot {pl['wrestler_l'][0]:.0f} mm in from the left edge, the right "
            f"wrestler's back foot {BW - gx1:.0f} mm in from the right edge, all feet {feet:.0f} mm above the "
            f"bottom edge (just above the name).",
            "Mark the foot line lightly with a pencil, lift one wrestler, and spread a thin layer of glue on its "
            "back, keeping 3 mm clear of the edges.",
            "Press it in place, repeat with the other, wipe off any squeeze-out with a damp cloth, lay a book on "
            "top and leave for 1 hour.",
            "Wall: stick the sawtooth hanger centred on the back, about 30 mm below the top edge. Shelf: stick "
            "the felt dots on the back near the bottom and lean it against the wall.",
        ],
        sample_text=f"{NAME} / {record_line(SEASON, RECORD)}",
        personalization="Name (shrinks to fit 150 mm), season (e.g. 2026 SEASON or SENIOR SEASON), record "
                        "(e.g. 32-4), optional third line (e.g. 152 LBS, STATE PLACER 4TH, VARSITY 2023-2026). "
                        "No school, league or federation logos or mascots.",
    )
    prod._hw_cost = HW_COST
    c10, by = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    vparts, _, vcaps = build(extra=EXTRA_SAMPLE)
    v10, _ = unit_cost(vparts, 10, PRICE)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 47.5 - 1) * 100, bw=BW, bh=BH, gw=gx1 - gx0, gh=gh,
                     caps="/".join(f"{c:.1f}" for c in caps), ms=ms, pon=by.get("Ponoko", 0.0))
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. With the optional third "
          f"line (\"{EXTRA_SAMPLE}\", caps {'/'.join(f'{c:.1f}' for c in vcaps)} mm): batch 10 ${v10:.2f}, "
          f"margin {(PRICE - v10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
