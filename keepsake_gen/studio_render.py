"""Shared "real product" studio render: preview only, for side-by-side checks against the concept photos.

  blender -b --factory-startup --python studio_render.py -- --out DIR [--samples 160] [--res 1536 1024]
          [--fstop 4.0] [--view neutral|agx] slug [slug ...]

For each slug it opens 05_3D_Models/<slug>/<slug>.blend, throws away the old studio rig (backdrop, lights,
camera) and then, in memory only:

  * re-materials every part with procedural, real-scale shaders (no image textures, no downloads):
      - birch plywood: honey-beige, fine straight grain, faint rotary-cut figure;
      - walnut: dark chocolate with flat-sawn cathedral figure, open pores and a satin oil sheen;
      - laser char: cut edge faces (found from the face normal against the sheet normal in object space)
        get a dark brown-black burn with laser striations; birch edges also show the thin ply and glue lines;
        top faces darken in a thin smoke halo next to every cut and engraving (inside-AO, 0.9 mm);
      - engraving: the existing boolean recess gets a charred brown-black floor with a rough, granular bump;
      - acrylic: opaque colours as glossy clear-coated acrylic, clear/tinted pieces with real transmission
        (IOR 1.49) and volume tint, gold mirror as a near-perfect metal mirror;
  * builds a warm room: an oiled oak desk (planks, real grain), a soft cream plaster wall, a warm window key
    raking from the left (soft area light plus a sun through a window frame for light patches), a soft fill,
    and Blender's bundled interior.exr world (ships with Blender) at low strength for reflections;
  * a close 3/4 camera (product at ~75 % of the frame width), a slight depth of field, AgX with a
    medium-high-contrast look;
  * renders <out>/<slug>_studio.png with Cycles (GPU if present) and denoising.

It NEVER saves the .blend and NEVER exports a GLB. --out is required and must not be inside 05_3D_Models.
Kits marked BLOCKED in MODEL_QUEUE.md are skipped.
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MODELS = os.path.join(ROOT, "05_3D_Models")
MM = 0.001

_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUTDIR = None
SAMPLES = 160
RES = (1536, 1024)          # the concept images are 1536 x 1024
FSTOP = None                # None: auto (about f/5.6-equivalent blur at any product size)
VIEW = "neutral"            # "neutral" = Khronos PBR Neutral (keeps saturated acrylic), "agx" = AgX Punchy
SLUGS = []
i = 0
while i < len(_argv):
    a = _argv[i]
    if a == "--out":
        OUTDIR = _argv[i + 1]; i += 2; continue
    if a == "--samples":
        SAMPLES = int(_argv[i + 1]); i += 2; continue
    if a == "--res":
        RES = (int(_argv[i + 1]), int(_argv[i + 2])); i += 3; continue
    if a == "--fstop":
        FSTOP = float(_argv[i + 1]); i += 2; continue
    if a == "--view":
        VIEW = _argv[i + 1].lower(); i += 2; continue
    SLUGS.append(a); i += 1
if not OUTDIR:
    raise SystemExit("studio_render: --out DIR is required")
if not os.path.isabs(OUTDIR):
    raise SystemExit("studio_render: --out must be an absolute path (Blender's working folder is not yours)")
OUTDIR = os.path.abspath(OUTDIR)
if os.path.abspath(OUTDIR).lower().startswith(os.path.abspath(MODELS).lower()):
    raise SystemExit("studio_render: --out must not be inside 05_3D_Models")

# ------------------------------------------------------------------ house palette (linear RGB)
BIRCH = dict(light=(0.76, 0.52, 0.29), dark=(0.55, 0.33, 0.15), soft=True, figure_k=0.22,
             spacing=9.0, depth=260.0, slope=0.02, warp=6.0, warp_u=0.004, warp_v=0.02,
             ring=(0.45, 0.97), ring_k=0.30, streak_k=0.32, streak_v=1.6, pore_k=0.0, var_k=0.22,
             rough=0.52, coat=0.06, bump=0.10)
WALNUT = dict(light=(0.150, 0.068, 0.032), dark=(0.032, 0.014, 0.007), figure_k=0.65,
              spacing=7.0, depth=22.0, slope=0.06, warp=6.0, warp_u=0.006, warp_v=0.03,
              ring=(0.35, 0.95), ring_k=0.22, streak_k=0.30, streak_v=0.9, pore_k=0.50, var_k=0.40,
              rough=0.40, coat=0.18, bump=0.25)
OAK_DESK = dict(light=(0.50, 0.26, 0.10), dark=(0.22, 0.095, 0.03), figure_k=0.50,
                spacing=8.0, depth=30.0, slope=0.06, warp=7.0, warp_u=0.003, warp_v=0.02,
                ring=(0.50, 0.95), ring_k=0.40, streak_k=0.35, streak_v=0.8, pore_k=0.45, var_k=0.35,
                rough=0.36, coat=0.25, bump=0.35)
CHAR_BIRCH = (0.075, 0.034, 0.013)
CHAR_WALNUT = (0.022, 0.010, 0.005)
ENGRAVE_ON_BIRCH = (0.030, 0.013, 0.005)
ENGRAVE_ON_WALNUT = (0.010, 0.0045, 0.0022)
WALL = (0.80, 0.70, 0.55)
if VIEW == "neutral":
    # PBR Neutral shows albedo nearly as-is (AgX pulled it toward grey), so wood is graded paler and
    # less orange to land on the concepts' cream birch and mid oak; acrylic gets the concept's pure orange
    BIRCH.update(light=(0.70, 0.52, 0.33), dark=(0.52, 0.35, 0.19))
    OAK_DESK.update(light=(0.45, 0.26, 0.12), dark=(0.20, 0.10, 0.04))
# light tints per view transform: Khronos PBR Neutral keeps saturation, so the same warm tint reads twice as
# orange as under AgX; it gets near-white lights and a paler wall
TINT = {"agx": dict(key=(1.0, 0.90, 0.78), fill=(1.0, 0.93, 0.85), sun=(1.0, 0.80, 0.58), world=(1.0, 0.93, 0.85),
                    wall=WALL),
        "neutral": dict(key=(1.0, 0.96, 0.90), fill=(0.97, 0.98, 1.0), sun=(1.0, 0.90, 0.76), world=(1.0, 0.98, 0.95),
                        wall=(0.74, 0.69, 0.60))}
ACRYLIC_TINT = {           # opaque acrylic house colours keyed by material-name prefix (concept matched)
    "orange": (0.80, 0.19, 0.008),
    "yellow": (0.80, 0.50, 0.008),
    "red": (0.42, 0.010, 0.010),
    "black": (0.008, 0.008, 0.009),
}
if VIEW == "neutral":
    ACRYLIC_TINT["orange"] = (0.80, 0.14, 0.004)


# ------------------------------------------------------------------ node helpers
def _sock(coll, identifier):
    """Socket by identifier: Mix nodes have several sockets called "A"/"B"/"Result" (float, vector, colour)."""
    return next(x for x in coll if x.identifier == identifier)


class NB:
    """Tiny node-building helper: every method returns an output socket."""

    def __init__(self, mat):
        if mat.node_tree is None:
            try:
                mat.use_nodes = True
            except Exception:
                pass
        self.nt = mat.node_tree
        self.nt.nodes.clear()

    def node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def _in(self, sock, val):
        if val is None:
            return
        if isinstance(val, (int, float)):
            sock.default_value = val
        elif isinstance(val, tuple):
            sock.default_value = val if len(val) == len(sock.default_value) else (*val, 1.0)
        else:
            self.nt.links.new(val, sock)

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        self._in(n.inputs[2], c)
        return n.outputs[0]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self._in(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def comb(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        for k, s in enumerate((x, y, z)):
            self._in(n.inputs[k], s)
        return n.outputs[0]

    def noise(self, vec, scale=1.0, detail=2.0, rough=0.5, dist=0.0):
        n = self.node("ShaderNodeTexNoise")
        n.noise_dimensions = "3D"
        self._in(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = dist
        return n.outputs["Fac"]

    def ramp(self, x, lo, hi, smooth=True):
        n = self.node("ShaderNodeMapRange", data_type="FLOAT",
                      interpolation_type="SMOOTHSTEP" if smooth else "LINEAR", clamp=True)
        self._in(n.inputs[0], x)
        n.inputs[1].default_value = lo
        n.inputs[2].default_value = hi
        n.inputs[3].default_value = 0.0
        n.inputs[4].default_value = 1.0
        return n.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        self._in(_sock(n.inputs, "Factor_Float"), fac)
        self._in(_sock(n.inputs, "A_Color"), a)
        self._in(_sock(n.inputs, "B_Color"), b)
        return _sock(n.outputs, "Result_Color")

    def mixf(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        self._in(n.inputs["Factor"], fac)
        self._in(n.inputs["A"], a)
        self._in(n.inputs["B"], b)
        return n.outputs["Result"]

    def rgb(self, c):
        n = self.node("ShaderNodeRGB")
        n.outputs[0].default_value = (*c, 1.0)
        return n.outputs[0]

    def scale_col(self, col, k):
        """colour * scalar socket/float"""
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        _sock(n.inputs, "Factor_Float").default_value = 1.0
        self._in(_sock(n.inputs, "A_Color"), col)
        if not isinstance(k, (int, float)):
            self._in(_sock(n.inputs, "B_Color"), self.comb(k, k, k))
        else:
            _sock(n.inputs, "B_Color").default_value = (k, k, k, 1)
        return _sock(n.outputs, "Result_Color")

    def attr(self, name):
        n = self.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name)
        return n.outputs["Fac"]

    def bsdf(self):
        b = self.node("ShaderNodeBsdfPrincipled")
        out = self.node("ShaderNodeOutputMaterial")
        self.nt.links.new(b.outputs[0], out.inputs["Surface"])
        return b, out

    def bump(self, height, strength, distance=0.0002):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = distance
        self._in(n.inputs["Height"], height)
        return n.outputs["Normal"]


AXES = "XYZ"


def sheet_coords(nb, normal_axis, grain_axis, seed_scale=1.0):
    """(u along grain, v across grain in plane, w through thickness) in mm, offset per object."""
    tc = nb.node("ShaderNodeTexCoord")
    comp = nb.sep(tc.outputs["Object"])
    third = ({0, 1, 2} - {normal_axis, grain_axis}).pop()
    u = nb.math("MULTIPLY", comp[grain_axis], 1000.0)
    v = nb.math("MULTIPLY", comp[third], 1000.0)
    w = nb.math("MULTIPLY", comp[normal_axis], 1000.0)
    info = nb.node("ShaderNodeObjectInfo")
    rnd = info.outputs["Random"]
    u = nb.math("MULTIPLY_ADD", rnd, 3917.0 * seed_scale, u)
    v = nb.math("MULTIPLY_ADD", rnd, 211.0 * seed_scale, v)
    return u, v, w, rnd


def wood_pattern(nb, u, v, w, P):
    """Procedural real-scale wood (mm coordinates). Returns (colour, height, darkness)."""
    warp_in = nb.comb(nb.math("MULTIPLY", u, P["warp_u"]), nb.math("MULTIPLY", v, P["warp_v"]),
                      nb.math("MULTIPLY", w, P["warp_v"]))
    warp = nb.math("MULTIPLY", nb.math("SUBTRACT", nb.noise(warp_in, 1.0, 3.0, 0.55), 0.5), P["warp"])
    vv = nb.math("ADD", v, warp)
    ww = nb.math("ADD", nb.math("MULTIPLY_ADD", u, P["slope"], w), P["depth"])
    # second, slower warp along the grain so the figure meanders instead of repeating
    warp2 = nb.math("MULTIPLY", nb.math("SUBTRACT", nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.0012),
                                                                       nb.math("MULTIPLY", v, 0.004), 0.0),
                                                              1.0, 2.0, 0.5), 0.5), P["depth"] * 0.5)
    ww = nb.math("ADD", ww, warp2)
    r = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", vv, vv), nb.math("MULTIPLY", ww, ww)))
    ring = nb.math("FRACT", nb.math("DIVIDE", r, P["spacing"]))
    if P.get("soft"):       # rotary-cut veneer: soft, symmetric figure, no hard latewood edge
        ring = nb.math("MULTIPLY_ADD", nb.math("COSINE", nb.math("MULTIPLY", ring, 2 * math.pi)), -0.5, 0.5)
    late = nb.ramp(ring, *P["ring"])
    # fine straight grain lines (stretched noise along u)
    sv = P["streak_v"]
    streak = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.02), nb.math("MULTIPLY", v, sv),
                              nb.math("MULTIPLY", w, sv)), 1.0, 4.0, 0.6)
    streak = nb.ramp(streak, 0.30, 0.70, smooth=False)
    dark = nb.math("MULTIPLY", late, P["ring_k"])
    # figure: irregular darker/lighter streaks of varying width along the grain (what makes walnut read as walnut)
    fig = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.006), nb.math("MULTIPLY", v, 0.12),
                           nb.math("MULTIPLY", w, 0.12)), 1.0, 5.0, 0.62, 0.4)
    fig = nb.ramp(fig, 0.35, 0.68)
    dark = nb.math("MULTIPLY_ADD", fig, P.get("figure_k", 0.0), dark)
    dark = nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", streak, 0.5), P["streak_k"], dark)
    pores = None
    if P["pore_k"] > 0:
        pn = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.12), nb.math("MULTIPLY", v, 4.5),
                              nb.math("MULTIPLY", w, 4.5)), 1.0, 1.0, 0.5)
        pores = nb.ramp(pn, 0.66, 0.76)
        dark = nb.math("MULTIPLY_ADD", pores, P["pore_k"], dark)
    dark = nb.math("MAXIMUM", nb.math("MINIMUM", dark, 1.0), 0.0)
    col = nb.mix(dark, nb.rgb(P["light"]), nb.rgb(P["dark"]))
    # low-frequency tone variation (board-to-board, sapwood streaks)
    var = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.003), nb.math("MULTIPLY", v, 0.010),
                           nb.math("MULTIPLY", w, 0.010)), 1.0, 2.0, 0.5)
    k = nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", var, 0.5), P["var_k"] * 2.0, 1.0)
    col = nb.scale_col(col, k)
    h = nb.math("MULTIPLY", late, 0.3)
    if pores is not None:
        h = nb.math("MULTIPLY_ADD", pores, 1.0, h)
    h = nb.math("MULTIPLY_ADD", streak, 0.25, h)
    return col, nb.math("SUBTRACT", 0.0, h), dark


def mat_sheet_wood(kind, normal_axis, grain_axis):
    """Laser-cut sheet: wood faces, charred cut edges (+ ply lines for birch), smoke halo near cuts."""
    P = BIRCH if kind == "birch" else WALNUT
    m = bpy.data.materials.new(f"studio_{kind}_{AXES[normal_axis]}{AXES[grain_axis]}")
    nb = NB(m)
    b, _ = nb.bsdf()
    u, v, w, rnd = sheet_coords(nb, normal_axis, grain_axis)
    face_col, h, _ = wood_pattern(nb, u, v, w, P)

    # --- edge mask from the true normal in object space
    geo = nb.node("ShaderNodeNewGeometry")
    vt = nb.node("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
    nb.nt.links.new(geo.outputs["True Normal"], vt.inputs[0])
    nn = nb.sep(vt.outputs[0])
    edge = nb.math("LESS_THAN", nb.math("ABSOLUTE", nn[normal_axis]), 0.55)

    # --- position through the thickness (0 = back, 1 = front/top); per-object thickness from custom props
    s = nb.math("DIVIDE", nb.math("SUBTRACT", nb.math("DIVIDE", w, 1000.0), nb.attr("ks_z0")),
                nb.math("MAXIMUM", nb.attr("ks_t"), 0.0005))
    char = CHAR_BIRCH if kind == "birch" else CHAR_WALNUT
    # laser striations: vary along the edge, constant through the thickness
    stri = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.9), nb.math("MULTIPLY", v, 0.9),
                            nb.math("MULTIPLY", w, 0.04)), 1.0, 3.0, 0.6)
    ek = nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", stri, 0.5), 0.55, 1.0)
    # entry side (top) chars darker than the exit side
    ek = nb.math("MULTIPLY", ek, nb.math("SUBTRACT", 1.15, nb.math("MULTIPLY", nb.math("POWER", nb.math(
        "MAXIMUM", nb.math("MINIMUM", s, 1.0), 0.0), 3.0), 0.45)))
    if kind == "birch":
        nply = nb.attr("ks_n")
        f = nb.math("MULTIPLY", s, nply)
        ply_i = nb.math("FLOOR", f)
        alt = nb.math("FLOORED_MODULO", ply_i, 2.0)        # cross-grain plies read lighter (side grain)
        ek = nb.math("MULTIPLY", ek, nb.math("MULTIPLY_ADD", alt, 0.45, 0.85))
        fr = nb.math("FRACT", f)
        glue = nb.math("MAXIMUM", nb.math("LESS_THAN", fr, 0.07), nb.math("GREATER_THAN", fr, 0.93))
        inner = nb.math("MULTIPLY", nb.math("GREATER_THAN", s, 0.06), nb.math("LESS_THAN", s, 0.94))
        glue = nb.math("MULTIPLY", glue, inner)
        ek = nb.math("MULTIPLY", ek, nb.math("MULTIPLY_ADD", glue, -0.62, 1.0))
    edge_col = nb.scale_col(nb.rgb(char), ek)

    # --- smoke halo on the face next to cuts and engraving: inside-AO with a sub-millimetre reach
    ao = nb.node("ShaderNodeAmbientOcclusion", inside=True, only_local=True, samples=8)
    ao.inputs["Distance"].default_value = 0.0009
    occ = nb.math("SUBTRACT", 1.0, ao.outputs["AO"])
    halo = nb.math("MINIMUM", nb.math("MULTIPLY", occ, 1.6), 1.0)
    face_col = nb.mix(nb.math("MULTIPLY", halo, 0.75), face_col, nb.rgb(char))

    col = nb.mix(edge, face_col, edge_col)
    nb._in(b.inputs["Base Color"], col)
    nb._in(b.inputs["Roughness"], nb.mixf(edge, P["rough"], 0.82))
    nb._in(b.inputs["Coat Weight"], nb.mixf(edge, P["coat"], 0.0))
    b.inputs["Coat Roughness"].default_value = 0.25
    b.inputs["Specular IOR Level"].default_value = 0.45
    nb._in(b.inputs["Normal"], nb.bump(nb.mixf(edge, h, 0.0), P["bump"], 0.00015))
    m.diffuse_color = (*P["light"], 1)
    return m


def mat_engrave(color):
    m = bpy.data.materials.new("studio_engrave")
    nb = NB(m)
    b, _ = nb.bsdf()
    tc = nb.node("ShaderNodeTexCoord")
    vec = nb.node("ShaderNodeVectorMath", operation="SCALE")
    nb.nt.links.new(tc.outputs["Object"], vec.inputs[0])
    vec.inputs["Scale"].default_value = 1000.0
    g = nb.noise(vec.outputs[0], 2.2, 6.0, 0.7)
    g2 = nb.noise(vec.outputs[0], 0.25, 3.0, 0.5)
    k = nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", g, 0.5), 0.9, 1.0)
    k = nb.math("MULTIPLY", k, nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", g2, 0.5), 0.6, 1.0))
    nb._in(b.inputs["Base Color"], nb.scale_col(nb.rgb(color), k))
    b.inputs["Roughness"].default_value = 0.88
    b.inputs["Specular IOR Level"].default_value = 0.3
    nb._in(b.inputs["Normal"], nb.bump(g, 0.6, 0.00012))
    m.diffuse_color = (*color, 1)
    return m


def mat_acrylic(name, color, transparent, rough=0.03):
    m = bpy.data.materials.new(f"studio_acrylic_{name}")
    nb = NB(m)
    b, out = nb.bsdf()
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Roughness"].default_value = rough
    if transparent:
        b.inputs["Base Color"].default_value = (*[min(1.0, c * 0.35 + 0.65) for c in color], 1)
        b.inputs["Transmission Weight"].default_value = 1.0
        tint = max(color) - min(color)
        if tint > 0.15:                              # tinted acrylic: absorb in the volume, not on the surface
            vol = nb.node("ShaderNodeVolumeAbsorption")
            vol.inputs["Color"].default_value = (*color, 1)
            vol.inputs["Density"].default_value = 500.0
            nb.nt.links.new(vol.outputs[0], out.inputs["Volume"])
            b.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1)
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
        # a bright room mirrored in a full-strength coat + base specular laid a white veil over the colour
        # (blue channel ~85/255 on pure orange); concept acrylic reads fully saturated, so keep the gloss small
        b.inputs["Coat Weight"].default_value = 0.35
        b.inputs["Specular IOR Level"].default_value = 0.2
        b.inputs["Coat Roughness"].default_value = 0.02
        b.inputs["Coat IOR"].default_value = 1.49
        b.inputs["Roughness"].default_value = 0.18
        if max(color) > 0.05:                        # coloured acrylic glows a little at thin edges
            b.inputs["Subsurface Weight"].default_value = 0.0
            b.inputs["Subsurface Radius"].default_value = (0.0015, 0.0004, 0.0001)
    m.diffuse_color = (*color, 1)
    return m


def mat_mirror(color=(1.0, 0.74, 0.30)):
    m = bpy.data.materials.new("studio_gold_mirror")
    nb = NB(m)
    b, _ = nb.bsdf()
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.03
    m.diffuse_color = (*color, 1)
    return m


def mat_desk():
    m = bpy.data.materials.new("studio_desk_oak")
    nb = NB(m)
    b, _ = nb.bsdf()
    tc = nb.node("ShaderNodeTexCoord")
    x, y, z = nb.sep(tc.outputs["Object"])
    u = nb.math("MULTIPLY", x, 1000.0)
    v = nb.math("MULTIPLY", y, 1000.0)
    pw = 145.0
    idx = nb.math("FLOOR", nb.math("DIVIDE", v, pw))
    wn = nb.node("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    nb._in(wn.inputs["W"], idx)
    r = wn.outputs["Value"]
    u2 = nb.math("MULTIPLY_ADD", r, 9000.0, u)
    v2 = nb.math("MULTIPLY_ADD", r, 3100.0, v)
    w = nb.math("MULTIPLY_ADD", r, 30.0, nb.math("MULTIPLY", z, 1000.0))
    col, h, _ = wood_pattern(nb, u2, v2, w, OAK_DESK)
    col = nb.scale_col(col, nb.math("MULTIPLY_ADD", r, 0.30, 0.85))
    fr = nb.math("FRACT", nb.math("DIVIDE", v, pw))
    seam = nb.math("MAXIMUM", nb.math("LESS_THAN", fr, 0.004), nb.math("GREATER_THAN", fr, 0.996))
    col = nb.mix(nb.math("MULTIPLY", seam, 0.85), col, nb.rgb((0.03, 0.015, 0.006)))
    nb._in(b.inputs["Base Color"], col)
    # oiled finish: slightly patchy roughness
    rv = nb.noise(nb.comb(nb.math("MULTIPLY", u, 0.004), nb.math("MULTIPLY", v, 0.01), 0.0), 1.0, 3.0, 0.5)
    nb._in(b.inputs["Roughness"], nb.math("MULTIPLY_ADD", rv, 0.18, OAK_DESK["rough"] - 0.09))
    b.inputs["Coat Weight"].default_value = OAK_DESK["coat"]
    b.inputs["Coat Roughness"].default_value = 0.18
    nb._in(b.inputs["Normal"], nb.bump(nb.math("SUBTRACT", h, nb.math("MULTIPLY", seam, 2.0)),
                                       OAK_DESK["bump"], 0.0003))
    return m


def mat_wall():
    m = bpy.data.materials.new("studio_wall")
    nb = NB(m)
    b, _ = nb.bsdf()
    tc = nb.node("ShaderNodeTexCoord")
    vec = nb.node("ShaderNodeVectorMath", operation="SCALE")
    nb.nt.links.new(tc.outputs["Object"], vec.inputs[0])
    vec.inputs["Scale"].default_value = 1000.0
    n1 = nb.noise(vec.outputs[0], 0.004, 3.0, 0.5)
    n2 = nb.noise(vec.outputs[0], 0.35, 6.0, 0.65)
    k = nb.math("MULTIPLY_ADD", nb.math("SUBTRACT", n1, 0.5), 0.10, 1.0)
    nb._in(b.inputs["Base Color"], nb.scale_col(nb.rgb(TINT[VIEW]["wall"]), k))
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.3
    nb._in(b.inputs["Normal"], nb.bump(n2, 0.12, 0.0005))
    return m


def mat_flat(name, color, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    nb = NB(m)
    b, _ = nb.bsdf()
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


# ------------------------------------------------------------------ re-material
def _bsdf_of(mat):
    if not mat or not mat.node_tree:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def classify(obj, mat):
    n = mat.name.lower() if mat else ""
    om = str(obj.get("material", "")).lower()
    if n.startswith("engrave_frost"):
        return "eng_frost"
    if n.startswith(("engrave_burn_dark", "engrave_dark", "engrave_black")):
        return "eng_dark"
    if n.startswith("engrave_burn"):
        return "eng_burn"
    if n.startswith("engrave"):
        return None
    if n.startswith(("walnut", "oak_photo")):
        return "walnut"
    if n.startswith(("birch", "maple", "pine", "pale_photo")):
        return "birch"
    if n.startswith("gold_mirror"):
        return "mirror"
    if "acrylic" in n or om.startswith("acrylic"):
        return "acrylic"
    return None


def sheet_axes(obj):
    """(normal axis, grain axis) in object space: thinnest extent is the sheet normal, grain runs the long way."""
    bb = [Vector(c) for c in obj.bound_box]
    ext = [max(p[k] for p in bb) - min(p[k] for p in bb) for k in range(3)]
    na = min(range(3), key=lambda k: ext[k])
    others = [k for k in range(3) if k != na]
    ga = max(others, key=lambda k: ext[k])
    return na, ga, ext, min(p[na] for p in bb)


def rematerial(objs):
    cache = {}
    notes = set()

    def get(key, make):
        if key not in cache:
            cache[key] = make()
        return cache[key]

    for o in objs:
        if o.get("component") and not str(o.get("material", "")):
            continue
        na, ga, ext, z0 = sheet_axes(o)
        t = ext[na]
        o["ks_t"] = t
        o["ks_z0"] = z0
        o["ks_n"] = float(max(3, int(round(t / MM / 1.0))) if t < 0.0045 else max(5, int(round(t / MM / 1.2))))
        host = None
        for s in o.material_slots:
            c = classify(o, s.material)
            if c in ("birch", "walnut"):
                host = c
        for s in o.material_slots:
            m = s.material
            if m is not None and m in cache.values():
                continue                    # shared mesh (repeated part): slot already re-materialed via another object
            c = classify(o, m)
            if c is None:
                continue
            if c in ("birch", "walnut"):
                s.material = get((c, na, ga), lambda: mat_sheet_wood(c, na, ga))
            elif c == "eng_frost":
                b = _bsdf_of(m)
                col = tuple(b.inputs["Base Color"].default_value[:3]) if b else (0.9, 0.9, 0.9)
                s.material = get(("frost", col), lambda: _frost(col))
            elif c in ("eng_dark", "eng_burn"):
                col = ENGRAVE_ON_WALNUT if (host == "walnut" or c == "eng_dark") else ENGRAVE_ON_BIRCH
                s.material = get(("eng", col), lambda: mat_engrave(col))
            elif c == "mirror":
                s.material = get("mirror", mat_mirror)
            elif c == "acrylic":
                b = _bsdf_of(m)
                col = tuple(b.inputs["Base Color"].default_value[:3]) if b else (0.9, 0.9, 0.9)
                trans = b.inputs["Transmission Weight"].default_value > 0.3 if b else False
                nm = m.name.lower()
                key = next((k for k in ACRYLIC_TINT if k in nm or k in str(o.get("material", ""))), None)
                if not trans and key:
                    col = ACRYLIC_TINT[key]
                frost = "frost" in nm
                s.material = get(("acr", col, trans, frost),
                                 lambda: mat_acrylic(nm.split(".")[0], col, trans, 0.35 if frost else 0.02))
            notes.add(f"{m.name}->{s.material.name}")
    return sorted(notes)


def _frost(col):
    m = mat_flat("studio_engrave_frost", tuple(min(1.0, c * 1.1 + 0.05) for c in col), rough=0.75)
    return m


# ------------------------------------------------------------------ scene
NEUTRAL_EXPOSURE = -0.6


def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 12
    sc.cycles.transmission_bounces = 12
    sc.cycles.glossy_bounces = 6
    sc.cycles.diffuse_bounces = 4
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    if VIEW == "neutral":
        sc.view_settings.view_transform = "Khronos PBR Neutral"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = NEUTRAL_EXPOSURE
    else:
        sc.view_settings.view_transform = "AgX"
        try:
            sc.view_settings.look = "AgX - Punchy"
        except Exception:
            sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = 0.45
    sc.view_settings.gamma = 1.0
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                if any(d.type == dev_type for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == dev_type
                    sc.cycles.device = "GPU"
                    break
            except Exception:
                continue
    except Exception:
        pass
    # world: Blender's own bundled interior.exr (ships in datafiles/studiolights), low, for reflections only
    w = bpy.data.worlds.new("studio_room")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    exr = os.path.join(os.path.dirname(bpy.app.binary_path), f"{bpy.app.version[0]}.{bpy.app.version[1]}",
                       "datafiles", "studiolights", "world", "interior.exr")
    if os.path.exists(exr):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(exr, check_existing=True)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(110))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        warm = nt.nodes.new("ShaderNodeMix")
        warm.data_type = "RGBA"
        warm.blend_type = "MULTIPLY"
        _sock(warm.inputs, "Factor_Float").default_value = 1.0
        _sock(warm.inputs, "B_Color").default_value = (*TINT[VIEW]["world"], 1)
        nt.links.new(env.outputs["Color"], _sock(warm.inputs, "A_Color"))
        nt.links.new(_sock(warm.outputs, "Result_Color"), bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.35
    else:
        bg.inputs["Color"].default_value = (0.9, 0.82, 0.70, 1)
        bg.inputs["Strength"].default_value = 0.3
    return sc


def box(name, size, loc, mat, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    return o


def window_frame(name, center, normal, w, h, bar):
    """A window frame (4 panes) as an occluder for the sun: invisible to camera, casts the window shape."""
    bm = bmesh.new()
    rects = []
    t = bar
    B = max(w, h) * 1.2                                            # wall around the opening
    rects.append((-w / 2 - B, -h / 2 - B, w / 2 + B, -h / 2))
    rects.append((-w / 2 - B, h / 2, w / 2 + B, h / 2 + B))
    rects.append((-w / 2 - B, -h / 2, -w / 2, h / 2))
    rects.append((w / 2, -h / 2, w / 2 + B, h / 2))
    rects.append((-t / 2, -h / 2, t / 2, h / 2))                   # mullion
    rects.append((-w / 2, -t / 2, w / 2, t / 2))                   # transom
    for x0, y0, x1, y1 in rects:
        vs = [bm.verts.new((x0, y0, 0)), bm.verts.new((x1, y0, 0)), bm.verts.new((x1, y1, 0)),
              bm.verts.new((x0, y1, 0))]
        bm.faces.new(vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = center
    o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat_flat("studio_window_occluder", (0.1, 0.1, 0.1)))
    o.visible_camera = False
    o.visible_glossy = False
    o.visible_diffuse = False
    o.visible_transmission = False
    return o


def area_light(name, loc, target, power_w, size_x, size_y, color):
    L = bpy.data.lights.new(name, "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = size_x, size_y
    L.energy = power_w
    L.color = color
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def build_room(lo, hi, leaning):
    span = max((hi - lo).length, 0.08)
    ctr = (lo + hi) / 2
    floor = lo.z
    # desk: 40 mm oak top, front edge well in front of the camera, back edge into the wall
    wall_y = hi.y + (0.0006 if leaning else max(0.09, span * 0.55))
    desk_w = max(2.4, span * 10)
    box("_desk", (desk_w, wall_y - (ctr.y - span * 6) + 0.05, 0.04),
        Vector((ctr.x, (wall_y + ctr.y - span * 6) / 2 + 0.025, floor - 0.02)), mat_desk())
    box("_wall", (desk_w, 0.04, max(1.6, span * 6)), Vector((ctr.x, wall_y + 0.02, floor + max(0.8, span * 3) - 0.04)),
        mat_wall())
    # light: a big warm window to the left and a little behind the product (raking across the faces)
    d_key = Vector((-1.0, -0.60, 0.50)).normalized()     # must stay in front of the wall (y < 0)
    dist = span * 3.2
    key_loc = ctr + d_key * dist
    E = 4.0                                  # target irradiance-ish, W per m^2 at the product
    area_light("_key_window", key_loc, ctr, E * dist ** 2, span * 1.6, span * 2.2, TINT[VIEW]["key"])
    # fill: soft, low, from the camera side right, slightly cooler (bounce from the room)
    d_fill = Vector((0.75, -1.0, 0.35)).normalized()
    fdist = span * 4.0
    fill = area_light("_fill", ctr + d_fill * fdist, ctr, 0.8 * fdist ** 2, span * 3.0, span * 3.0, TINT[VIEW]["fill"])
    # the fill sits on the camera side: its mirror image covered whole acrylic faces in a white veil (pastel
    # orange, mustard yellow), so it lights diffusely only
    fill.visible_glossy = False
    # sun through a window frame: warm patches with soft mullion shadows on desk and wall
    sun = bpy.data.lights.new("_sun", "SUN")
    sun.energy = 7.0
    sun.angle = math.radians(3.0)
    sun.color = TINT[VIEW]["sun"]
    so = bpy.data.objects.new("_sun", sun)
    bpy.context.scene.collection.objects.link(so)
    sun_dir = Vector((-1.0, -0.75, 0.60)).normalized()       # direction towards the sun
    so.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()
    # the window opening sits on the sun ray through a point left-front of the product, so the product itself
    # is lit and the frame's mullion shadows fall on the desk around it and on the wall behind
    # the product sits in the lower pane; the mullion/transom shadows and the pane edges land on the wall and
    # desk beside it rather than across the product
    right = sun_dir.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(sun_dir).normalized()
    wc = ctr + sun_dir * span * 2.6 + up * span * 0.55 + right * span * 0.5
    win = window_frame("_window", wc, sun_dir, span * 1.9, span * 2.4, span * 0.07)
    # shadow linking: the window frame only shadows the sun; key and fill are blocked by everything else
    blockers = bpy.data.collections.new("_studio_blockers")
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o is not win:
            blockers.objects.link(o)
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT" and o.name in ("_key_window", "_fill"):
            try:
                o.light_linking.blocker_collection = blockers
            except Exception as e:
                print("shadow linking unavailable:", e)
    return span, wall_y


def bbox(objs):
    pts = [o.matrix_world @ Vector(v) for o in objs if not o.hide_render for v in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def verts(objs, cap=60000):
    out = []
    for o in objs:
        if o.hide_render:
            continue
        mw = o.matrix_world
        vs = o.data.vertices
        step = max(1, len(vs) * len(objs) // cap)
        out += [mw @ vs[k].co for k in range(0, len(vs), step)]
    return out


def camera(center, pts, lo, hi, az=-26.0, el=15.0, target_w=0.74, max_h=0.84):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("studio_cam")
    cd.lens = 65
    cd.sensor_width = 36
    cd.clip_start = 0.005
    cd.clip_end = 100
    cam = bpy.data.objects.new("_camera", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    t = math.tan(math.atan(cd.sensor_width / 2 / cd.lens))
    aspect = RES[0] / RES[1]
    dist = 1.0
    for _ in range(40):
        cam.location = center + d * dist
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        us, vs = [], []
        for p in pts:
            q = inv @ p
            us.append(q.x / -q.z / t)
            vs.append(q.y / -q.z / t * aspect)
        wf = (max(us) - min(us)) / 2
        hf = (max(vs) - min(vs)) / 2
        k = max(wf / target_w, hf / max_h)
        if abs(k - 1) < 0.003:
            break
        dist *= k
    cd.shift_x = (max(us) + min(us)) / 4
    cd.shift_y = (max(vs) + min(vs)) / 4 / aspect
    # depth of field: focus on the front face centre, blur scaled so the look is the same at any size
    focus = Vector((center.x, lo.y + (hi.y - lo.y) * 0.25, center.z))
    cd.dof.use_dof = True
    cd.dof.focus_distance = (cam.location - focus).length
    span = (hi - lo).length
    # same framing at any size: relative depth of field scales with f-number x size, so N ~ 1 / size
    cd.dof.aperture_fstop = FSTOP if FSTOP else min(22.0, max(4.0, 2.6 / span))
    return cam, wf, hf, dist


def _blocked_slugs():
    q = os.path.join(ROOT, "09_Ideabook", "MODEL_QUEUE.md")
    out = set()
    if not os.path.exists(q):
        return out
    with open(q, encoding="utf-8") as f:
        for line in f:
            parts = [x.strip() for x in line.split("|")]
            if len(parts) > 3 and re.fullmatch(r"\d+", parts[1] or "") and "BLOCKED" in parts[3]:
                out.add(parts[2])
    return out


def load(slug):
    blend = os.path.join(MODELS, slug, f"{slug}.blend")
    bpy.ops.wm.open_mainfile(filepath=blend)
    for o in list(bpy.data.objects):
        if o.name.startswith(("_backdrop", "_camera", "_key", "_fill", "_rim", "_desk", "_wall", "_refl",
                              "_sun")) or o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects[slug]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
    zmin = min(p.z for p in pts)
    if abs(zmin) > 1e-5:
        root.location.z -= zmin
        bpy.context.view_layer.update()
    return root, objs


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    blocked = _blocked_slugs()
    for slug in SLUGS:
        if slug in blocked:
            print(f"SKIP {slug}: marked BLOCKED in MODEL_QUEUE.md", flush=True)
            continue
        blend = os.path.join(MODELS, slug, f"{slug}.blend")
        if not os.path.exists(blend):
            print(f"SKIP {slug}: no .blend", flush=True)
            continue
        root, objs = load(slug)
        setup_render()
        notes = rematerial(objs)
        lo, hi = bbox(objs)
        leaning = abs(root.rotation_euler.x) > math.radians(3)
        build_room(lo, hi, leaning)
        center = (lo + hi) / 2
        cam, wf, hf, dist = camera(center, verts(objs), lo, hi)
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(OUTDIR, f"{slug}_studio.png")
        bpy.ops.render.render(write_still=True)
        print(f"STUDIO {slug}: width {wf:.0%} height {hf:.0%} of frame, cam {dist * 1000:.0f} mm, "
              f"f/{cam.data.dof.aperture_fstop:.1f}; {', '.join(notes)}", flush=True)
    # never saved: the .blend on disk is untouched (no save_mainfile / export anywhere in this script)


main()
