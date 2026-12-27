"""Advanced flat-pack kit: poker chip tower trophy ("HIGH ROLLER INVITATIONAL — LAS VEGAS 2026").

Concept: 09_Ideabook/concepts/round3/13-poker-tower.png (round3/PROMPT.md concept 13).

Build (bottom to top, world Z up, -Y toward the viewer, mm, base centred on the origin):
  base        black acrylic floor plate / 4 walnut drum rings / walnut top plate, all "D"-shaped
              (round with a flat front). A birch 3 mm name band stands on the flat front; its
              6 tabs lock through slots in the floor and top plates (visible tab ends, as in the
              concept). 6 brass posts stand in the top plate around the chip stack.
  chip tower  2 walnut riser discs, then 4 acrylic "chips" (black / red / black / red) with
              walnut spacer discs between them and a walnut cap. Every chip has 8 edge spots
              engraved with frosted edge spots (each chip = 2 x 3 mm acrylic). A 6 mm brass rod through the centre aligns
              the stack; a 3 mm brass clocking pin off-centre keeps the spots in vertical columns.
  cards       royal flush of hearts (10 J Q K A), clear 3 mm acrylic, each card one piece with
              a straight neck/tab. The card body is fanned (rotated in its own plane) while
              the tab stays vertical, so it drops straight into a 2-layer walnut holder. The 5
              planes are staggered 5 mm in depth (A in front). Ranks / hearts are generic
              (no casino brand), engraved on the front face and optionally colour-filled red.
"""
import math

from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "poker-tower"

# ------------------------------------------------------------------ extra materials
# FIX 2026-10-29 (audit 1, kit 11): no 6 mm coloured acrylic. Every chip and the foot are two
# 3 mm layers of a Ponoko stock colour (red, black: 2 acrylic colours). Red has no render key of
# its own; it reuses "burgundy_photo" (deep red, matte in the render - the real sheet is gloss).
# The cards are clear 3 mm UV colour printed at Pololu (red pips/ranks), no paint fill.
model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (Ponoko stock colour)', render="black_metal", laser=True))
model.MATERIALS.setdefault("acrylic_clear_3_uv", dict(
    t=3.0, label='Cast acrylic, clear 3 mm, UV colour printed (Pololu)', render="acrylic_clear", laser=True))

BAND_MAT = "birch_3"
tW6, tM6 = T("walnut_6"), T(BAND_MAT)
tR6, tB6, tC3 = 2 * T("acrylic_red_3"), 2 * T("acrylic_black_3"), T("acrylic_clear_3_uv")


class PrintedProduct(Product):
    """Product whose UV-printed parts carry their print art in Part.photo (PHOTO_AREA layer in the
    production files). In the 3D model the art is shown as a thin coloured overlay on the printed
    face instead of the photo placeholder. Render-only: no production file, no cost."""

    def to_json(self):
        d = super().to_json()
        extra = []
        for p, pj in zip(self.parts, d["parts"]):
            if "uv" not in p.material or p.photo is None:
                continue
            pj["photo"] = None
            for colour, art in getattr(p, "uv_layers", [(getattr(p, "uv_render", "burgundy_photo"), p.photo)]):
                poses = []
                for q in p.poses:
                    off = _rot_xyz(q.rot, (0.0, 0.0, p.t))
                    poses.append({"loc": [q.loc[i] + off[i] for i in range(3)], "rot": list(q.rot)})
                extra.append({"name": f"{p.name}_print_{colour}", "material": p.material, "render": colour,
                              "t": 0.12, "shape": model.trimesh2d(art), "engrave": None, "engrave_face": "top",
                              "photo": None, "engrave_left": None, "engrave_render": None,
                              "engrave_right": None, "engrave_upper": None, "grooves": None, "poses": poses})
        d["parts"] += extra
        return d


CARD_RED = "#C8102E"


def write_print_art(part, hexc=CARD_RED):
    """UV print file <slug>__<part>__UV-PRINT-ART.svg, same origin as the part's cut file."""
    import os
    from export import _svg_path
    minx, miny, maxx, maxy = part.shape.bounds
    W, H = maxx - minx, maxy - miny
    art = affinity.translate(part.photo, -minx, -miny)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" '
           f'viewBox="0 0 {W:.3f} {H:.3f}">',
           f"<title>{SLUG} - {part.name} - UV colour print art (front face, not mirrored)</title>",
           "<!-- 1 unit = 1 mm, same origin as the cut file. Print the red fill on clear acrylic, no "
           "white underbase. The blue hairline is the cut outline, for registration only. -->",
           f'<path d="{_svg_path(art, H)}" fill="{hexc}" fill-rule="evenodd" stroke="none"/>',
           f'<path d="{_svg_path(affinity.translate(part.shape, -minx, -miny), H)}" fill="none" '
           f'stroke="#0000FF" stroke-width="0.05"/>', "</svg>"]
    d = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                     "06_Production_Files", SLUG))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{SLUG}__{part.name}__UV-PRINT-ART.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def _rot_xyz(rot, v):
    """Rotate vector v by a Blender XYZ euler (degrees)."""
    x, y, z = v
    rx, ry, rz = (math.radians(a) for a in rot)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    return x, y, z

# ------------------------------------------------------------------ key dimensions
R_DRUM = 80.0          # drum radius
Y_FLAT = -50.0         # flat front of the drum (world y)
PLATE_OFF = 6.0       # floor / top plates overhang the drum by this much
DRUM_LAYERS = 4
DRUM_HOLE = 40.0       # open centre of the drum rings
BAND_W = 122.0
BAND_TAB_W, BAND_TAB_X = 14.0, (-44.0, 0.0, 44.0)

CHIP_R = 55.0
SPACER_R = 49.5        # recessed walnut between the chips (sits inside the inlay spots)
RISER_R = 52.0
CAP_R = 53.0
SPOT_W, SPOT_D, N_SPOTS = 12.0, 4.5, 8
ROD_D, PIN_D = 6.0, 3.0
PIN_XY = (0.0, 34.0)
POST_R, POST_D, POST_H = 63.0, 6.0, 22.0
POST_ANGLES = (195, 225, 315, 345, 70, 110)

CARD_W, CARD_H, CARD_R = 60.0, 86.0, 4.5
NECK_W, NECK = 10.0, 14.0
HOLDER_LAYERS = 2
CARDS = ["10", "J", "Q", "K", "A"]
CARD_DX, CARD_DY, CARD_DA = 14.0, 5.0, 11.0   # pivot spacing (x), depth stagger, fan step (deg)

# z stack
Z_FLOOR = 0.0
Z_DRUM = Z_FLOOR + tB6
Z_TOP = Z_DRUM + DRUM_LAYERS * tW6
Z_STACK = Z_TOP + tW6                          # top surface of the base


def stack_layers():
    """(name, material, radius, z) bottom to top for the chip tower."""
    out, z = [], Z_STACK
    for i in range(2):
        out.append(("riser", "walnut_6", RISER_R, z)); z += tW6
    for k, mat in enumerate(["acrylic_black_3", "acrylic_red_3", "acrylic_black_3", "acrylic_red_3"]):
        nm = "chip_black" if "black" in mat else "chip_red"
        out.append((nm + "_lower", mat, CHIP_R, z)); z += T(mat)
        out.append((nm + "_upper", mat, CHIP_R, z)); z += T(mat)
        if k < 3:
            out.append(("spacer", "walnut_6", SPACER_R, z)); z += tW6
    out.append(("cap", "walnut_6", CAP_R, z)); z += tW6
    return out, z


LAYERS, Z_CAP_TOP = stack_layers()
Z_HOLDER_TOP = Z_CAP_TOP + HOLDER_LAYERS * tW6


# ------------------------------------------------------------------ base
def d_shape(r, y_flat):
    return G.circle(0, 0, r, 96).intersection(box(-300, y_flat, 300, 300))


DRUM = d_shape(R_DRUM, Y_FLAT)
PLATE = d_shape(R_DRUM + PLATE_OFF, Y_FLAT - PLATE_OFF)
Y_BAND_BACK = Y_FLAT
Y_BAND_FRONT = Y_FLAT - tM6


def band_slots():
    sw = tM6 + SLOT_CLEARANCE
    return unary_union([G.rect(BAND_TAB_W + SLOT_CLEARANCE, sw, x - (BAND_TAB_W + SLOT_CLEARANCE) / 2,
                               Y_FLAT - sw) for x in BAND_TAB_X])


def post_xy():
    return [(POST_R * math.cos(math.radians(a)), POST_R * math.sin(math.radians(a))) for a in POST_ANGLES]


def base_parts():
    rod = G.circle(0, 0, ROD_D / 2 + 0.05, 32)
    floor = PLATE.difference(band_slots())
    drum = DRUM.difference(G.circle(0, 0, DRUM_HOLE, 64))
    posts = unary_union([G.circle(x, y, POST_D / 2, 32) for x, y in post_xy()])
    top = PLATE.difference(unary_union([band_slots(), rod, posts]))
    # engraved ring on the top plate just outside the posts (frames the tower)
    ring_eng = G.ring(G.circle(0, 0, 70.0, 96), G.circle(0, 0, 69.2, 96)).intersection(
        box(-300, Y_FLAT + 4, 300, 300))
    parts = [
        Part("base_floor", "acrylic_black_3", floor,
             poses=[flat(0, 0, Z_FLOOR), flat(0, 0, Z_FLOOR + tB6 / 2)],
             note="Black acrylic foot: 2 identical 3 mm layers glued together; the name band's 3 lower "
                  "tabs go through both layers' slots."),
        Part("base_drum_ring", "walnut_6", drum,
             poses=[flat(0, 0, Z_DRUM + i * tW6) for i in range(DRUM_LAYERS)],
             note="4 identical rings, glued in a stack on the floor plate (flat fronts aligned)."),
        Part("base_top_plate", "walnut_6", top, engrave=ring_eng, poses=[flat(0, 0, Z_TOP)],
             note="Top plate: band slots, 6 post holes, centre rod hole."),
    ]
    # name band (birch 3): body between the plates + 3 tabs down + 3 tabs up
    body = G.rect(BAND_W, Z_TOP - Z_DRUM, 0, Z_DRUM)
    tabs = [G.rect(BAND_TAB_W, tB6, BAND_W / 2 + x - BAND_TAB_W / 2, Z_FLOOR) for x in BAND_TAB_X]
    tabs += [G.rect(BAND_TAB_W, tW6, BAND_W / 2 + x - BAND_TAB_W / 2, Z_TOP) for x in BAND_TAB_X]
    band = unary_union([body] + tabs)
    hb = Z_TOP - Z_DRUM
    # the full line is ~190 mm at a readable size, wider than the 122 mm band, so it is set in
    # two lines with the exact wording: HIGH ROLLER INVITATIONAL / — LAS VEGAS 2026
    l1 = G.text("HIGH ROLLER INVITATIONAL", "serif_book", 5.6, BAND_W / 2, Z_TOP - 4.6 - 5.6,
                "center", 0.4, BAND_W - 10)
    l2 = G.text("— LAS VEGAS 2026", "serif_book", 4.8, BAND_W / 2, Z_DRUM + 5.0,
                "center", 0.8, BAND_W - 10)
    txt = unary_union([l1, l2])
    rules = unary_union([G.line_rect(5, Z_DRUM + 2.4, BAND_W - 5, Z_DRUM + 2.4, 0.6),
                         G.line_rect(5, Z_TOP - 2.4, BAND_W - 5, Z_TOP - 2.4, 0.6)])
    parts.append(Part("name_band", BAND_MAT, band, engrave=unary_union([txt, rules]),
                      poses=[upright(-BAND_W / 2, Y_BAND_BACK, 0)],
                      note="Engraved name band. Tabs lock into the floor and top plates; glue its back "
                           "to the flat front of the drum rings."))
    return parts


# ------------------------------------------------------------------ chips
def spot_angles():
    return [270 + k * 360 / N_SPOTS for k in range(N_SPOTS)]


def spot_cutter(a, r):
    """Edge notch at angle a (deg) on a disc of radius r: SPOT_W wide, SPOT_D deep."""
    n = G.rect(SPOT_D + 5, SPOT_W, r - SPOT_D, -SPOT_W / 2)
    return affinity.rotate(n, a, origin=(0, 0))


def holes(pin=True, rod=True):
    h = []
    if rod:
        h.append(G.circle(0, 0, ROD_D / 2 + 0.05, 32))
    if pin:
        h.append(G.circle(*PIN_XY, PIN_D / 2 + 0.05, 24))
    return unary_union(h)


def chip_shape():
    return G.circle(0, 0, CHIP_R, 128).difference(holes())


def chip_spots():
    """Frosted edge spots engraved on the chip's top face (replaces the 32 maple inlays):
    8 rim blocks the size of the old notches, visible in the ring outside the recessed spacer,
    plus a fine inner ring like a casino chip's inlay border."""
    disc = G.circle(0, 0, CHIP_R - 0.8, 128)
    blocks = unary_union([spot_cutter(a, CHIP_R) for a in spot_angles()]).intersection(disc)
    return blocks


def chip_parts():
    parts = []
    groups = {}
    for name, mat, r, z in LAYERS:
        groups.setdefault(name, (mat, r, []))[2].append(z)
    chip = chip_shape()
    spots = chip_spots()
    for name, (mat, r, zs) in groups.items():
        if name.startswith("chip"):
            upper = name.endswith("_upper")
            parts.append(Part(name, mat, chip, engrave=spots if upper else None,
                              engrave_render="eng_frost" if upper else None,
                              poses=[flat(0, 0, z) for z in zs],
                              note=("Poker chip, top layer: 8 frosted edge spots engraved on the top face. "
                                    if upper else "Poker chip, bottom layer (plain). ")
                                   + "Glue the two layers of a chip together, rod and pin holes lined up."))
        elif name == "cap":
            parts.append(Part("cap", mat, G.circle(0, 0, r, 128).difference(holes(pin=False)),
                              poses=[flat(0, 0, z) for z in zs],
                              note="Walnut cap; the card holder is glued on top."))
        else:
            rim = None
            shape = G.circle(0, 0, r, 128).difference(holes())
            if name == "riser":
                cuts = unary_union([affinity.rotate(G.rect(6, 3.0, r - 2.5, -1.5), a, origin=(0, 0))
                                    for a in spot_angles()])
                shape = shape.difference(cuts)
            parts.append(Part(name, mat, shape, engrave=rim, poses=[flat(0, 0, z) for z in zs],
                              note="Walnut disc (glue to its neighbours)."))
    return parts


# ------------------------------------------------------------------ cards
def card_pivot(i):
    x = (i - 2) * CARD_DX
    y_back = 2 * CARD_DY + 2.0 - i * CARD_DY      # 10 at the back, A in front
    return x, y_back


def card_face(rank):
    """Engraving in the card-body frame (0..CARD_W, 0..CARD_H)."""
    corner_cap = 10.5 if rank != "10" else 9.5
    tx = 8.5
    idx = G.text(rank, "serif_bold", corner_cap, tx, CARD_H - 5.5 - corner_cap, "center",
                 -0.6 if rank == "10" else 0.0)
    pip = G.heart(tx, CARD_H - 5.5 - corner_cap - 6.5, 7.0)
    corner = unary_union([idx, pip])
    corner2 = affinity.rotate(corner, 180, origin=(CARD_W / 2, CARD_H / 2))
    big = G.heart(CARD_W / 2, CARD_H / 2, 26.0 if rank == "A" else 17.0)
    border = G.border_line(CARD_W, CARD_H, 2.2, 0.5, r=CARD_R - 2.2)
    return unary_union([corner, corner2, big, border])


def card_parts():
    parts = []
    h_base = HOLDER_LAYERS * tW6 + NECK          # pivot height above the cap top
    for i, rank in enumerate(CARDS):
        x, y_back = card_pivot(i)
        ang = (2 - i) * CARD_DA
        body = G.rrect(CARD_W, CARD_H, CARD_R, x - CARD_W / 2, h_base)
        eng = affinity.translate(card_face(rank), x - CARD_W / 2, h_base)
        body = affinity.rotate(body, ang, origin=(x, h_base))
        eng = affinity.rotate(eng, ang, origin=(x, h_base))
        neck = G.rrect(NECK_W, h_base + 8.0, 1.0, x - NECK_W / 2, 0)
        neck = neck.union(G.rect(NECK_W, 3, x - NECK_W / 2, 0))     # square bottom corners
        shape = unary_union([body, neck]).buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)
        minx, miny = shape.bounds[0], shape.bounds[1]
        shape = affinity.translate(shape, -minx, -miny)
        eng = affinity.translate(eng, -minx, -miny).intersection(shape.buffer(-0.4))
        parts.append(Part(f"card_{rank}", "acrylic_clear_3_uv", shape, photo=eng,
                          poses=[upright(minx, y_back, Z_CAP_TOP + miny)],
                          note=f"Card {rank} of hearts. UV colour print (Pololu) on the front face: the "
                               "PHOTO_AREA layer is the print art, solid card red (approx. Pantone 186 C / "
                               "#C8102E), no white underbase. Its neck drops into the holder slot."))
    return parts


def holder_parts():
    slots, stubs = [], []
    for i in range(len(CARDS)):
        x, y_back = card_pivot(i)
        yc = y_back - tC3 / 2
        sw, sd = NECK_W + SLOT_CLEARANCE, tC3 + SLOT_CLEARANCE
        slots.append(G.rect(sw, sd, x - sw / 2, yc - sd / 2))
        stubs.append(G.rrect(16.0, 10.0, 2.0, x - 8.0, yc - 5.0))
    shape = unary_union(stubs).buffer(1.0, quad_segs=6).buffer(-1.0, quad_segs=6).difference(unary_union(slots))
    return [Part("card_holder", "walnut_6", shape,
                 poses=[flat(0, 0, Z_CAP_TOP + k * tW6) for k in range(HOLDER_LAYERS)],
                 note="2 identical layers, glued to each other and to the cap (slots lined up).")]


# ------------------------------------------------------------------ hardware (3D)
def components():
    comps = [Component("brass_post", "cyl", (POST_D / 2, POST_H), "brass",
                       [Pose((x, y, Z_TOP)) for x, y in post_xy()]),
             Component("center_rod", "cyl", (ROD_D / 2, Z_CAP_TOP - Z_DRUM - 0.5), "brass",
                       [Pose((0, 0, Z_DRUM))]),
             Component("clocking_pin", "cyl", (PIN_D / 2, LAYERS[-1][3] - Z_STACK - 0.5), "brass",
                       [Pose((PIN_XY[0], PIN_XY[1], Z_STACK))])]
    return comps


@product
def poker_tower():
    parts = base_parts() + chip_parts() + holder_parts() + card_parts()
    for p in parts:
        if p.photo is not None:
            write_print_art(p)
    top = max(p.shape.bounds[3] - p.shape.bounds[1] + p.poses[0].loc[2] for p in parts if p.name.startswith("card"))
    W = 2 * (R_DRUM + PLATE_OFF)
    D = (R_DRUM + PLATE_OFF) - (Y_FLAT - PLATE_OFF)
    summary = (f"Poker chip tower trophy, about {W:.0f} mm wide x {D:.0f} mm deep x {top:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {top / 25.4:.1f} in). A D-shaped walnut drum base on a black "
               f"acrylic foot with a birch name band (HIGH ROLLER INVITATIONAL — LAS VEGAS 2026) and 6 brass "
               f"posts carries a {2 * CHIP_R:.0f} mm tower of 4 gloss acrylic poker chips (black / red / black / "
               f"red, each two 3 mm layers) with frosted engraved edge spots and recessed walnut spacers, "
               f"aligned on a brass rod. On top, a fanned royal flush of hearts in clear acrylic, UV printed "
               f"in red, stands in a slotted walnut holder.")
    return PrintedProduct(
        SLUG, "Poker Chip Tower Trophy (High Roller)", 129, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            f"1 x brass round rod 6 mm dia x {Z_CAP_TOP - Z_DRUM - 0.5:.0f} mm (centre alignment rod), cut to "
            "length by the metal supplier",
            f"1 x brass round rod 3 mm dia x {LAYERS[-1][3] - Z_STACK - 0.5:.0f} mm (spot clocking pin), cut to length",
            f"6 x brass round rod 6 mm dia x {POST_H:.0f} mm (decorative posts), cut to length",
            "Wood glue (Titebond II), 1 small bottle - base rings, walnut discs, holder",
            "Thin CA glue (5 g) - chip layers and acrylic-to-wood joints",
            "4 x clear self-adhesive bumper feet 10 mm (under the floor plate)",
        ],
        assembly=[
            "Peel the masking film from every acrylic part (chip layers, foot layers, cards).",
            "Chips: glue each chip's two layers together (engraved spots on top), rod and pin holes lined up: "
            "2 black chips and 2 red chips. Glue the two black foot layers together the same way, slots lined up.",
            "Base: lay the black foot down. Glue the 4 walnut drum rings on it in a stack, flat fronts "
            "lined up with the straight edge of the foot, leaving the slot row clear in front.",
            "Push the birch name band's 3 lower tabs into the floor slots (text facing out), and glue the band's "
            "back to the flat front of the drum.",
            "Glue the walnut top plate on the drum so the band's 3 upper tabs come up through its slots, flush "
            "with the top. Weight it flat for 30 minutes. Stick the 4 bumper feet under the floor plate.",
            "Push the 6 mm brass rod into the centre hole of the top plate until it touches the floor plate, and "
            "tap the 6 brass posts into their holes.",
            "Build the tower over the rod, gluing each layer to the one below with a few dots of glue: 2 walnut "
            "riser discs, black chip, walnut spacer, red chip, spacer, black chip, spacer, red chip. Drop the 3 mm "
            "clocking pin into the small off-centre hole after the first riser so all the spots line up in "
            "columns.",
            "Glue the walnut cap on top (the rod ends flush with it), then glue the 2 card-holder layers on the "
            "cap, slots lined up, the stepped edge running from back-left to front-right.",
            "Drop the cards into the holder slots from back to front: 10, J, Q, K, A (the ace sits in front), "
            "printed face toward you.",
        ],
        sample_text="HIGH ROLLER INVITATIONAL — LAS VEGAS 2026",
        personalization="Name band: event name and place / year, one line, up to ~42 characters. Optional: the "
                        "winner's name engraved on the back of the drum's top plate.",
        process_notes=(
            "FIX 2026-10-29 (audit 1, kit 11; old module in _replaced/kit_poker_tower_pre_fix.py): 6 mm red and "
            "black acrylic (not stocked) replaced by two 3 mm layers per chip and per foot; the 32 tiny maple "
            "spot inlays are gone - each chip's top layer carries 8 frosted engraved edge spots instead; the "
            "card ranks and hearts are UV colour printed in red (no Lacquer-Stik fill); the name band is birch "
            "3 mm instead of maple. Design, sizes and wording are otherwise unchanged (tower 6 mm per chip as "
            "before). 56 pieces -> 29.\n\n"
            "Vendor split: Ponoko cuts walnut 6.4 (drum rings, plates, risers, spacers, cap, card holder; Pololu "
            "has no walnut), red 3 mm and black 3 mm acrylic (chips and foot: 2 Ponoko stock colours, engraved "
            "spots on the red/black chip tops) and the birch 3 mm name band (Ponoko stocks birch, so the "
            "per-order band rides with the main order). Pololu cuts the 5 clear 3 mm cards and UV prints them "
            "(one fixed layout, $50 setup per print batch; Pololu is the UV printer). Two parcels plus the "
            "hardware bag; an all-Ponoko version is possible by engraving the card art frosted instead of "
            "printing it red.\n\n"
            "Price $129 kept (a guess at retail, not a quote). costing.py-method estimate (scratch cost_kit, "
            "batch of 10, unverified rates, Ponoko assumed at costing.py's walnut/acrylic rates): about $182 per "
            "kit incl. ~$15 hardware/box and the card fee (was ~$173 for the old build): no margin at $129. The "
            "walnut drum (4 rings, ~$39) and the cut length of the many discs dominate; get a real Ponoko + "
            "Pololu quote before pricing. CARDS: generic royal flush of hearts, no casino or brand marks; "
            "ranks in Palatino Bold. The card body is fanned in its own plane but each card's neck stays "
            "vertical, so all 5 drop straight into plain slots; the planes are staggered 5 mm deep (A in "
            "front). The card cut files mark the print area on the PHOTO_AREA layer; the print files are `poker-tower__card_<rank>__UV-PRINT-ART.svg` (red #C8102E, same origin as the cut files). RED "
            "ACRYLIC renders with the existing 'burgundy_photo' key (matte); the real sheet is glossy. The "
            "concept's round base band is replaced by a D-shaped base with a flat front band, because text "
            "cannot be engraved on a bent band without a living hinge cutting through it; the 122 mm band "
            "takes the exact wording in two lines (HIGH ROLLER INVITATIONAL / — LAS VEGAS 2026). "
            "NEEDS A TEST CUT: the card neck / holder slot fit in 3 mm cast acrylic (sheet thickness varies "
            "+/-0.3 mm) and the 2 x 3 mm foot in the band tab slots.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut + engrave walnut 6.4, red + black acrylic 3, birch 3 (name band); leave masking on acrylic | "
            "Ponoko |\n"
            "| Cut 5 clear 3 mm cards + UV print the red card art | Pololu |\n"
            "| Brass rods cut to length (6 mm x 2 lengths, 3 mm x 1), glues, bumper feet | "
            "Hardware supplier (cut-to-length metal service, e.g. Online Metals / McMaster-Carr), drop-shipped "
            "to the fabricator or packed in the kit box |\n"
            "| Personalisation: edit the band text, re-run `python run_kits.py poker-tower`, send the name_band "
            "SVG | Andrew (2 minutes per order) |\n"
            "| Pairing the Ponoko parcel, the Pololu cards and the hardware bag | Andrew, until cards are "
            "printed in stock batches and shipped to Ponoko (or the customer gets 2 parcels) |\n"
            "| All gluing and assembly | Customer |\n\n"
            "Still needs Andrew's hands: (1) the per-order band text edit - remove it with a web form that "
            "fills the text and runs the generator automatically; (2) combining parcels - the cards never "
            "change, so print 20-50 sets at a time and keep them with the kit boxes. No staining, sanding, "
            "painting or paint-fill by anyone."),
    )
