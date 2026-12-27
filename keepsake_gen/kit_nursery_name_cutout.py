"""Profit kit (round 14, #168): nursery name cut-out, a large script name "Olivia" cut from walnut as ONE piece.

2026-10-29 AUDIT FIX (AUDIT_5 #166): the i-dots sat on thin necks and looked like lollipops; they are now MERGED
into their stems (each dot is dropped until it overlaps the top of its stem by 1.5 mm and the join is filleted),
so an "i" reads as one stroke with a round head and there is no fragile neck. The font still goes through
geom.FONTS["script_bold"] (Segoe Script Bold, a Windows font): the licence fix is the planned one-line FONTS swap
to an open-licence script (shared file, not edited here). Walnut 6.4 stays, from Ponoko.
Backup: _replaced/kit_nursery_name_cutout_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 168 (built from the text): a large cut-out script name in
walnut ply (one connected piece), above a crib.

  name  x1, walnut 6.4, the name in geom.FONTS "script_bold" at 104 mm cap height, made one piece by
        cutout_merged() (this module; r14_family.cutout_word with the dots merged into the stems): letters pulled
        together so the joining strokes overlap, i/j dots fused onto their stems, any gap left bridged; every web
        checked >= 2 mm. No backer board, no engraving.
  hanging 4 pairs of removable picture-hanging strips (bought).

Different from the catalog `nursery-sign` (a 406 mm square blush plaque with a printed/engraved script name and
wreath): this kit is the cut-out name alone, no board.

NAME is the parameter. Per-name batch:
    python kit_nursery_name_cutout.py --csv names.csv [--name oct-orders]     # columns: name [, order_id]
World: name on the wall plane y = 0 above a crib rail, front toward -Y, mm.
"""
import math
import sys

from shapely import affinity
from shapely.geometry import MultiPolygon
from shapely.ops import nearest_points, unary_union

import geom as G
import r12_corp as R
import r14_family as F
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "nursery-name-cutout"
NAME = "Olivia"
FONT = "script_bold"
CAP = 104.0                  # cap height, mm (whole word ~110 mm tall; descenders add more)
MAX_W = 440.0                # under 450 mm keeps the standard $4 kit box (COSTING.md)
MAT = "walnut_6"
t = T(MAT)
PRICE = 69.0
HW_COST = 0.90               # ESTIMATE: 4 pairs of removable picture-hanging strips (bulk)
BOX = 4.0                    # COSTING.md kit box + card (flat 18 x 6 in mailer; the part is under 450 mm)


DOT_SINK = 1.5               # how far an i/j dot is pushed into the top of its stem (mm)


def cutout_merged(text, font_key=FONT, height=CAP, web=F.MIN_WEB, max_w=None):
    """r14_family.cutout_word, except that i / j dots are MERGED into their stems (AUDIT_5 #166: dots on thin
    necks read as lollipops). Returns one Polygon, left end at x = 0, baseline at y = 0."""
    overlap = 0.07 * height
    g = G.text(text, font_key, height, 0.0, 0.0, "left", tracking=-overlap)
    if max_w and g.bounds[2] - g.bounds[0] > max_w:
        k = max_w / (g.bounds[2] - g.bounds[0])
        g = affinity.scale(g, k, k, origin=(0, 0))
        height *= k
    if F.thin_spots(g, web) > 0.02 * g.area:
        g = g.buffer(web * 0.35, quad_segs=6)
    g = g.buffer(web * 0.75, quad_segs=6).buffer(-web * 0.75, quad_segs=6)
    g = G.drop_small_holes(g, 4 * web * web)
    pieces = sorted(G.polys(g), key=lambda q: -q.area)
    if len(pieces) > 1:
        bw = max(web * 1.6, 0.045 * height)
        avg = sum(q.area for q in pieces) / max(len(text), 1)
        keep = []
        for q in pieces[1:]:
            if q.area < 0.25 * avg:                       # a dot: drop it INTO the stroke under it
                body = unary_union([r for r in pieces if r is not q])
                a, b = nearest_points(q, body)
                d = math.hypot(b.x - a.x, b.y - a.y) or 1.0
                k = (d + DOT_SINK) / d
                q = affinity.translate(q, (b.x - a.x) * k, (b.y - a.y) * k)
            keep.append(q)
        g = unary_union([pieces[0]] + keep)
        g = g.buffer(web * 0.9, quad_segs=8).buffer(-web * 0.9, quad_segs=8)   # fillet dot-to-stem joins
        for _ in range(len(text) + 4):                    # letters still loose: short bridges
            ps = sorted(G.polys(g), key=lambda q: -q.area)
            if len(ps) == 1:
                break
            g = unary_union([g, F._bridge(ps[-1], unary_union(ps[:-1]), bw)])
        g = g.buffer(web * 0.5, quad_segs=6).buffer(-web * 0.5, quad_segs=6)
    g = G.drop_small_holes(g, 4 * web * web).buffer(0)
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda q: q.area)
    g = affinity.translate(g, -g.bounds[0], 0.0)
    rep = F.check_cutout(g, web)
    if not rep["ok"]:
        raise ValueError(f"cutout_merged({text!r}): " + "; ".join(rep["problems"]))
    return g


def name_shape(name=NAME):
    """(shape with lower-left at 0, 0, cap-height scale fit)."""
    g = cutout_merged(name, FONT, CAP, max_w=MAX_W)
    nat = G.text(name, FONT, CAP, 0.0, 0.0, "left", tracking=-0.07 * CAP)   # same overlap as cutout_word
    w = nat.bounds[2] - nat.bounds[0]
    minx, miny = g.bounds[0], g.bounds[1]
    return affinity.translate(g, -minx, -miny), min(1.0, MAX_W / w) if w else 1.0


def name_part(name=NAME, poses=None):
    s, fit = name_shape(name)
    return Part(f"name_{R.tag(name) or 'x'}", MAT, s, poses=poses or [Pose()],
                note=f"Walnut 6.4 cut-out script name '{name}', ONE piece (letters overlap or are bridged, i-dots merged "
                     "into their stems). Cut only, no engraving. Good face up."), fit


NOTES_HEAD = """Profit-designed round 14 kit: ONE laser part, no engraving, no backer. The name is cut from solid walnut 6.4 mm in a bold script (the `script_bold` key in geom.FONTS) and made into a single piece by `cutout_merged` (this module):
- each letter is pulled ~7.3 mm into the one before it, so the joining strokes overlap instead of kissing;
- gaps and necks narrower than 2 mm are closed, and counters under 16 mm2 are filled (they would only char);
- the i/j dots are MERGED into their stems (pushed 1.5 mm into the stem top, join filleted);
- any letter still loose gets a short bridge to its nearest neighbour;
- the result is checked: 1 piece, minimum web >= 2 mm.

**AUDIT FIX 2026-10-29 (AUDIT_5 #166).** (1) The i-dots used to float ~6.6 mm above their stems on 3.2 mm necks, which read as lollipops and were the fragile point of the part. They are now fused into the stems, so each "i" is one stroke with a round head: no neck to snap. (2) **Font licence:** the script is still `geom.FONTS["script_bold"]`, which points at Segoe Script Bold (a Windows system font, not licensed for commercial cutting). The fix is the planned one-line swap of that FONTS entry to an open-licence (OFL) connected script; geom.py is a shared file, so it is not edited here, and no other font file is loaded directly. **Do not sell until that swap is done** and this kit is re-run (`python run_kits.py nursery-name-cutout`); the dot-merging works for any script. (3) Material unchanged: solid walnut 6.4.

**Vendor split:** the one part goes to **Ponoko** (solid walnut 6.4 mm; Pololu has no walnut; the 440 mm name fits Ponoko's 295 x 508 mm walnut limit). One vendor; strips drop-shipped.

Material and price decision: walnut 6.4 at $69 gives 52.9% at batch 10. The same name in walnut 3.2 would cost ~$9 less (cut length is the driver: ~80 in of outline) and reach ~53% at $59, but the thin script necks are much more fragile in 3.2 mm at this size, so 6.4 is the default. The width is held under 450 mm so the standard $4 kit box applies (a 480 mm version needs the $7 box and drops to ~46% at $69).

Related catalog item: `nursery-sign` (site catalog) is a 16 in square plaque with the name on a board. This kit is the cut-out name alone, so it is a different product (and listing).

Test cut for Andrew: cut "Olivia" once and check the joins between letters (the narrowest webs are >= 2 mm by the check) do not crack when the strips are pressed on.

Safety: above a crib, use only the removable strips supplied (no nails or screws that could drop into the crib) and hang it out of the child's reach; the README and the card say so.

Longer names: the word is shrunk to fit 440 mm (keeps the standard kit box). The CSV batch flags names shrunk below 85% (cap under ~88 mm).
"""

TOUCH = [
    ("Cut the name (walnut 6.4), bag it with the strips and a card, ship flat", "Fabricator (Ponoko)",
     "One material, no engraving, no finish"),
    ("Picture-hanging strips", "Hardware supplier, drop-shipped to the fabricator", "Stock item"),
    ("Per-order name into the SVG", "Andrew",
     "`python kit_nursery_name_cutout.py --csv names.csv` writes one SVG + DXF per name; an order form that writes the "
     "CSV removes this step"),
    ("Optional oil finish, hang on the wall", "Customer", ""),
]


@product
def nursery_name_cutout(name=NAME):
    s, fit = name_shape(name)
    w = s.bounds[2]
    h = s.bounds[3]
    z0 = 260.0                                   # sign bottom above the floor-level crib rail top
    part, _ = name_part(name, [upright(-w / 2, 0.0, z0)])
    # crib (render props): top rail and spindles below the sign, against the wall
    rail_w = w * 1.15
    comps = [Component("crib_top_rail", "box", (rail_w, 40.0, 22.0), "cream", [Pose((-rail_w / 2, -120.0, 120.0))])]
    n = 13
    for i in range(n):
        x = -rail_w / 2 + 20 + i * (rail_w - 40) / (n - 1)
        comps.append(Component(f"crib_spindle_{i:02d}", "box", (14.0, 14.0, 120.0), "cream",
                               [Pose((x - 7, -107.0, 0.0))]))
    comps.append(Component("crib_bottom_rail", "box", (rail_w, 34.0, 24.0), "cream", [Pose((-rail_w / 2, -117.0, -24.0))]))
    comps.append(Component("crib_posts", "box", (34.0, 34.0, 200.0), "cream",
                           [Pose((-rail_w / 2 - 34, -117.0, -40.0)), Pose((rail_w / 2, -117.0, -40.0))]))
    summary = (f"Nursery name cut-out: the name \"{name}\" in a bold script, cut from walnut ply as one piece, "
               f"{w:.0f} x {h:.0f} x {t} mm ({w / 25.4:.1f} x {h / 25.4:.1f} in); hangs with removable strips.")
    prod = Product(
        SLUG, "Nursery Name Cut-Out", PRICE, "family", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["4 pairs of removable picture-hanging strips (Command-type, medium)"],
        assembly=[
            "Optional: wipe the name with a food-safe oil or wax and let it dry 24 h (it ships ready to hang).",
            "Hold the name on the wall where it goes and check it is level; mark the ends lightly in pencil.",
            "Press the strip pairs together, then stick them to the back: one under the first capital, one under "
            "the last letter and two spread between, on the widest strokes.",
            "Peel the liners, press the name to the wall for 30 s at each strip. Above a crib, keep it out of the "
            "child's reach and never use nails or screws there.",
        ],
        sample_text=name,
        personalization="NAME: any first name; up to ~7 letters at full 104 mm cap height, longer names shrink to fit "
                        "440 mm (the batch flags names shrunk below 85%).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = w
    prod._text_fit = fit
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="personalised wooden cut-out nursery name signs about 18 in wide sell for about $40-75 on "
                           "Etsy; walnut ones mostly $55-80",
                    hw_note="(4 strip pairs) ")


def _make(r):
    p, fit = name_part(r["name"].strip())
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Nursery name cut-out: one file per name")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                               shared_note="Plus {n} sets of 4 strip pairs.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
