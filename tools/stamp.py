#!/usr/bin/env python3
"""Refresh the ?v= version of assets/system.css and assets/system.js in every hand-edited page,
so a browser or the Pages CDN never pairs new markup with an old cached file.
Run after any edit in assets/, then run the build.py of solution-pages, partners-page and pre-approval-page."""
import glob, hashlib, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
V = {n: hashlib.sha1(open(os.path.join(ROOT, 'assets', n), 'rb').read()).hexdigest()[:10] for n in ('system.css', 'system.js', 'card-morph.js', 'pre-approval-form.js')}
for f in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
    if os.sep + 'mortgages' + os.sep in f:
        continue
    t = open(f, encoding='utf-8').read()
    n = re.sub(r'assets/(system\.(?:css|js)|card-morph\.js|pre-approval-form\.js)(?:\?v=\w+)?"', lambda m: f'assets/{m.group(1)}?v={V[m.group(1)]}"', t)
    if n != t:
        open(f, 'w', encoding='utf-8').write(n)
        print(os.path.relpath(f, ROOT))
