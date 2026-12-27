"""Niche-list kit (2026-12): rabbit show Best in Show wooden rosette, "BEST IN SHOW" / "SPRING 2027".

Concept: 09_Ideabook/image_queue/out/concept/rabbit-show-wood-rosette/main.png - a scalloped birch rosette, a raised
teal acrylic centre with the award arched over the top and the show / year arched under the bottom, a walnut
sitting-rabbit silhouette (generic, no breed) on the centre, and a walnut twin-tail ribbon hanging below.
MODEL_QUEUE row 116 (build_priority_70 row 34, cluster lead cosplay-masquerade-medallion).

Four laser parts, ONE Ponoko order (vendors {"*": "Ponoko"}):
  tails    walnut 3.2   twin-tail ribbon (two swallow-tailed tails joined behind the rosette), glued to its back
  rosette  birch 3      16-lobe scalloped rosette, 200 mm across the lobes
  centre   teal cast acrylic 3, 156 mm disc; award + event engraved on arcs (frosted, as engraved cast acrylic is)
  rabbit   walnut 3.2   sitting rabbit silhouette facing right; eye engraved (dark burn)
Bought: self-adhesive sawtooth hanger, 2 felt bumpers, wood-glue sachet, flat mailer (EXTRAS).

Lettering: award_plaque_common.py engine (Outfit SemiBold capitals, per-glyph bold to >= 2 mm strokes, glyphs
>= 1.7 mm apart), read-only. Top line: AP.arc_line. Bottom line: own smile arc (letter tops toward the centre,
spacing set on the cap line so gaps only grow toward the baseline).
Costs: costing.py Pololu-route rates as the Ponoko proxy; teal acrylic has no rate, so it is added at run time with
setdefault at the coloured cast acrylic 3 mm rate ($6 / sq ft, $0.15 / in), costing.py is not edited.
World / shape coordinates: mm, x across, y up, tail tips at y = 0; parts stand upright, front toward -Y.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as AP  # noqa: E402  (read-only: lettering engine + measuring)
import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "rabbit-show-wood-rosette"
AWARD, EVENT = "BEST IN SHOW", "SPRING 2027"
AWARDS = ["BEST IN SHOW", "RESERVE IN SHOW", "BEST OF BREED", "BEST OPPOSITE SEX", "BEST OF VARIETY",
          "BEST JUNIOR", "GRAND CHAMPION", "1ST PLACE", "2ND PLACE", "3RD PLACE"]
LONG = dict(award="BEST OPPOSITE SEX", event="COUNTY FAIR 2027")
PRICE = 69.0
EVENT_MAX = 16

# ------------------------------------------------------------------ materials (teal acrylic added at run time)
MB, MW = "birch_3", "walnut_3"
MT = "rsr_acrylic_teal_3"
TEAL_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (no teal in costing.py: nearest = coloured cast acrylic 3 mm, as "
             "acrylic_green_3 / acrylic_blue_3; Pololu-route cut rate as proxy)",
             "https://www.ponoko.com/laser-cutting/acrylic")
model.MATERIALS.setdefault(MT, dict(t=3.0, label="Cast acrylic, teal 3 mm (Ponoko stock colour, gloss)",
                                    render="teal_photo", laser=True))
costing.RATES.setdefault(MT, TEAL_RATE)
TB, TT, TW = model.MATERIALS[MB]["t"], model.MATERIALS[MT]["t"], model.MATERIALS[MW]["t"]

# ------------------------------------------------------------------ extras (ESTIMATES)
HW_COST = 0.55          # self-adhesive sawtooth hanger 0.15, 2 x 3 mm felt bumpers 0.10, wood-glue sachet 0.30
BOX = 2.20              # 240 x 320 flat kraft mailer + stiffener + printed placement card
EXTRAS = (round(HW_COST + BOX, 2), "self-adhesive sawtooth hanger, 2 felt bumpers, wood-glue sachet, 240 x 320 flat "
          "kraft mailer + stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FEE = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
FAB_MAX = 0.5 * PRICE - FEE - EXTRAS[0]          # largest laser $ / unit (batch 10) that keeps 50% at $69
PONOKO_MIN = 50.0

# ------------------------------------------------------------------ layout (mm)
H_TOTAL = 290.0
R_TIP = 100.0           # rosette lobe tips
N_LOBES = 16
LOBE_R = 18.0           # lobe radius; lobe centres at R_TIP - LOBE_R
CX, CY = 0.0, H_TOTAL - R_TIP          # rosette centre (190 mm up)
R_TEAL = 78.0           # 156 mm teal centre
EDGE = 3.0              # engraving to the teal edge
CLEAR = 3.0             # engraving to the rabbit
ARC_GAP = 5.0           # top line to bottom line (> 4 mm: each line bills as its own box)
CAP0, CMIN = 10.5, 9.0  # nominal cap; shrink-to-fit / budget floor (rule >= 6 mm, aim 10)
TRACK = AP.GAP          # 1.7 mm between glyphs


# ------------------------------------------------------------------ rosette (birch)
def rosette_shape():
    rc = R_TIP - LOBE_R
    lobes = [Point(CX + rc * math.cos(2 * math.pi * i / N_LOBES + math.pi / 2),
                   CY + rc * math.sin(2 * math.pi * i / N_LOBES + math.pi / 2)).buffer(LOBE_R, quad_segs=24)
             for i in range(N_LOBES)]
    g = unary_union(lobes + [Point(CX, CY).buffer(rc, quad_segs=64)])
    return g.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8).simplify(0.02)   # round the valleys a little


def teal_shape():
    return Point(CX, CY).buffer(R_TEAL, quad_segs=64)


# ------------------------------------------------------------------ rabbit (walnut), own drawing, generic
RABBIT_H = 100.0        # overall height, ears included
RABBIT_DX, RABBIT_DY = -2.0, 1.0      # rabbit bbox centre offset from the rosette centre


def rabbit_raw():
    """Sitting rabbit facing right, drawn in 'unit' mm (about 92 wide x 104 tall, feet at y = 0): big round rump
    with a tail tuft, long hind foot along the ground, front paw under the chest, round head with a muzzle, two
    upright ears leaning back a little (the far ear behind and to the left)."""
    E = G.ellipse
    rump = E(30, 33, 29, 30, 96)
    body = E(48, 38, 22, 24, 96, 0)
    chest = E(63, 28, 11, 24, 64, -10)
    neck = Polygon([(48, 56), (58, 66), (70, 58), (70, 40), (52, 40)])
    head = E(70, 62, 16.5, 13.5, 96, -12)
    muzzle = E(81, 58.5, 6.5, 6.0, 48)
    ear_f = E(66.5, 88, 6.4, 20.5, 64, 10)          # near ear
    ear_b = E(57.5, 85, 5.6, 18.0, 64, 22)          # far ear
    foot = G.rrect(52, 9.5, 4.7, 13, 0, res=10)     # hind foot along the ground
    paw = E(72, 5.5, 8.5, 5.5, 48)                   # front paw
    tail = E(2.5, 26, 6.5, 7.5, 48)
    g = unary_union([rump, body, chest, neck, head, muzzle, ear_f, ear_b, foot, paw, tail]).buffer(0)
    g = g.buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)      # fillet concave joins
    g = g.buffer(-1.2, quad_segs=8).buffer(1.2, quad_segs=8)      # soften convex points
    # small notch between hind foot and front paw (the concept's paw line)
    notch = Polygon([(63.4, -1), (66.6, -1), (65.6, 5.5), (64.4, 5.5)]).buffer(0.6)
    return g.difference(notch).buffer(0)


def rabbit_shape():
    g = rabbit_raw()
    minx, miny, maxx, maxy = g.bounds
    k = RABBIT_H / (maxy - miny)
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, CX + RABBIT_DX - (minx + maxx) / 2, CY + RABBIT_DY - (miny + maxy) / 2).simplify(0.03)


def rabbit_eye(r=None):
    """Engraved eye on the head (dark burn on walnut), 3.6 mm dot."""
    r = rabbit_shape() if r is None else r
    k = RABBIT_H / (rabbit_raw().bounds[3] - rabbit_raw().bounds[1])
    raw = rabbit_raw()
    minx, miny, maxx, maxy = raw.bounds
    # eye at unit (75.5, 64) mapped the same way as rabbit_shape()
    sx0 = CX + RABBIT_DX - (minx + maxx) / 2 * k
    sy0 = CY + RABBIT_DY - (miny + maxy) / 2 * k
    return Point(sx0 + 75.5 * k, sy0 + 64.0 * k).buffer(1.8, quad_segs=16)


# ------------------------------------------------------------------ tails (walnut twin-tail ribbon)
TAIL_TOP = 118.0        # hidden top edge (behind the rosette, which reaches down to y = 90)
NOTCH = 22.0            # swallow-tail notch depth


def tail(sign):
    """One tail: axis from (sign*20, TAIL_TOP) to (sign*37, 0), 44 mm wide at the top, 50 at the tip, with a
    swallow-tail notch; the tip edge is square to the axis."""
    x0, x1 = sign * 22.5, sign * 37.0
    ax = (x1 - x0, 0.0 - TAIL_TOP)
    L = math.hypot(*ax)
    ux, uy = ax[0] / L, ax[1] / L                    # down the tail
    nx, ny = -uy, ux                                 # across
    w0, w1 = 23.5, 26.0
    pts = [(x0 + nx * w0, TAIL_TOP + ny * w0), (x1 + nx * w1, 0.0 + ny * w1),
           (x1 - ux * NOTCH, 0.0 - uy * NOTCH),
           (x1 - nx * w1, 0.0 - ny * w1), (x0 - nx * w0, TAIL_TOP - ny * w0)]
    # extend the top a little upward so the union is clean, then clip to TAIL_TOP
    return Polygon(pts).buffer(0)


def tails_shape():
    g = unary_union([tail(-1), tail(1)])
    g = g.intersection(G.rect(400, H_TOTAL, -200, 0.0 - 30)).intersection(G.rect(400, TAIL_TOP + 30, -200, -30))
    lo = g.bounds[1]
    g = affinity.translate(g, 0.0, -lo)               # tips on y = 0
    g = g.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8)    # round the crotch between the tails
    g = g.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6).simplify(0.02)
    return affinity.translate(g, 0.0, -g.bounds[1])   # rounded tips back on y = 0


# ------------------------------------------------------------------ lettering on the teal centre
TEXT_CHARS = re.compile(r"^[A-Z0-9 .'\-]+$")
DENY = [  # breed-club / association / organisation / brand words -> NEEDS_REVIEW (generic show + year only)
    r"\bARBA\b", r"AMERICAN RABBIT", r"\bBRC\b", r"BRITISH RABBIT", r"RABBIT COUNCIL", r"\bCLUB\b", r"\bCLUBS\b",
    r"ASSOCIATION", r"\bASSOC\b", r"\bASSN\b", r"SOCIETY", r"FEDERATION", r"COUNCIL", r"BREEDERS",
    r"\bNATIONAL", r"CONVENTION", r"SPECIALTY", r"\bAKC\b", r"\bUKC\b", r"\b4 ?- ?H\b", r"\bFFA\b",
    r"\bINC\b", r"\bLLC\b", r"\bLTD\b", r"\bCO\b", r"COMPANY", r"\bTM\b",
    r"PURINA", r"OXBOW", r"KAYTEE", r"MANNA ?PRO", r"NUTRENA", r"BLUE SEAL", r"SUNBURST", r"SHOW ?RITE",
    r"STATE FAIR", r"UNIVERSITY", r"COLLEGE", r"SCHOOL"]


def check_text(award, event):
    a, e = AP.norm(award), AP.norm(event)
    if a not in AWARDS:
        raise ValueError(f"award '{a}' is not one of {', '.join(AWARDS)} -> NEEDS_REVIEW")
    if not e:
        raise ValueError("event line is required")
    if len(e) > EVENT_MAX or not TEXT_CHARS.match(e):
        raise ValueError(f"event '{e}' is over {EVENT_MAX} characters or has an unsupported character -> NEEDS_REVIEW")
    for pat in DENY:
        if re.search(pat, e) or re.search(pat, a):
            raise ValueError(f"'{e}' looks like a club, association or brand name ({pat}): a generic show / season "
                             f"+ year only -> NEEDS_REVIEW")
    return a, e


R_TXT = R_TEAL - EDGE          # outermost engraving radius


def top_arc(s, cap, mode):
    """Award over the top: glyph tops ~R_TXT, letters upright to the radius (AP.arc_line)."""
    r_base = R_TXT - cap * 1.03
    g = AP.arc_line(s, cap, mode, CX, CY, r_base, TRACK)
    return g, r_base


def bottom_arc(s, cap, mode):
    """Event under the bottom, reading left to right on a smile: baseline on radius R_TXT - 0.6, letter tops toward
    the centre. Angles are set on the cap line (inner radius) so the 1.7 mm spacing holds there and grows below."""
    r_out = R_TXT - 0.6
    r_in = r_out - cap
    pieces, w = AP.run(s, cap, mode, TRACK)
    out = []
    for ch, g, mid in pieces:
        th = (mid - w / 2) / r_in
        gg = affinity.translate(g, -mid, -r_out)
        gg = affinity.rotate(gg, math.degrees(th), origin=(0, 0))
        out.append(affinity.translate(gg, CX, CY))
    return unary_union(out), r_in


STEPS = AP.candidates(CAP0, CMIN, ("wide", "cond"))     # (10.5 wide), (10.5 cond), (10.25 cond) ... (9 cond)


def layout(award, event, start=0):
    """Both lines at the largest size from STEPS[start:] (10.5 mm wide, then condensed, shrinking to 9 mm) that
    stays EDGE inside the teal, CLEAR off the rabbit and ARC_GAP from the other line. Raises ValueError ->
    NEEDS_REVIEW."""
    rab = rabbit_shape()
    room = Point(CX, CY).buffer(R_TXT + 0.3, quad_segs=64)
    keep = rab.buffer(CLEAR, quad_segs=8)
    placed, caps = [], {}
    for key, s, fn in (("award", award, top_arc), ("event", event, bottom_arc)):
        done = None
        for c, mode in STEPS[start:]:
            g, _ = fn(s, c, mode)
            if room.contains(g) and not g.intersects(keep) and all(g.distance(p) >= ARC_GAP for p in placed):
                done = (g, (c, mode))
                break
        if done is None:
            raise ValueError(f"{key} '{s}' does not fit the teal centre at >= {CMIN} mm caps -> NEEDS_REVIEW")
        placed.append(done[0])
        caps[key] = done[1]
    return unary_union(placed), caps


# ------------------------------------------------------------------ parts
def _pose(y_back):
    return Pose((0.0, y_back, 0.0), (90, 0, 0))     # shape (x, y) -> world (x, z); thickness toward -Y


def parts_for(award=AWARD, event=EVENT, start=0):
    a, e = check_text(award, event)
    text, caps = layout(a, e, start)
    rab = rabbit_shape()
    ps = [
        Part("tails", MW, tails_shape(), poses=[_pose(0.0)],
             note="Walnut 3.2 twin-tail ribbon; its top ~30 mm hides behind the rosette (glued to the back)."),
        Part("rosette", MB, rosette_shape(), poses=[_pose(-TW)],
             note=f"Baltic birch 3 mm, {N_LOBES}-lobe scalloped rosette, {2 * R_TIP:.0f} mm across the lobes."),
        Part("centre", MT, teal_shape(), engrave=text, poses=[_pose(-TW - TB)], engrave_render="eng_frost",
             note=f"Teal cast acrylic 3 mm disc {2 * R_TEAL:.0f} mm; award + event engraved on arcs "
                  "(frosted, per order)."),
        Part("rabbit", MW, rab, engrave=rabbit_eye(), poses=[_pose(-TW - TB - TT)],
             note="Walnut 3.2 sitting-rabbit silhouette (generic, no breed); eye engraved."),
    ]
    return ps, caps


def cost_rows(parts):
    return AP.cost_rows(parts)


def fab(parts):
    return AP.fab(parts)


def unit_cost(parts, n=10, price=PRICE):
    v = fab(parts)
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return max(v * n, PONOKO_MIN) / n + EXTRAS[0] + fee, v


def min_stroke(g):
    return AP.min_stroke(g)


def min_gap(g):
    return AP.min_gap(g)


def min_web(shape):
    return AP.min_web(shape)


def build(award=AWARD, event=EVENT):
    """Personalised parts (personalize.py builder). Raises ValueError -> NEEDS_REVIEW: award not on the list,
    event too long / club, association or brand word, text does not fit at >= 9 mm caps, stroke / gap under
    2 / 1.5 mm, or fab over the 50%-margin budget at $69."""
    check_text(award, event)
    for start in range(len(STEPS)):          # a long order steps its text down until it is inside the budget
        ps, caps = parts_for(award, event, start)
        v = fab(ps)
        if v <= FAB_MAX + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE:.0f}) -> NEEDS_REVIEW")
    eng = ps[2].engrave
    ms, mg = min_stroke(eng), min_gap(eng)
    if ms < AP.MIN_STROKE - 1e-6 or mg < AP.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} mm / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    return ps, [], dict(caps=caps, fab=v, stroke=ms, gap=mg)


def cost_table(parts, label):
    rows = cost_rows(parts)
    c10, v = unit_cost(parts, 10)
    lo = next(p for p in range(20, 300) if (p - unit_cost(parts, 10, p)[0]) / p >= 0.5)
    return dict(label=label, fab=v, cut_in=sum(r["cut_in"] for r in rows), eng=sum(r["eng_sqin"] for r in rows),
                c10=c10, margin=(PRICE - c10) / PRICE * 100, lowest=lo, floor=v * 10 < PONOKO_MIN, rows=rows)


def components():
    """Render-only: the sawtooth hanger and two felt bumpers on the rosette back."""
    zt = H_TOTAL - 33.0          # rosette back face is at y = -TW; the hardware sits behind it (+Y, wall side)
    return [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                      [Pose((-20.0, -TW, zt))], note="included: self-adhesive sawtooth hanger"),
            Component("felt_bumpers", "cyl", (5.0, TW), "rubber",
                      [Pose((-70.0, 0.0, CY + 30.0), (90, 0, 0)), Pose((70.0, 0.0, CY + 30.0), (90, 0, 0))],
                      note="2 x 3 mm felt bumpers (upper back)")]


@product
def rabbit_show_wood_rosette():
    ps, comps, info = build()
    m = dict(stroke=info["stroke"], gap=info["gap"], web=min(min_web(p.shape) for p in ps))
    assert m["stroke"] >= AP.MIN_STROKE, f"stroke {m['stroke']:.2f} < 2"
    assert m["gap"] >= AP.MIN_GAP, f"gap {m['gap']:.2f} < 1.5"
    assert m["web"] >= AP.MIN_WEB, f"web {m['web']:.2f} < 2"
    d = cost_table(ps, "default")
    lp, _, linfo = build(**LONG)
    dl = cost_table(lp, "long")
    caps = info["caps"]
    rb = ps[3].shape.bounds
    prod = Product(
        SLUG, "Rabbit Show Wood Rosette", PRICE, "award",
        f"Rabbit show award rosette, {2 * R_TIP:.0f} x {H_TOTAL:.0f} mm ({2 * R_TIP / 25.4:.1f} x {H_TOTAL / 25.4:.1f} in): "
        f"a scalloped birch rosette, a raised teal acrylic centre engraved \"{AWARD}\" over the top and \"{EVENT}\" "
        f"under the bottom, a raised walnut sitting rabbit (generic) and a walnut twin-tail ribbon below. Wall "
        f"hanging (self-adhesive sawtooth) or leaning on a shelf.",
        ps, components=comps + components(), camera="front_3q", stand="wall", priority=1,
        hardware=["Self-adhesive sawtooth hanger (40 mm)",
                  "2 x 3 mm felt bumpers (upper back, keep it parallel to the wall)",
                  "Wood glue sachet (~3 ml)",
                  "Printed placement card (full size)"],
        assembly=[
            "Lay the rosette face down. Glue the walnut tails to its back with the joined top of the tails centred "
            "and the V between them pointing up at the centre; the tails show 90 mm below the lowest lobe. Weigh "
            "down for 30 minutes.",
            "Turn it over. Glue the teal centre on the rosette, centred (an even ~11 mm of birch in each valley), "
            "with a thin film of glue kept 5 mm in from its edge.",
            "Glue the walnut rabbit on the teal centre between the two lines of text, using the placement card.",
            "Stick the sawtooth hanger centred on the back, 25 mm below the top lobe, and the two felt bumpers "
            "on the upper back left and right. Indoor use only.",
        ],
        sample_text=f"{AWARD} / {EVENT}",
        personalization="Award line from the list (BEST IN SHOW, RESERVE IN SHOW, BEST OF BREED, BEST OPPOSITE "
                        "SEX, BEST OF VARIETY, BEST JUNIOR, GRAND CHAMPION, 1ST / 2ND / 3RD PLACE) arched over the top; "
                        f"show / season + year (max {EVENT_MAX} characters, e.g. SPRING 2027) arched under the "
                        "bottom. Club, association and brand names are not engraved: such orders go to review.",
    )
    prod._hw_cost = HW_COST
    prod.process_notes = (
        f"Niche list: rabbit shows (build_priority_70 row 34; cluster lead cosplay-masquerade-medallion). "
        f"Price ${PRICE:.0f} (hard).\n\n"
        f"Walnut 3.2 tails {ps[0].shape.bounds[2] - ps[0].shape.bounds[0]:.0f} x "
        f"{ps[0].shape.bounds[3] - ps[0].shape.bounds[1]:.0f} mm; birch 3 rosette {2 * R_TIP:.0f} mm, {N_LOBES} "
        f"lobes; teal cast acrylic 3 centre {2 * R_TEAL:.0f} mm; walnut 3.2 rabbit {rb[2] - rb[0]:.0f} x "
        f"{rb[3] - rb[1]:.0f} mm. Engraving Outfit SemiBold capitals (OFL) on arcs: award {caps['award']}, "
        f"event {caps['event']}; strokes {m['stroke']:.2f} mm, inner gap {m['gap']:.2f} mm, cut web "
        f"{m['web']:.2f} mm.\n\n"
        f"## Vendor\nEverything on ONE Ponoko order (vendors {{\"*\": \"Ponoko\"}}).\n\n"
        f"## Cost (costing.py Pololu-route rates as the Ponoko proxy, $50 order floor)\n\n"
        f"Default: fab ${d['fab']:.2f} (cut {d['cut_in']:.1f} in, engraving {d['eng']:.2f} sq in), batch 10 "
        f"${d['c10']:.2f}, margin **{d['margin']:.1f}%**; lowest price at 50%: ${d['lowest']}. Long "
        f"({' / '.join(LONG.values())}): fab ${dl['fab']:.2f}, engraving {dl['eng']:.2f} sq in, batch 10 "
        f"${dl['c10']:.2f}, {dl['margin']:.1f}%, lowest ${dl['lowest']}. build() refuses orders over "
        f"${FAB_MAX:.2f} fab. EXTRAS = {EXTRAS}. Estimates.\n\n"
        f"## Fulfilment / touch points\n"
        f"- personalize.py --csv writes the per-order centre DXF/SVG + packing slip (club / brand text goes to "
        f"NEEDS_REVIEW.csv). Andrew uploads the order folder to Ponoko.\n"
        f"- Ponoko: cuts the walnut tails + rabbit and the birch rosette, cuts + engraves the teal centre.\n"
        f"- Packer: glue sachet, hanger, bumpers, placement card, mailer (EXTRAS).\n"
        f"- Customer: glues 3 joints (about 1 hour with drying).\n")
    return prod


if __name__ == "__main__":
    print("FAB_MAX", round(FAB_MAX, 2), "fee", round(FEE, 2))
    for lab, kw in (("default", {}), ("long", LONG)):
        pp, _, inf = build(**kw)
        d = cost_table(pp, lab)
        print(lab, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items() if k != "rows"},
              inf["caps"], "stroke %.2f gap %.2f" % (inf["stroke"], inf["gap"]))
        for r in d["rows"]:
            print("   %-8s %-20s mat %.2f cut %.1fin $%.2f eng %.2f sqin" % (r["part"], r["material"], r["mat"],
                                                                         r["cut_in"], r["cut"], r["eng_sqin"]))
    print("webs", [(p.name, round(min_web(p.shape), 2)) for p in pp])
