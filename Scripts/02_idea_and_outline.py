#!/usr/bin/env python3
"""
02_idea_and_outline.py
----------------------
بيقرأ نصوص البحث ويكتب مخطط فيديو (عنوان، مقدمة، نقاط، خاتمة)
باستخدام نموذج محلي على Ollama. مفيش إنترنت ومفيش فلوس.

الاستخدام:
    python 02_idea_and_outline.py --notes data/research --topic "ليه الفلوس بتخلص قبل آخر الشهر" --seconds 60

الإعدادات بتتقرأ من .env (انسخ config.example.env لـ .env):
    OLLAMA_HOST, OLLAMA_MODEL, OLLAMA_NUM_CTX
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _common import env, load_env, ollama_generate, read_template

# متوسط سرعة الكلام الطبيعي: حوالي 2.5 كلمة في الثانية (150 كلمة في الدقيقة)
WORDS_PER_SECOND = 2.5


def gather_notes(folder: Path, max_chars: int) -> str:
    """يقرأ كل ملفات .md من مجلد البحث ويقصّها على حد معقول (اقتصاد في السياق)."""
    if not folder.is_dir():
        raise SystemExit(f"مجلد البحث مش موجود: {folder}\nشغّل 01_collect_sources.py الأول.")
    parts: list[str] = []
    used = 0
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        room = max_chars - used
        if room <= 0:
            break
        parts.append(text[:room])
        used += len(text[:room])
    if not parts:
        raise SystemExit(f"مفيش ملفات .md في {folder}")
    return "\n\n".join(parts)


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="أفكار ومخطط فيديو من نصوص البحث")
    parser.add_argument("--notes", default="data/research", help="مجلد نصوص البحث")
    parser.add_argument("--topic", required=True, help="موضوع الفيديو")
    parser.add_argument("--seconds", type=int, default=60, help="مدة الفيديو المستهدفة بالثواني")
    parser.add_argument("--out", default="data/outline.md", help="ملف المخطط الناتج")
    parser.add_argument("--max-notes-chars", type=int, default=12000, help="أقصى حروف من البحث")
    args = parser.parse_args()

    notes = gather_notes(Path(args.notes), args.max_notes_chars)
    template = read_template(Path(__file__).parent / "prompts" / "outline_ar.txt")
    prompt = template.format(
        topic=args.topic,
        seconds=args.seconds,
        words=int(args.seconds * WORDS_PER_SECOND),
        notes=notes,
    )

    model = env("OLLAMA_MODEL", "qwen2.5:7b")
    host = env("OLLAMA_HOST", "http://127.0.0.1:11434")
    num_ctx = int(env("OLLAMA_NUM_CTX", "8192"))

    print(f"→ بكتب المخطط بالنموذج {model} ...")
    outline = ollama_generate(prompt, model=model, host=host, num_ctx=num_ctx, temperature=0.7)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"# مخطط: {args.topic}\n\n{outline}\n", encoding="utf-8")
    print(f"✓ المخطط اتحفظ في {out}")
    print("الخطوة اللي بعدها: python 03_write_script.py --outline", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
