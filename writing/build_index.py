#!/usr/bin/env python3
"""Staggered Writing release builder.

Reads writing/releases.json (slug, date, title, excerpt, cat, rt).
1. Stamps every post page's header date with its manifest release date,
   so a post always shows the day it was actually released.
2. Rebuilds the cards section of writing/index.html with only the posts
   whose release date is today or earlier, newest first. Card numbers are
   stable: they follow release order (first release = 01).

Run daily from .github/workflows/release.yml. Pure stdlib.
Override 'today' for testing with BUILD_TODAY=YYYY-MM-DD.
"""
import datetime as dt
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = dt.date.fromisoformat(os.environ.get('BUILD_TODAY', dt.date.today().isoformat()))

manifest = json.load(open(os.path.join(HERE, 'releases.json')))
manifest.sort(key=lambda e: e['date'])

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']

def pretty(iso):
    d = dt.date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"

# 1. stamp each post page header date
for e in manifest:
    page_path = os.path.join(HERE, e['slug'], 'index.html')
    page = open(page_path).read()
    page2, n = re.subn(r'(<div class="pm">)[A-Z][a-z]+ \d{1,2}, \d{4}( &middot; about)',
                       lambda m: m.group(1) + pretty(e['date']) + m.group(2), page, count=1)
    if n != 1:
        raise SystemExit(f"could not stamp date in {page_path}")
    if page2 != page:
        open(page_path, 'w').write(page2)
        print(f"stamped {e['slug']}: {pretty(e['date'])}")

# 2. rebuild index cards for released posts
released = [(i, e) for i, e in enumerate(manifest, 1) if dt.date.fromisoformat(e['date']) <= TODAY]
cards = []
for num, e in reversed(released):  # newest first, stable release-order numbers
    cards.append(
        f'''<a class="pc" href="/writing/{e['slug']}/"><div class="cov"><i>{html.escape(e['cat'])}</i><em>{num:02d}</em></div><div><div class="pm">{e['date']} / {e['rt']}</div><h3>{html.escape(e['title'])}</h3><p>{html.escape(e['excerpt'])}</p></div></a>''')

index_path = os.path.join(HERE, 'index.html')
old = open(index_path).read()
pat = re.compile(r'(</header>\n?).*?(</section>)', re.S)
new = pat.sub(lambda m: m.group(1) + '\n'.join(cards) + m.group(2), old, count=1)
if new != old:
    open(index_path, 'w').write(new)
print(f"index: {len(released)} of {len(manifest)} posts released as of {TODAY}")
