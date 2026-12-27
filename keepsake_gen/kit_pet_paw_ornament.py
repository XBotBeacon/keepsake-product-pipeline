"""Round 14 profit kit #163: walnut paw-print ornament with the pet's name cut through ("BISCUIT") and a
small engraved "2026".

2026-10-29 AUDIT FIX (AUDIT_5 #161): the outline read as a teddy-bear / mouse head because the toes were fused into
the pad. The four toe beans are now SEPARATE ovals with a 3.2 mm gap all round from the pad, each held by one 4.5 mm
neck pointing at the pad centre, so it reads as a paw print. The cut name now uses classic stencil bridges (a
vertical wood strip between the stem and the bowls of B / D / P / R, a centre split for O / A ...) so the B keeps its
shape (the old bridges cut through its bars). Walnut stays (Ponoko). Backup: _replaced/kit_pet_paw_ornament_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 163: a walnut paw-print ornament with the pet's
name cut through, "BISCUIT", and a small engraved "2026".

ONE laser part + a ribbon:
  paw     walnut 3.2, ~103 x 91 mm: a big three-lobed main pad and four separate toe beans, each joined to the
          pad by one short neck across a 3.2 mm gap. The NAME is CUT THROUGH the main pad in 11 mm bold
          capitals (geom.FONTS 'humanist' (Candara), whose open apertures keep the wood webs inside S, C ... at 2 mm or more; letter centres on 2.6 mm stencil bridges); the YEAR is engraved under it (6 mm caps).
          Hanger: the round14 pattern - the 5 mm ribbon hole sits in solid pad wood between the two middle
          toes, so the ribbon rises between them.
  ribbon  the shared round14 ribbon.

NAME and YEAR are parameters. CSV batch:
    python kit_pet_paw_ornament.py --csv orders.csv      # columns: name [, year, order_id]
World: the ornament hanging from a fir bough by its ribbon, front toward -Y, mm.
"""
import math

from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import r14_xmas as X
from builders import T
from model import Part, Pose, Product
from products import product

SLUG = "pet-paw-ornament"
NAME, YEAR = "BISCUIT", "2026"
MAT = "walnut_3"
t = T(MAT)
CAP_NAME, TRACK = 12.0, 2.2
FONT_CUT = "humanist"   # Candara: open S/C apertures keep every wood web inside the letters >= 2 mm
NAME_Y, NAME_W = -3.0, 70.0
YEAR_Y, CAP_YEAR = -18.0, 6.0
HOLE_Y = 25.0
PRICE = 24.0
PACK = 2.50          # ESTIMATE: kraft ornament box with a slot insert + printed card
TOE_GAP, NECK = 3.2, 4.5   # gap round each toe bean, width of the neck that holds it
BRIDGE = 2.6         # stencil bridge width


def paw_outline():
    """Main pad (wide, rounded top, three soft lobes underneath) + four SEPARATE toe beans, each held by one
    neck across a TOE_GAP gap (AUDIT_5 #161: fused toes read as a bear / mouse head)."""
    pad = X.poly([(-44, 4), (-38, 20), (-24, 29), (0, 32), (24, 29), (38, 20), (44, 4), (42, -14),
                  (32, -26), (18, -29), (8, -25), (0, -27), (-8, -25), (-18, -29), (-32, -26), (-42, -14)], 3)
    toes = [G.ellipse(-41, 37, 10.0, 12.5, 64, 30), G.ellipse(-15.0, 49.5, 10.5, 13.5, 64, 9),
            G.ellipse(15.0, 49.5, 10.5, 13.5, 64, -9), G.ellipse(41, 37, 10.0, 12.5, 64, -30)]
    keep = pad.buffer(TOE_GAP)
    parts = [pad]
    for tt in toes:
        bean = max(G.polys(tt.difference(keep)), key=lambda q: q.area).buffer(1.0).buffer(-1.0)
        c = tt.centroid
        d = math.hypot(c.x, c.y)
        neck = LineString([(c.x, c.y), (c.x - c.x / d * 22, c.y - c.y / d * 22)]).buffer(NECK / 2, cap_style=2)
        parts += [bean, neck]
    g = X.smooth_join(unary_union(parts), 0.8)
    assert g.geom_type == "Polygon", "paw must be one piece"
    return g


def stencil(letters, bridge=BRIDGE):
    """Classic stencil bridges for a CUT-OUT word: letters with a straight left stem (B, D, P, R) get a vertical
    wood strip between the stem and the bowls (reads as the familiar stencil B); round letters (O, A, Q, 0, 6, 8, 9)
    are split by a vertical strip through the counter centre."""
    out = letters
    for p in G.polys(letters):
        if not p.interiors:
            continue
        minx, miny, maxx, maxy = p.bounds
        holes = [Polygon(r) for r in p.interiors]
        hminx = min(h.bounds[0] for h in holes)
        stem = p.intersection(G.rect(hminx - minx, maxy - miny, minx, miny)).area
        if stem > 0.85 * (hminx - minx) * (maxy - miny):
            x0 = hminx
        else:
            x0 = sum(h.centroid.x for h in holes) / len(holes) - bridge / 2
        out = out.difference(G.rect(bridge, maxy - miny + 2.0, x0, miny - 1.0))
    return out.buffer(0)


def cut_name(name, font, cap, cx, y, max_w, tracking):
    w = G.text_width(name, font, cap) + tracking * max(len(name) - 1, 0)
    g = G.text(name, font, cap, cx, y, "center", tracking, max_w=max_w)
    g = g.buffer(0.08, join_style="mitre").buffer(-0.08, join_style="mitre")   # fuse overlapping glyph contours
    return stencil(g), (min(1.0, max_w / w) if w else 1.0)


def ornament(name=NAME, year=YEAR, poses=None):
    g = paw_outline()
    g, hole = X.hole_in(g, 0.0, HOLE_Y)
    cut, fit = cut_name(name, FONT_CUT, CAP_NAME, 0.0, NAME_Y, NAME_W, TRACK)
    shape = g.difference(cut)
    eng = X.XA.bold_text(year, X.FONT_HEAD, CAP_YEAR, 0.0, YEAR_Y, "center", 0.6)
    return Part("paw", MAT, shape, engrave=eng, poses=poses or [Pose()],
                note=f"Walnut 3.2 paw ornament '{name}': cut outline + name cut through (stencil bridges) + 5 mm "
                     "ribbon hole; year engraved on the top face."), hole, fit


HEAD = """Round 14 profit kit. Concept text: "a walnut paw-print ornament with the pet's name cut through, BISCUIT, and a small engraved 2026". No concept picture yet; built from the text.

**AUDIT FIX 2026-10-29 (AUDIT_5 #161).** (1) The toes were fused into the pad, so the outline read as a teddy-bear or mouse head. Now the four toe beans are separate ovals with a 3.2 mm gap all round, each held to the pad by one 4.5 mm neck aimed at the pad centre: a real paw print, still ONE piece. (2) The stencil bridges cut through the B's bars and broke it up; the cut name now uses classic stencil bridges (a 2.6 mm vertical wood strip between the stem and the bowls of B, D, P, R, a centre split for O, A, Q and round digits), which read as a normal stencil letter.

**Vendor split:** the one walnut part goes to **Ponoko** (solid walnut 3.2 mm; Pololu has no walnut), so the whole kit is one Ponoko order; the ribbon is drop-shipped. (Birch at Pololu would be one-vendor too and cheaper, but the concept is a walnut ornament.)

Design: one walnut 3.2 mm paw (main pad + four separate toe beans on short necks). The name is CUT through the pad in 12 mm capitals (FONTS 'humanist'; the bold sans face's narrow S/C apertures would leave 1.1 mm wood tongues), so the tree lights show through it; closed letter centres (B, A, O, R, D ...) are held by 2.6 mm classic stencil bridges. Only the year is engraved (one small 6 mm box). The hanger is the round14 shared pattern: the 5 mm hole is in solid pad wood between the two middle toes, with the 1/8 in red satin ribbon.

Personalisation: NAME (up to ~7 characters at full 12 mm caps - BISCUIT is 7; longer names shrink to the 70 mm line and the batch flags anything below 85%) and YEAR. `python kit_pet_paw_ornament.py --csv orders.csv` (columns name [, year]) writes one file per pet plus a nested sheet.

Test cut: same as the round 13 stocking tags - check the B's two counters survive on their bridges and the 2 mm webs between letters do not scorch through; raise TRACK from 1.9 to 2.5 mm if they do."""

TOUCH = [
    ("Cut + engrave (walnut 3.2), bag with a pre-cut ribbon, box with a card", "Fabricator (Ponoko)",
     "One material, comes off the laser finished. ~10 paws per 12 x 20 in sheet."),
    ("Ribbon", "Hardware supplier, drop-shipped to the fabricator", "1/8 in satin ribbon, pre-cut 25 cm"),
    ("Per-order pet name -> SVG", "Andrew", "`--csv` batch; an order form that writes the CSV removes this step"),
    ("Tie the ribbon and hang", "Customer", ""),
]


@product
def pet_paw_ornament(name=NAME, year=YEAR):
    part, hole, fit = ornament(name, year)
    hole_world = (0.0, 150.0)
    part.poses = [X.hang_pose(part.shape, hole, hole_world, 0.0, t)]
    comps = X.hang_scene("orn", hole_world, 0.0, t, X.size_of(part.shape),
                         above=part.shape.bounds[3] - hole[1])
    b = part.shape.bounds
    W, H = b[2] - b[0], b[3] - b[1]
    prod = Product(
        SLUG, "Pet Paw Name Ornament", PRICE, "christmas",
        f"Ornament, {W:.0f} x {H:.0f} x {t} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): walnut paw print with the "
        f"pet's name cut through (\"{name}\") and \"{year}\" engraved, on a red satin ribbon. 1 laser part, no glue.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=[X.RIBBON_LINE],
        assembly=X.RIBBON_STEPS,
        sample_text=f"{name} (cut through) / {year} (engraved)",
        personalization="NAME (up to ~7 characters at full size; longer names shrink to fit) and YEAR. CSV batch: "
                        "columns name [, year, order_id].",
    )
    prod._hw_cost = X.RIBBON_COST
    prod._text_fit = fit
    return X.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                    market="personalised wooden paw-print pet ornaments sell for about $14-28 on Etsy",
                    hw_note="(ribbon) ")


def _make(r):
    p, _, fit = ornament(r["name"].upper(), r.get("year") or YEAR)
    return p, r["name"], fit


if __name__ == "__main__":
    X.batch_cli(SLUG, ["name"], _make, ["name", "year"], "Pet paw ornaments (walnut 3.2)",
                "Pet paw ornament: one file per pet + a nested sheet")
