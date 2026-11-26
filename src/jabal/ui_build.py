"""Main PySide6 Widgets layout for JABAL Studio."""
from __future__ import annotations

from pathlib import Path

from . import __version__

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QAbstractSpinBox, QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QLayout, QLineEdit,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
    QVBoxLayout, QWidget, QFrame,
)

from .core import MODES
from .ui_theme import STYLE, SettingsTypeCombo, card, help_button, label


WORDS = {
    "ar": {
        "brand":"جبل ستوديو", "tag":"لصوتك حضور", "title":"حسّن تسجيلك خطوة بخطوة", "subtitle":"ابدأ بالتسجيل أو الاستيراد، ثم استمع للنتيجة قبل حفظها.",
        "settings":"الإعدادات", "mode":"نوع المحتوى", "steps":["إضافة تسجيل","تحليل وتشكيل","تحسين","استماع ومقارنة","تصدير"],
        "source":"التسجيل الأصلي", "source_hint":"اختر ملفاً صوتياً أو سجّل صوتك من الميكروفون.", "waiting":"بانتظار تسجيل", "import":"استيراد ملف", "record":"بدء التسجيل", "wave_empty":"ستظهر الموجة بعد إضافة التسجيل",
        "analysis":"تحليل التسجيل", "analysis_hint":"اعرف مستوى التسجيل قبل ضبط الصوت.", "analyze":"تحليل الصوت", "details":"التفاصيل", "duration":"المدة", "level":"المستوى", "peak":"أعلى ذروة", "noise":"الضوضاء",
        "shape":"تشكيل الصوت", "shape_hint":"غيّر القيم ثم اضغط تحسين. يمكنك إدخال قيمة دقيقة من 0 إلى 100.", "enhance":"تحسين التسجيل", "enhance_hint":"ينشئ نسخة جديدة؛ التسجيل الأصلي يبقى كما هو.",
        "reference":"مرجع صوتي ومعايرة AI", "reference_hint":"اختياري للتشكيل اليدوي، ومطلوب لمقارنة AI.", "ref_add":"إضافة مرجع", "ai":"افتح خطوات معايرة AI", "ai_disabled":"أضف التسجيل والمرجع لتفعيل AI",
        "listen":"استمع وقارن", "listen_hint":"قارن الأصل والنسخة المحسّنة قبل التصدير.", "original":"الأصل", "enhanced":"المحسّن", "match":"طابق مستوى الاستماع للمقارنة فقط", "volume":"الصوت",
        "export":"التصدير", "export_hint":"احفظ التسجيل مع تقرير JSON.", "folder":"مجلد الحفظ", "browse":"اختيار", "format":"الصيغة", "save":"تصدير التسجيل والتقرير", "open_folder":"فتح المجلد",
        "imported":"تم استيراد التسجيل · الخطوة التالية: تحليل الصوت", "analyzed":"اكتمل التحليل · اضبط الصوت ثم اضغط تحسين التسجيل", "processed":"المعالجة مكتملة · جاهز للمقارنة", "noise_low":"منخفضة", "noise_high":"مرتفعة",
        "mic_title":"اختر الميكروفون", "mic_help":"سيُحفظ التسجيل الخام محلياً ثم يُفتح في الاستوديو.", "refresh":"تحديث الأجهزة", "start":"بدء التسجيل", "cancel":"إلغاء",
    },
    "en": {
        "brand":"JABAL Studio", "tag":"Give your voice presence", "title":"Improve your recording step by step", "subtitle":"Import or record, shape the sound, then listen before saving.",
        "settings":"Settings", "mode":"Content type", "steps":["Add recording","Analyze & shape","Enhance","Listen & compare","Export"],
        "source":"Original recording", "source_hint":"Choose an audio file or record from your microphone.", "waiting":"Waiting for audio", "import":"Import file", "record":"Start recording", "wave_empty":"The waveform appears after adding audio",
        "analysis":"Recording analysis", "analysis_hint":"Check the input level before shaping the sound.", "analyze":"Analyze audio", "details":"Details", "duration":"Duration", "level":"Level", "peak":"Peak", "noise":"Noise",
        "shape":"Shape your sound", "shape_hint":"Adjust values, then Enhance. Enter any exact value from 0 to 100.", "enhance":"Enhance recording", "enhance_hint":"Creates a new result; your original stays intact.",
        "reference":"Reference and AI calibration", "reference_hint":"Optional for manual shaping; required for AI comparison.", "ref_add":"Add reference", "ai":"Open AI calibration steps", "ai_disabled":"Add your recording and a reference to enable AI",
        "listen":"Listen and compare", "listen_hint":"Compare the original and enhanced result before export.", "original":"Original", "enhanced":"Enhanced", "match":"Match listening level for comparison only", "volume":"Volume",
        "export":"Export", "export_hint":"Save audio with a JSON report.", "folder":"Save folder", "browse":"Choose", "format":"Format", "save":"Export audio and report", "open_folder":"Open folder",
        "imported":"Recording imported · next: analyze audio", "analyzed":"Analysis complete · shape the sound, then Enhance", "processed":"Enhancement complete · ready to compare", "noise_low":"Low", "noise_high":"High",
        "mic_title":"Choose microphone", "mic_help":"A raw recording is saved locally and opened in the studio.", "refresh":"Refresh devices", "start":"Start recording", "cancel":"Cancel",
    },
}

CONTROL_ORDER = ("depth","warmth","clarity","presence","dynamics","space","noise_reduction","loudness")
CONTROL_NAMES = {
    "ar": {"depth":"العمق","warmth":"الدفء","clarity":"الوضوح","presence":"حضور الصوت","dynamics":"التماسك","space":"المساحة","noise_reduction":"تقليل الضوضاء","loudness":"مستوى الصوت"},
    "en": {"depth":"Depth","warmth":"Warmth","clarity":"Clarity","presence":"Presence","dynamics":"Dynamics","space":"Room space","noise_reduction":"Noise reduction","loudness":"Output level"},
}


class ElidedLabel(QLabel):
    """Keep long filenames in a bounded row while exposing the full name."""
    def __init__(self, text=""):
        super().__init__()
        self.full_text = ""
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setText(text)

    def setText(self, text):
        self.full_text = str(text)
        self.setToolTip(self.full_text)
        self.setAccessibleName(self.full_text)
        self._refresh()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self):
        clipped = self.fontMetrics().elidedText(self.full_text, Qt.ElideMiddle, max(20,self.width()-6))
        QLabel.setText(self, clipped)


def _metric_cell(w, name, value="—"):
    cell = QVBoxLayout()
    cell.setSpacing(0)
    title = label(name,"mini")
    title.setAlignment(Qt.AlignCenter)
    data = label(value,"metric")
    data.setAlignment(Qt.AlignCenter)
    cell.addWidget(title)
    cell.addWidget(data)
    return cell, data


def _action(w, text, method, primary=False, role=None, icon=None):
    item = w.button(text,method,primary)
    item.setParent(w)
    if role:
        item.setObjectName(role)
    if icon:
        from .main import transport_icon
        item.setIcon(transport_icon(icon))
        item.setIconSize(QSize(16, 16))
    item.setAccessibleName(text)
    return item


def build_studio(w):
    from .main import DropFrame, Waveform, WheelSafeSlider, MODE_NAMES

    t = w.localized
    words = WORDS[w.lang]
    root = QWidget()
    root.setObjectName("root")
    w.setCentralWidget(root)
    w.setWindowTitle(f"{w.tr('title')} {__version__}")
    w.setStyleSheet(STYLE)
    w.setLayoutDirection(Qt.RightToLeft if w.lang == "ar" else Qt.LeftToRight)
    outer = QVBoxLayout(root)
    outer.setContentsMargins(20, 14, 20, 14)
    outer.setSpacing(10)

    top = QHBoxLayout()
    top.addWidget(label(words["brand"], "brand"))
    top.addStretch()
    w.lang_button = _action(w, w.tr("language"), w.toggle_language)
    top.addWidget(w.lang_button)
    w.settings_button = _action(w, t("إعدادات التطبيق", "App settings"), w.advanced)
    top.addWidget(w.settings_button)
    outer.addLayout(top)

    columns = QHBoxLayout()
    columns.setSpacing(12)
    outer.addLayout(columns, 1)
    source = DropFrame()
    source.setObjectName("card")
    source.dropped.connect(w.import_path)
    source_lay = QVBoxLayout(source)
    source_lay.setContentsMargins(15, 12, 15, 12)
    source_lay.setSpacing(7)
    columns.addWidget(source, 7)

    file_row = QHBoxLayout()
    file_row.addWidget(label(t("التسجيل", "Recording"), "section"))
    file_row.addStretch()
    w.import_button = _action(w, words["import"], w.browse)
    w.record_button = _action(w, words["record"], lambda: record_action(w), icon="record")
    w.stabilize_button(w.record_button, w.record_stop_text)
    w.recording_badge = QFrame()
    w.recording_badge.setObjectName("recordingBadge")
    badge = QHBoxLayout(w.recording_badge)
    badge.setContentsMargins(10, 0, 10, 0)
    badge.setSpacing(8)
    dot = QLabel()
    dot.setObjectName("recordingDot")
    dot.setFixedSize(10, 10)
    badge.addWidget(dot, 0, Qt.AlignVCenter)
    w.recording_label = label(t("جارٍ التسجيل", "Recording"), "recordingLabel")
    badge.addWidget(w.recording_label)
    w.recording_elapsed = label("00:00", "recordingElapsed")
    w.recording_elapsed.setLayoutDirection(Qt.LeftToRight)
    w.recording_elapsed.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    w.recording_elapsed.setAccessibleName(t("مدة التسجيل", "Recording duration"))
    badge.addWidget(w.recording_elapsed)
    file_row.addWidget(w.import_button)
    file_row.addWidget(w.recording_badge)
    file_row.addWidget(w.record_button)
    source_lay.addLayout(file_row)
    name_row = QHBoxLayout()
    w.filename = ElidedLabel(t("لا يوجد تسجيل", "No recording yet"))
    w.filename.setObjectName("metric")
    name_row.addWidget(w.filename, 1)
    w.save_original_button = _action(w, t("حفظ التسجيل الأصلي…", "Save original recording…"), w.save_original)
    name_row.addWidget(w.save_original_button)
    source_lay.addLayout(name_row)
    w.source_hint = label("", "muted", True)
    source_lay.addWidget(w.source_hint)
    w.wave = Waveform()
    w.wave.setMinimumHeight(85)
    w.wave.setAccessibleName(w.tr("waveform"))
    source_lay.addWidget(w.wave, 1)
    w.mic = QComboBox(root)
    w.mic.hide()
    w.refresh_microphones()

    transport = QHBoxLayout()
    w.play_button = _action(w, w.tr("play"), w.play_pause, icon="play")
    w.stabilize_button(w.play_button, w.tr("pause"))
    w.stop_button = _action(w, w.tr("stop"), w.stop_playback, icon="stop")
    transport.addWidget(w.play_button)
    transport.addWidget(w.stop_button)
    transport.addStretch()
    w.play_source = QComboBox(root)
    w.play_source.addItems([w.tr("original_full"), w.tr("enhanced_full")])
    w.play_source.hide()
    w.play_source.currentIndexChanged.connect(w.switch_playback)
    w.original_button = _action(w, words["original"], lambda: w.play_source.setCurrentIndex(0), role="segment")
    w.enhanced_button = _action(w, t("النتيجة", "Enhanced"), lambda: w.play_source.setCurrentIndex(1), role="segment")
    transport.addWidget(w.original_button)
    transport.addWidget(w.enhanced_button)
    source_lay.addLayout(transport)
    timeline = QWidget()
    timeline.setLayoutDirection(Qt.LeftToRight)
    timeline_row = QHBoxLayout(timeline)
    timeline_row.setContentsMargins(0, 0, 0, 0)
    w.seek = WheelSafeSlider(Qt.Horizontal)
    w.seek.setLayoutDirection(Qt.LeftToRight)
    w.seek.setRange(0, 0)
    w.seek.setFixedHeight(20)
    w.seek.valueChanged.connect(w.player.setPosition)
    w.seek.setAccessibleName(w.tr("seek"))
    timeline_row.addWidget(w.seek, 1)
    w.time_label = label("00:00 / 00:00", "mini")
    timeline_row.addWidget(w.time_label)
    source_lay.addWidget(timeline)
    monitor = QHBoxLayout()
    w.match_level = QCheckBox(t("وحّد مستوى الاستماع للمقارنة", "Match volume for comparison"))
    w.match_level.setToolTip(w.tr("match_explain"))
    w.match_level.setChecked(True)
    w.match_level.toggled.connect(w.switch_playback)
    monitor.addWidget(w.match_level)
    monitor.addStretch()
    volume_name = t("صوت الاستماع", "Playback volume")
    monitor.addWidget(label(volume_name, "mini"))
    w.volume_slider = WheelSafeSlider(Qt.Horizontal)
    w.volume_slider.setProperty("fillFromRight", w.lang == "ar")
    w.volume_slider.setFixedSize(105, 20)
    w.volume_slider.setRange(0, 100)
    w.volume_slider.setValue(round(w.audio_out.volume() * 100))
    w.volume_slider.setAccessibleName(volume_name)
    w.volume_slider.valueChanged.connect(lambda value: w.audio_out.setVolume(value / 100))
    monitor.addWidget(w.volume_slider)
    source_lay.addLayout(monitor)

    right = QWidget()
    right.setObjectName("soundWorkspace")
    side = QVBoxLayout(right)
    side.setSizeConstraint(QLayout.SetMinimumSize)
    side.setContentsMargins(0, 0, 0, 0)
    side.setSpacing(10)
    columns.addWidget(right, 5)
    analysis, analysis_lay = card()
    w.analysis_actions = QGridLayout()
    w.analysis_heading = label(t("تحليل التسجيل", "Analysis"), "section")
    w.analysis_actions.setColumnStretch(0, 1)
    w.analysis_actions.addWidget(w.analysis_heading, 0, 0)
    w.details_button = _action(w, t("عرض القياسات", "Measurements"), lambda: show_analysis_details(w))
    w.analyze_button = _action(w, t("تحليل التسجيل", "Analyze recording"), w.analyze_source, True)
    w.analysis_actions.addWidget(w.details_button, 0, 1)
    w.analysis_actions.addWidget(w.analyze_button, 0, 2)
    analysis_lay.addLayout(w.analysis_actions)
    w.summary = label("", "muted", True)
    analysis_lay.addWidget(w.summary)
    side.addWidget(analysis)
    w.analysis_text = QTextEdit(root)
    w.analysis_text.setReadOnly(True)
    w.analysis_text.hide()

    shape, shape_lay = card()
    shape_heading = QHBoxLayout()
    shape_heading.addWidget(label(t("ضبط الصوت", "Sound settings"), "section"))
    shape_heading.addStretch()
    shape_heading.addWidget(help_button(t("شرح أدوات الصوت", "Sound control help"), lambda: show_sound_help(w)))
    shape_lay.addLayout(shape_heading)
    w.shape_hint = label(t("أضف تسجيلاً لاختيار إعداداته.", "Add a recording to choose its settings."), "muted", True)
    shape_lay.addWidget(w.shape_hint)
    w.fields = QWidget()
    w.fields.setObjectName("soundFields")
    fields_layout = QVBoxLayout(w.fields)
    fields_layout.setSizeConstraint(QLayout.SetMinimumSize)
    fields_layout.setContentsMargins(0, 0, 0, 0)
    fields_layout.setSpacing(8)
    w.sound_scroll = QScrollArea()
    w.sound_scroll.setObjectName("soundScroll")
    w.sound_scroll.setFrameShape(QFrame.NoFrame)
    w.sound_scroll.setWidgetResizable(True)
    w.sound_scroll.setMinimumHeight(110)
    w.sound_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    w.sound_scroll.setWidget(w.fields)
    shape_lay.addWidget(w.sound_scroll, 1)
    form = QGridLayout()
    form.setHorizontalSpacing(12)
    form.setVerticalSpacing(10)
    form.setColumnStretch(1, 1)
    w.mode = QComboBox()
    w.mode.addItems(MODE_NAMES[w.lang])
    w.mode.setCurrentIndex(MODES.index(w.settings.mode))
    w.mode.currentIndexChanged.connect(w.change_mode)
    w.settings_type = SettingsTypeCombo()
    w.settings_type.setObjectName("settingsType")
    w.settings_type.setLayoutDirection(w.layoutDirection())
    w.settings_type.addItems([t("الإعدادات الافتراضية للنوع", "Defaults for recording type"),
                             t("إعدادات الذكاء الاصطناعي", "AI settings"),
                             t("تحسين بالمقارنة المرجعية", "Reference comparison")])
    w.settings_type.model().item(1).setEnabled(w.ai_settings is not None)
    w.settings_type.setCurrentIndex(2 if w.reference_mode else int(w.using_ai))
    w.settings_type.currentIndexChanged.connect(w.change_settings_type)
    for row, (caption, combo) in enumerate(((t("نوع التسجيل", "Recording type"), w.mode), (t("نوع الإعدادات", "Settings type"), w.settings_type))):
        title = label(caption)
        title.setBuddy(combo)
        combo.setAccessibleName(caption)
        form.addWidget(title, row, 0)
        form.addWidget(combo, row, 1)
    w.reference_caption = label(t("المرجع الصوتي", "Audio reference"))
    w.reference_selector = QWidget()
    reference_row = QHBoxLayout(w.reference_selector)
    reference_row.setContentsMargins(0, 0, 0, 0)
    reference_row.setSpacing(6)
    w.reference_combo = QComboBox()
    w.reference_combo.setObjectName("localReference")
    w.reference_combo.setAccessibleName(w.reference_caption.text())
    w.reference_combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    w.reference_combo.setMinimumContentsLength(8)
    w.reference_caption.setBuddy(w.reference_combo)
    reference_row.addWidget(w.reference_combo, 1)
    w.add_reference_button = _action(w, t("إضافة…", "Add…"), lambda: w.add_reference(w))
    w.add_reference_button.setAccessibleName(t("إضافة مرجع صوتي", "Add audio reference"))
    reference_row.addWidget(w.add_reference_button)
    form.addWidget(w.reference_caption, 2, 0)
    form.addWidget(w.reference_selector, 2, 1)
    fields_layout.addLayout(form)
    w.sliders = {}
    w.value_inputs = {}
    for key in ("noise_reduction", "loudness"):
        add_sound_control(w, fields_layout, key)
    w.ai_hint = label("", "mini", True)
    fields_layout.addWidget(w.ai_hint)
    w.reference_actions = QWidget()
    reference_actions = QHBoxLayout(w.reference_actions)
    reference_actions.setContentsMargins(0, 0, 0, 0)
    w.reference_details_button = help_button(t("عرض التغييرات", "View changes"), w.show_reference_changes)
    w.reference_details_button.setObjectName("helpLink")
    reference_actions.addWidget(w.reference_details_button)
    w.reference_undo_button = _action(w, t("التراجع عن التحسين المرجعي", "Undo reference enhancement"), w.undo_reference_enhancement)
    w.reference_undo_button.setObjectName("undoReference")
    reference_actions.addWidget(w.reference_undo_button)
    reference_actions.addStretch()
    shape_lay.addWidget(w.reference_actions)
    w.sound_actions = QGridLayout()
    w.tuning_button = _action(w, t("الضبط المتقدم", "Advanced tuning"), w.open_tuning)
    w.ai_button = _action(w, w.tr("ai"), w.ai_calibration)
    w.enhance_button = _action(w, words["enhance"], w.enhance_source, True)
    w.sound_actions.addWidget(w.tuning_button, 0, 0)
    w.sound_actions.addWidget(w.ai_button, 0, 1)
    w.sound_actions.setColumnStretch(2, 1)
    w.sound_actions.addWidget(w.enhance_button, 0, 3)
    shape_lay.addLayout(w.sound_actions)
    side.addWidget(shape, 1)

    w.profile = QComboBox(root)
    w.profile.hide()
    w.refresh_profiles()
    w.profile.currentIndexChanged.connect(w.load_selected_profile)
    w.reference_combo.currentIndexChanged.connect(w.select_reference)
    w.refresh_references(w.selected_refs[0] if w.selected_refs else None)

    footer, footer_lay = card()
    stages = QHBoxLayout()
    names = t(("إضافة التسجيل", "التحليل", "الضبط والتحسين", "الاستماع والمقارنة", "التصدير"),
              ("Add recording", "Analyze", "Adjust and enhance", "Listen and compare", "Export"))
    w.step_labels = []
    for digit, name in zip(t("١٢٣٤٥", "12345"), names):
        stage = label(f"{digit}  {name}", "step")
        stage.setAlignment(Qt.AlignCenter)
        stages.addWidget(stage, 1)
        w.step_labels.append(stage)
    footer_lay.addLayout(stages)
    status_row = QHBoxLayout()
    w.status = label("", "muted", True)
    status_row.addWidget(w.status, 1)
    w.progress = QProgressBar()
    w.progress.setFixedWidth(108)
    w.progress.setMaximumHeight(12)
    w.progress.setTextVisible(False)
    w.progress.hide()
    status_row.addWidget(w.progress)
    w.background_button = _action(w, t("إضافة خلفية", "Add background"), w.add_background)
    status_row.addWidget(w.background_button)
    w.continue_button = _action(w, t("متابعة إلى التصدير", "Continue to export"), w.open_export, True)
    status_row.addWidget(w.continue_button)
    footer_lay.addLayout(status_row)
    w.export_controls = QWidget()
    export_row = QHBoxLayout(w.export_controls)
    export_row.setContentsMargins(0, 0, 0, 0)
    w.format = QComboBox()
    w.format.addItems(["WAV 24-bit", "FLAC 24-bit", "MP3 256 kbps"])
    w.format.setAccessibleName(words["format"])
    export_row.addWidget(w.format)
    w.output_dir = QLineEdit(w.output_folder)
    w.output_dir.setReadOnly(True)
    w.output_dir.setLayoutDirection(Qt.LeftToRight)
    w.output_dir.setAccessibleName(words["folder"])
    export_row.addWidget(w.output_dir, 1)
    export_row.addWidget(_action(w, t("اختيار مجلد…", "Choose folder…"), w.choose_output))
    export_row.addWidget(_action(w, words["open_folder"], w.open_output))
    w.export_report = QCheckBox(t("تصدير تقرير مبسّط", "Export a plain-language report"))
    export_row.addWidget(w.export_report)
    w.export_button = _action(w, t("تصدير التسجيل", "Export recording"), w.export, True)
    export_row.addWidget(w.export_button)
    footer_lay.addWidget(w.export_controls)
    outer.addWidget(footer)
    update_state(w)


def add_sound_control(w, layout, key, initial=None):
    from .main import CONTROL_HELP, WheelSafeSlider, WheelSafeSpinBox

    row = QHBoxLayout()
    title = label(CONTROL_NAMES[w.lang][key])
    title.setMinimumWidth(105)
    row.addWidget(title)
    slider = WheelSafeSlider(Qt.Horizontal)
    slider.setProperty("fillFromRight", w.lang == "ar")
    slider.setRange(0, 100)
    slider.setAccessibleName(title.text())
    slider.setToolTip(CONTROL_HELP[w.lang][key])
    slider.setAccessibleDescription(CONTROL_HELP[w.lang][key])
    slider.setMinimumHeight(24)
    title.setBuddy(slider)
    row.addWidget(slider, 1)
    number = WheelSafeSpinBox()
    number.setRange(0, 100)
    number.setButtonSymbols(QAbstractSpinBox.NoButtons)
    number.setAlignment(Qt.AlignCenter)
    number.setLayoutDirection(Qt.RightToLeft)
    number.setMinimumWidth(62)
    number.setAccessibleName(title.text())
    number.setToolTip(slider.toolTip())
    number.setAccessibleDescription(slider.accessibleDescription())
    row.addWidget(number)
    slider.setValue(getattr(w.settings, key) if initial is None else initial)
    number.setValue(slider.value())
    slider.valueChanged.connect(number.setValue)
    number.valueChanged.connect(slider.setValue)
    layout.addLayout(row)
    if initial is None:
        slider.valueChanged.connect(lambda value: w.slider_changed(key, value, number))
        w.sliders[key] = slider
        w.value_inputs[key] = number
    return slider


def show_sound_help(w, parent=None):
    from .main import CONTROL_HELP

    t = w.localized
    dialog = QDialog(parent or w)
    dialog.setWindowTitle(t("شرح أدوات الصوت", "Sound control help"))
    dialog.setLayoutDirection(w.layoutDirection())
    dialog.resize(730, 540)
    outer = QVBoxLayout(dialog)
    scroll = QScrollArea()
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setWidgetResizable(True)
    content, layout = card()
    for key in ("noise_reduction", "loudness", *CONTROL_ORDER[:-2]):
        row = QHBoxLayout()
        row.addWidget(label(CONTROL_NAMES[w.lang][key], "section"), 1)
        row.addWidget(label(CONTROL_HELP[w.lang][key], wrap=True), 2)
        layout.addLayout(row)
    layout.addStretch()
    scroll.setWidget(content)
    outer.addWidget(scroll, 1)
    outer.addWidget(label(t("بعد تغيير الإعدادات، اضغط «تحسين التسجيل» لسماع النتيجة الجديدة.",
                            "After changing settings, choose Enhance recording to hear the new result."), "muted", True))
    close = w.button(t("إغلاق", "Close"), dialog.accept)
    outer.addWidget(close, alignment=Qt.AlignTrailing)
    dialog.setStyleSheet(STYLE)
    dialog.exec()


def update_state(w):
    from .core import report

    t = w.localized
    source = w.audio is not None
    analyzed = w.metrics is not None
    result = w.processed is not None
    recording = w.recorder is not None
    busy = w.busy
    ready = not busy and not recording
    w.import_button.setEnabled(ready)
    w.record_button.setEnabled(not busy)
    w.recording_badge.setVisible(recording)
    w.lang_button.setEnabled(ready)
    w.settings_button.setEnabled(ready)
    w.analyze_button.setEnabled(source and not analyzed and ready)
    w.details_button.setVisible(analyzed)
    comparing = w.reference_mode and w.reference_pending
    reference_selected = w.reference_combo.currentData() is not None
    can_enhance = (reference_selected if comparing else analyzed and not result)
    w.enhance_button.setEnabled(source and can_enhance and ready)
    w.tuning_button.setEnabled(source and ready)
    w.ai_button.setEnabled(ready)
    w.fields.setVisible(source)
    w.sound_scroll.setVisible(source)
    w.fields.setEnabled(ready)
    w.shape_hint.setVisible(not source)
    w.reference_caption.setVisible(w.reference_mode)
    w.reference_selector.setVisible(w.reference_mode)
    w.reference_combo.setToolTip(w.reference_combo.currentText())
    w.reference_actions.setVisible(w.reference_mode and (w.reference_run is not None or w.reference_undo is not None))
    w.reference_actions.setEnabled(ready)
    w.reference_details_button.setVisible(w.reference_run is not None and not w.reference_pending)
    w.reference_undo_button.setVisible(w.reference_undo is not None)
    w.ai_hint.setVisible(w.height() >= 720 or w.reference_mode)
    w.filename.setVisible(not recording)
    w.source_hint.setVisible(not recording)
    w.save_original_button.setVisible(source and w.source_recorded and not recording)
    w.save_original_button.setEnabled(ready)
    for widget in (w.play_button, w.stop_button, w.original_button, w.seek):
        widget.setEnabled(source and not recording)
    w.enhanced_button.setEnabled(result and not recording and w.background_ready())
    w.match_level.setEnabled(result and not recording)
    w.continue_button.setVisible(result and not w.export_stage)
    w.continue_button.setEnabled(ready and w.background_ready())
    w.background_button.setVisible(result and w.settings.mode != "quran")
    w.background_button.setEnabled(ready)
    w.background_button.setToolTip(t("اختر خلفية أو عدّلها أو أزلها قبل التصدير.",
                                      "Choose, adjust or remove a background before export."))
    w.export_controls.setVisible(result and w.export_stage)
    w.export_controls.setEnabled(ready and w.background_ready())
    for index, button in enumerate((w.original_button, w.enhanced_button)):
        button.setCheckable(True)
        button.setChecked(source and w.play_source.currentIndex() == index)
    stage = 0 if recording else 4 if result and w.export_stage else 3 if result else 2 if analyzed else 1 if source else 0
    for i, item in enumerate(w.step_labels):
        item.setObjectName("stepActive" if i == stage else "stepDone" if i < stage else "step")
        item.setAccessibleDescription(t("المرحلة الحالية", "Current stage") if i == stage else "")
        item.style().unpolish(item)
        item.style().polish(item)
    if recording:
        w.summary.setText(t("يتاح التحليل بعد إنهاء التسجيل.", "Analysis is available when recording ends."))
        return
    if busy:
        return
    states = (
        t("استورد ملفاً أو سجّل صوتك من الميكروفون.", "Import a file or record from your microphone."),
        t("اضغط «تحليل التسجيل» للمتابعة.", "Choose Analyze recording to continue."),
        t("اختر إعداداتك، ثم اضغط «تحسين التسجيل».", "Choose your settings, then select Enhance recording."),
        t("استمع إلى الأصل والنتيجة، ثم تابع إلى التصدير.", "Compare the original and the result, then continue to export."),
        t("اختر الصيغة والمجلد. يمكنك إرفاق تقرير مبسّط.", "Choose the format and folder. You can include a plain-language report."),
    )
    if w.reference_mode and source and comparing:
        w.status.setText(t("اختر مرجعاً أو أضف واحداً للتحسين بالمقارنة المرجعية.",
                           "Choose or add a reference for comparison enhancement.") if not reference_selected else t(
                               "اضغط «تحسين التسجيل» لتحليل التسجيلين وتحسين الصوت محليًا.",
                               "Choose Enhance recording to analyze both recordings and enhance locally."))
    elif w.reference_mode and result and not w.export_stage:
        w.status.setText(t("اكتمل التحسين المرجعي. قارن الأصل والنتيجة وراجع التغييرات عند الحاجة.",
                           "Reference enhancement is complete. Compare the original and result or view the changes."))
    elif stage == 2 and w.using_ai:
        w.status.setText(t("إعدادات الذكاء الاصطناعي مفعّلة. اضغط «تحسين التسجيل» لسماع النتيجة.",
                           "AI settings are active. Choose Enhance recording to hear the result."))
    else:
        w.status.setText(states[stage])
    if result and w.settings.mode != "quran" and w.background_choice is not None:
        w.status.setText(t("الخلفية مضافة. استمع إلى المزج قبل التصدير.",
                           "Background added. Listen to the mix before exporting.") if w.background_ready() else t(
                               "الخلفية تحتاج إلى إعادة مزج. افتح «إضافة خلفية» لإعادة المحاولة أو إزالتها.",
                               "The background needs mixing again. Open Add background to retry or remove it."))
        w.background_button.setToolTip(w.background_choice.name)
    w.summary.setText(report(w.metrics, w.lang) if analyzed else t(
        "التسجيل جاهز للتحليل." if source else "أضف تسجيلاً لقياس مستواه وضجيج الخلفية.",
        "The recording is ready to analyze." if source else "Add a recording to check its level and estimated background noise.",
    ))
    w.source_hint.setText(w.tr("drop") if not source else
                          w.tr("enhanced_full") if w.play_source.currentIndex() else w.tr("original_full"))
    w.settings_type.model().item(1).setEnabled(w.ai_settings is not None)
    hint = t("أكمل المعايرة لتفعيل إعدادات الذكاء الاصطناعي.", "Complete calibration to enable AI settings.") if w.ai_settings is None else t("إعدادات الذكاء الاصطناعي جاهزة لهذا التسجيل.", "AI settings are ready for this recording.")
    if w.reference_mode:
        hint = t("يبدأ من إعدادات نوع التسجيل، ويقارن التسجيلين محليًا لضبط الصوت والمساحة. اضغط «تحسين التسجيل».",
                 "Starts from recording type defaults and compares both recordings locally to adjust tone, level, and room sound. Choose Enhance recording.") if w.reference_pending else t(
                     "الإعدادات قابلة للتعديل. اضغط «تحسين التسجيل» بعد تغييرها لسماع النتيجة الجديدة.",
                     "You can edit these settings. Choose Enhance recording after changing them to hear the new result.")
    w.settings_type.setToolTip(hint)
    w.settings_type.setAccessibleDescription(hint)
    w.ai_hint.setText(hint)


def update_metrics(w):
    update_state(w)



def show_analysis_details(w):
    if not w.metrics:
        return
    dlg = QDialog(w)
    dlg.setWindowTitle(WORDS[w.lang]["analysis"])
    dlg.resize(650,480)
    lay = QVBoxLayout(dlg)
    details = QTextEdit()
    details.setReadOnly(True)
    details.setPlainText(w.analysis_text.toPlainText())
    lay.addWidget(details)
    lay.addWidget(_action(w,w.tr("cancel"),dlg.accept))
    dlg.exec()


def record_action(w):
    if w.recorder is not None:
        w.toggle_recording()
        return
    words = WORDS[w.lang]
    dlg = QDialog(w)
    dlg.setWindowTitle(words["mic_title"])
    dlg.resize(530,220)
    lay = QVBoxLayout(dlg)
    lay.addWidget(label(words["mic_help"],"muted",True))
    device = QComboBox()
    for i in range(w.mic.count()):
        device.addItem(w.mic.itemText(i),i)
    device.setCurrentIndex(w.mic.currentIndex())
    lay.addWidget(device)
    row = QHBoxLayout()
    def refresh():
        w.refresh_microphones()
        device.clear()
        for i in range(w.mic.count()):
            device.addItem(w.mic.itemText(i),i)
    row.addWidget(_action(w,words["refresh"],refresh))
    row.addStretch()
    row.addWidget(_action(w,words["cancel"],dlg.reject))
    def start():
        if device.currentData() is not None:
            w.mic.setCurrentIndex(device.currentData())
        dlg.accept()
    row.addWidget(_action(w,words["start"],start,True))
    lay.addLayout(row)
    if dlg.exec() == QDialog.Accepted:
        w.toggle_recording()
