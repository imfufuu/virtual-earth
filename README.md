# Hephaestus

Interactive 3D exhibition of **Hephaestus**, the third planet of the fictional **Aether** system. Satellite imagery, climate fields, terrain outlines and system assets are AI-generated and original.

**Live:** https://imfufuu.github.io/virtual-earth/

## Views

- **Planet** — rotating globe with satellite / shelf base layers, temperature and precipitation overlays, and on-demand high-detail tiles.
- **System** — animated orrery of Aether and its seven planets. Select a planet to see its portrait and moons; Hephaestus links back to the globe.

## Run

Open `index.html` in a browser, or serve the folder with any static server. The globe works offline from the single file; system portraits and high-detail tiles load on demand.

## Assets

| Path | Description |
| --- | --- |
| `assets/images/` | Satellite map, shelf outline, temperature and precipitation fields |
| `assets/tiles/satellite/level-1/` | AI-clarified 2 × 2 high-detail tiles, composite and manifest |
| `assets/system/` | Aether, seven planet portraits, eight moons, Okeanos ring texture, plus web-sized copies |
| `assets/sites/` | Anchored surface locations, reference crops and `anchors.json` |
| `docs/star-system-plan.md` | System design, asset list, cost estimate and panorama pipeline |

## Incremental updates

`assets/manifest.json` stores a SHA-256 hash and size for every tracked file. On each visit the page compares it with the previous manifest:

- unchanged files are served from the local cache and are **not downloaded again**;
- changed or previously used files are fetched with a progress bar and updated;
- a new `index.html` triggers a small **Reload** prompt.

Before every deploy, regenerate the manifest:

```bash
python3 scripts/build_manifest.py
```

## Why `index.html` is about 5.4 MB

The globe is intentionally a single self-contained file. Its four base textures (satellite, shelf, temperature, precipitation) are embedded as base64 data URIs so the page works offline without extra requests; base64 adds roughly 33% overhead, which accounts for almost all of the size. The 5760² high-detail tiles, system portraits and site crops are **not** embedded — they load on demand. Externalizing the base textures would shrink the HTML to a few tens of KB, at the cost of the offline single-file behavior.
