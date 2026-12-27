"""Round 14 profit kit #161: memorial angel-wing ornament, engraved "IN LOVING MEMORY — DAD".

2026-10-29 AUDIT FIX (AUDIT_5 #159): the single V-shaped scalloped outline read as a heart or a bat. The ornament is
now two real feathered wings (traced Codex line art, art/memorial-ornament/wing.png, mirrored): a strong leading
edge, scalloped covert rows and long flight feathers, with the feather tiers and feather separations CUT through
as 2 mm slots, the two wings meeting only at their roots (a clear split above and below), the heart cut out at the
join and the text on a small rounded nameplate under the wings. Maple -> Baltic birch (Pololu).
Backup: _replaced/kit_memorial_ornament_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 161: a maple ornament shaped like a pair of
angel wings with a cut-out heart and engraved "IN LOVING MEMORY — DAD", hanging on a tree.

ONE laser part + a ribbon:
  wings   birch 3, ~124 x 76 mm: two traced feathered wings joined at their roots, feather rows cut as 2 mm
          slots; a heart CUT OUT of the join; a rounded nameplate under the wings; the round14 hanger (5 mm
          hole in a bail at the top centre). Engraved on the plate: "IN LOVING MEMORY" (6 mm caps) and the
          NAME (10 mm caps) - the em dash of the concept text is the line break.
  ribbon  the shared round14 ribbon (1/8 in red satin, 25 cm).

NAME is the parameter (DAD, MOM, GRANDMA, a first name ...). CSV batch:
    python kit_memorial_ornament.py --csv orders.csv [--name xmas-week1]     # columns: name [, order_id]
World: the ornament hanging from a fir bough by its ribbon, front toward -Y, mm.
"""
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r14_xmas as X
from builders import T
from model import Part, Pose, Product
from products import product
from trace_art import art

SLUG = "memorial-ornament"
NAME = "DAD"
MAT = "birch_3"          # was maple_3 (Pololu has no maple)
t = T(MAT)
PRICE = 25.0          # was $24; the cut feather slots add cut length (wings already trimmed to 56 mm each)
PACK = 2.50          # ESTIMATE: kraft ornament box with a slot insert + printed card
HEART_W = 13.0
WING_W = 56.0            # one wing's width
SLOT_MIN = 2.2           # feather slots widened to at least this
SLOT_KEEP_MM2 = 20.0     # traced slots smaller than this (short covert dashes) are left solid
PLATE = (56.0, 38.0)     # nameplate under the wings
LINE1 = "IN LOVING MEMORY"
CAP1, CAP2 = 6.0, 10.0


def wing():
    """LEFT wing from the traced drawing: root edge at x = +1 (1 mm overlap with the right wing), bottom at y = 0.
    The drawing's white feather lines are widened to >= SLOT_MIN so they survive as cut slots."""
    w = art("memorial-ornament/wing", width=WING_W)
    x0, y0, x1, y1 = w.bounds
    w = affinity.translate(w, -x1 + 1.0, -y0)
    holes = [Polygon(r) for q in G.polys(w) for r in q.interiors]
    # keep the long flight-feather and tier slots; drop the short covert dashes (cut length = cost) and any slot
    # within 9 mm of the root (the heart sits there)
    holes = unary_union([h for h in holes if h.area >= SLOT_KEEP_MM2 and h.bounds[2] < -9.0])
    return unary_union([Polygon(q.exterior) for q in G.polys(w)]).difference(holes.buffer(0.35, quad_segs=6))


def layout():
    """(shape, ribbon hole, plate centre y). Wings meet only along their root edges; heart cut out of the join;
    nameplate under the join; bail on top (own bail: X.add_bail's 2 mm closing would fill the feather slots)."""
    w = wing()
    root = w.intersection(G.rect(1.5, 300, -0.5, -100))
    rb, rt = root.bounds[1], root.bounds[3]
    pw, ph = PLATE
    py0 = rb - ph + 8.0
    plate = G.rrect(pw, ph, 9.0, -pw / 2, py0)
    g = unary_union([w, X.mirror(w, 0.0), plate]).buffer(0.01)
    heart = G.heart(0, rt - 13.5, HEART_W).buffer(0.6, quad_segs=8).buffer(-0.6, quad_segs=8)
    g = g.difference(heart)
    top = g.intersection(G.rect(2.0, 1e3, -1.0, -500)).bounds[3]
    hy = top + 2.0
    bail = unary_union([G.circle(0, hy, X.BAIL_R, 64), G.rect(X.BAIL_R * 1.5, 6.0, -X.BAIL_R * 0.75, top - 4.0)])
    g = unary_union([g, bail]).difference(G.circle(0, hy, X.HOLE_R, 32))
    return g, (0.0, hy), py0 + ph / 2


def outline():
    g, hole, _ = layout()
    return g, hole


LINES = [("IN LOVING", 9.0), ("MEMORY", -1.4)]          # baselines relative to the plate centre
NAME_DY, NAME_W = -15.5, 44.0


def engrave(name=NAME):
    _, _, pc = layout()
    g = [X.XA.bold_text(s, X.FONT_HEAD, CAP1, 0.0, pc + y, "center", 0.4) for s, y in LINES]
    g.append(X.XA.bold_text(name, X.FONT_HEAD, CAP2, 0.0, pc + NAME_DY, "center", 1.0, max_w=NAME_W))
    w = G.text_width(name, X.FONT_HEAD, CAP2) + 1.6 * max(len(name) - 1, 0)
    return unary_union(g), (min(1.0, NAME_W / w) if w else 1.0)


def ornament(name=NAME, poses=None):
    (shape, hole) = outline()
    eng, fit = engrave(name)
    return Part("wings", MAT, shape, engrave=eng, poses=poses or [Pose()],
                note=f"Birch 3 angel-wing ornament '{name}': cut outline + feather slots + cut-out heart + 5 mm "
                     "ribbon hole; text engraved on the nameplate (top face)."), hole, fit


HEAD = """Round 14 profit kit. Concept text: "a maple ornament shaped like a pair of angel wings with a cut-out heart and engraved IN LOVING MEMORY — DAD, hanging on a tree". No concept picture yet; built from the text.

**AUDIT FIX 2026-10-29 (AUDIT_5 #159).** The old part was one V-shaped scalloped outline with no split and no feather rows, so it read as a heart or a bat. Now: two real angel wings from traced line art (`art/memorial-ornament/wing.png`, Codex; mirrored for the right wing), each with a strong leading edge, a scalloped covert row and long flight feathers. The feather tiers and the separations between flight feathers are CUT through as slots of at least 2.2 mm (cut, not engraved, so they cost cut length, not $1/sq in engraving), which gives the layered-feather look. The wings meet only along their root edges, so the split between them is clear above and below the join. The heart is cut out of the join, and the text sits on a small rounded nameplate under the wings. Maple -> Baltic birch.

**Vendor split:** one birch 3 mm part at **Pololu** (cut + engrave); no Ponoko order; the ribbon is drop-shipped.

Design: one birch 3 mm part. The wings carry no engraving; the only engraving is the two text lines on the plate, each its own small billed box ("IN LOVING MEMORY" 6 mm caps and the name 10 mm caps, bold sans buffered to 2 mm strokes). The em dash of the concept text is the line break between them. The hanger is the round14 shared pattern: 5 mm hole in a round bail at the top centre, 1/8 in red satin ribbon.

Personalisation: NAME (DAD, MOM, GRANDPA, a first name). Up to ~6 characters at full size; longer names shrink to the 46 mm line and the CSV batch flags anything shrunk below 85%. `python kit_memorial_ornament.py --csv orders.csv` writes one SVG/DXF per order plus a nested sheet.

Test cut: check the narrowest webs between feather slots (>= 2 mm by the validator) and that the 6 mm line reads on birch at the fabricator's raster settings."""

TOUCH = [
    ("Cut + engrave (birch 3), bag with a pre-cut ribbon, box with a card", "Fabricator (Pololu)",
     "One material, comes off the laser finished. ~10 ornaments per 12 x 20 in sheet (nested batch file)."),
    ("Ribbon", "Hardware supplier, drop-shipped to the fabricator", "1/8 in satin ribbon, pre-cut 25 cm"),
    ("Per-order name -> SVG", "Andrew", "`--csv` batch; an order form that writes the CSV removes this step"),
    ("Tie the ribbon and hang", "Customer", ""),
]


@product
def memorial_ornament(name=NAME):
    part, hole, fit = ornament(name)
    y_mid = 0.0
    hole_world = (0.0, 150.0)
    part.poses = [X.hang_pose(part.shape, hole, hole_world, y_mid, t)]
    comps = X.hang_scene("orn", hole_world, y_mid, t, X.size_of(part.shape),
                         above=part.shape.bounds[3] - hole[1])
    b = part.shape.bounds
    W, H = b[2] - b[0], b[3] - b[1]
    prod = Product(
        SLUG, "Memorial Angel Wing Ornament", PRICE, "christmas",
        f"Ornament, {W:.0f} x {H:.0f} x {t} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): birch angel wings with cut "
        f"feather rows and a cut-out heart, a nameplate engraved \"{LINE1}\" and \"{name}\", on a red satin ribbon. 1 laser part, no glue.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=[X.RIBBON_LINE],
        assembly=X.RIBBON_STEPS,
        sample_text=f"{LINE1} / {name}",
        personalization="NAME (one line, up to ~6 characters at full 10 mm caps; longer names shrink to fit). "
                        "CSV batch: columns name [, order_id].",
    )
    prod._hw_cost = X.RIBBON_COST
    prod._text_fit = fit
    return X.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                    market="engraved wooden memorial ornaments sell for about $15-30 on Etsy",
                    hw_note="(ribbon) ")


def _make(r):
    p, _, fit = ornament(r["name"].upper())
    return p, r["name"], fit


if __name__ == "__main__":
    X.batch_cli(SLUG, ["name"], _make, ["name"], "Memorial wing ornaments (birch 3)",
                "Memorial ornament: one file per name + a nested sheet")
