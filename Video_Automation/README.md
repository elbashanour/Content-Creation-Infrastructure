# Video_Automation: التجميع والترجمة والمونتاج الآلي

المرحلة الأخيرة: الصور + الصوت + الترجمة بيتحولوا لملف فيديو واحد جاهز للنشر.

## الأدوات المستخدمة هنا

| الأداة | الوظيفة في هذا المجلد | الرخصة |
|---|---|---|
| FFmpeg | المحرك الأساسي: دمج، قص، ضغط، حرق الترجمة، معايرة الصوت | LGPL-2.1+ / GPL-2.0+ |
| MoviePy | تجميع الصور مع الصوت بالكود، من غير برنامج مونتاج | MIT |
| pysubs2 | تعديل ملفات الترجمة (توقيت، خط، دمج) | MIT |
| auto-editor | قص السكوت والوقت الميت أوتوماتيك | Unlicense |
| Manim | رسومات توضيحية متحركة (أرقام ومخططات) | MIT |
| OBS Studio | تسجيل الشاشة أو الكاميرا لو محتاج تصوّر بنفسك | GPL-2.0 |

## التثبيت

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

FFmpeg لازم يكون متثبت على مستوى الجهاز (شوف README الرئيسي).

## الترتيب

```bash
# 1) صور + صوت → فيديو مسودة
python 01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4

# 2) حرق الترجمة على الفيديو
bash 02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4

# 3) (اختياري) دمج أكتر من مقطع + موسيقى خلفية
bash 03_concat_and_mix.sh data/final.mp4 data/intro.mp4 --music data/music.mp3 --out data/published.mp4

# 4) (اختياري) قص السكوت من فيديو مسجّل
bash 04_auto_cut_silence.sh data/raw_recording.mp4 data/clean.mp4
```

## ليه الترجمة بتتحرق بـ FFmpeg مش بـ MoviePy؟

لأن MoviePy بيرسم النص عن طريق ImageMagick، وده أكتر حاجة بتتعطل على ويندوز. FFmpeg بيرسم الترجمة بمحرك libass المدمج، أسرع وأنضف، وبيتعامل مع العربي صح (شكل الحروف واتجاه الكتابة).

## مهم للعربي في الترجمة

محرك libass محتاج خط بيدعم العربي. ثبّت خط زي **Cairo** أو **Noto Naskh Arabic** على الجهاز، وبعدين مرر اسمه:

```bash
FONT="Noto Naskh Arabic" bash 02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4
```
