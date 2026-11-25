"""Offline audio analysis, DSP, and export. No UI or network dependencies."""
from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy import ndimage

ENGINE_VERSION = "0.2.0"
MODES = ("quran", "poetry", "speech", "podcast", "audiobook")
EQ_FREQUENCIES = (120, 350, 800, 2000, 4000, 8000)
INTEGER_CONTROLS = ("depth", "warmth", "clarity", "noise_reduction", "presence", "dynamics", "space", "loudness")
SETTINGS_PROPERTIES = {
    "mode": {"type": "string", "enum": list(MODES)},
    **{key: {"type": "integer", "minimum": 0, "maximum": 100} for key in INTEGER_CONTROLS},
    "hum_hz": {"type": "integer", "enum": [0, 50, 60]},
    "compressor_ratio": {"type": "number", "minimum": 1, "maximum": 4},
    "limiter_db": {"type": "number", "minimum": -6, "maximum": -.5},
    "eq_db": {"type": "array", "minItems": len(EQ_FREQUENCIES), "maxItems": len(EQ_FREQUENCIES),
              "items": {"type": "integer", "minimum": -12, "maximum": 12},
              "description": "Gain in dB at 120, 350, 800, 2000, 4000, 8000 Hz, in that order."},
}


class SettingsValidationError(ValueError):
    """Machine-readable detail for localized import errors, still a ValueError."""

    def __init__(self, field: str, reason: str, message: str, **details):
        super().__init__(message)
        self.field = field
        self.reason = reason
        self.details = details


@dataclass(frozen=True)
class Settings:
    mode: str = "quran"
    depth: int = 35
    warmth: int = 35
    clarity: int = 45
    noise_reduction: int = 20
    presence: int = 40
    dynamics: int = 50
    space: int = 0
    loudness: int = 55
    hum_hz: int = 0
    compressor_ratio: float = 1.8
    limiter_db: float = -1.5
    eq_db: tuple[int, ...] = (0,) * len(EQ_FREQUENCIES)

    @classmethod
    def from_dict(cls, data: dict) -> "Settings":
        if not isinstance(data, dict) or set(data) - set(cls.__dataclass_fields__):
            unknown = sorted(set(data) - set(cls.__dataclass_fields__), key=str) if isinstance(data, dict) else []
            raise SettingsValidationError("settings", "unknown" if unknown else "object",
                                          "Unknown processing parameter" if unknown else "Settings must be an object",
                                          fields=unknown)
        obj = cls(**data)
        if obj.mode not in MODES:
            raise SettingsValidationError("mode", "enum", "Unknown content mode")
        for key in INTEGER_CONTROLS:
            value = getattr(obj, key)
            rule = SETTINGS_PROPERTIES[key]
            if type(value) is not int or not rule["minimum"] <= value <= rule["maximum"]:
                raise SettingsValidationError(key, "integer" if type(value) is not int else "range",
                                              f"{key} must be an integer from {rule['minimum']} to {rule['maximum']}")
        if type(obj.hum_hz) is not int or obj.hum_hz not in SETTINGS_PROPERTIES["hum_hz"]["enum"]:
            raise SettingsValidationError("hum_hz", "enum", "hum_hz must be 0, 50, or 60")
        for key in ("compressor_ratio", "limiter_db"):
            value = getattr(obj, key)
            rule = SETTINGS_PROPERTIES[key]
            if type(value) not in (int, float) or not rule["minimum"] <= value <= rule["maximum"]:
                raise SettingsValidationError(key, "number" if type(value) not in (int, float) else "range",
                                              f"{key} must be from {rule['minimum']} to {rule['maximum']}")
        bands = obj.eq_db
        rule = SETTINGS_PROPERTIES["eq_db"]
        if not isinstance(bands, (list, tuple)) or len(bands) != rule["minItems"]:
            raise SettingsValidationError("eq_db", "length", "Equalizer requires six integer gains from -12 to 12 dB")
        for index, gain in enumerate(bands):
            item_rule = rule["items"]
            if type(gain) is not int or not item_rule["minimum"] <= gain <= item_rule["maximum"]:
                raise SettingsValidationError(f"eq_db[{index}]", "integer" if type(gain) is not int else "range",
                                              "Equalizer requires six integer gains from -12 to 12 dB", index=index, value=gain)
        return replace(obj, eq_db=tuple(bands))


def settings_schema() -> dict:
    """The complete AI handoff contract, using the same rules as validation."""
    return {"type": "object", "additionalProperties": False,
            "required": list(Settings.__dataclass_fields__), "properties": deepcopy(SETTINGS_PROPERTIES)}


DEFAULTS = {
    "quran": Settings(mode="quran", depth=45, warmth=70, clarity=55,
                      noise_reduction=10, presence=55, dynamics=75,
                      space=85, loudness=65),
    "poetry": Settings(mode="poetry", depth=55, warmth=55, clarity=40, presence=40, dynamics=45, space=12, loudness=48),
    "speech": Settings(mode="speech", depth=20, warmth=25, clarity=65, noise_reduction=35, presence=60, dynamics=60, loudness=65, compressor_ratio=2.2),
    "podcast": Settings(mode="podcast", depth=40, warmth=45, clarity=55, noise_reduction=35, presence=55, dynamics=65, loudness=70, compressor_ratio=2.5),
    "audiobook": Settings(mode="audiobook", depth=35, warmth=50, clarity=48, presence=45, dynamics=55, loudness=60, compressor_ratio=2.0),
}


def _ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _run_ffmpeg(*args):
    return subprocess.run(
        [_ffmpeg(), "-nostdin", "-v", "error", "-y", *args],
        capture_output=True, text=True,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )


def read_audio(path: str | Path) -> tuple[np.ndarray, int]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        audio, sr = sf.read(path, dtype="float32", always_2d=True)
    except (RuntimeError, OSError):
        with tempfile.TemporaryDirectory(prefix="jabal-decode-") as tmp:
            wav = Path(tmp) / "decoded.wav"
            proc = _run_ffmpeg("-i", str(path), "-acodec", "pcm_f32le", str(wav))
            if proc.returncode:
                raise ValueError(f"Cannot decode audio: {proc.stderr.strip()[:300]}")
            audio, sr = sf.read(wav, dtype="float32", always_2d=True)
    if sr < 8000 or sr > 192000 or audio.shape[0] == 0 or audio.shape[1] > 8:
        raise ValueError("Unsupported sample rate, channel count, or empty audio")
    if not np.isfinite(audio).all():
        raise ValueError("Audio contains invalid samples")
    return audio, sr


def analyze(audio: np.ndarray, sr: int) -> dict:
    mono = np.mean(audio, axis=1).astype(np.float64)
    n = len(mono)
    peak = float(np.max(np.abs(audio)))
    rms = float(np.sqrt(np.mean(mono**2)))
    frame = max(1, int(sr * 0.25))
    chunks = [mono[i:i + frame] for i in range(0, n, frame) if len(mono[i:i + frame]) >= frame // 2]
    energies = np.array([np.sqrt(np.mean(c*c)) for c in chunks]) if chunks else np.array([rms])
    quiet = float(np.percentile(energies, 10))
    clipping = int(np.count_nonzero(np.max(np.abs(audio), axis=1) >= 0.999))
    freq, psd = signal.welch(mono, sr, nperseg=min(n, 8192))
    total = float(np.sum(psd)) + 1e-15
    low = float(np.sum(psd[freq < 100]) / total)
    speech = float(np.sum(psd[(freq >= 1200) & (freq <= 5000)]) / total)
    hum = 0
    for hz in (50, 60):
        band = psd[np.abs(freq - hz) < 3]
        near = psd[(freq >= hz - 18) & (freq <= hz + 18)]
        if band.size and near.size and float(np.max(band)) > 8 * (float(np.median(near)) + 1e-15):
            hum = hz
            break
    return {
        "duration_s": round(n / sr, 2), "sample_rate": sr, "channels": audio.shape[1],
        "rms_dbfs": round(20 * math.log10(max(rms, 1e-10)), 1),
        "peak_dbfs": round(20 * math.log10(max(peak, 1e-10)), 1),
        "noise_floor_est_dbfs": round(20 * math.log10(max(quiet, 1e-10)), 1),
        "clipped_samples": clipping, "low_frequency_fraction": round(low, 3),
        "presence_band_fraction": round(speech, 3), "possible_hum_hz": hum,
    }


def report(metrics: dict, language: str = "ar") -> str:
    ar = language == "ar"
    parts = []
    if metrics["clipped_samples"]:
        parts.append("توجد عينات مشبعة في المصدر" if ar else "The source contains clipped samples")
    if metrics["rms_dbfs"] < -28:
        parts.append("مستوى التسجيل منخفض" if ar else "Recording level is low")
    if metrics["noise_floor_est_dbfs"] > -40:
        parts.append("توجد أرضية ضوضاء ملحوظة (تقدير)" if ar else "Noticeable background floor (estimate)")
    if metrics["possible_hum_hz"]:
        parts.append("احتمال طنين كهربائي" if ar else "Possible electrical hum")
    if metrics["low_frequency_fraction"] > 0.35:
        parts.append("طاقة منخفضة التردد مرتفعة" if ar else "Elevated low-frequency energy")
    if not parts:
        parts.append("التسجيل جيد إجمالاً" if ar else "Recording is generally sound")
    return ("؛ ".join(parts) if ar else "; ".join(parts)) + "."


def _sos(audio: np.ndarray, sr: int, kind: str, hz: float, gain_db: float = 0) -> np.ndarray:
    if kind == "highpass":
        return signal.sosfilt(signal.butter(2, hz, btype="highpass", fs=sr, output="sos"), audio, axis=0)
    # Broad shelving approximation: blend low/high filtered components.
    lp = signal.sosfilt(signal.butter(1, hz, btype="lowpass", fs=sr, output="sos"), audio, axis=0)
    scale = 10 ** (gain_db / 20) - 1
    return audio + scale * (lp if kind == "low" else audio - lp)


def _bell(audio: np.ndarray, sr: int, hz: float, gain_db: float, q: float = 0.8) -> np.ndarray:
    """Constant-bandwidth peaking EQ; gain is in dB at the center frequency."""
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * hz / sr
    alpha = np.sin(w) / (2 * q)
    c = np.cos(w)
    a0 = 1 + alpha / a
    sos = np.array([[(1 + alpha * a) / a0, -2 * c / a0, (1 - alpha * a) / a0,
                     1, -2 * c / a0, (1 - alpha / a) / a0]])
    return signal.sosfilt(sos, audio, axis=0)


def _denoise(audio: np.ndarray, sr: int, amount: int) -> np.ndarray:
    if amount == 0:
        return audio
    # Estimate noise from quiet frames. A gentle Wiener mask avoids hard musical-noise bins.
    out = np.empty_like(audio, dtype=np.float32)
    for ch in range(audio.shape[1]):
        f, t, z = signal.stft(audio[:, ch], sr, nperseg=1024, noverlap=768)
        power = np.abs(z) ** 2
        quiet = np.argsort(np.mean(power, axis=0))[:max(1, power.shape[1] // 10)]
        noise = np.median(power[:, quiet], axis=1, keepdims=True)
        strength = amount / 100 * 1.5
        mask = np.maximum(0.25, 1 - strength * noise / (power + 1e-12))
        mask = signal.convolve2d(mask, np.ones((3, 3)) / 9, mode="same", boundary="symm")
        _, recovered = signal.istft(z * mask, sr, nperseg=1024, noverlap=768)
        out[:, ch] = recovered[:audio.shape[0]]
    return out


def _space(audio: np.ndarray, sr: int, amount: int) -> np.ndarray:
    """Optional stereo room response from distinct, decaying reflection patterns."""
    if amount == 0:
        return audio
    mono = np.mean(audio, axis=1).astype(np.float32)
    duration = 0.35 + 1.25 * amount / 100
    wet_channels = []
    for channel in range(2):
        rng = np.random.default_rng(971 + channel)
        ir = np.zeros(max(2, int(sr * duration)), dtype=np.float32)
        times = np.concatenate((np.array([.026, .041, .063]) + channel * .007,
                                rng.uniform(.08, duration, 45)))
        times = times[times < duration]
        positions = np.minimum((times * sr).astype(int), len(ir) - 1)
        weights = rng.choice(np.array([-1.0, 1.0]), len(positions)) * np.exp(-3.2 * times / duration)
        np.add.at(ir, positions, weights.astype(np.float32))
        ir = signal.sosfilt(signal.butter(1, [180, min(4500, sr * .42)],
                                          btype="bandpass", fs=sr, output="sos"), ir)
        wet = signal.oaconvolve(mono, ir, mode="full")[:len(mono)].astype(np.float32)
        wet_channels.append(wet)
    wet = np.column_stack(wet_channels)
    dry = audio if audio.shape[1] == 2 else np.repeat(mono[:, None], 2, axis=1)
    wet_rms = float(np.sqrt(np.mean(wet.astype(np.float64)**2)))
    dry_rms = float(np.sqrt(np.mean(dry.astype(np.float64)**2)))
    if wet_rms > 1e-9:
        wet *= min(2.0, dry_rms / wet_rms)
    mix = .6 * (amount / 100) ** 1.2
    return (dry * (1 - .18 * amount / 100) + mix * wet).astype(np.float32)


def enhance(audio: np.ndarray, sr: int, settings: Settings) -> np.ndarray:
    settings = Settings.from_dict(asdict(settings))
    x = audio.astype(np.float32, copy=True)
    x -= np.mean(x, axis=0, keepdims=True)
    if settings.hum_hz:
        b, a = signal.iirnotch(settings.hum_hz, 30, sr)
        x = signal.filtfilt(b, a, x, axis=0)
    x = _sos(x, sr, "highpass", 65 + (100 - settings.depth) * 0.2)
    x = _denoise(x, sr, settings.noise_reduction)
    x = _sos(x, sr, "low", 350, (settings.warmth - 50) * 0.16)
    x = _bell(x, sr, 500, (settings.depth - 50) * 0.12)
    x = _sos(x, sr, "high", 3200, (settings.clarity - 50) * 0.16)
    x = _bell(x, sr, 1800, (settings.presence - 50) * 0.14)
    for frequency, gain in zip(EQ_FREQUENCIES, settings.eq_db):
        if gain and frequency < sr / 2:
            x = _bell(x, sr, frequency, gain, q=1.15)
    # Linked broadband compression with sample-rate-independent smoothing.
    envelope = np.max(np.abs(x), axis=1)
    attack = np.exp(-1 / (sr * .008))
    envelope = signal.lfilter([1 - attack], [1, -attack], envelope)
    db = 20 * np.log10(np.maximum(envelope, 1e-8))
    ratio = float(np.clip(settings.compressor_ratio * (.6 + .8 * settings.dynamics / 100), 1, 4))
    # Set the threshold relative to the recording. Phone files may sit 20 dB
    # below studio files; a fixed -22 dBFS threshold would never compress them.
    threshold_db = float(np.percentile(db, 75) - 9)
    reduction = np.minimum(0, (db - threshold_db) * (1 / ratio - 1))
    release = np.exp(-1 / (sr * .08))
    reduction = signal.lfilter([1 - release], [1, -release], reduction)
    x *= (10 ** (reduction / 20))[:, None]
    x = _space(x, sr, settings.space)
    target_rms_db = -26 + settings.loudness * 0.14
    current = np.sqrt(np.mean(x*x))
    if current > 1e-9:
        gain = min(10 ** ((target_rms_db - 20 * np.log10(current)) / 20), 40.0)
        x *= gain
    # Linked short-term peak control keeps an isolated transient from turning
    # down the entire recording. A final oversampled check catches intersample
    # peaks introduced by the moving gain envelope.
    ceiling = 10 ** (settings.limiter_db / 20)
    oversampled = signal.resample_poly(x, 4, 1, axis=0)
    peaks = np.max(np.abs(oversampled), axis=1).reshape(len(x), 4).max(axis=1)
    window = ndimage.maximum_filter1d(peaks, size=max(3, int(sr * .012)))
    desired = np.minimum(1.0, ceiling / np.maximum(window, 1e-9))
    held = ndimage.minimum_filter1d(desired, size=max(3, int(sr * .025)))
    gain_envelope = np.minimum(desired, ndimage.gaussian_filter1d(held, sigma=max(1, sr * .008)))
    x *= gain_envelope[:, None]
    true_peak = np.max(np.abs(signal.resample_poly(x, 4, 1, axis=0)))
    if true_peak > ceiling:
        x *= ceiling / true_peak
    return x.astype(np.float32)


def export_audio(audio: np.ndarray, sr: int, path: str | Path) -> None:
    path = Path(path)
    if path.suffix.lower() not in (".wav", ".flac", ".mp3"):
        raise ValueError("Export must be WAV, FLAC, or MP3")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="jabal-export-", dir=path.parent) as tmp:
        staging = Path(tmp) / ("audio" + path.suffix.lower())
        if path.suffix.lower() == ".mp3":
            wav = Path(tmp) / "audio.wav"
            sf.write(wav, audio, sr, subtype="PCM_24")
            proc = _run_ffmpeg("-i", str(wav), "-codec:a", "libmp3lame", "-b:a", "256k", str(staging))
            if proc.returncode:
                raise RuntimeError(proc.stderr.strip())
        else:
            sf.write(staging, audio, sr, subtype="PCM_24")
        os.replace(staging, path)


def reference_suggestion(metrics: list[dict], base: Settings) -> tuple[Settings, str]:
    if not metrics:
        return base, "No reference selected"
    lows = np.array([m["low_frequency_fraction"] for m in metrics])
    bands = np.array([m["presence_band_fraction"] for m in metrics])
    if len(metrics) > 1 and (np.ptp(lows) > 0.25 or np.ptp(bands) > 0.25):
        return base, "References differ substantially; no combined adjustment applied"
    return replace(base,
        warmth=int(np.clip(base.warmth + (np.median(lows) - 0.15) * 40, 0, 100)),
        presence=int(np.clip(base.presence + (np.median(bands) - 0.3) * 35, 0, 100))), "Measured reference balance applied conservatively"


def write_report(path: str | Path, input_path: str, metrics: dict, settings: Settings, language: str) -> None:
    payload = {"source": Path(input_path).name, "engine_version": ENGINE_VERSION,
               "measurement_note": "RMS dBFS and percentile noise estimate; not LUFS",
               "summary": report(metrics, language), "metrics": metrics, "settings": asdict(settings)}
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
