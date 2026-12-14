#!/usr/bin/env python3
"""
02_remove_background.py
-----------------------
إزالة خلفية كل صور مجلد، وإخراج PNG بخلفية شفافة.

الاستخدام:
    python 02_remove_background.py --images data/raw --out data/cutout

أول تشغيل بينزّل نموذج u2net (حوالي 176 ميجا) مرة واحدة.
"""
from __future__ import annotations

import argparse
from pathlib import Path

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main() -> int:
    parser = argparse.ArgumentParser(description="إزالة خلفية الصور دفعة واحدة")
    parser.add_argument("--images", required=True, help="مجلد الصور الأصلية")
    parser.add_argument("--out", required=True, help="مجلد الصور الناتجة")
    parser.add_argument("--model", default="u2net", help="نموذج rembg: u2net / isnet-general-use")
    args = parser.parse_args()

    source = Path(args.images)
    if not source.is_dir():
        raise SystemExit(f"مجلد الصور مش موجود: {source}")

    try:
        from rembg import new_session, remove
    except ImportError:
        raise SystemExit("محتاج تثبيت rembg: pip install -r requirements.txt")

    files = [p for p in sorted(source.iterdir()) if p.suffix.lower() in SUPPORTED]
    if not files:
        raise SystemExit(f"مفيش صور مدعومة في {source}")

    target = Path(args.out)
    target.mkdir(parents=True, exist_ok=True)
    session = new_session(args.model)

    for index, path in enumerate(files, start=1):
        out_path = target / (path.stem + ".png")
        result = remove(path.read_bytes(), session=session)
        out_path.write_bytes(result)
        print(f"[{index}/{len(files)}] ✓ {out_path}")

    print(f"\nخلصت. الصور الشفافة في {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
