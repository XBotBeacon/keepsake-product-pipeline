"""Profit kit (round 9, #84): 4 round birch coordinate coasters with engraved city scenes, in a walnut holder.

Concept: 09_Ideabook/concepts/round9/84-coordinates-coaster.png (round9/PROMPT.md concept 84).
REBUILT 2026-10-29 (audit 84: "the skylines ARE the product; the kit dropped them, leaving text only on pale
maple and a plain slot holder"). Old module: _replaced/kit_coordinate_coasters_pre_rebuild.py.

  coasters  4 x birch 6 mm discs, 95 mm, each engraved (top face) with the city name, its coordinates on
            one line, and a city / landscape scene band across the lower half: a traced Codex drawing per
            city (art/coordinate-coasters/<city>.png -> trace_art.py), bold woodcut-style silhouettes.
  holder    BOUGHT solid walnut coaster holder with one slot (Component, not laser cut).
  backing   4 bought self-adhesive cork discs.

CITIES is the parameter: a list of (name, coordinates[, scene]) - 4 entries for the standard set. `scene`
picks a drawing from SCENES (default: the drawing named after the city, else the generic mountain scene).
World: holder centred on x = -95, coasters lying on the table to its right; mm.
"""
import os

from shapely import affinity
from shapely.ops import unary_union

import geom as G
from builders import T, flat
from model import Component, Part, Pose, Product
from products import product
from trace_art import ART_DIR, art

SLUG = "coordinate-coasters"
CITIES = [
    ("VEGAS", "36.1699° N, 115.1398° W"),
    ("AUSTIN", "30.2672° N, 97.7431° W"),
    ("DENVER", "39.7392° N, 104.9903° W"),
    ("BOISE", "43.6150° N, 116.2023° W"),
]
GENERIC_SCENE = "boise"          # mountains + pines: the fallback for a city with no drawing yet
PRICE = 89
MAT = "birch_3"
D = 95.0                         # coaster diameter (3.75 in)
BAND_W, BAND_TOP = 72.0, 47.0    # scene band width and top edge (disc coords, centre at 47.5)
HOLDER_W, HOLDER_D, HOLDER_H = 110.0, 34.0, 28.0   # bought holder ~4-3/8 x 1-3/8 x 1-1/8 in
SLOT_W, SLOT_DEPTH = 15.0, 18.0                     # one slot for the 4 coasters (4 x 3 + clearance)
HW_COST = 7.20   # ESTIMATE: walnut single-slot coaster holder $6.00, 4 cork discs 90 mm $1.00, bag $0.20
tC = T(MAT)


def scene_key(name, scene=None):
    key = (scene or "".join(ch for ch in name.lower() if ch.isalnum()))
    path = os.path.join(ART_DIR, "coordinate-coasters", key + ".json")
    return key if os.path.exists(path) else GENERIC_SCENE


def scene(key):
    """Traced city scene, BAND_W wide, top edge at BAND_TOP, clipped to the disc (3.5 mm margin)."""
    g = art(f"coordinate-coasters/{key}", width=BAND_W, cx=D / 2, cy=0.0)
    g = affinity.translate(g, 0, BAND_TOP - g.bounds[3])
    g = G.drop_small_holes(g.buffer(0.12).buffer(-0.12), 1.0)
    return g.intersection(G.circle(D / 2, D / 2, D / 2 - 3.5, 96))


def coaster_engrave(name, coords, scene_name=None):
    """Concept layout: city name, coordinates on one line, scene band across the lower half."""
    c = D / 2
    title = G.text(name, "serif_bold", 9.5, c, c + 18.0, "center", 1.2, max_w=62)
    sub = G.text(coords, "serif", 4.0, c, c + 7.5, "center", 0.25, max_w=74)
    return unary_union([title, sub, scene(scene_key(name, scene_name))])


NOTES = (
    "Profit-designed round 9 kit. REBUILT 2026-10-29 (audit 84: the skylines are the product; text-only maple "
    "discs at $75). Each coaster now carries the concept's engraved scene band: four traced Codex drawings "
    "(art/coordinate-coasters/vegas|austin|denver|boise.png -> trace_art.py) in a bold woodcut style - "
    "VEGAS desert ridges, hotel towers, a small dome and the needle observation tower with shrubs; AUSTIN "
    "towers, capitol dome and the multi-arch river bridge with trees and ripples; DENVER snowy range over a "
    "compact downtown in pines; BOISE mountains over a small valley town in pines. The layout follows the "
    "picture: bold serif city name, the coordinates on one line, scene band across the lower half, clipped "
    "to the disc. Maple -> Baltic birch 3 mm (Pololu stock), whose laser-darkened edge gives the concept's "
    "dark rim.\n\n"
    "DIFFERS FROM THE CONCEPT: the picture's scenes are fine pen sketches with hatching; at 72 mm wide and "
    ">= 2 mm strokes they are drawn as simpler silhouettes (fine sketch lines vanish on birch). Coordinates "
    "4 mm caps (one line, as pictured). The holder is a bought single-slot walnut block, not the picture's "
    "open box.\n\n"
    "Per-order cities: the four scenes are a starting library. A city without a drawing gets the generic "
    "mountains-and-pines scene (`boise`) today; a new city's drawing is one Codex run (PROMPT.md in the art "
    "folder, ~2 min) + `trace_art.py`, then it is in the library for every later order.\n\n"
    "Price $89 (was $75) is a guess: engraved city-skyline coaster sets of 4 with a holder sell ~$45-90 on "
    "Etsy; four different personalised cities with coordinates sit at the top. Cost (ESTIMATE, COSTING.md "
    "method via r12_corp.cost_per_unit, batch of 10): birch 3 mm discs + 47 in of cut $8.48 + engraving "
    "21.9 sq in $21.93 (four 72 mm scene bands + titles, billed by bounding box) + holder and cork $7.20 + "
    "kit box $4 + card fee $2.88 = $44.49 per set, **50.0% margin at $89** (the new art at the old $75: "
    "~42%). Cost pass first: 6 mm -> 3 mm birch and the bands cut from 84 to 72 mm wide (-$10), then the "
    "price rise.\n\n"
    "**Vendor split.** All laser work at Pololu (Baltic birch 3 mm, cut + engrave, its own stock): one "
    "vendor. Walnut holders and cork discs from a hardware/wholesale supplier, drop-shipped to Pololu.\n\n"
    "## Fulfilment / touch points\n\n"
    "| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut and engrave the 4 birch discs, pack with the cork discs and holder | Fabricator (Pololu) "
    "| Birch left raw; no finish by us |\n"
    "| Walnut holders and cork discs | Hardware supplier | Drop-ship to the fabricator in bulk |\n"
    "| Stick the cork on, oil if wanted | Customer | 2 minutes |\n"
    "| Per-order cities into the SVGs (and a new scene drawing for a new city) | Andrew | A web form that "
    "fills CITIES and re-runs `python run_kits.py coordinate-coasters` removes most of it; new cities stay a "
    "~5 min Codex + trace job |\n")


@product
def coordinate_coasters(cities=None):
    cities = cities or CITIES
    disc = G.circle(D / 2, D / 2, D / 2, 96)
    hx = -95.0                                   # holder centre x
    parts = []
    # coaster 1 stands in the holder, the rest lie on the table (as in the concept picture)
    lying = [(-60.0, -92.0), (52.0, -78.0), (0.0, -190.0)]
    for i, city in enumerate(cities):
        name, coords = city[0], city[1]
        sc = city[2] if len(city) > 2 else None
        if i == 0:
            pose = Pose((hx - D / 2, SLOT_W / 2 - 1.0, HOLDER_H - SLOT_DEPTH), (90, 0, 0))
        else:
            lx, ly = lying[i - 1]
            pose = flat(lx - D / 2, ly - D / 2, 1.5)          # on its cork disc
        slug = "".join(ch for ch in name.lower() if ch.isalnum())
        parts.append(Part(f"coaster_{i + 1}_{slug}", MAT, disc, engrave=coaster_engrave(name, coords, sc),
                          poses=[pose],
                          note=f"{name} / {coords}, scene '{scene_key(name, sc)}'. Engraved on the top face; "
                               "cork disc goes on the back."))
    # bought holder: base block with one slot (3 boxes so the slot shows)
    wall = (HOLDER_D - SLOT_W) / 2
    y0 = -HOLDER_D / 2
    comps = [
        Component("holder_walnut_base", "box", (HOLDER_W, HOLDER_D, HOLDER_H - SLOT_DEPTH), "walnut",
                  [Pose((hx - HOLDER_W / 2, y0, 0))]),
        Component("holder_walnut_front", "box", (HOLDER_W, wall, SLOT_DEPTH), "walnut",
                  [Pose((hx - HOLDER_W / 2, y0, HOLDER_H - SLOT_DEPTH))]),
        Component("holder_walnut_back", "box", (HOLDER_W, wall, SLOT_DEPTH), "walnut",
                  [Pose((hx - HOLDER_W / 2, y0 + wall + SLOT_W, HOLDER_H - SLOT_DEPTH))]),
        Component("cork_disc", "cyl", (45.0, 1.5), "hardboard",
                  [Pose((lx, ly, 0)) for lx, ly in lying[:len(cities) - 1]]),
    ]
    names = ", ".join(c[0] for c in cities)
    summary = (f"Set of {len(cities)} round birch coasters, {D:.0f} mm ({D / 25.4:.2f} in) x {tC:.0f} mm, each "
               f"engraved with a city scene, the city name and its coordinates ({names}), cork-backed, in a "
               f"bought single-slot solid walnut holder {HOLDER_W:.0f} x {HOLDER_D:.0f} x {HOLDER_H:.0f} mm.")
    prod = Product(
        SLUG, "Coordinate Coasters (set of 4)", PRICE, "home", summary, parts, components=comps,
        camera="top_3q", priority=1,
        hardware=[
            f"1 x solid walnut coaster holder, single slot {SLOT_W:.0f} mm wide x {SLOT_DEPTH:.0f} mm deep, about "
            f"{HOLDER_W:.0f} x {HOLDER_D:.0f} x {HOLDER_H:.0f} mm (bought, wholesale coaster-holder blank; "
            "no laser work)",
            f"{len(cities)} x self-adhesive cork disc 90 mm (2 mm)",
        ],
        assembly=[
            "Peel each cork disc and press it centred onto the plain back of a coaster.",
            "Stand the coasters in the walnut holder (the slot takes all four).",
            "Optional: wipe the coasters with a food-safe board oil or beeswax before use.",
        ],
        sample_text=" / ".join(f"{c[0]} {c[1]}" for c in cities),
        personalization="CITIES: up to 4 (name, coordinates[, scene]) entries; names up to ~8 letters at full "
                        "size, coordinates in the form 36.1699° N, 115.1398° W. Scenes: vegas, austin, denver, "
                        "boise (mountains + pines, also the default for any other city).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = 330.0
    return prod
