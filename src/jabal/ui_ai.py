"""Reference-based calibration with manual data sharing."""
from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import QSignalBlocker, Qt, QTimer
from PySide6.QtGui import QAccessible, QAccessibleAnnouncementEvent, QFontDatabase, QTextCursor
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QFileDialog, QGridLayout,
    QFrame, QHBoxLayout, QHeaderView, QLineEdit, QMenu, QPlainTextEdit, QScrollArea, QSizePolicy, QStackedLayout, QTableWidget,
    QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget,
)

from .core import EQ_FREQUENCIES, MODES, SETTINGS_PROPERTIES, SettingsValidationError, analyze, read_audio
from .storage import calibration_package, parse_ai_settings
from .ui_build import CONTROL_NAMES
from .ui_theme import STYLE, card, help_button, label


def ai_error_message(error, language):
    """Explain a rejected reply without changing or rounding its values."""
    def t(ar, en):
        return ar if language == "ar" else en

    fallback = t(
        "تعذّر فهم صيغة JSON. انسخ الرد الكامل أو كائن JSON وحده دون نقص. إذا استمرت المشكلة، اطلب من الأداة الرد بصيغة JSON فقط.",
        "Could not read JSON. Copy the complete reply or its complete JSON object. If the problem continues, ask the AI tool for JSON only.",
    )
    if not isinstance(error, SettingsValidationError):
        return fallback
    field = f"\u2066{error.field}\u2069" if language == "ar" else error.field
    names = CONTROL_NAMES[language] | {
        "mode": t("نوع التسجيل", "Recording type"), "hum_hz": t("مرشح الطنين", "Hum filter"),
        "compressor_ratio": t("نسبة الضغط", "Compression ratio"), "limiter_db": t("حد الذروة", "Peak ceiling"),
    }
    root = error.field.split("[", 1)[0]
    name = names.get(root, field)
    correction = t("اطلب من الأداة تصحيح الرد وإرسال جميع الإعدادات.",
                   "Ask the AI tool to correct the reply and include every setting.")
    fields = ", ".join(str(key)[:40] for key in error.details.get("fields", ())[:4])
    if error.reason == "json":
        return fallback
    if error.reason == "multiple":
        return t("يحتوي الرد أكثر من كائن JSON. الصق اقتراح إعدادات واحدًا فقط مع شرحه أو اطلب من الأداة ردًا واحدًا.",
                 "The reply contains multiple JSON objects. Paste one settings proposal with its explanation, or ask the AI tool for one proposal.")
    if error.reason == "wrapper":
        return t('يجب أن يحتوي الرد كائنًا واحدًا بالشكل {"settings": {...}} وبجميع الإعدادات.',
                 'The reply must contain one object shaped as {"settings": {...}} with every setting.')
    if error.reason == "missing":
        return t(f"الرد ناقص. من الحقول المطلوبة {fields}. اطلب من الأداة إرسال جميع الإعدادات، بما فيها القيم التي لم تتغير.",
                 f"The reply is incomplete. Required fields include {fields}. Ask the AI tool for every setting, including unchanged values.")
    if error.reason == "unknown":
        return t(f"يتضمن الرد حقولًا غير مدعومة مثل {fields}. {correction}",
                 f"The reply includes unsupported fields such as {fields}. {correction}")
    if error.reason == "duplicate":
        return t(f"تكرر الحقل {field} في JSON. اطلب من الأداة إرسال كل حقل مرة واحدة.",
                 f"JSON contains the field {field} more than once. Ask the AI tool to include each field once.")
    if error.reason == "object":
        return t("يجب أن تكون settings كائنًا يضم جميع الإعدادات. " + correction,
                 "settings must be an object containing every setting. " + correction)
    if root == "eq_db":
        if error.reason == "length":
            return t("المعادل eq_db يحتاج ستة أعداد صحيحة، واحدًا لكل نطاق تردد. " + correction,
                     "The eq_db equalizer needs exactly six integers, one for each frequency band. " + correction)
        index = error.details["index"]
        value = json.dumps(error.details["value"], ensure_ascii=False, default=str)[:40]
        return t(
            f"قيمة المعادل رقم {index + 1} عند {EQ_FREQUENCIES[index]} هرتز ({field}) هي {value}. يجب أن تكون عددًا صحيحًا من \u2066-12\u2069 إلى \u206612\u2069. {correction}",
            f"Equalizer value {index + 1} at {EQ_FREQUENCIES[index]} Hz ({field}) is {value}. It must be an integer from -12 to 12. {correction}",
        )
    if error.reason == "enum":
        choices = ", ".join(str(value) for value in SETTINGS_PROPERTIES[root]["enum"])
        return t(f"قيمة {name} يجب أن تكون إحدى القيم {choices}. {correction}",
                 f"{name} must be one of {choices}. {correction}")
    rule = SETTINGS_PROPERTIES.get(root)
    if rule and "minimum" in rule:
        kind = t("عددًا صحيحًا", "an integer") if rule["type"] == "integer" else t("عددًا", "a number")
        return t(f"قيمة {name} يجب أن تكون {kind} من \u2066{rule['minimum']}\u2069 إلى \u2066{rule['maximum']}\u2069. {correction}",
                 f"{name} must be {kind} from {rule['minimum']} to {rule['maximum']}. {correction}")
    return t("يجب استخدام أعداد JSON صالحة ومحدودة. " + correction,
             "Use finite JSON numbers. " + correction)


class ReplyEditor(QPlainTextEdit):
    def __init__(self, localized):
        super().__init__()
        self.localized = localized

    def insertFromMimeData(self, data):
        was_empty = self.document().isEmpty()
        super().insertFromMimeData(data)
        if was_empty:
            self.moveCursor(QTextCursor.Start)

    def contextMenuEvent(self, event):
        t = self.localized
        menu = QMenu(self)
        menu.setObjectName("aiReplyMenu")
        menu.setLayoutDirection(t(Qt.RightToLeft, Qt.LeftToRight))
        document = self.document()
        selection = self.textCursor().hasSelection()
        menu.addAction(t("تراجع", "Undo"), self.undo).setEnabled(document.isUndoAvailable())
        menu.addAction(t("إعادة", "Redo"), self.redo).setEnabled(document.isRedoAvailable())
        menu.addSeparator()
        menu.addAction(t("قص", "Cut"), self.cut).setEnabled(selection)
        menu.addAction(t("نسخ", "Copy"), self.copy).setEnabled(selection)
        paste = menu.addAction(t("لصق", "Paste"), self.paste)
        paste.setEnabled(self.canPaste())
        menu.addSeparator()
        menu.addAction(t("تحديد الكل", "Select all"), self.selectAll).setEnabled(not document.isEmpty())
        menu.aboutToHide.connect(menu.deleteLater)
        menu.popup(event.globalPos())


def comparison_table(name, title, headers):
    table = QTableWidget(0, len(headers))
    table.setObjectName(name)
    table.setAccessibleName(title)
    table.setHorizontalHeaderLabels(headers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    table.verticalHeader().hide()
    table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
    table.verticalHeader().setDefaultSectionSize(36)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setMinimumHeight(145)
    return table


def fill_table(table, rows):
    table.clearContents()
    table.setRowCount(len(rows))
    for row, values in enumerate(rows):
        for column, value in enumerate(values):
            text = str(value)
            if column and text.isascii() and table.layoutDirection() == Qt.RightToLeft:
                text = f"\u2066{text}\u2069"
            item = QTableWidgetItem(text)
            if column:
                item.setTextAlignment(Qt.AlignCenter)
            table.setItem(row, column, item)
    table.scrollToTop()


def measurement_rows(package, t):
    original = package["source_measurements"]
    reference = package["reference_measurements"][0]
    fields = (
        ("duration_s", t("المدة (ثانية)", "Duration (seconds)")),
        ("rms_dbfs", t("متوسط مستوى الإشارة (dBFS)", "Average signal level (dBFS)")),
        ("peak_dbfs", t("أعلى ذروة (dBFS)", "Highest peak (dBFS)")),
        ("noise_floor_est_dbfs", t("المقاطع الهادئة (dBFS، تقدير)", "Quiet passages (dBFS, est.)")),
    )
    return [(name, original[key], reference[key]) for key, name in fields]


def changed_settings(w, proposal, *, previous=None):
    t = w.localized
    previous_settings = w.settings if previous is None else previous
    names = CONTROL_NAMES[w.lang] | {
        "mode": t("نوع التسجيل", "Recording type"),
        "hum_hz": w.tr("hum"),
        "compressor_ratio": w.tr("ratio"),
        "limiter_db": w.tr("limiter"),
    }

    def display(key, value):
        if key == "mode":
            return w.mode.itemText(MODES.index(value))
        if key == "hum_hz":
            return f"{value} Hz" if value else t("متوقف", "Off")
        return value

    rows = []
    for key, name in names.items():
        previous, proposed = getattr(previous_settings, key), getattr(proposal, key)
        if previous != proposed:
            rows.append((name, display(key, previous), display(key, proposed)))
    for frequency, previous, proposed in zip(EQ_FREQUENCIES, previous_settings.eq_db, proposal.eq_db):
        if previous != proposed:
            name = t(f"معادل الترددات · {frequency} هرتز", f"Equalizer · {frequency} Hz")
            rows.append((name, f"{previous:+d} dB", f"{proposed:+d} dB"))
    return rows


def show_ai_calibration(w):
    t = w.localized
    dlg = QDialog(w)
    dlg.setWindowTitle(w.tr("ai"))
    dlg.setLayoutDirection(w.layoutDirection())
    dlg.setWindowFlag(Qt.WindowMaximizeButtonHint)
    dlg.resize(1000, 640)
    outer = QVBoxLayout(dlg)
    outer.setContentsMargins(16, 12, 16, 12)
    outer.setSpacing(8)
    files, file_layout = card()
    outer.addWidget(files)
    file_grid = QGridLayout()
    file_grid.setHorizontalSpacing(10)
    file_grid.setVerticalSpacing(6)
    original_label = label(t("التسجيل الأصلي", "Original recording"), "muted")
    reference_label = label(t("المرجع الصوتي", "Audio reference"), "muted")
    file_grid.addWidget(original_label, 0, 0)
    reference_heading = QHBoxLayout()
    reference_heading.addWidget(reference_label)
    reference_heading.addStretch()
    reference_heading.addWidget(help_button(t("المرجع والخصوصية", "Reference and privacy"),
                                            lambda: tabs.setCurrentWidget(reference_help)))
    file_grid.addLayout(reference_heading, 0, 1)
    source_name = Path(w.source).name if w.source else t("أضف تسجيلك أولاً", "Add your recording first")
    source = QLineEdit(f"\u2066{source_name}\u2069" if w.source else source_name)
    source.setReadOnly(True)
    source.setToolTip(source_name)
    source.setObjectName("calibrationOriginal")
    source.setAccessibleName(original_label.text())
    original_label.setBuddy(source)
    references = QComboBox()
    references.setObjectName("calibrationReference")
    references.setAccessibleName(reference_label.text())
    references.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    references.setMinimumContentsLength(14)
    reference_label.setBuddy(references)
    add_reference = w.button(t("إضافة مرجع", "Add reference"), lambda: add())
    add_reference.setObjectName("calibrationAddReference")
    for column, widget in enumerate((source, references, add_reference)):
        widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        file_grid.addWidget(widget, 1, column)
    file_grid.setColumnStretch(0, 1)
    file_grid.setColumnStretch(1, 1)
    file_layout.addLayout(file_grid)

    columns = QHBoxLayout()
    columns.setSpacing(10)
    work, work_layout = card()
    reply, reply_layout = card()
    columns.addWidget(work, 1)
    columns.addWidget(reply, 1)
    outer.addLayout(columns)
    copy_heading = QHBoxLayout()
    copy_title = label(t("١. جهّز التحليل", "1. Prepare the analysis"), "section")
    copy_heading.addWidget(copy_title)
    copy_heading.addSpacing(8)
    copy_notice = QStackedLayout()
    state = label("", "muted", True)
    copied = label("", "copyStatus")
    copy_notice.addWidget(state)
    copy_notice.addWidget(copied)
    copy_heading.addLayout(copy_notice, 1)
    work_layout.addLayout(copy_heading)
    copy_row = QHBoxLayout()
    analyze_button = w.button(t("تحليل التسجيل والمرجع", "Analyze recording and reference"), lambda: prepare(requested=True), True)
    analyze_button.setProperty("calibrationAnalyze", True)
    analyze_button.hide()
    copy_row.addWidget(analyze_button)
    copy_button = w.button(w.tr("ai_copy"), lambda: copy_analysis(), True)
    copy_button.setToolTip(t("انسخ القياسات والإعدادات وتعليمات الرد إلى الحافظة.",
                            "Copy the measurements, settings, and reply instructions to your clipboard."))
    copy_row.addWidget(copy_button)
    view_data = w.button(t("عرض الملخص", "View summary"), lambda: tabs.setCurrentWidget(summary))
    save_data = w.button(t("حفظ التحليل…", "Save analysis…"), lambda: save_analysis())
    save_data.setToolTip(t(
        "اختياري. احفظ نسخة JSON من التحليل للمراجعة أو المشاركة يدويًا لاحقًا.",
        "Optional. Save a JSON copy of the analysis to review or share manually later.",
    ))
    save_data.setAccessibleDescription(save_data.toolTip())
    copy_row.addWidget(view_data)
    copy_row.addWidget(save_data)
    copy_row.addStretch()
    work_layout.addLayout(copy_row)
    notice_timer = QTimer(dlg)
    notice_timer.setSingleShot(True)
    notice_timer.timeout.connect(lambda: copy_notice.setCurrentWidget(state))
    reply_heading = QHBoxLayout()
    reply_title = label(t("لصق رد الذكاء الاصطناعي", "Paste the AI reply"), "section")
    reply_heading.addWidget(reply_title)
    reply_heading.addSpacing(8)
    paste_hint = t("انقر بالزر الأيمن للصق.", "Right-click to paste.")
    paste_status = label(paste_hint, "muted", True)
    reply_heading.addWidget(paste_status, 1)
    reply_layout.addLayout(reply_heading)
    paste_row = QHBoxLayout()
    incoming = ReplyEditor(t)
    incoming.setObjectName("ai_response")
    incoming.setLayoutDirection(Qt.LeftToRight)
    incoming.setAccessibleName(reply_title.text())
    incoming.setAccessibleDescription(t("الصق الرد بالنقر بالزر الأيمن أو بالضغط على Ctrl+V.",
                                        "Paste the reply using the context menu or Ctrl+V."))
    incoming.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    incoming.setPlaceholderText('{"settings": {...}}')
    incoming.setFixedHeight(64)
    paste_row.addWidget(incoming, 1)
    paste_button = w.button(t("لصق الرد", "Paste reply"), lambda: paste_reply(), True)
    paste_button.setObjectName("pasteAIReply")
    paste_row.addWidget(paste_button)
    reply_layout.addLayout(paste_row)

    tabs = QTabWidget()
    tabs.setObjectName("calibrationTabs")
    outer.addWidget(tabs, 1)

    review = QWidget()
    review_layout = QVBoxLayout(review)
    review_layout.setContentsMargins(10, 7, 10, 9)
    verdict = label("", "muted", True)
    verdict.setTextFormat(Qt.PlainText)
    review_layout.addWidget(verdict)
    changes = comparison_table("aiChanges", t("التغييرات المقترحة", "Proposed changes"),
                               t(("الإعداد", "القيمة الحالية", "القيمة المقترحة"),
                                 ("Setting", "Current value", "Proposed value")))
    review_layout.addWidget(changes, 1)
    tabs.addTab(review, t("٣. راجع التغييرات", "3. Review changes"))

    summary = QWidget()
    summary_layout = QVBoxLayout(summary)
    summary_layout.setContentsMargins(10, 7, 10, 9)
    summary_layout.addWidget(label(t(
        "الديسيبل الرقمي (dBFS) يقيس المستوى مقارنةً بأعلى مستوى رقمي. قياس المقاطع الهادئة تقديري.",
        "dBFS measures level against the digital maximum. The quiet-passage level is an estimate.",
    ), "muted", True))
    measurements = comparison_table("aiMeasurements", t("مقارنة القياسات", "Compare measurements"),
                                    t(("القياس", "التسجيل الأصلي", "المرجع الصوتي"),
                                      ("Measurement", "Original recording", "Audio reference")))
    summary_layout.addWidget(measurements, 1)
    tabs.addTab(summary, t("ملخص التحليل", "Analysis summary"))

    outgoing = QPlainTextEdit()
    outgoing.setObjectName("ai_analysis")
    outgoing.setAccessibleName(t("بيانات التحليل", "Analysis data"))
    outgoing.setReadOnly(True)
    outgoing.setLayoutDirection(Qt.LeftToRight)
    outgoing.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    outgoing.setMinimumHeight(145)
    tabs.addTab(outgoing, t("بيانات التحليل (JSON)", "Analysis data (JSON)"))
    reference_help = QScrollArea()
    reference_help.setFrameShape(QFrame.NoFrame)
    reference_help.setWidgetResizable(True)
    help_page = QWidget()
    help_page.setObjectName("calibrationHelp")
    help_layout = QVBoxLayout(help_page)
    help_layout.setContentsMargins(12, 9, 12, 9)
    help_layout.addWidget(label(t("اختيار المرجع", "Choosing a reference"), "section"))
    help_layout.addWidget(label(t(
        "اختر تسجيلاً يعجبك وضوحه وطريقة معالجته. يفضّل أن يكون محتواه قريباً من نوع تسجيلك. "
        "تساعد المقارنة على ضبط مستوى الصوت والوضوح والمساحة الصوتية مع الحفاظ على صوتك.",
        "Choose a recording you like for its clarity and sound. A similar type of content works best. "
        "Calibration guides adjustments to level, clarity, and room sound while preserving your voice.",
    ), wrap=True))
    help_layout.addWidget(label(t("خصوصية التسجيلات", "Recording privacy"), "section"))
    for paragraph in t((
        "يبقى تسجيلك الأصلي والمرجع الصوتي على جهازك طوال عملية المعايرة.",
        "يحلّل جبل ستوديو الملفين محلياً على جهازك.",
        "ينسخ زر «نسخ التحليل» حزمة نصية تتضمن قياسات رقمية مثل مدة التسجيل ومستوى الصوت وأعلى ذروة، "
        "إلى جانب مقارنة القياسات والإعدادات الحالية وحدودها وتعليمات للمحادثة ومثال للرد.",
        "تُحفظ الحزمة في الحافظة. أنت تختار ما إذا كنت تريد لصقها بنفسك في أداة ذكاء اصطناعي خارجية.",
    ), (
        "Your original recording and audio reference stay on your computer throughout calibration.",
        "JABAL Studio analyzes both files locally on your computer.",
        "Use Copy analysis to copy a text package with measurements such as duration, audio level, and peak level. "
        "It also includes a comparison, your current settings and their limits, and conversation instructions with an example reply.",
        "The package is copied to your clipboard. You decide whether to paste it into an external AI tool.",
    )):
        help_layout.addWidget(label(paragraph, wrap=True))
    help_layout.addStretch()
    reference_help.setWidget(help_page)
    tabs.addTab(reference_help, t("المرجع والخصوصية", "Reference and privacy"))
    buttons = QHBoxLayout()
    buttons.addStretch()
    buttons.addWidget(w.button(t("إغلاق", "Close"), dlg.reject))
    apply_button = w.button(w.tr("ai_apply"), lambda: apply(), True)
    apply_button.setAutoDefault(False)
    buttons.addWidget(apply_button)
    outer.addLayout(buttons)

    proposal = None

    def update_apply():
        apply_button.setEnabled(proposal is not None)

    def validate():
        nonlocal proposal
        proposal = None
        fill_table(changes, ())
        update_apply()
        text = incoming.toPlainText().strip()
        if not text:
            if outgoing.toPlainText():
                verdict.setText(t(
                    "انسخ التحليل إلى ChatGPT أو Claude أو Gemini أو أداة أخرى، وأجب عن أسئلتها. "
                    "الصق ردها الكامل أو JSON هنا، وراجع القيم واضغط «تطبيق الإعدادات».",
                    "Copy the analysis into ChatGPT, Claude, Gemini, or another AI tool and answer its questions. "
                    "Paste its full reply or JSON here, review the values, then choose Apply settings.",
                ))
            else:
                verdict.setText(t("تظهر خطوات النسخ واللصق عندما يجهز التحليل.",
                                  "Copy and paste instructions appear when the analysis is ready."))
            paste_status.setText(paste_hint)
            return
        if not outgoing.toPlainText():
            return
        try:
            proposal = parse_ai_settings(text)
        except (ValueError, TypeError, IndexError) as exc:
            verdict.setText(ai_error_message(exc, w.lang))
            paste_status.setText(t("الرد يحتاج إلى تصحيح.", "Check the pasted reply."))
            tabs.setCurrentWidget(review)
            return
        rows = changed_settings(w, proposal)
        verdict.setText(t("قارن القيم الحالية بالمقترحة قبل التطبيق.", "Compare the current and proposed values before applying.")
                        if rows else t("الرد يطابق إعداداتك الحالية.", "The reply matches your current settings."))
        paste_status.setText(t("الرد جاهز للمراجعة.", "Reply ready to review."))
        fill_table(changes, rows)
        tabs.setCurrentWidget(review)
        update_apply()

    def paste_reply():
        text = QApplication.clipboard().text()
        if not text.strip():
            paste_status.setText(t("انسخ ردّ الأداة أولاً.", "Copy the AI reply first."))
            return
        incoming.setPlainText(text)
        incoming.moveCursor(QTextCursor.Start)
        tabs.setCurrentWidget(review)
        if proposal is not None:
            changes.setFocus(Qt.OtherFocusReason)

    def apply():
        if proposal is not None and apply_button.isEnabled():
            w.apply_calibration(proposal)
            dlg.accept()

    def copy_analysis():
        package = json.loads(outgoing.toPlainText())
        package = calibration_package(package["source_measurements"], package["reference_measurements"],
                                      w.settings, language=w.lang)
        outgoing.setPlainText(json.dumps(package, ensure_ascii=False, indent=2))
        validate()
        QApplication.clipboard().setText(outgoing.toPlainText())
        copied.setText(t("تم نسخ التحليل", "Analysis copied"))
        copy_notice.setCurrentWidget(copied)
        QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(copied, copied.text()))
        notice_timer.start(3500)

    def save_analysis():
        path, _ = QFileDialog.getSaveFileName(dlg, t("حفظ التحليل", "Save analysis"),
                                             str(Path.home() / "Documents" / "jabal-calibration.json"), "JSON (*.json)")
        if path:
            try:
                Path(path).write_text(outgoing.toPlainText(), encoding="utf-8")
            except OSError as exc:
                notice_timer.stop()
                copy_notice.setCurrentWidget(state)
                state.setText(t("تعذّر حفظ التحليل. اختر مجلداً يمكنك الكتابة فيه.",
                                "Could not save the analysis. Choose a writable folder."))
                state.setToolTip(str(exc))

    def enable_data(enabled):
        for widget in (copy_button, view_data, save_data, paste_button, incoming):
            widget.setEnabled(enabled)
        for page in (summary, outgoing):
            tabs.setTabEnabled(tabs.indexOf(page), enabled)
        validate()

    def refresh():
        with QSignalBlocker(references):
            references.clear()
            references.addItem(t("اختر مرجعاً", "Choose a reference"), None)
            for item in w.store.references():
                references.addItem(item["name"], item["id"])
            if w.selected_refs:
                references.setCurrentIndex(max(0, references.findData(w.selected_refs[0])))

    def add():
        w.add_reference(dlg)
        if not w.busy:
            refresh()
            prepare()

    def prepare(*, requested=False):
        ref_id = references.currentData()
        index = w.reference_combo.findData(ref_id)
        w.reference_combo.setCurrentIndex(max(0, index))
        references.setToolTip(references.currentText())
        tabs.setCurrentWidget(review)
        fill_table(measurements, ())
        outgoing.clear()
        notice_timer.stop()
        copy_notice.setCurrentWidget(state)
        incoming.clear()
        enable_data(False)
        analyze_button.hide()
        for item in (copy_button, view_data, save_data):
            item.hide()
        copy_title.setText(t("١. جهّز التحليل", "1. Prepare the analysis"))
        state.setToolTip("")
        if w.audio is None:
            state.setText(t("استورد ملفاً أو سجّل صوتك في النافذة الرئيسية.",
                            "Import a file or record audio in the main window."))
            return
        reference = next((item for item in w.store.references() if item["id"] == ref_id), None)
        if not reference:
            state.setText(t("اختر مرجعاً أو أضف واحداً.", "Choose or add a reference."))
            return
        needs_analysis = w.metrics is None
        if needs_analysis and not requested:
            state.setText(t("بعد التحليل يظهر زر النسخ.", "After analysis, you can copy the data."))
            analyze_button.setEnabled(True)
            analyze_button.show()
            return
        audio, rate, metrics, settings, language = w.audio, w.sr, w.metrics, w.settings, w.lang
        state.setText(t("جارٍ تجهيز التحليل…", "Preparing the analysis…"))
        if needs_analysis:
            analyze_button.setEnabled(False)
            analyze_button.show()
        references.setEnabled(False)
        add_reference.setEnabled(False)

        def enable_reference():
            references.setEnabled(True)
            add_reference.setEnabled(True)

        def done(package):
            enable_reference()
            if needs_analysis:
                w.show_analysis(package["source_measurements"])
            if not dlg.isVisible():
                return
            outgoing.setPlainText(json.dumps(package, ensure_ascii=False, indent=2))
            fill_table(measurements, measurement_rows(package, t))
            analyze_button.hide()
            for item in (copy_button, view_data, save_data):
                item.show()
            copy_title.setText(t("١. انسخ التحليل", "1. Copy the analysis"))
            state.setText(t("التحليل جاهز للنسخ.", "The analysis is ready to copy."))
            enable_data(True)
            if requested:
                copy_button.setFocus(Qt.OtherFocusReason)

        def failed(detail):
            enable_reference()
            state.setText(t("تعذّر تجهيز التحليل. تحقّق من التسجيل والمرجع.",
                            "Could not prepare the analysis. Check the recording and reference."))
            state.setToolTip(detail)
            analyze_button.setEnabled(True)
            analyze_button.show()

        def measure():
            source_metrics = analyze(audio, rate) if needs_analysis else metrics
            return calibration_package(source_metrics, [analyze(*read_audio(reference["path"]))], settings, language=language)

        w.run_task(measure, done, state.text(), on_error=failed)

    incoming.textChanged.connect(validate)
    references.currentIndexChanged.connect(lambda: prepare())
    refresh()
    enable_data(False)
    for item in (copy_button, view_data, save_data):
        item.hide()
    dlg.setStyleSheet(STYLE)
    QTimer.singleShot(0, dlg, prepare)
    dlg.exec()

