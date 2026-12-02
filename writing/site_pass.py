"""Shared page transforms for the site: nav, robots, canonical, CSS patches, post footer."""
import html
import re

BASE = 'https://tawffik.github.io'
NAV = ('<div class="links"><a href="/">Home</a><a href="/work/">Work</a><a href="/writing/">Writing</a>'
       '<a href="/labs/">Labs</a><a href="/knowledge/">Knowledge</a></div>')
PN_CSS = ('/*pn-patch*/.pn{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:34px 0 10px}'
          '.pn a{display:block;border:1px solid var(--l);background:var(--p);border-radius:10px;padding:14px 16px;text-decoration:none;color:var(--t);overflow-wrap:anywhere}'
          '.pn a:hover{border-color:var(--a)}.pn small{display:block;color:var(--m);font:12px "IBM Plex Mono",monospace;letter-spacing:.08em;margin-bottom:4px}'
          '.pn .nx{text-align:right;grid-column:2}.lablink{display:block;margin:14px 0;color:var(--a);text-decoration:none}'
          '.sec{margin:34px 0 14px}@media(max-width:600px){.pn{grid-template-columns:1fr}.pn .nx{grid-column:auto;text-align:left}}')

def active_key(path):
    if path == '/':
        return 'Home'
    if path.startswith(('/work', '/receipts', '/process')):
        return 'Work'
    if path.startswith('/writing'):
        return 'Writing'
    if path.startswith(('/labs', '/casebook', '/bench')):
        return 'Labs'
    if path.startswith('/knowledge'):
        return 'Knowledge'
    return ''

def nav_for(path):
    k = active_key(path)
    out = NAV
    if k:
        out = re.sub(r'(<a href="[^"]+")(>%s</a>)' % k, r'\1 class=on\2', out, count=1)
    return out

def ensure_css(page, marker, css):
    if marker in page:
        return page
    return page.replace('</style>', css + '</style>', 1)

def post_footer(released, i):
    prev = released[i - 1] if i > 0 else None
    nxt = released[i + 1] if i + 1 < len(released) else None
    cells = ''
    if prev:
        cells += '<a href="/writing/%s/"><small>&larr; Previous</small>%s</a>' % (prev['slug'], html.escape(prev['title']))
    else:
        cells += '<span></span>'
    if nxt:
        cells += '<a class="nx" href="/writing/%s/"><small>Next &rarr;</small>%s</a>' % (nxt['slug'], html.escape(nxt['title']))
    return ('<!--pn--><div class="pn">%s</div><a class="lablink" href="/casebook/#lab">Try the authorization lab &rarr;</a><!--/pn-->' % cells)

def finalize(page, path, resp_css, footer=None, indexable=True):
    page = page.replace('<div class="links">', '<div class="links">', 1)
    page = re.sub(r'<div class="links">.*?</div>', lambda m: nav_for(path), page, count=1, flags=re.S)
    if indexable:
        page = re.sub(r'<meta name="robots" content="[^"]*">', '', page)
        if 'rel="canonical"' not in page:
            page = re.sub(r'(<title>.*?</title>)', lambda m: m.group(1) + '<link rel="canonical" href="%s%s">' % (BASE, path), page, count=1, flags=re.S)
    page = ensure_css(page, '/*resp-patch*/', resp_css)
    page = ensure_css(page, '/*light-patch*/', '/*light-patch*/[data-theme=light] .pb{color:#2A2D33}')
    page = ensure_css(page, '/*pn-patch*/', PN_CSS)
    if footer is not None:
        page = re.sub(r'<!--pn-->.*?<!--/pn-->', '', page, flags=re.S)
        page = re.sub(r'(<a class="backlink" href="/writing/">)', lambda m: footer + m.group(1), page, count=1)
    return page
