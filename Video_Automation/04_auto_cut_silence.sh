#!/usr/bin/env bash
# 04_auto_cut_silence.sh
# ----------------------
# قص السكوت والوقت الميت من فيديو مسجّل، باستخدام auto-editor (Unlicense).
#
# التثبيت (مرة واحدة، وهو مش مكتبة بايثون):
#   winget install WyattBlue.auto-editor
#   أو: pip install auto-editor
#
# الاستخدام:
#   bash 04_auto_cut_silence.sh data/raw_recording.mp4 data/clean.mp4
#   MARGIN=0.3s bash 04_auto_cut_silence.sh data/raw.mp4 data/clean.mp4
set -euo pipefail

IN="${1:?محتاج فيديو الدخل: bash 04_auto_cut_silence.sh IN.mp4 OUT.mp4}"
OUT="${2:?محتاج فيديو الخروج}"
MARGIN="${MARGIN:-0.2s}"

if ! command -v auto-editor >/dev/null 2>&1; then
  echo "auto-editor مش موجود. ثبته: pip install auto-editor" >&2
  exit 1
fi
[ -f "$IN" ] || { echo "الفيديو مش موجود: $IN" >&2; exit 1; }

echo "→ بقص السكوت (هامش $MARGIN) ..."
auto-editor "$IN" --output "$OUT" --margin "$MARGIN" --video-codec libx264 --audio-codec aac

echo "✓ الفيديو المقصوص: $OUT"
