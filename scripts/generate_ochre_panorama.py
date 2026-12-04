#!/usr/bin/env python3
"""Generate The Ochre Mirror 4K Street View test with Nano Banana Pro.

Requires TEAMO_API_KEY. Prompts are intentionally kept beside this script's
outputs in docs/ for reproducibility. Two calls are budgeted: base and refine.
"""
import base64, io, json, os, pathlib, sys, time, urllib.request
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODEL = "gemini-3-pro-image"
URL = f"https://api.teamorouter.com/v1beta/models/{MODEL}:generateContent"
KEY = os.environ.get("TEAMO_API_KEY")
if not KEY:
    sys.exit("Set TEAMO_API_KEY in the environment")

def inline(path, mime):
    return {"inlineData": {"mimeType": mime,
            "data": base64.b64encode(pathlib.Path(path).read_bytes()).decode()}}

def call(prompt_path, refs, out_path, ratio="16:9"):
    prompt = pathlib.Path(prompt_path).read_text()
    words = len(prompt.split())
    if words < 500:
        raise ValueError(f"Prompt has only {words} words")
    parts = [{"text": prompt}] + refs
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": ratio, "imageSize": "4K"}}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    started = time.time()
    try:
        response = urllib.request.urlopen(req, timeout=600)
    except urllib.error.HTTPError as e:
        print(e.read().decode(), file=sys.stderr)
        raise
    with response:
        payload = json.load(response)
    candidates = payload.get("candidates", [])
    images = [p["inlineData"] for c in candidates for p in c.get("content", {}).get("parts", [])
              if "inlineData" in p]
    if not images:
        raise RuntimeError(json.dumps(payload)[:2000])
    data = base64.b64decode(images[0]["data"])
    pathlib.Path(out_path).write_bytes(data)
    print(f"{out_path}: {len(data)} bytes, {words} prompt words, {time.time()-started:.1f}s")

out = ROOT / "assets/panos"
out.mkdir(parents=True, exist_ok=True)
base = out / "ochre-mirror-base.png"
raw = out / "ochre-mirror-working-21x9.png"
final = out / "ochre-mirror.jpg"
ref = inline(ROOT / "assets/sites/ochre-mirror.jpg", "image/jpeg")
if not base.exists():
    call(ROOT / "docs/pano-ochre-base-prompt.md", [ref], base)
call(ROOT / "docs/pano-ochre-refine-prompt.md",
     [inline(base, "image/png"), ref], raw, ratio="21:9")
# Nano Banana Pro accepts 21:9 but not 2:1. Conform the working plate
# to 4K equirectangular and blend the longitude wrap seam.
from finish_panorama import finish
finish(raw, final)
print(f"{final}: 4096x2048 equirectangular delivery")
