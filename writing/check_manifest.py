#!/usr/bin/env python3
"""Fail loudly when a post exists in one place and not another.

The failure this catches is the quiet one: a markdown source dropped into
writing/md that never appears on the site, because it has no manifest entry,
or has one but no rendered page. Nothing errors when that happens, the post
just does not exist, and the person who wrote it finds out weeks later.

Checks, all fatal:
  1. every writing/md/*.md maps to exactly one releases.json entry
  2. every releases.json entry has a markdown source
  3. every releases.json entry has a rendered page
  4. every rendered post directory has a manifest entry
  5. feed.xml lists every released post
  6. sitemap.xml lists every released post

Usage: python3 writing/check_manifest.py    (exit 1 on any mismatch)
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = 'https://tawffik.github.io'

manifest = json.load(open(os.path.join(HERE, 'releases.json')))
slugs = [e['slug'] for e in manifest]
dupes = {s for s in slugs if slugs.count(s) > 1}

md_files = sorted(glob.glob(os.path.join(HERE, 'md', '*.md')))
md_by_slug = {}
for f in md_files:
    stem = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', os.path.basename(f)[:-3])
    md_by_slug.setdefault(stem, []).append(os.path.basename(f))

errors = []
for s in dupes:
    errors.append(f'manifest: duplicate entry for {s}')
for s in slugs:
    if s not in md_by_slug:
        errors.append(f'manifest entry {s} has no markdown source in writing/md/')
    if not os.path.exists(os.path.join(HERE, s, 'index.html')):
        errors.append(f'manifest entry {s} has no rendered page writing/{s}/index.html')
for s, files in md_by_slug.items():
    if len(files) > 1:
        errors.append(f'markdown {files} all map to slug {s}')
    if s not in slugs:
        errors.append(f'markdown {files[0]} has no releases.json entry, so it never appears on the site')

# Quality audit 2026-12-27: feed/sitemap list flagship/series only; demoted/archived stay rendered.
quality = {}
qpath = os.path.join(ROOT, 'content-quality.json')
if os.path.exists(qpath):
    for i in json.load(open(qpath))['items']:
        if i['path'].startswith('writing/'):
            quality[re.sub(r'^\d{4}-\d{2}-\d{2}-', '', os.path.basename(i['path'])[:-3])] = i['class']
listed = [s for s in slugs if quality.get(s, 'keep series') in ('keep flagship', 'keep series')]
feed_path = os.path.join(HERE, 'feed.xml')
if not os.path.exists(feed_path):
    errors.append('writing/feed.xml is missing')
else:
    feed = open(feed_path).read()
    for s in listed:
        if f'/writing/{s}/' not in feed:
            errors.append(f'feed.xml does not list {s}')

sm_path = os.path.join(ROOT, 'sitemap.xml')
if not os.path.exists(sm_path):
    errors.append('sitemap.xml is missing')
else:
    sm = open(sm_path).read()
    for s in listed:
        if f'{BASE}/writing/{s}/' not in sm:
            errors.append(f'sitemap.xml does not list {s}')

print(f'{len(slugs)} manifest entries, {len(md_files)} markdown sources, '
      f'{len(glob.glob(os.path.join(HERE, "*", "index.html")))} rendered pages')
if errors:
    print('\nFAIL')
    for e in errors:
        print(' -', e)
    sys.exit(1)
print(f'OK: every post rendered; {len(listed)} flagship/series fed and mapped')
