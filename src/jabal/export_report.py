"""Localized, self-contained report for an enhanced recording."""
from html import escape
from pathlib import Path

from .core import EQ_FREQUENCIES, MODES


def write_html_report(path: Path, source: str, before: dict, after: dict, settings, language: str,
                      *, background: dict | None = None) -> None:
    ar = language == "ar"

    def t(arabic, english):
        return arabic if ar else english

    background_section = ""
    if background:
        mix = background["metrics"]
        background_section = f'''<h2>{t("الخلفية الصوتية", "Background audio")}</h2>
<p><bdi>{escape(background["name"])}</bdi> — {t("قوة الخلفية", "Background strength")}
<bdi>{background["strength"]} / 100</bdi></p>
<p>{t("خُفضت الخلفية تلقائيًا أثناء الكلام. تصف المقارنة أعلاه الصوت وحده قبل إضافة الخلفية.",
"The background was automatically lowered during speech. The comparison above describes speech before adding the background.")}</p>
<p>{t("مستوى المزج النهائي", "Final mix level")} <bdi>{mix["rms_dbfs"]} dBFS</bdi>;
{t("أعلى ذروة في المزج", "Mix sample peak")} <bdi>{mix["peak_dbfs"]} dBFS</bdi>.</p>'''

    title = t("ملخص تحسين التسجيل", "Recording enhancement summary")
    original = t("قبل التحسين", "Before enhancement")
    result = t("بعد التحسين", "After enhancement")
    measurement_rows = (
        ("rms_dbfs", t("متوسط مستوى الإشارة", "Average signal level"), "dBFS"),
        ("peak_dbfs", t("أعلى ذروة في العينات", "Highest sample peak"), "dBFS"),
        ("noise_floor_est_dbfs", t("المستوى المقدّر للمقاطع الهادئة", "Estimated level of quiet passages"), "dBFS"),
        ("clipped_samples", t("عدد العينات عند حد التشبّع", "Samples at the clipping threshold"), ""),
    )
    measurements = "".join(
        f'<tr><th scope="row">{name}</th><td><bdi>{before[key]} {unit}</bdi></td>'
        f'<td><bdi>{after[key]} {unit}</bdi></td></tr>'
        for key, name, unit in measurement_rows
    )
    modes = t(
        ("تلاوة القرآن الكريم", "إلقاء الشعر", "الخطابة والمحاضرات", "البودكاست", "القصص والكتب الصوتية"),
        ("Quran recitation", "Poetry recitation", "Lectures and speeches", "Podcast", "Stories and audiobooks"),
    )
    controls = (
        ("noise_reduction", t("تقليل ضجيج الخلفية", "Background noise reduction")),
        ("loudness", t("مستوى الصوت المستهدف", "Target output level")),
        ("depth", t("جسم الصوت", "Voice body")),
        ("warmth", t("دفء الصوت", "Warmth")),
        ("clarity", t("وضوح التفاصيل", "Detail clarity")),
        ("presence", t("بروز الصوت", "Voice presence")),
        ("dynamics", t("توازن المستوى", "Level balance")),
        ("space", t("صدى الغرفة", "Room sound")),
    )
    adjustments = "".join(
        f'<li>{name} <bdi>{getattr(settings, key)} / 100</bdi></li>' for key, name in controls
    )
    eq = ", ".join(f"{frequency} Hz ({gain:+d} dB)" for frequency, gain in zip(EQ_FREQUENCIES, settings.eq_db) if gain and frequency < before["sample_rate"] / 2)
    eq_text = eq or t("صفر على جميع النطاقات المتاحة", "Flat across the available bands")
    hum = f"{settings.hum_hz} Hz" if settings.hum_hz else t("متوقف", "Off")
    difference = after["rms_dbfs"] - before["rms_dbfs"]
    change = t(f"الفرق في متوسط مستوى الإشارة هو <bdi>{difference:+.1f} dB</bdi>.",
               f"The average signal level changed by <bdi>{difference:+.1f} dB</bdi>.")
    direction = "rtl" if ar else "ltr"
    document = f"""<!doctype html>
<html lang="{language}" dir="{direction}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ max-width: 52rem; margin: 2rem auto; padding: 0 1rem; color: #17252f; background: #faf9f6;
       font: 1rem/1.65 system-ui, sans-serif; }}
h1, h2 {{ color: #183243; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ border-bottom: 1px solid #bac7ce; padding: .5rem; text-align: start; }}
</style>
<main>
<h1>{title}</h1>
<p>{t("التسجيل الأصلي", "Original recording")} <bdi>{escape(source)}</bdi></p>
<p>{t("المدة", "Duration")} <bdi>{before["duration_s"]}</bdi> {t("ثانية", "seconds")}</p>
<h2>{t("مقارنة القياسات", "Measurement comparison")}</h2>
<table><thead><tr><th scope="col">{t("القياس", "Measurement")}</th><th scope="col">{original}</th><th scope="col">{result}</th></tr></thead>
<tbody>{measurements}</tbody></table>
<p>{change}</p>
<p>{t("الديسيبل الرقمي يقيس مستوى الإشارة بالنسبة إلى أعلى مستوى رقمي. قياس المقاطع الهادئة تقدير وقد يشمل أجزاء هادئة من الصوت. استمع إلى النسختين لتقييم الفرق السمعي.",
       "dBFS measures signal level relative to the digital maximum. The quiet-passages estimate can include soft speech. Listen to both versions to judge how they sound.")}</p>
<h2>{t("الإعدادات المستخدمة", "Settings used")}</h2>
<p>{t("نوع التسجيل", "Recording type")} {modes[MODES.index(settings.mode)]}</p>
<ul>{adjustments}
<li>{t("مرشح الطنين", "Hum filter")} <bdi>{hum}</bdi></li>
<li>{t("نسبة ضبط تفاوت المستوى", "Compression ratio")} <bdi>{settings.compressor_ratio}:1</bdi></li>
<li>{t("حد الذروة", "Peak ceiling")} <bdi>{settings.limiter_db} dBFS</bdi></li>
<li>{t("معادل الترددات", "Equalizer")} <bdi>{eq_text}</bdi></li>
</ul>
<p>{t("تصف القياسات النسخة المحسّنة قبل الترميز إلى الصيغة المختارة.", "The result was measured before encoding to the selected format.")}</p>
{background_section}
</main>
</html>"""
    path.write_text(document, encoding="utf-8")
