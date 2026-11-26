from dataclasses import replace
from pathlib import Path
import time

import numpy as np
import pytest
import soundfile as sf
from scipy.signal import resample_poly

from jabal.background import (ASSETS, BackgroundChoice, BackgroundError, _loop,
                              library, mix_background)
from jabal.core import DEFAULTS, analyze, enhance


def signals(sr=16000):
    t = np.arange(sr * 10) / sr
    voice = (.14 * np.sin(2 * np.pi * 180 * t) + .04 * np.sin(2 * np.pi * 360 * t))
    voice *= ((t >= 1) & (t < 3)) | ((t >= 3.2) & (t < 5)) | (t >= 8)
    bg = .20 * np.sin(2 * np.pi * 330 * np.arange(sr) / sr)
    return voice[:, None].astype(np.float32), bg[:, None].astype(np.float32)


def test_ducking_anticipates_voice_and_holds_breaths():
    voice, bg = signals()
    result = mix_background(voice, 16000, BackgroundChoice(bg, 16000, "Test", ""), "poetry")
    at = lambda seconds: result.duck_gain[round(seconds / result.frame_seconds)]
    assert at(2) < .3
    assert at(3.1) < .3  # A short breath must not raise the music.
    assert at(7.7) > .8  # A real phrase gap allows a gradual return.
    assert at(7.99) < .35  # Look ahead lowers it before the next word.
    assert np.max(np.abs(np.diff(result.duck_gain))) < .2
    assert result.audio.shape == voice.shape
    assert result.master_gain == 1
    np.testing.assert_array_equal(result.audio[0], voice[0])
    np.testing.assert_array_equal(result.audio[-1], voice[-1])


def test_adaptive_balance_strength_and_input_preservation():
    voice, bg = signals()
    previous_voice, previous_bg = voice.copy(), bg.copy()
    choice = BackgroundChoice(bg, 16000, "Test", "")
    poetry = mix_background(voice, 16000, choice, "poetry")
    speech = mix_background(voice, 16000, choice, "speech")
    pause = slice(16000 * 7, int(16000 * 7.7))
    assert np.sqrt(np.mean(poetry.audio[pause] ** 2)) > np.sqrt(np.mean(speech.audio[pause] ** 2)) * 1.6
    softer = mix_background(voice, 16000, replace(choice, strength=25), "poetry")
    np.testing.assert_allclose(softer.audio - voice, .5 * (poetry.audio - voice), atol=3e-8)
    np.testing.assert_array_equal(mix_background(voice, 16000, replace(choice, strength=0), "poetry").audio, voice)
    np.testing.assert_array_equal(voice, previous_voice)
    np.testing.assert_array_equal(bg, previous_bg)


def test_quiet_speech_is_prioritized_and_noise_stays_conservative():
    voice, bg = signals()
    voice[8 * 16000:] *= .06
    choice = BackgroundChoice(bg, 16000, "Test", "")
    quiet = mix_background(voice, 16000, choice, "poetry")
    assert quiet.duck_gain[900] < .3
    noise = np.random.default_rng(19).normal(0, .012, voice.shape).astype(np.float32)
    noisy = mix_background(voice + noise, 16000, choice, "speech")
    assert np.max(noisy.duck_gain) < .3


def test_stereo_resampling_loop_and_true_peak_ceiling():
    voice, bg = signals()
    # Opposite polarity must not cancel the speech detector's energy measurement.
    voice = np.column_stack([voice[:, 0], -voice[:, 0]]) * 5
    bg = resample_poly(bg, 3, 2)
    choice = BackgroundChoice(bg, 24000, "Test", "", 100)
    result = mix_background(voice, 16000, choice, "podcast", -3)
    assert result.audio.shape == voice.shape
    assert result.duck_gain[200] < .3
    assert result.master_gain < 1
    assert np.max(np.abs(resample_poly(result.audio, 4, 1))) <= 10 ** (-3 / 20) + 2e-7
    assert np.isfinite(result.audio).all()
    loop = _loop(np.linspace(-.3, .3, 16000, dtype=np.float32)[:, None], 16000 * 7, 16000)
    assert loop.shape == (16000 * 7, 1)
    assert np.max(np.abs(np.diff(loop[:, 0])) ) < .001
    # A stereo bed widens a mono voice without moving it off center.
    stereo = mix_background(voice[:, :1] / 5, 16000,
                            replace(choice, audio=np.repeat(bg, 2, axis=1)), "audiobook")
    assert stereo.audio.shape[1] == 2


@pytest.mark.parametrize("problem", ["quran", "silent_voice", "silent_bed", "nan", "channels", "strength"])
def test_invalid_mix_rejected(problem):
    voice, bg = signals()
    mode, strength = "poetry", 50
    if problem == "quran": mode = "quran"
    if problem == "silent_voice": voice *= 0
    if problem == "silent_bed": bg *= 0
    if problem == "nan": bg[0] = np.nan
    if problem == "channels": bg = np.repeat(bg, 4, axis=1)
    if problem == "strength": strength = 101
    with pytest.raises(BackgroundError):
        mix_background(voice, 16000, BackgroundChoice(bg, 16000, "Test", "", strength), mode)


def test_library_is_bilingual_and_all_audio_is_valid():
    entries = library()
    assert 3 <= len(entries) <= 5
    for entry in entries:
        assert all(entry[key] for key in ("ar", "en", "description_ar", "description_en"))
        audio, sr = sf.read(ASSETS / entry["file"], always_2d=True)
        assert sr == 32000 and audio.shape == (sr * 32, 2)
        assert .1 < np.max(np.abs(audio)) < .6


def wait(app, window):
    deadline = time.monotonic() + 25
    while window.busy and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.01)
    app.processEvents()
    assert not window.busy


@pytest.mark.parametrize("language", ["ar", "en"])
def test_background_dialog_export_edit_reset_and_quran(tmp_path, monkeypatch, language):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtMultimedia import QMediaPlayer
    from PySide6.QtWidgets import QApplication, QPushButton, QLabel, QFileDialog
    from jabal.main import Window
    from jabal.ui_background import BackgroundDialog

    app = QApplication.instance() or QApplication([])
    font = QFontDatabase.addApplicationFont(str(Path(__file__).resolve().parents[1] / "assets/fonts/NotoSansArabic.ttf"))
    app.setFont(QFont(QFontDatabase.applicationFontFamilies(font)[0], 11))
    w = Window()
    if w.lang != language: w.toggle_language()
    w.show()
    assert not w.background_button.isVisible()
    voice, bg = signals()
    source, bgpath = tmp_path / "speech.wav", tmp_path / "background.wav"
    sf.write(source, voice, 16000, subtype="FLOAT")
    sf.write(bgpath, bg, 16000, subtype="FLOAT")
    source_bytes, bg_bytes = source.read_bytes(), bgpath.read_bytes()
    w.apply_settings(DEFAULTS["poetry"])
    w.import_path(str(source)); wait(app, w)
    assert not w.background_button.isVisible()
    w.analyze_source(); wait(app, w)
    w.enhance_source(); wait(app, w)
    dry = w.processed
    assert w.output_audio() is dry and w.background_button.isVisible()
    dialog = BackgroundDialog(w)
    dialog.show(); app.processEvents()
    assert not dialog.apply.isEnabled()
    # All active buttons fit at small and large client sizes in both locales.
    for size in ((820, 620), (940, 640), (1200, 720)):
        dialog.resize(*size); app.processEvents()
        for b in dialog.findChildren(QPushButton):
            if not b.isVisible(): continue
            needed = b.fontMetrics().horizontalAdvance(b.text()) + 24 + (25 if not b.icon().isNull() else 0)
            assert b.width() >= needed, b.text()
            origin = b.mapTo(dialog, b.rect().topLeft())
            assert origin.x() >= 0 and origin.y() >= 0
            assert origin.x() + b.width() <= dialog.width() and origin.y() + b.height() <= dialog.height()
        for text in dialog.findChildren(QLabel):
            if not text.isVisible(): continue
            ancestor = text.parentWidget()
            while ancestor is not None and ancestor is not dialog:
                origin = text.mapTo(ancestor, text.rect().topLeft())
                assert origin.y() >= 0 and origin.y() + text.height() <= ancestor.height(), text.text()
                ancestor = ancestor.parentWidget()
            if text.wordWrap():
                assert text.height() >= text.heightForWidth(text.width()), text.text()
    dialog.tracks.setCurrentIndex(1)
    assert dialog.apply.isEnabled()
    dialog.strength.setValue(70)
    before = dialog.strength.value()
    QTest.keyClick(dialog.strength, Qt.Key_Left if language == "ar" else Qt.Key_Right)
    assert dialog.strength.value() == before + 1
    dialog.reset.click(); assert dialog.strength.value() == 50
    dialog.play.click(); wait(app, w)
    assert dialog.result is not None and w.background_choice is None
    dims = dialog.play.size()
    for _ in range(12):
        dialog.update_transport(QMediaPlayer.PlayingState)
        dialog.update_transport(QMediaPlayer.PausedState)
        assert dialog.play.size() == dims
    dialog.stop_playback()
    dialog.apply.click()
    assert w.processed is dry and w.background_choice.strength == 50
    mixed = w.output_audio()
    assert mixed.shape == (len(voice), 2) and mixed is w.background_result.audio
    dialog.dispose(); dialog.close()
    # Cancel is transactional even after a different track has been rendered.
    dialog = BackgroundDialog(w); dialog.show()
    dialog.tracks.setCurrentIndex(2)
    dialog.render(); wait(app, w)
    dialog.reject(); dialog.dispose()
    assert w.output_audio() is mixed
    assert source.read_bytes() == source_bytes and bgpath.read_bytes() == bg_bytes
    old_choice, old_result = w.background_choice, w.background_result
    # A single export contains the approved mix; report keeps voice-only measures.
    w.set_output_folder(str(tmp_path / "export"))
    w.export_report.setChecked(True)
    w.open_export(); w.export(); wait(app, w)
    output = list((tmp_path / "export").iterdir())
    assert sorted(p.suffix for p in output) == [".html", ".wav"]
    exported, rate = sf.read(tmp_path / "export/speech_jabal.wav", always_2d=True)
    np.testing.assert_allclose(exported, mixed, atol=2e-7)
    report = (tmp_path / "export/speech_jabal.html").read_text(encoding="utf-8")
    assert ("الخلفية الصوتية" if language == "ar" else "Background audio") in report
    # The real reference worker and subsequent mix worker both complete before
    # undo restores the exact previous result, without recalculating its samples.
    reference = w.store.add_reference(str(bgpath), "Reference", "poetry")
    w.refresh_references(reference["id"])
    w.settings_type.setCurrentIndex(2)
    w.enhance_source(); wait(app, w)
    assert w.reference_run is not None and w.background_result is not old_result
    assert w.reference_undo.background_result is old_result
    w.undo_reference_enhancement()
    assert w.processed is dry and w.output_audio() is mixed
    # Same-recording voice changes keep the selection and recalculate its mix.
    w.apply_settings(replace(w.settings, warmth=w.settings.warmth + 1))
    assert w.background_choice is old_choice and w.background_result is None
    w.enhance_source(); wait(app, w)
    assert w.background_result is not old_result and w.output_audio() is not mixed
    mixed = w.output_audio()
    w.toggle_language(); app.processEvents()
    assert w.output_audio() is mixed
    # Failed import preserves the current work; successful new import clears it.
    w.import_path(str(tmp_path / "absent.wav")); wait(app, w)
    assert w.output_audio() is mixed
    w.import_path(str(source)); wait(app, w)
    assert w.background_choice is None and w.background_result is None
    w.show_enhanced(enhance(voice, 16000, DEFAULTS["poetry"]))
    # Import route: bad path gives actionable inline feedback; then a valid file.
    dialog = BackgroundDialog(w); dialog.show(); dialog.tabs.setCurrentIndex(1)
    dialog.file.setText(str(tmp_path / "absent.wav")); dialog.invalidate()
    dialog.render(); wait(app, w)
    assert dialog.result is None and not dialog.working
    assert dialog.notice.text() and dialog.notice.toolTip()
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(bgpath), ""))
    dialog.import_button.click(); dialog.apply.click(); wait(app, w)
    assert w.background_choice.path == str(bgpath)
    dialog.dispose(); dialog.close()
    dialog = BackgroundDialog(w); dialog.show(); dialog.remove.click(); dialog.dispose()
    assert w.background_choice is None and w.output_audio() is w.processed
    # Quran prohibition also applies through imported/AI/saved settings, not just UI.
    w.set_background(old_choice, old_result)
    w.apply_calibration(DEFAULTS["quran"])
    assert w.background_choice is None and w.background_result is None
    w.show_enhanced(voice)
    w.set_background(old_choice, old_result)
    assert w.output_audio() is voice and w.background_choice is None
    assert not w.background_button.isVisible()
    w.player.stop()
    w.close(); app.processEvents()
