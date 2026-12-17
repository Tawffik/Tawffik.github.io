#!/usr/bin/env python3
"""Check that the fixed twin closes exactly the declared flaws and nothing else.

Reads two `aapt2 dump xmltree --file AndroidManifest.xml` dumps and compares
them attribute by attribute. Line numbers, resource ids and the version fields
are ignored; everything else must match the declared list in expected.json.

  python3 fixture_check.py --vulnerable v.xml --fixed f.xml --expect expected.json
  python3 fixture_check.py --vulnerable v.xml --fixed f.xml --record expected.json

--record writes the observed difference for a human to read once. After that,
the check fails on any difference that is not in the file, on any declared
difference that is missing, and on a count that does not match.
"""
import argparse
import json
import re
import sys

IGNORE = {'versionCode', 'versionName'}
ATTR = re.compile(r'^A: .*?:([A-Za-z0-9_]+)\(0x[0-9a-f]+\)=(.*)$')
ELEM = re.compile(r'^E: ([A-Za-z0-9_.-]+)')


def triples(path):
    out = set()
    stack = []  # (indent, tag)
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip())
            body = line.strip()
            m = ELEM.match(body)
            if m:
                while stack and stack[-1][0] >= indent:
                    stack.pop()
                stack.append((indent, m.group(1)))
                continue
            m = ATTR.match(body)
            if m:
                name, value = m.group(1), m.group(2).strip()
                if name in IGNORE:
                    continue
                value = re.sub(r'\s*\(Raw:.*\)$', '', value)
                route = '/'.join(t for _, t in stack)
                out.add((route, name, value))
    return out


def diff(vul, fix):
    rows = []
    for route, name, value in sorted(vul - fix):
        rows.append({'path': route, 'attr': name, 'vulnerable': value, 'fixed': None})
    for route, name, value in sorted(fix - vul):
        rows.append({'path': route, 'attr': name, 'vulnerable': None, 'fixed': value})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vulnerable', required=True)
    ap.add_argument('--fixed', required=True)
    ap.add_argument('--expect')
    ap.add_argument('--record')
    a = ap.parse_args()

    rows = diff(triples(a.vulnerable), triples(a.fixed))
    print('%d attribute differences between the two manifests' % len(rows))
    for r in rows:
        print('  %-40s %-20s %s -> %s' % (r['path'], r['attr'], r['vulnerable'], r['fixed']))

    if a.record:
        with open(a.record, 'w', encoding='utf-8') as fh:
            json.dump(rows, fh, indent=1)
        print('recorded %d rows to %s' % (len(rows), a.record))
        return 0

    if not a.expect:
        print('FAIL: no --expect file, so nothing was checked')
        return 1
    with open(a.expect, encoding='utf-8') as fh:
        expected = json.load(fh)
    got = {json.dumps(r, sort_keys=True) for r in rows}
    want = {json.dumps(r, sort_keys=True) for r in expected}
    missing = want - got
    extra = got - want
    for r in sorted((json.loads(x) for x in missing), key=lambda d: (d['path'], d['attr'])):
        print('FAIL undeclared-missing: %s %s' % (r['path'], r['attr']))
    for r in sorted((json.loads(x) for x in extra), key=lambda d: (d['path'], d['attr'])):
        print('FAIL undeclared-difference: %s %s' % (r['path'], r['attr']))
    if missing or extra:
        print('FAIL: %d declared differences missing, %d undeclared differences present'
              % (len(missing), len(extra)))
        return 1
    print('PASS: every difference is declared (%d of %d)' % (len(want), len(want)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
