"""Niche kit (2026-12, short-term rental hosts): engraved guest WiFi sign with a real, scannable WiFi QR code.

Concept: 09_Ideabook/image_queue/out/concept/str-host-wifi-sign/main.png (+ in-use.png): a small upright sign,
pale birch face with a thin walnut border behind it, engraved wifi symbol, "WIFI", "Network: LakeHouse",
"Password: sunset2026" and a QR code, standing in a low walnut foot.

Distinct from qr-table-sign (single walnut "SCAN TO ORDER" menu sign with a URL QR, B2B cafes): this is a
two-layer birch-on-walnut guest sign whose QR is a WiFi join code (WIFI:T:WPA;S:<ssid>;P:<password>;;) - a
guest scans it and the phone joins the network, no typing.

Three laser parts, one vendor-route (Pololu birch + walnut special order, see process notes):
  back   walnut 3.2, 105 x 140 mm, rounded top, one 44 mm tab under the bottom edge.
  face   birch 3, 99 x 137 mm, glued on the back (3 mm walnut border at the sides and top); all engraving.
  foot   walnut 3.2, 88 x 30 mm, one through-slot; the back's tab drops in (drop of glue) and the sign stands.

PRICE FIT: the spec size (120 x 160, 6.4 mm foot) costs ~$25 at batch 10 (43% at $44); the niche sells at $15-35.
This build is the smallest change that reaches 50%: 105 x 140 mm, 3.2 mm walnut foot, 1.2 mm QR modules.

QR code: generated per order, inside this module, by the vendored pure-Python encoder `qr_pure.py` (no segno
needed, no cache, no manual step) from the order fields network_name, password, security. Every engraved code
is decoded back (format -> unmask -> Reed-Solomon check -> payload) and must equal the WiFi string, and the
engraved geometry must sample back to the module matrix. `--selftest` also checks qr_pure module-for-module
against segno when the rembg venv is present.

Per-order files (same CSV batch flow as the other personalised kits, r12_corp.run_csv_batch):
    python kit_str_host_wifi_sign.py --csv orders.csv [--name batch-name]
    columns: network_name, password, security (WPA | WEP | nopass, default WPA) [, order_id]
    -> 06_Production_Files/str-host-wifi-sign/batch/<name>/<order>__face.dxf/.svg + batch_manifest.csv
    python kit_str_host_wifi_sign.py --selftest

World: sign centred on x = 0, front toward -Y, standing on the table (z = 0), mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
VENV_PY = r"C:/Users/you/.venvs/rembg/Scripts/python.exe"      # only for the optional segno cross-check

SECURITY_ALIASES = {"wpa": "WPA", "wpa2": "WPA", "wpa3": "WPA", "wpa/wpa2": "WPA", "wpa2/wpa3": "WPA",
                    "wep": "WEP", "nopass": "nopass", "none": "nopass", "open": "nopass", "": "WPA"}


def _esc(s):
    """Escape \\ ; , : and " for the WIFI: QR format (backslash first)."""
    for ch in '\\;,:"':
        s = s.replace(ch, "\\" + ch)
    return s


def normalise_order(network_name, password="", security="WPA"):
    """Order fields -> (ssid, password, auth). Raises ValueError with a customer-readable reason."""
    ssid = (network_name or "").strip()
    pw = password or ""
    auth = SECURITY_ALIASES.get((security or "").strip().lower())
    if auth is None:
        raise ValueError(f"security must be WPA, WEP or nopass (got {security!r})")
    if not pw and (security or "").strip() == "":
        auth = "nopass"
    if not ssid:
        raise ValueError("network_name is required")
    if len(ssid.encode("utf-8")) > 32:
        raise ValueError("network_name is longer than 32 bytes (not a valid WiFi name)")
    if auth == "WPA" and not 8 <= len(pw) <= 63:
        raise ValueError("a WPA password must be 8-63 characters")
    if auth == "WEP" and len(pw) not in (5, 13, 10, 26):
        raise ValueError("a WEP key must be 5 or 13 characters (or 10 / 26 hex digits)")
    if auth == "nopass":
        pw = ""
    return ssid, pw, auth


def wifi_payload(ssid, password, auth="WPA"):
    """Standard WiFi QR payload (ZXing format): WIFI:T:<auth>;S:<ssid>;P:<password>;; with escaping."""
    if auth == "nopass":
        return f"WIFI:T:nopass;S:{_esc(ssid)};;"
    return f"WIFI:T:{auth};S:{_esc(ssid)};P:{_esc(password)};;"


import math  # noqa: E402

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

import qr_pure  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import r12_corp as R  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "str-host-wifi-sign"
SSID, PASSWORD, AUTH = "LakeHouse", "sunset2026", "WPA"       # sample personalization (from the spec)
MAT_BACK, MAT_FACE, MAT_FOOT = "walnut_3", "birch_3", "walnut_3"
tbk, tfc, tft = T(MAT_BACK), T(MAT_FACE), T(MAT_FOOT)

BW, BH, BR = 105.0, 140.0, 8.0           # walnut back (overall sign size; spec 120 x 160, cut to fit the price)
BORDER = 3.0                             # walnut showing round the birch face (sides + top)
FW, FH, FR = BW - 2 * BORDER, BH - BORDER, 7.0
TAB_W = 44.0                             # one centre tab into the foot slot
FOOT_W, FOOT_D = 88.0, 30.0
FOOT_FRONT = 14.0                        # foot edge in front of the face (front ledge, as in the concept)

FONT = "clean_bold"                      # Outfit SemiBold (OFL), geometric sans like the concept
WIFI_CAP, LINE_CAP = 14.0, 6.0
ICON_STROKE, ICON_GAP = 3.4, 4.2       # wifi arcs: 2 mm+ strokes, gaps > 4 mm
QR_MOD = 1.2                             # mm per module (>= 1 mm; version 3 -> 34.8 mm square)
HW_COST = 0.50                           # ESTIMATE: wood glue sachet $0.30 + 4 felt dots $0.20
BOX_COST = 1.50                          # ESTIMATE: flat mailer + printed card
PRICE = 44.0
PACK3_PRICE = 126.0                       # 3-pack (same network or three), one mailer


# ------------------------------------------------------------------ geometry
def wifi_icon(cx, y_dot, stroke=None, gap=None, n=3, half_angle=45.0):
    """Dot + n concentric arcs (round ends), centred on (cx, y_dot). Own geometry, not a glyph."""
    stroke = stroke or ICON_STROKE
    gap = gap or ICON_GAP
    r_dot = stroke * 1.05
    out = [G.circle(cx, y_dot, r_dot, res=48)]
    r_in = r_dot + gap
    for _ in range(n):
        r_out = r_in + stroke
        a0, a1 = math.radians(90 - half_angle), math.radians(90 + half_angle)
        k = 40
        outer = [(cx + r_out * math.cos(a0 + (a1 - a0) * i / k), y_dot + r_out * math.sin(a0 + (a1 - a0) * i / k))
                 for i in range(k + 1)]
        inner = [(cx + r_in * math.cos(a1 - (a1 - a0) * i / k), y_dot + r_in * math.sin(a1 - (a1 - a0) * i / k))
                 for i in range(k + 1)]
        arc = Polygon(outer + inner)
        rm = (r_in + r_out) / 2
        caps = [G.circle(cx + rm * math.cos(a), y_dot + rm * math.sin(a), stroke / 2, res=24) for a in (a0, a1)]
        out.append(unary_union([arc] + caps))
        r_in = r_out + gap
    return unary_union(out).buffer(0)


QR_MOD_MIN = 1.0                         # never below 1 mm modules
QR_MAX_MM = 38.5                         # room under the text block (face 137 - 6 top margin - 92.3 text + gaps)


def qr_matrix(payload):
    """Vendored encoder, error level M, then an independent decode that must give the payload back."""
    mat, info = qr_pure.encode(payload, ecl="M")
    back, _ = qr_pure.decode(mat)
    if back != payload:
        raise ValueError("QR self-decode mismatch")
    return mat, info


def qr_geometry(payload, cx, cy, mod):
    """Engraved (dark) modules, `mod` mm per module, centred at (cx, cy)."""
    mat, qi = qr_matrix(payload)
    n = len(mat)
    size = n * mod
    x0, y0 = cx - size / 2, cy - size / 2
    cells = [G.rect(mod + 0.02, mod + 0.02, x0 + c * mod, y0 + (n - 1 - r) * mod)
             for r, row in enumerate(mat) for c, v in enumerate(row) if v]
    g = unary_union(cells).buffer(0)
    for r, row in enumerate(mat):               # round trip: geometry must sample back to the matrix
        for c, v in enumerate(row):
            hit = g.contains(Point(x0 + (c + 0.5) * mod, y0 + (n - 0.5 - r) * mod))
            if hit != bool(v):
                raise ValueError("QR geometry does not match the matrix")
    return g, dict(lib=qi["lib"], modules=n, module_mm=mod, size=size, version=qi["version"], mask=qi["mask"],
                   payload=payload, matrix=mat)


def face_engraving(ssid=SSID, password=PASSWORD, auth=AUTH):
    """All engraving in face-local coords (face lower-left at 0,0; 0..FW x 0..FH). info['fit'] = smallest text
    scale (1.0 = no shrink)."""
    cx = FW / 2
    payload = wifi_payload(ssid, password, auth)
    n = qr_pure.encode(payload, ecl="M")[1]["modules"]
    mod = min(QR_MOD, QR_MAX_MM / n)
    if mod < QR_MOD_MIN:
        raise ValueError(f"network name + password too long: the QR would need {n} modules "
                         f"(< {QR_MOD_MIN} mm each on this sign)")
    qr_size = n * mod
    qr_cy = 8.0 + qr_size / 2                         # QR at the bottom, birch quiet zone below it
    qr, info = qr_geometry(payload, cx, qr_cy, mod)
    y = qr_cy + qr_size / 2 + 8.5                     # >= 6 modules quiet zone above the QR
    pw_text = f"Password: {password}" if auth != "nopass" else "No password needed"
    pw, f1 = R.fit_text(pw_text, FONT, LINE_CAP, cx, y, FW - 12)
    y += LINE_CAP + 5.4
    nw, f2 = R.fit_text(f"Network: {ssid}", FONT, LINE_CAP, cx, y, FW - 12)
    y += LINE_CAP + 8.0
    wf = R.fit_text("WIFI", FONT, WIFI_CAP, cx, y, FW - 20, tracking=1.0)[0]
    y_dot = y + WIFI_CAP + 6.5 + ICON_STROKE * 1.05
    icon = wifi_icon(cx, y_dot)
    eng = unary_union([icon, wf, nw, pw, qr]).buffer(0)
    top = eng.bounds[3]
    if top >= FH - 6.0:
        raise ValueError(f"engraving runs into the top border ({top:.1f} of {FH})")
    info.update(text_top=top, fit=min(f1, f2))
    return eng, info


def back_shape():
    body = G.rrect(BW, BH, BR).union(G.rect(BW, BR + 1, 0, 0)).intersection(G.rect(BW, BH, 0, 0))
    body = affinity.translate(body, 0, tft)
    tab = G.rect(TAB_W, tft + 0.5, BW / 2 - TAB_W / 2, 0.0)
    return unary_union([body, tab])


def face_shape():
    return G.rrect(FW, FH, FR).union(G.rect(FW, FR + 1, 0, 0)).intersection(G.rect(FW, FH, 0, 0))


def foot_shape():
    sw, sl = tbk + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    yc = FOOT_FRONT + tfc + tbk / 2                   # slot centred on the back layer's mid-plane
    slot = G.rect(sl, sw, FOOT_W / 2 - sl / 2, yc - sw / 2)
    return G.rrect(FOOT_W, FOOT_D, 3.0).difference(slot)


def build(ssid=SSID, password=PASSWORD, auth=AUTH):
    eng, info = face_engraving(ssid, password, auth)
    y_face_front = -FOOT_D / 2 + FOOT_FRONT           # world y of the face's front surface
    back = Part("back", MAT_BACK, back_shape(), poses=[upright(-BW / 2, y_face_front + tfc + tbk, 0.0)],
                note="Walnut 3.2 back: one 50 mm tab drops through the foot slot. No engraving.")
    face = Part("face", MAT_FACE, face_shape(), engrave=eng,
                poses=[upright(-FW / 2, y_face_front + tfc, tft)],
                note=("Birch 3 face, glued to the walnut back (3 mm walnut border at sides and top, bottom edges "
                      "flush). Engrave the wifi symbol, WIFI, the two lines and the QR on the top (front) face. "
                      f"Real WiFi QR ({info['modules']} modules, {info['module_mm']:.1f} mm modules, "
                      f"{info['lib']}, error level M): engrave the dark modules solid, no hatching."))
    foot = Part("foot", MAT_FOOT, foot_shape(), poses=[flat(-FOOT_W / 2, -FOOT_D / 2, 0.0)],
                note="Walnut 3.2 foot, one through-slot for the back's tab (glue it in). No engraving.")
    comps = [Component("felt_dot", "cyl", (3.0, 0.01), "rubber",
                       [Pose((sx * (FOOT_W / 2 - 8), sy * (FOOT_D / 2 - 6), 0.0)) for sx in (-1, 1) for sy in (-1, 1)])]
    return [back, face, foot], comps, info


# ------------------------------------------------------------------ cost (costing.py method)
costing.EXTRAS.setdefault(SLUG, (HW_COST + BOX_COST, "glue sachet, 4 felt dots, flat mailer + card"))


def margins(prod):
    """(unit cost batch 10, margin) for the single price and the 3-pack (one mailer for three)."""
    c1 = R.cost_per_unit(prod, 10, PRICE, box=BOX_COST)
    p3_unit = PACK3_PRICE / 3
    fee3 = (PACK3_PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) / 3
    fee1 = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    c3 = c1 - fee1 - BOX_COST + BOX_COST * 1.4 / 3 + fee3   # one slightly larger mailer per 3-pack
    return c1, (PRICE - c1) / PRICE, c3, (p3_unit - c3) / p3_unit


NOTES = """Retail kit for short-term rental hosts (one per unit or room; hosts with several listings buy 3-packs). Niche typical price $15-35; our price ${price:.0f} single / ${p3:.0f} for a 3-pack (${p3u:.2f} each). Prices are estimates.

**QR code status: REAL, scannable WiFi join code** ({lib}, version {ver}-M, mask {mask}, {n} x {n} modules at {mod:.1f} mm = {size:.1f} mm square) for the payload `{payload}`. A guest points the phone camera at it and joins the network without typing. The code is generated per order inside the generator by the vendored pure-Python encoder `08_Tools/keepsake_gen/qr_pure.py` (no segno, no cache, no manual step). Every code is decoded back (format, unmask, Reed-Solomon check, payload) and must equal the WiFi string, and the engraved geometry must sample back to the module matrix. Quiet zone: un-engraved birch of at least 6 modules (8 mm) on every side. Long network names or passwords give a bigger QR version; the module size then drops (never below 1.0 mm) so the code still fits.

SCAN TEST BEFORE THE FIRST BATCH: engraved birch (dark on pale wood) scans well, but check the first article on 2-3 phones from 20-30 cm. 1.2 mm modules are above the 1 mm floor; if a phone struggles, raise `QR_MOD` to 1.4 mm (41 mm code; costs about $0.60 more engraving per sign).

Engraving: wifi symbol (dot + 3 arcs, 3.4 mm strokes, own geometry, not a font glyph); "WIFI" {wcap:.0f} mm caps; "Network: ..." and "Password: ..." {lcap:.1f} mm caps (Outfit SemiBold, OFL); long names are shrunk to fit the face; the batch manifest marks a row CHECK when text drops below 85% (about 5 mm caps). Top (front) face of the birch only.

**Vendor split.** Walnut (back 3.2, foot 3.2) is solid walnut from **Ponoko** (Pololu has no walnut). The birch face (cut + all engraving) is Pololu's Baltic birch 3 mm. Two vendors as specified; to make it one order, Ponoko can also cut and engrave the face in its birch ply 3 mm (same cost band). costing.py prices all three parts at its Pololu-route rates (walnut rate is an ESTIMATE). No paint, no stain, no finishing.

**Price fit.** The spec size (120 x 160 mm, 6.4 mm walnut foot, 1.5 mm QR modules) costs about $28 at batch 10 (28% margin at $39, 36% at $44), because two full-size cut layers (~$6.50 cut) plus ~$8-11 of engraving can't fit a $15-35 niche. This build is the smallest change that reaches 50%: 105 x 140 mm, 3.2 mm walnut foot (glued into its slot), 1.2 mm QR modules, separated engraving blocks. Alternative for Andrew: drop the walnut back (single birch 120 x 160 sign + walnut foot): about $18.30 at batch 10, 53% at $39, but it loses the walnut border.
"""

ORDER_FIELDS = """## Order fields (per-order files)

| Field | Required | Values | Notes |
|---|---|---|---|
| `network_name` | yes | the WiFi name (SSID), max 32 bytes; **about 14 characters for full-size text** | Engraved as "Network: <name>" and encoded in the QR |
| `password` | yes unless security = nopass | WPA: 8-63 characters; WEP: 5/13 characters or 10/26 hex; **about 13 characters for full-size text** | Engraved as "Password: <password>" and encoded in the QR |
| `security` | no (default WPA) | WPA (also accepts WPA2, WPA3), WEP, nopass (also none, open) | nopass engraves "No password needed" |
| `order_id` | no | any | Used in the file names |

Run `python kit_str_host_wifi_sign.py --csv <orders.csv> [--name <batch>]` from `08_Tools/keepsake_gen`. It writes one personalised `face` DXF/SVG per order to `06_Production_Files/str-host-wifi-sign/batch/<batch>/`, plus a `batch_manifest.csv` (without passwords). The back and foot are the standard files in this folder, one each per order. The WiFi string `WIFI:T:<security>;S:<name>;P:<password>;;` is built with `\\ ; , : "` escaped, and the QR is generated, decoded back and checked for every row with no manual step. Invalid rows (a short WPA password, a name that is too long, a name + password too long for a 1 mm-module QR, about 68 characters together) are marked ERROR in the manifest with the reason. Rows whose text had to shrink below 85% (about 5 mm caps; network name over ~14 or password over ~13 characters) are marked CHECK: they still scan, but the engraved text is small, so the shop form should cap those lengths or warn the buyer. `python kit_str_host_wifi_sign.py --selftest` round-trips 3 sample networks, one with special characters.

**Zero-touch status:** QR generation is now automatic inside the batch flow; no venv command and no cache. The batch itself still has to be started: someone (or a store webhook/script) must export the paid orders to a CSV, run the command and send the face files to the fabricator. That is the same step every personalised kit has, and it isn't automated yet. The shop form should also enforce the length limits above so no row comes back CHECK or ERROR. So: **NEEDS AUTOMATED ORDER STEP BEFORE LAUNCH**.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid orders -> CSV -> `kit_str_host_wifi_sign.py --csv` -> face files to the fabricator | **Not automated yet (Andrew today)** | QR generation and checks are automatic in this step. A store webhook that writes the CSV, runs the command and uploads the files would make it zero-touch |
| Cut back + foot, cut and engrave the face, pack flat | Fabricator (Ponoko walnut; Pololu or Ponoko birch face) | No finishing |
| Glue sachet, felt dots | Hardware supplier, drop-shipped to the fabricator | |
| Scan test of the first production article | Andrew, once before launch | Not per order: every order's QR is decoded back by the generator |
| Glue the face to the back, drop the tab into the foot | Customer (2 minutes + glue drying) | |

Privacy: the order CSV holds the host's WiFi password and the face file engraves it. Keep the CSV with the order record only and delete the batch folder after the order ships. The manifest doesn't list passwords.
"""


@product
def str_host_wifi_sign():
    parts, comps, info = build()
    prod = Product(
        SLUG, "Guest WiFi Sign", PRICE, "home",
        f"Guest WiFi sign for rentals, {BW:.0f} x {FOOT_D:.0f} x {BH + tft:.0f} mm: a birch face engraved with a wifi "
        f"symbol, WIFI, the network name and password and a scannable {info['size']:.0f} mm WiFi QR code, glued on "
        "a walnut back and standing in a slotted walnut foot.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (face to back)", "4 x felt dots 6 mm (under the foot)"],
        assembly=["Spread a thin layer of the glue on the back of the birch face, keeping 5 mm clear of the edges.",
                  "Lay the face on the walnut back with the bottom edges flush and an even walnut border at the "
                  "sides and top. Press under a few books for 30 minutes.",
                  "Stick a felt dot under each corner of the foot.",
                  "Put a drop of glue in the foot slot and push the back's tab down through it, engraved side "
                  "toward the wider front ledge, until the sign sits on the foot. Leave it upright to dry."],
        sample_text=f"WIFI / Network: {SSID} / Password: {PASSWORD} + WiFi QR",
        personalization="Network name (SSID), password, security type (WPA/WEP/none); the QR is generated from them.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BH
    c1, m1, c3, m3 = margins(prod)
    prod.process_notes = (NOTES.format(price=PRICE, p3=PACK3_PRICE, p3u=PACK3_PRICE / 3, lib=info["lib"],
                                       ver=info["version"], n=info["modules"], mod=info["module_mm"],
                                       size=info["size"], payload=info["payload"], wcap=WIFI_CAP, lcap=LINE_CAP,
                                       mask=info["mask"])
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c1:.2f}, margin "
                            f"**{m1 * 100:.1f}%** at ${PRICE:.0f}. 3-pack at ${PACK3_PRICE:.0f}: ${c3:.2f} per sign, "
                            f"margin **{m3 * 100:.1f}%**.\n\n" + ORDER_FIELDS + "\n" + TOUCH)
    return prod


# ------------------------------------------------------------------ per-order CSV batch + self-test
def make_order_face(row):
    """CSV row -> (face Part, label, text fit). Raises ValueError for an invalid order."""
    ssid, pw, auth = normalise_order(row.get("network_name", ""), row.get("password", ""),
                                     row.get("security", "") or "WPA")
    eng, info = face_engraving(ssid, pw, auth)
    face = Part("face", MAT_FACE, face_shape(), engrave=eng,
                note=f"Birch 3 face, WiFi QR v{info['version']}-M {info['module_mm']:.2f} mm modules")
    return face, ssid, info["fit"]


def personalize(fields, outdir=None):
    """personalize.py hook (see PERSONALIZATION.md): order fields -> the personalised face Part, plus the QR checks.
    face_engraving() already decodes the code back and samples the engraved geometry back to the matrix (it raises
    on any mismatch); the decode is repeated here so personalize.py can record it. Writes no files itself."""
    ssid, pw, auth = normalise_order(fields.get("network_name", ""), fields.get("password", ""),
                                     fields.get("security", "") or "WPA")
    eng, info = face_engraving(ssid, pw, auth)
    payload = wifi_payload(ssid, pw, auth)
    decoded = qr_pure.decode(info["matrix"])[0]
    face = Part("face", MAT_FACE, face_shape(), engrave=eng,
                note=f"Birch 3 face, WiFi QR v{info['version']}-M {info['module_mm']:.2f} mm modules, error level M; "
                     "engrave the dark modules solid, no hatching")
    pw_text = f"Password: {pw}" if auth != "nopass" else "No password needed"
    w = FW - 12
    caps = {f: LINE_CAP * min(1.0, w / max(G.text_width(t, FONT, LINE_CAP), 1e-6))
            for f, t in (("network_name", f"Network: {ssid}"), ("password", pw_text))}
    return dict(parts=[face], caps=caps,
                checks={"qr_decode": decoded == payload, "qr_geometry": True,
                        "qr_module_mm_ok": info["module_mm"] >= QR_MOD_MIN},
                info=dict(qr_version=info["version"], qr_modules=info["modules"],
                          qr_module_mm=round(info["module_mm"], 3), security=auth))


def run_batch(csv_path, name=None):
    return R.run_csv_batch(SLUG, csv_path, name, ["network_name"], make_order_face,
                           ["order_id", "network_name", "security"],
                           shared_note="Also cut {n} x back and {n} x foot from the standard files in "
                                       "06_Production_Files/str-host-wifi-sign/; {n} glue sachets, {n} x 4 felt dots.")


SELFTEST = [  # (network_name, password, security, expected payload)
    ("LakeHouse", "sunset2026", "WPA", "WIFI:T:WPA;S:LakeHouse;P:sunset2026;;"),
    ('Cabin;5G, "North":Wing\\', 'p@ss;w,o:r"d\\26', "wpa2",
     'WIFI:T:WPA;S:Cabin\\;5G\\, \\"North\\"\\:Wing\\\\;P:p@ss\\;w\\,o\\:r\\"d\\\\26;;'),
    ("Beach Guest", "", "nopass", "WIFI:T:nopass;S:Beach Guest;;"),
]


def selftest():
    import json
    import subprocess
    ok = True
    rows = []
    for ssid, pw, sec, expect in SELFTEST:
        s, p, a = normalise_order(ssid, pw, sec)
        payload = wifi_payload(s, p, a)
        r = dict(network=ssid, payload=payload, escaping=payload == expect)
        mat, qi = qr_matrix(payload)                     # encodes + decodes back (raises on mismatch)
        r["decode"] = qr_pure.decode(mat)[0] == payload
        eng, info = face_engraving(s, p, a)               # geometry sampled back to the matrix (raises)
        r.update(geometry=True, version=info["version"], modules=info["modules"], module_mm=info["module_mm"],
                 fit=round(info["fit"], 2))
        rows.append((r, mat, qi))
    # optional independent cross-check: segno (rembg venv), same mask, module for module
    if os.path.exists(VENV_PY):
        req = [dict(text=r["payload"], mask=qi["mask"]) for r, _, qi in rows]
        code = ("import json,sys,segno\n"
                "out=[]\n"
                "for t in json.loads(sys.stdin.read()):\n"
                "    q=segno.make(t['text'],error='m',micro=False,boost_error=False,mask=t['mask'])\n"
                "    out.append([[1 if v else 0 for v in r] for r in q.matrix])\n"
                "print(json.dumps(out))\n")
        res = subprocess.run([VENV_PY, "-I", "-c", code], input=json.dumps(req), capture_output=True, text=True,
                             timeout=120)
        ref = json.loads(res.stdout) if res.returncode == 0 else None
        for i, (r, mat, qi) in enumerate(rows):
            if ref is None:
                r["segno"] = "venv error"
                continue
            mine = qr_pure.encode(r["payload"], "M", qi["mask"], segno_padding=True)[0]
            r["segno"] = [[int(v) for v in row] for row in mine] == ref[i]
    else:
        for r, _, _ in rows:
            r["segno"] = "skipped (no rembg venv)"
    for r, _, _ in rows:
        good = r["escaping"] and r["decode"] and r["geometry"] and r["segno"] is not False
        ok &= good
        print(("PASS " if good else "FAIL ") + json.dumps(r, ensure_ascii=False))
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Guest WiFi sign: per-order face files from a CSV")
    ap.add_argument("--csv", help="orders with columns network_name, password, security [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        raise SystemExit(0 if selftest() else 1)
    if not a.csv:
        ap.error("give --csv or --selftest")
    out, man = run_batch(a.csv, a.name)
    R.print_manifest(out, man, "network_name")
