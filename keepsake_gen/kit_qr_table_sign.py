"""B2B kit (round 12, #133): walnut "SCAN TO ORDER" table sign with an engraved QR code.

Concept: 09_Ideabook/concepts/round12/133-qr-table-sign.png (round12/PROMPT.md concept 133):
a small walnut table tent with an engraved "SCAN TO ORDER" and a QR code area, on a café table.

Two laser parts, no glue (the desk-nameplate construction at table-sign size):
  sign   walnut 3.2, 89 x 127 mm face with two tabs; "SCAN TO / ORDER" and the QR code engraved on the top
         (front) face.
  base   walnut 6.4, 80 x 30 mm, two through-slots; the tabs drop through and stand on the table.

QR code (FIX 2026-10-30, audit 133: the old engraving was an unscannable placeholder): a REAL QR code for
URL, made by `segno` (installed only in the rembg venv) and cached as a module matrix in
art/qr-table-sign/qr_<sha1 of URL>.json, which this module loads (the generator runs in the system python,
which has no QR library). To cache a new URL, run once in the venv:
    C:/Users/you/.venvs/rembg/Scripts/python.exe kit_qr_table_sign.py https://your.url/menu
then set URL below (or pass it) and re-run `python run_kits.py qr-table-sign`. A missing cache is an error,
never a silent placeholder. Dark modules are engraved (filled), 2 mm or more each.

World: sign centred on x = 0, front toward -Y, standing on the table (z = 0), mm.
"""
import hashlib
import json
import os
import sys

QR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", "qr-table-sign")


def qr_cache_path(url):
    return os.path.join(QR_DIR, "qr_" + hashlib.sha1(url.encode("utf-8")).hexdigest()[:12] + ".json")


def _make_cache(url):
    """Venv only: segno -> module matrix JSON (no quiet zone; the sign margin gives >= 4 modules)."""
    import segno
    q = segno.make(url, error="m", micro=False)
    mat = [[1 if v else 0 for v in row] for row in q.matrix]
    os.makedirs(QR_DIR, exist_ok=True)
    with open(qr_cache_path(url), "w", encoding="utf-8") as f:
        json.dump({"url": url, "lib": f"segno {segno.__version__}", "error": "M", "version": q.version,
                   "modules": len(mat), "matrix": mat}, f)
    print(f"cached {url}: version {q.version}, {len(mat)} modules -> {qr_cache_path(url)}")


if __name__ == "__main__":
    for _u in (sys.argv[1:] or ["https://example.com/menu"]):
        _make_cache(_u)
    raise SystemExit(0)

from shapely.ops import unary_union  # noqa: E402

import geom as G
import r12_corp as R  # noqa: E402
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "qr-table-sign"
URL = "https://example.com/menu"           # sample destination (the concept gave none); per-order parameter
LINES = ("SCAN TO", "ORDER")
MAT_SIGN, MAT_BASE = "walnut_3", "walnut_6"
ts, tb = T(MAT_SIGN), T(MAT_BASE)

SW, SH = 88.9, 127.0                       # 3.5 x 5 in
TAB_W, TAB_X = 24.0, 20.0
BW, BD = 80.0, 30.0
SLOT_Y = 4.0
CAP = 10.0
QR_SIZE = 54.0                             # version 2-M (25 modules) -> 2.16 mm modules
HW_COST = 0.20                             # ESTIMATE: 4 felt dots


def pack(n):
    """ESTIMATE: single sign in a kit box $4; 10+ ship in a shared carton with a sleeve each, $1.50/sign."""
    return 4.0 if n < 10 else 1.5


TIERS = [(1, 99), (10, 42), (25, 39), (50, 37), (100, 35)]


def sign_shape():
    body = G.rrect(SW, SH, 5.0).union(G.rect(SW, 6.0, 0, 0)).intersection(G.rect(SW, SH, 0, 0))
    body = affine_up(body, tb)
    tabs = [G.rect(TAB_W, tb + 0.5, x - TAB_W / 2, 0.0) for x in (TAB_X, SW - TAB_X)]
    return unary_union([body] + tabs)


def affine_up(g, dy):
    from shapely import affinity
    return affinity.translate(g, 0, dy)


def base_shape():
    sw, sl = ts + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    off = (SW - BW) / 2
    yc = BD / 2 + SLOT_Y
    slots = [G.rect(sl, sw, x - off - sl / 2, yc - sw / 2) for x in (TAB_X, SW - TAB_X)]
    return G.rrect(BW, BD, 2.0).difference(unary_union(slots))


def engrave(url=URL, lines=LINES):
    top = tb + SH - 14.0
    out = []
    for i, ln in enumerate(lines):
        out.append(R.fit_text(ln, R.FONT_HEAD, CAP, SW / 2, top - CAP - i * (CAP + 6.0), SW - 16, 0.6)[0])
    qr_cy = tb + 8.0 + QR_SIZE / 2 + 2.0
    qr, info = qr_geometry(url, SW / 2, qr_cy, QR_SIZE)
    return unary_union(out + [qr]), info


def qr_geometry(url, cx, cy, size):
    """Engraved (dark) modules of the cached segno matrix for `url`, `size` mm square centred at (cx, cy)."""
    path = qr_cache_path(url)
    if not os.path.exists(path):
        raise FileNotFoundError(f"No cached QR for {url}: run kit_qr_table_sign.py {url} in the rembg venv")
    data = json.load(open(path, encoding="utf-8"))
    mat = data["matrix"]
    n = len(mat)
    m = size / n
    x0, y0 = cx - size / 2, cy - size / 2
    cells = [G.rect(m + 0.02, m + 0.02, x0 + c * m, y0 + (n - 1 - r) * m)
             for r, row in enumerate(mat) for c, v in enumerate(row) if v]
    g = unary_union(cells).buffer(0)
    # round trip: sample the geometry at every module centre and compare with the matrix
    from shapely.geometry import Point
    for r, row in enumerate(mat):
        for c, v in enumerate(row):
            hit = g.contains(Point(x0 + (c + 0.5) * m, y0 + (n - 0.5 - r) * m))
            assert hit == bool(v), "QR geometry does not match the matrix"
    return g, dict(placeholder=False, lib=data["lib"], modules=n, module_mm=m, url=url, version=data["version"])


def build(url=URL):
    eng, info = engrave(url)
    sign = Part("sign", MAT_SIGN, sign_shape(), engrave=eng, poses=[upright(-SW / 2, SLOT_Y + ts / 2, 0.0)],
                note=("Walnut 3.2 sign: SCAN TO ORDER and the QR code engraved on the top (front) face. "
                      + f"Real QR for {url} ({info['modules']} modules, {info['module_mm']:.2f} mm, segno, error "
                        "level M): engrave the dark modules solid, no hatching."))
    base = Part("base", MAT_BASE, base_shape(), poses=[flat(-BW / 2, -BD / 2, 0.0)],
                note="Walnut 6.4 base, two through-slots for the sign tabs. No engraving.")
    comps = [Component("felt_dot", "cyl", (3.0, 0.01), "rubber",
                       [Pose((sx * (BW / 2 - 8), sy * (BD / 2 - 6), 0.0)) for sx in (-1, 1) for sy in (-1, 1)])]
    return [sign, base], comps, info


NOTES_TMPL = """B2B kit for cafés and restaurants (one per table, ordered in tens). Prices are guesses (engraved wooden QR table signs ~$15-45 each).

FIX 2026-10-30 (audit 133, fidelity 2): the engraved "QR" used to be a placeholder (three finder squares, dots and the letters QR) that no phone could read. **QR code status: {qr_status}** The matrix is generated by `segno` in the rembg venv and cached as JSON in `art/qr-table-sign/` (the generator's system python has no QR library); the kit asserts that the engraved geometry samples back to exactly that matrix. The URL is a parameter (`URL`, default sample `{url}`; the concept gave no destination). New URL: run `C:/Users/you/.venvs/rembg/Scripts/python.exe kit_qr_table_sign.py <url>` once, then re-run run_kits.

SCAN TEST BEFORE THE FIRST BATCH: engraved walnut is dark on dark, so check the first article reads on 2-3 phones from 30 cm. If it does not, cut the sign in Baltic birch 3 mm at Pololu instead (dark engraving on pale wood, much higher contrast; same price band). No paint fill (no paint or solvent work in this catalogue).

Engraving: "SCAN TO / ORDER" 10 mm caps bold sans; QR 54 mm square, version 2-M (25 modules), 2.16 mm modules (bold rule: 2 mm minimum), with an un-engraved quiet zone of 8+ modules from the sign edges; top (front) face only.

**Vendor split.** Both laser parts are solid walnut (sign 3.2 mm, base 6.4 mm), so the whole kit is cut and engraved at **Ponoko** (Pololu has no walnut). One vendor, one order. The felt dots are drop-shipped by a hardware supplier. If the scan test forces the birch fallback, the sign moves to Pololu and the walnut base stays at Ponoko (two vendors), so try walnut first.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut sign + base, engrave text and QR, pack flat (10+ in one carton) | Fabricator (Ponoko, solid walnut) | Walnut 3.2 + 6.4. No finishing |
| Felt dots | Hardware supplier, drop-shipped to the fabricator | |
| Customer URL -> files | Andrew | Cache the URL once in the rembg venv (`kit_qr_table_sign.py <url>`), set `URL`, re-run `python run_kits.py qr-table-sign`. A web form that takes the URL would remove it |
| Scan test of the first sign | Andrew or the customer | One phone scan before the batch is cut |
| Push the sign into the base | Customer (10 seconds each) | |
"""


@product
def qr_table_sign():
    parts, comps, info = build()
    prod = Product(
        SLUG, "QR Table Sign", TIERS[1][1], "corporate",
        f"QR table sign, {SW:.0f} x {BD:.0f} x {SH + tb:.0f} mm (3.5 x 5 in face): a walnut sign engraved \"SCAN TO "
        f"ORDER\" and a {QR_SIZE:.0f} mm QR code, standing in a slotted walnut base.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["4 x felt dots 6 mm (under the base)"],
        assembly=["Stick a felt dot under each corner of the base.",
                  "Push the sign's two tabs down through the base slots, engraving facing the wider front ledge, "
                  "until the sign sits on the base. No glue needed (a drop in each slot makes it permanent)."],
        sample_text="SCAN TO / ORDER + QR " + URL,
        personalization="URL (the QR destination); the two text lines can change (e.g. SCAN FOR / MENU).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = SH
    qr_status = f"REAL, scannable code for {URL} ({info['lib']}, version {info['version']}-M)." 
    notes, _ = R.cost_notes(prod, TIERS, box=pack, unit="sign", hw_note="(felt dots) ",
                            box_note="packaging $4 (kit box) for 1-9 signs, $1.50 per sign in a shared carton for 10+ "
                                     "(ESTIMATE)")
    prod.process_notes = NOTES_TMPL.format(qr_status=qr_status, url=URL) + "\n" + notes + "\n" + TOUCH
    return prod
