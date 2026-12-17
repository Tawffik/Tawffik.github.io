#!/usr/bin/env python3
"""The three outcomes, proved without a host to be wrong about.

The rule this pins: a 404 is not one fact. Inside the deploy window it means the
host has not caught up, and saying DISAGREE there turns every publish red for a
few minutes - which is how a check becomes something people ignore. After the
window it is a real disagreement. The pure classifier is tested directly so the
proof needs no network and cannot itself be the thing that breaks.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('check_live', os.path.join(HERE, 'check_live.py'))
cl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cl)

NOW = 1_800_000_000
WINDOW = 10


def case(name, status, commit_age_seconds, want):
    got = cl.classify_slug(status, None if commit_age_seconds is None else NOW - commit_age_seconds, NOW, WINDOW)
    ok = got == want
    print('%s  %-46s status=%s age=%s -> %s (want %s)'
          % ('PASS' if ok else 'FAIL', name, status,
             'unknown' if commit_age_seconds is None else '%ds' % commit_age_seconds, got, want))
    return ok


results = [
    case('served', 200, 3600, 'ok'),
    case('404 published 30s ago: deploy pending', 404, 30, 'pending'),
    case('404 published 9m59s ago: still pending', 404, 599, 'pending'),
    case('404 published 10m01s ago: the host has had its chance', 404, 601, 'unserved'),
    case('404 published an hour ago', 404, 3600, 'unserved'),
    case('410 published an hour ago', 410, 3600, 'unserved'),
    case('404 with no commit time is not excused', 404, None, 'unserved'),
    case('200 is ok whatever the age', 200, 1, 'ok'),
]
print()
print('%d/%d cases hold' % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
