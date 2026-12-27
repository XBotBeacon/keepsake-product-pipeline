"""Advanced flat-pack kit: rodeo champion trophy - layered walnut bucking bronco and bareback rider
rearing above a large oval buckle-style plaque (gold mirror acrylic in a walnut rope frame).

REBUILD 2026-10-28 (audit 1, kit 33: scored 2/5, "flat cartoon bronco, stick-figure rider, plate text
illegible, Rockwell font"). The old module is in _replaced/kit_rodeo_trophy_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round5/31-rodeo.png (round5/PROMPT.md concept #31).

Art: the bronco + rider is traced line art (art/rodeo-trophy/bronco_rider.png, drawn by Codex from the
concept, traced with trace_art.py). The drawing is split by thin white gaps into 7 regions, which this
module turns into stacked layers (front faces -Y):

  L0 spine      walnut 3.2   whole silhouette + dark outline, oval back, foot + 2 tenons
  L1 light      birch 3      silhouette + 2.2 mm, joined to the plaque ring (one piece); the gaps and
                             muscle lines of the front layer show it as light lines, like the concept
  L1 gold       gold mirror  oval centre, sits in the birch ring's opening, text REVERSE-engraved on
                             its back face, so the dark walnut spine shows through the letters
  L2 front      walnut 3     horse (cut muscle lines, chaps area included), mane, tail, rider body
                             (vest area included), hat, and the rope-border frame ring that overlaps
                             the gold edge by 3 mm and so holds it (no tape, no glue on the mirror)
  L3 accents    birch 3      chaps (fringe edge) and vest on the rider; two buckle keepers at 3 and 9
  Base          walnut 6 top on a birch 3 foot, mortised; two slotted walnut cradle brackets

Coordinates: shapes in world X/Z (mm), posed with upright(0, y_back, 0); local y == world z.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product
from trace_art import art

# ------------------------------------------------------------------ text (round5/PROMPT.md #31)
TEXT_LINES = ["DESERT DUST RODEO —", "BAREBACK CHAMPION", "2026"]
FONT = "serif_bold"          # FONTS key (no Rockwell / Office fonts any more)

# ------------------------------------------------------------------ key dimensions (mm)
SHEET = (295.0, 508.0)       # Ponoko solid walnut largest part (stricter than Pololu 305 x 508)
tW6, tW3, tB3, tG3 = T("walnut_6"), T("walnut_3"), T("birch_3"), T("acrylic_gold_3")
SC = SLOT_CLEARANCE

# base stack (centred a little right, under the horse's centre of mass and kicked-out tail)
BASE_XC = 12.0
BASE_YC = -6.0
BASE_BOT = (282.0, 104.0, 12.0)   # w, d, chamfer (birch foot, the light stripe)
BASE_TOP = (270.0, 94.0, 10.0)    # walnut top
Z_MID = tB3
Z_TOP = tB3
H_B = tB3 + tW6                   # 9.4 top of base
TENON_D = tW6                     # tenons go through the walnut top and rest on the birch foot

# oval plaque
FOOT = 10.0
RX, RY = 110.0, 70.0              # spine oval (walnut outer edge)
OZ = H_B + FOOT + RY              # oval centre z
MID_R = (106.5, 66.5)             # birch ring outer (light edge)
FRAME_R = (102.5, 62.5)           # walnut frame ring outer
GOLD_R = (88.0, 50.0)             # gold mirror centre (in the birch ring opening)
GOLD_OPEN = (88.25, 50.25)        # birch opening: 0.25 mm clearance before kerf
OPEN_R = (85.0, 47.0)             # frame opening: 3 mm lip over the gold edge
ROPE_IN, ROPE_OUT = (88.0, 50.0), (99.0, 59.0)

# figure
FIG_W = 270.0                     # traced drawing width
FIG_DX = 22.0                     # figure shift right: front hooves land left of the oval top
FIG_BOT = OZ + 52.0               # z of the lowest hoof
LIGHT = 2.2                       # birch rim round the front layer
DARK = 3.0                        # walnut spine rim round the birch

# stack (y_back of each layer; thickness goes toward -y)
Y_L0 = tW3                        # 3.2 .. 0
Y_L1 = 0.0                        # 0 .. -3.0
Y_L2 = -tB3                       # -3.0 .. -6.2
Y_L3 = -tB3 - tW3                 # -6.2 .. -9.2
Y_STACK = (Y_L2 - tW3, Y_L0)      # plaque stack at the brackets (keepers are higher up)

SPINE_TENON_X = (25.0, 45.0)
BRACKET_X = 60.0


def ell(rx, ry, cz=None, res=128):
    return G.ellipse(0, OZ if cz is None else cz, rx, ry, res=res)


def ell_point(rx, ry, a):
    return rx * math.cos(a), OZ + ry * math.sin(a)


def chamfer_rect(w, d, c, cx=0.0, cy=0.0):
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    return Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1),
                    (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])


def clean(g, min_area=12.0, hole=3.0, single=False):
    """Drop slivers and uncuttable holes; keep webs >= 2 mm by an opening of 1 mm radius."""
    g = g.buffer(-1.05, quad_segs=6).buffer(1.05, quad_segs=6)
    g = G.drop_small_holes(g, hole)
    # fill holes that sit closer than a 2 mm web to the outline (e.g. the hoof crescents)
    g = unary_union([Polygon(p.exterior, [r for r in p.interiors
                                          if Polygon(r).distance(LineString(p.exterior.coords)) >= 2.1])
                     for p in G.polys(g)])
    ps = [p for p in G.polys(g.buffer(-0.05, quad_segs=4)) if p.area >= min_area]
    if single:
        ps = [max(ps, key=lambda p: p.area)]
    g = unary_union(ps).buffer(0.05, quad_segs=4)
    g = g.simplify(0.03, preserve_topology=True).buffer(0)
    return G.drop_small_holes(unary_union([p for p in G.polys(g) if p.area >= min_area]), hole)


def crr(w, h, r, cx, cy):
    """Rounded rectangle centred on (cx, cy)."""
    return G.rrect(w, h, r, cx - w / 2, cy - h / 2)


def solid(p):
    return Polygon(p.exterior)


# ------------------------------------------------------------------ traced figure
def figure_regions():
    """The 7 traced regions, posed in world x/z. Regions are told apart by where they sit in the
    drawing (horse = largest, tail = rightmost, mane = leftmost, hat = highest, vest = inside the
    rider body, chaps = the last one)."""
    g = art("rodeo-trophy/bronco_rider", width=FIG_W)
    g = affinity.translate(g, FIG_DX, FIG_BOT - g.bounds[1])
    ps = sorted(G.polys(g), key=lambda p: -p.area)
    assert len(ps) == 7, f"expected 7 traced regions, got {len(ps)}"
    horse, rest = ps[0], ps[1:]
    tail = max(rest, key=lambda p: p.centroid.x)
    mane = min(rest, key=lambda p: p.centroid.x)
    hat = max(rest, key=lambda p: p.centroid.y)
    others = [p for p in rest if p not in (tail, mane, hat)]
    vest = min(others, key=lambda p: p.area)
    others.remove(vest)
    rider = next(p for p in others if solid(p).contains(vest.representative_point()))
    chaps = next(p for p in others if p is not rider)
    return dict(all=g, horse=horse, tail=tail, mane=mane, hat=hat, rider=rider, chaps=chaps, vest=vest)


def silhouette(fig, r=1.7):
    """Closed outline of the whole figure (gaps and muscle lines filled)."""
    g = fig["all"].buffer(r, quad_segs=8).buffer(-r, quad_segs=8)
    return unary_union([solid(p) for p in G.polys(g)])


# ------------------------------------------------------------------ rope border
def rope_border(r_in, r_out, pitch=5.5, lay=3.0, w=1.0):
    """Engraved twisted-rope band between two concentric ellipses."""
    rxm, rym = (r_in[0] + r_out[0]) / 2, (r_in[1] + r_out[1]) / 2
    band = (r_out[0] - r_in[0]) / 2
    N = 2000
    pts = [ell_point(rxm, rym, 2 * math.pi * i / N) for i in range(N + 1)]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]
    n = int(L // pitch)
    strokes = []
    j = 0
    for k in range(n):
        s = L * k / n
        while cum[j + 1] < s:
            j += 1
        (x0, z0), (x1, z1) = pts[j], pts[j + 1]
        tx, tz = x1 - x0, z1 - z0
        d = math.hypot(tx, tz)
        tx, tz = tx / d, tz / d
        nx, nz = tz, -tx
        h = band * 0.9
        a = (x0 - nx * h - tx * lay, z0 - nz * h - tz * lay)
        m = (x0 + tx * 0.6, z0 + tz * 0.6)
        b = (x0 + nx * h + tx * lay, z0 + nz * h + tz * lay)
        strokes.append(LineString([a, m, b]).buffer(w / 2, quad_segs=4))
    clip = G.ring(ell(*r_out), ell(*r_in))
    return unary_union(strokes).intersection(clip)


# ------------------------------------------------------------------ parts
KEEPER_X = (FRAME_R[0] + OPEN_R[0]) / 2     # buckle keepers sit on the frame ring at 3 and 9 o'clock


def plaque_and_figure_parts():
    fig = figure_regions()
    sil = silhouette(fig)
    oval = ell(RX, RY)
    pose = lambda y: [upright(0, y, 0)]

    # L0 spine: dark outline + oval + foot + tenons
    foot = box(-50, H_B, 50, OZ - RY + 14)
    tenons = unary_union([box(s * SPINE_TENON_X[0], H_B - TENON_D, s * SPINE_TENON_X[1], H_B + 1)
                          for s in (-1, 1)])
    body = unary_union([oval, sil.buffer(LIGHT + DARK, quad_segs=8), foot])
    body = body.buffer(4.0, quad_segs=8).buffer(-4.0, quad_segs=8).intersection(box(-400, H_B, 400, 900))
    spine = clean(unary_union([body, tenons]), 50, 60)

    # L1 birch: figure light layer + plaque ring, one piece
    light = unary_union([sil.buffer(LIGHT, quad_segs=8), ell(*MID_R)])
    light = light.buffer(2.5, quad_segs=8).buffer(-2.5, quad_segs=8).difference(ell(*GOLD_OPEN))
    light = clean(light, 50, 60)

    # L1 gold centre with reverse-engraved text
    gold = ell(*GOLD_R)
    lines = [dict(t=TEXT_LINES[0], font=FONT, cap=11.0, max_w=136, gap=6.5),
             dict(t=TEXT_LINES[1], font=FONT, cap=11.5, max_w=142, gap=6.5),
             dict(t=TEXT_LINES[2], font=FONT, cap=14.0, max_w=142)]
    txt, _ = G.text_lines(lines, 0, 0)
    txt = G.fit_block_center(txt, 0, OZ - 0.5)
    gold_eng = unary_union([txt, G.ring(ell(OPEN_R[0] - 4.0, OPEN_R[1] - 4.0),
                                        ell(OPEN_R[0] - 5.6, OPEN_R[1] - 5.6))])

    # L2 walnut front pieces
    frame_outer = ell(*FRAME_R)
    chaps_fill = fig["chaps"].buffer(3.4, quad_segs=8).intersection(sil).difference(
        fig["rider"].buffer(2.6, quad_segs=8))
    horse = unary_union([fig["horse"], chaps_fill])
    rider_body = unary_union([solid(fig["rider"]), fig["vest"].buffer(0.5)])
    front = {}
    for k, g in (("horse", horse), ("mane", fig["mane"]), ("tail", fig["tail"]),
                 ("rider", rider_body), ("hat", fig["hat"])):
        g = g.difference(frame_outer.buffer(1.0))
        front[k] = clean(g, 20, 3.0, single=True)
    frame = G.ring(frame_outer, ell(*OPEN_R))
    rope = rope_border(ROPE_IN, ROPE_OUT)
    keeper_clear = unary_union([crr(16, 30, 4, s * KEEPER_X, OZ).buffer(1.5) for s in (-1, 1)])
    frame_eng = unary_union([rope.difference(keeper_clear),
                             G.ring(ell(ROPE_OUT[0] + 0.6, ROPE_OUT[1] + 0.6), ell(*ROPE_OUT)),
                             G.ring(ell(*ROPE_IN), ell(ROPE_IN[0] - 0.6, ROPE_IN[1] - 0.6))]
                            ).intersection(frame.buffer(-0.6))

    # L3 birch accents
    chaps = clean(fig["chaps"].buffer(-0.4, quad_segs=6), 20, 3.0)
    vest = clean(fig["vest"].buffer(-0.3, quad_segs=6), 20, 3.0)
    keeper = unary_union([crr(16, 30, 4, s * KEEPER_X, OZ) for s in (-1, 1)])
    keeper = keeper.difference(unary_union([crr(5, 16, 2.5, s * KEEPER_X, OZ) for s in (-1, 1)]))

    parts = [
        Part("spine", "walnut_3", spine, poses=pose(Y_L0),
             note="L0 back piece: oval plaque back + dark outline of horse and rider + foot with "
                  "two tenons. Solid walnut 3.2 (Ponoko); the glued birch and front layers make the figure a 9.4 mm laminate."),
        Part("light_layer", "birch_3", light, poses=pose(Y_L1),
             note="L1 birch: the whole figure 2.2 mm proud of the front layer + the light ring round the "
                  "plaque, one piece. Glue to the front of the spine, outlines aligned."),
        Part("gold_center", "acrylic_gold_3", gold, engrave=gold_eng, engrave_face="bottom",
             poses=pose(Y_L1),
             note="Gold mirror centre. Text REVERSE-engraved on the back face (file is mirrored): the "
                  "engraving removes the mirror backing, so the letters show the dark walnut spine "
                  "through the clear gold acrylic. Drops into the birch ring opening; the frame ring "
                  "holds it. Peel the front film after assembly."),
        Part("frame_ring", "walnut_3", frame, engrave=frame_eng, poses=pose(Y_L2),
             note="L2 rope-border ring, engraved face forward. Glue on the birch ring only; its 3 mm lip "
                  "traps the gold centre."),
        Part("horse_front", "walnut_3", front["horse"], poses=pose(Y_L2),
             note="L2 horse (cut muscle lines show the birch below). Includes the area under the chaps."),
        Part("mane", "walnut_3", front["mane"], poses=pose(Y_L2), note="L2 mane locks."),
        Part("tail", "walnut_3", front["tail"], poses=pose(Y_L2), note="L2 flying tail."),
        Part("rider_body", "walnut_3", front["rider"], poses=pose(Y_L2),
             note="L2 rider: head, torso, raised arm and rigging hand."),
        Part("hat", "walnut_3", front["hat"], poses=pose(Y_L2), note="L2 cowboy hat."),
        Part("chaps", "birch_3", chaps, poses=pose(Y_L3),
             note="L3 light chaps with fringe, glued on the horse front piece."),
        Part("vest", "birch_3", vest, poses=pose(Y_L3), note="L3 light vest, glued on the rider body."),
        Part("buckle_keeper", "birch_3", keeper, poses=pose(Y_L3),
             note="L3 two buckle keepers (one file holds both) on the frame ring at 3 and 9 o'clock."),
    ]
    stack = [spine, light, ell(*FRAME_R)]
    return parts, dict(spine=spine, light=light, stack=stack)


def base_parts(stack_geoms):
    """Three-layer chamfered base + two slotted cradle brackets."""
    band = unary_union(stack_geoms).intersection(box(BRACKET_X, 0, BRACKET_X + tW6, 900))
    notch_z = band.bounds[1] - 0.3
    y0, y1 = Y_STACK[0] - SC / 2, Y_STACK[1] + SC / 2
    u0, u1 = -26.0, 24.0
    top_z = notch_z + 24.0
    v_base = Z_MID
    bracket = unary_union([
        G.rrect(u1 - u0, top_z - H_B, 4.0, u0, H_B - v_base),
        G.rect(u1 - u0 - 16, 6, u0 + 8, H_B - v_base - 0.01),
    ])
    fr_ten = (-22.0, -12.0)
    bk_ten = (12.0, 21.0)
    bracket = unary_union([bracket, box(fr_ten[0], 0, fr_ten[1], H_B - v_base + 1),
                           box(bk_ten[0], 0, bk_ten[1], H_B - v_base + 1)])
    bracket = bracket.difference(box(y0, notch_z - v_base, y1, 900))
    br_eng = unary_union([G.circle((u0 + y0) / 2, top_z - v_base - 7, 1.6, 16),
                          G.circle((u1 + y1) / 2, top_z - v_base - 7, 1.6, 16)])

    bot = chamfer_rect(BASE_BOT[0], BASE_BOT[1], BASE_BOT[2], BASE_XC, BASE_YC)
    top = chamfer_rect(BASE_TOP[0], BASE_TOP[1], BASE_TOP[2], BASE_XC, BASE_YC)
    morts = []
    for s in (-1, 1):
        xa, xb = sorted((s * SPINE_TENON_X[0], s * SPINE_TENON_X[1]))
        morts.append(box(xa - SC / 2, 0 - SC / 2, xb + SC / 2, Y_L0 + SC / 2))
        bx0 = BRACKET_X if s > 0 else -BRACKET_X - tW6
        for a, b in (fr_ten, bk_ten):
            morts.append(box(bx0 - SC / 2, a - SC / 2, bx0 + tW6 + SC / 2, b + SC / 2))
    morts = unary_union(morts)
    parts = [
        Part("base_foot", "birch_3", bot, poses=[flat(0, 0, 0)],
             note="Birch foot (solid): the light stripe under the base; the tenons bottom out on it."),
        Part("base_top", "walnut_6", top.difference(morts), poses=[flat(0, 0, Z_TOP)],
             note="Walnut top, mortised. Glue centred on the birch foot (an even light edge shows)."),
        Part("cradle_bracket", "walnut_6", bracket, engrave=br_eng,
             poses=[Pose((BRACKET_X, 0, v_base), (90, 0, 90)),
                    Pose((-BRACKET_X - tW6, 0, v_base), (90, 0, 90))],
             note="Two per kit. The notch straddles the plaque stack; the two tenons go in the base."),
    ]
    return parts, dict(notch_z=notch_z, top_z=top_z)


def check_sheet(parts):
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        w, h = sorted((x1 - x0, y1 - y0))
        assert w <= SHEET[0] and h <= SHEET[1], f"{p.name} {w:.0f} x {h:.0f} mm exceeds the sheet"


class _RodeoProduct(Product):
    """The gold centre is engraved on its BACK face (production files mirror it, see export.py), but
    the letters are seen THROUGH the clear gold acrylic as dark walnut. The renderer can't look
    through the opaque mirror material, so for the 3D model only, the engraving is drawn on the front
    face in the dark-walnut finish. Cut files are unaffected."""

    def to_json(self):
        d = super().to_json()
        for p in d["parts"]:
            if p["name"] == "gold_center":
                p["engrave_face"] = "top"
                p["engrave_render"] = "eng_dark"
        return d


FULFILMENT = (
    "\n\n## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave walnut 6.4 / 3.2, birch 3 and gold mirror 3 mm; pack flat with the printed assembly "
    "sheet / QR | Fabricator (Ponoko, one order) | Everything comes off the laser finished: no sanding, "
    "staining, painting or gluing by us. Only the gold centre carries the custom text, so one small "
    "file changes per order |\n"
    "| Wood glue (small bottle), 4 felt pads | Hardware supplier (Amazon / Uline catalog items) or "
    "fabricator stock | No metal hardware, no tape: the frame ring traps the gold centre |\n"
    "| Gluing the layers and fitting the brackets (about 45 min + drying) | Customer | Video via QR |\n"
    "| Optional finish: one coat of Danish oil or paste wax on the wood (not on the acrylic) | Customer "
    "(optional) | Recipe on the assembly sheet |\n"
    "| Order intake: event name / title / year, re-run the generator, send the gold-centre file | Andrew | "
    "Remove with a web form that runs run_kits.py and emails the files to the fabricator |\n"
    "| Packing glue + felt pads with the boards | Andrew (only if Ponoko will not include them) | Or "
    "ship the consumables bag from Amazon directly |\n"
)

PRICE = 289
PRICE_NOTE = (
    "PRICE (cost pass 2026-10-28): $289, up from $139. The retail price is a guess; get a real Ponoko "
    "quote before pricing. costing.py (unverified $0.15-0.25 per inch of cut + $1 per sq in of "
    "engraving, Ponoko assumed equal to Pololu) put the OLD design at $151 of fabrication (-16% margin "
    "at $139). Material cuts made first: spine 6.4 -> 3.2 walnut (the glued layers make a 9.4 mm "
    "laminate), smoother spine and birch outlines (less cut length), a 2-layer base (walnut top on a "
    "birch foot instead of 3 layers), a lighter rope engraving. The rebuild is now about $129 of cutting "
    "and engraving (cut length ~$80 of it: the traced figure is 4 layers deep) + $5.50 glue/felt/box + "
    "card fee: $289 gives 50%; at $139 the margin is about 0%. Cheaper routes for Andrew: a real "
    "Ponoko time-based quote (likely below the per-inch proxy), or a 'lite' version without the "
    "front walnut layer (about -$26 of cutting).")


@product
def rodeo_trophy():
    pparts, g = plaque_and_figure_parts()
    bparts, d = base_parts(g["stack"])
    parts = pparts + bparts
    check_sheet(parts)
    H = g["spine"].bounds[3]
    sx0, sz0, sx1, _ = g["spine"].bounds
    W = max(sx1, BASE_XC + BASE_BOT[0] / 2) - min(sx0, BASE_XC - BASE_BOT[0] / 2)
    D = BASE_BOT[1]
    summary = (f"Rodeo champion trophy, {H:.0f} mm tall x {W:.0f} mm wide x {D:.0f} mm deep "
               f"({H / 25.4:.1f} x {W / 25.4:.1f} x {D / 25.4:.1f} in). A bucking bronco with a flying mane "
               f"and tail and a bareback rider in chaps, built up in four layers of walnut and light birch, "
               f"rears above a {2 * RX:.0f} x {2 * RY:.0f} mm buckle-style oval: a walnut rope-border frame "
               f"round a gold mirror centre with dark lettering \"DESERT DUST RODEO — BAREBACK CHAMPION "
               f"2026\", on a walnut base over a light birch foot with two slotted cradle brackets.")
    process = (
        f"{PRICE_NOTE}\n\n"
        "REBUILD 2026-10-28 (audit 1 #33 scored 2/5). The bronco and rider are traced line art "
        "(art/rodeo-trophy/bronco_rider.png, a Codex drawing made from the concept, traced with "
        "trace_art.py): head tucked, front legs folded, hind legs kicked high, flame-lock mane and tail, "
        "rider leaning back with the free arm up, hat, vest and fringed chaps. The drawing's 7 regions "
        "become 4 layers: walnut spine with a dark outline, a birch light layer that shows as a light "
        "rim and as light lines through the cut muscle lines and the gaps between pieces, the walnut "
        "front pieces, and birch chaps and vest on top: the dark/light/dark layering of the concept.\n\n"
        "Plate: the gold mirror centre is REVERSE-engraved (back face, mirrored in the file). The laser "
        "removes the mirror backing, so the letters become clear windows onto the dark walnut spine: "
        "dark letters on bright gold, as in the concept, with no colour fill. The walnut frame ring "
        "overlaps the gold by 3 mm and traps it, so no tape or glue touches the mirror. The 3D model draws "
        "the letters on the front face in dark walnut because the renderer can't see through the "
        "mirror. Font: geom FONTS 'serif_bold' (Rockwell removed); the open-licence FONTS swap fixes it "
        "with the rest of the range.\n\n"
        "Vendor split: everything goes to Ponoko in one order: solid walnut 6.4 (spine, base top/bottom, "
        "brackets) and 3.2 (front pieces, frame ring), birch ply 3 (light layer, chaps, vest, keepers, "
        "base middle; Ponoko stocks birch) and gold mirror acrylic 3 mm (one acrylic colour). Pololu "
        "has no walnut and no gold mirror, so splitting would only add a second order minimum and a "
        "second shipment to pair. Largest part: the spine "
        f"{sx1 - sx0:.0f} x {H - sz0:.0f} mm, inside Ponoko's 295 x 508 mm walnut limit "
        "(checked in code).\n\n"
        "Swapping the event: draw another figure (bull rider, barrel racer) the same way, split into "
        "regions, trace it and point figure_regions() at it; the front hooves must reach the oval top.\n\n"
        "Local niche: Las Vegas hosts the National Finals Rodeo every December plus Cowboy Christmas: "
        "event organisers, buckle sponsors and amateur associations looking for trophies that are not "
        "another belt buckle.\n\n"
        "Needs one test cut: the front legs carry the figure (6.4 walnut, stiffened by the glued birch "
        "and front layers), the fringe and mane tips (>= 2 mm webs), and the gold centre fit in the "
        "birch opening (0.25 mm clearance before kerf)."
        + FULFILMENT)
    return _RodeoProduct(
        "rodeo-trophy", "Rodeo Champion Trophy (Bucking Bronco)", PRICE, "award", summary, parts,
        components=[], camera="front_3q", priority=1,
        hardware=[
            "Wood glue (Titebond II), about 15 ml, for the wood layers",
            "4 x 10 mm self-adhesive felt bumpers under the base (optional)",
        ],
        assembly=[
            "Peel the masking film from the wood parts (leave the film on the FRONT of the gold centre "
            "until the end). Lay all parts out using the proof sheet.",
            "Base: glue the walnut top centred on the birch foot (an even light edge shows all round, "
            "chamfers parallel). Dry 30 min.",
            "Lay the walnut spine face up. Glue the birch light layer on it: the birch ring centres on the "
            "oval and the birch figure shows an even dark walnut outline all round. Weight it flat 30 min.",
            "Peel the BACK film of the gold centre and drop it, reading side up, into the opening of the "
            "birch ring (no glue on the gold).",
            "Glue the walnut rope-frame ring on the birch ring (glue only on the birch, not on the gold): "
            "its lip holds the gold centre.",
            "Glue the walnut front pieces on the birch figure, each with an even light rim: horse, mane, "
            "tail, rider body, hat. The cut muscle lines show light birch.",
            "Glue the birch chaps on the horse front piece (over the area left for them) and the birch "
            "vest on the rider's torso. Glue the two birch buckle keepers on the frame ring at 3 and 9 "
            "o'clock.",
            "Stand the trophy: push the spine's two foot tenons into the two centre mortises of the base.",
            "Slide a cradle bracket down over the bottom of the plaque on each side (the notch fits the "
            "whole plaque thickness) and press its two tenons into the base. Add a drop of glue for a "
            "permanent trophy, or leave dry so it can be packed flat again.",
            "Peel the front film off the gold centre. Optional: stick four felt bumpers under the base.",
        ],
        sample_text=" / ".join(TEXT_LINES),
        personalization="Gold centre: event name, title and year (3 short lines). The figure can be "
                        "redrawn per event (bareback, bull riding, barrel racing).",
        process_notes=process,
    )
