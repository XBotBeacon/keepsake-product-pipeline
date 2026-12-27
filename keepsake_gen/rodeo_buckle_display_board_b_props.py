"""Display-prop relief art for rodeo-buckle-display-board-b: the customer's own trophy buckles (NOT in the kit or the
BOM; rule 13). Drawn here as own geometry: no fonts, no words, letters, numbers, logos, association or sponsor marks.

python rodeo_buckle_display_board_b_props.py [preview.png]
Writes 05_3D_Models/rodeo-buckle-display-board-b/props_relief.json: pre-triangulated (model.trimesh2d) 2D shapes in
mm, centred on a 94 x 70 mm western trophy buckle (cushion outline): the plate, a twisted-rope rim, a bright-cut
border line, engraved-look scrollwork in the four quadrants, gold corner leaf clusters, and three generic centre
figures (a five-point star in a ring, a horseshoe, a flower concho). rodeo_buckle_display_board_b_blender.py
extrudes them as stepped relief on each buckle face.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import geom as G  # noqa: E402
from model import trimesh2d  # noqa: E402

ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
OUT = os.path.join(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand", "05_3D_Models", "rodeo-buckle-display-board-b")
assert os.path.normcase(os.path.abspath(OUT)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {OUT}"

BW, BH, NPOW = 94.0, 70.0, 3.2        # buckle cushion: superellipse half-axes 47 x 35 (3.7 x 2.75 in)


def cushion(a=BW / 2, b=BH / 2, n=NPOW, k=240):
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return Polygon(pts)


def path_pts(a, b, n=NPOW, k=600):
    return list(cushion(a, b, n, k).exterior.coords)


def rope_rim():
    """Twisted rope round the edge: slanted bead lozenges along a cushion path 3.2 mm in from the edge."""
    ring = cushion().difference(cushion(BW / 2 - 5.4, BH / 2 - 5.4))
    pts = path_pts(BW / 2 - 2.7, BH / 2 - 2.7)
    ln = LineString(pts)
    L = ln.length
    n = int(L / 2.6)
    beads = []
    for i in range(n):
        s = L * i / n
        p, q = ln.interpolate(s), ln.interpolate(min(s + 0.5, L - 1e-6))
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        beads.append(G.ellipse(p.x, p.y, 1.75, 0.95, 16, angle=ang + 48))
    return unary_union(beads).intersection(ring)


def border_line():
    return cushion(BW / 2 - 6.6, BH / 2 - 6.6).difference(cushion(BW / 2 - 7.4, BH / 2 - 7.4))


def scroll(cx, cy, sx, sy, scale=1.0):
    """One acanthus-style scroll: a tapering spiral stroke with 3 leaf flicks, mirrored by (sx, sy)."""
    pts = []
    for i in range(60):
        t = i / 59
        th = 3.6 * math.pi * t
        r = 9.0 * (1 - t) ** 1.25 + 0.8
        pts.append((r * math.cos(th + 0.6), r * math.sin(th + 0.6)))
    strokes = []
    for i in range(len(pts) - 1):
        w = 0.95 * (1 - i / len(pts)) + 0.35
        strokes.append(LineString([pts[i], pts[i + 1]]).buffer(w / 2, quad_segs=4))
    tail = LineString([(9.8, 5.5), (13.0, 2.0), (17.0, 1.2), (20.5, 2.6)]).buffer(0.55, quad_segs=4)
    leaves = [G.ellipse(11.5 + 3.2 * j, 5.2 + 0.6 * j, 2.6 - 0.5 * j, 0.9, 16, angle=35 - 10 * j) for j in range(3)]
    g = unary_union(strokes + [tail] + leaves)
    g = affinity.scale(g, sx * scale, sy * scale, origin=(0, 0))
    return affinity.translate(g, cx, cy)


def scrollwork():
    g = [scroll(-22.5, 11, 1, 1, 0.9), scroll(22.5, 11, -1, 1, 0.9), scroll(-22.5, -11, 1, -1, 0.9),
         scroll(22.5, -11, -1, -1, 0.9), scroll(-33.5, 0, 1, 1, 0.5), scroll(33.5, 0, -1, -1, 0.5)]
    return unary_union(g).intersection(cushion(BW / 2 - 8.6, BH / 2 - 8.6))


def corner_leaves():
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 33.0, sy * 21.5
            out += [G.circle(cx, cy, 2.1, 20)]
            for j, a in enumerate((0, 120, 240)):
                rad = math.radians(a + (45 if sx * sy > 0 else -45))
                out.append(G.ellipse(cx + 3.0 * math.cos(rad), cy + 3.0 * math.sin(rad), 2.2, 1.1, 16,
                                     angle=math.degrees(rad)))
    return unary_union(out)


def star_ring():
    pts = []
    for i in range(10):
        r = 13.0 if i % 2 == 0 else 5.4
        a = math.pi / 2 + i * math.pi / 5
        pts.append((r * math.cos(a), r * math.sin(a)))
    star = Polygon(pts).buffer(0.25, join_style="mitre")
    ring = G.circle(0, 0, 17.0, 96).difference(G.circle(0, 0, 15.4, 96))
    return unary_union([star, ring])


def horseshoe():
    outer = G.ellipse(0, 1.5, 12.0, 14.0, 96)
    inner = G.ellipse(0, 1.5, 7.4, 9.6, 96)
    shoe = outer.difference(inner).difference(G.rect(9.0, 12.0, -4.5, -14.5))
    nails = unary_union([G.circle(10.0 * math.cos(math.radians(a)), 1.5 + 12.0 * math.sin(math.radians(a)), 0.7, 12)
                         for a in (-35, 5, 45, 135, 175, 215)])
    heels = unary_union([G.rect(4.6, 2.2, sx - 2.3, -13.6) for sx in (-6.9, 6.9)])
    return unary_union([shoe, heels]).difference(nails)


def flower_concho():
    petals = [G.ellipse(7.0 * math.cos(math.radians(a)), 7.0 * math.sin(math.radians(a)), 6.2, 3.0, 24, angle=a)
              for a in range(0, 360, 45)]
    g = unary_union(petals + [G.circle(0, 0, 4.4, 32)]).difference(G.circle(0, 0, 3.2, 32))
    return unary_union([g, G.circle(0, 0, 2.0, 24)])


def main():
    figures = [star_ring(), horseshoe(), flower_concho()]
    data = {"size_mm": [BW, BH], "plate": trimesh2d(cushion()), "rim": trimesh2d(rope_rim()),
            "border": trimesh2d(border_line()), "scroll": trimesh2d(scrollwork()),
            "corners": trimesh2d(corner_leaves()), "figures": [trimesh2d(g) for g in figures],
            "figure_backs": [trimesh2d(G.circle(0, 0, 18.8, 96)), trimesh2d(G.ellipse(0, 0, 16.5, 17.5, 96)),
                             trimesh2d(G.circle(0, 0, 15.5, 96))],
            "names": ["star_in_ring", "horseshoe", "flower_concho"]}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "props_relief.json"), "w", encoding="utf-8") as f:
        json.dump(data, f)
    print("wrote", os.path.join(OUT, "props_relief.json"))
    if len(sys.argv) > 1:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 3, figsize=(12, 3.4))
        for ax, g in zip(axs, figures):
            for geo, col in ((cushion(), "#9a9a9a"), (border_line(), "#dddddd"), (rope_rim(), "#c9a04a"),
                             (scrollwork(), "#e8e8e8"), (corner_leaves(), "#d4a84a"), (g, "#e0b850")):
                for q in G.polys(geo):
                    x, y = q.exterior.xy
                    ax.fill(x, y, color=col)
                    for i in q.interiors:
                        x, y = i.xy
                        ax.fill(x, y, color="#9a9a9a")
            ax.set_aspect("equal"); ax.axis("off")
        fig.savefig(sys.argv[1], dpi=80)


if __name__ == "__main__":
    main()
