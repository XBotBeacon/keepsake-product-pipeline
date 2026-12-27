"""Civic guardrail through the real order pipeline (personalize.process_order) for key-to-city-sculpture.
Writes only into a temp folder that it deletes. Expected: the sample is OK, every place-name case NEEDS_REVIEW,
nothing is ever rejected outright (there is no REJECT status in the pipeline)."""
import shutil
import tempfile

import personalize as P

SLUG = "key-to-city-sculpture"
CASES = [   # (case, fields, expected status, text the reasons must contain)
    ("sample", dict(name="Elena Ramirez", line="Key to the City \u00b7 2026"), "OK", ""),
    ("bare line", dict(name="Marcus Bell", line="Key to the City"), "OK", ""),
    ("empty line = default", dict(name="Marcus Bell", line=""), "OK", ""),
    ("City of Erie (name)", dict(name="City of Erie", line=""), "NEEDS_REVIEW", "no_place_names"),
    ("Key to the City of Ada", dict(name="Elena Ramirez", line="Key to the City of Ada"), "NEEDS_REVIEW",
     "no_place_names"),
    ("Key to the City \u00b7 Ada", dict(name="Elena Ramirez", line="Key to the City \u00b7 Ada"), "NEEDS_REVIEW",
     "no_place_names"),
    # the coordinator's long strings: too wide at the fixed caps, so the fit check sends them to review first
    ("Key to the City of Springfield", dict(name="Elena Ramirez", line="Key to the City of Springfield"),
     "NEEDS_REVIEW", ""),
    ("KEY TO THE CITY \u00b7 SPRINGFIELD", dict(name="Elena Ramirez", line="KEY TO THE CITY \u00b7 SPRINGFIELD"),
     "NEEDS_REVIEW", ""),
    ("Springfield, Ohio (line)", dict(name="Elena Ramirez", line="Springfield, Ohio"), "NEEDS_REVIEW",
     "no_place_names"),
    ("Akron Ohio (name)", dict(name="Akron Ohio", line=""), "NEEDS_REVIEW", "no_place_names"),
    ("city field", dict(name="Elena Ramirez", line="", city="Springfield"), "NEEDS_REVIEW", "no_place_names"),
    ("CITY OF SPRINGFIELD (name, also too wide)", dict(name="CITY OF SPRINGFIELD", line=""), "NEEDS_REVIEW", ""),
    ("name wider than the plate", dict(name="Bartholomew Montgomery", line=""), "NEEDS_REVIEW", "does not fit"),
]

if __name__ == "__main__":
    tmp = tempfile.mkdtemp(prefix="kcs_guardrail_")
    ok_all = True
    try:
        for i, (nm, f, exp, why) in enumerate(CASES):
            row = {"order_id": f"G{i}", "kit_slug": SLUG, "name": "", "line": "", "city": ""}
            row.update(f)
            r = P.process_order(row, tmp, "guardrail", set())
            ok = r["status"] == exp and why in r["reasons"]
            ok_all &= ok
            print(f"{'ok ' if ok else 'BAD'} {nm:34} -> {r['status']:12} {r['reasons'][:90]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("GUARDRAIL", "PASS" if ok_all else "FAIL")
