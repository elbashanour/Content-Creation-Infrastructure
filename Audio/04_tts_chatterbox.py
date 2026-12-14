#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_tts_chatterbox.py
--------------------
تحويل نص عربي لتعليق صوتي باستخدام Chatterbox Multilingual (رخصة MIT).
بيشتغل على المعالج (CPU) من غير كارت شاشة.

الأمر بيشتغل على مرحلتين:
    1) مرة واحدة بس: تنزيل الموديل (حوالي 3.2 جيجا)
       python Audio/04_tts_chatterbox.py --download

    2) كل مرة: تحويل النص لصوت
       python Audio/04_tts_chatterbox.py --out data/voice.wav
       python Audio/04_tts_chatterbox.py --text "نص عربي" --out data/voice.wav
       python Audio/04_tts_chatterbox.py --text-file data/script.txt --out data/voice.wav

لو عندك تسجيل 15 ثانية بصوت فصحى (صوتك مثلاً)، ابعته كمرجع للصوت:
       python Audio/04_tts_chatterbox.py --text-file data/script.txt --ref Audio/ref_ar.wav --out data/voice.wav

على ويندوز: شغّل Audio/setup_chatterbox_windows.ps1 وهو بيعمل كل ده لوحده.

المخرج: WAV مونو 24000 هرتز، نفس اللي المكتبة بتطلعه، جاهز لـ 03_clean_audio.py
وبعدها 02_transcribe_whisper.py في نفس المستودع.
"""

from __future__ import annotations

import argparse
import inspect
import re
import sys
import time
import wave
from pathlib import Path

# ---------------------------------------------------------------- إعدادات ثابتة
SR = 24000  # تردد المخرج بتاع Chatterbox (S3GEN_SR في المكتبة)
REPO_ID = "ResembleAI/chatterbox"

# الملفات المشتركة اللي المكتبة بتحتاجها في كل الأحوال (حوالي 1.1 جيجا)
SHARED_FILES = (
    "ve.pt",
    "s3gen.pt",
    "grapheme_mtl_merged_expanded_v1.json",
    "conds.pt",
    "Cangjie5_TC.json",
)

# ملف الأوزان بتاع نموذج T3: v3 هو النسخة الأحدث والموصى بيها للمتعدد اللغات
WEIGHTS = {
    "v2": "t3_mtl23ls_v2.safetensors",
    "v3": "t3_mtl23ls_v3.safetensors",
}

# الجملة الافتراضية: فصحى بسيطة عن منتج الشركة
DEFAULT_TEXT = (
    "منتج بهي جل برائحة اللافندر ينظف الملابس بعمق، "
    "ويترك رائحة منعشة تدوم طول اليوم."
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_DIR = REPO_ROOT / "models" / "chatterbox"
DEFAULT_OUT = REPO_ROOT / "data" / "voice.wav"

# أقصى طول لجزء واحد بالحروف. الموديل بيرمي 25 توكن في الثانية وبيسقف عند
# 1000 توكن في المرة الواحدة (حوالي 40 ثانية صوت)، فبنقسّم النص لأجزاء أقصر.
MAX_CHARS = 160


# ------------------------------------------------------------------- مساعدات
def _safe_stdout() -> None:
    """خلي الطباعة متكسرش لو الترمنال مش متحمل العربي (ويندوز)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def installed_package_source() -> str:
    """نص ملف mtl_tts.py من النسخة المثبتة، من غير ما نحمّل torch."""
    try:
        from importlib import metadata

        dist = metadata.distribution("chatterbox-tts")
        path = Path(dist.locate_file("chatterbox/mtl_tts.py"))
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def resolve_weights(requested: str) -> str:
    """auto = v3 لو النسخة المثبتة بتعرف تحمّله، وإلا v2."""
    if requested in WEIGHTS:
        return requested
    if "t3_mtl23ls_v3" in installed_package_source():
        return "v3"
    print("[i] النسخة المثبتة من المكتبة ما بتعرفش أوزان v3، هنستخدم v2.")
    return "v2"


def download(model_dir: Path, weights: str) -> None:
    from huggingface_hub import snapshot_download

    model_dir.mkdir(parents=True, exist_ok=True)
    patterns = list(SHARED_FILES) + [WEIGHTS[weights]]
    print(f"[1/1] بننزّل {WEIGHTS[weights]} + الملفات المشتركة (~3.2 جيجا، مرة واحدة بس)")
    print(f"      المكان: {model_dir}")
    snapshot_download(repo_id=REPO_ID, allow_patterns=patterns, local_dir=str(model_dir))
    missing = [name for name in patterns if not (model_dir / name).exists()]
    if missing:
        raise SystemExit(f"التنزيل ما كملش، ناقص: {missing}")
    print("[تم] الموديل جاهز، مش هتحتاج تنزّله تاني.")


def split_text(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """تقسيم النص لجمل قصيرة، وبعدين لمّ الأجزاء الصغيرة مع بعض."""
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []

    pieces: list[str] = []
    for block in re.split(r"\n+", text):
        block = block.strip()
        if not block:
            continue
        # نقسم بعد علامات نهاية الجملة
        for sentence in re.split(r"(?<=[.!?؟…])\s+", block):
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) <= max_chars:
                pieces.append(sentence)
                continue
            # جملة طويلة: نقسمها عند الفواصل، وبعدين بالكلمات
            for part in re.split(r"(?<=[،,])\s+", sentence):
                part = part.strip()
                while len(part) > max_chars:
                    cut = part.rfind(" ", 0, max_chars)
                    cut = cut if cut > 0 else max_chars
                    pieces.append(part[:cut].strip())
                    part = part[cut:].strip()
                if part:
                    pieces.append(part)

    # لمّ الأجزاء الصغيرة مع بعض لحد max_chars
    chunks: list[str] = []
    for piece in pieces:
        if chunks and len(chunks[-1]) + 1 + len(piece) <= max_chars:
            chunks[-1] = chunks[-1] + " " + piece
        else:
            chunks.append(piece)
    return chunks


def write_wav(path: Path, samples, sr: int = SR) -> None:
    import numpy as np

    audio = np.asarray(samples, dtype="float32").reshape(-1)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0.99:
        audio = audio * (0.99 / peak)
    pcm = (audio * 32767.0).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sr)
        handle.writeframes(pcm.tobytes())


# ---------------------------------------------------------------------- main
def main() -> int:
    _safe_stdout()

    parser = argparse.ArgumentParser(
        description="تحويل نص عربي لصوت باستخدام Chatterbox Multilingual على المعالج"
    )
    parser.add_argument("--text", help="النص المطلوب تحويله لصوت")
    parser.add_argument("--text-file", help="ملف نصي فيه النص (UTF-8)")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="مسار ملف WAV الناتج")
    parser.add_argument("--ref", help="تسجيل مرجعي 10-20 ثانية بصوت فصحى (اختياري)")
    parser.add_argument("--language", default="ar", help="كود اللغة (الافتراضي ar)")
    parser.add_argument(
        "--model-dir", default=str(DEFAULT_MODEL_DIR), help="مكان ملفات الموديل"
    )
    parser.add_argument("--download", action="store_true", help="تنزيل الموديل وبس")
    parser.add_argument(
        "--weights",
        default="auto",
        choices=["auto", "v2", "v3"],
        help="أوزان نموذج T3: auto = الأحدث المتاح (الافتراضي)",
    )
    parser.add_argument("--device", default="cpu", help="cpu (الافتراضي) أو cuda")
    parser.add_argument(
        "--cfg-weight",
        type=float,
        default=None,
        help="قوة تثبيت الصوت المرجعي. افتراضي: 0 من غير مرجع، 0.5 مع مرجع",
    )
    parser.add_argument(
        "--exaggeration", type=float, default=0.5, help="درجة التعبير (0.25 - 2.0)"
    )
    parser.add_argument(
        "--threads", type=int, default=0, help="عدد أنوية المعالج (0 = الافتراضي)"
    )
    args = parser.parse_args()

    model_dir = Path(args.model_dir).expanduser()
    weights = resolve_weights(args.weights)

    if args.download:
        download(model_dir, weights)
        return 0

    needed = [WEIGHTS[weights]] + list(SHARED_FILES)
    missing = [name for name in needed if not (model_dir / name).exists()]
    if missing:
        raise SystemExit(
            f"ملفات الموديل مش موجودة في {model_dir}\n"
            f"ناقص: {missing}\n"
            f"شغّل الأول: python {Path(__file__).as_posix()} --download"
        )

    text = args.text
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")
    if not text:
        text = DEFAULT_TEXT

    chunks = split_text(text)
    if not chunks:
        raise SystemExit("مفيش نص للتحويل.")

    ref = Path(args.ref).expanduser() if args.ref else None
    if ref is not None and not ref.exists():
        raise SystemExit(f"ملف الصوت المرجعي مش موجود: {ref}")

    cfg_weight = args.cfg_weight
    if cfg_weight is None:
        cfg_weight = 0.5 if ref is not None else 0.0

    import numpy as np
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    if args.threads > 0:
        torch.set_num_threads(args.threads)

    print(f"[1/3] بنحمّل الموديل ({weights}) على {args.device} ...")
    load_start = time.time()
    if "t3_model" in inspect.signature(ChatterboxMultilingualTTS.from_local).parameters:
        model = ChatterboxMultilingualTTS.from_local(
            model_dir, args.device, t3_model=WEIGHTS[weights]
        )
    else:
        if weights != "v2":
            raise SystemExit(
                "النسخة المثبتة من المكتبة ما بتعرفش تحمّل أوزان v3.\n"
                "شغّل: python Audio/04_tts_chatterbox.py --download --weights v2"
            )
        model = ChatterboxMultilingualTTS.from_local(model_dir, args.device)
    print(f"      جاهز في {time.time() - load_start:.1f} ثانية")

    if ref is not None:
        print(f"[2/3] بنجهّز الصوت المرجعي: {ref}")
        model.prepare_conditionals(str(ref), exaggeration=args.exaggeration)
    else:
        print("[2/3] بنستخدم الصوت الافتراضي اللي جوه الموديل")

    print(f"[3/3] بنولّد {len(chunks)} جزء (cfg_weight={cfg_weight}) ...")
    silence = np.zeros(int(SR * 0.18), dtype="float32")
    tail = int(SR / 25)  # آخر توكن بيطلع حوالي 40 مللي ثانية دوشة، بنقصّه
    parts: list = []
    total_start = time.time()

    for index, chunk in enumerate(chunks, start=1):
        started = time.time()
        output = model.generate(
            text=chunk,
            language_id=args.language,
            audio_prompt_path=None,
            exaggeration=args.exaggeration,
            cfg_weight=cfg_weight,
            # النسخة الأحدث من المكتبة بتستخدم 1.2 بدل 2.0 لأن 2.0 بتعمل تكرار
            repetition_penalty=1.2,
        )
        audio = np.asarray(output.squeeze(0).detach().cpu().numpy(), dtype="float32").reshape(-1)
        if audio.size > tail:
            audio = audio[:-tail]
        parts.append(audio)
        parts.append(silence)
        elapsed = time.time() - started
        seconds = audio.size / SR
        ratio = elapsed / seconds if seconds > 0 else 0.0
        print(
            f"      [{index}/{len(chunks)}] {len(chunk)} حرف -> {seconds:.1f} ثانية صوت "
            f"في {elapsed:.0f} ثانية (أبطأ من الزمن الحقيقي {ratio:.1f} مرة)"
        )

    audio_all = np.concatenate(parts[:-1]) if len(parts) > 1 else parts[0]
    out_path = Path(args.out).expanduser()
    write_wav(out_path, audio_all)

    total = time.time() - total_start
    seconds = audio_all.size / SR
    print("")
    print(f"[تم] الصوت اتحفظ في: {out_path}")
    print(f"      مدة الصوت: {seconds:.1f} ثانية")
    print(f"      وقت التوليد: {total:.0f} ثانية")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
