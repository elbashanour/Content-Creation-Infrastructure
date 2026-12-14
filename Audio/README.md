# Audio: التعليق الصوتي والتفريغ

المرحلة اللي بيخرج منها صوت نضيف، وترجمة موقوتة على نفس الصوت.

## الأدوات المستخدمة هنا

| الأداة | الوظيفة في هذا المجلد | الرخصة |
|---|---|---|
| Piper | تحويل السكريبت لصوت بشري محلي، سريع وخفيف | GPL-3.0 |
| Chatterbox Multilingual | صوت عربي فصحى على المعالج، بديل Piper لو اللكنة الأردنية مش مناسبة | MIT |
| faster-whisper | تفريغ الصوت لنص بوقت لكل مقطع، وده اللي بيصنع الترجمة | MIT |
| Silero VAD | تحديد الكلام والسكوت (شغال جوه faster-whisper) | MIT |
| DeepFilterNet | إزالة ضوضاء الخلفية (اختياري، لو التسجيل فيه دوشة) | MIT / Apache-2.0 |
| Audacity | تدخل يدوي لما تحتاج تصلّح حاجة بأذنك | GPL-2.0 |

FFmpeg هو اللي بيعمل التنضيف والمعايرة، وهو مثبت على مستوى الجهاز (شوف README الرئيسي).

## التثبيت

من **جذر المستودع**:

```bash
python -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1          # ويندوز PowerShell
```

```bash
source .venv/bin/activate           # لينكس / ماك / Git Bash
pip install -r Audio/requirements.txt
```

## تنزيل صوت Piper (مرة واحدة)

1. افتح https://huggingface.co/rhasspy/piper-voices
2. اختار لغة وصوت، مثلاً العربي: `ar/ar_JO/kareem/medium/`
3. نزّل ملفين: `ar_JO-kareem-medium.onnx` و `ar_JO-kareem-medium.onnx.json`
4. حطهم في `models/piper/` جوه المستودع
5. عدّل المسارين في `.env`:
   ```
   PIPER_MODEL=./models/piper/ar_JO-kareem-medium.onnx
   PIPER_CONFIG=./models/piper/ar_JO-kareem-medium.onnx.json
   ```

## سرعة الصوت

سرعة التعليق بتتظبط من `.env`:

```
PIPER_LENGTH_SCALE=0.65
PIPER_GAP_MS=180
```

- `PIPER_LENGTH_SCALE`: طول الفونيم في Piper. أقل = كلام أسرع. 1.0 هو افتراضي Piper، وطلع بطيء في التعليق العربي (حوالي ٧٦ كلمة/دقيقة). 0.65 بيدّي إيقاع حكي طبيعي (حوالي ١١٠ كلمة/دقيقة)، وتحت 0.55 الكلام بيبدأ يتقطّع وWhisper بيغلط فيه أكتر.
- `PIPER_GAP_MS`: وقفة قصيرة بين الجمل. السكربت بيقص السكوت الزايد اللي Piper بيسيبه في آخر كل جملة، وبعدين بيحط الوقفة دي، عشان الإيقاع يفضل ثابت.

تقدر تغيّرهم لأمر واحد بس من غير ما تعدّل `.env`:

```bash
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav --length-scale 0.6
```

## الترتيب

من جذر المستودع:

```bash
# 1) سكريبت → صوت
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav

# 2) تنضيف ومعايرة الصوت (بيخليه بمستوى صوت ثابت وواضح)
python Audio/03_clean_audio.py data/voice.wav data/voice_clean.wav

# 3) صوت → ترجمة موقوتة
python Audio/02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt
```

`02_transcribe_whisper.py` بيكتب كمان `data/subs.txt` (النص الكامل) و`data/subs.json` (التوقيت التفصيلي لكل مقطع).

## صوت فصحى بـ Chatterbox (اختياري)

لو لكنة صوت Piper العربي مش مناسبة، فيه بديل بترخيص MIT وبيعمل فصحى، وبيشتغل على المعالج من غير كارت شاشة. أمر واحد على ويندوز:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File Audio\setup_chatterbox_windows.ps1
```

الخطوات والأحجام والأوقات والأخطاء الشائعة كلها في [CHATTERBOX-AR.md](CHATTERBOX-AR.md).
المخرج WAV مونو 24000 هرتز، بيدخل على `03_clean_audio.py` زي صوت Piper بالظبط.

## ليه بنفرّغ الصوت بدل ما نحسب التوقيت؟

التوقيت المحسوب من عدد الكلمات بيطلع غلط دايماً، لأن الأرقام والأسماء بتاخد وقت أطول في النطق. لما تفرّغ الصوت اللي اتولد فعلاً، الترجمة تتظبط مع الكلام بالمللي ثانية، وده الفرق بين فيديو محترم وفيديو مرتجل.

## دقة الترجمة العربية

على المعالج، النموذج `small` أو `base` بيعملوا أخطاء إملائية في العربي. النص اللي بيطلع من Whisper محتاج مراجعة سريعة قبل النشر. لو عندك كارت شاشة، جرّب نموذج أكبر (`medium` أو `large`) من `.env` أو بـ `--model`.

النسخة الخام من ترجمة الفيديو التجريبي موجودة في `docs/sample/subs-whisper-raw.srt`، والنسخة اللي اتحرقت على الفيديو في `docs/sample/subs.srt`، عشان تشوف الفرق بنفسك.
