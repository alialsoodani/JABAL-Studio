import os
import time
import json
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import soundfile as sf
import pytest


def wait_for_task(app, window):
    deadline = time.monotonic() + 20
    while window.task.isRunning() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.02)
    assert not window.task.isRunning()
    for _ in range(10):
        app.processEvents()
        time.sleep(.01)


def test_studio_offline_journey(tmp_path, monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QColor, QContextMenuEvent, QFont, QFontDatabase, QWheelEvent
    from PySide6.QtMultimedia import QMediaPlayer
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QScrollArea, QDialog, QPlainTextEdit, QPushButton, QWidget, QLineEdit, QComboBox, QTextEdit, QSpinBox, QFrame, QSlider, QCheckBox, QLabel, QTabWidget, QTableWidget, QStyle, QStyleOptionSlider
    from jabal.main import Window
    from jabal.ui_theme import COLORS

    app = QApplication.instance() or QApplication([])
    def assert_controls_fit(widget):
        app.processEvents()
        for button in widget.findChildren(QPushButton):
            if not button.isVisible() or not button.text():
                continue
            padding = 12 if button.objectName() == "helpLink" else 24
            needed = button.fontMetrics().horizontalAdvance(button.text()) + padding
            if not button.icon().isNull():
                needed += button.iconSize().width() + 6
            assert needed <= button.width(), f"Button text clipped: {button.text()}"
        for field in widget.findChildren(QWidget):
            if not isinstance(field, (QLineEdit,QComboBox,QPlainTextEdit,QTextEdit,QSpinBox)) or not field.isVisible():
                continue
            top = field.mapTo(widget,field.rect().topLeft())
            bottom = field.mapTo(widget,field.rect().bottomRight())
            assert top.x() >= 0 and top.y() >= 0 and bottom.x() < widget.width() and bottom.y() < widget.height(), f"Field outside window: {field.objectName()}"
        for card in widget.findChildren(QFrame):
            if card.objectName() != "card" or not card.isVisible():
                continue
            leaves = [child for child in card.findChildren(QWidget) if child.parent() is card and child.isVisible() and isinstance(child,(QLabel,QPushButton,QLineEdit,QComboBox,QPlainTextEdit,QTextEdit,QSpinBox,QSlider,QCheckBox))]
            for i, first in enumerate(leaves):
                for second in leaves[i+1:]:
                    hit = first.geometry().intersected(second.geometry())
                    assert hit.width() <= 3 or hit.height() <= 3, f"Overlapping controls in {card.objectName()}: {first} and {second}"

    def assert_slider_direction(slider, right_to_left=False):
        original = slider.value()
        slider.setValue((slider.minimum() + slider.maximum()) // 2)
        middle = slider.value()
        event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(0, 0), QPoint(0, 120),
                            Qt.NoButton, Qt.NoModifier, Qt.ScrollUpdate, False)
        app.sendEvent(slider, event)
        assert slider.value() == middle
        vertical = slider.orientation() == Qt.Vertical
        increase = Qt.Key_Up if vertical else Qt.Key_Left if right_to_left else Qt.Key_Right
        QTest.keyClick(slider, increase)
        assert slider.value() == middle + slider.singleStep(), slider.accessibleName()
        if vertical:
            def handle_top(value):
                slider.setValue(value)
                option = QStyleOptionSlider()
                slider.initStyleOption(option)
                return slider.style().subControlRect(
                    QStyle.CC_Slider, option, QStyle.SC_SliderHandle, slider,
                ).top()
            assert handle_top(slider.maximum()) < handle_top(0) < handle_top(slider.minimum())
        else:
            accent = QColor(COLORS["accent"]).rgb()

            def filled(scale):
                slider.setValue(round(slider.minimum() + (slider.maximum() - slider.minimum()) * scale / 100))
                picture = slider.grab().toImage()
                xs = [x for x in range(picture.width()) if picture.pixel(x, picture.height() // 2) == accent]
                return len(xs) / picture.width(), sum(xs) / len(xs) / picture.width()

            short, origin = filled(10)
            long, _ = filled(65)
            assert short < .20 and long > .50, (slider.accessibleName(), short, long)
            assert origin > .75 if right_to_left else origin < .25
        slider.setValue(original)

    def assert_studio_sliders():
        rtl = w.layoutDirection() == Qt.RightToLeft
        for slider in (*w.sliders.values(), w.volume_slider):
            assert_slider_direction(slider, rtl)
        w.seek.setRange(0, 1000)
        assert_slider_direction(w.seek)

        def inspect_tuning(dialog):
            dialog.show()
            app.processEvents()
            tabs = dialog.findChild(QTabWidget)
            bands = tabs.widget(0).findChildren(QSlider)
            assert len(bands) == 6
            for slider in bands:
                assert_slider_direction(slider)
            tabs.setCurrentIndex(1)
            app.processEvents()
            tone = tabs.currentWidget().findChildren(QSlider)
            assert len(tone) == 6
            for slider in tone:
                assert_slider_direction(slider, rtl)
            dialog.reject()
            return QDialog.Rejected

        with monkeypatch.context() as tuning:
            tuning.setattr(QDialog, "exec", inspect_tuning)
            w.open_tuning()
    font_id = QFontDatabase.addApplicationFont(str(Path(__file__).resolve().parents[1] / "assets" / "fonts" / "NotoSansArabic.ttf"))
    app.setFont(QFont(QFontDatabase.applicationFontFamilies(font_id)[0],11))
    monkeypatch.setattr(QMessageBox, "information", lambda *args: None)
    sr = 16000
    t = np.arange(sr) / sr
    source = tmp_path / "speech.wav"
    sf.write(source, .2*np.sin(2*np.pi*220*t), sr)
    w = Window()
    w.resize(1366, 768); w.show(); app.processEvents()
    assert_controls_fit(w)
    w.resize(1240,690); app.processEvents(); assert_controls_fit(w)
    w.resize(1366,768)
    assert w.layoutDirection() == Qt.RightToLeft
    assert w.findChild(QScrollArea, "soundScroll")
    assert not w.analyze_button.isEnabled() and not w.enhance_button.isEnabled()
    w.value_inputs["noise_reduction"].setValue(22)
    assert w.sliders["noise_reduction"].value() == 22 and w.settings.noise_reduction == 22
    slider = w.sliders["noise_reduction"]
    before = slider.value()
    event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(0, 0), QPoint(0, 120),
                        Qt.NoButton, Qt.NoModifier, Qt.ScrollUpdate, False)
    app.sendEvent(slider, event)
    assert slider.value() == before
    w.import_path(str(source)); wait_for_task(app,w)
    assert w.audio is not None
    assert_studio_sliders()
    assert w.analyze_button.isEnabled() and not w.enhance_button.isEnabled()
    w.analyze_source(); wait_for_task(app,w)
    assert w.metrics and w.analysis_text.toPlainText()
    assert not w.analyze_button.isEnabled() and w.enhance_button.isEnabled()
    w.enhance_source(); wait_for_task(app,w)
    assert w.processed is not None
    assert_controls_fit(w)
    positions = [widget.geometry() for widget in (w.play_button, w.stop_button, w.seek)]
    for state in (QMediaPlayer.PlayingState, QMediaPlayer.PausedState) * 6:
        w.update_play_button(state)
        app.processEvents()
        assert positions == [widget.geometry() for widget in (w.play_button, w.stop_button, w.seek)]
    w.resize(1800,1000); assert_controls_fit(w)
    w.resize(1366,768)
    ref = w.store.add_reference(str(source), "Reference", "quran")
    w.refresh_references(ref["id"])
    assert w.selected_refs == [ref["id"]]
    def inspect_ai_dialog(dialog):
        dialog.show(); assert_controls_fit(dialog)
        outgoing = dialog.findChild(QPlainTextEdit, "ai_analysis")
        incoming = dialog.findChild(QPlainTextEdit, "ai_response")
        wait_for_task(app, w)
        package = json.loads(outgoing.toPlainText())
        assert package["reference_measurements"] and package["comparison"]
        assert {"source_measurements", "reference_measurements", "current_settings", "comparison", "instruction", "response_example"} <= package.keys()
        assert "speech.wav" not in outgoing.toPlainText()
        assert any("ChatGPT" in label.text() and "Gemini" in label.text()
                   for label in dialog.findChildren(QLabel) if label.isVisible())
        copy_button = next(b for b in dialog.findChildren(QPushButton) if b.text() == w.tr("ai_copy"))
        copy_button.click()
        assert json.loads(app.clipboard().text()) == package
        confirmation = dialog.findChild(QLabel, "copyStatus")
        assert confirmation.text().strip()
        tabs = dialog.findChild(QTabWidget, "calibrationTabs")
        summary_button = next(b for b in dialog.findChildren(QPushButton) if b.text() == "عرض الملخص")
        summary_button.click()
        measurements = dialog.findChild(QTableWidget, "aiMeasurements")
        assert measurements.isVisible() and measurements.rowCount() == 4
        help_button = next(b for b in dialog.findChildren(QPushButton) if b.text() == "المرجع والخصوصية")
        help_button.click()
        assert any("على جهازك" in label.text() for label in tabs.currentWidget().findChildren(QLabel))
        parts = [dialog.findChild(QWidget, name) for name in ("calibrationOriginal", "calibrationReference", "calibrationAddReference")]
        assert len({(part.y(), part.height()) for part in parts}) == 1
        paste = dialog.findChild(QPushButton, "pasteAIReply")
        assert paste.text() == "لصق الرد" and incoming.isVisible() and incoming.isEnabled()
        assert incoming.accessibleName() == "لصق رد الذكاء الاصطناعي"
        changes = dialog.findChild(QTableWidget, "aiChanges")
        apply_button = next(b for b in dialog.findChildren(QPushButton) if b.text() == w.tr("ai_apply"))
        app.clipboard().setText("This is not JSON")
        paste.click()
        assert changes.isVisible() and changes.rowCount() == 0 and not apply_button.isEnabled()
        assert any("JSON فقط" in label.text() for label in dialog.findChildren(QLabel) if label.isVisible())
        proposed = replace(w.settings, warmth=61, eq_db=(0, 0, 6, 0, 0, 0))
        reply = json.dumps({"settings": asdict(proposed)})
        app.clipboard().setText(reply)
        paste.click()
        assert incoming.toPlainText() == reply
        assert changes.isVisible() and changes.rowCount() == 2
        assert changes.item(0, 1).text().strip("\u2066\u2069") == str(w.settings.warmth)
        assert changes.item(0, 2).text().strip("\u2066\u2069") == "61"
        assert changes.item(1, 2).text().strip("\u2066\u2069") == "+6 dB"
        assert apply_button.isEnabled()
        tabs.setCurrentIndex(1)
        assert apply_button.isEnabled()
        incoming.clear()
        pos = incoming.viewport().rect().center()
        event = QContextMenuEvent(QContextMenuEvent.Mouse, pos, incoming.viewport().mapToGlobal(pos))
        app.sendEvent(incoming.viewport(), event)
        menu = app.activePopupWidget()
        assert isinstance(menu, QMenu)
        action = next(action for action in menu.actions() if action.text() == "لصق")
        assert action.isEnabled()
        action.trigger()
        menu.close()
        assert incoming.toPlainText() == reply
        assert tabs.currentIndex() == 0 and apply_button.isEnabled()
        apply_button.click()
        return QDialog.Accepted
    monkeypatch.setattr(QDialog, "exec", inspect_ai_dialog)
    w.ai_calibration()
    assert w.settings.warmth == 61 and w.settings.eq_db[2] == 6 and w.processed is None
    assert w.settings_type.currentIndex() == 1 and w.settings_type.model().item(1).isEnabled()
    assert w.enhance_button.isEnabled() and "اضغط «تحسين التسجيل»" in w.status.text()
    w.enhance_source(); wait_for_task(app,w)
    result = w.processed
    w.apply_calibration(w.settings)
    assert result is not None and w.processed is result and not w.enhance_button.isEnabled()
    assert "النتيجة الحالية" in w.status.text()
    w.open_export()
    w.set_output_folder(tmp_path)
    w.export(); wait_for_task(app,w)
    assert (tmp_path / "speech_jabal.wav").exists()
    assert not (tmp_path / "speech_jabal.html").exists()
    w.export_report.setChecked(True)
    w.format.setCurrentIndex(1)
    w.export(); wait_for_task(app,w)
    assert 'lang="ar" dir="rtl"' in (tmp_path / "speech_jabal.html").read_text(encoding="utf-8")
    w.toggle_language()
    assert w.layoutDirection() == Qt.LeftToRight
    assert w.seek.maximum() == w.player.duration()
    assert w.selected_refs == [ref["id"]]
    assert_controls_fit(w)
    assert all(box.lineEdit().width() >= 40 and box.text() for box in w.value_inputs.values())
    w.format.setCurrentIndex(2)
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.Yes)
    w.export(); wait_for_task(app,w)
    assert 'lang="en" dir="ltr"' in (tmp_path / "speech_jabal.html").read_text(encoding="utf-8")
    assert (tmp_path / "speech_jabal.mp3").exists()
    assert_studio_sliders()
    w.close()


@pytest.mark.parametrize("language", ("ar", "en"))
def test_ai_apply_needs_valid_reply_and_saving_is_optional(tmp_path, monkeypatch, language):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QLabel, QMessageBox, QPlainTextEdit, QPushButton, QTabWidget
    from jabal.main import Window

    app = QApplication.instance() or QApplication([])
    font_id = QFontDatabase.addApplicationFont(str(Path(__file__).resolve().parents[1] / "assets/fonts/NotoSansArabic.ttf"))
    app.setFont(QFont(QFontDatabase.applicationFontFamilies(font_id)[0], 11))
    window = Window()
    if window.lang != language:
        window.toggle_language()
    window.show()
    sample_rate = 16000
    seconds = np.arange(sample_rate * 2) / sample_rate
    source = tmp_path / "recording.wav"
    sf.write(source, .2 * np.sin(2 * np.pi * 220 * seconds), sample_rate)
    window.import_path(str(source))
    wait_for_task(app, window)
    window.analyze_source()
    wait_for_task(app, window)
    reference = window.store.add_reference(str(source), "Reference", "quran")
    window.refresh_references(reference["id"])
    original_settings = window.settings
    proposed = replace(original_settings, warmth=61)
    save_calls = []
    destination = [""]

    def choose_save(*args):
        save_calls.append(args)
        return destination[0], "JSON (*.json)"

    monkeypatch.setattr(QFileDialog, "getSaveFileName", choose_save)

    def inspect(dialog):
        nonlocal original_settings, proposed
        dialog.show()
        wait_for_task(app, window)
        incoming = dialog.findChild(QPlainTextEdit, "ai_response")
        outgoing = dialog.findChild(QPlainTextEdit, "ai_analysis")
        tabs = dialog.findChild(QTabWidget, "calibrationTabs")
        apply = next(button for button in dialog.findChildren(QPushButton) if button.text() == window.tr("ai_apply"))
        save = next(button for button in dialog.findChildren(QPushButton)
                    if button.text() == window.localized("حفظ التحليل…", "Save analysis…"))
        assert window.localized("اختياري", "Optional") in save.toolTip()
        assert not apply.isEnabled() and outgoing.toPlainText()
        # Copy must reflect values at copy time, even after package preparation.
        window.sliders["noise_reduction"].setValue(19)
        original_settings = window.settings
        proposed = replace(original_settings, warmth=61)
        next(button for button in dialog.findChildren(QPushButton) if button.text() == window.tr("ai_copy")).click()
        package = json.loads(app.clipboard().text())
        assert package["language"] == language
        assert package["current_settings"] == json.loads(json.dumps(asdict(original_settings)))
        assert package["settings_schema"]["properties"]["eq_db"]["items"]["type"] == "integer"
        reply = "تعديل محافظ / A conservative adjustment\n```json\n" + json.dumps({"settings": asdict(proposed)}) + "\n```"
        app.clipboard().setText(reply)
        incoming.setFocus()
        QTest.keyClick(incoming, Qt.Key_V, Qt.ControlModifier)
        assert incoming.toPlainText() == reply
        assert apply.isEnabled() and save_calls == []
        assert window.settings == original_settings
        for index in range(tabs.count()):
            tabs.setCurrentIndex(index)
            assert apply.isEnabled()

        # Canceling or failing an optional save cannot prevent application.
        save.click()
        assert len(save_calls) == 1 and apply.isEnabled()
        destination[0] = str(tmp_path)
        save.click()
        assert len(save_calls) == 2 and apply.isEnabled()
        destination[0] = str(tmp_path / "analysis.json")
        save.click()
        assert json.loads(Path(destination[0]).read_text(encoding="utf-8")) == json.loads(outgoing.toPlainText())
        assert incoming.toPlainText() == reply and apply.isEnabled()

        incoming.setPlainText('{"settings":{"warmth":101}}')
        for index in range(tabs.count()):
            tabs.setCurrentIndex(index)
            assert not apply.isEnabled()
        incoming.setPlainText('{"settings":{"warmth":61}}')
        assert not apply.isEnabled()
        assert any(window.localized("الرد ناقص", "reply is incomplete") in label.text()
                   for label in dialog.findChildren(QLabel) if label.isVisible())
        invalid = asdict(proposed) | {"eq_db": [0, 0, 3.5, 0, 0, 0]}
        incoming.setPlainText(json.dumps({"settings": invalid}))
        error = next(label for label in dialog.findChildren(QLabel) if "eq_db[2]" in label.text())
        assert error.isVisible() and "3.5" in error.text() and "800" in error.text()
        assert not apply.isEnabled() and window.settings == original_settings
        # Apply the valid reply from the summary, without another save.
        dialog.findChild(QPushButton, "pasteAIReply").click()
        tabs.setCurrentIndex(1)
        assert apply.isEnabled()
        apply.click()
        return QDialog.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect)
    window.ai_calibration()
    assert window.settings == proposed and window.ai_settings == proposed and window.using_ai
    assert window.processed is None and window.enhance_button.isEnabled()
    assert window.localized("تحسين التسجيل", "Enhance recording") in window.status.text()
    window.enhance_source()
    wait_for_task(app, window)
    assert window.processed is not None
    window.sliders["noise_reduction"].setValue(24)
    current = window.settings

    def inspect_followup(dialog):
        dialog.show()
        wait_for_task(app, window)
        next(button for button in dialog.findChildren(QPushButton) if button.text() == window.tr("ai_copy")).click()
        package = json.loads(app.clipboard().text())
        assert package["current_settings"]["noise_reduction"] == 24
        assert package["current_settings"] == json.loads(json.dumps(asdict(current)))
        followup = replace(current, warmth=63)
        app.clipboard().setText("تعديل بعد الاستماع\n" + json.dumps({"settings": asdict(followup)}))
        dialog.findChild(QPushButton, "pasteAIReply").click()
        next(button for button in dialog.findChildren(QPushButton) if button.text() == window.tr("ai_apply")).click()
        assert window.settings == followup
        return QDialog.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect_followup)
    window.ai_calibration()
    assert window.settings.warmth == 63 and window.settings.noise_reduction == 24
    assert window.processed is None and window.enhance_button.isEnabled()
    # File import reports the same precise error and preserves the current state.
    bad_path = tmp_path / "bad-equalizer.json"
    bad_path.write_text(json.dumps({"settings": asdict(current) | {"eq_db": [0, 0, 3.5, 0, 0, 0]}}), encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(bad_path), "JSON (*.json)"))
    messages = []
    monkeypatch.setattr(QMessageBox, "exec", lambda box: messages.append(box.text()))
    before = window.settings
    window.import_ai()
    assert window.settings == before and "eq_db[2]" in messages[-1] and "800" in messages[-1]
    window.close()


@pytest.mark.parametrize("language", ("ar", "en"))
def test_reference_comparison_review_edit_undo_and_retry(tmp_path, monkeypatch, language):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QDialog, QPlainTextEdit, QPushButton, QTableWidget, QTextEdit
    from jabal.core import enhance
    from jabal.main import Window

    app = QApplication.instance() or QApplication([])
    font_id = QFontDatabase.addApplicationFont(str(Path(__file__).resolve().parents[1] / "assets/fonts/NotoSansArabic.ttf"))
    app.setFont(QFont(QFontDatabase.applicationFontFamilies(font_id)[0], 11))
    window = Window()
    if language != window.lang:
        window.toggle_language()
    window.resize(1366, 768)
    window.show()
    rate = 16000
    seconds = np.arange(rate * 2) / rate
    rng = np.random.default_rng(42)
    original = (.06 * rng.standard_normal(len(seconds)) + .14 * np.sin(2 * np.pi * 180 * seconds))
    source = tmp_path / "voice.wav"
    reference_path = tmp_path / "reference.wav"
    sf.write(source, original, rate)
    sf.write(reference_path, original * .8, rate)
    reference_bytes = reference_path.read_bytes()
    reference = window.store.add_reference(str(reference_path), "My reference", "quran")
    window.import_path(str(source))
    wait_for_task(app, window)
    assert window.metrics is None
    window.settings_type.setCurrentIndex(2)
    assert window.reference_selector.isVisible() and not window.enhance_button.isEnabled()
    window.refresh_references(reference["id"])
    assert window.settings_type.currentIndex() == 2 and window.enhance_button.isEnabled()
    window.settings_type.showPopup()
    app.processEvents()
    choices = window.settings_type.view()
    first_choice = choices.visualRect(window.settings_type.model().index(0, 0))
    last_choice = choices.visualRect(window.settings_type.model().index(2, 0))
    assert first_choice.top() >= 0
    assert last_choice.height() > 0 and last_choice.bottom() < choices.viewport().height()
    assert window.settings_type.model().item(2).isEnabled()
    window.settings_type.hidePopup()
    for width, height in ((1100, 640), (1366, 768), (1800, 1000)):
        window.resize(width, height)
        QTest.qWait(10)
        for field in (window.fields, window.settings_type, window.reference_combo):
            point = field.mapTo(window, field.rect().topLeft())
            assert point.x() >= 0 and point.x() + field.width() <= window.width()
        assert window.ai_hint.height() >= window.ai_hint.heightForWidth(window.ai_hint.width()) - 1
        point = window.enhance_button.mapTo(window, window.enhance_button.rect().bottomRight())
        assert point.x() < window.width() and point.y() < window.height()
    first_settings = window.settings
    window.enhance_button.click()
    running = window.task
    window.enhance_source()
    assert window.task is running and not window.fields.isEnabled()
    wait_for_task(app, window)
    assert window.processed is not None and window.metrics is not None
    assert not window.reference_pending and window.reference_undo_button.isEnabled()
    assert window.play_source.currentIndex() == 1
    assert reference_path.read_bytes() == reference_bytes
    window.undo_reference_enhancement()
    assert window.processed is None and window.settings == first_settings

    window.settings_type.setCurrentIndex(0)
    window.enhance_source()
    wait_for_task(app, window)
    previous_audio = window.processed
    previous_settings = window.settings
    window.play_source.setCurrentIndex(0)
    window.open_export()
    window.settings_type.setCurrentIndex(2)
    assert window.processed is previous_audio and window.enhance_button.isEnabled()
    window.enhance_button.click()
    wait_for_task(app, window)
    run = window.reference_run
    assert run.before == previous_settings and not window.export_stage
    assert window.reference_details_button.isVisible()
    compared_audio, compared_settings = window.processed, window.settings

    def copy_reference_result(dialog):
        dialog.show()
        wait_for_task(app, window)
        outgoing = dialog.findChild(QPlainTextEdit, "ai_analysis")
        assert json.loads(outgoing.toPlainText())["current_settings"] == json.loads(json.dumps(asdict(compared_settings)))
        next(button for button in dialog.findChildren(QPushButton) if button.text() == window.tr("ai_copy")).click()
        assert json.loads(app.clipboard().text())["current_settings"] == json.loads(json.dumps(asdict(compared_settings)))
        dialog.reject()
        return QDialog.Rejected

    with monkeypatch.context() as handoff:
        handoff.setattr(QDialog, "exec", copy_reference_result)
        window.ai_calibration()
    assert window.reference_mode and window.reference_run is run
    assert window.processed is compared_audio and window.settings == compared_settings
    for width, height in ((1100, 640), (1366, 768), (1800, 1000)):
        window.resize(width, height)
        app.processEvents()
        for button in (window.enhance_button, window.reference_details_button, window.reference_undo_button):
            point = button.mapTo(window, button.rect().bottomRight())
            assert point.x() < window.width() and point.y() < window.height()

    def review(dialog):
        dialog.show()
        app.processEvents()
        table = dialog.findChild(QTableWidget)
        assert table.rowCount() > 0
        assert dialog.findChild(QTextEdit, "referenceNotes").toPlainText()
        assert dialog.layoutDirection() == window.layoutDirection()
        dialog.reject()
        return QDialog.Rejected

    monkeypatch.setattr(QDialog, "exec", review)
    window.reference_details_button.click()
    window.toggle_language()
    assert window.reference_run is run and not window.reference_pending
    assert window.settings_type.currentIndex() == 2
    assert window.layoutDirection() == (Qt.LeftToRight if language == "ar" else Qt.RightToLeft)
    window.sliders["noise_reduction"].setValue(23)
    edited = window.settings
    assert window.processed is None and not window.reference_pending
    window.enhance_button.click()
    wait_for_task(app, window)
    np.testing.assert_array_equal(window.processed, enhance(window.audio, window.sr, edited))
    assert window.reference_run is run
    window.undo_reference_enhancement()
    assert window.settings == previous_settings and window.processed is previous_audio
    assert window.export_stage and window.play_source.currentIndex() == 0
    assert window.reference_undo is None

    lost_path = tmp_path / "lost.wav"
    sf.write(lost_path, original, rate)
    lost_reference = window.store.add_reference(str(lost_path), "Missing reference", "quran")
    lost_path.unlink()
    window.refresh_references(lost_reference["id"])
    window.enhance_source()
    wait_for_task(app, window)
    assert window.processed is previous_audio and window.settings == previous_settings
    assert window.reference_pending and window.reference_undo is None
    sf.write(lost_path, original, rate)
    window.enhance_source()
    wait_for_task(app, window)
    assert window.processed is not None and not window.reference_pending
    assert window.reference_undo.processed is previous_audio
    window.import_path(str(source))
    wait_for_task(app, window)
    assert window.reference_run is None and window.reference_undo is None
    assert window.reference_pending
    assert window.ai_settings is None
    window.close()


def test_calibration_guides_unanalyzed_recording(tmp_path, monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QLabel, QPlainTextEdit, QPushButton
    from jabal.main import Window

    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    sample_rate = 16000
    recording = tmp_path / "sample.wav"
    sf.write(recording, np.sin(2 * np.pi * 220 * np.arange(sample_rate) / sample_rate) * .2, sample_rate)
    reference = w.store.add_reference(str(recording), "Reference", w.settings.mode)

    def inspect_missing_recording(dialog):
        dialog.show()
        app.processEvents()
        assert any("النافذة الرئيسية" in label.text() for label in dialog.findChildren(QLabel) if label.isVisible())
        dialog.reject()
        return QDialog.Rejected

    monkeypatch.setattr(QDialog, "exec", inspect_missing_recording)
    w.ai_calibration()
    w.import_path(str(recording))
    wait_for_task(app, w)
    assert w.metrics is None

    def inspect_analysis_flow(dialog):
        dialog.show()
        app.processEvents()
        assert any("اختر مرجعاً" in label.text() for label in dialog.findChildren(QLabel) if label.isVisible())
        combo = dialog.findChild(QComboBox, "calibrationReference")
        combo.setCurrentIndex(combo.findData(reference["id"]))
        analyze = next(button for button in dialog.findChildren(QPushButton) if button.property("calibrationAnalyze"))
        copy = next(button for button in dialog.findChildren(QPushButton) if button.text() == w.tr("ai_copy"))
        assert analyze.isVisible() and analyze.isEnabled() and not copy.isVisible()
        assert any("بعد التحليل يظهر زر النسخ" in label.text() for label in dialog.findChildren(QLabel) if label.isVisible())
        analyze.click()
        assert not analyze.isEnabled()
        wait_for_task(app, w)
        assert copy.isVisible() and copy.isEnabled() and not analyze.isVisible()
        outgoing = dialog.findChild(QPlainTextEdit, "ai_analysis")
        copy.click()
        assert app.clipboard().text() == outgoing.toPlainText()
        assert w.metrics == json.loads(outgoing.toPlainText())["source_measurements"]
        dialog.reject()
        return QDialog.Rejected

    monkeypatch.setattr(QDialog, "exec", inspect_analysis_flow)
    w.ai_calibration()
    assert not w.analyze_button.isEnabled() and w.enhance_button.isEnabled()
    w.close()


def test_recording_badge_tracks_capture_and_clears_on_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    from PySide6.QtCore import QBuffer, QIODevice, QObject, Signal
    from PySide6.QtMultimedia import QAudio, QAudioSource
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from jabal import main

    app = QApplication.instance() or QApplication([])
    probe = QAudioSource()
    backend_error = type(probe.error())
    backend_state = type(probe.state())

    class Microphone:
        def isFormatSupported(self, _):
            return True

    class AudioSource(QObject):
        stateChanged = Signal(object)

        def __init__(self, device, config, parent):
            super().__init__(parent)
            self.device = QBuffer(self)
            self.device.setData(bytes(96_000))
            self.elapsed_us = 0
            self.status = backend_error(QAudio.Error.NoError.value)

        def start(self):
            self.device.open(QIODevice.ReadOnly)
            return self.device

        def stop(self):
            pass

        def processedUSecs(self):
            return self.elapsed_us

        def error(self):
            return self.status

    monkeypatch.setattr(main, "QAudioSource", AudioSource)
    w = main.Window()
    w.resize(1366, 768)
    w.show()

    for language, label in (("ar", "جارٍ التسجيل"), ("en", "Recording")):
        if w.lang != language:
            w.toggle_language()
        w.mic.clear()
        w.mic.addItem("Test microphone", Microphone())
        app.processEvents()
        assert not w.recording_badge.isVisible()
        button_size = w.record_button.size()
        w.toggle_recording()
        assert w.recording_badge.isVisible() and w.recording_label.text() == label
        assert not w.filename.isVisible() and not w.source_hint.isVisible()
        assert w.recording_elapsed.text() == "00:00"
        assert w.record_button.text() == w.record_stop_text and w.record_button.size() == button_size
        w.recorder.elapsed_us = 3_200_000
        QTest.qWait(300)
        assert w.recording_elapsed.text() == "00:03" and w.recording_badge.isVisible()
        if language == "ar":
            w.toggle_recording()
            wait_for_task(app, w)
            assert w.save_original_button.isVisible()
        else:
            w.recorder.status = backend_error(QAudio.Error.IOError.value)
            w.recorder.stateChanged.emit(backend_state(QAudio.State.StoppedState.value))
            assert "Check the microphone" in w.status.text()
        assert not w.recording_badge.isVisible() and not w.record_timer.isActive()
        assert w.filename.isVisible() and w.source_hint.isVisible()

    w.close()
