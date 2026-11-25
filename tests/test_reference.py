import numpy as np
import pytest
from scipy import signal

from jabal.core import DEFAULTS, _space
from jabal.reference import _profile, enhance_by_reference


@pytest.fixture
def reference_pair():
    sample_rate = 16000
    seconds = np.arange(sample_rate * 6) / sample_rate
    rng = np.random.default_rng(199)
    voice = (.07 * rng.standard_normal(len(seconds))
             + .14 * np.sin(2 * np.pi * 180 * seconds)
             + .025 * np.sin(2 * np.pi * 2300 * seconds))
    original = (voice * ((seconds % 1) < .45)).astype(np.float32)[:, None]
    return original, _space(original, sample_rate, 65), sample_rate


def test_local_comparison_changes_room_and_preserves_inputs(reference_pair):
    original, reference, rate = reference_pair
    saved_original, saved_reference = original.copy(), reference.copy()
    dry = enhance_by_reference(original, rate, original, rate, "quran")
    room = enhance_by_reference(original, rate, reference, rate, "quran")
    assert dry.settings.space == 0
    assert room.settings.space > dry.settings.space
    assert room.settings.space <= 50
    assert room.audio.shape == (len(original), 2)
    assert np.array_equal(original, saved_original)
    assert np.array_equal(reference, saved_reference)
    peak = np.max(np.abs(signal.resample_poly(room.audio, 4, 1, axis=0)))
    assert peak <= 10 ** (room.settings.limiter_db / 20) + 1e-5
    base = DEFAULTS["quran"]
    for key in ("depth", "warmth", "clarity", "presence"):
        assert abs(getattr(room.settings, key) - getattr(base, key)) <= 12
    assert room.settings.eq_db == base.eq_db
    # Repeating a comparison always starts from the same mode defaults.
    repeated = enhance_by_reference(original, rate, reference, rate, "quran")
    assert repeated.settings == room.settings
    np.testing.assert_array_equal(repeated.audio, room.audio)


def test_comparison_accounts_for_source_and_sample_rate(reference_pair):
    original, _, rate = reference_pair
    reference = signal.resample_poly(original, 3, 2, axis=0)
    clean = enhance_by_reference(original, rate, reference, 24000, "speech")
    bass_heavy = signal.sosfilt(signal.butter(1, 700, fs=rate, output="sos"), original, axis=0).astype(np.float32)
    colored = enhance_by_reference(bass_heavy, rate, reference, 24000, "speech")
    assert (clean.settings.warmth, clean.settings.clarity) != (colored.settings.warmth, colored.settings.clarity)
    louder_input = enhance_by_reference(original * 1.5, rate, reference, 24000, "speech")
    assert abs(_profile(clean.audio, rate).active_db - _profile(louder_input.audio, rate).active_db) < 1
    assert clean.audio.shape[0] == len(original)
    assert clean.settings.mode == "speech"


def test_unusable_comparison_fails_without_mutating_source(reference_pair):
    original, reference, rate = reference_pair
    for invalid in (np.zeros_like(original), original[:4000], np.full_like(original, np.nan)):
        with pytest.raises(ValueError):
            enhance_by_reference(original, rate, invalid, rate, "speech")
        with pytest.raises(ValueError):
            enhance_by_reference(invalid, rate, reference, rate, "speech")
    assert np.isfinite(original).all()


def test_multichannel_source_can_add_room_and_opposite_polarity_can_match_level(reference_pair):
    original, reference, rate = reference_pair
    multichannel = np.column_stack((original, original * .8, original * .6, original * .7))
    room = enhance_by_reference(multichannel, rate, reference, rate, "quran")
    assert room.settings.space > 0 and room.audio.shape == (len(original), 2)
    opposite_polarity = np.column_stack((original, -original))
    dry = enhance_by_reference(opposite_polarity, rate, original, rate, "speech")
    assert abs(_profile(dry.audio, rate).active_db - _profile(original, rate).active_db) < 1


def test_extreme_reference_has_bounded_output_and_explains_limits(reference_pair):
    original, reference, rate = reference_pair
    result = enhance_by_reference(original, rate, reference * .04, rate, "podcast")
    assert "bounded_level" in result.notes
    assert 0 <= result.settings.loudness <= 80
    assert np.isfinite(result.audio).all()
    assert np.max(np.abs(result.audio)) < 1
