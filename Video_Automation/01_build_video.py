#!/usr/bin/env python3
"""
01_build_video.py
-----------------
تجميع الصور مع التعليق الصوتي في فيديو واحد، باستخدام MoviePy (MIT).

بيرتّب الصور بالترتيب الأبجدي لأسماء الملفات، وبيقسم مدة الصوت عليها بالتساوي،
وبيطلع MP4 بدون ترجمة (الترجمة بتتحرق في الخطوة اللي بعدها بـ FFmpeg).

الاستخدام:
    python 01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4
    python 01_build_video.py --images data/slides --audio data/voice.wav --out data/draft.mp4 --per-image 3.5 --fps 30

ملاحظة: أسماء الملفات بترتيبها الأبجدي هي ترتيب الظهور، عشان كده سمّيها 001.jpg و 002.jpg وهكذا.
"""
from __future__ import annotations

import argparse
from pathlib import Path

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main() -> int:
    parser = argparse.ArgumentParser(description="تجميع صور وصوت في فيديو")
    parser.add_argument("--images", required=True, help="مجلد الصور")
    parser.add_argument("--audio", required=True, help="ملف التعليق الصوتي")
    parser.add_argument("--out", default="data/draft.mp4", help="ملف الفيديو الناتج")
    parser.add_argument("--per-image", type=float, default=0.0,
                        help="ثواني لكل صورة. لو صفر، المدة بتتقسم بالتساوي على طول الصوت")
    parser.add_argument("--fps", type=int, default=30, help="عدد الإطارات في الثانية")
    parser.add_argument("--size", default="", help="المقاس النهائي مثال 1080x1920 (اختياري)")
    args = parser.parse_args()

    source = Path(args.images)
    audio_path = Path(args.audio)
    if not source.is_dir():
        raise SystemExit(f"مجلد الصور مش موجود: {source}")
    if not audio_path.is_file():
        raise SystemExit(f"ملف الصوت مش موجود: {audio_path}")

    images = [p for p in sorted(source.iterdir()) if p.suffix.lower() in SUPPORTED]
    if not images:
        raise SystemExit(f"مفيش صور في {source}")

    try:
        from moviepy import AudioFileClip, ImageClip, concatenate_videoclips
    except ImportError:
        raise SystemExit(
            "محتاج تثبيت MoviePy 2:\n    pip install -r requirements.txt\n"
            "لو عندك نسخة قديمة (1.x) شيلها الأول: pip uninstall moviepy"
        )

    audio = AudioFileClip(str(audio_path))
    total = float(audio.duration)

    if args.per_image > 0:
        per_image = args.per_image
    else:
        per_image = total / len(images)

    target_size = None
    if args.size:
        width, height = args.size.lower().split("x")
        target_size = (int(width), int(height))

    clips = []
    for image in images:
        clip = ImageClip(str(image)).with_duration(per_image)
        if target_size:
            clip = clip.resized(new_size=target_size)
        clips.append(clip)

    video = concatenate_videoclips(clips, method="chain")

    # لو الصوت أطول من مجموع الصور، بنمدد آخر صورة عشان الفيديو ما يقطعش الصوت
    if video.duration < total:
        extra = total - video.duration
        last = clips[-1].with_duration(clips[-1].duration + extra)
        video = concatenate_videoclips(clips[:-1] + [last], method="chain")

    video = video.with_audio(audio)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"→ بجمّع {len(images)} صورة، {per_image:.2f} ثانية لكل صورة، الطول الكلي {total:.1f} ثانية ...")
    video.write_videofile(
        str(out),
        fps=args.fps,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=2,
    )
    video.close()
    audio.close()

    print(f"\n✓ الفيديو: {out}")
    print("الخطوة اللي بعدها: python Video_Automation/02_burn_subtitles.py", out, "data/subs.srt data/final.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
