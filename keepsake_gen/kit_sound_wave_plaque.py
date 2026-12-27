"""Round-9 profit kit 81: engraved sound-wave plaque ("I DO — 09.20.2026").

Concept: 09_Ideabook/concepts/round9/81-sound-wave.png (round9/PROMPT.md concept 81).

ONE laser part: a long, slim walnut 6.4 mm plaque (a single rounded-rectangle cut, about 42 in) engraved on
its front face with a voice sound wave (vertical bars, mirrored about a centre line, with dotted lead-in
and lead-out) and the words underneath. It hangs from two bought self-adhesive sawtooth hangers.

The wave: build(wav_path=...) reads a real recording (PCM .wav, any sample width / channel count, Python
stdlib only) and turns its loudness envelope into the bars. With no file, a procedural "voice" envelope is
used (seeded, phrase-like bursts).

Kept to 445 mm long (under the 450 mm small-box limit in COSTING.md and inside the 305 x 508 mm sheet).
Profit lever: bars are 0.8 mm wide on a 2.6 mm pitch, so the engraved (billed) area stays small.
"""
import math
import random
import struct
import wave

from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "sound-wave-plaque"

# ------------------------------------------------------------------ personalisation
CAPTION = "I DO — 09.20.2026"
WAV_PATH = None                      # e.g. r"C:\orders\1234\i_do.wav"; None = procedural voice
SEED = 920
FONT = "serif"

# ------------------------------------------------------------------ sizes (mm)
W, H = 445.0, 82.0
R_CORNER = 4.0
MAT = "walnut_6"
WAVE_X0, WAVE_X1 = 26.0, W - 26.0    # wave incl. dotted tails
WAVE_CY, WAVE_AMP = 50.0, 20.0       # centre line height and max half-height of a bar
BAR_W, PITCH = 0.8, 2.6
TAIL = 34.0                          # dotted lead-in / lead-out length each end
CAP_Y, CAP_H = 15.0, 6.0
HW_COST = 1.20                       # ESTIMATE: 2 self-adhesive sawtooth hangers + 4 bumper pads


def wav_envelope(path, n):
    """n loudness values (0..1) from a PCM WAV file: RMS per time slice, mixed to mono, normalised."""
    with wave.open(path, "rb") as wf:
        ch, sw, nfr = wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(nfr)
    step = ch * sw
    vals = []
    for i in range(0, len(raw) - step + 1, step):
        acc = 0
        for c in range(ch):
            b = raw[i + c * sw: i + (c + 1) * sw]
            if sw == 1:
                v = b[0] - 128
            elif sw == 3:
                v = int.from_bytes(b, "little", signed=True)
            else:
                v = struct.unpack("<h" if sw == 2 else "<i", b)[0]
            acc += v
        vals.append(acc / ch)
    if not vals:
        raise ValueError("empty WAV file")
    env = []
    k = max(1, len(vals) // n)
    for j in range(n):
        seg = vals[j * k:(j + 1) * k] or [0]
        env.append(math.sqrt(sum(v * v for v in seg) / len(seg)))
    peak = max(env) or 1.0
    return [e / peak for e in env]


def procedural_envelope(n, seed=SEED):
    """Phrase-like voice envelope: a few syllable bursts with a natural rise and decay."""
    rnd = random.Random(seed)
    env = [0.0] * n
    pos = 0.04
    while pos < 0.94:
        dur = rnd.uniform(0.06, 0.13)
        amp = rnd.uniform(0.45, 1.0)
        for j in range(n):
            t = j / (n - 1)
            if pos <= t <= pos + dur:
                u = (t - pos) / dur
                env[j] = max(env[j], amp * math.sin(math.pi * u) ** 0.7)
        pos += dur + rnd.uniform(0.0, 0.035)
    return [min(1.0, e * rnd.uniform(0.55, 1.0) + rnd.uniform(0.0, 0.06)) for e in env]


def build(caption=CAPTION, wav_path=WAV_PATH, seed=SEED):
    x0, x1 = WAVE_X0 + TAIL, WAVE_X1 - TAIL
    n = int((x1 - x0) / PITCH) + 1
    env = wav_envelope(wav_path, n) if wav_path else procedural_envelope(n, seed)
    bars = []
    for j, e in enumerate(env):
        x = x0 + j * PITCH
        h = max(0.9, e * WAVE_AMP)
        bars.append(LineString([(x, WAVE_CY - h), (x, WAVE_CY + h)]).buffer(BAR_W / 2, quad_segs=4))
    dots = []
    for side in (-1, 1):                       # dotted lead-in / lead-out on the centre line
        xa = x0 if side < 0 else x1
        k = 1
        while k * PITCH < TAIL:
            dots.append(G.circle(xa + side * k * PITCH, WAVE_CY, 0.45, 6))
            k += 1
    cap = G.text(caption, FONT, CAP_H, W / 2, CAP_Y, "center", 1.2, max_w=W - 60)
    eng = unary_union(bars + dots + [cap]).buffer(0)
    return dict(plaque=G.rrect(W, H, R_CORNER), eng=eng)


@product
def sound_wave_plaque():
    g = build()
    t = T(MAT)
    parts = [
        Part("wave_plaque", MAT, g["plaque"], engrave=g["eng"], poses=[upright(-W / 2, 0.0, 0.0)],
             note="The whole product: walnut plaque, sound wave and words engraved on the top (front) face."),
    ]
    summary = (f"Sound-wave wall plaque, {W:.0f} x {H:.0f} x {t:.1f} mm (17-1/2 x 3-1/4 in): one walnut plaque "
               f"engraved with a voice sound wave and \"{CAPTION}\".")
    prod = Product(
        SLUG, "Engraved Sound Wave Plaque", 89, "plaque", summary, parts,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "2 x self-adhesive sawtooth picture hangers (about 45 mm), 60 mm in from each end, 10 mm below the top",
            "4 x clear self-adhesive bumper pads 8 mm",
        ],
        assembly=[
            "Wipe the back of the plaque with a dry cloth.",
            "Press the two sawtooth hangers on the back, 60 mm in from each end and 10 mm below the top edge, "
            "teeth down. Hold each for 30 seconds.",
            "Stick a bumper pad on each back corner.",
            "Hang it level on two nails or hooks 325 mm apart (use a level). Let the adhesive cure for an hour "
            "first if you can.",
        ],
        sample_text=CAPTION,
        personalization="Words under the wave, and the customer's recording (a .wav file: build(wav_path=...)); "
                        "a phone voice memo converted to WAV works.",
        process_notes=(
            "SOURCING FIX 2026-10-30 (audit 81, verdict KEEP (reprice); a KEEP gets the sourcing fixes only, so the design is unchanged). Solid walnut is not Pololu stock: the plaque is cut and engraved at Ponoko (solid walnut 6.4 mm; the 445 x 82 mm part is inside Ponoko's 295 x 508 mm walnut limit).\n\n**Vendor split.** One walnut 6.4 mm part, so the whole kit goes to **Ponoko**: one vendor. Nothing at Pololu (no walnut there). Sawtooth hangers and bumper pads come from a hardware supplier.\n\nREPRICE NOT APPLIED: the audit suggests pricing it as a small plaque ($49-59). At costing.py rates (batch of 10) the kit costs $37.33, so $59 would be a 36.7% margin and $49 24%; the price stays $89 (58.1%) until a real Ponoko quote. Cheaper paths for a $59 tier: walnut 3.2 mm (~$5 less cut and material) or birch 3 mm at Pololu. The long over-bed version needs a bought solid-walnut plank and an object engraver.\n\nPrice $89 is a guess (engraved sound-wave plaques retail about $59-129). One 6.4 mm walnut part, "
            "about 42 in of cut. Length kept at 445 mm: under the 450 mm small-box size and inside the 12 x 20 in "
            "sheet (the concept shows a longer board over a bed; a longer version needs a bought walnut plank "
            "and a bigger laser bed). Per order: convert the customer's audio to WAV (any recorder or phone app "
            "export, or `ffmpeg -i memo.m4a memo.wav`), trim it to the words, then build(wav_path=...). The bars "
            "are RMS loudness per 2.6 mm slice, so any length of clip fills the same width.\n\n"
            "Cost ESTIMATE (COSTING.md method, batch of 10): walnut cut $10.31 + material $4.52 + engraving $14.43 + hanger bag $1.20 + kit box $4 + card fee $2.88 = $37.33 per unit; at $89 that is a 58% margin.\n\n## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut and engrave the plaque (1 walnut 6.4 mm sheet type), pack flat with the hanger bag | "
            "Fabricator (Ponoko, solid walnut) |\n"
            "| Sawtooth hangers + bumper pads (pre-counted bag) | Hardware supplier, drop-shipped to the fabricator |\n"
            "| Per-order audio: convert to WAV, trim, run the generator, send the SVG | Andrew (about 5-10 min per "
            "order) |\n"
            "| Stick on the hangers and pads, hang | Customer |\n\n"
            "Still needs Andrew's hands: the audio step. Remove it with an upload form that converts and trims "
            "the clip automatically (silence trim) and runs `python run_kits.py sound-wave-plaque`. No finishing "
            "by us."),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {}
    return prod
