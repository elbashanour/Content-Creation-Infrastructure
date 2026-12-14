#!/usr/bin/env bash
# pipeline.sh
# -----------
# سكريبت واحد بيشغّل خط الإنتاج كله بالترتيب، من البحث لحد الفيديو النهائي.
#
# قبل أول تشغيل:
#   1) عدّل المتغيرات تحت (الموضوع واللينكات والمقاس)
#   2) cp config.example.env .env واملأ المسارات
#   3) ثبّت مكتبات كل مجلد (شوف README الرئيسي)
#
# الاستخدام:
#   bash pipeline.sh
#   bash pipeline.sh --skip-images     # لو الصور جاهزة عندك في data/images
set -uo pipefail

# ====== عدّل من هنا ======
TOPIC="موضوع الفيديو"
SECONDS_TARGET=60
SIZE="1080x1920"
URLS=(
  # "https://example.com/article-1"
)
IMAGES_DIR="data/images"      # صور جاهزة أو ناتجة من التوليد
SKIP_IMAGES=0
# ========================

for arg in "$@"; do
  case "$arg" in
    --skip-images) SKIP_IMAGES=1 ;;
    *) echo "خيار غير معروف: $arg" >&2; exit 1 ;;
  esac
done

step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }
die()  { echo "توقفت: $1" >&2; exit 1; }

mkdir -p data

command -v python >/dev/null 2>&1 || die "بايثون مش موجود في PATH"
command -v ffmpeg >/dev/null 2>&1 || die "ffmpeg مش موجود في PATH (winget install Gyan.FFmpeg)"

step "1/8 جمع المصادر"
if [ ${#URLS[@]} -gt 0 ]; then
  python Scripts/01_collect_sources.py --urls "${URLS[@]}" --out data/research || die "فشل جمع المصادر"
else
  echo "مفيش لينكات محددة، هنستخدم اللي موجود في data/research"
  [ -d data/research ] || die "مفيش لينكات ومفيش مجلد data/research"
fi

step "2/8 المخطط"
python Scripts/02_idea_and_outline.py --notes data/research --topic "$TOPIC" --seconds "$SECONDS_TARGET" --out data/outline.md || die "فشل كتابة المخطط"

step "3/8 السكريبت"
python Scripts/03_write_script.py --outline data/outline.md --seconds "$SECONDS_TARGET" --out data/script.txt || die "فشل كتابة السكريبت"

step "4/8 التعليق الصوتي"
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav || die "فشل توليد الصوت"

step "5/8 تنضيف الصوت"
bash Audio/03_clean_audio.sh data/voice.wav data/voice_clean.wav || die "فشل تنضيف الصوت"

step "6/8 الترجمة الموقوتة"
python Audio/02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt || die "فشل التفريغ"

step "7/8 تجهيز الصور"
if [ "$SKIP_IMAGES" -eq 0 ]; then
  if [ -f data/prompts.txt ]; then
    python Visuals/01_generate_images.py --prompts data/prompts.txt --out "$IMAGES_DIR" || echo "  ! التوليد فشل، هنكمل بالصور الموجودة"
  else
    echo "  مفيش data/prompts.txt، هنستخدم الصور الموجودة في $IMAGES_DIR"
  fi
fi
python Visuals/03_prepare_slides.py --images "$IMAGES_DIR" --out data/slides --size "$SIZE" || die "فشل تجهيز الصور"

step "8/8 الفيديو"
python Video_Automation/01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4 || die "فشل تجميع الفيديو"
bash Video_Automation/02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4 || die "فشل حرق الترجمة"

printf '\n\033[1mخلص كله.\033[0m\n'
echo "الفيديو النهائي: data/final.mp4"
echo "السكريبت:        data/script.txt"
echo "الترجمة:         data/subs.srt"
