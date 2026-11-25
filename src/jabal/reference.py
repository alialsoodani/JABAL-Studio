"""Conservative, local reference comparison using the existing processing engine."""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy import optimize, signal

from .core import DEFAULTS, Settings, _bell, _sos, analyze, enhance


@dataclass(frozen=True)
class SoundProfile:
    tone_db: np.ndarray
    usable_bands: np.ndarray
    active_db: float
    quiet_db: float
    spread_db: float
    decay_s: float | None


@dataclass(frozen=True)
class ReferenceResult:
    settings: Settings
    audio: np.ndarray
    source_metrics: dict
    notes: tuple[str, ...]


def _decay_time(envelope_db: np.ndarray) -> float | None:
    """Estimate a 20 dB decay from clear, monotonic tails, never an RT60 claim.

    Frames are 20 ms. Natural speech, music, and noise can confound this estimate.
    A missing estimate must not be treated as evidence of a dry recording.
    """
    strong = envelope_db >= np.percentile(envelope_db, 95) - 6
    endings = np.flatnonzero(strong[:-1] & ~strong[1:]) + 1
    times = []
    for ending in endings:
        following = strong[ending:ending + 30]
        resumed = np.flatnonzero(following)
        length = int(resumed[0]) if len(resumed) else len(following)
        if length < 10:
            continue
        tail_db = envelope_db[ending:ending + length]
        if np.max(tail_db[2:]) < envelope_db[ending - 1] - 30:
            times.append(0.0)
            continue
        # Backward-integrated energy smooths individual early reflections.
        energy = 10 ** (tail_db / 10)
        energy = np.maximum(0, energy - np.min(energy))
        remaining = np.cumsum(energy[::-1])[::-1]
        decay = 10 * np.log10(np.maximum(remaining / max(remaining[0], 1e-20), 1e-12))
        fit = (decay <= -3) & (decay >= -22)
        if np.count_nonzero(fit) < 6:
            continue
        seconds = np.arange(len(decay))[fit] * .02
        slope, intercept = np.polyfit(seconds, decay[fit], 1)
        residual = np.sum((decay[fit] - (intercept + slope * seconds)) ** 2)
        variance = np.sum((decay[fit] - np.mean(decay[fit])) ** 2)
        if -180 < slope < -20 and residual < .15 * variance:
            times.append(-20 / slope)
    return float(np.median(times)) if times else None


def _profile(audio: np.ndarray, sample_rate: int) -> SoundProfile:
    if (audio.ndim != 2 or not 1 <= audio.shape[1] <= 8
            or not 8000 <= sample_rate <= 192000 or len(audio) < sample_rate
            or not np.isfinite(audio).all()):
        raise ValueError("Reference comparison needs valid recordings at least one second long")
    # Use the most energetic channel so opposite-polarity stereo cannot cancel.
    channel_power = np.mean(np.square(audio, dtype=np.float64), axis=0)
    mono = audio[:, int(np.argmax(channel_power))].astype(np.float64)
    if sample_rate > 16000:
        divisor = int(np.gcd(sample_rate, 16000))
        mono = signal.resample_poly(mono, 16000 // divisor, sample_rate // divisor)
        sample_rate = 16000
    mono = signal.sosfilt(signal.butter(2, 90, fs=sample_rate, btype="highpass", output="sos"), mono)
    frame = int(sample_rate * .02)
    framed = mono[:len(mono) // frame * frame].reshape(-1, frame)
    rms = np.sqrt(np.mean(framed ** 2, axis=1))
    envelope_db = 20 * np.log10(np.maximum(rms, 1e-10))
    active = envelope_db >= max(-65, float(np.percentile(envelope_db, 95)) - 15)
    if np.count_nonzero(active) * .02 < .3:
        raise ValueError("Too little audible sound for a reliable reference comparison")
    active_db = float(20 * np.log10(np.sqrt(np.mean(rms[active] ** 2))))
    quiet_db = float(np.percentile(envelope_db, 10)) - active_db
    spread = float(np.percentile(envelope_db[active], 90) - np.percentile(envelope_db[active], 20))
    frequencies, _, spectrum = signal.spectrogram(mono, sample_rate, nperseg=512, noverlap=256)
    power = np.sum(spectrum, axis=0)
    audible = power >= max(1e-12, float(np.percentile(power, 95)) * .003)
    psd = np.mean(spectrum[:, audible], axis=1)
    edges = ((120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 7000))
    bands = np.array([np.sum(psd[(frequencies >= low) & (frequencies < high)]) for low, high in edges])
    usable = (bands > np.sum(bands) * .002) & (np.array([low for low, _ in edges]) < sample_rate * .45)
    tone_db = 10 * np.log10(np.maximum(bands / max(float(np.sum(bands)), 1e-15), 1e-12))
    return SoundProfile(tone_db, usable, active_db, quiet_db, spread, _decay_time(envelope_db))


def _tone_response(settings: Settings, sample_rate: int) -> np.ndarray:
    """Measure the actual engine filters rather than assume ideal EQ curves."""
    impulse = np.zeros((4096, 1))
    impulse[0] = 1
    impulse = _sos(impulse, sample_rate, "highpass", 65 + (100 - settings.depth) * .2)
    impulse = _sos(impulse, sample_rate, "low", 350, (settings.warmth - 50) * .16)
    impulse = _bell(impulse, sample_rate, 500, (settings.depth - 50) * .12)
    impulse = _sos(impulse, sample_rate, "high", 3200, (settings.clarity - 50) * .16)
    impulse = _bell(impulse, sample_rate, 1800, (settings.presence - 50) * .14)
    frequencies = np.array([180, 350, 700, 1400, 2800, min(5500, sample_rate * .45)])
    _, response = signal.freqz(impulse[:, 0], worN=frequencies, fs=sample_rate)
    gain = 20 * np.log10(np.maximum(np.abs(response), 1e-10))
    return gain - np.mean(gain)


def _tone_settings(source: SoundProfile, reference: SoundProfile, base: Settings, sample_rate: int) -> dict:
    keys = ("depth", "warmth", "clarity", "presence")
    usable = source.usable_bands & reference.usable_bands
    if np.count_nonzero(usable) < 3:
        return {}
    target = reference.tone_db - source.tone_db
    target -= np.mean(target[usable])
    # Broadband production adjustments are limited to avoid chasing formants.
    target = np.clip(target, -3, 3)
    response = _tone_response(base, sample_rate)
    columns = []
    for key in keys:
        changed = replace(base, **{key: getattr(base, key) + 10})
        columns.append((_tone_response(changed, sample_rate) - response) / 10)
    sensitivity = np.column_stack(columns)[usable]
    fit = optimize.lsq_linear(
        np.vstack((sensitivity, .08 * np.eye(len(keys)))),
        np.concatenate(((target - response)[usable], np.zeros(len(keys)))),
        bounds=(-12, 12),
    )
    return {key: int(np.clip(round(getattr(base, key) + delta), 0, 100))
            for key, delta in zip(keys, fit.x)}


def enhance_by_reference(audio: np.ndarray, sample_rate: int, reference: np.ndarray,
                         reference_rate: int, mode: str) -> ReferenceResult:
    """Always render from the original and the selected mode's defaults.

    Active-frame statistics reduce silence bias. Space is a cautious additive
    estimate from decay tails. Existing recorded reverberation cannot be removed
    by this engine. Numeric agreement is not a perceptual quality score.
    """
    base = DEFAULTS[mode]
    source_profile = _profile(audio, sample_rate)
    reference_profile = _profile(reference, reference_rate)
    metrics = analyze(audio, sample_rate)
    notes = []
    usable = source_profile.usable_bands & reference_profile.usable_bands
    if np.count_nonzero(usable) < 3:
        notes.append("limited_spectrum")
    space = 0
    if source_profile.decay_s is None or reference_profile.decay_s is None:
        notes.append("uncertain_space")
    else:
        difference = reference_profile.decay_s - source_profile.decay_s
        space = int(np.clip(round(difference * 100), 0, 50))
        if difference < -.08:
            notes.append("existing_reverb")
    # Do not learn reference noise. Quiet sections alone are not a noise model.
    noise = base.noise_reduction
    if -45 < source_profile.quiet_db < -20:
        excess = max(0, source_profile.quiet_db - reference_profile.quiet_db)
        noise = int(np.clip(round(noise + excess), 0, 40))
    dynamics = int(np.clip(round(base.dynamics + np.clip(
        (source_profile.spread_db - reference_profile.spread_db) * 2, -12, 12)), 0, 85))
    # Engine output RMS ranges from -26 to -12 dBFS. Use a speech-safe active
    # target and account for pauses before rendering, then check the real output.
    active_target = float(np.clip(reference_profile.active_db, -24, -16))
    if abs(active_target - reference_profile.active_db) > .5:
        notes.append("bounded_level")
    overall_rms = float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))
    pause_offset = 20 * np.log10(max(overall_rms, 1e-10)) - source_profile.active_db
    loudness = int(np.clip(round((active_target + pause_offset + 26) / .14), 0, 80))
    tonal = _tone_settings(source_profile, reference_profile, base, min(sample_rate, 16000))
    settings = replace(base, **tonal, space=space, dynamics=dynamics, loudness=loudness,
                       noise_reduction=noise, hum_hz=metrics["possible_hum_hz"])
    result = enhance(audio, sample_rate, settings)
    rendered_profile = _profile(result, sample_rate)
    error = active_target - rendered_profile.active_db
    if abs(error) > .75:
        correction = int(round(float(np.clip(error, -2, 2)) / .14))
        adjusted = replace(settings, loudness=int(np.clip(settings.loudness + correction, 0, 80)))
        if adjusted != settings:
            alternative = enhance(audio, sample_rate, adjusted)
            alternative_error = abs(active_target - _profile(alternative, sample_rate).active_db)
            if alternative_error < abs(error):
                settings, result = adjusted, alternative
    if metrics["clipped_samples"]:
        notes.append("source_clipped")
    return ReferenceResult(settings, result, metrics, tuple(notes))
