"""Display-prop relief art for academic-medal-hanger-b (copied from the held kit's props script; the customer's own medals: NOT in the kit or the BOM).

python academic_medal_hanger_b_props.py
Writes 05_3D_Models/academic-medal-hanger-b/props_relief.json: pre-triangulated (model.trimesh2d) 2D shapes in mm,
centred on a 30 mm medal: a raised rim, a laurel ring and 5 generic academic icons (torch, owl on books,
globe, flask, pi), as in the concept. Drawn here as own geometry (no fonts, no downloads,
no school names or crests). academic_medal_hanger_b_blender.py extrudes them as stepped relief on each medal face.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from model import trimesh2d  # noqa: E402

ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", "academic-medal-hanger-b")
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"

R = 15.0


def rim():
    return G.ring(G.circle(0, 0, R - 0.2, 96), G.circle(0, 0, R - 1.6, 96))


def laurel():
    """Two laurel branches rising from a tie at the bottom up both sides (10 leaves each, tangent, tilted)."""
    leaves = []
    for side in (-1, 1):
        for k in range(10):
            th = math.radians(22 + k * 13.5)                     # angle from the bottom, up the side
            x, y = side * math.sin(th) * 11.6, -math.cos(th) * 11.6
            tang = math.degrees(math.atan2(math.sin(th), side * math.cos(th)))   # along the arc, upward
            leaf = G.ellipse(0, 0, 1.9, 0.8, 24)
            leaf = affinity.rotate(leaf, tang + side * 30, origin=(0, 0))
            leaves.append(affinity.translate(leaf, x, y))
    tie = G.ellipse(0, -11.4, 1.6, 1.1, 24)
    return unary_union(leaves + [tie])


def torch():
    handle = Polygon([(-1.1, -8.0), (1.1, -8.0), (2.0, 0.2), (-2.0, 0.2)])
    cup = G.rrect(6.4, 2.0, 0.6, -3.2, 0.2)
    flame = unary_union([G.circle(0, 4.4, 2.6, 48), Polygon([(-2.45, 3.6), (0.4, 9.2), (2.45, 3.6)])])
    flame = flame.buffer(0.4).buffer(-0.4)
    return unary_union([handle, cup, flame])


def owl():
    """Owl on books (final review fix 2: must read as an owl, not a cat): a wide facial disc, two big ring eyes with
    raised pupils, a beak, tufted ears, folded-wing grooves and feet on a two-book stack."""
    from shapely.geometry import LineString
    books = unary_union([G.rrect(14.0, 2.6, 0.5, -7.0, -8.8), G.rrect(12.0, 2.4, 0.5, -6.4, -5.9)])
    body = G.ellipse(0, -1.0, 4.4, 4.6, 48)
    head = G.ellipse(0, 4.2, 4.9, 3.7, 48)
    ears = unary_union([Polygon([(-4.4, 5.6), (-5.2, 9.0), (-2.2, 7.3)]),
                        Polygon([(4.4, 5.6), (5.2, 9.0), (2.2, 7.3)])])
    feet = unary_union([G.rrect(1.6, 1.2, 0.4, x - 0.8, -6.0) for x in (-1.6, 1.6)])
    g = unary_union([books, body, head, ears, feet])
    eyes = unary_union([G.circle(-2.05, 4.4, 1.85, 32), G.circle(2.05, 4.4, 1.85, 32)])
    g = g.difference(eyes)
    pupils = unary_union([G.circle(-2.05, 4.4, 0.8, 24), G.circle(2.05, 4.4, 0.8, 24)])
    beak = Polygon([(-0.7, 3.4), (0.7, 3.4), (0.0, 1.6)])
    g = unary_union([g, pupils, beak])
    grooves = unary_union([LineString([(s_ * 3.9, 1.4), (s_ * 3.0, -2.2), (s_ * 1.4, -4.6)]).buffer(0.28)
                           for s_ in (-1, 1)] +
                          [LineString([(-1.0, y), (0.0, y - 0.7), (1.0, y)]).buffer(0.25) for y in (0.2, -1.6)])
    return g.difference(grooves).buffer(0)


def head():
    skull = G.circle(-0.6, 2.2, 5.0, 64)
    face = Polygon([(2.8, 5.0), (4.6, 1.6), (6.0, 0.2), (4.4, -0.2), (4.6, -1.6), (3.4, -3.4), (0.5, -3.6)])
    neck = Polygon([(-3.2, -2.0), (1.6, -2.6), (1.8, -8.0), (-4.2, -8.0)])
    wreath = unary_union([affinity.translate(G.ellipse(0, 0, 1.4, 0.7, 16), -0.6 + 5.6 * math.cos(math.radians(a)),
                                             2.2 + 5.6 * math.sin(math.radians(a))) for a in range(100, 230, 22)])
    return unary_union([skull, face, neck, wreath]).buffer(0.3).buffer(-0.3)


def globe():
    ring = G.ring(G.circle(0, 1.0, 7.0, 64), G.circle(0, 1.0, 5.8, 64))
    mer = G.ring(G.ellipse(0, 1.0, 3.2, 7.0, 64), G.ellipse(0, 1.0, 2.1, 5.8, 64))
    eq = G.rect(12.0, 1.0, -6.0, 0.5)
    stand = unary_union([G.rect(1.4, 2.0, -0.7, -7.6), G.rrect(7.0, 1.4, 0.5, -3.5, -9.0)])
    return unary_union([ring, mer, eq, stand])


def flask():
    body = Polygon([(-1.6, 7.6), (1.6, 7.6), (1.6, 3.0), (6.2, -7.4), (-6.2, -7.4), (-1.6, 3.0)])
    body = body.buffer(0.5).buffer(-0.5)
    rim_ = G.rrect(5.0, 1.3, 0.4, -2.5, 7.4)
    bubbles = unary_union([G.circle(-2.0, -4.0, 0.9, 20), G.circle(1.6, -2.6, 0.7, 20), G.circle(0.2, -5.6, 0.6, 20)])
    return unary_union([body, rim_]).difference(bubbles)


def dome():
    cap = G.circle(0, 1.6, 5.4, 64).intersection(G.rect(12, 6, -6, 1.6))
    drum = G.rect(10.0, 3.4, -5.0, -1.8)
    cols = unary_union([G.rect(0.7, 3.0, x - 0.35, -1.6) for x in (-3.6, -1.8, 0.0, 1.8, 3.6)])
    lantern = unary_union([G.rect(1.6, 2.2, -0.8, 6.6), G.circle(0, 9.2, 0.7, 16)])
    base = unary_union([G.rect(14.0, 1.6, -7.0, -5.0), G.rect(16.0, 1.6, -8.0, -7.2)])
    return unary_union([cap, drum.difference(cols), lantern, base])


def pi():
    bar = G.rrect(14.0, 2.4, 1.0, -7.0, 4.2)
    left = Polygon([(-4.4, 4.4), (-2.2, 4.4), (-3.0, -3.0), (-4.6, -7.2), (-6.4, -6.4), (-4.6, -2.8)])
    right = Polygon([(1.8, 4.4), (4.0, 4.4), (3.8, -4.4), (5.6, -5.6), (5.0, -7.2), (2.0, -6.2)])
    return unary_union([bar, left, right]).buffer(0.3).buffer(-0.3)


def main():
    icons = [torch(), owl(), globe(), flask(), pi()]
    for g in icons:
        b = g.bounds
        assert max(abs(v) for v in b) < 10.2, b
    data = {"radius": R, "rim": trimesh2d(rim()), "laurel": trimesh2d(laurel()),
            "icons": [trimesh2d(g) for g in icons],
            "names": ["torch", "owl_on_books", "globe", "flask", "pi"]}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "props_relief.json"), "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("wrote", os.path.join(OUT, "props_relief.json"))
    # quick look
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 5, figsize=(10, 2.4))
    for ax, g in zip(axs, icons):
        for q in G.polys(unary_union([g, laurel(), rim()])):
            x, y = q.exterior.xy
            ax.fill(x, y, color="#b08a3a")
            for i in q.interiors:
                x, y = i.xy
                ax.fill(x, y, color="white")
        ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(sys.argv[1] if len(sys.argv) > 1 else os.devnull, dpi=70)


if __name__ == "__main__":
    main()
