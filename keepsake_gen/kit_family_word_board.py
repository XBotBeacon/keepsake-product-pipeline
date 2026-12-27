"""Kit (round 15, #191): family word board - a crossword-style board of the family's own names.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 191 (built from the written concept; no concept image):
  a crossword-style birch board with a grid, the family's names pre-engraved interlocking (DAVID, ELENA, SOFIA,
  LEO, plus BISCUIT the dog), coloured letter tiles in a walnut tile rack, the frame engraved "THE ROSSI FAMILY".
  Displayed on a living-room shelf.

Construction (flat parts, customer glues two pairs of layers):
  board    walnut 3.2 mm, 290 x 306 mm. It IS the frame: an 18 mm walnut border all round and a 34 mm bottom
           band engraved "THE ROSSI FAMILY". Two slots in its bottom edge take the feet (cross-lap).
  grid     birch 3 mm panel 254 x 254 mm, UV printed (Pololu): a 13 x 13 grid of 18 mm cells on a cream ground,
           the name cells printed in the three tile colours (one colour per name), then the name LETTERS
           ENGRAVED through the print (dark birch, tactile). The customer glues it on the walnut board, so the
           walnut shows as a raised frame round the printed grid.
  feet     2 walnut 6.4 mm cross-lap feet: the board stands upright on a shelf; slide them off to lay the board
           flat and play.
  tiles    32 letter tiles 16 x 16 mm, birch 3 mm, UV printed one of three colours with a white letter
           (cheaper than engraved Ponoko colour acrylic: see process_notes). No point values, no premium squares.
  rack     walnut tile rack: walnut 3.2 base + walnut 3.2 ring (customer glues) with a 8 x 4 tile well; the
           tiles sit flush with the walnut top.

THE SOLVER (solve()): any list of 3-8 names (2-11 letters, A-Z) is interlocked on the 13 x 13 grid (one free
row/column kept round the words): a root name across (longest first; every name gets a turn as the root
until all interlock), then a depth-first search places each next
name crossing a letter it shares with a placed name, with crossword rules (no side-by-side touching, a free
cell before and after every word, never two words in the same direction through a cell). It keeps the best of
up to ~40000 search nodes: most names interlocked, then most crossings, then the most compact and square block,
which is centred on the grid.
If a name shares no letter with the others (or no legal crossing fits), it is NOT dropped: it is placed as a
free-standing word in a clear part of the grid (not touching any other word) and the layout is flagged
CHECK in the manifest so Andrew can offer the customer a nickname or the surname as a bridge word. If even
that does not fit, the order fails with an error (too many / too long names for 13 x 13).

Personalisation (parameters; CSV batch):
    python kit_family_word_board.py --csv orders.csv [--name batch]
columns: family, names ("DAVID;ELENA;SOFIA;LEO;BISCUIT"), order_id. Writes per order the grid panel (cut + 600 dpi
print + engraving), the walnut board with its title, a layout preview txt, plus the batch manifest. Tiles, feet
and rack are fixed files (cut/printed in runs).

Blender (UV print textures with birch edges, then a living-room shelf preview):
    blender -b --factory-startup --python blender_build.py -- --no-render family-word-board
    blender -b --factory-startup --python kit_family_word_board.py -- --samples 64 family-word-board
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLUG = "family-word-board"


# ------------------------------------------------------------------ Blender side
def _blender_main():
    """UV prints on the top face only (laser-cut birch edges), a living-room shelf + wall, render, GLB."""
    import bpy
    import bmesh
    import json
    from mathutils import Vector
    import fixkit_post as FP
    import blender_build as BB
    slug = SLUG
    out = os.path.join(BB.MODELS, slug)
    meta = json.load(open(FP._meta_path(slug), encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{slug}.blend"))
    BB.setup_render()
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    uvm, prints, done = {}, [], set()
    edge_mat = None
    for o in objs:
        if o.get("material", "").startswith("birch") and o.material_slots and o.material_slots[0].material:
            edge_mat = edge_mat or o.material_slots[0].material
    for o in objs:
        base = o.name.split(".")[0]
        info = meta.get("uv", {}).get(base)
        if info is None:
            continue
        me = o.data
        if me.name in done:
            continue
        if True:
            done.add(me.name)
            x0, y0, x1, y1 = [v * 0.001 for v in info["bounds"]]
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
            uv = me.uv_layers.new(name="UVMap")
            for li, loop in enumerate(me.loops):
                co = me.vertices[loop.vertex_index].co
                uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
        if base not in uvm:
            m = bpy.data.materials.new(f"uvprint_{base}")
            m.use_nodes = True
            nt = m.node_tree
            b = nt.nodes.get("Principled BSDF")
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(os.path.join(out, "uv", info["file"]), check_existing=True)
            gam = nt.nodes.new("ShaderNodeGamma")
            gam.inputs["Gamma"].default_value = 1.2
            nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
            nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = 0.55
            b.inputs["Coat Weight"].default_value = 0.05
            m.diffuse_color = (0.7, 0.7, 0.7, 1)
            uvm[base] = m
            prints.append((nt, tex, b))
        # slot 0 = print (top face only), engraving slots stay, birch on the edges / back
        for i, slot in enumerate(o.material_slots):
            if i == 0 or (slot.material and slot.material.name.startswith("photo")):
                slot.material = uvm[base]
        if edge_mat is not None:
            o.data.materials.append(edge_mat)
            ei = len(o.material_slots) - 1
            for poly in me.polygons:
                if poly.material_index == 0 and poly.normal.z < 0.9:
                    poly.material_index = ei
    # ---- living-room shelf: a wide oak shelf plank and a painted wall behind
    bd = bpy.data.objects.get("_backdrop")
    if bd is not None:
        bpy.data.objects.remove(bd)

    def slab(name, size, loc, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    z0 = root.location.z
    shelf = BB.wood("shelf_oak", (0.62, 0.45, 0.28), (0.40, 0.26, 0.14), scale=1.6, rough=0.5)
    wall = BB.plain("wall_paint", (0.55, 0.60, 0.56), rough=0.9)
    slab("_shelf", (1.6, 0.30, 0.03), (0.0, -0.06, z0 - 0.015 - 0.0002), shelf)
    slab("_wall", (1.6, 0.02, 1.2), (0.0, 0.10, z0 + 0.4), wall)
    # a few books at the left end of the shelf (render only)
    cols = [(0.16, 0.22, 0.30), (0.55, 0.20, 0.14), (0.80, 0.70, 0.52), (0.20, 0.32, 0.24)]
    x = -0.30
    for i, c in enumerate(cols):
        w = 0.026 + 0.006 * (i % 2)
        h = 0.20 + 0.025 * ((i * 7) % 3)
        slab(f"_book{i}", (w, 0.15, h), (x, 0.0, z0 + h / 2), BB.plain(f"book{i}", c, rough=0.7))
        x += w + 0.002
    # small plant pot at the right
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.09, location=(0.30, 0.01, z0 + 0.045))
    pot = bpy.context.active_object
    pot.data.materials.append(BB.plain("pot", (0.85, 0.82, 0.76), rough=0.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0.30, 0.01, z0 + 0.12))
    leaf = bpy.context.active_object
    leaf.scale = (1.0, 1.0, 0.8)
    leaf.data.materials.append(BB.plain("leaf", (0.10, 0.28, 0.10), rough=0.6))
    sc = bpy.context.scene
    cam = sc.camera
    tgt = Vector((0.0, -0.06, z0 + 0.135))
    az, el, dist = math.radians(-18), math.radians(17), 0.80
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    sc.render.filepath = os.path.join(out, f"{slug}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{slug}.blend"), compress=True)
    for nt, tex, b in prints:
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    BB.export_glb(objs, root, os.path.join(out, f"{slug}.glb"))
    print(f"POST {slug}: {len(uvm)} UV-printed parts, GLB "
          f"{os.path.getsize(os.path.join(out, slug + '.glb')) / 1e6:.2f} MB", flush=True)


try:
    import bpy  # noqa: F401
    _IN_BLENDER = True
except ImportError:
    _IN_BLENDER = False

if _IN_BLENDER and __name__ == "__main__":
    _blender_main()
    raise SystemExit(0)

# ------------------------------------------------------------------ generator side
from shapely import affinity  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
import r13_xmas_a as XA  # noqa: E402
from builders import T, flat  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402

model.MATERIALS.setdefault("birch_3_uv", dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
R.RATE_ALIAS.setdefault("birch_3_uv", "birch_3")

# ------------------------------------------------------------------ parameters
FAMILY = "ROSSI"
NAMES = ["DAVID", "ELENA", "SOFIA", "LEO", "BISCUIT"]
# 3 print colours (sRGB): tiles cycle through them, each name's cells take one
COLOURS = [(30, 128, 140), (232, 98, 66), (238, 172, 38)]          # teal, coral, marigold
# 32 tiles, our own mix from English letter frequency (NOT any board game's distribution, no point values)
TILE_LETTERS = "AAAEEEEIIIOOURRSSTTNNLLDHCMBPGYF"
CREAM, GRIDC, WHITE = (248, 242, 228), (168, 146, 118), (255, 255, 255)

GRID, CELL = 13, 18.0                    # 13 x 13 cells, 234 mm
PAD = 10.0                               # printed margin round the grid
PANEL = GRID * CELL + 2 * PAD            # 254 mm grid panel
BORDER, BAND = 18.0, 34.0                # walnut frame: sides/top, bottom band with the title
BW, BH = PANEL + 2 * BORDER, PANEL + BORDER + BAND     # 290 x 306 walnut board
LET_CAP = 11.0                           # engraved name letters (cap, + 0.3 mm stroke boost)
TITLE_CAP = 11.0
FOOT_L, FOOT_H, FOOT_X = 92.0, 22.0, 122.0             # cross-lap feet
TILE, TILE_R, PITCH = 16.0, 2.2, 16.6
TCOLS, TROWS = 8, 4
RACK_RIM = 9.0
MAT_BOARD, MAT_GRID, MAT_FOOT, MAT_TILE, MAT_RACK = "walnut_3", "birch_3_uv", "walnut_6", "birch_3_uv", "walnut_3"
tW, tG, tF, tT, tR = T(MAT_BOARD), T(MAT_GRID), T(MAT_FOOT), T(MAT_TILE), T(MAT_RACK)

UV_SETUP, UV_SQFT = costing.UV_SETUP, costing.UV_SQFT
BATCH = 10            # grid panels of 10 orders ganged on one print layout (6 per 24 x 48 in bed -> 2 beds)
TILE_RUN = 20         # tile sets are a FIXED layout, printed 20 sets per setup
PRICE = 99.0
GLUE = 0.40           # ESTIMATE: wood-glue sachet
NODE_LIMIT = 40000


# ------------------------------------------------------------------ the solver
def clean(names):
    out = []
    for n in names:
        w = "".join(c for c in str(n).upper() if "A" <= c <= "Z")
        if w:
            out.append(w)
    return out


class Layout:
    """cells: {(r, c): letter}; words: [(word, r, c, 'H'|'V', interlocked)]."""

    def __init__(self, words, cells):
        self.words, self.cells = words, cells

    @property
    def free(self):
        return [w[0] for w in self.words if not w[4]]

    def text(self):
        rows = []
        for r in range(GRID):
            rows.append(" ".join(self.cells.get((r, c), ".") for c in range(GRID)))
        return "\n".join(rows)


def _fits(word, r, c, d, cells, dirs, need_cross, lim):
    dr, dc = (0, 1) if d == "H" else (1, 0)
    L = len(word)
    if (r - dr, c - dc) in cells or (r + dr * L, c + dc * L) in cells:
        return -1
    cross = 0
    for i, ch in enumerate(word):
        cell = (r + dr * i, c + dc * i)
        if cell in cells:
            if cells[cell] != ch or d in dirs[cell]:
                return -1
            cross += 1
        else:
            for nb in ((cell[0] + dc, cell[1] + dr), (cell[0] - dc, cell[1] - dr)):
                if nb in cells:
                    return -1
    if need_cross and (cross == 0 or cross == L):
        return -1
    if not need_cross and cross:
        return -1
    rs = [k[0] for k in cells] + [r, r + dr * (L - 1)]
    cs = [k[1] for k in cells] + [c, c + dc * (L - 1)]
    if max(rs) - min(rs) + 1 > lim or max(cs) - min(cs) + 1 > lim:
        return -1
    return cross


def _put(word, r, c, d, cells, dirs):
    dr, dc = (0, 1) if d == "H" else (1, 0)
    added = []
    for i, ch in enumerate(word):
        cell = (r + dr * i, c + dc * i)
        if cell not in cells:
            cells[cell] = ch
            dirs[cell] = set()
            added.append(cell)
        dirs[cell].add(d)
    return added


def _take(word, r, c, d, cells, dirs, added):
    dr, dc = (0, 1) if d == "H" else (1, 0)
    for i in range(len(word)):
        dirs[(r + dr * i, c + dc * i)].discard(d)
    for cell in added:
        del cells[cell]
        del dirs[cell]


def _candidates(word, cells, dirs, lim):
    seen, out = set(), []
    for (r0, c0), ch in cells.items():
        for i, wc in enumerate(word):
            if wc != ch:
                continue
            for d in ("H", "V"):
                if d in dirs[(r0, c0)]:
                    continue
                dr, dc = (0, 1) if d == "H" else (1, 0)
                key = (r0 - dr * i, c0 - dc * i, d)
                if key in seen:
                    continue
                seen.add(key)
                x = _fits(word, key[0], key[1], d, cells, dirs, True, lim)
                if x > 0:
                    out.append((x, key))
    return out


def _score(placed, cells, n_cross):
    rs = [k[0] for k in cells]
    cs = [k[1] for k in cells]
    h, w = max(rs) - min(rs) + 1, max(cs) - min(cs) + 1
    return (len(placed), n_cross, -(h * w), -abs(h - w))


def solve(names, grid=GRID, margin=1):
    """Interlock names on a grid x grid board. Returns a Layout (centred) or raises ValueError."""
    words = clean(names)
    if not 3 <= len(words) <= 8:
        raise ValueError(f"{len(words)} names: the board takes 3-8 names")
    lim = grid - 2 * margin
    for w in words:
        if not 2 <= len(w) <= lim:
            raise ValueError(f"name {w!r}: 2-{lim} letters A-Z")
    order = sorted(range(len(words)), key=lambda k: (-len(words[k]), k))
    first = order[0]
    cells, dirs = {}, {}
    _put(words[first], 0, 0, "H", cells, dirs)
    best = {"score": None, "placed": None}
    nodes = [0]
    placed = [(first, 0, 0, "H")]
    seen = set()
    limit = NODE_LIMIT

    def rec(remaining, n_cross):
        nodes[0] += 1
        sc = _score(placed, cells, n_cross)
        if best["score"] is None or sc > best["score"]:
            best["score"], best["placed"] = sc, list(placed)
        if not remaining or nodes[0] > limit:
            return
        # every (name, crossing) is a branch, most-constrained name first; seen states are skipped
        opts = [(k, _candidates(words[k], cells, dirs, lim)) for k in remaining]
        opts = [o for o in opts if o[1]]
        opts.sort(key=lambda o: (len(o[1]), -len(words[o[0]])))
        for k, cands in opts:
            cands.sort(key=lambda x: -x[0])
            for x, (r, c, d) in cands:
                key = frozenset(placed + [(k, r, c, d)])
                if key in seen:
                    continue
                seen.add(key)
                added = _put(words[k], r, c, d, cells, dirs)
                placed.append((k, r, c, d))
                rec([j for j in remaining if j != k], n_cross + x)
                placed.pop()
                _take(words[k], r, c, d, cells, dirs, added)
                if nodes[0] > limit or best["score"][0] == len(words):
                    return

    # every name gets a turn as the root (longest first) unless all names already interlock
    limit = NODE_LIMIT // len(words)
    for first in order:
        if best["score"] is not None and best["score"][0] == len(words):
            break
        cells.clear()
        dirs.clear()
        seen.clear()
        _put(words[first], 0, 0, "H", cells, dirs)
        placed[:] = [(first, 0, 0, "H")]
        nodes[0] = 0
        rec([k for k in order if k != first], 0)
    # rebuild the best interlocked set
    cells, dirs = {}, {}
    final = []
    for k, r, c, d in best["placed"]:
        _put(words[k], r, c, d, cells, dirs)
        final.append([words[k], r, c, d, True, k])
    left = [k for k in order if k not in {p[0] for p in best["placed"]}]
    # centre the interlocked block on the grid
    rs = [p[0] for p in cells]
    cs = [p[1] for p in cells]
    h, w = max(rs) - min(rs) + 1, max(cs) - min(cs) + 1
    dr = (grid - h) // 2 - min(rs)
    dc = (grid - w) // 2 - min(cs)
    for f in final:
        f[1] += dr
        f[2] += dc
    cells, dirs = {}, {}
    for f in final:
        _put(f[0], f[1], f[2], f[3], cells, dirs)
    # names that cannot interlock: free-standing, clear of every other word, flagged CHECK
    for k in left:
        wd, done = words[k], False
        spots = []
        for d in ("H", "V"):
            for r in range(margin, grid - margin):
                for c in range(margin, grid - margin):
                    dr_, dc_ = (0, 1) if d == "H" else (1, 0)
                    if r + dr_ * (len(wd) - 1) >= grid - margin or c + dc_ * (len(wd) - 1) >= grid - margin:
                        continue
                    halo = [(r + dr_ * i + a, c + dc_ * i + b) for i in range(-1, len(wd) + 1)
                            for a in (-1, 0, 1) for b in (-1, 0, 1)]
                    if any(x in cells for x in halo):
                        continue
                    dist = abs(r - grid // 2) + abs(c - grid // 2)
                    spots.append((dist, r, c, d))
        if spots:
            _, r, c, d = min(spots)
            _put(wd, r, c, d, cells, dirs)
            final.append([wd, r, c, d, False, k])
            done = True
        if not done:
            raise ValueError(f"name {wd!r} shares no letter with the others and no free space is left on the "
                             f"{grid} x {grid} grid")
    final.sort(key=lambda f: f[5])
    return Layout([tuple(f[:5]) for f in final], cells)


# ------------------------------------------------------------------ geometry
def cell_xy(r, c):
    """Lower-left corner of cell (row r from the top, col c) in grid-panel coordinates."""
    return PAD + c * CELL, PAD + (GRID - 1 - r) * CELL


def word_colour(lay):
    """Colour per cell: each name one colour, in turn; a crossing keeps the first name's colour."""
    col = {}
    for i, (wd, r, c, d, _) in enumerate(lay.words):
        dr, dc = (0, 1) if d == "H" else (1, 0)
        for j in range(len(wd)):
            col.setdefault((r + dr * j, c + dc * j), COLOURS[i % len(COLOURS)])
    return col


def letter_glyph(ch, cx, cy, cap, font="sans_bold", boost=0.3):
    g = G.text(ch, font, cap, 0, 0, "left")
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2)
    return g.buffer(boost, quad_segs=4) if boost else g


def grid_parts(lay):
    """Grid panel outline, print layers, engraving (the name letters)."""
    out = G.rrect(PANEL, PANEL, 3.0)
    cols = word_colour(lay)
    layers = [(out, CREAM)]
    lines = []
    for i in range(GRID + 1):
        v = PAD + i * CELL
        lines.append(box(v - 0.6, PAD - 0.6, v + 0.6, PAD + GRID * CELL + 0.6))
        lines.append(box(PAD - 0.6, v - 0.6, PAD + GRID * CELL + 0.6, v + 0.6))
    frame_line = G.rrect(PANEL - 8, PANEL - 8, 2.0, 4, 4).difference(G.rrect(PANEL - 10, PANEL - 10, 1.5, 5, 5))
    layers.append((frame_line, GRIDC))           # separate layers: the ring's hole would erase the grid
    layers.append((unary_union(lines), GRIDC))
    by_col = {}
    for (r, c), rgb in cols.items():
        x, y = cell_xy(r, c)
        by_col.setdefault(rgb, []).append(G.rrect(CELL - 2.0, CELL - 2.0, 1.6, x + 1.0, y + 1.0))
    for rgb, gs in by_col.items():
        layers.append((unary_union(gs), rgb))
    eng = []
    for (r, c), ch in lay.cells.items():
        x, y = cell_xy(r, c)
        eng.append(letter_glyph(ch, x + CELL / 2, y + CELL / 2, LET_CAP))
    return out, layers, unary_union(eng)


def board_shape():
    s = G.rrect(BW, BH, 6.0)
    for sx in (BW / 2 - FOOT_X, BW / 2 + FOOT_X):
        w = tF + SLOT_CLEARANCE
        s = s.difference(box(sx - w / 2, -1, sx + w / 2, FOOT_H / 2))
    return s


def title_geom(family):
    t = f"THE {family.upper()} FAMILY"
    g = G.text(t, "serif_bold", TITLE_CAP, BW / 2, BAND / 2 - TITLE_CAP / 2, "center", tracking=1.6,
               max_w=2 * (FOOT_X - 12))
    return g


def foot_shape():
    s = G.rrect(FOOT_L, FOOT_H, 8.0)
    s = s.union(box(0, 0, FOOT_L, 8))            # square bottom so it sits flat
    s = s.union(box(0, 0, 8, FOOT_H / 2)).union(box(FOOT_L - 8, 0, FOOT_L, FOOT_H / 2))
    w = tW + SLOT_CLEARANCE
    # notch from the top, centred on the board plane
    return s.difference(box(FOOT_L / 2 - w / 2, FOOT_H / 2, FOOT_L / 2 + w / 2, FOOT_H + 1))


def tile_shape():
    return G.rrect(TILE, TILE, TILE_R)


def tile_layers(ch, rgb):
    s = tile_shape()
    return [(s, rgb), (letter_glyph(ch, TILE / 2, TILE / 2 - 0.2, 8.6, boost=0.15), WHITE)]


def rack_dims():
    ww, wh = TCOLS * PITCH + 0.6, TROWS * PITCH + 0.6
    return ww, wh, ww + 2 * RACK_RIM, wh + 2 * RACK_RIM


# ------------------------------------------------------------------ parts
def build_parts(family=FAMILY, names=NAMES, write_uv=True):
    lay = solve(names)
    gout, glayers, geng = grid_parts(lay)
    parts = []
    # walnut board (the frame), upright, its back face at y = +tW/2
    yb = tW / 2
    parts.append(Part("board_walnut", MAT_BOARD, board_shape(), engrave=title_geom(family),
                      poses=[Pose((-BW / 2, yb, 0.0), (90, 0, 0))],
                      note=f"Walnut 3.2 mm board = the frame. Engrave \"THE {family.upper()} FAMILY\" in the bottom "
                           f"band. Two foot slots in the bottom edge."))
    parts.append(Part("grid_panel", MAT_GRID, gout, engrave=geng, photo=gout.buffer(-0.01),
                      poses=[Pose((-PANEL / 2, yb - tW, BAND), (90, 0, 0))],
                      note="Birch 3 mm: UV print the grid (uv_print/grid_panel_600dpi.png), THEN engrave the name "
                           "letters through the print on the same registration, then cut. Customer glues it on the "
                           "walnut board, 18 mm from the sides/top, 34 mm from the bottom."))
    if write_uv:
        fixkit_post.uv_print(SLUG, "grid_panel", gout, glayers, bg=CREAM, tex_px_mm=8.0)
    # feet: local x = depth (world +y), local y = height; thickness toward +x
    fposes = [Pose((sx - tF / 2, -FOOT_L / 2, 0.0), (90, 0, 90)) for sx in (-FOOT_X, FOOT_X)]
    parts.append(Part("foot", MAT_FOOT, foot_shape(), poses=fposes,
                      note="Cross-lap foot (x2): slides up into the board's bottom slots."))
    # rack (tray) in front of the board, turned a little
    ww, wh, rw, rh = rack_dims()
    rx, ry, rot = 22.0, -160.0, 6.0
    rack_out = G.rrect(rw, rh, 6.0)
    ring = rack_out.difference(G.rrect(ww, wh, 1.0, RACK_RIM, RACK_RIM))

    def rpose(lx, ly, z):
        a = math.radians(rot)
        x = rx + lx * math.cos(a) - ly * math.sin(a)
        y = ry + lx * math.sin(a) + ly * math.cos(a)
        return Pose((x, y, z), (0, 0, rot))

    parts.append(Part("rack_base", MAT_RACK, rack_out, poses=[rpose(0, 0, 0)], note="Tile rack bottom, walnut 3.2."))
    parts.append(Part("rack_ring", MAT_RACK, ring, poses=[rpose(0, 0, tR)],
                      note=f"Tile rack ring, walnut 3.2 ({TCOLS} x {TROWS} tile well). Customer glues it on the base."))
    # tiles: one Part per (letter, colour), all sitting in the rack well
    groups = {}
    for i, ch in enumerate(TILE_LETTERS):
        rgb = COLOURS[i % len(COLOURS)]
        rr, cc = divmod(i, TCOLS)
        lx = RACK_RIM + 0.3 + cc * PITCH + (PITCH - TILE) / 2
        ly = rh - RACK_RIM - 0.3 - (rr + 1) * PITCH + (PITCH - TILE) / 2
        groups.setdefault((ch, rgb), []).append(rpose(lx, ly, tR))
    for (ch, rgb), poses in sorted(groups.items()):
        nm = f"tile_{ch}_{COLOURS.index(rgb) + 1}"
        s = tile_shape()
        parts.append(Part(nm, MAT_TILE, s, photo=s.buffer(-0.01), poses=poses,
                          note=f"Letter tile {ch}, birch 3 mm, UV printed colour {COLOURS.index(rgb) + 1} with a white "
                               f"letter (fixed tile-set layout)."))
        if write_uv:
            fixkit_post.uv_print(SLUG, nm, s, tile_layers(ch, rgb), bg=rgb, tex_px_mm=10.0)
    return parts, lay


# ------------------------------------------------------------------ cost
def print_sqft():
    grid = PANEL * PANEL / 92903.04
    tiles = len(TILE_LETTERS) * TILE * TILE / 92903.04
    return grid, tiles


def uv_cost():
    g, t = print_sqft()
    return (g + t) * UV_SQFT + UV_SETUP / BATCH + UV_SETUP / TILE_RUN


TOUCH = [
    ("UV print the tile-set layout (fixed file, 20 sets per run), cut the tiles", "Pololu",
     "Never changes: printed in bulk runs"),
    ("Print + engrave + cut the week's grid panels (one ganged print layout per batch)", "Pololu",
     "`python kit_family_word_board.py --csv orders.csv` writes each order's panel print, engraving and cut file"),
    ("Cut + engrave the walnut boards (title per order), feet and rack layers", "Ponoko",
     "Walnut is a Ponoko material; the per-order title is the only change"),
    ("Pack the Pololu and Ponoko parts into one kit box", "Andrew",
     "Two parcels meet at Andrew; ask Ponoko to ship to Pololu to pack, or move the walnut parts to Pololu birch"),
    ("Collect names into the CSV, check any CHECK layouts (a name that cannot interlock)", "Andrew",
     "~10 min per batch; an order form writing the CSV removes it"),
    ("Glue the grid panel on the walnut board and the rack ring on its base (1 h)", "Customer", ""),
]

NOTES_HEAD = """Round 15 kit #191, built from the WRITTEN concept (no concept image, no Codex: every shape is hand-drawn shapely geometry; letters are `geom.FONTS` sans_bold / serif_bold).

**What it is.** A crossword of the family's own names on a 13 x 13 grid. The grid panel (birch 3 mm) is UV printed: cream ground, soft taupe grid, every name's cells in one of three colours; then the name letters are ENGRAVED through the print (dark, tactile, as the concept asks). It is glued on a walnut 3.2 mm board that is also the frame (18 mm border, 34 mm bottom band engraved "THE ROSSI FAMILY"). Two walnut cross-lap feet stand it upright on a shelf; slide them off and lay it flat to play: the 32 colour tiles in the walnut rack are used to build new words off the family names (house rules on the card: any real word that crosses a name scores its letter count, family names double). 290 x 306 mm board + 151 x 85 mm rack.

**The solver.** `solve(names)` interlocks any 3-8 names (2-11 letters) on the 13 x 13 grid: each name in turn as the root (longest first), then a depth-first search over legal crossings (crossword rules: no side-by-side touching, free cells at both word ends, one word per direction per cell), most-constrained name first, best of ~40k nodes by (names interlocked, crossings, compact, square), centred. **If a name cannot interlock** (no shared letter, e.g. "LYNN" with "OTTO"), it is still engraved, as a free-standing word in a clear part of the grid, and the CSV manifest marks the order CHECK so Andrew can offer a bridge word (the surname or a nickname). If even that does not fit, the order errors out. Default ROSSI layout: all 5 names interlocked.

**No board-game trade dress.** No premium/bonus squares (every empty cell is the same), no centre star, no letter point values, colour tiles (not ivory), our own 32-tile letter mix from English letter frequency, no game name. The product is called a family word board.

**Tiles: printed birch, not acrylic (decision).** Engraved Ponoko colour acrylic tiles would cost ~$0.75 each (cut + $1/sq in engraving) vs ~$0.47 for UV-printed birch tiles on a fixed layout ganged in runs; birch also keeps the tiles at Pololu with the grid print. Acrylic tiles in 3 Ponoko colours (blue, orange, yellow) remain a drop-in swap (+~$9/kit) if Andrew wants the glossy look.

**Vendor split.** Pololu: grid panel (birch, UV print + engraving) and the 32 printed birch tiles. Ponoko: walnut board/frame (engraved title), 2 feet, rack base + ring (walnut is Ponoko-only). Two vendors because the brief's sourcing table puts walnut at Ponoko and UV print at Pololu; a birch-only board (Pololu only) is the cheaper fallback."""


@product
def family_word_board(family=FAMILY, names=NAMES):
    fixkit_post.reset(SLUG)
    parts, lay = build_parts(family, names)
    ww, wh, rw, rh = rack_dims()
    summary = (f"Family word board \"THE {family.upper()} FAMILY\": {BW:.0f} x {BH:.0f} mm walnut-framed board "
               f"({BW / 25.4:.1f} x {BH / 25.4:.1f} in) standing on two walnut feet, with the names "
               f"{', '.join(w[0] for w in lay.words)} engraved interlocking on a UV-printed 13 x 13 crossword grid, "
               f"plus {len(TILE_LETTERS)} colour letter tiles in a {rw:.0f} x {rh:.0f} mm walnut tile rack.")
    prod = Product(
        SLUG, "Family Word Board", PRICE, "family", summary, parts,
        camera="front_3q", priority=1,
        hardware=["1 x wood glue sachet, 10 ml (PVA) for the grid panel and the rack ring",
                  "1 x printed rules card (house rules for the word game)"],
        assembly=[
            "Peel any masking from the printed grid panel and the walnut parts.",
            "Lay the walnut board face up. Put the grid panel on it (printed face up) and check the fit: 18 mm "
            "of walnut shows at the sides and top, 34 mm with the family name at the bottom.",
            "Lift the panel, spread a thin layer of wood glue on its back, keeping 10 mm from the edges. Put it "
            "back square, press it down and weigh it with books for 1 hour. Wipe off any squeeze-out.",
            "Glue the rack ring onto the rack base the same way, edges flush. Let it dry 1 hour.",
            "Stand the board up: slide the two walnut feet up into the slots in its bottom edge (the notch in "
            "each foot meets the slot in the board). It stands on any shelf.",
            "Put the 32 letter tiles in the rack. To play, slide the feet off and lay the board flat; build new "
            "words off the family names with the tiles (rules on the card).",
        ],
        sample_text=f"THE {family.upper()} FAMILY / " + " ".join(w[0] for w in lay.words),
        personalization="FAMILY (surname for the frame) and NAMES: 3-8 first names / pet names, 2-11 letters each "
                        "(A-Z; accents and spaces are dropped). The layout is computed automatically; names that "
                        "cannot interlock are shown free-standing and the order is flagged for a check.",
    )
    prod._hw_cost = GLUE + 0.35 + uv_cost()
    prod._max_mm = BH
    box_c = 7.0
    g, t = print_sqft()
    market = ("custom name-crossword wall/shelf pieces sell for about $49-99 on Etsy; with a playable tile set "
              "and walnut frame, $99 is the top of that band")
    hw = (f"(glue $0.40, rules card $0.35; UV print {g + t:.2f} sq ft x ${UV_SQFT:.0f} = ${(g + t) * UV_SQFT:.2f}; "
          f"setup ${UV_SETUP:.0f}/{BATCH} grid layout + ${UV_SETUP:.0f}/{TILE_RUN} tile layout) ")
    prod = XA.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=box_c, market=market, hw_note=hw)
    p50 = XA.price_for(prod, 0.5, 10, box_c)
    prod.process_notes += verdict(prod, p50, lay)
    return prod


def verdict(prod, p50, lay):
    rows = R._part_rows(prod)
    rate = lambda m: costing.RATES[R.RATE_ALIAS.get(m, m)]          # noqa: E731
    cut = sum(p.qty * p.shape.boundary.length / 25.4 * rate(m)[2] for _, v, m, p in rows)
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in prod.parts)
    tiles = sum(v for _, v, m, p in rows if p.name.startswith("tile_"))
    free = lay.free
    return (f"\n\n**Layout.** {len(lay.words)} names, "
            + ("all interlocked" if not free else f"NOT interlocked (free-standing, CHECK): {', '.join(free)}")
            + ":\n\n```\n" + lay.text() + "\n```\n"
            + f"\n**Price decision (FLAG FOR ANDREW).** ${PRICE:.0f} is the top of the $49-99 Etsy band. 50% at the "
              f"costing.py rates needs **${p50:.0f}**. Laser cost is mostly cut length at the $/inch estimates "
              f"(${cut:.2f}: the 32 tiles alone ${tiles:.2f}) and engraving at $1/sq in ({eng:.1f} sq in: every name "
              f"letter is its own block). Material already cut: the walnut board IS the frame (no separate frame "
              f"ring), 3 mm birch panel, printed tiles instead of engraved acrylic, the rack is two 3.2 mm layers, "
              f"grid lines printed not engraved. Further levers: (1) tiles cut as a shared-line grid (square "
              f"corners) halves their cut length (~-${tiles * 0.45:.0f}); (2) print the name letters instead of "
              f"engraving (~-${eng * 0.8:.0f}) but the concept asks for engraving; (3) a machine-time quote "
              f"(Etsy sellers cut this in-house in ~15 min). Get a real Pololu + Ponoko quote before listing.\n")


# ------------------------------------------------------------------ CSV batch
def run_batch(csv_path, batch_name=None):
    import csv as _csv
    batch_name = batch_name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(R.PROD_DIR, SLUG, "batch", batch_name)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        fam = r.get("family", "") or FAMILY
        names = [n for n in r.get("names", "").replace(",", ";").split(";") if n.strip()]
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        rec = {"row": i, "order_id": oid, "family": fam, "names": ";".join(names), "free_standing": "",
               "files": "", "status": ""}
        try:
            lay = solve(names)
        except Exception as e:   # noqa: BLE001
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        gout, glayers, geng = grid_parts(lay)
        base = f"{oid}_{R.tag(fam)}"
        R.write_part_files(Part("grid_panel", MAT_GRID, gout, engrave=geng), out, base + "__grid_panel",
                           f"{SLUG} - grid panel - {fam} - {model.MATERIALS[MAT_GRID]['label']}")
        fixkit_post._paint(gout, glayers, CREAM, 600 / 25.4, os.path.join(out, base + "__grid_print_600dpi.png"))
        R.write_part_files(Part("board_walnut", MAT_BOARD, board_shape(), engrave=title_geom(fam)), out,
                           base + "__board_walnut", f"{SLUG} - walnut board - THE {fam.upper()} FAMILY")
        with open(os.path.join(out, base + "__layout.txt"), "w", encoding="utf-8") as f:
            f.write(lay.text() + "\n")
        rec.update(free_standing=";".join(lay.free), files=base + "__*",
                   status="OK" if not lay.free else "CHECK (name not interlocked)")
        man.append(rec)
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=list(man[0].keys()) if man else ["row"])
        w.writeheader()
        w.writerows(man)
    return out, man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family word board: per-order grid panels + walnut boards")
    ap.add_argument("--csv", required=True, help="columns family, names (; separated), order_id")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:30]:30} {m['family']:12} {m['names']}")
    print("->", out)
    sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
