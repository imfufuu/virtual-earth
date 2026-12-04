# Hephaestus

Interactive 3D exhibition of **Hephaestus**, the third planet of the fictional **Aether** system. Satellite imagery, climate fields, terrain outlines and system assets are AI-generated and original.

**Live:** https://imfufuu.github.io/virtual-earth/

## Views

- **Planet** — rotating globe with satellite / shelf base layers, temperature and precipitation overlays, and on-demand high-detail tiles. The sky shows the real relative positions of Aether and the other planets as seen from Hephaestus; select a point of light for its data card.
- **System** — physics-based orrery of Aether and its seven planets. Select the central star, a planet or Okeanos to inspect its parameters; Hephaestus links back to the globe.

## Run

Open `index.html` in a browser, or serve the folder with any static server. The core textures are cached for offline use; system portraits and high-detail tiles load on demand.

## Assets

| Path | Description |
| --- | --- |
| `assets/images/` | Satellite map, shelf outline, temperature and precipitation fields |
| `assets/tiles/satellite/level-1/` | AI-clarified 2 × 2 high-detail tiles, composite and manifest |
| `assets/textures/` | Web-sized base textures with repaired longitude wrap seams |
| `assets/system/` | Aether, seven planet portraits (Okeanos with baked-in rings), eight moons, ring texture, `system.json` physical parameters, plus web-sized copies |
| `assets/sites/` | Anchored surface locations, reference crops and `anchors.json` |
| `docs/star-system-plan.md` | System design, physical model, asset list, cost estimate and panorama pipeline |
| `docs/texture-seam-diagnosis.md` | Seam diagnosis, alignment checks and repair results |

## Incremental updates

`assets/manifest.json` stores a SHA-256 hash and size for every tracked file. On each visit the page compares it with the previous manifest:

- unchanged files are served from the local cache and are **not downloaded again**;
- changed or previously used files are fetched with a progress bar and updated;
- a new `index.html` triggers a small **Reload** prompt.

Before every deploy, regenerate the manifest:

```bash
python3 scripts/build_manifest.py
```

## Texture pipeline

The four base textures are external files under `assets/textures/`, not base64 data URIs. `scripts/repair_seams.py` reproduces the periodic longitude-wrap repair and the high-resolution tile edge blending. The original AI source images are preserved under `assets/images/` and `assets/tiles/satellite/level-1/*.png`.

`assets/system/system.json` defines the physical parameters used by the orrery and the Hephaestus sky. Hephaestus receives 1.01 times Earth's insolation and remains habitable; Okeanos stays at 5.4 AU and is visible because of its size, albedo and rings rather than an artificially shortened orbit.
