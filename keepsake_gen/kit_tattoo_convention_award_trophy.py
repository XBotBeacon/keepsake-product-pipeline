"""Niche kit (batch_57, tattoo conventions): Tattoo Convention Award Trophy.

Concept: 09_Ideabook/image_queue/out/concept/tattoo-convention-award-trophy/main.png (+ in-use.png): a birch upright
whose top follows a coil tattoo-machine silhouette with a ~6 mm birch border, a raised glossy black acrylic machine
(generic: frame, two raised coils, arched spring arm with a contact screw, tube vise, ringed grip and needle; no
brand), engraved "BEST OF DAY" / "1ST PLACE" / "IRON CITY 2027" under it, standing in a slotted walnut base.

C6 upright-trophy cluster (lead climbing-hold-comp-trophy). upright_trophy_common.py is imported READ-ONLY: the
TrophySpec (own outline points), outline() / tab() / upright_shape() / base_layer_shape(), the lettering engine
(its award_plaque_common reuse), the stroke / gap / web measures, the Ponoko cost method (cost_rows / fab /
unit_cost, $50 order floor) and stability() are reused. Its build() / board_text() are NOT used, because:
  * the icon is drawn here with shapely (generic machine, no icons.json entry: that file is shared), and
  * the grip and needle hang down beside the first two text lines (as in the concept), so each line is set at its
    own centre, moved left past the needle when needed (board_text() always centres at W / 2).

Parts (all 3 mm sheet, ONE Ponoko order, vendors {"*": "Ponoko"}):
  upright      birch 3, 122 x 184 mm above the base (machine-contour top) + 60 mm tab; text engraved (per order).
  machine      black cast acrylic 3, the full machine silhouette, 2 small windows + 2 screw holes.
  coils        black cast acrylic 3, the two coils as one piece (joined by a 2.5 mm web at the bottom rims),
               glued on the machine = raised coils.
  base_bottom  walnut 3.2, 140 x 52 mm R6, tab slot.
  base_top     walnut 3.2, same (the glued pair = 6.4 mm deep through-slot, tab stops 0.3 mm short of the table).
Bought: wood-glue sachet, 4 felt dots, box (EXTRAS). The customer glues the base pair, the tab, machine and coils.

World: base centred on the origin, bottom at z = 0, front toward -Y. Upright coords: x right (0 = left edge),
y up (0 = base top / the shoulders).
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

import award_plaque_common as AP  # noqa: E402  (read-only, the lettering engine)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only)
from builders import T, upright  # noqa: E402
from model import Part, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "tattoo-convention-award-trophy"
AWARD, PLACING, EVENT = "BEST OF DAY", "1ST PLACE", "IRON CITY 2027"          # concept text, exactly
LONG = dict(award="BEST REALISM", placing="GRAND PRIZE", event="SILVER CITY 2027")
PRICE = 65
K3 = "acrylic_black_3"

model.MATERIALS.setdefault(K3, dict(t=3.0, label="Cast acrylic, black 3 mm (Ponoko stock colour)",
                                    render="black_metal", laser=True))
costing.RATES.setdefault(K3, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; Pololu-route "
                                                    "cut rate as proxy)", "https://www.ponoko.com/laser-cutting/acrylic"))

F = 0.95            # drawing scale: the machine is drawn in "concept mm" (upright 128 wide), built at x0.95
BORDER = 6.0        # birch border round the machine (concept mm)
RECT_TOP = 84.0     # top of the plain lower panel (concept mm)


# ------------------------------------------------------------------ the machine (concept mm, upright coords)
def _rr(x0, y0, x1, y1, r=1.0):
    return box(x0, y0, x1, y1).buffer(-r, join_style=1).buffer(r, join_style=1)


def _bar(p, q, w, cap=1):
    return LineString([p, q]).buffer(w / 2, cap_style=cap, join_style=1, quad_segs=12)


def _rot_rect(c, L, w, ang, r=0.8):
    g = _rr(-L / 2, -w / 2, L / 2, w / 2, r)
    return affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), *c)


AX0, AX1 = (92.0, 124.0), (123.5, 42.0)       # tube / grip / needle axis (top -> tip)


def _ax(t):
    return (AX0[0] + (AX1[0] - AX0[0]) * t, AX0[1] + (AX1[1] - AX0[1]) * t)


AX_ANG = math.degrees(math.atan2(AX1[1] - AX0[1], AX1[0] - AX0[0]))      # about -69 deg
COILS = ((35.0, 102.0, 56.0, 141.0), (62.0, 102.0, 83.0, 141.0))          # x0, y0, x1, y1 (incl. rims)


def machine_raw():
    """Base layer of the machine (one connected piece, open C frame, looped arm) and the raised coil piece, concept mm."""
    parts = [
        _rr(4.0, 138.0, 100.0, 147.5, 1.5),                       # yoke bar
        _rr(3.5, 124.0, 17.0, 147.5, 2.0),                        # front lug
        _rr(11.5, 146.0, 19.5, 153.0, 1.0),                       # front binding screw
        _rr(9.5, 152.0, 21.5, 157.0, 1.5),                        # its knurled head
        _rr(7.0, 100.0, 17.5, 130.0, 2.0),                        # front leg of the C frame
        Point(16.0, 106.0).buffer(8.5, quad_segs=24),              # lower-left lobe (screw hole)
        _rr(14.0, 98.0, 93.0, 105.0, 1.5),                        # bottom bar
        _rr(86.5, 98.0, 94.0, 147.5, 1.5),                        # back post
        Point(80.0, 166.0).buffer(8.0, quad_segs=24),              # arm hub
        _bar((80.0, 166.0), (91.0, 146.0), 8.0),                  # hub to back post
        _bar((89.0, 146.0), _ax(0.10), 8.0),                      # back post to tube top
    ]
    # arched spring arm (concave up, steeper to the right) with a cut-through loop along it
    arc = LineString([(18.0 + 62.0 * u, 149.0 + 18.0 * u ** 1.7) for u in [i / 32 for i in range(33)]])
    parts.append(arc.buffer(5.5, cap_style=1, join_style=1, quad_segs=12))
    loop = LineString([arc.interpolate(f, normalized=True) for f in [0.14 + 0.62 * i / 16 for i in range(17)]])
    # contact screw up-left of the hub, knurled head at its top
    parts.append(_bar((78.0, 168.0), (67.0, 180.0), 5.5))
    parts.append(_rot_rect((64.0, 183.5), 9.0, 10.0, 48.0, 1.2))
    # tube vise (cross bar), tube, ringed grip (5 rings), needle
    parts.append(_rot_rect(_ax(0.15), 24.0, 8.0, AX_ANG + 90.0, 1.2))
    parts.append(_bar(_ax(0.0), _ax(0.40), 7.0))
    grip = _bar(_ax(0.37), _ax(0.70), 13.0, cap=2)
    for t in (0.425, 0.48, 0.535, 0.59, 0.645):                   # 5 grooves -> 6 rings, 2.75 mm deep a side
        c = _ax(t)
        grip = grip.difference(_rot_rect(c, 2.6, 30.0, AX_ANG, 0.2).difference(Point(*c).buffer(3.75)))
    parts.append(grip)
    p0, p1 = _ax(0.70), _ax(1.0)
    nx, ny = -(p1[1] - p0[1]), p1[0] - p0[0]
    n = math.hypot(nx, ny)
    nx, ny = nx / n, ny / n
    w0, w1 = 3.2, 1.15                                             # half widths: needle tube -> tip
    needle = Polygon([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
                      (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)])
    parts.append(needle.union(Point(*p1).buffer(w1, quad_segs=12)))
    g = unary_union(parts).buffer(0.6, join_style=1).buffer(-0.6, join_style=1)
    # open frame window (birch round and between the coils), the arm loop and the two screw holes
    holes = [_rr(22.0, 105.0, 86.5, 138.0, 2.0), loop.buffer(2.0, cap_style=1, quad_segs=12),
             Point(16.0, 106.0).buffer(3.0, quad_segs=16), Point(80.0, 166.0).buffer(3.0, quad_segs=16)]
    g = g.difference(unary_union(holes))
    # coil piece: two spools (wide rims lapping the yoke / bottom bar by 3 mm, narrower windings), joined by a
    # web hidden on the bottom bar
    coils = []
    for x0, y0, x1, y1 in COILS:
        coils += [_rr(x0 + 2.5, y0 + 4.0, x1 - 2.5, y1 - 4.0, 1.5),          # winding
                  _rr(x0, y0, x1, y0 + 5.0, 2.0), _rr(x0, y1 - 5.0, x1, y1, 2.0)]    # rims
    coils.append(_rr(COILS[0][2] - 1.0, COILS[0][1], COILS[1][0] + 1.0, COILS[0][1] + 3.0, 0.0))
    coil = unary_union(coils)
    return g, coil


def machine():
    g, c = machine_raw()
    s = lambda q: affinity.scale(q, F, F, origin=(0, 0)).simplify(0.02)       # noqa: E731
    return s(g), s(c)


def outline_points():
    """Upright outline as TrophySpec fractions: the lower panel + the machine with a BORDER, closed, no holes."""
    g, _ = machine_raw()
    panel = box(min(0.0, g.bounds[0] - BORDER), 0.0, 128.0, RECT_TOP)       # flush with the machine border
    o = unary_union([panel, g.buffer(BORDER, join_style=1)])
    o = o.buffer(7.0, join_style=1).buffer(-7.0, join_style=1)                 # close small notches
    o = Polygon(o.exterior).intersection(box(-50, 0.0, 300, 400))
    o = affinity.scale(o, F, F, origin=(0, 0)).simplify(0.05)
    minx, _, maxx, maxy = o.bounds
    o = affinity.translate(o, -minx, 0)
    W, H = maxx - minx, maxy
    pts = list(o.exterior.coords)[:-1]
    return [(x / W, y / H) for x, y in pts], W, H, minx


_PTS, _W, _H, _DX = outline_points()

SPEC = TrophySpec(
    SLUG, W=_W, H=_H, points=_PTS, corner_r=1.5, lines=[],
    dots=False, EDGE=4.0, CLEAR=3.0, LINE_CLEAR=3.0, MU="birch_3",
    tab_w=50.0, base_L=132.0, base_D=48.0, base_R=6.0,
    base_layers=(("walnut_3", True), ("walnut_3", True)),
    price=PRICE, hw_cost=0.50, box_cost=2.10)

EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2), "wood-glue sachet, 4 felt dots, 210 x 150 x 40 kraft kit box + "
          "stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def machine_placed():
    g, c = machine()
    return affinity.translate(g, -_DX, 0), affinity.translate(c, -_DX, 0)


# ------------------------------------------------------------------ text
# (key, nominal cap, baseline at the nominal cap, max chars) - concept: 13 / 14 / 11.5 mm caps at x0.95
LINES = [("award", 12.25, 57.0, 13), ("placing", 13.25, 35.5, 12), ("event", 11.0, 8.6, 17)]
CMIN = 10.0
SHIFT_MAX = 24.0                    # a line may move this far left of centre to pass the needle
TEXT_CHARS = re.compile(r"^[A-Z0-9 .&\-/!+]+$")
DENY = [  # convention / studio / machine-brand / school patterns -> NEEDS_REVIEW (generic lines + city / year only)
    r"\bEXPO\b", r"CONVENTION", r"\bCON\b", r"\bFEST\b", r"FESTIVAL", r"\bINK\b", r"\bINKS\b", r"\bINKED\b",
    r"INK ?MASTER", r"VILLAIN", r"\bARTS\b", r"STUDIO", r"PARLOU?R", r"\bSHOP\b", r"GALLERY", r"COLLECTIVE",
    r"TATTOO CO", r"\bCO\b", r"COMPANY", r"\bINC\b", r"\bLLC\b", r"\bLTD\b", r"ASSOCIATION", r"\bASSOC\b",
    r"ALLIANCE", r"GUILD", r"SOCIETY", r"\bTM\b",
    r"CHEYENNE", r"BISHOP", r"FK ?IRONS", r"INKJECTA", r"DRAGONHAWK", r"MICKEY", r"SUNSKIN", r"STIGMA",
    r"KWADRON", r"INTENZE", r"ETERNAL", r"WORLD FAMOUS", r"DYNAMIC", r"TATSOUL", r"KINGPIN", r"PEAK", r"EZ ?TATTOO",
    r"\bAVA\b", r"SOLONG", r"POLY ?INK", r"SKIN CANDY", r"ELECTRIC INK", r"SPEKTRA", r"XION", r"FLUX", r"MUSTANG",
    r"\bEGO\b", r"RADIANT", r"FUSION", r"STARBRITE", r"SAILOR JERRY", r"ED HARDY",
    r"UNIVERSITY", r"COLLEGE", r"INSTITUTE", r"ACADEMY", r"SCHOOL", r"\bSTATE\b", r"\bU OF\b"]


def check_text(award, placing, event):
    vals = {}
    for (key, _, _, mx), s in zip(LINES, (award, placing, event)):
        s = AP.norm(s)
        if not s:
            raise ValueError(f"{key} is required")
        if len(s) > mx or not TEXT_CHARS.match(s):
            raise ValueError(f"{key} '{s}' is over {mx} characters or has an unsupported character -> NEEDS_REVIEW")
        for pat in DENY:
            if re.search(pat, s):
                raise ValueError(f"'{s}' looks like a convention, studio, machine or school brand ({pat}): generic "
                                 f"contest lines and a city / year only -> NEEDS_REVIEW")
        vals[key] = s
    return vals


def layout_text(vals, icon, k=1.0):
    """Each line at its nominal cap (x k, never under CMIN), wide then condensed then shrinking, centred at W / 2
    or moved left (1 mm steps, up to SHIFT_MAX) until it clears the outline inset (EDGE), the machine (CLEAR) and
    the lines above (LINE_CLEAR). A shrunk line keeps its centre height. Raises ValueError -> NEEDS_REVIEW."""
    sp = SPEC
    room = U.outline(sp).buffer(-sp.EDGE).difference(Polygon(icon.exterior).buffer(sp.CLEAR))
    placed, caps = [], {}
    for key, cap, base, _ in LINES:
        s = vals[key]
        c0 = max(CMIN, round(cap * k / AP.CAP_STEP) * AP.CAP_STEP)
        done = None
        for c, mode in AP.candidates(c0, CMIN, ("wide", "cond")):
            b = base + (cap - c) / 2
            g0 = AP.flat_line(s, c, mode, sp.W / 2, b)
            if g0.bounds[2] - g0.bounds[0] > sp.W - 2 * sp.EDGE:
                continue
            for dx in range(0, int(SHIFT_MAX) + 1):
                g = affinity.translate(g0, -dx, 0.0)
                if room.contains(g) and all(g.distance(p) >= sp.LINE_CLEAR for p in placed):
                    done = (g, (c, mode, dx))
                    break
            if done:
                break
        if done is None:
            raise ValueError(f"{key} '{s}' does not fit the upright at >= {CMIN} mm caps -> NEEDS_REVIEW")
        placed.append(done[0])
        caps[key] = done[1]
    return unary_union(placed), caps


# ------------------------------------------------------------------ parts
BOLD_STEPS = (0.06, 0.03, 0.0)      # extra emboldening (mm a side) on top of the engine's 2 mm strokes


def embolden(text):
    """Boldest lettering that keeps every inner gap >= 1.5 mm: the engine's glyphs grown by the first BOLD_STEPS
    value that passes (0.06 mm a side = strokes about 2.15 mm, gaps about 1.52 mm with the concept text)."""
    for b in BOLD_STEPS:
        t = text.buffer(b, join_style=1) if b else text
        if min_gap(t) >= U.MIN_GAP + 0.01:
            return t
    return text


def _parts(vals, k):
    sp = SPEC
    mg, cg = machine_placed()
    text, caps = layout_text(vals, mg, k)
    text = embolden(text)
    tu, d = T(sp.MU), sp.tab_d
    shape = U.upright_shape(sp)
    up = Part("upright", sp.MU, affinity.translate(shape, 0.0, d), engrave=affinity.translate(text, 0.0, d),
              poses=[upright(-sp.W / 2, sp.slot_y + tu / 2, sp.base_h - d)],
              note=f"Birch 3 upright, {sp.W:.0f} x {sp.H:.0f} mm above the base (machine-contour top), "
                   f"{sp.tab_w:.0f} x {d:.1f} mm tab. Text engraved (per order).")
    yb = sp.slot_y - tu / 2
    ti = T(K3)
    parts = [up]
    for j, (nm, g, note) in enumerate((("machine", mg, "generic coil tattoo-machine silhouette (no brand)"),
                                        ("coils", cg, "the two raised coils, glued on the machine"))):
        x0, y0 = g.bounds[:2]
        parts.append(Part(nm, K3, affinity.translate(g, -x0, -y0),
                          poses=[upright(-sp.W / 2 + x0, yb - j * ti, sp.base_h + y0)],
                          note=f"{model.MATERIALS[K3]['label']}: {note}. Glue on by the placement card."))
    z = 0.0
    for j, (mat, slotted) in enumerate(sp.base_layers):
        g = U.base_layer_shape(sp, slotted)
        nm = "base_top" if j == len(sp.base_layers) - 1 else "base_bottom"
        parts.append(Part(nm, mat, affinity.translate(g, sp.base_L / 2, sp.base_D / 2),
                          poses=[model_flat(-sp.base_L / 2, -sp.base_D / 2, z)],
                          note=f"{model.MATERIALS[mat]['label']} base layer, {sp.tab_w + 0.6:.1f} x "
                               f"{tu + model.SLOT_CLEARANCE:.2f} mm slot for the tab (the glued pair makes a "
                               f"{sp.slot_depth:.1f} mm deep through-slot)"))
        z += T(mat)
    return parts, caps


def model_flat(x, y, z):
    from builders import flat
    return flat(x, y, z)


BUDGET_STEPS = U.BUDGET_STEPS


def build(award=AWARD, placing=PLACING, event=EVENT):
    """Personalised parts. Raises ValueError -> NEEDS_REVIEW (brand / school words, too long, does not fit at
    10 mm caps, over the 50% margin budget at the kit price, or a stroke / gap under 2 / 1.5 mm)."""
    vals = check_text(award, placing, event)
    for k in BUDGET_STEPS:
        parts, caps = _parts(vals, k)
        v = U.fab(parts)
        if v <= SPEC.fab_max + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${SPEC.fab_max:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    eng = parts[0].engrave
    ms, mg = min_stroke(eng), min_gap(eng)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} mm / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    info = dict(stroke=ms, gap=mg, caps=caps, fab=v, k=k, stability=U.stability(SPEC, parts))
    return parts, [], info


def unit_cost(parts, n, price=PRICE):
    return U.unit_cost(SPEC, parts, n, price)


def cost_table(parts, label):
    rows = U.cost_rows(parts)
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in rows)
    c10, _, _ = unit_cost(parts, 10)
    lo = next(p for p in range(20, 200) if (p - unit_cost(parts, 10, p)[0]) / p >= 0.5)
    return dict(label=label, fab=v, cut_in=sum(r["cut_in"] for r in rows), eng=sum(r["eng_sqin"] for r in rows),
                c10=c10, margin=(PRICE - c10) / PRICE * 100, lowest=lo, rows=rows)


@product
def tattoo_convention_award_trophy():
    parts, comps, info = build()
    m = dict(stroke=info["stroke"], gap=info["gap"], web=min(min_web(p.shape) for p in parts))
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st, caps = info["stability"], info["caps"]
    W, H, bh = SPEC.W, SPEC.H, SPEC.base_h
    mach = parts[1].shape.bounds
    d = cost_table(parts, "default")
    lp, _, linfo = build(**LONG)
    dl = cost_table(lp, "long")
    prod = Product(
        SLUG, "Tattoo Convention Award Trophy", PRICE, "award",
        f"Tattoo convention contest trophy, {SPEC.base_L:.0f} x {SPEC.base_D:.0f} x {H + bh:.0f} mm tall "
        f"({SPEC.base_L / 25.4:.1f} x {SPEC.base_D / 25.4:.1f} x {(H + bh) / 25.4:.1f} in): a birch upright that "
        f"follows the outline of a raised glossy black acrylic coil tattoo machine (generic, raised coils), engraved "
        f"with the award, placing and event (\"{AWARD}\" / \"{PLACING}\" / \"{EVENT}\"), standing in a slotted "
        f"walnut base.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the base)",
                  "Printed placement card (generic) showing the machine and coil positions full size"],
        assembly=[
            "Glue the two walnut base layers together with their slots lined up (slide the upright's tab through "
            "both to line them up, then take it out). Clamp or weigh down for 30 minutes and wipe off squeeze-out.",
            "Run a thin bead of glue along both faces of the upright's tab and push it fully into the slot: the "
            "shoulders sit flat on the base. Check it stands square and leave it 30 minutes.",
            "Lay the placement card on the upright. Glue the black machine on with a thin film of glue kept 3 mm in "
            "from its edges, holes and windows; the needle points down to the right beside the text. Wipe off any "
            "squeeze-out at once.",
            "Glue the coil piece on the machine between the front window and the back post (the joining web at the "
            "bottom). Leave it flat for 1 hour.",
            "Stick the 4 felt dots under the base corners. Indoor use only.",
        ],
        sample_text=f"{AWARD} / {PLACING} / {EVENT}",
        personalization="Award line (e.g. BEST OF DAY, BEST COLOR), placing (e.g. 1ST PLACE) and a city or event "
                        "+ year line (e.g. IRON CITY 2027), engraved in bold capitals (12-13 mm, shrinking to 10 mm, "
                        "condensed if needed). Convention, studio and machine brand names are not engraved: such "
                        "orders go to review.",
    )
    prod._hw_cost = SPEC.hw_cost

    def fmt(c):
        return f"{c[0]} mm {c[1]}" + (f", {c[2]} mm left" if c[2] else "")
    prod.process_notes = (
        f"Niche list: tattoo conventions (batch_57; C6 upright-trophy cluster, upright_trophy_common.py read-only). "
        f"Price ${PRICE} (hard cap).\n\n"
        f"Birch 3 upright {W:.1f} x {H:.1f} mm above the base (machine-contour outline, {BORDER * F:.1f} mm border) "
        f"with a {SPEC.tab_w:.0f} x {SPEC.tab_d:.1f} mm tab; black cast acrylic machine {mach[2]:.0f} x {mach[3]:.0f} "
        f"mm (generic coil machine, drawn here in shapely) + raised coil piece; walnut 3.2 base pair "
        f"{SPEC.base_L:.0f} x {SPEC.base_D:.0f} mm R6 with a {SPEC.tab_w + 0.6:.1f} x 3.15 mm slot. Engraving "
        f"Outfit SemiBold capitals (OFL): award {fmt(caps['award'])}, placing {fmt(caps['placing'])}, event "
        f"{fmt(caps['event'])}. Narrowest stroke {m['stroke']:.2f} mm, inner gap {m['gap']:.2f} mm, cut web "
        f"{m['web']:.2f} mm.\n\n"
        f"Stability: {st['mass_g']:.0f} g, centre of mass {st['cog_z']} mm up; tips only past {st['tip_front']} deg "
        f"forward / {st['tip_back']} deg back.\n\n"
        f"## Vendor split\nEverything on ONE Ponoko order (walnut and black acrylic are Ponoko-only; the birch "
        f"upright goes with them so there is one order and one $50 floor). vendors {{\"*\": \"Ponoko\"}}.\n\n"
        f"## Cost (costing.py Pololu-route rates as the Ponoko proxy, $50 order floor)\n\n"
        f"Default: fab ${d['fab']:.2f} (cut {d['cut_in']:.1f} in, engraving {d['eng']:.2f} sq in), batch 10 "
        f"${d['c10']:.2f}, margin **{d['margin']:.1f}%**; lowest price at 50%: ${d['lowest']}. Long "
        f"({' / '.join(LONG.values())}): fab ${dl['fab']:.2f}, engraving {dl['eng']:.2f} sq in, batch 10 "
        f"${dl['c10']:.2f}, {dl['margin']:.1f}%, lowest ${dl['lowest']}. build() refuses orders over "
        f"${SPEC.fab_max:.2f} fab. EXTRAS = {EXTRAS}. Prices are estimates.\n\n"
        f"## Fulfilment / touch points\n"
        f"- Order: personalize.py --csv writes the per-order upright DXF/SVG + packing slip (failed or brand-name "
        f"text goes to NEEDS_REVIEW.csv). Andrew: uploads the order folder to Ponoko (the one manual step; idea: "
        f"Ponoko API / batch upload once a week).\n"
        f"- Ponoko: cuts and engraves the upright, cuts the black machine + coils and the 2 walnut base layers, "
        f"packs and ships.\n"
        f"- Hardware supplier / packer: glue sachet, felt dots, printed placement card, kit box (EXTRAS) - ideally "
        f"Ponoko packs these too, else a fulfilment service.\n"
        f"- Customer: glues the base pair, the tab, the machine and the coils (no tools, about 2 hours with drying).\n"
        f"- Andrew: no hands-on step.\n")
    return prod


if __name__ == "__main__":
    p, _, info = build()
    print("W x H", round(SPEC.W, 1), round(SPEC.H, 1), "fab_max", round(SPEC.fab_max, 2))
    for lab, kw in (("default", {}), ("long", LONG)):
        pp, _, inf = build(**kw)
        d = cost_table(pp, lab)
        print(lab, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items() if k != "rows"},
              inf["caps"], "k", inf["k"])
        for r in d["rows"]:
            print("   ", r["part"], r["material"], "mat %.2f cut %.1fin $%.2f eng %.2f" % (r["mat"], r["cut_in"], r["cut"], r["eng_sqin"]))
    print("stroke", info["stroke"], "gap", info["gap"], "web", [round(min_web(q.shape), 2) for q in p])
    print(info["stability"])
