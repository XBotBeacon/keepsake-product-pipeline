"""Price-policy B version of MODEL_QUEUE row 130 (florist bouquet holder stand), new slug
florist-bouquet-holder-stand-b. The held kit (kit_florist_bouquet_holder_stand.py) is left untouched; the shapes
below are copied from it and changed per 09_Ideabook/reshoot_b/RESHOOT_B_florist-bouquet-holder-stand.md:

  - the hidden birch stem shelf is DROPPED (and the legs lose its mortise);
  - the five stepped 47/41 mm holes become plain 40 mm holes through both top layers;
  - five bought-in rimmed glass water vials (~38 x 90 mm) hang in the holes, rims resting on the top, so the
    flowers stand in water. They are Components (bought-in hardware), costed only as an EXTRAS estimate.

  top_upper / top_lower  birch 3 x 2, 500 x 80, rounded corners, five 40 mm vial holes; lower layer carries the
                         blind slots for the leg and skirt tabs.
  skirt                  walnut 3.2 front apron, finger-jointed corners, florist name engraved (Outfit Bold).
  leg x2                 walnut 6.4 end legs, low round arch, notched front edge, two top tabs.
  leg_cheek x2           walnut 3.2 glued on the outside of each leg (9.6 mm laminated legs).
World: centred on x = 0, front toward -Y, bottom at z = 0, mm.
"""
import os as _os

from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "florist-bouquet-holder-stand-b"

# OUTPUT PATHS guard (kit_brief_1224): run_kits writes this kit's files only into these two folders
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = _os.path.normcase(_os.path.abspath(ROOT))
for _out_dir in (_os.path.join(ROOT, "06_Production_Files", SLUG), _os.path.join(ROOT, "05_3D_Models", SLUG)):
    assert _os.path.normcase(_os.path.abspath(_out_dir)).startswith(_KROOT + _os.sep), \
        f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_out_dir}"

# ------------------------------------------------------------------ personalisation (unchanged from the held kit)
NAME = "STEM AND STONE FLORAL"
G.FONTS.setdefault("clean_heavy", _os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
FONT = "clean_heavy"
CAP = 19.0
CAP_MIN = 9.5
TRACK = 0.6

# ------------------------------------------------------------------ sizes (mm)
W, D, H = 500.0, 80.0, 102.0
TOP_R = 9.0
N_HOLES, PITCH = 5, 98.0
HOLE = 40.0                            # vial hole, both top layers (vial body 38 mm, rim ~46 mm rests on top)
HOLE_Y = D / 2
B3, W3, W6 = "birch_3", "walnut_3", "walnut_6"
tb, tw3, tw6 = T(B3), T(W3), T(W6)
Z_TOP0 = H - 2 * tb
LX = 226.8
LD = 70.0
LY0 = -LD / 2
SH = 50.0
N_FING = 5
TAB_H = tb
LEG_TABS = ((12.0, 14.0), (LD - 24.0, 14.0))
SK_TABS = (-150.0, 150.0)
SK_TAB_W = 30.0
ARCH_W, ARCH_RISE = 40.0, 17.0

INNER = 2 * (LX - tw6)
SK_LEN = 2 * LX
SKIRT_BACK_Y = LY0 + tw3
SK_Z0 = Z_TOP0 - SH
FING = SH / N_FING

# bought-in vial (Component): body OD 38, overall 56, flared lip 46 mm whose underside (1.6 mm below the vial top)
# rests on the top rail. 56 mm is chosen from the skirt depth: the bottom ends 1.6 mm above the skirt's lower edge
# (z = 46), so the vials hide behind the skirt and the open arched-bench look stays (midcheck fix 4).
VIAL_R, VIAL_L, VIAL_RIM_R, VIAL_RIM_T = 19.0, 56.0, 23.0, 1.65   # lip underside 0.05 mm over the top (render gap)
VIAL_Z0 = H + VIAL_RIM_T - VIAL_L      # vial bottom (world z) = 47.65
assert VIAL_Z0 >= SK_Z0, "vials must end above the skirt's lower edge"


def hole_xs_world():
    return [(i - (N_HOLES - 1) / 2) * PITCH for i in range(N_HOLES)]


def _bands(owner_skirt):
    return [(k * FING, (k + 1) * FING) for k in range(N_FING) if (k % 2 == 1) == owner_skirt]


def arch_cut():
    return G.ellipse(LD / 2, 0.0, ARCH_W / 2, ARCH_RISE, 96).union(G.rect(ARCH_W, 2.0, (LD - ARCH_W) / 2, -2.0))


def leg_shape():
    """Leg in (u = world y from the leg front, v = world z). As the held kit, minus the stem-shelf mortise."""
    body = G.rrect(LD, Z_TOP0, 2.0).union(G.rect(LD, 6.0)).union(G.rect(LD, 6.0, 0, Z_TOP0 - 6.0))
    body = body.union(G.rect(6.0, Z_TOP0))
    tabs = [G.rect(w, TAB_H, u, Z_TOP0 - 0.5) for u, w in LEG_TABS]
    out = unary_union([body] + tabs).difference(arch_cut())
    sc = SLOT_CLEARANCE
    notches = [G.rect(tw3 + sc + 1.0, (z1 - z0) + sc, -1.0, SK_Z0 + z0 - sc / 2) for z0, z1 in _bands(True)]
    return out.difference(unary_union(notches))


def cheek_shape():
    body = G.rrect(LD, Z_TOP0, 2.0).union(G.rect(LD, 6.0)).union(G.rect(LD, 6.0, 0, Z_TOP0 - 6.0))
    return body.union(G.rect(6.0, Z_TOP0)).difference(arch_cut())


def skirt_outline():
    sc = SLOT_CLEARANCE
    body = G.rect(SK_LEN, SH)
    cuts = []
    for z0, z1 in _bands(False):
        cuts.append(G.rect(tw6 + sc / 2 + 1.0, (z1 - z0) + sc, -1.0, z0 - sc / 2))
        cuts.append(G.rect(tw6 + sc / 2 + 1.0, (z1 - z0) + sc, SK_LEN - tw6 - sc / 2, z0 - sc / 2))
    out = body.difference(unary_union(cuts)).intersection(G.rect(SK_LEN, SH))
    tabs = [G.rect(SK_TAB_W, TAB_H, cx + LX - SK_TAB_W / 2, SH - 0.5) for cx in SK_TABS]
    return unary_union([out] + tabs)


def name_engrave(name=NAME, cap=CAP):
    max_w = INNER - 2 * 46.0
    cx = SK_LEN / 2
    c = cap
    while True:
        g = G.text(name, FONT, c, cx, 0, "center", TRACK)
        minx, miny, maxx, maxy = g.bounds
        if maxx - minx <= max_w or c <= CAP_MIN:
            break
        c -= 0.25
    if maxx - minx > max_w + 0.5:
        raise ValueError(f"name too long: {maxx - minx:.0f} mm > {max_w:.0f} mm at {c} mm caps")
    yb = SH / 2 - c / 2 - 1.0
    g = G.text(name, FONT, c, cx, yb, "center", TRACK)
    return g, c


def top_shape(slots):
    rail = G.rrect(W, D, TOP_R)
    holes = [G.circle(x + W / 2, HOLE_Y, HOLE / 2, 72) for x in hole_xs_world()]
    out = rail.difference(unary_union(holes))
    if slots:
        cut = []
        sc = SLOT_CLEARANCE
        for sx in (-1, 1):
            x0 = (-LX if sx < 0 else LX - tw6) + W / 2
            for u, w in LEG_TABS:
                y0 = (LY0 + u) + D / 2
                cut.append(G.rect(tw6 + sc, w + sc, x0 - sc / 2, y0 - sc / 2))
        y0 = (SKIRT_BACK_Y - tw3) + D / 2
        for cx in SK_TABS:
            cut.append(G.rect(SK_TAB_W + sc, tw3 + sc, cx + W / 2 - SK_TAB_W / 2 - sc / 2, y0 - sc / 2))
        out = out.difference(unary_union(cut))
    return out


EXTRAS = (10.6, "5 rimmed flat-bottom glass vials ~38 x 56 mm + cell padding (~$5.5, ESTIMATE, no vendor "
                "contacted), 4 felt dots, glue sachet, flat kit box + card")

PROCESS_NOTES = (
    "**Tier and price (Step 0, 2026-12-24, price policy B).** Price-band source: NICHE_MARKET_LIST.md, row "
    "'Florists and floral rental companies - reusable bouquet holder stands' ($119 single, estimates; metal "
    "bridesmaid racks about $33 each). B version of the held florist-bouquet-holder-stand: $169 (1.42x the band "
    "top, inside 1.5x). The hidden stem shelf is dropped to pay for five glass water vials, so the flowers stay "
    "fresh (the thing a $33 metal rack cannot do). Retail price and vial cost are estimates; no vendor was "
    "contacted.\n\n"
    "**Vendor split:** the two birch 3 mm top layers go to Pololu (birch); the walnut skirt (3.2), legs (6.4) and "
    "leg cheeks (3.2) go to Ponoko (solid walnut). The glass vials, felt dots, glue sachet and the flat kit box "
    "drop-ship from a craft / lab-glass supplier (vials to be sourced: rimmed flat-bottom glass tube about 38 mm "
    "OD x 56 mm with a 44-48 mm flared lip).\n\n"
    "**DIFFERS FROM THE HELD BUILD / CONCEPT:** no hidden stem shelf; plain 40 mm holes (no stepped lip); glass "
    "vials (38 x 56 mm, about 45 ml) hang in the holes, their lips resting on the top and their bottoms just "
    "above the skirt's lower edge, so they hide behind the skirt and only the glass lips show on top. Stems must fit the vial (about 34 mm inside): posies and bridesmaid bouquets, not "
    "large bridal bouquets. Flowers, greenery, water and twine are NOT included (display props in photos).\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the two birch top layers | Fabricator (Pololu) | No finishing |\n"
    "| Cut and engrave the walnut skirt, cut the walnut legs and cheeks | Fabricator (Ponoko) | Florist name "
    "engraved from the order file |\n"
    "| Per-order name: `python personalize.py --csv orders.csv` writes the skirt DXF/SVG | Automated | Names "
    "that fail fit or screening go to NEEDS_REVIEW.csv |\n"
    "| Glass vials (in cell padding), felt dots, glue sachet, flat kit box + card | Hardware supplier, "
    "drop-shipped to the fabricator | |\n"
    "| Glue the two top layers, slot the skirt into the legs, press the top on, glue the cheeks | Customer "
    "(15 minutes + glue set) | |\n"
    "| Anything by Andrew | none | |\n")


def build(name=NAME, slug=SLUG, price=169):
    legs = Part("leg", W6, leg_shape(),
                poses=[Pose((-LX, LY0, 0.0), (90, 0, 90)), Pose((LX - tw6, LY0, 0.0), (90, 0, 90))],
                note="End leg (make 2), walnut 6.4, low round arch. The notched front edge takes the skirt's "
                     "corner fingers; the two top tabs sit in the lower top layer.")
    eng, cap = name_engrave(name)
    skirt = Part("skirt", W3, skirt_outline(), engrave=eng,
                 poses=[upright(-LX, SKIRT_BACK_Y, SK_Z0)],
                 note=f"Front skirt, walnut 3.2, \"{name}\" engraved on the front face ({cap:.1f} mm caps).")
    lower = Part("top_lower", B3, top_shape(True),
                 poses=[Pose((-W / 2, -D / 2, Z_TOP0))],
                 note=f"Lower top layer, birch 3: {N_HOLES} x {HOLE:.0f} mm vial holes and the blind slots for the "
                      "leg and skirt tabs.")
    upper = Part("top_upper", B3, top_shape(False),
                 poses=[Pose((-W / 2, -D / 2, Z_TOP0 + tb))],
                 note=f"Upper top layer, birch 3: {N_HOLES} x {HOLE:.0f} mm vial holes. Glued onto the lower layer "
                      "with the holes lined up.")
    cheeks = Part("leg_cheek", W3, cheek_shape(),
                  poses=[Pose((-LX - tw3, LY0, 0.0), (90, 0, 90)), Pose((LX, LY0, 0.0), (90, 0, 90))],
                  note="Outer leg cheek (make 2), walnut 3.2, glued flat onto the outside of each leg after "
                       "assembly; makes the leg 9.6 mm thick.")
    vials = Component("glass_vial", "cyl", (VIAL_R, VIAL_L), "glass",
                      poses=[Pose((x, 0.0, VIAL_Z0)) for x in hole_xs_world()],
                      note="Bought-in rimmed flat-bottom glass vial ~38 x 56 mm (included hardware, not laser cut). "
                           "The grade script swaps this placeholder for a hollow tube with a flared rim.")
    summary = (f"Florist bouquet holder stand, {W:.0f} x {D:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): a two-layer birch top rail with {N_HOLES} glass water vials (included) on two "
               f"arched walnut legs, and a walnut front skirt engraved \"{name}\". Holds up to {N_HOLES} posies "
               "or bridesmaid bouquets upright in water (flowers not included).")
    prod = Product(
        slug, "Florist Bouquet Holder Stand (with water vials)", price, "business", summary,
        [upper, lower, skirt, legs, cheeks],
        components=[vials], camera="front_3q", stand="table", priority=1,
        hardware=[
            "5 x rimmed flat-bottom glass vial, about 38 mm OD x 56 mm (~45 ml), flared lip about 46 mm (ESTIMATE "
            "~$5.5 for 5 with cell padding; to be sourced)",
            "4 x self-adhesive felt dots 10 mm (under the feet)",
            "1 x wood-glue sachet 5 ml (top layers)",
            "1 x flat kit box about 530 x 100 x 50 mm + assembly card",
            "NOT included: flowers, greenery, water, twine (display props in photos)",
        ],
        assembly=[
            "Lay the two birch top layers side by side. Spread a thin film of glue on the back of the upper layer "
            "(the one without slots), keeping 5 mm clear of each hole.",
            "Place it on the lower layer with all five holes lined up (drop a vial through each hole to align "
            "them, then lift the vials out). Weigh it down flat with books for 30 minutes.",
            "Fit the skirt (engraved face outward) onto the legs' notched front edges: its corner fingers "
            "interlock with the legs' fingers and sit flush with the legs' outer faces. A dab of glue in each "
            "finger makes it permanent.",
            "Turn the top upside down. Lower the legs-and-skirt frame onto it so the four leg tabs and two skirt "
            "tabs drop into the blind slots on the underside. A dab of glue in each slot makes it permanent; leave "
            "it dry if you want to flat-pack it between events.",
            "Glue a walnut cheek onto the outside of each leg (arches lined up) and clamp or weigh it for 30 "
            "minutes.",
            "Stick a felt dot under each foot and turn the stand upright.",
            "Drop a glass vial into each hole so its rim rests on the top. Fill each vial about two-thirds with "
            "water, then stand a tied posy in it (stems trimmed to about 75 mm below the tie). Lift the vials out "
            "to refill or wash them.",
        ],
        sample_text=name,
        personalization="Florist / shop name on the skirt: up to 24 characters, upper case, Outfit Bold, "
                        f"{CAP:.0f} mm caps shrinking to fit 349 mm (never below {CAP_MIN} mm).",
        process_notes=PROCESS_NOTES,
    )
    prod._cap = cap
    return prod


@product
def florist_bouquet_holder_stand_b():
    return build()
