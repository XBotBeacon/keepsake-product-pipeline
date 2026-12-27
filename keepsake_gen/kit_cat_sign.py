"""Round-10 niche kit 104: one-piece pet silhouette sign ("THE CAT RUNS THIS HOUSE — LUNA & MOCHI").

Concept: 09_Ideabook/concepts/round10/104-cat-lover-sign.png (round10/PROMPT.md concept 104).

ONE laser part: a maple 3.2 mm sign cut as a sitting-pet silhouette with two hanging holes, the words
engraved on the top (front) face. It hangs on a bought jute cord threaded through the holes.

Parameters:
  NAMES       the pets' names, joined "A & B" / "A, B & C" on the last line.
  SILHOUETTE  "cat" (default, the concept) or "dog": each entry in SILHOUETTES carries its outline
              (smooth control points + pointed extras such as ears), the text box, the hanging holes and
              the headline words. Add a new animal by adding an entry.
A second registered product, `cat-sign-dog`, is the same kit with the dog silhouette
(export both with `python run_kits.py cat-sign cat-sign-dog`).

World: sign upright facing -Y (as hung on a wall), back face at y = 0, bottom at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "cat-sign"

# ------------------------------------------------------------------ personalisation
NAMES = ["LUNA", "MOCHI"]
SILHOUETTE = "cat"
FONT = "serif"

# ------------------------------------------------------------------ sizes (mm)
MAT = "maple_3"
H = 245.0                          # overall height (the outline is drawn in units of H)
HOLE_D = 5.0
TEXT_CAP = 8.4
HW_COST = 0.45   # ESTIMATE: 70 cm jute cord $0.15, 2 clear bumper dots $0.05, bag + card $0.25


def catmull_rom(pts, n=14):
    """Closed Catmull-Rom spline through pts (list of (x, y))."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def open_spline(pts, n=14):
    """Open Catmull-Rom through pts (end points repeated)."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


# Outlines in units of H (x right, y up, base on y = 0).
SILHOUETTES = {
    "cat": dict(
        animal="CAT",
        body=[(0.10, 0.0), (0.03, 0.07), (0.02, 0.22), (0.06, 0.40), (0.14, 0.53), (0.15, 0.60), (0.11, 0.68),
              (0.11, 0.78), (0.15, 0.86), (0.25, 0.91), (0.38, 0.92), (0.50, 0.90), (0.59, 0.84), (0.62, 0.76),
              (0.61, 0.67), (0.56, 0.60), (0.58, 0.53), (0.66, 0.41), (0.71, 0.24), (0.72, 0.08), (0.66, 0.0)],
        pointed=[[(0.125, 0.79), (0.15, 1.0), (0.30, 0.905)],           # left ear
                 [(0.46, 0.905), (0.60, 1.0), (0.61, 0.78)]],           # right ear
        tail=[(0.62, 0.035), (0.79, 0.05), (0.87, 0.14), (0.89, 0.30), (0.86, 0.44), (0.82, 0.50),
              (0.78, 0.51)],
        tail_w=0.075, tail_gap=0.035,
        holes=[(0.17, 0.90), (0.585, 0.90)],
        text_cx=0.37, text_top=0.50, text_w=0.56),
    "dog": dict(
        animal="DOG",
        body=[(0.12, 0.0), (0.05, 0.08), (0.04, 0.24), (0.09, 0.42), (0.17, 0.55), (0.20, 0.62), (0.17, 0.70),
              (0.17, 0.82), (0.24, 0.92), (0.37, 0.96), (0.50, 0.92), (0.57, 0.82), (0.57, 0.70), (0.54, 0.62),
              (0.57, 0.55), (0.65, 0.42), (0.70, 0.24), (0.69, 0.08), (0.62, 0.0)],
        pointed=[],
        ears=[[(0.20, 0.88), (0.10, 0.84), (0.06, 0.70), (0.09, 0.60), (0.15, 0.62), (0.21, 0.74)],
              [(0.54, 0.88), (0.64, 0.84), (0.68, 0.70), (0.65, 0.60), (0.59, 0.62), (0.53, 0.74)]],
        tail=[(0.60, 0.035), (0.76, 0.06), (0.86, 0.14), (0.93, 0.26)],
        tail_w=0.06, tail_gap=0.035,
        holes=[(0.29, 0.925), (0.45, 0.925)],
        text_cx=0.37, text_top=0.50, text_w=0.54),
}


def join_names(names):
    names = [n.upper() for n in names]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " & " + names[-1]


def silhouette(kind=SILHOUETTE):
    sp = SILHOUETTES[kind]
    body = Polygon(catmull_rom(sp["body"])).buffer(0)
    extras = [Polygon(p).buffer(-0.008).buffer(0.008) for p in sp["pointed"]]
    extras += [Polygon(catmull_rom(e)).buffer(0) for e in sp.get("ears", [])]
    tail_line = LineString(open_spline(sp["tail"]))
    tail = tail_line.buffer(sp["tail_w"] / 2, cap_style="round")
    # keep a clear gap between the raised part of the tail and the body (the cut slot in the picture)
    body_all = unary_union([body] + extras)
    tail = tail.difference(body_all.buffer(sp["tail_gap"]).difference(G.rect(1.2, 0.17, -0.1, -0.1)))
    shape = unary_union([body_all, tail]).buffer(0.004).buffer(-0.004)
    shape = shape.intersection(G.rect(2, 2, -0.5, 0.0))
    shape = affinity.scale(shape, H, H, origin=(0, 0))
    minx = shape.bounds[0]
    return affinity.translate(shape, -minx, 0), -minx


def sign_parts(names=None, kind=SILHOUETTE):
    names = names or NAMES
    sp = SILHOUETTES[kind]
    shape, dx = silhouette(kind)
    holes = unary_union([G.circle(x * H + dx, y * H, HOLE_D / 2, 24) for x, y in sp["holes"]])
    shape = shape.difference(holes)
    lines = ["THE " + sp["animal"], "RUNS THIS", "HOUSE —", join_names(names)]
    cx, w = sp["text_cx"] * H + dx, sp["text_w"] * H
    y = sp["text_top"] * H
    out = []
    for i, ln in enumerate(lines):
        y -= TEXT_CAP
        out.append(G.text(ln, FONT, TEXT_CAP, cx, y, "center", 0.5, max_w=w * (0.92 if i < 3 else 1.0)))
        y -= TEXT_CAP * 0.62
    eng = unary_union(out)
    assert eng.within(shape.buffer(-3.0)), "text runs off the silhouette"
    return shape, eng, lines


PROCESS_NOTES = (
    "Round-10 profit kit. Price $49 is a guess (personalised pet-silhouette door and wall signs retail about $25-55). Cost ESTIMATE (COSTING.md method, batch of 10): laser $17.62 (one maple 3.2 sign, 45 in of cut; engraving 5.5 sq in) + cord and dots $0.45 + kit box $4 + card fee $1.72 = $23.79 per kit, **51% margin** (qty 1: 36%). The dog version costs out at 52%. Profit levers: one 3.2 mm part (cheaper cut rate), text only, sign kept to 9 x 9.6 in.\n\nDIFFERS FROM THE CONCEPT: the picture's sign looks thicker and a little larger; at 6.4 mm or about 12 in tall it drops below 50% at $49. The dog silhouette is a generic floppy-eared dog (the sample names BISCUIT & MAPLE are placeholders). Test: hang a sample to check 3.2 mm maple stays flat (if it bows, use maple 6.4 and price it $59).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut and engrave the sign (maple 3.2), pack with the cord bag | Fabricator (e.g. Pololu) | No finishing: raw maple |\n| Pre-cut jute cord + bumper dots | Hardware supplier, drop-shipped to the fabricator | |\n| Per-order names and cat/dog choice: edit NAMES / SILHOUETTE, run `python run_kits.py cat-sign cat-sign-dog`, send the SVG | Andrew (about 3 min) | A web form that writes NAMES and SILHOUETTE removes it |\n| Thread and knot the cord, dots on, hang | Customer (2 minutes) | |\n")


def build_product(names=None, kind=SILHOUETTE, slug=SLUG):
    names = names or NAMES
    t = T(MAT)
    shape, eng, lines = sign_parts(names, kind)
    W = shape.bounds[2]
    sp = SILHOUETTES[kind]
    sign = Part("pet_sign", MAT, shape, engrave=eng, poses=[upright(-W / 2, 0.0, 0.0)],
                note=f"The whole product: maple {sp['animal'].lower()} silhouette with two hanging holes; words "
                     "engraved on the top (front) face.")
    _, dx = silhouette(kind)
    holes = [(x * H + dx - W / 2, y * H) for x, y in sp["holes"]]
    top = max(z for _, z in holes) + 70.0          # the nail, centred above the two holes
    nail_x = sum(x for x, _ in holes) / len(holes)
    comps = []
    for i, (hx_, hz) in enumerate(holes):          # one straight cord run from each hole up to the nail
        dxn, dzn = nail_x - hx_, top - hz
        comps.append(Component(f"jute_cord_{i + 1}", "cyl", (1.3, math.hypot(dxn, dzn)), "pine",
                               [Pose((hx_, 1.5, hz), (0, math.degrees(math.atan2(dxn, dzn)), 0))]))
    comps.append(Component("bumper_dots", "cyl", (4.0, 1.0), "rubber",
                           [Pose((x, 1.0, 12.0), (-90, 0, 0)) for x in (-W / 2 + 40, W / 2 - 60)]))
    text = " ".join(lines[:3]) + " " + lines[3]
    summary = (f"{sp['animal'].title()} silhouette sign, {W:.0f} x {H:.0f} x {t:.1f} mm ({W / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): one maple {sp['animal'].lower()}-shaped sign engraved \"{text}\", hung on a "
               "jute cord through two holes.")
    prod = Product(
        slug, f"{sp['animal'].title()} Lover Sign", 49, "sign", summary, [sign], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x natural jute cord 3 mm, 70 cm (pre-cut)", "2 x clear self-adhesive bumper dots 8 mm"],
        assembly=[
            "Thread the cord through the two holes from the back, so both ends come out at the front.",
            "Tie each end in a double knot big enough not to pull through (or knot the ends together behind "
            "the head for a single loop). Adjust so the sign hangs level.",
            "Stick the two bumper dots on the back near the bottom so the sign sits flat against the wall.",
            "Hang it on a nail or hook.",
        ],
        sample_text=text,
        personalization="NAMES = list of pet names (1-3; the last line shrinks to fit). SILHOUETTE = 'cat' or "
                        "'dog' (the headline follows: THE CAT / THE DOG RUNS THIS HOUSE).",
        process_notes=PROCESS_NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, H)
    return prod


@product
def cat_sign():
    return build_product()


@product
def cat_sign_dog():
    return build_product(["BISCUIT", "MAPLE"], "dog", "cat-sign-dog")
