#!/usr/bin/env python3
"""
01_collect_sources.py
---------------------
بيسحب نص نضيف من اللينكات والملفات ويحفظه في مجلد البحث،
عشان نموذج اللغة يشتغل على معلومة حقيقية مش على تخمين.

الاستخدام:
    python 01_collect_sources.py --urls "https://example.com/a" "https://example.com/b" --out data/research
    python 01_collect_sources.py --files report.pdf notes.docx --out data/research

محتاج: pip install -r requirements.txt
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# أقصى عدد حروف بنحفظه من كل مصدر. الهدف الاقتصاد في حجم النص اللي النموذج هيقرأه.
DEFAULT_MAX_CHARS = 20000


def slugify(text: str, max_len: int = 60) -> str:
    """يحوّل عنوان أو لينك لاسم ملف آمن."""
    text = re.sub(r"https?://", "", text)
    text = re.sub(r"[^\w\u0600-\u06FF.-]+", "-", text, flags=re.UNICODE)
    text = text.strip("-._")
    return (text[:max_len] or "source").lower()


def from_url(url: str) -> tuple[str, str] | None:
    """يرجّع (العنوان، النص) من لينك، أو None لو فشل."""
    try:
        import trafilatura
    except ImportError:
        sys.exit("محتاج تثبيت trafilatura الأول: pip install -r requirements.txt")

    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        print(f"  ! مقدرتش أفتح اللينك: {url}", file=sys.stderr)
        return None

    text = trafilatura.extract(
        downloaded,
        include_comments=False,
        include_tables=True,
        favor_precision=True,
    )
    if not text:
        print(f"  ! مفيش نص مفيد في اللينك: {url}", file=sys.stderr)
        return None

    title = ""
    try:
        meta = trafilatura.extract_metadata(downloaded)
        title = (meta.title or "") if meta else ""
    except Exception:
        pass
    return (title or url, text)


def from_file(path: Path) -> tuple[str, str] | None:
    """يرجّع (العنوان، النص) من ملف PDF/Word/PowerPoint/Excel/HTML."""
    try:
        from markitdown import MarkItDown
    except ImportError:
        sys.exit("محتاج تثبيت markitdown الأول: pip install -r requirements.txt")

    if not path.exists():
        print(f"  ! الملف مش موجود: {path}", file=sys.stderr)
        return None
    try:
        result = MarkItDown().convert(str(path))
    except Exception as exc:
        print(f"  ! مقدرتش أقرا {path}: {exc}", file=sys.stderr)
        return None
    text = (result.text_content or "").strip()
    if not text:
        print(f"  ! الملف فاضي أو مش مدعوم: {path}", file=sys.stderr)
        return None
    return (path.stem, text)


def main() -> int:
    parser = argparse.ArgumentParser(description="جمع نصوص البحث من لينكات وملفات")
    parser.add_argument("--urls", nargs="*", default=[], help="لينكات مقالات أو صفحات")
    parser.add_argument("--files", nargs="*", default=[], help="ملفات PDF / DOCX / PPTX / XLSX")
    parser.add_argument("--out", default="data/research", help="مجلد الحفظ (افتراضي: data/research)")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS,
                        help=f"أقصى حروف من كل مصدر (افتراضي: {DEFAULT_MAX_CHARS})")
    args = parser.parse_args()

    if not args.urls and not args.files:
        parser.error("محتاج --urls أو --files، واحدة على الأقل")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    items: list[tuple[str, str, str]] = []  # (source, title, text)
    for url in args.urls:
        print(f"→ {url}")
        got = from_url(url)
        if got:
            items.append((url, got[0], got[1]))
    for raw in args.files:
        path = Path(raw)
        print(f"→ {path}")
        got = from_file(path)
        if got:
            items.append((str(path), got[0], got[1]))

    if not items:
        print("مفيش أي مصدر اتجمع. راجع اللينكات أو الملفات.")
        return 1

    for index, (source, title, text) in enumerate(items, start=1):
        body = text[: args.max_chars]
        name = f"{index:02d}_{slugify(title)}.md"
        target = out_dir / name
        target.write_text(
            f"# {title}\n\n**المصدر:** {source}\n\n---\n\n{body}\n",
            encoding="utf-8",
        )
        print(f"  ✓ {target}  ({len(body)} حرف)")

    print(f"\nخلصت: {len(items)} مصدر في {out_dir}")
    print("الخطوة اللي بعدها: python 02_idea_and_outline.py --notes", out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
