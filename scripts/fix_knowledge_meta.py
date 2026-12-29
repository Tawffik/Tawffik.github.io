#!/usr/bin/env python3
"""Add canonical/OG/Twitter meta to indexed knowledge pages missing it.

The 17 knowledge URLs in sitemap.xml carried only the generic MkDocs
description (identical on every page) and, except /knowledge/, no
canonical/Open Graph/Twitter meta, so shared links rendered no preview
and search results duplicated one description. Each page's description
is taken from its own first article paragraph. Idempotent: a page that
already has canonical + og:title + twitter:card is left untouched.

Stacked on PR #10 (same files, nav edits). Run from repo root:
python3 scripts/fix_knowledge_meta.py
"""
import html
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent.parent
urls = [u for u in re.findall(
    r"<loc>https://tawffik\.github\.io([^<]*)</loc>",
    (root / "sitemap.xml").read_text()) if u.startswith("/knowledge/")]


def clean(s):
    s = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()
    return re.sub(r"\s+([,.;:!?])", r"\1", s)


def describe(text):
    art = re.search(r"<article[^>]*>(.*?)</article>", text, re.S)
    body = art.group(1) if art else text
    out = ""
    for para in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S):
        c = clean(para)
        if len(c) < 40:
            continue
        # First sentence(s), capped for a meta description; a short
        # opening paragraph is topped up from the next one.
        for sent in re.split(r"(?<=[.!?])\s+", c):
            if out and len(out) + 1 + len(sent) > 180:
                break
            out = f"{out} {sent}".strip()
            if len(out) >= 120:
                break
        if len(out) >= 90:
            break
    out = out.rstrip(":;")
    if len(out) > 180:
        out = out[:177].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return out


changed = 0
for u in urls:
    p = root / (u.strip("/") + "/index.html")
    t = p.read_text(errors="ignore")
    generic = "Security knowledge base - methodology, checklists"
    if ('rel="canonical"' in t and "og:title" in t and "twitter:card" in t
            and generic not in t):
        continue
    title = clean(re.search(r"<title>(.*?)</title>", t, re.S).group(1))
    desc = describe(t)
    assert desc, u
    esc = lambda s: html.escape(s, quote=True)
    url = f"https://tawffik.github.io{u}"
    tags = "" if 'rel="canonical"' in t else f'<link rel="canonical" href="{url}">'
    if "og:title" in t:
        og = re.search(r'property="og:description" content="([^"]*)"', t)
        if og and generic in t:
            t, n = re.subn(r'<meta name="description" content="[^"]*">',
                           f'<meta name="description" content="{og.group(1)}">', t, count=1)
            assert n == 1, u
            desc = html.unescape(og.group(1))
    if "og:title" not in t:
        tags += (
            f'<meta property="og:title" content="{esc(title)}">'
            f'<meta property="og:description" content="{esc(desc)}">'
            '<meta property="og:type" content="article">'
            f'<meta property="og:url" content="{url}">'
            '<meta property="og:site_name" content="Tawfik Soliman">'
            '<meta property="og:image" content="https://tawffik.github.io/assets/og.png">'
            '<meta property="og:image:width" content="1200">'
            '<meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:title" content="{esc(title)}">'
            f'<meta name="twitter:description" content="{esc(desc)}">'
            '<meta name="twitter:image" content="https://tawffik.github.io/assets/og.png">'
        )
        # Replace the generic MkDocs description with the page's own.
        t, n = re.subn(r'<meta name="description" content="[^"]*">',
                       f'<meta name="description" content="{esc(desc)}">', t, count=1)
        assert n == 1, u
    t, n = re.subn(r"(</title>)", r"\1" + tags, t, count=1)
    assert n == 1, u
    p.write_text(t)
    changed += 1
    print(u, "|", desc)
print(f"changed {changed}/{len(urls)} knowledge pages")
