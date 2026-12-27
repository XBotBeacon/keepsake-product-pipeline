"""Hand-drawn TEST ART for kit_kids_drawing_keepsake.py: a 5-year-old's crayon drawing of her family.

Not a kit module (no @product). It does two jobs:
  1. draws "Lily's" crayon drawing procedurally (stick-figure family holding hands, a smiling sun, a house with a
     smoking chimney, a dog, grass, a heart, birds, "MY FAMILY" in wobbly capitals) with a crayon renderer:
     wobbly hand strokes, back-and-forth scribble fills that overshoot the lines, wax that only catches the
     paper's tooth (grainy, uneven pressure), colours layering by multiply;
  2. fakes the CUSTOMER UPLOAD: a slightly rotated, unevenly lit phone photo of that sheet of paper lying on a
     wooden table. That photo is the input the production pipeline (kids_drawing_pipeline.py) is tested on.

    python kids_drawing_art.py            -> art/kids-drawing-keepsake/lily_paper.png  (the paper, flat, 10 px/mm)
                                             art/kids-drawing-keepsake/lily_phone_photo.jpg (the test upload)
Everything is deterministic (seeded), so the render and the production files stay stable.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art", "kids-drawing-keepsake")
PAPER_MM = (297.0, 210.0)            # A4 landscape
PX = 10.0                            # px per mm of the flat paper image (254 dpi)
PAPER_RGB = (248, 245, 236)

# crayon colours (sRGB) - a 24-box of school crayons
CRAYON = {
    "red": (214, 42, 46), "orange": (240, 122, 30), "yellow": (250, 206, 24), "green": (52, 156, 64),
    "lime": (130, 196, 60), "blue": (38, 92, 196), "sky": (96, 170, 226), "purple": (122, 64, 168),
    "pink": (238, 104, 160), "brown": (128, 72, 38), "tan": (214, 150, 96), "black": (36, 34, 38),
    "grey": (128, 128, 132), "peach": (246, 182, 140),
}


# ------------------------------------------------------------------ noise helpers
def _rng(seed):
    return np.random.default_rng(seed)


def _smooth1d(n, seed, freq=3.0):
    """Smooth 1-D noise in [-1, 1] of length n (sum of a few random sines)."""
    r = _rng(seed)
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    for k in range(1, 5):
        out += r.uniform(0.4, 1.0) / k * np.sin(2 * math.pi * (freq * k * t * r.uniform(0.7, 1.3)) + r.uniform(0, 6.3))
    return out / (np.abs(out).max() + 1e-9)


def resample(pts, step=0.6):
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1e-6:
        return pts
    s = np.linspace(0, L[-1], max(2, int(L[-1] / step) + 1))
    return np.stack([np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])], 1)


def wobble(pts, amp=0.6, seed=0, freq=None, jitter=0.12):
    """A hand-drawn version of a polyline: resampled, pushed sideways by smooth noise (+ a little tremor)."""
    p = resample(pts, 0.6)
    n = len(p)
    if n < 3:
        return p
    d = np.gradient(p, axis=0)
    d /= np.hypot(*d.T)[:, None] + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    L = n * 0.6
    f = freq or max(1.0, L / 40.0)
    off = amp * _smooth1d(n, seed, f) + jitter * _rng(seed + 7).standard_normal(n)
    off = ndimage.gaussian_filter1d(off, 1.5)
    return p + nrm * off[:, None]


def circle_pts(cx, cy, r, a0=0.0, turns=1.08, ry=None, n=90):
    ry = ry or r
    a = np.linspace(a0, a0 + 2 * math.pi * turns, n)
    return np.stack([cx + r * np.cos(a), cy + ry * np.sin(a)], 1)


# ------------------------------------------------------------------ the crayon renderer
class Paper:
    """A sheet of paper (mm, y up) that crayon strokes are rubbed onto."""

    def __init__(self, w_mm=PAPER_MM[0], h_mm=PAPER_MM[1], px=PX, seed=5):
        self.w, self.h, self.px = w_mm, h_mm, px
        W, H = int(w_mm * px), int(h_mm * px)
        self.W, self.H = W, H
        r = _rng(seed)
        fine = ndimage.gaussian_filter(r.random((H, W)), 0.7)
        mid = ndimage.gaussian_filter(r.random((H, W)), 2.2)
        tooth = (fine - fine.mean()) / fine.std() + 0.6 * (mid - mid.mean()) / mid.std()
        self.tooth = (tooth - tooth.min()) / (tooth.max() - tooth.min())          # 0..1 paper grain height
        self.img = np.ones((H, W, 3), np.float32)                                   # wax layer (white = none)
        self.alpha = np.zeros((H, W), np.float32)                                    # how much wax is on the paper
        self.seed = seed
        self.n = 0

    def _xy(self, pts):
        return [(x * self.px, (self.h - y) * self.px) for x, y in pts]

    def stroke(self, pts, colour, width=1.6, pressure=0.7, wob=0.5, seed=None, raw=False):
        """Rub one crayon line along pts (mm). pressure 0..1 = how much of the paper tooth the wax fills."""
        self.n += 1
        seed = self.n * 31 + self.seed if seed is None else seed
        p = np.asarray(pts, float) if raw else wobble(pts, wob * 1.45, seed)
        x0, y0 = p.min(0) - width - 2
        x1, y1 = p.max(0) + width + 2
        c0, c1 = max(0, int(x0 * self.px)), min(self.W, int(math.ceil(x1 * self.px)))
        r0, r1 = max(0, int((self.h - y1) * self.px)), min(self.H, int(math.ceil((self.h - y0) * self.px)))
        if c1 - c0 < 2 or r1 - r0 < 2:
            return
        mk = Image.new("L", (c1 - c0, r1 - r0), 0)
        d = ImageDraw.Draw(mk)
        xy = [(x - c0, y - r0) for x, y in self._xy(p)]
        # crayon width breathes along the stroke (the tip is not round)
        wv = width * (1 + 0.18 * _smooth1d(len(xy), seed + 3, 2.0))
        for i in range(len(xy) - 1):
            w = max(1, int(round(wv[i] * self.px)))
            d.line([xy[i], xy[i + 1]], fill=255, width=w)
            rr = w / 2
            d.ellipse([xy[i + 1][0] - rr, xy[i + 1][1] - rr, xy[i + 1][0] + rr, xy[i + 1][1] + rr], fill=255)
        m = np.asarray(mk, np.float32) / 255.0
        m = ndimage.gaussian_filter(m, 0.8)
        tooth = self.tooth[r0:r1, c0:c1]
        rr_ = _rng(seed)
        pr = pressure + 0.12 * ndimage.gaussian_filter(rr_.standard_normal(m.shape), 18) * 6
        thr = 1.0 - np.clip(pr, 0.15, 0.98)
        wax = np.clip((tooth - thr) / 0.16 + 0.5, 0, 1)
        a = np.clip(m * (0.18 + 0.82 * wax), 0, 1)            # some wax even in the valleys, most on the peaks
        a *= 0.97
        col = np.array(colour, np.float32) / 255.0
        sub = self.img[r0:r1, c0:c1]
        sub *= (1 - a[..., None]) + a[..., None] * col          # wax layers multiply like real crayon
        self.alpha[r0:r1, c0:c1] = 1 - (1 - self.alpha[r0:r1, c0:c1]) * (1 - a)

    def scribble(self, poly_pts, colour, spacing=1.7, angle=35.0, pressure=0.55, width=1.9, over=1.2, seed=0):
        """Back-and-forth colouring-in of a closed shape, overshooting the edge a little like a kid does."""
        from shapely.geometry import LineString, Polygon
        P = Polygon(poly_pts).buffer(0)
        r = _rng(seed + 101)
        a = math.radians(angle + r.uniform(-6, 6))
        ca, sa = math.cos(a), math.sin(a)
        rot = np.array([[ca, -sa], [sa, ca]])
        pts = np.asarray(P.exterior.coords)
        loc = pts @ rot                                             # into the scribble frame (rows along x)
        y0, y1 = loc[:, 1].min(), loc[:, 1].max()
        path, flip = [], False
        y = y0 + spacing * 0.5
        while y < y1:
            xs = []
            ln = LineString([(-1e4, y), (1e4, y)])
            hit = ln.intersection(Polygon(loc).buffer(0))
            for g in getattr(hit, "geoms", [hit]):
                if not g.is_empty:
                    xs += [c[0] for c in g.coords]
            if xs:
                a0 = min(xs) - r.uniform(-0.6, over)
                a1 = max(xs) + r.uniform(-0.6, over)
                seg = [(a0, y), (a1, y + spacing * r.uniform(0.2, 0.6))]
                path += seg[::-1] if flip else seg
                flip = not flip
            y += spacing * r.uniform(0.8, 1.25)
        if len(path) < 2:
            return
        world = np.asarray(path) @ rot.T
        self.stroke(world, colour, width, pressure, wob=0.35, seed=seed + 5)

    def dot(self, x, y, colour, r=1.2, pressure=0.85):
        self.stroke(circle_pts(x, y, r * 0.45, turns=1.6, n=24), colour, r * 1.3, pressure, wob=0.1)

    def rgb(self):
        return (np.clip(self.img, 0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ kid lettering (hand strokes, not a font)
LETTERS = {     # unit box: x 0..w, y 0..1 (baseline 0)
    "M": [[(0, 0), (0.02, 1), (0.36, 0.42), (0.7, 1), (0.72, 0)]],
    "Y": [[(0, 1), (0.34, 0.5)], [(0.7, 1), (0.34, 0.5), (0.36, 0)]],
    "F": [[(0.02, 0), (0, 1), (0.58, 1.02)], [(0.02, 0.54), (0.46, 0.56)]],
    "A": [[(0, 0), (0.34, 1), (0.7, 0)], [(0.14, 0.38), (0.56, 0.4)]],
    "I": [[(0.1, 0), (0.12, 1)]],
    "L": [[(0.02, 1), (0, 0), (0.55, 0.02)]],
    "D": [[(0, 0), (0, 1), (0.3, 0.98), (0.55, 0.8), (0.62, 0.5), (0.55, 0.2), (0.3, 0.02), (0, 0)]],
    "O": [list(map(tuple, circle_pts(0.34, 0.5, 0.34, math.pi / 2, 1.08, 0.5, 40)))],
    "E": [[(0.55, 1), (0, 1), (0, 0), (0.58, 0)], [(0, 0.52), (0.45, 0.52)]],
}
WIDTH = {"M": 0.72, "Y": 0.7, "F": 0.6, "A": 0.7, "I": 0.24, "L": 0.55, "D": 0.62, "O": 0.68, "E": 0.58}


def write(paper, text, x, y, h, colours, width=1.7, tilt=0.0, seed=0, spacing=0.22):
    r = _rng(seed)
    for i, ch in enumerate(text):
        if ch == " ":
            x += h * 0.45
            continue
        hh = h * r.uniform(0.86, 1.14)
        yy = y + r.uniform(-1.2, 1.2)
        rot = math.radians(tilt + r.uniform(-8, 8))
        col = colours[i % len(colours)]
        for st in LETTERS[ch]:
            pts = []
            for u, v in st:
                px, py = u * hh, v * hh
                pts.append((x + px * math.cos(rot) - py * math.sin(rot), yy + px * math.sin(rot) + py * math.cos(rot)))
            paper.stroke(pts, CRAYON[col], width, 0.8, wob=0.35)
        x += (WIDTH[ch] + spacing) * hh


# ------------------------------------------------------------------ the family
def hand(P, x, y, ang, col="black", size=3.2):
    """A kid's hand: a little loop and 4-5 spread fingers."""
    P.stroke(circle_pts(x, y, size * 0.45, turns=1.1, n=20), CRAYON[col], 1.1, 0.8, wob=0.1)
    for k in range(5):
        a = math.radians(ang - 60 + k * 30)
        P.stroke([(x + math.cos(a) * size * 0.4, y + math.sin(a) * size * 0.4),
                  (x + math.cos(a) * size * 1.25, y + math.sin(a) * size * 1.25)], CRAYON[col], 1.0, 0.8, wob=0.05)


def face(P, cx, cy, r, smile="red"):
    P.dot(cx - r * 0.38, cy + r * 0.18, CRAYON["black"], 1.5)
    P.dot(cx + r * 0.38, cy + r * 0.18, CRAYON["black"], 1.5)
    a = np.linspace(math.radians(205), math.radians(335), 16)
    P.stroke(np.stack([cx + r * 0.55 * np.cos(a), cy - r * 0.12 + r * 0.5 * np.sin(a)], 1), CRAYON[smile], 1.2, 0.85,
             wob=0.15)
    for sx in (-1, 1):       # rosy cheeks
        P.stroke(circle_pts(cx + sx * r * 0.62, cy - r * 0.18, r * 0.12, turns=1.6, n=18), CRAYON["pink"], 1.4, 0.5,
                 wob=0.05)


def head(P, cx, cy, r, line="brown", skin="peach"):
    P.scribble(circle_pts(cx, cy, r * 0.95, n=40), CRAYON[skin], spacing=1.6, angle=20, pressure=0.42, width=1.8,
               over=0.4, seed=int(cx * 7))
    P.stroke(circle_pts(cx, cy, r, a0=1.2, turns=1.06, n=60), CRAYON[line], 1.5, 0.8, wob=0.35)
    face(P, cx, cy, r)


def leg(P, top, foot, col="black", shoe="black", toe=1):
    P.stroke([top, foot], CRAYON[col], 1.7, 0.85, wob=0.4)
    fx, fy = foot
    P.scribble([(fx - 1.5 + toe * 0, fy - 1.2), (fx + toe * 6, fy - 1.2), (fx + toe * 6, fy + 2.2), (fx - 1.5, fy + 2.2)],
               CRAYON[shoe], spacing=1.1, angle=80, pressure=0.85, width=1.6, over=0.2, seed=int(fx * 13))


def draw_lily(seed=5):
    P = Paper(seed=seed)
    G = 37.0                                        # where the feet stand (the grass)
    # ---- sun with a face (top left)
    sx, sy, sr = 42.0, 170.0, 17.0
    P.scribble(circle_pts(sx, sy, sr, n=60), CRAYON["yellow"], spacing=1.8, angle=-30, pressure=0.62, width=2.1,
               over=1.8, seed=11)
    P.stroke(circle_pts(sx, sy, sr + 0.5, a0=2.0, turns=1.1, n=80), CRAYON["orange"], 1.9, 0.8, wob=0.6)
    for k in range(11):
        a = math.radians(k * 360 / 11 + 8)
        r0, r1 = sr + 5, sr + 13 + (k % 2) * 4
        P.stroke([(sx + r0 * math.cos(a), sy + r0 * math.sin(a)), (sx + r1 * math.cos(a), sy + r1 * math.sin(a))],
                 CRAYON["orange" if k % 2 else "yellow"], 2.0, 0.8, wob=0.4)
    face(P, sx, sy, sr * 0.8, smile="red")
    # ---- MY FAMILY
    write(P, "MY FAMILY", 88, 184, 14.0, ["red", "blue", "green", "orange", "purple", "red", "blue", "green", "pink"],
          2.0, tilt=-2.0, seed=4)
    # ---- cloud (top right) + birds
    cx, cy = 262.0, 186.0
    cl = []
    for k, (dx, dy, r) in enumerate([(-16, -2, 7), (-6, 4, 9), (7, 4, 8), (17, -1, 6.5)]):
        a = np.linspace(math.radians(170 if k else 230), math.radians(-5 if k < 3 else -60), 20)
        cl += list(zip(cx + dx + r * np.cos(a), cy + dy + r * np.sin(a)))
    cl += [(cx + 22, cy - 6), (cx - 22, cy - 7)]
    P.stroke(cl + [cl[0]], CRAYON["sky"], 1.8, 0.75, wob=0.4)
    for bx, by in [(150, 160), (166, 167)]:
        P.stroke([(bx - 6, by + 1), (bx - 3, by + 3.5), (bx, by), (bx + 3, by + 3.5), (bx + 6, by + 1)], CRAYON["black"],
                 1.3, 0.8, wob=0.2)
    # ---- house (right)
    hx0, hx1, hy0, hy1 = 198.0, 270.0, G, 106.0
    roof = [(hx0 - 11, hy1 - 1), ((hx0 + hx1) / 2, 151.0), (hx1 + 11, hy1 + 1)]
    P.stroke([(255, 128), (255, 145), (265, 145), (265, 119)], CRAYON["grey"], 1.8, 0.8, wob=0.3)   # chimney
    P.scribble([(255.5, 126), (255.5, 144.5), (264.5, 144.5), (264.5, 120)], CRAYON["grey"], 1.5, 70, 0.4, 1.6,
               0.2, seed=91)
    smoke = [(260 + 3.5 * math.sin(t * 1.3) * (1 + t * 0.12), 149 + t * 2.4) for t in np.linspace(0, 8, 60)]
    P.stroke(smoke, CRAYON["grey"], 1.4, 0.6, wob=0.3)
    P.scribble(roof, CRAYON["orange"], spacing=1.7, angle=-50, pressure=0.6, width=2.0, over=2.0, seed=21)
    P.stroke(roof + [roof[0]], CRAYON["brown"], 2.0, 0.85, wob=0.5)
    P.scribble([(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)], CRAYON["yellow"], spacing=2.6, angle=10,
               pressure=0.38, width=2.0, over=1.5, seed=31)
    P.stroke([(hx0 - 1, hy1 + 1.5), (hx0, hy0 - 1), (hx1 + 1.5, hy0), (hx1, hy1 + 2)], CRAYON["red"], 2.0, 0.85,
             wob=0.6)
    P.stroke([(hx0 - 2, hy1), (hx1 + 2, hy1 + 1)], CRAYON["red"], 2.0, 0.85, wob=0.4)
    dx0, dx1, dy1 = 224.0, 243.0, 74.0                                     # door
    P.scribble([(dx0, hy0), (dx1, hy0), (dx1, dy1), (dx0, dy1)], CRAYON["brown"], 1.4, 80, 0.7, 1.8, 0.5, seed=41)
    P.stroke([(dx0, hy0), (dx0 - 0.5, dy1), (dx1, dy1 + 0.5), (dx1, hy0)], CRAYON["brown"], 1.8, 0.9, wob=0.3)
    P.dot(239.0, 55.0, CRAYON["yellow"], 1.8)
    for wx in (204.0, 250.0):                                              # windows with a cross
        w = [(wx, 80), (wx + 15, 80), (wx + 15, 96), (wx, 96)]
        P.scribble(w, CRAYON["sky"], 1.9, 45, 0.5, 1.8, 0.4, seed=int(wx))
        P.stroke(w + [w[0]], CRAYON["blue"], 1.7, 0.85, wob=0.3)
        P.stroke([(wx + 7.5, 80), (wx + 7.5, 96)], CRAYON["blue"], 1.5, 0.85, wob=0.2)
        P.stroke([(wx, 88), (wx + 15, 88)], CRAYON["blue"], 1.5, 0.85, wob=0.2)
    # ---- flowers
    for fx, fh, col in [(282.0, 22.0, "red"), (15.0, 16.0, "purple")]:
        P.stroke([(fx, G - 1), (fx - 1, G + fh)], CRAYON["green"], 1.6, 0.8, wob=0.3)
        P.stroke([(fx, G + 5), (fx + 4, G + 9), (fx + 0.5, G + 7)], CRAYON["green"], 1.5, 0.8, wob=0.2)
        for k in range(5):
            a = math.radians(90 + k * 72)
            P.stroke(circle_pts(fx - 1 + 3.6 * math.cos(a), G + fh + 3.6 * math.sin(a), 2.4, n=20), CRAYON[col], 1.5,
                     0.8, wob=0.1)
        P.dot(fx - 1, G + fh, CRAYON["yellow"], 2.0)
    # ---- heart
    t = np.linspace(0, 2 * math.pi, 60)
    hxy = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1)
    hrt = hxy * 0.5 + (103, 146)
    P.scribble(hrt, CRAYON["red"], 1.5, 60, 0.6, 1.8, 1.0, seed=51)
    P.stroke(np.vstack([hrt, hrt[:4]]), CRAYON["red"], 1.7, 0.85, wob=0.25)

    # ---- DAD (blue shirt, big)
    x = 44.0
    head(P, x, 121, 9.5)
    for k in range(7):                                                   # spiky hair
        a = math.radians(40 + k * 16.5)
        P.stroke([(x + 9 * math.cos(a), 121 + 9 * math.sin(a)), (x + 13 * math.cos(a), 121 + 13 * math.sin(a))],
                 CRAYON["black"], 1.4, 0.85, wob=0.1)
    shirt = [(x - 9, 109), (x + 9, 109.5), (x + 8, 73), (x - 8, 72.5)]
    P.scribble(shirt, CRAYON["blue"], 1.6, 30, 0.62, 1.9, 1.2, seed=61)
    P.stroke(shirt + [shirt[0]], CRAYON["blue"], 1.8, 0.9, wob=0.35)
    P.stroke([(x, 111.5), (x, 109)], CRAYON["black"], 1.6, 0.85, wob=0.05)
    leg(P, (x - 4, 73), (x - 9, G), "brown", "black", -1)
    leg(P, (x + 4, 73), (x + 9, G), "brown", "black", 1)
    P.stroke([(x - 8.5, 105), (x - 18, 95), (x - 24, 86)], CRAYON["blue"], 1.8, 0.85, wob=0.3)
    hand(P, x - 25.5, 84, 225)
    P.stroke([(x + 8.5, 105), (x + 18, 96), (x + 24, 90)], CRAYON["blue"], 1.8, 0.85, wob=0.3)
    # ---- MOM (purple triangle dress, long brown hair)
    x = 86.0
    for sxs in (-1, 1):
        P.scribble([(x + sxs * 4, 128), (x + sxs * 12, 122), (x + sxs * 13.5, 98), (x + sxs * 7, 100)],
                   CRAYON["brown"], 1.2, 85, 0.75, 1.6, 0.6, seed=70 + sxs)
    P.stroke(circle_pts(x, 120.5, 10.5, a0=0.2, turns=0.5, n=30), CRAYON["brown"], 2.4, 0.85, wob=0.3)
    head(P, x, 118, 9.0)
    dress = [(x, 109), (x + 15, 62), (x - 15, 62)]
    P.scribble(dress, CRAYON["purple"], 1.6, -35, 0.62, 1.9, 1.3, seed=81)
    P.stroke(dress + [dress[0]], CRAYON["purple"], 1.9, 0.9, wob=0.4)
    leg(P, (x - 5, 62), (x - 6, G), "black", "red", -1)
    leg(P, (x + 5, 62), (x + 6, G), "black", "red", 1)
    P.stroke([(x - 4, 103), (x - 12, 96), (x - 18.5, 91)], CRAYON["purple"], 1.8, 0.85, wob=0.3)
    hand(P, x - 19.5, 90, 200)
    P.stroke([(x + 4, 103), (x + 12, 95), (x + 18, 88)], CRAYON["purple"], 1.8, 0.85, wob=0.3)
    hand(P, x + 19.5, 87, -20)
    # ---- ME = LILY (pink dress, yellow pigtails with bows)
    x = 121.0
    for sxs in (-1, 1):
        P.scribble([(x + sxs * 6, 99), (x + sxs * 15, 96), (x + sxs * 17, 86), (x + sxs * 9, 89)], CRAYON["yellow"],
                   1.1, 70, 0.8, 1.6, 0.5, seed=90 + sxs)
        P.stroke([(x + sxs * 7, 97), (x + sxs * 14, 95), (x + sxs * 17, 86)], CRAYON["orange"], 1.3, 0.7, wob=0.2)
        bx, by = x + sxs * 8.5, 99.5
        P.stroke([(bx, by), (bx - 3, by + 2.5), (bx - 3, by - 2.5), (bx, by), (bx + 3, by + 2.5), (bx + 3, by - 2.5),
                  (bx, by)], CRAYON["pink"], 1.4, 0.85, wob=0.05)
    P.stroke(circle_pts(x, 96, 8.2, a0=0.25, turns=0.48, n=30), CRAYON["yellow"], 2.6, 0.85, wob=0.25)
    head(P, x, 93.5, 8.0)
    dress = [(x, 85), (x + 13, 53), (x - 13, 53)]
    P.scribble(dress, CRAYON["pink"], 1.5, 40, 0.65, 1.9, 1.2, seed=101)
    P.stroke(dress + [dress[0]], CRAYON["pink"], 1.8, 0.9, wob=0.35)
    for k in range(4):                                                 # dots on the dress
        P.dot(x - 5 + k * 3.5, 60 + (k % 2) * 6, CRAYON["purple"], 1.6)
    leg(P, (x - 4.5, 53), (x - 5.5, G), "black", "purple", -1)
    leg(P, (x + 4.5, 53), (x + 5.5, G), "black", "purple", 1)
    P.stroke([(x - 4, 80), (x - 9, 84), (x - 14, 87)], CRAYON["pink"], 1.7, 0.85, wob=0.2)
    P.stroke([(x + 4, 80), (x + 10, 76), (x + 15, 73)], CRAYON["pink"], 1.7, 0.85, wob=0.2)
    hand(P, x + 16.5, 72, -30, size=2.8)
    # ---- little brother (green shirt)
    x = 150.0
    P.stroke(circle_pts(x, 77, 7.4, a0=0.4, turns=0.42, n=24), CRAYON["brown"], 2.6, 0.85, wob=0.2)
    head(P, x, 74, 7.0)
    shirt = [(x - 6, 66.5), (x + 6, 66.5), (x + 6, 52), (x - 6, 52)]
    P.scribble(shirt, CRAYON["green"], 1.5, 25, 0.62, 1.8, 1.0, seed=111)
    P.stroke(shirt + [shirt[0]], CRAYON["green"], 1.7, 0.9, wob=0.3)
    leg(P, (x - 3, 52), (x - 4.5, G), "blue", "black", -1)
    leg(P, (x + 3, 52), (x + 4.5, G), "blue", "black", 1)
    P.stroke([(x - 6, 64), (x - 10, 69), (x - 13, 71)], CRAYON["green"], 1.6, 0.85, wob=0.15)
    P.stroke([(x + 6, 64), (x + 11, 70), (x + 13, 76)], CRAYON["green"], 1.6, 0.85, wob=0.15)
    hand(P, x + 13.5, 78.5, 70, size=2.6)
    # ---- dog
    dx, dy = 174.0, 50.0
    body = circle_pts(dx, dy, 10, ry=5.5, n=40)
    P.scribble(body, CRAYON["tan"], 1.4, 15, 0.6, 1.8, 0.8, seed=121)
    P.stroke(body, CRAYON["brown"], 1.7, 0.85, wob=0.3)
    P.scribble(circle_pts(dx + 11, dy + 7, 5.2, n=30), CRAYON["tan"], 1.3, 30, 0.6, 1.7, 0.5, seed=131)
    P.stroke(circle_pts(dx + 11, dy + 7, 5.4, n=40), CRAYON["brown"], 1.6, 0.85, wob=0.2)
    P.scribble([(dx + 7, dy + 11), (dx + 5, dy + 4), (dx + 8, dy + 3)], CRAYON["brown"], 1.0, 80, 0.85, 1.4, 0.2,
               seed=141)
    P.dot(dx + 12.5, dy + 8.5, CRAYON["black"], 1.4)
    P.dot(dx + 16.2, dy + 6.4, CRAYON["black"], 2.0)
    P.stroke([(dx + 14, dy + 3.5), (dx + 15, dy + 1)], CRAYON["red"], 1.6, 0.85, wob=0.05)          # tongue
    P.stroke([(dx - 9.5, dy + 2), (dx - 14, dy + 8), (dx - 13, dy + 12)], CRAYON["brown"], 1.7, 0.85, wob=0.2)
    for lx in (-7, -3, 3, 7):
        P.stroke([(dx + lx, dy - 4.5), (dx + lx - 0.5, G + 0.5)], CRAYON["brown"], 1.7, 0.85, wob=0.15)
    # ---- grass along the bottom (last, it overlaps the feet a little)
    P.stroke([(10, G - 2), (288, G - 0.5)], CRAYON["green"], 2.2, 0.85, wob=0.9)
    r = _rng(9)
    pts, x = [], 11.0
    while x < 287:
        pts += [(x, G - 2), (x + 1.6, G + r.uniform(2.5, 6.0))]
        x += r.uniform(3.0, 4.2)
    P.stroke(pts, CRAYON["green"], 1.4, 0.75, wob=0.2)
    P.scribble([(10, G - 2), (288, G - 0.5), (288, G - 9), (10, G - 9)], CRAYON["lime"], 2.4, 5, 0.42, 2.0, 1.0,
               seed=151)
    return P


# ------------------------------------------------------------------ paper + fake phone photo
def paper_image(P):
    """The flat sheet as the paper looks (wax over paper with a faint fibre texture)."""
    r = _rng(2)
    fib = ndimage.gaussian_filter(r.standard_normal((P.H, P.W)), 1.0) * 0.012
    base = np.array(PAPER_RGB, np.float32) / 255.0 * (1 + fib[..., None])
    out = base * P.img
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def phone_photo(paper_im, out_px=(3400, 2550), angle=-2.3, seed=3):
    """The customer's upload: the paper lying on a wooden table, slightly rotated, lit from one side
    (a soft brightness gradient + a corner shadow), with sensor noise. Returns a PIL RGB image."""
    W, H = out_px
    r = _rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = np.sin(xx / 7.0 + 3 * np.sin(yy / 90.0) + ndimage.gaussian_filter(r.standard_normal((H, W)), 6) * 8)
    table = np.array([118, 82, 56], np.float32) / 255.0 * (1 + 0.07 * grain[..., None])
    im = Image.fromarray((np.clip(table, 0, 1) * 255).astype(np.uint8))
    s = 0.92 * min(W / paper_im.width, H / paper_im.height)
    pim = paper_im.resize((int(paper_im.width * s), int(paper_im.height * s)), Image.LANCZOS)
    mask = Image.new("L", pim.size, 255)
    pim = pim.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0))
    mask = mask.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=0)
    ox, oy = (W - pim.width) // 2 + 20, (H - pim.height) // 2 - 10
    sh = Image.new("L", (W, H), 0)                        # the paper's soft shadow on the table
    sh.paste(mask, (ox + 14, oy + 18))
    sh = np.asarray(sh, np.float32) / 255.0
    sh = ndimage.gaussian_filter(sh, 14) * 0.35
    a = np.asarray(im, np.float32) / 255.0 * (1 - sh[..., None])
    im = Image.fromarray((a * 255).astype(np.uint8))
    im.paste(pim, (ox, oy), mask)
    a = np.asarray(im, np.float32) / 255.0
    light = 1.04 - 0.16 * (xx / W) - 0.06 * (yy / H)                          # window on the left
    light -= 0.10 * np.exp(-(((xx - W * 0.95) / (W * 0.18)) ** 2 + ((yy - H * 0.9) / (H * 0.25)) ** 2))  # hand shadow
    a = a * light[..., None] * np.array([1.0, 0.985, 0.95])                  # warm indoor white balance
    a += r.standard_normal(a.shape).astype(np.float32) * 0.012
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    os.makedirs(ART, exist_ok=True)
    P = draw_lily()
    pim = paper_image(P)
    pim.save(os.path.join(ART, "lily_paper.png"), dpi=(PX * 25.4, PX * 25.4))
    phone_photo(pim).save(os.path.join(ART, "lily_phone_photo.jpg"), quality=90)
    print("wrote", os.path.join(ART, "lily_paper.png"), "and lily_phone_photo.jpg")


if __name__ == "__main__":
    main()
