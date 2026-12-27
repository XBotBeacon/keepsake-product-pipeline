"""Round-9 profit kit 77: engraved neighbourhood map plaque ("WHERE IT ALL BEGAN").

Concept: 09_Ideabook/concepts/round9/77-engraved-map-plaque.png (round9/PROMPT.md concept 77).
REBUILT 2026-10-30 (audit 77: "a procedural grid with fake oval neighbourhoods; it reads as a doodle, not a
map; never sell the procedural version"). Old module: _replaced/kit_engraved_map_plaque_pre_rebuild.py.

ONE laser part: a solid walnut 3.2 mm plaque, 10 x 8 in, engraved on its front face with a street map, a
heart on the special spot and the caption. It hangs from a bought self-adhesive sawtooth hanger.

The map
-------
SAMPLE (listing photo): an invented, stylised city drawn by Codex as black-on-white line art
(art/engraved-map-plaque/citymap.png -> trace_art.py): a meandering river with islands and 5 bridges, two
freeways with cloverleaf interchanges, an arterial grid and dense residential streets (old-town grids by the
river, suburban loops and cul-de-sacs outside), parks with ponds. No real place, no map data.

PER ORDER the map art is replaced, two ways (see process_notes):
  * `engraved_map_plaque(map_art="engraved-map-plaque/orders/<id>")` - a traced PNG of the customer's real
    streets rendered in the same line weights (the normal route), or
  * `engraved_map_plaque(streets=[{"pts": [(u, v), ...], "cls": "minor|arterial|highway|bank"}, ...])` -
    vector polylines in 0..1 window units, buffered to the line weights in WIDTH.
The procedural street generator of the old kit is gone (the audit ruled it unsellable).
"""
import json

from shapely.geometry import LineString, box
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product
from trace_art import art

SLUG = "engraved-map-plaque"

# ------------------------------------------------------------------ personalisation
CAPTION = "WHERE IT ALL BEGAN — 36.1699° N, 115.1398° W"
HEART_UV = (0.58, 0.40)          # heart position in the map window (0..1)
SAMPLE_ART = "engraved-map-plaque/citymap"
FONT = "serif"
PRICE = 155

# ------------------------------------------------------------------ sizes (mm)
W, H = 254.0, 203.0              # 10 x 8 in plaque (Ponoko walnut: fits 295 x 508)
R_CORNER = 3.0
MAT = "walnut_3"
MW, MH = 222.0, 142.0            # map window (same 1.56 aspect as the drawing)
MX0, MY0 = (W - MW) / 2, 41.0
MX1, MY1 = MX0 + MW, MY0 + MH
CAP_Y, CAP_H = 21.0, 6.0         # caption baseline and cap height
WIDTH = {"minor": 0.5, "arterial": 1.0, "highway": 1.8, "bank": 1.4}   # vector route line weights
HEART_W = 12.0
HW_COST = 1.20                   # ESTIMATE: 1 self-adhesive sawtooth hanger + 4 bumper pads


def load_streets_json(path):
    """Read [{"pts": [[u, v], ...], "cls": "minor"}, ...] (u, v in 0..1) from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return [{"pts": [tuple(p) for p in s["pts"]], "cls": s.get("cls", "minor")} for s in json.load(f)]


def map_geom(map_art=SAMPLE_ART, streets=None):
    window = box(MX0, MY0, MX1, MY1)
    if streets is not None:
        lines = []
        for s in streets:
            pts = [(MX0 + u * MW, MY0 + v * MH) for u, v in s["pts"]]
            if len(pts) >= 2:
                lines.append(LineString(pts).buffer(WIDTH.get(s.get("cls", "minor"), 0.5) / 2, quad_segs=3))
        g = unary_union(lines)
    else:
        g = art(map_art, width=MW, height=MH, cx=(MX0 + MX1) / 2, cy=(MY0 + MY1) / 2)
        g = G.drop_small_holes(g, 0.6)
    return g.intersection(window)


def build(caption=CAPTION, map_art=SAMPLE_ART, streets=None, heart_uv=HEART_UV):
    hx, hy = MX0 + heart_uv[0] * MW, MY0 + heart_uv[1] * MH
    roads = map_geom(map_art, streets).difference(G.circle(hx, hy, HEART_W * 0.95))
    heart = G.heart(hx, hy, HEART_W)
    cap = G.text(caption, FONT, CAP_H, W / 2, CAP_Y, "center", 0.9, max_w=MW)
    return dict(plaque=G.rrect(W, H, R_CORNER), eng=unary_union([roads, heart, cap]).buffer(0), roads=roads)


NOTES = (
    "REBUILT 2026-10-30 (audit 77: procedural grid with fake oval neighbourhoods, a doodle, not a map). The "
    "sample map is now a traced Codex drawing of an invented, stylised city (art/engraved-map-plaque/"
    "citymap.png -> trace_art.py; no real place, no map data, no network): a meandering river with two "
    "islands and five bridges, two freeways crossing with cloverleaf interchanges, an irregular arterial "
    "grid, dense old-town street grids along the river, suburban loops and cul-de-sacs, parks with ponds. "
    "Street hierarchy as engraved: freeways ~2 mm, arterials ~1 mm, residential ~0.5 mm, river banks "
    "~1.5 mm. Water and parks are left as bare walnut (no filled areas).\n\n"
    "**How per-order maps are made (no procedural streets).** Same look, real streets: (1) the order form "
    "takes an address or the coordinates and a zoom (default ~3 x 2 km); (2) a script crops OpenStreetMap "
    "data (a monthly regional extract kept on disk, e.g. a Geofabrik state .pbf read with pyrosm/osmium; "
    "OSM is ODbL, so the listing credits '(c) OpenStreetMap contributors') to the window and classes the "
    "ways: motorway/trunk -> freeway, primary/secondary/tertiary -> arterial, residential/service/"
    "unclassified -> residential, water polygons -> bank outlines; (3) it renders them black-on-white at "
    "10 px/mm in the line weights above (PIL), saves `art/engraved-map-plaque/orders/<order>.png`, runs "
    "`trace_art.py` on it and calls `engraved_map_plaque(map_art='engraved-map-plaque/orders/<order>', "
    "caption=..., heart_uv=...)`, or skips the raster and passes the classed polylines as `streets=` "
    "(vector route, same WIDTH table). The heart goes on the customer's point. Andrew checks the proof "
    "(about 5 min) until the script is trusted. The script is not built yet; the sample map is only for "
    "the listing.\n\n"
    "DIFFERS FROM THE CONCEPT: the map window is 222 x 142 mm on a 10 x 8 in plaque instead of an edge-to-edge map on a larger board "
    "(cost, below), and the plaque is 3.2 mm solid walnut, not a thick board.\n\n"
    "{COST}\n\n"
    "**Vendor split.** Everything at Ponoko (solid walnut 3.2 mm, cut + engrave): Pololu has no walnut. One "
    "part, one vendor; the hanger bag from a hardware supplier.\n\n"
    "## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
    "| Cut and engrave the plaque, pack flat with the hanger bag | Fabricator (Ponoko) |\n"
    "| Sawtooth hanger + bumper pads (pre-counted bag) | Hardware supplier, drop-shipped to the fabricator |\n"
    "| Per-order map: run the OSM-extract script, check the proof, send the SVG | Andrew (about 5 min once "
    "the script exists; ~20 min by hand in QGIS until then) |\n"
    "| Stick on the hanger and pads, hang | Customer |\n\n"
    "No finishing by us: walnut comes off the laser finished; an optional oil wipe is the customer's choice.")

COST_NOTE = (
    "Price $155 (was $129) is a guess: custom engraved wood city-map plaques sell about $70-200 on Etsy, "
    "walnut ones near the top. Cost (ESTIMATE, COSTING.md method via r12_corp.cost_per_unit, batch of 10): "
    "walnut 3.2 plaque material + 36 in of cut $10.47 + engraving 54.4 sq in $54.43 (the map is billed on its "
    "full 222 x 142 mm window: a convincing street map covers ~25 % of it, above the 1/6 coverage where the "
    "6x-inked cap helps; plus caption and heart) + hanger bag $1.20 + kit box $4 + card fee $4.80 = $74.90 "
    "per kit, **51.7% margin at $155** (the old $129 relied on 0.2 mm hairline streets billed at 6x their ink; "
    "this map at $129 would be ~42%). Cost pass first: walnut 6.4 -> 3.2 (-$6), plaque 12 x 9 -> 10 x 8 in "
    "and the map window 269 x 173 -> 222 x 142 mm (-$24); then the price rise. Get a Ponoko quote for the "
    "residential streets as vector-scored lines: if scoring is billed by length, the price can go back to "
    "~$129.")


@product
def engraved_map_plaque(caption=CAPTION, map_art=SAMPLE_ART, streets=None, heart_uv=HEART_UV):
    g = build(caption, map_art, streets, heart_uv)
    t = T(MAT)
    parts = [
        Part("map_plaque", MAT, g["plaque"], engrave=g["eng"], poses=[upright(-W / 2, 0.0, 0.0)],
             note="The whole product: walnut plaque, street map, heart and caption engraved on the top (front) "
                  "face. Raster-engrave the map as drawn (streets ~0.5 / 1 / 2 mm)."),
    ]
    comps = [Component("bumper_pads", "cyl", (4.0, 1.0), "rubber",
                       [Pose((x, 0.0, z), (-90, 0, 0)) for x in (-W / 2 + 15, W / 2 - 15) for z in (15.0, H - 15)])]
    summary = (f"Engraved street-map wall plaque, {W:.0f} x {H:.0f} x {t:.1f} mm (10 x 8 in): one solid walnut "
               f"plaque with a {MW:.0f} x {MH:.0f} mm city street map (river, bridges, freeways, neighbourhood "
               f"streets), a heart on the special spot and the caption \"{caption}\".")
    prod = Product(
        SLUG, "Engraved Neighbourhood Map Plaque", PRICE, "plaque", summary, parts, components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "1 x self-adhesive sawtooth picture hanger (about 45 mm), stuck centred 15 mm below the top edge",
            "4 x clear self-adhesive bumper pads 8 mm (back corners, keep it off the wall)",
        ],
        assembly=[
            "Wipe the back of the plaque with a dry cloth (no oil or dust under the tape).",
            "Peel the sawtooth hanger and press it on the back, centred left to right, 15 mm below the top "
            "edge, teeth pointing down. Hold firm pressure for 30 seconds.",
            "Stick a bumper pad on each back corner.",
            "Hang it on a nail or picture hook at eye level. Let the adhesive cure for an hour before hanging if "
            "you can.",
        ],
        sample_text=caption,
        personalization="Caption line (words + coordinates), the map (the customer's real streets, rendered and "
                        "traced per order: map_art=..., or streets=[...]) and the heart position heart_uv.",
        process_notes=NOTES.replace("{COST}", COST_NOTE),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {}
    prod._max_dim_mm = max(W, H)
    return prod
