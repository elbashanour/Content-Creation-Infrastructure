#!/usr/bin/env python3
"""
01_generate_images.py
---------------------
توليد صور محلياً من ملف أوصاف نصية، عن طريق ComfyUI API.

المتطلبات:
    1) ComfyUI شغال على جهازك: python main.py
    2) ملف workflow بصيغة API (شوف comfyui_workflow.example.json)
    3) كارت شاشة مناسب (6 جيجا VRAM أو أكثر)

الاستخدام:
    python 01_generate_images.py --prompts prompts.txt --out data/images
    python 01_generate_images.py --prompts prompts.txt --workflow my_workflow.json --width 1080 --height 1920

ملف prompts.txt: وصف واحد في كل سطر. كل سطر بيطلع صورة.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

NEGATIVE_DEFAULT = "نص مشوّه، جودة واطية، علامة مائية، تفاصيل مبهمة"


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


def http_json(url: str, payload: dict | None = None, timeout: int = 60) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def find_nodes(workflow: dict, class_type: str) -> list[str]:
    """بيدوّر على عُقد نوعها class_type. المفاتيح اللي مش عُقد (زي "_شرح") بتتجاهل."""
    return [
        key for key, node in workflow.items()
        if isinstance(node, dict) and node.get("class_type") == class_type
    ]


def build_workflow(base: dict, prompt: str, negative: str, width: int, height: int, seed: int) -> dict:
    """يحقن الوصف والمقاس في الـ workflow بدون ما تغيّر أي حاجة تانية."""
    workflow = json.loads(json.dumps(base))  # نسخة مستقلة
    positives = find_nodes(workflow, "CLIPTextEncode")
    if not positives:
        raise SystemExit("الـ workflow مفيهوش CLIPTextEncode. تأكد إنه متصدّر بصيغة API.")

    # أول عقدة نص بتتعتبر الوصف الإيجابي، والتانية سلبية (زي القالب الافتراضي)
    workflow[positives[0]]["inputs"]["text"] = prompt
    if len(positives) > 1:
        workflow[positives[1]]["inputs"]["text"] = negative

    for node_id in find_nodes(workflow, "EmptyLatentImage"):
        workflow[node_id]["inputs"]["width"] = width
        workflow[node_id]["inputs"]["height"] = height

    for node_id in find_nodes(workflow, "KSampler"):
        workflow[node_id]["inputs"]["seed"] = seed

    for node_id in find_nodes(workflow, "SaveImage"):
        workflow[node_id]["inputs"]["filename_prefix"] = "slide"
    return workflow


def wait_for_image(server: str, prompt_id: str, timeout: int = 900) -> list[dict]:
    """يستنى ComfyUI يخلص ويرجّع قائمة الصور الناتجة."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        history = http_json(f"{server}/history/{prompt_id}")
        if prompt_id in history:
            outputs = history[prompt_id].get("outputs", {})
            images: list[dict] = []
            for node_output in outputs.values():
                images.extend(node_output.get("images", []))
            return images
        time.sleep(2)
    raise SystemExit("ComfyUI خد وقت أطول من المتوقع. راجع نافذة ComfyUI لو فيه خطأ.")


def download_image(server: str, image: dict, target: Path) -> None:
    query = urllib.parse.urlencode({
        "filename": image["filename"],
        "subfolder": image.get("subfolder", ""),
        "type": image.get("type", "output"),
    })
    with urllib.request.urlopen(f"{server}/view?{query}", timeout=120) as response:
        target.write_bytes(response.read())


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description="توليد صور بـ ComfyUI")
    parser.add_argument("--prompts", required=True, help="ملف نصي، وصف في كل سطر")
    parser.add_argument("--workflow", default="comfyui_workflow.example.json", help="ملف workflow بصيغة API")
    parser.add_argument("--out", default="data/images", help="مجلد الصور الناتجة")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--negative", default=NEGATIVE_DEFAULT, help="الوصف السلبي")
    parser.add_argument("--server", default=os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188"))
    parser.add_argument("--seed", type=int, default=-1, help="-1 يعني عشوائي لكل صورة")
    args = parser.parse_args()

    prompts_path = Path(args.prompts)
    if not prompts_path.is_file():
        raise SystemExit(f"ملف الأوصاف مش موجود: {prompts_path}")
    workflow_path = Path(args.workflow)
    if not workflow_path.is_file():
        raise SystemExit(f"ملف الـ workflow مش موجود: {workflow_path}")

    prompts = [line.strip() for line in prompts_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not prompts:
        raise SystemExit("ملف الأوصاف فاضي.")

    base = json.loads(workflow_path.read_text(encoding="utf-8"))
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    for index, prompt in enumerate(prompts, start=1):
        seed = random.randint(0, 2**31 - 1) if args.seed < 0 else args.seed
        print(f"[{index}/{len(prompts)}] {prompt[:70]}")
        workflow = build_workflow(base, prompt, args.negative, args.width, args.height, seed)
        try:
            response = http_json(f"{args.server}/prompt", {"prompt": workflow})
        except urllib.error.URLError as exc:
            raise SystemExit(
                f"مقدرتش أوصل لـ ComfyUI على {args.server}. شغّله الأول: python main.py\nتفاصيل: {exc}"
            ) from exc

        images = wait_for_image(args.server, response["prompt_id"])
        if not images:
            print("  ! مفيش صورة رجعت من الـ workflow")
            continue
        for image_index, image in enumerate(images, start=1):
            target = out_dir / f"{index:03d}_{image_index}_{seed}.png"
            download_image(args.server, image, target)
            print(f"  ✓ {target}")

    print(f"\nخلصت. الصور في {out_dir}")
    print("الخطوة اللي بعدها: python 02_remove_background.py --images", out_dir, "--out data/cutout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
