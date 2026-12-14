#!/usr/bin/env python3
"""
03_write_script.py
------------------
بيحوّل المخطط لسكريبت كامل جاهز للتسجيل، بطول محدد بالثواني.

الاستخدام:
    python 03_write_script.py --outline data/outline.md --seconds 60 --out data/script.txt

ملاحظة: النص الناتج بيتحول لصوت آلي زي ما هو،
عشان كده البرومبت بيمنع الأقواس والتوجيهات الإخراجية والرموز.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import env, load_env, ollama_generate, read_template

WORDS_PER_SECOND = 2.5


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="كتابة سكريبت فيديو من مخطط")
    parser.add_argument("--outline", default="data/outline.md", help="ملف المخطط")
    parser.add_argument("--seconds", type=int, default=60, help="مدة الفيديو بالثواني")
    parser.add_argument("--out", default="data/script.txt", help="ملف السكريبت الناتج")
    args = parser.parse_args()

    outline_path = Path(args.outline)
    if not outline_path.is_file():
        raise SystemExit(f"ملف المخطط مش موجود: {outline_path}\nشغّل 02_idea_and_outline.py الأول.")

    outline = outline_path.read_text(encoding="utf-8")
    template = read_template(Path(__file__).parent / "prompts" / "script_ar.txt")
    prompt = template.format(
        outline=outline,
        seconds=args.seconds,
        words=int(args.seconds * WORDS_PER_SECOND),
    )

    model = env("OLLAMA_MODEL", "qwen2.5:7b")
    host = env("OLLAMA_HOST", "http://127.0.0.1:11434")
    num_ctx = int(env("OLLAMA_NUM_CTX", "8192"))

    print(f"→ بكتب السكريبت بالنموذج {model} ...")
    script = ollama_generate(prompt, model=model, host=host, num_ctx=num_ctx, temperature=0.8)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(script + "\n", encoding="utf-8")

    words = len(script.split())
    print(f"✓ السكريبت اتحفظ في {out}")
    print(f"  عدد الكلمات: {words} (تقديرياً {words / WORDS_PER_SECOND:.0f} ثانية كلام)")
    print("الخطوة اللي بعدها: python 04_check_script.py --file", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
