#!/usr/bin/env python3
"""Generate the five remaining 4K ground panoramas with Nano Banana Pro.

Two successful 4K calls per site (base + photographic refinement), using the
site's satellite crop as the geographic reference. Set TEAMO_API_KEY.
"""
import base64, concurrent.futures, json, os, pathlib, sys, time, urllib.request
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from finish_panorama import finish
from repair_panorama_seam import repair, repair_at
from mute_purple import mute
from level_panorama import level

MODEL = "gemini-3-pro-image"
URL = f"https://api.teamorouter.com/v1beta/models/{MODEL}:generateContent"
KEY = os.environ.get("TEAMO_API_KEY")
WORK = pathlib.Path("/tmp/hephaestus-panos")
SEAM_PIPELINE = {
    "cyclopean-sea":[("wrap",1792),("at",768,1024),("at",1024,896)],
    "gloamwood":[("wrap",1024)],
    "emerald-lattice":[("wrap",1024),("at",1024,1024)]
}
WORK.mkdir(exist_ok=True)
# Eye-level row in each generated 4096×2048 plate. These values were checked
# in four viewing directions; levelling prevents the ground plane from
# rendering as a basin around the viewer.
LEVEL_HORIZON = {
    "gloamwood": 840,
    "forgefields": 650,
    "skyanvil": 700,
    "emerald-lattice": 820,
}

SITES = {
"cyclopean-sea": {
 "name":"Cyclopean Sea", "lat":"66.51°N", "lon":"74.99°E",
 "scene":"""The fixed camera stands on a narrow, cold gravel beach inside the Cyclopean Sea impact basin at 66.51°N, 74.99°E. The site is a vast, approximately circular crater sea with a low central island and an enclosing rim. Show deep, clear, cold water with small wind-driven waves, a dark wet gravel shoreline, scattered rounded cobbles, and sparse subpolar lichen only where it is ecologically plausible. The central island must remain low and distant, not a towering mountain. The crater rim is an ancient eroded escarpment with layered sedimentary rock, talus and patches of old snow in shadowed gullies. Use a 200 mm super-telephoto landscape treatment for the far rim and island so their scale feels compressed and immense without enlarging or stylizing them. Clear cold morning, low sun, long but soft shadows, no tropical colours and no aerial viewpoint.""",
 "keep":"the cold circular crater sea, central island, enclosing rim, gravel shore, deep clear water and low subpolar morning sun"
},
"gloamwood": {
 "name":"The Gloamwood", "lat":"31.42°S", "lon":"44.75°W",
 "scene":"""The fixed camera stands in a small natural clearing in the Gloamwood at 31.42°S, 44.75°W during civil twilight. This is a humid temperate forest with dark wet soil, moss, fallen branches, ferns and irregular tree trunks. Alien character may come from restrained teal, blue-green and muted violet leaf pigmentation and small patches of weakly bioluminescent lichen or fungi near the ground. The glow must be faint, local and photographically plausible, never neon, never illuminating the whole forest. Keep the canopy irregular, with some dead wood, crowded undergrowth and natural imperfections. No giant mushrooms, luminous trees, fantasy flowers, floating spores, fog walls or magical rays. Wet bark and a few shallow rain pools catch the last skylight. Include a small opening in the canopy where the twilight sky and a brilliant point-like Okeanos are visible. Cool blue-hour exposure, realistic shadow detail and no orange fantasy lighting.""",
 "keep":"the humid twilight clearing, irregular wet forest, muted teal-violet pigmentation, faint ground-level bioluminescence and small canopy opening"
},
"forgefields": {
 "name":"The Forgefields", "lat":"17.06°N", "lon":"133.52°W",
 "scene":"""The fixed camera stands on solid basalt at the edge of the Forgefields volcanic badland at 17.06°N, 133.52°W shortly after sunset. The terrain is predominantly dark, rough and geologically credible: ropey and blocky basalt, obsidian fragments, ash-filled depressions, old lava channels and a few narrow active fissures with subdued orange heat. Lava must be limited to plausible openings and must not become a spectacular river, fountain or eruption. Include a distant low shield volcano and layered ash ridges, using a 200 mm super-telephoto treatment for the volcano so it feels broad and remote rather than oversized. Thin ash haze catches the last ember light near the horizon. There may be heat shimmer above active cracks, but no firestorms, smoke columns filling the sky, burning rocks in midair or science-fiction machinery. The sky is deep desaturated blue at dusk, with Okeanos as a compact bright point if visible through the haze.""",
 "keep":"the dark basalt badland, limited lava fissures, obsidian and ash, low shield volcano, thin dusk haze and restrained ember illumination"
},
"skyanvil": {
 "name":"Skylanvil Plateaus", "lat":"17.47°S", "lon":"149.51°E",
 "scene":"""The fixed camera stands on a high, windswept plateau at Skylanvil at 17.47°S, 149.51°E, safely back from the edge. Sheer sedimentary escarpments fall into a broad valley filled with monsoon cloud below the rim. The foreground has sparse alpine grass, lichen, frost-weathered stones and shallow rock pools, with no lush jungle at this altitude. Layered haze separates several distant plateau levels. A massive mountain wall on the far side of the cloud-filled valley should be rendered with a 200 mm super-telephoto plate: compressed atmospheric layers, realistic rock detail and immense scale without vertical exaggeration. Cool early morning light comes from one direction. The cloud deck below must obey gravity and meteorology, not rise as a solid wall. Keep the sky clear overhead with Okeanos as a small bright point. No floating islands, impossible vertical needles, giant arches or fantasy citadels.""",
 "keep":"the high windswept plateau, sheer escarpments, cloud deck below the rim, layered haze, super-telephoto mountain wall and cool morning light"
},
"emerald-lattice": {
 "name":"The Emerald Lattice", "lat":"60.84°S", "lon":"132.84°W",
 "scene":"""The fixed camera stands on a narrow natural isthmus between shallow mineral lakes in the Emerald Lattice at 60.84°S, 132.84°W. The lakes form a broad, irregular lattice-like pattern visible from ground level through connected shorelines, peninsulas and low rises; do not turn the scene into an aerial map. Water colour ranges from muted emerald to pale turquoise because of depth and mineral content, with darker channels and small wind ripples. Shorelines have pale mineral rims, salt-tolerant sedges, fine gravel and irregular erosion, never perfect polygons or tiled repetition. Late-afternoon sunlight produces coherent reflections and soft shadows. Low hills sit on the far horizon, with no enormous mountains. The air is cool and clear, with a few high clouds and Okeanos as a restrained bright point in the sky. No glowing water, giant crystals, jewelled beaches or artificial embankments.""",
 "keep":"the ground-level emerald lake lattice, narrow isthmus, mineral rims, irregular natural shorelines, cool clear air and late-afternoon reflections"
}}

COMMON_BASE = """
Create a single seamless 360-degree by 180-degree equirectangular photographic panorama in 4K for an interactive Google Street View-style viewer. This is one real ground-level photograph at a fixed survey point, not an illustration, concept-art poster, collage, drone view or orbital image. The camera is 1.7 metres above the ground. Use the supplied satellite crop only as geographic guidance; do not import text or map symbols from it. Keep the horizon continuous and physically level, with natural zenith and nadir coverage. The image must contain no words, letters, numbers, labels, logos, watermarks, frames, map markers or interface graphics.

{scene}

Visual character: restrained, believable field photography with the quiet realism of a high-end large-format landscape photograph. Natural dynamic range, neutral white balance, fine material detail, realistic atmospheric perspective and no excessive saturation. Avoid orange-teal grading, HDR halos, dreamy glow, fantasy crystals, luminous plants outside the specifically permitted site ecology, floating rocks, implausible spires, alien ruins, spacecraft, people, animals, vehicles, roads, buildings or footprints. The landscape should feel extraterrestrial through its geology, atmosphere and sky, not decorative science-fiction inventions.

Sky and astronomy: one sun only, with coherent illumination from a single direction. Okeanos, where visible, is a compact brilliant blue-white point with only natural camera point-spread and extremely subtle bloom. It must not be a giant disc, second sun or ringed fantasy planet; its rings are unresolved at this distance. Add at most two very faint unresolved satellite or asteroid points, with no trails, labels, dense star field, extra moon, aurora or nebula. Daylight scenes must not become night skies.

Lens and projection: emulate a calibrated multi-row panoramic photographic capture reprojected to equirectangular coordinates. Principal ground view is approximately 35 mm full-frame equivalent; use the stated 200 mm super-telephoto treatment only for distant massive landforms. Straight vertical features remain vertical and the horizon maps to a straight central horizontal line. The left and right image edges are the same meridian and must match in terrain, horizon height, illumination, haze, cloud structure, colour and film grain. No mirrored terrain, duplicated mountain, hard seam, black nadir, border, panel or text.

Surface and exposure: preserve small imperfections such as uneven weathering, isolated stones, subtle erosion and non-repeating colour variation. Do not clean the landscape into a polished illustration or fill every area with detail. Retain believable highlight rolloff in bright sky and water, readable but not artificially lifted shadows, and fine luminance noise rather than plastic smoothness. Atmospheric haze should increase naturally with distance and remain optically thin. Any cloud or haze must have soft irregular structure, not painted swirls. The photograph should feel quiet, spacious and physically inhabitable by a camera, with no central hero object and no poster-like composition.
"""

COMMON_REFINE = """
Using the first supplied image as the composition and the second supplied image as satellite geography reference, perform a restrained photographic realism pass. Preserve the single fixed ground-level viewpoint, horizon, terrain layout, solar direction and celestial positions. Do not rotate, crop, reframe, beautify or redesign the scene. Do not add new landforms, objects or light sources. The result must look like one authentic professionally processed field photograph, not an AI image, matte painting or exaggerated science-fiction landscape.

Site-specific content to preserve exactly: {keep}. Improve only optical and material credibility, natural detail, atmospheric depth and seamless equirectangular continuity. Remove plastic smoothness, repetitive procedural texture, excessive crunch, halos and synthetic microcontrast. Keep broad quiet areas and natural imperfections. Retain coherent shadows and one sun direction. Keep Okeanos as a compact point, never a giant planet or resolved ringed disc. No additional celestial spectacle.

The supplied first image is a 16:9 development plate. Produce a wider 21:9 working plate for subsequent 2:1 equirectangular delivery, extending the same photographed environment naturally across the wider azimuth. Do not squeeze terrain horizontally, duplicate landmarks or create a triptych. It will then be conformed to 4096x2048 and its longitude-wrap seam will be blended locally. Match the left and right edges carefully in horizon height, haze, cloud fragments, colour, shadow direction and sensor grain. Keep the zenith natural and the nadir free of tripods, people and black holes.

Use a neutral photographic colour grade, moderate highlight rolloff, detailed but not crushed shadows and no teal-orange split toning. Preserve the site-specific exposure and weather. Material response must follow the substance: rock has rough granular highlights, water has angle-dependent reflection and small wind ripples, wet ground has only localized specular response, and vegetation has irregular fine structure rather than a uniform green or violet surface. Distant terrain loses contrast and saturation before it loses all form. Highlights should roll off smoothly; shadows may be deep but must retain natural colour. Add only extremely fine sensor grain, consistent across sky and ground, with no fake film border or heavy vignette.

Check the entire panorama for accidental central composition, repeated landmarks, cloned vegetation, symmetrical geology and artificial radial patterns. Preserve asymmetry and the irregular spatial rhythm of a real landscape. Clouds and haze must not form decorative spirals. Reflections must agree with the actual shoreline and sun direction. Any bright celestial point must remain small and optically natural, without a painted glow disc. The nadir should show nearby ground with close-focus softness rather than a black circle or a stretched synthetic tunnel. Strict exclusions: no text, letters, numbers, labels, logos, watermarks, borders, maps, markers, compasses, grids, roads, settlements, buildings, people, animals, vehicles, lava outside the approved volcanic site, luminous crystals, giant arches, floating rocks, impossible spires, giant planets, nebulae, spacecraft or user-interface elements. Output one seamless photographic equirectangular working panorama. Do not let the wider working canvas introduce a second horizon, a duplicate sun, repeated celestial points or a change in camera height. Keep the same sense of standing in one real place throughout the full rotation.
"""

def inline(path, mime):
    return {"inlineData":{"mimeType":mime,"data":base64.b64encode(pathlib.Path(path).read_bytes()).decode()}}

def write_prompts():
    for sid, s in SITES.items():
        base = COMMON_BASE.format(scene=s["scene"]).strip()+"\n"
        refine = COMMON_REFINE.format(keep=s["keep"]).strip()+"\n"
        (ROOT/f"docs/pano-{sid}-base-prompt.md").write_text(base)
        (ROOT/f"docs/pano-{sid}-refine-prompt.md").write_text(refine)
        print(sid, len(base.split()), len(refine.split()))
        assert len(base.split()) >= 500 and len(refine.split()) >= 500

def call(prompt, refs, out, ratio):
    parts=[{"text":prompt}]+refs
    body={"contents":[{"role":"user","parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":ratio,"imageSize":"4K"}}}
    req=urllib.request.Request(URL,data=json.dumps(body).encode(),headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"})
    started=time.time()
    with urllib.request.urlopen(req,timeout=900) as r: payload=json.load(r)
    images=[p["inlineData"] for c in payload.get("candidates",[]) for p in c.get("content",{}).get("parts",[]) if "inlineData" in p]
    if not images: raise RuntimeError(json.dumps(payload)[:1000])
    out.write_bytes(base64.b64decode(images[0]["data"]))
    print(f"generated {out.name} in {time.time()-started:.1f}s",flush=True)

def generate(sid):
    s=SITES[sid]
    ref=inline(ROOT/f"assets/sites/{sid}.jpg","image/jpeg")
    base=WORK/f"{sid}-base.png"
    raw=WORK/f"{sid}-working.png"
    final=ROOT/f"assets/panos/{sid}.jpg"
    if final.exists(): return sid, final.stat().st_size
    if not base.exists():
        call((ROOT/f"docs/pano-{sid}-base-prompt.md").read_text(),[ref],base,"16:9")
    # Gloamwood's diffuse base plate is cleaner than its second pass; the
    # refined version introduced ghosted trunks. Other sites use both passes.
    source = base if sid == "gloamwood" else raw
    if sid != "gloamwood" and not raw.exists():
        call((ROOT/f"docs/pano-{sid}-refine-prompt.md").read_text(),[inline(base,"image/png"),ref],raw,"21:9")
    finish(source,final)
    for step in SEAM_PIPELINE.get(sid,[("wrap",1024)]):
        if step[0]=="wrap": repair(final,final,overlap=step[1])
        else: repair_at(final,final,step[1],overlap=step[2])
    if sid == "gloamwood": mute(final,final)
    if sid in LEVEL_HORIZON: level(final, final, LEVEL_HORIZON[sid])
    return sid, final.stat().st_size

if __name__=="__main__":
    write_prompts()
    if "--prompts-only" in sys.argv: sys.exit(0)
    if not KEY: sys.exit("Set TEAMO_API_KEY")
    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        futures={pool.submit(generate,sid):sid for sid in SITES}
        for f in concurrent.futures.as_completed(futures):
            sid=futures[f]
            try:
                result=f.result(); results.append(result); print("DONE",result,flush=True)
            except Exception as e:
                print("FAILED",sid,repr(e),flush=True); raise
    print(json.dumps(results,indent=2))
