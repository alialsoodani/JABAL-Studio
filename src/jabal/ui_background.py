"""A small, transactional background audition dialog for an enhanced recording."""
from pathlib import Path
import tempfile

import numpy as np
import soundfile as sf
from PySide6.QtCore import QSignalBlocker, QTimer, Qt, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (QAbstractSpinBox, QComboBox, QDialog, QFileDialog,
    QHBoxLayout, QLabel, QLineEdit, QProgressBar, QTabWidget, QVBoxLayout, QWidget)

from .background import ASSETS, BackgroundChoice, library, mix_background
from .core import read_audio
from .main import WheelSafeSlider, WheelSafeSpinBox, transport_icon
from .ui_theme import STYLE, label


def error_message(detail, language):
    messages = {
        "format": ("للمزج، استخدم تسجيلًا وخلفيةً بقناة واحدة أو ستيريو وبمعدل صوت صالح.",
                   "For mixing, use valid mono or stereo audio for both the recording and background."),
        "silent": ("الصوت أو الخلفية صامت أو منخفض جدًا للموازنة. اختر مقطعًا مسموعًا.",
                   "The voice or background is silent or too quiet to balance. Choose audible audio."),
        "mode": ("إضافة الخلفية غير متاحة لتلاوة القرآن الكريم.",
                 "Background audio is unavailable for Quran recitation."),
    }
    pair = messages.get(detail, ("تعذّر تجهيز الخلفية. تأكد من الملف وصلاحية قراءته ثم أعد المحاولة.",
                                 "Could not prepare the background. Check the file and read access, then try again."))
    return pair[language == "en"]


class BackgroundDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.w = window
        self.t = t = window.localized
        self.voice = window.processed
        self.mode = window.settings.mode
        self.working = False
        self.result = None
        self.candidate = None
        self.decoded = None
        self.paths = []
        self.temporary = tempfile.TemporaryDirectory(prefix="jabal-background-", ignore_cleanup_errors=True)
        self.render_id = 0
        self.disposed = False
        self.setObjectName("backgroundDialog")
        self.setWindowTitle(t("إضافة خلفية", "Add background"))
        self.setLayoutDirection(window.layoutDirection())
        self.setStyleSheet(STYLE)  # Same shared stylesheet as the existing dialogs.
        self.setMinimumSize(820, 620)
        self.resize(940, 640)
        outer = QVBoxLayout(self)
        outer.setSpacing(10)
        outer.addWidget(label(t("خلفية لصوتك", "A background for your voice"), "title"))
        outer.addWidget(label(t("يوازن جبل الخلفية ويخفضها أثناء الكلام. استمع قبل إضافتها إلى النتيجة.",
                                "JABAL balances the background and lowers it during speech. Listen before adding it to the result."), "muted", True))
        self.editor = QWidget()
        body = QVBoxLayout(self.editor)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(10)
        self.tabs = QTabWidget()
        self.tabs.setAccessibleName(t("مصدر الخلفية", "Background source"))
        built_in = QWidget()
        built_lay = QVBoxLayout(built_in)
        self.tracks = QComboBox()
        self.tracks.setAccessibleName(t("الخلفية من المكتبة", "Library background"))
        self.tracks.addItem(t("اختر خلفية…", "Choose a background…"), None)
        self.entries = library()
        for entry in self.entries:
            self.tracks.addItem(entry[window.lang], str(ASSETS / entry["file"]))
        built_lay.addWidget(self.tracks)
        self.description = label(t("مقاطع أصلية مضمّنة، بلا إيقاع. يمكنك استخدامها في تسجيلاتك.",
                                    "Original bundled tracks without a beat, available for use in your recordings."), "muted", True)
        self.description.setMinimumHeight(45)
        built_lay.addWidget(self.description)
        self.tabs.addTab(built_in, t("مكتبة جبل", "JABAL library"))
        imported = QWidget()
        import_lay = QVBoxLayout(imported)
        import_row = QHBoxLayout()
        self.file = QLineEdit()
        self.file.setReadOnly(True)
        self.file.setLayoutDirection(Qt.LeftToRight)
        self.file.setAccessibleName(t("ملف الخلفية", "Background file"))
        self.file.setPlaceholderText(t("لم يُختر ملف بعد", "No file selected"))
        import_row.addWidget(self.file, 1)
        self.import_button = window.button(t("استيراد خلفية…", "Import background…"), self.import_file)
        import_row.addWidget(self.import_button)
        import_lay.addLayout(import_row)
        import_lay.addWidget(label(t("اختر مقطعًا تملك حق استخدامه. يبقى الملف على جهازك دون تعديل.",
                                     "Choose audio you have permission to use. Its file stays on your computer, unchanged."), "muted", True))
        self.tabs.addTab(imported, t("ملف من الجهاز", "Local file"))
        self.tabs.ensurePolished()
        self.tabs.setMinimumHeight(max(built_in.minimumSizeHint().height(),
                                       imported.minimumSizeHint().height())
                                   + self.tabs.tabBar().sizeHint().height() + 8)
        body.addWidget(self.tabs)
        strength_row = QHBoxLayout()
        caption = label(t("قوة الخلفية", "Background strength"))
        self.strength = WheelSafeSlider(Qt.Horizontal)
        self.strength.setProperty("fillFromRight", window.lang == "ar")
        self.strength.setRange(0, 100)
        self.strength.setValue(50)
        self.strength.setAccessibleName(caption.text())
        self.number = WheelSafeSpinBox()
        self.number.setRange(0, 100)
        self.number.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.number.setMinimumWidth(66)
        self.number.setLayoutDirection(Qt.RightToLeft)
        self.number.setAlignment(Qt.AlignCenter)
        self.number.setAccessibleName(caption.text())
        self.number.setValue(50)
        self.strength.valueChanged.connect(self.number.setValue)
        self.number.valueChanged.connect(self.strength.setValue)
        self.reset = window.button(t("استعادة المقترح", "Reset to suggested"), lambda: self.strength.setValue(50))
        for item, stretch in ((caption, 0), (self.strength, 1), (self.number, 0), (self.reset, 0)):
            strength_row.addWidget(item, stretch)
        caption.setBuddy(self.strength)
        body.addLayout(strength_row)
        body.addWidget(label(t("تلقائيًا: حضور خفيف وعودة ناعمة للشعر؛ خلفية أخف للمحاضرات والحوار.",
                                "Automatic: a gentle bed and smooth return for poetry; a quieter bed for lectures and dialogue."), "muted", True))
        outer.addWidget(self.editor)
        outer.addStretch(1)
        self.player = QMediaPlayer(self)
        self.output = QAudioOutput(self)
        self.output.setVolume(window.audio_out.volume())
        self.player.setAudioOutput(self.output)
        preview_row = QHBoxLayout()
        self.listen = QComboBox()
        self.listen.addItems(t(("الصوت مع الخلفية", "الصوت فقط", "الخلفية الأصلية"),
                               ("Voice with background", "Voice only", "Background source")))
        self.listen.setAccessibleName(t("معاينة", "Preview"))
        preview_row.addWidget(self.listen, 1)
        self.play = window.button(window.tr("play"), self.play_pause, icon="play")
        window.stabilize_button(self.play, window.tr("pause"))
        self.stop = window.button(window.tr("stop"), self.stop_playback, icon="stop")
        preview_row.addWidget(self.play)
        preview_row.addWidget(self.stop)
        outer.addLayout(preview_row)
        seek_row = QHBoxLayout()
        self.seek = WheelSafeSlider(Qt.Horizontal)
        self.seek.setLayoutDirection(Qt.LeftToRight)
        self.seek.setAccessibleName(window.tr("seek"))
        self.clock = label("00:00 / 00:00", "mini")
        self.clock.setLayoutDirection(Qt.LeftToRight)
        seek_row.addWidget(self.seek, 1)
        seek_row.addWidget(self.clock)
        outer.addLayout(seek_row)
        self.notice = label(t("اختر خلفية، ثم اضغط «تشغيل» لمعاينتها.",
                              "Choose a background, then select Play to preview it."), "muted", True)
        self.notice.setTextFormat(Qt.PlainText)
        self.notice.setMinimumHeight(42)
        outer.addWidget(self.notice)
        outer.addWidget(label(t("يبدأ المقطع من أوله، ويتكرر بنعومة عند الحاجة ضمن مدة التسجيل. لا تُضاف مقدمة أو خاتمة.",
                                "Starts at the beginning and loops smoothly when needed, within the recording's duration. No intro or outro is added."), "mini", True))
        footer = QHBoxLayout()
        self.remove = window.button(t("إزالة الخلفية", "Remove background"), self.remove_background)
        self.remove.setVisible(window.background_choice is not None)
        footer.addWidget(self.remove)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setFixedWidth(90)
        self.progress.setTextVisible(False)
        self.progress.hide()
        footer.addWidget(self.progress)
        footer.addStretch()
        self.cancel = window.button(window.tr("cancel"), self.reject)
        self.apply = window.button(t("إضافة إلى النتيجة", "Add to result"), self.apply_background, True)
        footer.addWidget(self.cancel)
        footer.addWidget(self.apply)
        outer.addLayout(footer)
        for item in self.findChildren(QLabel):
            item.setContentsMargins(2, 1, 2, 1)
        for button in self.findChildren(type(self.apply)):
            button.setAutoDefault(False)
        self.player.playbackStateChanged.connect(self.update_transport)
        self.player.positionChanged.connect(self.update_position)
        self.player.durationChanged.connect(self.update_position)
        self.player.errorOccurred.connect(lambda *args: self.notice.setText(t(
            "تعذّر تشغيل المعاينة. جرّب إعادة تجهيزها أو اختر ملفًا آخر.",
            "Could not play the preview. Try preparing it again or choose another file.")))
        self.seek.sliderMoved.connect(self.player.setPosition)
        self.tracks.currentIndexChanged.connect(self.track_changed)
        self.tabs.currentChanged.connect(self.invalidate)
        self.strength.valueChanged.connect(self.invalidate)
        self.listen.currentIndexChanged.connect(self.change_listen)
        old = window.background_choice
        if old:
            index = self.tracks.findData(old.path)
            if index >= 1:
                self.tracks.setCurrentIndex(index)
            else:
                self.file.setText(old.path)
                self.tabs.setCurrentIndex(1)
            self.strength.setValue(old.strength)
            self.decoded = old
            self.candidate, self.result = old, window.background_result
        self.refresh_buttons()

    def selected_path(self):
        return self.tracks.currentData() if self.tabs.currentIndex() == 0 else self.file.text()

    def refresh_buttons(self):
        selected = bool(self.selected_path())
        self.apply.setEnabled(selected and not self.working)
        self.play.setEnabled(selected and not self.working)

    def track_changed(self):
        index = self.tracks.currentIndex() - 1
        if index >= 0:
            self.description.setText(self.entries[index]["description_" + self.w.lang])
        self.invalidate()

    def invalidate(self, *args):
        self.player.stop()
        self.player.setSource(QUrl())
        self.result = None
        self.paths = []
        self.notice.setText(self.t("اضغط «تشغيل» لسماع الاختيار الحالي. تُضاف الخلفية عند اعتمادها فقط.",
                                   "Select Play to hear this choice. The background is added only when you apply it."))
        self.refresh_buttons()

    def import_file(self):
        path, _ = QFileDialog.getOpenFileName(self, self.t("استيراد خلفية", "Import background"), "",
                                             "Audio (*.wav *.mp3 *.flac *.m4a *.aac);;All files (*)")
        if path:
            self.file.setText(path)
            self.file.setToolTip(path)
            self.invalidate()

    def set_working(self, value):
        self.working = value
        self.editor.setEnabled(not value)
        self.listen.setEnabled(not value)
        self.stop.setEnabled(not value)
        self.seek.setEnabled(not value)
        self.remove.setEnabled(not value)
        self.cancel.setEnabled(not value)
        self.progress.setVisible(value)
        self.refresh_buttons()

    def render(self, *, apply=False):
        if self.working or self.w.busy or not self.selected_path():
            return
        self.player.stop()
        self.player.setSource(QUrl())
        self.set_working(True)
        self.notice.setText(self.t("جارٍ تجهيز الموازنة والخفض التلقائي…", "Preparing balance and automatic ducking…"))
        path, strength = self.selected_path(), self.strength.value()
        title = self.tracks.currentText() if self.tabs.currentIndex() == 0 else Path(path).name
        cached = self.decoded
        voice, sr, mode, ceiling = self.voice, self.w.sr, self.mode, self.w.settings.limiter_db
        folder = Path(self.temporary.name)
        self.render_id += 1
        render_id = self.render_id

        def work():
            audio, rate = (cached.audio, cached.sample_rate) if cached and cached.path == path else read_audio(path)
            choice = BackgroundChoice(audio, rate, title, path, strength)
            result = mix_background(voice, sr, choice, mode, ceiling)
            # A decoder may retain the previous file briefly after stop/unload.
            paths = [folder / f"preview-{render_id}-{i}.wav" for i in range(3)]
            sf.write(paths[0], result.audio, sr, subtype="PCM_24")
            sf.write(paths[1], voice, sr, subtype="PCM_24")
            solo = audio * min(1., .65 / max(float(np.max(np.abs(audio))), 1e-9))
            sf.write(paths[2], solo, rate, subtype="PCM_24")
            return choice, result, paths

        def done(value):
            self.set_working(False)
            if self.w.processed is not voice or self.w.settings.mode != mode:
                self.notice.setText(self.t("تغيّر التسجيل. أغلق النافذة وأعد فتحها.", "The recording changed. Close and reopen this dialog."))
                return
            self.candidate, self.result, self.paths = value
            self.decoded = self.candidate
            if apply:
                self.apply_background()
            else:
                self.notice.setText(self.t("هذه معاينة فقط. استمع إلى وضوح الكلام، ثم أضف الخلفية إلى النتيجة.",
                                           "Preview only. Check speech clarity, then add the background to the result."))
                self.change_listen()
                self.player.play()

        def failed(detail):
            self.set_working(False)
            self.notice.setText(error_message(detail, self.w.lang))
            self.notice.setToolTip(detail)

        self.w.run_task(work, done, self.notice.text(), on_error=failed)

    def apply_background(self):
        if self.working or self.w.busy:
            return
        if self.result is None:
            self.render(apply=True)
            return
        if self.w.processed is self.voice and self.w.settings.mode == self.mode != "quran":
            self.player.stop()
            self.w.set_background(self.candidate, self.result)
            self.accept()

    def remove_background(self):
        if not self.working:
            self.player.stop()
            self.w.set_background(None, None)
            self.accept()

    def change_listen(self):
        self.player.stop()
        if self.paths:
            self.player.setSource(QUrl.fromLocalFile(str(self.paths[self.listen.currentIndex()])))
            if self.listen.currentIndex() == 2:
                self.notice.setText(self.t("تسمع ملف الخلفية قبل المزج. اختر «الصوت مع الخلفية» لمراجعة القوة والخفض التلقائي.",
                                           "You are hearing the background source. Choose Voice with background to review its strength and ducking."))
            else:
                self.notice.setText(self.t("هذه معاينة فقط. استمع إلى وضوح الكلام، ثم أضف الخلفية إلى النتيجة.",
                                           "Preview only. Check speech clarity, then add the background to the result."))

    def play_pause(self):
        if self.working:
            return
        if not self.paths:
            self.render()
        elif self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def stop_playback(self):
        self.player.stop()
        self.player.setPosition(0)

    def update_transport(self, state):
        playing = state == QMediaPlayer.PlayingState
        self.play.setText(self.w.tr("pause" if playing else "play"))
        self.play.setIcon(transport_icon("pause" if playing else "play"))
        self.play.setAccessibleName(self.play.text())

    def update_position(self, *args):
        with QSignalBlocker(self.seek):
            self.seek.setRange(0, self.player.duration())
            self.seek.setValue(self.player.position())
        self.clock.setText(f"{self.w.format_time(self.player.position())} / {self.w.format_time(self.player.duration())}")

    def reject(self):
        if not self.working:
            if not self.disposed:
                self.player.stop()
            super().reject()

    def closeEvent(self, event):
        if self.working:
            event.ignore()
        else:
            if not self.disposed:
                self.player.stop()
            super().closeEvent(event)

    def dispose(self):
        if self.disposed or self.working:
            return
        self.disposed = True
        self.player.stop()
        self.player.setSource(QUrl())
        self.player.deleteLater()
        # Defer until Qt has destroyed the decoder and released Windows handles.
        temporary = self.temporary
        def cleanup(attempt=0):
            temporary.cleanup()
            if Path(temporary.name).exists() and attempt < 30:
                QTimer.singleShot(100, lambda: cleanup(attempt + 1))
        QTimer.singleShot(0, cleanup)
