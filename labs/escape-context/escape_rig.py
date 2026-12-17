#!/usr/bin/env python3
"""Escape at input, or escape per output context: which cells carry a payload?

One renderer, four output contexts, four payloads, three builds.

  A  escape once at input with the classic HTML set: & < > " (single quote
     left alone), then insert the result into every context.
  C  the same, with the stricter escaper that also encodes the single quote.
  B  insert the raw value and escape at the point of use, per context.

The judge for each cell is the parser that would consume that context, not a
substring search: html.parser for the HTML contexts, a string-literal scanner
for the JavaScript context, and the HTML decode plus query parser a browser
applies to a link.

  python3 escape_rig.py

A cell is ACCEPTED when the payload lands as structure or code in that
context: a tag the page did not write, an attribute the page did not write, a
JavaScript string that ends early, a query parameter the link did not have.
ACCEPTED is a statement about the rendered output as a consumer parses it, not
about a browser executing anything.
"""
import html
import json
from html.parser import HTMLParser
from urllib.parse import parse_qs, quote

CONTEXTS = ['html_text', 'attr_value', 'js_string', 'url_query']
PAYLOADS = [
    ('tag', '<script>alert(1)</script>'),
    ('attr_break', '" onmouseover="alert(1)'),
    ('js_break', "';alert(1)//"),
    ('url_break', 'q=1&admin=1'),
]


def esc_classic(v):
    """& < > and the double quote. The single quote is untouched."""
    return (v.replace('&', '&amp;').replace('<', '&lt;')
             .replace('>', '&gt;').replace('"', '&quot;'))


def esc_strict(v):
    return html.escape(v)


def esc_context(ctx, v):
    if ctx == 'html_text':
        return html.escape(v)
    if ctx == 'attr_value':
        return html.escape(v, quote=True)
    if ctx == 'js_string':
        out = []
        for ch in v:
            if ch in '\\\'"':
                out.append('\\' + ch)
            elif ch in '<>&':
                out.append('\\u%04x' % ord(ch))
            elif ch == '\n':
                out.append('\\n')
            else:
                out.append(ch)
        return ''.join(out)
    if ctx == 'url_query':
        return quote(v, safe='')
    raise ValueError(ctx)


def render(build, ctx, value):
    if build == 'A':
        s = esc_classic(value)
    elif build == 'C':
        s = esc_strict(value)
    else:
        s = esc_context(ctx, value)
    if ctx == 'html_text':
        return '<p>%s</p>' % s
    if ctx == 'attr_value':
        return '<div title="%s">x</div>' % s
    if ctx == 'js_string':
        return "<script>var t = '%s';</script>" % s
    if ctx == 'url_query':
        return '/search?q=%s' % s
    raise ValueError(ctx)


class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.attrs = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for k, _ in attrs:
            self.attrs.append(k)


def judge(ctx, rendered):
    if ctx == 'html_text':
        p = Audit()
        p.feed(rendered)
        return 'script' in p.tags
    if ctx == 'attr_value':
        p = Audit()
        p.feed(rendered)
        return any(a != 'title' for a in p.attrs)
    if ctx == 'js_string':
        body = rendered.split("var t = '", 1)[1].rsplit("';</script>", 1)[0]
        i = 0
        while i < len(body):
            if body[i] == '\\':
                i += 2
                continue
            if body[i] == "'":
                return body[i + 1:].strip() != ''
            i += 1
        return False
    if ctx == 'url_query':
        q = html.unescape(rendered).split('?', 1)[1]
        return bool(set(parse_qs(q)) - {'q'})
    raise ValueError(ctx)


def run(build):
    return [(ctx, name, judge(ctx, render(build, ctx, payload)))
            for ctx in CONTEXTS for name, payload in PAYLOADS]


if __name__ == '__main__':
    res = {}
    for build in ('A', 'C', 'B'):
        rows = run(build)
        res[build] = rows
        print('build %s: accepted %d of %d' % (build, sum(1 for *_, a in rows if a), len(rows)))
        for ctx in CONTEXTS:
            flags = [a for c, _, a in rows if c == ctx]
            print('   %-12s %d of %d  %s' % (ctx, sum(flags), len(flags),
                  ''.join('X' if x else '.' for x in flags)))
        for c, n, a in rows:
            print('     %-12s %-11s %s' % (c, n, 'ACCEPTED' if a else 'held'))
    json.dump({k: [[c, n, a] for c, n, a in v] for k, v in res.items()},
              open('escape_rig_result.json', 'w'), indent=1)
    ctrl = {b: sum(1 for c, _, a in res[b] if c == 'html_text' and a) for b in res}
    print('\ncontrol (html_text row): %s' % ctrl)
