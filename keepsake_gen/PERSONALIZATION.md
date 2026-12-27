# Per-order personalisation: `personalize.py` + `personalization.json`

One shared tool turns paid orders into fabricator-ready folders with no human step. Local files only: nothing is uploaded, e-mailed or sent.

```
python personalize.py --csv orders.csv [--date YYYY-MM-DD] [--out DIR]
python personalize.py --selftest [slug ...]      # no slug = every kit with a personalization.json
python personalize.py --list
```

## Orders CSV

UTF-8, one row per order line. Columns: `order_id`, `kit_slug`, optional `quantity` (1-50, default 1), then **one column per field**, named exactly as the kit's field `name`. A mixed-kit CSV has the union of the columns and each row fills only its own kit's columns; other columns are ignored. An optional `fields_json` cell (a JSON object, field -> value) overrides the per-field columns. A list field (e.g. chess `ratings`) is one cell, items split by spaces, commas or slashes. Example: `07_Manufacturing/orders/_samples/sample_orders.csv`.

## Output

`07_Manufacturing/orders/<date>/`
- `<order_id>/`: only for orders that pass every check. It holds the personalised DXF + SVG (`<order_id>__<slug>__<part>`), any extra artwork (e.g. the oar's UV-print PNG), copies of the kit's unchanged standard part files from `06_Production_Files/<slug>/`, `PACKING_SLIP.md` (per vendor: part, material, quantity, size, process and files, plus hardware and EXTRAS and the checks that ran) and `packing_slip.csv`.
- `NEEDS_REVIEW.csv`: every order that failed or looks risky, with the reason. Nothing is written for these orders. The file covers the whole day: a re-run replaces rows with the same order_id, and an order that now passes drops out.
- `BATCH_SUMMARY_<csv name>.md` / `.csv`: counts per kit and one line per order.

An order is flagged when: kit_slug is unknown or has no personalization.json; order_id is missing or duplicated; a required field is empty; text is too long or too short, has a character outside the field's charset or a glyph missing from its font, or doesn't match its pattern; text doesn't fit its box at `min_text_mm`; it may contain profanity or a trademark (a simple word list in `personalize.py`); the kit's generator raises (e.g. its own layout checks); a required kit check fails; or the written DXF fails the re-read (units, open or duplicate cuts, engraving outside the part, web < 2 mm). Secret fields (the WiFi password) never appear in summaries, slips or NEEDS_REVIEW.

## `05_3D_Models/<slug>/personalization.json` (schema `keepsake-personalization/1`)

```json
{
  "schema": "keepsake-personalization/1",
  "slug": "no-nail-door-plaque",
  "title": "No-Nail Apartment Door Plaque",
  "module": "kit_no_nail_door_plaque",
  "fields": [ { "name": "name", "label": "Resident name(s)", "type": "text", "required": true,
                "max_len": 20, "charset": "name", "transform": "upper",
                "font": "clean_bold", "cap_mm": 16.0, "tracking_mm": 0.0,
                "box": {"part": "band", "x": 9, "y": 7, "w": 186, "h": 16},
                "min_text_mm": 6.0, "example": "RUTH & WALTER" } ],
  "generator": {"type": "builder", "func": "build", "kwargs": {"name": "name", "apt": "apt"},
                "parts": ["band", "plaque"]}
}
```

**Per field**

| Key | Meaning |
|---|---|
| `name`, `label` | CSV column / kwarg key; human label |
| `type` | `text` (default), `list` (`separator` regex, `min_items`, `max_items`; each item checked) or `enum` (`choices`, case-insensitive; not engraved) |
| `required` | must be non-empty. `required_unless: {"field": f, "in": [...]}` drops it (WiFi password when security is nopass) |
| `max_len`, `min_len` | characters (per item for lists) |
| `charset` | `latin_text`, `name`, `upper_alnum`, `digits`, `ascii_printable`, or `chars:<allowed characters>`. Each glyph must also exist in `font` |
| `pattern`, `pattern_hint` | optional full-match regex and the message shown when it fails |
| `transform` | `upper` to upper-case before validating and engraving |
| `template` | engraved text, e.g. `Network: {value}` or `Est. {value}`. Builder and engrave functions receive the filled template; hooks get the raw value |
| `font`, `cap_mm`, `tracking_mm` | `geom.FONTS` key, design cap height, extra spacing per character (mm) |
| `box` | `{part, x, y, w, h}` in mm, in that part's coordinates as the kit module draws it; `part` may be a pattern (`tab_*`) |
| `fit` | `shrink` (default: cap = cap_mm, shrunk to fit w), `fixed_width` (scaled to fill w; must then be <= h tall) or `justify` (height fixed, letters condensed / widened to w; optional `min_stretch` / `max_stretch` on the horizontal scale) |
| `min_text_mm` | smallest cap height allowed after fitting (default 6, the brief's rule) |
| `default`, `example` | `example` feeds `--selftest`. `default` is used only for enum fields: a sample name is never engraved unasked |
| `secret`, `risk_check`, `engraved`, `note` | hide in reports; skip the word screen; enum/non-engraved; free text |

**Generator** (how the files are made, always through the kit's own code)

| `type` | Use |
|---|---|
| `builder` | Calls `module.<func>(**kwargs)`; a kwarg may map to a list of fields (`"lines": ["line1", "line2", "line3"]`). That can be the `@product` function, `build()` or `parts()`, returning a Product, a Part list or a tuple holding one. It keeps the parts whose names match `parts` (fnmatch). Use it when the kit's builder already takes the text as arguments and writes no files |
| `engrave` | For each `parts[]` entry, `Part(part, material, module.<shape_func>(), engrave=module.<engrave_func>(**kwargs))`. Use it when calling the product function would have side effects (coach plaque: signature decal) |
| `hook` | `module.<func>(fields, outdir)` returns `{"parts": [Part], "files": [paths], "checks": {name: bool}, "caps": {field: cap mm}, "info": {...}}`. It may write extra artwork into `outdir` (the order folder); it must never write to the standard folders. `caps` are re-checked against `min_text_mm` |
| `text_in_box` | Generic fallback for a kit with no generator: each engraved field is centred in its box on `parts[]` (`shape_func` or `rect: [w, h, r]`), shrunk to fit |

`hooks.required_checks`: names that the hook's `checks` must report as `true`, or the order is flagged (WiFi: `qr_decode`, `qr_geometry`, `qr_module_mm_ok`). `hooks.geometry_checks`: `[{"name", "func", "part", "min"}]` runs the kit's own measuring function on the generated part's engraving and requires `>= min` (coin plaque: `min_stroke` >= 2 mm), with no module change. `vendors`: per-part or `"*"` override. Otherwise walnut, maple and coloured or mirror acrylic go to Ponoko, and birch, clear or white acrylic and UV print go to Pololu (REBUILD_BRIEF materials table).

Parts not produced by the generator are copied from `06_Production_Files/<slug>/` (as listed in `parts.csv`), so run `run_kits.py <slug>` first.

## Retrofitted kits (2026-12-15)

| Kit | Generator | Fields |
|---|---|---|
| str-host-wifi-sign | hook `personalize` (QR built by qr_pure, decoded back, geometry sampled back) | network_name, password (secret), security |
| no-nail-door-plaque | builder `build` | name, apt (optional) |
| baby-birth-stat-plaque | hook `personalize` (name fitted to 158 mm but capped at 55.5 mm letters, stepped down until it clears the edge / wave with 2 mm webs, never below 6 mm) | name, line1, line2 |
| teacher-layered-apple-name-sign | builder `build` | name, grade |
| first-home-house-ornament | builder `parts` | family, year (`Est. {value}`), address |
| baby-first-christmas-bauble | builder `parts` | name, year |
| chess-rating-ladder | builder `build` | name, ratings (list, 1-6) |
| callsign-desk-sign | builder `build` | callsign, line2 |
| senior-oar-blade | hook `personalize` (board + blade + order UV-print PNG) | name, shaft_text |
| signing-day-commit-board | builder `signing_day_commit_board` | line1, line2 |
| dog-memorial-collar-frame | builder `dog_memorial_collar_frame` | name, years |
| race-medal-bib-pr-hanger | hook `personalize` (name + board, kit overlap checks) | name, line2 |
| coach-homeplate-signature-plaque | engrave `plate` + `title` | line1, line2 |
| first-salute-coin-plaque | builder `build(lines=[...])` + geometry check `min_stroke` >= 2 mm | line1 (max 22), line2 (max 23), line3 (max 25), justified, stretch <= 2.2 |

## Adding a kit

Write the JSON, add a `personalize(fields, outdir)` hook only if no builder takes the text, run `python run_kits.py <slug>`, then `python personalize.py --selftest <slug>`. The self-test checks that the schema is valid, that the example order produces a packing slip and personalised DXF + SVG with every required check passing, and that a too-long value, an emoji and an empty required field are all rejected.
