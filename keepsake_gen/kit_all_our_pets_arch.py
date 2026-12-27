"""Niche kit (2026-12, multi-pet memorial): "All Our Pets" memorial arch.

Concept: 09_Ideabook/image_queue/out/concept/all-our-pets-arch/main.png.

Flat-pack, all 3 mm, customer-assembled, no tools:
  arch     Birch 3 mm (Pololu), 320 x 180: semicircular arch with an arched window, cut only.
  band     Walnut 3.2 mm (Ponoko), arc band glued on the arch, engraved "FOREVER IN OUR HEARTS".
  feet x2  Birch 3 mm: quarter-round feet, cross-lap onto the arch ends (slot-in, no glue); each has a
           rectangular hole that carries the tile rail.
  rail     Birch 3 mm strip threaded through both feet in front of the arch, with 6 tab slots: two tiles sit
           at the inner 4 slots, three tiles use slots 1-2 / 3-4 / 5-6.
  tiles    Birch 3 mm, 98 x 62, one per pet: dog or cat silhouette + NAME + YEARS engraved, two tabs that
           drop through the rail to the table. The kit ships 2; each extra tile is the add-on product
           `all-our-pets-arch-tile` (same file generator, ordered by pet type + name + years).

World: arch back face on y = 0, front toward -Y, table at z = 0, x centred, mm.
"""
import math
import os

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
import r13_home as H
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "all-our-pets-arch"
ADDON_SLUG = "all-our-pets-arch-tile"
HEADLINE = "FOREVER IN OUR HEARTS"
PETS = [("dog", "BISCUIT", "2009-2022"), ("cat", "LUNA", "2012-2026")]
ARCH, BAND, TILE = "birch_3", "walnut_3", "birch_3"

W, HT = 320.0, 180.0                 # arch overall
R_ARCH = W / 2                       # semicircle top
Z_SPRING = HT - R_ARCH               # 20: straight sides below
# window
WIN_HALF, WIN_BOT, WIN_TOP = 102.0, 15.0, 117.0  # side half-width, sill, crown
WIN_SIDE_TOP = 40.0                  # straight window sides up to here, then a half-ellipse to the crown
# walnut band (constant-width ring, concentric with the arch)
BAND_RO, BAND_RI, BAND_ZEND = 152.0, 104.0, 80.0
# tiles + rail + feet
TW, TH, TR = 98.0, 62.0, 7.0          # tile body, corner radius (top corners)
TAB_W, TAB_DX = 10.0, 25.0            # tile tab width, offset of each tab from the tile centre
RAIL_Z0 = 4.0                         # rail underside
TILE_Z0 = RAIL_Z0 + 3.0               # tile body sits on the rail
TAB_L = TILE_Z0                       # tabs reach the table
RAIL_LEN, RAIL_W = 316.0, 16.0
RAIL_Y_BACK = -3.3                    # rail back edge (arch front = -3.0)
TILE_GAP_BACK = 2.0                   # tile stands 2 mm in front of the rail back edge
SLOTS_X = (-125.0, -75.0, -25.0, 25.0, 75.0, 125.0)
FOOT_X = 153.0                        # foot centre-plane
FOOT_D, FOOT_H, FOOT_BACK = 58.0, 44.0, 14.0   # depth, height, depth behind the arch back face
LAP_Z = 20.0                          # cross-lap meets here

PRICE, ADDON_PRICE = 79, 18
HW_COST = 0.40 + 0.25                 # ESTIMATE: wood glue sachet, 4 felt dots
BOX = 4.0                             # flat kit box + card
ADDON_HW, ADDON_BOX = 0.0, 1.50       # rigid mailer + card


# ------------------------------------------------------------------ arch + window
def arch_outer():
    top = G.circle(W / 2, Z_SPRING, R_ARCH, 256).intersection(box(0, Z_SPRING, W, HT + 1))
    return unary_union([box(0, 0, W, Z_SPRING + 0.01), top]).buffer(0)


def window():
    """Arched window: straight sides at +-WIN_HALF from the sill, then a half-ellipse up to the crown."""
    cx = W / 2
    top = G.ellipse(cx, WIN_SIDE_TOP, WIN_HALF, WIN_TOP - WIN_SIDE_TOP, 256)
    posts = box(cx - WIN_HALF, WIN_BOT, cx + WIN_HALF, WIN_SIDE_TOP + 0.01)
    return unary_union([top.intersection(box(0, WIN_SIDE_TOP, W, HT)), posts]).buffer(0)


def foot_slots_in_arch():
    """Cross-lap slots up from the bottom edge at the two feet."""
    w = 3.0 + 2 * SLOT_CLEARANCE
    return unary_union([box(W / 2 + s * FOOT_X - w / 2, -1, W / 2 + s * FOOT_X + w / 2, LAP_Z) for s in (-1, 1)])


def arch_shape():
    return arch_outer().difference(window()).difference(foot_slots_in_arch()).buffer(0)


# ------------------------------------------------------------------ walnut band
def band_shape():
    cx = W / 2
    ring = G.circle(cx, Z_SPRING, BAND_RO, 256).difference(G.circle(cx, Z_SPRING, BAND_RI, 256))
    ring = ring.intersection(box(0, BAND_ZEND, W, HT))
    # rounded "drop" ends like the concept: a bulb hanging at each end
    rm = (BAND_RO + BAND_RI) / 2
    ends = []
    for s in (-1, 1):
        ang = math.asin((BAND_ZEND - Z_SPRING) / rm)
        ex = cx + s * rm * math.cos(ang)
        ends.append(G.circle(ex + s * 9.0, BAND_ZEND - 1.0, 9.0, 96))      # scroll lip at the outer corner
    g = unary_union([ring] + ends)
    g = g.buffer(3.0, join_style="round").buffer(-3.0, join_style="round")      # fillet the inside corners
    return g.buffer(-3.0, join_style="round").buffer(3.0, join_style="round").intersection(arch_outer().buffer(-5))


def arc_text(s, font, cap, cx, cy, r_base, span_deg=None, tracking=1.0, min_stroke=2.6):
    """Text on an arc (baseline radius r_base about (cx, cy)), centred on 90 deg, letters upright to the radius.
    Every stroke >= min_stroke mm (thin fonts are buffered outward)."""
    stem = H.STEM.get(font, 0.15) * cap
    grow = max(0.0, (min_stroke - stem) / 2)
    adv = []
    glyphs = []
    for ch in s:
        g = G.text(ch, font, cap, 0, 0, "left")
        if ch == " ":
            w = cap * 0.32
            g = None
        else:
            w = g.bounds[2] - g.bounds[0] if not g.is_empty else cap * 0.3
            g = affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, 0)
        glyphs.append(g)
        adv.append(w + tracking + 2 * grow)
    total = sum(adv) - tracking - 2 * grow
    theta_total = total / r_base
    a = math.pi / 2 + theta_total / 2
    out = []
    for g, w in zip(glyphs, adv):
        mid = a - (w - tracking - 2 * grow) / 2 / r_base
        if g is not None:
            gg = affinity.rotate(g, math.degrees(mid - math.pi / 2), origin=(0, 0))
            gg = affinity.translate(gg, cx + r_base * math.cos(mid), cy + r_base * math.sin(mid))
            out.append(gg)
        a -= w / r_base
    g = unary_union(out)
    if grow:
        g = g.buffer(grow, join_style="round")
    return g


HEAD_FONT, HEAD_CAP, HEAD_SPAN = "clean_bold", 21.0, 120.0   # max cap; arc span in degrees


def band_engraving(text=HEADLINE):
    """Largest cap (<= HEAD_CAP) whose arc spans at most HEAD_SPAN degrees and stays 2 mm inside the band."""
    cap = HEAD_CAP
    inner = band_shape().buffer(-2.0)
    while True:
        r_base = (BAND_RO + BAND_RI) / 2 - cap / 2
        g = arc_text(text, HEAD_FONT, cap, W / 2, Z_SPRING, r_base, tracking=1.2, min_stroke=3.4)
        ang = [math.degrees(math.atan2(p.centroid.y - Z_SPRING, p.centroid.x - W / 2)) for p in G.polys(g)]
        if (max(ang) - min(ang) <= HEAD_SPAN and g.within(inner)) or cap < 8:
            return g
        cap -= 0.25


# ------------------------------------------------------------------ pet silhouettes
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", SLUG)


def pet_art(kind, height, cx, base_y):
    try:
        from trace_art import art
        g = art(f"{SLUG}/{kind}", height=height, cx=0, cy=0)
    except (FileNotFoundError, OSError):
        g = G.dog_silhouette(0, 0, height)
        if kind == "cat":
            g = affinity.scale(g, 0.8, 1.0)
    g = G.drop_small_holes(g, 6.0)
    g = g.buffer(0.6).buffer(-0.6)
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, cx - (x0 + x1) / 2, base_y - y0)


# ------------------------------------------------------------------ tiles
def tile_shape():
    body = unary_union([G.rrect(TW, TH, TR), box(0, 0, TW, TR + 1)])     # round top corners, square bottom
    tabs = [box(TW / 2 + s * TAB_DX - TAB_W / 2, -TAB_L, TW / 2 + s * TAB_DX + TAB_W / 2, 0.5) for s in (-1, 1)]
    return unary_union([body] + tabs).buffer(0)


NAME_CAP, YEAR_CAP = 9.5, 7.0


def tile_engraving(kind, name, years):
    sil_h = 51.0
    sil = pet_art(kind, sil_h, 25.0, 5.0)
    sx1 = sil.bounds[2]
    x0, x1 = sx1 + 3.0, TW - 4.0
    cx = (x0 + x1) / 2
    n, _ = H.bold_text(name, "clean_bold", NAME_CAP, cx, 33.0, max_w=x1 - x0, min_stroke=2.3)
    y, _ = H.bold_text(years, "clean_bold", YEAR_CAP, cx, 17.0, max_w=x1 - x0, min_stroke=2.1)
    return unary_union([sil, n, y])


def make_tile(i, kind, name, years, x_centre):
    return Part(f"tile_{i + 1}_{name.lower()}", TILE, tile_shape(), engrave=tile_engraving(kind, name, years),
                poses=[upright(x_centre - TW / 2, RAIL_Y_BACK - TILE_GAP_BACK, TILE_Z0)],
                note=f"Birch 3 mm: {kind} silhouette + \"{name}\" / \"{years}\" engraved; 2 tabs drop through the rail.")


# ------------------------------------------------------------------ rail + feet
def rail_shape():
    g = G.rrect(RAIL_LEN, RAIL_W, 2.0)
    sw = TAB_W + 2 * SLOT_CLEARANCE + 0.2
    sh = 3.0 + 2 * SLOT_CLEARANCE
    y1 = RAIL_W - TILE_GAP_BACK
    slots = [box(RAIL_LEN / 2 + x - sw / 2, y1 - sh, RAIL_LEN / 2 + x + sw / 2, y1) for x in SLOTS_X]
    return g.difference(unary_union(slots)).buffer(0)


def foot_shape():
    """Quarter-round foot in the YZ plane: local u = world y + (FOOT_D - FOOT_BACK) (u = 0 at the front tip),
    v = z. Tall straight back edge behind the arch, curved front."""
    cu = FOOT_D
    e = G.ellipse(cu, 0, FOOT_D, FOOT_H, 128).intersection(box(0, 0, FOOT_D, FOOT_H))
    e = e.buffer(-3, join_style="round").buffer(3, join_style="round")
    e = unary_union([e, box(4, 0, FOOT_D, 3)])
    u_arch0 = FOOT_D - FOOT_BACK - 3.0              # arch front face
    sw = 3.0 + 2 * SLOT_CLEARANCE
    slot = box(u_arch0 - SLOT_CLEARANCE, LAP_Z, u_arch0 + 3.0 + SLOT_CLEARANCE, FOOT_H + 5)
    ur0 = FOOT_D - FOOT_BACK + RAIL_Y_BACK - RAIL_W   # rail front edge in u
    hole = box(ur0 - 0.2, RAIL_Z0 - 0.15, ur0 + RAIL_W + 0.2, RAIL_Z0 + 3.0 + 0.25)
    assert sw > 0
    return e.difference(slot).difference(hole).buffer(0)


def foot_pose(s):
    x_left = s * FOOT_X - 1.5
    return Pose((x_left, -(FOOT_D - FOOT_BACK), 0.0), (90, 0, 90))


# ------------------------------------------------------------------ notes
NOTES_HEAD = """Niche-list kit (multi-pet memorial arch). One birch arch, one walnut band, two slot-in feet, a tile rail and
one tile per pet. Everything is 3 mm: no finger joints, no hardware beyond a glue sachet and felt dots.

**Art:** the dog and cat silhouettes are Codex drawings traced with `trace_art.py`
(`08_Tools/keepsake_gen/art/all-our-pets-arch/dog.png`, `cat.png`), drawn from the concept close-ups. The
headline is set on an arc letter by letter (Outfit SemiBold, thickened to >= 3.6 mm strokes).

**How the tiles are held:** each tile has two 10 mm tabs. The rail (threaded through a hole in each foot) has 6
slots at 50 mm pitch; two tiles use the inner 4 slots (centred, as in the concept), three tiles use all 6. The tabs
pass through the rail and stand on the table, so the rail only locates them; the tiles lean back on the arch.
Capacity: 3 tiles. A 4th pet needs a second arch.

**Add-on tiles (no manual steps):** `all-our-pets-arch-tile` is its own product with the same generator: the
order form gives PET (dog | cat), NAME and YEARS, and the files are written by `run_kits.py` (or the batch CSV
route). Pololu cuts and engraves it and ships it in a rigid mailer. The customer drops it into the free slots.

**Vendor split:** the walnut band goes to **Ponoko** (solid walnut 3.2 mm, cut + engrave the headline); every
birch part (arch, 2 feet, rail, tiles) goes to **Pololu** on one 3 mm birch sheet (cut + engrave the tiles).
Pololu packs both with the glue sachet. `costing.py` prices walnut at its Pololu hardwood estimate.

**Differences from the concept / decisions:** tiles are 98 x 62 mm (concept ~117 x 60) so three fit on the rail;
the kit ships two, centred, so a little more window shows at the sides than in the concept. The arch is 3 mm
birch (concept edge looks 6 mm) and the band is 3.2 mm walnut: both chosen to hold the price. No stain or finish.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the walnut band (headline) | Ponoko | Solid walnut 3.2 mm; ships to Pololu (packer) |
| Cut the arch, 2 feet, rail; cut + engrave the pet tiles | Pololu | One birch 3 mm sheet, one engrave job |
| Glue sachet + 4 felt dots | Hardware supplier, drop-shipped to the packer | Catalog items |
| Pack band + birch parts + bag + instruction card | Pololu (packer) | |
| Per-order tile text (pet type, name, years) | Web order form -> `run_kits.py` | No hand work: the form writes PETS and re-runs the generator |
| Add-on tile orders | Pololu, rigid mailer | Same generator, product `all-our-pets-arch-tile` |
| Glue the band, slot the feet, thread the rail, drop in the tiles | Customer (10 min + glue time) | |

Andrew's hands: none once the order form drives the generator (today: paste the names and run one command).
"""


# ------------------------------------------------------------------ products
def tile_positions(n):
    if n == 2:
        return [-50.0, 50.0]
    if n == 3:
        return [-100.0, 0.0, 100.0]
    if n == 1:
        return [-50.0]
    raise ValueError("the rail holds 1-3 tiles")


@product
def all_our_pets_arch(pets=None, headline=HEADLINE):
    pets = pets or PETS
    ta, tb = T(ARCH), T(BAND)
    arch = Part("arch", ARCH, arch_shape(), poses=[upright(-W / 2, 0.0, 0.0)],
                note="Birch 3 mm, cut only: arch with window and two cross-lap slots for the feet.")
    band = Part("band_walnut", BAND, band_shape(), engrave=band_engraving(headline),
                poses=[upright(-W / 2, -ta, 0.0)],
                note=f"Walnut 3.2 mm: \"{headline}\" engraved on an arc; glued onto the arch.")
    feet = Part("foot", ARCH, foot_shape(), poses=[foot_pose(-1), foot_pose(1)],
                note="Birch 3 mm x2: quarter-round foot, cross-lap slot for the arch, hole for the tile rail.")
    rail = Part("tile_rail", ARCH, rail_shape(),
                poses=[flat(-RAIL_LEN / 2, RAIL_Y_BACK - RAIL_W, RAIL_Z0)],
                note="Birch 3 mm: threads through both feet; 6 tab slots (2 tiles: inner 4, 3 tiles: all 6).")
    xs = tile_positions(len(pets))
    tiles = [make_tile(i, k, n, y, x) for i, ((k, n, y), x) in enumerate(zip(pets, xs))]
    names = " / ".join(f"{n} {y}" for _, n, y in pets)
    summary = (f"\"All our pets\" memorial arch, {W:.0f} x {HT:.0f} mm ({W / 25.4:.1f} x {HT / 25.4:.1f} in), stands "
               f"on two slot-in feet: a birch arch with a walnut band engraved \"{headline}\" and a row of birch "
               f"name tiles, each with a dog or cat silhouette ({names}). Holds up to 3 tiles; extra tiles are an "
               f"add-on.")
    prod = Product(
        SLUG, "All Our Pets Memorial Arch", PRICE, "memorial", summary, [arch, band, feet, rail] + tiles,
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x wood glue sachet (5 ml)", "4 x clear felt / bumper dots 8 mm (under the feet)"],
        assembly=[
            "Lay the birch arch face up. Spread a thin layer of glue on the back of the walnut band, line its outer "
            "edge up with the arch (an even birch border all round) and press. Lay a book on it for an hour.",
            "Stick a felt dot under each end of both feet.",
            "Slide the two feet onto the ends of the tile rail (rail through the rectangular holes, the slots "
            "towards the tall back edge of the feet).",
            "Stand the arch up and lower it into the slots at the top of the feet: the slot at each end of the arch "
            "slides over the foot's slot until the bottom edges meet. The rail now sits just in front of the arch.",
            "Drop each name tile into the rail, tabs down, engraved side facing out: two tiles use the four middle "
            "slots, three tiles use all six. Lean the tiles back against the arch.",
            "Adding a pet later? Order an extra tile with the name and years and drop it in.",
        ],
        sample_text=f"{headline} / " + " / ".join(f"{k}: {n} {y}" for k, n, y in pets),
        personalization="Per tile: PET (dog | cat), NAME (up to ~8 letters at full size) and YEARS (e.g. 2009-2022). "
                        "2 tiles included; up to 3 on the rail. Extra tiles: add-on product all-our-pets-arch-tile.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    notes, _, _ = H.profit_notes(prod, PRICE, "niche list: multi-pet memorial pieces typically US$35-65", box=BOX,
                                 hw_note="(glue sachet, felt dots) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


@product
def all_our_pets_arch_tile(kind="dog", name="MAX", years="2015-2026"):
    t = make_tile(0, kind, name, years, 0.0)
    t.name = f"tile_{name.lower()}"
    prod = Product(
        ADDON_SLUG, "All Our Pets Arch - Extra Name Tile", ADDON_PRICE, "memorial",
        f"Extra name tile for the All Our Pets memorial arch, {TW:.0f} x {TH:.0f} mm birch with a {kind} silhouette "
        f"and \"{name}\" / \"{years}\". Drops into the arch's tile rail (up to 3 tiles).",
        [t], camera="front_3q", stand="table", priority=2,
        hardware=[],
        assembly=["Drop the tile into two free slots of the rail, tabs down, and lean it back against the arch."],
        sample_text=f"{kind}: {name} {years}",
        personalization="PET (dog | cat), NAME and YEARS.",
    )
    prod._hw_cost = ADDON_HW
    notes, _, _ = H.profit_notes(prod, ADDON_PRICE, "add-on to the US$79 arch", box=ADDON_BOX, hw_note="")
    prod.process_notes = ("Add-on tile for `all-our-pets-arch`. Birch 3 mm, cut + engrave at Pololu, rigid mailer. "
                          "Same generator as the kit's tiles.\n\n" + notes)
    return prod
