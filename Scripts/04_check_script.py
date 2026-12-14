#!/usr/bin/env python3
"""
04_check_script.py
------------------
تدقيق إملائي ونحوي للسكريبت قبل التسجيل، باستخدام LanguageTool المحلي.

التثبيت (مرة واحدة):
    1) نزّل LanguageTool من https://languagetool.org/download/ (نسخة Desktop)
       أو شغّل السيرفر المحلي: java -jar languagetool-server.jar --port 8010
    2) تأكد إنه شغال على http://127.0.0.1:8010/v2/check

الاستخدام:
    python 04_check_script.py --file data/script.txt
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def load_env() -> None:
    """يقرأ .env من مجلد التشغيل أو من جذر المستودع، عشان LANGUAGETOOL_URL يشتغل."""
    here = Path(__file__).resolve().parent
    for candidate in (Path.cwd() / ".env", here / ".env", here.parent / ".env"):
        if not candidate.is_file():
            continue
        for raw in candidate.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
        return


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="تدقيق لغوي للسكريبت")
    parser.add_argument("--file", default="data/script.txt", help="ملف السكريبت")
    parser.add_argument("--lang", default="ar", help="لغة النص (ar للعربي، en للإنجليزي)")
    parser.add_argument("--server", default=os.environ.get("LANGUAGETOOL_URL", "http://127.0.0.1:8010/v2/check"))
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        raise SystemExit(f"الملف مش موجود: {path}")

    text = path.read_text(encoding="utf-8")
    payload = urllib.parse.urlencode({"text": text, "language": args.lang, "enabledOnly": "false"}).encode()
    request = urllib.request.Request(args.server, data=payload)

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print("مقدرتش أوصل لـ LanguageTool.")
        print(f"العنوان اللي جربته: {args.server}")
        print("ده اختياري تماماً. لو مش عايز تشغّله، اقفز للخطوة اللي بعدها.")
        print(f"تفاصيل: {exc}")
        return 0

    matches = data.get("matches", [])
    if not matches:
        print("✓ مفيش ملاحظات لغوية.")
        return 0

    print(f"لقيت {len(matches)} ملاحظة:\n")
    for match in matches:
        offset = match.get("offset", 0)
        length = match.get("length", 0)
        wrong = text[offset: offset + length]
        rule = match.get("rule", {}).get("id", "")
        message = match.get("message", "")
        print(f"- «{wrong}»: {message}  [{rule}]")
        for replacement in match.get("replacements", [])[:3]:
            print(f"    بديل: {replacement.get('value')}")
    print("\nراجع الملاحظات دي بنفسك. مش كلها صح، خصوصاً في العامية.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
