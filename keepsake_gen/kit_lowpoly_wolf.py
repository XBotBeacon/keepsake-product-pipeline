"""Kit: low-poly wolf head on a walnut shield (concept round2 #9, `09-lowpoly-mascot.png`).

REBUILD 2026-10-28 (audit #10 scored 2/5: "round geodesic ball with ears and a cube
snout; ~124 visible clips look like stitches; 205 pieces at $289"). Old module:
`_replaced/kit_lowpoly_wolf_pre_rebuild.py`.

METHOD
------
1. The head is a hand-built 57-face low-poly mesh (right half + centre line,
   mirrored; every face listed by hand in FACES_R): a long tapering muzzle with a
   black nose block and a closed mouth line, flat forehead, tall 3-face ears, and
   a swept ruff of spikes whose tips and notches all lie on the shield. The
   vertices were placed on the traced Codex silhouettes in art/lowpoly-wolf/
   (side_profile, front_view). The head yaws progressively to the viewer's right
   (TURN_DEG), as in the concept.
2. Every face is one 3 mm panel whose OUTER surface lies on the mesh plane, its
   edges set back g = t*tan(phi/2) + GAP from the true edge, which leaves the
   thin dark seams the concept shows.
3. NO VISIBLE JOINTS. The panels are glued onto the edges of a hidden egg-crate
   skeleton: vertical birch ribs that are exact cross-sections of the head
   (inset by the panel thickness). "X" ribs stand square to the shield and tab
   into slots in both shield layers; "F" ribs run parallel to the shield and drop
   onto the X ribs with half-lap slots. Panels that the ribs touch fewer than
   twice also get small birch corner gussets glued square under a seam. Every
   joint is on a panel's underside; nothing shows outside.
4. Panels are numbered front-to-back (R/L = viewer's right/left) on the inside.

World axes: X right, -Y toward the viewer, Z up, mm. The shield's front face is
y = 0 and its bottom point is at the origin; the wall touches its back.
"""
import math
from collections import defaultdict

import numpy as np
from scipy.spatial import ConvexHull
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import polygonize, polylabel, unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials (sourcing)
# runtime addition only (shared files untouched); Ponoko stock colour
MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label="Cast acrylic, black gloss 3 mm (Ponoko stock colour)", render="black_metal", laser=True))

LIGHT, DARK, NOSE_M, EYE_M = "birch_3", "walnut_3", "acrylic_black_3", "acrylic_gold_3"
RIB_M = "birch_3"                      # hidden skeleton
SH_FRONT, SH_BACK = "walnut_3", "birch_3"

# ---------------------------------------------------------------- parameters
SLUG = "lowpoly-wolf"
TXT = ("WOLVES", "2026", "STATE CHAMPIONS")       # concept text: "WOLVES 2026 STATE CHAMPIONS"
Z0 = 214.0              # the head's local z = 0 sits this high above the shield point
SHIELD_W, SHIELD_H = 380.0, 545.0
# Each shield layer (up to 380 x 551) is split into a lower and an upper piece so every piece
# fits Ponoko's 295 x 508 mm walnut limit (380 long side <= 508, height <= 295); the seams are
# staggered so the glued 3-layer stack laps every seam.
SHIELD_SEAM = 262.0     # front walnut layer split (each piece <= 295 mm tall for Ponoko's walnut limit)
GAP = 0.6               # visible seam added to every panel setback
TAB_W = 14.0
GUS_L = 20.0            # gusset leg length
GUS_BIN = 5.0
GUS_T = 3.0
KEYHOLE_Y = 440.0
TURN_DEG = 20.0         # the head looks to the viewer's right, as in the concept
COLLAR_F = 100.0        # the turn grows from 0 at f = COLLAR_F to TURN_DEG at f = TURN_FULL
TURN_FULL = 290.0
SCALE = 1.0

# Ribs of the hidden skeleton (world planes). X ribs: x = const, square to the shield.
# F ribs: f = const (distance in front of the shield), parallel to it.
X_RIBS = {"A": -60.0, "C": 60.0}
F_RIBS = {"1": 40.0, "2": 120.0, "3": 200.0, "4": 270.0}

# ---------------------------------------------------------------- the mesh
# (x, f, z): f = distance in front of the shield face, z = height above the head's base.
HALF = {
    # Read off the traced silhouettes (art/lowpoly-wolf): side_profile gives f and z
    # (f = 0.19 mm/px from the wall line, z = 0.238 mm/px), front_view gives x (0.19 mm/px).
    # nose block front (black) and muzzle
    "Nt": (0, 330, 214), "Nb": (0, 326, 190), "Ns": (24, 320, 202),
    "Mt": (0, 278, 243), "Ms": (40, 268, 225), "Ml": (46, 200, 175),
    # skull
    "Fh": (0, 185, 330), "E": (58, 228, 270), "C": (112, 160, 205), "Th": (0, 200, 145),
    # ear base (inner, outer, back) and tip
    "Ei": (34, 160, 350), "Eo": (108, 125, 298), "Eb": (72, 96, 345), "ET": (96, 138, 452),
    # ruff: tips (P) and notches (S) on the shield, f = 0
    "S1": (84, 0, 330), "P1": (166, 0, 272), "S2": (98, 0, 212), "P2": (170, 0, 150),
    "S3": (96, 0, 104), "P3": (124, 0, 28), "S4": (46, 0, 50), "Pb": (0, 0, -18),
}
# the nose front must be one flat quad: put Ns's f on the Nt-Nb line
_nt, _nb, _ns = HALF["Nt"], HALF["Nb"], HALF["Ns"]
HALF["Ns"] = (_ns[0], _nt[1] + (_ns[2] - _nt[2]) * (_nb[1] - _nt[1]) / (_nb[2] - _nt[2]), _ns[2])
FACES_R = [
    ("Nt", "Mt", "Ms"), ("Nt", "Ms", "Ns"), ("Ns", "Ms", "Ml"), ("Ns", "Ml", "Nb"),
    ("Nb", "Ml", "Th"), ("Ms", "C", "Ml"), ("Ml", "C", "Th"),
    ("Mt", "E", "Ms"), ("Ms", "E", "C"), ("Mt", "Fh", "Ei"), ("Mt", "Ei", "E"),
    ("E", "Ei", "Eo"), ("E", "Eo", "C"), ("Fh", "Eb", "Ei"),
    ("Ei", "Eo", "ET"), ("Eo", "Eb", "ET"), ("Eb", "Ei", "ET"),          # ear
    ("Eb", "S1", "Eo"), ("Eo", "S1", "P1"), ("Eo", "P1", "S2"), ("Eo", "S2", "C"),
    ("C", "S2", "P2"), ("C", "P2", "S3"), ("C", "S3", "Th"),
    ("Th", "S3", "P3"), ("Th", "P3", "S4"), ("Th", "S4", "Pb"),                                   # ruff
]
FACES_C = [("Nt", "Ns_R", "Nb", "Ns_L"), ("Fh", "Eb_R", "Eb_L"), ("Eb_R", "S1_R", "S1_L", "Eb_L")]
# the ruff spikes alternate light / dark so each tuft reads (as in the concept)
RUFF_COLOR = {("Eb", "S1", "Eo"): "dark", ("Eo", "S1", "P1"): "light", ("Eo", "P1", "S2"): "dark",
              ("Eo", "S2", "C"): "light", ("C", "S2", "P2"): "dark", ("C", "P2", "S3"): "light",
              ("C", "S3", "Th"): "dark", ("Th", "S3", "P3"): "light", ("Th", "P3", "S4"): "dark",
              ("Th", "S4", "Pb"): "light"}
NOSE_FACE = frozenset(("Nt", "Ns_R", "Nb", "Ns_L"))
EAR = {"Ei", "Eo", "Eb", "ET"}
EYE_FACE = ("Mt", "Ei", "E")          # the eye window sits on this brow face (each side)
EYE_AT = (0.36, 0.20, 0.44)           # barycentric weights of Mt, Ei, E


def _turn(x, f, z):
    if f <= COLLAR_F + 1e-6:
        return x, f, z
    th = math.radians(TURN_DEG) * min(1.0, (f - COLLAR_F) / (TURN_FULL - COLLAR_F))
    df = f - COLLAR_F
    return x * math.cos(th) + df * math.sin(th), COLLAR_F + df * math.cos(th) - x * math.sin(th), z


def _w(p):
    """(x, f, z) -> world (x, y, z)."""
    return (p[0] * SCALE, -p[1] * SCALE, p[2] * SCALE + Z0)


def _base(name):
    return name[:-2] if name.endswith(("_R", "_L")) else name


def _mirror_name(name):
    if name.endswith("_R"):
        return name[:-2] + "_L"
    if name.endswith("_L"):
        return name[:-2] + "_R"
    return name


def _normal(V, f):
    n = np.zeros(3)
    for i in range(len(f)):
        n += np.cross(V[f[i]], V[f[(i + 1) % len(f)]])
    return n / np.linalg.norm(n)


def wolf_mesh():
    """V (n x 3 world mm), faces (outward CCW index lists), vertex names."""
    names, pts = [], []
    for k, (x, f, z) in HALF.items():
        if x == 0:
            names.append(k); pts.append((x, f, z))
        else:
            names.append(k + "_R"); pts.append((x, f, z))
            names.append(k + "_L"); pts.append((-x, f, z))
    idx = {n: i for i, n in enumerate(names)}

    def nm(v, side):
        return v if HALF[v][0] == 0 else f"{v}_{side}"
    faces = []
    for side in ("R", "L"):
        for fc in FACES_R:
            faces.append([idx[nm(v, side)] for v in fc])
    for fc in FACES_C:
        faces.append([idx[v] for v in fc])
    V = np.array([_w(_turn(*p)) for p in pts], float)
    # consistent orientation by propagation, then flip all if the volume is negative
    E = defaultdict(list)
    for k, f in enumerate(faces):
        for i in range(len(f)):
            E[frozenset((f[i], f[(i + 1) % len(f)]))].append(k)
    for e, us in E.items():
        if len(us) > 2:
            raise ValueError(f"non-manifold edge {[names[i] for i in e]}")
    done, stack = {0}, [0]
    while stack:
        k = stack.pop()
        f = faces[k]
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            for j in E[frozenset((a, b))]:
                if j in done:
                    continue
                g = faces[j]
                # neighbour must traverse the shared edge as b -> a
                ok = any(g[m] == b and g[(m + 1) % len(g)] == a for m in range(len(g)))
                if not ok:
                    faces[j] = g[::-1]
                done.add(j); stack.append(j)
    if len(done) != len(faces):
        raise ValueError("mesh is not connected")
    vol = 0.0
    for f in faces:
        for i in range(1, len(f) - 1):
            vol += np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]]))
    # the mesh is open at the shield (y = 0); the closing cap there adds nothing for y-moments,
    # so use the sign of sum over faces of n_y * area * centroid_y instead
    s = 0.0
    for f in faces:
        P = V[f]
        n = np.zeros(3)
        for i in range(len(f)):
            n += np.cross(P[i], P[(i + 1) % len(f)])
        s += n[1] * P[:, 1].mean()
    if s < 0:
        faces = [f[::-1] for f in faces]
    for f in faces:
        P = V[f]
        if len(f) > 3:
            n = _normal(V, f)
            if max(abs((P - P[0]) @ n)) > 0.05:
                raise ValueError(f"face {[names[i] for i in f]} is not planar")
    return V, faces, names


# ---------------------------------------------------------------- analysis
def setback(phi, t):
    """Distance from the true mesh edge to the cut edge of a panel, bend angle phi (deg, +convex)."""
    return (t * math.tan(math.radians(phi) / 2) if phi > 0 else 0.0) + GAP


def _rot_euler(R):
    """Blender XYZ euler (deg) from a rotation matrix whose columns are the local axes."""
    sy = -R[2, 0]
    ry = math.asin(max(-1.0, min(1.0, sy)))
    if abs(sy) < 0.99999:
        rx = math.atan2(R[2, 1], R[2, 2])
        rz = math.atan2(R[1, 0], R[0, 0])
    else:
        rx = math.atan2(-R[1, 2], R[1, 1])
        rz = 0.0
    return tuple(math.degrees(v) for v in (rx, ry, rz))


def _pose(origin, X, Y, Z):
    R = np.column_stack([X, Y, Z])
    return Pose(tuple(float(v) for v in origin), _rot_euler(R))


class Face:
    """One mesh face as a panel: local frame (outer surface at z=0, +Z into the head)."""

    def __init__(self, k, V, idx, names):
        self.k, self.idx = k, idx
        self.P = V[idx]
        self.n = _normal(V, idx)
        self.c = self.P.mean(0)
        self.O = self.P[0]
        self.u = (self.P[1] - self.P[0]) / np.linalg.norm(self.P[1] - self.P[0])
        self.Z = -self.n
        self.v = np.cross(self.Z, self.u)
        self.names = [names[i] for i in idx]
        self.id = ""

    def to2d(self, p):
        d = np.asarray(p) - self.O
        return float(d @ self.u), float(d @ self.v)

    def to3d(self, xy, depth=0.0):
        return self.O + self.u * xy[0] + self.v * xy[1] + self.Z * depth


def build():
    V, faces, names = wolf_mesh()
    F = [Face(k, V, f, names) for k, f in enumerate(faces)]
    E = defaultdict(list)
    for fc in F:
        for i in range(len(fc.idx)):
            a, b = fc.idx[i], fc.idx[(i + 1) % len(fc.idx)]
            E[(min(a, b), max(a, b))].append((fc.k, i))
    edges = {}
    for key, users in E.items():
        if len(users) == 1:
            edges[key] = dict(faces=users, phi=None)
            continue
        (fa, _), (fb, _) = users
        A, B = F[fa], F[fb]
        ang = math.degrees(math.acos(max(-1.0, min(1.0, A.n @ B.n))))
        convex = (B.c - V[key[0]]) @ A.n < 0
        edges[key] = dict(faces=users, phi=ang if convex else -ang)
    # open edges must all lie on the shield
    for key, e in edges.items():
        if e["phi"] is None and (abs(V[key[0]][1]) > 1e-6 or abs(V[key[1]][1]) > 1e-6):
            raise ValueError(f"open edge {names[key[0]]}-{names[key[1]]} is not on the shield")
    # mirror twins, IDs (front to back, top to bottom)
    key_of = {fc.k: frozenset(fc.names) for fc in F}
    by_key = {v: k for k, v in key_of.items()}
    mirror = {fc.k: by_key[frozenset(_mirror_name(n) for n in fc.names)] for fc in F}
    nbrs = defaultdict(set)
    for e in edges.values():
        if len(e["faces"]) == 2:
            (fa, _), (fb, _) = e["faces"]
            nbrs[fa].add(fb); nbrs[fb].add(fa)
    # number on the un-turned layout so R/L twins get the same number
    raw = {n: (abs(p[0]), p[1], p[2]) for n, p in
           ((n, HALF[_base(n)]) for n in names)}
    order = sorted(F, key=lambda f: (-round(np.mean([raw[n][1] for n in f.names]) / 12),
                                     -np.mean([raw[n][2] for n in f.names])))
    num, seen = 0, set()
    for fc in order:
        if fc.k in seen:
            continue
        num += 1
        m = mirror[fc.k]
        if m == fc.k:
            fc.id = f"{num:02d}"
            seen.add(fc.k)
        else:
            right, left = (fc, F[m]) if any(n.endswith("_R") for n in fc.names) else (F[m], fc)
            right.id, left.id = f"{num:02d}R", f"{num:02d}L"
            seen |= {fc.k, m}
    # colours: the concept alternates light and dark facets; light where the key light hits,
    # but balanced so that neighbours mostly differ
    light = np.array([-0.35, -0.8, 0.5]); light /= np.linalg.norm(light)
    color = {}
    for fc in sorted(F, key=lambda f: f.id):
        if fc.k in color:
            continue
        if frozenset(fc.names) == NOSE_FACE:
            c = "black"
        elif tuple(_base(n) for n in fc.names) in RUFF_COLOR or                 any(set(_base(n) for n in fc.names) == set(k) for k in RUFF_COLOR):
            c = next(v for k, v in RUFF_COLOR.items() if set(k) == set(_base(n) for n in fc.names))
        else:
            same = {"light": 0, "dark": 0}
            for nb in nbrs[fc.k] | nbrs[mirror[fc.k]]:
                if nb in color and color[nb] in same:
                    same[color[nb]] += 1
            # judge the lighting on the un-turned (symmetric) pair: use the brighter twin
            lit = max(fc.n @ light, F[mirror[fc.k]].n @ light)
            pref = "light" if lit > 0.30 else "dark"
            other = "dark" if pref == "light" else "light"
            c = pref if same[pref] <= same[other] + 1 else other
        color[fc.k] = color[mirror[fc.k]] = c
    return V, F, edges, color, mirror, names


# ---------------------------------------------------------------- 2D helpers
def _half_plane(p, q, inside_pt, offset):
    p, q = np.array(p), np.array(q)
    d = (q - p) / np.linalg.norm(q - p)
    nrm = np.array([-d[1], d[0]])
    if (np.array(inside_pt) - p) @ nrm < 0:
        nrm = -nrm
    p2 = p + nrm * offset
    big = 2000.0
    return Polygon([tuple(p2 - d * big), tuple(p2 + d * big),
                    tuple(p2 + d * big + nrm * big), tuple(p2 - d * big + nrm * big)])


def _rect(center, along, w_along, w_across):
    c, d = np.array(center), np.array(along) / np.linalg.norm(along)
    n = np.array([-d[1], d[0]])
    hw, hh = w_along / 2, w_across / 2
    return Polygon([tuple(c - d * hw - n * hh), tuple(c + d * hw - n * hh),
                    tuple(c + d * hw + n * hh), tuple(c - d * hw + n * hh)])


def _text_at(s, cap, center, up, font="sans_bold"):
    g = G.text(s, font, cap, 0, 0, "center")
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)
    ang = math.degrees(math.atan2(up[1], up[0])) - 90.0
    g = affinity.rotate(g, ang, origin=(0, 0))
    return affinity.translate(g, center[0], center[1]).simplify(0.08).buffer(0)


def almond(length, height, n=40):
    """Vesica / almond outline centred on the origin, long axis along X."""
    pts = []
    for i in range(n + 1):
        x = -length / 2 + length * i / n
        y = height / 2 * (1 - (2 * x / length) ** 2) ** 0.85
        pts.append((x, y))
    pts += [(x, -y) for x, y in reversed(pts[1:-1])]
    return Polygon(pts)


def shield_outline(W=SHIELD_W, H=SHIELD_H):
    """Heraldic shield: notched top corners, straight sides, curved to a point at the bottom."""
    hw = W / 2
    right = []
    for i in range(25):
        t = i / 24
        p0, p1, p2 = np.array([0, 0]), np.array([hw * 0.98, 70]), np.array([hw, 300])
        right.append(tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2))
    cx, cy, r = hw, H, 32.0
    for i in range(0, 13):
        a = math.radians(270 - 90 * i / 12)
        right.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    right.append((0, H + 6))
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    return Polygon(right + left).buffer(0)


def _largest(g):
    if g.is_empty:
        return g
    if g.geom_type == "Polygon":
        return g
    return max(G.polys(g), key=lambda p: p.area)


# ---------------------------------------------------------------- the skeleton
class RibPlane:
    """A vertical rib plane. 2D coords: (a, z_world) where a = f (X ribs) or x (F ribs)."""

    def __init__(self, kind, name, val):
        self.kind, self.name, self.val = kind, name, val
        if kind == "X":                      # plane x = val
            self.n = np.array([1.0, 0, 0]); self.p0 = np.array([val, 0, 0.0])
            self.e1 = np.array([0, -1.0, 0]); self.o = np.array([val, 0, 0.0])
        else:                                # plane y = -val
            self.n = np.array([0, 1.0, 0]); self.p0 = np.array([0, -val, 0.0])
            self.e1 = np.array([1.0, 0, 0]); self.o = np.array([0, -val, 0.0])
        self.e2 = np.array([0, 0, 1.0])

    def d(self, p):
        return (np.asarray(p) - self.p0) @ self.n

    def to2d(self, p):
        q = np.asarray(p) - self.o
        return float(q @ self.e1), float(q @ self.e2)

    def to3d(self, a, z):
        return self.o + self.e1 * a + self.e2 * z

    def cut_poly(self, P):
        """Section of a convex 3D point cloud (its convex hull) with the plane -> 2D polygon or None."""
        pts = []
        dd = [self.d(p) for p in P]
        hull = ConvexHull(P) if len(P) > 4 else None
        pairs = set()
        if hull is not None:
            for s in hull.simplices:
                for i in range(3):
                    pairs.add((min(s[i], s[(i + 1) % 3]), max(s[i], s[(i + 1) % 3])))
        else:
            pairs = {(i, j) for i in range(len(P)) for j in range(i + 1, len(P))}
        for i, j in pairs:
            if (dd[i] > 0) != (dd[j] > 0):
                t = dd[i] / (dd[i] - dd[j])
                pts.append(self.to2d(P[i] + (P[j] - P[i]) * t))
        if len(pts) < 3:
            return None
        g = Polygon(pts).convex_hull
        return g if g.area > 0.01 else None


def _seg_plane(plane, P):
    """Segment of a convex planar polygon P (3D) cut by the plane, as 2D LineString or None."""
    dd = [plane.d(p) for p in P]
    pts = []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if (dd[i] > 0) != (dd[j] > 0):
            t = dd[i] / (dd[i] - dd[j])
            a, b = (P[i], P[j]) if tuple(P[i]) < tuple(P[j]) else (P[j], P[i])   # canonical order
            da, db = plane.d(a), plane.d(b)
            q = plane.to2d(a + (b - a) * (da / (da - db)))
            pts.append((round(q[0], 4), round(q[1], 4)))
    if len(pts) < 2:
        return None
    return LineString(pts[:2])


def _inside(V, faces, p):
    """Is p inside the head (closed by the shield)? Ray toward the viewer (-y)."""
    if p[1] > -1e-6:
        return False
    cnt = 0
    d = np.array([0.0013, -1.0, 0.0007])
    for f in faces:
        P = V[f]
        for i in range(1, len(f) - 1):
            a, b, c = P[0], P[i], P[i + 1]
            e1, e2 = b - a, c - a
            h = np.cross(d, e2)
            det = e1 @ h
            if abs(det) < 1e-12:
                continue
            s = p - a
            u = (s @ h) / det
            if u < 0 or u > 1:
                continue
            q = np.cross(s, e1)
            v = (d @ q) / det
            if v < 0 or u + v > 1:
                continue
            if (e2 @ q) / det > 1e-9:
                cnt += 1
    return cnt % 2 == 1


def rib_section(plane, V, faces):
    lines = []
    for f in faces:
        s = _seg_plane(plane, V[f])
        if s is not None and s.length > 1e-6:
            lines.append(s)
    if plane.kind == "X":
        lines.append(LineString([(0.0, -500.0), (0.0, 1500.0)]))     # the shield face (a = f = 0)
    noded = unary_union(lines)
    keep = []
    for pg in polygonize(noded):
        rp = pg.representative_point()
        if _inside(V, faces, plane.to3d(rp.x, rp.y)):
            keep.append(pg)
    return unary_union(keep) if keep else Polygon()


# ---------------------------------------------------------------- the product
FULFILMENT_TOUCH = (
    "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
    "| Cut + engrave all panels, ribs, gussets and the 3 shield pieces (walnut 3.2, birch 3, black + gold mirror "
    "acrylic 3); pack flat with the panels bagged by number range | Fabricator (Ponoko, one order) | Every "
    "walnut part is inside Ponoko's 295 x 508 mm limit (shield front split; one-piece birch back laps the seam) |\n"
    "| #8 screw + wall anchor, wood glue | Hardware supplier (catalog) | Trivial bag |\n"
    "| Assembly (about 3-4 h) | Customer | Printed panel map + QR video in the box |\n"
    "| Per-order text: edit the personalised text, run `python run_kits.py lowpoly-wolf`, proof and send the "
    "changed shield-front SVG | Andrew | Remove it with the shared order form: it writes the text fields, runs "
    "the generator and emails the changed SVG + proof PNG to the fabricator; Andrew only answers yes/no |\n"
    "| Pairing the hardware bag with the fabricator's boards | Andrew (only while the fabricator does not stock "
    "the bags) | Remove it: the supplier ships pre-counted bags labelled by SKU, or straight to the customer |\n"
    "| First article / test cut (rib half-lap fit, rib-to-shield tabs, one ear with gussets) | Andrew (once) | Fold it into "
    "the batched test-cut order and re-run the kit with the measured fits |\n\n"
    "No stain or paint by anyone. Optional finish (customer): one wipe of Danish oil or paste wax.")


def _contact(fc, plane, t, outline2d):
    """Where the rib plane meets the panel's inner face, as a 2D segment on the panel (or None)."""
    P_in = np.array([fc.to3d(xy, t) for xy in outline2d.exterior.coords[:-1]])
    dd = [plane.d(p) for p in P_in]
    if max(dd) <= 0 or min(dd) >= 0:
        return None
    # intersect the plane with the panel's 2D outline: plane.d is linear on the panel
    o = fc.to3d((0, 0), t)
    d0 = plane.d(o)
    gu = plane.n @ fc.u
    gv = plane.n @ fc.v
    g = math.hypot(gu, gv)
    if g < 0.25:                          # rib almost parallel to the panel: no real contact
        return None
    # line: d0 + gu*x + gv*y = 0
    dirn = np.array([-gv, gu]) / g
    p0 = np.array([-d0 * gu, -d0 * gv]) / (g * g)
    ln = LineString([tuple(p0 - dirn * 2000), tuple(p0 + dirn * 2000)])
    seg = ln.intersection(outline2d)
    if seg.is_empty:
        return None
    if seg.geom_type != "LineString":
        seg = max(getattr(seg, "geoms", [seg]), key=lambda s: s.length)
    return seg


@product
def lowpoly_wolf():
    V, F, edges, color, mirror, names = build()
    face_mat = {fc.k: {"light": LIGHT, "dark": DARK, "black": NOSE_M}[color[fc.k]] for fc in F}
    tk = {fc.k: MATERIALS[face_mat[fc.k]]["t"] for fc in F}
    faces = [fc.idx for fc in F]

    # ---- panel outlines with per-edge setbacks
    outline = {}
    for fc in F:
        P2 = [fc.to2d(p) for p in fc.P]
        cen = Polygon(P2).centroid.coords[0]
        shp = Polygon(P2)
        for i in range(len(P2)):
            a, b = fc.idx[i], fc.idx[(i + 1) % len(fc.idx)]
            e = edges[(min(a, b), max(a, b))]
            g = 0.3 if e["phi"] is None else setback(e["phi"], tk[fc.k])
            shp = shp.intersection(_half_plane(P2[i], P2[(i + 1) % len(P2)], cen, g))
        shp = shp.buffer(-1.0).buffer(1.0)        # round off needle tips (< 2 mm)
        outline[fc.k] = shp

    # ---- eye windows (gold mirror iris glued behind)
    eye_win, eye_frames, eye_prisms = {}, [], []
    for side, sx in (("R", 1), ("L", -1)):
        want = frozenset(v if HALF[v][0] == 0 else f"{v}_{side}" for v in EYE_FACE)
        fc = next(f for f in F if frozenset(f.names) == want)
        w3 = sum(EYE_AT[i] * V[names.index(v if HALF[v][0] == 0 else f"{v}_{side}")]
                 for i, v in enumerate(EYE_FACE))
        c2 = np.array(fc.to2d(w3))
        # almond axis: horizontal-ish, tilted up toward the outer corner (away from the snout)
        ax3 = np.array([sx * 0.25, 0.75, 0.32]) if sx > 0 else np.array([sx * 0.9, 0.2, 0.32])
        ax3 = ax3 - (ax3 @ fc.n) * fc.n; ax3 /= np.linalg.norm(ax3)
        ax2 = np.array(fc.to2d(fc.O + ax3)) - np.array(fc.to2d(fc.O))
        ang = math.degrees(math.atan2(ax2[1], ax2[0]))
        for Lw in (34, 31, 28, 25, 22, 19):
            win = affinity.translate(affinity.rotate(almond(Lw, Lw * 0.42), ang, origin=(0, 0)), *c2)
            if win.buffer(5.0).within(outline[fc.k]):
                break
        eye_win[fc.k] = win
        X = fc.u * ax2[0] + fc.v * ax2[1]; X /= np.linalg.norm(X)
        Yl = np.cross(fc.Z, X)
        c3 = fc.to3d(c2, tk[fc.k])
        iris2 = almond(Lw + 10, Lw * 0.42 + 9)
        eye_frames.append((c3, X, Yl, fc.Z, Lw, fc, side))
        # 3D slab of the iris (for clearing the ribs)
        ring = [c3 + X * x + Yl * y for x, y in iris2.buffer(1.5).exterior.coords[:-1:4]]
        eye_prisms.append(np.array(ring + [p + fc.Z * 4.0 for p in ring]))

    # ---- skeleton ribs
    planes = [RibPlane("X", n, v) for n, v in X_RIBS.items()] + [RibPlane("F", n, v) for n, v in F_RIBS.items()]
    rib_shape, rib_notes = {}, {}
    t_rib = MATERIALS[RIB_M]["t"]
    for pl in planes:
        sec = rib_section(pl, V, faces)
        cuts = []
        for fc in F:
            ol = outline[fc.k].buffer(1.5, join_style="mitre")
            ring = [fc.to3d(xy, -2.0) for xy in ol.exterior.coords[:-1]]
            P = np.array(ring + [fc.to3d(xy, tk[fc.k]) for xy in ol.exterior.coords[:-1]])
            c = pl.cut_poly(P)
            if c is not None:
                cuts.append(c)
        for P in eye_prisms:
            c = pl.cut_poly(P)
            if c is not None:
                cuts.append(c)
        g = sec.difference(unary_union(cuts)) if cuts else sec
        g = g.buffer(-1.2, join_style="mitre").buffer(1.2, join_style="mitre")
        dropped = [p for p in G.polys(g)]
        g = _largest(g)
        rib_notes[pl.name] = sum(p.area for p in dropped) - (g.area if not g.is_empty else 0)
        rib_shape[pl.name] = g
    # half-lap slots where an X rib crosses an F rib (vertical line a = other.val)
    slots = defaultdict(list)
    laps = []
    xs = [p for p in planes if p.kind == "X"]
    fs = [p for p in planes if p.kind == "F"]
    for xp in xs:
        for fp in fs:
            gx, gf = rib_shape[xp.name], rib_shape[fp.name]
            if gx.is_empty or gf.is_empty:
                continue
            lx = gx.intersection(LineString([(fp.val, -500), (fp.val, 1500)]))
            lf = gf.intersection(LineString([(xp.val, -500), (xp.val, 1500)]))
            ivx = [(min(s.coords[0][1], s.coords[-1][1]), max(s.coords[0][1], s.coords[-1][1]))
                   for s in getattr(lx, "geoms", [lx]) if not s.is_empty and s.length > 0]
            ivf = [(min(s.coords[0][1], s.coords[-1][1]), max(s.coords[0][1], s.coords[-1][1]))
                   for s in getattr(lf, "geoms", [lf]) if not s.is_empty and s.length > 0]
            common = []
            for a0, a1 in ivx:
                for b0, b1 in ivf:
                    lo, hi = max(a0, b0), min(a1, b1)
                    if hi - lo > 1e-3:
                        common.append((lo, hi, (a0, a1), (b0, b1)))
            if not common:
                continue
            if len(common) > 1:
                raise ValueError(f"ribs {xp.name}/{fp.name} cross in {len(common)} places - move a rib")
            lo, hi, (a0, a1), (b0, b1) = common[0]
            if hi - lo < 1:
                raise ValueError(f"ribs {xp.name}/{fp.name} overlap only {hi - lo:.1f} mm - move a rib")
            zm = (lo + hi) / 2
            w = t_rib + SLOT_CLEARANCE
            # X rib: slot open at its TOP, from zm up; F rib: slot open at its BOTTOM, from zm down
            slots[xp.name].append(box(fp.val - w / 2, zm, fp.val + w / 2, a1 + 5))
            slots[fp.name].append(box(xp.val - w / 2, b0 - 5, xp.val + w / 2, zm))
            laps.append((xp.name, fp.name, zm))
    # tabs on the X ribs into the shield (front + mid layers)
    tab_d = MATERIALS[SH_FRONT]["t"] + MATERIALS[SH_BACK]["t"] - 0.4
    shield_slots = []
    rib_tabs = defaultdict(list)
    for xp in xs:
        g = rib_shape[xp.name]
        edge = g.boundary.intersection(LineString([(0, -500), (0, 1500)]).buffer(0.05))
        segs = [s for s in getattr(edge, "geoms", [edge]) if not s.is_empty and s.length > 0]
        if not segs:
            raise ValueError(f"rib {xp.name} does not reach the shield")
        s = max(segs, key=lambda s: s.length)
        z0, z1 = s.bounds[1], s.bounds[3]
        L = z1 - z0
        n_tab = 3 if L > 220 else 2 if L > 90 else 1
        for i in range(n_tab):
            zc = z0 + L * (i + 1) / (n_tab + 1)
            rib_tabs[xp.name].append(box(-tab_d, zc - TAB_W / 2, 0.5, zc + TAB_W / 2))
            shield_slots.append(G.rrect(t_rib + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE, 0.0,
                                        xp.val - (t_rib + SLOT_CLEARANCE) / 2,
                                        zc - (TAB_W + SLOT_CLEARANCE) / 2))
    rib_final = {}
    for pl in planes:
        g = rib_shape[pl.name]
        if pl.name in rib_tabs:
            g = unary_union([g] + rib_tabs[pl.name])
        if slots[pl.name]:
            g = g.difference(unary_union(slots[pl.name]))
            g = _largest(g.buffer(-1.1, join_style="mitre").buffer(1.1, join_style="mitre"))   # no webs < 2.2 mm
        if g.geom_type != "Polygon":
            raise ValueError(f"rib {pl.name} falls apart after slotting")
        rib_final[pl.name] = g

    # ---- rib contacts on each panel (glue lines on the underside) + support check
    support = {}
    contact_marks = defaultdict(list)
    for fc in F:
        ol = outline[fc.k]
        hold = []
        for pl in planes:
            seg = _contact(fc, pl, tk[fc.k], ol)
            if seg is None or seg.length < 8:
                continue
            # keep only the part that really sits on rib material
            pts = [seg.interpolate(i / 40, normalized=True) for i in range(41)]
            ok = []
            for p in pts:
                q = fc.to3d((p.x, p.y), tk[fc.k] + 0.6)
                a, z = pl.to2d(q)
                ok.append(rib_final[pl.name].buffer(0.3).contains(Point(a, z)))
            run, best, cur = [], [], []
            for p, o in zip(pts, ok):
                if o:
                    cur.append(p)
                else:
                    if len(cur) > len(best):
                        best = cur
                    cur = []
            if len(cur) > len(best):
                best = cur
            if len(best) < 3:
                continue
            a, b = best[0], best[-1]
            L = a.distance(b)
            if L < 8:
                continue
            hold.append((pl, LineString([a, b])))
        support[fc.k] = hold
        for pl, s in hold:
            contact_marks[fc.k].append((pl.kind + pl.name, s))
    # ---- hidden edge gussets where the ribs alone do not fix a panel: a small birch triangle
    # standing square to the seam INSIDE the head, its two legs glued along the two panels' inner
    # faces (it sets the fold angle like a corner block). Nothing shows outside.
    holds = {fc.k: len(support[fc.k]) for fc in F}
    gussets = defaultdict(list)          # angle bin -> poses
    gmarks = defaultdict(list)           # face k -> 2D leg lines
    used = set()
    n_gus = 0

    def try_gusset(key):
        nonlocal n_gus
        e = edges[key]
        (fa, _), (fb, _) = e["faces"]
        A, B = F[fa], F[fb]
        p, q = V[key[0]], V[key[1]]
        L = np.linalg.norm(q - p)
        d3 = (q - p) / L
        phib = int(round(e["phi"] / GUS_BIN) * GUS_BIN)
        for gl in (GUS_L, 14.0, 10.0, 8.0):
            if _gus_at(key, e, A, B, p, q, L, d3, phib, gl):
                return True
        return False

    def _gus_at(key, e, A, B, p, q, L, d3, phib, gl):
        nonlocal n_gus
        aA = np.cross(A.n, d3); aA *= np.sign(aA @ (A.c - p)) or 1
        aB = np.cross(B.n, d3); aB *= np.sign(aB @ (B.c - p)) or 1
        for tau in (0.5, 0.42, 0.58, 0.34, 0.66, 0.27, 0.73, 0.2, 0.8):
            Pm = p + d3 * L * tau
            # stay clear of every rib plane and of other gussets
            if any(abs(pl.d(Pm)) < 5 for pl in planes):
                continue
            # both legs must land on the panels (inside the cut outline, away from holes)
            ok = True
            legs = []
            for fc, a3 in ((A, aA), (B, aB)):
                s0 = fc.to2d(Pm + a3 * 4)
                s1 = fc.to2d(Pm + a3 * (gl + 1))
                ln = LineString([s0, s1]).buffer(2.0, cap_style="flat")
                hole = eye_win.get(fc.k)
                if not ln.within(outline[fc.k]) or (hole is not None and ln.intersects(hole.buffer(5))):
                    ok = False
                    break
                legs.append((fc.k, LineString([s0, s1])))
            if not ok:
                continue
            # 2D frame in the plane square to the edge: e1 along A, e2 into the head under A
            e1, e2 = aA, -A.n
            tA, tB = tk[A.k], tk[B.k]
            b2 = np.array([aB @ e1, aB @ e2])
            nb2 = np.array([-(B.n @ e1), -(B.n @ e2)])          # B's inward normal in 2D
            # apex = intersection of y = tA and {p . nb2 = tB}
            # p = (x, tA): x*nb2[0] + tA*nb2[1] = tB
            if abs(nb2[0]) < 1e-6:
                return False
            x = (tB - tA * nb2[1]) / nb2[0]
            apex = np.array([x, tA])
            # the leg along B runs along B's inner line from the apex
            if phib > 15:
                tri = Polygon([tuple(apex), tuple(apex + np.array([gl, 0.0])), tuple(apex + b2 * gl)])
            else:          # flat or valley fold: a bent strap plate reaching 10 mm into the head
                H = 10.0
                tri = Polygon([tuple(apex), tuple(apex + np.array([gl, 0.0])),
                               tuple(apex + np.array([gl, H])), tuple(apex + b2 * gl + nb2 * H),
                               tuple(apex + b2 * gl)])
                if not tri.is_valid:
                    return False
            tri = tri.buffer(-1.2, join_style="round").buffer(1.2, join_style="round")   # webs >= 2.4 mm
            if tri.is_empty or tri.geom_type != "Polygon" or tri.area < 60:
                return False
            tri = Polygon(tri.exterior).simplify(0.05)
            if tri.difference(tri.buffer(-1.25).buffer(1.25)).area > 0.3:      # a web under 2.2 mm
                return False
            Z = np.cross(e1, e2)
            gussets[(phib, gl)].append((_pose(Pm - Z * GUS_T / 2, e1, e2, Z), tri))
            for k2, ln in legs:
                gmarks[k2].append(ln)
            n_gus += 1
            return True
        return False

    edge_by_face = defaultdict(list)
    for key, e in edges.items():
        if e["phi"] is not None and e["phi"] > -85:
            for fk, _ in e["faces"]:
                edge_by_face[fk].append(key)
    for _ in range(3):
        for fc in sorted(F, key=lambda f: holds[f.k]):
            for key in sorted(edge_by_face[fc.k], key=lambda k: -np.linalg.norm(V[k[1]] - V[k[0]])):
                if holds[fc.k] >= 2:
                    break
                if key in used:
                    continue
                if try_gusset(key):
                    used.add(key)
                    for fk, _ in edges[key]["faces"]:
                        holds[fk] += 1
    weak = [fc.id for fc in F if holds[fc.k] < 2]

    # ---- panel parts
    parts = []
    for fc in sorted(F, key=lambda f: f.id):
        shp = outline[fc.k]
        if fc.k in eye_win:
            shp = shp.difference(eye_win[fc.k])
        keep = shp.buffer(-1.5)
        if fc.k in eye_win:
            keep = keep.difference(eye_win[fc.k].buffer(6.0))
        eng = []
        # (cost pass: no rib / gusset marks; the seams and the printed panel map locate every panel)
        engkeep = keep.difference(unary_union(eng).buffer(1.5)) if eng else keep
        room = engkeep if engkeep.geom_type == "Polygon" else _largest(engkeep)
        if not room.is_empty:
            best = polylabel(room, 0.5)
            for cap in (5.0, 4.5, 4.0):
                g = _text_at(fc.id, cap, best.coords[0], (0, 1))
                if g.within(engkeep):
                    eng.append(g)
                    break
        mat = face_mat[fc.k]
        pose = _pose(fc.O, fc.u, fc.v, fc.Z)
        kind = "nose" if color[fc.k] == "black" else ("ear" if all(_base(n) in EAR for n in fc.names)
                                                      else "ruff" if any(_base(n)[0] in "PS" for n in fc.names)
                                                      else "head")
        parts.append(Part(f"P{fc.id}", mat, shp, engrave=unary_union(eng) if eng else None,
                          poses=[pose],
                          note=f"{kind} panel; glued onto rib edge(s) "
                               f"{', '.join(c for c, _ in contact_marks[fc.k]) or '-'}; ID on the inside face"))

    # ---- ribs
    for pl in planes:
        g = rib_final[pl.name]
        if pl.kind == "X":
            X, Y = np.array([0, -1.0, 0]), np.array([0, 0, 1.0])
            Z = np.cross(X, Y)                      # -x
            origin = np.array([pl.val, 0, 0]) - Z * (t_rib / 2)
            # engrave the rib name small near its lower back corner
        else:
            X, Y = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
            Z = np.cross(X, Y)                      # -y
            origin = np.array([0, -pl.val, 0]) - Z * (t_rib / 2)
        lab = None
        try:
            c = polylabel(g.buffer(-2), 0.5)
            lab = _text_at(pl.kind + pl.name, 8.0, c.coords[0], (0, 1))
            if not lab.within(g.buffer(-1.5)):
                lab = None
        except Exception:
            lab = None
        parts.append(Part(f"rib_{pl.kind}{pl.name}", RIB_M, g, engrave=lab, poses=[_pose(origin, X, Y, Z)],
                          note=("hidden skeleton rib square to the shield; tabs drop into the shield slots"
                                if pl.kind == "X" else
                                "hidden skeleton rib parallel to the shield; drops onto the X ribs")))

    # ---- gussets (one part per angle bin)
    for phib, gl in sorted(gussets):
        poses = [p for p, _ in gussets[(phib, gl)]]
        tri = gussets[(phib, gl)][0][1]
        code = f"{phib}" + {GUS_L: "", 14.0: "s", 10.0: "x", 8.0: "xs"}[gl]
        lab = _text_at(code, 3.0, tri.centroid.coords[0], (0, 1))
        parts.append(Part(f"gusset_G{code.replace('-', 'V')}", RIB_M, tri,
                          engrave=lab if lab.within(tri.buffer(-0.5)) else None, poses=poses,
                          note=f"hidden corner gusset, {phib} deg fold, {gl:.0f} mm legs ({len(poses)} needed)"))

    # ---- irises (gold mirror acrylic behind the eye windows)
    Lw = eye_frames[0][4]
    iris = almond(Lw + 10, Lw * 0.42 + 9).difference(G.circle(0, 0, Lw * 0.13, 32))
    parts.append(Part("eye_iris", EYE_M, iris,
                      poses=[_pose(o, X, Y, Z) for o, X, Y, Z, _, _, _ in eye_frames],
                      note="glued to the inside of the eye panel, mirror side out; pupil hole reads black"))

    # ---- shield: 2 glued layers. Back = birch 3 in ONE piece (380 x 551 fits Ponoko's 395 x 795 birch
    # sheet) showing a 5 mm light rim; front = engraved walnut 3.2 in two pieces (Ponoko's 295 x 508
    # walnut limit). The screw-head pocket is cut in the front layer where the head hides it.
    out = shield_outline()
    front = out.buffer(-5.0)
    kh = unary_union([G.circle(0, KEYHOLE_Y, 5.0, 32), G.rrect(5.2, 16.0, 2.6, -2.6, KEYHOLE_Y)])
    kh_cav = G.rrect(12.0, 30.0, 6.0, -6.0, KEYHOLE_Y - 7.0)
    sl = unary_union(shield_slots)
    words = unary_union([
        G.text(TXT[0], "serif_bold", 34.0, 0, 128.0, "center", 1.0),
        G.text(TXT[1], "serif_bold", 15.0, 0, 98.0, "center", 0.8),
        G.line_rect(-92, 105.5, -40, 105.5, 2.0), G.line_rect(40, 105.5, 92, 105.5, 2.0),
        G.text(TXT[2], "serif_bold", 11.5, 0, 74.0, "center", 0.6),
    ])
    tF, tB = MATERIALS[SH_FRONT]["t"], MATERIALS[SH_BACK]["t"]
    zs = SHIELD_SEAM
    fshape = front.difference(sl).difference(kh_cav)
    for tag, lo, hi in (("lower", -1e3, zs), ("upper", zs, 1e3)):
        piece = _largest(fshape.intersection(box(-1e3, lo, 1e3, hi)).buffer(0))
        e = words.intersection(piece)
        parts.append(Part(f"shield_front_{tag}", SH_FRONT, piece, engrave=None if e.is_empty else e,
                          poses=[Pose((0, tF, 0), (90, 0, 0))],
                          note=f"front layer, {tag} piece (seam at z = {zs:.0f} mm, backed by the one-piece birch "
                               f"layer); engraved; rib tabs drop through its slots; screw-head pocket under the head"))
    parts.append(Part("shield_back", SH_BACK, out.difference(kh).difference(sl), poses=[Pose((0, tF + tB, 0), (90, 0, 0))],
                      note="back layer in one piece: light rim, rib-tab slots continue, cut keyhole hanger"))
    yb = tF
    comps = [Component("wall_screw_head", "cyl", (4.4, 2.6), "brushed_alu",
                       [Pose((0, yb + 0.1, KEYHOLE_Y + 9), (-90, 0, 0))])]

    # ---- numbers for the docs
    panels = [p for p in parts if p.name.startswith("P")]
    ribs = [p for p in parts if p.name.startswith("rib_")]
    n_light = sum(1 for p in panels if p.material == LIGHT)
    n_dark = sum(1 for p in panels if p.material == DARK)
    head_top = max(fc.to3d(xy)[2] for fc in F for xy in outline[fc.k].exterior.coords)
    head_low = min(fc.to3d(xy)[2] for fc in F for xy in outline[fc.k].exterior.coords)
    overall_h = max(head_top, SHIELD_H + 6)
    depth = -min(V[:, 1]) + tF + tB
    pieces = sum(p.qty for p in parts)
    global STATS
    STATS = dict(gussets=n_gus, gus_bins=len(gussets), panels=len(panels), light=n_light, dark=n_dark, ribs=len(ribs), weak=weak,
                 laps=laps, rib_dropped=rib_notes, head_h=head_top - head_low, head_low=head_low,
                 overall=(SHIELD_W, depth, overall_h), pieces=pieces,
                 support={fc.id: [c for c, _ in contact_marks[fc.k]] for fc in F},
                 phis=sorted(round(e["phi"], 1) for e in edges.values() if e["phi"] is not None))
    return Product(
        SLUG, "Low-Poly Wolf Head Trophy", PRICE, "award",
        f"Wall-mounted low-poly wolf head, {head_top - head_low:.0f} mm ({(head_top - head_low) / 25.4:.1f} in) "
        f"tall, with a long muzzle, tall ears and a swept spiky ruff, built from {len(panels)} faceted 3 mm "
        f"birch / walnut panels (black acrylic nose, gold mirror eyes) glued onto a hidden birch rib skeleton, "
        f"so no joints show. Mounted on a 2-layer walnut/birch shield {SHIELD_W:.0f} x {SHIELD_H:.0f} mm "
        f"engraved \"WOLVES 2026 STATE CHAMPIONS\". Overall {SHIELD_W:.0f} W x {overall_h:.0f} H x "
        f"{depth:.0f} mm deep; {pieces} laser pieces.",
        parts, components=comps, priority=1, camera="front_3q", stand="wall",
        sample_text="WOLVES / 2026 / STATE CHAMPIONS",
        personalization="Team name (1 word, up to ~8 letters), year, title line (up to ~18 characters)",
        hardware=[
            "1 x #8 x 1-1/4 in pan-head wood screw + wall anchor, for the laser-cut keyhole (screw head 3 mm proud of the wall)",
            "Wood glue (Titebond II), about 25 ml, and a fine glue applicator / toothpick",
        ],
        assembly=[
            "Lay out the boards. Every panel has its number engraved small on its INSIDE face (R/L = right/left "
            "as you face the wolf); the printed panel map shows where each one goes. The outside of every "
            "panel stays clean. Ribs are marked XA, XC (square to the shield) and F1-F4 (parallel to it); the "
            "small triangles and straps are corner gussets, marked with their fold angle.",
            "Glue the shield: lay the one-piece birch back face down, glue the two engraved walnut front "
            "pieces on it (5 mm light rim all round; push the seam tight and line up the rib slots). Keep glue "
            "out of the slots and the keyhole pocket. Weight flat for 1 hour.",
            "Build the skeleton dry: stand ribs XA and XC on the table (slots up), lower F1-F4 onto them (slots "
            "down) so they lock in a grid, check the fit, then put a drop of glue in each half-lap.",
            "Push the skeleton's tabs into the shield slots (a drop of glue in each) and let it set for 30 "
            "minutes with the shield flat on the table.",
            "Glue the two gold irises (mirror side toward the window) behind the eye windows of panels 08R/08L.",
            "Panels, nose first: run a thin bead of glue along every rib edge the panel touches and press it "
            "on, keeping an even dark seam (about 1 mm) to its neighbours; hold 30 seconds. Where the map shows "
            "a gusset, glue it into the inside corner of that seam (it sits square to the seam, legs flat on "
            "both panels) as you close the second panel. Order: nose, muzzle and mouth, brow and eyes, "
            "forehead, cheeks, ears (front first), then the ruff spikes, whose tips touch the shield.",
            "Let it cure 2 hours with the shield lying flat, then hang it: drive the #8 screw into a stud or "
            "anchor, leaving the head 3 mm proud, and slide the keyhole down over it.",
        ],
        process_notes=PROCESS_NOTES + FULFILMENT_TOUCH,
    )


PRICE = 669
PROCESS_NOTES = (
    "REBUILD 2026-10-28 (audit #10, 2/5): the round geodesic ball + cube snout and its 124 visible edge "
    "clips are gone. New hand-built 57-face mesh (target was ~45; 4 faces went to a third ruff spike and 4 "
    "to the ear/brow so the silhouette reads as a wolf): long tapering muzzle, black nose block, closed "
    "mouth line, flat brow, tall ears, swept spiky ruff whose tips sit on the shield. Vertices were read off "
    "traced Codex silhouettes (art/lowpoly-wolf/side_profile.png and front_view.png). "
    "HIDDEN JOINTS: every panel is glued onto the edges of a 6-rib birch egg-crate skeleton (exact head "
    "cross-sections inset by the panel thickness, half-lapped, tabbed into the shield) and, where the ribs "
    "give a panel less than two supports, onto small birch corner gussets under the seam. Nothing shows "
    "outside. 3 panels (02R, 05L, nose 01) have one support plus their glued neighbours. "
    "VENDOR SPLIT: one Ponoko order: walnut 3.2 (dark panels, shield front; Pololu has no walnut), birch 3 "
    "(light panels, hidden ribs and gussets, one-piece shield back; Ponoko stocks birch up to 395 x 795, so no "
    "second vendor), black gloss acrylic 3 (nose) and gold mirror acrylic 3 (eyes): 2 acrylic colours. "
    "Every walnut part is inside Ponoko's 295 x 508 mm limit (shield front split at z = 262). "
    "PRICE: the old $289 was below cost. costing.py (batch 10; walnut $8/sq ft and $0.15/in cutting are "
    "estimates, Ponoko assumed equal to Pololu) gave the old 205-piece kit $440 unit cost (-52% at $289). "
    "Cost pass before any price change: clips removed, ribs cut from 8 to 6, panel engraving reduced to a "
    "small ID (no glue-line marks), shield from 3 layers / 6 pieces to 2 layers / 3 pieces with a hidden "
    "birch back. That gives $331 unit cost: still -11% at $289, so the price is now $669 for 50%. Cutting "
    "length of the ~57 panels (~$107) is the floor; get a real Ponoko quote before listing. Andrew's call: "
    "sell at $669, or accept a lower margin. "
    "NEEDS A TEST CUT: rib half-lap fit, rib tabs in the shield slots, one ear with its gussets.")

STATS = {}
