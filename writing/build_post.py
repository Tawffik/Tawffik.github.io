#!/usr/bin/env python3
"""Render one post page from its markdown source.

The site's post pages are hand-authored HTML in the shape of the existing
posts. This script produces that shape from writing/md/<file>.md so a new
post is one command instead of a copy-paste, and so the shell (nav, header,
article, source link, footer, scripts) stays identical across posts.

  python3 writing/build_post.py writing/md/2026-12-17-the-second-request.md

It writes writing/<slug>/index.html and prints the slug. Then run
build_index.py to stamp the date, rebuild the index, the feed and the sitemap.
"""
import html
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHELL = os.path.join(HERE, 'read-the-tail', 'index.html')
TAG = 'METHOD'


def read_md(path):
    text = open(path, encoding='utf-8').read()
    lines = text.split('\n')
    if not lines[0].startswith('# '):
        raise SystemExit('first line must be "# Title"')
    title = lines[0][2:].strip()
    m = re.search(r'^\*Published ([^·]+)·\s*Labels: ([^*]+)\*$', text, re.M)
    if not m:
        raise SystemExit('missing the italic meta strip "*Published ... · Labels: ...*"')
    published, labels = m.group(1).strip(), m.group(2).strip()
    body_md = text.split(m.group(0), 1)[1].strip()
    slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', os.path.basename(path)[:-3])
    words = len(body_md.split())
    rt = f'about {max(1, round(words / 200))} min read'
    return dict(title=title, published=published, labels=labels, body=body_md,
                slug=slug, rt=rt, words=words)


def to_html(md_text):
    out = subprocess.run(['pandoc', '-f', 'markdown-smart', '-t', 'html5', '--no-highlight'],
                         input=md_text, capture_output=True, text=True, check=True)
    return out.stdout.strip()


def build(path):
    p = read_md(path)
    page = open(SHELL, encoding='utf-8').read()

    # strip the previous post's identity: title, social metas, canonical, cover, body
    page = re.sub(r'<title>.*?</title>', '<title>%s | Tawfik Soliman</title>' % html.escape(p['title']), page, count=1, flags=re.S)
    page = re.sub(r'<meta (?:property|name)="(?:og:|twitter:|description)[^>]*>', '', page)
    page = re.sub(r'<link rel="canonical"[^>]*>', '', page)
    page = re.sub(r'<div class="pcov">.*?</div>', '', page, count=1, flags=re.S)

    phead = ('<header class="phead"><div class="tag">%s</div><h1 style="font-size:clamp(30px,5vw,52px)">%s</h1>'
             '<div class="pm">%s &middot; %s &middot; %s</div></header>'
             % (TAG, html.escape(p['title']), p['published'], p['rt'], html.escape(p['labels'])))
    page = re.sub(r'<header class="phead">.*?</header>', lambda m: phead, page, count=1, flags=re.S)

    article = '<article class="pb">\n%s\n</article>' % to_html(p['body'])
    page = re.sub(r'<article class="pb">.*?</article>', lambda m: article, page, count=1, flags=re.S)

    src = ('<div class="src">Source markdown: <a href="https://github.com/Tawffik/Tawffik.github.io/blob/main/'
           'writing/md/%s.md" target="_blank" rel="noopener">writing/md/%s.md &nearr;</a></div>'
           % (os.path.basename(path)[:-3], os.path.basename(path)[:-3]))
    page = re.sub(r'<div class="src">.*?</div>', lambda m: src, page, count=1, flags=re.S)
    page = re.sub(r'<!--pn-->.*?<!--/pn-->', '', page, flags=re.S)

    out_dir = os.path.join(HERE, p['slug'])
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(page)
    print('%s\t%s\t%d words\t%s' % (p['slug'], p['rt'], p['words'], p['title']))
    return p


if __name__ == '__main__':
    for a in sys.argv[1:]:
        build(a)
