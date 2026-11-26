# خصوصية التسجيلات / Recording privacy

## العربية

يبقى التسجيل الأصلي والمرجع الصوتي داخل جهازك. يقرأ جبل ستوديو الملفين ويحللهما ويعالج تسجيلك محليًا؛ لا يرفعهما إلى خدمة خارجية. يُستخدم المرجع للمقارنة ويظل ملفه دون تعديل. يحفظ التصدير النتيجة في المجلد الذي تختاره.

«المعايرة بالذكاء الاصطناعي» مسار مشاركة يدوي. يجهّز التطبيق حزمة نصية تشمل قياسات رقمية للتسجيل والمرجع، ومقارنة القياسات، والإعدادات الحالية وحدودها، وتعليمات للمحادثة ومثالًا للرد. يضعها «نسخ التحليل» في حافظة ويندوز. أنت تختار لصقها بنفسك في ChatGPT أو Claude أو Gemini أو أداة أخرى. لا تحتوي هذه الحزمة الصوت نفسه، ولا تحتاج إلى مفتاح API داخل جبل. عند اللصق في خدمة خارجية، تسري سياسات تلك الخدمة على النص الذي تشاركه.

تُحفظ الإعدادات ومسارات المراجع وبياناتها محليًا تحت `%LOCALAPPDATA%\JABAL Studio`. يستخدم الاستماع والمعالجة ملفات صوت محلية مؤقتة. التقرير المبسّط وحزمة التحليل المحفوظة ملفات اختيارية ينشئها المستخدم. قد تتضمن الصور والتقارير والمسارات أوصافًا خاصة، فراجعها قبل مشاركتها في GitHub أو غيره. يترك إلغاء التنصيب إعداداتك المحلية وملفاتك الصوتية في أماكنها.

تعالج إضافة الخلفية ملفًا من جهازك أو مقطعًا أصليًا مضمّنًا محليًا، ولا ترسل الصوت إلى الإنترنت. يبقى ملف الخلفية دون تعديل. تُحفظ الخلفية المختارة للمقطع الحالي فقط، وتُمسح عند فتح تسجيل جديد. يحتوي التقرير الاختياري اسم الخلفية وقوتها وقياسات المزج؛ راجعه قبل مشاركته.

## English

Your original recording and reference audio stay on your computer. JABAL Studio reads, analyzes and processes audio locally and does not upload either recording to an external service. The reference is read for comparison and remains unchanged. Export saves the result in the folder you choose.

AI Calibration uses manual sharing. JABAL prepares a text package containing numeric measurements of the original and reference, a comparison, current settings and their limits, conversation instructions and an example reply. Copy analysis places this package on the Windows clipboard. You decide whether to paste it into ChatGPT, Claude, Gemini or another tool. The package does not contain audio, and JABAL requires no API key. The external service's policies apply to text you share with it.

Optional backgrounds use a local file or an original bundled track, processed entirely on your computer. No background audio is uploaded, and its source file is unchanged. The selection belongs to the current recording and clears when another recording is opened. An optional report includes the background name, strength and mix measurements; review it before sharing.

Settings and reference paths/metadata are stored locally under `%LOCALAPPDATA%\JABAL Studio`. Playback and processing use local temporary audio files. Saving a plain-language report or analysis package is optional. Screenshots, reports and file paths may reveal private descriptions; review them before sharing on GitHub or elsewhere. Uninstallation retains your local settings and audio files.

## موقع المشروع / Project website

الموقع التعريفي لا يستقبل ملفات صوت أو ردود أدوات ذكاء اصطناعي، ولا يضيف تحليلات زيارات أو نماذج إرسال. تستضيفه GitHub Pages؛ تسجل GitHub معلومات اتصال مثل عنوان IP لأغراض الأمان وفق [سياسة خصوصية GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). تبقى خصوصية معالجة الصوت داخل التطبيق كما هو موضح أعلاه.

The information website accepts no audio uploads or AI replies and adds no visitor analytics or submission forms. GitHub Pages hosts it; GitHub records connection information such as IP addresses for security under its [privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). The application's local audio-processing privacy remains as described above.
