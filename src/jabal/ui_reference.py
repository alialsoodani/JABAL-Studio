"""On-demand review for the local reference comparison."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QTextEdit, QVBoxLayout

from .ui_ai import changed_settings, comparison_table, fill_table
from .ui_theme import STYLE, label


NOTES = {
    "uncertain_space": (
        "المساحة الصوتية تقديرية. لم تتوفر ذيول صوت واضحة للمقارنة، فتم إيقاف إضافة المساحة. يمكنك ضبطها يدويًا بعد الاستماع.",
        "Room sound is an estimate. Clear decay tails were unavailable, so added space is off. You can adjust it after listening.",
    ),
    "existing_reverb": (
        "يبدو أن تسجيلك يحتوي على صدى أكثر من المرجع. أُوقفت إضافة المساحة. الصدى المسجّل مسبقًا يحتاج معالجة أخرى لتقليله.",
        "Your recording appears more reverberant than the reference. Added space is off. Reducing recorded reverb requires other processing.",
    ),
    "limited_spectrum": (
        "الطاقة المسموعة مركّزة في نطاق ضيق. أُبقيت إعدادات النبرة الافتراضية لتجنّب تعديل غير موثوق.",
        "Audible energy covers a narrow frequency range. Default tone settings were kept to avoid an unreliable adjustment.",
    ),
    "bounded_level": (
        "حُدّدت قيمة مستوى الصوت ضمن نطاق محافظ للكلام. راجع توازن المستوى بالاستماع.",
        "Output level was limited to a conservative speech range. Check the level by listening.",
    ),
    "source_clipped": (
        "توجد ذروات مشبعة في الأصل. حماية الذروة في النتيجة لا تصلح التشوّه المسجّل مسبقًا.",
        "The original has clipped peaks. Output peak protection cannot repair distortion already recorded.",
    ),
}


def show_reference_changes(w):
    run = w.reference_run
    t = w.localized
    dialog = QDialog(w)
    dialog.setObjectName("referenceReview")
    dialog.setWindowTitle(t("تغييرات المقارنة المرجعية", "Reference comparison changes"))
    dialog.setLayoutDirection(w.layoutDirection())
    dialog.setWindowFlag(Qt.WindowMaximizeButtonHint)
    dialog.resize(820, 590)
    outer = QVBoxLayout(dialog)
    outer.addWidget(label(dialog.windowTitle(), "title"))
    reference = label(t("المرجع المستخدم", "Reference used") + "  " + run.name, "muted", True)
    reference.setTextFormat(Qt.PlainText)
    outer.addWidget(reference)
    table = comparison_table("aiChanges", dialog.windowTitle(), t(
        ("الإعداد", "قبل التحسين", "بعد المقارنة"),
        ("Setting", "Before enhancement", "After comparison"),
    ))
    table.setAccessibleName(dialog.windowTitle())
    rows = changed_settings(w, run.result.settings, previous=run.before)
    fill_table(table, rows)
    outer.addWidget(table, 2)
    details = QTextEdit()
    details.setObjectName("referenceNotes")
    details.setReadOnly(True)
    details.setAccessibleName(t("ملاحظات المقارنة المرجعية", "Reference comparison notes"))
    paragraphs = [t(
        "بدأ الحساب من إعدادات نوع التسجيل الافتراضية. تقرّب المقارنة خصائص الإنتاج الصوتي ضمن قدرات المعالجة. "
        "استمع إلى الأصل والنتيجة للحكم على الوضوح والطابع الطبيعي.",
        "Calculation started from the recording type defaults. Comparison approximates production traits within the processing limits. "
        "Listen to the original and result to judge clarity and natural sound.",
    )]
    paragraphs.extend(t(*NOTES[key]) for key in run.result.notes)
    if not rows:
        paragraphs.append(t("الإعدادات الناتجة تطابق الإعدادات السابقة.", "The resulting settings match the previous settings."))
    if w.settings != run.result.settings:
        paragraphs.append(t("تغيّرت إعداداتك بعد هذه المقارنة. الجدول يعرض قيم المقارنة المحسوبة.",
                            "Your settings have changed since this comparison. The table shows the calculated comparison values."))
    paragraphs.append(t("يبقى التسجيل والمرجع على جهازك. التحليل والتحسين محليان.",
                        "Both recordings stay on your computer. Analysis and enhancement run locally."))
    details.setPlainText("\n\n".join(paragraphs))
    outer.addWidget(details, 1)
    actions = QHBoxLayout()
    actions.addStretch()
    actions.addWidget(w.button(t("إغلاق", "Close"), dialog.accept))
    outer.addLayout(actions)
    dialog.setStyleSheet(STYLE)
    dialog.exec()
