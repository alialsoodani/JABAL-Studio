"""Generate JABAL's original beds: no external recordings, samples or melodies.

Run from the repository root with the project Python. Generator and compositions
are distributed under the repository's MIT license. Not a runtime dependency.
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1] / "src/jabal/assets/backgrounds"
SR, SECONDS = 32000, 32
TRACKS = [
    ("quiet-poetry", "شعر هادئ", "Quiet poetry", "لحن خفيف بلا إيقاع، للمقاطع التأملية.",
     "A light, beat-free melody for reflective passages.", [50, 53, 57, 55], [69, 72, 74, 72, 69, 67, 65, 69]),
    ("soft-tone", "نغمة ممتدة", "Soft sustained tone", "طبقات هادئة ممتدة، من دون لحن بارز أو إيقاع.",
     "Gentle sustained layers without a prominent melody or beat.", [48, 48, 53, 48], []),
    ("simple-podcast", "بودكاست بسيط", "Simple podcast", "نغمات قليلة ومتباعدة تترك مساحة للكلام.",
     "Sparse, spaced notes that leave room for speech.", [55, 52, 48, 53], [79, 76, 74, 72]),
    ("light-drama", "طابع درامي خفيف", "Light dramatic mood", "مساحة أعمق وحركة لحنية بطيئة، بلا إيقاع.",
     "Deeper layers and slow melodic movement, without a beat.", [45, 48, 50, 52], [64, 67, 69, 67, 64, 62, 60, 64]),
]


def note(pitch, seconds, pad=False):
    t = np.arange(round(seconds * SR)) / SR
    hz = 440 * 2 ** ((pitch - 69) / 12)
    attack = .8 if pad else .08
    envelope = (1 - np.exp(-t / attack)) * (1 - np.exp(-(seconds - t) / (.9 if pad else .45)))
    if not pad:
        envelope *= np.exp(-t / 1.6)
    return envelope * (np.sin(2 * np.pi * hz * t)
                       + .18 * np.sin(2 * np.pi * hz * 2 * t)
                       + .06 * np.sin(2 * np.pi * hz * 3 * t))


def generate():
    ROOT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for identity, ar, en, ar_desc, en_desc, roots, melody in TRACKS:
        out = np.zeros((SR * SECONDS, 2), np.float64)
        for i, root in enumerate(roots):
            for pitch, level, pan in ((root, .26, .5), (root + 7, .12, .25), (root + 12, .09, .75)):
                sound = note(pitch, 8, True) * level
                out[i * 8 * SR:(i + 1) * 8 * SR] += sound[:, None] * np.array([1 - pan, pan])
        for i, pitch in enumerate(melody):
            spacing = SECONDS / len(melody)
            start = round((i * spacing + .6) * SR)
            sound = note(pitch, min(3.2, SECONDS - start / SR)) * .10
            pan = .35 if i % 2 else .65
            out[start:start + len(sound)] += sound[:, None] * np.array([1 - pan, pan])
        # A quiet diffuse tail, built from this composition's own samples.
        dry = out.copy()
        for seconds, gain in ((.19, .13), (.37, .08), (.61, .045)):
            delay = round(seconds * SR)
            out[delay:] += dry[:-delay, ::-1] * gain
        out *= .55 / np.max(np.abs(out))
        sf.write(ROOT / f"{identity}.flac", out, SR, subtype="PCM_16")
        manifest.append({"id": identity, "file": f"{identity}.flac", "ar": ar, "en": en,
                         "description_ar": ar_desc, "description_en": en_desc})
    (ROOT / "library.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate()
