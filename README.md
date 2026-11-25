# جبل ستوديو — JABAL Studio

لصوتك حضور · Give Your Voice Presence

**[تنزيل ملف التنصيب EXE — Windows 11 x64 / Download installer](https://github.com/alialsoodani/JABAL-Studio/releases/download/v0.5.0/JABAL-Studio-Setup-0.5.0-x64.exe)** · [معلومات الإصدار / Release notes](https://github.com/alialsoodani/JABAL-Studio/releases/tag/v0.5.0)

[تنزيل الكود / Download source ZIP](https://github.com/alialsoodani/JABAL-Studio/archive/refs/heads/main.zip) · [المشكلات والاقتراحات / Issues](https://github.com/alialsoodani/JABAL-Studio/issues) · [Windows checks](https://github.com/alialsoodani/JABAL-Studio/actions/workflows/windows.yml)

تطبيق ويندوز لتحسين تسجيلات الكلام والتلاوة، بواجهة عربية وإنجليزية. استورد تسجيلك أو سجّله بالميكروفون، واضبط الصوت بنفسك أو استخدم المقارنة المرجعية المحلية. يمكنك أيضًا الاستعانة بأداة ذكاء اصطناعي خارجية لاقتراح الإعدادات، ثم مراجعتها وتطبيقها داخل جبل.

JABAL Studio is an Arabic-first, offline Windows desktop application for improving spoken-word recordings. Five modes cover Quran recitation, poetry, lectures, podcasts, and audiobooks. It preserves the source file and exports an enhanced recording with an optional, localized HTML report.

![واجهة جبل ستوديو بالعربية — تسجيل تجريبي](docs/images/studio-ar.png)

[English interface screenshot](docs/images/studio-en.png)

## ابدأ من هنا / Start here

| ما تحتاجه / Your goal | الدليل / Guide |
| --- | --- |
| استخدام التطبيق / Use the app | [دليل الاستخدام العربي](#دليل-الاستخدام-بالعربية) · [English quick start](#استخدام-سريع--quick-use) |
| فهم الخصوصية / Understand privacy | [الخصوصية بالعربية والإنجليزية / Privacy](PRIVACY.md) |
| تطوير التطبيق / Contribute | [دليل المساهمة / Contributing](CONTRIBUTING.md) · [Architecture](docs/ARCHITECTURE.md) |
| معرفة التغييرات والاختبارات / Changes and checks | [Changelog](CHANGELOG.md) · [Test report](docs/TEST_REPORT.md) |
| نشر المشروع / Publish this project | [دليل GitHub](docs/GITHUB_PUBLISHING_AR.md) · [0.5.0 release notes](docs/releases/0.5.0.md) |

## نسخة التنصيب / Windows installer

حمّل ملف التنصيب من الرابط أعلاه، ثم شغّله واختر لغة التنصيب. يحتوي مفسّر Python ومكتبات التطبيق والخط العربي وأدوات الصوت. افتح **JABAL Studio** من قائمة ابدأ؛ لا تحتاج تثبيت Python أو استخدام PowerShell لتشغيل النسخة المنصّبة. مرفق الرخص والمصادر للمطورين والتوثيق، ولا يلزم لتنصيب التطبيق.

Download the installer using the link above, run it, and open JABAL Studio from the Start menu. Python, application libraries, the Arabic font and audio codecs are bundled. Python is needed for source development. The third-party archive contains license texts and source information for developers and is not required to install or run JABAL.

Release 0.5.0 is packaged as `JABAL-Studio-Setup-0.5.0-x64.exe` under `dist/installer`. Setup supports Arabic and English and installs the runtime, fonts and audio codecs for the current Windows user. Windows 11 x64 is the tested target. Windows 12 compatibility remains unverified. Settings and reference metadata stay under `%LOCALAPPDATA%\JABAL Studio` across application updates and uninstallation. Audio files remain at their selected locations.

The installer is unsigned. See the [test report](docs/TEST_REPORT.md) for checks and remaining limits. GitHub's automatically generated **Source code** archives contain the project source; choose the named installer asset to install the application.

To test the current source checkout from PowerShell, run:

```powershell
& .\.venv\Scripts\python.exe .\run.py
```

## استخدام سريع / Quick use

1. Import a file or choose a microphone and record. After recording, use **Save original recording** to put a copy of the raw WAV in a folder you choose.
2. Choose **Analyze recording**. Open **Measurements** to see the details.
3. Choose a recording type and refine noise reduction or output level if needed. **Advanced tuning** contains the equalizer and voice tone.
4. Choose **Enhance recording** and compare the original with the enhanced version. Run enhancement again after adjusting the settings.
5. Continue to export, choose the folder and format, and optionally select **Export a plain-language report**. The report uses the interface language at export time.

### Local reference comparison

Choose **Reference comparison** under **Settings type**, select or add one reference, then choose **Enhance recording**. This action analyzes both files and renders the result locally, including when the source has not yet been analyzed. Calculation starts from the selected recording type's defaults. The reference file stays at its original path and is read for comparison.

The comparison estimates bounded adjustments to tone, level, dynamics, background noise, hum, and added room sound using the existing processing engine. **View changes** shows the calculated settings and any estimation limits. You can edit the controls and choose **Enhance recording** again to render your edits. **Undo reference enhancement** restores the exact previous result and settings, or the original if this was the first enhancement. The undo is available for the current recording until it is used or another recording is imported.

Room sound is estimated from decay tails. When clear tails are unavailable, added space is set to zero and the review explains how to adjust it manually. The engine can add room sound and protect peaks. It cannot remove recorded reverberation or repair clipping already present in the source. Numerical agreement does not establish listening quality. Compare clarity and natural sound with the original. The manual AI calibration workflow remains available as a separate settings choice.

The comparison player can match the enhanced preview to the original's RMS level, helping judge tone without a volume bias. This is an RMS match rather than perceptual LUFS matching.

## AI calibration

**معايرة بالذكاء الاصطناعي / AI Calibration** requires your original recording and one selected reference. Its dialog prepares a copyable JSON package with local measurements, their differences, the current settings, their validated types and ranges, and conversation instructions in the interface language at copy time. Paste the package into ChatGPT, Claude, Gemini, or another AI tool. The instructions ask the tool to first ask what changes you want, offer supported examples, and clarify ambiguous requests. It then explains its changes briefly and returns one separate, complete settings JSON object. Paste the full explanation and JSON, or the JSON alone, into JABAL, review the changes, and press **Apply settings**. Return to the main window and choose **Enhance recording** to hear the result. You can optionally save the analysis JSON. The app never uploads audio or measurements automatically. No API key is needed.

Every AI reply must contain all settings. The six `eq_db` gains must be integers from -12 to 12, including in later rounds. JABAL identifies the offending band and value when possible and asks for correction. It preserves the supplied values for validation. Multiple JSON objects, duplicate fields, missing fields and unsupported parameters are rejected.

After listening, continue in the same external conversation. Confirm that the last returned JSON was applied and that you ran enhancement. That confirmed JSON is the next baseline. If you manually change values, load other settings, run a new local reference comparison, or change either recording, copy a fresh package into the conversation first. The measurements describe the original and reference, while `current_settings` describes the values at copy time. The external tool relies on these numbers and your description of what you hear. Its handling of unsupported requests and follow-up questions depends on how it follows the instructions.

You can open AI calibration after local Reference comparison enhancement. The copied package uses those current settings as its baseline. Running another local comparison continues to calculate from recording type defaults as documented above.

**Apply settings** is available as soon as the pasted reply is valid, including while viewing the analysis summary or data. **Save analysis…** keeps an optional JSON copy of the outgoing analysis package for later review or manual sharing. To reuse the applied processing settings, open **App settings → Saved settings → Save new** and give them a name. Load them later as a starting point for another recording.

## Developer setup

Requires Python 3.12, uv or pip, and Windows 11 for release builds.

```powershell
uv sync --extra dev --frozen --python 3.12
uv run pytest -q
uv run jabal-studio
```

Build a bundled app with `scripts/build.ps1`; create an installer with `scripts/build-installer.ps1` when Inno Setup is installed. Build directories are versioned. `build.ps1 -SkipSync` can reuse an existing environment, and release preparation still checks runtime package versions against `uv.lock`. CI builds the Windows package on a hosted Windows runner. Runtime notices, license texts and build metadata are included. Public binary distribution needs the corresponding-source arrangements described in `docs/THIRD_PARTY.md`.

## Processing and limitations

Sliders map to real DSP parameters: depth shapes vocal body near 500 Hz; warmth adjusts a shelf below 350 Hz; clarity adjusts detail above 3.2 kHz; presence shapes the 1.8 kHz band; dynamics changes the relative compressor ratio; room space adds optional stereo reflections; noise reduction adjusts a gentle spectral Wiener mask; loudness sets target RMS before a short-term peak controller. Advanced controls set hum notch, base compressor ratio, and peak ceiling. The Quran mode defaults were calibrated against a supplied quiet raw recitation and a separate produced reference. They target production traits such as level and stereo space, not another speaker's vocal identity. After moving a control, press **Enhance** to hear the new rendering. RMS dBFS is **not** LUFS. The noise-floor figure is a percentile estimate, not a calibrated ambient noise reading. Processing is memory resident, so very long files may require substantial RAM. MP3/M4A/AAC decoding and MP3 export use a packaged FFmpeg executable. No pitch or timing changes are applied.

## Privacy and license

All signal processing is local. Reference paths and profiles are kept under `%LOCALAPPDATA%\JABAL Studio`. Reference files are not copied into the repository. JABAL Studio source is MIT licensed; see [third-party notices](docs/THIRD_PARTY.md) for redistributed dependency terms.

See the [privacy explanation](PRIVACY.md) for analysis sharing and local files. Planned work and remaining human checks are tracked in [future changes](docs/FUTURE_CHANGES_AR.md).

## دليل الاستخدام بالعربية

1. **أضف تسجيلك.** اختر «استيراد ملف» أو حدّد الميكروفون ثم اضغط «بدء التسجيل». بعد إيقاف التسجيل، استخدم «حفظ التسجيل الأصلي…» لحفظ نسخة WAV من تسجيل الميكروفون في المجلد الذي تختاره.
2. **حلّل التسجيل.** اضغط «تحليل التسجيل». تظهر مدة التسجيل ومستواه وأعلى ذروة وتقدير ضجيج الخلفية.
3. **اختر نوع التسجيل واضبط الصوت.** ابدأ بالإعدادات الافتراضية لنوعه. يمكنك تعديل تقليل ضجيج الخلفية ومستوى الصوت بعد التحسين. افتح «الضبط المتقدم» إذا أردت تعديل النبرة أو المعادل الصوتي، أو اختر «شرح أدوات الصوت» للتعرّف على وظيفة كل إعداد.
   للتحسين المباشر محليًا، اختر «تحسين بالمقارنة المرجعية» من «نوع الإعدادات»، واختر مرجعًا أو أضفه. اضغط «تحسين التسجيل» ليحلّل التطبيق التسجيلين ويحسب الإعدادات وينتج الصوت، ويبدأ الحساب من إعدادات نوع التسجيل الافتراضية. تظهر قائمة المرجع عند اختيار هذا المسار. يوضّح «عرض التغييرات» القيم المحسوبة وحدود التقدير. يمكنك تعديل الإعدادات ثم التحسين مجددًا. يعيد «التراجع عن التحسين المرجعي» الإعدادات والنتيجة السابقة معًا، أو التسجيل الأصلي إذا كانت هذه أول عملية تحسين. تتاح هذه العودة للتسجيل الحالي حتى تستخدمها أو تستورد تسجيلًا آخر.
4. **عاير الصوت بمرجع إذا أردت.** افتح «معايرة بالذكاء الاصطناعي» واختر مرجعاً أو أضف ملفاً يعجبك وضوحه ومعالجته ويشبه نوع تسجيلك. إذا ظهر زر «تحليل التسجيل والمرجع»، اضغطه لتجهيز القياسات. يبقى الملفان على جهازك ويحلّلهما جبل ستوديو محلياً. ينسخ «نسخ التحليل» القياسات والمقارنة والإعدادات الحالية وحدودها، مع تعليمات بلغة الواجهة. الصق النص في ChatGPT أو Claude أو Gemini أو أداة أخرى. تجعلك التعليمات تصف التعديل الذي تريده، مثل زيادة الدفء أو تخفيف الضوضاء. تسألك الأداة للتوضيح عند الغموض، ثم تشرح اقتراحها وترسل كائن JSON واحدًا كاملًا. انسخ الرد مع شرحه أو JSON وحده، وارجع إلى جبل واضغط «لصق الرد». راجع القيم قبل «تطبيق الإعدادات»، ثم اضغط «تحسين التسجيل» في الرئيسية لسماع النتيجة. إذا ظهرت قيمة معادل عشرية مثل 3.5، تحدد الرسالة موضعها وتطلب عددًا صحيحًا. اطلب من الأداة تصحيح الرد وإرسال جميع الإعدادات.
   يتفعّل «تطبيق الإعدادات» عندما يكون الرد صالحًا، ويستمر متاحًا عند عرض ملخص التحليل أو بياناته. يحفظ «حفظ التحليل…» نسخة JSON اختيارية للمراجعة أو المشاركة يدويًا لاحقًا. وللاحتفاظ بإعدادات الصوت التي طبّقتها، افتح «إعدادات التطبيق ← الإعدادات المحفوظة ← حفظ جديد» وسمّها باسم واضح. يمكنك تحميلها لاحقًا كنقطة بداية لتسجيل آخر.
5. **حسّن الصوت وقارن.** اضغط «تحسين التسجيل» لإنشاء النتيجة بالإعدادات المختارة. بدّل بين «الأصل» و«النتيجة» في مشغّل المقارنة. يمكنك استخدام مطابقة مستوى الاستماع للمقارنة بوضوح. عند تغيير الإعدادات، اضغط «تحسين التسجيل» مرة أخرى لسماع أثرها.
6. **صدّر النتيجة.** اختر «متابعة إلى التصدير»، ثم حدّد المجلد والصيغة. يمكنك تحديد «تصدير تقرير مبسّط» لحفظ تقرير HTML بلغة الواجهة مع الملف. اضغط «تصدير التسجيل» للحفظ.

بعد الاستماع، يمكنك متابعة المحادثة نفسها بطلب مثل «خفّف الدفء قليلًا وأبقِ مستوى الصوت». أكّد أنك طبّقت آخر JSON وضغطت «تحسين التسجيل»، فتبدأ الأداة من تلك القيم. إذا عدّلت القيم يدويًا داخل جبل، أو حمّلت إعدادات أخرى، أو أجريت مقارنة مرجعية جديدة، أو غيّرت التسجيل أو المرجع، انسخ بيانات محدثة إلى المحادثة قبل المتابعة. يمكن بدء هذه المحادثة من نتيجة «تحسين بالمقارنة المرجعية»، وتحتوي النسخة الجديدة على الإعدادات الحالية فعلًا. تعتمد الأداة على القياسات ووصفك لما تسمعه، وتُوجّه لتوضيح الطلبات التي تتجاوز قدرات المعالجة واقتراح بدائل متاحة.

### مثال لتسجيل تلاوة

استورد تلاوتك واختر «تلاوة القرآن الكريم» بعد التحليل. إذا أردت المعايرة، اختر تلاوة صوتها واضح ومساحتها الصوتية تناسب ما تريده، ويفضّل أن يكون أسلوب التسجيل قريباً من تسجيلك. راجع اقتراحات المعايرة الخاصة بمستوى الصوت والوضوح والمساحة الصوتية، ثم طبّقها واضغط «تحسين التسجيل». استمع إلى الآيات نفسها في الأصل والنتيجة بمستوى استماع متقارب للانتباه إلى وضوح الحروف والطابع الطبيعي للصوت، ثم صدّر النسخة التي تفضّلها.

يمكنك أيضًا استخدام «تحسين بالمقارنة المرجعية» لهذه التلاوة مباشرةً. يبقى التحليل والتحسين داخل جهازك. المساحة الصوتية تقديرية، وإذا لم تتوفر ذيول صوت واضحة للمقارنة، تُوقف إضافة المساحة وتظهر ملاحظة في «عرض التغييرات». يمكنك ضبطها يدويًا بعد الاستماع. تقليل الصدى المسجّل مسبقًا وإصلاح التشوّه الموجود في الأصل يحتاجان أدوات أخرى. احكم على النتيجة بالاستماع إلى وضوح الحروف والطابع الطبيعي للصوت.
