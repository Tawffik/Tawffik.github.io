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


DESC = {
    '/': 'Junior Web/API penetration tester in training. Evidence-first security research with honest labels: an interactive authorization lab, tested write-ups and a public knowledge base.',
    '/work/': 'Capability ledger with an evidence label on every skill, case studies, and honest boundaries.',
    '/writing/': 'Original security research and engineering notes. Every claim is tied to a checkable record.',
    '/labs/': 'An interactive authorization lab, a local gym with 25 planted flaws, and a roadmap for a neutral authorization-testing benchmark.',
    '/casebook/': 'An interactive authorization lab you can click through, with a report draft at the end. Composed lab, not a real system.',
    '/bench/gym/': '25 planted authorization flaws, 24 correct operations and a fixed twin. A local lab with fake data.',
    '/receipts/': 'Every claim on this site, with its link and how well it is backed.',
    '/process/': 'The loop used for authorization testing, written down: scope, control, differential, proof, report.',
    '/knowledge/': 'Security knowledge base: methodology per vulnerability class, report templates, tool notes and checklists.',
}

def add_meta(page, path, desc=None, og_type='website'):
    if 'property="og:title"' in page:
        return page
    desc = desc or DESC.get(path)
    if not desc:
        return page
    t = re.search(r'<title>(.*?)</title>', page, re.S)
    title = t.group(1) if t else 'Tawfik Soliman'
    d = html.escape(desc, quote=True)
    url = BASE + path
    tags = ''
    if 'name="description"' not in page:
        tags += '<meta name="description" content="%s">' % d
    tags += ('<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="%s">'
             '<meta property="og:url" content="%s"><meta property="og:site_name" content="Tawfik Soliman">'
             '<meta property="og:image" content="%s/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
             '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">'
             '<meta name="twitter:image" content="%s/assets/og.png">') % (title, d, og_type, url, BASE, title, d, BASE)
    return re.sub(r'(<title>.*?</title>)', lambda m: m.group(1) + tags, page, count=1, flags=re.S)

def redirect_page(url, label):
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Moved | Tawfik Soliman</title><link rel="canonical" href="' + url + '">'
            '<meta http-equiv="refresh" content="0;url=' + url + '"><script>location.replace(' + repr(url) + ')</script>'
            '<body style="font:16px system-ui;background:#08090A;color:#F2F3F5;padding:40px"><p>' + label + ' has moved to <a style="color:#FF6B35" href="' + url + '">' + url + '</a>.</p></body></html>')

GH_FOOT = '<a href="https://github.com/Tawffik" style="color:inherit">GitHub: Tawffik</a>'
def footer_gh(page):
    return page.replace('source: github.com/Tawffik</footer>', GH_FOOT + '</footer>')
