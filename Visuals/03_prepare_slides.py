#!/usr/bin/env python3
"""
03_prepare_slides.py
--------------------
تجهيز كل صور مجلد على مقاس الفيديو النهائي، بدون تشويه وبدون حدود سودة.

وضعين:
  cover (افتراضي): الصورة بتملأ الشاشة كلها، وأي جزء زايد بيتقص من الجناب.
  pad            : الصورة بتظهر كاملة، والفراغ بيتغطى بخلفية مموّهة من نفس الصورة.

الاستخدام:
    python 03_prepare_slides.py --images data/cutout --out data/slides --size 1080x1920
    python 03_prepare_slides.py --images data/raw --out data/slides --size 1080x1920 --mode pad

بيستخدم Pillow بس (MIT-CMU)، مفيش أي خدمة خارجية.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageFilter

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def parse_size(value: str) -> tuple[int, int]:
    try:
        width, height = value.lower().split("x")
        return int(width), int(height)
    except ValueError:
        raise argparse.ArgumentTypeError("المقاس لازم يكون بالشكل ده: 1080x1920")


def flatten(image: Image.Image, background: tuple[int, int, int]) -> Image.Image:
    """يحوّل الصورة لـ RGB، وبيغطي الشفافية بلون الخلفية."""
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        canvas = Image.new("RGB", image.size, background)
        canvas.paste(image, mask=image.split()[-1])
        return canvas
    return image.convert("RGB")


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """بتملأ المقاس بالكامل وتقص الزايد من النص."""
    target_w, target_h = size
    scale = max(target_w / image.width, target_h / image.height)
    resized = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.LANCZOS)
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def pad(image: Image.Image, size: tuple[int, int], blur: int) -> Image.Image:
    """بتحط الصورة كاملة في النص، والفراغ بيتغطى بخلفية مموّهة منها."""
    target_w, target_h = size
    background = cover(image, size).filter(ImageFilter.GaussianBlur(radius=blur))
    background = Image.eval(background, lambda value: int(value * 0.55))  # تغميق بسيط للنص
    scale = min(target_w / image.width, target_h / image.height)
    resized = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.LANCZOS)
    left = (target_w - resized.width) // 2
    top = (target_h - resized.height) // 2
    background.paste(resized, (left, top))
    return background


def main() -> int:
    parser = argparse.ArgumentParser(description="تجهيز الصور لمقاس الفيديو")
    parser.add_argument("--images", required=True, help="مجلد الصور الأصلية")
    parser.add_argument("--out", required=True, help="مجلد الصور الناتجة")
    parser.add_argument("--size", type=parse_size, default=(1080, 1920), help="المقاس، مثال 1080x1920")
    parser.add_argument("--mode", choices=["cover", "pad"], default="cover", help="طريقة الملء")
    parser.add_argument("--blur", type=int, default=40, help="قوة التمويه في وضع pad")
    parser.add_argument("--quality", type=int, default=92, help="جودة JPEG (1-95)")
    args = parser.parse_args()

    source = Path(args.images)
    if not source.is_dir():
        raise SystemExit(f"مجلد الصور مش موجود: {source}")
    files = [p for p in sorted(source.iterdir()) if p.suffix.lower() in SUPPORTED]
    if not files:
        raise SystemExit(f"مفيش صور مدعومة في {source}")

    target = Path(args.out)
    target.mkdir(parents=True, exist_ok=True)

    for index, path in enumerate(files, start=1):
        with Image.open(path) as raw:
            image = flatten(raw, background=(0, 0, 0))
            result = cover(image, args.size) if args.mode == "cover" else pad(image, args.size, args.blur)
            out_path = target / (path.stem + ".jpg")
            result.save(out_path, "JPEG", quality=args.quality, optimize=True)
        print(f"[{index}/{len(files)}] ✓ {out_path} {args.size[0]}x{args.size[1]}")

    print(f"\nخلصت. الصور جاهزة في {target}")
    print("الخطوة اللي بعدها: python ../Video_Automation/01_build_video.py --images", target,
          "--audio data/voice_clean.wav --out data/draft.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
