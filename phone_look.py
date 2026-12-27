"""Give AI lifestyle images a shared real-phone-photo texture.

    python phone_look.py <in_dir> <out_dir>

Adds light luminance grain (stronger in the shadows), a faint vignette and a
JPEG round-trip at phone quality. See 09_Ideabook/REALISM_STYLE.md.
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

GRAIN = 5.5        # std-dev of luminance noise in 0-255 units, at black
VIGNETTE = 0.10    # corner darkening
JPEG_Q = 86


def phone_look(img, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w = a.shape[:2]
    lum = a.mean(axis=2, keepdims=True) / 255.0
    noise = rng.normal(0.0, GRAIN, (h, w, 1)) * (1.15 - 0.6 * lum)  # more grain in shadows
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / np.sqrt(2)
    vig = 1.0 - VIGNETTE * r[..., None] ** 2
    out = np.clip((a + noise) * vig, 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(out).save(buf, "JPEG", quality=JPEG_Q, subsampling=2)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def main(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(sorted(src.glob("*.png")) + sorted(src.glob("*.jpg"))):
        phone_look(Image.open(f), seed=i).save(dst / (f.stem + ".jpg"), quality=JPEG_Q)
        print("ok", f.name)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
