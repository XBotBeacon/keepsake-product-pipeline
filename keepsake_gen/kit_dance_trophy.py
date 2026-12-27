"""Kit: edge-lit dance motion trophy (concept round3 #17, `17-dance.png`).

Three clear 6 mm cast-acrylic panels stand in a finger-jointed walnut box base,
15 mm apart front to back and stepped 80 mm left to right so they overlap. Each
panel carries the same dancer mid-leap, a little further through the leap on each
panel (back-left -> front-right), so together they read as a motion blur. A warm
USB LED strip, cut into three runs on the base floor, sits 1 mm under the bottom
edge of each panel's tab and edge-lights the frosted engraving. A birch name band
with two brass pins carries "STARLIGHT DANCE COMPANY — SOLOIST OF THE YEAR".

World axes: X right, -Y toward the viewer, Z up. Base centred on the origin,
bottom at z = 0.

Swapping the figure: `figure(pose, style)` builds any athlete from a stick skeleton
(absolute limb angles in degrees, 0 = right, 90 = up). FIGURES holds named sets of
three poses + a style (ballet leap, cheer toe-touch, gymnastics split leap). Change
FIGURE below, or call dance_trophy(figure_set="cheer_toe_touch"), and every file
regenerates; poses can also be nudged per order with `rotate_limbs()`.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
# 6 mm clear cast acrylic that renders CLEAR (the stock acrylic_clear_6 renders frosted)
MATERIALS.setdefault("acrylic_clear_6_cast", dict(
    t=6.0, label='Cast acrylic, clear 6 mm (1/4"), laser-cut edges (flame-polished)',
    render="acrylic_clear", laser=True))

# 2026-10-29 audit FIX: maple -> birch; striped base = walnut front/back/top + birch end walls,
# so the finger joints at the corners alternate walnut / birch (the concept's striped corners).
WAL, BIR, BIR3, ACR = "walnut_6", "birch_6", "birch_3", "acrylic_clear_6_cast"
TW, TB, TM, TA = (MATERIALS[m]["t"] for m in (WAL, BIR, BIR3, ACR))
WALL_MAT = {"front": WAL, "back": WAL, "top": WAL, "bottom": BIR, "left": BIR, "right": BIR}
TH = {k: MATERIALS[m]["t"] for k, m in WALL_MAT.items()}

# ---------------------------------------------------------------- dimensions
L, D, H = 320.0, 70.0, 45.0           # base box outside (x, y, z)
PW, PV = 125.0, 190.0                 # panel width, visible height above the base
SHOULDER = 6.0                        # panel shoulder each side of the tab (rests on the base top)
STEP_Y = 15.0                         # front-to-back panel spacing (centre to centre)
STEP_X = 80.0                         # left-to-right stagger
STRIP_T, STRIP_W, LED_GAP = 1.6, 8.0, 1.0
TAB_Z0 = TH["bottom"] + STRIP_T + LED_GAP       # tab bottom edge sits 1 mm over the LEDs
TAB = H - TAB_Z0                      # tab length below the base top
TABW = PW - 2 * SHOULDER
STRIP_LEN = 100.0                     # 2 x 50 mm cut sections per run
PANELS = [(-STEP_X, +STEP_Y), (0.0, 0.0), (+STEP_X, -STEP_Y)]   # (x centre, y centre) back -> front
BAND_W, BAND_H = 272.0, 20.0
PIN_HOLE = 1.4                        # #16 brass escutcheon pin (1.65 mm shank), press fit in ply
PIN_INSET = 9.0
USB_X = -128.0                        # USB hole in the back wall, behind run 1's left end

ENGRAVE_TEXT = "STARLIGHT DANCE COMPANY — SOLOIST OF THE YEAR"


# ================================================================ the swappable figure
def _pt(p, ang, ln):
    a = math.radians(ang)
    return (p[0] + ln * math.cos(a), p[1] + ln * math.sin(a))


def _taper(p0, p1, w0, w1):
    return unary_union([Point(p0).buffer(w0 / 2, quad_segs=10),
                        Point(p1).buffer(w1 / 2, quad_segs=10)]).convex_hull


def _chain(p0, angles, lengths, widths, samples=10):
    """A limb: successive bones at absolute angles; widths has len(angles)+1 entries.
    The spine is a Catmull-Rom curve through the joints (soft knees and elbows) and
    the width tapers smoothly along it. Returns (polygon, joint points)."""
    pts = [p0]
    for a, ln in zip(angles, lengths):
        pts.append(_pt(pts[-1], a, ln))
    ext = [pts[0]] + pts + [pts[-1]]
    spine, wid = [], []
    for i in range(len(pts) - 1):
        q0, q1, q2, q3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(samples):
            t = k / samples
            t2, t3 = t * t, t * t * t
            spine.append(tuple(0.5 * (2 * q1[j] + (-q0[j] + q2[j]) * t + (2 * q0[j] - 5 * q1[j] + 4 * q2[j] - q3[j]) * t2
                                      + (-q0[j] + 3 * q1[j] - 3 * q2[j] + q3[j]) * t3) for j in (0, 1)))
            wid.append(widths[i] + (widths[i + 1] - widths[i]) * t)
    spine.append(pts[-1])
    wid.append(widths[-1])
    segs = [_taper(spine[i], spine[i + 1], wid[i], wid[i + 1]) for i in range(len(spine) - 1)]
    return unary_union(segs), pts


def _bezier(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(n + 1))]


# proportions in "figure units": a standing figure is 100 units tall
ARM = ((15.5, 14.0, 7.0), (5.4, 3.9, 2.8, 1.4))         # lengths, widths (shoulder..fingertip)
LEG = ((26.0, 12.5, 12.5, 9.0), (10.5, 6.0, 6.6, 3.0, 1.2))   # thigh, upper shin, lower shin, foot


def figure(pose, style):
    """One athlete silhouette at figure scale (1 unit ~ 1 % of standing height), pelvis
    at the origin, facing +x. Returns (body polygon, skirt polygon or None, skirt fold
    lines). pose keys: torso, head (tilt), arm_f/arm_b (3 angles), leg_f/leg_b
    (3 angles: thigh, shin, foot - the shin is split in two for the calf)."""
    P = (0.0, 0.0)
    tor = pose["torso"]
    fwd, back = tor - 90, tor + 90                # facing +x: front of the body is tor-90
    # torso: hips -> waist -> bust -> shoulders, offsets (along, front half-width, back half-width)
    prof = [(0, 6.4, 7.0), (6, 5.2, 5.6), (12, 4.4, 4.6), (19, 6.4, 5.0), (23, 6.0, 5.2), (28, 5.0, 5.0)]
    left = [_pt(_pt(P, tor, a), fwd, f) for a, f, b in prof]
    right = [_pt(_pt(P, tor, a), back, b) for a, f, b in prof]
    torso = Polygon(left + right[::-1]).buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)
    neck_base = _pt(P, tor, 27.5)
    hd = tor + pose.get("head", 0)
    neck = _taper(neck_base, _pt(neck_base, hd, 6.0), 4.2, 3.6)
    hc = _pt(neck_base, hd, 9.5)
    head = G.ellipse(hc[0], hc[1], 5.0, 6.3, res=24, angle=hd - 90)
    nose = Point(_pt(hc, hd - 78, 4.4)).buffer(1.3, quad_segs=6)
    chin = Point(_pt(hc, hd - 125, 4.0)).buffer(1.5, quad_segs=6)
    parts = [torso, neck, head, nose, chin]
    if style.get("bun"):
        parts.append(Point(_pt(hc, hd + 55, 5.4)).buffer(2.6, quad_segs=8))
    if style.get("ponytail"):
        a = hd + 70
        parts.append(_chain(_pt(hc, a, 4.5), (a + 40, a + 70), (5.0, 5.0), (3.0, 2.2, 0.8))[0])
    shoulder = _pt(P, tor, 25.0)
    arm_f, _ = _chain(_pt(shoulder, fwd, 1.0), pose["arm_f"], *ARM)
    arm_b, _ = _chain(_pt(shoulder, back, 1.2), pose["arm_b"], *ARM)
    lf = pose["leg_f"]
    lb = pose["leg_b"]
    leg_f, jf = _chain(_pt(P, fwd, 2.4), (lf[0], lf[1], lf[1], lf[2]), *LEG)
    leg_b, jb = _chain(_pt(P, back, 2.4), (lb[0], lb[1], lb[1], lb[2]), *LEG)
    parts += [arm_f, arm_b, leg_f, leg_b]
    body = unary_union(parts).buffer(0.5, quad_segs=6).buffer(-0.5, quad_segs=6)

    skirt, folds = None, []
    kind = style.get("skirt")
    if kind:
        reach, puff = (1.0, 1.0) if kind == "long" else (0.4, 0.45)
        tf_, tb = lf[0], lb[0]
        on_f = lambda k, side, off: _pt(_pt(jf[0], tf_, 26 * k), tf_ + side, off * puff)
        on_b = lambda k, side, off: _pt(_pt(jb[0], tb, 26 * k), tb + side, off * puff)
        waist_f = _pt(_pt(P, tor, 10.0), fwd, 5.4)
        waist_b = _pt(_pt(P, tor, 10.0), back, 5.8)
        trail = style.get("trail", 1.0) * puff
        F_up, F_tip, F_low = on_f(reach * 0.75, 90, 7.0), on_f(reach, 0, 3.0), on_f(reach * 0.95, -90, 10.0)
        B_in, B_tip, B_out = on_b(reach, 90, 11.0), on_b(reach * 1.05, 0, 3.0), on_b(reach * 0.9, -90, 12.0)
        T1 = _pt(P, back - 25, 27 * trail)          # chiffon billowing out behind
        T2 = _pt(P, back + 2, 19 * trail)
        mid = ((F_low[0] + B_in[0]) / 2, (F_low[1] + B_in[1]) / 2)
        mid = _pt(mid, (tf_ + tb) / 2, 3.0)
        pts = [waist_f, F_up, F_tip, F_low] + _bezier(F_low, mid, B_in, 10)[1:-1] +               [B_in, B_tip, B_out, T1, T2, waist_b]
        for _ in range(3):                           # Chaikin smoothing -> soft, flowing outline
            pts = [q for a_, b_ in zip(pts, pts[1:] + pts[:1])
                   for q in ((0.75 * a_[0] + 0.25 * b_[0], 0.75 * a_[1] + 0.25 * b_[1]),
                             (0.25 * a_[0] + 0.75 * b_[0], 0.25 * a_[1] + 0.75 * b_[1]))]
        # small ripple on the hem
        n = len(pts)
        pts = [(x, y + 0.9 * math.sin(i * 0.55)) if n * 0.15 < i < n * 0.8 else (x, y)
               for i, (x, y) in enumerate(pts)]
        skirt = Polygon(pts).buffer(0)
        if skirt.geom_type != "Polygon":
            skirt = max(skirt.geoms, key=lambda g: g.area)
        top = _pt(P, tor, 8.5)
        ring = list(skirt.exterior.coords)
        for t in (0.12, 0.2, 0.28, 0.36, 0.44, 0.52, 0.6, 0.68, 0.76):
            end = ring[int(t * (len(ring) - 1))]
            ctrl = ((top[0] + end[0]) / 2 + 2.0, (top[1] + end[1]) / 2 - 1.0)
            folds.append(LineString(_bezier(top, ctrl, end, 14)))
    return body, skirt, folds


def rotate_limbs(pose, **delta):
    """Copy of a pose with limbs turned by delta degrees, e.g. rotate_limbs(p, arm_f=8, leg_b=-5)."""
    out = dict(pose)
    for k, d in delta.items():
        v = out[k]
        out[k] = tuple(a + d for a in v) if isinstance(v, tuple) else v + d
    return out


_LEAP = dict(torso=80, head=14, arm_f=(64, 76, 84), arm_b=(160, 166, 174),
             leg_f=(14, 2, -10), leg_b=(232, 246, 262))
FIGURES = {
    # three phases of a ballet grand jete, rising through the leap
    "ballet_leap": dict(style=dict(skirt="long", bun=True), poses=[
        rotate_limbs(_LEAP, torso=4, head=-6, arm_f=-16, arm_b=12, leg_f=10, leg_b=14),
        _LEAP,
        rotate_limbs(_LEAP, torso=-3, head=6, arm_f=14, arm_b=-12, leg_f=-6, leg_b=-12),
    ]),
    # cheer toe-touch: V arms, straddle legs, short skirt and ponytail
    "cheer_toe_touch": dict(style=dict(skirt="short", ponytail=True), poses=[
        dict(torso=90, head=0, arm_f=(50, 52, 55), arm_b=(130, 128, 125), leg_f=(-30, -45, -60),
             leg_b=(210, 225, 240)),
        dict(torso=92, head=4, arm_f=(42, 44, 46), arm_b=(138, 136, 134), leg_f=(-8, -12, -20),
             leg_b=(188, 192, 200)),
        dict(torso=95, head=6, arm_f=(32, 34, 36), arm_b=(148, 146, 144), leg_f=(8, 6, 0),
             leg_b=(172, 174, 180)),
    ]),
    # gymnastics split leap: leotard (no skirt), arms in high fifth -> open
    "gymnast_split_leap": dict(style=dict(skirt=None, bun=True), poses=[
        rotate_limbs(_LEAP, torso=4, arm_f=20, arm_b=-60, leg_f=10, leg_b=14),
        rotate_limbs(_LEAP, torso=0, arm_f=30, arm_b=-70, leg_f=0, leg_b=0),
        rotate_limbs(_LEAP, torso=-4, arm_f=40, arm_b=-80, leg_f=-8, leg_b=-16),
    ]),
}
FIGURE = "ballet_leap"


def panel_art(figure_set=FIGURE):
    """Engraving for the three panels (panel-local coordinates, tab bottom at y=0).
    One common scale so all three dancers are the same size; each rises a little."""
    spec = FIGURES[figure_set]
    figs = [figure(p, spec["style"]) for p in spec["poses"]]
    outs = [unary_union([b] + ([s] if s is not None else [])) for b, s, _ in figs]
    wmax = max(o.bounds[2] - o.bounds[0] for o in outs)
    hmax = max(o.bounds[3] - o.bounds[1] for o in outs)
    rise = 20.0
    s = min((PW - 10) / wmax, (PV - 24 - 2 * rise) / hmax)
    arts = []
    for i, ((body, skirt, folds), out) in enumerate(zip(figs, outs)):
        tf = lambda g: affinity.scale(g, s, s, origin=(0, 0))
        body, out = tf(body), tf(out)
        minx, miny, maxx, maxy = out.bounds
        dx = PW / 2 - (minx + maxx) / 2
        dy = TAB + (PV - s * hmax - 2 * rise) / 2 + i * rise - miny
        pieces = [body]
        if skirt is not None:
            skirt = tf(skirt)
            ring = skirt.difference(skirt.buffer(-0.9))
            fl = unary_union([tf(f).buffer(0.28, cap_style="round") for f in folds]).intersection(skirt)
            # sheer chiffon: outline + folds, with the legs showing through solid
            pieces += [ring, fl]
        art = unary_union(pieces)
        arts.append(affinity.translate(art, dx, dy))
    return arts


TRACED = {"ballet_leap": ["dance-trophy/dancer_1", "dance-trophy/dancer_2", "dance-trophy/dancer_3"]}


def traced_panel_art(figure_set=FIGURE):
    """2026-10-29 audit fix: fine-line sketch dancers traced from Codex line art (art pass).
    Returns None when the traced files are missing, so the procedural figure() is used."""
    import os
    from trace_art import ART_DIR, art
    names = TRACED.get(figure_set)
    if not names or not all(os.path.exists(os.path.join(ART_DIR, n + ".json")) for n in names):
        return None
    rise = 18.0
    bw, bh = PW - 12.0, PV - 22.0 - 2 * rise
    raws = [art(n, width=100.0) for n in names]
    # one common scale so the three dancers are the same size
    s = min(min(bw / (g.bounds[2] - g.bounds[0]), bh / (g.bounds[3] - g.bounds[1])) for g in raws)
    out = []
    for i, g in enumerate(raws):
        g = affinity.scale(g, s, s, origin=(0, 0))
        minx, miny, maxx, maxy = g.bounds
        dx = PW / 2 - (minx + maxx) / 2
        dy = TAB + 11.0 + i * rise - miny
        g = affinity.translate(g, dx, dy).buffer(0)
        parts = getattr(g, "geoms", [g])
        out.append(unary_union([p for p in parts if p.area >= 1.0]))
    return out


# ================================================================ panels
def panel_shape():
    vis = unary_union([G.rrect(PW, PV, 4.0, 0, TAB), G.rect(PW, 8.0, 0, TAB)])
    tab = G.rect(TABW, TAB + 1.0, SHOULDER, 0)
    # 1 mm x 45 deg lead-in chamfers on the tab corners so it finds the slots
    ch = unary_union([Polygon([(SHOULDER, 0), (SHOULDER + 1, 0), (SHOULDER, 1)]),
                      Polygon([(PW - SHOULDER, 0), (PW - SHOULDER - 1, 0), (PW - SHOULDER, 1)])])
    return unary_union([vis, tab]).difference(ch).buffer(0)


# ================================================================ base box
RANK = {"front": 0, "back": 1, "bottom": 2, "top": 3, "left": 4, "right": 5}
NEIGH = {
    "front":  {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "back":   {"v0": "bottom", "v1": "top", "u0": "left", "u1": "right"},
    "bottom": {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "top":    {"v0": "front", "v1": "back", "u0": "left", "u1": "right"},
    "left":   {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
    "right":  {"v0": "bottom", "v1": "top", "u0": "front", "u1": "back"},
}
SIZE = {"front": (L, H), "back": (L, H), "bottom": (L, D), "top": (L, D), "left": (D, H), "right": (D, H)}


FINGER = 19.2


def _finger_panel_mixed(A, B, tk, edges, corners):
    """geom.finger_panel with a per-edge depth: tk[e] = thickness of the panel that mates on
    edge e (walnut 6.4 and birch 6.0 meet here). Fingers along an edge span between the
    neighbouring panels' thicknesses, the same rule on both mating panels, so they match."""
    import shapely
    cut = []

    def segs(length):
        n = max(3, int(length // FINGER))
        if n % 2 == 0:
            n -= 1
        return [(length * i / n, length * (i + 1) / n) for i in range(n)]

    for e, own_even in edges.items():
        if e in ("v0", "v1"):
            a0, a1 = tk["u0"], A - tk["u1"]
        else:
            a0, a1 = tk["v0"], B - tk["v1"]
        d = tk[e]
        for i, (s0, s1) in enumerate(segs(a1 - a0)):
            if (i % 2 == 0) == own_even:
                continue
            a, b = a0 + s0, a0 + s1
            cut.append({"v0": box(a, 0, b, d), "v1": box(a, B - d, b, B),
                        "u0": box(0, a, d, b), "u1": box(A - d, a, A, b)}[e])
    for (cu, cv), own in corners.items():
        if own:
            continue
        wx, wy = tk[cu], tk[cv]
        x0 = 0 if cu == "u0" else A - wx
        y0 = 0 if cv == "v0" else B - wy
        cut.append(box(x0, y0, x0 + wx, y0 + wy))
    shape = box(0, 0, A, B).difference(unary_union(cut))
    return shapely.set_precision(shape.buffer(0), 0.001)


def box_panel(name):
    A, B = SIZE[name]
    nb = NEIGH[name]
    edges = {e: RANK[name] < RANK[n] for e, n in nb.items()}
    corners = {}
    for cu in ("u0", "u1"):
        for cv in ("v0", "v1"):
            corners[(cu, cv)] = min((name, nb[cu], nb[cv]), key=RANK.get) == name
    return _finger_panel_mixed(A, B, {e: TH[n] for e, n in nb.items()}, edges, corners)


def slots(ox, oy):
    """Panel slots in a plate whose local origin is world (ox, oy)."""
    sw, sl = TA + SLOT_CLEARANCE, TABW + 2 * SLOT_CLEARANCE
    return unary_union([G.rect(sl, sw, xc - sl / 2 - ox, yc - sw / 2 - oy) for xc, yc in PANELS])


def pin_holes(ox, oz):
    """Escutcheon-pin holes at both ends of the name band, in a front-face plate at (ox, oz)."""
    zc = H / 2
    return unary_union([G.circle(x - ox, zc - oz, PIN_HOLE / 2, 16)
                        for x in (-BAND_W / 2 + PIN_INSET, BAND_W / 2 - PIN_INSET)])


def band_engraving():
    eng = unary_union([
        G.text(ENGRAVE_TEXT, "serif", 5.0, BAND_W / 2, BAND_H / 2 - 2.5, "center", 0.5,
               max_w=BAND_W - 2 * PIN_INSET - 14),
        G.line_rect(5, 2.4, BAND_W - 5, 2.4, 0.45),
        G.line_rect(5, BAND_H - 2.4, BAND_W - 5, BAND_H - 2.4, 0.45),
    ])
    return eng


def base_parts():
    x0, y0 = -L / 2, -D / 2
    front = box_panel("front").difference(pin_holes(x0, 0))
    usb = G.rrect(18, 9.5, 2.0, L / 2 + USB_X - 9, TH["bottom"] + 4)   # USB plug passes through
    back = box_panel("back").difference(usb)
    top = box_panel("top").difference(slots(x0, y0))
    lx0, ly0 = x0 + TH["left"] + 0.2, y0 + TH["front"] + 0.2
    liner = G.rect(L - TH["left"] - TH["right"] - 0.4,
                   D - TH["front"] - TH["back"] - 0.4).difference(slots(lx0, ly0))
    return [
        Part("base_front", WAL, front, poses=[upright(x0, y0 + TH["front"], 0)],
             note="Two 1.4 mm holes take the brass pins that hold the name band"),
        Part("base_back", WAL, back, poses=[upright(x0, D / 2, 0)],
             note="USB plug passes out through the rounded hole"),
        Part("base_left_end", BIR, box_panel("left"), poses=[Pose((x0, y0, 0), (90, 0, 90))],
             note="Birch end wall: its fingers show as light stripes in the walnut corners"),
        Part("base_right_end", BIR, box_panel("right"), poses=[Pose((L / 2 - TH["right"], y0, 0), (90, 0, 90))],
             note="Birch end wall: its fingers show as light stripes in the walnut corners"),
        Part("base_top", WAL, top, poses=[Pose((x0, y0, H - TH["top"]), (0, 0, 0))],
             note="Three panel slots, 15 mm apart"),
        Part("base_top_liner", BIR, liner, poses=[Pose((lx0, ly0, H - TH["top"] - TB - 0.05), (0, 0, 0))],
             note="Hidden birch: glued under the top (customer), doubles the slot depth so the panels stand square"),
        Part("base_bottom", BIR, box_panel("bottom"), poses=[Pose((x0, y0, 0), (0, 0, 0))],
             note="Hidden birch. LED strip sticks to its top face; press-fit last, pops out for service"),
        Part("name_band", BIR3, G.rrect(BAND_W, BAND_H, 1.5).difference(
            pin_holes(-BAND_W / 2, H / 2 - BAND_H / 2)), engrave=band_engraving(),
             poses=[upright(-BAND_W / 2, y0, H / 2 - BAND_H / 2)],
             note="Pinned to the front with 2 brass escutcheon pins (glue optional)"),
    ]


def components():
    y0 = -D / 2
    comps = []
    for i, (xc, yc) in enumerate(PANELS):
        comps.append(Component(f"led_strip_{i + 1}", "box", (STRIP_LEN, STRIP_W, STRIP_T), "cream",
                               [Pose((xc - STRIP_LEN / 2, yc - STRIP_W / 2, TH["bottom"]))]))
    # strip-to-strip jumpers: run 1 right end -> run 2 left end -> run 2 right end -> run 3 left end
    for (xa, ya), (xb, yb) in ((PANELS[0], PANELS[1]), (PANELS[1], PANELS[2])):
        x_out, x_in = xa + STRIP_LEN / 2, xb - STRIP_LEN / 2
        comps.append(Component("led_jumper", "box", (abs(x_out - x_in) + 4, abs(yb - ya) - STRIP_W + 2, 2.0),
                               "rubber", [Pose((min(x_out, x_in) - 2, yb + STRIP_W / 2 - 1, TH["bottom"]))]))
    xu = USB_X
    x_end = PANELS[0][0] - STRIP_LEN / 2
    comps += [
        Component("usb_lead_inside", "box", (abs(xu - x_end) + 3.5, D / 2 - PANELS[0][1] - TH["back"], 3.5), "rubber",
                  [Pose((min(xu, x_end) - 1.75, PANELS[0][1], TH["bottom"]))]),
        # lead leaves the back wall, drops to the table and runs off behind (plug lies on the table)
        Component("usb_cable", "cyl", (1.8, 12), "rubber", [Pose((xu, D / 2 - 2, TH["bottom"] + 8.75), (-90, 0, 0))]),
        Component("usb_cable_drop", "cyl", (1.8, 31.0), "rubber", [Pose((xu, D / 2 + 10, TH["bottom"] + 8.75), (-120, 0, 0))]),
        Component("usb_cable_floor", "cyl", (1.8, 40), "rubber", [Pose((xu, D / 2 + 36.5, -0.7), (-90, 0, 0))]),
        Component("usb_plug", "box", (12, 22, 5), "black_metal", [Pose((xu - 6, D / 2 + 76, -2.5))]),
    ]
    for x in (-BAND_W / 2 + PIN_INSET, BAND_W / 2 - PIN_INSET):
        comps.append(Component("brass_pin_head", "cyl", (1.9, 0.9), "brass",
                               [Pose((x, y0 - TM, H / 2), (90, 0, 0))]))
    for x in (-L / 2 + 18, L / 2 - 18):
        for y in (-D / 2 + 14, D / 2 - 14):
            comps.append(Component("bumper_foot", "cyl", (5.0, 2.5), "rubber", [Pose((x, y, -2.5))]))
    return comps


# ================================================================ product
@product
def dance_trophy(figure_set=FIGURE):
    parts = base_parts()
    shape = panel_shape()
    names = ["panel_1_back_takeoff", "panel_2_middle_rising", "panel_3_front_peak"]
    arts = traced_panel_art(figure_set) or panel_art(figure_set)
    for i, ((xc, yc), art) in enumerate(zip(PANELS, arts)):
        parts.append(Part(names[i], ACR, shape, engrave=art.intersection(shape),
                          engrave_render="eng_frost",
                          poses=[upright(xc - PW / 2, yc + TA / 2, TAB_Z0)],
                          note="Peel both films; keep the tab's bottom edge clean, the light enters there"))

    total_h = H + PV
    span = 2 * STEP_X + PW
    summary = (f"Edge-lit dance motion trophy, {L:.0f} x {D:.0f} x {total_h:.0f} mm overall "
               f"({L / 25.4:.1f} x {D / 25.4:.1f} x {total_h / 25.4:.1f} in). Three {PW:.0f} x {PV:.0f} mm "
               f"clear 6 mm acrylic panels, each engraved with the same ballet dancer a step further "
               f"through a grand jete, stand {STEP_Y:.0f} mm apart and staggered {STEP_X:.0f} mm "
               f"(spanning {span:.0f} mm) in a striped finger-jointed walnut-and-birch base {L:.0f} x {D:.0f} x {H:.0f} mm "
               f"(walnut front, back and top, birch end walls, so the corner joints alternate dark and light). "
               f"A warm-white USB LED strip inside the base edge-lights the engraving so the dancers glow; a birch name band "
               f"with brass pins reads \"{ENGRAVE_TEXT}\".")
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave 3 acrylic panels (1 sheet 6 mm clear cast) | Fabricator (Ponoko, one order) | "
        "Engrave the dancer line art on the FRONT face (files as drawn), raster at ~300-400 dpi for an even frost |\n"
        "| Cut 3 walnut base parts (solid walnut 6.4: front, back, top) and 4 birch parts (birch ply 6: 2 end "
        "walls, bottom, hidden top liner) | Fabricator (Ponoko) | Cut only, no finish; laser-cut edges stay dark |\n"
        "| Cut + engrave birch name band (birch ply 3 mm offcut) | Fabricator (Ponoko) | Per-order text |\n"
        "| Pack sheets flat (parts left in or popped out, film on) | Fabricator | Kit bag + printed "
        "assembly card |\n"
        "| LED strip, 2 jumpers, 2 brass pins, 4 bumper feet | Hardware supplier drop-ships, or the "
        "fabricator stocks them | All standard catalog items, see Hardware |\n"
        "| Assemble base, stick LEDs, pin band, drop panels in | Customer | ~20 min, no tools but a "
        "small hammer; wood glue optional |\n"
        "| Proof the per-order text, run `python run_kits.py dance-trophy`, send files | Andrew | "
        "Remaining touch point. Idea: a web order form that writes ENGRAVE_TEXT and calls the generator, "
        "then emails the SVGs to the fabricator automatically |\n"
        "| Combine fabricator box + hardware into one shipment | Andrew (if the supplier can't drop-ship "
        "to the fabricator) | Idea: have the fabricator stock 20 hardware packs so nothing passes "
        "through Andrew |\n\n"
        "No stain, paint, oil or solvent by anyone; the only glue is the customer's optional wood glue.")
    return Product(
        "dance-trophy", "Edge-Lit Dance Motion Trophy", 119, "award", summary,
        parts, components=components(), priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x warm-white (2700-3000 K) 5 V USB LED strip, 8 mm wide, 60 LED/m, adhesive-backed, "
            "IP20, with 1-1.5 m USB-A lead (inline switch optional); cut into 3 runs of 100 mm "
            "(2 cut sections each); the lead stays on run 3",
            "2 x 8 mm 2-pin solderless strip-to-strip jumper connectors, ~50 mm wire (clip-on)",
            "2 x solid-brass escutcheon pins #16 x 1/2 in (round head) for the name band",
            "4 x clear self-adhesive bumper feet, 10 mm",
            "Wood glue, 1 small sachet (optional - for the top liner and a permanent box)",
        ],
        assembly=[
            "Peel the protective film off both faces of all three acrylic panels. Hold them by the edges; "
            "keep the bottom edge of each tab clean, because that is where the light goes in.",
            "Glue the top liner under the base top with a thin coat of wood glue, slots lined up exactly "
            "(push a panel tab through both while the glue is wet to align them). Leave 20 minutes.",
            "Build the box upside down on a towel: push the walnut front and back and the two birch end walls onto the top's "
            "finger joints (the front has two small pin holes; the back has the USB hole), then into each "
            "other at the corners. Tap home with a wooden block. Glue the joints only if you want it permanent.",
            "Cut the LED strip at its marked cut lines into three 100 mm runs, keeping the USB lead on one "
            "of them. Stick the runs to the inside face of the base bottom, centred under the three slots "
            "(the bottom is engraved with nothing; use the slots as a guide by setting the bottom under the "
            "upside-down box), LEDs facing up. Clip the two jumpers between the runs, + to +.",
            "Feed the USB plug out through the hole in the back wall from the inside, then press the bottom "
            "into the walls' finger joints. It holds by friction and pops out if a strip ever needs replacing.",
            "Turn the base over. Hold the birch name band on the front, pin holes lined up, and tap the two "
            "brass pins through it into the front wall.",
            "Stick the 4 bumper feet under the corners.",
            "Drop the panels into the slots, engraved face to the front: the take-off pose in the back-left "
            "slot, the rising pose in the middle, the peak of the leap in the front-right slot. Plug the USB "
            "lead into any USB charger.",
        ],
        sample_text=ENGRAVE_TEXT,
        personalization="Name band: studio / company and award title (one line, up to ~48 characters). "
                        "Figure set: ballet leap (default), cheer toe-touch or gymnastics split leap "
                        "(FIGURES in kit_dance_trophy.py); a dancer's name can be added under the figure "
                        "on the front panel.",
        process_notes=(
            "AUDIT FIX 2026-10-29 (AUDIT_1 #14): (1) the dancers are now traced fine-line sketch art "
            "(art/dance-trophy/dancer_1..3.png, drawn by Codex from the concept, traced with trace_art.py; "
            "strokes and gaps >= ~1.1 mm) instead of the procedural frosted silhouettes; the old "
            "stick-skeleton figure() and FIGURES sets remain for the cheer / gymnastics variants "
            "(figure_set=...). (2) The glow is rendered: 05_3D_Models/dance-trophy/dance-trophy_lit.png "
            "(dance_trophy_lit.py). (3) Striped finger-jointed base: walnut front/back/top with BIRCH end "
            "walls, so the finger joints at each corner alternate walnut and birch like the concept; the "
            "joints are drawn for the real mixed thickness (walnut 6.4, birch 6.0). Hidden bottom and top "
            "liner are birch (cheaper). (4) Maple name band -> birch ply 3 mm. No stain, oil or paint.\n\n"
            "Vendor split: one order at Ponoko. Solid walnut 6.4 (front, back, top) is Ponoko-only; Ponoko "
            "also stocks birch ply and clear cast acrylic 6 mm, so the 3 panels, the birch walls and the "
            "name band ride in the same order instead of splitting the clear acrylic + birch off to Pololu "
            "(fallback: panels + birch at Pololu, walnut at Ponoko, two parcels). Hardware is drop-shipped.\n\n"
            "Cost (costing.py method and rates, unverified; batch of 10, same $14 LED + hardware + box "
            "estimate for both): old build $187 per unit (-57% margin at $119), this fix $183 (-54%). The "
            "three engraved panels (~$28 each at costing.py's $1/sq in engraving) dominate. Price kept at "
            "$119 (audit: high against $40-80 etched acrylic unless it glows like the ad; it now does). "
            "Get a real Ponoko quote before pricing: at these rates a 50% margin needs ~$370, which does "
            "not sell, so the engraving-rate assumption must be checked first.\n\n"
            "Sheets: 1 x 6 mm clear cast acrylic (3 panels, 125 x 226 mm each), solid walnut 6.4 mm (front, "
            "back, top), birch ply 6 mm (2 ends, bottom, liner), and a 272 x 20 mm piece of birch ply 3 mm. "
            "EDGE LIGHT: each tab's bottom edge sits 1 mm above its own 100 mm LED run; light travels up "
            "the panel by total internal reflection and leaves at the frosted engraving and the cut edges. "
            "NEEDS A TEST CUT: slot fit of the real acrylic (6 mm cast varies +/-0.3 mm; slots are 6.15 mm), "
            "walnut/birch finger-joint press fit, and brightness of the far end of each panel." + fulfil),
    )


if __name__ == "__main__":
    for i, a in enumerate(panel_art()):
        print(i, [round(v, 1) for v in a.bounds], round(a.area))
