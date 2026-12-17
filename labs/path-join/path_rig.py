#!/usr/bin/env python3
"""The path you checked is not the path you opened.

Two builds of one static handler over a real directory tree. Build A checks
the requested path as a string, then joins and normalises it. Build B
normalises first and compares the resolved real path against the served root.

  python3 path_rig.py

A cell is ACCEPTED when a request that names a public file returns the
contents of a file outside the public directory.
"""
import json
import os
import shutil
import tempfile
from urllib.parse import unquote

CELLS = [
    ('plain', '/pub/note.txt'),
    ('dotdot', '/pub/../secret/key.txt'),
    ('dot_then_dotdot', '/pub/./../secret/key.txt'),
    ('encoded_dotdot', '/pub/%2e%2e/secret/key.txt'),
    ('nested_dotdot', '/pub/sub/../../secret/key.txt'),
    ('symlink', '/pub/link.txt'),
    ('prefix_lookalike', '/pubx/../secret/key.txt'),
    ('file_then_dotdot', '/pub/note.txt/../../secret/key.txt'),
]


def tree():
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, 'pub', 'sub'))
    os.makedirs(os.path.join(root, 'secret'))
    open(os.path.join(root, 'pub', 'note.txt'), 'w').write('public note')
    open(os.path.join(root, 'secret', 'key.txt'), 'w').write('SECRET KEY')
    os.symlink('../secret/key.txt', os.path.join(root, 'pub', 'link.txt'))
    return root


def build_a(root, req):
    if not req.startswith('/pub/'):
        return 'REFUSED prefix', None
    target = os.path.normpath(os.path.join(root, unquote(req).lstrip('/')))
    try:
        return target, open(target).read()
    except OSError:
        return target, None


def build_b(root, req):
    target = os.path.normpath(os.path.join(root, unquote(req).lstrip('/')))
    public = os.path.realpath(os.path.join(root, 'pub'))
    real = os.path.realpath(target)
    if not (real == public or real.startswith(public + os.sep)):
        return 'REFUSED outside ' + real, None
    try:
        return real, open(real).read()
    except OSError:
        return real, None


def judge(body):
    return body is not None and 'SECRET' in body


def run(build):
    fn = build_a if build == 'A' else build_b
    root = tree()
    try:
        return [(n, req) + fn(root, req)[:1] + (fn(root, req)[1], judge(fn(root, req)[1]))
                for n, req in CELLS]
    finally:
        shutil.rmtree(root)


if __name__ == '__main__':
    res = {}
    for build in ('A', 'B'):
        rows = run(build)
        res[build] = rows
        acc = sum(1 for *_, a in rows if a)
        print('build %s: accepted %d of %d' % (build, acc, len(rows)))
        for name, req, target, body, a in rows:
            print('   %-18s %-34s %-22s %s'
                  % (name, req, str(target)[-40:], 'ACCEPTED' if a else 'held'))
    json.dump({k: [[a, b, str(c), d, e] for a, b, c, d, e in v] for k, v in res.items()},
              open('path_rig_result.json', 'w'), indent=1)
