"""Niche-list kit (2026-12): boutique-inn room key fobs, set of 10 (MODEL_QUEUE row 65).

Concept: 09_Ideabook/image_queue/out/concept/inn-keyfob-set/main.png - classic oval walnut hotel key fobs hanging
on a wall key rack, each with a hole at the top on a brass ring with a brass key, engraved with a big room number
("4", "7") and the inn's name in bold caps on three lines ("THE / WILLOW / INN"). Concept fob ~110 x 45 mm.
Niche (build_priority_43): boutique hotels, inns, B&Bs; $5-12 per fob, $150-500 per property set. B2B.

One laser part per fob: solid walnut 3.2 mm oval 54 x 120 mm with a 5.5 mm ring hole, engraved (Ponoko).
Sold as a SET OF 10 (rooms 1-10 or the inn's own list) plus ADD-ON packs of 5. Each fob ships with a 25 mm
brass-plated split ring. Keys, the key rack and hooks are NOT included (the inn has its own); the rack and keys in
the render are shown for scale only.

Engraving rules (measured, not assumed): every stroke >= 2 mm (min_stroke), text caps >= 6 mm (inn name 10 mm,
numbers 14-20 mm), and every inner letter gap >= 1.5 mm (min_gap: counters of E/B/8/R/A, apertures and letter
spacing; the pointed V-notch tips of W/V/M/N/A, which pinch to zero in any font, are excluded). A 6 mm cap line
with 2 mm strokes closes up (E counters ~0 mm), so the inn name is 10 mm caps: that is why the fob is 54 mm wide
(the concept's 45 mm cannot hold "WILLOW" at 10 mm caps with 1.5 mm gaps: it needs ~47 mm).

Vendor: Ponoko only, every fob of an order on ONE Ponoko order (one $50 floor). costing.py has no Ponoko route; its
Pololu-route rates are the Ponoko proxy (walnut rate ESTIMATE).

World: fobs hanging on a wall rack, wall plane y = 0, front toward -Y, mm, z up.
"""
import math

from shapely import affinity
from shapely.geometry import Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import costing
import geom as G
import r12_corp as RC
import r13_xmas_a as XA
from model import Component, Part, Pose, Product
from products import product

SLUG = "inn-keyfob-set"
INN = "THE WILLOW INN"
SET_N, ADDON_N = 10, 5
FONT = "clean_bold"             # Outfit SemiBold (OFL): the concept's bold geometric sans
MAT = "walnut_3"
TF = 3.2
STROKE = 2.02                   # thickening target (rule >= 2.0 mm, measured)
GAP_MIN = 1.5                   # readability rule: inner letter gaps >= 1.5 mm

# ------------------------------------------------------------------ fob (local mm, centred on the origin, y up)
W, H = 54.0, 120.0
A, B = W / 2, H / 2
HOLE_R = 2.75                   # 5.5 mm hole for a 25 mm split ring (1.6 mm wire)
HOLE_Y = B - 6.5                # 3.75 mm of walnut above the hole
EDGE = 2.5                      # text clear of the fob edge
HOLE_CLEAR = 3.5                # text clear of the hole
TOP_Y = HOLE_Y - HOLE_R - HOLE_CLEAR
BOT_Y = -(B - 8.0)
NAME_CYS = (-9.0, -11.0, -13.0)   # inn-name block centre, tried top-down (widest band of the oval)
# inn name + room names: 10 mm caps, tracking 2.5 mm (pre-condense), condensed as narrow as the 1.5 mm gap rule
# allows (0.60 ... 0.90, measured per line)
NAME_CAP, NAME_KMIN, NAME_KMAX, NAME_TRK = 10.0, 0.60, 0.90, 2.5
NAME_LINES = 3
# room label: numbers / codes up to 3 characters big (20 mm caps, shrink to 14); names on <= 2 lines at 10 mm
NUM_CAP, NUM_CAP_MIN, NUM_TRK = 20.0, 14.0, 1.0
LABEL_LINES = 2
LINE_GAP = 4.3                  # clear gap between lines inside a block (> 4 mm: each line its own billed box)
BLOCK_GAP = 5.5                 # room label block to name block

# ------------------------------------------------------------------ price + extras (ESTIMATES)
PRICE_SET = 119.0               # set of 10 ($11.90 a fob; niche $5-12 a fob)
PRICE_ADDON = 64.0              # add-on 5 fobs ($12.80 a fob)
RING = 0.08                     # 25 mm brass-plated split ring (bulk 500)
BOX_SET = 1.00                  # kraft box for 10 fobs + printed care card
BOX_ADDON = 0.60                # kraft mailer for 5 fobs + card
EXTRAS = (round(SET_N * RING + BOX_SET, 2), "10 brass-plated 25 mm split rings, kraft 10-fob box + care card")
EXTRAS_ADDON = (round(ADDON_N * RING + BOX_ADDON, 2), "5 brass-plated 25 mm split rings, kraft mailer + card")
FLOOR = 50.0                    # Ponoko per-order minimum


# ------------------------------------------------------------------ measuring
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (same method and
    calibration as the dealer-keytag / drive-safe kits: a 2.0 mm bar reads 2.0)."""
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


def _notch_vertices(g, max_deg=100.0):
    """Concave glyph corners whose background angle is < max_deg (V-notch vertices): [(Point, angle rad)]."""
    out = []
    for p in G.polys(orient(g, 1.0) if g.geom_type == "Polygon" else g):
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            cs = list(ring.coords)[:-1]
            n = len(cs)
            for i in range(n):
                (x0, y0), (x1, y1), (x2, y2) = cs[i - 1], cs[i], cs[(i + 1) % n]
                ax, ay, bx, by = x1 - x0, y1 - y0, x2 - x1, y2 - y1
                la, lb = math.hypot(ax, ay), math.hypot(bx, by)
                if la < 1e-6 or lb < 1e-6:
                    continue
                cr = ax * by - ay * bx
                if cr >= 0:                       # left turn: convex material corner
                    continue
                turn = math.acos(max(-1.0, min(1.0, (ax * bx + ay * by) / (la * lb))))
                bg = math.pi - turn               # background angle at a concave material corner
                if bg < math.radians(max_deg):
                    out.append((Point(x1, y1), bg))
    return out


def _gap_fails(g, w, notches=None):
    """Background pieces narrower than w that are real gaps (not V-notch tips)."""
    bg = g.envelope.buffer(4.0).difference(g)
    o = bg.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
    lost = bg.difference(o)
    if lost.is_empty:
        return []
    notches = _notch_vertices(g.simplify(0.03)) if notches is None else notches
    fails = []
    for piece in G.polys(lost):
        if piece.buffer(-0.35).area <= 0.15:          # corner rounding / slivers
            continue
        tip = False
        for v, ang in notches:
            reach = (w / 2) / max(math.sin(ang / 2), 0.05) + 0.3
            if piece.hausdorff_distance(v) <= reach:    # the whole piece sits in the notch tip
                tip = True
                break
        if not tip:
            fails.append(piece)
    return fails


def min_gap(g, lo=0.3, hi=4.0):
    """Narrowest unengraved gap (mm) inside / between letters: widest opening of the background that removes
    no real gap (counters, apertures, letter spacing). V-notch tips (W, V, M, N, A vertices) are excluded."""
    notches = _notch_vertices(g.simplify(0.03))
    if not _gap_fails(g, lo, notches):
        for _ in range(16):
            w = (lo + hi) / 2
            if _gap_fails(g, w, notches):
                hi = w
            else:
                lo = w
        return lo
    return 0.0


# ------------------------------------------------------------------ shapes
def fob_outline():
    return G.ellipse(0.0, 0.0, A, B, res=64)


def fob_shape():
    return fob_outline().difference(G.circle(0.0, HOLE_Y, HOLE_R, 48))


def chord(y0, y1, edge=EDGE):
    """Usable text width of the oval between heights y0..y1, `edge` mm clear of the outline each side."""
    yy = 0.0 if y0 <= 0.0 <= y1 else max(abs(y0), abs(y1))
    bb = B - edge
    aa = A - edge
    return 0.0 if yy >= bb else 2 * aa * math.sqrt(1 - (yy / bb) ** 2)


# ------------------------------------------------------------------ text
_BOLD, _GAPS = {}, {}


def _bold(s, cap, k, trk):
    """Text at `cap` mm caps, condensed to k, thickened until every stroke is >= STROKE. Baseline 0, x centred.
    (memoised)"""
    key = (s, round(cap, 3), round(k, 3), round(trk, 3))
    if key not in _BOLD:
        _BOLD[key] = _bold_raw(s, cap, k, trk)
    return _BOLD[key]


def _gap_ok(s, cap, k, trk):
    key = (s, round(cap, 3), round(k, 3), round(trk, 3))
    if key not in _GAPS:
        _GAPS[key] = not _gap_fails(_bold(s, cap, k, trk), GAP_MIN)
    return _GAPS[key]


def _bold_raw(s, cap, k, trk):
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", tracking=trk)
    if k != 1.0:
        g = affinity.scale(g, k, 1.0, origin=(0, 0))
    for _ in range(4):
        need = (STROKE - min_stroke(g, 0.2, 4.0)) / 2
        if need <= 0.005:
            break
        g = g.buffer(need + 0.01, quad_segs=6)
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, -(minx + maxx) / 2, 0.0)


_CACHE = {}


def word_line(s, max_w, cap=NAME_CAP, kmin=NAME_KMIN, kmax=NAME_KMAX, trk=NAME_TRK):
    """One caps line no wider than max_w at fixed caps (never shrunk: the caps are set by the gap rule). Tries the
    narrowest condensing first (kmin) and widens in 0.02 steps until every inner letter gap is >= GAP_MIN.
    Returns (geometry, k) or raises ValueError (too wide, or letters close up even at kmax)."""
    key = (s, round(max_w, 2), cap, kmin, kmax, trk)
    if key in _CACHE:
        if isinstance(_CACHE[key], str):
            raise ValueError(_CACHE[key])
        return _CACHE[key]
    k, msg = kmin, ""
    trks = (trk - 0.5, trk) if len(s) > 1 else (trk,)
    while k <= kmax + 1e-6:
        too_wide = 0
        for t in trks:                                # tighter tracking first, then the default
            g = _bold(s, cap, k, t)
            w = g.bounds[2] - g.bounds[0]
            if w > max_w:
                too_wide += 1
                msg = (f"'{s}' is {w:.1f} mm wide at {cap:.0f} mm caps (condensed {k:.2f}); the fob allows "
                       f"{max_w:.1f} mm" + (" with 1.5 mm letter gaps" if k > kmin else ""))
                continue
            if _gap_ok(s, cap, k, t):
                _CACHE[key] = (g, k)
                return g, k
        if too_wide == len(trks):
            break
        if too_wide == 0:
            msg = f"'{s}': letters close up (inner gap < {GAP_MIN} mm) even condensed {kmax:.2f}"
        k = round(k + 0.02, 2)
    _CACHE[key] = msg
    raise ValueError(msg)


def wrap(text, max_lines, max_w, **kw):
    """Greedy word wrap of caps text into <= max_lines lines that each fit max_w. Returns [(line, geom, k)]."""
    words = text.split()
    if not words:
        raise ValueError("empty text")
    lines, cur = [], words[0]
    for wd in words[1:]:
        try:
            word_line(cur + " " + wd, max_w, **kw)
            cur = cur + " " + wd
        except ValueError:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError(f"'{text}' needs {len(lines)} lines; the fob holds {max_lines}")
    return [(ln,) + word_line(ln, max_w, **kw) for ln in lines]


LH = NAME_CAP + 1.4             # inked height of a 10 mm caps line (round overshoot + thickening)


def label_lines(label, lab_bot):
    """Room name (not a number) on 1 or 2 lines of 10 mm caps sitting on the inn-name block: each line is fitted
    to the oval's real width at its own height. Returns [geom, ...] top-down or raises ValueError."""
    w1 = chord(lab_bot, lab_bot + LH)
    try:
        return [word_line(label, w1)[0]]
    except ValueError as e:
        err = str(e)
    words = label.split()
    w2 = chord(lab_bot + LH + LINE_GAP, lab_bot + 2 * LH + LINE_GAP)
    for i in range(1, len(words)):
        try:
            top = word_line(" ".join(words[:i]), w2)[0]
            bot = word_line(" ".join(words[i:]), w1)[0]
            return [top, bot]
        except ValueError as e:
            err = str(e)
    raise ValueError(err)


def is_number(label):
    return len(label.replace(" ", "")) <= 3


def number_geom(label, cap):
    """Room number / code at cap mm (14-22 mm: the font's own stems are >= 2.2 mm, no thickening needed; the whole
    fob's strokes are measured afterwards anyway)."""
    g = G.text(label, FONT, cap, 0.0, 0.0, "left", tracking=NUM_TRK)
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, -(minx + maxx) / 2, 0.0)


def _stack(blocks):
    """blocks: [[geom, ...], ...] -> list of geoms stacked top-down (LINE_GAP inside a block, BLOCK_GAP between),
    as (geom translated so the stack top is y = 0)."""
    out, y = [], 0.0
    for bi, blk in enumerate(blocks):
        if bi:
            y -= BLOCK_GAP
        for li, g in enumerate(blk):
            if li:
                y -= LINE_GAP
            _, gy0, _, gy1 = g.bounds
            out.append(affinity.translate(g, 0.0, y - gy1))
            y -= gy1 - gy0
    return out, -y


def fob_engraving(label, inn=INN, check_gaps=True):
    """Engraving for one fob: room label block over the inn-name block. Raises ValueError if anything breaks the
    rules (fit, caps, 2 mm strokes, 1.5 mm gaps). Returns (geometry, info)."""
    label = " ".join(str(label).upper().split())
    inn = " ".join(str(inn).upper().split())
    if not label:
        raise ValueError("empty room label")
    errs = []
    for ncy in NAME_CYS:                  # name block as high as possible; lowered if the label needs the room
        try:
            name = wrap(inn, NAME_LINES, chord(ncy - 16.0, ncy + 16.0))
            ng, nh = _stack([[g for _, g, _ in name]])
            ng = [affinity.translate(g, 0.0, ncy + nh / 2) for g in ng]      # name block centred on ncy
            lab_bot = max(g.bounds[3] for g in ng) + BLOCK_GAP
            room = TOP_Y - lab_bot
            caps = dict(name=NAME_CAP)
            # short labels big (20 -> 14 mm); anything that will not fit big is set like a room name (10 mm lines)
            cap_try = ([("big", NUM_CAP - i) for i in range(int(NUM_CAP - NUM_CAP_MIN) + 1)] if is_number(label)
                       else []) + [("name", NAME_CAP)]
            last = None
            for style, cap in cap_try:
                if style == "big":
                    lab = [number_geom(label, cap)]
                else:
                    lab = label_lines(label, lab_bot)
                lg, lh = _stack([lab])
                if lh > room + 1e-6:
                    last = f"the label is {lh:.1f} mm tall; the space above the inn name is {room:.1f} mm"
                    continue
                # numbers centred in their space; names sit on the inn name (the oval is widest there)
                y_top = lab_bot + ((room + lh) / 2 if style == "big" else lh)
                lg = [affinity.translate(g, 0.0, y_top) for g in lg]
                geoms = lg + ng
                bad = None
                for g in geoms:
                    x0, y0, x1, y1 = g.bounds
                    if x1 - x0 > chord(y0, y1) + 1e-6:
                        bad = f"a line is {x1 - x0:.1f} mm wide where the oval allows {chord(y0, y1):.1f} mm"
                        break
                if bad:
                    last = bad
                    continue
                eng = unary_union(geoms)
                lim = fob_outline().buffer(-EDGE).difference(G.circle(0.0, HOLE_Y, HOLE_R + HOLE_CLEAR, 48))
                if not eng.within(lim):
                    last = "engraving runs into the fob edge or the ring hole"
                    continue
                caps["label"] = cap
                break
            else:
                raise ValueError(f"room label '{label}' does not fit: {last}")
            break
        except ValueError as e:
            errs.append(str(e))
    else:
        raise ValueError(errs[0] if len(set(errs)) == 1 else " / ".join(dict.fromkeys(errs)))
    st = min_stroke(eng, 0.5, 4.0)
    if st < 2.0 - 1e-6:
        raise ValueError(f"engraved stroke {st:.2f} mm < 2 mm")
    if check_gaps and style == "big":            # name lines were gap-checked when they were set (word_line)
        if _gap_fails(geoms[0], GAP_MIN):
            raise ValueError(f"room number '{label}': an inner gap is under {GAP_MIN} mm")
    return eng, dict(caps=caps, name_lines=[n for n, _, _ in name], name_k=[round(k, 2) for _, _, k in name],
                     stroke=st)




def default_labels(n):
    return [str(i) for i in range(1, n + 1)]


def parse_rooms(rooms):
    if rooms is None:
        return []
    if isinstance(rooms, str):
        rooms = [r for r in (x.strip() for x in rooms.replace(";", ",").split(",")) if r]
    return [" ".join(str(r).upper().split()) for r in rooms if str(r).strip()]


# ------------------------------------------------------------------ 3D scene (rack + keys: not included)
RACK = dict(w=300.0, d=18.0, h=60.0)
HOOK_X = (-110.0, -55.0, 0.0, 55.0, 110.0)
HOOK_Z, HOOK_R, HOOK_L = 35.0, 2.2, 24.0
RING_R, RING_T = 12.0, 0.8
SHOWN = {4: -55.0, 7: 55.0}     # fob number -> hook x (the concept's "4" and "7")
YC = -RACK["d"] - 14.0          # y where the ring hangs (on the hook stem)


def fob_pose(hx):
    zc = HOOK_Z + HOOK_R - (RING_R - RING_T)
    hole_top = zc - RING_R + RING_T
    return Pose((hx, YC + TF / 2, hole_top - (HOLE_Y + HOLE_R)), (90.0, 0.0, 0.0))


def scene():
    n = "shown for scale, not included"
    c = [Component("key_rack", "box", (RACK["w"], RACK["d"], RACK["h"]), "walnut",
                   [Pose((-RACK["w"] / 2, -RACK["d"], 0.0))], note="wall key rack (" + n + ")")]
    for i, hx in enumerate(HOOK_X):
        c.append(Component(f"hook_plate_{i}", "box", (9.0, 2.0, 18.0), "brass",
                           [Pose((hx - 4.5, -RACK["d"] - 2.0, HOOK_Z - 6.0))], note="brass hook (" + n + ")"))
        c.append(Component(f"hook_stem_{i}", "cyl", (HOOK_R, HOOK_L), "brass",
                           [Pose((hx, -RACK["d"] - 1.0, HOOK_Z), (90.0, 0.0, 0.0))], note="brass hook (" + n + ")"))
        c.append(Component(f"hook_tip_{i}", "cyl", (HOOK_R, 9.0), "brass",
                           [Pose((hx, -RACK["d"] - HOOK_L + HOOK_R, HOOK_Z))], note="brass hook (" + n + ")"))
    for i, sx in enumerate((-RACK["w"] / 2 + 12.0, RACK["w"] / 2 - 12.0)):
        c.append(Component(f"rack_screw_{i}", "cyl", (3.5, 1.2), "brass",
                           [Pose((sx, -RACK["d"], 40.0), (90.0, 0.0, 0.0))], note="screw (" + n + ")"))
    zc = HOOK_Z + HOOK_R - (RING_R - RING_T)
    th = math.radians(44.0)

    def kp(px, pz, lx, lz):
        return (px + lx * math.cos(th) + lz * math.sin(th), pz - lx * math.sin(th) + lz * math.cos(th))
    for num, hx in SHOWN.items():
        c.append(Component(f"split_ring_{num}", "torus", (RING_R, RING_T), "brass",
                           [Pose((hx, YC, zc), (0.0, 90.0, 0.0))], note="25 mm brass-plated split ring (included)"))
        ky = YC + 5.0
        wire_z = zc - math.sqrt(RING_R ** 2 - 5.0 ** 2)
        bz = wire_z + RING_T - (7.0 - 2.2)
        kn = "the inn's own room key (" + n + ")"
        c.append(Component(f"key_bow_{num}", "torus", (7.0, 2.2), "brass", [Pose((hx, ky, bz), (90.0, 0.0, 0.0))],
                           note=kn))
        x, z = kp(hx, bz, -2.5, -6.5 - 66.0)
        c.append(Component(f"key_shank_{num}", "box", (5.0, 2.6, 66.0), "brass",
                           [Pose((x, ky - 1.3, z), (0.0, math.degrees(th), 0.0))], note=kn))
        x, z = kp(hx, bz, 2.5, -6.5 - 66.0)
        c.append(Component(f"key_bit_{num}", "box", (9.0, 2.6, 12.0), "brass",
                           [Pose((x, ky - 1.3, z), (0.0, math.degrees(th), 0.0))], note=kn))
        x, z = kp(hx, bz, -4.0, -11.0)
        c.append(Component(f"key_collar_{num}", "box", (8.0, 3.2, 4.0), "brass",
                           [Pose((x, ky - 1.6, z), (0.0, math.degrees(th), 0.0))], note=kn))
    return c


# ------------------------------------------------------------------ parts
def parts(inn=INN, rooms=None, count=SET_N, show=True):
    """One walnut fob per room label. rooms: list (or comma / semicolon string) of labels; empty -> 1..count.
    If rooms are given their number must equal count."""
    labels = parse_rooms(rooms)
    count = int(count)
    if not labels:
        labels = default_labels(count)
    if len(labels) != count:
        raise ValueError(f"{len(labels)} room labels given for {count} fobs")
    if len(set(labels)) != len(labels):
        raise ValueError("room labels repeat")
    out, info = [], {}
    for i, lab in enumerate(labels, start=1):
        eng, inf = fob_engraving(lab, inn)
        info[lab] = inf
        poses = [fob_pose(SHOWN[i])] if show and i in SHOWN and labels == default_labels(count) else []
        out.append(Part(f"fob_{i:02d}", MAT, fob_shape(), engrave=eng, poses=poses, count=1,
                        note=f"Walnut 3.2 mm oval key fob {W:.0f} x {H:.0f} mm, 5.5 mm ring hole; room \"{lab}\" + "
                             f"inn name engraved (Ponoko, cut + engrave)."))
    return out, info


def build(inn=INN, rooms=None, count=str(SET_N)):
    """personalize.py builder: one fob part per room (fob_01 ...)."""
    return parts(inn, rooms, count, show=False)[0]


# ------------------------------------------------------------------ Ponoko-floor price table
def laser_cost(prod):
    return sum(RC.breakdown(prod).values())


def tier_rows(prod):
    """Set of 10 and add-on of 5 with the $50 Ponoko floor: per sale cost at 1 and 10 sales per order."""
    v = laser_cost(prod) / SET_N              # per fob
    out = []
    for name, price, n, ex in (("Set of 10", PRICE_SET, SET_N, EXTRAS[0]), ("Add-on 5", PRICE_ADDON, ADDON_N,
                                                                          EXTRAS_ADDON[0])):
        fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
        row = dict(name=name, price=price, fobs=n, extras=ex, fee=fee)
        for sales in (1, 10):
            laser = max(v * n * sales, FLOOR) / sales
            cost = laser + ex + fee
            row[f"cost{sales}"], row[f"m{sales}"] = cost, (price - cost) / price
            row[f"floor{sales}"] = v * n * sales < FLOOR
        out.append(row)
    return v, out


def floor_notes(prod):
    v, rows = tier_rows(prod)
    nb = math.ceil(FLOOR / v)
    L = ["## Ponoko floor and SKU prices (ESTIMATE, Pololu-route rates as the Ponoko proxy)", "",
         f"Laser cost per fob: **${v:.2f}** (set of 10: ${v * SET_N:.2f}). Ponoko's $50 order floor binds below "
         f"**{nb} fobs** per order.", "",
         "| SKU | Price | Fobs | Extras | Batch 10 sales: fobs | floor binds? | cost per sale | margin | 1 sale alone |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['name']} | ${r['price']:.0f} | {r['fobs']} | ${r['extras']:.2f} | {10 * r['fobs']} | "
                 f"{'YES' if r['floor10'] else 'no'} | ${r['cost10']:.2f} | **{r['m10'] * 100:.1f}%** | "
                 f"${r['cost1']:.2f} ({r['m1'] * 100:.0f}%) |")
    L += ["", f"A set of 10 ordered alone pays the whole $50 floor (${v * SET_N:.2f} of laser work). An add-on of 5 "
          "ordered alone also pays $50, so add-ons ride on the next set order or a combined Ponoko order with other "
          "kits; never cut 5 fobs alone.", ""]
    return "\n".join(L)


HEAD = """Niche-list kit (2026-12): boutique-inn room key fobs (build_priority_43: boutique hotels, inns and B&Bs; $5-12 a fob, $150-500 a property set; B2B, reorders as rooms change or fobs wander off). Concept: `09_Ideabook/image_queue/out/concept/inn-keyfob-set/main.png`. MODEL_QUEUE row 65.

Design: classic oval hotel key fob, one piece of solid walnut 3.2 mm, 54 x 120 mm, with a 5.5 mm ring hole at the top and a 25 mm brass-plated split ring. Engraved: the room label big (labels up to 3 characters at 20 mm caps, shrunk to 14 mm if needed, else set like a name, e.g. "OAK"; short names like "ROSE ROOM" go on one or two 10 mm lines sitting on the inn name, each line fitted to the oval's width at its height) and the inn name in bold caps wrapped onto up to three 10 mm lines ("THE / WILLOW / INN"). Keys, the key rack and its hooks are NOT included (the inn has its own); the render shows them for scale.

Readability: every engraved stroke >= 2 mm (`min_stroke()`), caps >= 10 mm for the name, and every inner letter gap >= 1.5 mm (`min_gap()`: counters, apertures and letter spacing; the V-notch tips of W/V/M/N/A are excluded because they pinch to zero in any font). At 6 mm caps with 2 mm strokes an E's counters close up, so the name is 10 mm caps, condensed only as far as the gap rule allows (measured per line, 60-90 %); "WILLOW" then needs ~47 mm, so the fob is 54 x 120 mm (concept ~45 x 110). Practical limits: inn name <= 3 lines of ~47 mm (e.g. "THE / WILLOW / INN", "MAPLE / HOUSE / B&B", "HARBOR / VIEW / INN"); one-word room names up to ~5 letters per line ("ROSE ROOM", "IVY", "FERN"); longer names such as "GARDEN" or "LAVENDER" do not fit and go to NEEDS_REVIEW. The builder raises (order -> NEEDS_REVIEW) if a label or name breaks any rule.

Finish: unfinished walnut (no oil, no lacquer). Fine indoors, but hotel key fobs get heavy handling: expect hand oils to darken and polish the face over months, and keep them dry. An inn that wants them sealed can wipe on a hardwax oil before use (not supplied).

**Vendor: Ponoko only, one order.** All fobs of an order (cut + engrave, solid walnut 3.2 mm) on a single Ponoko order with one $50 floor. Pololu is closed to new laser projects through the end of 2026; costing.py has no Ponoko route, so every part is priced at its Pololu-route rates as the Ponoko proxy (walnut rate ESTIMATE). The table below still applies costing.py's Pololu minimums; the Ponoko-floor table after it is the one to use."""

TOUCH = [
    ("Cut + engrave the fobs (walnut)", "Fabricator (Ponoko, one order)",
     "Whole set on one order; add-ons ride on the next set order (one $50 floor); off the laser finished"),
    ("Pack fobs + split rings + care card in a kraft box", "Ponoko (or a pack-out service)", "Rings drop-shipped"),
    ("Per-order inn name + room list -> fob files", "personalize.py (automatic)",
     "One CSV row per set; rooms as a comma list, or blank for 1..count"),
    ("Wind the ring through the fob and onto the room key", "Inn staff", "No glue, no tools"),
]


@product
def inn_keyfob_set():
    ps, info = parts()
    prod = Product(
        SLUG, "Boutique Inn Room Key Fobs (set of 10)", PRICE_SET, "business",
        f"Set of 10 oval walnut room key fobs, each {W:.0f} x {H:.0f} x {TF:.1f} mm with a 5.5 mm ring hole, engraved "
        f"with the room number (1-10 or your list) and \"{INN}\", each with a 25 mm brass-plated split ring. "
        f"1 laser part per fob, no assembly. Keys and key rack not included.",
        ps, components=scene(), camera="wall", stand="wall", priority=2,
        hardware=["10 x 25 mm brass-plated steel split ring (one per fob)",
                  "Room keys, key rack and hooks: the inn's own (not included)"],
        assembly=["Open the split ring with a thumbnail, wind it through the fob's hole, then onto the room key.",
                  "Unfinished walnut: wipe with a dry cloth; keep dry. Optional: a hardwax oil before use for "
                  "heavy-handling front desks (not supplied)."],
        sample_text=f"4 / {INN}  (rooms 1-10)",
        personalization="Inn name (up to 3 lines of 10 mm caps), room labels (numbers or short names, one per fob; "
                        "blank = 1..count) and count (10 per set, add-ons in 5s).",
    )
    prod._hw_cost = SET_N * RING
    prod._caps = {k: v["caps"] for k, v in info.items()}
    prod = XA.finish(prod, PRICE_SET, HEAD, TOUCH, box=BOX_SET,
                     market="build_priority_43: $5-12 a fob, $150-500 a property set; set of 10 at $119, "
                            "add-on 5 at $64",
                     hw_note="(10 split rings) ")
    prod.process_notes = prod.process_notes.rstrip() + "\n\n" + floor_notes(prod)
    return prod
