"""Niche kit (2026-12, MODEL_QUEUE row 131): cath lab trace block.

A desk block for cardiovascular technologists and cath lab teams (Cardiovascular Professionals Week, Feb; years-in-
the-lab gifts). Niche row: NICHE_MARKET_LIST.md "Cardiovascular technologists and cath lab teams" ($16-40 Etsy cardio
lamps; $38 single estimate).

Concept: 09_Ideabook/image_queue/out/concept/cath-lab-trace-block/main.png (+ in-use.png): a scalloped "cloud" birch
back (rounded side ears at the trace line, two top lobes) engraved "CATH LAB" / "PRIYA SHAH" / "SINCE 2014" in bold
sans capitals, a raised gold mirror acrylic heartbeat trace across its full width (tall spikes beside the title), standing
in a slot-in laminated birch foot. Real size about 140 x 90 mm.

Parts (5 laser part types, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  panel    birch 3, 136 x 80 mm above the foot: cloud outline (wide raised lobe over "CATH L"), one centred 60 x 2.7 mm tab. Text engraved (per order).
  trace    gold mirror acrylic 3, generic PQRST heartbeat trace (2.2 mm stroke, round caps and joins), 126 x 36 mm.
           Floated 3 mm off the panel on clear standoffs (T2 shadow gap; T9 the one mirror accent).
  standoff clear acrylic 3, 2.02 x 6 mm bars x 4, glue-dotted under the trace's flat runs.
  foot     birch 3 x 2 laminated, 140 x 40 mm R5: bottom layer solid, top layer carries the snug through-slot.
Bought: wood-glue sachet, 10 clear glue dots, 4 felt dots, printed placement card. Customer glues the foot stack and
the tab, and glue-dots the standoffs and the trace. Overall 140 x 40 x 86 mm.

The trace is a generic waveform drawn by hand from the concept (no patient data, no device or society marks).
Text: the concept's bold sans class (ART_DIRECTOR_RULES 14: concept font class beats the Fraunces default), via
award_plaque_common's Outfit SemiBold engine, read-only (>= 2 mm strokes, >= 1.5 mm gaps, caps >= 10 mm).

World: foot centred on the origin, bottom at z = 0, front toward -Y.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as AP  # noqa: E402  (read-only reuse)
import costing  # noqa: E402
import geom as G  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse: measures, cost rows)
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

min_stroke, min_gap, min_web = AP.min_stroke, AP.min_gap, AP.min_web

SLUG = "cath-lab-trace-block"
# OUTPUT PATHS guard: this module writes nothing itself; run_kits.py writes to these two folders for the slug.
_ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
for _d in (os.path.join(HERE, "..", "..", "06_Production_Files", SLUG), os.path.join(HERE, "..", "..", "05_3D_Models", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
TITLE, NAME, YEAR = "CATH LAB", "PRIYA SHAH", "SINCE 2014"          # concept text, exactly
LONG = dict(title="HEART LAB", name="CHRISTOPHER LEE", year="SINCE 1999")   # longest allowed
PRICE = 49

# ------------------------------------------------------------------ dimensions (mm)
PM, TM, SM, FM = "birch_3", "acrylic_gold_3", "acrylic_clear_3", "birch_3"
PW, PH = 136.0, 85.0                      # panel width (ears), height above the foot (concept ~90 overall)
FOOT_L, FOOT_D, FOOT_R, FOOT_N = 140.0, 40.0, 5.0, 2
FOOT_H = FOOT_N * T(FM)
SLOT_DEPTH = T(FM)                        # top layer slotted
TAB_D = SLOT_DEPTH - 0.3
TAB_W = 60.0
PANEL_Y = 2.0                             # panel back face (world y): front ledge 21 - 3 = 18 mm, back 18 mm
YB = 44.0                                 # trace isoelectric line (panel frame, y = 0 at the foot top)
STROKE = 2.2                              # 40% under the first 3.6 mm pass; >= 2 mm web
STANDOFF = (2.02, 6.0)                    # 2.02 mm web, 0.09 mm inside the 2.2 mm trace each side

# hand-drawn generic PQRST trace from the concept (x mm from the panel's left edge, y mm above the trace line)
TRACE_PTS = [
    (6.5, 0.0), (10.5, 0.0), (12.6, 2.4), (14.6, 0.0),
    (16.6, 0.0), (19.6, 26.0), (22.2, -7.4), (24.4, 0.0), (27.2, 3.6), (29.8, 0.0),
    (40.0, 0.0), (42.5, 8.0), (45.0, -1.8), (47.0, 0.0),
    (60.0, 0.0), (62.0, -2.6), (64.8, 13.0), (67.5, -4.6), (69.7, 0.0), (72.3, 3.2), (74.9, 0.0),
    (103.5, 0.0), (106.0, 3.6), (108.5, 0.0),
    (113.0, 0.0), (116.4, 24.0), (119.2, -7.8), (121.6, 0.0), (124.0, 3.2), (126.4, 0.0),
    (130.5, 0.0)]
STANDOFF_X = (34.9, 53.5, 80.0, 97.0)      # centres, each on a straight flat run, lengthwise with the stroke

# Type (rule 16, concept hierarchy): title and name lead at 14 mm caps in Outfit SemiBold condensed (the concept's
# tall, narrow bold sans), word space 0.5 cap on the title, 0.3 cap on the name; the year line is secondary: 9.5 mm caps (0.68x) in a LIGHTER weight
# (Outfit Regular, emboldened only to the house engraved floor of 1.75 mm strokes) with no extra letter spacing (about 0.75x the name width),
# centred under the name with >= 5 mm clear. Long names / titles drop to FIXED size tiers (no free auto-fit).
MIN_STROKE_LEAD, MIN_STROKE_YEAR = 2.0, 1.7   # MODEL_BUILD_BRIEF_NICHE engraved floor at >= 9 mm caps: stroke >= 1.7
MIN_GAP_ENG = 1.2                              # (brief floor 0.7 at >= 9 mm caps; held higher)
TEXT_EDGE, TEXT_CLEAR = 3.5, 2.2          # text inside the outline by EDGE, and CLEAR from the trace's ink
TITLE_TIERS = (14.0, 12.0)                # fixed tiers, tried in order
NAME_TIERS = (14.0, 12.0, 10.5, 9.5)       # 9.5 = house engraved-caps floor (very long names only)
TITLE_BASE = YB + 18.0                    # title baseline (panel frame)
NAME_BASE = 18.5                          # name baseline
YEAR_CAP, YEAR_BASE, YEAR_TRACK = 9.5, 4.0, 0.0     # review r2: 3-4% (or 0); 0 lands the 0.72-0.75x width    # year top 13.5 -> 5.0 mm clear under the name
WORD_K = {"title": 0.5, "name": 0.3}     # word space, x cap (title opened up; name a normal space)
YEAR_STROKE = 1.75
YEAR_GAP0 = 1.25                          # the light face's normal ink gap (just over the kit 1.2 mm gap floor), + tracking

HW_COST, BOX_COST = 0.70, 1.90           # glue sachet 0.30 + 10 clear glue dots 0.20 + 4 felt dots 0.20; kit box etc (ESTIMATES)
EXTRAS = (round(HW_COST + BOX_COST, 2), "wood-glue sachet, 10 clear glue dots, 4 felt dots, 170 x 60 x 110 kraft kit box "
          "+ stiffener + printed placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = 0.5 * PRICE - (PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX_COST)

TITLES = ("CATH LAB", "ECHO LAB", "EP LAB", "HEART LAB", "CVT")
TITLE_RE = r"(?:CATH LAB|ECHO LAB|EP LAB|HEART LAB|CVT)"
YEAR_RE = r"(?:SINCE|EST) (?:19|20)[0-9]{2}"

# Text rule: the person's name + generic lines only. Hospital / health-system / school names, device makers and
# professional-society marks go to NEEDS_REVIEW (never production).
DENY = ["HOSPITAL", "MEDICAL", "HEALTH", "HEALTHCARE", "CENTER", "CENTRE", "CLINIC", "INSTITUTE", "UNIVERSITY",
        "COLLEGE", "ACADEMY", "STATE", "U OF", "SCHOOL", "SYSTEM", "REGIONAL", "MEMORIAL", "BAPTIST", "METHODIST",
        "PRESBYTERIAN", "ST", "SAINT", "MAYO", "KAISER", "CLEVELAND", "HOPKINS", "HCA", "ASCENSION", "ATRIUM",
        "ADVOCATE", "PROVIDENCE", "SUTTER", "NORTHWELL", "VA", "MEDTRONIC", "ABBOTT", "BOSTON SCIENTIFIC",
        "PHILIPS", "SIEMENS", "HEALTHINEERS", "GE", "BIOTRONIK", "EDWARDS", "TERUMO", "CORDIS", "PENUMBRA",
        "ABIOMED", "IMPELLA", "MERIT", "SCAI", "SICP", "ASE", "HRS", "ACC", "AHA", "ARRT", "CCI", "RCIS", "RCES",
        "RDCS"]


def deny_hits(*texts):
    out = []
    for t in texts:
        s = " " + AP.norm(t) + " "
        for w in DENY:
            if re.search(r"(?<![A-Z])" + re.escape(w) + r"(?![A-Z])", s):
                out.append(w)
    return sorted(set(out))


# ------------------------------------------------------------------ shapes (panel frame: y = 0 at the foot top)
LOBE_X = 91.0                             # step between the raised lobe and the shoulder (just right of "L")


def panel_outline():
    """Cloud back: lower body, rounded side ears at the trace line, upper body with two top lobes (right one taller),
    small rounded notches between them, as the concept."""
    g = [
        G.rrect(PW - 10.0, 48.0, 3.0, 5.0, -3.0),                     # lower body (bottom squared off below)
        G.rrect(PW, 27.0, 13.0, 0.0, YB - 13.5),                      # side ears
        G.rrect(PW - 16.0, 30.0, 6.0, 8.0, YB),                       # upper body
        G.rrect(LOBE_X - 8.0, PH - YB, 10.0, 8.0, YB),                # wide raised lobe over "CATH L" (top 85)
        G.rrect(PW - 8.0 - 60.0, PH - 5.0 - YB, 10.0, 60.0, YB),      # lower shoulder over "AB" (top 80)
    ]
    out = unary_union(g)
    out = out.buffer(2.2, join_style=1).buffer(-2.2, join_style=1)   # round the concave notches (r 2.2)
    return out.intersection(box(-1, 0, PW + 1, PH + 1)).buffer(0)


def trace_shape():
    """Gold trace (panel frame): the hand-drawn polyline with a 3.6 mm round-cap, round-join stroke."""
    ln = LineString([(x, YB + y) for x, y in TRACE_PTS])
    return ln.buffer(STROKE / 2, quad_segs=10, cap_style=1, join_style=1).simplify(0.02)


def panel_shape():
    body = panel_outline()
    tab = G.rect(TAB_W, TAB_D + 0.5, PW / 2 - TAB_W / 2, -TAB_D)
    c = 0.8
    x0 = PW / 2 - TAB_W / 2
    tab = Polygon([(x0 + c, -TAB_D), (x0 + TAB_W - c, -TAB_D), (x0 + TAB_W, -TAB_D + c), (x0 + TAB_W, 0.5),
                   (x0, 0.5), (x0, -TAB_D + c)])
    return unary_union([body, tab]).buffer(0).simplify(0.02)


def standoff_shape():
    w, l = STANDOFF
    return G.rrect(l, w, 0.6, 0, 0, res=6)


def foot_shape(slotted):
    g = G.rrect(FOOT_L, FOOT_D, FOOT_R, 0, 0, res=16)
    if slotted:
        sw, sd = TAB_W + 0.6, T(PM) + SLOT_CLEARANCE
        g = g.difference(G.rect(sw, sd, FOOT_L / 2 - sw / 2, FOOT_D / 2 + PANEL_Y - T(PM) - SLOT_CLEARANCE / 2))
    return g.simplify(0.02)


# ------------------------------------------------------------------ text
def lead_line(s, cap, cx, base, word_k=0.5):
    """Outfit SemiBold condensed (award_plaque_common glyphs, >= 2 mm strokes), words 0.5 cap apart."""
    ws = [AP.flat_line(w, cap, "cond", 0.0, 0.0) for w in s.split()]
    widths = [g.bounds[2] - g.bounds[0] for g in ws]
    total = sum(widths) + word_k * cap * (len(ws) - 1)
    x, out = cx - total / 2, []
    for g, w in zip(ws, widths):
        out.append(affinity.translate(g, x - g.bounds[0], base))
        x += w + word_k * cap
    return unary_union(out)


def _light_glyph(ch, cap):
    sc = cap / G._cap_height("clean")
    g, adv = G._glyph_geom("clean", ch)
    if g.is_empty:
        return g
    g = affinity.scale(g, sc, sc, origin=(0, 0))
    for b in [0.05 * i for i in range(0, 14)]:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= YEAR_STROKE:
            return gb
    raise ValueError(f"glyph {ch!r} under {YEAR_STROKE} mm strokes")


def year_line(s, cap, cx, base):
    """Lighter secondary line: Outfit Regular emboldened only to 1.75 mm strokes, ink gaps 1.2 mm no extra tracking, word space 0.25 cap."""
    gap = YEAR_GAP0 + YEAR_TRACK * cap
    out, right, pend = [], None, 0.0
    for ch in s:
        if ch == " ":
            pend += 0.25 * cap
            continue
        g = _light_glyph(ch, cap)
        x0, _, x1, _ = g.bounds
        pos = -x0 if right is None else right + gap + pend - x0
        out.append(affinity.translate(g, pos, 0.0))
        right, pend = pos + x1, 0.0
    return affinity.translate(unary_union(out), cx - right / 2, base)


def panel_text(title, name, year, k=1.0):
    t, n, y = (AP.norm(v) for v in (title, name, year))
    if not re.fullmatch(TITLE_RE, t):
        raise ValueError(f"title '{title}' is not one of {', '.join(TITLES)} -> NEEDS_REVIEW")
    if not re.fullmatch(YEAR_RE, y):
        raise ValueError(f"year line '{year}' is not SINCE YYYY / EST YYYY -> NEEDS_REVIEW")
    if not n or len(n) > 16:
        raise ValueError(f"name '{name}' is empty or over 16 characters -> NEEDS_REVIEW")
    hits = deny_hits(n)
    if hits:
        raise ValueError(f"hospital / device / society words ({', '.join(hits)}): name only -> NEEDS_REVIEW")
    room = panel_outline().buffer(-TEXT_EDGE).difference(trace_shape().buffer(TEXT_CLEAR))
    caps = {}
    yg = year_line(y, YEAR_CAP, PW / 2, YEAR_BASE)
    if not room.contains(yg):
        raise ValueError(f"year line '{y}' does not fit -> NEEDS_REVIEW")
    caps["year"] = (YEAR_CAP, "light")
    geo = [yg]
    for key, s_, tiers, base in (("title", t, TITLE_TIERS, TITLE_BASE), ("name", n, NAME_TIERS, NAME_BASE)):
        done = None
        for cap in tiers:
            # a smaller tier keeps the line's cap-top fixed for the title, the baseline for the name
            b = base + (tiers[0] - cap) if key == "title" else base
            g = lead_line(s_, cap, PW / 2, b, WORD_K[key])
            if room.contains(g) and all(g.distance(o) >= 4.0 for o in geo):   # 5 mm cap-to-baseline, minus round overshoot
                done = (g, (cap, "cond"))
                break
        if done is None:
            raise ValueError(f"{key} '{s_}' does not fit at the smallest tier ({tiers[-1]} mm) -> NEEDS_REVIEW")
        geo.append(done[0])
        caps[key] = done[1]
    return unary_union(geo), caps


def text_parts(eng):
    """(lead lines, year line) split by height, for the per-weight stroke checks."""
    lead = eng.intersection(box(-1, YEAR_BASE + YEAR_CAP + 1.0, PW + 1, PH + 10))
    yr = eng.intersection(box(-1, -10, PW + 1, YEAR_BASE + YEAR_CAP + 1.0))
    return lead, yr


# ------------------------------------------------------------------ build
def build(title=TITLE, name=NAME, year=YEAR):
    """Posed parts for one order. Raises ValueError -> NEEDS_REVIEW."""
    parts, caps, eng = _assemble(title, name, year, 1.0)     # fixed size tiers: no budget shrink
    v = U.fab(parts)
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    k = 1.0
    lead, yr = text_parts(eng)
    ms, my, mg = min_stroke(lead), min_stroke(yr), min_gap(eng)
    if ms < MIN_STROKE_LEAD - 1e-6 or my < MIN_STROKE_YEAR - 1e-6 or mg < MIN_GAP_ENG - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} (year {my:.2f}) / gap {mg:.2f} mm under the floor -> NEEDS_REVIEW")
    return parts, [], dict(stroke=ms, stroke_year=my, gap=mg, caps=caps, fab=v, k=k)


def _assemble(title, name, year, k):
    eng, caps = panel_text(title, name, year, k)
    z_tab = FOOT_H - TAB_D
    tr = trace_shape()
    tx0, ty0 = tr.bounds[0], tr.bounds[1]
    trace = affinity.translate(tr, -tx0, -ty0)
    so_w, so_l = STANDOFF
    y_so = PANEL_Y - T(PM)
    y_tr = y_so - T(SM)
    parts = [
        Part("panel", PM, affinity.translate(panel_shape(), 0, TAB_D), engrave=affinity.translate(eng, 0, TAB_D),
             poses=[upright(-PW / 2, PANEL_Y, z_tab)],
             note=f"Birch 3 cloud back, {PW:.0f} x {PH:.0f} mm above the foot, one centred {TAB_W:.0f} x {TAB_D:.1f} mm "
                  "tab. Text engraved (per order)."),
        Part("trace", TM, trace,
             poses=[upright(-PW / 2 + tx0, y_tr, FOOT_H + ty0)],
             note=f"Gold mirror acrylic 3 heartbeat trace {trace.bounds[2]:.0f} x {trace.bounds[3]:.0f} mm, "
                  f"{STROKE} mm stroke; glued on the 4 standoffs (placement card)."),
        Part("standoff", SM, standoff_shape(),
             poses=[upright(-PW / 2 + x - so_l / 2, y_so, FOOT_H + YB - so_w / 2) for x in STANDOFF_X],
             note=f"Clear acrylic 3 standoff bar {so_l:.0f} x {so_w} mm (x{len(STANDOFF_X)}): glued on the panel under the "
                  f"trace's flat runs, {(STROKE - so_w) / 2:.2f} mm inside each edge of the {STROKE} mm stroke (clear, so they vanish in the shadow gap); floats the trace 3 mm (shadow gap)."),
        Part("foot_bottom", FM, foot_shape(False), poses=[flat(-FOOT_L / 2, -FOOT_D / 2, 0.0)],
             note=f"Birch 3 foot bottom layer {FOOT_L:.0f} x {FOOT_D:.0f} mm R{FOOT_R:.0f} (solid)."),
        Part("foot_top", FM, foot_shape(True),
             poses=[flat(-FOOT_L / 2, -FOOT_D / 2, T(FM))],
             note=f"Birch 3 foot top layer, {FOOT_L:.0f} x {FOOT_D:.0f} mm, through-slot {TAB_W + 0.6:.1f} mm for the "
                  "panel tab."),
    ]
    return parts, caps, eng


def unit_cost(parts, n, price=PRICE):
    v = U.fab(parts)
    f = max(v * n, U.PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + HW_COST + BOX_COST + fee, v, v * n < U.PONOKO_MIN


def lowest_price(parts, n=10, lo=25, hi=120):
    for p in range(lo, hi + 1):
        c, _, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


def stability(parts):
    dens = {"birch": 680.0, "acrylic": 1190.0}
    tot = mz = my = 0.0
    for p in parts:
        kind = "acrylic" if p.material.startswith("acrylic") else "birch"
        m = p.shape.area * p.t * dens[kind] * 1e-9 * len(p.poses)
        loc = p.poses[0].loc
        if p.name.startswith("foot"):
            z, y = loc[2] + p.t / 2, 0.0
        else:
            z, y = loc[2] + p.shape.centroid.y, loc[1] - p.t / 2
        tot, mz, my = tot + m, mz + m * z, my + m * y
    zc, yc = mz / tot, my / tot
    return dict(mass_g=round(tot * 1000), cog_z=round(zc, 1), cog_y=round(yc, 1),
                tip_front=round(math.degrees(math.atan2(FOOT_D / 2 + yc, zc)), 1),
                tip_back=round(math.degrees(math.atan2(FOOT_D / 2 - yc, zc)), 1))


def measures(parts):
    pa = next(p for p in parts if p.name == "panel")
    rows = U.cost_rows(parts)
    lead, yr = text_parts(affinity.translate(pa.engrave, 0, -TAB_D))
    return dict(stroke=min_stroke(lead), stroke_year=min_stroke(yr), gap=min_gap(pa.engrave), web=min(min_web(p.shape) for p in parts),
                eng_sqin=sum(r["eng_sqin"] for r in rows), cut_in=sum(r["cut_in"] for r in rows), rows=rows)


@product
def cath_lab_trace_block():
    parts, comps, info = build()
    m = measures(parts)
    assert m["stroke"] >= MIN_STROKE_LEAD, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["stroke_year"] >= MIN_STROKE_YEAR, f"year stroke {m['stroke_year']:.2f} mm < {MIN_STROKE_YEAR} mm"
    assert m["gap"] >= MIN_GAP_ENG, f"inner gap {m['gap']:.2f} mm < {MIN_GAP_ENG} mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st = stability(parts)
    caps = info["caps"]
    tall = FOOT_H + PH
    prod = Product(
        SLUG, "Cath Lab Trace Block", PRICE, "keepsake",
        f"Cath lab desk block, {FOOT_L:.0f} x {FOOT_D:.0f} x {tall:.0f} mm tall ({FOOT_L / 25.4:.1f} x "
        f"{FOOT_D / 25.4:.1f} x {tall / 25.4:.1f} in): a scalloped birch back engraved \"{TITLE}\" / \"{NAME}\" / "
        f"\"{YEAR}\", with a raised gold mirror acrylic heartbeat trace floating across it, standing in a laminated "
        f"birch foot. For cardiovascular technologists and cath, echo and EP lab teams.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the foot)",
                  "10 clear acrylic-safe glue dots 6 mm (standoffs and trace)",
                  "Printed placement card (generic) showing the standoff and trace positions full size"],
        assembly=[
            "Glue the two foot layers into a stack: the solid layer at the bottom, the slotted layer on top."
            " Push the panel's tab in (dry) to line the slots up, wipe off squeeze-out, take the "
            "panel out again and clamp or weight the stack for 30 minutes.",
            "Lay the placement card on the panel face. Peel the four small clear standoff bars and stick each "
            "on its marked spot with a clear glue dot.",
            "Peel the film off the gold trace. Put a clear glue dot on each standoff and lay the trace on them, "
            "lined up with the card's outline; it floats 3 mm off the panel. Press gently for 10 seconds.",
            "Run a thin bead of glue along the panel tab and push it into the foot slot, shoulders down on the foot. "
            "Check it stands square; leave 30 minutes. Stick the 4 felt dots under the foot corners. Indoor use only.",
        ],
        sample_text=f"{TITLE} / {NAME} / {YEAR}",
        personalization=f"Title line (CATH LAB, ECHO LAB, EP LAB, HEART LAB or CVT), the name, and SINCE / EST + year, "
                        f"engraved on the birch back: title and name in bold condensed capitals at fixed size tiers "
                        f"(title {TITLE_TIERS} mm, name {NAME_TIERS} mm: the largest tier that fits), year line "
                        f"{YEAR_CAP} mm in a lighter weight with open letter spacing. Hospital, health-system, device "
                        f"or society names are not engraved (order goes to review).",
    )
    prod._hw_cost = HW_COST
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    ml = measures(lp)
    cl10, vl, _ = unit_cost(lp, 10)
    tr = next(p for p in parts if p.name == "trace")
    prod.process_notes = (
        f"Niche list: cardiovascular technologists and cath lab teams (NICHE_MARKET_LIST.md; $16-40 Etsy cardio "
        f"lamps, $38 single estimate). Price ${PRICE} (band top $40, 1.5x = $60); price is an estimate.\n\n"
        f"Birch 3 cloud back {PW:.0f} x {PH:.0f} mm above the foot; gold mirror acrylic trace {tr.shape.bounds[2]:.0f} x "
        f"{tr.shape.bounds[3]:.0f} mm ({STROKE} mm stroke, generic hand-drawn PQRST waveform, three beats) floated "
        f"3 mm on 4 clear acrylic standoffs; laminated birch foot {FOOT_L:.0f} x {FOOT_D:.0f} x {FOOT_H:.0f} mm "
        f"(2 layers). Engraving (OFL Outfit): title {caps['title'][0]} mm SemiBold {caps['title'][1]}, name "
        f"{caps['name'][0]} mm SemiBold {caps['name'][1]}, year {caps['year'][0]} mm Regular (light, normal spacing; "
        f"strokes {m['stroke_year']:.2f} mm). Narrowest lead stroke "
        f"{m['stroke']:.2f} mm, narrowest inner gap {m['gap']:.2f} mm, narrowest cut web {m['web']:.2f} mm. Billed "
        f"engraving {m['eng_sqin']:.2f} sq in; cut length {m['cut_in']:.0f} in.\n\n"
        f"Vendor split: everything on ONE Ponoko order (gold mirror acrylic is Ponoko-only; the birch and the clear standoffs go on the "
        f"same order rather than adding a Pololu minimum).\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up, {st['cog_y']} mm from the foot centre; "
        f"tips only past {st['tip_front']} deg forward / {st['tip_back']} deg back.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long text ({LONG['title']} / {LONG['name']}): "
        f"fab ${vl:.2f}, engraving {ml['eng_sqin']:.2f} sq in, batch 10 ${cl10:.2f}, "
        f"{(PRICE - cl10) / PRICE * 100:.1f}%. build() refuses orders over ${FAB_MAX:.2f} fab. EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised panel DXF/SVG + packing slip written (personalize.py --csv; hospital / "
        f"device / society names and bad year lines go to NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut + engrave the parts (birch panel, 2 foot layers, 4 clear standoffs, gold mirror trace) on one order, pack "
        f"flat with the glue sachet, felt dots and placement card | Ponoko (fabricator) |\n"
        f"| Glue sachets, felt dots, kit boxes, printed placement cards | Stocked at / drop-shipped to the fabricator |\n"
        f"| Peel the film, glue the foot stack, standoffs, trace and tab | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the order folder to Ponoko and approving NEEDS_REVIEW rows. Remove "
        f"it with a scripted upload once Ponoko API access is set up.\n")
    return prod


if __name__ == "__main__":
    parts, _, info = build()
    m = measures(parts)
    for r in m["rows"]:
        print(f"{r['part']:13} {r['material']:15} x{r['qty']} {r['sqin']:6.1f} sqin  mat ${r['mat']:.2f}  cut "
              f"{r['cut_in']:6.1f} in ${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
    print("fab", round(info["fab"], 2), "budget", round(FAB_MAX, 2), "caps", info["caps"])
    print("stroke %.2f gap %.2f web %.2f cut %.1f in eng %.2f sqin" % (m["stroke"], m["gap"], m["web"], m["cut_in"],
                                                                     m["eng_sqin"]))
    for kw in ({}, LONG, dict(title="EP LAB", name="JO", year="EST 2020")):
        p, _, i = build(**kw)
        c10, v, fl = unit_cost(p, 10)
        c1, _, _ = unit_cost(p, 1)
        print(f"[{kw.get('name', 'default')}] ${PRICE}: fab ${v:.2f} batch10 ${c10:.2f} -> "
              f"{(PRICE - c10) / PRICE * 100:.1f}%  single ${c1:.2f}  lowest 50% price ${lowest_price(p)} caps {i['caps']}")
    print(stability(parts))
