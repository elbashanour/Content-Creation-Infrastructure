#!/usr/bin/env python3
"""
03_concat_and_mix.py
--------------------
بيدمج أكتر من فيديو في فيديو واحد، وبيضيف موسيقى خلفية بمستوى واطي.

الاستخدام:
    python 03_concat_and_mix.py main.mp4 intro.mp4 --out data/published.mp4
    python 03_concat_and_mix.py main.mp4 intro.mp4 --music data/music.mp3 --music-volume 0.12 --out data/published.mp4

كل المقاطع بتتوحّد على نفس المقاس (1080×1920 افتراضياً) قبل الدمج،
عشان الدمج ما يفشلش لو المقاسات مختلفة.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="دمج فيديوهات وإضافة موسيقى")
    parser.add_argument("inputs", nargs="+", help="ملفات الفيديو بالترتيب")
    parser.add_argument("--out", default="data/published.mp4", help="ملف الخروج")
    parser.add_argument("--music", default="", help="ملف موسيقى الخلفية (اختياري)")
    parser.add_argument("--music-volume", default="0.12", help="مستوى الموسيقى (افتراضي 0.12)")
    parser.add_argument("--size", default="1080x1920", help="مقاس الفيديو الموحّد")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        print("ffmpeg مش موجود. ثبته الأول: winget install Gyan.FFmpeg (ويندوز) أو apt install ffmpeg (لينكس)", file=sys.stderr)
        return 1

    for name in args.inputs:
        if not Path(name).is_file():
            print(f"الملف مش موجود: {name}", file=sys.stderr)
            return 1

    width, height = args.size.lower().split("x")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        listing = tmp / "list.txt"
        lines: list[str] = []

        print("→ توحيد المقاطع ...")
        for index, name in enumerate(args.inputs, start=1):
            normalized = tmp / f"norm_{index}.mp4"
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", name,
                "-vf", (f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,fps=30"),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", str(normalized),
            ]
            if subprocess.run(cmd).returncode != 0:
                print(f"فشل توحيد المقطع: {name}", file=sys.stderr)
                return 1
            lines.append(f"file '{normalized.as_posix()}'")
            print(f"  ✓ {name}")

        listing.write_text("\n".join(lines) + "\n", encoding="utf-8")

        print("→ دمج ...")
        joined = tmp / "joined.mp4"
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)]
        if subprocess.run(cmd).returncode != 0:
            print("فشل الدمج.", file=sys.stderr)
            return 1

        music = Path(args.music) if args.music else None
        if music and music.is_file():
            print(f"→ إضافة موسيقى بمستوى {args.music_volume} ...")
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
                "-filter_complex",
                (f"[1:a]volume={args.music_volume}[m];"
                 "[0:a][m]amix=inputs=2:duration=first:dropout_transition=2,"
                 "loudnorm=I=-16:TP=-1.5:LRA=11[a]"),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-shortest", str(out),
            ]
        else:
            print("→ معايرة الصوت النهائي ...")
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(joined),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", str(out),
            ]

        if subprocess.run(cmd).returncode != 0:
            print("فشل إخراج الفيديو النهائي.", file=sys.stderr)
            return 1

    print(f"✓ الفيديو النهائي: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
