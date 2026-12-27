"""Niche kit (2026-12, perfume collectors): three-tier perfume display stand, engraved name front.

Concept: 09_Ideabook/image_queue/out/concept/perfume-tier-stand/main.png - a stepped three-tier riser with
walnut sides and walnut treads, light birch fronts (risers) joined to the sides with visible finger tabs,
"ISABELLA" engraved in big bold dark caps on the bottom front, 4 bottles on the bottom tread and 3 on the top.

Distinct from teacher-bookshelf (book/apple shelf), golf-ball-display and headphone-stand: no existing kit is
a stepped riser for bottles.

Parts (8 pieces, 3 mm stock only):
  side x2       stepped profile 180 deep x 150 tall; open finger notches on every step face (riser tabs)
                and on every step top (tread tabs).
  tread x3      treads 294 x 63 (top 294 x 60) + 2 end tabs that sit flush in the side notches.
  riser x3      birch fronts 294 wide + end tabs; the bottom one carries the engraved name.

Rigidity: every riser is a 294 mm long, 42-57 mm deep web glued along its full length to the tread above
(and, for the upper two, standing on the tread below), and every riser and tread end is a glued finger
joint in both sides. The risers and treads form a folded-plate "stair" between two 3.2 mm walnut sides,
so it cannot rack sideways (the risers are shear webs), cannot rack front-to-back (the sides are the webs)
and the treads never span unsupported: each tread is carried on its front edge by its riser (and the lower
two on the back by the riser above), so a 300 g bottle bends a 60 mm cantilever, not a 294 mm span.
Load check (3.2 mm walnut ply, E ~ 8 GPa): riser as a beam under 2 kg over 294 mm deflects ~0.04 mm;
tread back edge under a 300 g bottle ~0.02 mm. 2 kg of bottles is far below the limit; glue is what holds
the joints together, the tabs locate and add glue area.

World: X right, -Y toward the viewer, Z up, mm, centred on x = 0, front at y = -D/2.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "perfume-tier-stand"
NAME = "ISABELLA"
MAT_SIDE, MAT_TREAD, MAT_RISER = "walnut_3", "walnut_3", "birch_3"
PRICE = 119.0

W, D = 300.0, 180.0                 # outer width, depth
Z_TOP = (50.0, 100.0, 150.0)        # tread top heights (bottom, middle, top)
STEP = 60.0                         # tread pitch (front-to-front)
SC = SLOT_CLEARANCE
NAME_CAP = 22.0
FONT = "clean_bold"                 # Outfit SemiBold (OFL), geometric bold sans like the concept
BOLD = 0.6                          # faux-bold offset (mm) for the heavy concept lettering
HW_COST, BOX_COST = 0.60, 2.40      # ESTIMATES: glue sachet + 4 felt dots; flat kit box + card


def dims():
    tS, tT, tR = T(MAT_SIDE), T(MAT_TREAD), T(MAT_RISER)
    F = [-D / 2 + k * STEP for k in range(3)]           # riser front faces
    zb = [0.0, Z_TOP[0], Z_TOP[1]]                      # riser bottoms (on the floor / on the tread below)
    depth = [STEP + tR, STEP + tR, D / 2 - F[2]]         # tread depths (lower two run under the next riser)
    return tS, tT, tR, F, zb, depth


def riser_tab(h):
    """(z0, z1) of the single end tab on a riser of height h (middle ~40 %)."""
    L = max(12.0, round(h * 0.4))
    return (h - L) / 2, (h + L) / 2


TREAD_TAB = 24.0


def side_shape():
    tS, tT, tR, F, zb, depth = dims()
    u = [f + D / 2 for f in F]                          # 0, 60, 120
    prof = G.rect(D, Z_TOP[0]).union(G.rect(D - u[1], Z_TOP[1], u[1], 0)).union(G.rect(D - u[2], Z_TOP[2], u[2], 0))
    cuts = []
    for k in range(3):
        h = Z_TOP[k] - tT - zb[k]
        a, b = riser_tab(h)
        cuts.append(G.rect(tR + SC, b - a + SC, u[k] - 0.01, zb[k] + a - SC / 2))      # open on the step face
        uc = u[k] + depth[k] / 2
        cuts.append(G.rect(TREAD_TAB + SC, tT + 0.01, uc - (TREAD_TAB + SC) / 2, Z_TOP[k] - tT))  # open on top
    return prof.difference(unary_union(cuts))


def tread_shape(k):
    tS, tT, tR, F, zb, depth = dims()
    wi = W - 2 * tS
    body = G.rect(wi, depth[k], -wi / 2, F[k])
    yc = F[k] + depth[k] / 2
    tabs = [G.rect(tS, TREAD_TAB, -W / 2, yc - TREAD_TAB / 2), G.rect(tS, TREAD_TAB, wi / 2, yc - TREAD_TAB / 2)]
    return unary_union([body] + tabs)


def riser_shape(k):
    tS, tT, tR, F, zb, depth = dims()
    wi = W - 2 * tS
    h = Z_TOP[k] - tT - zb[k]
    a, b = riser_tab(h)
    body = G.rect(wi, h, -wi / 2, 0)
    tabs = [G.rect(tS, b - a, -W / 2, a), G.rect(tS, b - a, wi / 2, a)]
    return unary_union([body] + tabs), h


def name_art(h):
    txt = G.text(NAME, FONT, NAME_CAP, 0, 0, "center", tracking=2.0, max_w=W - 90)
    txt = txt.buffer(BOLD, join_style="mitre")
    return G.fit_block_center(txt, 0, h / 2)


# ------------------------------------------------------------------ customer's own bottles (3D only)
def bottles():
    """(kind, cx, cy, z0, w, d, h, liquid) - square or round bottles, sizes read off the concept."""
    tS, tT, tR, F, zb, depth = dims()
    y0 = F[0] + depth[0] / 2 - 2
    y2 = F[2] + depth[2] / 2
    return [
        ("round", -100, y0, Z_TOP[0], 52, 44, 64, "amber"),
        ("square", -36, y0, Z_TOP[0], 52, 30, 62, "rose"),
        ("round", 32, y0, Z_TOP[0], 54, 40, 60, "gold"),
        ("square", 96, y0, Z_TOP[0], 44, 32, 46, "rose"),
        ("square", -90, y2, Z_TOP[2], 62, 34, 68, "amber"),
        ("round", 0, y2, Z_TOP[2], 56, 46, 58, "rose"),
        ("square", 88, y2, Z_TOP[2], 50, 30, 64, "gold"),
    ]


def components():
    out = []
    for i, (kind, cx, cy, z0, w, d, h, liq) in enumerate(bottles(), 1):
        tag = f"bottle{i}_{kind}_{liq}_customers_own"
        if kind == "square":
            out.append(Component(tag + "_glass", "box", (w, d, h), "glass", [Pose((cx - w / 2, cy - d / 2, z0))]))
            out.append(Component(tag + "_liquid", "box", (w - 6, d - 6, h * 0.78), "glass",
                                 [Pose((cx - w / 2 + 3, cy - d / 2 + 3, z0 + 3))]))
        else:
            r = min(w, d) / 2
            out.append(Component(tag + "_glass", "cyl", (r, h), "glass", [Pose((cx, cy, z0))]))
            out.append(Component(tag + "_liquid", "cyl", (r - 3, h * 0.78), "glass", [Pose((cx, cy, z0 + 3))]))
        out.append(Component(tag + "_collar", "cyl", (8.5, 10), "brass", [Pose((cx, cy, z0 + h))]))
        cap_h = 18 if kind == "square" else 20
        out.append(Component(tag + "_cap", "cyl" if kind == "round" else "box",
                             (11, cap_h) if kind == "round" else (26, 16, cap_h), "glass",
                             [Pose((cx, cy, z0 + h + 10))] if kind == "round" else
                             [Pose((cx - 13, cy - 8, z0 + h + 10))]))
    return out


def make():
    tS, tT, tR, F, zb, depth = dims()
    side = side_shape()
    parts = [Part("side", MAT_SIDE, side,
                  poses=[Pose((-W / 2, -D / 2, 0), (90, 0, 90)), Pose((W / 2 - tS, -D / 2, 0), (90, 0, 90))],
                  note="2 identical stepped sides (flip one over). Open notches take the riser and tread tabs.")]
    labels = ("bottom", "middle", "top")
    for k in range(3):
        parts.append(Part(f"tread_{labels[k]}", MAT_TREAD, tread_shape(k), poses=[flat(0, 0, Z_TOP[k] - tT)],
                          note=f"{labels[k].capitalize()} tread; end tabs sit flush in the side notches."))
    for k in range(3):
        shape, h = riser_shape(k)
        eng = name_art(h) if k == 0 else None
        parts.append(Part(f"riser_{labels[k]}", MAT_RISER, shape, engrave=eng,
                          poses=[upright(0, F[k] + tR, zb[k])],
                          note=(f"Bottom front, engraved \"{NAME}\" facing out." if k == 0 else
                                f"{labels[k].capitalize()} front (riser).")))
    summary = (f"Three-tier perfume display stand, {W:.0f} mm wide x {D:.0f} mm deep x {Z_TOP[2]:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {Z_TOP[2] / 25.4:.1f} in). Stepped walnut sides and walnut "
               f"treads with birch fronts, finger-tabbed and glued; the bottom front is engraved \"{NAME}\" in "
               f"{NAME_CAP:.0f} mm bold caps. Holds about 7 bottles (4 below, 3 on top; middle step for minis).")
    return Product(
        SLUG, "Personalised Three-Tier Perfume Stand", PRICE, "home", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "Wood glue (PVA, e.g. Titebond II), 1 x 10 ml sachet",
            "4 x clear self-adhesive felt/bumper dots 10 mm (under the sides)",
            "Perfume bottles: customer's own, not included",
        ],
        assembly=[
            "Lay out the parts: 2 walnut sides, 3 walnut treads (bottom, middle, top: the top one is 3 mm "
            "shallower), 3 birch fronts (the engraved one is the bottom front). Dry-fit everything first.",
            "Stand one side up, notches facing in. Put a thin bead of glue in its 3 front notches and push the "
            "end tabs of the 3 fronts into them: engraved front at the bottom, faces outward, flush with the "
            "side's front edges.",
            "Glue the 3 tread tabs into the top notches of the same side and lay each tread on top of its front "
            "with a bead of glue along the front's top edge. The middle and top fronts stand on the back edge "
            "of the tread below; glue that edge too.",
            "Glue the second side on, pressing all 6 tabs home. Stand the stand on a flat table so it sits "
            "square, wipe off squeeze-out with a damp cloth, and hold it with tape or rubber bands for 1 hour "
            "(full strength after 24 hours).",
            "Stick the 4 felt dots under the sides. Load: up to about 2 kg of bottles spread over the 3 steps.",
        ],
        sample_text=NAME,
        personalization="Name on the bottom front: up to ~10 characters in bold caps (auto-shrinks to fit).",
        process_notes=(
            "Vendor split: walnut 3.2 mm sides and treads from Ponoko (Pololu has no walnut); the 3 birch fronts "
            "go on the same Ponoko order so the kit ships once (Pololu could cut them, but a second shipment "
            "costs more than it saves). Engraving: the name only, on the bottom front, by the same vendor. No "
            "stain, paint or oil: walnut and birch ship raw off the laser. Bottles are customer's own and are "
            "not in the BOM. NEEDS A TEST CUT for the notch fit (3.2 mm walnut ply runs +/-0.2 mm).\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut + engrave 8 parts, bag with a printed parts sheet, glue sachet and 4 felt dots | Ponoko "
            "(hardware stocked at the fabricator in bulk) |\n"
            "| Personalisation: set NAME, run `python run_kits.py perfume-tier-stand`, upload riser_bottom | "
            "Andrew (about 2 minutes per order) |\n"
            "| Gluing and assembly | Customer |\n\n"
            "Still needs Andrew's hands: the per-order name edit - remove it with a web order form that fills "
            "NAME and runs the generator. Glue sachet and felt dots: have the fabricator stock them (standard "
            "items) so nothing passes through Andrew."),
    )


@product
def perfume_tier_stand():
    return make()
