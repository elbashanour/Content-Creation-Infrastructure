#!/usr/bin/env bash
# 03_concat_and_mix.sh
# --------------------
# دمج أكتر من فيديو في فيديو واحد، وإضافة موسيقى خلفية بمستوى واطي.
#
# الاستخدام:
#   bash 03_concat_and_mix.sh main.mp4 intro.mp4 outro.mp4 --out data/published.mp4
#   bash 03_concat_and_mix.sh main.mp4 intro.mp4 --music data/music.mp3 --music-volume 0.12 --out data/published.mp4
set -euo pipefail

MUSIC=""
MUSIC_VOLUME="0.12"
OUT="data/published.mp4"
INPUTS=()

while [ $# -gt 0 ]; do
  case "$1" in
    --music) MUSIC="$2"; shift 2 ;;
    --music-volume) MUSIC_VOLUME="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    *) INPUTS+=("$1"); shift ;;
  esac
done

if [ ${#INPUTS[@]} -lt 1 ]; then
  echo "محتاج على الأقل فيديو واحد: bash 03_concat_and_mix.sh main.mp4 [intro.mp4 ...] --out OUT.mp4" >&2
  exit 1
fi

for f in "${INPUTS[@]}"; do
  [ -f "$f" ] || { echo "الملف مش موجود: $f" >&2; exit 1; }
done

mkdir -p "$(dirname "$OUT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# 1) توحيد كل المقاطع على نفس الترميز والمقاس، عشان الدمج ينجح
echo "→ توحيد المقاطع ..."
i=0
LIST="$TMP/list.txt"
: > "$LIST"
for f in "${INPUTS[@]}"; do
  i=$((i+1))
  norm="$TMP/norm_$i.mp4"
  ffmpeg -hide_banner -loglevel error -y -i "$f" \
    -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,fps=30" \
    -c:v libx264 -preset veryfast -crf 20 -c:a aac -ar 48000 -ac 2 "$norm"
  echo "file '$norm'" >> "$LIST"
  echo "  ✓ $f"
done

echo "→ دمج ..."
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$LIST" -c copy "$TMP/joined.mp4"

# 2) إضافة موسيقى خلفية (اختياري) + معايرة الصوت النهائي
if [ -n "$MUSIC" ] && [ -f "$MUSIC" ]; then
  echo "→ إضافة موسيقى بمستوى $MUSIC_VOLUME ..."
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/joined.mp4" -stream_loop -1 -i "$MUSIC" \
    -filter_complex "[1:a]volume=${MUSIC_VOLUME}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -shortest "$OUT"
else
  echo "→ معايرة الصوت النهائي ..."
  ffmpeg -hide_banner -loglevel error -y -i "$TMP/joined.mp4" \
    -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:v copy -c:a aac "$OUT"
fi

echo "✓ الفيديو النهائي: $OUT"
