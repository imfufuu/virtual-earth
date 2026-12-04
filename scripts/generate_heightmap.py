#!/usr/bin/env python3
"""Generate a grayscale height map from the level-0 satellite image.

Requires TEAMO_API_KEY in the environment. The key is never written to disk.
The AI result is preserved, then normalized to a 2048x2048 single-channel
height texture with ocean areas flattened using the satellite reference.
"""
import base64
import io
import json
import os
from pathlib import Path
import requests
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/images/satellite.png"
RAW_OUT = ROOT / "assets/height/hephaestus-height-ai.png"
WEB_OUT = ROOT / "assets/textures/height.png"
MODEL = "gpt-image-2.6-sunburst-4k-upscale"
PROMPT = (
    "Convert the supplied satellite map into a strict grayscale height map with "
    "exactly the same geography, coastline and dimensions. Ocean is flat black. "
    "On land, encode elevation only: low plains dark gray, foothills middle gray, "
    "high mountain ridges bright white. Smooth continuous displacement values, "
    "no contour lines, no text, no labels, no legend, no scale bar, no grid, "
    "no borders, no cities, no roads, no UI, no color. Do not move, add, remove "
    "or reshape any landmass. Output only the grayscale height map."
)


def generate():
    key = os.environ.get("TEAMO_API_KEY")
    if not key:
        raise SystemExit("TEAMO_API_KEY is not set")
    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)
    with SOURCE.open("rb") as fh:
        response = requests.post(
            "https://api.teamorouter.com/v1/images/edits",
            headers={"Authorization": "Bearer " + key},
            data={
                "model": MODEL,
                "prompt": PROMPT,
                "size": "2880x2880",
                "quality": "high",
                "output_format": "png",
                "n": "1",
            },
            files={"image": ("satellite.png", fh, "image/png")},
            timeout=600,
        )
    if response.status_code != 200:
        raise SystemExit(f"API {response.status_code}: {response.text[:600]}")
    payload = response.json()
    item = payload["data"][0]
    if item.get("b64_json"):
        raw = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        raw = requests.get(item["url"], timeout=300).content
    else:
        raise SystemExit("No image in API response: " + json.dumps(payload)[:400])
    RAW_OUT.write_bytes(raw)
    print("saved", RAW_OUT.relative_to(ROOT))


def postprocess():
    ai = Image.open(io.BytesIO(RAW_OUT.read_bytes())).convert("L")
    ai = ai.resize((2048, 2048), Image.LANCZOS)
    h = np.array(ai, dtype=np.float32, copy=True)
    lo, hi = np.percentile(h, (0.5, 99.5))
    h = np.clip((h - lo) / max(1.0, hi - lo) * 255.0, 0, 255)
    # Keep the ocean perfectly flat using the satellite's blue-water signature.
    sat = np.asarray(Image.open(SOURCE).convert("RGB").resize((2048, 2048), Image.LANCZOS)).astype(np.float32)
    ocean = (sat[..., 2] > sat[..., 0] * 1.5) & (sat[..., 0] < 80)
    h[ocean] = 0
    h = np.array(Image.fromarray(h.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.45)), copy=True)
    h[ocean] = 0
    Image.fromarray(h, "L").save(WEB_OUT, optimize=True)
    print("saved", WEB_OUT.relative_to(ROOT), "range", int(h.min()), int(h.max()))


if __name__ == "__main__":
    generate()
    postprocess()
