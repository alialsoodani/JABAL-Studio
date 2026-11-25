import json
from dataclasses import asdict, replace

import numpy as np
import pytest
import soundfile as sf
from scipy import signal

from jabal.core import DEFAULTS, Settings, analyze, enhance, export_audio, read_audio, reference_suggestion, report
from jabal.storage import Store, calibration_package, import_ai_settings, parse_ai_settings


@pytest.fixture
def voice():
    sr = 24000
    t = np.arange(sr * 2) / sr
    envelope = np.minimum(1, t * 8) * np.minimum(1, (2 - t) * 8)
    audio = (.13 * np.sin(2*np.pi*180*t) + .04*np.sin(2*np.pi*1200*t)) * envelope
    return audio.astype(np.float32)[:, None], sr


def test_decode_analyze_and_reports(tmp_path, voice):
    audio, sr = voice
    path = tmp_path / "voice.wav"
    sf.write(path, audio, sr)
    loaded, rate = read_audio(path)
    assert rate == sr and loaded.shape == audio.shape
    m = analyze(loaded, rate)
    assert m["duration_s"] == 2
    assert m["clipped_samples"] == 0
    assert "RMS" not in report(m, "ar")
    assert report(m, "en")


def test_each_slider_changes_signal(voice):
    audio, sr = voice
    base = Settings(depth=50, warmth=50, clarity=50, noise_reduction=0, presence=50, loudness=50)
    reference = enhance(audio, sr, base)
    for key in ("depth", "warmth", "clarity", "noise_reduction", "presence", "dynamics", "space", "loudness"):
        altered = enhance(audio, sr, replace(base, **{key: 85}))
        assert np.max(np.abs(altered - reference)) > 1e-5, key


def test_quiet_recitation_reaches_useful_level_without_clipping(voice):
    audio, sr = voice
    quiet = audio * .1  # Approximately -42 dBFS, like the provided raw recording.
    result = enhance(quiet, sr, DEFAULTS["quran"])
    metrics = analyze(result, sr)
    assert -21 <= metrics["rms_dbfs"] <= -17
    assert np.max(np.abs(signal.resample_poly(result, 4, 1, axis=0))) <= 10 ** (-1.5 / 20) + 1e-5


def test_optional_space_adds_stereo_tail(voice):
    audio, sr = voice
    audio[sr:] = 0
    dry = enhance(audio, sr, replace(DEFAULTS["quran"], noise_reduction=0, space=0))
    room = enhance(audio, sr, replace(DEFAULTS["quran"], noise_reduction=0, space=90))
    assert dry.shape == audio.shape
    assert room.shape == (len(audio), 2)
    assert np.max(np.abs(room[sr + sr // 10:])) > 1e-5
    assert np.corrcoef(room[:, 0], room[:, 1])[0, 1] < .99


def test_peak_protection_and_export(tmp_path, voice):
    audio, sr = voice
    processed = enhance(audio*8, sr, replace(DEFAULTS["podcast"], loudness=100))
    assert np.max(np.abs(processed)) < 1
    assert np.max(np.abs(signal.resample_poly(processed,4,1,axis=0))) <= 10 ** (-1.5/20) + 1e-5
    for ext in ("wav", "flac", "mp3"):
        path = tmp_path / f"export.{ext}"
        export_audio(processed, sr, path)
        reread, rate = read_audio(path)
        assert rate == sr and len(reread) > sr


def test_settings_validation_and_calibration(tmp_path, voice):
    with pytest.raises(ValueError): Settings.from_dict({"loudness": 1000})
    with pytest.raises(ValueError): Settings.from_dict({"loudness": True})
    with pytest.raises(ValueError): Settings.from_dict({"evil": "code"})
    metrics = analyze(*voice)
    with pytest.raises(ValueError): calibration_package(metrics, [], DEFAULTS["quran"])
    package = calibration_package(metrics, [metrics], DEFAULTS["quran"])
    assert package["source_measurements"] == metrics
    assert package["comparison"]["rms_difference_db"] == 0
    assert parse_ai_settings('```json\n'+json.dumps({"settings": asdict(DEFAULTS["speech"])})+'\n```').mode == "speech"
    path = tmp_path / "ai.json"
    path.write_text(json.dumps({"settings": asdict(DEFAULTS["speech"])}), encoding="utf-8")
    assert import_ai_settings(path).mode == "speech"
    path.write_text(json.dumps({"settings": {"loudness": 200}}), encoding="utf-8")
    with pytest.raises(ValueError): import_ai_settings(path)


def test_references_profiles_and_aggregation(tmp_path, voice):
    store = Store(tmp_path)
    source = tmp_path / "reference.wav"
    sf.write(source, *voice)
    ref = store.add_reference(str(source), "Test", "quran")
    assert len(store.references()) == 1
    store.update_reference(ref["id"], name="Renamed")
    assert store.references()[0]["name"] == "Renamed"
    p = store.save_profile("My profile", DEFAULTS["quran"], [ref["id"]])
    assert Settings.from_dict(store.profiles()[0]["settings"]) == DEFAULTS["quran"]
    store.delete_profile(p["id"])
    assert not store.profiles()
    store.remove_reference(ref["id"])
    assert not store.references()
    m = analyze(*voice)
    proposed, note = reference_suggestion([m,m], DEFAULTS["quran"])
    assert isinstance(proposed, Settings) and "applied" in note
    mismatch = dict(m, low_frequency_fraction=0.9)
    unchanged, note = reference_suggestion([m,mismatch], DEFAULTS["quran"])
    assert unchanged == DEFAULTS["quran"] and "differ" in note


def test_invalid_input(tmp_path):
    with pytest.raises(FileNotFoundError): read_audio(tmp_path / "missing.wav")
    path = tmp_path / "bad.wav"
    path.write_bytes(b"bad")
    with pytest.raises(ValueError): read_audio(path)
def test_equalizer_accepts_older_profiles_and_applies_nonzero_bands(voice):
    audio, sample_rate = voice
    legacy = asdict(DEFAULTS["speech"])
    legacy.pop("eq_db")
    restored = Settings.from_dict(legacy)
    assert restored.eq_db == (0, 0, 0, 0, 0, 0)
    flat = enhance(audio, sample_rate, restored)
    adjusted = enhance(audio, sample_rate, replace(restored, eq_db=(0, 0, 9, 0, 0, 0)))
    assert not np.allclose(flat, adjusted)
    with pytest.raises(ValueError):
        Settings.from_dict({"eq_db": [0, 0, 0, 13, 0, 0]})
