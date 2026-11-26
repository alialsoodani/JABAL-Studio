# ظهور جبل ستوديو في محركات البحث

اسم المشروع هو **جبل ستوديو — JABAL Studio**. الهدف الأول أن يجد من يعرف الاسم صفحة التطبيق والتنزيل الصحيح، ثم تحسين فهم محتواه لعبارات مثل «تحسين الصوت»، و«تقليل الضوضاء في التسجيل»، و«استوديو صوتي مبسّط على ويندوز». لا يضمن نشر الموقع أو طلب الفهرسة ظهورًا أو ترتيبًا محددًا في Google.

## صفحة المشروع العامة

- العربية: https://alialsoodani.github.io/JABAL-Studio/
- الإنجليزية: https://alialsoodani.github.io/JABAL-Studio/en/
- خريطة الموقع: https://alialsoodani.github.io/JABAL-Studio/sitemap.xml
- الكود والإصدارات: https://github.com/alialsoodani/JABAL-Studio

نُشرت الصفحتان وخريطة الموقع وفُحصت روابطهما العامة بنجاح في 26 نوفمبر 2026، وربطنا عنوان الموقع بخانة Website في المستودع. تأكيد الملكية في Search Console وطلب الفهرسة ما زالا ينتظران خطوة المالك؛ نشر الموقع وحده لا يثبت ظهوره في Google.

تحتوي كل لغة شرحًا فعليًا للمزايا والاستخدام والخصوصية وحدود المعالجة وروابط التنصيب والكود. يوضح الموقع أن التطبيق لويندوز، وأن 0.6.0 تجريبي، وأن الخلفية غير متاحة لتلاوة القرآن. المحتوى HTML ثابت يمكن قراءته من دون JavaScript أو تسجيل دخول أو نموذج رفع صوت.

توجد عناوين وأوصاف خاصة بكل لغة وروابط `canonical` و`hreflang` متبادلة. لا نستخدم نصوصًا مخفية أو تقييمات مختلقة أو حشو كلمات. وسوم مستودع GitHub تساعد في تصنيفه داخل GitHub؛ لا تُعدّ ضمانًا لترتيبه في Google.

## البناء والنشر

مصدر الصفحة في `site/`، ويولّدها Python بالمكتبة القياسية فقط:

```powershell
python scripts/build_site.py
python scripts/check_site.py
python -m http.server 8765 --bind 127.0.0.1 --directory build/pages
```

افتح `http://127.0.0.1:8765/JABAL-Studio/` للمعاينة. ينشر سير العمل **Project website** في `.github/workflows/pages.yml` مجلد `build/pages/JABAL-Studio` فقط. لا تدخل تسجيلات المستخدم أو البيئة الافتراضية أو أدوات الفحص أو ملفات تطبيق ويندوز في حزمة الموقع.

ملف `site/config.json` يحدد عنوان الموقع والإصدار **المنشور فعلًا** الذي يُنزّل. يبقى منفصلاً عن نسخة كود التطبيق غير المنشورة، كي لا يصبح رابط التنزيل معطلاً أثناء التطوير. عند إصدار نسخة جديدة، راجع الرقم والقناة وحجم المثبّت والنصوص التجريبية في `site/content.json`، ثم أعد الفحص والنشر. لا تستبدل أصول إصدار GitHub منشور ببناء مختلف.

## خطوة مالك المشروع في Google Search Console

هذه الخطوة تحتاج حساب Google للمالك؛ لا تكفي صلاحية إدارة مستودع GitHub. لا تشارك كلمة مرورك أو مفتاح API.

### التحقق بملف HTML الحالي

زوّد المالك المشروع بملف `google52661fd5c3b96b86.html` الذي نزّله من Search Console. يحفظ الموقع الملف باسمه ومحتواه الأصليين داخل `site/`، ويحدده `google_verification_file` في `site/config.json` لينشره في جذر صفحة المشروع. رابط الملف المطلوب هو:

https://alialsoodani.github.io/JABAL-Studio/google52661fd5c3b96b86.html

بعد اكتمال النشر والتأكد من فتح الرابط دون تسجيل دخول، اضغط **Verify / تحقّق** في خيار **HTML file / ملف HTML** لنفس خاصية بادئة URL المذكورة أعلاه. لا تحذف الملف بعد التحقق؛ قد يعيد Google فحصه. بعد نجاح التحقق، أرسل `sitemap.xml` من **Sitemaps**، وافحص الصفحتين العربية والإنجليزية في **URL Inspection** لطلب الفهرسة. إتاحة الملف ليست وحدها تأكيدًا لنجاح التحقق في حساب Google.

### التحقق بوسم HTML كبديل

1. افتح [Google Search Console](https://search.google.com/search-console/) وسجّل الدخول بنفسك.
2. أضف موقعًا بنوع **URL prefix / بادئة عنوان URL**، وأدخل `https://alialsoodani.github.io/JABAL-Studio/` كاملًا مع HTTPS والشرطة الأخيرة.
3. اختر التحقق باستخدام **HTML tag / علامة HTML**. انسخ قيمة `content` من وسم `google-site-verification` الذي يعطيه Google.
4. ضع تلك القيمة فقط في `google_site_verification` داخل `site/config.json`، وانشر التعديل. هذه قيمة تحقق تظهر في HTML العام، وليست كلمة مرور أو مفتاحًا لخدمة الذكاء الاصطناعي.
5. بعد نجاح نشر **Project website**، اضغط **Verify / تحقّق** في Search Console. أبقِ الوسم في الموقع؛ يتحقق Google من وجوده لاحقًا أيضًا.
6. من **Sitemaps** أرسل `sitemap.xml`. افحص عنوان الصفحة العربية والإنجليزية في **URL Inspection**، واختبر العنوان المباشر ثم اطلب الفهرسة إن كان ذلك متاحًا.

طلب الفهرسة ليس تأكيدًا على إدراج الصفحة. تكرار الطلب لنفس العنوان لا يسرّع الزحف. قد يستغرق أيامًا إلى أسابيع، وتوضح تقارير Search Console حالة الفهرسة والأسباب والعبارات التي ظهرت بها الصفحة لاحقًا.

صفحة مستودع `github.com` العادية لا تعطينا التحكم نفسه في HTML أو التحقق؛ صفحة GitHub Pages تتيح لنا ملفات الصفحة ووسم التحقق مباشرةً. لا نضيف `robots.txt` داخل مجلد المشروع الفرعي وكأنه يتحكم في المضيف كله؛ عنوان robots المعتمد للمضيف يكون في جذره. خريطة الموقع متاحة مباشرةً ويمكن إرسالها في Search Console.

## المساعدة في اكتشاف الصفحة

شارك رابط صفحة المشروع مع الاسم العربي والإنجليزي وشرح مفيد في صفحات عامة مناسبة تسمح بمشاركته. الصفحة تشرح التطبيق وتربط بملف EXE؛ رابط EXE وحده ليس صفحة تعريف. استخدم اسمًا ثابتًا وروابط وصفية، وانشر شروحًا أو أمثلة أصلية عند توفرها، مع الالتزام بحقوق التسجيلات وخصوصيتها.

أولوية المتابعة: اسم «جبل ستوديو»، و«JABAL Studio»، ثم عبارات أكثر تحديدًا مثل «برنامج تحسين الصوت على ويندوز دون إنترنت». العبارات العامة قد تتطلب محتوى وروابط ومنافسة أكبر. نراجع الأداء الفعلي في Search Console، ولا نستنتج ترتيبًا مضمونًا من وجود الكلمات فقط.

## المصادر الرسمية

- [Google: دليل تحسين محركات البحث للمبتدئين](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- [Google: التحقق من ملكية الموقع](https://support.google.com/webmasters/answer/9008080)
- [Google: طلب إعادة الزحف والفهرسة](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl)
- [Google: الصفحات بلغات مختلفة](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Google: خرائط الموقع](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview)
- [GitHub Pages: استضافة موقع للمشروع](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- [GitHub: النشر بسير عمل مخصص](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [GitHub: تصنيف المستودع بالوسوم](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics)
