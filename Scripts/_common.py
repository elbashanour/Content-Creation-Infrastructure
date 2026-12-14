"""
_common.py
----------
وظائف صغيرة مشتركة بين قوالب مجلد Scripts:
- قراءة ملف .env بدون أي مكتبة خارجية
- نداء Ollama المحلي
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def load_env() -> None:
    """يقرأ .env من مجلد التشغيل أو من جذر المستودع، من غير ما يدوّس على متغيرات النظام."""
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


def env(name: str, default: str) -> str:
    return os.environ.get(name, default)


def ollama_generate(prompt: str, model: str, host: str, num_ctx: int, temperature: float = 0.7) -> str:
    """نداء واحد لنموذج محلي على Ollama. بيرفع رسالة مفهومة لو الخدمة مش شغالة."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature, "num_ctx": num_ctx},
    }
    request = urllib.request.Request(
        host.rstrip("/") + "/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=900) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise SystemExit(
            f"مقدرتش أوصل لـ Ollama على {host}. اتأكد إن البرنامج شغال "
            f"(افتح Ollama من قائمة ابدأ) وإن النموذج منزّل: ollama pull {model}\n"
            f"تفاصيل: {exc}"
        ) from exc
    text = (data.get("response") or "").strip()
    if not text:
        raise SystemExit("النموذج رجّع رد فاضي. جرّب تقلّل طول النص المدخل أو تغيّر النموذج.")
    return text


def read_template(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"ملف البرومبت مش موجود: {path}")
    return path.read_text(encoding="utf-8")
