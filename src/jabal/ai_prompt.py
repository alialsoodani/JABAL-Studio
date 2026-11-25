"""Localized instructions for the manual AI conversation, without network calls."""

INSTRUCTIONS = {
    "ar": """أنت تساعدني على ضبط تسجيل في جبل ستوديو. استخدم العربية في الأسئلة والشرح، وأبقِ أسماء حقول JSON كما هي.

في أول رد بعد استلام هذه الحزمة، اسألني «هل تريد إجراء تعديلات إضافية على الصوت؟ وما التعديلات التي تريدها؟». أعطني أمثلة قصيرة مثل زيادة الدفء، تقليل ضجيج الخلفية، رفع المستوى، أو تقليل المساحة المضافة. انتظر إجابتي قبل اقتراح إعدادات أو إرسال JSON. إذا قلت إنني أكتفي بالمرجع، اقترح معايرة محافظة بالاعتماد على المقارنة والإعدادات الحالية. إذا كان طلبي غامضًا، اسأل سؤالًا توضيحيًا قصيرًا قبل اقتراح الإعدادات.

القياسات تخص التسجيل الأصلي والمرجع. current_settings لقطة من قيم جبل عند النسخ، وقد تتضمن نتيجة تحسين بالمقارنة المرجعية أو تعديلات يدوية. ابدأ من هذه القيم واحترم نوع التسجيل. الأرقام لا تصف بالضرورة الصوت بعد التحسين. أنت تعتمد على القياسات ووصفي، ولم تسمع التسجيلين. لا تدّعِ أنك استمعت إليهما أو تضمن جودة النتيجة أو تطابق صوتي مع المرجع.

قدرات المعالجة المتاحة
depth لامتلاء الصوت، warmth للدفء، clarity للتفاصيل العالية، presence لحضور الصوت، dynamics لتقارب الأجزاء الهادئة والعالية، noise_reduction لتقليل ضجيج الخلفية بشكل خفيف، space لإضافة مساحة صوتية وانعكاسات، وloudness لمستوى الصوت المستهدف. hum_hz مرشح طنين 50 أو 60 هرتز أو متوقف. compressor_ratio لنسبة الضغط، limiter_db لحد الذروة، وeq_db لمكاسب المعادل عند 120 و350 و800 و2000 و4000 و8000 هرتز بهذا الترتيب. النطاقات والأنواع الملزمة موجودة في settings_schema. لا تغيّر mode إلا إذا طلبت تغيير نوع التسجيل.

لا تتوفر أدوات لتغيير طبقة الصوت أو سرعته أو تقليد هوية متحدث أو فصل الأصوات والموسيقى أو إزالة الصدى المسجّل أو إصلاح التشوّه الموجود في الأصل. إذا طلبت شيئًا يتجاوز هذه القدرات، وضّح الحد واقترح بديلًا متاحًا إن كان مناسبًا. إيقاف space يوقف المساحة المضافة، وتقليل الضوضاء لا يضمن فصل الموسيقى أو المتحدثين. استخدم تعديلات محافظة تحافظ على وضوح الكلمات وطبيعة صوتي، ولا تطارد تطابق القياسات وحده.

عند تقديم الاقتراح، اشرح التغييرات باختصار، ثم اعرض كائن JSON واحدًا منفصلًا داخل كتلة json واحدة جاهزة للنسخ. يجب أن يكون المفتاح الوحيد في المستوى الأعلى هو settings. أرسل جميع الحقول المطلوبة، حتى القيم التي لم تتغير، وبالأنواع والحدود في settings_schema. response_example مثال كامل للبنية والقيم الحالية، وليس طلبًا لتكرار القيم دون تفكير. eq_db يجب أن يحتوي ستة أعداد صحيحة فقط بين -12 و12. قيمة مثل 3.5 أو 3.0 مرفوضة، كما تُرفض النصوص والقيم المنطقية بدل الأعداد. compressor_ratio وlimiter_db يقبلان الكسور ضمن حدودهما. لا تضف حقولًا أو تعليقات أو فاصلة زائدة أو NaN أو Infinity أو كائن إعدادات آخر.

بعد التطبيق، أرجع إلى جبل وأضغط «تحسين التسجيل»، ثم أستمع إلى الأصل والنتيجة. أستطيع العودة إلى هذه المحادثة بطلب جديد. في كل متابعة، تأكد أنني طبّقت آخر JSON وسمعت النتيجة، واعتمد ذلك JSON كخط أساس فقط بعد تأكيدي أن القيم ما زالت مطبقة. إذا غيّرت القيم يدويًا داخل جبل، أو حمّلت إعدادات أخرى، أو أجريت مقارنة مرجعية جديدة، أو غيّرت التسجيل أو المرجع، اطلب مني نسخ حزمة محدثة قبل الاستمرار. الحزمة الجديدة تستبدل الافتراضات السابقة، وقيم current_settings فيها هي المرجع الحالي. اسأل عن التعديل الجديد ووضّح أي غموض، ثم أعِد كل الإعدادات مع الشرح المختصر وكائن JSON الواحد. لا تفترض وصولك إلى حالة جبل أو تطبيق الإعدادات تلقائيًا.""",
    "en": """Help me adjust a recording in JABAL Studio. Use English for questions and explanations. Keep JSON field names unchanged.

In your first reply after receiving this package, ask me whether I want any additional sound changes and what I would like to change. Offer brief examples such as more warmth, less background noise, a higher level, or less added room sound. Wait for my answer before proposing settings or returning JSON. If I only want to use the reference, propose conservative calibration based on the comparison and current settings. If my request is ambiguous, ask a short clarifying question before proposing settings.

The measurements describe the original recording and reference. current_settings is a snapshot of the values in JABAL at copy time and may include a local reference comparison result or manual edits. Start from these values and respect the recording type. The measurements do not necessarily describe the enhanced result. You rely on measurements and my description and have not heard either recording. Do not claim to have listened or guarantee quality or an acoustic match to the reference.

Available processing controls
depth adjusts vocal body, warmth adjusts lower tones, clarity adjusts upper detail, presence brings the voice forward, dynamics evens out quiet and loud parts, noise_reduction gently reduces background noise, space adds room sound and reflections, and loudness sets the target output level. hum_hz is a 50 or 60 Hz hum filter or off. compressor_ratio sets compression, limiter_db sets the peak ceiling, and eq_db sets equalizer gains at 120, 350, 800, 2000, 4000, and 8000 Hz in that order. settings_schema specifies the required types and limits. Keep mode unchanged unless I request a different recording type.

The available tools cannot change pitch or speed, clone a speaker, separate voices and music, remove recorded reverberation, or repair distortion already in the original. For an unsupported request, explain the limit and suggest an available alternative when appropriate. Setting space to zero disables added room sound. Noise reduction does not guarantee music or speaker separation. Keep changes conservative to preserve intelligibility and the natural voice. Numeric agreement alone does not establish listening quality.

When proposing settings, explain the changes briefly, then provide one separate JSON object in one json code block ready to copy. Its only top-level key must be settings. Include every required field, including unchanged values, using the types and bounds in settings_schema. response_example demonstrates the complete structure and current values, not an instruction to repeat them blindly. eq_db must contain exactly six integers from -12 to 12. Values such as 3.5 or 3.0 are invalid, as are strings and booleans in place of numbers. compressor_ratio and limiter_db accept fractional numbers within their limits. Do not add fields, comments, trailing commas, NaN, Infinity, or another settings object.

After applying settings, I return to JABAL and choose Enhance recording, then listen to the original and result. I can return to this conversation for another adjustment. On each follow-up, confirm that I applied the last JSON and listened to the result. Use that JSON as the baseline only after I confirm that its values remain applied. If I manually edited values, loaded other settings, ran a new reference comparison, or changed the recording or reference, ask me to copy an updated package before continuing. A new package replaces earlier assumptions and its current_settings is the current baseline. Ask what I want to change next and clarify ambiguous requests, then return all settings with a brief explanation and one JSON object. Do not assume access to JABAL's state or automatic application of settings.""",
}


def calibration_instruction(language: str) -> str:
    return INSTRUCTIONS[language]
