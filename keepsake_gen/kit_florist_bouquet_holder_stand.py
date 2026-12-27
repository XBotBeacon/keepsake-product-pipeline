"""MODEL_QUEUE row 130: florist bouquet holder stand ("STEM AND STONE FLORAL").

Concept: 09_Ideabook/image_queue/out/concept/florist-bouquet-holder-stand/main.png (+ in-use.png).
Niche row: NICHE_MARKET_LIST.md, "Florists and floral rental companies - reusable bouquet holder stands for head
and sweetheart tables" ($119 single, $229 2-pack, $449 4-pack, estimates).

A long low bench that holds up to five small bouquets upright by their stems (dry stems, no water):
  top_upper  birch 3, the visible top rail, 500 x 76, rounded corners, five 47 mm stem holes.
  top_lower  birch 3, same outline glued under it with 41 mm holes, so every hole shows a 3 mm stepped lip
             (the stepped hole collars in the concept) and the joinery slots stay blind (hidden from the top).
  skirt      walnut 3.2, the front apron engraved with the florist's name; end tenons pass through the legs,
             two top tabs sit in the lower top layer.
  leg x2     walnut 6.4, end legs with a bridge arch between two feet, a through mortise for the skirt tenon
             and two top tabs into the lower top layer.
Flowers are display props only (not included, not in the BOM, not in the GLB).
World: centred on x = 0, front toward -Y, bottom at z = 0, mm.
"""
import os as _os

from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "florist-bouquet-holder-stand"

# OUTPUT PATHS guard (kit_brief_1224): run_kits writes this kit's files only into these two folders
_KROOT = _os.path.normcase(_os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
for _out_dir in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "06_Production_Files", SLUG),
                 _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "05_3D_Models", SLUG)):
    assert _os.path.normcase(_os.path.abspath(_out_dir)).startswith(_KROOT + _os.sep), \
        f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_out_dir}"

# ------------------------------------------------------------------ personalisation
NAME = "STEM AND STONE FLORAL"
# Outfit Bold (bundled OFL font) registered as a FONTS key from this module, like MATERIALS additions
G.FONTS.setdefault("clean_heavy", _os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
FONT = "clean_heavy"         # geometric bold sans: the concept's font class and weight (ART_DIRECTOR rule 14)
CAP = 19.0                   # design cap height (mm); shrinks to fit, never below 9.5
CAP_MIN = 9.5
TRACK = 0.6

# ------------------------------------------------------------------ sizes (mm)
W, D, H = 500.0, 80.0, 102.0           # overall
TOP_R = 9.0                            # top rail corner radius
N_HOLES, PITCH = 5, 98.0
HOLE_UP, HOLE_LO = 47.0, 41.0          # upper / lower layer hole diameters -> 3 mm stepped lip
HOLE_Y = D / 2                         # hole centres on the rail centre line
B3, W3, W6 = "birch_3", "walnut_3", "walnut_6"
tb, tw3, tw6 = T(B3), T(W3), T(W6)
Z_TOP0 = H - 2 * tb                    # underside of the top rail (leg height)
LX = 226.8                             # main leg outer face |x|; + 3.2 cheek = 230 -> 20 mm top overhang
LD = 70.0                              # leg depth (y)
LY0 = -LD / 2                          # leg front = skirt front face (world y)
SH = 50.0                              # skirt height
N_FING = 5                             # corner finger-joint bands over the skirt height (skirt owns the odd ones)
TAB_H = tb                             # tabs into the lower top layer (blind under the upper layer)
LEG_TABS = ((12.0, 14.0), (LD - 24.0, 14.0))   # (u from leg front, width)
SK_TABS = (-150.0, 150.0)              # skirt top-tab centres (world x)
SK_TAB_W = 30.0
ARCH_W, ARCH_RISE = 40.0, 17.0        # low, round (half-ellipse) bridge arch between two 15 mm feet
SHELF_GAP = 2.0                        # stem shelf top sits this far under the skirt's bottom edge
SHELF_D = 40.0                         # stem shelf depth (y)
SHELF_TEN_W = 28.0                     # stem shelf end-tenon width (y)
TEN_L = tw6                            # shelf tenons flush with the main leg face (the cheek covers them)

INNER = 2 * (LX - tw6)                 # clear width between the legs
SK_LEN = 2 * LX                        # skirt runs to the legs' outer faces (corner finger joints)
SKIRT_BACK_Y = LY0 + tw3               # skirt back face (world y)
SK_Z0 = Z_TOP0 - SH                    # skirt bottom (world z)
SHELF_Y0 = SKIRT_BACK_Y + 12.0         # stem shelf front edge (world y), set back out of sight under the skirt
SHELF_Z = Z_TOP0 - SH - SHELF_GAP - tb  # stem shelf underside (world z)
FING = SH / N_FING


def _bands(owner_skirt):
    """z ranges (relative to the skirt bottom) of the finger bands owned by the skirt (odd) or the leg (even)."""
    return [(k * FING, (k + 1) * FING) for k in range(N_FING) if (k % 2 == 1) == owner_skirt]


def leg_shape():
    """Leg in (u = world y from the leg front, v = world z)."""
    body = G.rrect(LD, Z_TOP0, 2.0).union(G.rect(LD, 6.0)).union(G.rect(LD, 6.0, 0, Z_TOP0 - 6.0))
    body = body.union(G.rect(6.0, Z_TOP0))                       # square front edge (finger joint)
    tabs = [G.rect(w, TAB_H, u, Z_TOP0 - 0.5) for u, w in LEG_TABS]
    out = unary_union([body] + tabs)
    out = out.difference(arch_cut())
    sc = SLOT_CLEARANCE
    notches = [G.rect(tw3 + sc + 1.0, (z1 - z0) + sc, -1.0, SK_Z0 + z0 - sc / 2) for z0, z1 in _bands(True)]
    out = out.difference(unary_union(notches))
    u0 = SHELF_Y0 - LY0 + (SHELF_D - SHELF_TEN_W) / 2
    smort = G.rect(SHELF_TEN_W + sc, tb + sc, u0 - sc / 2, SHELF_Z - sc / 2)
    return out.difference(smort)


def arch_cut():
    return G.ellipse(LD / 2, 0.0, ARCH_W / 2, ARCH_RISE, 96).union(G.rect(ARCH_W, 2.0, (LD - ARCH_W) / 2, -2.0))


def cheek_shape():
    """Outer cheek glued on each leg: same outline (no tabs, no notches), makes the leg read 9.6 mm and
    covers the shelf tenon ends."""
    body = G.rrect(LD, Z_TOP0, 2.0).union(G.rect(LD, 6.0)).union(G.rect(LD, 6.0, 0, Z_TOP0 - 6.0))
    return body.union(G.rect(6.0, Z_TOP0)).difference(arch_cut())


def shelf_shape():
    """Hidden stem shelf: the bouquet stems stand on it, behind the skirt, clear of the tablecloth."""
    body = G.rect(INNER, SHELF_D, TEN_L, 0)
    ty = (SHELF_D - SHELF_TEN_W) / 2
    tens = [G.rect(TEN_L, SHELF_TEN_W, 0, ty), G.rect(TEN_L, SHELF_TEN_W, TEN_L + INNER, ty)]
    return unary_union([body] + tens)


def skirt_outline():
    """Skirt in local x = world x + LX; its ends carry the fingers of the corner joint with the legs."""
    sc = SLOT_CLEARANCE
    body = G.rect(SK_LEN, SH)
    cuts = []
    for z0, z1 in _bands(False):                 # where the leg owns the corner, the skirt steps back
        cuts.append(G.rect(tw6 + sc / 2 + 1.0, (z1 - z0) + sc, -1.0, z0 - sc / 2))
        cuts.append(G.rect(tw6 + sc / 2 + 1.0, (z1 - z0) + sc, SK_LEN - tw6 - sc / 2, z0 - sc / 2))
    out = body.difference(unary_union(cuts)).intersection(G.rect(SK_LEN, SH))
    tabs = [G.rect(SK_TAB_W, TAB_H, cx + LX - SK_TAB_W / 2, SH - 0.5) for cx in SK_TABS]
    return unary_union([out] + tabs)


def name_engrave(name=NAME, cap=CAP):
    """Florist name centred on the skirt's front face, shrunk to fit (never below CAP_MIN)."""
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
    yb = SH / 2 - c / 2 - 1.0                              # optically centred (a hair low of centre)
    g = G.text(name, FONT, c, cx, yb, "center", TRACK)
    return g, c


def top_shape(hole_d, slots):
    rail = G.rrect(W, D, TOP_R)
    xs = [W / 2 + (i - (N_HOLES - 1) / 2) * PITCH for i in range(N_HOLES)]
    holes = [G.circle(x, HOLE_Y, hole_d / 2, 72) for x in xs]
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


PROCESS_NOTES = (
    "**Tier and price (Step 0, 2026-12-24).** Price-band source: NICHE_MARKET_LIST.md, row 'Florists and floral "
    "rental companies - reusable bouquet holder stands' ($119 single, $229 2-pack, $449 4-pack, estimates; metal "
    "bridesmaid racks about $33 each, single plastic holders). The concept is a functional display bench, built "
    "faithfully as drawn; it lands just above the band top (see BUILD_NOTES.md for the budget table). Retail "
    "price is an estimate.\n\n"
    "**Vendor split:** the two birch 3 mm top layers go to Pololu (birch); the walnut skirt (3.2) and legs (6.4) "
    "go to Ponoko (solid walnut; Pololu has none). Felt dots, glue sachet and the flat kit box drop-ship from a "
    "craft supplier. A walnut-only version (top in walnut 6.4) would be one vendor but darker than the concept's "
    "pale birch top.\n\n"
    "**DIFFERS FROM THE CONCEPT:** the 6 mm top is two glued 3 mm birch layers, so each stem hole has a 3 mm "
    "stepped lip (the concept shows a stepped ring inside each hole) and the tabs are blind. A hidden birch stem "
    "shelf behind the skirt (not visible in the concept) carries the stems, so they don't show under the skirt or "
    "stand on the tablecloth. Flowers, twine and "
    "eucalyptus are display props only: NOT included. Dry stems only (no water in the holes).\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut the two birch top layers | Fabricator (Pololu) | No finishing |\n"
    "| Cut and engrave the walnut skirt, cut the two walnut legs | Fabricator (Ponoko) | Florist name engraved "
    "from the order file |\n"
    "| Per-order name: `python personalize.py --csv orders.csv` writes the skirt DXF/SVG | Automated | Names "
    "that fail fit or screening go to NEEDS_REVIEW.csv |\n"
    "| Felt dots, glue sachet, flat kit box + card | Hardware supplier, drop-shipped to the fabricator | |\n"
    "| Glue the two top layers (rings aligned), slot the skirt into the legs, press the top on | Customer "
    "(15 minutes + glue set) | |\n"
    "| Anything by Andrew | none | |\n")


def build(name=NAME, slug=SLUG, price=166):
    legs = Part("leg", W6, leg_shape(),
                poses=[Pose((-LX, LY0, 0.0), (90, 0, 90)), Pose((LX - tw6, LY0, 0.0), (90, 0, 90))],
                note="End leg (make 2), walnut 6.4, wide bridge arch. The notched front edge takes the skirt's "
                     "corner fingers; the lower mortise takes the stem shelf; the two top tabs sit in the lower top "
                     "layer.")
    eng, cap = name_engrave(name)
    skirt = Part("skirt", W3, skirt_outline(), engrave=eng,
                 poses=[upright(-LX, SKIRT_BACK_Y, SK_Z0)],
                 note=f"Front skirt, walnut 3.2, \"{name}\" engraved on the front face ({cap:.1f} mm caps).")
    lower = Part("top_lower", B3, top_shape(HOLE_LO, True),
                 poses=[Pose((-W / 2, -D / 2, Z_TOP0))],
                 note=f"Lower top layer, birch 3: {N_HOLES} x {HOLE_LO:.0f} mm holes (the stepped lip) and the "
                      "blind slots for the leg and skirt tabs.")
    upper = Part("top_upper", B3, top_shape(HOLE_UP, False),
                 poses=[Pose((-W / 2, -D / 2, Z_TOP0 + tb))],
                 note=f"Upper top layer, birch 3: {N_HOLES} x {HOLE_UP:.0f} mm stem holes. Glued onto the lower "
                      "layer with the holes concentric.")
    cheeks = Part("leg_cheek", W3, cheek_shape(),
                  poses=[Pose((-LX - tw3, LY0, 0.0), (90, 0, 90)), Pose((LX, LY0, 0.0), (90, 0, 90))],
                  note="Outer leg cheek (make 2), walnut 3.2, glued flat onto the outside of each leg after "
                       "assembly; makes the leg 9.6 mm thick and hides the shelf tenon ends.")
    shelf = Part("stem_shelf", B3, shelf_shape(), poses=[Pose((-LX - 0.6, SHELF_Y0, SHELF_Z))],
                 note="Stem shelf, birch 3, hidden behind the skirt: the bouquet stems stand on it. End tenons "
                      "go through the legs' lower mortises.")
    summary = (f"Florist bouquet holder stand, {W:.0f} x {D:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): a two-layer birch top rail with {N_HOLES} stepped {HOLE_UP:.0f} mm stem "
               f"holes on two arched walnut legs, and a walnut front skirt engraved \"{name}\". Holds up to "
               f"{N_HOLES} small bouquets upright by their stems (dry stems; flowers not included).")
    prod = Product(
        slug, "Florist Bouquet Holder Stand", price, "business", summary, [upper, lower, skirt, shelf, legs, cheeks],
        components=[], camera="front_3q", stand="table", priority=1,
        hardware=[
            "4 x self-adhesive felt dots 10 mm (under the feet)",
            "1 x wood-glue sachet 5 ml (top layers)",
            "1 x flat kit box about 530 x 100 x 40 mm + assembly card",
            "NOT included: flowers, twine (display props in photos)",
        ],
        assembly=[
            "Lay the two birch top layers side by side. Spread a thin film of glue on the back of the upper layer "
            "(the one with the larger holes), keeping 5 mm clear of each hole.",
            "Place it on the lower layer so all five rings are even all round (a 3 mm lip shows inside each hole). "
            "Weigh it down flat with books for 30 minutes.",
            "Slide the stem shelf's end tenons into the lower mortise of each leg. Then fit the skirt (engraved face "
            "outward) onto the legs' notched front edges: its corner fingers interlock with the legs' fingers and "
            "sit flush with the legs' outer faces. A dab of glue in each finger makes it permanent.",
            "Turn the top upside down. Lower the legs-and-skirt frame onto it so the four leg tabs and two skirt "
            "tabs drop into the blind slots on the underside. A dab of glue in each slot makes it permanent; leave "
            "it dry if you want to flat-pack it between events.",
            "Glue a walnut cheek onto the outside of each leg (arches lined up) and clamp or weigh it for 30 "
            "minutes.",
            "Stick a felt dot under each foot and turn the stand upright.",
            "Tie each bouquet's stems with twine, trim them to about 55 mm below the tie and drop them into a "
            "hole; the stems stand on the hidden stem shelf. Dry stems only: keep water out of the holes.",
        ],
        sample_text=name,
        personalization="Florist / shop name on the skirt: up to 24 characters, upper case, Outfit SemiBold, "
                        f"{CAP:.0f} mm caps shrinking to fit 345 mm (never below {CAP_MIN} mm).",
        process_notes=PROCESS_NOTES,
    )
    prod._cap = cap
    return prod


@product
def florist_bouquet_holder_stand():
    return build()
