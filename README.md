![البنية التحتية لصناعة المحتوى](docs/banner.png)

# البنية التحتية لصناعة المحتوى

[English version →](README.en.md)

**In short:** a free, open-source stack for making a full video on your own machine. Research and scripting, voiceover and transcription, images, and automated editing. 14 tools wired to ready-to-run scripts, plus 14 more you can use by hand, all with licenses that allow commercial use. No subscriptions, no API keys, no paid services.

---

مستودع فيه كل الأدوات المجانية اللي تحتاجها لتصنيع فيديو كامل: من الفكرة، للسكريبت، للتعليق الصوتي، للصور، للمونتاج النهائي. كل أداة هنا مفتوحة المصدر ورخصتها تسمح بالاستخدام الشخصي والتجاري، ومفيش اشتراك ولا سعر ولا خدمة مدفوعة.

الفكرة ببساطة: بدل ما تدفع شهرياً لخمس خدمات مختلفة، كل حاجة بتشتغل على جهازك، وبتكلفتك الوحيدة هي وقت الجهاز.

## شوف النتيجة قبل ما تقرا

[![لقطة من الفيديو التجريبي](docs/demo-frame.png)](docs/demo.mp4)

فيديو ٤٩ ثانية اتعمل بالمستودع ده كله على جهاز بدون كارت شاشة: السكريبت، والتعليق الصوتي بصوت عربي محلي، والترجمة الموقوتة من الصوت نفسه، والشرائح، وتجميع الفيديو، وحرق الترجمة. كل الملفات اللي دخلت فيه موجودة في [`docs/sample/`](docs/sample): السكريبت، والمخطط، والشرائح، والترجمة.

حاجتين لازم تعرفهم عن الفيديو ده بالذات:

- **السكريبت مكتوب بإيد، مش من نموذج لغوي.** عشان كده التجربة بتشتغل في دقيقتين من غير ما تنزّل نموذج ٥ جيجا. لو عايز النموذج يكتب السكريبت، شيل `--sample` (شوف [خط الإنتاج](#خط-الإنتاج)).
- **الترجمة اتصححت بإيد بعد ما طلعت من Whisper.** النص الخام اللي طلع من الأداة زي ما هو موجود في [`docs/sample/subs-whisper-raw.srt`](docs/sample/subs-whisper-raw.srt) عشان تشوف الفرق بنفسك. على المعالج، Whisper بيغلط في الإملاء العربي، وده شيء طبيعي ومحتاج مراجعة سريعة قبل النشر.

## لمين المستودع ده

- للي بيعمل محتوى عربي وعايز صوت وترجمة مظبوطة، مش ترجمة آلية مكسّرة.
- للي جهازه من غير كارت شاشة، ومش عايز يدفع اشتراك شهري لأدوات بيستخدمها مرتين في الشهر.
- للي عايز يشغّل حاجة جاهزة ويعدّل عليها، مش يتعلم خمس برامج من الصفر.

## إيه اللي جوه المستودع

```
Content-Creation-Infrastructure/
├── pipeline.py         سكريبت واحد بيشغّل المراحل كلها بالترتيب (ويندوز ولينكس وماك)
├── Scripts/            المرحلة 1: البحث عن المعلومة وكتابة السكريبت
├── Audio/              المرحلة 2 و 3: تحويل النص لصوت، وتفريغ الصوت لنص
├── Visuals/            المرحلة 4: الصور وخلفياتها وتجهيزها
├── Video_Automation/   المرحلة 5: تجميع الفيديو والترجمة والمونتاج الآلي
├── fonts/              خط عربي مرفق، عشان الترجمة تطلع مظبوطة على أي جهاز
├── docs/               الفيديو التجريبي وملفاته، وصور الـ README
└── config.example.env  إعدادات المشروع (انسخه لـ .env)
```

كل مجلد فيه `README.md` صغير بيشرح أدواته، وملف `requirements.txt`، وقوالب جاهزة للتشغيل.

## التجهيز

الوقت الحقيقي للتجهيز من أول مرة: من ٣٠ لـ ٦٠ دقيقة، أغلبها تنزيل نماذج. بعد كده كل فيديو بياخد دقايق.

### 1) البرامج الأساسية (مرة واحدة)

| البرنامج | ويندوز | لينكس | ماك |
|---|---|---|---|
| Python 3.12+ | `winget install Python.Python.3.12` | `sudo apt install python3 python3-venv` | `brew install python@3.12` |
| FFmpeg | `winget install Gyan.FFmpeg` | `sudo apt install ffmpeg` | `brew install ffmpeg` |
| Ollama (اختياري، لكتابة السكريبت) | من https://ollama.com/download | `curl -fsSL https://ollama.com/install.sh \| sh` | `brew install ollama` |

مهم على ويندوز: علّم على "Add Python to PATH" وقت التثبيت، وبعد تثبيت FFmpeg اقفل الترمنال وافتحه تاني.

### 2) مكتبات بايثون

من جذر المستودع:

```bash
python -m venv .venv
```

```powershell
# ويندوز PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# لينكس وماك، أو Git Bash على ويندوز
source .venv/bin/activate
```

بعد كده:

```bash
pip install -r Scripts/requirements.txt -r Audio/requirements.txt -r Video_Automation/requirements.txt
pip install -r Visuals/requirements.txt
```

سطر `Visuals` فيه `rembg`، و`rembg` محتاج Python 3.12. لو عندك نسخة أقدم، شغّل `pip install pillow` بدل السطر التاني: كل المراحل هتشتغل، ما عدا إزالة خلفية الصور.

### 3) الإعدادات

```bash
cp config.example.env .env
```

```powershell
Copy-Item config.example.env .env
```

### 4) صوت Piper (مرة واحدة، ٦٣ ميجا)

1. افتح https://huggingface.co/rhasspy/piper-voices
2. اختار لغة وصوت، مثلاً العربي: `ar/ar_JO/kareem/medium/`
3. نزّل ملفين: `ar_JO-kareem-medium.onnx` و `ar_JO-kareem-medium.onnx.json`
4. حطهم في `models/piper/` جوه المستودع
5. عدّل المسارين في `.env`:
   ```
   PIPER_MODEL=./models/piper/ar_JO-kareem-medium.onnx
   PIPER_CONFIG=./models/piper/ar_JO-kareem-medium.onnx.json
   ```

**سرعة الكلام:** بتتظبط من `.env` بـ `PIPER_LENGTH_SCALE`. أقل = أسرع. الافتراضي في `config.example.env` هو `0.65` (حوالي ١١٠ كلمة/دقيقة)، وPiper الأصلي على `1.0` بيطلع بطيء للعربي (حوالي ٧٦ كلمة/دقيقة). `PIPER_GAP_MS` بيحدد الوقفة بين الجمل (١٨٠ مللي ثانية افتراضياً).

### 5) جرّب على طول

```bash
python pipeline.py --sample
```

ده بياخد السكريبت والشرائح الجاهزة في `docs/sample`، ويطلع لك فيديو كامل في `data/final.mp4`، ويطبع في الآخر زمن كل مرحلة.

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

### تشغيل المشروع كله بأمر واحد

```bash
# تجربة جاهزة، من غير نموذج لغوي ومن غير توليد صور
python pipeline.py --sample

# مشروع حقيقي: لينكات مصادر + موضوع، والنموذج يكتب المخطط والسكريبت
python pipeline.py --urls "https://ar.wikipedia.org/wiki/الإسكندرية" --topic "موضوع الفيديو" --seconds 60
```

`pipeline.py` بيطبع زمن كل مرحلة في الآخر. لو حابب تشغّل مرحلة لوحدها، الأوامر دي بالترتيب من جذر المستودع:

```bash
# 1) البحث: حوّل اللينكات أو ملفات PDF لنصوص نضيفة
python Scripts/01_collect_sources.py --urls "https://example.org/article" --out data/research

# 2) أفكار + مخطط
python Scripts/02_idea_and_outline.py --notes data/research --topic "موضوع الفيديو" --seconds 60 --out data/outline.md

# 3) السكريبت الكامل
python Scripts/03_write_script.py --outline data/outline.md --seconds 60 --out data/script.txt

# 4) تدقيق لغوي (اختياري، محتاج LanguageTool شغال)
python Scripts/04_check_script.py --file data/script.txt

# 5) تعليق صوتي
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav

# 6) تنظيف الصوت ومعايرته
python Audio/03_clean_audio.py data/voice.wav data/voice_clean.wav

# 7) ترجمة موقوتة من الصوت نفسه (أدق من التوقيت التقديري)
python Audio/02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt

# 8) الصور: جهّز مقاسات الفيديو
python Visuals/03_prepare_slides.py --images data/images --out data/slides --size 1080x1920

# 9) الفيديو
python Video_Automation/01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4
python Video_Automation/02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4
```

## الأدوات: كل أداة ووظيفتها ورخصتها

### اللي السكريبتات في المستودع ده بتشغّله فعلاً (١٤ أداة)

| الأداة | بتعمل إيه هنا | الرخصة | الرابط |
|---|---|---|---|
| Ollama | بيكتب المخطط والسكريبت على جهازك، بدون إنترنت | MIT | https://github.com/ollama/ollama |
| Trafilatura | بيسحب نص المقالة الصافي من أي لينك | Apache-2.0 | https://github.com/adbar/trafilatura |
| MarkItDown | بيحوّل PDF و Word و PowerPoint لـ Markdown | MIT | https://github.com/microsoft/markitdown |
| LanguageTool | تصحيح إملائي ونحوي للسكريبت (اختياري) | LGPL-2.1 | https://github.com/languagetool-org/languagetool |
| Piper | تحويل النص لصوت سريع وخفيف على المعالج | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl |
| faster-whisper | تفريغ الصوت لنص بوقت لكل مقطع، وده أساس الترجمة | MIT | https://github.com/SYSTRAN/faster-whisper |
| Silero VAD | بيفصل الكلام عن السكوت (شغال جوه faster-whisper) | MIT | https://github.com/snakers4/silero-vad |
| DeepFilterNet | إزالة ضوضاء الخلفية (اختياري: `--denoise deepfilter`) | MIT / Apache-2.0 | https://github.com/Rikorose/DeepFilterNet |
| ComfyUI | توليد صور محلياً (اختياري، محتاج كارت شاشة) | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI |
| rembg | إزالة خلفية الصور دفعة واحدة | MIT | https://github.com/danielgatis/rembg |
| Pillow | قص، تصغير، تكبير، وتجهيز المقاسات | MIT-CMU | https://github.com/python-pillow/Pillow |
| FFmpeg | قص، دمج، ضغط، حرق الترجمة، معايرة الصوت | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg |
| MoviePy | تجميع الصور مع الصوت بالكود | MIT | https://github.com/Zulko/moviepy |
| auto-editor | قص السكوت والوقت الميت (اختياري) | Unlicense | https://github.com/WyattBlue/auto-editor |

### أدوات كمان في الدليل، بتستخدمها بإيدك (١٤ أداة)

مفيش سكريبت في المستودع بيشغّل دول لوحده. مكتوبين هنا لأنهم مفيدين فعلاً في نفس الشغل، والرخصة بتاعتهم بتسمح بالاستخدام التجاري.

| الأداة | بتعمل إيه | الرخصة | الرابط |
|---|---|---|---|
| Fabric | مكتبة أوامر جاهزة (تلخيص، استخراج أفكار) من الترمنال | MIT | https://github.com/danielmiessler/fabric |
| SearXNG | محرك بحث تجميعي تشغّله بنفسك، بدون مفاتيح API | AGPL-3.0 | https://github.com/searxng/searxng |
| Chatterbox | تحويل نص لصوت بتعبير أعلى (انفعال، توقف) | MIT | https://github.com/resemble-ai/chatterbox |
| Coqui TTS (نسخة مُصانة) | أصوات متعددة اللغات واستنساخ صوت من عينة قصيرة | MPL-2.0 | https://github.com/idiap/coqui-ai-TTS |
| whisper.cpp | نفس Whisper بدون بايثون، لملفات صوت طويلة | MIT | https://github.com/ggml-org/whisper.cpp |
| WhisperX | توقيت لكل كلمة بدقة أعلى من faster-whisper | BSD-2-Clause | https://github.com/m-bain/whisperX |
| Audacity | تنظيف صوتي يدوي لما تحتاج تدخّل بأذنك | GPL-2.0 | https://github.com/audacity/audacity |
| Stable Diffusion WebUI | واجهة أبسط لتوليد الصور محلياً | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| FLUX.1-schnell | نموذج صور مفتوح الأوزان، استخدام تجاري مسموح | Apache-2.0 | https://github.com/black-forest-labs/flux |
| ImageMagick | أوامر سريعة لتحويل وتجميع مئات الصور | ImageMagick License | https://github.com/ImageMagick/ImageMagick |
| chaiNNer | تكبير الصور القديمة وتحسين جودتها | GPL-3.0 | https://github.com/chaiNNer-org/chaiNNer |
| pysubs2 | تعديل ملفات الترجمة SRT و ASS وتوقيتها | MIT | https://github.com/tkarabela/pysubs2 |
| Manim | رسومات توضيحية متحركة بالكود | MIT | https://github.com/ManimCommunity/manim |
| OBS Studio | تسجيل الشاشة والكاميرا لما تحتاج تصوّر بنفسك | GPL-2.0 | https://github.com/obsproject/obs-studio |

## العتاد: إيه اللي بيشتغل على إيه

| المرحلة | جهاز ٨ جيجا رام بدون كارت شاشة | محتاج كارت شاشة ٦ جيجا VRAM أو أكتر |
|---|---|---|
| البحث والسكريبت (Ollama) | يشتغل بنموذج `qwen2.5:3b`. الـ 7b يشتغل بس أبطأ | أسرع، وينفع نموذج أكبر |
| التعليق الصوتي (Piper) | يشتغل بسرعة على المعالج | مش محتاج |
| التفريغ (faster-whisper) | `small` أو `base` كويسين | `large` أسرع وأدق |
| الصور (rembg, Pillow) | يشتغل | مش محتاج |
| الفيديو (FFmpeg, MoviePy) | يشتغل | مش محتاج |
| توليد الصور (ComfyUI / SD / FLUX) | مش عملي: دقايق للصورة أو بيقف | يشتغل |

## قياسات الزمن

فيديو ٤٩ ثانية (سكريبت من ٦١ كلمة، ٦ شرائح، ترجمة عربي)، على جهاز بمعالج واحد و٢ جيجا رام بدون كارت شاشة، والنماذج منزّلة قبلها:

| المرحلة | الزمن |
|---|---|
| التعليق الصوتي (Piper) | ٥.١ ثانية |
| تنضيف الصوت (FFmpeg) | ٠.٥ ثانية |
| الترجمة (faster-whisper `small`) | ٣.٤ ثانية |
| تجهيز الشرائح (Pillow) | ٠.١ ثانية |
| تجميع الفيديو + حرق الترجمة | ٣٥.٦ ثانية |
| **الإجمالي** | **٤٤.٧ ثانية** |

أول تشغيل بياخد أطول، لأن النماذج بتتنزّل مرة واحدة. لو شغّلت `pipeline.py` على جهازك هيطبع لك الأرقام بتاعتك في الآخر.

### تم الاختبار على

لينكس (كونتينر)، Python 3.10.12، معالج واحد، ٢ جيجا رام، بدون كارت شاشة، FFmpeg مع libass، في ١٤ ديسمبر ٢٠٢٦. المراحل كلها اتجربت من غير `rembg` (اللي محتاج Python 3.12). أوامر ويندوز مكتوبة فوق، ومكتبات بايثون كلها ليها نسخ ويندوز جاهزة على PyPI، بس التجربة الكاملة اتعملت على لينكس.

## ويندوز: الحاجات اللي بتوقف الناس

- **مش محتاج Git Bash ولا WSL.** كل الأوامر بايثون، فبتشتغل في PowerShell أو cmd زي ما هي.
- **`Activate.ps1` بيترفض؟** شغّل مرة واحدة: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`
- **`python` مش معروف؟** غالباً "Add Python to PATH" ما اتعلّمش وقت التثبيت. أعد التثبيت وعلّم عليه.
- **الخط العربي في الترجمة**: المستودع فيه خط جاهز في `fonts/`، والسكريبت بيوجّه FFmpeg ليه، فالترجمة بتطلع مظبوطة حتى لو مفيش خط عربي متثبت في النظام.
- **المسارات في `.env`**: استخدم `/` أو حط المسار بين علامتي تنصيص.

## رخص النماذج (حاجة مختلفة عن رخص الأدوات)

الأدوات نفسها مفتوحة المصدر زي ما هو مكتوب فوق. لكن **الأوزان** اللي بتشتغل جواها ليها رخص لوحدها، ودي حاجة تستاهل تعرفها لو هتستخدم المحتوى تجارياً:

- Whisper (نماذج التفريغ): MIT، استخدام تجاري حر.
- Piper (أصوات التعليق): رخصة الصوت نفسه بتتحدد في صفحة كل صوت على HuggingFace، وأغلبها مجاني للاستخدام التجاري.
- FLUX.1-schnell: Apache-2.0، استخدام تجاري مسموح.
- Stable Diffusion 1.5: رخصة CreativeML OpenRAIL-M، بتسمح بالاستخدام التجاري مع قيود على الاستخدامات الضارة.
- Kokoro و Chatterbox: Apache-2.0 و MIT.
- الخط المرفق في `fonts/`: Noto Naskh Arabic برخصة SIL Open Font License، والنسخة الكاملة في `fonts/OFL.txt`.

القاعدة العملية: قبل ما تنشر محتوى تجاري، افتح صفحة النموذج اللي استخدمته واقرا رخصته. الحاجة الوحيدة اللي بتتغير من نموذج لنموذج هي الأوزان، مش الأدوات.

## قواعد المستودع

- **كله مجاني ومفتوح المصدر**: مفيش أي أداة هنا مدفوعة أو تجربة محدودة. الرخص المذكورة أعلاه كلها تسمح بالاستخدام التجاري، ما عدا حالة واحدة: GPL و AGPL بتلزمك إنك لو عدّلت الأداة نفسها ووزّعتها، توزّع التعديل بنفس الرخصة. استخدامك للأداة في شغلك مش بيلزمك تنشر حاجة.
- **مفيش أسرار في المستودع**: المفاتيح وكلمات السر بتتكتب في `.env` بس، والملف ده مستثنى في `.gitignore`.
- **اقتصادي**: كل القوالب بتشتغل محلياً. مفيش أي أمر بيستهلك رصيد أو API مدفوع.
- **آمن**: مفيش سكريبت هنا بيعمل حاجة غريبة على جهازك. كل ملف مكتوب عشان تقراه قبل ما تشغّله.

## لو حاجة مش شغالة

- `ffmpeg not found`: مش على الـ PATH، أو محتاج تقفل الترمنال وتفتحه تاني.
- `ollama: connection refused`: خدمة Ollama مش شغالة، شغّلها من قائمة ابدأ.
- `مفيش مصادر`: مرّر لينكات بـ `--urls`، أو شغّل `python pipeline.py --sample`.
- `مسار الصوت مش محدد`: نزّل صوت Piper وحط مساره في `.env` (شوف خطوة ٤ في التجهيز).
- النموذج بطيء جداً: جرّب نموذج أصغر (`qwen2.5:3b`)، وقلّل `OLLAMA_NUM_CTX`.
- الترجمة فيها أخطاء إملائية: طبيعي على المعالج. جرّب `WHISPER_MODEL=small` بدل `base`، وراجع النص قبل النشر.
- الترجمة مش مظبوطة مع الصوت: تأكد إنك بتفرّغ `data/voice_clean.wav` (بعد التنضيف)، مش الصوت الخام.
- التعليق الصوتي بطيء أو سريع زيادة: عدّل `PIPER_LENGTH_SCALE` في `.env` (أقل = أسرع، 0.65 الافتراضي)، أو جرّب `--length-scale` مع `Audio/01_tts_piper.py`.
- الحروف العربية طلعت مقطّعة في فيديو قديم اتحرق قبل تحديث المستودع: أعد الحرق بـ `python Video_Automation/02_burn_subtitles.py`.

## الرخصة

MIT. شوف [LICENSE](LICENSE).
