"""Optional local music bed. Voice enhancement and AI settings stay independent."""
from __future__ import annotations

import json
from dataclasses import dataclass
from math import gcd
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

ASSETS = Path(__file__).with_name("assets") / "backgrounds"


class BackgroundError(ValueError):
    """A recoverable background selection or mixing problem."""


@dataclass(frozen=True, eq=False)
class BackgroundChoice:
    audio: np.ndarray
    sample_rate: int
    name: str
    path: str
    strength: int = 50


@dataclass(frozen=True, eq=False)
class BackgroundResult:
    audio: np.ndarray
    duck_gain: np.ndarray
    frame_seconds: float
    master_gain: float


# Relative to active voice RMS. These are starting points, not perceptual guarantees.
# (bed level dB, additional speech reduction dB, pause hold s, return s)
PROFILES = {
    "poetry": (-13., 12., .55, 1.15),
    "speech": (-19., 16., .60, .85),
    "podcast": (-18., 15., .55, .80),
    "audiobook": (-16., 14., .55, 1.05),
}


def library() -> list[dict]:
    return json.loads((ASSETS / "library.json").read_text(encoding="utf-8"))


def _audio(value, sample_rate):
    a = np.asarray(value)
    if (a.ndim != 2 or not len(a) or a.shape[1] not in (1, 2)
            or not np.isfinite(a).all() or not 8000 <= sample_rate <= 192000):
        raise BackgroundError("format")
    return a.astype(np.float32, copy=True)


def _loop(a: np.ndarray, length: int, sr: int) -> np.ndarray:
    """Overlap adjacent copies without changing pitch; exact output duration."""
    if len(a) >= length:
        return a[:length].copy()
    overlap = min(round(.35 * sr), len(a) // 4)
    step = len(a) - overlap
    out = np.empty((length, a.shape[1]), dtype=np.float32)
    out[:len(a)] = a
    ramp = np.linspace(0, 1, overlap, dtype=np.float32)[:, None]
    start = step
    filled = len(a)
    while filled < length:
        end = min(length, start + len(a))
        cross = min(overlap, end - start)
        if cross:
            out[start:start + cross] = (out[start:start + cross] * (1 - ramp[:cross])
                                        + a[:cross] * ramp[:cross])
        out[start + cross:end] = a[cross:end - start]
        filled = end
        start += step
    return out


def mix_background(voice, sr: int, choice: BackgroundChoice, mode: str,
                   ceiling_db: float = -1.) -> BackgroundResult:
    """Balance a bed, anticipate speech, hold short gaps and return gradually.

    Uses energy, not speech recognition. All inputs are immutable to this function.
    Quran mode is rejected here as well as in the UI and output routing.
    """
    if mode not in PROFILES:
        raise BackgroundError("mode")
    if type(choice.strength) is not int or not 0 <= choice.strength <= 100:
        raise BackgroundError("strength")
    if not np.isfinite(ceiling_db) or not -20 <= ceiling_db <= 0:
        raise BackgroundError("ceiling")
    speech = _audio(voice, sr)
    bed = _audio(choice.audio, choice.sample_rate)
    hop = max(1, round(sr * .01))
    count = (len(speech) + hop - 1) // hop
    padded = np.pad(speech.astype(np.float64), ((0, count * hop - len(speech)), (0, 0)))
    energy = np.sqrt(np.mean(padded.reshape(count, hop, speech.shape[1]) ** 2, axis=(1, 2)))
    audible = energy[energy > max(1e-7, float(np.max(energy)) * .01)]
    active_level = float(np.percentile(audible, 75)) if len(audible) else 0.
    music_level = float(np.sqrt(np.mean(bed.astype(np.float64) ** 2)))
    if active_level < 1e-6 or music_level < 1e-7:
        raise BackgroundError("silent")
    if choice.strength == 0:
        return BackgroundResult(speech, np.ones(count, np.float32), hop / sr, 1.)
    if choice.sample_rate != sr:
        divisor = gcd(sr, choice.sample_rate)
        bed = resample_poly(bed, sr // divisor, choice.sample_rate // divisor).astype(np.float32)
    # Preserve a mono voice in the center of a stereo bed. Downmix only when both
    # sources are mono; ordinary speech-only processing never takes this path.
    channels = max(speech.shape[1], bed.shape[1])
    if speech.shape[1] != channels:
        speech = np.repeat(speech, channels, axis=1)
    if bed.shape[1] != channels:
        bed = np.repeat(bed, channels, axis=1)
    bed = _loop(bed, len(speech), sr)
    bed_db, reduction_db, hold, release = PROFILES[mode]
    base = active_level * 10 ** (bed_db / 20) * (choice.strength / 50)
    # Limit isolated music transients relative to its average, before final mixing.
    gain = min(base / music_level, base * 5 / max(float(np.max(np.abs(bed))), 1e-9))
    floor = float(np.percentile(energy, 20))
    # Prefer an unnecessarily quiet bed over missing a soft-spoken phrase. With
    # persistent noise this deliberately keeps ducking instead of guessing words.
    threshold = max(1e-7, active_level * .025, min(floor * 2., active_level * .04))
    indices = np.flatnonzero(energy >= threshold)
    before, after = round(.12 * sr / hop), round(hold * sr / hop)
    changes = np.zeros(count + 1, dtype=np.int32)
    np.add.at(changes, np.maximum(0, indices - before), 1)
    np.add.at(changes, np.minimum(count, indices + after + 1), -1)
    speaking = np.cumsum(changes[:-1]) > 0
    low = 10 ** (-reduction_db / 20)
    target = np.where(speaking, low, 1.)
    duck = np.empty(count, dtype=np.float32)
    value = float(target[0])
    attack_alpha = np.exp(-hop / (sr * .035))
    release_alpha = np.exp(-hop / (sr * release))
    for i, goal in enumerate(target):
        alpha = attack_alpha if goal < value else release_alpha
        value = goal + alpha * (value - goal)
        duck[i] = value
    # Interpolate frame gains to avoid audible staircase changes.
    envelope = np.interp(np.arange(len(speech)), np.arange(count) * hop, duck).astype(np.float32)
    edge = min(round(sr * .25), len(bed) // 2)
    if edge:
        fade = np.linspace(0, 1, edge, dtype=np.float32)
        envelope[:edge] *= fade
        envelope[-edge:] *= fade[::-1]
    bed *= (gain * envelope)[:, None]
    mixed = speech + bed
    # Linked attenuation protects the complete stereo mix without changing timing.
    peak = float(np.max(np.abs(resample_poly(mixed, 4, 1))))
    ceiling = 10 ** (ceiling_db / 20)
    master = min(1., ceiling / max(peak, 1e-12))
    mixed *= master
    return BackgroundResult(mixed.astype(np.float32), duck, hop / sr, master)
