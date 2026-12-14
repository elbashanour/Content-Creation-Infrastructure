# البنية التحتية لصناعة المحتوى

[English version →](README.en.md)

**In short:** a free, open-source stack for making a full video on your own machine. Research and scripting, voiceover and transcription, images, and automated editing. 28 open-source tools with licenses that allow commercial use, runnable templates, and one pipeline script. No subscriptions, no API keys, no paid services.

---

مستودع فيه كل الأدوات المجانية اللي تحتاجها لتصنيع فيديو كامل: من الفكرة، للسكريبت، للتعليق الصوتي، للصور، للمونتاج النهائي. كل أداة هنا مفتوحة المصدر ورخصتها تسمح بالاستخدام الشخصي والتجاري، ومفيش اشتراك ولا سعر ولا خدمة مدفوعة.

الفكرة ببساطة: بدل ما تدفع شهرياً لخمس خدمات مختلفة، كل حاجة بتشتغل على جهازك، وبتكلفتك الوحيدة هي وقت الجهاز.

## إيه اللي جوه المستودع

```
Content-Creation-Infrastructure/
├── Scripts/            المرحلة 1: البحث عن المعلومة وكتابة السكريبت
├── Audio/              المرحلة 2 و 3: تحويل النص لصوت، وتفريغ الصوت لنص
├── Visuals/            المرحلة 4: الصور وخلفياتها وتجهيزها
├── Video_Automation/   المرحلة 5: تجميع الفيديو والترجمة والمونتاج الآلي
├── pipeline.sh         سكريبت واحد يشغّل المراحل كلها بالترتيب
└── config.example.env  إعدادات المشروع (انسخه لـ .env)
```

كل مجلد فيه: `README.md` صغير بيشرح أدواته، ملف `requirements.txt`، وقوالب جاهزة للتشغيل.

## قبل ما تبدأ: تجهيز الجهاز

المتطلبات الأساسية (مرة واحدة بس):

1. **بايثون 3.12 أو أحدث**
   - ويندوز: `winget install Python.Python.3.12`
   - أو من https://www.python.org/downloads/
   - مهم: علّم على "Add Python to PATH" وقت التثبيت.

2. **FFmpeg** (المحرك اللي بيقرأ ويكتب كل ملفات الصوت والفيديو)
   - ويندوز: `winget install Gyan.FFmpeg`
   - أو من https://www.gyan.dev/ffmpeg/builds/ (نزّل `ffmpeg-release-essentials.zip` وفك الضغط وضيف مجلد `bin` للـ PATH)
   - للتأكد: `ffmpeg -version`

3. **Ollama** (بيشغّل نماذج اللغة على جهازك، مجاناً وبدون إنترنت)
   - من https://ollama.com/download
   - بعد التثبيت: `ollama pull qwen2.5:7b`
   - للتأكد: `ollama list`

4. **Git** (عشان تنزّل الأدوات وتحدّثها)
   - `winget install Git.Git`

بعد كده، لكل مجلد هتشتغل فيه:

```bash
cd Scripts
python -m venv .venv
.venv\Scripts\activate      # على لينكس/ماك: source .venv/bin/activate
pip install -r requirements.txt
```

## خط الإنتاج: إزاي الأدوات بتمشي مع بعض

```
    فكرة  →  بحث  →  سكريبت  →  تعليق صوتي  →  ترجمة موقوتة  →  صور  →  فيديو
     (1)      (2)       (3)          (4)              (5)            (6)      (7)
```

1. **الفكرة والسكريبت**: بتكتب إيه اللي عايز تقوله، والأداة بتساعدك ترتبه في مقدمة ومتن وخاتمة.
2. **البحث**: بتجيب النصوص من المقالات والملفات وتنضّفها، عشان النموذج يشتغل على معلومة حقيقية مش على تخمين.
3. **التعليق الصوتي**: النص بيتحول لصوت بشري اصطناعي محلي.
4. **التفريغ والتوقيت**: الصوت بيترجع نص تاني، بس هذه المرة بوقت لكل كلمة، وده اللي بيصنع الترجمة المكتوبة.
5. **الصور**: صور خلفية أو رسومات توضيحية، مع إزالة الخلفية وتجهيز المقاسات.
6. **التجميع**: الصور + الصوت + الترجمة بيتحولوا لملف فيديو واحد.

## الأدوات: كل أداة ووظيفتها ورخصتها

### 1) Scripts: الفكرة والبحث وكتابة السكريبت

| الأداة | بتعمل إيه | الرخصة | الرابط |
|---|---|---|---|
| Ollama | بيشغّل نماذج اللغة على جهازك بدون إنترنت وبدون فلوس | MIT | https://github.com/ollama/ollama |
| Fabric | مكتبة أوامر جاهزة (تلخيص، استخراج أفكار، تحسين نص) من الترمنال | MIT | https://github.com/danielmiessler/fabric |
| Trafilatura | بيسحب نص المقالة الصافي من أي لينك، بدون إعلانات ولا قوائم | Apache-2.0 | https://github.com/adbar/trafilatura |
| MarkItDown | بيحوّل PDF و Word و PowerPoint لـ Markdown يقرأه النموذج | MIT | https://github.com/microsoft/markitdown |
| SearXNG | محرك بحث تجميعي تشغّله بنفسك، للبحث بدون مفاتيح API | AGPL-3.0 | https://github.com/searxng/searxng |
| LanguageTool | تصحيح إملائي ونحوي للسكريبت قبل التسجيل | LGPL-2.1 | https://github.com/languagetool-org/languagetool |

### 2) Audio: الصوت والكلام

| الأداة | بتعمل إيه | الرخصة | الرابط |
|---|---|---|---|
| Piper | تحويل النص لصوت سريع وخفيف، شغال على المعالج العادي | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl |
| Chatterbox | تحويل نص لصوت بتعبير أعلى (انفعال، توقف، تأكيد) | MIT | https://github.com/resemble-ai/chatterbox |
| Coqui TTS (نسخة مُصانة) | أصوات متعددة اللغات واستنساخ صوت من عينة قصيرة | MPL-2.0 | https://github.com/idiap/coqui-ai-TTS |
| faster-whisper | تفريغ الصوت لنص بسرعة على المعالج، نسخة محسّنة من Whisper | MIT | https://github.com/SYSTRAN/faster-whisper |
| whisper.cpp | نفس Whisper بدون بايثون، لملفات صوت طويلة | MIT | https://github.com/ggml-org/whisper.cpp |
| WhisperX | تفريغ بتوقيت لكل كلمة، وده أساس الترجمة المكتوبة | BSD-2-Clause | https://github.com/m-bain/whisperX |
| Silero VAD | بيعرف فين الكلام وفين السكوت، لتقطيع الصوت وتنضيفه | MIT | https://github.com/snakers4/silero-vad |
| DeepFilterNet | إزالة ضوضاء الخلفية من التسجيل (مروحة، شارع، صدى) | MIT / Apache-2.0 | https://github.com/Rikorose/DeepFilterNet |
| Audacity | تنظيف صوتي يدوي لما تحتاج تدخّل بأذنك | GPL-2.0 | https://github.com/audacity/audacity |

### 3) Visuals: الصور

| الأداة | بتعمل إيه | الرخصة | الرابط |
|---|---|---|---|
| ComfyUI | توليد صور على جهازك بسلسلة خطوات مرئية (محتاج كارت شاشة) | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI |
| Stable Diffusion WebUI | واجهة أبسط لتوليد الصور محلياً | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| FLUX.1-schnell | نموذج صور مفتوح الأوزان ورخصته تسمح بالاستخدام التجاري | Apache-2.0 | https://github.com/black-forest-labs/flux |
| rembg | إزالة خلفية الصور دفعة واحدة | MIT | https://github.com/danielgatis/rembg |
| Pillow | قص، تصغير، تكبير، كتابة على الصور، وتجهيز المقاسات | MIT-CMU | https://github.com/python-pillow/Pillow |
| ImageMagick | أوامر سريعة لتحويل وتجميع مئات الصور | ImageMagick License | https://github.com/ImageMagick/ImageMagick |
| chaiNNer | تكبير الصور القديمة وتحسين جودتها بسلسلة خطوات | GPL-3.0 | https://github.com/chaiNNer-org/chaiNNer |

### 4) Video_Automation: الفيديو والترجمة

| الأداة | بتعمل إيه | الرخصة | الرابط |
|---|---|---|---|
| FFmpeg | المحرك الأساسي: قص، دمج، ضغط، حرق الترجمة، معايرة الصوت | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg |
| MoviePy | مونتاج بالكود: صور + صوت + مؤثرات، من غير ما تفتح برنامج | MIT | https://github.com/Zulko/moviepy |
| pysubs2 | قراءة وكتابة ملفات الترجمة SRT و ASS وتعديل توقيتها | MIT | https://github.com/tkarabela/pysubs2 |
| auto-editor | بيقص السكوت والوقت الميت من الفيديو أوتوماتيك | Unlicense | https://github.com/WyattBlue/auto-editor |
| Manim | رسومات توضيحية متحركة (أرقام، معادلات، مخططات) بالكود | MIT | https://github.com/ManimCommunity/manim |
| OBS Studio | تسجيل الشاشة والكاميرا لما تحتاج تصوّر بنفسك | GPL-2.0 | https://github.com/obsproject/obs-studio |

## إزاي تشغّل مشروع كامل: مثال فيديو 60 ثانية

كل الأوامر دي مكتوبة جوه الملفات نفسها، اللي عليك تعمله إنك تعدّل المسارات.

```bash
# 1) تجهيز الإعدادات مرة واحدة
cp config.example.env .env

# 2) البحث: حوّل اللينكات أو ملفات PDF لنصوص نضيفة
python Scripts/01_collect_sources.py --urls "https://example.com/article" --out data/research

# 3) أفكار + مخطط
python Scripts/02_idea_and_outline.py --notes data/research --topic "موضوع الفيديو" --out data/outline.md

# 4) السكريبت الكامل
python Scripts/03_write_script.py --outline data/outline.md --seconds 60 --out data/script.txt

# 5) تدقيق لغوي (اختياري)
python Scripts/04_check_script.py --file data/script.txt

# 6) تعليق صوتي
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav

# 7) تنظيف الصوت ومعايرته
bash Audio/03_clean_audio.sh data/voice.wav data/voice_clean.wav

# 8) ترجمة موقوتة من الصوت نفسه (أدق من التوقيت التقديري)
python Audio/02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt

# 9) الصور: جهّز مقاسات الفيديو
python Visuals/03_prepare_slides.py --images data/images --out data/slides --size 1080x1920

# 10) الفيديو
python Video_Automation/01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4
bash Video_Automation/02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4
```

أو كله مرة واحدة: `bash pipeline.sh` بعد ما تعدّل المتغيرات فوقه.

## ملاحظات مهمة على جهازك

جهازك الحالي (Intel i5-4590، رام 8 جيجا، بدون كارت شاشة) يشغّل من غير مشاكل:

- Ollama بنموذج صغير زي `qwen2.5:3b` أو `llama3.2:3b` (7b هيشتغل بس أبطأ، توقّع دقيقة أو دقيقتين للرد)
- Piper للتعليق الصوتي (سريع جداً على المعالج)
- faster-whisper بنموذج `small` أو `base` (نموذج `large` مش هيستحمل)
- FFmpeg و MoviePy و Pillow و rembg و auto-editor

أما **توليد الصور محلياً (ComfyUI / Stable Diffusion / FLUX)** فمحتاج كارت شاشة بـ 6 جيجا VRAM على الأقل. على جهازك الحالي هيشتغل ببطء شديد (دقائق للصورة الواحدة) أو هيقف. الحل العملي: استخدم صور من مكتبات مجانية مرخّصة، أو شغّل التوليد على جهاز بكارت شاشة لما يتوفر. القوالب موجودة وجاهزة، بس محتاجة العتاد.

## قواعد المستودع

- **كله مجاني ومفتوح المصدر**: مفيش أي أداة هنا مدفوعة أو تجربة محدودة. الرخص المذكورة أعلاه كلها تسمح بالاستخدام التجاري، ما عدا حالة واحدة: GPL و AGPL بتلزمك إنك لو عدّلت الأداة نفسها ووزّعتها، توزّع التعديل بنفس الرخصة. استخدامك للأداة في شغلك مش بيلزمك تنشر حاجة.
- **مفيش أسرار في المستودع**: المفاتيح وكلمات السر بتتكتب في `.env` بس، والملف ده مستثنى في `.gitignore`.
- **اقتصادي**: كل القوالب بتشتغل محلياً. مفيش أي أمر بيستهلك رصيد أو API مدفوع. النماذج بتتنزّل مرة واحدة وتشتغل للأبد.
- **آمن**: مفيش سكريبت هنا بيعمل حاجة غريبة على جهازك. كل ملف مكتوب عشان تقرأه قبل ما تشغّله.

### رخص النماذج (حاجة مختلفة عن رخص الأدوات)

الأدوات نفسها مفتوحة المصدر زي ما هو مكتوب فوق. لكن **الأوزان** اللي بتشتغل جواها ليها رخص لوحدها، ودي حاجة تستاهل تعرفها لو هتستخدم المحتوى تجارياً:

- Whisper (نماذج التفريغ): MIT، استخدام تجاري حر.
- Piper (أصوات التعليق): رخصة الصوت نفسه بتتحدد في صفحة كل صوت على HuggingFace، وأغلبها مجاني للاستخدام التجاري.
- FLUX.1-schnell: Apache-2.0، استخدام تجاري مسموح.
- Stable Diffusion 1.5: رخصة CreativeML OpenRAIL-M، بتسمح بالاستخدام التجاري مع قيود على الاستخدامات الضارة.
- Kokoro و Chatterbox: Apache-2.0 و MIT.

القاعدة العملية: قبل ما تنشر محتوى تجاري، افتح صفحة النموذج اللي استخدمته واقرا رخصته. الحاجة الوحيدة اللي بتتغير من نموذج لنموذج هي الأوزان، مش الأدوات.

## لو حاجة مش شغالة

- `ffmpeg not found`: معملتش إضافة للـ PATH، أو محتاج تقفل الترمنال وتفتحه تاني.
- `ollama: connection refused`: خدمة Ollama مش شغالة، شغّلها من قائمة ابدأ.
- النموذج بطيء جداً: جرّب نموذج أصغر (`qwen2.5:3b`)، وقلّل `OLLAMA_NUM_CTX`.
- الترجمة مش مظبوطة مع الصوت: جرّب نموذج Whisper أكبر شوية (`small` بدل `base`)، وتأكد إن الصوت نضيف.

