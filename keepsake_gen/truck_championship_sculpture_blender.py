"""Grade step for truck-championship-sculpture (run after blender_build.py).

  blender -b --factory-startup --python truck_championship_sculpture_blender.py -- --samples 64

Opens 05_3D_Models/<slug>/<slug>.blend and gives three of the kit's materials their real look:
  * acrylic_smoke_3  -> grey-tinted transparent acrylic ("smoke_tint"; objects re-tagged so studio_render keeps it)
  * acrylic_black_3  -> glossy black acrylic
  * mirror_silver_3  -> polished mirror (named "chrome_mirror", so studio_render.py keeps it)
  * acrylic_orange_satin_3 (iter8, trailer walls/roofs/ends/doors) -> satin orange, matte face out
    (named "satin_orange" and tagged material "satin_orange_acrylic_3", so studio_render.py keeps it; its
    acrylic re-material is glossy for every opaque sheet). The cab stays glossy acrylic_orange_3.
Then renders <slug>_preview.png, saves the .blend and re-exports the web GLB.

Second state (iter8, review_iter7 fix 7): from the same .blend it writes a REAR render state to
05_3D_Models/<slug>-rear/<slug>-rear.blend (never a GLB; studio_render.py renders by slug only, so the existing
-rear folder is reused): NO trailer lift, the rear doors swung open 95 deg about their hinge pins and the letter
pulled out, the whole piece turned -80 deg so the fixed studio camera sits behind trailer 2's doors, about 40 deg
off its axis. Pivots come from <slug>.pivots.json written by the kit.
Edits only this kit's files.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blender_build as BB  # noqa: E402

SLUG = "truck-championship-sculpture"
REAR = SLUG + "-rear"
DOOR_OPEN_DEG = 95.0
HERO_TURN_DEG = float(os.environ.get("TRUCK_HERO_TURN", "15"))   # hero .blend only (the GLB is unturned)
LIFT_MM, LIFT_TURN_DEG = 25.0, 0.0
REAR_TURN_DEG = float(os.environ.get("TRUCK_REAR_TURN", "-80"))         # turns the rear doors and the front side toward the fixed studio camera


def grade(objs):
    # named without "acrylic" (and the objects re-tagged) so studio_render.py keeps the grey tint: its acrylic
    # re-material turns a low-saturation transparent sheet into clear glass, and smoke acrylic is visibly grey
    smoke = BB.plain("smoke_tint", (0.30, 0.30, 0.31), rough=0.04, trans=0.85)
    smoke.diffuse_color = (0.12, 0.12, 0.12, 0.8)
    black = BB.plain("acrylic_black_gloss", (0.012, 0.012, 0.013), rough=0.08, coat=0.6)
    black.diffuse_color = (0.02, 0.02, 0.02, 1)
    chrome = BB.plain("chrome_mirror", (0.93, 0.93, 0.94), rough=0.035, metal=1.0)
    chrome.diffuse_color = (0.85, 0.85, 0.87, 1)
    satin = BB.plain("satin_orange", (0.80, 0.14, 0.004), rough=0.42)
    satin.diffuse_color = (0.80, 0.14, 0.004, 1)
    n = {"smoke": 0, "black": 0, "chrome": 0, "satin": 0}
    for o in objs:
        m = str(o.get("material", ""))
        for slot in o.material_slots:
            if not slot.material:
                continue
            nm = slot.material.name
            if m == "acrylic_smoke_3" and nm.startswith("acrylic_clear"):
                slot.material = smoke
                n["smoke"] += 1
            elif m == "acrylic_black_3" and nm.startswith("black_powdercoat"):
                slot.material = black
                n["black"] += 1
            elif m == "mirror_silver_3" and nm.startswith("brushed_alu"):
                slot.material = chrome
                n["chrome"] += 1
            elif m == "acrylic_orange_satin_3" and not nm.startswith("engrave"):
                slot.material = satin
                n["satin"] += 1
        if m == "acrylic_orange_satin_3":
            o["material"] = "satin_orange_acrylic_3"
        elif m == "acrylic_smoke_3":
            o["material"] = "smoke_tint_acrylic_3"
    return n


def rear_state(root, objs, piv, state="rear"):
    """state "rear": doors open, letter out, camera behind trailer 2's doors.
    state "lift": trailer 1 lifted LIFT_MM off the fifth wheel (kingpin and mirror ring in view), doors shut."""
    MM = BB.MM
    mw = root.matrix_world.copy()

    def world(p):
        return mw @ Vector((p[0] * MM, p[1] * MM, 0.0))
    lift = Matrix.Translation((0, 0, LIFT_MM * MM))
    moved = {"lift": 0, "doors": 0, "card": 0}
    for o in objs:
        nm = o.name
        if state == "lift":
            if nm.startswith("t1_"):
                o.matrix_world = lift @ o.matrix_world
                moved["lift"] += 1
            continue
        for sn, d in piv["doors"].items():
            if nm.startswith(f"t2_door_{sn}_"):
                p = world(d["axis"])
                r = Matrix.Translation(p) @ Matrix.Rotation(math.radians(d["sign"] * DOOR_OPEN_DEG), 4, "Z") @ \
                    Matrix.Translation(-p)
                o.matrix_world = r @ o.matrix_world
                moved["doors"] += 1
        if nm.startswith("t2_card"):
            # touch-up (iter9 final): card_dir is in the kit's (unturned) frame; turn it with the root (the hero
            # turn is already on it here), else the card slid out 15 deg off the trailer axis, through the camera-
            # side wall, and covered the end of FIRST PLACE
            dvec = mw.to_quaternion() @ Vector((piv["card_dir"][0], piv["card_dir"][1], 0.0))
            t = piv["card_travel"] * MM
            o.matrix_world = Matrix.Translation(dvec * t) @ o.matrix_world
            moved["card"] += 1
    root.rotation_euler.z = math.radians(REAR_TURN_DEG if state == "rear" else LIFT_TURN_DEG)
    root.name = REAR
    return moved


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    state = argv[argv.index("--state") + 1] if "--state" in argv else "rear"
    out = os.path.join(BB.MODELS, SLUG)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"))
    BB.setup_render()
    root = bpy.data.objects[SLUG]
    objs = [o for o in root.children_recursive if o.type == "MESH"]
    if state == "rear":                      # the full grade pass (run once after blender_build)
        root.rotation_euler.z = 0.0
        n = grade(objs)
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(out, f"{SLUG}_preview.png")
        bpy.ops.render.render(write_still=True)
        BB.export_glb(objs, root, os.path.join(out, f"{SLUG}.glb"))
        # hero render state: the GLB above is exported unturned; the saved .blend is turned so the fixed studio
        # camera (az -26, el 15) sits about 35 deg off the rig's line, more end-on (review_iter8 fix 7)
        root.rotation_euler.z = math.radians(HERO_TURN_DEG)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{SLUG}.blend"), compress=True)
        print(f"GRADED {SLUG}: {n}, GLB {os.path.getsize(os.path.join(out, SLUG + '.glb')) / 1e6:.2f} MB, "
              f"hero turn {HERO_TURN_DEG} deg", flush=True)
    with open(os.path.join(out, f"{SLUG}.pivots.json"), encoding="utf-8") as f:
        piv = json.load(f)
    moved = rear_state(root, objs, piv, state)
    rdir = os.path.join(BB.MODELS, REAR)
    os.makedirs(rdir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(rdir, f"{REAR}.blend"), compress=True)
    print(f"{state.upper()} STATE {REAR}: {moved}", flush=True)


main()
