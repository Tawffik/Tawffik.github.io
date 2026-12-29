#!/usr/bin/env python3
"""Fail if sitemap lastmod values are uniform-stale or malformed.
True per-page dates come from git history at regeneration time;
this guard catches the regression where every URL shares one date."""
import re, sys, collections
s = open('sitemap.xml').read()
mods = re.findall(r'<lastmod>([^<]+)</lastmod>', s)
urls = re.findall(r'<loc>([^<]+)</loc>', s)
assert len(urls) == len(mods) and urls, 'url/lastmod count mismatch'
assert all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', m) for m in mods), 'bad date format'
c = collections.Counter(mods)
print(f'urls={len(urls)} distinct_lastmod={len(c)} {dict(c)}')
if len(c) == 1 and len(urls) > 10:
    print('FAIL uniform lastmod = stale sitemap'); sys.exit(2)
print('PASS')
