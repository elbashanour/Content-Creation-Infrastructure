# Visuals: الصور وتجهيزها

المرحلة اللي بتطلع منها صور الفيديو بمقاس صح وخلفية نظيفة.

## الأدوات المستخدمة هنا

| الأداة | الوظيفة في هذا المجلد | الرخصة |
|---|---|---|
| ComfyUI | توليد صور محلياً من وصف نصي (محتاج كارت شاشة) | GPL-3.0 |
| rembg | إزالة خلفية الصور، للمنتجات والأشخاص | MIT |
| Pillow | قص وتكبير وتجهيز المقاسات | MIT-CMU |

## مهم على الأجهزة بدون كارت شاشة

توليد الصور محلياً (ComfyUI / Stable Diffusion / FLUX) محتاج كارت شاشة بـ 6 جيجا VRAM على الأقل. على جهاز 8 جيجا رام بدون كارت، التوليد هيبقى بطيء جداً (دقايق للصورة) أو هيقف.

اللي بيشتغل على أي جهاز: `rembg` و `Pillow`. يعني لو جبت صور من مكتبة مجانية أو صوّرت المنتج بنفسك، تقدر تجهّزها بالكامل على جهازك.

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
pip install -r Visuals/requirements.txt
```

أول مرة `rembg` بيشتغل، بينزّل النموذج (حوالي 176 ميجا) مرة واحدة بس.

**مهم:** `rembg` محتاج Python 3.12 أو أحدث. لو عندك نسخة أقدم، `pip install -r Visuals/requirements.txt` هيفشل. ثبّت `pip install pillow` بدل منه، وكل حاجة هتشتغل ما عدا `02_remove_background.py`.

## الترتيب

من جذر المستودع:

```bash
# 1) توليد صور (لو عندك كارت شاشة و ComfyUI شغال)
python Visuals/01_generate_images.py --prompts data/prompts.txt --out data/images --width 1080 --height 1920

# 2) إزالة الخلفية (لصور المنتجات والأشخاص)
python Visuals/02_remove_background.py --images data/raw --out data/cutout

# 3) تجهيز المقاسات للفيديو
python Visuals/03_prepare_slides.py --images data/cutout --out data/slides --size 1080x1920
```

ملف `data/prompts.txt`: وصف واحد في كل سطر، وكل سطر بيطلع صورة.

`01_generate_images.py` بيستخدم `comfyui_workflow.example.json` كقالب. تجيب الـ workflow بتاعك من ComfyUI بـ Settings > Enable Dev mode Options، وبعدين زرار Export (API)، وحط مساره بـ `--workflow`.

## نصيحة على المقاسات

- فيديو رأسي (ريلز / شورتس / تيك توك): 1080×1920
- فيديو مربع: 1080×1080
- فيديو أفقي (يوتيوب): 1920×1080

جهّز الصور على المقاس النهائي قبل المونتاج، عشان الفيديو ما يطلعش فيه حدود سودة أو تشويه. وضع `--mode pad` بيحط الصورة كاملة على خلفية مموّهة منها لو مش عايز تقص أي جزء.
