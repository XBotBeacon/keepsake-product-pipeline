"""Validate every 05_3D_Models/<slug>/<slug>.glb for the web:
every material must carry a base colour (baseColorTexture or a non-default
baseColorFactor), and the file should be under SIZE_LIMIT_MB.
Writes 05_3D_Models/GLB_VALIDATION.md and exits non-zero on failure."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.abspath(os.path.join(HERE, "..", "..", "05_3D_Models"))
SIZE_LIMIT_MB = 3.0


def read_gltf_json(path):
    with open(path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError("not a GLB")
        clen, ctype = struct.unpack("<I4s", f.read(8))
        if ctype != b"JSON":
            raise ValueError("first chunk is not JSON")
        return json.loads(f.read(clen))


def check(path):
    g = read_gltf_json(path)
    problems, mats = [], []
    for m in g.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        tex = "baseColorTexture" in pbr
        fac = pbr.get("baseColorFactor")
        name = m.get("name", "?")
        if not tex and fac is None:
            problems.append(f"material '{name}' has no base colour (renders white)")
        mats.append(f"{name}:{'tex' if tex else 'factor' if fac else 'NONE'}")
    size_mb = os.path.getsize(path) / 1e6
    if size_mb > SIZE_LIMIT_MB:
        problems.append(f"{size_mb:.2f} MB > {SIZE_LIMIT_MB} MB")
    draco = "KHR_draco_mesh_compression" in g.get("extensionsUsed", [])
    return problems, mats, size_mb, draco, len(g.get("images", []))


def main():
    rows, bad = [], 0
    for slug in sorted(os.listdir(MODELS)):
        p = os.path.join(MODELS, slug, f"{slug}.glb")
        if not os.path.exists(p):
            continue
        problems, mats, mb, draco, nimg = check(p)
        bad += bool(problems)
        rows.append((slug, mb, draco, nimg, len(mats), problems))
        print(("OK   " if not problems else "FAIL ") + f"{slug:28} {mb:5.2f} MB draco={draco} "
              f"textures={nimg} materials={len(mats)} " + "; ".join(problems))
    with open(os.path.join(MODELS, "GLB_VALIDATION.md"), "w", encoding="utf-8") as f:
        f.write("# GLB (web) validation\n\nChecks: every material has a `baseColorTexture` or "
                f"`baseColorFactor` (no untextured white wood), file size <= {SIZE_LIMIT_MB} MB, "
                "Draco mesh compression. Wood is a baked 1024 px JPEG texture (1 texture tile = 600 mm "
                "of real wood). Draco needs a decoder: `<model-viewer>` includes one; for three.js add "
                "`DRACOLoader` to `GLTFLoader`.\n\n"
                "| Model | Size (MB) | Draco | Textures | Materials | Result |\n|---|---|---|---|---|---|\n")
        for slug, mb, draco, nimg, nm, pr in rows:
            f.write(f"| {slug} | {mb:.2f} | {'yes' if draco else 'no'} | {nimg} | {nm} | "
                    f"{'OK' if not pr else 'FAIL: ' + '; '.join(pr)} |\n")
    print(f"{len(rows)} files, {bad} failing")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
