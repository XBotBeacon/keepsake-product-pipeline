"""One command per car order: customer photo -> cut files + 3D model + hero render.

    python car_order.py <photo> <name> [--doors 1|2] [--wing] [--nose left|right] [--plate "BEST IN SHOW ..."]

 1. art/car-trophy/car_from_photo.py (rembg venv): silhouette, wheels, glass by design rule
    -> art/car-trophy/<name>.png (+ _debug.png to eyeball)
 2. trace_art.py (rembg venv) -> art/car-trophy/<name>.json
 3. run_kits.py car-trophy with KEEPSAKE_CAR_ART=car-trophy/<name> -> 06_Production_Files/car-trophy
 4. blender_build.py -> 05_3D_Models/car-trophy (.blend/.glb)
 5. 10_Marketing/ads/render_cutout.py -> 10_Marketing/ads/cutouts/car_<name>_hero.png
Per-order output folders are copied to 06_Production_Files/car-orders/<name>/ so orders don't overwrite.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VENV = r"C:\Users\you\.venvs\rembg\Scripts\python.exe"
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


def run(cmd, env=None, cwd=HERE):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print("\n".join(l for l in out if any(k in l for k in ("ART", "OK", "CHECK", "CUTOUT", "Saved as", "rror")))[-1200:])
    if r.returncode:
        raise SystemExit(f"failed: {' '.join(cmd[:3])}")


def main():
    photo, name = sys.argv[1], sys.argv[2]
    a = sys.argv[3:]
    env = dict(os.environ, KEEPSAKE_CAR_ART=f"car-trophy/{name}",
               KEEPSAKE_CAR_DOORS=a[a.index("--doors") + 1] if "--doors" in a else "2",
               KEEPSAKE_CAR_WING="1" if "--wing" in a else "0")
    extra = ["--nose", a[a.index("--nose") + 1]] if "--nose" in a else []
    run([VENV, "car_from_photo.py", photo, name] + extra, cwd=os.path.join(HERE, "art", "car-trophy"))
    run([VENV, "trace_art.py", f"art/car-trophy/{name}.png"])
    run([sys.executable, "run_kits.py", "car-trophy"], env=env)
    run([BL, "-b", "--factory-startup", "--python", "blender_build.py", "--", "--samples", "64", "car-trophy"], env=env)
    hero = os.path.join(ROOT, "10_Marketing", "ads", "cutouts", f"car_{name}_hero.png")
    run([BL, "-b", os.path.join(ROOT, "05_3D_Models", "car-trophy", "car-trophy.blend"), "--python",
         os.path.join(ROOT, "10_Marketing", "ads", "render_cutout.py"), "--", hero, "--size", "1800x1100",
         "--samples", "96", "--az", "28", "--el", "7", "--lens", "70", "--fill", "0.95", "--rich"])
    dst = os.path.join(ROOT, "06_Production_Files", "car-orders", name)
    os.makedirs(dst, exist_ok=True)
    for src in (os.path.join(ROOT, "06_Production_Files", "car-trophy"), os.path.join(ROOT, "05_3D_Models", "car-trophy")):
        for f in os.listdir(src):
            if not f.endswith(".blend1"):
                shutil.copy2(os.path.join(src, f), dst)
    print("ORDER", name, "->", dst)


if __name__ == "__main__":
    main()
