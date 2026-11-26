"""JABAL Studio Qt application."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import traceback
import webbrowser
import wave
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from pathlib import Path

import numpy as np
from PySide6.QtCore import QPoint, QSize, Qt, QSettings, QSignalBlocker, QStandardPaths, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QAccessible, QAccessibleAnnouncementEvent, QColor, QFont, QFontDatabase, QIcon, QPainter, QPen, QPixmap, QPolygon
from PySide6.QtMultimedia import QAudio, QAudioFormat, QAudioOutput, QAudioSource, QMediaDevices, QMediaPlayer
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QFileDialog, QFormLayout,
    QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
    QMessageBox, QPushButton, QProgressBar, QSlider, QCheckBox, QDoubleSpinBox,
    QPlainTextEdit, QTextEdit, QVBoxLayout, QWidget, QSpinBox, QSizePolicy)

from .core import DEFAULTS, MODES, Settings, analyze, enhance, export_audio, read_audio, report
from .storage import Store, import_ai_settings
from .reference import ReferenceResult, enhance_by_reference
from .background import BackgroundChoice, BackgroundResult, mix_background

T = {
"ar": {"title":"جبل ستوديو", "subtitle":"JABAL Studio  •  لصوتك حضور", "studio":"الاستوديو", "advanced":"إعدادات متقدمة", "mode":"نوع المحتوى", "profile":"الملف الصوتي", "import":"استيراد تسجيل", "drop":"أسقط ملفاً صوتياً هنا أو اختر ملفاً", "browse":"استعراض", "reference":"المراجع الصوتية", "add_ref":"إضافة مرجع", "manage_ref":"إدارة المراجع", "controls":"تشكيل الصوت", "depth":"العمق", "warmth":"الدفء", "clarity":"الوضوح", "noise_reduction":"تقليل الضوضاء", "presence":"حضور الصوت", "loudness":"مستوى الصوت", "analyze":"تحليل", "enhance":"تحسين", "ai":"معايرة بالذكاء الاصطناعي", "output":"التصدير", "save":"حفظ التسجيل والتقرير", "original":"الأصل", "enhanced":"المحسّن", "play":"تشغيل / إيقاف", "pause":"إيقاف", "choose":"اختر مجلداً", "status":"جاهز", "no_file":"اختر تسجيلاً أولاً", "analysis":"تحليل التسجيل", "comparison":"الاستماع والمقارنة", "save_profile":"حفظ ملف صوتي", "reset":"استعادة الافتراضي", "import_ai":"استيراد إعدادات AI", "language":"English", "volume":"الصوت", "ready":"اكتمل", "error":"خطأ", "cancel":"إلغاء", "approve":"تطبيق الإعدادات", "ai_note":"ستُحفظ قياسات رقمية فقط. راجعها قبل مشاركتها يدوياً مع ChatGPT أو Codex.", "no_ref":"بلا مرجع — يمكنك إضافة مرجع لتحسين المعايرة", "exported":"تم تصدير التسجيل والتقرير", "select_output":"مجلد التصدير", "format":"الصيغة", "hum":"إزالة الطنين", "ratio":"نسبة الضغط", "limiter":"حد الذروة dBFS", "delete":"حذف", "rename":"إعادة تسمية", "duplicate":"نسخ", "load":"تحميل", "preview":"استماع", "refs":"المراجع", "profiles":"الملفات الصوتية", "privacy":"لا تُرفع التسجيلات تلقائياً. يعمل التحسين دون إنترنت.", "copy_prompt":"فتح ChatGPT", "waveform":"الموجة الصوتية"},
"en": {"title":"JABAL Studio", "subtitle":"جبل ستوديو  •  Give Your Voice Presence", "studio":"Studio", "advanced":"Advanced Settings", "mode":"Content mode", "profile":"Profile", "import":"Audio input", "drop":"Drop audio here or choose a file", "browse":"Browse", "reference":"References", "add_ref":"Add Reference", "manage_ref":"Manage References", "controls":"Shape your sound", "depth":"Depth", "warmth":"Warmth", "clarity":"Clarity", "noise_reduction":"Noise Reduction", "presence":"Vocal Presence", "loudness":"Output Loudness", "analyze":"Analyze", "enhance":"Enhance", "ai":"AI Calibration", "output":"Export", "save":"Save Audio + Report", "original":"Original", "enhanced":"Enhanced", "play":"Play / Pause", "pause":"Stop", "choose":"Choose Folder", "status":"Ready", "no_file":"Choose a recording first", "analysis":"Recording Analysis", "comparison":"Listen and compare", "save_profile":"Save Profile", "reset":"Restore Defaults", "import_ai":"Import AI Settings", "language":"العربية", "volume":"Volume", "ready":"Complete", "error":"Error", "cancel":"Cancel", "approve":"Apply Settings", "ai_note":"Only numerical measurements will be saved. Review them before manually sharing with ChatGPT or Codex.", "no_ref":"No reference — add one for optional calibration", "exported":"Audio and report exported", "select_output":"Output folder", "format":"Format", "hum":"Hum filter", "ratio":"Compression ratio", "limiter":"Peak ceiling dBFS", "delete":"Delete", "rename":"Rename", "duplicate":"Duplicate", "load":"Load", "preview":"Preview", "refs":"References", "profiles":"Profiles", "privacy":"Recordings are never uploaded automatically. Enhancement works offline.", "copy_prompt":"Open ChatGPT", "waveform":"Waveform"}}
MODE_NAMES = {"ar": ["تلاوة القرآن الكريم", "إلقاء الشعر", "الخطابة والمحاضرات", "البودكاست", "القصص والكتب الصوتية"], "en": ["Quran Recitation", "Poetry Recitation", "Public Speaking", "Podcast", "Stories & Audiobooks"]}
T["ar"].update({"dynamics":"تماسك الصوت", "space":"المساحة الصوتية", "save_profile":"حفظ الإعدادات"})
T["en"].update({"dynamics":"Dynamics", "space":"Room Space", "save_profile":"Save settings"})
T["ar"].update({"profile":"إعدادات محفوظة", "mode_default":"إعدادات النمط الافتراضية", "listen_to":"استمع إلى", "original_full":"التسجيل الأصلي", "enhanced_full":"بعد التحسين", "play":"تشغيل", "pause":"إيقاف مؤقت", "stop":"إيقاف", "seek":"موضع التشغيل", "match_explain":"مطابقة المستوى للمقارنة فقط؛ لا تغيّر الملف المصدّر.", "ai_dialog":"معايرة AI بالمرجع", "ai_require":"حمّل تسجيلك واختر مرجعاً صوتياً واحداً أولاً.", "ai_step1":"١. تحليل التسجيل والمرجع — البيانات أدناه قابلة للنسخ.", "ai_step2":"٢. انسخ التحليل والصقه في ChatGPT أو أي أداة AI.", "ai_step3":"٣. الصق رد JSON هنا، راجع التغييرات، ثم طبّقها.", "ai_copy":"نسخ التحليل", "ai_save":"حفظ التحليل JSON", "ai_paste":"رد AI بصيغة JSON", "ai_apply":"تطبيق الإعدادات", "ai_open":"فتح ChatGPT", "ai_ready":"JSON صالح — راجع التغييرات أدناه", "ai_wait":"الصق JSON الإعدادات هنا", "reference_choice":"اختر الصوت المرجعي"})
T["en"].update({"profile":"Saved settings", "mode_default":"Mode defaults", "listen_to":"Listen to", "original_full":"Original recording", "enhanced_full":"Enhanced result", "play":"Play", "pause":"Pause", "stop":"Stop", "seek":"Playback position", "match_explain":"Match level for comparison only; export is unchanged.", "ai_dialog":"Reference AI Calibration", "ai_require":"Import your recording and choose one reference first.", "ai_step1":"1. Source and reference analysis — copyable data below.", "ai_step2":"2. Copy the analysis into ChatGPT or another AI tool.", "ai_step3":"3. Paste its settings JSON, review the changes, then apply.", "ai_copy":"Copy analysis", "ai_save":"Save analysis JSON", "ai_paste":"AI response as JSON", "ai_apply":"Apply settings", "ai_open":"Open ChatGPT", "ai_ready":"Valid JSON — review the changes below", "ai_wait":"Paste settings JSON here", "reference_choice":"Choose reference audio"})
CONTROL_HELP = {
    "ar": {
        "depth": "يضبط امتلاء صوت القارئ أو المتحدث.",
        "warmth": "يضيف دفئاً بإبراز الطبقات المنخفضة من الصوت.",
        "clarity": "يضبط بروز التفاصيل الدقيقة والحروف في الطبقات العالية.",
        "presence": "يبرز صوت القارئ أو المتحدث في التسجيل.",
        "dynamics": "يقلّل الفرق بين الأجزاء الهادئة والعالية.",
        "space": "يضيف إحساساً بمساحة الغرفة وانعكاساتها. القيمة صفر توقف المؤثر.",
        "noise_reduction": "يخفّف ضجيج الخلفية في التسجيل.",
        "loudness": "يضبط مستوى الصوت المستهدف في النتيجة.",
    },
    "en": {
        "depth": "Adjusts how full the voice sounds.",
        "warmth": "Adds warmth by bringing out lower tones.",
        "clarity": "Adjusts how clearly fine details and consonants come through.",
        "presence": "Brings the speaker’s voice forward in the recording.",
        "dynamics": "Reduces the difference between quiet and loud passages.",
        "space": "Adds a sense of room and reflections. Zero turns the effect off.",
        "noise_reduction": "Reduces background noise in the recording.",
        "loudness": "Sets the target level of the enhanced recording.",
    },
}


class Waveform(QWidget):
    def __init__(self):
        super().__init__()
        self.samples = np.array([], dtype=np.float32)
        self.empty_text = ""
        self.setMinimumHeight(48)
    def set_audio(self, audio):
        mono = np.mean(audio, axis=1)
        blocks = np.array_split(mono, min(500, len(mono)))
        self.samples = np.array([np.max(np.abs(x)) for x in blocks], dtype=np.float32)
        self.update()
    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#14202b"))
        p.setPen(QPen(QColor("#c7a86d"), 1))
        if len(self.samples):
            mid = self.height() / 2
            for i, sample in enumerate(self.samples):
                x = int(i * self.width() / len(self.samples))
                h = max(2, sample * mid * 0.9)
                p.drawLine(x, int(mid-h), x, int(mid+h))
        elif self.empty_text:
            p.setPen(QColor("#B5C4CD"))
            p.drawText(self.rect(), Qt.AlignCenter, self.empty_text)
        p.end()


class DropFrame(QFrame):
    dropped = Signal(str)
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setObjectName("drop")
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls(): event.acceptProposedAction()
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls and urls[0].isLocalFile(): self.dropped.emit(urls[0].toLocalFile())


class WheelSafeSlider(QSlider):
    def wheelEvent(self, event):
        event.ignore()


class WheelSafeSpinBox(QSpinBox):
    def wheelEvent(self, event):
        event.ignore()


def transport_icon(kind: str) -> QIcon:
    pixmap = QPixmap(22, 22)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#f5dfb7"))
    if kind == "play":
        painter.drawPolygon(QPolygon([QPoint(5, 3), QPoint(5, 19), QPoint(19, 11)]))
    elif kind == "pause":
        painter.drawRoundedRect(4, 3, 5, 16, 1, 1)
        painter.drawRoundedRect(13, 3, 5, 16, 1, 1)
    elif kind == "stop":
        painter.drawRoundedRect(5, 5, 12, 12, 2, 2)
    elif kind == "record":
        painter.drawEllipse(5, 5, 12, 12)
    elif kind == "analyze":
        for x, h in ((4,8),(8,15),(12,11),(16,18)):
            painter.drawRoundedRect(x, (22-h)//2, 3, h, 1, 1)
    elif kind == "enhance":
        painter.drawPolygon(QPolygon([QPoint(11,1),QPoint(13,8),QPoint(20,11),QPoint(13,13),QPoint(11,20),QPoint(8,13),QPoint(2,11),QPoint(8,8)]))
    elif kind in ("import","export"):
        if kind == "import":
            painter.drawPolygon(QPolygon([QPoint(9,2),QPoint(13,2),QPoint(13,11),QPoint(18,11),QPoint(11,18),QPoint(4,11),QPoint(9,11)]))
        else:
            painter.drawPolygon(QPolygon([QPoint(11,2),QPoint(18,9),QPoint(13,9),QPoint(13,18),QPoint(9,18),QPoint(9,9),QPoint(4,9)]))
    painter.end()
    return QIcon(pixmap)


class Task(QThread):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.result = None
        self.error = None

    def run(self):
        try:
            self.result = self.fn()
        except Exception as exc:
            self.error = str(exc) or type(exc).__name__


@dataclass(frozen=True)
class ReferenceRun:
    before: Settings
    result: ReferenceResult
    name: str


@dataclass(frozen=True)
class ReferenceUndo:
    settings: Settings
    processed: np.ndarray | None
    export_stage: bool
    playback_index: int
    previous_run: ReferenceRun | None
    background_choice: BackgroundChoice | None = None
    background_result: BackgroundResult | None = None


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.store = Store(); self.lang = "ar"; self.settings = DEFAULTS["quran"]
        self.preferences = QSettings(str(self.store.root / "preferences.ini"), QSettings.IniFormat)
        self.output_folder = self.preferences.value("export_folder", QStandardPaths.writableLocation(QStandardPaths.MusicLocation), str) or str(Path.home())
        self.ai_settings = None
        self.using_ai = False
        self.reference_mode = False
        self.reference_pending = False
        self.reference_run = None
        self.reference_undo = None
        self.export_stage = False
        self.background_choice = None
        self.background_result = None
        self.source_recorded = False
        self.busy = False
        self.source = None; self.audio = None; self.sr = None; self.processed = None; self.metrics = None
        self.selected_refs = []; self.recorder = None; self.record_device = None; self.record_file = None
        self.record_timer = QTimer(self)
        self.record_timer.setInterval(250)
        self.record_timer.timeout.connect(self.update_recording_time)
        self.player = QMediaPlayer(self); self.audio_out = QAudioOutput(self); self.player.setAudioOutput(self.audio_out)
        self.audio_out.setVolume(0.7)
        self.preview_directory = tempfile.TemporaryDirectory(prefix="jabal-listen-", ignore_cleanup_errors=True)
        self.preview_number = 0
        self.player.playbackStateChanged.connect(self.update_play_button)
        self.player.positionChanged.connect(self.update_playback_position)
        self.player.durationChanged.connect(self.update_playback_duration)
        self.setMinimumSize(1100, 640)
        self.resize(1240, 850)
        self.setAcceptDrops(True)
        self.build()

    def tr(self, key): return T[self.lang][key]
    def localized(self, ar, en):
        return ar if self.lang == "ar" else en

    @property
    def record_stop_text(self):
        return self.localized("إنهاء التسجيل", "Stop recording")

    @staticmethod
    def stabilize_button(button, *labels):
        button.ensurePolished()
        original = button.text()
        widths = []
        heights = []
        glyph = button.iconSize().width() + 6 if not button.icon().isNull() else 0
        for text in (original, *labels):
            button.setText(text)
            hint = button.sizeHint()
            widths.append(max(hint.width(), button.fontMetrics().horizontalAdvance(text) + 28 + glyph))
            heights.append(hint.height())
        button.setText(original)
        button.setFixedSize(max(widths), max(heights))

    def section(self, title):
        label = QLabel(title); label.setObjectName("section"); return label
    def step(self, number, title):
        digits = "١٢٣٤٥٦" if self.lang == "ar" else "123456"
        return self.section(f"{digits[number-1]}. {title}")
    def button(self, text, action, primary=False, icon=None):
        b = QPushButton(text); b.clicked.connect(action)
        if primary: b.setObjectName("primary")
        if icon: b.setIcon(transport_icon(icon)); b.setIconSize(QSize(19,19))
        b.setAccessibleName(text)
        return b
    def build(self):
        from .ui_build import build_studio
        self._ui_ready = False
        build_studio(self)
        self._ui_ready = True
        self._narrow_actions = None
        self.update_compact_layout()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "_ui_ready", False):
            self.update_compact_layout()

    def update_compact_layout(self):
        self.ai_hint.setVisible(self.height() >= 720 or self.reference_mode)
        narrow = self.width() < 1200
        if narrow == self._narrow_actions:
            return
        self._narrow_actions = narrow
        self.sound_actions.setColumnStretch(2, 0 if narrow else 1)
        if narrow:
            self.sound_actions.addWidget(self.enhance_button, 1, 0, 1, 2, Qt.AlignTrailing)
            self.analysis_actions.addWidget(self.analyze_button, 1, 0, 1, 2, Qt.AlignTrailing)
        else:
            self.sound_actions.addWidget(self.enhance_button, 0, 3)
            self.analysis_actions.addWidget(self.analyze_button, 0, 2)

    def update_ui_state(self):
        from .ui_build import update_state
        if getattr(self,"_ui_ready",False): update_state(self)

    def update_metrics(self):
        from .ui_build import update_metrics
        if getattr(self,"_ui_ready",False): update_metrics(self)

    def toggle_language(self):
        if self.recorder is not None: self.stop_recording(load=False)
        selected_ref = self.selected_refs[0] if self.selected_refs else None
        output_format = self.format.currentIndex()
        report_enabled = self.export_report.isChecked()
        match_level = self.match_level.isChecked()
        mic_name = self.mic.currentText()
        playback_index = self.play_source.currentIndex()
        self.lang = "en" if self.lang == "ar" else "ar"; self.build()
        self.format.setCurrentIndex(output_format)
        self.export_report.setChecked(report_enabled)
        with QSignalBlocker(self.match_level):
            self.match_level.setChecked(match_level)
        index = self.mic.findText(mic_name)
        if index >= 0: self.mic.setCurrentIndex(index)
        self.refresh_references(selected_ref)
        if self.source: self.filename.setText(Path(self.source).name)
        if self.audio is not None: self.wave.set_audio(self.audio)
        if self.metrics: self.analysis_text.setText(report(self.metrics,self.lang))
        if playback_index and self.processed is not None: self.play_source.setCurrentIndex(playback_index)
        else: self.switch_playback()
        self.update_playback_duration(self.player.duration())
        self.update_metrics(); self.update_ui_state()

    def slider_changed(self,key,value,label):
        label.setValue(value)
        self.update_processing_settings(replace(self.settings, **{key: value}))

    def update_processing_settings(self, settings):
        if self.settings == settings:
            return
        self.settings = settings
        self.processed = None
        self.background_result = None
        if settings.mode == "quran":
            self.background_choice = None
        self.export_stage = False
        self.player.stop(); self.play_source.setCurrentIndex(0)
        self.update_ui_state()

    def clear_calibration(self):
        self.ai_settings = None
        self.using_ai = False
        with QSignalBlocker(self.settings_type):
            self.settings_type.setCurrentIndex(2 if self.reference_mode else 0)
        self.settings_type.model().item(1).setEnabled(False)

    def change_mode(self,index):
        if index < 0: return
        local_reference = self.reference_mode
        self.clear_calibration()
        if local_reference:
            self.reference_pending = True
            self.reference_run = None
        self.apply_settings(DEFAULTS[MODES[index]], reference=local_reference)

    def change_settings_type(self, index):
        if index == 1 and self.ai_settings is None:
            return
        if index == 2:
            self.reference_mode = True
            self.reference_pending = True
            self.using_ai = False
            self.update_ui_state()
            QTimer.singleShot(0, lambda: self.sound_scroll.ensureWidgetVisible(self.reference_combo, 0, 10))
            return
        self.apply_settings(self.ai_settings if index == 1 else DEFAULTS[self.settings.mode], calibrated=index == 1)

    def apply_calibration(self, settings):
        self.ai_settings = settings
        self.apply_settings(settings, calibrated=True)
        if self.processed is not None:
            self.status.setText(self.localized(
                "النتيجة الحالية تستخدم هذه الإعدادات. اختر «النتيجة» ثم اضغط زر التشغيل.",
                "The current result already uses these settings. Select Enhanced and press Play.",
            ))
    def refresh_profiles(self):
        self.profile.blockSignals(True); self.profile.clear(); self.profile.addItem(self.tr("mode_default"), None)
        for p in self.store.profiles(): self.profile.addItem(p["name"],p["id"])
        self.profile.blockSignals(False)
    def refresh_references(self, selected_id=None):
        selected_id = selected_id or (self.reference_combo.currentData() if self.reference_combo.count() else None)
        self.reference_combo.blockSignals(True); self.reference_combo.clear()
        self.reference_combo.addItem(self.tr("reference_choice"), None)
        for ref in self.store.references(): self.reference_combo.addItem(ref["name"], ref["id"])
        index = self.reference_combo.findData(selected_id)
        self.reference_combo.setCurrentIndex(max(0,index)); self.reference_combo.blockSignals(False)
        self.select_reference()
    def select_reference(self):
        ref_id = self.reference_combo.currentData()
        selection = [ref_id] if ref_id else []
        if selection != self.selected_refs:
            self.selected_refs = selection
            self.discard_reference_calibration()
            if self.reference_mode:
                self.reference_pending = True
        self.update_ui_state()

    def discard_reference_calibration(self):
        was_using_ai = self.using_ai
        self.clear_calibration()
        if was_using_ai:
            self.apply_settings(DEFAULTS[self.settings.mode])
    def load_selected_profile(self):
        pid = self.profile.currentData()
        if not pid: return
        p = next(p for p in self.store.profiles() if p["id"]==pid)
        self.apply_settings(Settings.from_dict(p["settings"]))
    def apply_settings(self, settings, *, calibrated=False, reference=False):
        self.using_ai = calibrated
        self.reference_mode = reference
        with QSignalBlocker(self.mode), QSignalBlocker(self.settings_type):
            self.mode.setCurrentIndex(MODES.index(settings.mode))
            self.settings_type.setCurrentIndex(2 if reference else int(calibrated))
        for key, slider in self.sliders.items():
            with QSignalBlocker(slider), QSignalBlocker(self.value_inputs[key]):
                value = getattr(settings, key)
                slider.setValue(value)
                self.value_inputs[key].setValue(value)
        self.update_processing_settings(settings)
        self.update_ui_state()

    def enhance_with_reference(self):
        if self.busy or self.recorder is not None or self.audio is None:
            return
        reference_id = self.reference_combo.currentData()
        reference = next((item for item in self.store.references() if item["id"] == reference_id), None)
        if reference is None:
            self.status.setText(self.localized("اختر مرجعاً أو أضف واحداً قبل التحسين.",
                                               "Choose or add a reference before enhancing."))
            return
        original, sample_rate, mode = self.audio, self.sr, self.settings.mode
        previous = ReferenceUndo(self.settings, self.processed, self.export_stage,
                                 self.play_source.currentIndex(), self.reference_run,
                                 self.background_choice, self.background_result)
        self.player.stop()

        def work():
            reference_audio, reference_rate = read_audio(reference["path"])
            return enhance_by_reference(original, sample_rate, reference_audio, reference_rate, mode)

        def done(result):
            # Commit only after both analysis and rendering succeed. Keep the
            # previous arrays by reference so undo restores their exact samples.
            self.reference_undo = previous
            self.reference_run = ReferenceRun(previous.settings, result, reference["name"])
            self.reference_pending = False
            self.show_analysis(result.source_metrics)
            self.apply_settings(result.settings, reference=True)
            self.show_enhanced(result.audio)

        self.run_task(work, done, self.localized("جارٍ تحليل التسجيلين والتحسين بالمقارنة المرجعية…",
                                               "Analyzing both recordings and enhancing by reference…"),
                      self.localized("تعذّر التحسين المرجعي. اختر تسجيلين مسموعين لا يقل طول كل منهما عن ثانية، وتحقّق من ملف المرجع.",
                                     "Could not enhance by reference. Choose two audible recordings at least one second long and check the reference file."))

    def undo_reference_enhancement(self):
        if self.busy or self.recorder is not None or self.reference_undo is None:
            return
        previous = self.reference_undo
        self.player.stop()
        self.apply_settings(previous.settings, reference=True)
        self.processed = previous.processed
        self.background_choice = previous.background_choice if self.settings.mode != "quran" else None
        self.background_result = previous.background_result if self.background_choice else None
        self.export_stage = previous.export_stage
        self.reference_run = previous.previous_run
        self.reference_pending = True
        self.reference_undo = None
        with QSignalBlocker(self.play_source):
            self.play_source.setCurrentIndex(previous.playback_index if self.processed is not None else 0)
        self.switch_playback()
        self.update_ui_state()
        self.status.setText(self.localized("أُعيدت الإعدادات والنتيجة السابقة. يمكنك الاستماع الآن.",
                                           "Previous settings and result restored. You can listen now.")
                            if self.processed is not None else self.localized(
                                "أُعيدت الإعدادات السابقة والتسجيل الأصلي.",
                                "Previous settings and original recording restored."))

    def show_reference_changes(self):
        from .ui_reference import show_reference_changes
        if self.reference_run is not None:
            show_reference_changes(self)
    def browse(self):
        path,_ = QFileDialog.getOpenFileName(self,self.tr("import"),"","Audio (*.wav *.mp3 *.flac *.m4a *.aac);;All files (*)")
        if path: self.import_path(path)
    def refresh_microphones(self):
        self.mic.clear()
        for device in QMediaDevices.audioInputs():
            self.mic.addItem(device.description(), device)
        if not self.mic.count(): self.mic.addItem("لا يوجد ميكروفون" if self.lang=="ar" else "No microphone", None)
    def toggle_recording(self):
        if self.recorder is not None:
            self.stop_recording(); return
        device = self.mic.currentData()
        if device is None:
            QMessageBox.warning(self,self.tr("error"),"لا يوجد ميكروفون متاح" if self.lang=="ar" else "No microphone is available")
            return
        fmt = QAudioFormat(); fmt.setSampleRate(48000); fmt.setChannelCount(1); fmt.setSampleFormat(QAudioFormat.Int16)
        if not device.isFormatSupported(fmt):
            QMessageBox.warning(self,self.tr("error"),"الميكروفون لا يدعم التسجيل المطلوب" if self.lang=="ar" else "Microphone does not support 48 kHz mono PCM")
            return
        folder = self.store.root / "Recordings"; folder.mkdir(parents=True,exist_ok=True)
        self.record_path = folder / ("JABAL_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".wav")
        self.record_file = wave.open(str(self.record_path),"wb")
        self.record_file.setnchannels(1); self.record_file.setsampwidth(2); self.record_file.setframerate(48000)
        try:
            self.recorder = QAudioSource(device,fmt,self)
            self.record_device = self.recorder.start()
            # PySide6 can expose distinct QtAudio and QAudio enums with the same values.
            capture_error = self.recorder.error()
            if self.record_device is None or capture_error.value != QAudio.Error.NoError.value:
                raise RuntimeError(capture_error.name if self.record_device is not None else "Audio input stream did not open")
            self.record_device.readyRead.connect(self.read_recording)
            self.recorder.stateChanged.connect(self.recording_state_changed)
            self.record_button.setText(self.record_stop_text); self.record_button.setIcon(transport_icon("stop"))
            self.record_button.setAccessibleName(self.record_stop_text)
            self.recording_elapsed.setText("00:00")
            self.update_ui_state()
            self.update_recording_time()
            self.record_timer.start()
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(self.recording_label, self.recording_label.text()))
        except Exception as exc:
            self.record_timer.stop()
            if self.recorder is not None:
                self.recorder.stop()
                self.recorder.deleteLater()
            self.record_file.close(); self.record_file=None; self.recorder=None; self.record_device=None
            self.record_path.unlink(missing_ok=True)
            self.update_ui_state()
            message = self.localized(
                "تعذّر بدء الميكروفون. تحقّق من اتصاله والسماح باستخدامه في إعدادات ويندوز، أو اختر ميكروفوناً آخر.",
                "Could not start the microphone. Check its connection and Windows microphone access, or choose another input.",
            )
            self.show_failure(message, str(exc))
            QMessageBox.critical(self, self.tr("error"), message)
    def read_recording(self):
        if self.record_device and self.record_file:
            data=bytes(self.record_device.readAll())
            if data: self.record_file.writeframesraw(data)
    def update_recording_time(self):
        if self.recorder is not None:
            elapsed = self.format_time(self.recorder.processedUSecs() // 1000)
            self.recording_elapsed.setText(elapsed)
            self.status.setText(self.localized("اضغط «إنهاء التسجيل» عند الانتهاء.", "Choose Stop recording when finished."))

    def recording_state_changed(self, state):
        if (self.recorder is not None and state.value == QAudio.State.StoppedState.value
                and self.recorder.error().value != QAudio.Error.NoError.value):
            self.stop_recording(load=False, interrupted=True)

    def stop_recording(self, load=True, *, interrupted=False):
        if self.recorder is None: return
        self.record_timer.stop()
        self.recorder.stateChanged.disconnect(self.recording_state_changed)
        self.read_recording(); self.recorder.stop(); self.read_recording()
        self.recorder.deleteLater()
        self.record_file.close(); self.record_file=None
        self.record_device=None; self.recorder=None
        self.record_button.setText("بدء التسجيل" if self.lang=="ar" else "Start recording"); self.record_button.setIcon(transport_icon("record"))
        self.record_button.setAccessibleName(self.record_button.text())
        self.update_ui_state()
        if self.record_path.stat().st_size<=44:
            self.record_path.unlink(missing_ok=True)
            if not interrupted:
                QMessageBox.warning(self,self.tr("error"),"التسجيل فارغ" if self.lang=="ar" else "Recording is empty")
        elif load:
            self.import_path(str(self.record_path), recorded=True)
        if interrupted:
            self.show_failure(self.localized("توقف التسجيل. تحقّق من الميكروفون وابدأ مرة أخرى.",
                                             "Recording stopped. Check the microphone and try again."),
                              str(self.record_path) if self.record_path.exists() else "")

    def save_original(self):
        if not self.source_recorded or self.source is None:
            return
        source = Path(self.source)
        title = self.localized("حفظ التسجيل الأصلي", "Save original recording")
        path, _ = QFileDialog.getSaveFileName(self, title, str(Path(self.output_folder) / source.name), "WAV (*.wav)")
        if not path:
            return
        target = Path(path)
        if not target.suffix:
            target = target.with_suffix(".wav")
            if target.exists() and QMessageBox.question(self, title, self.localized(
                    "توجد نسخة بهذا الاسم. استبدالها؟", "A file with this name exists. Replace it?")) != QMessageBox.Yes:
                return
        if target.suffix.lower() != ".wav":
            self.show_failure(self.localized("اختر اسماً ينتهي بـ WAV لحفظ التسجيل الأصلي.", "Use a .wav file name to save the original."), str(target))
            return
        if target.resolve() == source.resolve():
            self.status.setText(self.localized("التسجيل الأصلي محفوظ في هذا المسار.", "The original is already saved at this location."))
            return
        try:
            with tempfile.TemporaryDirectory(dir=target.parent) as folder:
                staged = Path(folder) / target.name
                shutil.copyfile(source, staged)
                staged.replace(target)
        except OSError as exc:
            self.show_failure(self.localized("تعذّر حفظ الأصل. اختر مجلداً يمكنك الكتابة فيه.", "Could not save the original. Choose a writable folder."), str(exc))
            return
        self.status.setText(self.localized("حُفظ التسجيل الأصلي في", "Original recording saved to") + f"  {target}")

    def import_path(self,path, *, recorded=False):
        if self.busy or self.recorder is not None:
            return
        def work(): return read_audio(path)
        def done(result):
            self.discard_reference_calibration()
            self.reference_run = None
            self.reference_undo = None
            self.reference_pending = self.reference_mode
            self.source_recorded = recorded
            self.export_stage = False
            self.background_choice = None
            self.background_result = None
            self.audio,self.sr = result; self.source=path; self.processed=None; self.metrics=None
            self.filename.setText(f"{Path(path).name}  •  {len(self.audio)/self.sr:.1f}s"); self.wave.set_audio(self.audio)
            self.player.stop(); self.play_source.setCurrentIndex(0)
            self.player.setSource(QUrl.fromLocalFile(path)); self.analysis_text.clear()
            self.update_metrics(); self.update_ui_state()
        self.run_task(work, done, self.localized("جارٍ فتح التسجيل…", "Opening recording…"),
                      self.localized("تعذّر فتح التسجيل. اختر ملفاً صوتياً صالحاً.", "Could not open the recording. Choose a valid audio file."))

    def show_failure(self, message, detail):
        self.status.setText(message)
        self.status.setToolTip(detail)

    def run_task(self,fn,done,message=None,error=None, *, on_error=None):
        if self.busy:
            return
        self.busy = True
        self.update_ui_state()
        self.progress.setRange(0,0)
        self.progress.show()
        self.status.setToolTip("")
        self.status.setText(message or self.localized("جارٍ العمل…", "Working…"))
        task = Task(fn); self.task=task
        def finished():
            task.finished.disconnect(finished)
            self.busy = False
            self.progress.hide()
            self.update_ui_state()
            if task.error is None:
                done(task.result)
            else:
                self.show_failure(error or self.localized("تعذّرت العملية. أعد المحاولة.", "Could not finish. Try again."), task.error)
                if on_error:
                    on_error(task.error)
        task.finished.connect(finished)
        task.start()
    def require_audio(self):
        if self.audio is None:
            QMessageBox.information(self,self.tr("import"),self.tr("no_file")); return False
        return True
    def analyze_source(self):
        if not self.require_audio() or self.metrics is not None: return
        self.run_task(lambda:analyze(self.audio,self.sr),self.show_analysis,
                      self.localized("جارٍ تحليل التسجيل…", "Analyzing recording…"))
    def show_analysis(self,metrics):
        self.metrics=metrics; self.analysis_text.setText(report(metrics,self.lang)+"\n\nRMS: "+str(metrics["rms_dbfs"])+" dBFS   Peak: "+str(metrics["peak_dbfs"])+" dBFS")
        self.update_metrics(); self.update_ui_state()
    def enhance_source(self):
        if self.busy or self.recorder is not None or not self.require_audio(): return
        if self.reference_mode and self.reference_pending:
            self.enhance_with_reference()
            return
        if self.metrics is None: return
        settings=self.settings
        self.run_task(lambda:enhance(self.audio,self.sr,settings),self.show_enhanced,
                      self.localized("جارٍ تحسين التسجيل…", "Enhancing recording…"))
    def show_enhanced(self,audio):
        self.export_stage = False
        self.processed=audio
        self.background_result = None
        if self.settings.mode == "quran":
            self.background_choice = None
        if self.background_choice is not None:
            choice, settings, sr = self.background_choice, self.settings, self.sr
            def done(result):
                self.set_background(choice, result)
            self.run_task(lambda: mix_background(audio, sr, choice, settings.mode, settings.limiter_db),
                          done, self.localized("جارٍ موازنة الخلفية مع الصوت…", "Balancing the background with speech…"),
                          self.localized("تعذّر مزج الخلفية. افتح «إضافة خلفية» لإعادة المحاولة أو إزالتها.",
                                         "Could not mix the background. Open Add background to retry or remove it."))
            return
        with QSignalBlocker(self.play_source):
            self.play_source.setCurrentIndex(1)
        self.switch_playback()
        self.update_ui_state()
    def switch_playback(self):
        self.player.stop()
        if self.play_source.currentIndex()==0 and self.source: self.player.setSource(QUrl.fromLocalFile(self.source))
        elif self.processed is not None:
            if not self.background_ready():
                self.player.setSource(QUrl())
                return
            import soundfile as sf
            self.preview_number += 1
            path=Path(self.preview_directory.name)/f"preview-{self.preview_number}.wav"
            preview=self.output_audio()
            if self.match_level.isChecked() and self.audio is not None:
                original_rms=float(np.sqrt(np.mean(self.audio.astype(np.float64)**2)))
                enhanced_rms=float(np.sqrt(np.mean(preview.astype(np.float64)**2)))
                if enhanced_rms>1e-9:
                    preview=preview*min(1.0,original_rms/enhanced_rms)
            sf.write(path,preview,self.sr)
            self.player.setSource(QUrl.fromLocalFile(str(path)))
        elif self.play_source.currentIndex()==1:
            self.play_source.blockSignals(True); self.play_source.setCurrentIndex(0); self.play_source.blockSignals(False)
            self.status.setText("اضغط تحسين أولاً للاستماع للنتيجة" if self.lang=="ar" else "Choose Enhance before listening to the result")
        if getattr(self,"_ui_ready",False):
            self.original_button.setChecked(self.play_source.currentIndex()==0)
            self.enhanced_button.setChecked(self.play_source.currentIndex()==1)
            self.source_hint.setText(self.tr("enhanced_full") if self.play_source.currentIndex() else self.tr("original_full"))
    def output_audio(self):
        if (self.settings.mode != "quran" and self.background_choice is not None
                and self.background_result is not None):
            return self.background_result.audio
        return self.processed

    def background_ready(self):
        return self.settings.mode == "quran" or self.background_choice is None or self.background_result is not None

    def set_background(self, choice, result):
        if self.settings.mode == "quran":
            choice, result = None, None
        self.background_choice, self.background_result = choice, result
        with QSignalBlocker(self.play_source):
            self.play_source.setCurrentIndex(1)
        self.switch_playback()
        self.update_ui_state()

    def add_background(self):
        if self.busy or self.recorder is not None or self.processed is None or self.settings.mode == "quran":
            return
        from .ui_background import BackgroundDialog
        self.player.stop()
        dialog = BackgroundDialog(self)
        dialog.exec()
        dialog.dispose()
    def play_pause(self):
        if not self.source: return self.require_audio()
        if self.player.playbackState()==QMediaPlayer.PlayingState: self.player.pause()
        else: self.player.play()
    def stop_playback(self):
        self.player.stop(); self.player.setPosition(0)
    def update_play_button(self, state):
        if not hasattr(self,"play_button"): return
        playing = state == QMediaPlayer.PlayingState
        self.play_button.setText(self.tr("pause") if playing else self.tr("play"))
        self.play_button.setAccessibleName(self.play_button.text())
        self.play_button.setIcon(transport_icon("pause" if playing else "play"))
    def update_playback_position(self, position):
        if not hasattr(self,"seek"): return
        with QSignalBlocker(self.seek):
            self.seek.setValue(position)
        self.time_label.setText(f"{self.format_time(position)} / {self.format_time(self.player.duration())}")
    def update_playback_duration(self, duration):
        if not hasattr(self,"seek"): return
        with QSignalBlocker(self.seek):
            self.seek.setMaximum(duration)
        self.update_playback_position(self.player.position())
    @staticmethod
    def format_time(milliseconds):
        seconds = max(0, milliseconds//1000)
        return f"{seconds//60:02d}:{seconds%60:02d}"
    def choose_output(self):
        path = QFileDialog.getExistingDirectory(self, self.tr("select_output"), self.output_folder)
        if path:
            self.set_output_folder(path)

    def set_output_folder(self, path):
        self.output_folder = str(Path(path))
        self.preferences.setValue("export_folder", self.output_folder)
        self.output_dir.setText(self.output_folder)

    def open_export(self):
        if not self.background_ready():
            return
        self.export_stage = True
        self.update_ui_state()
        self.format.setFocus(Qt.OtherFocusReason)
    def open_output(self):
        path=Path(self.output_dir.text())
        path.mkdir(parents=True,exist_ok=True)
        os.startfile(path)
    def export(self):
        from .export_report import write_html_report

        if self.busy or not self.background_ready():
            return
        if self.processed is None:
            QMessageBox.information(self,self.tr("output"),self.tr("enhance")); return
        ext=(".wav",".flac",".mp3")[self.format.currentIndex()]
        source_path = Path(self.source)
        target = Path(self.output_dir.text()) / (source_path.stem + "_jabal" + ext)
        report_path = target.with_suffix(".html") if self.export_report.isChecked() else None
        conflicts = [path.name for path in (target, report_path) if path and path.exists()]
        if conflicts:
            prompt = self.localized("استبدال الملفات الموجودة؟", "Replace the existing files?")
            if QMessageBox.question(self, self.tr("output"), prompt + "\n" + "\n".join(conflicts)) != QMessageBox.Yes:
                return
        audio, original, sr = self.output_audio(), self.audio, self.sr
        speech = self.processed
        background = self.background_choice if self.settings.mode != "quran" else None
        settings, language, metrics = self.settings, self.lang, self.metrics

        def work():
            if report_path is None:
                export_audio(audio, sr, target)
                return
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as folder:
                staged = Path(folder) / report_path.name
                write_html_report(staged, source_path.name, metrics or analyze(original, sr),
                                  analyze(speech, sr), settings, language,
                                  background=({"name": background.name, "strength": background.strength,
                                               "metrics": analyze(audio, sr)} if background else None))
                export_audio(audio, sr, target)
                try:
                    staged.replace(report_path)
                except OSError as exc:
                    return str(exc)

        def done(report_error):
            if report_error:
                self.show_failure(self.localized(
                    "حُفظ التسجيل. تعذّر حفظ التقرير؛ تأكد من صلاحية الكتابة في المجلد.",
                    "Recording saved. Could not save the report. Check folder write access.",
                ), report_error)
            else:
                self.status.setText(self.localized("تم تصدير التسجيل والتقرير.", "Recording and report exported.") if report_path else
                                    self.localized("تم تصدير التسجيل.", "Recording exported."))
                self.status.setToolTip(str(target))

        self.run_task(work, done, self.localized("جارٍ تصدير التسجيل…", "Exporting recording…"),
                      self.localized("تعذّر التصدير. اختر مجلداً يمكنك الكتابة فيه وأعد المحاولة.",
                                     "Could not export. Choose a writable folder and try again."))
    def add_reference(self, parent=None):
        path,_=QFileDialog.getOpenFileName(parent or self,self.tr("add_ref"),"","Audio (*.wav *.mp3 *.flac *.m4a *.aac)")
        if path:
            try:
                ref=self.store.add_reference(path,Path(path).stem,self.settings.mode)
                self.refresh_references(ref["id"])
            except Exception as e: QMessageBox.critical(self,self.tr("error"),str(e))
    def manage_references(self):
        dlg=QDialog(self); dlg.setWindowTitle(self.tr("refs")); dlg.resize(540,380); lay=QVBoxLayout(dlg)
        listing=QListWidget(); listing.setSelectionMode(QListWidget.SingleSelection); lay.addWidget(listing)
        def refresh():
            listing.clear()
            for r in self.store.references():
                item=QListWidgetItem(f'{r["name"]}  •  {r["mode"]}'); item.setData(Qt.UserRole,r["id"]); listing.addItem(item)
                if r["id"] in self.selected_refs: item.setSelected(True)
        refresh()
        row=QHBoxLayout()
        def selected(): return [x.data(Qt.UserRole) for x in listing.selectedItems()]
        def rename():
            ids=selected()
            if len(ids)==1:
                from PySide6.QtWidgets import QInputDialog
                name,ok=QInputDialog.getText(dlg,self.tr("rename"),self.tr("rename"))
                if ok: self.store.update_reference(ids[0],name=name); refresh()
        def remove():
            for rid in selected(): self.store.remove_reference(rid)
            refresh()
        def preview():
            ids=selected()
            if ids:
                item=next(r for r in self.store.references() if r["id"]==ids[0]); self.player.setSource(QUrl.fromLocalFile(item["path"])); self.player.play()
        for text,fn in (("rename",rename),("delete",remove),("preview",preview)): row.addWidget(self.button(self.tr(text),fn))
        lay.addLayout(row)
        def accept():
            ids=selected()
            self.refresh_references(ids[0] if ids else None)
            dlg.accept()
        lay.addWidget(self.button(self.tr("approve"),accept,True)); dlg.exec()
        self.refresh_references()
    def ai_calibration(self):
        from .ui_ai import show_ai_calibration
        if not self.busy and self.recorder is None:
            show_ai_calibration(self)

    def import_ai(self):
        path,_=QFileDialog.getOpenFileName(self,self.tr("import_ai"),"","JSON (*.json)")
        if not path: return
        try:
            proposed=import_ai_settings(path)
            detail="\n".join(f"{k}: {v} → {getattr(proposed,k)}" for k,v in asdict(self.settings).items() if getattr(proposed,k)!=v)
            if QMessageBox.question(self,self.tr("import_ai"),detail or "No changes") == QMessageBox.Yes:
                self.apply_settings(proposed)
        except OSError:
            QMessageBox.critical(self, self.tr("error"), self.localized(
                "تعذّر قراءة ملف الإعدادات. تحقّق من الملف وصلاحية قراءته.",
                "Could not read the settings file. Check the file and read access."))
        except (ValueError, TypeError, IndexError) as exc:
            from .ui_ai import ai_error_message
            message = QMessageBox(self)
            message.setWindowTitle(self.tr("error"))
            message.setIcon(QMessageBox.Critical)
            message.setTextFormat(Qt.PlainText)
            message.setText(ai_error_message(exc, self.lang))
            message.exec()
    def advanced(self):
        from .ui_settings import show_settings
        show_settings(self)

    def open_tuning(self):
        from .ui_settings import show_tuning
        show_tuning(self)

    def save_profile(self):
        from PySide6.QtWidgets import QInputDialog
        name,ok=QInputDialog.getText(self,self.tr("save_profile"),self.localized("اسم الإعدادات", "Settings name"))
        if ok: self.store.save_profile(name,self.settings,self.selected_refs); self.refresh_profiles()
    def dragEnterEvent(self,event):
        if event.mimeData().hasUrls(): event.acceptProposedAction()
    def dropEvent(self,event):
        urls=event.mimeData().urls()
        if urls and urls[0].isLocalFile(): self.import_path(urls[0].toLocalFile())
    def closeEvent(self,event):
        if self.busy:
            event.ignore()
            return
        if self.recorder is not None: self.stop_recording(load=False)
        self.player.stop()
        self.player.setSource(QUrl())
        self.player.deleteLater()
        directory = self.preview_directory
        def cleanup(attempt=0):
            directory.cleanup()
            if Path(directory.name).exists() and attempt < 30:
                QTimer.singleShot(100, lambda: cleanup(attempt + 1))
        QTimer.singleShot(0, cleanup)
        super().closeEvent(event)


def main():
    if sys.platform == "win32":
        from ctypes import windll
        windll.shell32.SetCurrentProcessExplicitAppUserModelID("JABALStudio.Desktop")

    app=QApplication(sys.argv); app.setApplicationName("JABAL Studio")
    from . import __version__
    app.setApplicationVersion(__version__)
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().with_name("assets") / "jabal.ico")))
    root=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parents[2]))
    font_path=root/"assets"/"fonts"/"NotoSansArabic.ttf"
    font_id=QFontDatabase.addApplicationFont(str(font_path))
    if font_id>=0:
        app.setFont(QFont(QFontDatabase.applicationFontFamilies(font_id)[0],11))
    window=Window(); window.show(); sys.exit(app.exec())


if __name__=="__main__": main()
