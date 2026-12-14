#!/usr/bin/env bash
# 03_clean_audio.sh
# -----------------
# تنضيف الصوت ومعايرته بمستوى ثابت، عشان الصوت يبان احترافي على أي مشغل.
#
# اللي بيعمله:
#   1) يقص الترددات الواطية (دوشة المروحة والصوت الغليظ)
#   2) يشيل ضوضاء الخلفية بفلتر afftdn
#   3) يعاير الصوت على مستوى -16 LUFS (المعيار المعتاد ليوتيوب والبوتكاست)
#   4) يخرج WAV أحادي 48 كيلوهرتز، جاهز للتفريغ والمونتاج
#
# الاستخدام:
#   bash 03_clean_audio.sh data/voice.wav data/voice_clean.wav
#
# لو عندك DeepFilterNet متثبت وعايز إزالة ضوضاء أقوى:
#   DENOISE=deepfilter bash 03_clean_audio.sh data/voice.wav data/voice_clean.wav
set -euo pipefail

IN="${1:?محتاج ملف الدخل: bash 03_clean_audio.sh IN.wav OUT.wav}"
OUT="${2:?محتاج ملف الخروج: bash 03_clean_audio.sh IN.wav OUT.wav}"
LUFS="${LUFS:--16}"
DENOISE="${DENOISE:-afftdn}"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg مش موجود. ثبته الأول (شوف README الرئيسي: winget install Gyan.FFmpeg)" >&2
  exit 1
fi

if [ ! -f "$IN" ]; then
  echo "ملف الدخل مش موجود: $IN" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

SRC="$IN"

# إزالة ضوضاء أقوى (اختياري) قبل المعايرة
if [ "$DENOISE" = "deepfilter" ] && command -v deepFilter >/dev/null 2>&1; then
  echo "→ إزالة ضوضاء بـ DeepFilterNet ..."
  deepFilter "$IN" -o "$TMP" >/dev/null
  SRC="$(find "$TMP" -name '*.wav' | head -n 1)"
  echo "  استخدمت: $SRC"
fi

echo "→ تنضيف ومعايرة ($LUFS LUFS) ..."
ffmpeg -hide_banner -loglevel error -y -i "$SRC" \
  -af "highpass=f=80,lowpass=f=12000,afftdn=nf=-25,loudnorm=I=${LUFS}:TP=-1.5:LRA=11" \
  -ar 48000 -ac 1 "$OUT"

echo "✓ الصوت النضيف: $OUT"
echo "  الخطوة اللي بعدها: python 02_transcribe_whisper.py --audio $OUT --out data/subs.srt"
