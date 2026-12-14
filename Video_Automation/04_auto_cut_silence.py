#!/usr/bin/env python3
"""
04_auto_cut_silence.py
----------------------
بيقص السكوت والوقت الميت من فيديو مسجّل، باستخدام auto-editor (Unlicense).

التثبيت (مرة واحدة، وهو مش مكتبة بايثون):
    pip install auto-editor
    أو: winget install WyattBlue.auto-editor

الاستخدام:
    python 04_auto_cut_silence.py data/raw_recording.mp4 data/clean.mp4
    python 04_auto_cut_silence.py data/raw.mp4 data/clean.mp4 --margin 0.3s
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="قص السكوت من فيديو مسجّل")
    parser.add_argument("source", help="فيديو الدخل")
    parser.add_argument("target", help="فيديو الخروج")
    parser.add_argument("--margin", default="0.2s", help="هامش السكوت اللي بيتسيب")
    args = parser.parse_args()

    if not shutil.which("auto-editor"):
        print("auto-editor مش موجود. ثبته: pip install auto-editor", file=sys.stderr)
        return 1

    source = Path(args.source)
    if not source.is_file():
        print(f"الفيديو مش موجود: {source}", file=sys.stderr)
        return 1

    target = Path(args.target)
    target.parent.mkdir(parents=True, exist_ok=True)

    print(f"→ بقص السكوت (هامش {args.margin}) ...")
    cmd = ["auto-editor", str(source), "--output", str(target), "--margin", args.margin,
           "--video-codec", "libx264", "--audio-codec", "aac"]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("فشل قص السكوت.", file=sys.stderr)
        return result.returncode

    print(f"✓ الفيديو المقصوص: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
