"""One shared per-order personalisation step for every personalised Keepsake kit (2026-12).

    python personalize.py --csv orders.csv [--date YYYY-MM-DD] [--out DIR]
    python personalize.py --selftest [slug ...]          # no slug = every kit that ships a personalization.json
    python personalize.py --list                         # kits with a personalization.json

Orders CSV (UTF-8, one row per order line):
    order_id, kit_slug, [quantity], then ONE COLUMN PER FIELD, named exactly as the kit's personalization.json
    field names (e.g. name, apt, network_name, password, security, line1, line2 ...). A mixed-kit CSV simply has the
    union of the columns; each row fills only its own kit's columns. Optional `fields_json` column: a JSON object
    of field -> value that overrides the per-field columns (handy for list fields or exotic text).
    A list field (e.g. ratings) is one cell, items split by its separator (default: spaces / commas).

For every order:
    1. load 05_3D_Models/<slug>/personalization.json (schema: PERSONALIZATION.md);
    2. validate every field: required, length, allowed characters, glyph present in the field's font, pattern,
       fit in its box at >= min_text_mm (6 mm caps by default), plus a simple profanity / trademark screen;
    3. generate the personalised part files by calling the kit module's own generator (builder function,
       engrave function, or its personalize(fields, outdir) hook; generic text-in-box renderer as a fallback);
       run the kit's required checks (e.g. the WiFi QR decode self-check) and re-check DXF / engraving / webs;
    4. copy the unchanged standard part files from 06_Production_Files/<slug>/ and write PACKING_SLIP.md.
Passing orders land in 07_Manufacturing/orders/<date>/<order_id>/ with zero human steps. Any order that fails
or looks risky is NOT written there: it goes only to 07_Manufacturing/orders/<date>/NEEDS_REVIEW.csv with the reason.
Each run also writes BATCH_SUMMARY_<batch>.md / .csv in the date folder.

Local files only: no upload, no e-mail, no network.
"""
import argparse
import csv
import datetime as dt
import fnmatch
import importlib
import json
import os
import re
import shutil
import sys
import tempfile
import traceback
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
MODELS = os.path.join(ROOT, "05_3D_Models")
PROD = os.path.join(ROOT, "06_Production_Files")
ORDERS = os.path.join(ROOT, "07_Manufacturing", "orders")
SCHEMA = "keepsake-personalization/1"
MIN_TEXT_MM = 6.0

import geom as G  # noqa: E402
import model  # noqa: E402
import r12_corp as R  # noqa: E402
from export import _place, min_web, validate_dxf  # noqa: E402

# ------------------------------------------------------------------ character sets
PUNCT_TEXT = " .,'’&-–!?#/:()+\"@"
PUNCT_NAME = " .'’-&"


def _latin_letter(ch):
    return ch.isalpha() and unicodedata.name(ch, "").startswith("LATIN")


CHARSETS = {
    "latin_text": lambda ch: _latin_letter(ch) or ch.isdigit() and ch.isascii() or ch in PUNCT_TEXT,
    "name": lambda ch: _latin_letter(ch) or ch in PUNCT_NAME,
    "upper_alnum": lambda ch: ch.isascii() and (ch.isupper() or ch.isdigit()),
    "digits": lambda ch: ch.isascii() and ch.isdigit(),
    "ascii_printable": lambda ch: 0x20 <= ord(ch) <= 0x7E,
}


def charset_ok(spec, ch):
    if spec.startswith("chars:"):
        return ch in spec[6:]
    return CHARSETS[spec](ch)


# ------------------------------------------------------------------ risky-text screen (deliberately simple)
PROFANITY_STRONG = ["fuck", "shit", "cunt", "nigg", "faggot", "motherf"]      # substring match, after de-leeting
PROFANITY_WORDS = {"ass", "asshole", "arse", "bitch", "bastard", "dick", "cock", "pussy", "slut", "whore", "fag",
                   "twat", "wank", "wanker", "piss", "damn", "retard", "nazi", "hitler", "kkk", "porn", "sex",
                   "boobs", "tits", "jizz", "dildo", "crap", "hell"}
TRADEMARKS = ["disney", "pixar", "marvel", "star wars", "harry potter", "hogwarts", "pokemon", "pikachu", "nintendo",
              "mario", "lego", "barbie", "hello kitty", "mickey", "minnie", "batman", "superman", "spider-man",
              "spiderman", "nike", "adidas", "under armour", "coca-cola", "coca cola", "pepsi", "starbucks",
              "nfl", "nba", "mlb", "nhl", "ncaa", "fifa", "olympic", "super bowl", "yankees", "lakers", "cowboys",
              "boston marathon", "ironman", "peloton", "harley", "ferrari", "jeep", "ford", "chevy", "john deere",
              "taylor swift", "bluey", "paw patrol", "frozen", "minecraft", "fortnite", "roblox", "wwe", "budweiser",
              "jack daniel", "jameson", "netflix", "instagram", "tiktok", "youtube", "airbnb", "vrbo"]
LEET = str.maketrans("013457@$!", "oieastasi")


def risky_words(text):
    low = text.lower()
    out = []
    squash = re.sub(r"[^a-z]", "", low.translate(LEET))
    for w in PROFANITY_STRONG:
        if w in squash:
            out.append(f"possible profanity '{w}'")
    for w in re.findall(r"[a-z]+", low):
        if w in PROFANITY_WORDS:
            out.append(f"possible profanity '{w}'")
    for tm in TRADEMARKS:
        if re.search(r"(?<![a-z])" + re.escape(tm) + r"(?![a-z])", low):
            out.append(f"possible trademark '{tm}'")
    return sorted(set(out))


# ------------------------------------------------------------------ schema
def spec_path(slug):
    return os.path.join(MODELS, slug, "personalization.json")


def load_spec(slug):
    p = spec_path(slug)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug or ""):
        raise ValueError(f"bad kit_slug {slug!r}")
    if not os.path.exists(p):
        raise ValueError(f"no personalization.json for kit {slug!r}")
    with open(p, encoding="utf-8") as f:
        spec = json.load(f)
    if os.path.exists(os.path.join(HERE, spec.get("module", "") + ".py")):
        kit_module(spec)                 # some kits register their own font key at import (e.g. outfit_black)
    problems = check_spec(spec, slug)
    if problems:
        raise ValueError("personalization.json invalid: " + "; ".join(problems))
    return spec


def check_spec(spec, slug):
    """Structural check of a personalization.json. Returns a list of problems."""
    pr = []
    if spec.get("schema") != SCHEMA:
        pr.append(f"schema must be {SCHEMA!r}")
    if spec.get("slug") != slug:
        pr.append("slug does not match its folder")
    if not os.path.exists(os.path.join(HERE, spec.get("module", "") + ".py")):
        pr.append(f"module {spec.get('module')!r} not found in keepsake_gen")
    names = set()
    for f in spec.get("fields", []):
        n = f.get("name")
        if not n or n in names:
            pr.append(f"field name missing or duplicated: {n!r}")
        names.add(n)
        typ = f.get("type", "text")
        if typ not in ("text", "list", "enum"):
            pr.append(f"{n}: unknown type {typ}")
        if typ == "enum":
            if not f.get("choices"):
                pr.append(f"{n}: enum needs choices")
            continue
        for k in ("label", "max_len", "charset"):
            if k not in f:
                pr.append(f"{n}: missing {k}")
        cs = f.get("charset", "")
        if not (cs in CHARSETS or cs.startswith("chars:")):
            pr.append(f"{n}: unknown charset {cs!r}")
        if f.get("engraved", True):
            for k in ("font", "cap_mm", "box"):
                if k not in f:
                    pr.append(f"{n}: engraved field needs {k}")
            if f.get("font") and f["font"] not in G.FONTS:
                pr.append(f"{n}: font {f['font']!r} not in geom.FONTS")
            b = f.get("box") or {}
            if not all(k in b for k in ("part", "x", "y", "w", "h")) or b.get("w", 0) <= 0 or b.get("h", 0) <= 0:
                pr.append(f"{n}: box needs part, x, y, w > 0, h > 0")
        if "example" not in f and "default" not in f:
            pr.append(f"{n}: give an example or a default")
    gen = spec.get("generator", {})
    if gen.get("type") not in ("builder", "engrave", "hook", "text_in_box"):
        pr.append("generator.type must be builder | engrave | hook | text_in_box")
    for v in (gen.get("kwargs") or {}).values():
        for x in (v if isinstance(v, list) else [v]):
            if x not in names:
                pr.append(f"generator kwarg maps to unknown field {x!r}")
    return pr


# ------------------------------------------------------------------ field validation
def _font_has(font, ch):
    return ord(ch) in G._font(font).getBestCmap()


def justify_scale(text, f):
    """fit = justify: the line keeps its cap height and is condensed / widened to the box width.
    Returns the horizontal scale (1.0 = natural width)."""
    cap, tr, w = float(f["cap_mm"]), float(f.get("tracking_mm", 0.0)), float(f["box"]["w"])
    width = G.text_width(text, f["font"], cap) + tr * max(len(text) - 1, 0)
    return w / width if width > 0 else 1.0


def effective_cap(text, f):
    """Cap height (mm) the text gets in its box: shrink-to-fit (default), fixed-width (scaled to fill w) or
    justify (height fixed, width scaled; see justify_scale)."""
    cap, tr, w = float(f["cap_mm"]), float(f.get("tracking_mm", 0.0)), float(f["box"]["w"])
    if f.get("fit") == "justify":
        return cap
    width = G.text_width(text, f["font"], cap) + tr * max(len(text) - 1, 0)
    if width <= 0:
        return cap
    if f.get("fit", "shrink") == "fixed_width":
        return cap * w / width
    return cap * min(1.0, w / width)


def render_text(f, value):
    return f.get("template", "{value}").replace("{value}", value)


def normalise_fields(spec, row):
    """Raw CSV row -> ({field: value}, [reasons]). Values are NFC-normalised, stripped and transformed."""
    raw = dict(row)
    reasons = []
    if (row.get("fields_json") or "").strip():
        try:
            extra = json.loads(row["fields_json"])
            if not isinstance(extra, dict):
                raise ValueError("not an object")
            raw.update({str(k).lower(): ("" if v is None else v) for k, v in extra.items()})
        except ValueError as e:
            reasons.append(f"fields_json unreadable ({e})")
    out = {}
    for f in spec["fields"]:
        v = raw.get(f["name"], "")
        if isinstance(v, list):
            v = " ".join(str(x) for x in v)
        v = unicodedata.normalize("NFC", str(v)).strip()
        v = re.sub(r"[ \t]+", " ", v) if not f.get("secret") else v
        if f.get("transform") == "upper":
            v = v.upper()
        out[f["name"]] = v
    return out, reasons


def _required(f, vals):
    ru = f.get("required_unless")
    if ru:
        other = (vals.get(ru["field"], "") or "").strip().lower()
        if other in [c.lower() for c in ru["in"]]:
            return False
    return bool(f.get("required", False))


def validate(spec, vals):
    """Returns (typed values for the generator, [reasons]). Empty reasons = valid."""
    reasons, typed = [], {}
    for f in spec["fields"]:
        n, v = f["name"], vals.get(f["name"], "")
        label = f.get("label", n)
        shown = "(hidden)" if f.get("secret") else repr(v)
        typ = f.get("type", "text")
        if not v:
            if _required(f, vals):
                reasons.append(f"{n}: required field '{label}' is empty")
            elif typ == "enum" and "default" in f:       # text defaults are samples: never engrave them unasked
                v = f["default"]
            typed[n] = [] if typ == "list" else v
            if not v:
                continue
        if typ == "enum":
            ch = {c.lower(): c for c in f["choices"]}
            if v.lower() not in ch:
                reasons.append(f"{n}: {shown} is not one of {', '.join(f['choices'])}")
            typed[n] = ch.get(v.lower(), v)
            continue
        items = [v]
        if typ == "list":
            sep = f.get("separator", r"[,\s/]+")
            items = [t for t in re.split(sep, v) if t]
            if len(items) > f.get("max_items", 99):
                reasons.append(f"{n}: {len(items)} items, at most {f['max_items']}")
            if len(items) < f.get("min_items", 0):
                reasons.append(f"{n}: at least {f['min_items']} items")
        for it in items:
            bad = sorted({c for c in it if not charset_ok(f["charset"], c)})
            if bad:
                reasons.append(f"{n}: unsupported character(s) " +
                               ", ".join(f"U+{ord(c):04X}" + ("" if f.get("secret") else f" '{c}'") for c in bad))
                continue
            if len(it) > f["max_len"]:
                reasons.append(f"{n}: too long ({len(it)} characters, max {f['max_len']})")
            if len(it) < f.get("min_len", 0):
                reasons.append(f"{n}: too short ({len(it)} characters, min {f['min_len']})")
            if f.get("pattern") and not re.fullmatch(f["pattern"], it):
                reasons.append(f"{n}: {shown if typ != 'list' else repr(it)} does not match the required format "
                               f"({f.get('pattern_hint', f['pattern'])})")
            if f.get("engraved", True) and it.strip():
                txt = render_text(f, it)
                missing = sorted({c for c in txt if c != " " and not _font_has(f["font"], c)})
                if missing:
                    reasons.append(f"{n}: font {f['font']} has no glyph for " +
                                   ", ".join(f"U+{ord(c):04X}" for c in missing))
                    continue
                cap = effective_cap(txt, f)
                mn = float(f.get("min_text_mm", MIN_TEXT_MM))
                if cap < mn - 1e-6:
                    reasons.append(f"{n}: text does not fit its {f['box']['w']:.0f} mm box at >= {mn:.0f} mm "
                                   f"letters (would be {cap:.1f} mm)")
                if f.get("fit") == "justify":
                    k = justify_scale(txt, f)
                    if k < f.get("min_stretch", 0.0):
                        reasons.append(f"{n}: too long for its line (letters would be condensed to {k:.2f}, "
                                       f"min {f['min_stretch']})")
                    if k > f.get("max_stretch", 99.0):
                        reasons.append(f"{n}: too short for its line (letters would be stretched to {k:.2f}, "
                                       f"max {f['max_stretch']})")
                if f.get("fit") == "fixed_width" and cap > f["box"]["h"] + 1e-6:
                    reasons.append(f"{n}: text too short for its box (letters would be {cap:.0f} mm tall, "
                                   f"max {f['box']['h']:.0f})")
            if f.get("risk_check", True) and not f.get("secret"):
                for r in risky_words(it):
                    reasons.append(f"{n}: risky text, {r}")
        typed[n] = items if typ == "list" else v
    return typed, reasons


# ------------------------------------------------------------------ generation
_MODS = {}


def kit_module(spec):
    m = spec["module"]
    if m not in _MODS:
        _MODS[m] = importlib.import_module(m)
    return _MODS[m]


def _parts_of(result):
    if isinstance(result, model.Product):
        return list(result.parts)
    if isinstance(result, (list, tuple)):
        if result and all(isinstance(p, model.Part) for p in result):
            return list(result)
        for x in result:
            if isinstance(x, (list, tuple)) and x and all(isinstance(p, model.Part) for p in x):
                return list(x)
            if isinstance(x, model.Product):
                return list(x.parts)
    raise TypeError("generator returned no Part list")


def _pick(parts, patterns):
    return [p for p in parts if any(fnmatch.fnmatch(p.name, pat) for pat in patterns)]


def text_in_box(spec, typed, part_spec, mod):
    """Generic renderer for kits without a generator: each engraved field on this part, centred in its box,
    shrunk to fit the box width."""
    from shapely.ops import unary_union
    if "shape_func" in part_spec:
        shape = getattr(mod, part_spec["shape_func"])()
    else:
        w, h, r = (list(part_spec["rect"]) + [0.0])[:3]
        shape = G.rrect(w, h, r) if r else G.rect(w, h)
    geo = []
    for f in spec["fields"]:
        if not f.get("engraved", True) or f["box"]["part"] != part_spec["part"] or not typed.get(f["name"]):
            continue
        b = f["box"]
        txt = render_text(f, typed[f["name"]] if isinstance(typed[f["name"]], str) else " ".join(typed[f["name"]]))
        cap = min(effective_cap(txt, f), float(f["cap_mm"]))
        geo.append(G.text(txt, f["font"], float(f["cap_mm"]), b["x"] + b["w"] / 2, b["y"] + (b["h"] - cap) / 2,
                          "center", float(f.get("tracking_mm", 0.0)), max_w=b["w"]))
    return model.Part(part_spec["part"], part_spec["material"], shape, engrave=unary_union(geo) if geo else None)


def generate(spec, typed, workdir):
    """Calls the kit's own generator. Returns dict(parts=[Part], files=[...], checks={}, caps={}, info={})."""
    mod = kit_module(spec)
    gen = spec["generator"]
    fdef = {f["name"]: f for f in spec["fields"]}

    def arg(name):          # builder / engrave functions get the text as engraved (template applied)
        if isinstance(name, list):          # several fields -> one list argument (e.g. lines=[l1, l2, l3])
            return [arg(x) for x in name]
        v = typed.get(name)
        f = fdef[name]
        return render_text(f, v) if isinstance(v, str) and v and f.get("template") else v
    kw = {k: arg(v) for k, v in (gen.get("kwargs") or {}).items()}
    kw.update(gen.get("fixed_kwargs") or {})
    res = dict(parts=[], files=[], checks={}, caps={}, info={})
    t = gen["type"]
    if t == "hook":
        out = getattr(mod, gen.get("func", "personalize"))(dict(typed), workdir)
        res.update({k: v for k, v in out.items() if v is not None})
    elif t == "builder":
        parts = _parts_of(getattr(mod, gen["func"])(**kw))
        res["parts"] = _pick(parts, gen["parts"])
    elif t == "engrave":
        for ps in gen["parts"]:
            pkw = {k: arg(v) for k, v in (ps.get("kwargs") or {}).items()}
            eng = getattr(mod, ps["engrave_func"])(**pkw)
            if isinstance(eng, tuple):
                eng = eng[0]
            res["parts"].append(model.Part(ps["part"], ps["material"], getattr(mod, ps["shape_func"])(),
                                           engrave=eng, engrave_face=ps.get("engrave_face", "top"),
                                           count=ps.get("qty")))
    elif t == "text_in_box":
        res["parts"] = [text_in_box(spec, typed, ps, mod) for ps in gen["parts"]]
    if not res["parts"]:
        raise ValueError("generator produced no personalised parts")
    # optional geometry checks with the kit's own measuring function, e.g. the 2 mm engraved-stroke test:
    # "geometry_checks": [{"name": "min_stroke_2mm", "func": "min_stroke", "part": "face", "min": 2.0}]
    for gc in spec.get("hooks", {}).get("geometry_checks", []):
        p = next((q for q in res["parts"] if fnmatch.fnmatch(q.name, gc["part"])), None)
        if p is None or p.engrave is None:
            res["checks"][gc["name"]] = f"no engraving on part {gc['part']}"
            continue
        val = float(getattr(mod, gc["func"])(p.engrave))
        res["checks"][gc["name"]] = val >= float(gc["min"])
        res["info"][gc["name"] + "_value"] = round(val, 2)
    return res


VENDOR_NOTE = {"Pololu": "Pololu (Las Vegas): birch ply, clear/white acrylic, engraving, UV print",
               "Ponoko": "Ponoko: solid walnut, coloured / mirror acrylic"}


def vendor_for(spec, part_name, material):
    v = spec.get("vendors") or {}
    if part_name in v:
        return v[part_name]
    if "*" in v:
        return v["*"]
    m = material.lower()
    if m.startswith(("walnut", "maple")) or (m.startswith("acrylic") and not
                                             m.startswith(("acrylic_clear", "acrylic_white"))):
        return "Ponoko"
    return "Pololu"


def _slugpart(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s).strip("-")


def write_order(spec, oid, qty, typed, gen, workdir):
    """Writes the personalised part files and copies the standard ones into workdir; returns (lines, problems)."""
    slug = spec["slug"]
    lines, problems = [], []
    pers = gen["parts"]
    for p in pers:
        base = f"{oid}__{slug}__{p.name}" + ("__engrave-back-MIRRORED" if p.engrave_face == "bottom"
                                             and p.engrave is not None else "")
        R.write_part_files(p, workdir, base, f"{slug} - order {oid} - {p.name} - {model.MATERIALS[p.material]['label']}")
        issues, _ = validate_dxf(os.path.join(workdir, base + ".dxf"), expect_open=bool(p.open_cuts))
        shape, eng, photo, opens, size = _place(p)
        if eng is not None and not eng.within(shape.buffer(0.05)):
            issues.append("engraving extends outside the part")
        if p.cut:
            web = min_web(shape)
            if web < 2.0:
                issues.append(f"thin web ~{web:.1f} mm")
        problems += [f"{p.name}: {i}" for i in issues]
        proc = ("cut" if p.cut else "engrave only (bought blank)") + (" + engrave" if eng is not None else "") + \
               (" + UV print" if photo is not None else "")
        lines.append(dict(part=p.name, material=p.material, label=model.MATERIALS[p.material]["label"],
                          vendor=vendor_for(spec, p.name, p.material), qty=p.qty * qty,
                          size=f"{size[0]:.1f} x {size[1]:.1f}", process=proc, personalised="yes",
                          files=[base + ".dxf", base + ".svg"]))
    for fpath in gen.get("files", []):
        name = os.path.basename(fpath)
        if os.path.dirname(os.path.abspath(fpath)) != os.path.abspath(workdir):
            shutil.copy2(fpath, os.path.join(workdir, name))
        tgt = [ln for ln in lines if ln["part"] in name] or lines[:1]
        tgt[0]["files"].append(name)
    pdir = os.path.join(PROD, slug)
    patterns = spec["generator"].get("parts") or [p.name for p in pers]
    if spec["generator"]["type"] in ("hook", "engrave", "text_in_box"):
        patterns = [p.name for p in pers] + list(spec["generator"].get("replaces", []))
    with open(os.path.join(pdir, "parts.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if any(fnmatch.fnmatch(r["part"], pat) for pat in patterns):
                continue
            files = []
            for ext in (".dxf", ".svg"):
                fn = os.path.splitext(r["file"])[0] + ext
                src = os.path.join(pdir, fn)
                if not os.path.exists(src):
                    problems.append(f"standard file missing: {fn}")
                    continue
                shutil.copy2(src, os.path.join(workdir, fn))
                files.append(fn)
            uv = os.path.join(pdir, "uv_print", f"{r['part']}_600dpi.png")
            if r.get("photo") == "yes" and os.path.exists(uv):
                fn = f"{slug}__{r['part']}__uv_print_600dpi.png"
                shutil.copy2(uv, os.path.join(workdir, fn))
                files.append(fn)
            proc = ("cut" if r["cut"] == "yes" else r["cut"]) + (" + engrave" if float(r["engrave_area_cm2"] or 0) else "") \
                + (" + UV print" if r.get("photo") == "yes" else "")
            lines.append(dict(part=r["part"], material=r["material_key"], label=r["material"],
                              vendor=vendor_for(spec, r["part"], r["material_key"]),
                              qty=int(r["qty_per_product"]) * qty, size=f"{r['width_mm']} x {r['height_mm']}",
                              process=proc, personalised="no (standard file)", files=files))
    return lines, problems


def hardware_and_extras(spec, mod):
    hw = []
    readme = os.path.join(PROD, spec["slug"], "README.md")
    if os.path.exists(readme):
        grab = False
        for ln in open(readme, encoding="utf-8"):
            if ln.startswith("## "):
                grab = ln.strip().lower().startswith("## hardware")
                continue
            if grab and ln.strip().startswith("- "):
                hw.append(ln.strip()[2:])
    import costing
    extras = costing.EXTRAS.get(spec["slug"]) or getattr(mod, "EXTRAS", None)
    return hw, extras


def packing_slip(spec, oid, qty, typed, lines, gen, date, workdir):
    mod = kit_module(spec)
    hw, extras = hardware_and_extras(spec, mod)
    L = [f"# Packing slip - order {oid}", "",
         f"- Kit: **{spec.get('title', spec['slug'])}** (`{spec['slug']}`), quantity **{qty}**",
         f"- Generated: {date} by `08_Tools/keepsake_gen/personalize.py` (all checks passed, no manual step)",
         "- Personalisation: " + "; ".join(
             f"{f.get('label', f['name'])}: " + ("(hidden, see the engraving file)" if f.get("secret") else
                                                 (" ".join(typed[f['name']]) if isinstance(typed.get(f['name']), list)
                                                  else str(typed.get(f['name'], ""))))
             for f in spec["fields"]), ""]
    for vendor in sorted({ln["vendor"] for ln in lines}):
        L += [f"## {vendor}", "", VENDOR_NOTE.get(vendor, ""), "",
              "| Part | Material | Qty | Size (mm) | Process | Personalised | Files |", "|---|---|---|---|---|---|---|"]
        for ln in lines:
            if ln["vendor"] == vendor:
                L.append(f"| {ln['part']} | {ln['label']} (`{ln['material']}`) | {ln['qty']} | {ln['size']} | "
                         f"{ln['process']} | {ln['personalised']} | " + ", ".join(f"`{x}`" for x in ln["files"]) + " |")
        L.append("")
    L += ["## Hardware / EXTRAS (packed with the parts)", ""]
    L += [f"- {h}" + (f"  (x{qty}, one set per kit)" if qty > 1 else "") for h in hw] or ["- (none listed)"]
    if extras:
        L.append(f"- EXTRAS (costing): {extras[1]} (est. ${extras[0]:.2f} per kit)")
    L += ["", "## Checks", ""]
    for k, v in sorted(gen.get("checks", {}).items()):
        L.append(f"- {k}: {'PASS' if v is True else v}")
    for k, v in sorted(gen.get("info", {}).items()):
        L.append(f"- {k}: {v}")
    L += ["- DXF re-read (units mm, closed cuts, no duplicates), engraving inside the part, webs >= 2 mm: PASS",
          "", "Files are at finished size in mm (DXF layers CUT / ENGRAVE / PHOTO_AREA). Vendor applies kerf.", ""]
    with open(os.path.join(workdir, "PACKING_SLIP.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    with open(os.path.join(workdir, "packing_slip.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "kit_slug", "vendor", "part", "material_key", "material", "qty", "size_mm", "process",
                    "personalised", "files"])
        for ln in lines:
            w.writerow([oid, spec["slug"], ln["vendor"], ln["part"], ln["material"], ln["label"], ln["qty"],
                        ln["size"], ln["process"], ln["personalised"], " ".join(ln["files"])])
        for h in hw:
            w.writerow([oid, spec["slug"], "hardware supplier", "HARDWARE", "", h, qty, "", "", "", ""])
        if extras:
            w.writerow([oid, spec["slug"], "hardware supplier", "EXTRAS", "", extras[1], qty, "", "", "", ""])


def required_checks(spec):
    h = spec.get("hooks", {})
    return list(h.get("required_checks", [])) + [g["name"] for g in h.get("geometry_checks", [])]


def _move_dir(src, dst):
    """Rename the finished temp folder into place. Windows (virus scan / OneDrive sync) can hold a fresh file
    for a moment: retry, then fall back to copy + delete."""
    import time
    for i in range(10):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            time.sleep(0.3 * (i + 1))
    shutil.copytree(src, dst)
    shutil.rmtree(src, ignore_errors=True)


def process_order(row, day_dir, date, seen):
    """Returns (status, record). status OK -> files in day_dir/<order_id>/; REVIEW -> nothing written."""
    oid_raw = (row.get("order_id") or "").strip()
    slug = (row.get("kit_slug") or "").strip().lower()
    rec = dict(order_id=oid_raw, kit_slug=slug, status="", reasons="", files=0, vendors="", folder="")
    reasons = []
    oid = _slugpart(oid_raw)
    if not oid:
        reasons.append("order_id missing or unusable")
    elif oid in seen:
        reasons.append("duplicate order_id in this batch")
    seen.add(oid)
    try:
        qty = int((row.get("quantity") or "1").strip() or 1)
        if not 1 <= qty <= 50:
            raise ValueError
    except ValueError:
        qty = 1
        reasons.append("quantity must be a whole number 1-50")
    try:
        spec = load_spec(slug)
    except ValueError as e:
        reasons.append(str(e))
        spec = None
    if spec is not None:
        vals, r2 = normalise_fields(spec, row)
        typed, r3 = validate(spec, vals)
        reasons += r2 + r3
    if reasons:
        rec.update(status="NEEDS_REVIEW", reasons="; ".join(reasons))
        return rec
    work = tempfile.mkdtemp(prefix=f".tmp_{oid}_", dir=day_dir)
    try:
        gen = generate(spec, typed, work)
        for k in required_checks(spec):
            if gen.get("checks", {}).get(k) is not True:
                reasons.append(f"kit check {k} failed")
        for f in spec["fields"]:
            mn = float(f.get("min_text_mm", MIN_TEXT_MM))
            c = gen.get("caps", {}).get(f["name"])
            if c is not None and typed.get(f["name"]) and c < mn - 1e-6:
                reasons.append(f"{f['name']}: generator shrank the text to {c:.1f} mm (< {mn:.0f} mm)")
        if not reasons:
            lines, probs = write_order(spec, oid, qty, typed, gen, work)
            reasons += probs
        if not reasons:
            packing_slip(spec, oid, qty, typed, lines, gen, date, work)
    except Exception as e:  # noqa: BLE001 - any generator failure is a review item, never a crash
        msg = str(e) or e.__class__.__name__
        reasons.append(f"generator failed: {e.__class__.__name__}: {msg}"[:300])
        if os.environ.get("PERSONALIZE_DEBUG"):
            traceback.print_exc()
    if reasons:
        shutil.rmtree(work, ignore_errors=True)
        rec.update(status="NEEDS_REVIEW", reasons="; ".join(reasons))
        return rec
    final = os.path.join(day_dir, oid)
    if os.path.exists(final):
        shutil.rmtree(final)
    _move_dir(work, final)
    rec.update(status="OK", files=len(os.listdir(final)), folder=os.path.relpath(final, ROOT),
               vendors=", ".join(sorted({ln["vendor"] for ln in lines})))
    return rec


def _merge_csv(path, rows, drop_ids, fields):
    old = []
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            old = [r for r in csv.DictReader(f)]
    keep = [r for r in old if r.get("order_id") not in drop_ids]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(keep + rows)


def run_batch(csv_path, date=None, out_root=None):
    date = date or dt.date.today().isoformat()
    day_dir = os.path.join(out_root or ORDERS, date)
    os.makedirs(day_dir, exist_ok=True)
    rows = R.read_csv(csv_path)
    seen, recs = set(), []
    for row in rows:
        rec = process_order(row, day_dir, date, seen)
        recs.append(rec)
        print(f"{rec['status']:12} {rec['order_id']:16} {rec['kit_slug']:34} "
              + (rec["folder"] if rec["status"] == "OK" else rec["reasons"]))
    batch = R.tag(os.path.splitext(os.path.basename(csv_path))[0]) or "batch"
    review = [r for r in recs if r["status"] != "OK"]
    # NEEDS_REVIEW.csv collects the whole day: rows of other batches stay; this batch's order ids are replaced
    # (an order that now passes drops out of it)
    _merge_csv(os.path.join(day_dir, "NEEDS_REVIEW.csv"), [dict(r, batch=batch) for r in review],
               {r["order_id"] for r in recs}, ["order_id", "kit_slug", "batch", "reasons"])
    fields = ["order_id", "kit_slug", "status", "files", "vendors", "folder", "reasons"]
    with open(os.path.join(day_dir, f"BATCH_SUMMARY_{batch}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(recs)
    n_ok = sum(1 for r in recs if r["status"] == "OK")
    by_kit = {}
    for r in recs:
        k = by_kit.setdefault(r["kit_slug"] or "(none)", [0, 0])
        k[0 if r["status"] == "OK" else 1] += 1
    L = [f"# Order batch `{batch}` - {date}", "",
         f"Source: `{os.path.relpath(os.path.abspath(csv_path), ROOT) if os.path.abspath(csv_path).startswith(ROOT) else os.path.basename(csv_path)}`. "
         f"{len(recs)} orders: **{n_ok} ready for the fabricator**, **{len(review)} in NEEDS_REVIEW.csv**.", "",
         "Ready orders need no human step: each folder holds every cut/engrave file (personalised + standard), "
         "PACKING_SLIP.md and packing_slip.csv. Nothing was uploaded or sent.", "",
         "| Kit | Ready | Needs review |", "|---|---|---|"]
    L += [f"| {k} | {v[0]} | {v[1]} |" for k, v in sorted(by_kit.items())]
    L += ["", "| Order | Kit | Status | Files | Vendors | Reason |", "|---|---|---|---|---|---|"]
    L += [f"| {r['order_id']} | {r['kit_slug']} | {r['status']} | {r['files'] or ''} | {r['vendors']} | "
          f"{r['reasons'].replace('|', '/')} |" for r in recs]
    with open(os.path.join(day_dir, f"BATCH_SUMMARY_{batch}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"-> {day_dir}: {n_ok} OK, {len(review)} NEEDS_REVIEW")
    return recs, day_dir


# ------------------------------------------------------------------ self-test
def all_slugs():
    out = []
    for d in sorted(os.listdir(MODELS)):
        if os.path.exists(spec_path(d)):
            out.append(d)
    return out


def _sample_row(spec, **over):
    row = {"order_id": "SELFTEST", "kit_slug": spec["slug"]}
    for f in spec["fields"]:
        row[f["name"]] = str(f.get("example", f.get("default", "")))
    row.update(over)
    return row


def selftest(slugs):
    ok_all = True
    for slug in slugs or all_slugs():
        res = []
        try:
            spec = load_spec(slug)
        except ValueError as e:
            print(f"FAIL {slug}: {e}")
            ok_all = False
            continue
        tmp = tempfile.mkdtemp(prefix="personalize_selftest_")
        try:
            good = process_order(_sample_row(spec), tmp, "selftest", set())
            res.append(("valid example order produces files", good["status"] == "OK", good["reasons"]))
            if good["status"] == "OK":
                d = os.path.join(tmp, "SELFTEST")
                fl = os.listdir(d)
                res.append(("packing slip written", "PACKING_SLIP.md" in fl, ""))
                res.append(("personalised DXF + SVG written",
                            any(x.startswith("SELFTEST__") and x.endswith(".dxf") for x in fl)
                            and any(x.startswith("SELFTEST__") and x.endswith(".svg") for x in fl), ""))
                slip = open(os.path.join(d, "PACKING_SLIP.md"), encoding="utf-8").read()
                for k in required_checks(spec):
                    res.append((f"kit check {k}", f"- {k}: PASS" in slip, ""))
            txt = [f for f in spec["fields"] if f.get("type", "text") == "text" and f.get("engraved", True)]
            if txt:
                f0 = txt[0]
                long = process_order(_sample_row(spec, **{f0["name"]: "W" * (f0["max_len"] + 5)}), tmp, "selftest",
                                     set())
                res.append(("too-long text rejected", long["status"] == "NEEDS_REVIEW", long["reasons"][:80]))
                emo = process_order(_sample_row(spec, **{f0["name"]: "Ab\U0001F600"}), tmp, "selftest", set())
                res.append(("emoji rejected", emo["status"] == "NEEDS_REVIEW", emo["reasons"][:80]))
            req = [f for f in spec["fields"] if f.get("required")]
            if req:
                emp = process_order(_sample_row(spec, **{req[0]["name"]: ""}), tmp, "selftest", set())
                res.append(("empty required field rejected", emp["status"] == "NEEDS_REVIEW", emp["reasons"][:80]))
            bad = [t for t in os.listdir(tmp) if t.startswith(".tmp_")]
            res.append(("no partial order folders left", not bad, ""))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        ok = all(r[1] for r in res)
        ok_all &= ok
        print(("PASS " if ok else "FAIL ") + slug)
        for name, passed, why in res:
            print(f"   {'ok ' if passed else 'BAD'} {name}" + (f"  ({why})" if why and not passed else ""))
    print("SELFTEST", "PASS" if ok_all else "FAIL")
    return ok_all


def main():
    ap = argparse.ArgumentParser(description="Per-order personalisation for Keepsake kits (local files only)")
    ap.add_argument("--csv", help="orders CSV: order_id, kit_slug, [quantity], one column per field [, fields_json]")
    ap.add_argument("--date", help="output date folder YYYY-MM-DD (default today)")
    ap.add_argument("--out", help="orders root (default 07_Manufacturing/orders)")
    ap.add_argument("--selftest", nargs="*", metavar="SLUG", help="self-test the named kits (none = all)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for s in all_slugs():
            print(s)
        return 0
    if a.selftest is not None:
        return 0 if selftest(a.selftest) else 1
    if not a.csv:
        ap.error("give --csv, --selftest or --list")
    if a.date and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
        ap.error("--date must be YYYY-MM-DD")
    run_batch(a.csv, a.date, a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
