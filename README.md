# Hephaestus

Interactive 3D exhibition of Hephaestus, a fictional planet in the Aether system. Satellite imagery, climate fields and terrain outlines are AI-generated and original.

**Live:** https://imfufuu.github.io/virtual-earth/

## Run

Open `index.html` in a browser, or serve the folder with any static server. The page is self-contained; high-detail satellite tiles load on demand when zooming in.

## Assets

| Path | Description |
| --- | --- |
| `assets/images/satellite.png` | Cloud-free satellite map, 2880 × 2880 |
| `assets/images/outline.png` | Minimal continental-shelf outline |
| `assets/images/climate-temperature.png` | Mean annual temperature color field |
| `assets/images/climate-precipitation.png` | Mean annual precipitation color field |
| `assets/tiles/satellite/level-1/` | AI-clarified 2 × 2 high-detail tiles, composite and manifest |
| `assets/sites/` | Anchored surface locations, reference crops and `anchors.json` |
| `docs/star-system-plan.md` | Aether system design, asset list, cost estimate and panorama pipeline |

## Controls

- Drag to rotate, scroll / pinch to zoom, double-click to reset.
- Switch base layer and climate overlay from the top bar; adjust overlay opacity when active.
- Zoom to 155% to stream high-detail satellite tiles. Space toggles rotation; arrow keys nudge the view; `0` resets.
