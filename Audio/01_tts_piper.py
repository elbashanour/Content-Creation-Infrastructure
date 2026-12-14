#!/usr/bin/env python3
"""
01_tts_piper.py
---------------
بيحوّل السكريبت لتعليق صوتي محلي باستخدام Piper.

- بيقسّم النص لجمل، عشان تقدر تعيد جملة واحدة من غير ما تعيد الفيديو كله.
- بيقص السكوت الزايد في أول وآخر كل جملة، وبيحط وقفة قصيرة بينهم،
  عشان الكلام يمشي بإيقاع طبيعي مش متقطّع.
- بيظبط سرعة الكلام من PIPER_LENGTH_SCALE في .env (أقل = أسرع).
- بيدمج المقاطع في ملف WAV واحد بمكتبة wave (مفيش أي خدمة خارجية).
- بيوقف برسالة مفهومة لو Piper أو الصوت مش متثبتين.

التثبيت:
    pip install -r requirements.txt
    نزّل ملف الصوت من https://huggingface.co/rhasspy/piper-voices وحط مساره في .env

الاستخدام:
    python 01_tts_piper.py --script data/script.txt --out data/voice.wav
    python 01_tts_piper.py --script data/script.txt --out data/voice.wav --length-scale 0.6
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

SENTENCE_END = re.compile(r"(?<=[.!?؟।])\s+|\n+")
MAX_CHARS = 400  # الجملة الطويلة بتتقطع عشان الجودة تفضل ثابتة

# سرعة الكلام: طول الفونيم في Piper. 1.0 هو الافتراضي بتاع Piper وبيطلع بطيء
# في التعليق العربي، 0.65 بيقرب من إيقاع الحكي الطبيعي، وتحت 0.55 الكلام بيبقى مقطّع.
DEFAULT_LENGTH_SCALE = "0.65"
# وقفة قصيرة بين الجمل (مللي ثانية). 180ms بيدّي فصل طبيعي من غير ما يبان بطيء.
DEFAULT_GAP_MS = "180"
# عتبة السكوت اللي بتتقص: نسبة من أعلى مستوى في المقطع (-34dB تقريباً).
TRIM_RATIO = 0.02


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


def trim_silence(path: Path) -> None:
    """بيقصر السكوت الزايد من أول وآخر المقطع، عشان الجملة ما تسيبش فراغ وراها."""
    with wave.open(str(path), "rb") as source:
        params = source.getparams()
        if params.sampwidth != 2:
            return  # بنشتغل على 16-bit بس، أي حاجة تانية بنسيبها زي ما هي
        frames = array("h")
        frames.frombytes(source.readframes(source.getnframes()))
    if not frames:
        return
    peak = max(max(frames), -min(frames))
    if peak == 0:
        return
    threshold = peak * TRIM_RATIO
    first = 0
    while first < len(frames) and abs(frames[first]) < threshold:
        first += 1
    last = len(frames) - 1
    while last > first and abs(frames[last]) < threshold:
        last -= 1
    if first == 0 and last == len(frames) - 1:
        return
    kept = frames[first:last + 1]
    with wave.open(str(path), "wb") as target:
        target.setparams(params)
        target.writeframes(kept.tobytes())


def merge_wavs(paths: list[Path], out_path: Path, gap_ms: int) -> None:
    """بيدمج مقاطع WAV بنفس المواصفات، وبين كل مقطع والتاني وقفة قصيرة."""
    with wave.open(str(paths[0]), "rb") as first:
        params = first.getparams()
    gap_frames = int(params.framerate * gap_ms / 1000)
    silence = b"\x00" * (gap_frames * params.nchannels * params.sampwidth)
    with wave.open(str(out_path), "wb") as out:
        out.setparams(params)
        for index, path in enumerate(paths):
            if index and silence:
                out.writeframes(silence)
            with wave.open(str(path), "rb") as chunk:
                out.writeframes(chunk.readframes(chunk.getnframes()))


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate() or 1)


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="تحويل سكريبت لتعليق صوتي بـ Piper")
    parser.add_argument("--script", default="data/script.txt", help="ملف السكريبت")
    parser.add_argument("--out", default="data/voice.wav", help="ملف الصوت الناتج")
    parser.add_argument("--model", default=os.environ.get("PIPER_MODEL", ""), help="مسار ملف .onnx")
    parser.add_argument("--config", default=os.environ.get("PIPER_CONFIG", ""), help="مسار ملف .json")
    parser.add_argument("--length-scale", default=os.environ.get("PIPER_LENGTH_SCALE", DEFAULT_LENGTH_SCALE),
                        help="سرعة الكلام: أقل = أسرع (0.65 افتراضي، 1.0 = Piper الأصلي البطيء)")
    parser.add_argument("--gap-ms", default=os.environ.get("PIPER_GAP_MS", DEFAULT_GAP_MS),
                        help="وقفة بين الجمل بالمللي ثانية (افتراضي 180)")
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
    extra = ["--length-scale", str(args.length_scale)] + extra

    made: list[Path] = []
    total = len(sentences)
    for index, sentence in enumerate(sentences, start=1):
        chunk_path = chunks_dir / f"{index:03d}.wav"
        print(f"[{index}/{total}] {sentence[:60]}...")
        synthesize(sentence, chunk_path, args.model, args.config, extra)
        trim_silence(chunk_path)
        made.append(chunk_path)

    merge_wavs(made, out_path, int(args.gap_ms))
    seconds = wav_seconds(out_path)
    words = len(text.split())
    wpm = words / seconds * 60 if seconds else 0
    print(f"\n✓ الصوت اتحفظ في {out_path} ({seconds:.1f} ثانية، {total} جملة، "
          f"{wpm:.0f} كلمة/دقيقة، سرعة {args.length_scale})")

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
