"""Advanced settings, saved processing profiles, and reference management."""
from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import Qt, QUrl
from PySide6.QtWidgets import (
    QAbstractSpinBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout,
    QInputDialog, QLabel, QListWidget, QListWidgetItem, QMessageBox,
    QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

from .core import DEFAULTS, EQ_FREQUENCIES, Settings
from .ui_theme import STYLE, help_button, label


COPY = {
    "ar": {"title":"الإعدادات المتقدمة", "profiles":"الإعدادات المحفوظة", "profiles_help":"هذه إعدادات معالجة، وليست ملفات صوتية.", "audio":"الصوت والتسجيل", "refs":"المراجع", "mic":"الميكروفون", "refresh":"تحديث الأجهزة", "save":"حفظ جديد", "load":"تحميل", "rename":"إعادة تسمية", "duplicate":"نسخ", "delete":"حذف", "reset":"استعادة الافتراضي", "import_json":"استيراد ملف JSON", "preview":"استماع", "manage":"إدارة المراجع", "close":"تطبيق وإغلاق", "privacy":"التسجيلات لا تُرفع تلقائياً. خيارات الميكروفون والمعالجة تبقى محلية.", "confirm_delete":"حذف الإعدادات المحفوظة المحددة؟"},
    "en": {"title":"Advanced settings", "profiles":"Saved settings", "profiles_help":"These are processing settings, not audio files.", "audio":"Audio and recording", "refs":"References", "mic":"Microphone", "refresh":"Refresh devices", "save":"Save new", "load":"Load", "rename":"Rename", "duplicate":"Duplicate", "delete":"Delete", "reset":"Restore defaults", "import_json":"Import JSON file", "preview":"Preview", "manage":"Manage references", "close":"Apply and close", "privacy":"Recordings are never uploaded automatically. Audio controls remain local.", "confirm_delete":"Delete the selected saved settings?"},
}


def _button(w,text,fn,primary=False):
    b = w.button(text,fn,primary)
    b.setAccessibleName(text)
    return b


def show_settings(w):
    copy = COPY[w.lang]
    dlg = QDialog(w)
    title = w.localized("إعدادات التطبيق", "App settings")
    dlg.setWindowTitle(title)
    dlg.setLayoutDirection(Qt.RightToLeft if w.lang=="ar" else Qt.LeftToRight)
    dlg.setWindowFlag(Qt.WindowMaximizeButtonHint)
    dlg.resize(1000, 610)
    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18,16,18,16)
    lay.addWidget(label(title,"title"))
    tabs = QTabWidget()
    lay.addWidget(tabs,1)
    from PySide6.QtWidgets import QLineEdit, QFileDialog
    export_page = QWidget()
    export_lay = QVBoxLayout(export_page)
    export_lay.addWidget(label(w.localized("مجلد التصدير الافتراضي", "Default export folder"), "section"))
    folder_row = QHBoxLayout()
    folder = QLineEdit(w.output_folder)
    folder.setLayoutDirection(Qt.LeftToRight)
    folder.setReadOnly(True)
    folder.setAccessibleName(w.tr("select_output"))
    folder_row.addWidget(folder, 1)

    def choose_folder():
        path = QFileDialog.getExistingDirectory(dlg, w.tr("select_output"), w.output_folder)
        if path:
            w.set_output_folder(path)
            folder.setText(w.output_folder)

    folder_row.addWidget(_button(w, w.localized("اختيار مجلد…", "Choose folder…"), choose_folder))
    export_lay.addLayout(folder_row)
    export_lay.addStretch()
    tabs.addTab(export_page, w.tr("output"))

    profile_page = QWidget()
    profile_lay = QVBoxLayout(profile_page)
    profile_lay.addWidget(label(copy["profiles"],"section"))
    profile_lay.addWidget(label(copy["profiles_help"],"muted"))
    profiles = QListWidget()
    profile_lay.addWidget(profiles,1)
    def refresh_profiles():
        profiles.clear()
        for item in w.store.profiles():
            row = QListWidgetItem(item["name"])
            row.setData(Qt.UserRole,item["id"])
            profiles.addItem(row)
        w.refresh_profiles()
    def selected_profile():
        row = profiles.currentItem()
        if row is None:
            return None
        return next((p for p in w.store.profiles() if p["id"]==row.data(Qt.UserRole)),None)
    def save_new():
        w.save_profile()
        refresh_profiles()
    def act(kind):
        item = selected_profile()
        if not item:
            return
        if kind == "load":
            w.apply_settings(Settings.from_dict(item["settings"]))
            sync_audio_controls()
        elif kind == "delete":
            if QMessageBox.question(dlg,copy["delete"],copy["confirm_delete"]) == QMessageBox.Yes:
                w.store.delete_profile(item["id"])
        else:
            suggested = item["name"] + (" copy" if kind=="duplicate" else "")
            name,ok = QInputDialog.getText(dlg,copy[kind],copy[kind],text=suggested)
            if ok and name.strip():
                w.store.save_profile(name,Settings.from_dict(item["settings"]),item["references"],item["notes"],None if kind=="duplicate" else item["id"])
        refresh_profiles()
    profile_actions = QHBoxLayout()
    profile_actions.addWidget(_button(w,copy["save"],save_new))
    for key in ("load","rename","duplicate","delete"):
        profile_actions.addWidget(_button(w,copy[key],lambda _,k=key:act(k)))
    profile_lay.addLayout(profile_actions)
    profile_extra = QHBoxLayout()
    def reset():
        w.apply_settings(DEFAULTS[w.settings.mode])
        sync_audio_controls()
    def import_json():
        w.import_ai()
        sync_audio_controls()
    profile_extra.addWidget(_button(w,copy["reset"],reset))
    profile_extra.addWidget(_button(w,copy["import_json"],import_json))
    profile_lay.addLayout(profile_extra)
    refresh_profiles()
    tabs.addTab(profile_page,copy["profiles"])

    audio_page = QWidget()
    audio_form = QFormLayout(audio_page)
    mic = QComboBox()
    def refresh_mics():
        current = mic.currentText()
        w.refresh_microphones()
        mic.clear()
        for i in range(w.mic.count()):
            mic.addItem(w.mic.itemText(i),i)
        found = mic.findText(current)
        mic.setCurrentIndex(found if found>=0 else w.mic.currentIndex())
    for i in range(w.mic.count()):
        mic.addItem(w.mic.itemText(i),i)
    mic.setCurrentIndex(w.mic.currentIndex())
    mic_row = QHBoxLayout()
    mic_row.addWidget(mic,1)
    mic_row.addWidget(_button(w,copy["refresh"],refresh_mics))
    audio_form.addRow(copy["mic"],mic_row)
    hum = QComboBox()
    hum.addItems(["Off","50 Hz","60 Hz"])
    hum.setCurrentIndex((0,50,60).index(w.settings.hum_hz))
    audio_form.addRow(w.tr("hum"),hum)
    ratio = QDoubleSpinBox()
    ratio.setRange(1,4); ratio.setSingleStep(.1); ratio.setValue(w.settings.compressor_ratio)
    ratio.setButtonSymbols(QAbstractSpinBox.NoButtons)
    audio_form.addRow(w.tr("ratio"),ratio)
    limit = QDoubleSpinBox()
    limit.setRange(-6,-.5); limit.setSingleStep(.1); limit.setValue(w.settings.limiter_db)
    limit.setButtonSymbols(QAbstractSpinBox.NoButtons)
    audio_form.addRow(w.tr("limiter"),limit)
    def sync_audio_controls():
        hum.setCurrentIndex((0,50,60).index(w.settings.hum_hz))
        ratio.setValue(w.settings.compressor_ratio)
        limit.setValue(w.settings.limiter_db)
    tabs.addTab(audio_page,copy["audio"])

    ref_page = QWidget()
    ref_lay = QVBoxLayout(ref_page)
    refs = QListWidget()
    ref_lay.addWidget(refs,1)
    def refresh_refs():
        refs.clear()
        for item in w.store.references():
            row = QListWidgetItem(item["name"])
            row.setData(Qt.UserRole,item["id"])
            refs.addItem(row)
    refresh_refs()
    ref_actions = QHBoxLayout()
    def preview():
        row = refs.currentItem()
        if row is None: return
        item = next(r for r in w.store.references() if r["id"]==row.data(Qt.UserRole))
        w.player.setSource(QUrl.fromLocalFile(item["path"]))
        w.player.play()
    ref_actions.addWidget(_button(w,copy["preview"],preview))
    def add_ref():
        w.add_reference(dlg)
        refresh_refs()
    ref_actions.addWidget(_button(w, w.tr("add_ref"), add_ref))
    def manage():
        w.manage_references()
        refresh_refs()
    ref_actions.addWidget(_button(w,copy["manage"],manage))
    ref_lay.addLayout(ref_actions)
    tabs.addTab(ref_page,copy["refs"])

    lay.addWidget(label(copy["privacy"],"muted",True))
    def close():
        if mic.currentData() is not None:
            w.mic.setCurrentIndex(mic.currentData())
        updated = replace(w.settings,hum_hz=(0,50,60)[hum.currentIndex()],compressor_ratio=ratio.value(),limiter_db=limit.value())
        if updated != w.settings:
            w.apply_settings(updated, reference=w.reference_mode)
        dlg.accept()
    lay.addWidget(_button(w,copy["close"],close,True))
    dlg.setStyleSheet(STYLE + "QListWidget { background:#10202B; border:1px solid #365063; border-radius:8px; }")
    dlg.exec()


def show_tuning(w):
    from PySide6.QtWidgets import QGridLayout
    from .main import WheelSafeSlider
    from .ui_build import CONTROL_ORDER, add_sound_control, show_sound_help

    t = w.localized
    dlg = QDialog(w)
    dlg.setLayoutDirection(w.layoutDirection())
    dlg.setWindowTitle(t("الضبط المتقدم", "Advanced tuning"))
    dlg.resize(890, 560)
    outer = QVBoxLayout(dlg)
    outer.setContentsMargins(20, 16, 20, 16)
    heading = QHBoxLayout()
    heading.addWidget(label(dlg.windowTitle(), "title"))
    heading.addStretch()
    heading.addWidget(help_button(t("شرح أدوات الصوت", "Sound control help"), lambda: show_sound_help(w, dlg)))
    outer.addLayout(heading)
    tabs = QTabWidget()
    outer.addWidget(tabs, 1)
    eq = QWidget()
    eq.setLayoutDirection(Qt.LeftToRight)
    rails = QHBoxLayout(eq)
    rails.setContentsMargins(20, 18, 20, 18)
    bands = []
    for frequency, value in zip(EQ_FREQUENCIES, w.settings.eq_db):
        column = QVBoxLayout()
        db = label(f"{value:+d} dB" if value else "0 dB")
        db.setAlignment(Qt.AlignCenter)
        column.addWidget(db)
        band = WheelSafeSlider(Qt.Vertical)
        band.setObjectName("eqBand")
        band.setRange(-12, 12)
        band.setValue(value)
        band.setAccessibleName(f"{frequency} Hz")
        band.valueChanged.connect(lambda gain, text=db: text.setText(f"{gain:+d} dB" if gain else "0 dB"))
        column.addWidget(band, 1, Qt.AlignHCenter)
        hz = label(f"{frequency / 1000:g} kHz" if frequency >= 1000 else f"{frequency} Hz", "mini")
        hz.setAlignment(Qt.AlignCenter)
        column.addWidget(hz)
        rails.addLayout(column, 1)
        bands.append(band)
    tabs.addTab(eq, t("معادل الترددات", "Equalizer"))
    tone = QWidget()
    controls = QGridLayout(tone)
    controls.setContentsMargins(18, 18, 18, 18)
    controls.setSpacing(16)
    tone_sliders = {}
    tone_keys = [key for key in CONTROL_ORDER if key not in w.sliders]
    for index, key in enumerate(tone_keys):
        cell = QVBoxLayout()
        tone_sliders[key] = add_sound_control(w, cell, key, initial=getattr(w.settings, key))
        controls.addLayout(cell, index // 2, index % 2)
    tabs.addTab(tone, t("طابع الصوت", "Voice tone"))
    actions = QHBoxLayout()
    actions.addStretch()
    actions.addWidget(_button(w, w.tr("cancel"), dlg.reject))
    actions.addWidget(_button(w, w.tr("ai_apply"), dlg.accept, True))
    outer.addLayout(actions)
    dlg.setStyleSheet(STYLE)
    if dlg.exec() == QDialog.Accepted:
        tone_values = {key: slider.value() for key, slider in tone_sliders.items()}
        w.update_processing_settings(replace(w.settings, eq_db=tuple(band.value() for band in bands), **tone_values))
