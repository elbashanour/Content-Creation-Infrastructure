# Video_Automation: التجميع والترجمة والمونتاج الآلي

المرحلة الأخيرة: الصور + الصوت + الترجمة بيتحولوا لملف فيديو واحد جاهز للنشر.

## الأدوات المستخدمة هنا

| الأداة | الوظيفة في هذا المجلد | الرخصة |
|---|---|---|
| FFmpeg | المحرك الأساسي: دمج، قص، ضغط، حرق الترجمة، معايرة الصوت | LGPL-2.1+ / GPL-2.0+ |
| MoviePy | تجميع الصور مع الصوت بالكود، من غير برنامج مونتاج | MIT |
| auto-editor | قص السكوت والوقت الميت أوتوماتيك | Unlicense |
| Manim | رسومات توضيحية متحركة (أرقام ومخططات) | MIT |
| OBS Studio | تسجيل الشاشة أو الكاميرا لو محتاج تصوّر بنفسك | GPL-2.0 |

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
pip install -r Video_Automation/requirements.txt
```

FFmpeg لازم يكون متثبت على مستوى الجهاز (شوف README الرئيسي). لو هتستخدم `04_auto_cut_silence.py`، ثبّت كمان `pip install auto-editor`.

## الترتيب

من جذر المستودع:

```bash
# 1) صور + صوت → فيديو مسودة
python Video_Automation/01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4

# 2) حرق الترجمة على الفيديو
python Video_Automation/02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4

# 3) (اختياري) دمج أكتر من مقطع + موسيقى خلفية
python Video_Automation/03_concat_and_mix.py data/final.mp4 data/intro.mp4 --music data/music.mp3 --out data/published.mp4

# 4) (اختياري) قص السكوت من فيديو مسجّل
python Video_Automation/04_auto_cut_silence.py data/raw_recording.mp4 data/clean.mp4
```

## ليه الترجمة بتتحرق بـ FFmpeg مش بـ MoviePy؟

لأن MoviePy بيرسم النص عن طريق ImageMagick، وده أكتر حاجة بتتعطل على ويندوز. FFmpeg بيرسم الترجمة بمحرك libass المدمج، أسرع وأنضف، وبيتعامل مع العربي صح (شكل الحروف واتجاه الكتابة).

## مهم للعربي في الترجمة

المستودع فيه خط عربي جاهز في `fonts/`، و`02_burn_subtitles.py` بيوجّه libass للمجلد ده أوتوماتيك، فالترجمة بتطلع مظبوطة على أي جهاز حتى لو مفيش خط عربي متثبت في النظام.

لو عايز خط تاني:

```bash
python Video_Automation/02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4 --font "Cairo"
```

وحجم الخط والمسافة من تحت بيتظبطوا بـ `--size` و `--margin` (الافتراضي 15 و40، مناسبين لفيديو رأسي 1080×1920).
