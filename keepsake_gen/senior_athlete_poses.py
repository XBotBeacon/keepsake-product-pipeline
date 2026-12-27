"""Hand-drawn athlete silhouettes for kit_senior_athlete_silhouette (round 15 #203).

Every pose is built from a 2-D skeleton with real adult proportions (standing height = 100 units:
head 13, shoulder joint 82, hip joint 52, knee 28, ankle 4.5; upper arm 18.5, forearm 15, thigh 24.5,
shin 23, foot 15) posed by forward kinematics, then dressed:
  * limbs are tapered outlines with muscle bulges (calf behind the shin, quad in front of the thigh,
    forearm near the elbow), smoothed with Catmull-Rom splines;
  * torso, head (face profile: brow, nose, lips, chin), shoes, hands, shorts, jersey hem, hair and
    sport kit (ball, bat, helmet) are Catmull-Rom spline outlines;
  * the union is closed and opened at the final scale so every web is >= 2 mm and no slit is
    narrower than 2 mm (it stays ONE connected piece).
Facing right (+x), ground at y = 0 (the lowest toe / shoe touches it).

    from senior_athlete_poses import POSES, figure
    fig, details = figure("basketball", height_mm=190)   # details = engraving lines (ball seams...)

Production: the customer's own photo is traced instead (see kit_senior_athlete_silhouette process_notes);
these are the default artwork and the "pick a pose" library.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

# segment lengths (units; standing height 100)
TORSO, NECK = 29.0, 11.5
UARM, FARM = 18.5, 15.0
THIGH, SHIN = 24.5, 23.0
ANKLE_H = 4.5


def P(o, ln, ang):
    a = math.radians(ang)
    return (o[0] + ln * math.cos(a), o[1] + ln * math.sin(a))


def catmull(pts, n=8, closed=True):
    """Closed (or open) Catmull-Rom spline through pts."""
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if closed else pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[(i + 1) % m] if closed else pts[min(i + 1, m - 1)]
        p3 = pts[(i + 2) % m] if closed else pts[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def spoly(pts, n=8):
    return Polygon(catmull(pts, n)).buffer(0)


def frame(o, ang, pts):
    """Map local (u along ang, v to the LEFT of ang) points to world."""
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    return [(o[0] + u * c - v * s, o[1] + u * s + v * c) for u, v in pts]


def limb(a, b, w0, w1, bulges=(), n=16, caps=True):
    """Tapered limb from a to b. bulges: (t, side, amp, sigma); side +1 = left of a->b, -1 = right."""
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        h = (w0 + (w1 - w0) * t) / 2
        hl = h + sum(amp * math.exp(-((t - tc) / sg) ** 2) for tc, sd, amp, sg in bulges if sd > 0)
        hr = h + sum(amp * math.exp(-((t - tc) / sg) ** 2) for tc, sd, amp, sg in bulges if sd < 0)
        left.append((t * L, hl))
        right.append((t * L, -hr))
    outline = left + right[::-1]
    g = Polygon(frame(a, ang, outline)).buffer(0)
    if not caps:
        return g
    return unary_union([g, Point(a).buffer(w0 / 2, 24), Point(b).buffer(w1 / 2, 24)])


# ------------------------------------------------------------------ body pieces (local outlines)
# torso: (u along hip->shoulder axis, v; +v = FRONT), hip joint at u = 0
TORSO_PTS = [(-6.5, -3.5), (-1.5, -7.2), (5.0, -6.6), (12.5, -4.6), (20.5, -6.0), (27.0, -6.4), (31.0, -3.4),
             (32.5, 0.0), (31.5, 3.6), (28.0, 6.4), (22.5, 7.4), (16.5, 6.4), (10.0, 5.0), (3.0, 5.6), (-3.0, 5.0)]
# head (facing +x, origin = head centre): cranium, brow, nose, lips, chin, jaw, nape
HEAD_PTS = [(-5.0, 1.5), (-4.6, 4.2), (-2.5, 6.0), (0.5, 6.6), (3.2, 5.6), (4.8, 3.5), (5.35, 1.7), (5.0, 0.8),
            (6.35, -1.25), (5.35, -2.0), (5.75, -2.8), (5.35, -3.4), (5.6, -4.2), (5.15, -5.6), (3.6, -6.6),
            (1.4, -6.1), (-2.6, -5.0), (-4.3, -2.8)]
# sneaker (origin = ankle joint, +x = toward the toes, +y = up the shin when the foot is flat)
SHOE_PTS = [(-4.6, -2.2), (-4.1, -4.6), (0.0, -4.9), (10.5, -4.9), (12.6, -3.8), (12.4, -1.9), (8.5, -0.8),
            (4.6, 0.9), (3.0, 3.2), (-0.5, 3.6), (-2.6, 3.4), (-4.2, 1.2)]
# cleat: same with 3 studs under the sole
CLEAT_STUDS = [(-2.8, -5.3), (5.0, -5.3), (9.5, -5.3)]
# mitten hand, side view (origin = wrist, +x = toward the fingertips, thickness ~3.4)
HAND_PTS = [(0.0, -1.5), (3.0, -1.9), (6.5, -1.7), (9.2, -1.0), (9.8, 0.0), (9.0, 0.9), (6.0, 1.4), (3.0, 1.8),
            (0.0, 1.6)]
THUMB_PTS = [(1.5, 0.8), (4.0, 2.6), (5.8, 3.2), (6.2, 2.4), (4.4, 1.0)]


def head(c, tilt, hair="short", hair_side=1):
    """Head outline at centre c, tilted `tilt` degrees (+ = looking up)."""
    g = spoly(frame(c, tilt, HEAD_PTS))
    parts = [g]
    if hair == "short":
        cap = [(-5.3, 1.0), (-5.0, 4.4), (-2.7, 6.4), (0.6, 7.1), (3.4, 6.1), (4.6, 4.3), (2.0, 4.9), (-1.0, 4.4),
               (-3.6, 2.4), (-4.4, 0.0)]
        parts.append(spoly(frame(c, tilt, cap)))
    elif hair == "ponytail":
        tie = frame(c, tilt, [(-4.6, 3.6)])[0]
        cap = [(-5.3, 1.0), (-5.0, 4.4), (-2.7, 6.4), (0.6, 7.0), (3.4, 6.0), (4.6, 4.3), (2.0, 4.8), (-1.0, 4.3),
               (-3.6, 2.2), (-4.4, 0.0)]
        tail = [(-3.0, 5.6), (-6.4, 5.4), (-9.0, 3.4), (-10.6, -0.2), (-10.8, -4.4), (-9.8, -8.2), (-8.0, -10.0),
                (-7.6, -7.4), (-7.6, -3.6), (-6.6, -0.4), (-5.0, 1.8)]
        parts.append(spoly(frame(c, tilt, cap)))
        parts.append(spoly(frame(c, tilt + 14 * hair_side, tail)))
        parts.append(Point(tie).buffer(1.8, 16))
    return unary_union(parts)


def helmet(c, tilt, kind):
    if kind == "football":
        shell = [(-5.9, -2.5), (-6.2, 1.5), (-5.0, 5.2), (-2.0, 7.4), (1.5, 7.6), (4.6, 6.2), (6.6, 3.4), (7.0, 1.4),
                 (5.0, 1.2), (4.0, -0.5), (2.6, -1.0), (1.6, -4.0), (0.6, -6.6), (-2.4, -6.4), (-4.8, -4.6)]
        mask = LineString([(6.6, 1.6), (9.6, 0.8), (10.4, -3.0), (9.0, -6.6), (5.8, -8.2), (2.6, -7.6)]).buffer(0.95, 8)
        bar = LineString([(4.4, -0.2), (10.0, -1.2)]).buffer(0.85, 8)
        bar2 = LineString([(3.4, -4.6), (9.8, -4.4)]).buffer(0.85, 8)
        g = unary_union([spoly(shell), mask, bar, bar2])
    else:  # batting helmet with ear flap and short brim
        shell = [(-5.6, -1.2), (-5.8, 2.0), (-4.5, 5.2), (-1.5, 7.2), (2.0, 7.0), (4.6, 5.0), (5.8, 3.2), (9.0, 2.8),
                 (9.2, 2.1), (5.0, 1.9), (2.6, 1.4), (1.6, -1.4), (0.8, -4.2), (-1.8, -4.6), (-4.4, -3.6)]
        g = spoly(shell)
    return affinity.translate(affinity.rotate(g, tilt, origin=(0, 0)), c[0], c[1])


def shoe(ankle, ang, cleats=False):
    pts = SHOE_PTS
    g = spoly(frame(ankle, ang, pts), 6)
    if cleats:
        g = unary_union([g] + [Polygon(frame(ankle, ang, [(x - 1.0, y + 0.6), (x + 1.0, y + 0.6), (x + 0.6, y - 0.6),
                                                           (x - 0.6, y - 0.6)])) for x, y in CLEAT_STUDS])
    return g


def hand(wrist, ang, mirror=False, fist=False):
    pts = HAND_PTS if not fist else [(0.0, -1.8), (2.5, -2.4), (5.2, -2.2), (6.4, -0.6), (6.0, 1.6), (3.6, 2.4),
                                    (0.0, 1.9)]
    th = THUMB_PTS
    if mirror:
        pts = [(u, -v) for u, v in pts]
        th = [(u, -v) for u, v in th]
    return unary_union([spoly(frame(wrist, ang, pts), 6), spoly(frame(wrist, ang, th), 4)])


def arm(sh, a_up, a_fore, a_hand, mirror_hand=False, w_sh=6.2, fist=False):
    e = P(sh, UARM, a_up)
    w = P(e, FARM, a_fore)
    up = limb(sh, e, w_sh, 4.0, bulges=[(0.45, 1, 0.5, 0.25), (0.45, -1, 0.7, 0.25)])
    fo = limb(e, w, 4.3, 2.9, bulges=[(0.25, 1, 0.6, 0.22), (0.25, -1, 0.5, 0.22)])
    return unary_union([up, fo, hand(w, a_hand, mirror_hand, fist)]), e, w


def leg(hip, a_th, a_sh, a_foot, shorts_len=0.8, cleats=False, shorts=True, front_side=1):
    """front_side: +1 if the knee faces left of the hip->knee direction (facing right with the leg
    pointing down, the front of the leg is on the LEFT of hip->knee, i.e. +1)."""
    k = P(hip, THIGH, a_th)
    a = P(k, SHIN, a_sh)
    th = limb(hip, k, 11.0, 6.4, bulges=[(0.35, front_side, 1.0, 0.25), (0.3, -front_side, 0.6, 0.3)])
    sh = limb(k, a, 6.0, 3.4, bulges=[(0.28, -front_side, 1.6, 0.2), (0.15, front_side, 0.4, 0.2)])
    g = [th, sh, shoe(a, a_foot, cleats)]
    if shorts:
        e = P(hip, THIGH * shorts_len, a_th)
        g.append(limb(P(hip, -2.0, a_th), e, 11.8, 12.0, bulges=[(1.0, 1, 0.5, 0.15), (1.0, -1, 0.5, 0.15)],
                      caps=False))
    return unary_union(g), k, a


def torso(hip, ang, jersey=True):
    pts = []
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    nrm = (d[1], -d[0])                      # front = right of the axis when facing right
    for u, v in TORSO_PTS:
        pts.append((hip[0] + u * d[0] + v * nrm[0], hip[1] + u * d[1] + v * nrm[1]))
    g = spoly(pts)
    if jersey:   # loose tank-top hem over the waistband
        hem = [(2.0, -8.0), (9.0, -7.2), (9.0, 7.0), (2.0, 7.4), (-1.0, 0.0)]
        hp = [(hip[0] + u * d[0] + v * nrm[0], hip[1] + u * d[1] + v * nrm[1]) for u, v in hem]
        g = unary_union([g, spoly(hp, 4)])
    return g, d, nrm


def ball_seams(c, r, kind, rot=0.0, w=0.9):
    """Engraving lines for a ball (units)."""
    L = []
    if kind == "basketball":
        L.append(LineString([(c[0] - r, c[1]), (c[0] + r, c[1])]))
        L.append(LineString([(c[0], c[1] - r), (c[0], c[1] + r)]))
        for s in (-1, 1):
            arc = [(c[0] + s * (r * 0.95 - r * 0.62 * math.cos(math.radians(t))) , c[1] + r * 0.9 * math.sin(math.radians(t)))
                   for t in range(-80, 81, 8)]
            L.append(LineString(arc))
    elif kind == "volleyball":
        for k in range(3):
            a0 = rot + k * 120
            L.append(LineString([P(c, r * t / 10, a0 + 55 * math.sin(math.pi * t / 20)) for t in range(0, 11)]))
    elif kind == "soccer":
        pent = Polygon([P(c, r * 0.36, rot + 90 + 72 * k) for k in range(5)])
        L.append(pent)
        for k in range(5):
            a0 = rot + 90 + 72 * k
            L.append(LineString([P(c, r * 0.36, a0), P(c, r * 0.72, a0)]))
            L.append(Polygon([P(c, r * 0.98, a0 + 36 + d) for d in (-14, 14)] + [P(c, r * 0.80, a0 + 36)]))
    elif kind == "football":
        L.append(LineString([P(c, -r * 0.45, rot), P(c, r * 0.45, rot)]))
        for t in (-0.3, -0.1, 0.1, 0.3):
            m = P(c, r * t, rot)
            L.append(LineString([P(m, 1.1, rot + 90), P(m, -1.1, rot + 90)]))
    elif kind == "softball":
        for s in (-1, 1):
            L.append(LineString([P((c[0] + s * r * 1.25, c[1]), r * 0.95, (180 if s > 0 else 0) + t)
                                 for t in range(-50, 51, 10)]))
    out = []
    for g in L:
        if g.geom_type == "Polygon":
            out.append(g)
        else:
            out.append(g.buffer(w / 2, 8, cap_style="round"))
    return unary_union(out).intersection(Point(c).buffer(r - 0.6, 48))


# ------------------------------------------------------------------ poses
def pose_basketball():
    """Jump shot at the top of the rise: body upright and leaning back a touch, chin up; the shooting
    upper arm runs forward under the chin to the elbow, the forearm stands vertical in front of the
    face (the gap between face and forearm is a window), the wrist is cocked back under the ball and
    the guide hand rests on the back of the ball. Near leg nearly straight with the toes pointed, far
    knee bent and the heel kicked back."""
    hip = (0.0, 0.0)
    g = []
    tg, d, n = torso(hip, 96.0, jersey=False)
    sh = P(hip, TORSO, 96.0)
    hc = P(sh, NECK, 92.0)
    g += [tg, limb(P(sh, 1.5, 0), P(hc, 5.0, -95), 5.4, 4.8), head(hc, 16)]
    sa, se, sw = arm(sh, 14.0, 93.0, 172.0)
    palm = P(sw, 4.6, 172.0)
    r = 6.6
    bc = (palm[0] - 0.6, palm[1] + r + 0.4)
    ball = Point(bc).buffer(r, 72)
    guide = hand(P(bc, r + 0.6, 200.0), 70.0, mirror=True)
    g += [sa, ball, guide]
    l1, _, a1 = leg(hip, -86.0, -98.0, -66.0, shorts_len=0.82)
    l2, _, a2 = leg(hip, -72.0, -158.0, -118.0, shorts_len=0.82)
    g += [l2, l1]
    return unary_union(g), ball_seams(bc, r, "basketball"), dict(ball=(bc, r))


def pose_soccer():
    """Backswing of an instep kick: plant foot flat beside the ball, kicking leg cocked behind with the
    heel up, torso leaning over the ball, arms spread for balance (far arm forward, near arm back)."""
    hip = (0.0, 0.0)
    g = []
    tg, _, _ = torso(hip, 84.0, jersey=False)
    sh = P(hip, TORSO, 84.0)
    hc = P(sh, NECK, 78.0)
    g += [tg, limb(P(sh, 1.5, 0), P(hc, 5.0, -100), 5.6, 5.0), head(hc, -18)]
    fa, _, _ = arm(sh, -10.0, 15.0, 15.0)                       # far arm out in front
    na, _, _ = arm(sh, 158.0, 175.0, 180.0)                     # near arm out behind
    g += [fa, na]
    l_kick, _, ak = leg(hip, -128.0, 168.0, -150.0, shorts_len=0.62, cleats=True)
    l_plant, _, ap = leg(hip, -78.0, -96.0, 0.0, shorts_len=0.62, cleats=True)
    g += [l_kick, l_plant]
    r = 6.2
    toe = (ap[0] + 12.6, ap[1] - 4.9)                           # plant shoe toe, on the ground
    bc = (toe[0] + r - 0.4, ap[1] - 5.4 + r)
    g.append(Point(bc).buffer(r, 72))
    return unary_union(g), ball_seams(bc, r, "soccer", rot=10), dict(ball=(bc, r))


def pose_volleyball():
    """Spike at contact: airborne with the back arched, chin up watching the ball, hitting arm reaching
    up and forward to the ball in front of the face, off arm pulled down to the hip, knees bent
    behind; ponytail flying."""
    hip = (0.0, 0.0)
    g = []
    tg, _, _ = torso(hip, 86.0, jersey=False)
    sh = P(hip, TORSO, 86.0)
    hc = P(sh, NECK, 100.0)
    g += [tg, limb(P(sh, 1.5, 0), P(hc, 5.0, -90), 5.2, 4.6), head(hc, 26, hair="ponytail", hair_side=1)]
    na, _, _ = arm(sh, -70.0, -40.0, -35.0, fist=True)         # off arm pulled down
    ha, he, hw = arm(sh, 46.0, 74.0, 72.0)                     # hitting arm up and forward
    g += [na, ha]
    r = 6.4
    palm = P(hw, 6.5, 72.0)
    bc = P(palm, r + 1.0, 8.0)
    g.append(Point(bc).buffer(r, 72))
    l1, _, _ = leg(hip, -102.0, -140.0, -110.0, shorts_len=0.36)
    l2, _, _ = leg(hip, -84.0, -112.0, -80.0, shorts_len=0.36)
    g += [l1, l2]
    return unary_union(g), ball_seams(bc, r, "volleyball", rot=30), dict(ball=(bc, r))


def pose_football():
    """Over-the-shoulder catch on the run: one cleat planted, the other knee driving up, both arms
    reaching up and forward with the ball in the hands; helmet with face mask, shoulder pads."""
    hip = (0.0, 0.0)
    g = []
    tg, d, n = torso(hip, 76.0, jersey=False)
    sh = P(hip, TORSO, 76.0)
    hc = P(sh, NECK, 66.0)
    pads = spoly([P(sh, 7.5, 180 - 15), P(sh, 7.0, 120), P(sh, 7.6, 60), P(sh, 7.0, 10), P(sh, 5.0, -40),
                  P(sh, 5.0, -150)])
    g += [tg, pads, limb(sh, P(hc, 5.0, -100), 6.4, 5.6), helmet(hc, 28, "football")]
    fa, _, fw = arm(sh, 116.0, 104.0, 92.0, w_sh=7.0)
    na, _, nw = arm(sh, 106.0, 94.0, 82.0, w_sh=7.0)
    g += [fa, na]
    tip = P(nw, 7.0, 82.0)
    bc = (tip[0] - 1.5, tip[1] + 2.6)
    ball = affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 64), 7.6, 4.6), 20)
    ball = affinity.translate(ball, *bc)
    g.append(ball)
    l1, _, _ = leg(hip, -100.0, -115.0, -40.0, shorts_len=0.5, cleats=True)
    l2, _, _ = leg(hip, -10.0, -95.0, -55.0, shorts_len=0.5, cleats=True)
    g += [l1, l2]
    seams = ball_seams(bc, 7.0, "football", rot=20)
    return unary_union(g), seams.intersection(ball.buffer(-0.8)), dict(ball=(bc, 7.0))


def pose_softball():
    """Batting stance at the load: wide stride, knees flexed, both elbows up and back, hands together
    behind the back shoulder, bat cocked up and back over the helmet; batting helmet with ear flap,
    ponytail."""
    hip = (0.0, 0.0)
    g = []
    tg, _, _ = torso(hip, 94.0, jersey=False)
    sh = P(hip, TORSO, 94.0)
    hc = P(sh, NECK, 86.0)
    g += [tg, limb(P(sh, 1.5, 0), P(hc, 5.0, -100), 5.4, 4.8), head(hc, -4, hair="ponytail"),
          helmet(hc, -4, "batting")]
    grip = (sh[0] - 7.5, sh[1] + 7.0)
    for ue in (188.0, 168.0):                                    # back (near) arm, front (far) arm
        e = P(sh, UARM, ue)
        fa = math.degrees(math.atan2(grip[1] - e[1], grip[0] - e[0]))
        w = P(e, min(FARM, math.hypot(grip[0] - e[0], grip[1] - e[1])), fa)
        g += [limb(sh, e, 6.0, 4.0, bulges=[(0.45, 1, 0.6, 0.25), (0.45, -1, 0.6, 0.25)]),
              limb(e, w, 4.3, 2.9, bulges=[(0.25, 1, 0.5, 0.22)]), hand(w, fa, fist=True)]
    a = 122.0
    base = P(grip, -4.0, a)
    bat = unary_union([limb(base, P(base, 17.0, a), 2.1, 2.3), limb(P(base, 17.0, a), P(base, 32.0, a), 2.3, 4.1),
                       limb(P(base, 32.0, a), P(base, 46.0, a), 4.1, 4.3), Point(P(base, -0.6, a)).buffer(1.9, 16)])
    g.append(bat)
    l_front, _, _ = leg(hip, -62.0, -92.0, -4.0, shorts=False, cleats=True)
    l_back, _, _ = leg(hip, -122.0, -96.0, -10.0, shorts=False, cleats=True)
    pants = unary_union([limb(P(hip, -2.0, -62.0), P(hip, THIGH * 1.06, -62.0), 11.6, 7.4, caps=False),
                         limb(P(hip, -2.0, -122.0), P(hip, THIGH * 1.06, -122.0), 11.6, 7.4, caps=False)])
    g += [l_front, l_back, pants]
    return unary_union(g), None, dict()


POSES = {
    "basketball": (pose_basketball, "Basketball jump shot"),
    "soccer": (pose_soccer, "Soccer instep kick"),
    "volleyball": (pose_volleyball, "Volleyball spike"),
    "football": (pose_football, "Football catch"),
    "softball": (pose_softball, "Softball swing"),
}


def figure(pose="basketball", height_mm=190.0, web=2.0, mirror=False):
    """(figure, engraving details) in mm, feet on y = 0, centred on x = 0 by the figure's bounds.
    Closed then opened at `web` mm so the piece is one part with every web and slit >= web."""
    g, det, info = POSES[pose][0]()
    g = unary_union(g).buffer(0)
    x0, y0, x1, y1 = g.bounds
    s = height_mm / (y1 - y0)
    cx = (x0 + x1) / 2

    def tf(q):
        q = affinity.translate(q, -cx, -y0)
        q = affinity.scale(q, -s if mirror else s, s, origin=(0, 0))
        return q
    g = tf(g)
    r = web / 2 + 0.1
    g = g.buffer(r, 16).buffer(-r, 16)              # close slits narrower than the web
    g = g.buffer(-r, 16).buffer(r, 16)              # open necks thinner than the web
    if g.geom_type != "Polygon":
        big = sorted(g.geoms, key=lambda q: -q.area)
        if big[1].area > 20.0:
            raise ValueError(f"pose {pose}: {len(big)} separate pieces (second {big[1].area:.0f} mm2)")
        g = big[0]
    g = Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area > 6.0])
    if det is not None and not det.is_empty:
        det = tf(det)
        det = det.buffer(0).intersection(g.buffer(-1.0))
    return g, det
