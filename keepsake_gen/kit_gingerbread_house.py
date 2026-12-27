"""Kit: Gingerbread house (concept round8 #72, `72-gingerbread.png`).

FIX 2026-10-29 (audit AUDIT_2 #73): 93 pieces / ~1 h gluing for $89, 43 red 6 mm candy dots (no 6 mm
colour stock), cherry ply (not stocked), frosted white from a third source. Old module:
_replaced/kit_gingerbread_house_pre_fix.py. Now:
  * walls, roof, door, chimney: solid walnut 3.2 mm (Ponoko), the stain-free gingerbread brown;
  * all icing is ONE material, white 3 mm LED-diffusing acrylic UV colour printed at Pololu: the candy
    dots, shingle scallop lines, peppermint swirl, red bow and warm window glow are PRINTED, not glued;
  * each roof slope gets ONE icing sheet (was 5 strips), each window ONE piece (was frame + sill + pane
    + 3 candies), no loose candy dots: 33 pieces instead of 95.

A slot-together gingerbread-style house that glows from inside, flat-pack:

  walls    4 finger-jointed walnut 3.2 mm walls. The front and back are gables; their gable tabs
           pass up through slots in the two roof panels (same walnut) and lock them.
           The walls stand loose in slots in a 3 mm birch base, so the house lifts straight
           off to switch the LED tealight on.
  icing    white 3 mm acrylic, UV printed (fixed layout, one $50 setup per batch): one scalloped
           icing sheet per roof slope (printed shingle rows + red candy dots), a scalloped chevron
           under each gable edge, one-piece windows (scalloped frame, mullions, amber-printed pane,
           sill with printed candies), the door frame, plaque border, chimney cap + drip, step, the
           peppermint disc (printed red swirl) and the bow on the wreath (printed red).
  wreath   gold mirror acrylic 3 mm (Ponoko) round the gable window.
  plaque   birch scroll plaque on a white border above the door, engraved
           "THE KIM FAMILY BAKERY" (parameter `name`).
  light    one bought-in LED tealight standing on the base inside.

Engraving is on the top (outward) face only: the plaque text and the door planks.
UV print files: 06_Production_Files/gingerbread-house/uv_print/ (300 dpi RGBA, registered to each
part outline). Render textures: 05_3D_Models/gingerbread-house/uv/.
Blender post-step (puts the prints on the parts, re-renders, re-exports the GLB):
  blender -b --factory-startup --python kit_gingerbread_house.py -- --samples 64
World axes: X right, -Y toward the viewer, Z up. House footprint centred on the origin.
"""
import json
import os
import sys

SLUG = "gingerbread-house"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
UV_TEX = os.path.join(ROOT, "05_3D_Models", SLUG, "uv")
UV_PROD = os.path.join(ROOT, "06_Production_Files", SLUG, "uv_print")


# ---------------------------------------------------------------- Blender post-step
def _blender_uv():
    """Replace the base material of every printed part with its print texture (planar map over the
    part outline), re-render the preview, save the .blend and re-export the GLB."""
    import bpy
    sys.path.insert(0, HERE)
    import blender_build as BB
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    meta = json.load(open(os.path.join(UV_TEX, "uv_meta.json"), encoding="utf-8"))
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    done, prints = set(), []
    for o in objs:
        base = o.name.split(".")[0]
        if base not in meta or o.data.name in done:
            continue
        done.add(o.data.name)
        me = o.data
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        uv = me.uv_layers.new(name="UVMap")
        for li, loop in enumerate(me.loops):
            co = me.vertices[loop.vertex_index].co
            uv.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
        m = bpy.data.materials.new(f"uvprint_{base}")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(UV_TEX, meta[base]["file"]), check_existing=True)
        gam = nt.nodes.new("ShaderNodeGamma")      # render only: the studio light washes prints out
        gam.inputs["Gamma"].default_value = 1.3
        nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
        nt.links.new(gam.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.6
        m.diffuse_color = (0.95, 0.93, 0.9, 1)
        prints.append((nt, tex, b))
        for i, sm in enumerate(me.materials):
            if sm is not None and not sm.name.startswith("engrave"):
                me.materials[i] = m
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
    for nt, tex, b in prints:     # GLB: true print colours straight from the texture
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
    print(f"UVPRINT {SLUG}: {len(prints)} printed parts, GLB "
          f"{os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        _IN_BLENDER = True
    except ImportError:
        _IN_BLENDER = False
    if _IN_BLENDER:
        _blender_uv()
        raise SystemExit(0)

import math  # noqa: E402

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

NAME = "THE KIM FAMILY BAKERY"
PRICE = 89

# ---------------------------------------------------------------- materials
# All icing: white LED-diffusing cast acrylic 3 mm, UV colour printed at Pololu (key contains "uv").
# Unprinted icing parts render matte white ('paper'); printed ones get their texture in the post-step.
MATERIALS.setdefault("acrylic_icing_uv_3", dict(
    t=3.0, label='Cast acrylic, white 3 mm (LED-diffusing), UV colour printed on the front face (Pololu)',
    render="paper", laser=True))
# The same white sheet, cut but not printed (gable trim, door frame, plaque border, chimney drip, step, pane).
MATERIALS.setdefault("acrylic_icing_white_3", dict(
    t=3.0, label='Cast acrylic, white 3 mm (LED-diffusing), unprinted (Pololu)', render="paper", laser=True))

# Walnut is the stain-free gingerbread brown (no cherry, no stain).
WOOD_3 = "walnut_3"
B3, B6, AC, GOLD = WOOD_3, "birch_3", "acrylic_icing_uv_3", "acrylic_gold_3"
AW = "acrylic_icing_white_3"     # unprinted white parts (no UV cost)
LIGHT3 = "birch_3"                # plaque and step: pale birch, as in the concept
T3, T6, TA, TG = (MATERIALS[k]["t"] for k in (B3, B6, AC, GOLD))

# ---------------------------------------------------------------- UV print colours (RGB)
C_ICING = (244, 242, 237)
C_RED = (196, 22, 32)
C_LINE = (196, 178, 160)          # shingle scallop shadow lines
C_GLOW = (255, 196, 96)           # translucent amber ink on the window panes
PRINTS = {}                       # part name -> (shape, [(geom, rgb), ...]); filled by the build
TC = 2 * T3                       # chimney half-depth: 4 glued layers of the wall ply
TL = MATERIALS[LIGHT3]["t"]

# ---------------------------------------------------------------- sizes (mm)
W, Dp, Hw = 180.0, 190.0, 145.0   # front/back wall width, side wall length, eave height
PITCH = 55.0                      # roof pitch (deg)
OV, OVY = 12.0, 10.0              # roof overhang at the eaves (along the slope) / at the gables
GTAB_W = 12.0                     # gable tabs through the roof
WALL_TAB_W = 16.0
LIFT_CLR = 0.3                    # extra clearance so the house lifts off the base
BASE_M, BASE_FRONT, BASE_BACK = 18.0, 32.0, 14.0
Z0 = T6                           # wall bottom = base top
CANDY_R = 4.5
EAVE_DRIP, EAVE_H = 8.0, 34.0     # eave icing strip: overhang past the roof edge / height
N_ROWS = 4                        # shingle rows above the eave strip
RIDGE_GAP = 0.5                   # shingles stop this far below the top of each roof panel
TEA_R, TEA_H = 19.0, 16.0

P = math.radians(PITCH)
C, S = math.cos(P), math.sin(P)
APEX = Hw + W / 2 * math.tan(P)
S_EDGE = (W / 2) / C                       # gable sloped edge length
SL = OV + S_EDGE                           # left roof panel slope length (ends at the ridge)
SR = SL + T3 / math.sin(2 * P)             # right panel laps over the left at the ridge
LR = Dp + 2 * OVY                          # roof panel length
V_ROWS0 = EAVE_H - EAVE_DRIP               # first shingle row starts here (roof-local v)
HR = (SL - RIDGE_GAP - V_ROWS0) / N_ROWS   # shingle row height
TAB_ROW = 1                                # the gable tab comes up through this shingle row
GTAB_S = V_ROWS0 + HR * (TAB_ROW + 0.5) - OV   # gable tab centre, along the slope from the eave corner

SIDES = {   # rot (Blender XYZ deg), along-wall unit u, outward normal n
    "front": ((90, 0, 0), (1, 0), (0, -1)),
    "right": ((90, 0, 90), (0, 1), (1, 0)),
    "back":  ((90, 0, 180), (-1, 0), (0, 1)),
    "left":  ((90, 0, -90), (0, -1), (-1, 0)),
}
HALF = {"front": (W / 2, Dp / 2), "back": (W / 2, Dp / 2), "right": (Dp / 2, W / 2), "left": (Dp / 2, W / 2)}
RANK = {"front": 0, "back": 1, "right": 2, "left": 3}
NEIGH = {"front": ("left", "right"), "right": ("front", "back"),
         "back": ("right", "left"), "left": ("back", "front")}


# ================================================================ pose helpers
def rot_matrix(rot):
    a, b, c = (math.radians(x) for x in rot)
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    rx = [[1, 0, 0], [0, ca, -sa], [0, sa, ca]]
    ry = [[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]
    rz = [[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]

    def mul(m, n):
        return [[sum(m[i][k] * n[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(rz, mul(ry, rx))


def child_pose(pose, dx, dy, dz):
    """Pose of a part lying in the parent's local frame at local offset (dx, dy, dz)."""
    R = rot_matrix(pose.rot)
    loc = [pose.loc[i] + R[i][0] * dx + R[i][1] * dy + R[i][2] * dz for i in range(3)]
    return Pose(tuple(loc), pose.rot)


def wall_pose(side, layer, t, u, z):
    """Pose of a flat layer on the OUTSIDE of wall `side` (layer = 0 is the wall itself,
    otherwise the distance of the layer's outer face from the wall's outer face; negative
    = inside). u = start along the wall (0 = its left end seen from outside), z = wall-local
    height of the part's local y = 0 (wall bottom = 0). Local +Z faces outward."""
    rot, uu, n = SIDES[side]
    hl, D = HALF[side]
    D = D + layer
    a = -hl + u
    return Pose((n[0] * (D - t) + uu[0] * a, n[1] * (D - t) + uu[1] * a, Z0 + z), rot)


def wall_rect(side, u_c, w, clr):
    """World-XY footprint of a wall-bottom tab + clearance (a base slot)."""
    _, u, n = SIDES[side]
    hl, D = HALF[side]
    t = T3
    a = -hl + u_c
    cx, cy = n[0] * (D - t / 2) + u[0] * a, n[1] * (D - t / 2) + u[1] * a
    lu, ln = (w + clr) / 2, (t + clr) / 2
    hx = abs(u[0]) * lu + abs(n[0]) * ln
    hy = abs(u[1]) * lu + abs(n[1]) * ln
    return box(cx - hx, cy - hy, cx + hx, cy + hy)


def norm(g):
    """Translate a shape so its bounds start at (0, 0); returns (shape, minx, miny)."""
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny), minx, miny


def on_wall(name, mat, g, places, note="", engrave=None, prints=None):
    """One Part with a pose per placement. g is in wall coordinates (u, z);
    places = [(side, layer, du, dz)]: the same shape shifted by (du, dz) on that wall.
    prints = [(geom in the same wall coordinates, rgb)]: the part's UV print layers."""
    t = MATERIALS[mat]["t"]
    s, mx, my = norm(g)
    eng = affinity.translate(engrave, -mx, -my) if engrave is not None else None
    if prints:
        PRINTS[name] = (s, [(affinity.translate(pg, -mx, -my).intersection(s), c) for pg, c in prints])
    return Part(name, mat, s, engrave=eng, note=note,
                poses=[wall_pose(sd, layer, t, mx + du, my + dz) for sd, layer, du, dz in places])


def ring_panel(side, A, B):
    left, right = NEIGH[side]
    edges = {"u0": RANK[side] < RANK[left], "u1": RANK[side] < RANK[right], "v0": None, "v1": None}
    corners = {(cu, cv): RANK[side] < RANK[nb] for cu, nb in (("u0", left), ("u1", right))
               for cv in ("v0", "v1")}
    return G.finger_panel(A, B, T3, edges, corners)


# ================================================================ shapes
def scallop_strip(L, H, pitch, r_k=0.56):
    """Strip L x H whose bottom edge is a row of round scallops (tips at y = 0)."""
    n = max(2, int(round(L / pitch)))
    p = L / n
    r = p * r_k
    g = unary_union([G.rect(L, H - r, 0, r)] + [G.circle(p * (i + 0.5), r, r, 32) for i in range(n)])
    return g.intersection(G.rect(L, H + 1, 0, -1)).buffer(0)


def window_opening(ww, wh):
    return G.arch_top(ww, wh, 0, 0, rise=ww / 2)


WIN_W, WIN_H = 34.0, 56.0


def window_frame(ww=WIN_W, wh=WIN_H, fw=5.0, bump=3.2):
    op = window_opening(ww, wh)
    outer = op.buffer(fw, quad_segs=16).intersection(G.rect(ww + 40, wh + 40, -20, 0))
    cx, cz, R = ww / 2, wh - ww / 2, ww / 2 + fw
    bumps = [G.circle(cx + R * math.cos(math.radians(a)), cz + R * math.sin(math.radians(a)), bump, 20)
             for a in range(0, 181, 20)]
    bars = unary_union([G.rect(3.0, wh, ww / 2 - 1.5, 0), G.rect(ww, 3.0, 0, (wh - ww / 2) * 0.55)])
    frame = unary_union([outer] + bumps).difference(op)
    return unary_union([frame, bars.intersection(op.buffer(0.5))]).intersection(
        G.rect(ww + 40, wh + 40, -20, 0)).buffer(0)


def window_sill(ww=WIN_W):
    sw = ww + 18
    g = unary_union([G.rect(sw, 6.0, 0, 3.0)] + [G.circle(3 + (sw - 6) * i / 7, 3.0, 3.0, 20) for i in range(8)])
    return affinity.translate(g, -9, -9.0)        # sill top = window bottom


def window_pane(ww=WIN_W, wh=WIN_H):
    return G.rect(ww + 10, wh + 8, -5, -4)


def candy():
    return G.circle(CANDY_R, CANDY_R, CANDY_R, 32)


def gable_band(b=14.0, r=5.0, step=12.0):
    """Icing chevron under the gable edges, wall coordinates (extends OV past each corner)."""
    lend = (-OV * C, Hw - OV * S)
    rend = (W + OV * C, Hw - OV * S)
    apex = (W / 2, APEX)
    dz = b / C
    band = Polygon([lend, apex, rend, (rend[0], rend[1] - dz), (apex[0], apex[1] - dz), (lend[0], lend[1] - dz)])
    circ = []
    for (x0, z0), (x1, z1) in (((lend[0], lend[1] - dz), (apex[0], apex[1] - dz)),
                               ((apex[0], apex[1] - dz), (rend[0], rend[1] - dz))):
        L = math.hypot(x1 - x0, z1 - z0)
        n = int(L // step)
        for i in range(n + 1):
            f = (i + 0.5) / (n + 1)
            circ.append(G.circle(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, r, 20))
    return G.drop_small_holes(unary_union([band] + circ).buffer(0.3).buffer(-0.3), 5.0)


def gable_wall(side):
    shape = ring_panel(side, W, Hw)
    tri = Polygon([(0, Hw - 0.01), (W, Hw - 0.01), (W / 2, APEX)])
    tabs = []
    for sgn in (1, -1):
        ex, ez = (W, Hw) if sgn == 1 else (0, Hw)
        d = (-C * sgn, S)
        n = (S * sgn, C)
        Pt = (ex + d[0] * GTAB_S, ez + d[1] * GTAB_S)
        a = (Pt[0] - d[0] * GTAB_W / 2 - n[0] * 0.5, Pt[1] - d[1] * GTAB_W / 2 - n[1] * 0.5)
        b = (Pt[0] + d[0] * GTAB_W / 2 - n[0] * 0.5, Pt[1] + d[1] * GTAB_W / 2 - n[1] * 0.5)
        c = (b[0] + n[0] * (T3 + 0.5), b[1] + n[1] * (T3 + 0.5))
        e = (a[0] + n[0] * (T3 + 0.5), a[1] + n[1] * (T3 + 0.5))
        tabs.append(Polygon([a, b, c, e]))
    bt = [G.rect(WALL_TAB_W, T6 + 0.01, f * W - WALL_TAB_W / 2, -T6) for f in (0.25, 0.75)]
    return unary_union([shape, tri] + tabs + bt)


def side_wall(side):
    shape = ring_panel(side, Dp, Hw)
    bt = [G.rect(WALL_TAB_W, T6 + 0.01, f * Dp - WALL_TAB_W / 2, -T6) for f in (0.25, 0.75)]
    return unary_union([shape] + bt)


def roof_panel():
    v = OV + GTAB_S
    c = SLOT_CLEARANCE
    slots = [box(u0 - c / 2, v - GTAB_W / 2 - c / 2, u0 + T3 + c / 2, v + GTAB_W / 2 + c / 2)
             for u0 in (OVY, OVY + Dp - T3)]
    return lambda S_len: G.rect(LR, S_len).difference(unary_union(slots))


def roof_top_z(x):
    """Wall-local height of the top of the shingles at house x (right slope, x >= 0)."""
    return Hw + (W / 2 - abs(x)) * math.tan(P) + TA / C


def scroll_plaque(L, H):
    body = G.rrect(L - 8, H, 3.0, 4, 0)
    ears = [G.circle(x, y, 5.0, 32) for x in (5, L - 5) for y in (5, H - 5)]
    g = unary_union([body] + ears)
    return g.difference(unary_union([G.circle(0, H / 2, 5.5, 32), G.circle(L, H / 2, 5.5, 32)])).buffer(0)


def plaque_text(name, L, H):
    words = name.upper().split()
    if len(words) > 1 and words[0] in ("THE", "OUR"):
        l1, l2 = words[0], " ".join(words[1:])
        g1 = G.text(l1, "serif_bold", 5.2, L / 2, H - 11.0, "center", tracking=1.2)
        g2 = G.text(l2, "serif_bold", 7.4, L / 2, 7.0, "center", tracking=0.6, max_w=L - 24)
        return unary_union([g1, g2])
    g = G.text(name.upper(), "serif_bold", 8.0, L / 2, 0, "center", tracking=0.6, max_w=L - 24)
    return G.fit_block_center(g, L / 2, H / 2)


def pinwheel(r=10.0, hub=3.6):
    d = G.circle(0, 0, r, 64)
    cuts = []
    for k in range(4):
        a0 = math.radians(90 * k + 22.5)
        pts = [(hub * 1.05 * math.cos(a0 + math.radians(45) * j / 8), hub * 1.05 * math.sin(a0 + math.radians(45) * j / 8))
               for j in range(9)]
        pts += [((r + 2) * math.cos(a0 + math.radians(45) * j / 8), (r + 2) * math.sin(a0 + math.radians(45) * j / 8))
                for j in range(8, -1, -1)]
        cuts.append(Polygon(pts))
    return d.difference(unary_union(cuts)).buffer(0)


def bow():
    loops = [G.ellipse(sx * 10.5, 0, 10.5, 6.5, 48, angle=sx * 18) for sx in (-1, 1)]
    holes = [G.ellipse(sx * 11.0, 0.6, 5.2, 2.6, 32, angle=sx * 18) for sx in (-1, 1)]
    tails = [Polygon([(sx * 2, -2), (sx * 9, -16), (sx * 5, -17.5), (sx * 2.5, -14), (-sx * 1, -4)]) for sx in (-1, 1)]
    g = unary_union(loops + tails + [G.circle(0, 0, 4.5, 32)]).difference(unary_union(holes))
    return g.buffer(0.3).buffer(-0.3)


def wreath(r_in=15.0, r_out=26.0):
    leaves = [G.circle((r_out - 3.5) * math.cos(math.radians(a)), (r_out - 3.5) * math.sin(math.radians(a)), 4.5, 20)
              for a in range(0, 360, 20)]
    ringg = unary_union([G.circle(0, 0, r_out - 3.0, 96)] + leaves).difference(G.circle(0, 0, r_in, 96))
    bars = G.circle(0, 0, r_in + 0.5, 64).intersection(
        unary_union([G.rect(3.0, 2 * r_in + 2, -1.5, -r_in - 1), G.rect(2 * r_in + 2, 3.0, -r_in - 1, -1.5)]))
    return unary_union([ringg, bars]).buffer(0)


# ================================================================ layout (wall coords)
FRONT_WIN_X = (14.0, W - 14.0 - WIN_W)
WIN_Z = 34.0
SIDE_WIN_X = (Dp - WIN_W) / 2
DOOR_W, DOOR_H, DOOR_Z = 46.0, 90.0, TL + TA     # door stands on the two steps
DOOR_X = W / 2 - DOOR_W / 2
PLQ_L, PLQ_H, PLQ_Z = 116.0, 30.0, 112.0
GW_Z, GW_R = 188.0, 14.0                         # gable round window centre / radius
KNOB = (DOOR_X + DOOR_W - 9.0, DOOR_Z + 42.0)


def window_places():
    out = [("front", x, WIN_Z) for x in FRONT_WIN_X] + [("back", x, WIN_Z) for x in FRONT_WIN_X]
    out += [("left", SIDE_WIN_X, WIN_Z), ("right", SIDE_WIN_X, WIN_Z)]
    return out


def openings(side):
    g = [affinity.translate(window_opening(WIN_W, WIN_H), x, z) for sd, x, z in window_places() if sd == side]
    if side == "front":
        g.append(G.circle(W / 2, GW_Z, GW_R, 64))
        g.append(G.circle(*KNOB, 0.6, 16))       # pilot hole for the brass knob tack
    return unary_union(g)


# ================================================================ parts
def wall_parts():
    parts = [
        Part("wall_front", B3, gable_wall("front").difference(openings("front")),
             poses=[wall_pose("front", 0, T3, 0, 0)],
             note="Front gable: 2 arched windows, round gable window, knob pilot hole; tabs lock the roof"),
        Part("wall_back", B3, gable_wall("back").difference(openings("back")),
             poses=[wall_pose("back", 0, T3, 0, 0)], note="Back gable: 2 arched windows"),
        Part("wall_side", B3, side_wall("right").difference(openings("right")),
             poses=[wall_pose(s, 0, T3, 0, 0) for s in ("right", "left")],
             note="Left and right side walls (identical), 1 arched window each"),
    ]
    return parts


def roof_parts():
    """The roof IS the icing: one white acrylic panel per slope (was a walnut panel + 1 eave strip + 4
    shingle strips + 13 red dots). Scalloped drip along the eave, UV-printed shingle scallop rows and candy
    dots, the gable-tab slots. Panel coords: y = v + EAVE_DRIP (v = along the slope from the eave edge)."""
    pd = math.degrees(P)
    pose_r = Pose((W / 2 + OV * C, -Dp / 2 - OVY, Z0 + Hw - OV * S), (pd, 0, 90))
    pose_l = Pose((-W / 2 - OV * C, Dp / 2 + OVY, Z0 + Hw - OV * S), (pd, 0, -90))
    s_right = SL + TA / math.sin(2 * P)            # right panel laps over the left at the ridge
    vt = GTAB_S + OV + EAVE_DRIP                     # gable-tab centre on the panel
    c = SLOT_CLEARANCE
    slots = unary_union([box(u0 - c / 2, vt - GTAB_W / 2 - c / 2, u0 + T3 + c / 2, vt + GTAB_W / 2 + c / 2)
                         for u0 in (OVY, OVY + Dp - T3)])
    rows = [V_ROWS0 + HR * k for k in range(N_ROWS)]
    strip = scallop_strip(LR, HR, 17.5)
    r_sc = (LR / max(2, int(round(LR / 17.5)))) * 0.56
    edge = strip.difference(strip.buffer(-1.8)).intersection(G.rect(LR - 4, r_sc + 0.5, 2, -1))
    lines = unary_union([affinity.translate(edge, 0, v + EAVE_DRIP) for v in rows])
    pattern = []
    for k, v in enumerate(rows):
        us = (40.0, 100.0, 160.0) if k % 2 == 0 else (70.0, 130.0)
        pattern += [(u, v + HR * 0.55) for u in us]
    ch_u = Dp / 2 + OVY - CH_Y                      # chimney on the left panel (local x -> -Y)
    ch_v = sorted(OV + (W / 2 - abs(x)) / C for x in (CH_X - CH_W / 2, CH_X + CH_W / 2))
    parts = []
    for nm, pose, sl, left in (("roof_right", pose_r, s_right, False), ("roof_left", pose_l, SL, True)):
        panel = scallop_strip(LR, sl + EAVE_DRIP, 21.0, 0.6).difference(slots)
        dots = unary_union([G.circle(u, v + EAVE_DRIP, CANDY_R, 32) for u, v in pattern
                            if not (left and abs(u - ch_u) < 22 and ch_v[0] - 12 < v < ch_v[1] + 12)])
        PRINTS[nm] = (panel, [(lines.intersection(panel), C_LINE), (dots.intersection(panel), C_RED)])
        parts.append(Part(nm, AC, panel, poses=[child_pose(pose, 0, -EAVE_DRIP, 0)],
                          note=("Icing roof, " + ("left (shorter)" if left else "right (laps over the left at the "
                                "ridge)") + " slope: white acrylic printed with shingle rows and candy dots; the "
                                "gable tabs pass through its slots, the scallops hang over the eave")))
    return parts


CH_X, CH_W, CH_Y, CH_ABOVE = -44.0, 26.0, Dp / 2 - 50.0, 40.0    # chimney on the left slope, near the back


def chimney_parts():
    x0, x1 = CH_X - CH_W / 2, CH_X + CH_W / 2
    ztop = max(roof_top_z(x0), roof_top_z(x1)) + CH_ABOVE
    pts = [(x0, ztop), (x1, ztop)] + [(x1 - (x1 - x0) * k / 20, roof_top_z(x1 - (x1 - x0) * k / 20) - 0.05)
                                      for k in range(21)]
    chs, minx, minz = norm(Polygon(pts))
    parts = [Part("chimney", WOOD_3, chs,
                  poses=[Pose((minx, CH_Y + k * T3, Z0 + minz), (90, 0, 0)) for k in (-1, 0, 1, 2)],
                  note="Glue the four layers into a block, then onto the roof shingles")]
    cw, cd = CH_W + 6, 2 * TC + 6
    cap = G.rrect(cw, cd, 2.0)
    cap_pose = Pose((CH_X - cw / 2, CH_Y - TC - 3, Z0 + ztop), (0, 0, 0))
    drip = scallop_strip(CH_W + 2, 11.0, 6.0)
    PRINTS["icing_chimney_cap"] = (cap, [(G.circle(cw / 2, cd / 2, CANDY_R, 32), C_RED)])
    parts += [
        Part("icing_chimney_cap", AC, cap, poses=[cap_pose], note="Glue on top of the chimney"),
        Part("icing_chimney_drip", AW, drip,
             poses=[Pose((CH_X - CH_W / 2 - 1, CH_Y - TC, Z0 + ztop - 11.0), (90, 0, 0))],
             note="Glue to the chimney front, tight under the cap"),
    ]
    return parts, ztop


def front_parts(name):
    parts = []
    wp = window_places()
    # windows: ONE white piece each (scalloped frame + mullions + pane + sill); the pane is printed
    # translucent amber so it glows warm, the sill carries 3 printed candies
    op = window_opening(WIN_W, WIN_H)
    bars = unary_union([G.rect(3.0, WIN_H, WIN_W / 2 - 1.5, 0), G.rect(WIN_W, 3.0, 0, (WIN_H - WIN_W / 2) * 0.55)])
    win = unary_union([window_frame(), op, window_sill()]).buffer(0.2).buffer(-0.2)
    glow = op.buffer(-0.6).difference(bars.buffer(0.6))
    sill_dots = unary_union([G.circle(WIN_W / 2 + dx, -4.5, 3.6, 32) for dx in (-12.0, 0.0, 12.0)])
    parts.append(on_wall("icing_window", AC, win, [(sd, TA, x, z) for sd, x, z in wp],
                         note="One-piece window (frame, mullions, amber-printed pane, sill with printed candies): "
                              "glue over each arched window opening",
                         prints=[(glow, C_GLOW), (sill_dots, C_RED)]))
    # gable icing chevrons (front and back)
    parts.append(on_wall("icing_gable", AW, gable_band(), [("front", TA, 0, 0), ("back", TA, 0, 0)],
                         note="Glue under the roof edge on the front and back gables, scallops down"))
    # gable round window: gold wreath + bow + berries, pane inside
    wr = affinity.translate(wreath(GW_R + 0.5, 27.0), W / 2, GW_Z)
    parts.append(on_wall("wreath", GOLD, wr, [("front", TG, 0, 0)],
                         note="Gold mirror wreath with window bars, glue round the gable window"))
    berries = [G.circle(sx * 6.5, -5.0 - abs(sx) * 2.0, 3.4, 24) for sx in (-1, 0, 1)]
    bw = affinity.translate(unary_union([bow()] + berries).buffer(0.3).buffer(-0.3), W / 2, GW_Z + 25.0)
    parts.append(on_wall("wreath_bow", AC, bw, [("front", TG + TA, 0, 0)],
                         note="White acrylic bow + holly berries, printed red all over; glue on top of the wreath",
                         prints=[(bw.buffer(1.0), C_RED)]))
    parts.append(on_wall("gable_window_pane", AW, G.rect(2 * GW_R + 10, 2 * GW_R + 10, W / 2 - GW_R - 5, GW_Z - GW_R - 5),
                         [("front", -T3, 0, 0)], note="Unprinted white; glue inside behind the round gable window"))
    # plaque on a white border
    plq = scroll_plaque(PLQ_L, PLQ_H)
    eng = plaque_text(name, PLQ_L, PLQ_H)
    border = plq.buffer(3.0, quad_segs=12)
    px = W / 2 - PLQ_L / 2
    parts.append(on_wall("icing_plaque_border", AW, affinity.translate(border, px, PLQ_Z),
                         [("front", TA, 0, 0)], note="White border behind the name plaque"))
    parts.append(on_wall("name_plaque", LIGHT3, affinity.translate(plq, px, PLQ_Z), [("front", TA + TL, 0, 0)],
                         engrave=affinity.translate(eng, px, PLQ_Z),
                         note=f'Engraved "{name.upper()}" (top face); glue onto the white border'))
    # door
    door = G.arch_top(DOOR_W, DOOR_H, DOOR_X, DOOR_Z, rise=DOOR_W / 2)
    inner = door.buffer(-3.0)
    planks = unary_union([G.rect(0.8, DOOR_H + 10, DOOR_X + DOOR_W * k / 5 - 0.4, DOOR_Z - 5) for k in range(1, 5)])
    door_eng = unary_union([door.buffer(-2.2).difference(inner), planks.intersection(inner)]).difference(
        G.circle(*KNOB, 2.0, 24))
    door = door.difference(G.circle(*KNOB, 0.6, 16))
    parts.append(on_wall("door", B3, door, [("front", T3, 0, 0)], engrave=door_eng,
                         note="Engraved planks (top face); glue to the front wall above the steps"))
    frame = G.arch_top(DOOR_W + 10, DOOR_H + 5, DOOR_X - 5, DOOR_Z, rise=DOOR_W / 2 + 5).difference(
        G.arch_top(DOOR_W, DOOR_H, DOOR_X, DOOR_Z, rise=DOOR_W / 2).buffer(0.2).union(G.rect(DOOR_W + 0.4, 5, DOOR_X - 0.2, DOOR_Z - 4)))
    parts.append(on_wall("icing_door_frame", AW, frame, [("front", TA, 0, 0)], note="Glue round the door"))
    pc = (W / 2, DOOR_Z + 62.0)
    parts.append(on_wall("icing_peppermint", AC, G.circle(pc[0], pc[1], 12.0, 64), [("front", T3 + TA, 0, 0)],
                         note="White disc with the red peppermint swirl printed on it; glue on the door",
                         prints=[(affinity.translate(pinwheel(), *pc), C_RED)]))
    return parts


def base_parts():
    BW = W + 2 * BASE_M
    y0 = -Dp / 2 - BASE_FRONT
    BD = Dp + BASE_FRONT + BASE_BACK
    c = SLOT_CLEARANCE + LIFT_CLR
    cuts = []
    for sd in ("front", "back"):
        cuts += [wall_rect(sd, f * W, WALL_TAB_W, c) for f in (0.25, 0.75)]
    for sd in ("right", "left"):
        cuts += [wall_rect(sd, f * Dp, WALL_TAB_W, c) for f in (0.25, 0.75)]
    deck = G.rrect(BW, BD, 6.0).difference(affinity.translate(unary_union(cuts), BW / 2, -y0))
    parts = [Part("base", B6, deck, poses=[Pose((-BW / 2, y0, 0), (0, 0, 0))],
                  note="The walls drop loosely into its slots so the house lifts off")]
    s1, s2 = (72.0, 22.0), (60.0, 14.0)
    parts += [
        Part("step", LIGHT3, G.rrect(*s1, 1.5), poses=[Pose((-s1[0] / 2, -Dp / 2 - s1[1], Z0), (0, 0, 0))],
             note="Glue on the base in front of the door"),
        Part("icing_step", AW, G.rrect(*s2, 1.5), poses=[Pose((-s2[0] / 2, -Dp / 2 - s2[1], Z0 + TL), (0, 0, 0))],
             note="White top step, glue on the birch step"),
    ]
    return parts, (BW, BD)


def _mask(g, W, H, px, minx, miny):
    import numpy as np
    from PIL import Image, ImageDraw
    m = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(m)
    for p in G.polys(g):
        dr.polygon([((x - minx) * px, (H - 1) - (y - miny) * px) for x, y in p.exterior.coords], fill=255)
        for r in p.interiors:
            dr.polygon([((x - minx) * px, (H - 1) - (y - miny) * px) for x, y in r.coords], fill=0)
    return np.array(m) > 127


def write_uv_files():
    """Render textures (4 px/mm, opaque) for the 3D post-step and 300 dpi RGBA print files (transparent
    outside the ink) registered to each part outline's bounding box."""
    import numpy as np
    from PIL import Image
    meta = {}
    os.makedirs(UV_TEX, exist_ok=True)
    os.makedirs(UV_PROD, exist_ok=True)
    for name, (shape, layers) in PRINTS.items():
        minx, miny, maxx, maxy = shape.bounds
        for px, folder, tex in ((4.0, UV_TEX, True), (300 / 25.4, UV_PROD, False)):
            W_, H_ = int(round((maxx - minx) * px)) + 1, int(round((maxy - miny) * px)) + 1
            img = np.zeros((H_, W_, 4), np.uint8)
            if tex:
                img[..., :3] = C_ICING
                img[..., 3] = 255
            for g, col in layers:
                if g is None or g.is_empty:
                    continue
                mk = _mask(g, W_, H_, px, minx, miny)
                img[mk, :3] = col
                img[mk, 3] = 255
            fn = f"{name}_tex.png" if tex else f"{name}_print_300dpi.png"
            Image.fromarray(img[..., :3] if tex else img).save(os.path.join(folder, fn), dpi=(px * 25.4, px * 25.4))
        meta[name] = dict(file=f"{name}_tex.png", bounds=[minx, miny, maxx, maxy])
    with open(os.path.join(UV_TEX, "uv_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)


FULFIL = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave the walnut 3.2 mm walls, door, chimney (door planks engraved), the gold mirror wreath, "
    "the birch 3 mm base, plaque + step (plaque engraved per order) | Ponoko | Packed flat, no "
    "sanding, staining or gluing by us |\n"
    "| Cut the white 3 mm acrylic icing parts and UV print them from `uv_print/` (one fixed layout, $50 setup per "
    "batch) | Pololu | Non-personalised, so made in batches and shipped in bulk to whoever packs the kits |\n"
    "| LED tealight, brass tack, felt pads, clear glue, wood glue | Hardware supplier (catalog items) | "
    "Pre-counted bag per kit |\n"
    "| Assembly: about 30 pieces, 25-30 min + glue time | Customer | Printed card / QR video |\n"
    f"| Per-order name: edit the text, run `python run_kits.py {SLUG}`, proof and send the plaque SVG | "
    "Andrew | Remove it with an order form that writes the name, runs the generator and emails the "
    "plaque SVG + proof to Ponoko; only the small plaque changes per order, everything else is stock |\n"
    "| Pairing the Pololu icing pack, the Ponoko sheets and the hardware bag | Andrew (until one packer does it) | "
    "Remove it: Pololu ships the printed icing packs in bulk to Ponoko (or to one fulfilment packer) |\n"
    "| First article / test cut | Andrew (once) | Fold into the batched tolerance test order for all kits |\n")

PRICE_NOTE = ("PRICE (a guess; cost_kit.py at costing.py rates, batch of 10, 2026-10-30): $89 kept. The pre-fix kit "
              "cost about $193 per unit (-116% margin); the fix brings it to about $149 (-67%): ~$55 Ponoko walnut/birch/"
              "gold + ~$80 Pololu icing (cut + UV print) + $5 UV setup share + ~$6 tealight/tack/felt/box + card fee. "
              "50% at these unverified per-inch rates would need ~$290, which a gingerbread kit cannot carry. The rates "
              "(cut $0.15/in, $1/sq in engraving) are the problem: get a real Ponoko + Pololu quote before pricing. "
              "Next cuts if the quote is close: drop the 6 one-piece icing windows to engraved window frames on the walnut.")


@product
def gingerbread_house(name=NAME):
    PRINTS.clear()
    parts = base_parts()[0] + wall_parts()
    rp = roof_parts()
    cp, ztop = chimney_parts()
    fp = front_parts(name)
    parts += rp + cp + fp
    BW, BD = base_parts()[1]
    # sheet-size guard (305 x 508 mm, either orientation; walnut at Ponoko 295 x 508)
    for p in parts:
        w, h = p.shape.bounds[2] - p.shape.bounds[0], p.shape.bounds[3] - p.shape.bounds[1]
        lim = 295 if p.material.startswith("walnut") else 305
        assert min(w, h) <= lim and max(w, h) <= 508, f"{p.name} {w:.0f} x {h:.0f} mm exceeds the sheet"
    names = {p.name for p in parts}
    assert set(PRINTS) <= names, set(PRINTS) - names
    write_uv_files()
    H_total = Z0 + ztop + TA
    comps = [
        Component("led_tealight", "cyl", (TEA_R, TEA_H), "cream", [Pose((0, 0, Z0))]),
        Component("led_flame", "cyl", (3.0, 8.0), "brass", [Pose((0, 0, Z0 + TEA_H))]),
        Component("brass_knob_tack", "cyl", (4.5, 4.0), "brass",
                  [Pose((-W / 2 + KNOB[0], -Dp / 2 - T3, Z0 + KNOB[1]), (90, 0, 0))]),
        Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                  [Pose((sx * (BW / 2 - 14), sy, -1.5)) for sx in (-1, 1)
                   for sy in (-Dp / 2 - BASE_FRONT + 14, Dp / 2 + BASE_BACK - 14)]),
    ]
    pieces = sum(p.qty for p in parts)
    sheets = ("walnut 3.2 mm x 2 (two gable walls / side walls + door + chimney), birch 3 mm x 1 "
              "(base + plaque + step), white acrylic 3 mm x 1 (all "
              "icing, UV printed), gold mirror acrylic 3 mm offcut (60 x 60 mm)")
    summary = (f"Slot-together gingerbread house, {BW:.0f} x {BD:.0f} mm base, {H_total:.0f} mm tall to the "
               f"chimney ({BW / 25.4:.1f} x {BD / 25.4:.1f} x {H_total / 25.4:.1f} in), {pieces} pieces. Walnut "
               f"walls and a steep white acrylic icing roof (one scalloped panel per slope with printed "
               f"shingle rows and red candy dots, gable trim, one-piece windows with warm amber panes and candy "
               f"sills), a peppermint door and a gold-mirror wreath with a red bow. Engraved birch door plaque "
               f"\"{name.upper()}\". An LED tealight inside lights the windows; the house lifts off the base to "
               f"switch it on.")
    notes = (
        "## Production notes\n\n"
        f"FIX 2026-10-29 (audit AUDIT_2 #73: 93 pieces and 60-75 min of gluing for $89, red 6 mm candy dots that "
        f"are not stocked in colour, cherry ply that is not stocked, a third acrylic source). Now {pieces} pieces "
        "(was 95): the 41 loose candy dots, 12 shingle strips, the 2 walnut roof panels under them, 6 sills, 6 panes and the red bow / pinwheel layers "
        "are gone. Their colour is UV printed on the white icing parts instead (candy dots, shingle scallop lines, "
        "amber window glow, peppermint swirl, red bow and berries). The roof itself is icing: one white printed panel per slope (no walnut roof under it), and each "
        "window is one piece (frame, mullions, pane and sill). The walls, door and chimney are walnut "
        "3.2 mm, the stain-free gingerbread brown (no cherry, no stain). Assembly is about 25-30 minutes.\n\n"
        "**Vendor split.** Ponoko cuts the walnut (walls, door, chimney: Pololu has no walnut), the gold "
        "mirror wreath (Ponoko stock colour) and the birch base, plaque and step (Ponoko stocks birch, so the "
        "wood stays in one order and the per-order plaque goes with it). Pololu cuts the white 3 mm acrylic icing "
        "and UV prints it, because only Pololu offers UV print. That makes 2 acrylic colours (white, gold mirror) "
        "and 2 vendors; the Pololu icing pack is a fixed, non-personalised layout, so it can be made in batches and "
        "shipped in bulk to whoever packs the Ponoko order. No paint, stain or solvent anywhere.\n\n"
        f"Sheets (12 x 20 in): {sheets}. The largest parts are the gable walls ({W:.0f} x {APEX + T6:.0f} mm, "
        f"inside Ponoko's 295 x 508 mm walnut limit) and the base ({BW:.0f} x {BD:.0f} mm). Engraving is on the "
        "top (outward) face only: the plaque text and the door planks. UV print files: `uv_print/<part>_print_300dpi"
        ".png` (RGBA, transparent where there is no ink; registered to the part outline's bounding box, front "
        "face). The window panes are printed with translucent amber ink so the tealight glows warm through them. "
        "Walls sit on loose tabs (+0.3 mm) so the house lifts off the base. Needs a test cut: finger joints in "
        "3.2 mm walnut, the gable-tab / acrylic roof-slot fit, the print registration "
        "and the lift-off fit.\n\n"
        + PRICE_NOTE + "\n\n"
        "**Differences from the concept.** The roof shingles are printed scallop rows on one flat icing panel "
        "per slope (not raised tiles); candy balls are flat printed dots. The walls are walnut, darker than the "
        "concept's honey-stained birch. The concept's white candy balls, gumdrops and corner stripes are left out."
        + FULFIL)
    return Product(
        SLUG, "Gingerbread House Kit (Family Bakery)", PRICE, "seasonal", summary, parts,
        components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x warm-white flameless LED tealight, 38 mm dia, CR2032 battery (included), ideally with a 6 h timer",
            "1 x brass dome-head upholstery tack (decorative nail), about 9-10 mm head, 8-10 mm shank - door knob",
            "4 x self-adhesive felt pads, 12 mm round (under the base)",
            "Clear craft glue for acrylic-to-wood (e.g. E6000 or Gorilla Clear Grip), 1 small tube",
            "Wood glue, 1 oz (chimney layers, plaque, door, step)",
        ],
        assembly=[
            "Peel the protective film off every acrylic part (white and gold). Handle the printed white parts by "
            "the edges.",
            "Lay the four walls flat, outside face up (the front has the round window). Glue a one-piece white "
            "window (printed side out, sill at the bottom) over each arched window opening, and the plain white "
            "pane on the INSIDE face behind the round gable window.",
            "Front wall decoration (wall lying flat): glue the white door frame, then the engraved walnut door inside "
            "it (planks outward; its tiny hole lines up with the hole in the wall). Glue the white plaque border above "
            "the door and the engraved name plaque on it. Glue the gold wreath round the gable window and the red "
            "printed bow on its top. Glue the peppermint disc on the door where the planks meet at the top, then push "
            "the brass tack through the door's hole into the wall as the door knob.",
            "Glue a white icing chevron on the front and on the back gable, its top edge flush with the sloped edges "
            "of the wall and the scallops pointing down.",
            "Build the box: push the two side walls into the front and back gables at the finger-jointed corners "
            "(tap home with a block of wood), front gable toward you.",
            "Put the icing roof on (printed side up): lay the shorter panel on the left slope and the longer panel on "
            "the right so the gable tabs pop up through their slots and the scallops hang over the eaves; the right "
            "panel laps over the left one at the ridge. A few dots of clear glue along the gable edges hold it.",
            "Chimney: glue the four chimney layers into a block, then glue it on the left slope near the back with "
            "its notched underside on the icing (the left sheet has no candy dots there). Glue the white cap (candy "
            "up) on top and the white drip strip under the cap at the front.",
            "Base: stick a felt pad under each corner of the birch base. Glue the birch step and then the white step "
            "on the base, centred in front of the door slots.",
            "Switch the tealight on, stand it in the middle of the base and lower the house over it so the wall "
            "tabs drop into the base slots. To switch it off, lift the house straight up by its walls.",
        ],
        sample_text=name.upper(),
        personalization="Name on the door plaque (top face, engraved). A leading 'THE' or 'OUR' goes on a small "
                        "first line; the rest shrinks to fit about 92 mm (about 18 characters at full size).",
        process_notes=notes,
    )
