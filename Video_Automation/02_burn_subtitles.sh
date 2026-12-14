#!/usr/bin/env bash
# 02_burn_subtitles.sh
# --------------------
# حرق ملف الترجمة على الفيديو بمحرك libass المدمج في FFmpeg.
#
# الاستخدام:
#   bash 02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4
#   FONT="Noto Naskh Arabic" SIZE=20 bash 02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4
#
# المتغيرات (كلها اختيارية):
#   FONT   اسم الخط المثبت على الجهاز (للعربي: Noto Naskh Arabic أو Cairo)
#   SIZE   حجم الخط
#   MARGIN   المسافة من تحت (بالنسبة لارتفاع الفيديو)
set -euo pipefail

IN="${1:?محتاج الفيديو: bash 02_burn_subtitles.sh IN.mp4 SUBS.srt OUT.mp4}"
SUBS="${2:?محتاج ملف الترجمة}"
OUT="${3:?محتاج ملف الخروج}"

FONT="${FONT:-Noto Naskh Arabic}"
SIZE="${SIZE:-20}"
MARGIN="${MARGIN:-60}"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg مش موجود. ثبته الأول: winget install Gyan.FFmpeg" >&2
  exit 1
fi
[ -f "$IN" ] || { echo "الفيديو مش موجود: $IN" >&2; exit 1; }
[ -f "$SUBS" ] || { echo "ملف الترجمة مش موجود: $SUBS" >&2; exit 1; }

# FFmpeg على ويندوز بيفهم المسارات بشكل أفضل لو كانت شرطة مايلة عادية،
# والنقطتين في "C:" لازم يتفلتوا جوه فلتر subtitles.
to_filter_path() {
  local p="$1"
  p="${p//\\//}"
  printf '%s' "$p" | sed 's/:/\\:/g'
}

SUBS_ESCAPED="$(to_filter_path "$SUBS")"

STYLE="FontName=${FONT},FontSize=${SIZE},PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=${MARGIN},Alignment=2"

echo "→ بحرق الترجمة بالخط: $FONT (حجم $SIZE) ..."
ffmpeg -hide_banner -loglevel error -y -i "$IN" \
  -vf "subtitles='${SUBS_ESCAPED}':force_style='${STYLE}'" \
  -c:v libx264 -preset medium -crf 20 -c:a copy "$OUT"

echo "✓ الفيديو النهائي: $OUT"
echo "  لو الحروف العربية طلعت مقطّعة، غيّر الخط: FONT=\"Cairo\" bash 02_burn_subtitles.sh ..."
