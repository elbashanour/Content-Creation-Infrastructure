#!/usr/bin/env python3
"""
03_clean_audio.py
-----------------
تنضيف الصوت ومعايرته بمستوى ثابت، عشان يبان احترافي على أي مشغل.

اللي بيعمله:
  1) يقص الترددات الواطية (دوشة المروحة والصوت الغليظ)
  2) يشيل ضوضاء الخلفية بفلتر afftdn
  3) يعاير الصوت على مستوى -16 LUFS (المعيار المعتاد ليوتيوب والبوتكاست)
  4) يخرج WAV أحادي 48 كيلوهرتز، جاهز للتفريغ والمونتاج

الاستخدام:
    python 03_clean_audio.py data/voice.wav data/voice_clean.wav
    python 03_clean_audio.py data/voice.wav data/voice_clean.wav --lufs -14
    python 03_clean_audio.py data/voice.wav data/voice_clean.wav --denoise deepfilter

لو عندك DeepFilterNet متثبت وعايز إزالة ضوضاء أقوى:
    --denoise deepfilter
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="تنضيف الصوت ومعايرته بـ FFmpeg")
    parser.add_argument("source", help="ملف الصوت الأصلي")
    parser.add_argument("target", help="ملف الصوت الناتج")
    parser.add_argument("--lufs", default="-16", help="مستوى الصوت المستهدف (افتراضي -16)")
    parser.add_argument("--denoise", default="afftdn", choices=["afftdn", "deepfilter"],
                        help="طريقة إزالة الضوضاء")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        print("ffmpeg مش موجود. ثبته الأول: winget install Gyan.FFmpeg (ويندوز) أو apt install ffmpeg (لينكس)", file=sys.stderr)
        return 1

    source = Path(args.source)
    if not source.is_file():
        print(f"ملف الدخل مش موجود: {source}", file=sys.stderr)
        return 1

    target = Path(args.target)
    target.parent.mkdir(parents=True, exist_ok=True)

    input_path = source
    if args.denoise == "deepfilter":
        if shutil.which("deepFilter"):
            print("→ إزالة ضوضاء بـ DeepFilterNet ...")
            tmp = target.parent / "_deepfilter"
            tmp.mkdir(parents=True, exist_ok=True)
            subprocess.run(["deepFilter", str(source), "-o", str(tmp)], check=True)
            candidates = sorted(tmp.glob("*.wav"))
            if candidates:
                input_path = candidates[0]
                print(f"  استخدمت: {input_path}")
        else:
            print("  ! deepFilter مش متثبت، هكمل بـ afftdn")

    print(f"→ تنضيف ومعايرة ({args.lufs} LUFS) ...")
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(input_path),
        "-af", f"highpass=f=80,lowpass=f=12000,afftdn=nf=-25,loudnorm=I={args.lufs}:TP=-1.5:LRA=11",
        "-ar", "48000", "-ac", "1", str(target),
    ]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("فشل تنضيف الصوت.", file=sys.stderr)
        return result.returncode

    print(f"✓ الصوت النضيف: {target}")
    print(f"  الخطوة اللي بعدها: python Audio/02_transcribe_whisper.py --audio {target} --out data/subs.srt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
