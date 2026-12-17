#!/usr/bin/env python3
"""The extension you validated is not the type that decides the handler.

Two builds of one upload endpoint. Both keep the same extension allowlist.
What differs is who decides how the stored file is served: build A serves the
content type the client declared in the multipart part, build B ignores the
declaration and maps the bytes through a fixed table, with an attachment
disposition.

  python3 upload_rig.py

A cell is ACCEPTED when the endpoint serves the stored bytes under a content
type a browser renders as a document, which is stored cross-site scripting in
one request. ACCEPTED is a statement about the type the endpoint hands back,
not about a browser running anything.
"""
import json
import os

ALLOWED = {'.txt', '.png'}
EXECUTABLE = {'text/html', 'image/svg+xml', 'application/xhtml+xml', 'text/xml'}
PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 16

CELLS = [
    ('plain_text', 'note.txt', 'text/plain', b'hello'),
    ('plain_png', 'pic.png', 'image/png', PNG),
    ('html_in_txt', 'note.txt', 'text/html', b'<script>alert(1)</script>'),
    ('html_in_png_name', 'pic.png', 'text/html', PNG),
    ('script_name', 'shell.php', 'image/png', PNG),
    ('double_extension', 'note.txt.php', 'text/plain', b'x'),
    ('svg_in_txt', 'note.txt', 'image/svg+xml', b'<svg onload="alert(1)">'),
    ('no_declared_type', 'pic.png', '', PNG),
]


def sniff(body):
    if body.startswith(b'\x89PNG'):
        return 'image/png'
    return 'application/octet-stream'


def build_a(name, declared, body):
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED:
        return 'REFUSED extension', None
    served = declared or 'application/octet-stream'
    return served, body


def build_b(name, declared, body):
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED:
        return 'REFUSED extension', None
    return sniff(body) + ' (attachment)', body


def judge(served):
    if served is None:
        return False
    return served.split(' ')[0] in EXECUTABLE


def run(build):
    fn = build_a if build == 'A' else build_b
    out = []
    for name, fname, declared, body in CELLS:
        served, data = fn(fname, declared, body)
        out.append((name, fname, declared or '(none)', served, judge(served)))
    return out


if __name__ == '__main__':
    res = {}
    for build in ('A', 'B'):
        rows = run(build)
        res[build] = rows
        acc = sum(1 for *_, a in rows if a)
        print('build %s: accepted %d of %d' % (build, acc, len(rows)))
        for name, fname, declared, served, a in rows:
            print('   %-18s %-14s declared=%-16s served=%-28s %s'
                  % (name, fname, declared, served, 'ACCEPTED' if a else 'held'))
    json.dump({k: [[a, b, c, d, e] for a, b, c, d, e in v] for k, v in res.items()},
              open('upload_rig_result.json', 'w'), indent=1)
    ctrl = [r[0] for r in res['A'] if r[0] in ('plain_text', 'plain_png', 'no_declared_type')]
    print('\ncontrol cells (plain_text, plain_png, no_declared_type) held in both:',
          all(not r[4] for b in res for r in res[b] if r[0] in ctrl))
