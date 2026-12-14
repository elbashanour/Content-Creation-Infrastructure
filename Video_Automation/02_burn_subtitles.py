#!/usr/bin/env python3
"""
02_burn_subtitles.py
--------------------
بيحرق ملف الترجمة على الفيديو بمحرك libass المدمج في FFmpeg.

ميزة مهمة للعربي: المستودع فيه خط عربي جاهز في assets/fonts، والسكريبت
بيوجّه libass للمجلد ده، فالترجمة بتطلع مظبوطة على أي جهاز حتى لو الخط
مش متثبت في النظام (زي ويندوز جديد).

الاستخدام:
    python 02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4
    python 02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4 --font "Cairo" --size 22
    python 02_burn_subtitles.py data/draft.mp4 data/subs.srt data/final.mp4 --fonts-dir C:/fonts

المتغيرات (كلها اختيارية):
    --font       اسم الخط (افتراضي: Noto Naskh Arabic، وهو الخط المرفق في المستودع)
    --size       حجم الخط
    --margin     المسافة من تحت
    --fonts-dir  مجلد الخطوط (افتراضي: assets/fonts جوه المستودع)
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FONTS = ROOT / "assets" / "fonts"


def probe_size(video: Path) -> tuple[int, int]:
    """بيقرأ مقاس الفيديو بـ ffprobe، ولو فشل بيرجع 1080×1920."""
    if not shutil.which("ffprobe"):
        return 1080, 1920
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True,
    )
    try:
        width, height = result.stdout.strip().split(",")[:2]
        return int(width), int(height)
    except ValueError:
        return 1080, 1920


def filter_path(path: Path) -> str:
    """يحوّل المسار لصيغة يفهمها فلتر ffmpeg على ويندوز ولينكس."""
    text = str(path.resolve()).replace("\\", "/")
    return text.replace(":", r"\:")


def main() -> int:
    parser = argparse.ArgumentParser(description="حرق الترجمة على الفيديو")
    parser.add_argument("video", help="الفيديو المسودة")
    parser.add_argument("subtitles", help="ملف الترجمة SRT أو ASS")
    parser.add_argument("out", help="ملف الفيديو الناتج")
    parser.add_argument("--font", default="Noto Naskh Arabic", help="اسم الخط")
    parser.add_argument("--size", default="15", help="حجم الخط (بوحدات الترجمة، 15 مناسب لفيديو رأسي 1080×1920)")
    parser.add_argument("--margin", default="40", help="المسافة من تحت (بوحدات الترجمة، 40 مناسب لفيديو رأسي 1080×1920)")
    parser.add_argument("--fonts-dir", default=str(DEFAULT_FONTS), help="مجلد الخطوط")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        print("ffmpeg مش موجود. ثبته الأول: winget install Gyan.FFmpeg (ويندوز) أو apt install ffmpeg (لينكس)", file=sys.stderr)
        return 1

    video = Path(args.video)
    subs = Path(args.subtitles)
    for path in (video, subs):
        if not path.is_file():
            print(f"الملف مش موجود: {path}", file=sys.stderr)
            return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    style = (
        f"FontName={args.font},FontSize={args.size},PrimaryColour=&H00FFFFFF,"
        f"OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,"
        f"MarginV={args.margin},Alignment=2"
    )
    subtitles_filter = f"subtitles=filename='{filter_path(subs)}'"

    fonts_dir = Path(args.fonts_dir)
    if fonts_dir.is_dir() and any(fonts_dir.glob("*.ttf")):
        subtitles_filter += f":fontsdir='{filter_path(fonts_dir)}'"
    else:
        print(f"  ! مجلد الخطوط مش موجود ({fonts_dir})، هستخدم خطوط النظام")

    subtitles_filter += f":force_style='{style}'"

    print(f"→ بحرق الترجمة بالخط: {args.font} (حجم {args.size}) ...")
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(video),
        "-vf", subtitles_filter,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "copy",
        str(out),
    ]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("فشل حرق الترجمة. لو الرسالة فيها 'No such filter: subtitles' يبقى نسخة ffmpeg مش فيها libass.", file=sys.stderr)
        return result.returncode

    print(f"✓ الفيديو النهائي: {out}")
    print('  لو الحروف طلعت مش حلوة، جرّب خط تاني: --font "Cairo"')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
