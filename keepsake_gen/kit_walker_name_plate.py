"""Niche kit (care homes / assisted living): large-print walker / rollator name plate (MODEL_QUEUE row 83).

Concept: 09_Ideabook/image_queue/out/concept/walker-name-plate/main.png: a birch plate with rounded ends and four
zip-tie slots, engraved dark with a big first name "WALTER" and a room line "APT 212", fixed to the grey crossbar of
a folding walker with white zip ties (short white tabs show at each slot, running to the nearest long edge).
Ranking: 09_Ideabook/niche_batches/build_priority_70.csv row 1 (BUILD, 10-pack only, $209 = $20.90 a plate).

One laser part per plate (a pack = N plates, each a different name; one pack = one Ponoko order):
  plate  Baltic birch ply 3 mm, 120 x 40 mm, R14 corners, 4 zip-tie slots 6.0 x 2.2 mm (round ends) whose
         long axis runs along the plate, centred 10.5 mm in from each end and 6 mm in from the long edge.
         Engraved on the front: NAME (Outfit ExtraBold, as big as the plate allows: up to 20 mm caps) and ROOM
         (Outfit ExtraBold, 10 mm caps). The tie tabs between each slot and its edge are kept clear of text.
Fixing (customer, no tools): 2 bought 200 mm nylon zip ties per plate (white, 3.6-4.8 mm wide). Each tie runs on the
front only from a slot to its edge (the white tab in the concept), over the edge, round the crossbar, round the
other long edge and back up behind the plate through the other slot, so the front face stays clear. The head
sits under the bar.

Vendor: Ponoko only (vendors {"*": "Ponoko"}), costed at costing.py's Pololu-route birch_3 rates as the proxy.
World: mm, z up, the plate's engraved face toward -Y, the walker crossbar running along X behind it.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import r12_wedding as R  # noqa: E402
from builders import T  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke, min_web  # noqa: E402,F401  (personalize hooks use these)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "walker-name-plate"
NAME, ROOM = "WALTER", "APT 212"
LONG = dict(names=["MARGARET"], rooms=["ROOM 1214"])
SAMPLE_PACK = ["WALTER", "MARGARET", "DOROTHY", "HAROLD", "EVELYN", "FRANK", "RUTH", "GEORGE", "BETTY", "ARTHUR"]
SAMPLE_ROOMS = ["APT 212", "ROOM 1214", "APT 105", "ROOM 7", "APT 3B", "ROOM 220", "APT 18", "ROOM 301",
                "APT 44", "ROOM 9"]
PACK_SIZES = (10, 20)

MAT = "birch_3"
tM = T(MAT)
W, H, RC = 120.0, 40.0, 14.0
# zip-tie slots: standard 3.6-4.8 mm ties (4.8 mm tie is ~1.3 mm thick). 6.0 x 2.2 mm leaves >= 0.6 mm a side.
SLOT_L, SLOT_W = 6.0, 2.2
SLOT_X = W / 2 - 10.5                 # 49.5 mm from the centre: 10.5 mm in from each end
SLOT_Y = H / 2 - 6.0                  # 14.0 mm: 4.9 mm web between slot and long edge
TIE_W = 4.8
EDGE = 3.5                            # engraving kept >= 3.5 mm inside the outline
TAB_CLEAR = 1.2                       # text kept 1.2 mm off the slot / tie-tab zone
MIN_STROKE, MIN_GAP, MIN_CAP = 2.0, 1.5, 6.0
GAP_MIN, GAP_MAX = 3.0, 5.0           # clear space between name and room lines
NAME_MIN_CAP = 10.0                   # floor for long names (10-11 letters); below this: review

# Outfit (OFL, bundled VF) static instances written to art/<slug>/: 800 for the name, 700 for the room line
# (Outfit's "4" only opens its counter to 1.5 mm at ~12.5 mm caps in 800; in 700 it is 1.6-1.7 mm at 11 mm)
_ART = os.path.join(HERE, "art", SLUG)
FONT, FONT_ROOM = "wnp_outfit_800", "wnp_outfit_700"
for _key, _w in ((FONT, 800), (FONT_ROOM, 700)):
    _f = os.path.join(_ART, f"Outfit-{_w}.ttf")
    if not os.path.exists(_f):
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        os.makedirs(_ART, exist_ok=True)
        instancer.instantiateVariableFont(TTFont(os.path.join(HERE, "fonts", "Outfit-VF.ttf")), {"wght": _w}).save(_f)
    G.FONTS.setdefault(_key, _f)

# room line ladder (cap mm, horizontal scale, stroke grow mm, tracking mm), Outfit 700
ROOM_LADDER = [(11.0, 1.0, 0.04, 1.3), (11.0, 0.95, 0.05, 1.5), (10.5, 0.92, 0.06, 1.5), (10.0, 0.9, 0.08, 1.6)]
NAME_SX = (1.0, 0.92, 0.86, 0.8)   # Outfit is wide: long names are condensed, never below 0.8 (M closes up)

# ------------------------------------------------------------------ price / cost (packs; one pack = one order)
PACKS = {10: 209.0, 20: 409.0}        # $20.90 and $20.45 a plate
PRICE = PACKS[10] / 10
PONOKO_MIN = 50.0
TIES = 0.08                           # 2 white nylon 4.8 x 200 mm zip ties per plate (bulk ~$0.04 each)
BOX = {10: 3.20, 20: 4.20}            # kraft pack box + printed fitting / care card + name list, per pack
EXTRAS = (round(TIES + BOX[10] / 10, 2), "2 white nylon zip ties 4.8 x 200 mm per plate + share of a kraft "
          "10-pack box and printed fitting / care card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)   # run time only; costing.py not edited


def norm(s):
    return " ".join((s or "").upper().split())


# ------------------------------------------------------------------ shapes
def slots():
    out = []
    for sx in (-SLOT_X, SLOT_X):
        for sy in (-SLOT_Y, SLOT_Y):
            out.append(LineString([(sx - (SLOT_L - SLOT_W) / 2, sy), (sx + (SLOT_L - SLOT_W) / 2, sy)])
                       .buffer(SLOT_W / 2, quad_segs=12))
    return out


def outline():
    return G.rrect(W, H, RC, -W / 2, -H / 2, res=16)


def plate_shape():
    return outline().difference(unary_union(slots()))


def text_area():
    """Where engraving may go: 3.5 mm inside the outline, clear of each slot and of the tie tab running from it
    to its long edge (slot length + 1.5 mm each side)."""
    a = outline().buffer(-EDGE)
    keep = []
    for sx in (-SLOT_X, SLOT_X):
        x0, x1 = sx - SLOT_L / 2 - TAB_CLEAR, sx + SLOT_L / 2 + TAB_CLEAR
        keep.append(box(x0, SLOT_Y - SLOT_W / 2 - TAB_CLEAR, x1, H))
        keep.append(box(x0, -H, x1, -SLOT_Y + SLOT_W / 2 + TAB_CLEAR))
    return a.difference(unary_union(keep))


def slot_webs():
    """Solid material (mm) between each slot and the plate edge (long edge / rounded end) and between slots."""
    o = outline().exterior
    ss = slots()
    edge = min(s.distance(o) for s in ss)
    between = min(a.distance(b) for i, a in enumerate(ss) for b in ss[i + 1:])
    return round(edge, 2), round(between, 2)


# ------------------------------------------------------------------ lettering
def _line(s, cap, sx, grow, tr, y_bottom=None, y_top=None, font=FONT):
    """One centred line; its ink (overshoots included) placed with its bottom at y_bottom or its top at y_top."""
    g = G.text(s, font, cap, 0, 0, "left", tr)
    g = affinity.scale(g, sx, 1.0, origin=(0, 0))
    if grow:
        g = g.buffer(grow, join_style="round", quad_segs=4)
    minx, miny, maxx, maxy = g.bounds
    dy = (y_bottom - miny) if y_bottom is not None else (y_top - maxy)
    return affinity.translate(g, -(minx + maxx) / 2, dy)


def _ok(g, area):
    if not g.within(area):
        return "too wide"
    ms = min_stroke(g)
    if ms < MIN_STROKE:
        return f"stroke {ms:.2f}"
    mg = min_gap(g)
    if mg < MIN_GAP:
        return f"gap {mg:.2f}"
    return None


def _width_ok(s, cap, sx, tr, area_w, font=FONT):
    return G.text_width(s, font, cap) * sx + tr * max(len(s) - 1, 0) * sx <= area_w


def engraving(name, room=""):
    """Name as large as the plate allows over a 10 mm room line, the block centred vertically.
    Returns (geometry, info). Raises ValueError (-> NEEDS_REVIEW) if no layout passes."""
    name, room = norm(name), norm(room)
    if not name:
        raise ValueError("name is empty")
    area = text_area()
    top, bot = H / 2 - EDGE, -H / 2 + EDGE
    span = top - bot
    full_w = area.bounds[2] - area.bounds[0]
    tried = []
    rg, rinfo, c2 = None, None, 0.0
    if room:
        for cap, sx, grow, tr in ROOM_LADDER:
            if not _width_ok(room, cap, sx, tr, full_w, FONT_ROOM):
                tried.append(f"room {cap:g}mm x{sx:g}: too wide")
                continue
            g = _line(room, cap, sx, grow, tr, y_bottom=bot + 0.02, font=FONT_ROOM)
            why = _ok(g, area)
            if why:
                tried.append(f"room {cap:g}mm x{sx:g}: {why}")
                continue
            rg, c2 = g, cap
            rinfo = dict(cap=cap, sx=sx, w=round(g.bounds[2] - g.bounds[0], 1))
            break
        if rg is None:
            raise ValueError(f"room '{room}' does not fit in bold >= 10 mm capitals ({'; '.join(tried)})")
    hr = (rg.bounds[3] - rg.bounds[1]) if room else 0.0       # room ink height (overshoots included)
    cmax = math.floor((span - (hr + GAP_MIN if room else 0.0)) * 2) / 2
    caps = [round(cmax - 0.5 * i, 1) for i in range(int((cmax - NAME_MIN_CAP) / 0.5) + 1)]
    for cap in caps:
        tr = round(0.08 * cap, 2)
        for sx in NAME_SX:
            if not _width_ok(name, cap, sx, tr, full_w):
                continue
            ng = _line(name, cap, sx, 0.0, tr, y_top=0.0)
            hn = ng.bounds[3] - ng.bounds[1]
            if room:
                gap = min(GAP_MAX, span - hn - hr - 0.04)
                if gap < GAP_MIN:
                    continue
            else:
                gap = 0.0
            block = hn + (gap + hr if room else 0.0)
            if block > span - 0.04:
                continue
            y_top = (top + bot) / 2 + block / 2
            ng = affinity.translate(ng, 0, y_top)
            g = ng
            if room:
                g2 = affinity.translate(rg, 0, (y_top - block) - rg.bounds[1])
                g = unary_union([ng, g2])
            why = _ok(g, area)
            if why:
                tried.append(f"name {cap:g}mm x{sx:g}: {why}")
                continue
            info = dict(name=name, room=room, name_cap=cap, name_sx=sx, name_w=round(ng.bounds[2] - ng.bounds[0], 1),
                        room_info=rinfo, gap=round(gap, 1), stroke=round(min_stroke(g), 2), inner_gap=round(min_gap(g), 2),
                        eng_sqin=round(costing.engrave_sqin(g), 2))
            return g, info
    raise ValueError(f"name '{name}' does not fit in bold >= {NAME_MIN_CAP:g} mm capitals "
                     f"({'; '.join(tried[-4:]) or 'too wide at every size'})")


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + $50 floor)
def cut_inches():
    s = plate_shape()
    return (s.exterior.length + sum(r.length for r in s.interiors)) / 25.4


def fab(eng):
    """Laser cost of one plate: birch_3 rates (Ponoko priced at the Pololu-route proxy)."""
    _, sqft, cut_rate = costing.RATES[MAT][:3]
    mat = (W / 25.4) * (H / 25.4) / 144 * costing.WASTE * sqft
    cut_in = cut_inches()
    cut = cut_in * cut_rate
    eng_sq = costing.engrave_sqin(eng)
    return dict(mat=mat, cut=cut, cut_in=cut_in, eng_sqin=eng_sq, eng=eng_sq * costing.ENGRAVE_PER_SQIN,
                total=mat + cut + eng_sq * costing.ENGRAVE_PER_SQIN)


def order(n, price_order, fab_total):
    """One pack order of n plates: laser (with the $50 Ponoko floor), ties, box/card, card fee.
    fab_total = laser cost of the whole pack (sum over the plates)."""
    laser = max(fab_total, PONOKO_MIN)
    box_ = BOX.get(n, BOX[10] if n <= 10 else BOX[20])
    fee = price_order * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    cost = laser + TIES * n + box_ + fee
    return dict(n=n, price=price_order, laser=laser, floor=fab_total < PONOKO_MIN, cost=cost, unit=cost / n,
                margin=(price_order - cost) / price_order)


def parse_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        v = v.replace(";", ",").split(",")
    return [norm(x) for x in v if norm(str(x))]


def plate_part(i, name, room, poses=None):
    eng, info = engraving(name, room)
    shape = plate_shape()
    if not eng.within(text_area().buffer(0.01)) or not eng.within(shape.buffer(-1.0)):
        raise ValueError("engraving runs within 3.5 mm of the plate edge or onto a slot / tie tab")
    return Part(f"plate_{i:02d}", MAT, shape, engrave=eng, poses=poses if poses is not None else [], count=1,
                note=f"Baltic birch 3 mm walker name plate {W:.0f} x {H:.0f} mm, R{RC:g} corners, 4 zip-tie slots "
                     f"{SLOT_L:g} x {SLOT_W:g} mm; \"{info['name']}\"" + (f" / \"{info['room']}\"" if info['room']
                                                                           else "") + " engraved."), info


def build(names=None, rooms=None, pack="10"):
    """personalize.py builder: one plate part per name (plate_01 ...). names / rooms: lists (or comma / semicolon
    strings). rooms is optional; if given it must have one entry per name. len(names) must equal the pack size."""
    names = parse_list(names) or list(SAMPLE_PACK)
    rooms = parse_list(rooms)
    n = int(pack)
    if n not in PACK_SIZES:
        raise ValueError(f"pack must be one of {PACK_SIZES}")
    if len(names) != n:
        raise ValueError(f"{len(names)} names given for a pack of {n}")
    if rooms and len(rooms) != n:
        raise ValueError(f"{len(rooms)} room lines given for {n} names")
    parts, total = [], 0.0
    for i, nm in enumerate(names, start=1):
        p, info = plate_part(i, nm, rooms[i - 1] if rooms else "")
        total += fab(p.engrave)["total"]
        parts.append(p)
    o = order(n, PACKS[n], total)
    if o["margin"] < 0.50:
        raise ValueError(f"pack engraving bills too much: margin {o['margin'] * 100:.1f}% < 50% -> review")
    R.check_parts(parts)
    return parts


# ------------------------------------------------------------------ 3D scene: a folding walker section, as the concept
BAR_R, BAR_L, ZB = 12.5, 340.0, 150.0         # crossbar radius / length, crossbar axis height
UP_R, UP_H = 12.5, 290.0                       # uprights (cropped: the render shows the frame round the bar)
TIE_T = 1.3
YB = 0.0                                       # crossbar axis y
PLATE_Y = YB - BAR_R - TIE_T                   # plate back face (tie strap runs between plate and bar)


def _strap(name, a, b, note):
    """Box strap TIE_W wide x TIE_T thick from point a to point b (both (x, y, z), same x) in the YZ plane."""
    dy, dz = b[1] - a[1], b[2] - a[2]
    L = math.hypot(dy, dz)
    th = math.degrees(math.atan2(-dy, dz))
    return Component(name, "box", (TIE_W, TIE_T, L), "paper", [Pose((a[0] - TIE_W / 2, a[1], a[2]), (th, 0, 0))],
                     note=note)


def scene():
    n = "walker shown for scale, not included"
    c = [Component("crossbar", "cyl", (BAR_R, BAR_L), "rubber",
                   [Pose((-BAR_L / 2, YB, ZB), (0, 90, 0))], note=f"walker crossbar ({n})")]
    for k, x in enumerate((-BAR_L / 2, BAR_L / 2)):
        c.append(Component(f"upright_{k}", "cyl", (UP_R, UP_H), "brushed_alu", [Pose((x, YB, 0.0))],
                           note=f"walker upright ({n})"))
        c.append(Component(f"joint_{k}", "box", (34.0, 34.0, 40.0), "rubber",
                           [Pose((x - 17.0, YB - 17.0, ZB - 20.0))], note=f"walker T-joint ({n})"))
        c.append(Component(f"grip_{k}", "cyl", (17.0, 130.0), "rubber",
                           [Pose((x, YB + 65.0, UP_H - 4.0), (90, 0, 0))], note=f"foam hand grip ({n})"))
    tn = "2 white nylon zip ties 4.8 x 200 mm per plate (included)"
    yf = PLATE_Y - tM                           # plate front face
    for k, sx in enumerate((-SLOT_X, SLOT_X)):
        for s, sy in (("t", SLOT_Y), ("b", -SLOT_Y)):
            ze = ZB + math.copysign(H / 2, sy)  # plate long edge
            zs = ZB + sy
            z0, z1 = sorted((zs, ze + math.copysign(TIE_T, sy)))
            # front tab: from the slot to the edge (the white tab in the concept)
            c.append(Component(f"tie{k}_{s}_front", "box", (TIE_W, TIE_T, z1 - z0), "paper",
                               [Pose((sx - TIE_W / 2, yf - TIE_T, z0))], note=tn))
            # over the edge, front to back
            zz = ze if sy > 0 else ze - TIE_T
            c.append(Component(f"tie{k}_{s}_edge", "box", (TIE_W, tM + 2 * TIE_T, TIE_T), "paper",
                               [Pose((sx - TIE_W / 2, yf - TIE_T, zz))], note=tn))
            # from the edge back to the top / bottom of the bar
            zb = ZB + math.copysign(BAR_R, sy)
            if sy > 0:
                c.append(_strap(f"tie{k}_{s}_back", (sx, PLATE_Y, ze), (sx, YB, zb), tn))
            else:
                c.append(_strap(f"tie{k}_{s}_back", (sx, YB, zb - TIE_T), (sx, PLATE_Y, ze - TIE_T), tn))
        # round the back of the bar (3 thin rings = a 4.8 mm strap)
        for j, dx in enumerate((-1.6, 0.0, 1.6)):
            c.append(Component(f"tie{k}_ring{j}", "torus", (BAR_R + 0.65, 0.65), "paper",
                               [Pose((sx + dx, YB, ZB), (0, 90, 0))], note=tn))
        # strap behind the plate between the two slots, and the tie head under the bar
        c.append(Component(f"tie{k}_inner", "box", (TIE_W, TIE_T, 2 * SLOT_Y), "paper",
                           [Pose((sx - TIE_W / 2, PLATE_Y, ZB - SLOT_Y))], note=tn))
        c.append(Component(f"tie{k}_head", "box", (6.5, 7.5, 5.0), "paper",
                           [Pose((sx - 3.25, YB - 3.0, ZB - BAR_R - 5.0 - TIE_T))], note=tn))
    return c


def nest_count(gap=2.0):
    m = R.SHEET_MARGIN
    aw, ah = R.SHEET_W - 2 * m, R.SHEET_L - 2 * m
    return max(int((aw + gap) // (W + gap)) * int((ah + gap) // (H + gap)),
               int((aw + gap) // (H + gap)) * int((ah + gap) // (W + gap)))


def budget_rows():
    """(label, n, price, fab per plate, order) for the default and long plate, packs of 10 and 20."""
    rows = []
    for label, nm, rm in (("default", NAME, ROOM), ("long", LONG["names"][0], LONG["rooms"][0])):
        eng, _ = engraving(nm, rm)
        f = fab(eng)
        for n, p in PACKS.items():
            rows.append((label, n, p, f, order(n, p, f["total"] * n)))
    return rows


@product
def walker_name_plate():
    eng, info = engraving(NAME, ROOM)
    leng, linfo = engraving(LONG["names"][0], LONG["rooms"][0])
    f, lf = fab(eng), fab(leng)
    plate, _ = plate_part(1, NAME, ROOM, poses=[Pose((0.0, PLATE_Y, ZB), (90.0, 0.0, 0.0))])
    plate.engrave_render = "eng_dark"           # render only: dark burn as the concept
    R.check_parts([plate])
    edge_web, slot_gap = slot_webs()
    web = min_web(plate.shape)
    tab = ["| Case | Order | Price | Laser (floor?) | Cost / plate | Margin |", "|---|---|---|---|---|---|"]
    for label, n, p, ff, o in budget_rows():
        tab.append(f"| {label} | {n} plates | ${p:.0f} (${p / n:.2f} ea) | ${o['laser']:.2f}"
                   f"{' (FLOOR)' if o['floor'] else ''} | ${o['unit']:.2f} | **{o['margin'] * 100:.1f}%** |")
    r = info["room_info"]
    summary = (f"Large-print walker / rollator name plate, Baltic birch ply {W:.0f} x {H:.0f} x {tM:g} mm with rounded "
               f"ends and 4 zip-tie slots, engraved dark with a big first name and a room line (\"{NAME}\" / "
               f"\"{ROOM}\"). Fixed to the walker crossbar with 2 white zip ties (included). Sold in packs of 10 "
               f"(${PACKS[10]:.0f}) and 20 (${PACKS[20]:.0f}), each plate a different name.")
    notes = (
        f"Niche: care homes / assisted living / rehab wards labelling residents' walkers and rollators "
        f"(build_priority_70 row 1, BUILD). Packs only: 10 for ${PACKS[10]:.0f} (${PACKS[10] / 10:.2f} each), 20 for "
        f"${PACKS[20]:.0f} (${PACKS[20] / 20:.2f} each). One pack = one Ponoko order = one file per plate.\n\n"
        f"Overlap (05_3D_Models top level): dorm-nameplate (254 x 53 mm white acrylic door plate, one name) and "
        f"desk-nameplate (walnut plate on a slotted desk base, with its own per-person batch CSV) are the only name "
        f"plates; neither has zip-tie slots, pack pricing or the large-print rule. Partial overlap only (the ranking "
        f"said the same): no code or files shared.\n\n"
        f"## Plate\n\nBaltic birch 3 mm, {W:.0f} x {H:.0f} mm, R{RC:g} corners. 4 zip-tie slots {SLOT_L:g} x "
        f"{SLOT_W:g} mm (round ends), long axis along the plate, centred +/-{SLOT_X:g} mm / +/-{SLOT_Y:g} mm: fits "
        f"standard 3.6-4.8 mm ties (4.8 mm ties are ~1.3 mm thick). Web slot-to-edge {edge_web} mm, slot-to-slot "
        f"{slot_gap} mm, narrowest web in the part {web:.1f} mm. Cut {f['cut_in']:.1f} in. "
        f"{nest_count()} plates per 305 x 508 sheet (2 mm gaps).\n\n"
        f"## Engraving (large print)\n\nOutfit (OFL) static 800 instance. Name: the largest cap height that fits "
        f"(ladder from {H - 2 * EDGE - 10 - GAP_MIN:g} mm down to {NAME_MIN_CAP:g} mm, condensed to 0.92 / 0.86 / 0.80 "
        f"only if needed, tracking 8% of cap). Default \"{NAME}\" {info['name_cap']:g} mm caps x{info['name_sx']:g} "
        f"({info['name_w']} mm wide); long \"{LONG['names'][0]}\" {linfo['name_cap']:g} mm x{linfo['name_sx']:g} "
        f"({linfo['name_w']} mm). Room line {r['cap']:g} mm caps x{r['sx']:g}. Narrowest stroke {info['stroke']} mm "
        f"(long {linfo['stroke']}), narrowest inner gap {info['inner_gap']} mm (long {linfo['inner_gap']}). "
        f"Text kept {EDGE:g} mm inside the outline and {TAB_CLEAR:g} mm off each slot and its tie tab. Billed "
        f"{f['eng_sqin']:.2f} sq in (long {lf['eng_sqin']:.2f}).\n\n"
        f"## Cost (Ponoko only, costing.py Pololu-route birch_3 rates as proxy, $50 order floor)\n\n"
        f"Per plate: birch ${f['mat']:.2f} + cut {f['cut_in']:.1f} in ${f['cut']:.2f} + engraving ${f['eng']:.2f} = "
        f"**${f['total']:.2f}** (long ${lf['total']:.2f}). Ties ${TIES:.2f}/plate, box + card ${BOX[10]:.2f} (10) / "
        f"${BOX[20]:.2f} (20) per pack, card fee 2.9% + $0.30 per order.\n\n" + "\n".join(tab) + "\n\n"
        "build() raises (-> NEEDS_REVIEW) if a pack's engraving pushes it under 50%.\n\n"
        "FINISH: nothing applied by us; parts come off the laser finished (transfer-tape mask). Indoor use. Care "
        "card: wipe with a damp cloth or an alcohol disinfectant wipe and dry; no bleach, no soaking. Raw birch can "
        "darken with heavy handling.\n\n"
        "Vendor split: ONE vendor, Ponoko (birch ply 3 mm cut + engrave), all plates on one order. No other part.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Order -> pack size + list of names (+ rooms) -> `personalize.py --csv` writes one plate file per name + "
        "packing slip | Store automation | Names < 10 mm caps, strokes < 2 mm, gaps < 1.5 mm or a pack under 50% go "
        "to NEEDS_REVIEW.csv |\n"
        "| Cut + engrave the N plate files | Fabricator (Ponoko) | One order per pack |\n"
        "| Pack plates, ties and card in the kraft box | Ponoko / pack-out service | No assembly |\n"
        "| Fit each plate to its walker with 2 ties, trim tails | Customer (care staff) | ~1 min a plate, no tools "
        "besides scissors |\n"
    )
    prod = Product(
        SLUG, "Walker Name Plate (10-pack)", PRICE, "business", summary, [plate], components=scene(),
        camera="wall", stand="table", priority=1,
        hardware=["2 white nylon zip ties 4.8 x 200 mm per plate (3.6 mm ties also fit the slots)",
                  "Kraft pack box (10 or 20) + printed fitting / care card"],
        assembly=["Hold the plate against the walker's front crossbar, name facing out.",
                  "Each tie, head under the crossbar: run the tail forward round the plate's bottom edge, in through "
                  "the bottom slot from the front, up behind the plate, out through the top slot, over the top edge, "
                  "back over the crossbar and down into the head. Pull tight and trim the tail.",
                  "Repeat at the other end. Care: wipe with a damp cloth or alcohol wipe and dry; no bleach."],
        sample_text=f"{NAME} / {ROOM}",
        personalization="A pack (10 or 20) is a list of first names, one per plate (6 letters get ~16.5 mm caps, 8 letters "
                        "such as MARGARET 13 mm; about 9 letters is the limit), plus an optional room line per plate (e.g. APT 212, ROOM 1214). "
                        "Longer names (10+ letters, e.g. WILHELMINA) fail the 2 mm stroke / 1.5 mm gap rules and go to review.",
        process_notes=notes)
    prod._margin = order(10, PACKS[10], lf["total"] * 10)["margin"]
    return prod


if __name__ == "__main__":
    print("slot webs (edge, between):", slot_webs(), " min web:", round(min_web(plate_shape()), 2),
          " cut in:", round(cut_inches(), 1), " nest:", nest_count())
    for label, n, p, f, o in budget_rows():
        print(f"{label:8} n={n:2} price ${p:7.2f} fab/plate ${f['total']:5.2f} (mat {f['mat']:.2f} cut {f['cut']:.2f} "
              f"eng {f['eng_sqin']:.2f} sqin) laser ${o['laser']:6.2f}{' FLOOR' if o['floor'] else '      '} "
              f"unit ${o['unit']:6.2f} margin {o['margin'] * 100:5.1f}%")
    for nm, rm in ((NAME, ROOM), (LONG["names"][0], LONG["rooms"][0])):
        _, inf = engraving(nm, rm)
        print(inf)
