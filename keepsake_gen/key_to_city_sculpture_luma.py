import json, sys
import numpy as np
from PIL import Image, ImageDraw
pj = json.load(open(sys.argv[1], encoding="utf-8"))
im = Image.open(pj["image"]).convert("RGB")
a = np.asarray(im).astype(float) / 255.0
lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
Y = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
L = np.asarray(im.convert("L")).astype(float)
masks = {}
for g in ("plate", "key", "text"):
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    for poly in pj[g]:
        if len(poly) >= 3:
            d.polygon([tuple(p) for p in poly], fill=255)
    masks[g] = np.asarray(m) > 0
key_raw = masks["key"].copy()
masks["key"] &= ~masks["plate"]          # the plate occludes part of the bow
import scipy.ndimage as nd
masks["text"] = nd.binary_erosion(masks["text"], iterations=1)
masks["field"] = nd.binary_erosion(masks["plate"] & ~nd.binary_dilation(masks["text"], iterations=3), iterations=2)
for g, m in masks.items():
    print(f"{g:6} px {m.sum():7d}  mean L* {L[m].mean():6.1f}  mean rel. luminance {Y[m].mean():.4f}  "
          f"p90 L {np.percentile(L[m], 90):6.1f}")
t, f = Y[masks["text"]].mean(), Y[masks["field"]].mean()
print(f"text/field: text L {L[masks['text']].mean():.1f}, field L {L[masks['field']].mean():.1f}, "
      f"luminance contrast ratio (field+0.05)/(text+0.05) = {(f + 0.05) / (t + 0.05):.2f}")
# visual clearance between the key's lowest pixel and the plate's top edge, over the columns where both exist
cols = np.where(key_raw.any(0) & masks["plate"].any(0))[0]
if len(cols):
    H = key_raw.shape[0]
    kb = np.array([H - 1 - np.argmax(key_raw[::-1, c]) for c in cols])          # key bottom row per column
    pt = np.array([np.argmax(masks["plate"][:, c]) for c in cols])              # plate top row per column
    gap = (pt - kb).min()
    pw = masks["plate"].sum(1).max()                                            # widest plate row in px ~ 142 mm
    print(f"key-to-plate clearance: {gap} px (~{gap * 142.0 / pw:.1f} mm; negative = the plate covers the key)")
else:
    print("key-to-plate clearance: no shared columns")
