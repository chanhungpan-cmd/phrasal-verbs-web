"""Generate one revised standalone illustration per phrasal verb.

Reads every individual phrasal verb from data/revised-json/batch_*.json (via
prompt_template.py), builds its image-revision prompt, writes the prompt manifest
(data/phrasal-verb-prompts.json), and optionally revises the corresponding original
slide image into images/phrasal-verbs/<id>.png using the Gemini multimodal image API.

Usage examples:
  # Preview prompts and write data/phrasal-verb-prompts.json (no API calls)
  python tools/generate_images.py --dry-run --limit 5

  # Revise standalone images for the first 10 phrasal verbs from their original slides
  $env:GEMINI_API_KEY="your-key"
  python tools/generate_images.py --limit 10

  # Revise a single phrasal verb by name
  python tools/generate_images.py --phrase "abide by"
"""

import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Dict, List, Optional

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from prompt_template import (  # noqa: E402
    BASE_DIR,
    STANDALONE_IMG_DIR,
    load_phrasal_verbs,
    write_prompts_manifest,
)

DEFAULT_MODEL = "gemini-2.5-flash-image"
DEFAULT_ASPECT_RATIO = "4:3"


def encode_image_part(image_path: str) -> Dict:
    """Read a local image file and format it as a Gemini inlineData part."""
    mime_type, _ = mimetypes.guess_type(image_path)
    if not mime_type or not mime_type.startswith("image/"):
        mime_type = "image/png"
    with open(image_path, "rb") as fh:
        encoded = base64.b64encode(fh.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime_type, "data": encoded}}


def generate_image_bytes(
    prompt: str,
    api_key: str,
    model: str = DEFAULT_MODEL,
    aspect_ratio: str = DEFAULT_ASPECT_RATIO,
    source_image_path: Optional[str] = None,
) -> bytes:
    """Call Gemini multimodal image editing or Imagen API and return PNG bytes."""
    if model.startswith("imagen"):
        if source_image_path:
            raise RuntimeError(
                f"Model '{model}' does not support image-to-image revision with a source image. "
                f"Use a Gemini image model (e.g. --model {DEFAULT_MODEL}) or pass --no-source-image."
            )
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:predict?key={api_key}"
        )
        payload = {
            "instances": [{"prompt": prompt}],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": aspect_ratio,
                "outputOptions": {"mimeType": "image/png"},
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        preds = body.get("predictions") or []
        if not preds or "bytesBase64Encoded" not in preds[0]:
            raise RuntimeError(f"Unexpected Imagen response: {body}")
        return base64.b64decode(preds[0]["bytesBase64Encoded"])

    # Gemini multimodal generateContent image output (supports image-to-image revision)
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    parts: List[Dict] = []
    if source_image_path:
        if not os.path.exists(source_image_path):
            raise FileNotFoundError(f"Source image not found: {source_image_path}")
        parts.append(encode_image_part(source_image_path))
    parts.append({"text": prompt})

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    for cand in body.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                return base64.b64decode(inline["data"])
    raise RuntimeError(f"No image data in Gemini response: {body}")


def filter_records(
    records: List[Dict],
    start: int,
    limit: int,
    phrase: str,
    slide_num: int,
) -> List[Dict]:
    filtered = records
    if slide_num:
        filtered = [r for r in filtered if r["slide_num"] == slide_num]
    if phrase:
        needle = phrase.strip().lower()
        filtered = [r for r in filtered if needle in r["phrase"].lower()]
    if start > 1:
        filtered = [r for r in filtered if r["num"] >= start]
    if limit > 0:
        filtered = filtered[:limit]
    return filtered


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate one standalone image per phrasal verb."
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Imagen/Gemini image model")
    parser.add_argument("--aspect-ratio", default=DEFAULT_ASPECT_RATIO, help="Image aspect ratio (Imagen)")
    parser.add_argument("--start", type=int, default=1, help="1-based phrasal verb index to start from")
    parser.add_argument("--limit", type=int, default=0, help="Max number of phrasal verbs to process (0 = all)")
    parser.add_argument("--phrase", default="", help="Filter by phrasal verb substring")
    parser.add_argument("--slide", type=int, default=0, help="Filter by original slide number")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds to wait between API requests")
    parser.add_argument("--source-image", default="", help="Override source image path for image-to-image revision")
    parser.add_argument("--no-source-image", action="store_true", help="Send text prompt only without attaching the original slide image")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate images that already exist")
    parser.add_argument("--dry-run", action="store_true", help="Write prompt manifest and print prompts without API calls")
    args = parser.parse_args()

    os.makedirs(STANDALONE_IMG_DIR, exist_ok=True)
    all_records = load_phrasal_verbs()
    manifest_path = write_prompts_manifest(all_records)
    print(f"Loaded {len(all_records)} standalone phrasal verbs -> {manifest_path}")

    targets = filter_records(all_records, args.start, args.limit, args.phrase, args.slide)
    if not targets:
        print("No matching phrasal verbs found.")
        return 0

    def resolve_source_path(record: Dict) -> Optional[str]:
        if args.no_source_image:
            return None
        if args.source_image:
            return os.path.abspath(args.source_image)
        return os.path.join(BASE_DIR, record["original_slide"])

    if args.dry_run:
        for r in targets:
            src_path = resolve_source_path(r)
            src_label = (
                os.path.relpath(src_path, BASE_DIR)
                if src_path and os.path.exists(src_path)
                else (src_path or "(none)")
            )
            print("=" * 72)
            print(f"[{r['num']:04d}] {r['phrase']}")
            print(f"Source: {src_label}")
            print(f"Output: {r['image']}")
            print("-" * 72)
            print(r["prompt"])
        print("=" * 72)
        print(f"Dry run complete: {len(targets)} standalone prompt(s) shown.")
        return 0

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print(
            "Error: Set GEMINI_API_KEY (or GOOGLE_API_KEY) before generating images, "
            "or pass --dry-run to inspect prompts.",
            file=sys.stderr,
        )
        return 1

    generated = 0
    skipped = 0
    failed = 0

    for idx, r in enumerate(targets, 1):
        out_path = os.path.join(BASE_DIR, r["image"])
        if os.path.exists(out_path) and not args.overwrite:
            skipped += 1
            continue

        src_path = resolve_source_path(r)
        try:
            img_bytes = generate_image_bytes(
                prompt=r["prompt"],
                api_key=api_key,
                model=args.model,
                aspect_ratio=args.aspect_ratio,
                source_image_path=src_path,
            )
            with open(out_path, "wb") as fh:
                fh.write(img_bytes)
            generated += 1
            print(f"[{idx}/{len(targets)}] Saved {r['image']} ({r['phrase']})")
            if args.delay > 0 and idx < len(targets):
                time.sleep(args.delay)
        except (urllib.error.URLError, RuntimeError, OSError) as exc:
            failed += 1
            print(f"[{idx}/{len(targets)}] FAILED {r['id']} ({r['phrase']}): {exc}", file=sys.stderr)

    print(f"Done: generated={generated}, skipped={skipped}, failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
