#!/usr/bin/env python3
"""Build assets/manifest.json with SHA-256 hashes for incremental updates.

Run before every deploy:  python3 scripts/build_manifest.py
"""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'assets', 'manifest.json')

files = []
for base in ('assets', 'docs', 'scripts'):
    for dirpath, _, names in os.walk(os.path.join(ROOT, base)):
        for name in names:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT).replace(os.sep, '/')
            if rel == 'assets/manifest.json':
                continue
            files.append(rel)
for name in ('index.html', 'sw.js', 'README.md', 'site.webmanifest', 'favicon.ico'):
    if os.path.exists(os.path.join(ROOT, name)):
        files.append(name)

entries = []
for rel in sorted(set(files)):
    full = os.path.join(ROOT, rel)
    h = hashlib.sha256()
    with open(full, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b''):
            h.update(chunk)
    # Core shell and base textures are preloaded. High-detail tiles stay
    # on demand: they are fetched only when the viewer zooms past HI_ZOOM.
    preload = rel == 'index.html' or rel.startswith('assets/textures/')
    entries.append({
        'path': rel,
        'size': os.path.getsize(full),
        'sha256': h.hexdigest(),
        'preload': preload,
    })

with open(MANIFEST, 'w') as fh:
    json.dump({'files': entries}, fh, indent=2)
    fh.write('\n')
print(f'wrote {os.path.relpath(MANIFEST, ROOT)}: {len(entries)} files, '
      f'{sum(1 for e in entries if e["preload"])} preloaded')
