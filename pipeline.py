#!/usr/bin/env python3
"""
pipeline.py
-----------
بيشغّل خط الإنتاج كله بالترتيب: بحث → سكريبت → تعليق صوتي → ترجمة → فيديو.
بيشتغل بنفس الأمر على ويندوز ولينكس وماك، وفي الآخر بيطبع زمن كل مرحلة.

الاستخدام:
    python pipeline.py --sample                 # تجربة كاملة بملفات جاهزة، من غير نموذج لغوي
    python pipeline.py --urls "https://..." --topic "موضوع الفيديو"
    python pipeline.py --topic "موضوع" --skip-generation

قبل أول تشغيل:
    cp config.example.env .env        (ويندوز PowerShell: Copy-Item config.example.env .env)
    pip install -r Scripts/requirements.txt -r Audio/requirements.txt -r Visuals/requirements.txt -r Video_Automation/requirements.txt
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE_DIR = ROOT / "docs" / "sample"
PY = sys.executable

TIMES: list[tuple[str, float]] = []


def stage(title: str) -> float:
    print(f"\n== {title}")
    return time.time()


def done(title: str, started: float) -> None:
    elapsed = time.time() - started
    TIMES.append((title, elapsed))
    print(f"   ({elapsed:.1f} ثانية)")


def run(cmd: list[str], label: str) -> None:
    """يشغّل أمر من جذر المستودع، وبيوقف برسالة مفهومة لو فشل."""
    printable = " ".join(str(part) for part in cmd)
    print(f"  $ {printable}")
    result = subprocess.run([str(part) for part in cmd], cwd=str(ROOT))
    if result.returncode != 0:
        raise SystemExit(f"توقفت: {label} فشلت (كود الخروج {result.returncode})")


def copy_sample(source: Path, target: Path, label: str) -> None:
    if not source.exists():
        raise SystemExit(f"ملف النموذج مش موجود: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    print(f"  استخدمت النموذج الجاهز: {source.relative_to(ROOT)} → {target.relative_to(ROOT)} ({label})")


def main() -> int:
    parser = argparse.ArgumentParser(description="تشغيل خط إنتاج الفيديو كله بالترتيب")
    parser.add_argument("--topic", default="موضوع الفيديو", help="موضوع الفيديو")
    parser.add_argument("--seconds", type=int, default=60, help="مدة الفيديو المستهدفة")
    parser.add_argument("--size", default="1080x1920", help="مقاس الفيديو، مثال 1080x1920")
    parser.add_argument("--urls", nargs="*", default=[], help="لينكات المصادر (اختياري)")
    parser.add_argument("--sample", action="store_true",
                        help="يستخدم السكريبت والشرائح الجاهزة في docs/sample، من غير نموذج لغوي ومن غير توليد صور")
    parser.add_argument("--skip-generation", action="store_true", help="ميشغّلش توليد الصور حتى لو فيه data/prompts.txt")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        raise SystemExit(
            "ffmpeg مش موجود في PATH.\n"
            "  ويندوز: winget install Gyan.FFmpeg  (وبعدها اقفل الترمنال وافتحه تاني)\n"
            "  لينكس:  sudo apt install ffmpeg\n"
            "  ماك:    brew install ffmpeg"
        )

    data = ROOT / "data"
    research = data / "research"
    outline = data / "outline.md"
    script = data / "script.txt"
    voice = data / "voice.wav"
    voice_clean = data / "voice_clean.wav"
    subs = data / "subs.srt"
    images = data / "images"
    slides = data / "slides"
    draft = data / "draft.mp4"
    final = data / "final.mp4"

    print("المستودع:", ROOT)
    if args.sample:
        print("وضع التجربة: السكريبت والشرائح من docs/sample (مش ناتج من نموذج لغوي).")

    # 1) البحث
    started = stage("1/8 جمع المصادر")
    if args.urls:
        run([PY, "Scripts/01_collect_sources.py", "--urls", *args.urls, "--out", str(research)], "جمع المصادر")
    elif args.sample:
        research.mkdir(parents=True, exist_ok=True)
        for source in sorted((SAMPLE_DIR / "research").glob("*.md")):
            shutil.copyfile(source, research / source.name)
        print(f"  نسخت {len(list(research.glob('*.md')))} ملف بحث جاهز إلى {research.relative_to(ROOT)}")
    elif any(research.glob("*.md")):
        print(f"  هستخدم الموجود في {research.relative_to(ROOT)}")
    else:
        raise SystemExit(
            "مفيش مصادر.\n"
            "  مرّر لينكات: python pipeline.py --urls \"https://example.org/article\" --topic \"...\"\n"
            "  أو شغّل التجربة الجاهزة: python pipeline.py --sample"
        )
    done("جمع المصادر", started)

    # 2) المخطط
    started = stage("2/8 المخطط")
    if args.sample:
        copy_sample(SAMPLE_DIR / "outline.md", outline, "مخطط جاهز")
    else:
        run([PY, "Scripts/02_idea_and_outline.py", "--notes", str(research), "--topic", args.topic,
             "--seconds", str(args.seconds), "--out", str(outline)], "كتابة المخطط")
    done("المخطط", started)

    # 3) السكريبت
    started = stage("3/8 السكريبت")
    if args.sample:
        copy_sample(SAMPLE_DIR / "script.txt", script, "سكريبت جاهز")
    else:
        run([PY, "Scripts/03_write_script.py", "--outline", str(outline), "--seconds", str(args.seconds),
             "--out", str(script)], "كتابة السكريبت")
    done("السكريبت", started)

    # 4) التعليق الصوتي
    started = stage("4/8 التعليق الصوتي")
    run([PY, "Audio/01_tts_piper.py", "--script", str(script), "--out", str(voice)], "توليد الصوت")
    done("التعليق الصوتي", started)

    # 5) تنضيف الصوت
    started = stage("5/8 تنضيف الصوت")
    run([PY, "Audio/03_clean_audio.py", str(voice), str(voice_clean)], "تنضيف الصوت")
    done("تنضيف الصوت", started)

    # 6) الترجمة الموقوتة
    started = stage("6/8 الترجمة الموقوتة")
    run([PY, "Audio/02_transcribe_whisper.py", "--audio", str(voice_clean), "--out", str(subs)], "التفريغ")
    done("الترجمة الموقوتة", started)

    # 7) الصور
    started = stage("7/8 تجهيز الصور")
    images.mkdir(parents=True, exist_ok=True)
    if not any(images.iterdir()) and not args.skip_generation:
        prompts = data / "prompts.txt"
        if prompts.is_file():
            run([PY, "Visuals/01_generate_images.py", "--prompts", str(prompts), "--out", str(images)], "توليد الصور")
        elif args.sample:
            for source in sorted((SAMPLE_DIR / "slides").iterdir()):
                shutil.copyfile(source, images / source.name)
            print(f"  نسخت شرائح النموذج إلى {images.relative_to(ROOT)}")
    if not any(images.iterdir()):
        raise SystemExit(
            f"مفيش صور في {images.relative_to(ROOT)}.\n"
            "  حط صورك فيها، أو اعمل data/prompts.txt لتوليدها بـ ComfyUI، أو شغّل python pipeline.py --sample"
        )
    run([PY, "Visuals/03_prepare_slides.py", "--images", str(images), "--out", str(slides), "--size", args.size], "تجهيز الشرائح")
    done("تجهيز الصور", started)

    # 8) الفيديو
    started = stage("8/8 الفيديو")
    run([PY, "Video_Automation/01_build_video.py", "--images", str(slides), "--audio", str(voice_clean),
         "--out", str(draft), "--size", args.size], "تجميع الفيديو")
    run([PY, "Video_Automation/02_burn_subtitles.py", str(draft), str(subs), str(final)], "حرق الترجمة")
    done("الفيديو", started)

    print("\n== الزمن")
    total = 0.0
    for title, elapsed in TIMES:
        total += elapsed
        print(f"  {title:<20} {elapsed:6.1f} ثانية")
    print(f"  {'الإجمالي':<20} {total:6.1f} ثانية")

    print("\nخلص كله.")
    print(f"الفيديو النهائي: {final.relative_to(ROOT)}")
    print(f"السكريبت:        {script.relative_to(ROOT)}")
    print(f"الترجمة:         {subs.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
