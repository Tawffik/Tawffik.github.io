#!/usr/bin/env python3
"""timing-canary: a timing and race rig that reports when it cannot tell.

Two modes, one rule. The rule is that a timing or race result is only worth
reporting when the rig can state its own false-positive rate on that target
size, and it can only do that by running a negative control: the same test
against the same endpoint with nothing planted.

  python3 rig.py calibrate --base http://127.0.0.1:8731 --runs 20
  python3 rig.py time      --base http://127.0.0.1:8731 --ms 200 --n 30
  python3 rig.py race      --base http://127.0.0.1:8731 --n 8 --safe

Verdicts are PROVEN, NOT-PROVEN or NOT-MEASURED, and NOT-MEASURED is a real
answer: it means the sample cannot separate the two worlds at the effect size
you asked about. Standard library only.
"""
import argparse
import json
import random
import statistics
import sys
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

MIN_EFFECT_MS = 200.0     # the smallest delay we care about, default
RESAMPLES = 5000


def get(url, timeout=30):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read().decode('utf-8', 'replace')
            code = r.status
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')
        code = e.code
    return (time.perf_counter() - t0) * 1000.0, code, body


def median_ci(a, b, resamples=RESAMPLES, seed=7):
    """Bootstrap CI of median(b) - median(a). Deterministic given the seed."""
    rnd = random.Random(seed)
    diffs = []
    for _ in range(resamples):
        sa = [a[rnd.randrange(len(a))] for _ in range(len(a))]
        sb = [b[rnd.randrange(len(b))] for _ in range(len(b))]
        diffs.append(statistics.median(sb) - statistics.median(sa))
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs)) - 1]
    return lo, hi


def verdict(lo, hi, min_effect):
    """The decision rule, in one place so it can be tested without a network."""
    if lo > 0:
        return 'PROVEN'
    if lo > -min_effect and hi < min_effect:
        return 'NOT-PROVEN'
    return 'NOT-MEASURED'


def time_mode(base, ms, n, min_effect=MIN_EFFECT_MS):
    base_ms, slow_ms = [], []
    for _ in range(n):
        base_ms.append(get(f'{base}/fast')[0])
        slow_ms.append(get(f'{base}/slow?ms={int(ms)}')[0])
    lo, hi = median_ci(base_ms, slow_ms)
    return {
        'mode': 'time', 'n': n, 'planted_ms': ms,
        'baseline_median_ms': round(statistics.median(base_ms), 2),
        'sample_median_ms': round(statistics.median(slow_ms), 2),
        'delta_median_ms': round(statistics.median(slow_ms) - statistics.median(base_ms), 2),
        'ci95_ms': [round(lo, 2), round(hi, 2)],
        'min_effect_ms': min_effect,
        'verdict': verdict(lo, hi, min_effect),
    }


def race_mode(base, n, safe=False):
    q = '?safe=1' if safe else ''
    get(f'{base}/coupon/reset')
    serial_ok = 0
    for _ in range(n):
        _, code, body = get(f'{base}/coupon/redeem{q}')
        if code == 200 and '"ok":true' in body.replace(' ', ''):
            serial_ok += 1
    get(f'{base}/coupon/reset')
    with ThreadPoolExecutor(max_workers=n) as ex:
        results = list(ex.map(lambda _: get(f'{base}/coupon/redeem{q}'), range(n)))
    conc_ok = sum(1 for _, code, body in results if code == 200 and '"ok":true' in body.replace(' ', ''))
    _, _, state = get(f'{base}/coupon/state')
    bal = json.loads(state)['balance']
    if serial_ok != 1:
        v = 'NOT-MEASURED'      # the control itself did not behave; nothing to compare
    elif conc_ok > serial_ok:
        v = 'PROVEN'
    else:
        v = 'NOT-PROVEN'
    return {'mode': 'race', 'n': n, 'build': 'safe' if safe else 'vulnerable',
            'serial_successes': serial_ok, 'concurrent_successes': conc_ok,
            'balance': bal, 'verdict': v}


def calibrate(base, runs, n, ms, min_effect=MIN_EFFECT_MS, power_runs=5):
    """False-positive rate: the planted delay is absent, so any PROVEN is a false positive."""
    fps = 0
    verdicts = []
    for _ in range(runs):
        r = time_mode(base, ms=0, n=n, min_effect=min_effect)
        verdicts.append(r['verdict'])
        if r['verdict'] == 'PROVEN':
            fps += 1
    power = [time_mode(base, ms=ms, n=n, min_effect=min_effect)['verdict'] for _ in range(power_runs)]
    return {'mode': 'calibrate', 'runs': runs, 'n': n,
            'negative_control_verdicts': verdicts,
            'false_positives': fps, 'false_positive_rate': round(fps / runs, 3),
            'planted_verdicts': power,
            'power_runs': power_runs,
            'power': round(sum(1 for v in power if v == 'PROVEN') / power_runs, 3)}


def main(argv=None):
    ap = argparse.ArgumentParser(description='timing and race rig with a negative control')
    ap.add_argument('mode', choices=['time', 'race', 'calibrate'])
    ap.add_argument('--base', default='http://127.0.0.1:8731')
    ap.add_argument('--ms', type=float, default=200.0)
    ap.add_argument('--n', type=int, default=20)
    ap.add_argument('--runs', type=int, default=20)
    ap.add_argument('--power-runs', type=int, default=5, help='calibrate: runs with the delay planted')
    ap.add_argument('--safe', action='store_true', help='race mode against the fixed build')
    a = ap.parse_args(argv)
    if a.mode == 'time':
        out = time_mode(a.base, a.ms, a.n)
    elif a.mode == 'race':
        out = race_mode(a.base, a.n, a.safe)
    else:
        out = calibrate(a.base, a.runs, a.n, a.ms, power_runs=a.power_runs)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
