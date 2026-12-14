#!/usr/bin/env python3
"""
02_transcribe_whisper.py
------------------------
تفريغ الصوت لنص مع توقيت، وإنتاج ملف ترجمة SRT جاهز للحرق على الفيديو.

بيستخدم faster-whisper (MIT) اللي بيشتغل على المعالج العادي بدون كارت شاشة.

الاستخدام:
    python 02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt
    python 02_transcribe_whisper.py --audio data/voice.wav --out data/subs.srt --model small --lang ar

الإعدادات من .env: WHISPER_MODEL, WHISPER_DEVICE, WHISPER_COMPUTE
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

MAX_LINE_CHARS = 42  # عرض مناسب لسطر ترجمة واحد على الموبايل
MAX_LINES = 2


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


def srt_time(seconds: float) -> str:
    """00:01:23,456"""
    seconds = max(0.0, seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    whole = int(secs)
    millis = int(round((secs - whole) * 1000))
    if millis == 1000:
        whole += 1
        millis = 0
    return f"{int(hours):02d}:{int(minutes):02d}:{whole:02d},{millis:03d}"


def wrap_two_lines(text: str, max_chars: int = MAX_LINE_CHARS) -> str:
    """يقسّم نص المقطع لسطرين بحد أقصى، عند أقرب مسافة للمنتصف."""
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    mid = len(text) // 2
    left_space = text.rfind(" ", 0, mid + 10)
    cut = left_space if left_space > 0 else mid
    first, second = text[:cut].strip(), text[cut:].strip()
    if len(second) > max_chars * MAX_LINES:
        second = second[: max_chars * MAX_LINES].rsplit(" ", 1)[0] + "…"
    return first + "\n" + second


def build_cues(segments, max_chars: int = MAX_LINE_CHARS) -> list[dict]:
    """يحوّل مقاطع Whisper لمقاطع ترجمة قصيرة ومقروءة."""
    cues: list[dict] = []
    for segment in segments:
        words = getattr(segment, "words", None)
        if not words:
            cues.append({"start": segment.start, "end": segment.end, "text": wrap_two_lines(segment.text, max_chars)})
            continue

        bucket: list = []
        length = 0
        for word in words:
            piece = word.word.strip()
            if not piece:
                continue
            if bucket and length + len(piece) + 1 > max_chars * MAX_LINES:
                cues.append({
                    "start": bucket[0].start,
                    "end": bucket[-1].end,
                    "text": wrap_two_lines(" ".join(w.word.strip() for w in bucket), max_chars),
                })
                bucket, length = [], 0
            bucket.append(word)
            length += len(piece) + 1
        if bucket:
            cues.append({
                "start": bucket[0].start,
                "end": bucket[-1].end,
                "text": wrap_two_lines(" ".join(w.word.strip() for w in bucket), max_chars),
            })
    return cues


def write_srt(cues: list[dict], path: Path) -> None:
    blocks = []
    for index, cue in enumerate(cues, start=1):
        blocks.append(f"{index}\n{srt_time(cue['start'])} --> {srt_time(cue['end'])}\n{cue['text']}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="تفريغ الصوت وكتابة ترجمة SRT")
    parser.add_argument("--audio", required=True, help="ملف الصوت أو الفيديو")
    parser.add_argument("--out", default="data/subs.srt", help="ملف الترجمة الناتج")
    parser.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small"),
                        help="حجم النموذج: tiny / base / small / medium")
    parser.add_argument("--device", default=os.environ.get("WHISPER_DEVICE", "cpu"))
    parser.add_argument("--compute", default=os.environ.get("WHISPER_COMPUTE", "int8"))
    parser.add_argument("--lang", default="ar", help="لغة الصوت (ar للعربي، en للإنجليزي)")
    parser.add_argument("--max-line-chars", type=int, default=MAX_LINE_CHARS)
    args = parser.parse_args()

    audio = Path(args.audio)
    if not audio.is_file():
        raise SystemExit(f"ملف الصوت مش موجود: {audio}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("محتاج تثبيت faster-whisper: pip install -r requirements.txt")

    print(f"→ بحمّل نموذج {args.model} على {args.device} ({args.compute}) ...")
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute)

    print("→ بتفرّغ الصوت ...")
    segments, info = model.transcribe(
        str(audio),
        language=args.lang or None,
        vad_filter=True,
        word_timestamps=True,
        beam_size=5,
    )
    cues = build_cues(list(segments), args.max_line_chars)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_srt(cues, out)

    transcript_path = out.with_suffix(".txt")
    transcript_path.write_text("\n".join(cue["text"].replace("\n", " ") for cue in cues) + "\n", encoding="utf-8")

    json_path = out.with_suffix(".json")
    json_path.write_text(
        json.dumps(
            {"language": info.language, "duration": info.duration, "cues": cues},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"✓ الترجمة: {out} ({len(cues)} مقطع)")
    print(f"✓ النص الكامل: {transcript_path}")
    print(f"✓ التوقيت التفصيلي: {json_path}")
    print("الخطوة اللي بعدها: bash ../Video_Automation/02_burn_subtitles.sh data/draft.mp4", out, "data/final.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
