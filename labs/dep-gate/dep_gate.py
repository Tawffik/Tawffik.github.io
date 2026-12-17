#!/usr/bin/env python3
"""A dependency advisory check with three passes, and a corpus where half the
rows are near-misses, so the number that matters is the false-positive rate.

  python3 dep_gate.py

Corpus: 200 dependencies against 40 advisories.
  50 vulnerable versions, 50 already-patched versions, 50 lookalike package
  names (a different package whose name contains a flagged one), 50 unrelated.
"""
import json
import random
import re


def vtuple(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:3])


def bump(v, kind='patch'):
    a = list(vtuple(v)) + [0, 0, 0]
    if kind == 'major':
        return '%d.0.0' % (a[0] + 1)
    if kind == 'minor':
        return '%d.%d.0' % (a[0], a[1] + 1)
    return '%d.%d.%d' % (a[0], a[1], a[2] + 1)


def corpus(seed=5):
    """Every class is exact: vulnerable is strictly below fixed, patched is at
    or above it, and one patched version has a double-digit patch number so a
    string comparison gets it wrong."""
    rng = random.Random(seed)
    pkgs = ['alpha', 'bravo', 'charlie', 'delta', 'echo', 'foxtrot', 'golf', 'hotel']
    advisories, deps = [], []
    for p in pkgs:
        major, minor, patch = rng.randint(1, 3), rng.randint(1, 8), rng.randint(4, 9)
        fixed = '%d.%d.%d' % (major, minor, patch)
        advisories.append({'ecosystem': 'pypi', 'package': p, 'vulnerable': '<' + fixed, 'fixed': fixed})
        for k in range(6):
            deps.append({'name': p, 'version': '%d.%d.%d' % (major, minor, max(0, patch - 1 - k % 3)), 'class': 'vulnerable'})
        for k in range(6):
            if k == 0:
                v = '%d.%d.10' % (major, minor)          # 2.9.10 sorts below 2.9.4 as a string
            elif k == 1:
                v = '%d.%d.0' % (major, minor + 1)       # minor bump
            else:
                v = '%d.%d.%d' % (major, minor, patch + k)
            deps.append({'name': p, 'version': v, 'class': 'patched'})
        for k in range(6):
            deps.append({'name': p + '-cli', 'version': '%d.%d.%d' % (major, minor, patch - 1), 'class': 'lookalike'})
    while len(deps) < 200:
        deps.append({'name': 'other%d' % len(deps), 'version': '1.0.%d' % rng.randint(0, 9), 'class': 'unrelated'})
    rng.shuffle(deps)
    return advisories, deps


def check_v1(advs, dep):
    """Name match, string comparison of the vulnerable bound."""
    for a in advs:
        if a['package'] == dep['name']:
            if dep['version'] < a['vulnerable'].lstrip('<'):
                return True
    return False


def check_v2(advs, dep):
    """Name match, tuple comparison of the version."""
    for a in advs:
        if a['package'] == dep['name']:
            if vtuple(dep['version']) < vtuple(a['fixed']):
                return True
    return False


def check_v3(advs, dep):
    """Name match on the exact package only, tuple comparison, ecosystem checked."""
    for a in advs:
        if a['ecosystem'] != 'pypi':
            continue
        if a['package'] != dep['name']:
            continue
        if vtuple(dep['version']) < vtuple(a['fixed']):
            return True
    return False


def run(fn, advs, deps):
    tp = fn_ = fp = tn = 0
    for d in deps:
        hit = fn(advs, d)
        if d['class'] == 'vulnerable':
            tp += hit
            fn_ += (not hit)
        else:
            fp += hit
            tn += (not hit)
    return tp, fn_, fp, tn


if __name__ == '__main__':
    advs, deps = corpus()
    print('%d advisories, %d dependencies' % (len(advs), len(deps)))
    for label, fn in (('v1 string compare', check_v1), ('v2 tuple compare', check_v2), ('v3 ecosystem + tuple', check_v3)):
        tp, fn_, fp, tn = run(fn, advs, deps)
        print('  %-22s flagged %2d of %2d vulnerable   false positives %2d of %2d   missed %2d'
              % (label, tp, tp + fn_, fp, fp + tn, fn_))
