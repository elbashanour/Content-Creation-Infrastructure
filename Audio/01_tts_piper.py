#!/usr/bin/env python3
"""
01_tts_piper.py
---------------
بيحوّل السكريبت لتعليق صوتي محلي باستخدام Piper.

- بيقسّم النص لجمل، عشان تقدر تعيد جملة واحدة من غير ما تعيد الفيديو كله.
- بيدمج المقاطع في ملف WAV واحد بمكتبة wave (مفيش أي خدمة خارجية).
- بيوقف برسالة مفهومة لو Piper أو الصوت مش متثبتين.

التثبيت:
    pip install -r requirements.txt
    نزّل ملف الصوت من https://huggingface.co/rhasspy/piper-voices وحط مساره في .env

الاستخدام:
    python 01_tts_piper.py --script data/script.txt --out data/voice.wav
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

SENTENCE_END = re.compile(r"(?<=[.!?؟।])\s+|\n+")
MAX_CHARS = 400  # الجملة الطويلة بتتقطع عشان الجودة تفضل ثابتة


def load_env() -> None:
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


def split_sentences(text: str) -> list[str]:
    """يقسّم النص لجمل قصيرة، وبيحافظ على ترتيبها."""
    chunks: list[str] = []
    for block in SENTENCE_END.split(text.strip()):
        block = " ".join(block.split())
        if not block:
            continue
        while len(block) > MAX_CHARS:
            cut = block.rfind(" ", 0, MAX_CHARS)
            cut = cut if cut > 0 else MAX_CHARS
            chunks.append(block[:cut].strip())
            block = block[cut:].strip()
        if block:
            chunks.append(block)
    return chunks


def piper_command(model: str, config: str, extra: list[str], out_path: Path) -> list[str]:
    """يبني أمر piper حسب الطريقة المتاحة على الجهاز."""
    binary = shutil.which("piper")
    base = [binary, "--model", model] if binary else [sys.executable, "-m", "piper", "--model", model]
    if config:
        base += ["--config", config]
    # أي إعدادات إضافية لازم تيجي قبل اسم ملف الخروج
    return base + extra + ["--output_file", str(out_path)]


def synthesize(chunk: str, out_path: Path, model: str, config: str, extra: list[str]) -> None:
    """بيحوّل جملة واحدة لملف WAV."""
    cmd = piper_command(model, config, extra, out_path)
    result = subprocess.run(cmd, input=chunk.encode("utf-8"), capture_output=True)
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise SystemExit(
            "Piper رجّع خطأ.\n"
            f"الأمر: {' '.join(cmd)}\n"
            f"التفاصيل: {message}\n"
            "اتأكد إن piper-tts متثبت (pip install -r requirements.txt) وإن مسار الصوت في .env صح."
        )


def merge_wavs(paths: list[Path], out_path: Path) -> None:
    """بيدمج مقاطع WAV بنفس المواصفات في ملف واحد."""
    with wave.open(str(paths[0]), "rb") as first:
        params = first.getparams()
    with wave.open(str(out_path), "wb") as out:
        out.setparams(params)
        for path in paths:
            with wave.open(str(path), "rb") as chunk:
                out.writeframes(chunk.readframes(chunk.getnframes()))


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="تحويل سكريبت لتعليق صوتي بـ Piper")
    parser.add_argument("--script", default="data/script.txt", help="ملف السكريبت")
    parser.add_argument("--out", default="data/voice.wav", help="ملف الصوت الناتج")
    parser.add_argument("--model", default=os.environ.get("PIPER_MODEL", ""), help="مسار ملف .onnx")
    parser.add_argument("--config", default=os.environ.get("PIPER_CONFIG", ""), help="مسار ملف .json")
    parser.add_argument("--keep-chunks", action="store_true", help="يسيب مقاطع الجمل في مجلد مؤقت")
    args = parser.parse_args()

    script_path = Path(args.script)
    if not script_path.is_file():
        raise SystemExit(f"ملف السكريبت مش موجود: {script_path}")
    if not args.model:
        raise SystemExit(
            "مسار الصوت مش محدد.\n"
            "حط PIPER_MODEL و PIPER_CONFIG في .env، أو مررهم بالأمر --model و --config.\n"
            "الأصوات المجانية: https://huggingface.co/rhasspy/piper-voices"
        )
    if not Path(args.model).is_file():
        raise SystemExit(f"ملف الصوت مش موجود على المسار: {args.model}")

    text = script_path.read_text(encoding="utf-8").strip()
    sentences = split_sentences(text)
    if not sentences:
        raise SystemExit("السكريبت فاضي.")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    chunks_dir = out_path.parent / "chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)

    extra = os.environ.get("PIPER_EXTRA_ARGS", "").split() if os.environ.get("PIPER_EXTRA_ARGS") else []

    made: list[Path] = []
    total = len(sentences)
    for index, sentence in enumerate(sentences, start=1):
        chunk_path = chunks_dir / f"{index:03d}.wav"
        print(f"[{index}/{total}] {sentence[:60]}...")
        synthesize(sentence, chunk_path, args.model, args.config, extra)
        made.append(chunk_path)

    merge_wavs(made, out_path)
    seconds = 0.0
    with wave.open(str(out_path), "rb") as merged:
        seconds = merged.getnframes() / float(merged.getframerate() or 1)
    print(f"\n✓ الصوت اتحفظ في {out_path} ({seconds:.1f} ثانية، {total} جملة)")

    if not args.keep_chunks:
        for path in made:
            path.unlink(missing_ok=True)
        try:
            chunks_dir.rmdir()
        except OSError:
            pass

    print("الخطوة اللي بعدها: python Audio/03_clean_audio.py", out_path, "data/voice_clean.wav")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
