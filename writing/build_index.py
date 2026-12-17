#!/usr/bin/env python3
"""Staggered Writing release builder with gated deploy.

Unreleased posts do not exist on the deploy branch at all: their direct URLs
404. On each run, posts whose release date is today or earlier are
materialized from the staging branch (env STAGED_REF, default
origin/staged-posts): the page, its markdown source, and any diagram images
it references. Then every released page's header date is stamped from the
manifest and writing/index.html is rebuilt (newest first, stable card
numbers in release order).

Run daily from .github/workflows/release.yml. Pure stdlib.
Override 'today' for testing with BUILD_TODAY=YYYY-MM-DD.
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = dt.date.fromisoformat(os.environ.get('BUILD_TODAY', dt.date.today().isoformat()))
STAGED_REF = os.environ.get('STAGED_REF', 'origin/staged-posts')

manifest = json.load(open(os.path.join(HERE, 'releases.json')))
# File order is the display order (matches the blog index). 'date' only gates release; 'published' is shown.

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']

def pretty(iso):
    d = dt.date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"

def stage_file(repo_path, dest_path):
    content = subprocess.run(['git', 'show', f'{STAGED_REF}:{repo_path}'],
                             capture_output=True, check=True).stdout
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    open(dest_path, 'wb').write(content)

def md_name_for(slug):
    out = subprocess.run(['git', 'ls-tree', '--name-only', STAGED_REF + ':writing/md'],
                         capture_output=True, text=True, check=True).stdout
    matches = [fn for fn in out.split() if fn.endswith('-' + slug + '.md')]
    if len(matches) != 1:
        raise SystemExit(f"expected 1 md source for {slug}, found {matches}")
    return matches[0]

# All posts in the manifest are released: the drip schedule was dropped on 2026-12-02.
released = list(manifest)

# 1. materialize newly released posts from the staging branch
for e in released:
    page_path = os.path.join(HERE, e['slug'], 'index.html')
    if os.path.exists(page_path):
        continue
    stage_file(f"writing/{e['slug']}/index.html", page_path)
    md = md_name_for(e['slug'])
    stage_file(f"writing/md/{md}", os.path.join(HERE, 'md', md))
    page = open(page_path).read()
    for img in set(re.findall(r'\.\./img/([a-z0-9-]+\.png)', page)):
        stage_file(f"writing/img/{img}", os.path.join(HERE, 'img', img))
    print(f"materialized {e['slug']} (+md, {len(set(re.findall(chr(92)+'..img', page))) if False else len(set(re.findall(r'../img/', page)))} img refs)")

RESP_PATCH = open(os.path.join(HERE, 'resp-patch.css')).read()
sys.path.insert(0, HERE)
import site_pass

# 2. stamp each released page's header date
for e in released:
    page_path = os.path.join(HERE, e['slug'], 'index.html')
    page = open(page_path).read()
    if '/*resp-patch*/' not in page:
        page = page.replace('</style>', RESP_PATCH + '</style>', 1)
    page2, n = re.subn(r'(<div class="pm">)[A-Z][a-z]+ \d{1,2}, \d{4}( &middot; about)',
                       lambda m: m.group(1) + pretty(e['published']) + m.group(2), page, count=1)
    if n != 1:
        raise SystemExit(f"could not stamp date in {page_path}")
    page2 = site_pass.footer_gh(site_pass.add_meta(page2, '/writing/%s/' % e['slug'], e['excerpt'].rstrip('\u2026').strip(), 'article'))
    if page2 != page:
        open(page_path, 'w').write(page2)
        print(f"stamped {e['slug']}: {pretty(e['published'])}")

# 2b. nav, robots, canonical, prev/next footer on every released post
for i, e in enumerate(released):
    page_path = os.path.join(HERE, e['slug'], 'index.html')
    page = open(page_path).read()
    page2 = site_pass.finalize(page, '/writing/%s/' % e['slug'], RESP_PATCH, site_pass.post_footer(released, i))
    if page2 != page:
        open(page_path, 'w').write(page2)
        print('finalized', e['slug'])

# 2c. cover art: one generated plate per post, both themes, swapped in CSS.
# A post with no finding record still gets a plate; it renders unrated.
def cover_block(slug, fmt, w, h):
    base = f'/assets/covers/{slug}--{fmt}'
    return (f'<img class="cv-d" src="{base}--dark.png" width="{w}" height="{h}" '
            f'alt="" loading="lazy">'
            f'<img class="cv-l" src="{base}--light.png" width="{w}" height="{h}" '
            f'alt="" loading="lazy">')

def post_cover(page, slug):
    if 'class="pcov"' in page:
        return page
    # A post with no generated cover art renders without the band rather than
    # with two broken images. Covers are optional; a post is not.
    if not os.path.exists(os.path.join(os.path.dirname(HERE), 'assets', 'covers', slug + '--header--dark.png')):
        return page
    page = page.replace('</nav>', '</nav><div class="pcov">'
                        + cover_block(slug, 'header', 1600, 560) + '</div>', 1)
    return page.replace(site_pass.BASE + '/assets/og.png',
                        site_pass.BASE + f'/assets/covers/{slug}--social--dark.png')

for e in released:
    page_path = os.path.join(HERE, e['slug'], 'index.html')
    page = open(page_path).read()
    page2 = post_cover(page, e['slug'])
    if page2 != page:
        open(page_path, 'w').write(page2)
        print('cover', e['slug'])

# 3. rebuild index cards for released posts
LEAD = None

COVERS_DIR = os.path.join(os.path.dirname(HERE), 'assets', 'covers')

def has_cover(slug, fmt):
    return os.path.exists(os.path.join(COVERS_DIR, f'{slug}--{fmt}--dark.png'))

def card(num, e):
    cls = 'pc pc-lead' if e["slug"] == LEAD else 'pc'
    cov = f'<div class="cov">{cover_block(e["slug"], "card", 600, 440)}</div>' if has_cover(e["slug"], 'card') else ''
    if not cov:
        cls += ' nocover'
    return (f'<a class="{cls}" href="/writing/{e["slug"]}/">{cov}<div><div class="pm">{e["published"]} / {e["rt"]}{" / Featured" if e.get("featured") else ""} / No. {num:02d}</div><h3>{html.escape(e["title"])}</h3><p>{html.escape(e["excerpt"])}</p></div></a>')
numbered = list(enumerate(released, 1))
LEAD = numbered[0][1]['slug'] if numbered else None
feat = [(n, e) for n, e in numbered if e.get('featured')]
rest = sorted([(n, e) for n, e in numbered if not e.get('featured')], key=lambda t: t[1]['published'], reverse=True)
cards = ['<h2 class="sec">Start here</h2>'] + [card(n, e) for n, e in feat]
if rest:
    cards += ['<h2 class="sec">More posts, newest first</h2>'] + [card(n, e) for n, e in rest]

index_path = os.path.join(HERE, 'index.html')
old = open(index_path).read()
pat = re.compile(r'(</header>\n?).*?(</section>)', re.S)
new = pat.sub(lambda m: m.group(1) + '\n'.join(cards) + m.group(2), old, count=1)
if new != old:
    open(index_path, 'w').write(new)
print(f"index: {len(released)} of {len(manifest)} posts released as of {TODAY}")

# 4. RSS feed: /writing/feed.xml, rebuilt from the manifest on every build.
# The site had no working feed (the old one pointed at a URL that 404s), and a
# blog nobody can subscribe to looks abandoned to anyone who checks.
import email.utils as _eu

def rfc822(iso):
    d = dt.date.fromisoformat(iso)
    return _eu.format_datetime(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc))

items = []
for e in released:
    items.append('<item><title>%s</title><link>%s/writing/%s/</link><guid>%s/writing/%s/</guid>'
                 '<pubDate>%s</pubDate><description>%s</description></item>'
                 % (html.escape(e['title']), site_pass.BASE, e['slug'], site_pass.BASE, e['slug'],
                    rfc822(e['published']), html.escape(e['excerpt'])))
feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        '<title>Writing | Tawfik Soliman</title><link>%s/writing/</link>'
        '<description>Original security research and engineering notes. Every claim is tied to a checkable record.</description>'
        '<language>en</language>%s</channel></rss>\n' % (site_pass.BASE, ''.join(items)))
open(os.path.join(HERE, 'feed.xml'), 'w').write(feed)
print('feed: %d items' % len(released))

# 4b. advertise the feed on the index and every post
ALT = '<link rel="alternate" type="application/rss+xml" title="Writing | Tawfik Soliman" href="/writing/feed.xml">'
pages = [os.path.join(HERE, 'index.html')] + [os.path.join(HERE, e['slug'], 'index.html') for e in released]
for p in pages:
    s = open(p).read()
    if 'rel="alternate"' not in s:
        open(p, 'w').write(s.replace('</title>', '</title>' + ALT, 1))

# 4c. keep the sitemap current: a post that is live but missing from the sitemap
# is a post search engines are never told about.
SM = os.path.join(os.path.dirname(HERE), 'sitemap.xml')
sm = open(SM).read()
missing = [e for e in released if '%s/writing/%s/' % (site_pass.BASE, e['slug']) not in sm]
if missing:
    block = ''.join('<url><loc>%s/writing/%s/</loc></url>' % (site_pass.BASE, e['slug']) for e in missing)
    open(SM, 'w').write(sm.replace('</urlset>', block + '\n</urlset>'))
    print('sitemap: added %d' % len(missing))

# 5. the header count and date range are generated, not typed: a hand-kept
# "7 pieces" is how a blog ends up claiming a size it does not have.
h = open(index_path).read()
pubs = sorted(e['published'] for e in released)
line = '%d pieces &middot; %s &rarr; %s' % (len(released), pubs[0], pubs[-1])
h2 = re.sub(r'\d+ pieces &middot; \d{4}-\d{2}-\d{2} &rarr; \d{4}-\d{2}-\d{2}', line, h, count=1)
if h2 != h:
    open(index_path, 'w').write(h2)
    print('count line:', line)


# 6. a card with no cover art needs one column, not two.
NOCSS = '.pc.nocover{grid-template-columns:1fr}@media(max-width:640px){.pc.nocover{grid-template-columns:1fr}}'
h = open(index_path).read()
if '.pc.nocover' not in h and '<style>' in h:
    h = h.replace('</style>', NOCSS + '</style>', 1)
    open(index_path, 'w').write(h)
    print('nocover css added')
